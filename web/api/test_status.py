import os
import shutil
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

from web.api.main import app
from web.api.parser import (
    list_dishes,
    parse_recipe_markdown,
    resolve_recipe_status,
    update_recipe_status_frontmatter,
)


class TestRecipeStatusLifecycle(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_resolve_recipe_status_canonical_and_legacy(self):
        self.assertEqual(resolve_recipe_status({"status": "idea"}), "idea")
        self.assertEqual(resolve_recipe_status({"status": "prototype"}), "prototype")
        self.assertEqual(resolve_recipe_status({"status": "testing"}), "testing")
        self.assertEqual(resolve_recipe_status({"status": "proven"}), "proven")

        # Legacy placeholder & chef-generated-prototype mapping
        self.assertEqual(resolve_recipe_status({"status": "placeholder"}), "idea")
        self.assertEqual(
            resolve_recipe_status(
                {"status": "placeholder", "recipe_stage": "chef-generated-prototype"}
            ),
            "prototype",
        )
        self.assertEqual(
            resolve_recipe_status({"recipe_stage": "chef-generated-prototype"}),
            "prototype",
        )
        # Canonical status wins over legacy recipe_stage
        self.assertEqual(
            resolve_recipe_status(
                {"status": "proven", "recipe_stage": "chef-generated-prototype"}
            ),
            "proven",
        )
        # Untagged defaults to fallback
        self.assertEqual(resolve_recipe_status({}), "proven")
        self.assertEqual(resolve_recipe_status({}, default_status="prototype"), "prototype")

    def test_update_recipe_status_frontmatter_surgical(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # 1. Existing status field replaced in place, preserving comments & CRLF
            p1 = os.path.join(tmpdir, "with_status.md")
            with open(p1, "w", encoding="utf-8", newline="") as f:
                f.write("---\r\nname: baseline\r\nstatus: idea\r\nservings: 4\r\n---\r\n\r\n# Test\r\n")

            update_recipe_status_frontmatter(p1, "testing")
            with open(p1, "r", encoding="utf-8", newline="") as f:
                content = f.read()
            self.assertIn("status: testing\r\n", content)
            self.assertNotIn("status: idea", content)
            self.assertIn("servings: 4\r\n", content)

            # 2. Missing status inserted after timestamp
            p2 = os.path.join(tmpdir, "no_status.md")
            with open(p2, "w", encoding="utf-8", newline="") as f:
                f.write("---\nname: baseline\nversion: 1\ntimestamp: T0\nsource_files:\n  - a.md\n---\n\n# Dish\n")

            update_recipe_status_frontmatter(p2, "proven")
            with open(p2, "r", encoding="utf-8", newline="") as f:
                lines = f.read().splitlines()
            self.assertEqual(lines[3], "timestamp: T0")
            self.assertEqual(lines[4], "status: proven")

            # 3. File with no frontmatter gets header prepended
            p3 = os.path.join(tmpdir, "no_fm.md")
            with open(p3, "w", encoding="utf-8", newline="") as f:
                f.write("# Plain Recipe\n")

            update_recipe_status_frontmatter(p3, "prototype")
            recipe = parse_recipe_markdown("plain", "baseline", p3)
            self.assertEqual(recipe.status, "prototype")
            self.assertEqual(recipe.title, "Plain Recipe")

    def test_no_fabricated_editorial_kicker_or_tailgate_category(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dish_dir = os.path.join(tmpdir, "test_chili")
            os.makedirs(dish_dir)
            with open(os.path.join(dish_dir, "baseline.md"), "w", encoding="utf-8") as f:
                f.write("---\nname: baseline\nstatus: prototype\n---\n\n# Prototype Chili\n")

            dishes = list_dishes(recipes_dir=tmpdir, livingkitchen_dir=os.path.join(tmpdir, ".lk"))
            self.assertEqual(len(dishes), 1)
            self.assertEqual(dishes[0].status, "prototype")
            self.assertFalse(hasattr(dishes[0], "kicker"))
            self.assertNotEqual(dishes[0].category, "Tailgate, Smoke & Grill")

    def test_api_status_filter_and_patch_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            recipes_dir = os.path.join(tmpdir, "recipes")
            lk_dir = os.path.join(tmpdir, ".livingkitchen")
            os.makedirs(os.path.join(recipes_dir, "draft_stew"))
            os.makedirs(os.path.join(recipes_dir, "vetted_steak"))
            os.makedirs(lk_dir)

            with open(os.path.join(recipes_dir, "draft_stew", "baseline.md"), "w", encoding="utf-8") as f:
                f.write("---\nname: baseline\nversion: 1\nstatus: prototype\n---\n\n# Draft Stew\n")
            with open(os.path.join(recipes_dir, "draft_stew", "weeknight.md"), "w", encoding="utf-8") as f:
                f.write("---\nname: weeknight\nversion: 1\n---\n\n# Draft Stew (Weeknight)\n")
            with open(os.path.join(recipes_dir, "vetted_steak", "baseline.md"), "w", encoding="utf-8") as f:
                f.write("---\nname: baseline\nversion: 1\nstatus: proven\n---\n\n# Vetted Steak\n")

            with patch("web.api.main.RECIPES_DIR", recipes_dir), patch(
                "web.api.main.LIVINGKITCHEN_DIR", lk_dir
            ):
                # Filter by status
                res_proto = self.client.get("/api/dishes?status=prototype")
                self.assertEqual(res_proto.status_code, 200)
                self.assertEqual([d["slug"] for d in res_proto.json()], ["draft_stew"])

                # Variant without explicit status inherits baseline status
                res_var = self.client.get("/api/dishes/draft_stew/variants/weeknight")
                self.assertEqual(res_var.status_code, 200)
                self.assertEqual(res_var.json()["status"], "prototype")

                # Promote baseline to testing
                res_patch = self.client.patch(
                    "/api/dishes/draft_stew/status",
                    json={"status": "testing", "variant": "baseline"},
                )
                self.assertEqual(res_patch.status_code, 200)
                self.assertEqual(res_patch.json()["status"], "testing")

                # Confirm persisted on subsequent GET
                res_after = self.client.get("/api/dishes/draft_stew")
                self.assertEqual(res_after.status_code, 200)
                self.assertEqual(res_after.json()["status"], "testing")
                self.assertEqual(res_after.json()["variant_statuses"]["baseline"], "testing")

                # Reject protected file edits
                res_protected = self.client.patch(
                    "/api/dishes/draft_stew/status",
                    json={"status": "proven", "variant": "original"},
                )
                self.assertEqual(res_protected.status_code, 400)

                # Reject invalid status value (Pydantic 422)
                res_invalid = self.client.patch(
                    "/api/dishes/draft_stew/status",
                    json={"status": "cooked_maybe", "variant": "baseline"},
                )
                self.assertEqual(res_invalid.status_code, 422)

                # Missing dish returns 404
                res_missing = self.client.patch(
                    "/api/dishes/does_not_exist/status",
                    json={"status": "proven", "variant": "baseline"},
                )
                self.assertEqual(res_missing.status_code, 404)

    def test_real_vault_recipes_have_explicit_expected_statuses_and_clean_flavor_notes(self):
        dishes = list_dishes(recipes_dir="recipes", livingkitchen_dir=".livingkitchen")
        by_slug = {d.slug: d for d in dishes}
        self.assertEqual(by_slug["american_coleslaw"].status, "idea")
        self.assertEqual(by_slug["asian_coleslaw"].status, "idea")
        self.assertEqual(by_slug["stuffing_bread_turkey_sandwich"].status, "idea")
        self.assertEqual(by_slug["lao_burger"].status, "prototype")
        self.assertEqual(by_slug["nam_khao"].status, "prototype")
        self.assertEqual(by_slug["chili_de_niles"].status, "proven")

        for d in dishes:
            self.assertFalse(hasattr(d, "kicker"))
            self.assertNotEqual(d.category, "Tailgate, Smoke & Grill")

        # Coleslaw flavor profile should never hallucinate sautéed/caramelized/toasted/phospholipid notes
        with patch("web.api.vault.vault._persisted_config", {}):
            res_slaw = self.client.get("/api/dishes/tims_coleslaw/flavor-profile")
            self.assertEqual(res_slaw.status_code, 200)
            slaw_fp = res_slaw.json()
            slaw_text = " ".join(ax["anchor"].lower() for ax in slaw_fp["axes"]) + " " + slaw_fp["aroma"].lower()
            for forbidden in (
                "caramelized allium",
                "sautéed garlic",
                "phospholipid",
                "allyl isothiocyanate",
                "piperine",
                "toasted whole spice",
                "diamond crystal",
            ):
                self.assertNotIn(forbidden, slaw_text)
            slaw_heat = next(ax for ax in slaw_fp["axes"] if ax["name"] == "Heat")
            self.assertLessEqual(slaw_heat["score"], 2.0)

            # Mac and cheese should never hallucinate hardwood smoke from smoked paprika
            res_mac = self.client.get("/api/dishes/mac_n_cheese/flavor-profile")
            self.assertEqual(res_mac.status_code, 200)
            mac_fp = res_mac.json()
            mac_text = " ".join(ax["anchor"].lower() for ax in mac_fp["axes"]) + " " + mac_fp["aroma"].lower()
            self.assertNotIn("hardwood smoke", mac_text)
            self.assertNotIn("vinegar", mac_text)

            # Cross-validation regression checks across dishes
            # 1. Thai peanut wing sauce: no dairy butter, no braised beef texture
            res_thai = self.client.get("/api/dishes/thai_peanut_wing_sauce/flavor-profile")
            self.assertEqual(res_thai.status_code, 200)
            thai_fp = res_thai.json()
            self.assertNotIn("beef", thai_fp["primary_texture"].lower())
            self.assertIn("peanut", thai_fp["primary_texture"].lower())
            thai_savory = next(ax for ax in thai_fp["axes"] if ax["name"] == "Savory")
            self.assertNotIn("sautéed garlic", thai_savory["anchor"].lower())

            # 2. Supreme meatloaf: anchovy must never trigger 'dried chiles'
            res_loaf = self.client.get("/api/dishes/supreme_meatloaf/flavor-profile")
            self.assertEqual(res_loaf.status_code, 200)
            loaf_text = " ".join(ax["anchor"].lower() for ax in res_loaf.json()["axes"])
            self.assertNotIn("dried chiles", loaf_text)

            # 3. Mexican street corn salad: no wood smoke or bacon
            res_corn = self.client.get("/api/dishes/mexican_street_corn_salad/flavor-profile")
            self.assertEqual(res_corn.status_code, 200)
            corn_fp = res_corn.json()
            corn_text = " ".join(ax["anchor"].lower() for ax in corn_fp["axes"]) + " " + corn_fp["aroma"].lower()
            self.assertNotIn("wood smoke", corn_text)
            self.assertNotIn("bacon", corn_text)

            # 4. Fauxtato salad: sugar-free dill pickles must not trigger zero-sugar sweetener
            res_faux = self.client.get("/api/dishes/fauxtato_salad/flavor-profile")
            self.assertEqual(res_faux.status_code, 200)
            faux_sweet = next(ax for ax in res_faux.json()["axes"] if ax["name"] == "Sweet")
            self.assertNotIn("sweetener", faux_sweet["anchor"].lower())

            # 5. Lao burger & Nam Khao preserve handwritten Texture & Aroma cues
            res_lao = self.client.get("/api/dishes/lao_burger/flavor-profile")
            self.assertEqual(res_lao.status_code, 200)
            self.assertIn("smashed beef", res_lao.json()["primary_texture"].lower())
            self.assertIn("lemongrass", res_lao.json()["aroma"].lower())


if __name__ == "__main__":
    unittest.main()
