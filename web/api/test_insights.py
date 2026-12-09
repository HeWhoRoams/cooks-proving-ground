import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from web.api.main import app


class TestInsightsApi(unittest.TestCase):
    def test_present_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            insights_dir = os.path.join(temp_dir, ".livingkitchen", "pilot")
            os.makedirs(insights_dir)
            with open(os.path.join(insights_dir, "insights.yaml"), "w", encoding="utf-8") as handle:
                handle.write(
                    """ingredients:
  - id: sauce.fish_sauce
    ingredient: Fish Sauce
    purpose: Salty umami backbone
    substitutions:
      - ingredient: soy_sauce
        reason: Similar salt and umami
        tradeoffs: Less marine depth
steps:
  - id: fry.sprouts
    step_number: 2
    purpose: Create crisp leaves
    alternatives:
      - method: roast
        reason: Less oil
        tradeoffs: Less shattering crispness
"""
                )
            with patch("web.api.main.LIVINGKITCHEN_DIR", os.path.join(temp_dir, ".livingkitchen")):
                response = TestClient(app).get("/api/dishes/pilot/insights")
            self.assertEqual(response.status_code, 200)
            payload = response.json()
            self.assertEqual(payload["ingredients"][0]["id"], "sauce.fish_sauce")
            self.assertEqual(payload["steps"][0]["alternatives"][0]["method"], "roast")

    def test_missing_metadata_returns_empty_response(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch("web.api.main.LIVINGKITCHEN_DIR", os.path.join(temp_dir, ".livingkitchen")):
                response = TestClient(app).get("/api/dishes/no_metadata/insights")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"dish_slug": "no_metadata", "ingredients": [], "steps": []})

    def test_invalid_encoding_returns_empty_response(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            insights_dir = os.path.join(temp_dir, ".livingkitchen", "bad_encoding")
            os.makedirs(insights_dir)
            with open(os.path.join(insights_dir, "insights.yaml"), "wb") as handle:
                handle.write(b"\xff\xfe\x00\x80")
            with patch("web.api.main.LIVINGKITCHEN_DIR", os.path.join(temp_dir, ".livingkitchen")):
                response = TestClient(app).get("/api/dishes/bad_encoding/insights")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"dish_slug": "bad_encoding", "ingredients": [], "steps": []})


if __name__ == "__main__":
    unittest.main()
