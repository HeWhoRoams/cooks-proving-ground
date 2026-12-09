import os
from typing import Any, Dict, List

import yaml
from pydantic import ValidationError

from web.api.models import (
    IngredientInsight,
    RecipeInsightsResponse,
    StepInsight,
    SubstitutionOption,
    TechniqueAlternative,
)


def _as_dict(value: Any) -> Dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _load_yaml(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return _as_dict(yaml.safe_load(handle))
    except (OSError, UnicodeError, yaml.YAMLError):
        return {}


def load_recipe_insights(dish_slug: str, livingkitchen_dir: str) -> RecipeInsightsResponse:
    """Load optional recipe-authored insights without breaking the API."""
    path = os.path.join(livingkitchen_dir, dish_slug, "insights.yaml")
    raw = _load_yaml(path)
    ingredients: List[IngredientInsight] = []
    steps: List[StepInsight] = []

    entries = raw.get("ingredients", [])
    if isinstance(entries, list):
        for entry in entries:
            try:
                item = _as_dict(entry).copy()
                item["substitutions"] = [
                    SubstitutionOption.model_validate(option)
                    for option in item.get("substitutions", [])
                    if isinstance(option, dict)
                ]
                ingredients.append(IngredientInsight.model_validate(item))
            except (ValidationError, TypeError, ValueError):
                continue

    entries = raw.get("steps", [])
    if isinstance(entries, list):
        for entry in entries:
            try:
                item = _as_dict(entry).copy()
                item["alternatives"] = [
                    TechniqueAlternative.model_validate(option)
                    for option in item.get("alternatives", [])
                    if isinstance(option, dict)
                ]
                steps.append(StepInsight.model_validate(item))
            except (ValidationError, TypeError, ValueError):
                continue

    return RecipeInsightsResponse(dish_slug=dish_slug, ingredients=ingredients, steps=steps)
