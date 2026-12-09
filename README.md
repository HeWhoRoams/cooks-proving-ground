# Cook's Proving Ground — Culinary Engine & Recipe Vault

Personal empirical recipe collection, culinary field trials, and the **AutoMise** kitchen engine & Web UI in a single unified repository.

## Structure
- `cookbook.yaml` — Cookbook metadata and default unit settings.
- `recipes/<dish_slug>/` — Markdown recipes (`baseline.md`, `weeknight.md`, `keto.md`, `dairyfree.md`, `vegan.md`, `vegetarian.md`, `marriage.md`) and `field_notes.md`.
- `.livingkitchen/<dish_slug>/` — 6-axis sensory `flavor_profile.md`, macro audits, and staged `field_notes.jsonl`.
- `web/` — FastAPI backend (`web/api/`) and React + Vite frontend (`web/ui/`).
- `scripts/` — Recipe intake, flavor calibration, and macro calculation tools.

## Running Locally

```bash
python run_server.py
```

- Local Web UI: `http://127.0.0.1:8000`
- Direct recipe URL: `http://127.0.0.1:8000#<slug>`

## Chat Recipe Intake

Paste a recipe into the Hermes project conversation. The recipe intake workflow writes the recipe bundle here, validates it, and verifies that AutoMise serves it from this vault. See [docs/recipe-intake.md](file:///c:/github/cooks-proving-ground/docs/recipe-intake.md) for the contract and validation steps.

## Field Notes & Issue Workflow

Live cooking observations recorded in the AutoMise Web UI are staged as **GitHub Issues** on this repository targeting the specific recipe file (e.g., `recipes/seder_brisket/baseline.md`) with labels `field-note`, `dish:<slug>`, and `variant:<name>`. When a recipe is updated to address an observation, reference `Fixes #<issue_number>` in the commit message.
