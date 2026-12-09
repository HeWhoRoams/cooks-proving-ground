import json
import os
import re
import tempfile
import unittest

from scripts.compute_macros import compute_totals, round_sig
from scripts.aggregate_ingredients import normalize_name, extract_from_file
from scripts.update_recipe_macros import format_macro_block, insert_block_into_recipe


class TestComputeMacros(unittest.TestCase):
    def setUp(self):
        self.sample_macro_ref = {
            "beef_short_ribs_raw": {
                "kcal_per_g": 2.90,
                "protein_per_g": 0.20,
                "fat_per_g": 0.23,
                "carb_per_g": 0.0,
                "fiber_per_g": 0.0,
                "sodium_per_g": 0.75
            },
            "onion_raw": {
                "kcal_per_g": 0.40,
                "protein_per_g": 0.01,
                "fat_per_g": 0.0,
                "carb_per_g": 0.09,
                "fiber_per_g": 0.01,
                "sodium_per_g": 0.02
            }
        }

    def test_compute_totals_normal(self):
        mapping = {
            "beef_short_ribs_raw": 100.0,
            "onion_raw": 50.0
        }
        totals, missing = compute_totals(self.sample_macro_ref, mapping)
        self.assertEqual(len(missing), 0)
        # beef: 100 * 2.9 = 290; onion: 50 * 0.4 = 20 -> total kcal = 310
        self.assertAlmostEqual(totals["kcal"], 310.0, places=2)
        # beef protein: 20, onion protein: 0.5 -> 20.5
        self.assertAlmostEqual(totals["protein"], 20.5, places=2)
        # beef sodium: 100 * 0.75 = 75; onion sodium: 50 * 0.02 = 1 -> 76 mg
        self.assertAlmostEqual(totals["sodium"], 76.0, places=2)

    def test_compute_totals_missing_key(self):
        mapping = {
            "beef_short_ribs_raw": 100.0,
            "unknown_spice": 10.0
        }
        totals, missing = compute_totals(self.sample_macro_ref, mapping)
        self.assertIn("unknown_spice", missing)
        self.assertAlmostEqual(totals["kcal"], 290.0, places=2)

    def test_round_sig(self):
        self.assertEqual(round_sig(1234.56, 3), 1230.0)
        self.assertEqual(round_sig(0.001234, 3), 0.00123)
        self.assertEqual(round_sig(0.0, 3), 0.0)


class TestAggregateIngredients(unittest.TestCase):
    def test_normalize_name(self):
        self.assertEqual(normalize_name("1.1 kg boneless beef short ribs — 1.1 kg"), "boneless beef short ribs")
        self.assertEqual(normalize_name("2 tbsp neutral oil — 30 g"), "neutral oil")
        self.assertEqual(normalize_name("1 onion, diced — 150 g"), "onion, diced")
        self.assertEqual(normalize_name("2 large onions, 6 garlic cloves"), "onions, 6 garlic cloves")
        self.assertEqual(normalize_name("Dried kidney beans, soaked"), "Dried kidney beans, soaked")

    def test_extract_table_ingredients(self):
        markdown_content = """# Dish
## Ingredient Table
| Ingredient | Qty (metric) | Qty (imperial) | Unit |
|------------|--------------|----------------|------|
| Beef short ribs | 2.3 kg | 5.0 lb | |
| Vegetable oil | 45 g | 3.0 tbsp | |

## Procedure
1. Cook the food.
"""
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as f:
            f.write(markdown_content)
            temp_path = f.name

        try:
            items = extract_from_file(temp_path)
            extracted_names = [name for name, _ in items]
            self.assertIn("Beef short ribs", extracted_names)
            self.assertIn("Vegetable oil", extracted_names)
            self.assertNotIn("Ingredient", extracted_names)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestUpdateRecipeMacros(unittest.TestCase):
    def test_format_macro_block_sodium_no_multiplier(self):
        per_serv = {
            "kcal": 500.0,
            "protein": 30.0,
            "fat": 20.0,
            "carb": 40.0,
            "fiber": 5.0,
            "sodium": 250.0,  # mg
            "serving_size_g": 350
        }
        block = format_macro_block(per_serv)
        self.assertIn("- Sodium (mg): 250 mg", block)
        self.assertNotIn("250000", block)

    def test_insert_block_idempotent(self):
        initial_markdown = """# Recipe
## Ingredients
- Beef

## Procedure
1. Cook it.

## Macro Estimate (per serving)
- Calories: 100 kcal
- Protein (g): 10.0 g
- Fat (g): 5.0 g
- Carbohydrates (g): 2.0 g
- Net Carbs (g): 1.0 g
- Fiber (g): 1.0 g
- Sodium (mg): 100 mg
- Serving size (g): 150
"""
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as f:
            f.write(initial_markdown)
            temp_path = f.name

        try:
            new_block = "## Macro Estimate (per serving)\n- Calories: 200 kcal\n- Protein (g): 20.0 g"
            insert_block_into_recipe(temp_path, new_block)
            with open(temp_path, "r", encoding="utf-8") as f:
                content1 = f.read()

            # Verify no duplicate sections
            self.assertEqual(len(re.findall(r"## Macro Estimate", content1)), 1)
            self.assertIn("Calories: 200 kcal", content1)
            self.assertNotIn("Calories: 100 kcal", content1)

            # Insert again to verify idempotency
            insert_block_into_recipe(temp_path, new_block)
            with open(temp_path, "r", encoding="utf-8") as f:
                content2 = f.read()

            self.assertEqual(len(re.findall(r"## Macro Estimate", content2)), 1)
            self.assertEqual(content1, content2)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestFetchNutritionDryRun(unittest.TestCase):
    def test_dry_run_does_not_write_file(self):
        output_file = os.path.join(tempfile.gettempdir(), "test_dry_run_output.json")
        if os.path.exists(output_file):
            os.remove(output_file)

        # Run fetch_nutrition_template with --dry-run
        import subprocess
        import sys
        cmd = [
            sys.executable,
            "scripts/fetch_nutrition_template.py",
            "--input", "living_kitchen/global_memory/global_flavor_trends.json",  # dummy valid json
            "--output", output_file,
            "--dry-run"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        self.assertFalse(os.path.exists(output_file), "Dry run should not write to output file")


class TestMacroReferenceUnits(unittest.TestCase):
    def test_new_reference_sodium_values_are_mg_per_gram(self):
        with open("living_kitchen/global_memory/global_macro_reference.json", encoding="utf-8") as f:
            ingredients = json.load(f)["ingredients"]

        self.assertGreater(ingredients["crab_meat"]["sodium_per_g"], 1.0)
        self.assertGreater(ingredients["egg_whole"]["sodium_per_g"], 1.0)
        self.assertGreater(ingredients["mayonnaise"]["sodium_per_g"], 1.0)


if __name__ == "__main__":
    unittest.main()
