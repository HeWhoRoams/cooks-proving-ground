"""
Deterministic Recipe Prep Synthesizer (web/api/prep_engine.py)

Extracts optional, ahead-of-time prep tasks (knife work & cutting, measuring &
staging portions, and quick pre-cook setup) strictly from a VariantRecipe's
actual ingredients and procedure steps — never inventing ingredients or steps.
"""

import re
from typing import Callable, Dict, List, Optional, Set, Tuple

from web.api.models import IngredientItem, PrepGroup, PrepItem, ProcedureStep, QuantityToken


_SKIP_PRE_PREP_MARKERS = (
    "for pasta water",
    "for blanching water",
    "for parboiling water",
    "for boiling water",
    "for frying",
    "for searing",
    "for initial browning",
)

# Ingredients that already arrive pre-cut or packaged in that form (do not tell cook to slice/shred them)
_ALREADY_PREPPED_STORE_ITEMS = (
    "bagged slaw",
    "thick-cut bacon",
    "standard-cut",
    "sliced roasted turkey",
    "american cheese",
    "toasted sliced almonds",
    "ready-fried",
    "pub-style buns",
    "sub roll",
    "sandwich bread",
    "shredded coconut",
)

_MEASUREMENT_START_RE = re.compile(
    r"^(?:about\s+|approx\.?\s+|scant\s+)?\d",
    re.IGNORECASE,
)

_UNIT_WORD_RE = re.compile(
    r"\b(?:g|kg|mg|ml|l|oz|lb|lbs|cup|cups|tbsp|tsp|tablespoons?|teaspoons?|cloves?|bulbs?|stalks?|slices?|sticks?|cans?|each|whole|head|heads|medium|large|small|sprigs?|leaves?|leaf|rolls?|fillets?|segments?|balls?|sheets?|qt|quarts?|pints?|pinch|dash)\b",
    re.IGNORECASE,
)


def _is_valid_qty(text: str) -> bool:
    s = (text or "").strip()
    if not s:
        return False
    low = s.lower()
    if low in ("tbd", "—", "-", "n/a", "as needed", "to taste", "optional"):
        return False
    if len(s) > 42:
        return False
    return bool(_MEASUREMENT_START_RE.match(s) and _UNIT_WORD_RE.search(s))


_PROPER_NOUN_WORDS = {
    "american": "American",
    "brussels": "Brussels",
    "buffalo": "Buffalo",
    "chinese": "Chinese",
    "colby": "Colby",
    "cotija": "Cotija",
    "crystal": "Crystal",
    "diamond": "Diamond",
    "dijon": "Dijon",
    "fairlife®": "Fairlife®",
    "french": "French",
    "gruyère": "Gruyère",
    "italian": "Italian",
    "jaew": "Jaew",
    "bong": "Bong",
    "marmite": "Marmite",
    "mexican": "Mexican",
    "msg": "MSG",
    "nước": "Nước",
    "mắm": "Mắm",
    "nhĩ": "Nhĩ",
    "old": "Old",
    "bay": "Bay",
    "parmesan": "Parmesan",
    "persian": "Persian",
    "provolone": "Provolone",
    "roma": "Roma",
    "spanish": "Spanish",
    "sriracha": "Sriracha",
    "thai": "Thai",
    "vietnamese": "Vietnamese",
    "worcestershire": "Worcestershire",
}


def _format_ingredient_display(base: str) -> str:
    """Normalizes Title-Case ingredient names into natural lowercase prose while keeping proper nouns capitalized."""
    words = base.split()
    out: List[str] = []
    for w in words:
        low = w.lower()
        # Preserve hyphenated words like "Low-Sodium" -> "low-sodium", "Buffalo-Style" -> "Buffalo-style"
        if "-" in w:
            parts = []
            for part in w.split("-"):
                p_low = part.lower()
                parts.append(_PROPER_NOUN_WORDS.get(p_low, p_low))
            out.append("-".join(parts))
        elif low in _PROPER_NOUN_WORDS:
            out.append(_PROPER_NOUN_WORDS[low])
        else:
            out.append(low)
    return " ".join(out)


def _format_qty_for_prep(item: IngredientItem) -> str:
    """Builds a clean metric (imperial) quantity string suitable for QuantityToken parsing."""
    m = (item.qty_metric or "").strip()
    imp = (item.qty_imperial or "").strip()

    m_ok = _is_valid_qty(m)
    imp_ok = _is_valid_qty(imp)

    # Trim trailing parenthetical prose in metric like "340 g (12 oz), divided into..."
    if m_ok and "," in m:
        m = m.split(",", 1)[0].strip()
    if imp_ok and "," in imp:
        imp = imp.split(",", 1)[0].strip()

    # Strip nested inner parenthetical notes from imperial (e.g. "1 cup (8 oz)" -> "1 cup", "1/2 cup (divided)" -> "1/2 cup")
    if imp_ok and "(" in imp:
        imp = re.sub(r"\s*\([^)]*\)", "", imp).strip()
        imp_ok = _is_valid_qty(imp)

    # Handle already-dual strings like "20 g (0.7 oz)" or "100 g (3.5 oz)"
    if m_ok and "(" in m and ")" in m:
        return m

    if m_ok and imp_ok and imp.lower() != m.lower():
        return f"{m} ({imp})"
    if m_ok:
        return m
    if imp_ok:
        return imp
    return ""


def _clean_base_name(raw_name: str) -> str:
    """Strips parenthetical prep notes and trailing comma prep phrases from an ingredient name."""
    s = re.sub(r"\([^)]*\)", "", raw_name)
    s = re.split(r",\s*", s, maxsplit=1)[0]
    s = re.sub(r"\s+", " ", s).strip(" -:;–—")
    return s


def _normalize_dedup_key(raw_name: str) -> str:
    return _clean_base_name(raw_name).lower()


def _deduplicate_ingredients(ingredients: List[IngredientItem]) -> List[IngredientItem]:
    seen: Set[str] = set()
    result: List[IngredientItem] = []
    for ing in ingredients:
        key = _normalize_dedup_key(ing.name)
        if not key or key in seen:
            continue
        seen.add(key)
        result.append(ing)
    return result


# Ordered knife-work patterns: (regex matching modifier in name/parens/comma, imperative verb builder)
_KNIFE_PATTERNS: List[Tuple[re.Pattern, Callable[[str, str, re.Match], str]]] = [
    (
        re.compile(r"\bribs?\s+removed[,;&\s]+leaves?\s+chopped\b", re.IGNORECASE),
        lambda qty, base, _m: f"Remove ribs and chop {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\btrimmed\s*(?:&|and|,)\s*halved\b", re.IGNORECASE),
        lambda qty, base, _m: f"Trim and halve {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bstemmed\s*(?:&|and|,)\s*seeded\b", re.IGNORECASE),
        lambda qty, base, _m: f"Stem and seed {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bseeded\b", re.IGNORECASE),
        lambda qty, base, _m: f"Stem and seed {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bstemmed\b", re.IGNORECASE),
        lambda qty, base, _m: f"Remove stems from {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bpeeled[,\s]+cubed(?:\s+([^,)]+))?", re.IGNORECASE),
        lambda qty, base, m: (
            f"Peel and cube {qty} {base} ({m.group(1).strip()})."
            if m.group(1)
            else f"Peel and cube {qty} {base}."
        ).replace("  ", " "),
    ),
    (
        re.compile(r"\bquartered\s+lengthwise\b", re.IGNORECASE),
        lambda qty, base, _m: f"Trim and quarter {qty} {base} lengthwise.".replace("  ", " "),
    ),
    (
        re.compile(r"\bcut\s+into\s+([^,)]+)", re.IGNORECASE),
        lambda qty, base, m: f"Cut {qty} {base} into {m.group(1).strip()}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bdiced\s+((?:\d+[\d/\-\s]*|small|medium|large|fine)(?:inch|in|cm|mm|pieces?|cubes?)?[^,)]*)", re.IGNORECASE),
        lambda qty, base, m: f"Dice {qty} {base} ({m.group(1).strip()}).".replace("  ", " "),
    ),
    (
        re.compile(r"\bfinely\s+minced\b", re.IGNORECASE),
        lambda qty, base, _m: f"Finely mince {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bminced\b", re.IGNORECASE),
        lambda qty, base, _m: f"Mince {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bfinely\s+diced\b", re.IGNORECASE),
        lambda qty, base, _m: f"Finely dice {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bdiced\b", re.IGNORECASE),
        lambda qty, base, _m: f"Dice {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bfinely\s+chopped\b", re.IGNORECASE),
        lambda qty, base, _m: f"Finely chop {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bchopped\b", re.IGNORECASE),
        lambda qty, base, _m: f"Chop {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\b(?:very\s+finely|thinly|finely)\s+sliced\b", re.IGNORECASE),
        lambda qty, base, _m: f"Thinly slice {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bsliced\s+thinly(?:\s+or\s+diced)?\b", re.IGNORECASE),
        lambda qty, base, _m: f"Thinly slice {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bjulienned\b", re.IGNORECASE),
        lambda qty, base, _m: f"Julienne {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bfinely\s+grated\b", re.IGNORECASE),
        lambda qty, base, _m: f"Finely grate {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bgrated(?:\s+from\s+block)?\b", re.IGNORECASE),
        lambda qty, base, _m: f"Grate {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bshredded\b", re.IGNORECASE),
        lambda qty, base, _m: f"Shred {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bhalved\b", re.IGNORECASE),
        lambda qty, base, _m: f"Halve {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bcrushed\b|\bsmashed\b", re.IGNORECASE),
        lambda qty, base, _m: f"Crush/smash {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bcrumbled\b", re.IGNORECASE),
        lambda qty, base, _m: f"Crumble {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\btorn(?:\s+into\s+pieces)?\b", re.IGNORECASE),
        lambda qty, base, _m: f"Tear {qty} {base} into bite-size pieces.".replace("  ", " "),
    ),
    (
        re.compile(r"\bhollowed\s+out\b", re.IGNORECASE),
        lambda qty, base, _m: f"Hollow out {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\btrimmed\b", re.IGNORECASE),
        lambda qty, base, _m: f"Trim {qty} {base}.".replace("  ", " "),
    ),
    (
        re.compile(r"\bzest\b", re.IGNORECASE),
        lambda qty, base, _m: f"Grate fresh citrus for {qty} {base}.".replace("  ", " "),
    ),
]


def _extract_knife_work(
    ingredients: List[IngredientItem],
    procedure: List[ProcedureStep],
) -> Tuple[List[str], Set[str]]:
    """Extracts concrete cutting, slicing, grating, and trimming tasks."""
    tasks: List[str] = []
    covered_keys: Set[str] = set()

    for ing in ingredients:
        name_low = ing.name.lower()
        if any(skip in name_low for skip in _ALREADY_PREPPED_STORE_ITEMS):
            continue

        base = _clean_base_name(ing.name)
        if not base:
            continue

        # Look for prep modifiers in parentheticals and commas OUTSIDE parentheticals (never double-scan!)
        modifier_region = ""
        parens = re.findall(r"\(([^)]+)\)", ing.name)
        if parens:
            modifier_region += " " + " ".join(parens)
        outside_parens = re.sub(r"\([^)]*\)", "", ing.name)
        if "," in outside_parens:
            modifier_region += " " + outside_parens.split(",", 1)[1]
        if "zest" in name_low:
            modifier_region += " " + ing.name

        if not modifier_region.strip():
            continue

        qty = _format_qty_for_prep(ing)
        display_base = _format_ingredient_display(base)

        for pattern, formatter in _KNIFE_PATTERNS:
            m = pattern.search(modifier_region)
            if m:
                sentence = formatter(qty, display_base, m)
                sentence = re.sub(r"\s+", " ", sentence).strip()
                sentence = sentence.replace(" .", ".")
                tasks.append(sentence)
                covered_keys.add(_normalize_dedup_key(ing.name))
                break

    # Check if raw cabbage/carrot shredding is in procedure for slaws where table lacks modifiers
    proc_blob = " ".join(s.text.lower() for s in procedure)
    if not tasks and any(w in proc_blob for w in ("shred", "mandoline", "grate the carrot")):
        raw_veg = [
            ing for ing in ingredients
            if any(v in ing.name.lower() for v in ("cabbage", "carrot", "red onion", "scallion"))
            and "bagged" not in ing.name.lower()
        ]
        if raw_veg:
            parts = []
            for ing in raw_veg:
                qty = _format_qty_for_prep(ing)
                base = _clean_base_name(ing.name).lower()
                parts.append(f"{qty} {base}".strip())
                covered_keys.add(_normalize_dedup_key(ing.name))
            tasks.append(f"Shred and slice fresh vegetables ahead: {', '.join(parts)}.")

    return tasks, covered_keys


_SPICE_KEYWORDS = (
    "paprika", "cumin", "coriander", "clove", "star anise", "allspice",
    "five-spice", "nutmeg", "turmeric", "oregano", "mustard powder",
    "garlic powder", "onion powder", "celery seed", "celery salt",
    "old bay", "lemon pepper", "chili powder", "chile powder",
    "red pepper flakes", "chile flakes", "cayenne", "nutritional yeast",
    "black pepper", "msg", "bouillon", "sodium citrate", "baking soda",
    "cornstarch", "xanthan gum", "cowboy butter", "barbecue rub",
)

_LIQUID_SAUCE_KEYWORDS = (
    "vinegar", "lime juice", "lemon juice", "fish sauce", "nước mắm",
    "soy sauce", "tamari", "worcestershire", "dry sherry", "white wine",
    "chicken stock", "chicken broth", "bone broth", "vegetable stock",
    "whole milk", "heavy cream", "heavy whipping cream", "buttermilk",
    "coconut milk", "coconut cream", "maple syrup", "honey", "ketchup",
    "miso", "harissa", "sriracha", "chili-garlic", "chili garlic",
    "sambal", "hot sauce", "mayonnaise", "dijon mustard", "whole-grain mustard",
    "tomato paste", "crushed tomatoes", "black cherry juice", "sesame oil",
    "vodka", "bourbon", "mirin", "hoisin", "red curry paste", "jaew bong",
    "barbecue sauce", "maple glaze", "cranberry sauce", "gravy", "turkey jus",
)

_DRY_BASE_KEYWORDS = (
    "all-purpose flour", "flour", "masa harina", "panko", "bread crumbs",
    "brown sugar", "palm sugar", "granulated sugar", "sugar",
)


def _format_item_chip(ing: IngredientItem) -> str:
    qty = _format_qty_for_prep(ing)
    base = _clean_base_name(ing.name)
    display_base = _format_ingredient_display(base)
    if qty:
        return f"{qty} {display_base}"
    return display_base


def _join_natural(items: List[str]) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def _extract_measure_and_stage(
    ingredients: List[IngredientItem],
    knife_covered: Set[str],
) -> List[str]:
    """Groups spices, sauces/liquids, and dry bases into clean staging tasks."""
    tasks: List[str] = []

    spice_by_sec: Dict[str, List[IngredientItem]] = {}
    liquid_by_sec: Dict[str, List[IngredientItem]] = {}
    dry_bases: List[IngredientItem] = []

    for ing in ingredients:
        name_low = ing.name.lower()
        key = _normalize_dedup_key(ing.name)
        if any(m in name_low for m in _SKIP_PRE_PREP_MARKERS):
            continue
        if "for purge" in name_low or "for drawing moisture" in name_low or "for bean brine" in name_low:
            continue
        if key in knife_covered:
            continue

        sec = ing.section or "Main Ingredients"
        qty = _format_qty_for_prep(ing)

        if any(k in name_low for k in _SPICE_KEYWORDS) or (
            ("kosher salt" in name_low or "fine salt" in name_low) and qty
        ):
            spice_by_sec.setdefault(sec, []).append(ing)
        elif any(k in name_low for k in _LIQUID_SAUCE_KEYWORDS):
            if qty:
                liquid_by_sec.setdefault(sec, []).append(ing)
        elif any(k in name_low for k in _DRY_BASE_KEYWORDS) and "sugar-free" not in name_low:
            if qty:
                dry_bases.append(ing)

    # 1. Dry spice & seasoning bowls
    all_spices = [ing for items in spice_by_sec.values() for ing in items]
    if len(all_spices) >= 2:
        if len(spice_by_sec) > 1 and len(all_spices) > 5:
            for sec, items in spice_by_sec.items():
                if not items:
                    continue
                chips = [_format_item_chip(i) for i in items[:5]]
                label = re.sub(r"\s*\([^)]*\)", "", sec).replace("For the ", "").replace("For ", "").strip()
                tasks.append(f"Pre-measure seasonings ({label}): {_join_natural(chips)}.")
        else:
            chips = [_format_item_chip(i) for i in all_spices[:6]]
            tasks.append(f"Measure dry spices and seasonings into a small prep bowl: {_join_natural(chips)}.")
    elif len(all_spices) == 1 and _format_qty_for_prep(all_spices[0]):
        tasks.append(f"Measure {_format_item_chip(all_spices[0])} into a small prep bowl.")

    # 2. Liquids, sauces, and dressings
    all_liquids = [ing for items in liquid_by_sec.values() for ing in items]
    if len(all_liquids) >= 2:
        if len(liquid_by_sec) > 1 and len(all_liquids) > 5:
            for sec, items in liquid_by_sec.items():
                if len(items) < 2:
                    continue
                chips = [_format_item_chip(i) for i in items[:5]]
                label = re.sub(r"\s*\([^)]*\)", "", sec).replace("For the ", "").replace("For ", "").strip()
                tasks.append(f"Measure liquids and sauces ({label}): {_join_natural(chips)}.")
        else:
            chips = [_format_item_chip(i) for i in all_liquids[:5]]
            tasks.append(f"Measure liquids and sauces ahead: {_join_natural(chips)}.")
    elif len(all_liquids) == 1:
        tasks.append(f"Measure {_format_item_chip(all_liquids[0])} so it is ready to pour.")

    # 3. Weighed dry bases (flour, masa, panko, sugar)
    if dry_bases:
        chips = [_format_item_chip(i) for i in dry_bases[:4]]
        tasks.append(f"Portion dry ingredients: {_join_natural(chips)}.")

    # 4. Fallback for concept/TBD recipes with sauces/condiments that lack numeric amounts yet
    if not tasks:
        tbd_condiments = [
            ing for ing in ingredients
            if any(k in ing.name.lower() for k in _LIQUID_SAUCE_KEYWORDS)
            and _normalize_dedup_key(ing.name) not in knife_covered
        ]
        if tbd_condiments:
            chips = [_format_item_chip(i) for i in tbd_condiments[:4]]
            tasks.append(f"Stage sauces and spreads ahead: {_join_natural(chips)}.")

    return tasks


def _extract_setup_tasks(
    ingredients: List[IngredientItem],
    procedure: List[ProcedureStep],
) -> List[str]:
    """Extracts concrete pre-cook setup tasks grounded in actual ingredients & procedure."""
    tasks: List[str] = []
    proc_blob = " ".join(s.text for s in procedure)
    proc_low = proc_blob.lower()

    # 1. Oven / smoker preheat with exact temperature from procedure
    preheat_m = re.search(
        r"\b(?:preheat|heat)\s+(?:the\s+|your\s+)?(oven|smoker)\s+to\s+([0-9]{2,3}\s*°?\s*[CF](?:\s*\([^)]+\))?)",
        proc_blob,
        re.IGNORECASE,
    )
    if preheat_m:
        appliance = preheat_m.group(1).lower()
        temp = preheat_m.group(2).strip().rstrip(".,;")
        tasks.append(f"Preheat the {appliance} to {temp} before starting.")

    # 2. Draining / cleaning / beating / softening / cubing from ingredients
    for ing in ingredients:
        name_low = ing.name.lower()
        qty = _format_qty_for_prep(ing)
        base = _clean_base_name(ing.name)
        display_base = _format_ingredient_display(base)
        item_ref = f"{qty} {display_base}".strip()

        if "drained" in name_low or "cleaned" in name_low:
            if "crab" in name_low:
                tasks.append(f"Drain and gently pick through {item_ref} to remove any stray shell pieces.")
            else:
                tasks.append(f"Drain {item_ref} thoroughly before cooking.")
        elif "beaten" in name_low and "egg" in name_low:
            tasks.append(f"Beat {item_ref} in a small bowl.")
        elif "softened" in name_low:
            tasks.append(f"Set {item_ref} out ahead of time to soften to room temperature.")
        elif "cold cubes" in name_low or "cut into cubes" in name_low:
            tasks.append(f"Cut {item_ref} into cubes and keep chilled until needed.")

    # 3. Bloom gelatin if recipe uses powdered gelatin
    gelatin_ing = next((i for i in ingredients if "gelatin" in i.name.lower()), None)
    if gelatin_ing:
        qty = _format_qty_for_prep(gelatin_ing)
        if qty:
            tasks.append(f"Sprinkle {qty} unflavored gelatin over cold water in a small bowl to bloom.")
        else:
            tasks.append("Bloom the unflavored gelatin in cold water before cooking.")

    # 4. Pat dry reminder when procedure explicitly calls for drying proteins/sprouts/slaw
    if any(p in proc_low for p in ("pat dry", "pat the", "thoroughly dry", "bone-dry", "salad spinner")):
        if any("sprout" in i.name.lower() for i in ingredients):
            tasks.append("Ensure trimmed Brussels sprouts are completely dry before heating frying oil.")
        elif any("ribeye" in i.name.lower() or "steak" in i.name.lower() for i in ingredients):
            tasks.append("Pat the steak thoroughly dry with paper towels before searing.")
        elif any("cabbage" in i.name.lower() or "slaw" in i.name.lower() for i in ingredients):
            tasks.append("Have a salad spinner or paper towels ready to dry the rinsed vegetables thoroughly.")

    # 5. Chilled rice check (e.g., Nam Khao)
    if any("chilled" in i.name.lower() and "rice" in i.name.lower() for i in ingredients):
        tasks.append("Confirm cooked rice is thoroughly chilled and dry before mixing.")

    # 6. Divide ground meat into portion balls if specified in ingredient text
    for ing in ingredients:
        div_m = re.search(r"divided\s+into\s+([^,.;]+)", f"{ing.name} {ing.qty_metric}", re.IGNORECASE)
        if div_m:
            base = _clean_base_name(ing.name).lower()
            qty = _format_qty_for_prep(ing)
            portion_desc = div_m.group(1).strip()
            tasks.append(f"Portion {qty} {base} into {portion_desc}.".replace("  ", " "))

    return tasks


def build_prep_groups(
    ingredients: List[IngredientItem],
    procedure: List[ProcedureStep],
    tokenize_fn: Callable[[str], Tuple[List[QuantityToken], Optional[int]]],
) -> List[PrepGroup]:
    """
    Deterministically builds up to 3 clean PrepGroup buckets from a recipe's
    actual ingredients and procedure steps.
    """
    deduped = _deduplicate_ingredients(ingredients)
    if not deduped and not procedure:
        return []

    groups: List[PrepGroup] = []

    knife_texts, knife_covered = _extract_knife_work(deduped, procedure)
    if knife_texts:
        items = []
        for idx, txt in enumerate(knife_texts):
            tokens, _ = tokenize_fn(txt)
            items.append(
                PrepItem(
                    id=f"knife_work-{idx}",
                    text=txt,
                    tokens=tokens,
                    category="knife_work",
                    optional=True,
                )
            )
        groups.append(
            PrepGroup(
                id="knife_work",
                title="Knife Work & Cutting",
                subtitle="Chop, slice, grate, and trim before turning on the heat.",
                items=items,
            )
        )

    measure_texts = _extract_measure_and_stage(deduped, knife_covered)
    if measure_texts:
        items = []
        for idx, txt in enumerate(measure_texts):
            tokens, _ = tokenize_fn(txt)
            items.append(
                PrepItem(
                    id=f"measure_stage-{idx}",
                    text=txt,
                    tokens=tokens,
                    category="measure_stage",
                    optional=True,
                )
            )
        groups.append(
            PrepGroup(
                id="measure_stage",
                title="Measure & Stage",
                subtitle="Portion spices, sauces, and dry mixes for smooth cooking.",
                items=items,
            )
        )

    setup_texts = _extract_setup_tasks(deduped, procedure)
    if setup_texts:
        items = []
        for idx, txt in enumerate(setup_texts):
            tokens, _ = tokenize_fn(txt)
            items.append(
                PrepItem(
                    id=f"setup-{idx}",
                    text=txt,
                    tokens=tokens,
                    category="setup",
                    optional=True,
                )
            )
        groups.append(
            PrepGroup(
                id="setup",
                title="Advance Setup",
                subtitle="Quick setup tasks to clear before you start.",
                items=items,
            )
        )

    return groups
