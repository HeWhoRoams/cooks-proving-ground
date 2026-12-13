import os
import tempfile
import unittest

from web.api.models import DishSummary
from web.api.parser import list_dishes


class TestDishKickerDefaults(unittest.TestCase):
    def test_generic_recipe_has_no_tested_kicker(self):
        with tempfile.TemporaryDirectory() as recipes_dir:
            os.mkdir(os.path.join(recipes_dir, "plain_recipe"))
            dishes = list_dishes(
                recipes_dir=recipes_dir,
                livingkitchen_dir=os.path.join(recipes_dir, ".livingkitchen"),
            )

        self.assertEqual(len(dishes), 1)
        self.assertEqual(dishes[0].kicker, "")
        self.assertEqual(DishSummary(slug="plain_recipe", title="Plain Recipe").kicker, "")


if __name__ == "__main__":
    unittest.main()
