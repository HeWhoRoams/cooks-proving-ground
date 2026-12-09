"""
CookbookVault Deep Module (web/api/vault.py)
Decouples the AutoMise Engine from personal Recipe Repositories ("Cookbook Vaults").
Supports pointing at any local directory, remote Git repository, or the built-in Starter Cookbook,
and stages live kitchen Field Notes as GitHub Issues per recipe file.
"""

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import yaml

from web.api.models import (
    ConfigureVaultRequest,
    FieldNoteEntry,
    VaultStatus,
    VaultSyncResult,
)

STARTER_COOKBOOK_ROOT = os.path.join("examples", "starter_cookbook")
DEFAULT_CLONE_ROOT = os.path.join(".automise", "vault")
VAULT_CONFIG_PATH = os.path.join(".automise", "vault_config.json")


def extract_github_repo(git_url: Optional[str]) -> Optional[str]:
    """Extracts 'owner/repo' from a GitHub HTTPS or SSH URL."""
    if not git_url:
        return None
    m = re.search(r"github\.com[:/]([^/]+/[^/\s]+?)(?:\.git)?$", git_url.strip(), re.IGNORECASE)
    if m:
        return m.group(1)
    return None


class CookbookVault:
    """
    Deep module managing recipe repository resolution, Git synchronization,
    cookbook.yaml metadata, and GitHub Issue staging for recipe field notes.
    """

    def __init__(self, config_path: str = VAULT_CONFIG_PATH):
        self.config_path = config_path
        self.last_synced: Optional[str] = None
        self._persisted_config: Dict[str, Any] = self._load_persisted_config()

    def _load_persisted_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f) or {}
            except Exception:
                return {}
        return {}

    def _save_persisted_config(self, cfg: Dict[str, Any]) -> None:
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        self._persisted_config = cfg

    @property
    def git_url(self) -> Optional[str]:
        return (
            self._persisted_config.get("git_url")
            or os.getenv("COOKBOOK_GIT_URL")
            or None
        )

    @property
    def branch(self) -> str:
        return (
            self._persisted_config.get("branch")
            or os.getenv("COOKBOOK_BRANCH")
            or "main"
        )

    @property
    def github_token(self) -> Optional[str]:
        return (
            self._persisted_config.get("github_token")
            or os.getenv("GITHUB_TOKEN")
            or None
        )

    def resolve_vault_root(self) -> Tuple[str, str]:
        """
        Determines the active (vault_root, mode) where mode is 'git' | 'local' | 'starter'.
        Priority:
          1. Explicit use_starter override in persisted config
          2. Persisted local_path or COOKBOOK_PATH env var
          3. Cloned repo in .automise/vault when git_url is configured
          4. Sibling ../cooks-proving-ground directory if present
          5. Local ./recipes directory in current workspace if present and non-empty
          6. Fallback to examples/starter_cookbook
        """
        if self._persisted_config.get("use_starter"):
            return STARTER_COOKBOOK_ROOT, "starter"

        configured_path = self._persisted_config.get("local_path") or os.getenv("COOKBOOK_PATH")
        if configured_path:
            mode = "git" if os.path.exists(os.path.join(configured_path, ".git")) else "local"
            return configured_path, mode

        if self.git_url:
            return DEFAULT_CLONE_ROOT, "git"

        if os.path.isdir("recipes") and any(
            os.path.isdir(os.path.join("recipes", d)) for d in os.listdir("recipes")
        ):
            mode = "git" if os.path.exists(".git") else "local"
            return ".", mode

        sibling_cpg = os.path.abspath(os.path.join("..", "cooks-proving-ground"))
        if os.path.isdir(os.path.join(sibling_cpg, "recipes")):
            mode = "git" if os.path.exists(os.path.join(sibling_cpg, ".git")) else "local"
            return sibling_cpg, mode

        return STARTER_COOKBOOK_ROOT, "starter"

    def resolve_dirs(
        self,
        override_recipes_dir: Optional[str] = None,
        override_lk_dir: Optional[str] = None,
    ) -> Tuple[str, str]:
        """Returns (recipes_dir, livingkitchen_dir) respecting test patches or active vault."""
        vault_root, _ = self.resolve_vault_root()
        default_recipes = "recipes" if vault_root == "." else os.path.join(vault_root, "recipes")
        default_lk = ".livingkitchen" if vault_root == "." else os.path.join(vault_root, ".livingkitchen")

        resolved_recipes = (
            override_recipes_dir
            if (override_recipes_dir and override_recipes_dir != "recipes")
            else default_recipes
        )
        resolved_lk = (
            override_lk_dir
            if (override_lk_dir and override_lk_dir != ".livingkitchen")
            else default_lk
        )
        return resolved_recipes, resolved_lk

    def load_manifest(self, vault_root: Optional[str] = None) -> Dict[str, Any]:
        if vault_root is None:
            vault_root, _ = self.resolve_vault_root()
        manifest_path = os.path.join(vault_root, "cookbook.yaml")
        if os.path.exists(manifest_path):
            try:
                with open(manifest_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if isinstance(data, dict):
                        return data
            except Exception:
                pass
        return {}

    def _run_git(self, args: List[str], cwd: str) -> Tuple[int, str, str]:
        env = os.environ.copy()
        env["GIT_TERMINAL_PROMPT"] = "0"
        cmd = ["git"]
        if self.github_token:
            # Use standard HTTP basic/bearer header for GitHub HTTPS operations without storing token in .git/config
            import base64
            b64 = base64.b64encode(f"x-access-token:{self.github_token}".encode("utf-8")).decode("ascii")
            cmd.extend(["-c", f"http.https://github.com/.extraheader=AUTHORIZATION: basic {b64}"])
        cmd.extend(args)
        try:
            proc = subprocess.run(
                cmd,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=30,
                env=env,
            )
            return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
        except Exception as e:
            return 1, "", str(e)

    def _inspect_git_repo(self, vault_root: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """Returns (remote_url, branch, short_sha) if vault_root is a git repository."""
        git_dir = os.path.join(vault_root, ".git")
        if not os.path.exists(git_dir):
            return self.git_url, self.branch, None

        rc1, remote_url, _ = self._run_git(["remote", "get-url", "origin"], cwd=vault_root)
        rc2, branch, _ = self._run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=vault_root)
        rc3, sha, _ = self._run_git(["rev-parse", "--short", "HEAD"], cwd=vault_root)

        resolved_url = remote_url if rc1 == 0 and remote_url else self.git_url
        resolved_branch = branch if rc2 == 0 and branch else self.branch
        resolved_sha = sha if rc3 == 0 and sha else None
        return resolved_url, resolved_branch, resolved_sha

    def count_staged_notes(self, livingkitchen_dir: str) -> int:
        if not os.path.exists(livingkitchen_dir):
            return 0
        count = 0
        for slug in os.listdir(livingkitchen_dir):
            jsonl_path = os.path.join(livingkitchen_dir, slug, "field_notes.jsonl")
            if os.path.isfile(jsonl_path):
                try:
                    with open(jsonl_path, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if not line:
                                continue
                            data = json.loads(line)
                            if not data.get("issue_number"):
                                count += 1
                except Exception:
                    pass
        return count

    def get_status(
        self,
        override_recipes_dir: Optional[str] = None,
        override_lk_dir: Optional[str] = None,
    ) -> VaultStatus:
        vault_root, mode = self.resolve_vault_root()
        recipes_dir, lk_dir = self.resolve_dirs(override_recipes_dir, override_lk_dir)
        manifest = self.load_manifest(vault_root)

        remote_url, branch, sha = self._inspect_git_repo(vault_root)
        gh_repo = (
            self._persisted_config.get("github_repo")
            or os.getenv("GITHUB_REPO")
            or extract_github_repo(remote_url)
        )

        default_title = (
            "AutoMise Starter Kitchen"
            if mode == "starter"
            else "Cook's Proving Ground"
        )
        default_subtitle = (
            "Open-Source Culinary Compiler & Kitchen Companion"
            if mode == "starter"
            else "Empirical Gastronomy & Flavor Trials • Powered by AutoMise"
        )

        return VaultStatus(
            mode=mode,
            cookbook_title=manifest.get("title", default_title),
            cookbook_subtitle=manifest.get("subtitle", default_subtitle),
            cookbook_author=manifest.get("author", "AutoMise"),
            vault_root=os.path.abspath(vault_root),
            recipes_dir=recipes_dir,
            livingkitchen_dir=lk_dir,
            git_url=remote_url,
            github_repo=gh_repo,
            branch=branch or "main",
            commit_sha=sha,
            last_synced=self.last_synced,
            has_github_token=bool(self.github_token),
            staged_notes_count=self.count_staged_notes(lk_dir),
        )

    def ensure_ready(self) -> VaultSyncResult:
        """Ensures the configured cookbook repository is cloned or available locally."""
        vault_root, mode = self.resolve_vault_root()
        if mode == "git" and self.git_url and not os.path.exists(os.path.join(vault_root, ".git")):
            parent = os.path.dirname(os.path.abspath(vault_root))
            os.makedirs(parent, exist_ok=True)
            rc, out, err = self._run_git(
                ["clone", "--branch", self.branch, self.git_url, os.path.abspath(vault_root)],
                cwd=parent,
            )
            if rc != 0:
                return VaultSyncResult(
                    success=False,
                    message=f"Git clone failed: {err or out}",
                )
            self.last_synced = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        status = self.get_status()
        return VaultSyncResult(
            success=True,
            message=f"Vault ready ({status.mode} mode at {status.vault_root})",
            commit_sha=status.commit_sha,
            synced_at=self.last_synced,
        )

    def sync_recipes(self) -> VaultSyncResult:
        """Pulls latest recipe updates from Git remote and flushes any staged field notes to GitHub Issues."""
        vault_root, mode = self.resolve_vault_root()

        if mode == "git" and self.git_url and not os.path.exists(os.path.join(vault_root, ".git")):
            return self.ensure_ready()

        git_dir = os.path.join(vault_root, ".git")
        if os.path.exists(git_dir):
            rc, out, err = self._run_git(["pull", "--rebase", "--autostash"], cwd=vault_root)
            if rc != 0:
                return VaultSyncResult(
                    success=False,
                    message=f"Git pull failed: {err or out}",
                )

        self.last_synced = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        issues_created = self.flush_staged_notes()
        status = self.get_status()
        msg = "Synced latest recipes from Git." if os.path.exists(git_dir) else "Local vault refreshed."
        if issues_created > 0:
            msg += f" Staged {issues_created} field note(s) to GitHub Issues."

        return VaultSyncResult(
            success=True,
            message=msg,
            commit_sha=status.commit_sha,
            synced_at=self.last_synced,
            issues_created=issues_created,
        )

    def configure(self, req: ConfigureVaultRequest) -> VaultStatus:
        cfg = dict(self._persisted_config)
        if req.use_starter:
            cfg["use_starter"] = True
            cfg.pop("git_url", None)
            cfg.pop("local_path", None)
        else:
            cfg["use_starter"] = False
            if req.git_url is not None:
                cfg["git_url"] = req.git_url.strip() or None
            if req.branch is not None:
                cfg["branch"] = req.branch.strip() or "main"
            if req.local_path is not None:
                cfg["local_path"] = req.local_path.strip() or None
            if req.github_repo is not None:
                cfg["github_repo"] = req.github_repo.strip() or None

        if req.github_token is not None and req.github_token.strip():
            cfg["github_token"] = req.github_token.strip()

        self._save_persisted_config(cfg)
        if cfg.get("git_url") and not cfg.get("local_path"):
            self.ensure_ready()
        return self.get_status()

    def create_github_issue_for_note(
        self,
        dish_slug: str,
        note: FieldNoteEntry,
    ) -> Optional[Tuple[int, str]]:
        """
        Stages a FieldNoteEntry as a GitHub Issue on the Cookbook repository.
        Returns (issue_number, issue_html_url) if created, or None if offline / unconfigured.
        """
        status = self.get_status()
        gh_repo = status.github_repo
        token = self.github_token
        if not gh_repo or not token:
            return None

        target_file = note.target_file or f"recipes/{dish_slug}/{note.variant}.md"
        step_label = f"Step {note.step_number}" if note.step_number is not None else "General"
        snippet = note.text.strip().splitlines()[0][:60]
        title = f"[{dish_slug}] ({note.variant}) {step_label}: {snippet}"

        tags_str = ", ".join(f"`{t}`" for t in note.tags) if note.tags else "`general`"
        body_lines = [
            "### Kitchen Field Trial Observation",
            f"- **Dish**: `{dish_slug}`",
            f"- **Target Recipe File**: `{target_file}`",
            f"- **Variant**: `{note.variant}`",
            f"- **Scope**: {step_label}",
            f"- **Tags**: {tags_str}",
            f"- **Trial ID**: `#{note.id}`",
            f"- **Recorded**: {note.timestamp} by {note.author or 'Field Cook'}",
            "",
            "#### Observation & Adjustment Notes",
            f"> {note.text.strip()}",
            "",
            "---",
            f"*Staged automatically by AutoMise Kitchen Companion. Reference `Fixes #<issue>` when updating `{target_file}`.*",
        ]

        labels = ["field-note", f"dish:{dish_slug}", f"variant:{note.variant}"]
        for t in (note.tags or [])[:3]:
            labels.append(f"tag:{t.lower()}")

        payload = json.dumps({
            "title": title,
            "body": "\n".join(body_lines),
            "labels": labels,
        }).encode("utf-8")

        url = f"https://api.github.com/repos/{gh_repo}/issues"
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "AutoMise-Kitchen-Engine/5.0",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status in (200, 201):
                    resp_data = json.loads(resp.read().decode("utf-8"))
                    return int(resp_data["number"]), str(resp_data["html_url"])
        except Exception as e:
            print(f"[CookbookVault] GitHub Issue creation deferred for {dish_slug} #{note.id}: {e}")
        return None

    def flush_staged_notes(
        self,
        dish_slug: Optional[str] = None,
        override_lk_dir: Optional[str] = None,
    ) -> int:
        """
        Scans local field_notes.jsonl files for notes that have not yet been staged to a GitHub Issue,
        creates a GitHub Issue for each, and updates their status to 'issue_created'.
        """
        _, lk_dir = self.resolve_dirs(override_lk_dir=override_lk_dir)
        if not os.path.exists(lk_dir):
            return 0

        slugs = [dish_slug] if dish_slug else os.listdir(lk_dir)
        created_count = 0

        for slug in slugs:
            jsonl_path = os.path.join(lk_dir, slug, "field_notes.jsonl")
            if not os.path.isfile(jsonl_path):
                continue

            updated_entries: List[FieldNoteEntry] = []
            changed = False

            try:
                with open(jsonl_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        entry = FieldNoteEntry(**json.loads(line))
                        if not entry.target_file:
                            entry.target_file = f"recipes/{slug}/{entry.variant}.md"
                        if not entry.issue_number:
                            issue_res = self.create_github_issue_for_note(slug, entry)
                            if issue_res:
                                entry.issue_number, entry.issue_url = issue_res
                                entry.status = "issue_created"
                                created_count += 1
                                changed = True
                        updated_entries.append(entry)

                if changed:
                    with open(jsonl_path, "w", encoding="utf-8") as f:
                        for entry in updated_entries:
                            f.write(json.dumps(entry.model_dump()) + "\n")
            except Exception as e:
                print(f"[CookbookVault] Error flushing notes for {slug}: {e}")

        return created_count


# Singleton vault instance used by API routes
vault = CookbookVault()
