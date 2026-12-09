"""
Build and write all LivingKitchen recipe files for recipes in RECIPE_REGISTRY.
Generates:
- recipes/{slug}/original.md
- recipes/{slug}/baseline.md
- recipes/{slug}/weeknight.md
- recipes/{slug}/marriage.md
- recipes/{slug}/keto.md
- .livingkitchen/{slug}/flavor_profile.md
"""

import os
import sys
from typing import Dict, List, Any
from scripts.recipe_data import RECIPE_REGISTRY, DishDefinition, RegisteredIngredient, VariantData
from scripts.recipe_intake import DocxExtractor, SeriousEatsSynthesizer

def render_ingredient_table(ingredients: List[RegisteredIngredient]) -> str:
    # Group by section
    sections: Dict[str, List[RegisteredIngredient]] = {}
    for ing in ingredients:
        sec = ing.section or "Main Ingredients"
        if sec not in sections:
            sections[sec] = []
        sections[sec].append(ing)

    lines = []
    for sec, items in sections.items():
        lines.append(f"### {sec}")
        lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
        lines.append("|------------|--------------|----------------|------|")
        for it in items:
            lines.append(f"| {it.name} | {it.qty_metric} | {it.qty_imperial} | {it.unit or ''} |")
        lines.append("")
    return "\n".join(lines)


def render_variant_ingredient_table(sections: Dict[str, List[Dict[str, str]]]) -> str:
    lines = []
    for sec, items in sections.items():
        lines.append(f"### {sec}")
        lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
        lines.append("|------------|--------------|----------------|------|")
        for it in items:
            name = it.get("name", "")
            metric = it.get("qty_metric", "")
            imp = it.get("qty_imperial", "")
            unit = it.get("unit", "")
            lines.append(f"| {name} | {metric} | {imp} | {unit} |")
        lines.append("")
    return "\n".join(lines)


def render_timing_table(timings: List[Dict[str, str]]) -> str:
    lines = ["| Phase | Duration (min) |", "|---|---|"]
    for t in timings:
        phase = t.get("Phase", "")
        dur = t.get("Duration (min)", "")
        lines.append(f"| {phase} | {dur} |")
    return "\n".join(lines)


def render_macros(m: Dict[str, Any]) -> str:
    lines = [
        f"- Calories: {m.get('calories', 0)} kcal",
        f"- Protein: {m.get('protein', 0.0)} g",
        f"- Fat: {m.get('fat', 0.0)} g",
        f"- Carbs: {m.get('carbs', 0.0)} g",
        f"- Net Carbs: {m.get('net_carbs', 0.0)} g",
        f"- Fiber: {m.get('fiber', 0.0)} g",
        f"- Sodium (mg): {m.get('sodium', 0)} mg",
        f"- Serving size (g): {m.get('serving_size', 0)} g"
    ]
    return "\n".join(lines)


def build_dish(dish: DishDefinition, docx_filename: str):
    recipes_dir = os.path.join("recipes", dish.slug)
    lk_dir = os.path.join(".livingkitchen", dish.slug)
    os.makedirs(recipes_dir, exist_ok=True)
    os.makedirs(lk_dir, exist_ok=True)

    # 1. original.md
    docx_path = os.path.join("new_recipes", docx_filename)
    raw_paras = []
    if os.path.exists(docx_path):
        raw_paras = DocxExtractor.extract_paragraphs(docx_path)
    
    orig_path = os.path.join(recipes_dir, "original.md")
    with open(orig_path, "w", encoding="utf-8") as f:
        f.write("---\nname: original\nversion: 1\ntimestamp: T0\ntruth_source: true\n---\n\n")
        f.write(f"# {dish.title}\n\n")
        if raw_paras:
            f.write("\n\n".join(raw_paras) + "\n")
        else:
            f.write(f"{dish.overview}\n")

    # 2. baseline.md
    baseline_path = os.path.join(recipes_dir, "baseline.md")
    b_lines = [
        "---",
        "name: baseline",
        "version: 1",
        "timestamp: T0",
        "source_files:",
        f"  - recipes/{dish.slug}/original.md",
        f"  - .livingkitchen/{dish.slug}/flavor_profile.md",
        "---",
        "",
        f"# {dish.title}",
        "",
        "## Dish Overview",
        dish.overview,
        "",
        "## Why This Recipe Works",
        "\n".join(f"- {w}" for w in dish.why_it_works),
        "",
        "## Ingredient Table",
        render_ingredient_table(dish.ingredients),
        "## Before You Begin",
        "\n".join(f"- {p}" for p in dish.prep_notes),
        "",
        "## Procedure",
        "\n".join(f"{i+1}. {s}" for i, s in enumerate(dish.baseline_steps)),
        "",
        "## Timing & Stages",
        render_timing_table(dish.baseline_timing),
        "",
        "## Nutritional Profile (Per Serving)",
        render_macros(dish.baseline_macros),
        "",
        "## Chef's Notes & Kitchen Science",
        "\n".join(f"- {c}" for c in dish.chefs_notes),
        ""
    ]
    with open(baseline_path, "w", encoding="utf-8") as f:
        f.write("\n".join(b_lines) + "\n")

    # 3. Variants: weeknight, marriage, keto
    for v_name, v_data in dish.variants.items():
        v_path = os.path.join(recipes_dir, f"{v_name}.md")
        v_lines = [
            "---",
            f"name: {v_name}",
            "version: 1",
            "timestamp: T0",
            "source_files:",
            f"  - recipes/{dish.slug}/baseline.md",
            "---",
            "",
            f"# {v_data.title}",
            "",
            "## Dish Overview",
            v_data.overview,
            "",
            "## Why This Recipe Works",
            "\n".join(f"- {w}" for w in v_data.why_it_works),
            "",
            "## Ingredient Table",
            render_variant_ingredient_table(v_data.sections),
            "## Procedure",
            "\n".join(f"{i+1}. {s}" for i, s in enumerate(v_data.steps)),
            "",
            "## Timing & Stages",
            render_timing_table(v_data.timing),
            "",
            "## Nutritional Profile (Per Serving)",
            render_macros(v_data.macros),
            ""
        ]
        with open(v_path, "w", encoding="utf-8") as f:
            f.write("\n".join(v_lines) + "\n")

    # 4. .livingkitchen/{slug}/flavor_profile.md
    from web.api.parser import parse_recipe_markdown
    from web.api.flavor_engine import enrich_flavor_profile
    from web.api.models import FlavorProfile, FlavorAxis

    parsed_base = parse_recipe_markdown(dish.slug, "baseline", baseline_path)
    seed_fp = FlavorProfile(
        cuisine="Coastal American & Test Kitchen Technique",
        occasion="Dinner Party or High-Protein Main",
        servings=dish.servings,
        axes=[FlavorAxis(name=ax["name"], score=float(ax["score"]), anchor=ax.get("anchor", "")) for ax in dish.flavor_axes],
        vector=[float(ax["score"]) for ax in dish.flavor_axes],
    )
    enriched_fp = enrich_flavor_profile(seed_fp, parsed_base, parsed_base) or seed_fp

    lk_path = os.path.join(lk_dir, "flavor_profile.md")
    lk_lines = [
        "---",
        "name: flavor_profile",
        "version: 1",
        "timestamp: T0",
        "source_files:",
        f"  - recipes/{dish.slug}/original.md",
        "---",
        "",
        f"# Flavor Profile — {dish.title}",
        "",
        "version: 1",
        "timestamp: T0",
        "truth_source: true",
        "",
        "## Overview",
        f"- Cuisine Focus: {enriched_fp.cuisine}",
        f"- Occasion: {enriched_fp.occasion}",
        f"- Servings: {dish.servings}",
        "",
        "## Flavor Axes (0–10)",
        "| Axis   | Score | Anchor Ingredient/Technique |",
        "|--------|-------|-----------------------------|"
    ]
    for ax in enriched_fp.axes:
        score_int = int(round(ax.score))
        lk_lines.append(f"| {ax.name:6} | {score_int:5} | {ax.anchor} |")
    scores = [str(int(round(ax.score))) for ax in enriched_fp.axes]
    if enriched_fp.primary_texture:
        lk_lines.extend([
            "",
            "## Texture Goals",
            f"- Primary Texture: {enriched_fp.primary_texture}",
        ])
    if enriched_fp.aroma:
        lk_lines.extend([
            "",
            "## Aroma Cues",
            f"- Aromatic Backbone: {enriched_fp.aroma}",
        ])
    lk_lines.extend([
        "",
        "## Vector Summary",
        f"- `[sweet, sour, bitter, salty, umami, heat] = [{','.join(scores)}]`",
        ""
    ])
    with open(lk_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lk_lines) + "\n")


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    docx_files = {SeriousEatsSynthesizer.slugify(f.replace('.docx', '')): f for f in os.listdir("new_recipes") if f.endswith(".docx")}
    
    print(f"Building {len(RECIPE_REGISTRY)} recipes from RECIPE_REGISTRY...")
    for slug, dish in RECIPE_REGISTRY.items():
        docx_file = docx_files.get(slug, f"{slug}.docx")
        build_dish(dish, docx_file)
        print(f"  ✓ Built recipes/{slug}/ (baseline, weeknight, marriage, keto, original) and .livingkitchen/{slug}/flavor_profile.md")

if __name__ == "__main__":
    main()
