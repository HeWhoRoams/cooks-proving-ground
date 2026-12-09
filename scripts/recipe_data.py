"""
LivingKitchen Recipe Intake Registry
Contains high-fidelity recipe definitions, ingredient ontologies, and culinary variants
for all recipes in the collection.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Any

@dataclass
class RegisteredIngredient:
    name: str
    qty_metric: str
    qty_imperial: str
    unit: str
    grams: Optional[float]
    section: str
    raw_text: str = ""

@dataclass
class VariantData:
    name: str
    title: str
    overview: str
    why_it_works: List[str]
    sections: Dict[str, List[Dict[str, str]]]
    steps: List[str]
    timing: List[Dict[str, str]]
    macros: Dict[str, Any]

@dataclass
class DishDefinition:
    slug: str
    title: str
    overview: str
    yields: str
    servings: int
    prep_time: str
    cook_time: str
    ingredients: List[RegisteredIngredient]
    baseline_steps: List[str]
    baseline_timing: List[Dict[str, str]]
    baseline_macros: Dict[str, Any]
    prep_notes: List[str]
    chefs_notes: List[str]
    why_it_works: List[str]
    flavor_axes: List[Dict[str, Any]]
    variants: Dict[str, VariantData]

from scripts.data_group_a import GROUP_A
from scripts.data_group_b import GROUP_B
from scripts.data_group_c import GROUP_C

RECIPE_REGISTRY: Dict[str, DishDefinition] = {
    **GROUP_A,
    **GROUP_B,
    **GROUP_C,
}
