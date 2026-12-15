import os
import re
from typing import Dict, List, Optional, Tuple, Any
import yaml

from web.api.models import (
    DishSummary,
    FlavorAxis,
    FlavorProfile,
    IngredientItem,
    IngredientSection,
    MacroProfile,
    PrepGroup,
    PrepItem,
    ProcedureStep,
    QuantityToken,
    RecipeStatus,
    VariantRecipe,
)
from web.api.prep_engine import build_prep_groups

CANONICAL_RECIPE_STATUSES = ("idea", "prototype", "testing", "proven")

_LEGACY_STATUS_MAP = {
    "tested": "proven",
    "vetted": "proven",
    "verified": "proven",
    "active": "proven",
    "published": "proven",
    "promoted": "proven",
    "in_progress": "testing",
    "in-progress": "testing",
    "iterating": "testing",
    "evaluating": "testing",
    "trial": "testing",
    "experimental": "testing",
    "draft": "prototype",
    "untested": "prototype",
}

# Regex for explicit dual measurements, e.g. "45 g (3 tbsp)", "60 ml (1/4 cup)", "680 g (1.5 lb)"
DUAL_MEASUREMENT_REGEX = re.compile(
    r"(?P<raw_metric>(?P<m_val>\d+(?:\.\d+)?)\s*(?P<m_unit>kg|g|mg|ml|l))\s*\(\s*(?P<raw_imp>(?:(?P<i_whole>\d+)\s+)?(?:(?P<i_num>\d+)/(?P<i_den>\d+)|(?P<i_val>\d+(?:\.\d+)?))\s*(?P<i_unit>cups?|tbsp|tsp|tablespoons?|teaspoons?|quarts?|qt|qts?|lbs?|pounds?|oz|pints?|pt|pts?|sticks?))\s*\)",
    re.IGNORECASE,
)

# Regex to identify physical ingredient measurements (including fractions and mixed fractions) while excluding times and temperatures
MEASUREMENT_REGEX = re.compile(
    r"(?<!/)\b(?:(?P<whole>\d+)\s+)?(?P<num>\d+)/(?P<den>\d+)\s*(?P<frac_unit>cups?|tbsp|tsp|tablespoons?|teaspoons?|quarts?|qt|qts?|lbs?|pounds?|oz|pints?|pt|pts?)\b"
    r"|"
    r"(?<!/)\b(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>kg|g|mg|tbsp|tsp|tablespoons?|teaspoons?|cups?|ml|l|oz|lbs?|pounds?|quarts?|qt|qts?|pints?|pt|pts?|each|cloves?|fillets?|can|cans)\b",
    re.IGNORECASE,
)

DURATION_REGEX = re.compile(
    r"\b(?P<dur>\d+)\s*(?:minutes?|mins?|hours?|hrs?)\b",
    re.IGNORECASE,
)


def parse_frontmatter(content: str) -> Tuple[Dict[str, Any], str]:
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            fm_text = parts[1]
            body_text = parts[2]
            try:
                fm = yaml.safe_load(fm_text) or {}
                if isinstance(fm, dict):
                    return fm, body_text
            except Exception:
                pass
    return {}, content


def resolve_recipe_status(
    frontmatter: Optional[Dict[str, Any]],
    default_status: RecipeStatus = "proven",
) -> RecipeStatus:
    """Normalizes frontmatter status and legacy placeholder/prototype fields into the 4-stage Proving Ground lifecycle."""
    fm = frontmatter or {}
    raw_status = str(fm.get("status") or "").strip().lower()
    raw_stage = str(fm.get("recipe_stage") or "").strip().lower()

    if raw_status in CANONICAL_RECIPE_STATUSES:
        return raw_status  # type: ignore[return-value]

    if raw_status in _LEGACY_STATUS_MAP:
        return _LEGACY_STATUS_MAP[raw_status]  # type: ignore[return-value]

    if raw_status in ("placeholder", "backlog", "concept", "inspiration"):
        if "prototype" in raw_stage:
            return "prototype"
        return "idea"

    if "prototype" in raw_stage:
        return "prototype"

    return default_status


def read_recipe_frontmatter(filepath: str) -> Dict[str, Any]:
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        raw_content = f.read()
    fm, _ = parse_frontmatter(raw_content)
    return fm


def update_recipe_status_frontmatter(filepath: str, new_status: RecipeStatus) -> RecipeStatus:
    """Surgically updates or inserts `status: <new_status>` in a recipe Markdown file while preserving formatting and line endings."""
    if new_status not in CANONICAL_RECIPE_STATUSES:
        raise ValueError(f"Invalid recipe status: {new_status}")

    with open(filepath, "r", encoding="utf-8", newline="") as f:
        raw_content = f.read()

    newline = "\r\n" if "\r\n" in raw_content else "\n"
    lines = raw_content.splitlines(keepends=False)

    if lines and lines[0].strip() == "---":
        close_idx = None
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                close_idx = idx
                break

        if close_idx is not None:
            status_idx = None
            insert_after_idx = close_idx - 1
            for idx in range(1, close_idx):
                stripped = lines[idx].strip()
                if re.match(r"^status\s*:", stripped, re.IGNORECASE):
                    status_idx = idx
                    break
                if re.match(r"^(timestamp|version)\s*:", stripped, re.IGNORECASE):
                    insert_after_idx = idx

            if status_idx is not None:
                lines[status_idx] = f"status: {new_status}"
            else:
                lines.insert(insert_after_idx + 1, f"status: {new_status}")

            trailing_nl = newline if raw_content.endswith(("\n", "\r\n")) else ""
            updated = newline.join(lines) + trailing_nl
            with open(filepath, "w", encoding="utf-8", newline="") as f:
                f.write(updated)
            return new_status

    header = f"---{newline}status: {new_status}{newline}---{newline}{newline}"
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        f.write(header + raw_content)
    return new_status


def tokenize_step_text(text: str) -> Tuple[List[QuantityToken], Optional[int]]:
    tokens_with_pos = []
    dual_spans = []

    # 1. Match explicit dual measurements first, capturing both metric & imperial
    for match in DUAL_MEASUREMENT_REGEX.finditer(text):
        try:
            m_val = float(match.group("m_val"))
            m_unit = match.group("m_unit")

            i_unit = match.group("i_unit")
            if match.group("i_num") and match.group("i_den"):
                i_whole = float(match.group("i_whole")) if match.group("i_whole") else 0.0
                i_val = i_whole + (float(match.group("i_num")) / float(match.group("i_den")))
            else:
                i_val = float(match.group("i_val"))

            t = QuantityToken(
                raw_match=match.group(0),
                base_value=m_val,
                unit=m_unit,
                metric_val=m_val,
                metric_unit=m_unit,
                imperial_val=i_val,
                imperial_unit=i_unit,
                is_dual=True,
            )
            tokens_with_pos.append((match.start(), t))
            dual_spans.append((match.start(), match.end()))
        except (ValueError, ZeroDivisionError):
            continue

    # 2. Match single measurements outside any dual span
    for match in MEASUREMENT_REGEX.finditer(text):
        start, end = match.start(), match.end()
        if any(ds <= start and end <= de for ds, de in dual_spans):
            continue

        if match.group("num") and match.group("den"):
            try:
                num = float(match.group("num"))
                den = float(match.group("den"))
                whole = float(match.group("whole")) if match.group("whole") else 0.0
                val = whole + (num / den)
                unit_str = match.group("frac_unit")
                tokens_with_pos.append((start, QuantityToken(
                    raw_match=match.group(0),
                    base_value=val,
                    unit=unit_str,
                    imperial_val=val,
                    imperial_unit=unit_str,
                    is_dual=False,
                )))
            except (ValueError, ZeroDivisionError):
                continue
        else:
            val_str = match.group("val")
            unit_str = match.group("unit")
            try:
                val = float(val_str)
                is_metric = unit_str.lower() in ("g", "kg", "mg", "ml", "l")
                tokens_with_pos.append((start, QuantityToken(
                    raw_match=match.group(0),
                    base_value=val,
                    unit=unit_str,
                    metric_val=val if is_metric else None,
                    metric_unit=unit_str if is_metric else None,
                    imperial_val=val if not is_metric else None,
                    imperial_unit=unit_str if not is_metric else None,
                    is_dual=False,
                )))
            except ValueError:
                continue

    tokens_with_pos.sort(key=lambda x: x[0])
    tokens = [t[1] for t in tokens_with_pos]

    dur_match = DURATION_REGEX.search(text)
    duration = None
    if dur_match:
        try:
            dur_val = int(dur_match.group("dur"))
            unit_low = dur_match.group(0).lower()
            if "hour" in unit_low or "hr" in unit_low:
                dur_val *= 60
            duration = dur_val
        except ValueError:
            pass

    return tokens, duration


def is_table_separator_line(line_str: str) -> bool:
    stripped = line_str.replace("|", "").replace("-", "").replace(":", "").strip()
    return stripped == ""


def parse_ingredient_line(line: str, section: str = "Main Ingredients") -> Optional[IngredientItem]:
    line = line.strip()
    if not line:
        return None

    if line.startswith(("-", "*", "+")):
        line = line.lstrip("-*+ ").strip()

    parts = re.split(r"\s+[—\-–]\s+", line, maxsplit=1)
    name = parts[0]
    metric_str = ""
    imperial_str = ""
    unit_str = ""

    gram_match = re.search(r"(\d+(?:\.\d+)?)\s*g\b", line, re.IGNORECASE)
    kg_match = re.search(r"(\d+(?:\.\d+)?)\s*kg\b", line, re.IGNORECASE)

    grams = None
    if gram_match:
        grams = float(gram_match.group(1))
        metric_str = f"{grams} g"
    elif kg_match:
        grams = float(kg_match.group(1)) * 1000.0
        metric_str = f"{kg_match.group(1)} kg"

    clean_name = re.sub(r"\([A-Z0-9\-\/]+\)", "", name)
    clean_name = re.sub(r"^\s*[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|tbsp|tsp|cup|cups|each|oz|lb|ml|l)\b", "", clean_name, flags=re.IGNORECASE)
    clean_name = clean_name.strip(" -:;,")

    return IngredientItem(
        name=clean_name or name,
        qty_metric=metric_str,
        qty_imperial=imperial_str,
        unit=unit_str,
        grams=grams,
        original_text=line,
        section=section,
    )


def parse_macro_block(section_text: str) -> Optional[MacroProfile]:
    if not section_text:
        return None

    cal_m = re.search(r"Calories:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    prot_m = re.search(r"Protein.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    fat_m = re.search(r"Fat.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    carb_m = re.search(r"Carbohydrates.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    net_m = re.search(r"Net Carbs.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    fib_m = re.search(r"Fiber.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    sod_m = re.search(r"Sodium.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)
    sz_m = re.search(r"Serving size.*?:\s*([0-9,\.]+)", section_text, re.IGNORECASE)

    def clean_float(m):
        if not m:
            return 0.0
        return float(m.group(1).replace(",", ""))

    return MacroProfile(
        calories=clean_float(cal_m),
        protein=clean_float(prot_m),
        fat=clean_float(fat_m),
        carbs=clean_float(carb_m),
        net_carbs=clean_float(net_m),
        fiber=clean_float(fib_m),
        sodium=clean_float(sod_m),
        serving_size_g=clean_float(sz_m) if sz_m else None,
    )


def categorize_ingredient(name: str) -> str:
    n = name.lower()
    if any(k in n for k in ["rib", "beef", "pork", "chicken", "meat", "tallow", "bone"]):
        return "Meat & Proteins"
    elif any(k in n for k in ["chile", "chili", "pepper", "jalape"]):
        return "Chiles & Aromatics"
    elif any(k in n for k in ["onion", "garlic", "shallot"]):
        return "Aromatics & Umami Base"
    elif any(k in n for k in ["cumin", "coriander", "clove", "anise", "oregano", "bay", "salt"]):
        return "Spices & Seasonings"
    elif any(k in n for k in ["paste", "soy", "marmite", "anchov", "chocolate", "coffee", "cacao"]):
        return "Aromatics & Umami Base"
    elif any(k in n for k in ["bean"]):
        return "Beans & Legumes"
    elif any(k in n for k in ["oil", "broth", "water", "vinegar", "sugar", "sauce", "vodka", "bourbon"]):
        return "Liquids & Finishing"
    return "Main Ingredients"


def _infer_prep_category(group_title: str) -> str:
    low = group_title.lower()
    if any(w in low for w in ("knife", "cut", "chop", "slice", "grate")):
        return "knife_work"
    if any(w in low for w in ("measure", "stage", "portion", "spice", "sauce", "liquid")):
        return "measure_stage"
    if any(w in low for w in ("setup", "advance", "ahead", "equipment", "preheat")):
        return "setup"
    return "prep"


def parse_prep_section(section_text: str) -> List[PrepGroup]:
    """Parses an explicit ## Prep Markdown section (with optional ### subsections) into PrepGroup list."""
    groups_map: Dict[str, List[str]] = {}
    current_title = "Ahead-of-Time Prep"

    for raw_line in section_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("###"):
            current_title = line.lstrip("#").strip() or "Ahead-of-Time Prep"
            continue
        if line.startswith(("-", "*", "+")):
            item_text = line.lstrip("-*+ ").strip()
        else:
            num_m = re.match(r"^\d+[\.\)]\s+(.*)$", line)
            item_text = num_m.group(1).strip() if num_m else ""
        if item_text:
            groups_map.setdefault(current_title, []).append(item_text)

    groups: List[PrepGroup] = []
    for g_idx, (title, raw_items) in enumerate(groups_map.items()):
        slug_id = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_") or f"prep_{g_idx}"
        category = _infer_prep_category(title)
        items: List[PrepItem] = []
        for i_idx, text in enumerate(raw_items):
            tokens, _ = tokenize_step_text(text)
            items.append(
                PrepItem(
                    id=f"{slug_id}-{i_idx}",
                    text=text,
                    tokens=tokens,
                    category=category,
                    optional=True,
                )
            )
        groups.append(
            PrepGroup(
                id=slug_id,
                title=title,
                items=items,
            )
        )
    return groups


def parse_recipe_markdown(
    dish_slug: str,
    variant_name: str,
    filepath: str,
    fallback_status: RecipeStatus = "proven",
) -> VariantRecipe:
    with open(filepath, "r", encoding="utf-8") as f:
        raw_content = f.read()

    fm, body = parse_frontmatter(raw_content)
    status = resolve_recipe_status(fm, default_status=fallback_status)
    recipe_stage = str(fm.get("recipe_stage")).strip() if fm.get("recipe_stage") else None

    title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else f"{dish_slug} ({variant_name})"

    # Split into H2 sections
    sections: Dict[str, str] = {}
    current_sec = "header"
    for line in body.splitlines():
        h2_match = re.match(r"^##\s+(.+)$", line)
        if h2_match:
            current_sec = h2_match.group(1).strip().lower()
            sections[current_sec] = ""
        else:
            sections[current_sec] = sections.get(current_sec, "") + line + "\n"

    overview_text = sections.get("dish overview", sections.get("overview", "")).strip()

    servings = fm.get("servings", 8)
    servings_match = re.search(r"Serves\s+(\d+)", overview_text, re.IGNORECASE)
    if servings_match:
        servings = int(servings_match.group(1))

    # Ingredients & Sections
    ingredients: List[IngredientItem] = []
    sections_map: Dict[str, List[IngredientItem]] = {}
    current_sub_sec = "Main Ingredients"

    ing_key = None
    for k in sections.keys():
        if "ingredient" in k:
            ing_key = k
            break

    if ing_key:
        ing_text = sections[ing_key]
        for line in ing_text.splitlines():
            line_str = line.strip()
            if not line_str or line_str.startswith("(") or line_str.startswith("See "):
                continue

            # Check for H3 subheadings like "### For the Beef & Sear"
            if line_str.startswith("###"):
                current_sub_sec = line_str.lstrip("#").strip()
                continue

            # Systematically filter out separator rows like |---|---| or |:---|:---|
            if is_table_separator_line(line_str):
                continue

            if line_str.startswith("|"):
                cols = [c.strip() for c in line_str.split("|") if c.strip()]
                if not cols:
                    continue
                # Systematically filter out separator cells or headers
                if is_table_separator_line(cols[0]) or set(cols[0]).issubset({"-", ":"}):
                    continue
                if cols[0].lower() in ("ingredient", "item", "name"):
                    continue

                name = cols[0]
                qty_metric = cols[1] if len(cols) > 1 else ""
                qty_imperial = cols[2] if len(cols) > 2 else ""
                unit = cols[3] if len(cols) > 3 else ""

                grams = None
                gm = re.search(r"(\d+(?:\.\d+)?)\s*g\b", qty_metric, re.IGNORECASE)
                kgm = re.search(r"(\d+(?:\.\d+)?)\s*kg\b", qty_metric, re.IGNORECASE)
                if gm:
                    grams = float(gm.group(1))
                elif kgm:
                    grams = float(kgm.group(1)) * 1000.0

                item = IngredientItem(
                    name=name,
                    qty_metric=qty_metric,
                    qty_imperial=qty_imperial,
                    unit=unit,
                    grams=grams,
                    original_text=line_str,
                    section=current_sub_sec,
                )
                ingredients.append(item)
                sections_map.setdefault(current_sub_sec, []).append(item)

            elif line_str.startswith(("-", "*", "+")):
                parsed_item = parse_ingredient_line(line_str, section=current_sub_sec)
                if parsed_item and not is_table_separator_line(parsed_item.name):
                    ingredients.append(parsed_item)
                    sections_map.setdefault(current_sub_sec, []).append(parsed_item)

    # If only one default section exists and has multiple items, auto-categorize logically
    if len(sections_map) <= 1 and len(ingredients) > 4:
        categorized_map: Dict[str, List[IngredientItem]] = {}
        for item in ingredients:
            cat = categorize_ingredient(item.name)
            item.section = cat
            categorized_map.setdefault(cat, []).append(item)
        sections_map = categorized_map

    ingredient_sections = [
        IngredientSection(title=title, items=items)
        for title, items in sections_map.items()
    ]

    # Mise en place
    why_it_works = []
    for k in sections.keys():
        if "why" in k and "work" in k:
            for l in sections[k].splitlines():
                l_str = l.strip().lstrip("-*+ ").strip()
                if l_str:
                    why_it_works.append(l_str)

    chefs_notes = []
    for k in sections.keys():
        if "chef" in k or "cook's note" in k or "tips" in k:
            for l in sections[k].splitlines():
                l_str = l.strip().lstrip("-*+ ").strip()
                if l_str:
                    chefs_notes.append(l_str)

    # Mise en place / Before You Begin (explicitly excluding dedicated ## Prep sections)
    mise_en_place = []
    explicit_prep_text = ""
    for k in sections.keys():
        if k in ("prep", "make-ahead prep", "prep ahead", "ahead-of-time prep", "optional prep") or k.startswith("prep "):
            explicit_prep_text += "\n" + sections[k]
        elif "mise" in k or "before you begin" in k:
            for l in sections[k].splitlines():
                l_str = l.strip().lstrip("-*+ ").strip()
                if l_str:
                    mise_en_place.append(l_str)

    # Procedure
    procedure: List[ProcedureStep] = []
    proc_key = None
    for k in sections.keys():
        if "procedure" in k or "workflow" in k or "method" in k or "direction" in k:
            proc_key = k
            break

    if proc_key:
        step_re = re.compile(r"^\s*(\d+)[\.\)]\s+(.*)$")
        for line in sections[proc_key].splitlines():
            m = step_re.match(line)
            if m:
                step_num = int(m.group(1))
                step_text = m.group(2).strip()
                tokens, duration = tokenize_step_text(step_text)
                procedure.append(
                    ProcedureStep(
                        step_number=step_num,
                        text=step_text,
                        tokens=tokens,
                        duration_minutes=duration,
                    )
                )

    # Timing
    timing: Dict[str, str] = {}
    for k in sections.keys():
        if "timing" in k:
            for l in sections[k].splitlines():
                if l.startswith("|") and not is_table_separator_line(l):
                    cols = [c.strip() for c in l.split("|") if c.strip()]
                    if len(cols) >= 2 and cols[0].lower() not in ("phase", "step"):
                        timing[cols[0]] = cols[1]

    # Macros
    macros = None
    macro_key = None
    for k in sections.keys():
        if "macro" in k:
            macro_key = k
            break
    if macro_key:
        macros = parse_macro_block(sections[macro_key])

    # Prep groups (authored ## Prep section wins; deterministic extractor fills in otherwise)
    prep_groups: List[PrepGroup] = []
    prep_source = "none"
    if explicit_prep_text.strip():
        prep_groups = parse_prep_section(explicit_prep_text)
        if prep_groups:
            prep_source = "authored"
    if not prep_groups:
        prep_groups = build_prep_groups(ingredients, procedure, tokenize_step_text)
        if prep_groups:
            prep_source = "generated"

    return VariantRecipe(
        dish_slug=dish_slug,
        variant_name=variant_name,
        version=fm.get("version", 1),
        status=status,
        recipe_stage=recipe_stage,
        title=title,
        overview=overview_text,
        default_servings=servings,
        why_it_works=why_it_works,
        ingredient_sections=ingredient_sections,
        ingredients=ingredients,
        mise_en_place=mise_en_place,
        prep_groups=prep_groups,
        prep_source=prep_source,
        procedure=procedure,
        timing=timing,
        chefs_notes=chefs_notes,
        macros=macros,
    )


def parse_flavor_profile(dish_slug: str, filepath: str) -> Optional[FlavorProfile]:
    if not os.path.exists(filepath):
        return None

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    axes: List[FlavorAxis] = []
    for line in content.splitlines():
        if is_table_separator_line(line):
            continue
        if line.startswith("|"):
            cols = [c.strip() for c in line.split("|") if c.strip()]
            if len(cols) >= 2 and cols[0].lower() not in ("axis", "name") and not is_table_separator_line(cols[0]):
                name = cols[0]
                anchor = cols[2] if len(cols) > 2 else ""
                try:
                    score = float(cols[1])
                except ValueError:
                    # Keep TBD or placeholder rows with score=0.0 so flavor_engine can synthesize them
                    score = 0.0
                axes.append(FlavorAxis(name=name, score=score, anchor=anchor))

    vector_match = re.search(r"=\s*\[([0-9,\s\.]+)\]", content)
    vector = []
    if vector_match:
        vector = [float(x.strip()) for x in vector_match.group(1).split(",") if x.strip()]
    elif axes:
        vector = [a.score for a in axes]

    texture_m = re.search(r"Primary Texture:\s*([^\n]+)", content, re.IGNORECASE)
    aroma_m = re.search(r"Aromatic Backbone:\s*([^\n]+)", content, re.IGNORECASE)

    primary_texture = texture_m.group(1).strip() if texture_m else ""
    aroma = aroma_m.group(1).strip() if aroma_m else ""

    if not primary_texture:
        tex_sec = re.search(r"##\s+Texture Goals\s*\n+(?:[-*]\s*)([^\n]+)", content, re.IGNORECASE)
        if tex_sec:
            primary_texture = tex_sec.group(1).strip()

    if not aroma:
        aroma_sec = re.search(r"##\s+Aroma Cues\s*\n+(?:[-*]\s*)([^\n]+)", content, re.IGNORECASE)
        if aroma_sec:
            aroma = aroma_sec.group(1).strip()

    cuisine_m = re.search(r"Cuisine(?:\s+Focus)?:\s*([^\n\.]+)", content, re.IGNORECASE)
    occasion_m = re.search(r"Occasion:\s*([^\n\.]+)", content, re.IGNORECASE)
    servings_m = re.search(r"Servings:\s*(\d+)", content, re.IGNORECASE)

    cuisine = cuisine_m.group(1).strip() if cuisine_m else "Home Kitchen"
    occasion = occasion_m.group(1).strip() if occasion_m else "Everyday"
    servings = int(servings_m.group(1)) if servings_m else 8

    return FlavorProfile(
        cuisine=cuisine,
        occasion=occasion,
        servings=servings,
        axes=axes,
        vector=vector,
        primary_texture=primary_texture,
        aroma=aroma,
    )


def list_dishes(recipes_dir: str = "recipes", livingkitchen_dir: str = ".livingkitchen") -> List[DishSummary]:
    dishes = []
    if not os.path.exists(recipes_dir):
        return dishes

    variant_order = ["baseline", "weeknight", "marriage", "keto", "dairyfree", "vegetarian", "vegan"]
    for entry in os.scandir(recipes_dir):
        if entry.is_dir():
            slug = entry.name
            found_variants = []
            for f in os.scandir(entry.path):
                if f.name.endswith(".md"):
                    var_name = f.name[:-3]
                    if var_name in ("field_notes", "original"):
                        continue
                    found_variants.append(var_name)

            variants = sorted(
                found_variants,
                key=lambda v: variant_order.index(v) if v in variant_order else 99,
            )

            title = slug.replace("_", " ").title()
            baseline_path = os.path.join(entry.path, "baseline.md")
            category = "Mains"
            active_time = "30 mins"
            total_time = "1 hr"
            calories = None
            why_highlight = ""

            s_lower = slug.lower()
            if "sauce" in s_lower:
                category = "Sauces & Condiments"
            elif any(k in s_lower for k in ["soup", "stew", "braise", "bisque"]) or s_lower.startswith("chili_de_"):
                category = "Soups, Stews & Braises"
            elif any(k in s_lower for k in ["crab", "seafood", "fish"]):
                category = "Seafood & Coastal"
            elif any(k in s_lower for k in ["bun_thit_nuong", "noodle", "vermicelli", "nam_khao"]):
                category = "Noodles & Southeast Asian"
            elif any(k in s_lower for k in ["slaw", "salad", "bean", "carrot", "sprout", "collard", "potato", "fauxtato"]):
                category = "Vegetables & Sides"
            elif any(k in s_lower for k in ["beef", "steak", "brisket", "meatloaf", "cheesesteak", "burger", "battle_eggs"]):
                category = "Beef & Hearty Roasts"

            status: RecipeStatus = "idea"
            recipe_stage: Optional[str] = None
            if os.path.exists(baseline_path):
                baseline_fm = read_recipe_frontmatter(baseline_path)
                if baseline_fm.get("category"):
                    category = str(baseline_fm["category"]).strip()
                recipe = parse_recipe_markdown(slug, "baseline", baseline_path)
                title = recipe.title
                servings = recipe.default_servings
                desc = recipe.overview
                status = recipe.status
                recipe_stage = recipe.recipe_stage
                if recipe.macros and recipe.macros.calories:
                    calories = int(recipe.macros.calories)
                if recipe.why_it_works:
                    why_highlight = recipe.why_it_works[0]
                if recipe.timing:
                    for phase_k, phase_v in recipe.timing.items():
                        if "total" in phase_k.lower():
                            total_time = phase_v
                        elif "cook" in phase_k.lower() or "active" in phase_k.lower() or "sear" in phase_k.lower():
                            active_time = phase_v
                if not active_time and "chili" in s_lower:
                    active_time = "45 mins"
                    total_time = "3 hrs 30 mins"
                elif not active_time and "egg" in s_lower:
                    active_time = "25 mins"
                    total_time = "65 mins"
                elif not active_time and "crab" in s_lower:
                    active_time = "10 mins"
                    total_time = "45 mins"
            else:
                servings = 8
                desc = ""

            variant_statuses: Dict[str, RecipeStatus] = {}
            for var_name in variants:
                if var_name == "baseline":
                    variant_statuses[var_name] = status
                else:
                    var_path = os.path.join(entry.path, f"{var_name}.md")
                    var_fm = read_recipe_frontmatter(var_path)
                    variant_statuses[var_name] = resolve_recipe_status(var_fm, default_status=status)

            fp_path = os.path.join(livingkitchen_dir, slug, "flavor_profile.md")
            has_fp = os.path.exists(fp_path)

            dishes.append(
                DishSummary(
                    slug=slug,
                    title=title,
                    description=desc,
                    category=category,
                    status=status,
                    recipe_stage=recipe_stage,
                    variant_statuses=variant_statuses,
                    default_servings=servings,
                    active_time=active_time,
                    total_time=total_time,
                    calories=calories,
                    why_it_works_highlight=why_highlight,
                    available_variants=sorted(variants),
                    has_flavor_profile=has_fp,
                )
            )

    return dishes
