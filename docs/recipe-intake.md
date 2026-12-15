# Recipe Intake

Cook's Proving Ground is the unified Cookbook Vault and AutoMise application repository.

## Paths

- Repository / Vault: `C:/github/cooks-proving-ground`
- Local web page: `http://127.0.0.1:8000`
- Recipe page: `http://127.0.0.1:8000#<recipe_slug>`

## Chat intake

Paste a recipe into the Hermes Slack conversation. The recipe intake workflow will:

1. Resolve the active vault and inspect its Git status.
2. Convert the pasted text into a slug.
3. Write a faithful source transcription to `recipes/<slug>/original.md`.
4. Write a structured concept (`status: idea`) or cookable starting draft (`status: prototype`) to `recipes/<slug>/baseline.md`. Only recipes that have been physically cooked and vetted should carry `status: proven` (use `status: testing` while actively iterating after a first cook).
5. Write `.livingkitchen/<slug>/flavor_profile.md`.
6. Validate the recipe and preserve uncertainty instead of inventing measurements.
7. Write plain, concrete kitchen prose: avoid hype words (`quintessential`, `elevated`, `definitive`, `food-science engineered`), pseudo-science jargon, decorative emojis, and em dashes as sentence connectors.
8. Verify AutoMise is serving the same vault and that the recipe appears in `/api/dishes`.

The recipe should appear after refreshing the AutoMise page. Open it directly with:

```text
http://127.0.0.1:8000#<recipe_slug>
```

## Existing recipes

If the slug already exists, the intake workflow must inspect the existing bundle before changing it. `original.md` is the truth-source transcription and should not be overwritten during an improvement unless Tim explicitly requests that.

## Validation

From the Cook's Proving Ground repository:

```bash
python run_server.py --cookbook-path C:/github/cooks-proving-ground
```

Then verify:

```text
GET /api/health
GET /api/vault/status
GET /api/dishes
```

The vault status must report `C:\\github\\cooks-proving-ground`, and the new recipe slug must be present in the dishes response.

No commit is made by default for inspiration intake. Commit only when explicitly requested.
