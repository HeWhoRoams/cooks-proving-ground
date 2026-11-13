# Cook's Proving Ground — Recipe Vault

Personal empirical recipe collection and culinary field trials, structured as an **AutoMise Cookbook Vault**.

## Structure
- `cookbook.yaml` — Cookbook metadata and default unit settings.
- `recipes/<dish_slug>/` — Markdown recipes (`baseline.md`, `weeknight.md`, `keto.md`, `dairyfree.md`, `vegan.md`, `vegetarian.md`, `marriage.md`) and `field_notes.md`.
- `.livingkitchen/<dish_slug>/` — 6-axis sensory `flavor_profile.md`, macro audits, and staged `field_notes.jsonl`.

## Field Notes & Issue Workflow
Live cooking observations recorded in the AutoMise Web UI are staged as **GitHub Issues** on this repository targeting the specific recipe file (e.g., `recipes/seder_brisket/baseline.md`) with labels `field-note`, `dish:<slug>`, and `variant:<name>`. When a recipe is updated to address an observation, reference `Fixes #<issue_number>` in the commit message.
