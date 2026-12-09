import io
import json
import os
import shutil
import tempfile
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

from web.api.main import app
from web.api.parser import parse_recipe_markdown, parse_flavor_profile, tokenize_step_text


class TestApiAndParser(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.starter_root = os.path.join("examples", "starter_cookbook")
        self.starter_recipes = os.path.join(self.starter_root, "recipes")
        self.starter_lk = os.path.join(self.starter_root, ".livingkitchen")
        self.sample_dish = "pan_seared_ribeye"

    def test_tokenize_step_text(self):
        step_text = "SEAR beef in 45 g oil (ING-022) in heavy pot over medium-high heat for 15 minutes."
        tokens, duration = tokenize_step_text(step_text)
        self.assertEqual(len(tokens), 1)
        self.assertEqual(tokens[0].base_value, 45.0)
        self.assertEqual(tokens[0].unit, "g")
        self.assertEqual(duration, 15)

    def test_tokenize_step_text_dual(self):
        step_text = "Whisk 60 ml (1/4 cup) olive oil with 15 g (1 tbsp) kosher salt and 2 cloves garlic."
        tokens, duration = tokenize_step_text(step_text)
        self.assertEqual(len(tokens), 3)

        # Token 1: 60 ml (1/4 cup)
        self.assertTrue(tokens[0].is_dual)
        self.assertEqual(tokens[0].raw_match, "60 ml (1/4 cup)")
        self.assertEqual(tokens[0].metric_val, 60.0)
        self.assertEqual(tokens[0].metric_unit, "ml")
        self.assertEqual(tokens[0].imperial_val, 0.25)
        self.assertEqual(tokens[0].imperial_unit, "cup")

        # Token 2: 15 g (1 tbsp)
        self.assertTrue(tokens[1].is_dual)
        self.assertEqual(tokens[1].raw_match, "15 g (1 tbsp)")
        self.assertEqual(tokens[1].metric_val, 15.0)
        self.assertEqual(tokens[1].metric_unit, "g")
        self.assertEqual(tokens[1].imperial_val, 1.0)
        self.assertEqual(tokens[1].imperial_unit, "tbsp")

        # Token 3: 2 cloves
        self.assertFalse(tokens[2].is_dual)
        self.assertEqual(tokens[2].raw_match, "2 cloves")
        self.assertEqual(tokens[2].base_value, 2.0)
        self.assertEqual(tokens[2].unit, "cloves")

    def test_parse_baseline_recipe(self):
        baseline_path = os.path.join(self.starter_recipes, self.sample_dish, "baseline.md")
        self.assertTrue(os.path.exists(baseline_path))

        recipe = parse_recipe_markdown(self.sample_dish, "baseline", baseline_path)
        self.assertIn("Ribeye", recipe.title)
        self.assertEqual(recipe.default_servings, 2)
        self.assertGreater(len(recipe.ingredients), 5)
        self.assertGreater(len(recipe.procedure), 4)
        self.assertIsNotNone(recipe.macros)
        self.assertEqual(recipe.macros.calories, 680.0)
        self.assertEqual(recipe.macros.protein, 52.0)
        self.assertEqual(recipe.macros.sodium, 890.0)

    def test_parse_flavor_profile(self):
        fp_path = os.path.join(self.starter_lk, self.sample_dish, "flavor_profile.md")
        self.assertTrue(os.path.exists(fp_path))

        fp = parse_flavor_profile(self.sample_dish, fp_path)
        self.assertIsNotNone(fp)
        self.assertEqual(len(fp.axes), 6)
        self.assertEqual(fp.vector, [7.0, 2.0, 1.0, 3.0, 9.5, 9.0])

    def test_api_health(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")

    def test_api_dishes_list(self):
        with patch("web.api.main.RECIPES_DIR", self.starter_recipes), patch(
            "web.api.main.LIVINGKITCHEN_DIR", self.starter_lk
        ):
            res = self.client.get("/api/dishes")
            self.assertEqual(res.status_code, 200)
            dishes = res.json()
            self.assertGreater(len(dishes), 0)
            slugs = [d["slug"] for d in dishes]
            self.assertIn(self.sample_dish, slugs)

    def test_api_get_variant(self):
        with patch("web.api.main.RECIPES_DIR", self.starter_recipes), patch(
            "web.api.main.LIVINGKITCHEN_DIR", self.starter_lk
        ):
            res = self.client.get(f"/api/dishes/{self.sample_dish}/variants/baseline")
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["dish_slug"], self.sample_dish)
            self.assertEqual(data["variant_name"], "baseline")
            self.assertGreater(len(data["ingredients"]), 0)
            self.assertGreater(len(data["procedure"]), 0)

    def test_api_get_flavor_profile(self):
        with patch("web.api.main.RECIPES_DIR", self.starter_recipes), patch(
            "web.api.main.LIVINGKITCHEN_DIR", self.starter_lk
        ):
            res = self.client.get(f"/api/dishes/{self.sample_dish}/flavor-profile")
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["vector"], [7.0, 2.0, 1.0, 3.0, 9.5, 9.0])

    def test_api_not_found(self):
        res = self.client.get("/api/dishes/non_existent_dish/variants/baseline")
        self.assertEqual(res.status_code, 404)

    def test_api_field_notes_lifecycle(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            recipes_dir = os.path.join(temp_dir, "recipes")
            livingkitchen_dir = os.path.join(temp_dir, ".livingkitchen")
            shutil.copytree(
                os.path.join(self.starter_recipes, self.sample_dish),
                os.path.join(recipes_dir, self.sample_dish),
            )
            shutil.copytree(
                os.path.join(self.starter_lk, self.sample_dish),
                os.path.join(livingkitchen_dir, self.sample_dish),
            )

            with patch("web.api.main.RECIPES_DIR", recipes_dir), patch(
                "web.api.main.LIVINGKITCHEN_DIR", livingkitchen_dir
            ):
                # 1. Post note
                post_payload = {
                    "variant": "weeknight",
                    "step_number": 2,
                    "tags": ["heat", "sear"],
                    "text": "Seared in cast iron skillet at 425F. Crust developed rapidly.",
                    "author": "Field Cook",
                }
                res_post = self.client.post(
                    f"/api/dishes/{self.sample_dish}/notes", json=post_payload
                )
                self.assertEqual(res_post.status_code, 200)
                created = res_post.json()
                self.assertTrue(created["id"])
                self.assertEqual(created["step_number"], 2)
                self.assertIn("heat", created["tags"])

                # 2. Get notes
                res_get = self.client.get(f"/api/dishes/{self.sample_dish}/notes")
                self.assertEqual(res_get.status_code, 200)
                notes_data = res_get.json()
                self.assertGreaterEqual(notes_data["count"], 1)
                self.assertTrue(any(n["id"] == created["id"] for n in notes_data["notes"]))

                # 3. Empty text validation error
                res_bad = self.client.post(
                    f"/api/dishes/{self.sample_dish}/notes", json={"text": ""}
                )
                self.assertEqual(res_bad.status_code, 400)

    def test_vault_status_and_starter_cookbook(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cfg_path = os.path.join(temp_dir, "vault_config.json")
            with patch("web.api.vault.vault.config_path", cfg_path), patch.dict(
                "web.api.vault.vault._persisted_config", {}, clear=True
            ):
                res_status = self.client.get("/api/vault/status")
                self.assertEqual(res_status.status_code, 200)
                status_data = res_status.json()
                self.assertIn("cookbook_title", status_data)

                res_cfg = self.client.post(
                    "/api/vault/configure", json={"use_starter": True}
                )
                self.assertEqual(res_cfg.status_code, 200)
                starter_status = res_cfg.json()
                self.assertEqual(starter_status["mode"], "starter")
                self.assertEqual(
                    starter_status["cookbook_title"], "AutoMise Starter Kitchen"
                )

                res_dishes = self.client.get("/api/dishes")
                self.assertEqual(res_dishes.status_code, 200)
                dishes = res_dishes.json()
                self.assertEqual(len(dishes), 1)
                self.assertEqual(dishes[0]["slug"], "pan_seared_ribeye")

    def test_field_notes_github_issue_staging(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            recipes_dir = os.path.join(temp_dir, "recipes")
            livingkitchen_dir = os.path.join(temp_dir, ".livingkitchen")
            shutil.copytree(
                os.path.join(self.starter_recipes, self.sample_dish),
                os.path.join(recipes_dir, self.sample_dish),
            )
            shutil.copytree(
                os.path.join(self.starter_lk, self.sample_dish),
                os.path.join(livingkitchen_dir, self.sample_dish),
            )

            with patch("web.api.main.RECIPES_DIR", recipes_dir), patch(
                "web.api.main.LIVINGKITCHEN_DIR", livingkitchen_dir
            ), patch.dict(
                "web.api.vault.vault._persisted_config", {}, clear=True
            ), patch.dict(
                os.environ, {"GITHUB_TOKEN": "", "GITHUB_REPO": ""}, clear=False
            ):
                post_payload = {
                    "variant": "weeknight",
                    "step_number": 3,
                    "tags": ["timing", "heat"],
                    "text": "Reduced sear by 30 seconds; crust reached mahogany early.",
                    "author": "Field Cook",
                }
                res_post = self.client.post(
                    f"/api/dishes/{self.sample_dish}/notes", json=post_payload
                )
                self.assertEqual(res_post.status_code, 200)
                note = res_post.json()
                self.assertEqual(note["status"], "staged")
                self.assertIsNone(note["issue_number"])
                self.assertEqual(
                    note["target_file"], f"recipes/{self.sample_dish}/weeknight.md"
                )

                class DummyResponse:
                    status = 201

                    def read(self):
                        return json.dumps(
                            {
                                "number": 42,
                                "html_url": "https://github.com/HeWhoRoams/cooks-proving-ground/issues/42",
                            }
                        ).encode("utf-8")

                    def __enter__(self):
                        return self

                    def __exit__(self, *args):
                        pass

                with patch.dict(
                    os.environ,
                    {
                        "GITHUB_TOKEN": "ghp_testtoken123",
                        "GITHUB_REPO": "HeWhoRoams/cooks-proving-ground",
                    },
                    clear=False,
                ), patch(
                    "urllib.request.urlopen", return_value=DummyResponse()
                ) as mock_urlopen:
                    res_sync = self.client.post(
                        f"/api/dishes/{self.sample_dish}/notes/sync-issues"
                    )
                    self.assertEqual(res_sync.status_code, 200)
                    sync_data = res_sync.json()
                    self.assertTrue(sync_data["success"])
                    self.assertEqual(sync_data["issues_created"], 1)
                    self.assertTrue(mock_urlopen.called)

                    res_notes = self.client.get(f"/api/dishes/{self.sample_dish}/notes")
                    notes_list = res_notes.json()["notes"]
                    synced_note = next(n for n in notes_list if n["id"] == note["id"])
                    self.assertEqual(synced_note["status"], "issue_created")
                    self.assertEqual(synced_note["issue_number"], 42)
                    self.assertIn("/issues/42", synced_note["issue_url"])

    def test_split_repositories_export(self):
        from scripts.split_repositories import export_automise_engine, export_cookbook_vault

        with tempfile.TemporaryDirectory() as temp_dir:
            engine_dir = os.path.join(temp_dir, "AutoMise")
            export_automise_engine(".", engine_dir, init_git=False)

            self.assertTrue(os.path.isdir(os.path.join(engine_dir, "web")))
            self.assertTrue(
                os.path.isfile(
                    os.path.join(
                        engine_dir,
                        "examples",
                        "starter_cookbook",
                        "recipes",
                        "pan_seared_ribeye",
                        "baseline.md",
                    )
                )
            )
            self.assertFalse(os.path.exists(os.path.join(engine_dir, "recipes")))

            if os.path.isdir("recipes"):
                cookbook_dir = os.path.join(temp_dir, "cooks-proving-ground")
                export_cookbook_vault(".", cookbook_dir, init_git=False)
                self.assertTrue(os.path.isfile(os.path.join(cookbook_dir, "cookbook.yaml")))
                self.assertFalse(os.path.exists(os.path.join(cookbook_dir, "web")))

    def test_dynamic_flavor_profile_variants_and_anchors(self):
        # Verify real vault recipes have zero generic boilerplate anchors and adjust across variants
        res_base = self.client.get("/api/dishes/roasted_carrots_with_harrissa_and_maple/flavor-profile?variant=baseline")
        self.assertEqual(res_base.status_code, 200)
        base_data = res_base.json()
        base_sweet = next(ax for ax in base_data["axes"] if ax["name"] == "Sweet")
        self.assertEqual(base_sweet["score"], 8.0)
        self.assertIn("maple", base_sweet["anchor"].lower())
        for ax in base_data["axes"]:
            self.assertNotIn("standardized culinary balance", ax["anchor"].lower())
            self.assertNotIn("systematically derived", ax["anchor"].lower())

        # Keto variant swaps maple syrup for brown butter -> Sweet score and anchor dynamically adjust
        res_keto = self.client.get("/api/dishes/roasted_carrots_with_harrissa_and_maple/flavor-profile?variant=keto")
        self.assertEqual(res_keto.status_code, 200)
        keto_data = res_keto.json()
        keto_sweet = next(ax for ax in keto_data["axes"] if ax["name"] == "Sweet")
        self.assertLess(keto_sweet["score"], base_sweet["score"])
        self.assertNotIn("maple", keto_sweet["anchor"].lower())


if __name__ == "__main__":
    unittest.main()
