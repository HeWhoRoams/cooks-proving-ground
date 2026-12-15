#!/usr/bin/env python3
"""
Calibrate Flavor Profiles across the Cookbook Vault (scripts/calibrate_flavor_profiles.py)

Inspects every dish in recipes/<slug>/ and .livingkitchen/<slug>/flavor_profile.md:
- Replaces boilerplate anchor strings ("Standardized culinary balance",
  "Systematically derived from ingredient ontology", etc.) with dynamic,
  ingredient- and technique-anchored notes from the dish's baseline recipe.
- Resolves 'TBD' placeholder scores into calibrated 0–10 integer scores while
  combining any bespoke editorial notes with detected ingredient contributors.
- Populates Primary Texture and Aromatic Backbone if missing.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.stdout.reconfigure(encoding="utf-8")

from web.api.flavor_engine import enrich_flavor_profile, is_boilerplate_anchor
from web.api.parser import parse_flavor_profile, parse_recipe_markdown


def render_flavor_profile_md(slug: str, title: str, fp) -> str:
    lines = [
        "---",
        "name: flavor_profile",
        "version: 1",
        "timestamp: T0",
        "source_files:",
        f"  - recipes/{slug}/original.md",
        "---",
        "",
        f"# Flavor Profile — {title}",
        "",
        "version: 1",
        "timestamp: T0",
        "truth_source: true",
        "",
        "## Overview",
        f"- Cuisine Focus: {fp.cuisine}",
        f"- Occasion: {fp.occasion}",
        f"- Servings: {fp.servings}",
        "",
        "## Flavor Axes (0–10)",
        "| Axis   | Score | Anchor Ingredient/Technique |",
        "|--------|-------|-----------------------------|",
    ]
    for ax in fp.axes:
        score_int = int(round(ax.score))
        lines.append(f"| {ax.name:6} | {score_int:5} | {ax.anchor} |")

    if fp.primary_texture:
        lines.extend([
            "",
            "## Texture Goals",
            f"- Primary Texture: {fp.primary_texture}",
        ])

    if fp.aroma:
        lines.extend([
            "",
            "## Aroma Cues",
            f"- Aromatic Backbone: {fp.aroma}",
        ])

    scores = [str(int(round(ax.score))) for ax in fp.axes]
    lines.extend([
        "",
        "## Vector Summary",
        f"- `[sweet, sour, bitter, salty, umami, heat] = [{','.join(scores)}]`",
        "",
    ])
    return "\n".join(lines)


HANDWRITTEN_PROFILES = {"battle_eggs", "lao_burger", "nam_khao"}


def calibrate_all(recipes_dir: str = "recipes", lk_dir: str = ".livingkitchen", force: bool = False) -> int:
    updated = 0
    for slug in sorted(os.listdir(recipes_dir)):
        dish_dir = os.path.join(recipes_dir, slug)
        if not os.path.isdir(dish_dir):
            continue
        if slug in HANDWRITTEN_PROFILES:
            continue

        baseline_path = os.path.join(dish_dir, "baseline.md")
        orig_path = os.path.join(dish_dir, "original.md")
        fp_path = os.path.join(lk_dir, slug, "flavor_profile.md")

        recipe = None
        if os.path.exists(baseline_path):
            recipe = parse_recipe_markdown(slug, "baseline", baseline_path)
        if (not recipe or not recipe.ingredients) and os.path.exists(orig_path):
            recipe = parse_recipe_markdown(slug, "original", orig_path)

        if not recipe:
            continue

        base_fp = parse_flavor_profile(slug, fp_path) if os.path.exists(fp_path) else None

        if base_fp:
            was_auto_generated = force or any(
                is_boilerplate_anchor(ax.anchor)
                or ax.score == 0.0
                or ax.anchor.startswith(("Driven by ", "Subtle note from ", "Restrained sweetness", "Minimal bitterness"))
                for ax in base_fp.axes
            )
            if not was_auto_generated and len(base_fp.axes) == 6:
                continue

            base_fp = None

        enriched = enrich_flavor_profile(base_fp, recipe, recipe)
        if not enriched:
            continue

        os.makedirs(os.path.join(lk_dir, slug), exist_ok=True)
        md_content = render_flavor_profile_md(slug, recipe.title, enriched)
        with open(fp_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        updated += 1
        print(f"  ✓ Calibrated {slug:55} -> {[int(x) for x in enriched.vector]}")

    return updated


if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    count = calibrate_all(force=force_flag)
    print(f"\nCalibrated {count} flavor profile(s).")
