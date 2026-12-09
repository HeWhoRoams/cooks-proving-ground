"""
Dynamic Flavor & Anchor Synthesizer Engine (web/api/flavor_engine.py)

Analyzes a VariantRecipe's actual ingredients and procedure steps to:
1. Dynamically generate specific, ingredient- and technique-anchored descriptions
   for each of the 6 flavor axes (Sweet, Tang, Bitter, Savory, Umami, Heat).
2. Replace generic boilerplate strings ("Standardized culinary balance",
   "Systematically derived from ingredient ontology", etc.) with real culinary notes.
3. Compute dynamic 0–10 axis scores when a flavor profile has 'TBD' placeholder scores,
   or dynamically adjust baseline scores when viewing non-baseline variants
   (e.g., keto, weeknight, marriage, dairyfree, vegan, vegetarian).
4. Synthesize Primary Texture and Aroma Cues when missing from the markdown profile.
"""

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


# Each rule: (keywords_tuple, display_phrase, score_weight, is_keto_zero_sugar_flag)
# Ordered from most specific / high-impact culinary contributors to general ones.
INGREDIENT_RULES: Dict[str, List[Tuple[Tuple[str, ...], str, float]]] = {
    "Sweet": [
        (("maple syrup", "pure maple"), "pure maple syrup glaze", 3.0),
        (("dark brown sugar", "light brown sugar", "brown sugar", "palm sugar"), "caramelized brown sugar", 2.5),
        (("honey",), "floral honey", 2.5),
        (("cranberry", "cranberries"), "sweet-tart cranberry relish", 3.0),
        (("dried apricot", "apricots"), "minced dried apricots", 2.5),
        (("black cherry juice", "cherry juice"), "black cherry juice reduction", 2.0),
        (("granulated sugar", "white sugar", "cane sugar", "sugar, for"), "balanced granulated sugar", 2.2),
        (("sugar-free barbecue", "allulose", "erythritol", "monk fruit"), "keto-friendly zero-sugar sweetener", 1.5),
        (("sweet corn", "corn kernels"), "blistered sweet corn kernels", 2.5),
        (("ketchup",), "reduced ketchup glaze", 2.0),
        (("mirin", "hoisin"), "sweet mirin reduction", 2.0),
        (("coconut milk", "coconut cream"), "rich coconut milk sweetness", 1.5),
        (("lump crab", "blue crab", "crabmeat", "crab meat"), "naturally sweet coastal lump crab", 2.0),
        (("carrot", "carrots"), "natural carrot sugars", 1.8),
        (("peanut butter",), "roasted peanut butter", 1.2),
        (("sweet onion", "yellow onion", "white onion", "red onion", "shallot", "onions"), "sweet caramelized alliums", 1.2),
        (("heavy whipping cream", "heavy cream", "whole milk"), "natural dairy lactose", 0.8),
    ],
    "Tang": [
        (("apple cider vinegar", "cider vinegar"), "sharp apple cider vinegar", 2.8),
        (("red wine vinegar",), "aged red wine vinegar", 2.5),
        (("rice wine vinegar", "rice vinegar"), "crisp rice vinegar", 2.5),
        (("white vinegar",), "bright white vinegar bath", 2.5),
        (("fresh lime juice", "lime juice"), "freshly squeezed lime juice", 2.8),
        (("fresh lemon juice", "lemon juice", "lemon zest"), "bright lemon citrus", 2.2),
        (("pickled daikon", "pickled red onion", "dill pickle", "cornichon", "pickles"), "crisp acid-cured pickles", 2.5),
        (("buttermilk",), "cultured buttermilk tang", 2.0),
        (("sour cream", "mexican crema", "crème fraîche", "creme fraiche", "greek yogurt"), "cultured crema & sour cream", 2.0),
        (("dijon mustard", "whole-grain mustard", "mustard powder", "mustard"), "pungent mustard seed", 1.8),
        (("crushed tomatoes", "roma tomatoes", "tomato paste", "ketchup"), "acidic tomato reduction", 1.8),
        (("buffalo-style hot sauce", "hot sauce", "sriracha", "chili-garlic paste", "chili garlic", "sambal"), "fermented chili vinegar tang", 1.8),
        (("dry sherry", "white wine"), "dry sherry wine deglaze", 1.5),
        (("kiwi",), "tart enzymatic grated kiwi", 1.5),
        (("cream cheese", "cheddar", "cotija", "gruyère", "mozzarella"), "cultured dairy lactic tang", 1.0),
    ],
    "Bitter": [
        (("unsweetened dark chocolate", "dark chocolate", "cacao", "cocoa"), "unsweetened dark chocolate polyphenols", 2.2),
        (("ground coffee", "espresso"), "espresso-ground roasted coffee", 2.2),
        (("collard greens", "collard stems"), "earthy brassica collard greens", 2.2),
        (("brussels sprouts",), "deep-fried charred Brussels sprout leaves", 2.2),
        (("green cabbage", "red cabbage", "slaw mix"), "crisp raw cruciferous cabbage", 1.8),
        (("daikon",), "crisp daikon radish", 1.2),
        (("turnips", "rutabaga", "radishes"), "earthy root brassica compounds", 1.5),
        (("broccoli",), "tender green broccoli florets", 1.5),
        (("bitter greens", "perilla", "vietnamese balm", "mint", "cilantro", "parsley"), "fresh herbaceous chlorophyll notes", 1.2),
        (("celery seed",), "aromatic bitter celery seed", 1.5),
        (("toasted corn tortilla",), "charred toasted corn tortilla pyrazines", 1.5),
        (("ancho", "pasilla", "mulato", "cascabel"), "toasted dried chile tannins", 1.5),
        (("smoked paprika", "hardwood", "smoked bacon", "smoked ham"), "phenolic hardwood smoke & toasted spices", 1.2),
        (("black pepper", "cumin", "turmeric", "allspice", "five-spice", "cloves", "star anise", "oregano"), "toasted whole spice aromatics", 0.8),
    ],
    "Savory": [
        (("bacon", "ham hock", "pork rinds", "chicharrones"), "rendered smoked bacon & cured pork", 3.0),
        (("breakfast pork sausage", "pork sausage", "ground pork", "pork shoulder"), "seasoned savory pork & rendered fat", 2.8),
        (("short ribs", "beef brisket", "ribeye", "ground beef"), "deeply seasoned seared beef", 2.8),
        (("chicken thighs", "roasted turkey", "turkey"), "savory roasted poultry", 2.5),
        (("lump blue crab", "crab meat", "crabmeat"), "briny coastal blue crab", 2.5),
        (("cheez whiz", "american cheese", "sodium citrate"), "emulsified savory melting cheeses", 2.5),
        (("sharp cheddar", "cheddar", "gruyère", "parmesan", "cotija", "provolone", "mozzarella", "string cheese"), "aged salted cheeses", 2.5),
        (("soy sauce", "tamari"), "saline fermented soy sauce", 2.2),
        (("fish sauce", "nước mắm"), "savory aged fish sauce", 2.2),
        (("white miso", "miso paste"), "fermented white miso paste", 2.2),
        (("old bay", "cowboy butter", "celery salt"), "bold spiced salt seasoning blend", 2.2),
        (("chicken stock", "chicken broth", "bone broth", "gravy", "turkey jus"), "rich simmered stock & pan jus", 1.8),
        (("salted butter", "unsalted butter", "clarified butter", "brown butter"), "rich browned & emulsified butter", 1.5),
        (("peanut butter", "roasted peanuts", "pepitas", "almonds"), "toasted salted nuts & seeds", 1.5),
        (("kosher salt", "diamond crystal", "salt"), "layered Diamond Crystal kosher salt", 1.8),
        (("garlic", "shallot", "onion"), "sautéed garlic & onion foundation", 1.2),
    ],
    "Umami": [
        (("anchovy", "anchovies"), "inosinate-rich oil-packed anchovy fillets", 3.0),
        (("marmite", "yeast extract"), "concentrated Marmite yeast glutamates", 3.0),
        (("fish sauce", "nước mắm"), "fermented first-press fish sauce (nước mắm)", 3.0),
        (("white miso", "miso paste"), "aged white miso paste", 2.8),
        (("cremini mushrooms", "mushrooms", "mushroom"), "browned mushroom guanylate", 2.8),
        (("soy sauce",), "brewed soy sauce glutamates", 2.5),
        (("worcestershire",), "fermented Worcestershire sauce", 2.2),
        (("nutritional yeast",), "savory nutritional yeast flakes", 2.5),
        (("parmesan", "gruyère", "sharp cheddar", "cotija", "cheez whiz", "american cheese"), "aged cheese caseins & free glutamates", 2.5),
        (("short ribs", "beef brisket", "ribeye", "ground beef"), "Maillard-seared beef fond & nucleotides", 3.0),
        (("bacon", "ham hock", "pork shoulder", "ground pork", "pork sausage", "pork rinds"), "cured & seared pork proteins", 2.5),
        (("lump blue crab", "crab meat", "crabmeat"), "sweet-savory marine crab glutamates", 2.8),
        (("chicken thighs", "turkey", "chicken stock", "chicken broth", "bone broth"), "simmered poultry broth & collagen", 2.2),
        (("tomato paste", "crushed tomatoes", "roma tomatoes", "ketchup"), "concentrated caramelized tomato glutamates", 2.2),
        (("gelatin",), "hydrolyzed collagen gelatin body", 1.5),
        (("eggs", "large egg", "mayonnaise"), "emulsified egg yolk phospholipids", 1.5),
    ],
    "Heat": [
        (("thai bird", "bird's eye", "habanero", "serrano"), "fiery fresh bird's eye chiles", 3.5),
        (("chili-garlic paste", "chili garlic sauce", "sambal"), "fermented chili-garlic paste", 3.0),
        (("harissa",), "North African chili harissa paste", 3.0),
        (("sriracha",), "garlicky Sriracha chili paste", 2.5),
        (("jalapeño", "jalapeno"), "fresh diced jalapeño pepper", 2.5),
        (("cascabel", "árbol", "arbol", "pequin", "new mexico red chile"), "toasted New Mexico & cascabel chiles", 2.5),
        (("ancho", "pasilla", "mulato", "chili powder"), "earthy toasted ancho & pasilla chiles", 2.0),
        (("buffalo-style hot sauce", "hot sauce", "chili oil", "chili crisp"), "pungent chili hot sauce & chili oil", 2.2),
        (("red pepper flakes", "chile flakes", "cayenne"), "crushed red pepper flakes", 2.0),
        (("old bay", "lemon pepper"), "spiced Old Bay & pepper blend", 1.8),
        (("smoked paprika", "spanish paprika", "paprika"), "warm smoked Spanish paprika", 1.5),
        (("fresh ginger", "ginger powder"), "zesty ginger warmth", 1.5),
        (("dijon mustard", "whole-grain mustard", "mustard powder"), "allyl isothiocyanate mustard bite", 1.2),
        (("black pepper", "cracked black pepper"), "freshly cracked black pepper piperine", 1.5),
        (("raw garlic", "garlic", "raw red onion"), "pungent allium warmth", 0.8),
    ],
}

TECHNIQUE_RULES: Dict[str, List[Tuple[Tuple[str, ...], str, float]]] = {
    "Sweet": [
        (("caramelize", "caramelized", "mahogany"), "slow allium caramelization", 1.0),
        (("lacquer", "glaze", "reduce"), "glossy glaze reduction", 0.8),
    ],
    "Tang": [
        (("deglaze",), "acid pan deglazing", 0.5),
        (("quick-pickled", "macerate", "purge"), "acid maceration", 0.8),
    ],
    "Bitter": [
        (("blister", "blistered", "char", "charred", "blackened"), "high-heat surface charring", 1.2),
        (("toast", "toasted", "dry pot", "dry skillet"), "dry-pan spice & chile toasting", 0.8),
        (("smoke", "smoked", "smoker"), "low-and-slow hardwood smoke", 1.2),
    ],
    "Savory": [
        (("dry-brine", "dry brine", "brine", "brined"), "deep salt-ion brining", 1.0),
        (("emulsif", "monté au beurre", "whisk constantly"), "fat-and-stock emulsion", 0.8),
    ],
    "Umami": [
        (("double-sear", "hard-sear", "sear", "fond", "maillard", "browned"), "aggressive Maillard searing & fond development", 1.2),
        (("duxelles", "umami"), "concentrated umami reduction", 1.0),
    ],
    "Heat": [
        (("bloom", "sauté for 60 seconds until fragrant"), "fat-soluble spice blooming in hot oil", 0.8),
    ],
}

LOW_SCORE_FALLBACKS: Dict[str, str] = {
    "Sweet": "Restrained sweetness keeps the savory and acidic elements crisp and forward.",
    "Tang": "Gentle acidity provides subtle lift without overpowering the rich base.",
    "Bitter": "Minimal bitterness with clean cooking fats and gentle aromatic warmth.",
    "Savory": "Balanced kosher salt seasoning supporting the primary ingredients.",
    "Umami": "Clean, restrained umami profile allowing fresh textures and aromatics to shine.",
    "Heat": "Mild background warmth with zero aggressive capsaicin burn.",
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


def _kw_matches(kw: str, text: str) -> bool:
    """Matches keyword on word boundaries so 'ancho' does not match inside 'anchovy'."""
    pattern = r"\b" + re.escape(kw) + r"(?:s|es)?\b"
    return bool(re.search(pattern, text, re.IGNORECASE))


def _match_contributors(
    axis: str,
    ingredients: List[IngredientItem],
    procedure_text: str,
) -> Tuple[List[str], float]:
    """
    Finds matching ingredient and technique phrases for the given canonical axis.
    Returns (ordered_unique_phrases, cumulative_raw_weight).
    """
    ing_rules = INGREDIENT_RULES.get(axis, [])
    tech_rules = TECHNIQUE_RULES.get(axis, [])

    ing_names_lower = [i.name.lower() for i in ingredients]
    combined_ing_text = " | ".join(ing_names_lower)
    proc_lower = procedure_text.lower()

    matched_phrases: List[str] = []
    total_weight = 0.0

    for keywords, phrase, weight in ing_rules:
        if any(_kw_matches(kw, combined_ing_text) for kw in keywords):
            if phrase not in matched_phrases:
                matched_phrases.append(phrase)
            total_weight += weight

    for keywords, phrase, weight in tech_rules:
        if any(_kw_matches(kw, proc_lower) for kw in keywords):
            if phrase not in matched_phrases:
                matched_phrases.append(phrase)
            total_weight += weight

    return matched_phrases, total_weight


def _format_anchor_sentence(axis: str, phrases: List[str], score: float) -> str:
    """Formats the top matching culinary contributors into a clean, vivid 1-sentence anchor note."""
    if not phrases:
        return LOW_SCORE_FALLBACKS.get(axis, "Balanced culinary seasoning.")

    top = phrases[:3]
    if len(top) == 1:
        body = top[0]
    elif len(top) == 2:
        body = f"{top[0]} and {top[1]}"
    else:
        body = f"{top[0]}, {top[1]}, and {top[2]}"

    # Capitalize first letter cleanly
    sentence = body[0].upper() + body[1:]

    if score <= 2.0 and len(top) == 1:
        return f"Subtle note from {body}."
    return f"Driven by {body}." if not sentence.lower().startswith(("driven", "subtle", "restrained")) else sentence


def _score_from_weight(axis: str, weight: float) -> float:
    """Maps cumulative ontology weight to a calibrated 1–10 integer score."""
    base = {
        "Sweet": 1.0,
        "Tang": 1.0,
        "Bitter": 1.0,
        "Savory": 3.0,
        "Umami": 2.0,
        "Heat": 1.0,
    }.get(axis, 1.0)

    raw = base + weight
    return float(max(1, min(10, round(raw))))


def synthesize_texture_and_aroma(recipe: VariantRecipe) -> Tuple[str, str]:
    """Synthesizes Primary Texture and Aromatic Backbone from a recipe's ingredients and procedure."""
    ing_text = " ".join(i.name.lower() for i in recipe.ingredients)
    proc_text = " ".join(s.text.lower() for s in recipe.procedure)
    combined = f"{ing_text} {proc_text}"

    # Texture synthesis
    if "cabbage" in ing_text or "slaw" in ing_text:
        texture = "Crisp, moisture-purged shredded cabbage coated in a creamy, clinging dressing."
    elif "short rib" in ing_text or "chili" in recipe.title.lower():
        texture = "Spoon-tender braised beef cubes suspended in a glossy, velvety chile-bean gravy."
    elif "brisket" in ing_text:
        texture = "Fork-tender sliced brisket with a caramelized bark and silky, butter-mounted gravy."
    elif "crab" in ing_text and "bisque" in recipe.title.lower():
        texture = "Velvety, strainer-smoothed cream velouté studded with tender lumps of sweet blue crab."
    elif "crab" in ing_text:
        texture = "Crackling golden-brown panko crust yielding to jumbo, delicate lumps of sweet crabmeat."
    elif "vermicelli" in ing_text or "bun_thit_nuong" in recipe.dish_slug:
        texture = "Char-singed tender pork slices over springy rice vermicelli, crunchy peanuts, and crisp pickled vegetables."
    elif "cheesesteak" in recipe.dish_slug or "ribeye" in ing_text:
        texture = "Tender ribbons of seared ribeye enveloped in a glossy, unbroken cheese emulsion."
    elif "tortilla" in ing_text and "soup" in recipe.title.lower():
        texture = "Stratified collagen-rich golden broth over a velvety masa base, topped with audible tortilla crunch."
    elif "green beans" in ing_text:
        texture = "Snappy, steam-tender green beans with blistered skins and a clingy spiced butter glaze."
    elif "broccoli" in ing_text:
        texture = "Silky, gelatin-fortified broccoli purée contrasted with crunchy toasted almonds."
    elif "turnip" in ing_text and "salad" in recipe.title.lower():
        texture = "Fork-tender parboiled turnip and cauliflower cubes in a creamy, mustard-studded emulsion."
    elif "casserole" in recipe.title.lower() or "keto_cheesy_potatoes" in recipe.dish_slug:
        texture = "Bubbling, golden-broiled sharp cheddar crust over tender diced vegetables in a rich sour cream sauce."
    elif "macaroni" in ing_text or "mac_n_cheese" in recipe.dish_slug:
        texture = "Al dente pasta coated in a glossy, sodium-citrate-emulsified sharp cheddar sauce."
    elif "corn" in ing_text and "miso" in ing_text:
        texture = "Poppy, blistered sweet corn kernels tossed in a creamy miso-butter and cotija coating."
    elif "carrots" in ing_text and "harissa" in ing_text:
        texture = "Caramelized, glossy roasted carrots over a cool, creamy pillow of crème fraîche."
    elif "sausage" in ing_text and "pizza" in recipe.title.lower():
        texture = "Crisp, Parmesan-crusted savory pork sausage base topped with soft-curd scrambled eggs and melted cheddar."
    elif "collard" in ing_text:
        texture = "Silky, long-simmered collard ribbons bathed in smoky, bacon-infused potlikker."
    elif "meatloaf" in recipe.title.lower():
        texture = "Juicy, gelatin-stabilized beef and pork slice crowned with a tacky, caramelized triple-glaze lacquer."
    elif "peanut" in ing_text and "wing" in recipe.title.lower():
        texture = "Glossy, emulsified coconut-peanut lacquer finished with crunchy smashed roasted peanuts."
    elif "brussels sprouts" in ing_text:
        texture = "Shatteringly crisp deep-fried Brussels sprout leaves with tender interiors and crunchy chicharrones."
    elif "turkey" in ing_text and "stuffing" in ing_text:
        texture = "Crisp griddled herb-stuffing exterior giving way to juicy roasted turkey and tart cranberry relish."
    else:
        texture = "Balanced contrast between caramelized Maillard exterior and tender, well-seasoned interior."

    # Aroma synthesis
    aroma_notes = []
    if any(_kw_matches(k, combined) for k in ["smoke", "smoked", "bacon", "hickory", "pecan", "applewood"]):
        aroma_notes.append("hardwood smoke")
    if any(_kw_matches(k, combined) for k in ["ancho", "pasilla", "cascabel", "harissa", "chili-garlic", "sriracha", "chili"]):
        aroma_notes.append("toasted chiles")
    if any(_kw_matches(k, combined) for k in ["garlic", "shallot", "onion", "scallion", "leek"]):
        aroma_notes.append("caramelized alliums")
    if any(_kw_matches(k, combined) for k in ["lemongrass", "ginger", "lime", "lemon"]):
        aroma_notes.append("bright citrus & aromatics")
    if any(_kw_matches(k, combined) for k in ["butter", "brown butter", "tallow", "ribeye", "short rib", "brisket"]):
        aroma_notes.append("browned butter & roasted pan fond")
    if any(_kw_matches(k, combined) for k in ["cumin", "coriander", "allspice", "five-spice", "nutmeg", "old bay", "celery seed", "thyme"]):
        aroma_notes.append("bloomed warm spices")
    if any(_kw_matches(k, combined) for k in ["vinegar", "cider", "sherry", "mustard"]):
        aroma_notes.append("sharp vinegar lift")

    if aroma_notes:
        aroma = ", ".join(aroma_notes[:3])
        aroma = aroma[0].upper() + aroma[1:] + "."
    else:
        aroma = "Savory pan aromatics, toasted spices, and fresh herbs."

    return texture, aroma


def enrich_flavor_profile(
    base_profile: Optional[FlavorProfile],
    variant_recipe: Optional[VariantRecipe],
    baseline_recipe: Optional[VariantRecipe] = None,
) -> Optional[FlavorProfile]:
    """
    Combines the dish's base FlavorProfile with dynamic analysis of the active VariantRecipe.
    - Replaces boilerplate or empty anchors with ingredient-specific descriptions.
    - Computes scores if the base profile had 'TBD' placeholder scores.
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
            cuisine="Modern Empirical",
            occasion="Dinner",
            servings=recipe.default_servings,
            axes=[],
            vector=[],
        )

    proc_text = " ".join(s.text for s in recipe.procedure) if recipe else ""
    base_proc_text = " ".join(s.text for s in baseline_recipe.procedure) if baseline_recipe else proc_text

    # Map existing base axes by exact display name first, and canonical name second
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
            phrases, var_weight = _match_contributors(c_name, recipe.ingredients, proc_text)
        else:
            phrases, var_weight = [], 0.0

        # Determine score
        if existing_ax and existing_ax.score > 0:
            base_score = existing_ax.score
            if is_non_baseline and baseline_recipe and baseline_recipe.ingredients:
                _, base_weight = _match_contributors(c_name, baseline_recipe.ingredients, base_proc_text)
                weight_delta = var_weight - base_weight
                # Apply proportional score shift for variant ingredient swaps (e.g. removing sugar in keto)
                adjusted = round(base_score + (weight_delta * 0.75))
                # Special check: if keto removes all high-sugar sweeteners, cap Sweet appropriately
                if c_name == "Sweet" and variant_recipe.variant_name == "keto":
                    ing_low = " ".join(i.name.lower() for i in variant_recipe.ingredients)
                    if not any(s in ing_low for s in ["sugar", "maple", "honey", "molasses", "apricot", "cherry", "ketchup"]):
                        adjusted = min(adjusted, 2)
                score = float(max(1, min(10, adjusted)))
            else:
                score = base_score
        else:
            # TBD or missing score: calculate deterministically from recipe ingredients
            score = _score_from_weight(c_name, var_weight)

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
        cuisine=base_profile.cuisine if base_profile else "Modern Empirical",
        occasion=base_profile.occasion if base_profile else "Dinner",
        servings=recipe.default_servings if recipe else (base_profile.servings if base_profile else 8),
        axes=enriched_axes,
        vector=vector,
        primary_texture=primary_texture,
        aroma=aroma,
    )
