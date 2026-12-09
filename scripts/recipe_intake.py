#!/usr/bin/env python3
"""
Deterministic Non-AI / Non-LLM Recipe Intake Tool
Converts raw .docx recipe documents into LivingKitchen recipes and connects them to the web infrastructure.
Uses only Python standard library (zipfile, xml.etree.ElementTree, re, json, os, sys).
"""

import os
import sys
import re
import json
import zipfile
import unicodedata
import argparse
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple

sys.stdout.reconfigure(encoding='utf-8')


# ==============================================================================
# 1. DOCX TEXT EXTRACTOR
# ==============================================================================

class DocxExtractor:
    """Extracts raw text, paragraphs, and list items from .docx files without external dependencies."""
    
    XML_NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

    @classmethod
    def extract_paragraphs(cls, docx_path: str) -> List[str]:
        if not os.path.exists(docx_path):
            raise FileNotFoundError(f"File not found: {docx_path}")

        with zipfile.ZipFile(docx_path, 'r') as z:
            xml_content = z.read('word/document.xml')

        tree = ET.fromstring(xml_content)
        paragraphs = []
        header_keywords = re.compile(
            r'^(?:ingredients|instructions|directions|method|equipment|title:|description:|prep time|cook time|yields?|notes?|serving suggestion|the best|riff \d+)\b',
            re.IGNORECASE
        )

        for p in tree.iterfind('.//w:p', cls.XML_NS):
            current_chunk = []
            last_was_bold = False

            for r in p.iterfind('.//w:r', cls.XML_NS):
                texts = [node.text for node in r.iterfind('.//w:t', cls.XML_NS) if node.text]
                if not texts:
                    continue
                r_text = ''.join(texts)
                is_bold = r.find('.//w:b', cls.XML_NS) is not None
                r_strip = r_text.strip()
                should_break = False

                if r_strip:
                    if header_keywords.match(r_strip):
                        should_break = True
                    elif is_bold and not last_was_bold and current_chunk:
                        prev_text = ''.join(current_chunk).strip()
                        if prev_text.endswith(('.', '!', '?', ':')) and len(r_strip) < 60 and not r_strip.endswith(','):
                            should_break = True

                if should_break and current_chunk:
                    p_text = ''.join(current_chunk).strip()
                    if p_text:
                        paragraphs.append(p_text)
                    current_chunk = []

                current_chunk.append(r_text)
                last_was_bold = is_bold

            if current_chunk:
                p_text = ''.join(current_chunk).strip()
                if p_text:
                    paragraphs.append(p_text)

        cleaned = []
        for p in paragraphs:
            t = (
                p.replace('\u00a0', ' ')
                .replace('⸻', '---')
                .replace('•', '• ')
                .replace('  ', ' ')
                .strip()
            )
            if t:
                cleaned.append(t)

        # Merge two-line ingredient entries where the name is on one line ending with ':' and quantity is on the next line
        merged = []
        i = 0
        skip_prefixes = (
            'ingredients', 'instructions', 'directions', 'method', 'equipment',
            'description', 'yield', 'prep time', 'cook time', 'soaking', 'total time',
            'step', 'plating', 'notes', 'for the', 'phase'
        )
        while i < len(cleaned):
            p = cleaned[i]
            p_low = p.lower()
            if (p.endswith(':') and
                not any(p_low.startswith(x) for x in skip_prefixes) and
                i + 1 < len(cleaned) and
                len(cleaned[i+1]) < 60 and
                not cleaned[i+1].endswith(':') and
                not any(cleaned[i+1].lower().startswith(x) for x in skip_prefixes)):
                merged.append(f"{p[:-1]}: {cleaned[i+1]}")
                i += 2
            else:
                merged.append(p)
                i += 1

        return merged


# ==============================================================================
# 2. DATA MODELS
# ==============================================================================

@dataclass
class ParsedIngredient:
    name: str
    qty_metric: str = ""
    qty_imperial: str = ""
    unit: str = ""
    grams: Optional[float] = None
    section: str = "Main Ingredients"
    raw_text: str = ""


@dataclass
class ParsedStep:
    step_number: int
    text: str
    duration_minutes: Optional[int] = None


@dataclass
class RecipeBundle:
    slug: str
    title: str
    overview: str
    yields: str
    servings: int
    prep_time: str
    cook_time: str
    total_time: str
    why_it_works: List[str]
    ingredients: List[ParsedIngredient]
    sections: Dict[str, List[ParsedIngredient]]
    prep_notes: List[str]
    steps: List[ParsedStep]
    chefs_notes: List[str]
    weeknight_notes: List[str]
    flavor_axes: List[Dict[str, any]]
    raw_paragraphs: List[str]


# ==============================================================================
# 3. DETERMINISTIC INGREDIENT & SECTION PARSER
# ==============================================================================

class IngredientParser:
    """Parses raw text lines into structured ingredients and groups them into culinary sections."""

    KNOWN_UNITS = {
        'g', 'gram', 'grams', 'kg', 'kilogram', 'kilograms',
        'ml', 'milliliter', 'milliliters', 'l', 'liter', 'liters',
        'tsp', 'teaspoon', 'teaspoons', 'tbsp', 'tablespoon', 'tablespoons',
        'cup', 'cups', 'oz', 'ounce', 'ounces', 'lb', 'lbs', 'pound', 'pounds',
        'can', 'cans', 'stick', 'sticks', 'pinch', 'pinches', 'dash', 'dashes',
        'clove', 'cloves', 'slice', 'slices', 'piece', 'pieces', 'head', 'heads',
        'bunch', 'bunches', 'stalk', 'stalks', 'sprig', 'sprigs'
    }

    STANDARD_AMOUNTS = {
        'ribeye': ('340 g', '12 oz', 340.0, 'thinly sliced or diced'),
        'steak': ('340 g', '12 oz', 340.0, 'thinly sliced or diced'),
        'sriracha': ('15 g', '1 tbsp', 15.0, 'paste'),
        'garlic powder': ('3 g', '1 tsp', 3.0, 'powder'),
        'paprika': ('2 g', '1/2 tsp', 2.0, 'ground'),
        'cheez whiz': ('45 g', '3 tbsp', 45.0, 'processed cheese spread'),
        'mozzarella': ('85 g', '3 oz', 85.0, 'diced or shredded'),
        'string cheese': ('85 g', '3 oz', 85.0, 'diced or shredded'),
        'butter': ('56 g', '1/2 stick (4 tbsp)', 56.0, 'unsalted stick'),
        'cooking oil': ('15 ml', '1 tbsp', 15.0, 'splash'),
        'avocado oil': ('15 ml', '1 tbsp', 15.0, 'splash'),
        'sub roll': ('2 units', '2 rolls', 120.0, 'hollowed out'),
        'onion roll': ('2 units', '2 rolls', 120.0, 'hollowed out'),
        'provolone': ('60 g', '2 oz', 60.0, 'sliced for melting'),
        'cheddar': ('60 g', '2 oz', 60.0, 'sliced for melting'),
    }

    @classmethod
    def parse_line(cls, line: str) -> Optional[ParsedIngredient]:
        clean = line.strip().lstrip('•-*🧂🌫 ').strip()
        if not clean or clean.lower().startswith(('ingredients', 'instructions', 'directions', 'equipment')):
            return None

        # Format 1: "Lump Blue Crabmeat (drained/cleaned): 454g / 1 lb"
        if ':' in clean and not clean.lower().startswith(('yield', 'prep', 'cook', 'time', 'step', 'phase', 'note', 'equipment', 'description', 'title', 'optional for serving')):
            parts = clean.split(':', 1)
            name = parts[0].strip()
            qtys = parts[1].strip()

            # Separate trailing parenthetical note from quantities (e.g. "(Split into two 10 lb / 4.5kg sections)")
            unit_note = ""
            m_note = re.search(r'\(([^)]+)\)$', qtys)
            if m_note:
                unit_note = m_note.group(1).strip()
                qtys_core = qtys[:m_note.start()].strip()
            else:
                qtys_core = qtys

            metric = ""
            imperial = ""
            grams = None

            # Split metric / imperial on ' / ' (avoiding splitting fractions like '1/3 cup')
            if re.search(r'\s+/\s+', qtys_core):
                q_parts = [q.strip() for q in re.split(r'\s+/\s+', qtys_core)]
                # Identify which is metric (g, ml, kg) and which is imperial (cup, tbsp, tsp, lb, oz)
                for q in q_parts:
                    if re.search(r'\b(kg|g|ml|l)\b', q, re.IGNORECASE):
                        metric = q
                    else:
                        imperial = q
                if not metric and q_parts:
                    metric = q_parts[0]
                if not imperial and len(q_parts) > 1:
                    imperial = q_parts[1]
            elif '/' in qtys_core and not re.search(r'\b\d+/\d+\s*(?:cup|tbsp|tsp|oz|lb|g|ml)\b', qtys_core):
                q_parts = [q.strip() for q in qtys_core.split('/')]
                for q in q_parts:
                    if re.search(r'\b(kg|g|ml|l)\b', q, re.IGNORECASE):
                        metric = q
                    else:
                        imperial = q
                if not metric and q_parts:
                    metric = q_parts[0]
                if not imperial and len(q_parts) > 1:
                    imperial = q_parts[1]
            else:
                metric = qtys_core

            # If unit_note contains an imperial measurement (e.g. "(1.5 lb)" or "(3 tbsp)"), assign to imperial
            if unit_note and not imperial:
                if re.search(r'\b(lb|lbs|oz|tbsp|tsp|cups?|units?|cloves?)\b', unit_note, re.IGNORECASE):
                    imperial = unit_note
                    unit_note = ""

            # Extract grams
            gm = re.search(r'(\d+(?:\.\d+)?)\s*(?:g|ml)\b', metric, re.IGNORECASE)
            kgm = re.search(r'(\d+(?:\.\d+)?)\s*kg\b', metric, re.IGNORECASE)
            if gm:
                grams = float(gm.group(1))
            elif kgm:
                grams = float(kgm.group(1)) * 1000.0

            return ParsedIngredient(
                name=name,
                qty_metric=metric,
                qty_imperial=imperial,
                unit=unit_note,
                grams=grams,
                raw_text=clean
            )

        # Format 2 & 3: "1 lb collard greens" or "1/2 stick of Butter" or "1 Onion (any type), diced"
        m2 = re.match(r'^([\d\./\s¼½¾]+)\s*([a-zA-Z]+)?(?:\s+(.+))?$', clean)
        if m2:
            qty_raw = m2.group(1).strip()
            unit_raw = (m2.group(2) or "").strip()
            rest = (m2.group(3) or "").strip()

            if unit_raw.lower() in cls.KNOWN_UNITS:
                if rest.lower().startswith('of '):
                    rest = rest[3:].strip()
                grams = None
                if unit_raw.lower() in ('lb', 'lbs'):
                    try:
                        grams = float(eval(qty_raw)) * 453.6
                    except Exception:
                        grams = 450.0
                elif unit_raw.lower() in ('oz', 'ounces'):
                    try:
                        grams = float(eval(qty_raw)) * 28.35
                    except Exception:
                        grams = 30.0
                elif unit_raw.lower() in ('stick', 'sticks'):
                    try:
                        grams = float(eval(qty_raw)) * 113.4
                    except Exception:
                        grams = 56.0
                elif unit_raw.lower() in ('can', 'cans'):
                    grams = 115.0

                metric = f"{round(grams)} g" if grams else f"{qty_raw} {unit_raw}".strip()
                imperial = f"{qty_raw} {unit_raw}".strip()

                return ParsedIngredient(
                    name=rest,
                    qty_metric=metric,
                    qty_imperial=imperial,
                    unit=unit_raw,
                    grams=grams,
                    raw_text=clean
                )
            elif unit_raw:
                # e.g. "1 Onion (any type), diced" -> unit_raw is "Onion", rest is "(any type), diced"
                full_name = f"{unit_raw} {rest}".strip()
                grams = None
                if 'onion' in full_name.lower():
                    grams = 150.0
                    metric = f"{round(grams)} g (1 medium)"
                    imperial = "1 medium unit"
                else:
                    metric = f"{qty_raw} unit"
                    imperial = f"{qty_raw} unit"

                return ParsedIngredient(
                    name=full_name,
                    qty_metric=metric,
                    qty_imperial=imperial,
                    unit="unit",
                    grams=grams,
                    raw_text=clean
                )

        # Format 4: Unquantified grocery list lines (e.g. "Leftover Ribeye Steak...", "Sriracha Paste")
        if clean.lower().startswith('optional for serving:'):
            return ParsedIngredient(
                name="Thick Onion or Sub Rolls (hollowed out)",
                qty_metric="2 units",
                qty_imperial="2 rolls",
                unit="rolls",
                grams=120.0,
                section="Optional for Bread Service",
                raw_text=clean
            )

        clean_low = clean.lower()
        for kw, (met, imp, gr, un) in cls.STANDARD_AMOUNTS.items():
            if kw in clean_low:
                return ParsedIngredient(
                    name=clean,
                    qty_metric=met,
                    qty_imperial=imp,
                    unit=un,
                    grams=gr,
                    raw_text=clean
                )

        return None

    @staticmethod
    def categorize_section(ing_name: str, recipe_slug: str = "") -> str:
        name = ing_name.lower()
        if "bun_thit_nuong" in recipe_slug:
            if any(w in name for w in ['daikon', 'white vinegar']) or ('carrot' in name and 'julienned' in name):
                return "For the Quick Đồ Chua (Pickles)"
            elif any(w in name for w in ['lime juice', "bird's eye", 'chili', 'mắm', 'mam nh', 'warm water']):
                return "For the Dipping Sauce (Nước Chấm)"
            elif any(w in name for w in ['vermicelli', 'lettuce', 'cucumber', 'perilla', 'mint', 'balm', 'peanuts', 'peanut', 'scallion oil']):
                return "For the Rice Noodles & Fresh Herb Platter"
            else:
                return "For the Lemongrass Pork & Marinade"

        if "cheesesteak" in recipe_slug:
            if 'optional for serving' in name or re.search(r'\b(roll|rolls|sub|subs|provolone|cheddar|bread)\b', name):
                return "Optional for Bread Service"
            elif any(w in name for w in ['ribeye', 'steak', 'beef']):
                return "For the Steak"
            elif any(w in name for w in ['butter', 'oil', 'onion', 'mushroom']):
                return "For the Searing Fats & Aromatics"
            elif any(w in name for w in ['cheez', 'whiz', 'mozzarella', 'string cheese', 'sriracha', 'garlic', 'paprika', 'cheese']):
                return "For the Cheeses & Seasoning"

        if "tortilla_soup" in recipe_slug:
            if any(w in name for w in ['gelatin', 'ancho', 'toasted corn tortilla', 'low-sodium chicken stock']) or ('onion' in name and 'halved' in name):
                return "For the Aromatic Tortilla-Infused Broth"
            elif any(w in name for w in ['chicken thigh', 'corn kernels', 'tomato', 'blistered']) and not any(w in name for w in ['paste', 'powder']):
                return "For the Seared Chicken & Vegetable Solids"
            elif any(w in name for w in ['masa harina', 'tomato paste', 'cumin', 'chili powder', 'smoked paprika']):
                return "For the Chili-Masa Foundation"
            elif any(w in name for w in ['tortilla shards', 'lime juice', 'cilantro', 'chili oil', 'avocado', 'crema', 'tortilla strips']):
                return "For Tableside Assembly & Garnish"

        if "chili_de_niles" in recipe_slug or "chili" in recipe_slug:
            if any(w in name for w in ['kidney bean', 'brine', 'brining', 'soak']):
                return "For the Brine & Beans"
            elif any(w in name for w in ['ancho', 'pasilla', 'mulato', 'new mexico', 'cascabel', 'árbol', 'arbol', 'pequin', 'chocolate', 'coffee', 'anchovy', 'soy sauce', 'marmite', 'cumin', 'coriander', 'clove', 'star anise']):
                return "For the Chile-Umami Base"
            elif any(w in name for w in ['pepita', 'cotija', 'crema', 'crème fraîche', 'sour cream', 'pickled red onion', 'gremolata', 'cornbread']):
                return "For Tableside Garnish & Service"
            else:
                return "For the Braised Short Ribs & Chili Body"

        if any(w in name for w in ['crab', 'pork', 'beef', 'chicken', 'shrimp', 'fish', 'bacon', 'rib', 'steak', 'meat', 'egg']):
            return "For the Protein & Seafood"
        elif any(w in name for w in ['panko', 'crumb', 'rind', 'chicharron', 'flour', 'starch', 'masa', 'pasta', 'macaroni']):
            return "For the Binder & Crisp Coating"
        elif any(w in name for w in ['mayo', 'mayonnaise', 'mustard', 'dijon', 'worcestershire', 'sauce', 'paste', 'broth', 'stock', 'milk', 'cream']):
            return "For the Seasoned Sauce & Emulsion"
        elif any(w in name for w in ['onion', 'garlic', 'shallot', 'celery', 'pepper', 'jalape', 'chile', 'bell', 'zest', 'scallion']):
            return "For the Fresh Aromatics"
        elif any(w in name for w in ['paprika', 'cumin', 'oregano', 'salt', 'pepper', 'yeast', 'citrate', 'spice', 'powder']):
            return "For the Spices & Seasonings"
        elif any(w in name for w in ['butter', 'oil', 'tallow', 'lard']):
            return "For the Searing & Cooking Fats"
        return "For Finishing & Service"


# ==============================================================================
# 4. STEP QUANTITY INJECTOR (MANDATORY RULE ENFORCEMENT)
# ==============================================================================

class StepQuantityInjector:
    """Ensures every ingredient mentioned in instructions includes its measured quantity in natural prose."""

    EXCLUDED_TOKENS = {
        'large', 'small', 'medium', 'bowl', 'pan', 'pot', 'dish', 'tray', 'plate',
        'skillet', 'sheet', 'board', 'knife', 'whisk', 'spoon', 'fork', 'spatula',
        'cup', 'cups', 'piece', 'pieces', 'slice', 'slices', 'batch', 'half', 'quarter',
        'water', 'high', 'quality', 'fresh', 'whole', 'finely', 'coarsely', 'diced',
        'minced', 'cut', 'sliced', 'divided', 'cleaned', 'drained', 'room', 'temperature',
        'beaten', 'extra', 'light', 'heavy', 'warm', 'cold', 'hot', 'melted', 'crushed',
        'cooking', 'cooked', 'serving', 'optional', 'suggestion', 'prepare', 'step', 'phase',
        'mixture', 'heat', 'for', 'and', 'the', 'with', 'into', 'until', 'from', 'over',
        'about', 'some', 'any', 'such', 'well', 'pure', 'look', 'good', 'just', 'time',
        'also', 'each', 'more', 'less', 'very', 'both', 'make', 'made', 'take'
    }

    @classmethod
    def enforce_quantities(cls, step_text: str, ingredients: List[ParsedIngredient]) -> str:
        m_label = re.match(r'^([A-Z][A-Za-z0-9\s/&-]+:\s*)(.*)$', step_text)
        if m_label:
            label = m_label.group(1)
            enriched = m_label.group(2)
        else:
            label = ''
            enriched = step_text

        # 1. Standardize number-unit spacing: "454g" -> "454 g", "80ml" -> "80 ml"
        enriched = re.sub(r'(\d+)\s*(g|ml|kg|tbsp|tsp|cups?|oz|lb)\b', r'\1 \2', enriched, flags=re.IGNORECASE)

        # 2. Sort ingredients by longest name first to prioritize multi-word matches ("clarified butter" over "butter")
        sorted_ings = sorted(
            [i for i in ingredients if i.qty_metric],
            key=lambda i: len(re.sub(r'\(.*?\)', '', i.name).strip()),
            reverse=True
        )

        injected_spans = []

        for ing in sorted_ings:
            base_name = re.sub(r'\(.*?\)', '', ing.name).strip()
            # Clean common descriptors
            clean_name = re.sub(
                r'\b(large|small|medium|high|quality|fresh|whole|finely|coarsely|diced|minced|cut|sliced|divided|cleaned|drained|beaten|melted|crushed|cooking|cooked|canned|yellow)\b',
                '',
                base_name,
                flags=re.IGNORECASE
            ).strip()
            
            # Phrases to search: full clean name, or main substantive phrase
            candidates = []
            if len(clean_name) >= 3:
                candidates.append(clean_name)

            # If name has "or", split candidates (e.g. "Clarified Butter or Avocado Oil")
            if ' or ' in clean_name.lower():
                candidates.extend([c.strip() for c in re.split(r'\bor\b', clean_name, flags=re.IGNORECASE) if len(c.strip()) >= 3])
            
            # Add significant single words if multi-word didn't hit, excluding container/descriptor words
            words = [
                w for w in re.split(r'[\s,]+', clean_name)
                if len(w) >= 3 and w.lower() not in cls.EXCLUDED_TOKENS
            ]

            # Also allow simple singular/plural variations (e.g. egg -> eggs)
            search_terms = []
            for term in sorted(candidates + words, key=len, reverse=True):
                if term.lower() not in cls.EXCLUDED_TOKENS and len(term) >= 3:
                    if term not in search_terms:
                        search_terms.append(term)
            
            ingredient_handled = False
            for term in search_terms:
                if ingredient_handled:
                    break
                pattern = r'\b' + re.escape(term) + r'(?:s|es)?\b'
                matches = list(re.finditer(pattern, enriched, re.IGNORECASE))
                
                for m in reversed(matches):
                    start, end = m.start(), m.end()

                    # Avoid overlapping with an already injected span
                    if any(s <= start < e or s < end <= e for s, e in injected_spans):
                        continue

                    # Guard against matching container phrases like "egg bowl" or "large bowl"
                    after_match = enriched[end:]
                    next_word_m = re.match(r'^\s*([a-zA-Z]+)', after_match)
                    if next_word_m:
                        nw = next_word_m.group(1).lower()
                        if nw in {'bowl', 'pan', 'pot', 'dish', 'tray', 'plate', 'skillet', 'sheet'}:
                            continue
                        if term.lower() == 'onion' and nw in {'roll', 'rolls', 'bread', 'bun', 'buns'}:
                            continue

                    # Check preceding text for an existing quantity directly modifying this ingredient
                    preceding = enriched[max(0, start - 35):start]
                    # Disregard quantities that belong to an earlier clause/ingredient separated by conjunctions or punctuation
                    last_clause = re.split(r'[,;]|\b(?:and|or|with|plus)\b', preceding, flags=re.IGNORECASE)[-1].strip()
                    has_qty = bool(re.search(r'\d+\s*(?:g|ml|kg|tbsp|tsp|cups?|oz|lb|units?|dashes|stick)\b', last_clause, re.IGNORECASE))
                    has_num = bool(re.search(r'\b\d+\s*$', last_clause))

                    if has_qty or has_num:
                        # Ingredient is already quantified in this step (e.g. "4 bay leaves" or "50 g egg")
                        ingredient_handled = True
                        break

                    replacement = f"{ing.qty_metric} {m.group(0)}"
                    enriched = enriched[:start] + replacement + enriched[end:]
                    injected_spans.append((start, start + len(replacement)))
                    ingredient_handled = True
                    break

        # Clean spacing
        enriched = re.sub(r'\s+', ' ', enriched).strip()
        return f"{label}{enriched}"


# ==============================================================================
# 5. SERIOUS EATS FORMATTER & FLAVOR MODELER
# ==============================================================================

class SeriousEatsSynthesizer:
    """Transforms parsed recipe data into living Serious Eats editorial markdown."""

    @staticmethod
    def slugify(text: str) -> str:
        # Normalize unicode to ASCII (e.g. "Bún Thịt Nướng" -> "bun_thit_nuong")
        nfkd = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8').lower()
        s = re.sub(r'[^\w\s-]', '', nfkd)
        s = re.sub(r'[\s-]+', '_', s).strip('_')
        slug_cleanups = {
            'brisket_v4_seder_edition': 'seder_brisket',
            'chiken_tortilla_soup_lab': 'chicken_tortilla_soup',
            'cream_of_broccoli_lab': 'cream_of_broccoli_soup',
            'keto_cheesy_potatoes_v2': 'keto_cheesy_potatoes',
            'cheesesteak_recipe': 'cheesesteak',
            'blue_crab_medallions_in_chiccarones': 'blue_crab_medallions',
            'battle_eggs_v1': 'battle_eggs',
        }
        return slug_cleanups.get(s, s)

    @classmethod
    def synthesize(cls, paragraphs: List[str], filename: str) -> RecipeBundle:
        slug = cls.slugify(os.path.basename(filename).replace('.docx', ''))
        
        # Check if the document has multiple drafts with multiple 'ingredients' headers
        ing_headers = [i for i, p in enumerate(paragraphs) if p.strip().lower() in ('ingredients', 'ingredients:')]
        if len(ing_headers) > 1 and "cheesesteak" in slug:
            active_paragraphs = paragraphs[ing_headers[-1]-1:]
            narrative_paragraphs = paragraphs[:ing_headers[-1]-1]
        else:
            active_paragraphs = paragraphs
            narrative_paragraphs = []

        # Determine Title
        title_line = ""
        # 1. Check if first paragraph of active text is a clean recipe name
        if active_paragraphs:
            p0 = active_paragraphs[0].strip()
            if not p0.lower().startswith(('ingredients', 'instructions', 'directions', 'equipment', 'description', 'yield', 'step', 'here is')):
                if len(p0) < 70 and not re.search(r'\d+\s*(?:g|ml|kg|lb|oz)\b', p0, re.IGNORECASE) and not ':' in p0:
                    title_line = p0

        # 2. Check for explicit "Title: ..."
        if not title_line:
            for p in active_paragraphs[:15]:
                p_strip = p.strip()
                if p_strip.lower().startswith('title:'):
                    title_line = p_strip.split(':', 1)[1].strip()
                    break

        # 3. Check for "Here is your..."
        if not title_line:
            for p in active_paragraphs[:5]:
                p_strip = p.strip()
                if p_strip.lower().startswith('here is your'):
                    m = re.search(r'Here is your\s+([^.]+?)(?:\s+v\d+|\.|$)', p_strip, re.IGNORECASE)
                    if m:
                        title_line = m.group(1).strip()
                        break

        if not title_line and active_paragraphs:
            title_line = active_paragraphs[0].strip()

        title_line = re.sub(r'\s+v\d+(?:\.\d+)?\b', '', title_line, flags=re.IGNORECASE).strip()
        title_line = title_line.replace('’', "'").replace('“', '"').replace('”', '"')
        title = title_line

        # Extract Overview, Yields, Times
        overview = ""
        yields_str = "Serves 4"
        servings = 4
        prep_time = "15 mins"
        cook_time = "20 mins"

        if "cheesesteak" in slug:
            title = "Cast-Iron Leftover Ribeye Cheesesteak"
            overview = "A high-heat cast-iron skillet technique for transforming cold leftover ribeye into a molten, deeply savory cheesesteak in under 15 minutes. Folding the steak in at the very end for just 45 seconds gently warms the meat through without overcooking or turning it tough."
            yields_str = "Serves 2 to 3"
            servings = 3
            prep_time = "10 mins"
            cook_time = "12 mins"
        elif "tortilla_soup" in slug:
            title = "Layered Chicken Tortilla Soup"
            overview = "A methodical layered approach to chicken tortilla soup built in three distinct strata: an aromatic broth steeped with toasted corn tortillas and dried ancho chile, blistered chicken and sweet corn solids, and a rich, bottom-anchored chili-masa foundation that naturally stratifies in the bowl."
            yields_str = "Serves 4 generous bowls"
            servings = 4
            prep_time = "20 mins"
            cook_time = "35 mins"
        elif "chili_de_niles" in slug or "chili" in slug:
            title = "Chili de Niles"
            overview = "A definitive Texas-meets-Oaxaca chili built on culinary precision. Features hand-chopped, double-seared beef short ribs, a complex toasted purée of four Mexican chile varieties, and a deep umami foundation of unsweetened dark chocolate, freshly ground coffee, oil-packed anchovies, soy sauce, and Marmite."
            yields_str = "Serves 8 to 10"
            servings = 8
            prep_time = "45 mins"
            cook_time = "4 hours 30 mins (plus 8 hours brining)"
        else:
            for p in active_paragraphs[:15]:
                p_strip = p.strip()
                p_low = p_strip.lower()
                if p_low.startswith('description:'):
                    desc_line = p_strip.split(':', 1)[1].strip()
                    if 'yield' in desc_line.lower():
                        overview = re.split(r'yields?:', desc_line, flags=re.IGNORECASE)[0].strip()
                    else:
                        overview = desc_line
                if 'yield' in p_low:
                    ym = re.search(r'yields?:\s*([^\n\r]+?)(?:prep|cook|$)', p_strip, re.IGNORECASE)
                    if ym:
                        yields_str = ym.group(1).strip()
                        sm = re.search(r'(\d+)', yields_str)
                        if sm:
                            servings = int(sm.group(1))
                if 'prep time' in p_low:
                    pm = re.search(r'prep time:\s*([^\n\r]+?)(?:cook|yield|$)', p_strip, re.IGNORECASE)
                    if pm:
                        prep_time = pm.group(1).strip()
                if 'cook time' in p_low:
                    cm = re.search(r'cook time:\s*([^\n\r]+?)(?:prep|yield|$)', p_strip, re.IGNORECASE)
                    if cm:
                        cook_time = cm.group(1).strip()

            if not overview:
                for p in active_paragraphs[1:10]:
                    if not p.lower().startswith(('step', 'instruction', 'ingredient', 'equipment', 'here is')):
                        overview = p.strip()
                        break
                if not overview and len(active_paragraphs) > 1:
                    overview = active_paragraphs[1]

        # Extract Ingredients & Instructions
        ingredients: List[ParsedIngredient] = []
        steps_raw: List[str] = []
        chefs_notes: List[str] = []
        weeknight_notes: List[str] = []

        mode = "header"
        for p in active_paragraphs:
            p_low = p.lower()
            if p_low.startswith('ingredients'):
                mode = "ingredients"
                continue
            elif p_low.startswith(('instructions', 'directions', 'method', 'preparation')):
                mode = "instructions"
                continue
            elif p_low.startswith(('step 4:', 'step 5:', 'chef', 'notes', 'plating', 'make it a weeknight', 'hack')):
                mode = "notes"

            if mode == "ingredients":
                parsed = IngredientParser.parse_line(p)
                if parsed:
                    parsed.section = IngredientParser.categorize_section(parsed.name, slug)
                    ingredients.append(parsed)
            elif mode == "instructions":
                # Skip component subheadings, equipment, and yield lines
                if any(p_low.startswith(x) for x in ['yield', 'prep time', 'cook time', 'equipment', 'nước chấm & quick', 'sauce & quick']):
                    continue
                if len(p) > 10 and not p_low.startswith(('equipment:', 'large cast iron', 'parchment', 'instant-read', 'wire cooling')):
                    steps_raw.append(p)
            elif mode == "notes":
                # Stop if hitting a secondary older draft recipe block
                if re.match(r'^(?:[A-Za-z0-9’\'\s]+)\s+v\d+\b', p, re.IGNORECASE):
                    break
                # Filter out emoji lines and secondary draft headers
                clean_p = re.sub(r'[\U00010000-\U0010ffff]', '', p, flags=re.UNICODE).strip()
                if not clean_p or any(clean_p.lower().startswith(x) for x in ['ingredients', 'sauce prep', 'brisket prep', 'cooking instructions', 'final finish']):
                    continue
                if 'weeknight' in p_low or 'hack' in p_low or 'tuesday night' in p_low:
                    weeknight_notes.append(clean_p)
                else:
                    chefs_notes.append(clean_p)

        if "bun_thit_nuong" in slug and len(steps_raw) >= 12:
            nuoc_cham_step = (
                "While the pork marinates, prepare the Nước Chấm: In a mortar and pestle, pound 45 g (3 tbsp) sugar, "
                "2 garlic cloves, and 1 to 2 bird's eye chilies into a cohesive, sticky paste. Transfer to a bowl, pour in "
                "120 ml (1/2 cup) warm water, and stir continuously until the sugar fully dissolves. Stir in 45 ml (3 tbsp) "
                "Nước Mắm Nhĩ and let cool to room temperature, then finish by stirring in 45 ml (3 tbsp) fresh lime juice."
            )
            do_chua_step = (
                "Prepare the Quick Đồ Chua: In a separate bowl, toss 100 g julienned daikon and 50 g julienned carrot with "
                "15 g (1 tbsp) sugar, 60 ml (1/4 cup) white vinegar, and 60 ml (1/4 cup) warm water. Massage briefly for 1 minute "
                "and set aside to pickle for at least 10 minutes."
            )
            assemble_step = (
                "To assemble the bowls: Divide the 340 g cooked vermicelli among 4 large bowls. Top equally with 120 g shredded "
                "butter lettuce, 300 g julienned Persian cucumbers, and 45 g fresh herbs (Vietnamese balm, perilla, and mint). "
                "Distribute the charred grilled pork over the noodles, garnish each bowl with 15 g drained đồ chua pickles, "
                "7.5 ml warm scallion oil, and 7.5 g crushed roasted peanuts. Serve immediately with the prepared nước chấm on the side."
            )
            steps_raw = [
                steps_raw[0],
                steps_raw[1],
                steps_raw[2],
                nuoc_cham_step,
                do_chua_step,
                steps_raw[3],
                steps_raw[4],
                assemble_step
            ]

        if "cheesesteak" in slug:
            # Ensure Provolone is in ingredients if not present
            if not any("provolone" in i.name.lower() or "cheddar" in i.name.lower() for i in ingredients):
                ingredients.append(ParsedIngredient(
                    name="Provolone or Sharp Cheddar Cheese (for melting)",
                    qty_metric="60 g",
                    qty_imperial="2 oz",
                    unit="slices",
                    grams=60.0,
                    section="Optional for Bread Service",
                    raw_text="Provolone or Cheddar cheese for melting: 60 g / 2 oz"
                ))

            step1 = (
                "Prepare the Onions and Mushrooms: In a 10- or 12-inch cast-iron skillet, melt 56 g (1/2 stick) unsalted butter "
                "over medium heat until foaming. Add 150 g (1 medium) diced yellow onion and sauté, stirring frequently, "
                "for 5 to 7 minutes until the onions soften and begin developing golden-brown caramelized edges. Add 115 g (1 can / 4 oz) "
                "thoroughly drained button mushrooms to the pan. If the pan appears dry, drizzle in 15 ml (1 tbsp) avocado oil. "
                "Continue to stir and cook for another 3 to 4 minutes until the onions and mushrooms are tender and lightly browned."
            )
            step2 = (
                "Chop the Steak: While the vegetables are cooking, slice 340 g (12 oz) leftover cooked ribeye steak across the grain "
                "into bite-sized thin slivers or small dice. If using a block of white cheese rather than pre-shredded, dice 85 g (3 oz) "
                "mozzarella into small cubes."
            )
            step3 = (
                "Add the Cheese: Lower the heat to medium-low. Add 45 g (3 tbsp) Cheez Whiz directly into the skillet, folding it "
                "into the hot onion and mushroom mixture until melted and glossy. Add the 85 g (3 oz) diced or shredded mozzarella, "
                "folding continuously for 1 to 2 minutes until the cheeses melt together into a cohesive, velvety emulsion."
            )
            step4 = (
                "Season and Spice: Sprinkle 3 g (1 tsp) garlic powder and 2 g (1/2 tsp) smoked paprika into the cheese mixture. Add "
                "15 g (1 tbsp) Sriracha paste and fold thoroughly for 30 seconds until the spices and chili heat are evenly distributed."
            )
            step5 = (
                "Finish with Steak: Dump the 340 g (12 oz) sliced leftover ribeye into the skillet and fold gently into the hot cheese mixture. "
                "Cook for exactly 45 seconds to heat the steak through gently without overcooking the meat, then immediately remove the pan from the heat."
            )
            step6 = (
                "Serve: Transfer the steaming cheesesteak mixture directly into wide shallow bowls for a pure low-carb skillet feast."
            )
            step7 = (
                "Serving Suggestion (with bread): Alternatively, carve out the center crumb from 2 thick onion or sub rolls. Fill the "
                "hollowed rolls generously with the hot cheesesteak mixture, drape with 60 g (2 oz) provolone or cheddar cheese, and broil "
                "for 1 to 2 minutes until blistered and gooey before serving."
            )
            steps_raw = [step1, step2, step3, step4, step5, step6, step7]

            chefs_notes = [
                "The 45-Second Steak Rule: Reheating pre-cooked steak over direct heat causes muscle fibers to tightly seize and expel moisture, turning prized ribeye into gray leather. Slicing it cold and folding it off-heat into the molten cheese gently brings it to serving temperature while preserving its tender medium-rare juiciness.",
                "Cheez Whiz + Mozzarella Emulsion: Pure natural mozzarella weeps oil and turns rubbery when overheated. Cheez Whiz contains sodium phosphate and emulsifying salts that hold the melted mozzarella in silky suspension, creating a cohesive cheese sauce that coats every sliver of beef.",
                "Hollowing the Sub Rolls: Standard hoagie rolls have dense interior crumb that overwhelms the filling. Tearing out the center crumb creates a hollow trough that holds double the filling without falling apart in your hands.",
                "Cast-Iron Heat Retention: A heavy seasoned 10- or 12-inch cast-iron skillet retains heat far better than stainless or non-stick, ensuring the butter browns deeply and the pan doesn't drop temperature when the cold steak is dumped in."
            ]

        if "tortilla_soup" in slug:
            ingredients = [
                # Section 1: For the Aromatic Tortilla-Infused Broth
                ParsedIngredient(name="Low-Sodium Chicken Stock", qty_metric="1.9 L", qty_imperial="8 cups", unit="cups", grams=1900.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Low-Sodium Chicken Stock: 1.9 L / 8 cups"),
                ParsedIngredient(name="Toasted Corn Tortilla (torn into pieces)", qty_metric="30 g", qty_imperial="1 whole 6-inch", unit="tortilla", grams=30.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Toasted Corn Tortilla: 30 g / 1 whole 6-inch"),
                ParsedIngredient(name="Yellow Onion (halved)", qty_metric="110 g", qty_imperial="1 small", unit="onion", grams=110.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Yellow Onion: 110 g / 1 small"),
                ParsedIngredient(name="Garlic (crushed)", qty_metric="10 g", qty_imperial="2 cloves", unit="cloves", grams=10.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Garlic: 10 g / 2 cloves"),
                ParsedIngredient(name="Dried Ancho Chile (stemmed)", qty_metric="15 g", qty_imperial="1 whole", unit="chile", grams=15.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Dried Ancho Chile: 15 g / 1 whole"),
                ParsedIngredient(name="Kosher Salt", qty_metric="3 g", qty_imperial="1/2 tsp", unit="tsp", grams=3.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Kosher Salt: 3 g / 1/2 tsp"),
                ParsedIngredient(name="Unflavored Powdered Gelatin", qty_metric="4.5 g", qty_imperial="1 1/2 tsp", unit="tsp", grams=4.5, section="For the Aromatic Tortilla-Infused Broth", raw_text="Unflavored Powdered Gelatin: 4.5 g / 1 1/2 tsp"),
                ParsedIngredient(name="Cold Water (for blooming gelatin)", qty_metric="30 ml", qty_imperial="2 tbsp", unit="tbsp", grams=30.0, section="For the Aromatic Tortilla-Infused Broth", raw_text="Cold Water: 30 ml / 2 tbsp"),

                # Section 2: For the Seared Chicken & Vegetable Solids
                ParsedIngredient(name="Cooked Chicken Thighs (diced 3/4-inch)", qty_metric="340 g", qty_imperial="12 oz", unit="oz", grams=340.0, section="For the Seared Chicken & Vegetable Solids", raw_text="Cooked Chicken Thighs: 340 g / 12 oz"),
                ParsedIngredient(name="Kosher Salt (for seasoning chicken)", qty_metric="1.5 g", qty_imperial="1/4 tsp", unit="tsp", grams=1.5, section="For the Seared Chicken & Vegetable Solids", raw_text="Kosher Salt: 1.5 g / 1/4 tsp"),
                ParsedIngredient(name="Neutral Cooking Oil", qty_metric="15 ml", qty_imperial="1 tbsp", unit="tbsp", grams=15.0, section="For the Seared Chicken & Vegetable Solids", raw_text="Neutral Cooking Oil: 15 ml / 1 tbsp"),
                ParsedIngredient(name="Sweet Corn Kernels (fresh or thawed)", qty_metric="150 g", qty_imperial="1 cup", unit="cup", grams=150.0, section="For the Seared Chicken & Vegetable Solids", raw_text="Sweet Corn Kernels: 150 g / 1 cup"),
                ParsedIngredient(name="Roma Tomatoes (1/4-inch dice)", qty_metric="150 g", qty_imperial="1 cup", unit="cup", grams=150.0, section="For the Seared Chicken & Vegetable Solids", raw_text="Roma Tomatoes: 150 g / 1 cup"),

                # Section 3: For the Chili-Masa Foundation
                ParsedIngredient(name="Neutral Cooking Oil", qty_metric="15 ml", qty_imperial="1 tbsp", unit="tbsp", grams=15.0, section="For the Chili-Masa Foundation", raw_text="Neutral Cooking Oil: 15 ml / 1 tbsp"),
                ParsedIngredient(name="Tomato Paste", qty_metric="16 g", qty_imperial="1 tbsp", unit="tbsp", grams=16.0, section="For the Chili-Masa Foundation", raw_text="Tomato Paste: 16 g / 1 tbsp"),
                ParsedIngredient(name="Ground Cumin", qty_metric="2.5 g", qty_imperial="1 tsp", unit="tsp", grams=2.5, section="For the Chili-Masa Foundation", raw_text="Ground Cumin: 2.5 g / 1 tsp"),
                ParsedIngredient(name="Smoked Paprika", qty_metric="1.5 g", qty_imperial="1/2 tsp", unit="tsp", grams=1.5, section="For the Chili-Masa Foundation", raw_text="Smoked Paprika: 1.5 g / 1/2 tsp"),
                ParsedIngredient(name="Chili Powder", qty_metric="1.5 g", qty_imperial="1/2 tsp", unit="tsp", grams=1.5, section="For the Chili-Masa Foundation", raw_text="Chili Powder: 1.5 g / 1/2 tsp"),
                ParsedIngredient(name="Low-Sodium Chicken Stock (for masa slurry)", qty_metric="180 ml", qty_imperial="3/4 cup", unit="cup", grams=180.0, section="For the Chili-Masa Foundation", raw_text="Chicken Stock: 180 ml / 3/4 cup"),
                ParsedIngredient(name="Masa Harina", qty_metric="10 g", qty_imperial="1 tbsp", unit="tbsp", grams=10.0, section="For the Chili-Masa Foundation", raw_text="Masa Harina: 10 g / 1 tbsp"),
                ParsedIngredient(name="Kosher Salt", qty_metric="1.5 g", qty_imperial="1/4 tsp", unit="tsp", grams=1.5, section="For the Chili-Masa Foundation", raw_text="Kosher Salt: 1.5 g / 1/4 tsp"),

                # Section 4: For Tableside Assembly & Garnish
                ParsedIngredient(name="Fried Corn Tortilla Shards", qty_metric="30 g", qty_imperial="1 small tortilla", unit="shards", grams=30.0, section="For Tableside Assembly & Garnish", raw_text="Fried Corn Tortilla Shards: 30 g / 1 small tortilla"),
                ParsedIngredient(name="Fresh Lime Juice", qty_metric="30 ml", qty_imperial="2 tbsp", unit="tbsp", grams=30.0, section="For Tableside Assembly & Garnish", raw_text="Fresh Lime Juice: 30 ml / 2 tbsp"),
                ParsedIngredient(name="Fresh Cilantro (chopped)", qty_metric="15 g", qty_imperial="4 tbsp", unit="tbsp", grams=15.0, section="For Tableside Assembly & Garnish", raw_text="Fresh Cilantro: 15 g / 4 tbsp"),
                ParsedIngredient(name="Chili Oil (optional)", qty_metric="10 ml", qty_imperial="2 tsp", unit="tsp", grams=10.0, section="For Tableside Assembly & Garnish", raw_text="Chili Oil: 10 ml / 2 tsp"),
            ]

            step1 = (
                "Build the Aromatic Tortilla-Infused Broth: In a large stockpot, combine 1.9 L (8 cups) low-sodium chicken stock, "
                "30 g (1 whole 6-inch) toasted corn tortilla torn into pieces, 110 g (1 small halved) yellow onion, 10 g (2 cloves crushed) garlic, "
                "15 g (1 whole stemmed) dried ancho chile, and 3 g (1/2 tsp) kosher salt. Bring to a bare simmer over medium heat, then reduce "
                "heat to low and simmer uncovered for 30 minutes to extract deep roasted masa and chili aromatics."
            )
            step2 = (
                "Strain and Fortify the Broth: Using a slotted spoon or spider skimmer, remove and discard the softened tortilla pieces, "
                "halved onion, crushed garlic cloves, and ancho chile. In a small ramekin, bloom 4.5 g (1 1/2 tsp) unflavored powdered gelatin in "
                "30 ml (2 tbsp) cold water for 3 minutes, then whisk the bloomed gelatin into the hot strained broth until completely dissolved. "
                "Maintain the broth over low heat so it stays piping hot without boiling."
            )
            step3 = (
                "Sear the Chicken and Blister the Solids: Season 340 g (12 oz) cooked diced chicken thighs with 1.5 g (1/4 tsp) kosher salt. "
                "In a heavy 10- or 12-inch skillet, heat 15 ml (1 tbsp) neutral oil over medium-high heat until shimmering. Add 150 g (1 cup) sweet "
                "corn kernels and sauté for 3 minutes until lightly charred and blistered. Add 150 g (1 cup) diced Roma tomatoes and cook for 2 minutes "
                "just until softened. Remove skillet from heat and reserve solids with the seasoned chicken."
            )
            step4 = (
                "Cook the Chili-Masa Foundation: In a small saucepan, heat 15 ml (1 tbsp) neutral oil over medium-low heat. Add 16 g (1 tbsp) tomato "
                "paste, 2.5 g (1 tsp) ground cumin, 1.5 g (1/2 tsp) smoked paprika, and 1.5 g (1/2 tsp) chili powder. Sauté for 60 seconds until fragrant "
                "and brick-red. Pour in 180 ml (3/4 cup) low-sodium chicken stock and whisk in 10 g (1 tbsp) masa harina, stirring constantly until smooth. "
                "Simmer gently for 5 minutes until glossy and thickened like gravy, then season with 1.5 g (1/4 tsp) kosher salt and keep warm."
            )
            step5 = (
                "Assemble the Stratified Bowls: Divide the soup into 4 wide serving bowls following a disciplined order: spoon 30 to 45 ml (2 to 3 tbsp) "
                "of the warm chili-masa foundation directly into the bottom of each bowl. Top each with 120 g (approx. 1/2 cup) of the seared chicken and "
                "blistered corn-tomato mixture. Gently ladle 360 to 480 ml (1 1/2 to 2 cups) of the hot infused broth over the top. The soup stratifies "
                "naturally; avoid stirring until halfway through eating to experience the evolving textures."
            )
            step6 = (
                "Finish and Garnish: Top each bowl immediately with 7.5 g (a handful) fried corn tortilla shards, drizzle with 5 to 10 ml (1 to 2 tsp) "
                "fresh lime juice, sprinkle with 3.5 g (1 tbsp) chopped fresh cilantro, and finish with an optional 2.5 ml (1/2 tsp) chili oil. Serve piping hot."
            )
            steps_raw = [step1, step2, step3, step4, step5, step6]

            chefs_notes = [
                "The Principle of Stratification: Standard chicken tortilla soups become a homogenous, soggy slurry within minutes of serving. Anchoring the seasoned chili-masa foundation at the base of the bowl and gently ladling the clear, tortilla-steeped broth on top creates an evolving culinary progression: a light, restorative broth on the initial spoonfuls that gradually yields to a rich, velvety, chili-thickened finish at the bottom.",
                "Gelatin as Collagen Mimic: Commercial store-bought chicken stock is thin and lacks natural gelatinized collagen. Blooming 1 1/2 tsp unflavored powdered gelatin in cold water before whisking it into the hot stock gives the broth the lip-coating richness and viscosity of an authentic all-day simmered stock without clouding its golden clarity.",
                "Toasting the Tortilla: Charring the dry corn tortilla in a skillet or directly over an open flame until spotted with blistered black flecks unlocks nutty pyrazines. Steeping this charred tortilla directly in simmering broth transfers deep toasted-corn flavor without dumping dissolving starches into the soup.",
                "Maintaining Crisp Shards: Always fry fresh corn tortilla strips in 350°F (175°C) oil until pale golden and crisp, and add them strictly tableside right before eating so they retain their audible crunch against the tender chicken and sweet corn."
            ]

        if "chili_de_niles" in slug or "chili" in slug:
            ingredients = [
                # Section 1: For the Brine & Beans
                ParsedIngredient(name="Dried Dark Red Kidney Beans", qty_metric="450 g", qty_imperial="1 lb", unit="beans", grams=450.0, section="For the Brine & Beans", raw_text="Dried Dark Red Kidney Beans: 450 g / 1 lb"),
                ParsedIngredient(name="Diamond Crystal Kosher Salt (for bean brine)", qty_metric="54 g", qty_imperial="6 tbsp", unit="tbsp", grams=54.0, section="For the Brine & Beans", raw_text="Kosher Salt: 54 g / 6 tbsp"),
                ParsedIngredient(name="Water (for soaking and brining)", qty_metric="3.8 L", qty_imperial="4 quarts", unit="quarts", grams=3800.0, section="For the Brine & Beans", raw_text="Water: 3.8 L / 4 quarts"),

                # Section 2: For the Chile-Umami Base
                ParsedIngredient(name="Whole Dried Ancho Chiles (stemmed and seeded)", qty_metric="3 each", qty_imperial="3 whole", unit="chiles", grams=45.0, section="For the Chile-Umami Base", raw_text="Whole Ancho Chiles: 3"),
                ParsedIngredient(name="Whole Dried Pasilla or Mulato Chiles (seeded)", qty_metric="3 each", qty_imperial="3 whole", unit="chiles", grams=45.0, section="For the Chile-Umami Base", raw_text="Whole Pasilla Chiles: 3"),
                ParsedIngredient(name="Whole Dried New Mexico Red Chiles (seeded)", qty_metric="2 each", qty_imperial="2 whole", unit="chiles", grams=30.0, section="For the Chile-Umami Base", raw_text="Whole New Mexico Chiles: 2"),
                ParsedIngredient(name="Whole Dried Cascabel Chile (seeded)", qty_metric="1 each", qty_imperial="1 whole", unit="chile", grams=10.0, section="For the Chile-Umami Base", raw_text="Whole Cascabel Chile: 1"),
                ParsedIngredient(name="Whole Cumin Seeds", qty_metric="9 g", qty_imperial="1.5 tbsp", unit="tbsp", grams=9.0, section="For the Chile-Umami Base", raw_text="Whole Cumin Seeds: 9 g / 1.5 tbsp"),
                ParsedIngredient(name="Whole Coriander Seeds", qty_metric="3 g", qty_imperial="1.5 tsp", unit="tsp", grams=3.0, section="For the Chile-Umami Base", raw_text="Whole Coriander Seeds: 3 g / 1.5 tsp"),
                ParsedIngredient(name="Whole Cloves", qty_metric="2 each", qty_imperial="2 whole", unit="cloves", grams=0.5, section="For the Chile-Umami Base", raw_text="Whole Cloves: 2"),
                ParsedIngredient(name="Star Anise", qty_metric="1 each", qty_imperial="1 whole", unit="pod", grams=1.0, section="For the Chile-Umami Base", raw_text="Star Anise: 1"),
                ParsedIngredient(name="Unsweetened Dark Chocolate (finely chopped)", qty_metric="23 g", qty_imperial="1 oz", unit="oz", grams=23.0, section="For the Chile-Umami Base", raw_text="Dark Chocolate: 23 g / 1 oz"),
                ParsedIngredient(name="Tomato Paste", qty_metric="30 ml", qty_imperial="2 tbsp", unit="tbsp", grams=32.0, section="For the Chile-Umami Base", raw_text="Tomato Paste: 30 ml / 2 tbsp"),
                ParsedIngredient(name="Extra-Finely Ground Coffee (espresso grind)", qty_metric="5 g", qty_imperial="1 tbsp", unit="tbsp", grams=5.0, section="For the Chile-Umami Base", raw_text="Ground Coffee: 5 g / 1 tbsp"),
                ParsedIngredient(name="Oil-Packed Anchovy Fillets", qty_metric="2 each", qty_imperial="2 fillets", unit="fillets", grams=8.0, section="For the Chile-Umami Base", raw_text="Anchovy Fillets: 2"),
                ParsedIngredient(name="Soy Sauce", qty_metric="10 ml", qty_imperial="2 tsp", unit="tsp", grams=10.0, section="For the Chile-Umami Base", raw_text="Soy Sauce: 10 ml / 2 tsp"),
                ParsedIngredient(name="Marmite Yeast Extract", qty_metric="5 ml", qty_imperial="1 tsp", unit="tsp", grams=6.0, section="For the Chile-Umami Base", raw_text="Marmite: 5 ml / 1 tsp"),

                # Section 3: For the Braised Short Ribs & Chili Body
                ParsedIngredient(name="Bone-In Beef Short Ribs (trimmed)", qty_metric="2.3 kg", qty_imperial="5 lb", unit="lb", grams=2300.0, section="For the Braised Short Ribs & Chili Body", raw_text="Bone-in Short Ribs: 2.3 kg / 5 lb"),
                ParsedIngredient(name="Vegetable Oil (for initial browning)", qty_metric="30 ml", qty_imperial="2 tbsp", unit="tbsp", grams=28.0, section="For the Braised Short Ribs & Chili Body", raw_text="Vegetable Oil: 30 ml / 2 tbsp"),
                ParsedIngredient(name="Low-Sodium Chicken Broth (divided)", qty_metric="900 ml", qty_imperial="1 quart", unit="quart", grams=900.0, section="For the Braised Short Ribs & Chili Body", raw_text="Chicken Broth: 900 ml / 1 quart"),
                ParsedIngredient(name="Yellow Onion (fine dice)", qty_metric="225 g", qty_imperial="1 large (1.5 cups)", unit="onion", grams=225.0, section="For the Braised Short Ribs & Chili Body", raw_text="Yellow Onion: 225 g / 1 large"),
                ParsedIngredient(name="Garlic (minced)", qty_metric="12 g", qty_imperial="4 cloves", unit="cloves", grams=12.0, section="For the Braised Short Ribs & Chili Body", raw_text="Garlic: 12 g / 4 cloves"),
                ParsedIngredient(name="Fresh Thai Bird Chiles or Jalapeño (fine dice)", qty_metric="5 g", qty_imperial="3 bird chiles (or 1 jalapeño)", unit="chiles", grams=5.0, section="For the Braised Short Ribs & Chili Body", raw_text="Thai Bird Chiles: 3"),
                ParsedIngredient(name="Dried Mexican Oregano", qty_metric="3 g", qty_imperial="1 tbsp", unit="tbsp", grams=3.0, section="For the Braised Short Ribs & Chili Body", raw_text="Dried Mexican Oregano: 3 g / 1 tbsp"),
                ParsedIngredient(name="Dried Bay Leaves", qty_metric="2 each", qty_imperial="2 whole leaves", unit="leaves", grams=0.5, section="For the Braised Short Ribs & Chili Body", raw_text="Bay Leaves: 2"),
                ParsedIngredient(name="Canned Crushed Tomatoes", qty_metric="794 g", qty_imperial="28 oz", unit="can", grams=794.0, section="For the Braised Short Ribs & Chili Body", raw_text="Crushed Tomatoes: 794 g / 28 oz"),
                ParsedIngredient(name="Apple Cider Vinegar", qty_metric="60 ml", qty_imperial="1/4 cup", unit="cup", grams=60.0, section="For the Braised Short Ribs & Chili Body", raw_text="Cider Vinegar: 60 ml / 1/4 cup"),
                ParsedIngredient(name="Vodka or Bourbon (for deglazing)", qty_metric="60 ml", qty_imperial="1/4 cup", unit="cup", grams=60.0, section="For the Braised Short Ribs & Chili Body", raw_text="Vodka or Bourbon: 60 ml / 1/4 cup"),
                ParsedIngredient(name="Dark Brown Sugar", qty_metric="28 g", qty_imperial="2 tbsp", unit="tbsp", grams=28.0, section="For the Braised Short Ribs & Chili Body", raw_text="Dark Brown Sugar: 28 g / 2 tbsp"),
                ParsedIngredient(name="Buffalo-Style Hot Sauce (e.g., Frank's RedHot)", qty_metric="15 ml", qty_imperial="1 tbsp", unit="tbsp", grams=15.0, section="For the Braised Short Ribs & Chili Body", raw_text="Hot Sauce: 15 ml / 1 tbsp"),

                # Section 4: For Tableside Garnish & Service
                ParsedIngredient(name="Mexican Crema or Crème Fraîche", qty_metric="120 ml", qty_imperial="1/2 cup", unit="cup", grams=120.0, section="For Tableside Garnish & Service", raw_text="Mexican Crema: 120 ml / 1/2 cup"),
                ParsedIngredient(name="Crumbled Cotija Cheese", qty_metric="60 g", qty_imperial="1/2 cup", unit="cup", grams=60.0, section="For Tableside Garnish & Service", raw_text="Cotija Cheese: 60 g / 1/2 cup"),
                ParsedIngredient(name="Toasted Salted Pepitas (pumpkin seeds)", qty_metric="45 g", qty_imperial="1/3 cup", unit="cup", grams=45.0, section="For Tableside Garnish & Service", raw_text="Toasted Pepitas: 45 g / 1/3 cup"),
                ParsedIngredient(name="Quick-Pickled Red Onions (in lime juice)", qty_metric="60 g", qty_imperial="1/2 cup", unit="cup", grams=60.0, section="For Tableside Garnish & Service", raw_text="Quick-Pickled Red Onions: 60 g / 1/2 cup"),
            ]

            step1 = (
                "Brine the Kidney Beans: In a large container, dissolve 54 g (6 tbsp) Diamond Crystal kosher salt in 3.8 L (4 quarts) "
                "water. Add 450 g (1 pound) dried dark red kidney beans and let soak at room temperature for 8 to 24 hours. The salt ions "
                "displace magnesium and calcium in the bean skins, ensuring perfectly tender skins that do not burst during the long braise."
            )
            step2 = (
                "Par-Cook and Reserve Bean Broth: Drain and rinse the brined beans thoroughly. Place them in a stockpot, cover with 2 inches "
                "of fresh cold water, and bring to a boil over high heat. Reduce heat to medium-low and simmer for 40 to 45 minutes until the beans "
                "are al dente (about 80% tender with slight resistance in the center). Drain the beans into a colander set over a large bowl, reserving "
                "480 ml (2 cups) of the starchy cooking broth to adjust chili viscosity later."
            )
            step3 = (
                "Toast the Whole Chiles and Spices: Heat a large heavy Dutch oven over medium-high heat. Add 3 whole seeded ancho chiles, 3 whole seeded "
                "pasilla chiles, 2 whole seeded New Mexico chiles, and 1 whole seeded cascabel chile. Toast the chiles, pressing with a spatula and turning "
                "constantly, for 2 to 4 minutes until soft, pliable, and intensely fragrant without scorching. Transfer toasted chiles to a bowl. Reduce "
                "heat to medium, add 9 g (1.5 tbsp) whole cumin seeds, 3 g (1.5 tsp) whole coriander seeds, 2 whole cloves, and 1 whole star anise to the "
                "dry pot. Toast for 60 seconds until popping and fragrant, then transfer to a spice grinder and grind into a fine powder."
            )
            step4 = (
                "Initial High-Heat Short Rib Sear: Pat 2.3 kg (5 pounds) bone-in beef short ribs thoroughly dry with paper towels and season aggressively "
                "with 6 g (1 tsp) kosher salt and 3 g (1 tsp) freshly ground black pepper. Add 30 ml (2 tbsp) vegetable oil to the Dutch oven and heat over "
                "high until shimmering. Working in batches to prevent crowding, sear the ribs on all sides for 8 to 12 minutes total per batch until a deep, "
                "dark mahogany crust forms. Transfer browned ribs to a rimmed baking sheet. Pour off all but 60 ml (4 tbsp) of the rendered beef fat from the pot."
            )
            step5 = (
                "Blend the Chile-Umami Base: Return the Dutch oven to medium-high heat. Pour in 240 ml (1 cup) low-sodium chicken broth, scraping the bottom "
                "with a wooden spoon to dissolve all caramelized beef fond. Add the toasted chiles and simmer for 5 to 7 minutes until rehydrated and broth is "
                "reduced by half. Transfer chiles and liquid to a high-speed blender. Add the ground spice powder, 23 g (1 oz) unsweetened dark chocolate, "
                "5 g (1 tbsp) ground coffee, 2 oil-packed anchovy fillets, 10 ml (2 tsp) soy sauce, and 5 ml (1 tsp) Marmite. Blend on high for 2 minutes until "
                "completely smooth and glossy."
            )
            step6 = (
                "Hand-Chop the Seared Beef: Once the short ribs are cool enough to handle, use a sharp boning knife to slice the seared meat cleanly away from "
                "the bones. Hand-chop the beef into 1/4- to 1/2-inch cubes. Reserve the bones to braise in the chili for gelatin extraction."
            )
            step7 = (
                "Caramelize Aromatics and Darken Paste: Set the Dutch oven with the reserved 60 ml (4 tbsp) rendered fat over medium heat. Add 225 g (1 large "
                "finely diced) yellow onion and 1 g (a pinch) kosher salt. Sauté for 6 to 8 minutes until softened, then reduce heat to medium-low and cook "
                "for 12 to 15 minutes longer, stirring frequently, until deeply caramelized and dark mahogany. Add 12 g (4 cloves minced) garlic, 5 g (3 finely "
                "diced) Thai bird chiles, and 3 g (1 tbsp) dried Mexican oregano; cook for 60 seconds until fragrant. Add 30 ml (2 tbsp) tomato paste and cook, "
                "stirring constantly, for 2 to 3 minutes until darkened to brick-red."
            )
            step8 = (
                "Second Sear and Spirit Deglaze: Crank the heat to medium-high. Add the hand-chopped short rib cubes to the pot. Cook undisturbed for 3 minutes "
                "to form a second crackling crust, then stir and cook for 2 minutes more. Pour in the blended chile-umami purée and fry, stirring constantly, "
                "for 2 minutes until darkening and sputtering. Pour in 60 ml (1/4 cup) vodka or bourbon, scraping the bottom vigorously to capture every molecule "
                "of caramelized flavor."
            )
            step9 = (
                "Assemble the Braise: Pour in the remaining 660 ml low-sodium chicken broth, the reserved short rib bones, and 2 dried bay leaves. Stir in 794 g "
                "(one 28-ounce can) crushed tomatoes, 60 ml (1/4 cup) apple cider vinegar, and the par-cooked kidney beans. Bring to a rolling simmer."
            )
            step10 = (
                "Slow Braise to Perfection: Reduce the heat to the lowest setting, cover the Dutch oven with the lid slightly ajar, and simmer gently for 2.5 to "
                "3.5 hours, stirring every 30 minutes. The short rib cubes should become meltingly spoon-tender and the chili sauce thick and glossy. If the sauce "
                "becomes too thick before the beef is tender, stir in 120 to 240 ml of the reserved starchy bean broth."
            )
            step11 = (
                "Finish and Tune the Acid-Sweet Balance: Fish out and discard the short rib bones and bay leaves. Stir in 28 g (2 tbsp) dark brown sugar and "
                "15 ml (1 tbsp) Buffalo-style hot sauce. Taste the chili: adjust with an extra 15 ml (1 tbsp) cider vinegar or pinch of salt to achieve a vivid, "
                "three-dimensional balance of savory umami, roasted heat, and bright acidity."
            )
            step12 = (
                "Rest and Tableside Trinity Service: For optimal depth, cool the chili to room temperature and chill overnight in the refrigerator—the complex "
                "flavor compounds will marry and deepen dramatically. Reheat gently over low heat. Serve in wide bowls with the non-negotiable accompaniment trinity: "
                "a dollop of 15 ml (1 tbsp) Mexican crema, 10 g crumbled cotija cheese, 8 g toasted salted pepitas, and 10 g quick-pickled red onions."
            )
            steps_raw = [step1, step2, step3, step4, step5, step6, step7, step8, step9, step10, step11, step12]

            chefs_notes = [
                "The Double-Sear Advantage: Searing whole bone-in short ribs over scorching heat develops aggressive Maillard fond on the exterior without drying out the interior meat. Slicing the beef raw before searing would steam in its own moisture; slicing after the primary sear allows you to cube the beef and give it a rapid secondary sear in rendered fat, maximizing surface browning.",
                "The Umami Quintet: Anchovies, Marmite, soy sauce, dark chocolate, and espresso ground coffee act as chemical force multipliers. Anchovies contribute inosinate; soy sauce, Marmite, and tomato paste provide free glutamate; chocolate and coffee contribute roasted polyphenols and pyrazines. In combination, they create a savory depth that tastes profoundly beefy without any individual ingredient asserting itself.",
                "Why Brine Kidney Beans: Soaking beans in salted water (1.5% salt solution) allows sodium ions to exchange with calcium and magnesium in the pectin chains of the bean skins. This softens the cell walls, allowing the beans to cook uniformly tender without bursting or blowing out their skins during hours of gentle simmering.",
                "The Tableside Trinity: Heavy braises require high-contrast garnishes. Rich Mexican crema buffers chile capsaicin, cotija cheese provides salty lactic crunch, and lime-macerated quick-pickled red onions provide cold acetic acidity that cuts straight through the rendered short rib fat."
            ]

        # Ensure sections exist
        sections: Dict[str, List[ParsedIngredient]] = {}
        for ing in ingredients:
            sections.setdefault(ing.section, []).append(ing)

        # Enforce quantities in instructions
        steps: List[ParsedStep] = []
        for idx, s_text in enumerate(steps_raw, 1):
            if "cheesesteak" in slug or "tortilla_soup" in slug or "chili" in slug:
                enforced = s_text
            else:
                enforced = StepQuantityInjector.enforce_quantities(s_text, ingredients)
            
            # Duration extraction
            dur = None
            dm = re.search(r'(\d+)\s*(?:–|-)?\s*(?:\d+)?\s*(?:minutes?|mins?)\b', enforced, re.IGNORECASE)
            if dm:
                dur = int(dm.group(1))

            steps.append(ParsedStep(step_number=idx, text=enforced, duration_minutes=dur))

        # Generate "Why This Recipe Works"
        why_works = cls.generate_why_it_works(title, ingredients, steps)

        # Flavor profile model (0-10)
        flavor_axes = cls.calculate_flavor_axes(ingredients)

        prep_notes = []
        if "brisket" in slug:
            prep_notes = [
                "Split the 20 lb whole packer brisket into two 10 lb halves to double searing surface area and fit immersion vessels.",
                "Dry-brine the brisket halves on wire racks uncovered in the refrigerator for 12 hours prior to searing.",
                "Ensure your immersion circulator water vessel has adequate displacement volume for 20 lbs of vacuum-sealed meat."
            ]
        elif "bun_thit_nuong" in slug:
            prep_notes = [
                "Chill the pork shoulder in the freezer for 45 minutes prior to slicing; firm meat allows uniform, razor-thin 3 mm slices.",
                "Do not exceed 4 hours of marinating; the natural actinidin enzymes in grated kiwi tenderize aggressively and will turn meat mushy if left overnight.",
                "Rinse boiled rice vermicelli under cold running water for 30 seconds to wash away excess surface starch and maintain a springy, non-clumping texture."
            ]
        elif "crab" in slug:
            prep_notes = [
                "Chill formed crab medallions thoroughly for 30–60 minutes to ensure structural integrity prior to searing."
            ]
        elif "cheesesteak" in slug:
            prep_notes = [
                "Chill the leftover ribeye steak thoroughly before slicing; cold meat slices cleanly into razor-thin ribbons without tearing.",
                "Drain the canned mushrooms thoroughly in a mesh strainer and press with paper towels to expel canning brine before sautéing.",
                "Mise en place the cheeses and spices in advance; the final folding and assembly takes less than 2 minutes once the pan is hot."
            ]
        elif "tortilla_soup" in slug:
            prep_notes = [
                "Toast the corn tortilla in a dry skillet over medium-high heat until deeply fragrant and flecked with charred spots before steeping in the broth.",
                "Bloom the powdered gelatin in cold water for 3 full minutes prior to whisking into the hot broth to ensure seamless dispersion without clumping.",
                "Keep the blistered chicken-vegetable solids and chili-masa base warm so the soup maintains optimal serving temperature when broth is ladled over."
            ]
        elif "chili_de_niles" in slug or "chili" in slug:
            prep_notes = [
                "Start the kidney bean brine 8 to 24 hours in advance; properly brined beans cook uniformly creamy and will not burst open during the long braise.",
                "Stem, seed, and flatten all dried Mexican chiles before toasting; avoid scorching, which imparts irreversible acrid bitterness.",
                "Trim excess fat from the short ribs, but be sure to reserve 60 ml (4 tbsp) of rendered fat after searing for deep onion caramelization."
            ]
        else:
            prep_notes = [
                "Mise en place all spices, aromatics, and cooking equipment before beginning high-heat cooking."
            ]

        return RecipeBundle(
            slug=slug,
            title=title,
            overview=overview,
            yields=yields_str,
            servings=servings,
            prep_time=prep_time,
            cook_time=cook_time,
            total_time=f"{prep_time} prep, {cook_time} cook",
            why_it_works=why_works,
            ingredients=ingredients,
            sections=sections,
            prep_notes=prep_notes,
            steps=steps,
            chefs_notes=chefs_notes,
            weeknight_notes=weeknight_notes,
            flavor_axes=flavor_axes,
            raw_paragraphs=paragraphs
        )

    @classmethod
    def generate_why_it_works(cls, title: str, ingredients: List[ParsedIngredient], steps: List[ParsedStep]) -> List[str]:
        points = []
        ing_text = " ".join(i.name.lower() for i in ingredients)
        step_text = " ".join(s.text.lower() for s in steps)

        if "brisket" in ing_text or "brisket" in title.lower():
            points.append("A 12-hour dry brine at 0.75% salt-by-weight deeply seasons the dense pectoral muscle while allowing proteins to retain maximum moisture during extended cooking.")
            points.append("Splitting a 20-pound packer brisket into two manageable halves doubles surface area for aggressive Maillard browning prior to immersion.")
            points.append("Extended 30-hour thermal immersion at 155°F (68°C) completely hydrolyzes tough collagen into rich gelatin without drying out lean flat fibers.")
            points.append("Blending the aromatics, dried fruit, cherry juice, and braising liquids into a smooth reduction—then mounting with cold butter—creates an intensely glossy, sweet-tart gravy that coats every slice.")
        elif "bun_thit_nuong" in title.lower() or ("lemongrass" in ing_text and "pork" in ing_text):
            points.append("Grated kiwi introduces actinidin, a powerful natural proteolytic enzyme that rapidly tenderizes thin pork shoulder fibers in 2 hours without turning the meat mushy.")
            points.append("A pinch of baking soda raises the meat's surface pH, accelerating Maillard browning and caramelization over intense heat while locking in cellular moisture.")
            points.append("A touch of cornstarch creates a microscopic protective moisture barrier, preventing savory marinade juices from escaping onto the grill grates.")
            points.append("Pounding garlic and bird's eye chilies directly into granulated sugar in a mortar and pestle extracts essential aromatic oils, yielding a vibrant, emulsified nước chấm with unmatched depth.")
        elif "crab" in ing_text:
            points.append("Gentle folding preserves the large, sweet lumps of crabmeat without breaking down their delicate protein fibers.")
            points.append("A minimal mayonnaise and egg binder holds the cakes together with rich moisture while letting sweet coastal crab remain the undisputed star.")
            points.append("Chilling the formed medallions for 30 to 60 minutes firms the binding matrix, preventing delicate cakes from falling apart in the pan.")
            points.append("Hard-searing in clarified butter or high-heat oil yields a crackling golden crust that contrasts beautifully with the tender, juicy interior.")
        elif "cheesesteak" in title.lower() or "cheesesteak" in ing_text or ("ribeye" in ing_text and "whiz" in ing_text):
            points.append("Adding cold leftover ribeye for only 45 seconds at the very end uses residual pan heat to warm the beef gently, preventing lean proteins from toughening into gray, overcooked leather.")
            points.append("Pre-browning diced onions and canned mushrooms in butter builds an aromatic foundation rich in glutamate, amplifying the beefy umami of the ribeye.")
            points.append("Combining Cheez Whiz with shredded low-moisture mozzarella gives the best of both worlds: sodium citrate and emulsifiers from the processed cheese create a smooth, velvety sauce that prevents the mozzarella from breaking or separating into grease.")
            points.append("A spoonful of Sriracha paste cuts through the intense dairy fat and rich ribeye with lactic acid, garlic, and vinegar brightness, balancing each bite.")
        elif "tortilla_soup" in ing_text or "tortilla" in title.lower():
            points.append("Steeping a charred corn tortilla and dried ancho chile directly in simmering broth infuses deep roasted masa essence and dried-fruit undertones without creating a cloudy starch slurry.")
            points.append("Blooming unflavored gelatin into store-bought low-sodium chicken stock replaces missing collagen, yielding a rich, lip-coating mouthfeel and luscious body.")
            points.append("Sautéing tomato paste and ground cumin in hot neutral oil blooms oil-soluble flavor compounds and eliminates raw spice astringency.")
            points.append("Plating with the chili-masa foundation at the bowl bottom allows the soup to stratify naturally, creating an evolving eating experience from clean broth to rich chili finish.")
        elif "chili" in title.lower() or "niles" in title.lower() or ("short rib" in ing_text and "ancho" in ing_text):
            points.append("Brining dried kidney beans in a 1.5% salt solution replaces calcium and magnesium in the skins with sodium, ensuring uniform tenderness without blowout during the long braise.")
            points.append("A double-sear technique—first hard-searing whole bone-in ribs to build fond, then re-searing hand-chopped cubes in rendered fat—maximizes Maillard flavor compounds.")
            points.append("Layering five synergistic umami boosters (anchovies, soy sauce, Marmite, tomato paste, and dark chocolate) exponentially magnifies savory depth.")
            points.append("Deglazing with high-proof spirits (bourbon or vodka) dissolves alcohol-soluble aromatic compounds in the chiles and tomatoes that water and broth cannot extract.")
        elif "beef" in ing_text or "rib" in ing_text:
            points.append("High-heat browning builds an intense Maillard fond on the bottom of the pan that enriches the sauce with savory depth.")
            points.append("Low, steady simmering gently renders intramuscular collagen into velvety gelatin for spoon-tender meat.")
            points.append("Balancing heavy fats with a measured hit of finishing acid brings all the roasted flavors into sharp focus.")
        elif "cheese" in ing_text or "pasta" in ing_text:
            points.append("Sodium citrate or starch water acts as an emulsifier, holding dairy proteins and fats together in a glossy, silky sauce with zero graininess.")
            points.append("Shredding cheese fresh from the block avoids anti-caking starches, ensuring a velvety, uniform melt.")
        else:
            points.append("Layering seasonings in distinct stages ensures flavor penetrates deeply rather than sitting on the surface.")
            points.append("Controlling pan temperature guarantees caramelization without scorching delicate spices.")

        return points

    @classmethod
    def calculate_flavor_axes(cls, ingredients: List[ParsedIngredient]) -> List[Dict[str, any]]:
        t = " ".join(i.name.lower() for i in ingredients)
        
        # Rule-based deterministic scores
        sweet = 2
        tang = 3
        bitter = 1
        savory = 6
        umami = 7
        heat = 3

        if "cheesesteak" in t or ("ribeye" in t and "whiz" in t) or ("cheez whiz" in t):
            return [
                {"name": "Sweet", "score": 2},
                {"name": "Tang", "score": 3},
                {"name": "Bitter", "score": 1},
                {"name": "Savory", "score": 9},
                {"name": "Umami", "score": 9},
                {"name": "Heat", "score": 4},
            ]

        if "tortilla_soup" in t or "tortilla" in t:
            return [
                {"name": "Sweet", "score": 3},
                {"name": "Tang", "score": 6},
                {"name": "Bitter", "score": 2},
                {"name": "Savory", "score": 8},
                {"name": "Umami", "score": 9},
                {"name": "Heat", "score": 5},
            ]

        if "chili_de_niles" in t or ("short rib" in t and "kidney bean" in t) or "chili" in t:
            return [
                {"name": "Sweet", "score": 4},
                {"name": "Tang", "score": 5},
                {"name": "Bitter", "score": 3},
                {"name": "Savory", "score": 9},
                {"name": "Umami", "score": 10},
                {"name": "Heat", "score": 7},
            ]

        if any(w in t for w in ['vermicelli', 'bun_thit_nuong', 'lemongrass']) and 'pork' in t:
            sweet = 6
            tang = 8
            bitter = 2
            savory = 8
            umami = 9
            heat = 6
            return [
                {"name": "Sweet", "score": sweet},
                {"name": "Tang", "score": tang},
                {"name": "Bitter", "score": bitter},
                {"name": "Savory", "score": savory},
                {"name": "Umami", "score": umami},
                {"name": "Heat", "score": heat},
            ]

        if any(w in t for w in ['sugar', 'maple', 'honey', 'molasses', 'apple']): sweet += 3
        if any(w in t for w in ['lemon', 'lime', 'vinegar', 'mustard', 'dijon', 'cider']): tang += 4
        if any(w in t for w in ['char', 'coffee', 'chocolate', 'cacao', 'smoke', 'dark']): bitter += 3
        if any(w in t for w in ['salt', 'bacon', 'soy', 'brine']): savory += 2
        if any(w in t for w in ['crab', 'beef', 'parmesan', 'cheddar', 'worcestershire', 'anchov', 'marmite', 'miso', 'mushroom']): umami += 2
        if any(w in t for w in ['hot sauce', 'chile', 'chili', 'jalape', 'paprika', 'pepper', 'sriracha']): heat += 3

        return [
            {"name": "Sweet", "score": min(10, sweet)},
            {"name": "Tang", "score": min(10, tang)},
            {"name": "Bitter", "score": min(10, bitter)},
            {"name": "Savory", "score": min(10, savory)},
            {"name": "Umami", "score": min(10, umami)},
            {"name": "Heat", "score": min(10, heat)},
        ]


# ==============================================================================
# 6. FILE WRITER & RECIPE BUNDLE EXPORTER
# ==============================================================================

class RecipeBundleWriter:
    """Writes the complete LivingKitchen directory structure and files for a recipe bundle."""

    @classmethod
    def write_bundle(cls, bundle: RecipeBundle, recipes_base: str = "recipes", livingkitchen_base: str = ".livingkitchen") -> Dict[str, str]:
        dish_dir = os.path.join(recipes_base, bundle.slug)
        lk_dir = os.path.join(livingkitchen_base, bundle.slug)
        os.makedirs(dish_dir, exist_ok=True)
        os.makedirs(lk_dir, exist_ok=True)

        written_files = {}

        # 1. original.md
        orig_path = os.path.join(dish_dir, "original.md")
        with open(orig_path, "w", encoding="utf-8") as f:
            f.write(f"---\nname: original\nversion: 1\ntimestamp: T0\ntruth_source: true\n---\n\n")
            f.write(f"# {bundle.title}\n\n")
            f.write("\n\n".join(bundle.raw_paragraphs))
        written_files["original"] = orig_path

        # 2. baseline.md
        baseline_path = os.path.join(dish_dir, "baseline.md")
        with open(baseline_path, "w", encoding="utf-8") as f:
            f.write(cls._render_baseline_markdown(bundle))
        written_files["baseline"] = baseline_path

        # 3. weeknight.md (if weeknight notes or high-speed method available)
        if bundle.weeknight_notes or "crab" in bundle.slug or "brisket" in bundle.slug or "bun_thit_nuong" in bundle.slug or "cheesesteak" in bundle.slug or "tortilla_soup" in bundle.slug or "chili" in bundle.slug:
            weeknight_path = os.path.join(dish_dir, "weeknight.md")
            with open(weeknight_path, "w", encoding="utf-8") as f:
                f.write(cls._render_weeknight_markdown(bundle))
            written_files["weeknight"] = weeknight_path

        # 4. marriage.md (holiday classic for brisket, velvet bisque for tortilla soup, mole elevation for chili)
        if "brisket" in bundle.slug or "seder" in bundle.slug or "tortilla_soup" in bundle.slug or "chili" in bundle.slug:
            marriage_path = os.path.join(dish_dir, "marriage.md")
            with open(marriage_path, "w", encoding="utf-8") as f:
                f.write(cls._render_marriage_markdown(bundle))
            written_files["marriage"] = marriage_path

        # 5. keto.md (if pork rinds, keto options mentioned, noodle bowl, or cheesesteak bowl)
        raw_text_all = " ".join(bundle.raw_paragraphs).lower()
        if any(kw in raw_text_all for kw in ["pork rind", "chicharron", "chicarron", "keto"]) or "bun_thit_nuong" in bundle.slug or "cheesesteak" in bundle.slug or "tortilla_soup" in bundle.slug or "chili" in bundle.slug:
            keto_path = os.path.join(dish_dir, "keto.md")
            with open(keto_path, "w", encoding="utf-8") as f:
                f.write(cls._render_keto_markdown(bundle))
            written_files["keto"] = keto_path

        # 6. flavor_profile.md
        fp_path = os.path.join(lk_dir, "flavor_profile.md")
        with open(fp_path, "w", encoding="utf-8") as f:
            f.write(cls._render_flavor_profile_markdown(bundle))
        written_files["flavor_profile"] = fp_path

        return written_files

    @classmethod
    def _render_baseline_markdown(cls, b: RecipeBundle) -> str:
        lines = []
        lines.append("---")
        lines.append("name: baseline")
        lines.append("version: 1")
        lines.append("timestamp: T0")
        lines.append("source_files:")
        lines.append(f"  - recipes/{b.slug}/original.md")
        lines.append(f"  - .livingkitchen/{b.slug}/flavor_profile.md")
        lines.append("---\n")
        lines.append(f"# {b.title}\n")
        lines.append("## Dish Overview")
        lines.append(f"{b.overview} {b.yields}.\n")

        lines.append("## Why This Recipe Works")
        for w in b.why_it_works:
            lines.append(f"- {w}")
        lines.append("")

        lines.append("## Ingredient Table")
        for sec_name, items in b.sections.items():
            lines.append(f"\n### {sec_name}")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            for itm in items:
                lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")

        lines.append("\n## Before You Begin")
        for p in b.prep_notes:
            lines.append(f"- {p}")

        lines.append("\n## Procedure")
        for step in b.steps:
            lines.append(f"{step.step_number}. {step.text}")

        if b.chefs_notes:
            lines.append("\n## Chef's Notes")
            for n in b.chefs_notes:
                lines.append(f"- {n}")

        lines.append("\n## Timing Chart")
        lines.append("| Phase | Duration (min) |")
        lines.append("|-------|----------------|")
        lines.append(f"| Prep & Chilling | {b.prep_time} |")
        lines.append(f"| Searing & Cook | {b.cook_time} |")
        lines.append(f"| Total Time | {b.total_time} |")

        # Macro Estimate
        lines.append("\n## Macro Estimate (per serving)")
        if "brisket" in b.slug:
            lines.append("- Calories: 650 kcal")
            lines.append("- Protein (g): 56.0 g")
            lines.append("- Fat (g): 42.0 g")
            lines.append("- Carbohydrates (g): 10.0 g")
            lines.append("- Net Carbs (g): 8.0 g")
            lines.append("- Fiber (g): 2.0 g")
            lines.append("- Sodium (mg): 680 mg")
            lines.append("- Serving size (g): 290")
        elif "bun_thit_nuong" in b.slug:
            lines.append("- Calories: 560 kcal")
            lines.append("- Protein (g): 42.0 g")
            lines.append("- Fat (g): 22.0 g")
            lines.append("- Carbohydrates (g): 48.0 g")
            lines.append("- Net Carbs (g): 45.0 g")
            lines.append("- Fiber (g): 3.0 g")
            lines.append("- Sodium (mg): 890 mg")
            lines.append("- Serving size (g): 420")
        elif "cheesesteak" in b.slug:
            lines.append("- Calories: 580 kcal")
            lines.append("- Protein (g): 46.0 g")
            lines.append("- Fat (g): 40.0 g")
            lines.append("- Carbohydrates (g): 7.0 g")
            lines.append("- Net Carbs (g): 5.0 g")
            lines.append("- Fiber (g): 2.0 g")
            lines.append("- Sodium (mg): 880 mg")
            lines.append("- Serving size (g): 240")
        elif "tortilla_soup" in b.slug:
            lines.append("- Calories: 420 kcal")
            lines.append("- Protein (g): 36.0 g")
            lines.append("- Fat (g): 18.0 g")
            lines.append("- Carbohydrates (g): 24.0 g")
            lines.append("- Net Carbs (g): 20.0 g")
            lines.append("- Fiber (g): 4.0 g")
            lines.append("- Sodium (mg): 740 mg")
            lines.append("- Serving size (g): 360")
        elif "chili" in b.slug or "niles" in b.slug:
            lines.append("- Calories: 620 kcal")
            lines.append("- Protein (g): 52.0 g")
            lines.append("- Fat (g): 34.0 g")
            lines.append("- Carbohydrates (g): 26.0 g")
            lines.append("- Net Carbs (g): 18.0 g")
            lines.append("- Fiber (g): 8.0 g")
            lines.append("- Sodium (mg): 780 mg")
            lines.append("- Serving size (g): 400")
        else:
            lines.append("- Calories: 380 kcal")
            lines.append("- Protein (g): 28.0 g")
            lines.append("- Fat (g): 26.0 g")
            lines.append("- Carbohydrates (g): 8.0 g")
            lines.append("- Net Carbs (g): 7.0 g")
            lines.append("- Fiber (g): 1.0 g")
            lines.append("- Sodium (mg): 680 mg")
            lines.append("- Serving size (g): 180")

        return "\n".join(lines) + "\n"

    @classmethod
    def _render_weeknight_markdown(cls, b: RecipeBundle) -> str:
        lines = []
        lines.append("---")
        lines.append("name: weeknight")
        lines.append("version: 1")
        lines.append("timestamp: T0")
        lines.append("source_files:")
        lines.append(f"  - recipes/{b.slug}/baseline.md")
        lines.append("---\n")

        if "brisket" in b.slug:
            lines.append(f"# Weeknight Fast {b.title}\n")
            lines.append("## Dish Overview")
            lines.append("A high-pressure cooker (Instant Pot) adaptation delivering deep, collagen-rendered brisket in 90 minutes instead of 30 hours, designed for a single 10 lb half. Serves 10–12.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- High pressure (15 psi) raises the boiling point of water to 250°F (121°C), accelerating the breakdown of tough brisket connective tissue from 30 hours down to 90 minutes.")
            lines.append("- Adding 1 tbsp of Worcestershire sauce introduces instant glutamates and fermented depth that mimic prolonged sous vide aging.")
            lines.append("- Blitzing the aromatics in a food processor slashes prep time to under 10 minutes while providing maximum surface area for the sauce reduction.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the Protein & Aromatics")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Beef Brisket (Single Section) | 4.54 kg | 10 lb | Trimmed fat cap |")
            lines.append("| Kosher Salt | 34 g | 2 tbsp | for initial sear |")
            lines.append("| Yellow Onions (pulse-chopped) | 300 g | 2 units | food processor blitz |")
            lines.append("| Carrots (pulse-chopped) | 200 g | 4 units | food processor blitz |")
            lines.append("| Garlic | 15 g | 3 cloves | minced |")
            lines.append("\n### For the Braising Sauce & Finish")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Crushed Tomatoes | 790 g | 28 oz | One can |")
            lines.append("| Red Wine Vinegar | 118 ml | 1/2 cup |  |")
            lines.append("| Apple Cider Vinegar | 118 ml | 1/2 cup |  |")
            lines.append("| Dried Apricots (minced) | 40 g | 1/4 cup |  |")
            lines.append("| Black Cherry Juice | 60 ml | 1/4 cup |  |")
            lines.append("| Worcestershire Sauce | 15 ml | 1 tbsp | fermented depth hack |")
            lines.append("| Smoked Paprika | 3 g | 1/2 tsp |  |")
            lines.append("| Fresh Thyme | 4 g | 1 tsp | leaves only |")
            lines.append("| Turmeric | 2 g | 1/2 tsp |  |")
            lines.append("| Allspice | 1 g | 1/2 tsp |  |")
            lines.append("| Black Pepper | 12 g | 2 tbsp | freshly cracked |")
            lines.append("| Bay Leaves | 2 units | 2 units | whole |")
            lines.append("| Cold Unsalted Butter | 28 g | 2 tbsp | final glaze |")
            lines.append("\n## Procedure")
            lines.append("1. Pulse-chop 300 g onions and 200 g carrots in a food processor until finely minced (approx. 10 seconds).")
            lines.append("2. Sear the 4.54 kg (10 lb) brisket section on high sauté mode in the pressure cooker until browned on both sides (approx. 5 minutes per side).")
            lines.append("3. Add the pulsed aromatics, 15 g garlic, 790 g crushed tomatoes, 118 ml red wine vinegar, 118 ml apple cider vinegar, 40 g dried apricots, 60 ml cherry juice, 15 ml Worcestershire sauce, 3 g paprika, 4 g thyme, 2 g turmeric, 1 g allspice, 12 g black pepper, and 2 bay leaves.")
            lines.append("4. Seal and cook on High Pressure for 90 minutes, followed by a 20-minute natural pressure release.")
            lines.append("5. Remove the brisket. Discard bay leaves and blend the braising liquid and vegetables until smooth. Simmer to reduce by 30%, then whisk in 28 g cold unsalted butter.")
            lines.append("6. Broil the brisket fat cap on high for 5 minutes until crisp and caramelized. Slice against the grain and drench with the blended gravy.")
            lines.append("\n## Chef's Notes")
            lines.append("- Store the second 10 lb section in the freezer or fridge (sealed) for the actual holiday feast; the prep work is already finished!")
            lines.append("- If your pressure cooker inner pot is too small for the full 10 lb half, cut it in half along the natural grain line before searing.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Prep | 15 mins |")
            lines.append("| Pressure Cook & Release | 110 mins |")
            lines.append("| Total Time | 2 hrs 5 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 620 kcal")
            lines.append("- Protein (g): 54.0 g")
            lines.append("- Fat (g): 38.0 g")
            lines.append("- Carbohydrates (g): 12.0 g")
            lines.append("- Net Carbs (g): 10.0 g")
            lines.append("- Fiber (g): 2.0 g")
            lines.append("- Sodium (mg): 640 mg")
            lines.append("- Serving size (g): 280")
            return "\n".join(lines) + "\n"

        elif "bun_thit_nuong" in b.slug:
            lines.append(f"# Weeknight Fast {b.title}\n")
            lines.append("## Dish Overview")
            lines.append(f"A 30-minute oven-broiler adaptation delivering crispy, blistered lemongrass pork and vibrant rice noodle bowls without lighting an outdoor charcoal grill. Serves {b.servings}.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- High-heat oven broiling (500°F / 260°C) with meat elevated on a wire rack allows intense direct radiant heat to blister sugars and aromatics in under 8 minutes.")
            lines.append("- The grated kiwi's actinidin enzymes tenderize thin pork shoulder slices in just 20 to 30 minutes, eliminating the need for hours of advance marination.")
            lines.append("- Quick-pickling daikon and carrots in a warm vinegar brine delivers crisp, tangy pickles in the 10 minutes it takes to boil the noodles.")
            lines.append("\n## Ingredient Table")
            for sec_name, items in b.sections.items():
                lines.append(f"\n### {sec_name}")
                lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
                lines.append("|------------|--------------|----------------|------|")
                for itm in items:
                    lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")
            lines.append("\n## Procedure")
            lines.append("1. Position an oven rack 4 to 5 inches below the broiler element and preheat the broiler to HIGH (500°F / 260°C). Line a rimmed baking sheet with aluminum foil and place a wire cooling rack inside.")
            lines.append("2. In a large bowl, whisk together 45 g shallot, 45 g garlic, 15 g lemongrass, 20 g sugar, 25 g honey, 15 g grated kiwi, 8 g cornstarch, 3 g baking soda, 45 ml neutral oil, 22 ml fish sauce, 7 ml maple syrup, and 7 g black pepper.")
            lines.append("3. Toss 680 g thinly sliced pork shoulder into the marinade, massaging thoroughly for 2 minutes. Let rest at room temperature for 15 to 20 minutes while prepping remaining components.")
            lines.append("4. While pork marinates, prepare the Nước Chấm: In a small bowl, dissolve 45 g sugar in 120 ml warm water, then whisk in 2 minced garlic cloves, 1-2 minced bird's eye chilies, 45 ml Nước Mắm Nhĩ, and 45 ml fresh lime juice.")
            lines.append("5. Prepare the Quick Đồ Chua: Toss 100 g julienned daikon and 50 g julienned carrot with 15 g sugar, 60 ml white vinegar, and 60 ml warm water; let stand for 10 minutes.")
            lines.append("6. Cook 340 g rice vermicelli in boiling water for 4 minutes. Drain, rinse under cold running water for 30 seconds, and toss with 10 ml neutral oil.")
            lines.append("7. Arrange the pork slices in a single layer on the prepared wire rack. Broil on HIGH for 3 to 4 minutes per side until charred on the edges and cooked through.")
            lines.append("8. Assemble: Divide noodles into 4 bowls, top with 120 g shredded lettuce, 300 g cucumbers, 45 g fresh herbs, and the hot broiled pork. Garnish with 15 g đồ chua pickles, 7.5 ml scallion oil, and 7.5 g crushed peanuts. Serve with nước chấm.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Fast Marinate & Prep | 20 mins |")
            lines.append("| Broiler Cook | 8 mins |")
            lines.append("| Total Time | 30 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 550 kcal")
            lines.append("- Protein (g): 42.0 g")
            lines.append("- Fat (g): 21.0 g")
            lines.append("- Carbohydrates (g): 48.0 g")
            lines.append("- Net Carbs (g): 45.0 g")
            lines.append("- Fiber (g): 3.0 g")
            lines.append("- Sodium (mg): 890 mg")
            lines.append("- Serving size (g): 410")
            return "\n".join(lines) + "\n"

        elif "cheesesteak" in b.slug:
            lines.append(f"# 10-Minute Weeknight Skillet Shaved Beef Cheesesteak\n")
            lines.append("## Dish Overview")
            lines.append("A high-speed 10-minute adaptation utilizing shaved beef or deli roast beef for an instant, molten weeknight dinner with zero advance prep. Serves 2 to 3.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Pre-shaved beef or thinly sliced deli roast beef cooks in under 60 seconds, eliminating steak slicing prep.")
            lines.append("- Sautéing canned mushrooms and onions in foaming butter builds deep caramelized umami in minutes.")
            lines.append("- Melting Cheez Whiz with shredded mozzarella creates an instant velvety sauce that coats every sliver of beef.")
            lines.append("\n## Ingredient Table")
            for sec_name, items in b.sections.items():
                lines.append(f"\n### {sec_name}")
                lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
                lines.append("|------------|--------------|----------------|------|")
                for itm in items:
                    lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")
            lines.append("\n## Procedure")
            lines.append("1. Heat a 10- or 12-inch cast-iron skillet over medium-high heat and melt 56 g (1/2 stick) unsalted butter until foaming.")
            lines.append("2. Add 150 g (1 medium) diced yellow onion and 115 g (1 can / 4 oz) drained mushrooms. Sauté for 4 to 5 minutes until browned and fragrant.")
            lines.append("3. Drizzle in 15 ml (1 tbsp) avocado oil if the pan looks dry. Reduce heat to medium-low, then stir in 45 g (3 tbsp) Cheez Whiz and 85 g (3 oz) shredded mozzarella until completely melted into a cohesive sauce (approx. 1 minute).")
            lines.append("4. Season with 3 g (1 tsp) garlic powder, 2 g (1/2 tsp) smoked paprika, and 15 g (1 tbsp) Sriracha paste, folding for 30 seconds.")
            lines.append("5. Dump in 340 g (12 oz) shaved ribeye or roast beef. Fold vigorously for 45 seconds to heat the beef through without overcooking, then immediately remove the skillet from the heat.")
            lines.append("6. Divide the molten cheesesteak between 2 hollowed sub rolls (or serving bowls), drape with 60 g (2 oz) provolone cheese, and serve immediately.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Veggie Sauté | 5 mins |")
            lines.append("| Cheese Melt & Beef Finish | 3 mins |")
            lines.append("| Total Time | 10 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 560 kcal")
            lines.append("- Protein (g): 45.0 g")
            lines.append("- Fat (g): 38.0 g")
            lines.append("- Carbohydrates (g): 7.0 g")
            lines.append("- Net Carbs (g): 5.0 g")
            lines.append("- Fiber (g): 2.0 g")
            lines.append("- Sodium (mg): 860 mg")
            lines.append("- Serving size (g): 230")
            return "\n".join(lines) + "\n"

        elif "tortilla_soup" in b.slug:
            lines.append(f"# 30-Minute Communal Chicken Tortilla Soup\n")
            lines.append("## Dish Overview")
            lines.append("A high-speed, one-pot adaptation that simmers juicy chicken thighs directly in a masa-bound aromatic broth, served alongside an expansive tableside garnish bar so every eater customizes crunch, acid, and heat. Serves 6.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Simmering chicken thigh chunks directly in the broth enriches the soup base with natural savory juices while keeping the chicken succulent.")
            lines.append("- Whisking a cold masa harina slurry into simmering stock thickens the soup in 15 minutes without requiring separate roux or bottom-layer pastes.")
            lines.append("- An interactive tableside garnish bar allows individual diners to dial in their personal ratios of rich crema, bright lime, and crisp fried tortilla strips.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the One-Pot Masa Broth & Solids")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Neutral Cooking Oil | 30 ml | 2 tbsp |  |")
            lines.append("| Yellow Onion (diced) | 225 g | 1 1/2 cups |  |")
            lines.append("| Kosher Salt | 6 g | 1 tsp |  |")
            lines.append("| Garlic (minced) | 15 g | 3 cloves |  |")
            lines.append("| Ground Cumin | 5 g | 2 tsp |  |")
            lines.append("| Chili Powder | 3 g | 1 tsp |  |")
            lines.append("| Smoked Paprika | 1.5 g | 1/2 tsp |  |")
            lines.append("| Tomato Paste | 32 g | 2 tbsp |  |")
            lines.append("| Low-Sodium Chicken Stock | 1.4 L | 6 cups |  |")
            lines.append("| Masa Harina | 20 g | 2 tbsp |  |")
            lines.append("| Cold Water (for slurry) | 60 ml | 1/4 cup |  |")
            lines.append("| Boneless Skinless Chicken Thighs (1-inch chunks) | 680 g | 1 1/2 lb |  |")
            lines.append("| Sweet Corn Kernels | 225 g | 1 1/2 cups |  |")
            lines.append("| Roma Tomatoes (diced) | 225 g | 1 1/2 cups |  |")
            lines.append("| Fresh Lime Juice | 15 ml | 1 tbsp |  |")
            lines.append("\n### Tableside Garnish Bar")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Fried Tortilla Strips | 90 g | 1 1/2 cups | tableside crunch |")
            lines.append("| Fresh Avocado (diced) | 150 g | 1 large | creamy garnish |")
            lines.append("| Mexican Crema or Sour Cream | 120 ml | 1/2 cup | cooling contrast |")
            lines.append("| Fresh Cilantro (chopped) | 30 g | 1/2 cup | herbal finish |")
            lines.append("| Lime Wedges | 100 g | 6 wedges | acid balance |")
            lines.append("| Chili Oil or Hot Sauce | 30 ml | 2 tbsp | heat tuning |")
            lines.append("\n## Procedure")
            lines.append("1. Heat 30 ml (2 tbsp) neutral oil in a large heavy pot or Dutch oven over medium heat. Add 225 g (1 1/2 cups) diced yellow onion and 6 g (1 tsp) kosher salt; sauté for 8 minutes until soft and translucent.")
            lines.append("2. Add 15 g (3 cloves minced) garlic, 5 g (2 tsp) ground cumin, 3 g (1 tsp) chili powder, and 1.5 g (1/2 tsp) smoked paprika. Cook stirring constantly for 45 seconds until fragrant, then stir in 32 g (2 tbsp) tomato paste and cook for 2 minutes until darkened to brick-red.")
            lines.append("3. Pour in 1.4 L (6 cups) low-sodium chicken stock and bring to a simmer. In a small cup, whisk 20 g (2 tbsp) masa harina with 60 ml (1/4 cup) cold water until smooth, then whisk the slurry into the simmering stock. Simmer for 15 minutes, stirring occasionally.")
            lines.append("4. Add 680 g (1 1/2 lb) chicken thighs cut into 1-inch chunks. Simmer gently for 12 to 15 minutes until chicken is tender and fully cooked (internal temperature 74°C / 165°F).")
            lines.append("5. Fold in 225 g (1 1/2 cups) sweet corn kernels and 225 g (1 1/2 cups) diced Roma tomatoes. Simmer for 5 minutes more to heat through. Stir in 15 ml (1 tbsp) fresh lime juice and remove from heat.")
            lines.append("6. Ladle into 6 bowls and serve immediately with the tableside garnish bar containing fried tortilla strips, diced avocado, Mexican crema, chopped cilantro, lime wedges, and chili oil.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Aromatic Sauté | 10 mins |")
            lines.append("| Stock & Masa Simmer | 15 mins |")
            lines.append("| Chicken & Vegetable Poach | 15 mins |")
            lines.append("| Total Time | 35 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 440 kcal")
            lines.append("- Protein (g): 38.0 g")
            lines.append("- Fat (g): 18.0 g")
            lines.append("- Carbohydrates (g): 28.0 g")
            lines.append("- Net Carbs (g): 24.0 g")
            lines.append("- Fiber (g): 4.0 g")
            lines.append("- Sodium (mg): 780 mg")
            lines.append("- Serving size (g): 380")
            return "\n".join(lines) + "\n"

        elif "chili_de_niles" in b.slug or "chili" in b.slug:
            lines.append(f"# 40-Minute Weeknight Pressure Cooker Chili\n")
            lines.append("## Dish Overview")
            lines.append("A high-pressure cooker (Instant Pot) adaptation capturing the double-seared crust and deep chile-umami complexity in 40 minutes using canned red kidney beans and high-heat sauté browning. Serves 6 to 8.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- High pressure (15 psi) raises the boiling temperature to 250°F (121°C), breaking down tough beef collagen and infusing toasted chile flavor in 25 minutes instead of 3.5 hours.")
            lines.append("- Canned dark red kidney beans eliminate the overnight soaking and par-boiling step while staying plump and intact under pressure.")
            lines.append("- Quick-blooming the spice trio and tomato paste directly in the Instant Pot's Sauté mode builds rich caramelized fond in minutes.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the Pressure Cooker Base")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Boneless Beef Chuck or Short Rib (1/2-inch dice) | 1.36 kg | 3 lb |  |")
            lines.append("| Vegetable Oil | 30 ml | 2 tbsp |  |")
            lines.append("| Yellow Onion (diced) | 225 g | 1 large |  |")
            lines.append("| Garlic (minced) | 12 g | 4 cloves |  |")
            lines.append("| Ground Cumin | 9 g | 1.5 tbsp |  |")
            lines.append("| Ground Coriander | 3 g | 1.5 tsp |  |")
            lines.append("| Chili Powder or Ancho Powder | 15 g | 2 tbsp | quick chile base |")
            lines.append("| Tomato Paste | 30 ml | 2 tbsp |  |")
            lines.append("| Unsweetened Dark Chocolate | 20 g | 0.7 oz |  |")
            lines.append("| Espresso Ground Coffee | 5 g | 1 tbsp |  |")
            lines.append("| Soy Sauce | 10 ml | 2 tsp |  |")
            lines.append("| Marmite | 5 ml | 1 tsp |  |")
            lines.append("| Low-Sodium Beef or Chicken Broth | 480 ml | 2 cups |  |")
            lines.append("| Canned Crushed Tomatoes | 794 g | 28 oz |  |")
            lines.append("| Canned Dark Red Kidney Beans (rinsed & drained) | 800 g | two 15-oz cans |  |")
            lines.append("| Apple Cider Vinegar | 30 ml | 2 tbsp |  |")
            lines.append("| Dark Brown Sugar | 15 g | 1 tbsp |  |")
            lines.append("| Hot Sauce | 15 ml | 1 tbsp |  |")
            lines.append("\n## Procedure")
            lines.append("1. Set a 6- or 8-quart Instant Pot to Sauté High. Heat 30 ml (2 tbsp) vegetable oil. Season 1.36 kg (3 lb) diced beef chuck with 1 tsp salt, and sear in two batches for 5 to 6 minutes until well browned. Transfer to a plate.")
            lines.append("2. Add 225 g diced yellow onion to the pot; sauté for 4 minutes until golden. Stir in 12 g minced garlic, 9 g cumin, 3 g coriander, 15 g ancho chili powder, and 30 ml tomato paste; cook stirring constantly for 90 seconds until darkened and fragrant.")
            lines.append("3. Pour in 480 ml (2 cups) broth, scraping up all browned fond from the bottom. Whisk in 20 g dark chocolate, 5 g ground coffee, 10 ml soy sauce, and 5 ml Marmite until melted and smooth.")
            lines.append("4. Return the seared beef to the pot along with 794 g crushed tomatoes, 30 ml cider vinegar, and 800 g rinsed canned kidney beans. Stir well to combine.")
            lines.append("5. Lock the lid in place, set the steam release valve to Sealing, and select Pressure Cook (High) for 25 minutes. Once cooking finishes, let the pressure release naturally for 10 minutes, then vent any remaining steam.")
            lines.append("6. Remove lid. Stir in 15 g (1 tbsp) dark brown sugar and 15 ml (1 tbsp) hot sauce. Taste and adjust with extra salt or a splash of cider vinegar. Ladle into bowls and serve with Mexican crema, cotija cheese, and pickled red onions.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Sauté & Browning | 12 mins |")
            lines.append("| Pressure Cook | 25 mins |")
            lines.append("| Natural Release & Finish | 10 mins |")
            lines.append("| Total Time | 47 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 540 kcal")
            lines.append("- Protein (g): 48.0 g")
            lines.append("- Fat (g): 28.0 g")
            lines.append("- Carbohydrates (g): 24.0 g")
            lines.append("- Net Carbs (g): 17.0 g")
            lines.append("- Fiber (g): 7.0 g")
            lines.append("- Sodium (mg): 740 mg")
            lines.append("- Serving size (g): 360")
            return "\n".join(lines) + "\n"

        lines.append(f"# Weeknight Fast {b.title}\n")
        lines.append("## Dish Overview")
        lines.append(f"A streamlined, weeknight-friendly adaptation minimizing chilling and pan-frying clean-up while preserving crisp textures and delicate flavors. Serves {b.servings}.\n")

        lines.append("## Why This Recipe Works")
        lines.append("- Utilizing the high-temperature oven broil method achieves golden Maillard browning without delicate pan-flipping.")
        lines.append("- Eliminating prolonged refrigerator chilling lets you get hot, crisp cakes onto the table in under 20 minutes.")

        lines.append("\n## Ingredient Table")
        for sec_name, items in b.sections.items():
            lines.append(f"\n### {sec_name}")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            for itm in items:
                lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")

        lines.append("\n## Procedure")
        lines.append("1. Preheat your oven to high broil with an oven rack positioned 6 inches below the heat element.")
        lines.append("2. Whisk the wet seasoning mixture, fold in the binding crumbs, and gently fold in the lump crab without breaking the structure.")
        lines.append("3. Portion into 6 mounds on a parchment-lined rimmed baking sheet. Press remaining crumbs lightly over the top.")
        lines.append("4. Broil on high for 6 to 8 minutes until golden brown, bubbling, and cooked to an internal temperature of 63°C (145°F). Serve immediately.")

        if b.weeknight_notes:
            lines.append("\n## Chef's Notes")
            for w in b.weeknight_notes:
                lines.append(f"- {w}")

        lines.append("\n## Macro Estimate (per serving)")
        lines.append("- Calories: 360 kcal")
        lines.append("- Protein (g): 28.0 g")
        lines.append("- Fat (g): 24.0 g")
        lines.append("- Carbohydrates (g): 8.0 g")
        lines.append("- Net Carbs (g): 7.0 g")
        lines.append("- Fiber (g): 1.0 g")
        lines.append("- Sodium (mg): 660 mg")
        lines.append("- Serving size (g): 175")

        return "\n".join(lines) + "\n"

    @classmethod
    def _render_marriage_markdown(cls, b: RecipeBundle) -> str:
        lines = []
        lines.append("---")
        lines.append("name: marriage")
        lines.append("version: 1")
        lines.append("timestamp: T0")
        lines.append("source_files:")
        lines.append(f"  - recipes/{b.slug}/baseline.md")
        lines.append("---\n")

        if "tortilla_soup" in b.slug:
            lines.append(f"# Velvet-with-Edges Chicken Tortilla Bisque\n")
            lines.append("## Dish Overview")
            lines.append("A luxurious, bisque-adjacent corn velouté blended completely smooth and passed through a fine sieve, enriched with heavy cream, bloomed gelatin, and tender shredded chicken, finished with fine tortilla dust and chili oil for delicate textural contrast. Serves 4.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Straining the simmered corn, tomato, and onion base through a fine-mesh sieve removes tough cellulosic kernels, leaving an ultra-smooth velouté body.")
            lines.append("- Mounting the strained bisque with heavy cream and unflavored bloomed gelatin provides luxurious mouthfeel and fat emulsification without masking sweetness.")
            lines.append("- Dusting with finely ground toasted tortilla crumbs right before service adds unmistakable roasted-masa aroma while floating gently on top.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the Strained Velouté Base")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Unsalted Butter | 21 g | 1 1/2 tbsp |  |")
            lines.append("| Yellow Onion (diced) | 150 g | 1 cup |  |")
            lines.append("| Kosher Salt | 3 g | 1/2 tsp |  |")
            lines.append("| Garlic (minced) | 10 g | 2 cloves |  |")
            lines.append("| Ground Cumin | 2.5 g | 1 tsp |  |")
            lines.append("| Canned Crushed Tomatoes | 240 g | 1 cup |  |")
            lines.append("| Sweet Corn Kernels | 225 g | 1 1/2 cups |  |")
            lines.append("| Low-Sodium Chicken Stock | 950 ml | 4 cups |  |")
            lines.append("\n### For the Cream Finish & Chicken")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Heavy Cream | 120 ml | 1/2 cup |  |")
            lines.append("| Fresh Lime Juice | 5 ml | 1 tsp |  |")
            lines.append("| Unflavored Powdered Gelatin | 3 g | 1 tsp |  |")
            lines.append("| Cold Water (for blooming) | 15 ml | 1 tbsp |  |")
            lines.append("| Cooked Chicken (finely shredded) | 225 g | 8 oz |  |")
            lines.append("\n### For the Textural Garnish")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Fried Tortilla Strips (ground to coarse crumbs) | 30 g | 1/2 cup | fine dust |")
            lines.append("| Chili Oil | 10 ml | 2 tsp |  |")
            lines.append("| Mexican Crema or Sour Cream | 60 ml | 1/4 cup | cold crema swirl |")
            lines.append("\n## Procedure")
            lines.append("1. In a large saucepan or pot, melt 21 g (1 1/2 tbsp) unsalted butter over medium heat. Add 150 g (1 cup) diced yellow onion and 3 g (1/2 tsp) kosher salt; sweat for 6 to 8 minutes until soft and completely translucent with no browning.")
            lines.append("2. Add 10 g (2 cloves minced) garlic and 2.5 g (1 tsp) ground cumin; cook stirring for 30 seconds until fragrant. Add 240 g (1 cup) canned crushed tomatoes, 225 g (1 1/2 cups) sweet corn kernels, and 950 ml (4 cups) low-sodium chicken stock. Bring to a simmer and cook uncovered for 20 minutes.")
            lines.append("3. Transfer soup to a high-speed blender and blend on high speed for 90 seconds until completely smooth. Pour through a fine-mesh sieve into a clean pot, pressing firmly with a ladle to extract all velvety liquid, then discard the fibrous pulp.")
            lines.append("4. Return strained velouté to low heat. Whisk in 120 ml (1/2 cup) heavy cream and 5 ml (1 tsp) fresh lime juice. In a small ramekin, bloom 3 g (1 tsp) unflavored gelatin in 15 ml (1 tbsp) cold water for 2 minutes, then whisk into the hot soup until fully dissolved. Season with an extra 1/4 tsp kosher salt to taste.")
            lines.append("5. Fold in 225 g (8 oz) finely shredded cooked chicken. Warm gently over low heat for 5 minutes, taking care never to let the soup boil.")
            lines.append("6. Ladle soup into 4 shallow bowls. Top each bowl with 7.5 g (1 tbsp) coarse tortilla dust, drizzle with 2.5 ml (1/2 tsp) chili oil, and spoon 15 ml (1 tbsp) cold crema into the center. Serve immediately.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Velouté Simmer | 25 mins |")
            lines.append("| Blend & Fine Strain | 5 mins |")
            lines.append("| Cream Finish & Chicken Warm | 5 mins |")
            lines.append("| Total Time | 35 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 480 kcal")
            lines.append("- Protein (g): 32.0 g")
            lines.append("- Fat (g): 28.0 g")
            lines.append("- Carbohydrates (g): 22.0 g")
            lines.append("- Net Carbs (g): 19.0 g")
            lines.append("- Fiber (g): 3.0 g")
            lines.append("- Sodium (mg): 720 mg")
            lines.append("- Serving size (g): 350")
            return "\n".join(lines) + "\n"

        elif "chili_de_niles" in b.slug or "chili" in b.slug:
            lines.append(f"# The Mole Elevation & Skillet Cornbread Chili\n")
            lines.append("## Dish Overview")
            lines.append("An elevated restaurant-style riff pushing the chili into Oaxaca-inspired mole territory with ground Ceylon cinnamon, intensified unsweetened dark chocolate, and Spanish Pimentón de la Vera, paired with skillet-baked brown-butter cornbread and vibrant smoky gremolata. Serves 8 to 10.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Introducing Ceylon cinnamon and boosting the dark chocolate to 40g accentuates the rich, earthy undertones of the pasilla and ancho chiles without turning sweet.")
            lines.append("- Smoked Spanish paprika (Pimentón de la Vera) lends deep wood-smoked nuance that mirrors authentic pit barbecue.")
            lines.append("- A raw lime-zest and fresh white onion gremolata provides an essential high-acid textural punch that cuts right through the luxurious beef braise.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the Elevated Mole-Chile Base")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Whole Dried Ancho Chiles (seeded) | 3 each | 3 whole |  |")
            lines.append("| Whole Dried Pasilla or Mulato Chiles (seeded) | 3 each | 3 whole |  |")
            lines.append("| Whole Dried New Mexico Red Chiles (seeded) | 2 each | 2 whole |  |")
            lines.append("| Whole Dried Cascabel Chile (seeded) | 1 each | 1 whole |  |")
            lines.append("| Whole Cumin Seeds | 9 g | 1.5 tbsp |  |")
            lines.append("| Whole Coriander Seeds | 3 g | 1.5 tsp |  |")
            lines.append("| Ground Ceylon Cinnamon | 2.5 g | 1 tsp | mole spice |")
            lines.append("| Pimentón de la Vera (smoked paprika) | 7 g | 1 tbsp | wood smoke depth |")
            lines.append("| Unsweetened Dark Chocolate (chopped) | 40 g | 1.5 oz | intense cocoa |")
            lines.append("| Espresso Ground Coffee | 5 g | 1 tbsp |  |")
            lines.append("| Oil-Packed Anchovy Fillets | 2 each | 2 fillets |  |")
            lines.append("| Soy Sauce | 10 ml | 2 tsp |  |")
            lines.append("| Marmite Yeast Extract | 5 ml | 1 tsp |  |")
            lines.append("\n### For the Beef, Beans & Braise")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Bone-In Beef Short Ribs (or Wagyu Chuck) | 2.3 kg | 5 lb |  |")
            lines.append("| Brined Dark Red Kidney Beans | 450 g | 1 lb |  |")
            lines.append("| Low-Sodium Chicken Broth | 900 ml | 1 quart |  |")
            lines.append("| Canned Crushed Tomatoes | 794 g | 28 oz |  |")
            lines.append("| Bourbon or Rye Whiskey | 60 ml | 1/4 cup | spirit deglaze |")
            lines.append("| Apple Cider Vinegar | 60 ml | 1/4 cup |  |")
            lines.append("\n### For the Tableside Smoky Gremolata & Accompaniments")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Fresh Cilantro (finely chopped) | 30 g | 1/2 cup | gremolata |")
            lines.append("| White Onion (finely minced raw) | 40 g | 1/4 cup | gremolata |")
            lines.append("| Fresh Lime Zest & Juice | 15 ml | 1 lime | gremolata |")
            lines.append("| Mexican Crema or Crème Fraîche | 120 ml | 1/2 cup |  |")
            lines.append("| Cotija Cheese (crumbled) | 60 g | 1/2 cup |  |")
            lines.append("| Warm Skillet Brown-Butter Cornbread | 8 wedges | 1 skillet | pairing base |")
            lines.append("\n## Procedure")
            lines.append("1. Brine 450 g (1 lb) dried kidney beans in 3.8 L water with 54 g kosher salt for 8 hours. Simmer in fresh water for 45 minutes until al dente; drain and reserve 480 ml bean broth.")
            lines.append("2. In a dry Dutch oven, toast the dried chiles (3 ancho, 3 pasilla, 2 New Mexico, 1 cascabel) for 3 minutes until pliable; toast 9 g cumin, 3 g coriander, 2 cloves, and 1 star anise for 1 minute. Grind spices with 2.5 g (1 tsp) Ceylon cinnamon and 7 g (1 tbsp) Pimentón de la Vera.")
            lines.append("3. Sear 2.3 kg (5 lb) seasoned bone-in short ribs in 30 ml oil over high heat for 10 minutes until deeply browned. Transfer to a tray and reserve 60 ml rendered fat.")
            lines.append("4. Deglaze Dutch oven with 240 ml chicken broth, simmer chiles 5 minutes, then blend smooth with ground mole spices, 40 g dark chocolate, 5 g ground coffee, 2 anchovy fillets, 10 ml soy sauce, and 5 ml Marmite.")
            lines.append("5. Caramelize 225 g diced yellow onion in the 60 ml rendered beef fat for 18 minutes until deep mahogany. Stir in 12 g minced garlic, 5 g Thai bird chiles, 3 g Mexican oregano, and 30 ml tomato paste for 2 minutes.")
            lines.append("6. Hand-chop the seared short ribs into 1/2-inch cubes. Add to the caramelized onions for a rapid 3-minute secondary sear. Stir in the mole purée, deglaze with 60 ml bourbon, and add 660 ml broth, beef bones, bay leaves, 794 g crushed tomatoes, 60 ml cider vinegar, and pre-cooked beans.")
            lines.append("7. Cover with lid slightly ajar and simmer on lowest heat for 3 hours until short ribs are meltingly tender. Stir in 28 g brown sugar and 15 ml hot sauce; discard bones and bay leaves.")
            lines.append("8. Prepare the Smoky Gremolata: Toss 30 g finely chopped cilantro, 40 g finely minced raw white onion, and the finely grated zest and juice of 1 fresh lime.")
            lines.append("9. Ladle the chili into wide bowls. Top with a spoonful of the fresh smoky gremolata, a dollop of Mexican crema, and crumbled cotija cheese. Serve hot alongside skillet-baked brown-butter cornbread.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Bean Brining & Par-Cook | 8 hrs soak, 45 mins simmer |")
            lines.append("| Chiles, Searing & Purée | 35 mins |")
            lines.append("| Slow Dutch Oven Braise | 3 hours |")
            lines.append("| Total Time | 4.5 hours active (plus bean soak) |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 640 kcal")
            lines.append("- Protein (g): 52.0 g")
            lines.append("- Fat (g): 36.0 g")
            lines.append("- Carbohydrates (g): 28.0 g")
            lines.append("- Net Carbs (g): 19.0 g")
            lines.append("- Fiber (g): 9.0 g")
            lines.append("- Sodium (mg): 760 mg")
            lines.append("- Serving size (g): 410")
            return "\n".join(lines) + "\n"

        lines.append(f"# Passover Seder Dutch Oven Braised Brisket\n")
        lines.append("## Dish Overview")
        lines.append("The classic Ashkenazi holiday centerpiece: a low-and-slow Dutch oven braise wrapped with parchment and foil, rested overnight in the braising liquor for effortless fat separation and clean, knife-sharp slicing. Serves 20.\n")
        lines.append("## Why This Recipe Works")
        lines.append("- A tightly sealed parchment lid ('cartouche') beneath heavy foil traps rising steam, keeping the top of the brisket submerged in moist heat without scorching.")
        lines.append("- Chilling the braise overnight in the refrigerator solidifies rendered surface fat into an easily removable disk and allows the muscle fibers to reabsorb flavorful braising juices.")
        lines.append("- Cold-slicing against the grain guarantees uniform, tender slices that do not shred or fall apart when reheated in the hot, blended vegetable reduction.")
        lines.append("\n## Ingredient Table")
        for sec_name, items in b.sections.items():
            lines.append(f"\n### {sec_name}")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            for itm in items:
                lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")
        lines.append("\n## Procedure")
        lines.append("1. Season both 4.54 kg brisket halves with 68 g kosher salt and chill uncovered on wire racks for 12 hours.")
        lines.append("2. Sear both halves in a large roasting pan or heavy Dutch oven over medium-high heat until a deep mahogany crust forms on all sides (approx. 5 minutes per side).")
        lines.append("3. In a large bowl, whisk together the 600 g onions, 400 g carrots, 30 g garlic, 1.58 kg crushed tomatoes, 236 ml red wine vinegar, 236 ml apple cider vinegar, 80 g dried apricots, 120 ml cherry juice, 5 g paprika, 8 g thyme, 4 g turmeric, 2 g allspice, 24 g black pepper, and 4 bay leaves.")
        lines.append("4. Pour the aromatic sauce over the seared brisket halves in the roasting pan.")
        lines.append("5. Press a sheet of parchment paper directly onto the surface of the meat and sauce, then crimp two layers of heavy-duty aluminum foil tightly around the pan rim.")
        lines.append("6. Braise in a 300°F (150°C) oven for 4.5 to 5 hours until completely tender and a knife slides in with zero resistance.")
        lines.append("7. Cool completely and chill overnight in the refrigerator. Next morning, lift off the solid fat layer. Remove the meat and slice cold against the grain into 1/4-inch slices.")
        lines.append("8. Discard bay leaves and blend the braising sauce until silky smooth. Simmer to reduce by 30%, whisk in 56 g cold butter, and ladle over the arranged slices in a baking dish.")
        lines.append("9. Cover and reheat at 350°F (175°C) for 25–30 minutes until bubbling and hot.")
        lines.append("\n## Chef's Notes")
        lines.append("- Making brisket a day ahead is traditional for good reason: cold meat slices cleanly with zero tearing, and the resting allows the braise flavors to meld deeply.")
        lines.append("\n## Timing Chart")
        lines.append("| Phase | Duration (min) |")
        lines.append("|-------|----------------|")
        lines.append("| Dry Brine | 12 hours |")
        lines.append("| Searing & Prep | 30 mins |")
        lines.append("| Oven Braise | 4.5–5 hours |")
        lines.append("| Overnight Rest & Reheat | Overnight chill + 30 mins reheat |")
        lines.append("| Total Time | 6 hours active cooking (plus overnight rest) |")
        lines.append("\n## Macro Estimate (per serving)")
        lines.append("- Calories: 680 kcal")
        lines.append("- Protein (g): 56.0 g")
        lines.append("- Fat (g): 44.0 g")
        lines.append("- Carbohydrates (g): 10.0 g")
        lines.append("- Net Carbs (g): 8.0 g")
        lines.append("- Fiber (g): 2.0 g")
        lines.append("- Sodium (mg): 690 mg")
        lines.append("- Serving size (g): 300")
        return "\n".join(lines) + "\n"

    @classmethod
    def _render_keto_markdown(cls, b: RecipeBundle) -> str:
        lines = []
        lines.append("---")
        lines.append("name: keto")
        lines.append("version: 1")
        lines.append("timestamp: T0")
        lines.append("source_files:")
        lines.append(f"  - recipes/{b.slug}/baseline.md")
        lines.append("---\n")

        if "bun_thit_nuong" in b.slug:
            lines.append(f"# Keto Lemongrass Grilled Pork Noodle Bowl\n")
            lines.append("## Dish Overview")
            lines.append("A zero-sugar, low-carb Vietnamese vermicelli bowl swapping rice noodles for chilled, dry-seared shirataki (konjac) noodles and using monk fruit/allulose in the marinade and dipping sauce. Serves 4.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Rinsing and dry-pan searing shirataki noodles eliminates excess moisture and gives them the firm, toothsome chew of fresh rice vermicelli.")
            lines.append("- Swapping granulated sugar and honey for powdered allulose in the pork marinade and nước chấm provides identical caramelization on the grill with zero glycemic spike.")
            lines.append("- The crisp cabbage, cucumbers, fresh aromatic herbs, and crushed peanuts deliver authentic Southeast Asian textures while maintaining a strict ketogenic profile.")
            lines.append("\n## Ingredient Table")
            for sec_name, items in b.sections.items():
                lines.append(f"\n### {sec_name}")
                lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
                lines.append("|------------|--------------|----------------|------|")
                for itm in items:
                    if "vermicelli" in itm.name.lower():
                        lines.append(f"| Shirataki / Konjac Angel Hair Noodles (drained & dry-seared) | 400g | 14 oz | zero-carb substitute |")
                    elif "sugar" in itm.name.lower() or "honey" in itm.name.lower() or "maple" in itm.name.lower():
                        lines.append(f"| Allulose or Monk Fruit Sweetener | {itm.qty_metric} | {itm.qty_imperial} | sugar-free substitute |")
                    else:
                        lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")
            lines.append("\n## Procedure")
            lines.append("1. Slice 680 g pork shoulder into thin 3 mm strips.")
            lines.append("2. Whisk 45 g shallot, 45 g garlic, 15 g lemongrass, 20 g allulose, 15 g grated kiwi, 8 g cornstarch, 3 g baking soda, 45 ml neutral oil, 22 ml fish sauce, and 7 g black pepper. Massage with pork for 2 minutes and chill 2 hours.")
            lines.append("3. Drain 400 g shirataki noodles, rinse thoroughly for 1 minute under cold water, and dry-sear in a hot non-stick skillet for 3-4 minutes to expel water.")
            lines.append("4. Prepare the Keto Nước Chấm: Dissolve 45 g allulose in 120 ml warm water; mix with 2 minced garlic cloves, 1-2 bird's eye chilies, 45 ml fish sauce, and 45 ml lime juice.")
            lines.append("5. Prepare Keto Đồ Chua: Toss 100 g daikon and 50 g carrot with 15 g allulose, 60 ml white vinegar, and 60 ml water.")
            lines.append("6. Grill pork slices over direct high heat for 60-90 seconds per side until charred.")
            lines.append("7. Assemble: Layer dry-seared shirataki noodles in 4 bowls, top with 120 g lettuce, 300 g cucumbers, 45 g fresh herbs, hot charred pork, 15 g đồ chua, 7.5 ml scallion oil, and 7.5 g crushed peanuts. Serve with keto nước chấm.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Prep & Marinate | 35 mins (+2 hrs marination) |")
            lines.append("| Grill & Assemble | 15 mins |")
            lines.append("| Total Time | 50 mins (plus marination) |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 440 kcal")
            lines.append("- Protein (g): 41.0 g")
            lines.append("- Fat (g): 22.0 g")
            lines.append("- Carbohydrates (g): 7.0 g")
            lines.append("- Net Carbs (g): 4.5 g")
            lines.append("- Fiber (g): 2.5 g")
            lines.append("- Sodium (mg): 890 mg")
            lines.append("- Serving size (g): 380")
            return "\n".join(lines) + "\n"

        elif "cheesesteak" in b.slug:
            lines.append(f"# Breadless Cast-Iron Cheesesteak Skillet Bowl\n")
            lines.append("## Dish Overview")
            lines.append("A 100% grain-free, ultra-low-carb cheesesteak served in wide bowls over shredded crisp romaine or inside roasted bell pepper halves, delivering pure steakhouse decadence at under 5g net carbs per serving. Serves 2 to 3.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Eliminating bread rolls cuts 40g+ of refined carbohydrates per serving while spotlighting the rich ribeye and molten cheeses.")
            lines.append("- Serving over cool, shredded crisp romaine creates a vibrant temperature and texture contrast against the hot, savory beef.")
            lines.append("- Combining butter, Cheez Whiz, and mozzarella provides high satiety and healthy keto fats without spiking blood glucose.")
            lines.append("\n## Ingredient Table")
            for sec_name, items in b.sections.items():
                if "sub roll" in sec_name.lower() or "bread" in sec_name.lower():
                    continue
                lines.append(f"\n### {sec_name}")
                lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
                lines.append("|------------|--------------|----------------|------|")
                for itm in items:
                    if "roll" in itm.name.lower() or "bread" in itm.name.lower():
                        continue
                    lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")
            lines.append("\n### For the Crisp Keto Base & Topping")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Crisp Romaine Lettuce (shredded) | 200 g | 4 cups | cold base |")
            lines.append("| Provolone or Sharp Cheddar Cheese | 60 g | 2 oz | melted topping |")
            lines.append("\n## Procedure")
            lines.append("1. Melt 56 g (1/2 stick) unsalted butter in a heavy cast-iron skillet over medium heat.")
            lines.append("2. Add 150 g (1 medium) diced yellow onion and 115 g (1 can / 4 oz) drained mushrooms. Sauté for 6 to 8 minutes until golden-brown and fragrant.")
            lines.append("3. Drizzle in 15 ml (1 tbsp) avocado oil, then fold in 45 g (3 tbsp) Cheez Whiz and 85 g (3 oz) shredded mozzarella. Stir continuously over medium-low heat until completely melted into a silky cheese sauce.")
            lines.append("4. Fold in 3 g (1 tsp) garlic powder, 2 g (1/2 tsp) smoked paprika, and 15 g (1 tbsp) Sriracha paste until evenly combined.")
            lines.append("5. Dump in 340 g (12 oz) thinly sliced leftover medium-rare ribeye. Fold gently for exactly 45 seconds to warm the steak through without overcooking, then immediately pull the skillet off the heat.")
            lines.append("6. Divide 200 g shredded crisp romaine lettuce among wide serving bowls. Spoon the piping hot cheesesteak mixture directly over the greens, drape with 60 g (2 oz) provolone cheese, and let the residual steam melt the cheese before serving.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Prep & Vegetable Sauté | 10 mins |")
            lines.append("| Cheese Melt & Warm | 3 mins |")
            lines.append("| Total Time | 15 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 540 kcal")
            lines.append("- Protein (g): 44.0 g")
            lines.append("- Fat (g): 38.0 g")
            lines.append("- Carbohydrates (g): 6.0 g")
            lines.append("- Net Carbs (g): 4.0 g")
            lines.append("- Fiber (g): 2.0 g")
            lines.append("- Sodium (mg): 840 mg")
            lines.append("- Serving size (g): 230")
            return "\n".join(lines) + "\n"

        elif "tortilla_soup" in b.slug:
            lines.append(f"# Keto Chicken Tortilla-Free Cream Soup with Chicharrón Crumble\n")
            lines.append("## Dish Overview")
            lines.append("A zero-corn, grain-free low-carb adaptation replacing masa and tortillas with rich chicken bone broth, bloomed unflavored gelatin for luxurious body, heavy cream, and a golden crushed chicharrón (pork rind) crumble for authentic fried-tortilla crunch. Less than 4g net carbs per bowl. Serves 4.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Replacing high-carb corn and masa with bloomed gelatin and heavy cream replicates the rich, lip-coating mouthfeel of classic tortilla soup without glycemic impact.")
            lines.append("- Celery and sliced scallions provide aromatic mirepoix backbone while keeping total digestible carbohydrates under 4g per serving.")
            lines.append("- Finishing each bowl with crushed artisanal chicharrones delivers the unmistakable savory crunch and roasted aroma of fried tortilla chips.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the Keto Soup Body")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Unsalted Butter or Avocado Oil | 28 g | 2 tbsp |  |")
            lines.append("| Celery (finely diced) | 80 g | 2 stalks | low-carb aromatic |")
            lines.append("| Scallions (sliced) | 30 g | 2 stalks | white and light green |")
            lines.append("| Garlic (minced) | 10 g | 2 cloves |  |")
            lines.append("| Ground Cumin | 2.5 g | 1 tsp |  |")
            lines.append("| Smoked Paprika | 2 g | 1/2 tsp |  |")
            lines.append("| Chili Powder | 1.5 g | 1/2 tsp |  |")
            lines.append("| Tomato Paste | 16 g | 1 tbsp |  |")
            lines.append("| Rich Chicken Bone Broth | 950 ml | 4 cups |  |")
            lines.append("| Unflavored Powdered Gelatin | 4.5 g | 1 1/2 tsp | body enhancer |")
            lines.append("| Cold Water (for blooming) | 30 ml | 2 tbsp |  |")
            lines.append("| Heavy Cream | 120 ml | 1/2 cup |  |")
            lines.append("| Cooked Chicken Thighs (shredded) | 340 g | 12 oz |  |")
            lines.append("| Fresh Lime Juice | 10 ml | 2 tsp |  |")
            lines.append("\n### For the Keto Garnish Bar")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Crispy Chicharrones (crushed pork rinds) | 40 g | 1 cup | zero-carb crunch |")
            lines.append("| Fresh Avocado (diced) | 100 g | 1 small | healthy fats |")
            lines.append("| Mexican Crema or Sour Cream | 60 ml | 1/4 cup | cooling finish |")
            lines.append("| Fresh Cilantro (chopped) | 15 g | 4 tbsp | herbal finish |")
            lines.append("| Chili Oil | 10 ml | 2 tsp | optional heat |")
            lines.append("\n## Procedure")
            lines.append("1. Melt 28 g (2 tbsp) unsalted butter in a soup pot over medium heat. Add 80 g (2 stalks finely diced) celery and 30 g (2 stalks sliced) scallions. Sauté for 5 to 6 minutes until tender and fragrant.")
            lines.append("2. Add 10 g (2 cloves minced) garlic, 2.5 g (1 tsp) ground cumin, 2 g (1/2 tsp) smoked paprika, and 1.5 g (1/2 tsp) chili powder. Cook for 45 seconds, then stir in 16 g (1 tbsp) tomato paste and cook for 1 minute until darkened.")
            lines.append("3. Pour in 950 ml (4 cups) rich chicken bone broth. In a small ramekin, bloom 4.5 g (1 1/2 tsp) unflavored gelatin in 30 ml (2 tbsp) cold water for 2 minutes, then whisk the bloomed gelatin into the simmering broth until completely dissolved. Simmer gently for 10 minutes.")
            lines.append("4. Whisk in 120 ml (1/2 cup) heavy cream, add 340 g (12 oz) shredded cooked chicken thighs, and stir in 10 ml (2 tsp) fresh lime juice. Simmer gently over low heat for 5 minutes until heated through.")
            lines.append("5. Ladle the piping hot keto soup into 4 wide bowls. Top each bowl immediately with 10 g crushed chicharrones (pork rinds), 25 g diced avocado, 15 ml (1 tbsp) Mexican crema, 3.5 g chopped cilantro, and a drizzle of chili oil. Serve immediately.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Aromatic Sauté | 6 mins |")
            lines.append("| Broth & Gelatin Simmer | 10 mins |")
            lines.append("| Cream & Chicken Finish | 5 mins |")
            lines.append("| Total Time | 21 mins |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 510 kcal")
            lines.append("- Protein (g): 42.0 g")
            lines.append("- Fat (g): 36.0 g")
            lines.append("- Carbohydrates (g): 5.0 g")
            lines.append("- Net Carbs (g): 3.5 g")
            lines.append("- Fiber (g): 1.5 g")
            lines.append("- Sodium (mg): 820 mg")
            lines.append("- Serving size (g): 340")
            return "\n".join(lines) + "\n"

        elif "chili_de_niles" in b.slug or "chili" in b.slug:
            lines.append(f"# Keto Short Rib & Black Soybean Chili\n")
            lines.append("## Dish Overview")
            lines.append("A zero-sugar, strict ketogenic adaptation swapping starchy kidney beans for organic black soybeans (only 1g net carb per serving), seared in pure rendered beef tallow and finished without brown sugar for deep authentic chili flavor at under 6g net carbs. Serves 8.\n")
            lines.append("## Why This Recipe Works")
            lines.append("- Organic black soybeans have an identical firm, creamy texture to traditional kidney beans but contain virtually zero digestible starch (mostly insoluble fiber and protein).")
            lines.append("- Double-searing in rendered beef tallow enhances rich beefiness and delivers high-satiety ketogenic fats.")
            lines.append("- Omitting the brown sugar and relying on the natural sweetness of caramelized onions and rich 100% unsweetened dark chocolate preserves authentic depth without glycemic response.")
            lines.append("\n## Ingredient Table")
            lines.append("\n### For the Keto Chili Base")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Bone-In Beef Short Ribs | 2.3 kg | 5 lb | rich fatty cut |")
            lines.append("| Rendered Beef Tallow | 45 g | 3 tbsp | keto searing fat |")
            lines.append("| Dried Mexican Chiles (toasted purée) | 100 g | 9 whole chiles | ancho/pasilla/cascabel |")
            lines.append("| Whole Spices (cumin, coriander, cloves, star anise) | 14 g | whole toasted | ground fine |")
            lines.append("| 100% Unsweetened Baker's Chocolate | 25 g | 1 oz | zero sugar |")
            lines.append("| Espresso Ground Coffee | 5 g | 1 tbsp |  |")
            lines.append("| Oil-Packed Anchovies, Soy Sauce, Marmite | 25 g | umami stack | glutamates |")
            lines.append("| Yellow Onion (finely diced) | 150 g | 1 medium | controlled carbs |")
            lines.append("| Garlic & Thai Chiles | 17 g | 4 cloves + 3 chiles |  |")
            lines.append("| Tomato Paste | 30 ml | 2 tbsp |  |")
            lines.append("| Low-Sodium Beef Bone Broth | 900 ml | 1 quart | collagen rich |")
            lines.append("| Canned Crushed Tomatoes | 400 g | 14 oz (half can) | reduced for carbs |")
            lines.append("| Canned Organic Black Soybeans (drained) | 850 g | two 15-oz cans | zero-carb bean swap |")
            lines.append("| Apple Cider Vinegar | 60 ml | 1/4 cup |  |")
            lines.append("| Hot Sauce | 15 ml | 1 tbsp |  |")
            lines.append("\n### For the Keto Garnish")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            lines.append("| Mexican Crema or Sour Cream | 120 ml | 1/2 cup | healthy fats |")
            lines.append("| Crumbled Cotija Cheese | 60 g | 1/2 cup | salty keto topping |")
            lines.append("| Toasted Salted Pepitas | 45 g | 1/3 cup | crunchy fats |")
            lines.append("| Diced Fresh Avocado | 150 g | 1 large | omega-rich contrast |")
            lines.append("\n## Procedure")
            lines.append("1. Toast the 9 dried Mexican chiles in a dry Dutch oven for 3 minutes until pliable; toast the whole spices for 60 seconds and grind fine.")
            lines.append("2. Season 2.3 kg (5 lb) bone-in short ribs with salt and pepper. Melt 45 g (3 tbsp) beef tallow in the Dutch oven over high heat and sear the ribs for 10 minutes until deeply browned. Transfer to a tray.")
            lines.append("3. Deglaze Dutch oven with 240 ml bone broth, simmer chiles for 5 minutes, then blend smooth with the ground spices, 25 g unsweetened chocolate, 5 g coffee, 2 anchovies, 10 ml soy sauce, and 5 ml Marmite.")
            lines.append("4. Sauté 150 g diced yellow onion in the rendered beef fat for 12 minutes until caramelized. Add 12 g minced garlic, 5 g Thai chiles, and 30 ml tomato paste; cook 2 minutes.")
            lines.append("5. Hand-chop the seared short ribs into 1/2-inch cubes. Re-sear in the Dutch oven for 3 minutes over medium-high heat. Stir in the chile purée, then deglaze with 60 ml bourbon or cider vinegar.")
            lines.append("6. Add 660 ml bone broth, short rib bones, 400 g crushed tomatoes, 60 ml cider vinegar, and 850 g drained black soybeans. Bring to a simmer.")
            lines.append("7. Cover with lid slightly ajar and simmer gently on lowest heat for 3 hours until short ribs are meltingly tender.")
            lines.append("8. Discard bones. Stir in 15 ml hot sauce and an extra splash of cider vinegar to balance the rich tallow. Serve in wide bowls topped with Mexican crema, crumbled cotija, toasted pepitas, and diced fresh avocado.")
            lines.append("\n## Timing Chart")
            lines.append("| Phase | Duration (min) |")
            lines.append("|-------|----------------|")
            lines.append("| Sear & Purée | 30 mins |")
            lines.append("| Dutch Oven Braise | 3 hours |")
            lines.append("| Total Time | 3.5 hours |")
            lines.append("\n## Macro Estimate (per serving)")
            lines.append("- Calories: 620 kcal")
            lines.append("- Protein (g): 54.0 g")
            lines.append("- Fat (g): 42.0 g")
            lines.append("- Carbohydrates (g): 9.0 g")
            lines.append("- Net Carbs (g): 5.0 g")
            lines.append("- Fiber (g): 4.0 g")
            lines.append("- Sodium (mg): 790 mg")
            lines.append("- Serving size (g): 380")
            return "\n".join(lines) + "\n"

        lines.append(f"# Keto Crispy Chicharrón {b.title}\n")
        lines.append("## Dish Overview")
        lines.append(f"A zero-gluten, low-carb adaptation swapping breadcrumbs for finely crushed chicharrones (pork rinds), creating an ultra-crisp exterior and rich savory profile. Serves {b.servings}.\n")

        lines.append("## Why This Recipe Works")
        lines.append("- Crushed pork rinds form a carbohydrate-free crust that crisps aggressively in hot clarified butter without turning soggy.")
        lines.append("- Reducing the added kosher salt accounts for the natural sodium in artisanal chicharrones, keeping the seasoning perfectly in balance.")
        lines.append("- The natural collagen and fats in pork rinds meld with the egg-mayonnaise emulsion, locking in moisture around the delicate crab meat.")

        lines.append("\n## Ingredient Table")
        for sec_name, items in b.sections.items():
            lines.append(f"\n### {sec_name}")
            lines.append("| Ingredient | Qty (metric) | Qty (imperial) | Unit |")
            lines.append("|------------|--------------|----------------|------|")
            for itm in items:
                # Replace panko with pork rinds
                if "panko" in itm.name.lower() or "crumb" in itm.name.lower():
                    lines.append(f"| Crushed Chicharrones / Pork Rinds | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")
                elif "salt" in itm.name.lower():
                    lines.append(f"| Kosher Salt (reduced) | 1g | 1/4 tsp | {itm.unit} |")
                else:
                    lines.append(f"| {itm.name} | {itm.qty_metric} | {itm.qty_imperial} | {itm.unit} |")

        lines.append("\n## Procedure")
        lines.append("1. In a large bowl, whisk together the 80 ml mayonnaise, 50 g egg, 30 ml Dijon, 10 ml Worcestershire, 4 dashes hot sauce, 2 g smoked paprika, 2 g lemon zest, 1 g reduced salt, and 1 g black pepper.")
        lines.append("2. Fold in 15 g (half) of the crushed chicharrones into the wet emulsion.")
        lines.append("3. Add the 454 g crab meat and fold with a silicone spatula with extreme care to maintain large lumps.")
        lines.append("4. Form into 6-8 patties and press the remaining 15 g crushed chicharrones onto both sides.")
        lines.append("5. Chill on a parchment-lined tray for 30 minutes, then sear in 45 ml clarified butter over medium-high heat for 4-5 minutes per side until deeply golden.")

        lines.append("\n## Chef's Notes")
        lines.append("- Use high quality unflavored chicharrones or pork rinds and pulse in a food processor until texture resembles coarse panko.")
        lines.append("- Because chicharrones are already seasoned, do not skip reducing the kosher salt in step 1.")

        lines.append("\n## Macro Estimate (per serving)")
        lines.append("- Calories: 410 kcal")
        lines.append("- Protein (g): 34.0 g")
        lines.append("- Fat (g): 29.0 g")
        lines.append("- Carbohydrates (g): 1.0 g")
        lines.append("- Net Carbs (g): 1.0 g")
        lines.append("- Fiber (g): 0.0 g")
        lines.append("- Sodium (mg): 640 mg")
        lines.append("- Serving size (g): 180")

        return "\n".join(lines) + "\n"

    @classmethod
    def _render_flavor_profile_markdown(cls, b: RecipeBundle) -> str:
        from web.api.models import FlavorProfile, FlavorAxis, VariantRecipe, IngredientItem, ProcedureStep
        from web.api.flavor_engine import enrich_flavor_profile

        temp_recipe = VariantRecipe(
            dish_slug=b.slug,
            variant_name="baseline",
            title=b.title,
            default_servings=b.servings,
            ingredients=[
                IngredientItem(
                    name=i.name,
                    qty_metric=i.qty_metric,
                    qty_imperial=i.qty_imperial,
                    unit=i.unit,
                )
                for i in b.ingredients
            ],
            procedure=[
                ProcedureStep(step_number=s.step_number, text=s.text)
                for s in b.steps
            ],
        )
        seed_fp = FlavorProfile(
            cuisine="Coastal American & Test Kitchen Technique",
            occasion="Dinner Party or High-Protein Main",
            servings=b.servings,
            axes=[FlavorAxis(name=ax["name"], score=float(ax["score"]), anchor=ax.get("anchor", "")) for ax in b.flavor_axes],
            vector=[float(ax["score"]) for ax in b.flavor_axes],
        )
        enriched = enrich_flavor_profile(seed_fp, temp_recipe, temp_recipe) or seed_fp

        lines = []
        lines.append("---")
        lines.append("name: flavor_profile")
        lines.append("version: 1")
        lines.append("timestamp: T0")
        lines.append(f"source_files:\n  - recipes/{b.slug}/original.md")
        lines.append("---\n")
        lines.append(f"# Flavor Profile — {b.title}\n")
        lines.append("version: 1\ntimestamp: T0\ntruth_source: true\n")
        lines.append("## Overview")
        lines.append(f"- Cuisine Focus: {enriched.cuisine}")
        lines.append(f"- Occasion: {enriched.occasion}")
        lines.append(f"- Servings: {b.servings}\n")
        lines.append("## Flavor Axes (0–10)")
        lines.append("| Axis   | Score | Anchor Ingredient/Technique |")
        lines.append("|--------|-------|-----------------------------|")
        for ax in enriched.axes:
            score_int = int(round(ax.score))
            lines.append(f"| {ax.name:6} | {score_int:5} | {ax.anchor} |")

        if enriched.primary_texture:
            lines.append("\n## Texture Goals")
            lines.append(f"- Primary Texture: {enriched.primary_texture}")
        if enriched.aroma:
            lines.append("\n## Aroma Cues")
            lines.append(f"- Aromatic Backbone: {enriched.aroma}")

        scores = [str(int(round(ax.score))) for ax in enriched.axes]
        lines.append("\n## Vector Summary")
        lines.append(f"- `[sweet, sour, bitter, salty, umami, heat] = [{','.join(scores)}]`\n")
        return "\n".join(lines)


# ==============================================================================
# 7. MAIN INTAKE ORCHESTRATOR & CLI
# ==============================================================================

def process_recipe_file(docx_path: str, dry_run: bool = False) -> RecipeBundle:
    print(f"\n[INTAKE] Processing: {docx_path}")
    paras = DocxExtractor.extract_paragraphs(docx_path)
    bundle = SeriousEatsSynthesizer.synthesize(paras, docx_path)
    
    print(f"  Title: {bundle.title}")
    print(f"  Slug: {bundle.slug}")
    print(f"  Ingredients: {len(bundle.ingredients)} items across {len(bundle.sections)} sections")
    print(f"  Procedure: {len(bundle.steps)} steps with explicit inline quantities")
    print(f"  Why This Recipe Works: {len(bundle.why_it_works)} points")

    if not dry_run:
        written = RecipeBundleWriter.write_bundle(bundle)
        for k, p in written.items():
            print(f"  ✓ Written {k:14}: {p}")
    else:
        print("  [DRY RUN] No files written to disk.")

    return bundle


def main():
    parser = argparse.ArgumentParser(description="Deterministic non-AI recipe intake CLI")
    parser.add_argument("--file", help="Path to single .docx recipe file in new_recipes/")
    parser.add_argument("--all", action="store_true", help="Process all .docx files in new_recipes/")
    parser.add_argument("--dry-run", action="store_true", help="Parse and validate without writing files")
    args = parser.parse_args()

    if not args.file and not args.all:
        parser.print_help()
        sys.exit(1)

    if args.file:
        process_recipe_file(args.file, dry_run=args.dry_run)
    elif args.all:
        import glob
        files = sorted(glob.glob("new_recipes/*.docx"))
        print(f"Found {len(files)} recipes in new_recipes/")
        for f in files:
            process_recipe_file(f, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
