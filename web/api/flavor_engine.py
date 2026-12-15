"""
Dynamic Flavor & Anchor Synthesizer Engine (web/api/flavor_engine.py)

Analyzes a VariantRecipe's actual ingredients and cooking procedure to:
1. Detect real cooking context (raw/cold vs. sautéed/roasted/seared/smoked/charred)
   so dishes never receive hallucinated cooking methods or nonexistent ingredients.
2. Deduplicate repeated ingredients across comparison tables, exclude rinsed/drained
   purge/brine/blanching/parboiling liquids, and downweight optional garnishes.
3. Match at most one rule per ingredient line per axis using strict word boundaries
   (e.g. 'ancho' never matches 'anchovy', 'butter' never matches 'peanut butter' or
   'butter lettuce', 'sugar-free pickles' never matches sweetener).
4. Compute realistic 0–10 diminishing-returns scores and plain-English culinary notes.
"""

from dataclasses import dataclass
import re
from typing import Dict, List, Optional, Tuple
from web.api.models import FlavorAxis, FlavorProfile, IngredientItem, VariantRecipe

BOILERPLATE_ANCHORS = {
    "",
    "tbd",
    "standardized culinary balance",
    "systematically derived from ingredient ontology",
    "placeholder profile for later iteration",
}

CANONICAL_AXES = ["Sweet", "Tang", "Bitter", "Savory", "Umami", "Heat"]

AXIS_ALIASES = {
    "sweet": "Sweet",
    "sweetness": "Sweet",
    "tang": "Tang",
    "sour": "Tang",
    "acid": "Tang",
    "acidity": "Tang",
    "bitter": "Bitter",
    "bitterness": "Bitter",
    "char": "Bitter",
    "savory": "Savory",
    "salty": "Savory",
    "salt": "Savory",
    "richness": "Savory",
    "umami": "Umami",
    "heat": "Heat",
    "spice": "Heat",
    "spicy": "Heat",
}


@dataclass(frozen=True)
class CookingContext:
    is_raw_cold: bool
    has_caramelization: bool
    has_roasting: bool
    has_smoke: bool
    has_toasted_spices: bool
    has_searing_fond: bool
    has_char_blister: bool


def _kw_matches(kw: str, text: str) -> bool:
    """Matches keyword on word boundaries so 'ancho' never matches 'anchovy'."""
    pattern = r"\b" + re.escape(kw) + r"(?:s|es)?\b"
    return bool(re.search(pattern, text, re.IGNORECASE))


def _is_dairy_butter(n: str) -> bool:
    """Returns True for actual dairy butter, excluding peanut/nut butter and butter lettuce."""
    if any(excl in n for excl in ("peanut butter", "almond butter", "cashew butter", "butter lettuce", "buttermilk", "cowboy butter")):
        return False
    return _kw_matches("butter", n)


def _is_fresh_garlic(n: str) -> bool:
    """Returns True for actual fresh/minced garlic, excluding garlic powder and chili-garlic paste/sauce."""
    if any(excl in n for excl in ("garlic powder", "chili-garlic", "chili garlic")):
        return False
    return _kw_matches("garlic", n)


def _is_cooking_onion(n: str) -> bool:
    """Returns True for whole/diced onions or shallots, excluding powders, rolls, pickled, and scallions."""
    if any(excl in n for excl in ("powder", "roll", "pickled", "scallion", "green onion")):
        return False
    return any(_kw_matches(k, n) for k in ("yellow onion", "sweet onion", "white onion", "red onion", "onion", "shallot"))


def _detect_cooking_context(ingredients: List[IngredientItem], procedure_text: str) -> CookingContext:
    proc = procedure_text.lower()
    ing_names = [i.name.lower() for i in ingredients]
    ing_blob = " | ".join(ing_names)

    heat_verbs = (
        "heat ", "preheat", "cook", "sear", "sauté", "saute", "roast", "bake",
        "broil", "boil", "simmer", "braise", "fry", "deep-fry", "grill", "smoker",
        "melt", "skillet", "dutch oven", "oven", "griddle", "air fry",
        "pressure cook", "sous vide", "blanch", "parboil",
    )
    is_raw_cold = not any(v in proc for v in heat_verbs)

    has_caramelization = (not is_raw_cold) and any(
        w in proc for w in ("carameliz", "sauté", "saute", "sweat", "roast", "braise", "brown", "sear", "soften")
    )

    has_roasting = (not is_raw_cold) and any(
        w in proc for w in ("roast ", "roasted", "roasting", "sheet pan")
    )

    # Only flag smoke when real smoking occurs or actual smoked meats/cheeses/stems are used.
    # Never trigger on 'smoking hot skillet' or ground 'smoked paprika'.
    smoked_ingredients = (
        "smoked bacon", "bacon", "smoked ham", "ham hock", "smoked turkey",
        "smoked gouda", "smoked stems", "liquid smoke", "hardwood",
    )
    has_smoke_method = any(
        w in proc for w in ("smoker", "wood chip", "hickory", "applewood", "pecan wood", "mesquite", "oak wood", "hot-smoke", "cold-smoke")
    )
    has_smoke = has_smoke_method or any(_kw_matches(k, ing_blob) for k in smoked_ingredients)

    has_toasted_spices = (not is_raw_cold) and any(
        w in proc for w in ("dry-roast", "dry skillet", "dry pot", "toast the", "toasting", "bloom the spice", "spices bloom")
    )

    has_searing_fond = (not is_raw_cold) and any(
        w in proc for w in ("sear", "fond", "maillard", "hard-sear", "double-sear", "brown the beef", "brown the meat", "brown the pork")
    ) and "without browning" not in proc and "do not brown" not in proc

    # Only true charring/grilling or vegetable blistering — not broiled cheese
    has_char_blister = (not is_raw_cold) and (
        any(w in proc for w in ("char", "blacken", "grill"))
        or ("blister" in proc and "cheese" not in proc)
    )

    return CookingContext(
        is_raw_cold=is_raw_cold,
        has_caramelization=has_caramelization,
        has_roasting=has_roasting,
        has_smoke=has_smoke,
        has_toasted_spices=has_toasted_spices,
        has_searing_fond=has_searing_fond,
        has_char_blister=has_char_blister,
    )


def _normalize_ing_key(name: str) -> str:
    base = re.sub(r"\([^)]*\)", "", name.lower())
    base = re.sub(r",.*$", "", base)
    return re.sub(r"\s+", " ", base).strip()


def _is_rinsed_or_discarded_prep(name_lower: str) -> bool:
    """Identifies salt/sugar/vinegar used strictly for rinsing, purging, soaking, or boiling water."""
    discard_markers = (
        "for purge",
        "for drawing moisture",
        "for bean brine",
        "for soaking",
        "for blanching water",
        "for parboiling water",
        "for boiling water",
        "for pasta water",
    )
    return any(m in name_lower for m in discard_markers)


def _deduplicate_ingredients(ingredients: List[IngredientItem]) -> List[IngredientItem]:
    """Removes duplicate ingredient entries across alternative batch tables."""
    seen = set()
    unique: List[IngredientItem] = []
    for item in ingredients:
        name_low = item.name.lower().strip()
        if not name_low or _is_rinsed_or_discarded_prep(name_low):
            continue
        key = _normalize_ing_key(item.name)
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def _match_single_ingredient(
    axis: str,
    ing_name_lower: str,
    ctx: CookingContext,
) -> Optional[Tuple[str, float]]:
    """
    Evaluates a single ingredient line against a canonical flavor axis.
    Returns at most one (plain_english_phrase, weight) tuple so 'X or Y'
    ingredient lines never double-count.
    """
    n = ing_name_lower

    if axis == "Sweet":
        if any(k in n for k in ("maple syrup", "pure maple", "maple glaze")):
            return ("maple syrup", 5.2)
        if any(k in n for k in ("brown sugar", "palm sugar")):
            return ("brown sugar", 3.5)
        if _kw_matches("honey", n):
            return ("honey", 3.5)
        if any(k in n for k in ("cranberry", "cranberries")):
            return ("cranberry relish", 3.2)
        if any(k in n for k in ("dried apricot", "apricot")):
            return ("dried apricots", 3.2)
        if "cherry juice" in n:
            return ("black cherry juice", 2.8)
        # Only treat sugar-free items as sweeteners when they are actual sweeteners/glazes (not dill pickles!)
        if any(k in n for k in ("allulose", "erythritol", "monk fruit")) or (
            "sugar-free" in n and any(s in n for s in ("barbecue", "bbq", "syrup", "glaze", "ketchup", "sweetener"))
        ):
            return ("zero-sugar sweetener", 2.0)
        if _kw_matches("sugar", n) and "sugar-free" not in n:
            return ("granulated sugar", 2.8)
        if any(k in n for k in ("sweet corn", "corn kernels")):
            return ("sweet corn", 3.0)
        if _kw_matches("ketchup", n):
            return ("ketchup", 2.6)
        if any(k in n for k in ("mirin", "hoisin")):
            return ("mirin", 2.6)
        if any(k in n for k in ("lump crab", "blue crab", "crabmeat", "crab meat")):
            return ("sweet lump crabmeat", 2.6)
        if any(k in n for k in ("coconut milk", "coconut cream")):
            return ("coconut milk", 1.8)
        if _kw_matches("carrot", n):
            if "pickled" in n or "julienned" in n:
                return ("pickled carrots", 1.0)
            if ctx.has_roasting:
                return ("roasted carrots", 3.0)
            if ctx.has_caramelization:
                return ("simmered carrots", 1.6)
            return ("shredded carrots", 1.2)
        if "peanut butter" in n:
            return ("creamy peanut butter", 1.5)
        if "coconut" in n and "oil" not in n:
            return ("toasted coconut", 1.4)
        if ctx.has_caramelization and _is_cooking_onion(n):
            return ("sweet cooked shallots" if "shallot" in n else "caramelized onions", 1.4)
        if any(k in n for k in ("heavy whipping cream", "heavy cream", "whole milk")):
            return ("dairy sweetness", 0.9)
        return None

    if axis == "Tang":
        if "apple cider vinegar" in n and "rice vinegar" in n:
            return ("apple cider or rice vinegar", 3.8)
        if any(k in n for k in ("apple cider vinegar", "cider vinegar")):
            return ("apple cider vinegar", 3.8)
        if "red wine vinegar" in n:
            return ("red wine vinegar", 3.6)
        if any(k in n for k in ("rice wine vinegar", "rice vinegar")):
            return ("rice vinegar", 3.4)
        if "white vinegar" in n:
            return ("white vinegar", 3.8)
        if "lime juice" in n:
            return ("fresh lime juice", 4.0)
        if any(k in n for k in ("lemon juice", "lemon zest")):
            return ("fresh lemon", 3.2)
        if any(k in n for k in ("pickled daikon", "pickled red onion", "dill pickle", "cornichon", "pickle")):
            return ("pickled aromatics" if "daikon" in n or "onion" in n else "dill pickles", 3.0)
        if _kw_matches("buttermilk", n):
            return ("buttermilk", 2.4)
        if any(k in n for k in ("crème fraîche", "creme fraiche", "greek yogurt")):
            return ("crème fraîche or yogurt", 2.2)
        if any(k in n for k in ("sour cream", "mexican crema")):
            return ("crema or sour cream" if "crema" in n else "sour cream", 2.4)
        if "dijon mustard" in n:
            return ("Dijon mustard", 2.2)
        if "whole-grain mustard" in n:
            return ("whole-grain mustard", 2.0)
        if "mustard powder" in n or _kw_matches("mustard", n):
            return ("mustard powder" if "powder" in n else "mustard", 1.4)
        if any(k in n for k in ("crushed tomato", "roma tomato", "cherry tomato", "tomato paste", "ketchup")):
            return ("tomatoes", 2.0)
        if any(k in n for k in ("hot sauce", "sriracha", "chili-garlic", "chili garlic", "sambal")):
            return ("chili-vinegar sauce", 1.8)
        if any(k in n for k in ("dry sherry", "white wine")):
            return ("dry sherry", 1.8)
        if _kw_matches("kiwi", n):
            return ("grated kiwi", 1.8)
        if _kw_matches("mayonnaise", n):
            return ("creamy mayonnaise", 0.9)
        if any(k in n for k in ("cream cheese", "cotija", "cheddar", "gruyère")):
            return ("cultured cheese tang", 1.0)
        return None

    if axis == "Bitter":
        if any(k in n for k in ("dark chocolate", "cacao", "cocoa")):
            return ("unsweetened dark chocolate", 3.2)
        if any(k in n for k in ("coffee", "espresso")):
            return ("ground coffee", 3.2)
        if any(k in n for k in ("collard green", "collard stem")):
            return ("collard greens", 3.0)
        if "brussels sprout" in n:
            return ("crisped Brussels sprouts" if not ctx.is_raw_cold else "Brussels sprouts", 2.6)
        if "bitter green" in n:
            return ("bitter greens", 2.4)
        if any(k in n for k in ("green cabbage", "red cabbage", "slaw mix", "cabbage")):
            return ("crisp raw cabbage", 1.5)
        if any(k in n for k in ("turnip", "rutabaga", "daikon", "radish")):
            return ("earthy root vegetables", 1.6)
        if _kw_matches("broccoli", n):
            return ("broccoli", 1.6)
        if "celery seed" in n:
            return ("celery seed", 1.2)
        if any(_kw_matches(k, n) for k in ("ancho", "pasilla", "mulato", "cascabel")) and "powder" not in n:
            return ("toasted dried chiles", 1.8)
        if "toasted corn tortilla" in n:
            return ("toasted corn tortillas", 1.4)
        if any(_kw_matches(k, n) for k in ("parsley", "cilantro", "mint", "perilla", "vietnamese balm")):
            return ("fresh herbs", 0.7)
        return None

    if axis == "Savory":
        if any(k in n for k in ("bacon", "ham hock")):
            return ("smoked bacon and cured pork", 4.2)
        if any(k in n for k in ("pork rind", "chicharron")):
            return ("crispy pork rinds", 2.2)
        if any(k in n for k in ("pork sausage", "ground pork", "pork shoulder", "pork skin")):
            return ("seasoned pork", 3.8)
        if any(k in n for k in ("short rib", "brisket", "ribeye", "ground beef", "ground chuck")):
            return ("seared beef" if ctx.has_searing_fond else "seasoned beef", 4.2)
        if any(k in n for k in ("chicken thigh", "roasted turkey", "turkey")):
            return ("roasted poultry", 3.4)
        if any(k in n for k in ("lump blue crab", "lump crab", "crab meat", "crabmeat")):
            return ("sweet-briny crabmeat", 3.2)
        if any(k in n for k in ("cheez whiz", "american cheese", "sharp cheddar", "cheddar", "gruyère", "parmesan", "cotija", "provolone", "mozzarella", "string cheese")):
            return ("salted melting cheeses", 3.6)
        if any(k in n for k in ("fish sauce", "nước mắm")) and "soy sauce" in n:
            return ("fish sauce or soy sauce", 3.4)
        if any(k in n for k in ("fish sauce", "nước mắm")):
            return ("fish sauce", 3.4)
        if any(k in n for k in ("soy sauce", "tamari")):
            return ("soy sauce", 3.4)
        if "miso" in n:
            return ("white miso paste", 3.2)
        if "old bay" in n:
            return ("Old Bay seasoning", 2.8)
        if any(k in n for k in ("chicken stock", "chicken broth", "bone broth", "gravy", "turkey jus", "bouillon")):
            return ("savory bouillon" if "bouillon" in n else "rich stock", 2.6)
        if "celery salt" in n:
            return ("celery salt", 2.0)
        if "harissa" in n:
            return ("spiced harissa paste", 2.2)
        if "peanut butter" in n:
            return ("roasted peanut butter", 2.4)
        if _is_dairy_butter(n):
            return ("butter", 1.8)
        if _kw_matches("mayonnaise", n):
            return ("mayonnaise", 1.8)
        if any(k in n for k in ("roasted peanut", "pepita", "almond")):
            return ("roasted nuts", 1.6)
        if "garlic powder" in n or "onion powder" in n:
            return ("garlic and onion powder", 1.4)
        if any(k in n for k in ("kosher salt", "fine salt")) or _kw_matches("salt", n):
            return ("kosher salt" if "kosher" in n else "salt", 1.8)
        if _is_fresh_garlic(n):
            return ("sautéed garlic" if ctx.has_caramelization else "fresh garlic", 1.5 if ctx.has_caramelization else 1.0)
        if _is_cooking_onion(n):
            return ("sautéed aromatics" if ctx.has_caramelization else "crisp raw onion", 1.5 if ctx.has_caramelization else 0.9)
        if "scallion" in n or "green onion" in n:
            return ("scallions", 0.9)
        if any(k in n for k in ("olive oil", "sesame oil")):
            return ("toasted sesame oil" if "sesame" in n else "olive oil", 1.2)
        if any(k in n for k in ("crème fraîche", "creme fraiche")):
            return ("crème fraîche", 1.2)
        if any(k in n for k in ("cumin", "five-spice", "allspice")):
            return ("warm ground spices", 1.2)
        return None

    if axis == "Umami":
        if _kw_matches("anchovy", n) or "anchov" in n:
            return ("oil-packed anchovies", 4.5)
        if any(k in n for k in ("marmite", "yeast extract")):
            return ("Marmite", 4.5)
        if _kw_matches("msg", n):
            return ("MSG", 4.5)
        if any(k in n for k in ("fish sauce", "nước mắm")):
            return ("fish sauce", 4.2)
        if "miso" in n:
            return ("white miso paste", 4.0)
        if "mushroom" in n:
            return ("browned mushrooms", 3.8)
        if any(k in n for k in ("soy sauce", "tamari")):
            return ("soy sauce", 3.6)
        if "nutritional yeast" in n:
            return ("nutritional yeast", 3.6)
        if "worcestershire" in n:
            return ("Worcestershire sauce", 3.0)
        if any(k in n for k in ("parmesan", "gruyère", "sharp cheddar", "cheddar", "cotija", "cheez whiz", "american cheese")):
            return ("aged cheeses", 3.4)
        if any(k in n for k in ("short rib", "brisket", "ribeye", "ground beef", "ground chuck")):
            return ("browned beef" if ctx.has_searing_fond else "beef", 4.0)
        if any(k in n for k in ("bacon", "ham hock")):
            return ("smoked pork", 3.4)
        if any(k in n for k in ("pork rind", "chicharron")):
            return ("pork rinds", 1.8)
        if any(k in n for k in ("pork shoulder", "ground pork", "pork sausage", "pork skin")):
            return ("seared pork" if ctx.has_searing_fond or ctx.has_char_blister else "seasoned pork", 3.2)
        if any(k in n for k in ("lump blue crab", "lump crab", "crab meat", "crabmeat")):
            return ("lump crabmeat", 3.2)
        if any(k in n for k in ("chicken thigh", "roasted turkey", "turkey")):
            return ("roasted poultry", 2.8)
        if any(k in n for k in ("chicken stock", "chicken broth", "bone broth", "bouillon", "gravy")):
            return ("savory stock" if "bouillon" not in n else "chicken bouillon", 2.4)
        if any(k in n for k in ("tomato paste", "crushed tomato", "roma tomato", "cherry tomato", "ketchup")):
            return ("tomatoes", 2.6)
        if _kw_matches("gelatin", n):
            return ("gelatin richness", 1.5)
        if any(k in n for k in ("mayonnaise", "large egg", "eggs")):
            return ("mayonnaise" if "mayo" in n else "egg", 0.7)
        return None

    if axis == "Heat":
        if any(k in n for k in ("bird's eye", "bird's-eye", "thai bird", "habanero", "serrano")):
            return ("bird's-eye chiles", 5.5)
        if "red curry paste" in n:
            return ("red curry paste", 4.5)
        if "harissa" in n:
            return ("harissa paste", 4.5)
        if any(k in n for k in ("chili-garlic", "chili garlic", "sambal")):
            return ("chili-garlic paste", 4.5)
        if any(k in n for k in ("jalapeño", "jalapeno")):
            return ("fresh jalapeño", 4.0)
        if "sriracha" in n:
            return ("Sriracha", 3.8)
        if any(_kw_matches(k, n) for k in ("cascabel", "árbol", "arbol", "pequin")) or "new mexico red chile" in n or "dried red chile" in n:
            return ("dried red chiles", 4.0)
        if any(k in n for k in ("red pepper flakes", "chile flakes", "cayenne")):
            return ("crushed red pepper", 3.5)
        if "chili crisp" in n:
            return ("chili crisp", 3.5)
        if "chili oil" in n:
            return ("chili oil", 3.2)
        if "hot sauce" in n:
            return ("hot sauce", 3.2)
        if any(_kw_matches(k, n) for k in ("ancho", "pasilla", "mulato")) or "chili powder" in n:
            return ("mild dried chiles", 2.4)
        if "old bay" in n:
            return ("Old Bay spice blend", 1.8)
        if any(k in n for k in ("fresh ginger", "ginger powder", "ginger")):
            return ("ginger warmth", 1.8)
        if any(k in n for k in ("smoked paprika", "spanish paprika", "paprika")):
            return ("smoked paprika", 1.0)
        if "dijon mustard" in n:
            return ("Dijon mustard bite", 0.8)
        if any(k in n for k in ("whole-grain mustard", "mustard powder", "mustard")):
            return ("mild mustard warmth", 0.8)
        if "black pepper" in n:
            return ("black pepper", 0.8)
        return None

    return None


def _match_contributors(
    axis: str,
    ingredients: List[IngredientItem],
    procedure_text: str,
) -> Tuple[List[str], List[float]]:
    """
    Matches unique ingredients against a canonical axis using real cooking context.
    Returns (ordered_unique_phrases_by_weight, sorted_weights_descending).
    """
    ctx = _detect_cooking_context(ingredients, procedure_text)
    deduped = _deduplicate_ingredients(ingredients)

    phrase_weights: Dict[str, float] = {}
    for ing in deduped:
        ing_low = ing.name.lower()
        match = _match_single_ingredient(axis, ing_low, ctx)
        if not match:
            continue
        phrase, weight = match
        sec_low = (ing.section or "").lower()
        if any(k in sec_low for k in ("garnish", "optional", "for serving", "bread service")) or "(optional" in ing_low:
            weight *= 0.45
        if phrase not in phrase_weights or weight > phrase_weights[phrase]:
            phrase_weights[phrase] = weight

    # Technique bonuses only when truly present in the procedure
    if axis == "Bitter" and ctx.has_smoke:
        phrase_weights.setdefault("wood smoke", 1.2)
    if axis == "Bitter" and ctx.has_char_blister:
        phrase_weights.setdefault("high-heat charring", 1.0)
    if axis == "Umami" and ctx.has_searing_fond:
        phrase_weights.setdefault("seared pan fond", 1.4)

    ordered = sorted(phrase_weights.items(), key=lambda kv: kv[1], reverse=True)
    return [p for p, _ in ordered], [w for _, w in ordered]


def _score_from_weights(axis: str, weights: List[float]) -> float:
    """Computes a calibrated 0–10 score with diminishing returns from contributor weights."""
    if not weights:
        return 0.0

    effective = weights[0]
    if len(weights) > 1:
        effective += 0.55 * weights[1]
    if len(weights) > 2:
        effective += 0.30 * weights[2]
    if len(weights) > 3:
        effective += 0.15 * sum(weights[3:6])

    score = round(effective * 1.15)
    return float(max(1, min(10, score)))


LOW_SCORE_FALLBACKS: Dict[str, str] = {
    "Sweet": "Minimal sweetness; savory and acidic notes lead.",
    "Tang": "Low acidity with a rich, rounded finish.",
    "Bitter": "Virtually no bitterness.",
    "Savory": "Light, clean seasoning.",
    "Umami": "Clean, fresh profile with minimal umami depth.",
    "Heat": "No chile heat.",
}


def canonical_axis_name(raw_name: str) -> str:
    cleaned = raw_name.strip().lower()
    return AXIS_ALIASES.get(cleaned, raw_name.strip().capitalize())


def is_boilerplate_anchor(anchor: str) -> bool:
    if not anchor:
        return True
    norm = anchor.strip().lower().rstrip(".")
    if norm in BOILERPLATE_ANCHORS:
        return True
    if "systematically derived" in norm or "standardized culinary balance" in norm:
        return True
    return False


def _format_anchor_sentence(axis: str, phrases: List[str], score: float) -> str:
    """Formats top matching culinary contributors into a plain, honest 1-sentence tasting note."""
    if not phrases or score <= 0:
        return LOW_SCORE_FALLBACKS.get(axis, "Balanced seasoning.")

    top = phrases[:3]
    if len(top) == 1:
        body = top[0]
    elif len(top) == 2:
        body = f"{top[0]} and {top[1]}"
    else:
        body = f"{top[0]}, {top[1]}, and {top[2]}"

    if score <= 2.0:
        return f"Light touch from {body}."
    return body[0].upper() + body[1:] + "."


def synthesize_texture_and_aroma(recipe: VariantRecipe) -> Tuple[str, str]:
    """Synthesizes Primary Texture and Aromatic Backbone grounded in actual ingredients & method."""
    deduped = _deduplicate_ingredients(recipe.ingredients)
    ing_names = [i.name.lower() for i in deduped]
    ing_text = " | ".join(ing_names)
    proc_text = " ".join(s.text.lower() for s in recipe.procedure)
    ctx = _detect_cooking_context(deduped, proc_text)

    # Texture synthesis — specific dishes checked before general rules
    if "green bean" in ing_text:
        texture = "Snappy, tender-crisp green beans with blistered skins and a glossy spiced glaze."
    elif "peanut" in ing_text and "wing" in recipe.title.lower():
        texture = "Glossy, creamy peanut-coconut sauce finished with crunchy roasted peanuts."
    elif "cabbage" in ing_text or "slaw" in ing_text:
        texture = (
            "Crisp shredded cabbage and vegetables in a light, clinging dressing."
            if "mayonnaise" not in ing_text
            else "Crisp, drained shredded cabbage coated in a creamy, clinging dressing."
        )
    elif "short rib" in ing_text or "chili_de_niles" in recipe.dish_slug:
        texture = "Tender braised beef suspended in a rich, glossy chile gravy."
    elif "brisket" in ing_text:
        texture = "Fork-tender sliced brisket with a caramelized exterior and silky pan gravy."
    elif "crab" in ing_text and "bisque" in recipe.title.lower():
        texture = "Smooth, velvety cream bisque studded with tender lumps of sweet crabmeat."
    elif "crab" in ing_text:
        texture = "Crisp golden-brown crust giving way to delicate lumps of sweet crabmeat."
    elif "vermicelli" in ing_text or "bun_thit_nuong" in recipe.dish_slug:
        texture = "Charred, tender pork over springy rice vermicelli with crunchy peanuts and crisp pickles."
    elif "cheesesteak" in recipe.dish_slug or "ribeye" in ing_text:
        texture = "Tender sliced ribeye folded into a glossy, cohesive melted cheese sauce."
    elif "tortilla" in ing_text and "soup" in recipe.title.lower():
        texture = "Layered golden broth over a thick masa base, topped with crisp tortilla crunch."
    elif "broccoli" in ing_text:
        texture = "Silky blended broccoli soup contrasted with crunchy toasted almonds."
    elif "turnip" in ing_text and "salad" in recipe.title.lower():
        texture = "Tender cubed turnip and cauliflower coated in a creamy, tangy dressing."
    elif "casserole" in recipe.title.lower() or "keto_cheesy_potatoes" in recipe.dish_slug:
        texture = "Bubbling broiled cheddar top over tender vegetables in a creamy sour-cream sauce."
    elif "macaroni" in ing_text or "mac_n_cheese" in recipe.dish_slug:
        texture = "Al dente pasta coated in a glossy, smooth sharp cheddar sauce."
    elif "corn" in ing_text and "miso" in ing_text:
        texture = "Juicy blistered sweet corn kernels tossed in a creamy miso-butter and cotija dressing."
    elif "carrot" in ing_text and "harissa" in ing_text:
        texture = "Caramelized roasted carrots over cool, creamy crème fraîche."
    elif "sausage" in ing_text and "pizza" in recipe.title.lower():
        texture = "Crisp browned sausage crust topped with soft scrambled eggs and melted cheese."
    elif "collard" in ing_text:
        texture = "Tender simmered collard greens bathed in smoky bacon potlikker."
    elif "meatloaf" in recipe.title.lower():
        texture = "Juicy beef and pork slice crowned with a sticky, caramelized glaze."
    elif "brussels sprout" in ing_text:
        texture = "Crisp fried Brussels sprout leaves with tender centers and crunchy toppings."
    elif "turkey" in ing_text and "stuffing" in ing_text:
        texture = "Crisp griddled stuffing bread holding warm roasted turkey and bright cranberry relish."
    else:
        texture = "Balanced contrast between crisp exterior elements and tender interior."

    # Aroma synthesis — strictly grounded in real cooking context and real ingredients
    aroma_notes: List[str] = []
    if ctx.has_smoke:
        aroma_notes.append("wood smoke and bacon")
    if any(_kw_matches(k, ing_text) for k in ("ancho", "pasilla", "cascabel", "harissa", "chili-garlic", "chili garlic", "sriracha", "bird's eye", "jalapeño", "red curry paste")):
        aroma_notes.append("warm chiles")
    if any(_kw_matches(k, ing_text) for k in ("lemongrass", "galangal", "lime leaf", "lime juice", "lemon zest", "lemon juice", "fresh ginger")):
        aroma_notes.append("bright citrus and aromatics")
    if any(_kw_matches(k, ing_text) for k in ("toasted sesame oil", "sesame oil")):
        aroma_notes.append("toasted sesame")
    if any(_kw_matches(k, ing_text) for k in ("apple cider vinegar", "rice wine vinegar", "rice vinegar", "red wine vinegar", "white vinegar")):
        aroma_notes.append("tangy vinegar")
    has_cooked_shallot = ctx.has_caramelization and any("shallot" in n and "powder" not in n for n in ing_names)
    has_cooked_onion = ctx.has_caramelization and any(_is_cooking_onion(n) and "shallot" not in n for n in ing_names)
    has_cooked_garlic = ctx.has_caramelization and any(_is_fresh_garlic(n) for n in ing_names)
    allium_label = "shallots" if (has_cooked_shallot and not has_cooked_onion) else "onion"
    if (has_cooked_onion or has_cooked_shallot) and has_cooked_garlic:
        aroma_notes.append(f"sautéed {allium_label} and garlic")
    elif has_cooked_onion or has_cooked_shallot:
        aroma_notes.append(f"sautéed {allium_label}")
    elif has_cooked_garlic:
        aroma_notes.append("sautéed garlic")
    if ctx.is_raw_cold and any(_kw_matches(k, ing_text) for k in ("green cabbage", "red cabbage", "slaw mix")):
        aroma_notes.append("crisp fresh cabbage")
    if "brown butter" in ing_text:
        aroma_notes.append("nutty browned butter")
    elif ctx.has_searing_fond:
        aroma_notes.append("seared pan fond")
    if any(_kw_matches(k, ing_text) for k in ("cheddar", "parmesan", "gruyère")):
        aroma_notes.append("sharp melted cheese")
    if any(_kw_matches(k, ing_text) for k in ("cumin", "coriander", "allspice", "five-spice", "nutmeg", "old bay", "celery seed", "celery salt", "thyme")):
        aroma_notes.append("warm spices")
    if any(_kw_matches(k, ing_text) for k in ("cilantro", "parsley", "mint", "scallion", "green onion")):
        aroma_notes.append("fresh herbs")

    if aroma_notes:
        aroma = ", ".join(aroma_notes[:3])
        aroma = aroma[0].upper() + aroma[1:] + "."
    else:
        aroma = "Clean, fresh savory aromatics."

    return texture, aroma


def enrich_flavor_profile(
    base_profile: Optional[FlavorProfile],
    variant_recipe: Optional[VariantRecipe],
    baseline_recipe: Optional[VariantRecipe] = None,
) -> Optional[FlavorProfile]:
    """
    Combines the dish's base FlavorProfile with dynamic analysis of the active VariantRecipe.
    - Replaces boilerplate or empty anchors with ingredient-grounded descriptions.
    - Computes calibrated 0–10 scores if the base profile has 'TBD' or missing scores.
    - Dynamically adjusts scores & anchors when viewing a non-baseline variant
      (e.g. keto, weeknight, marriage) whose ingredients differ from baseline.
    """
    if base_profile is None and variant_recipe is None:
        return None

    recipe = variant_recipe or baseline_recipe
    is_non_baseline = (
        variant_recipe is not None
        and baseline_recipe is not None
        and variant_recipe.variant_name != "baseline"
    )

    if base_profile is None and recipe is not None:
        base_profile = FlavorProfile(
            cuisine="Home Kitchen",
            occasion="Everyday",
            servings=recipe.default_servings,
            axes=[],
            vector=[],
        )

    proc_text = " ".join(s.text for s in recipe.procedure) if recipe else ""
    base_proc_text = " ".join(s.text for s in baseline_recipe.procedure) if baseline_recipe else proc_text

    existing_by_exact: Dict[str, FlavorAxis] = {}
    existing_by_canon: Dict[str, FlavorAxis] = {}
    if base_profile and base_profile.axes:
        for ax in base_profile.axes:
            existing_by_exact[ax.name.strip().lower()] = ax
            c_name = canonical_axis_name(ax.name)
            if c_name not in existing_by_canon:
                existing_by_canon[c_name] = ax

    axis_order = (
        [ax.name for ax in base_profile.axes]
        if (base_profile and len(base_profile.axes) == 6)
        else CANONICAL_AXES
    )

    enriched_axes: List[FlavorAxis] = []
    for display_name in axis_order:
        c_name = canonical_axis_name(display_name)
        existing_ax = existing_by_exact.get(display_name.strip().lower()) or existing_by_canon.get(c_name)

        if recipe and recipe.ingredients:
            phrases, var_weights = _match_contributors(c_name, recipe.ingredients, proc_text)
        else:
            phrases, var_weights = [], []

        var_score_est = _score_from_weights(c_name, var_weights)

        # Determine score
        if existing_ax and existing_ax.score > 0:
            base_score = existing_ax.score
            if is_non_baseline and baseline_recipe and baseline_recipe.ingredients:
                _, base_weights = _match_contributors(c_name, baseline_recipe.ingredients, base_proc_text)
                base_score_est = _score_from_weights(c_name, base_weights)
                score_delta = var_score_est - base_score_est
                adjusted = round(base_score + score_delta)
                if c_name == "Sweet" and variant_recipe.variant_name == "keto":
                    ing_low = " ".join(i.name.lower() for i in variant_recipe.ingredients)
                    if not any(s in ing_low for s in ("sugar", "maple", "honey", "molasses", "apricot", "cherry", "ketchup")):
                        adjusted = min(adjusted, 2)
                score = float(max(0, min(10, adjusted)))
            else:
                score = base_score
        else:
            score = var_score_est

        # Determine anchor note
        if (
            existing_ax
            and not is_boilerplate_anchor(existing_ax.anchor)
            and not is_non_baseline
        ):
            anchor = existing_ax.anchor
        else:
            anchor = _format_anchor_sentence(c_name, phrases, score)

        enriched_axes.append(FlavorAxis(name=display_name, score=score, anchor=anchor))

    vector = [ax.score for ax in enriched_axes]

    primary_texture = base_profile.primary_texture if base_profile else ""
    aroma = base_profile.aroma if base_profile else ""
    if recipe and (not primary_texture or not aroma):
        synth_tex, synth_aroma = synthesize_texture_and_aroma(recipe)
        if not primary_texture:
            primary_texture = synth_tex
        if not aroma:
            aroma = synth_aroma

    return FlavorProfile(
        cuisine=base_profile.cuisine if base_profile else "Home Kitchen",
        occasion=base_profile.occasion if base_profile else "Everyday",
        servings=recipe.default_servings if recipe else (base_profile.servings if base_profile else 8),
        axes=enriched_axes,
        vector=vector,
        primary_texture=primary_texture,
        aroma=aroma,
    )
