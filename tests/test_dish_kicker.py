import os
import tempfile
import unittest

from web.api.models import DishSummary
from web.api.parser import list_dishes


class TestDishMetadataCleanliness(unittest.TestCase):
    def test_dish_summary_has_no_kicker_attribute(self):
        self.assertNotIn("kicker", DishSummary.model_fields)

    def test_no_fabricated_tailgate_or_pitmaster_metadata(self):
        with tempfile.TemporaryDirectory() as recipes_dir:
            os.mkdir(os.path.join(recipes_dir, "plain_recipe"))
            os.mkdir(os.path.join(recipes_dir, "smoked_egg_test"))
            dishes = list_dishes(
                recipes_dir=recipes_dir,
                livingkitchen_dir=os.path.join(recipes_dir, ".livingkitchen"),
            )

        self.assertEqual(len(dishes), 2)
        for dish in dishes:
            self.assertFalse(hasattr(dish, "kicker"))
            self.assertNotEqual(dish.category, "Tailgate, Smoke & Grill")


if __name__ == "__main__":
    unittest.main()
