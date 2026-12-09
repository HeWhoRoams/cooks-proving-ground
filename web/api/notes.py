"""
Field Notes Persistence & Pipeline Handler for AutoMise & Cook's Proving Ground.
Manages local trial staging in .livingkitchen/{slug}/field_notes.jsonl and recipes/{slug}/field_notes.md,
and stages notes as GitHub Issues per recipe file via CookbookVault.
"""

import os
import json
import uuid
from datetime import datetime
from typing import List, Optional

from web.api.models import FieldNoteEntry, CreateFieldNoteRequest, FieldNotesResponse
from web.api.vault import vault


def get_field_notes(
    dish_slug: str,
    recipes_dir: str = "recipes",
    livingkitchen_dir: str = ".livingkitchen"
) -> FieldNotesResponse:
    jsonl_path = os.path.join(livingkitchen_dir, dish_slug, "field_notes.jsonl")
    notes: List[FieldNoteEntry] = []

    if os.path.exists(jsonl_path):
        try:
            with open(jsonl_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        data = json.loads(line)
                        entry = FieldNoteEntry(**data)
                        if not entry.target_file:
                            entry.target_file = f"recipes/{dish_slug}/{entry.variant}.md"
                        notes.append(entry)
        except Exception as e:
            print(f"[FieldNotes] Error reading jsonl for {dish_slug}: {e}")

    # Fallback to reading markdown if jsonl doesn't exist but markdown does
    md_path = os.path.join(recipes_dir, dish_slug, "field_notes.md")
    if not notes and os.path.exists(md_path):
        notes = _parse_markdown_field_notes(md_path, dish_slug=dish_slug)

    # Return reverse chronological (newest first)
    notes.sort(key=lambda n: n.timestamp, reverse=True)
    staged_count = sum(1 for n in notes if not n.issue_number)
    return FieldNotesResponse(
        dish_slug=dish_slug,
        count=len(notes),
        staged_count=staged_count,
        notes=notes,
    )


def append_field_note(
    dish_slug: str,
    req: CreateFieldNoteRequest,
    recipes_dir: str = "recipes",
    livingkitchen_dir: str = ".livingkitchen"
) -> FieldNoteEntry:
    dish_dir = os.path.join(recipes_dir, dish_slug)
    lk_dir = os.path.join(livingkitchen_dir, dish_slug)
    os.makedirs(dish_dir, exist_ok=True)
    os.makedirs(lk_dir, exist_ok=True)

    note_id = str(uuid.uuid4())[:8]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    variant = req.variant or "baseline"
    target_file = f"recipes/{dish_slug}/{variant}.md"

    entry = FieldNoteEntry(
        id=note_id,
        timestamp=now_str,
        variant=variant,
        step_number=req.step_number,
        tags=req.tags or [],
        text=req.text.strip(),
        author=req.author or "Field Cook",
        target_file=target_file,
        status="staged",
    )

    # Attempt to stage directly as a GitHub Issue on the Cookbook repository if configured
    if req.create_issue:
        issue_res = vault.create_github_issue_for_note(dish_slug, entry)
        if issue_res:
            entry.issue_number, entry.issue_url = issue_res
            entry.status = "issue_created"

    # 1. Append to machine-readable JSONL staging log in .livingkitchen/
    jsonl_path = os.path.join(lk_dir, "field_notes.jsonl")
    with open(jsonl_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry.model_dump()) + "\n")

    # 2. Append to human-readable Markdown journal in recipes/
    md_path = os.path.join(dish_dir, "field_notes.md")
    is_new = not os.path.exists(md_path) or os.path.getsize(md_path) == 0

    with open(md_path, "a", encoding="utf-8") as f:
        if is_new:
            f.write(f"# Field Notes & Kitchen Trials — {dish_slug}\n\n")
            f.write("> Real-time observations, temperature logs, timing adjustments, and flavor calibrations recorded during live cooks.\n\n")

        step_info = f"Step {entry.step_number}" if entry.step_number is not None else "General Observation"
        tags_str = ", ".join(entry.tags) if entry.tags else "notes"

        f.write(f"## [{entry.timestamp}] Trial #{entry.id} ({entry.variant})\n")
        f.write(f"- **Target File**: `{entry.target_file}`\n")
        f.write(f"- **Scope**: {step_info}\n")
        f.write(f"- **Variant**: `{entry.variant}`\n")
        f.write(f"- **Tags**: `{tags_str}`\n")
        f.write(f"- **Author**: {entry.author}\n")
        if entry.issue_number and entry.issue_url:
            f.write(f"- **GitHub Issue**: [#{entry.issue_number}]({entry.issue_url})\n")
        f.write("\n")
        f.write(f"{entry.text}\n\n")
        f.write("---\n\n")

    return entry


def _parse_markdown_field_notes(md_path: str, dish_slug: str = "") -> List[FieldNoteEntry]:
    """Fallback parser if only markdown file exists."""
    notes: List[FieldNoteEntry] = []
    try:
        with open(md_path, "r", encoding="utf-8") as f:
            content = f.read()

        import re
        sections = content.split("---")
        for sec in sections:
            sec = sec.strip()
            if not sec or not sec.startswith("## ["):
                continue

            header_match = re.search(r"## \[([^\]]+)\] Trial #(\w+)(?: \(([^)]+)\))?", sec)
            if not header_match:
                continue

            ts = header_match.group(1)
            nid = header_match.group(2)
            variant = header_match.group(3) or "baseline"

            step_match = re.search(r"\- \*\*Scope\*\*: (?:Step (\d+)|General)", sec)
            step_num = int(step_match.group(1)) if (step_match and step_match.group(1)) else None

            tags_match = re.search(r"\- \*\*Tags\*\*: `([^`]+)`", sec)
            tags = [t.strip() for t in tags_match.group(1).split(",")] if tags_match else []

            lines = sec.split("\n")
            body_lines = [l for l in lines if not l.startswith("## ") and not l.startswith("- **") and l.strip()]
            body_text = "\n".join(body_lines).strip()

            notes.append(FieldNoteEntry(
                id=nid,
                timestamp=ts,
                variant=variant,
                step_number=step_num,
                tags=tags,
                text=body_text,
                author="Field Cook",
                target_file=f"recipes/{dish_slug}/{variant}.md" if dish_slug else None,
                status="staged",
            ))
    except Exception as e:
        print(f"[FieldNotes] Error parsing markdown {md_path}: {e}")

    return notes
