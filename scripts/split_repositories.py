#!/usr/bin/env python3
"""
Repository Splitter for AutoMise Engine & Cook's Proving Ground Cookbook Vault.
Produces two clean, standalone Git repositories:
  1. AutoMise (Open-Source Engine, Web UI, Compiler Tools, and Starter Demo Cookbook)
  2. cooks-proving-ground (Personal Cookbook Vault with 20 dishes, telemetry & Issue staging)
"""

import argparse
import os
import shutil
import subprocess
from typing import List


ENGINE_FILES = [
    ".gitignore",
    "Dockerfile",
    "docker-compose.yml",
    "GLOSSARY.md",
    "run_kitchen.bat",
    "run_server.py",
]

ENGINE_DIRS = [
    ".github",
    "docs",
    "examples",
    "living_kitchen",
    "scripts",
    "tests",
    "web",
]

COOKBOOK_FILES = [
    "cookbook.yaml",
]

COOKBOOK_DIRS = [
    "recipes",
    ".livingkitchen",
]

AUTOMISE_README = """# AutoMise — Deterministic Culinary Engine & Kitchen Companion

**AutoMise** is an open-source culinary compiler, interactive kitchen companion Web UI, and recipe telemetry engine. It decouples the **kitchen software engine** from your **recipe repository** ("Cookbook Vault").

## Key Features
- **Decoupled Cookbook Vault Architecture**: Point AutoMise at any compliant Git repository or local directory of recipes (`COOKBOOK_GIT_URL` or `COOKBOOK_PATH`).
- **Out-of-the-Box Starter Cookbook**: Boots immediately with `examples/starter_cookbook/` (`Cast-Iron Pan-Seared Ribeye`) if no external vault is configured.
- **Universal Unit Toggle (`Metric` | `Both` | `Imperial`)**: Live dynamic scaling and unit conversion across Ingredient Checklists, Directions, and full-screen Cook Mode.
- **Field Notes → GitHub Issues Pipeline**: Capture hands-free voice or typed cooking notes live on a tablet/phone and stage them directly as GitHub Issues per recipe file (`recipes/<slug>/<variant>.md`).

## Quick Start

```bash
# 1. Run with the built-in Starter Cookbook
python run_server.py --starter

# 2. Point at your own Cookbook Vault Git repository
python run_server.py --cookbook-url https://github.com/HeWhoRoams/cooks-proving-ground.git

# 3. Point at a local Cookbook Vault directory
python run_server.py --cookbook-path ../cooks-proving-ground
```
"""

CPG_README = """# Cook's Proving Ground — Recipe Vault

Personal empirical recipe collection and culinary field trials, structured as an **AutoMise Cookbook Vault**.

## Structure
- `cookbook.yaml` — Cookbook metadata and default unit settings.
- `recipes/<dish_slug>/` — Markdown recipes (`baseline.md`, `weeknight.md`, `keto.md`, `dairyfree.md`, `vegan.md`, `vegetarian.md`, `marriage.md`) and `field_notes.md`.
- `.livingkitchen/<dish_slug>/` — 6-axis sensory `flavor_profile.md`, macro audits, and staged `field_notes.jsonl`.

## Field Notes & Issue Workflow
Live cooking observations recorded in the AutoMise Web UI are staged as **GitHub Issues** on this repository targeting the specific recipe file (e.g., `recipes/seder_brisket/baseline.md`) with labels `field-note`, `dish:<slug>`, and `variant:<name>`. When a recipe is updated to address an observation, reference `Fixes #<issue_number>` in the commit message.
"""


def _ignore_build_artifacts(directory: str, contents: List[str]) -> List[str]:
    ignored = []
    for item in contents:
        if item in ("__pycache__", "node_modules", ".pytest_cache", ".automise", ".venv", "venv"):
            ignored.append(item)
        elif item.endswith(".pyc"):
            ignored.append(item)
    return ignored


def export_cookbook_vault(source_root: str, target_dir: str, init_git: bool = True) -> str:
    os.makedirs(target_dir, exist_ok=True)

    for fname in COOKBOOK_FILES:
        src = os.path.join(source_root, fname)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(target_dir, fname))

    for dname in COOKBOOK_DIRS:
        src = os.path.join(source_root, dname)
        dst = os.path.join(target_dir, dname)
        if os.path.isdir(src):
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=_ignore_build_artifacts)

    with open(os.path.join(target_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(CPG_README)

    with open(os.path.join(target_dir, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("__pycache__/\n*.pyc\n.DS_Store\n")

    if init_git and not os.path.exists(os.path.join(target_dir, ".git")):
        subprocess.run(["git", "init", "-b", "main"], cwd=target_dir, capture_output=True)

    return os.path.abspath(target_dir)


def export_automise_engine(source_root: str, target_dir: str, init_git: bool = True) -> str:
    os.makedirs(target_dir, exist_ok=True)

    for fname in ENGINE_FILES:
        src = os.path.join(source_root, fname)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(target_dir, fname))

    for dname in ENGINE_DIRS:
        src = os.path.join(source_root, dname)
        dst = os.path.join(target_dir, dname)
        if os.path.isdir(src):
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=_ignore_build_artifacts)

    with open(os.path.join(target_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(AUTOMISE_README)

    if init_git and not os.path.exists(os.path.join(target_dir, ".git")):
        subprocess.run(["git", "init", "-b", "main"], cwd=target_dir, capture_output=True)

    return os.path.abspath(target_dir)


def main():
    parser = argparse.ArgumentParser(description="Split repository into AutoMise Engine and Cook's Proving Ground Vault")
    parser.add_argument("--source", default=".", help="Source repository root (default: current directory)")
    parser.add_argument("--engine-out", default=os.path.join("..", "AutoMise"), help="Output directory for AutoMise Engine repo")
    parser.add_argument("--cookbook-out", default=os.path.join("..", "cooks-proving-ground"), help="Output directory for Cook's Proving Ground Cookbook repo")
    parser.add_argument("--no-git", action="store_true", help="Skip git init in exported directories")
    args = parser.parse_args()

    cookbook_path = export_cookbook_vault(args.source, args.cookbook_out, init_git=not args.no_git)
    engine_path = export_automise_engine(args.source, args.engine_out, init_git=not args.no_git)

    print(f"Exported Cookbook Vault : {cookbook_path}")
    print(f"Exported AutoMise Engine: {engine_path}")


if __name__ == "__main__":
    main()
