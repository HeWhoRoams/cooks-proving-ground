import os
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

from web.api.main import app
from web.api.parser import parse_recipe_markdown


class TestRecipePrepSection(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_explicit_markdown_prep_overrides_generated_and_decouples_from_before_you_begin(self):
        md = """---
name: baseline
version: 1
status: proven
servings: 4
---

# Test Braised Dish

## Dish Overview
A test dish with explicit prep steps.

## Ingredient Table
| Ingredient | Qty (metric) | Qty (imperial) | Unit |
|------------|--------------|----------------|------|
| Yellow Onion (finely diced) | 150 g | 1 medium | |
| Kosher Salt | 6 g | 2 tsp | |

## Before You Begin
- Pat the beef thoroughly dry before searing.

## Prep
### Knife Work
- Finely dice 150 g (1 medium) yellow onion and keep in a small bowl.

### Measure & Stage
- Measure 6 g (2 tsp) kosher salt and 3 g (1 tsp) black pepper into a pinch bowl.

## Procedure
1. Heat a Dutch oven over medium-high heat and sear the beef.
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "baseline.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(md)

            recipe = parse_recipe_markdown("test_braised", "baseline", path)
            self.assertEqual(recipe.prep_source, "authored")
            self.assertEqual(len(recipe.mise_en_place), 1)
            self.assertIn("Pat the beef", recipe.mise_en_place[0])

            self.assertEqual(len(recipe.prep_groups), 2)
            self.assertEqual(recipe.prep_groups[0].title, "Knife Work")
            self.assertEqual(recipe.prep_groups[1].title, "Measure & Stage")

            # Verify inline quantity tokenization works on authored prep items
            knife_item = recipe.prep_groups[0].items[0]
            self.assertEqual(len(knife_item.tokens), 1)
            self.assertEqual(knife_item.tokens[0].base_value, 150.0)
            self.assertEqual(knife_item.tokens[0].unit, "g")

            stage_item = recipe.prep_groups[1].items[0]
            self.assertEqual(len(stage_item.tokens), 2)
            self.assertTrue(stage_item.tokens[0].is_dual)
            self.assertEqual(stage_item.tokens[0].metric_val, 6.0)
            self.assertEqual(stage_item.tokens[0].imperial_val, 2.0)

    def test_generated_prep_extracts_knife_work_staging_and_setup_with_tokens(self):
        recipe = parse_recipe_markdown(
            "crab_bisque",
            "baseline",
            os.path.join("recipes", "crab_bisque", "baseline.md"),
        )
        self.assertEqual(recipe.prep_source, "generated")
        group_ids = [g.id for g in recipe.prep_groups]
        self.assertEqual(group_ids, ["knife_work", "measure_stage", "setup"])

        knife_texts = [i.text for i in recipe.prep_groups[0].items]
        self.assertTrue(any("shallots" in t.lower() and "60 g" in t for t in knife_texts))
        self.assertTrue(any("sharp cheddar" in t.lower() for t in knife_texts))

        stage_texts = [i.text for i in recipe.prep_groups[1].items]
        self.assertTrue(any("Old Bay" in t for t in stage_texts))
        self.assertTrue(any("all-purpose flour" in t.lower() for t in stage_texts))
        # Ensure no nested parentheses like "(1 cup (8 oz))"
        for g in recipe.prep_groups:
            for item in g.items:
                self.assertNotIn("((", item.text)
                self.assertNotIn("))", item.text)

        setup_texts = [i.text for i in recipe.prep_groups[2].items]
        self.assertTrue(any("crab" in t.lower() and "shell" in t.lower() for t in setup_texts))

    def test_all_vault_recipes_have_clean_grounded_prep_groups(self):
        recipes_dir = "recipes"
        for slug in sorted(os.listdir(recipes_dir)):
            bp = os.path.join(recipes_dir, slug, "baseline.md")
            if not os.path.isfile(bp):
                continue
            recipe = parse_recipe_markdown(slug, "baseline", bp)
            self.assertGreater(
                len(recipe.prep_groups),
                0,
                f"Expected non-empty prep_groups for {slug}",
            )
            seen_ids = set()
            for g in recipe.prep_groups:
                for item in g.items:
                    self.assertNotIn(item.id, seen_ids, f"Duplicate prep item id in {slug}")
                    seen_ids.add(item.id)
                    self.assertNotIn("TBD", item.text, f"Raw TBD leaked into prep text for {slug}: {item.text}")
                    self.assertNotIn("))", item.text, f"Nested parens leaked into prep text for {slug}: {item.text}")

    def test_api_variant_endpoint_returns_prep_groups_adapted_to_variant(self):
        with patch("web.api.vault.vault._persisted_config", {}):
            res_base = self.client.get("/api/dishes/roasted_carrots_with_harrissa_and_maple/variants/baseline")
            self.assertEqual(res_base.status_code, 200)
            base_data = res_base.json()
            self.assertEqual(base_data["prep_source"], "generated")
            self.assertGreater(len(base_data["prep_groups"]), 0)
            base_prep_blob = " ".join(
                item["text"].lower()
                for g in base_data["prep_groups"]
                for item in g["items"]
            )
            self.assertIn("maple syrup", base_prep_blob)

            res_keto = self.client.get("/api/dishes/roasted_carrots_with_harrissa_and_maple/variants/keto")
            self.assertEqual(res_keto.status_code, 200)
            keto_data = res_keto.json()
            keto_prep_blob = " ".join(
                item["text"].lower()
                for g in keto_data["prep_groups"]
                for item in g["items"]
            )
            self.assertNotIn("maple syrup", keto_prep_blob)


if __name__ == "__main__":
    unittest.main()
