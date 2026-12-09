import unittest
import os
import tempfile
import shutil
from scripts.recipe_intake import (
    DocxExtractor,
    IngredientParser,
    ParsedIngredient,
    StepQuantityInjector,
    SeriousEatsSynthesizer,
    RecipeBundleWriter,
    process_recipe_file
)


class TestRecipeIntakeTooling(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_docx_extractor_live_file(self):
        path = "new_recipes/Blue Crab Medallions in Chiccarones.docx"
        if os.path.exists(path):
            paras = DocxExtractor.extract_paragraphs(path)
            self.assertGreater(len(paras), 20)
            self.assertTrue(any("crab" in p.lower() for p in paras))

    def test_ingredient_parser_colon_format(self):
        line = "Lump Blue Crabmeat (drained/cleaned): 454g / 1 lb"
        parsed = IngredientParser.parse_line(line)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.name, "Lump Blue Crabmeat (drained/cleaned)")
        self.assertEqual(parsed.grams, 454.0)
        self.assertIn("454", parsed.qty_metric)

        # Test fraction in imperial
        line_frac = "Mayonnaise (high quality): 80ml / 1/3 cup"
        p_frac = IngredientParser.parse_line(line_frac)
        self.assertIsNotNone(p_frac)
        self.assertEqual(p_frac.qty_imperial, "1/3 cup")
        self.assertEqual(p_frac.qty_metric, "80ml")

    def test_ingredient_parser_bullet_format(self):
        line = "• 1 lb collard greens, ribs removed"
        parsed = IngredientParser.parse_line(line)
        self.assertIsNotNone(parsed)
        self.assertIn("collard greens", parsed.name)
        self.assertAlmostEqual(parsed.grams, 453.6, delta=5)

    def test_step_quantity_injector_enforcement(self):
        ingredients = [
            ParsedIngredient(name="mayonnaise", qty_metric="80 ml", grams=80),
            ParsedIngredient(name="crab meat", qty_metric="454 g", grams=454),
            ParsedIngredient(name="clarified butter", qty_metric="45 ml", grams=45),
        ]
        
        # Step with existing quantity should be standardized
        raw_step = "Add the 454g of crab meat to the bowl."
        enforced = StepQuantityInjector.enforce_quantities(raw_step, ingredients)
        self.assertIn("454 g", enforced)

        # Step missing quantity should have quantity injected
        casual_step = "Heat clarified butter in a skillet."
        enforced_casual = StepQuantityInjector.enforce_quantities(casual_step, ingredients)
        self.assertIn("45 ml clarified butter", enforced_casual)

        # Container / descriptor test: 'large' in 'Large Egg' must not match 'large bowl'
        egg_ing = [
            ParsedIngredient(name="Large Egg (beaten)", qty_metric="50 g", grams=50),
            ParsedIngredient(name="mayonnaise", qty_metric="80 ml", grams=80),
        ]
        bowl_step = "In a large bowl, whisk together the mayonnaise and egg."
        enforced_bowl = StepQuantityInjector.enforce_quantities(bowl_step, egg_ing)
        self.assertNotIn("50 g large bowl", enforced_bowl)
        self.assertIn("large bowl", enforced_bowl)
        self.assertIn("50 g egg", enforced_bowl)

    def test_synthesizer_and_bundle_writer(self):
        paras = [
            "Blue Crab Medallions",
            "Description: A high-ratio crab cake featuring a reinforced protein matrix.",
            "Yields: 6-8 Cakes Prep Time: 15 Minutes Cook Time: 10 Minutes",
            "Ingredients:",
            "Lump Blue Crabmeat: 454g / 1 lb",
            "Mayonnaise: 80ml / 1/3 cup",
            "Instructions:",
            "In a large bowl, whisk together the 80ml mayonnaise.",
            "Add the 454g crab meat and fold gently.",
            "Step 5: Make it a Weeknight",
            "The Muffin Tin Hack: scoop into muffin tin and bake."
        ]

        bundle = SeriousEatsSynthesizer.synthesize(paras, "Blue Crab Medallions in Chiccarones.docx")
        self.assertEqual(bundle.slug, "blue_crab_medallions")
        self.assertEqual(len(bundle.ingredients), 2)
        self.assertGreater(len(bundle.why_it_works), 0)

        written = RecipeBundleWriter.write_bundle(
            bundle,
            recipes_base=os.path.join(self.test_dir, "recipes"),
            livingkitchen_base=os.path.join(self.test_dir, ".livingkitchen")
        )
        self.assertTrue(os.path.exists(written["original"]))
        self.assertTrue(os.path.exists(written["baseline"]))
        self.assertTrue(os.path.exists(written["weeknight"]))
        self.assertTrue(os.path.exists(written["flavor_profile"]))

        # Verify baseline markdown contains "Why This Recipe Works" and ingredient sections
        with open(written["baseline"], "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("## Why This Recipe Works", content)
        self.assertIn("## Ingredient Table", content)
        self.assertIn("| Lump Blue Crabmeat |", content)


if __name__ == "__main__":
    unittest.main()
