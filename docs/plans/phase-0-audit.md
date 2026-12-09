# Phase 0 — Repository & Plan Preflight Audit

- **Date:** 2026-12-09
- **Baseline Branch / Commit:** `main` @ `064d5b5` (`feat(platform): baseline AutoMise app, tooling, tests, CI, and execution plans`), built on `62e64b3` (`chore(vault): baseline flavor profiles, tims_coleslaw, and pilot insights`) and `6e2ebaf` (initial vault).
- **Audit Worktree / Branch:** `.worktrees/phase-0-preflight` (`phase/0-preflight`)
- **Application Code Modified:** None (read-only audit).

---

## 1. Baseline & Worktree Verification

- **Worktree contents verified:** A clean git worktree branched from `main` (`064d5b5`) contains the full monorepo: `.github/`, `.livingkitchen/`, `docs/`, `examples/`, `living_kitchen/`, `recipes/` (21 dishes including `tims_coleslaw`), `scripts/`, `tests/`, `web/api/`, `web/ui/`, `cookbook.yaml`, `GLOSSARY.md`, `Dockerfile`, and `run_server.py`.
- **Verified checks against baseline (`064d5b5`):**
  - `python -m unittest discover -s tests -v` — **14/14 passed** (re-verified inside worktree)
  - `python -m unittest discover -s web/api -p "test_*.py" -v` — **17/17 passed** (re-verified inside worktree)
  - `python -m compileall -q web/api scripts` — **Pass**
  - JSON validation excluding `node_modules` — **11/11 valid**
  - `scripts/compute_macros.py` smoke test — **Pass**
  - `web/ui`: `npm run lint` (`oxlint`) — **0 errors** (9 pre-existing warnings in `App.jsx`, `CookMode.jsx`, `FieldNotesDrawer.jsx`)
  - `web/ui`: `npm run build` (`vite 8.3.5`) — **Pass**
  - `web/ui`: `npm test` — **Not yet configured** (Phase 1 deliverable: Vitest + React Testing Library)

---

## 2. Current API & UI Surface (Verified, Not Inferred)

- **Backend (`web/api/`):** FastAPI `5.0.0` in `web/api/main.py` serving:
  - `GET /api/health`
  - `GET /api/vault/status`, `POST /api/vault/sync`, `POST /api/vault/configure`
  - `GET /api/dishes`, `GET /api/dishes/{dish_slug}`
  - `GET /api/dishes/{dish_slug}/insights`
  - `GET /api/dishes/{dish_slug}/variants/{variant_name}`
  - `GET /api/dishes/{dish_slug}/flavor-profile?variant=...`
  - `GET /api/dishes/{dish_slug}/notes`, `POST /api/dishes/{dish_slug}/notes`, `POST /api/dishes/{dish_slug}/notes/sync-issues`
- **Frontend (`web/ui/src/`):** React 19.3 + Vite 8.3 + Tailwind 3.4 + `oxlint`. Components: `App.jsx`, `HomePage.jsx`, `VaultStatusBar.jsx`, `VariantTabs.jsx`, `ServingStepper.jsx`, `UnitToggle.jsx`, `IngredientTable.jsx`, `InsightPopover.jsx`, `QuantityChip.jsx`, `quantityUtils.js`, `CookMode.jsx`, `FlavorRadar.jsx`, `MacroCard.jsx`, `FieldNotesDrawer.jsx`.
- **Tests:** `tests/test_recipe_intake.py`, `tests/test_scripts.py`, `web/api/test_api.py`, `web/api/test_insights.py`.

---

## 3. Feature Plan Task Audit (`docs/plans/recipe-platform-features.md`)

| Task ID | Status | Evidence | Repo Conflicts / Notes |
|---|---|---|---|
| **0.1** Feature metadata layout | `not started` | No `.livingkitchen/_schema/` directory exists. | Scope trimmed per roadmap Phase 1: add minimal `.livingkitchen/_schema/README.md` only for Phase 2–3 needs (no speculative feature flags YAML). |
| **0.2** Feature flags (`GET /api/features`) | `obsolete` *(deferred)* | No `web/api/settings.py` or `/api/features` route. | Explicitly deferred per roadmap Locked Decision #4; do not build unless a later phase requires gating unfinished UI. |
| **B.1** Insight metadata | `partial` | `.livingkitchen/vietnamese_brussel_sprouts/insights.yaml` exists (5 ingredients, 2 steps aligned to steps 5 & 8 of `recipes/vietnamese_brussel_sprouts/baseline.md`). | Missing `.livingkitchen/_schema/insight.schema.yaml` and `docs/recipe-intake.md` documentation. |
| **B.2** Insight API models & parser | `partial` | `web/api/models.py` (lines 164–193), `web/api/insights.py` (lines 1–65), `web/api/main.py` (`GET /api/dishes/{dish_slug}/insights`, lines 88–91), `web/api/test_insights.py` (3 tests passing). | Single-item routes (`ingredients/{id}/insight`, `steps/{num}/insight`) not implemented; missing tests for malformed YAML syntax, non-dict YAML root, and partial-entry fault tolerance. |
| **B.3** Ingredient hover/tap UI | `partial` | `web/ui/src/components/InsightPopover.jsx` wired into `IngredientTable.jsx` (lines 57–61, 96) with `stopPropagation()`. | Click-only (no Escape/outside-click close, no desktop hover/focus preview, potential mobile right-edge clipping with `left-0`); fuzzy substring name matching (`IngredientTable.jsx:58-61`) is brittle for overlapping names; no Vitest tests. |
| **B.4** Procedure-step insights | `partial` | `CookMode.jsx` (lines 22, 180–199) renders `currentInsight` with purpose, alternatives, and tradeoffs. | **Main Directions view (`App.jsx:483-537`) does not render `insights.steps` at all**—step insights are currently invisible outside Cook Mode. No Vitest tests. |
| **C.1** Fork metadata & identity rules | `not started` | No `.livingkitchen/_schema/lineage.schema.yaml` or `lineage.yaml` files exist. | Ready for Phase 2 under Locked Decision #1 (`family_id`, `parent_id`, `parent_variant`, `primary_branch`, `flavor_focus`). |
| **C.2** Lineage, ranked pyramid & comparison API | `not started` | No `web/api/lineage.py` or `web/api/test_lineage.py`. | Standardized under `/api/dishes/...` per Locked Decision #2 (`GET /api/dishes` root default + `/lineage`, `/family/ranked`, `/compare/{other_slug}`). |
| **C.3** Fork creation CLI | `not started` | No `docs/fork-template.yaml`, `scripts/create_recipe_fork.py`, or `tests/test_create_recipe_fork.py`. | Ready for Phase 2. |
| **C.4** Fractal family & comparison UI | `not started` | No `RecipeFamilyMap.jsx` or `RecipeCompare.jsx`. | Ready for Phase 2 after Vitest is added in Phase 1. |
| **D.1** Community data model | `not started` | No `community_models.py`, `community_store.py`, or SQL migrations. | **ADR-gated** (`docs/adr/0004-beta-community-and-ranking.md`) before Phase 4 dispatch; personal-beta SQLite + invite-token throttling. |
| **D.2** Community API | `not started` | No `web/api/community.py`. | **ADR-gated**; dish-scoped routes standardized to `/api/dishes/{slug}/community/...` and wired into `/api/dishes/{slug}/family/ranked`. |
| **D.3** Tags & discovery UI | `not started` | No `CommunityPanel.jsx`, `TagBrowser.jsx`, or `RatingForm.jsx`. | Depends on Phase 2 fractal family UI + Phase 4 ADR. |
| **D.4** Moderation & provenance controls | `not started` | No `web/api/moderation.py`. | **ADR-gated** (Phase 4). |
| **E.1–E.5** Optional commerce hook | `not started` | No `commerce*.py`, `providers/mock_delivery.py`, `commerce.yaml`, or commerce UI components. | **ADR-gated** (Phase 5); mock-first, review-only `checkout-intent`. |
| **A.1–A.5** Capacitor mobile shell | `not started` | No Capacitor deps in `web/ui/package.json`, no `capacitor.config.ts`, no `web/ui/src/native/`, no `mobile/`. Note: `CookMode.jsx` already has a local step countdown timer (`lines 57-77, 201-234`) that must be preserved/bridged cleanly. | **ADR-gated** (Phase 6) to pin `VITE_API_BASE_URL` connectivity and `ios/`/`android/` directory placement (`web/ui/` vs. repo root) + Vite 8 compatibility. |

---

## 4. Deep Plan B Gap List (Input for Phase 3)

Do **not** reimplement `web/api/insights.py`, `RecipeInsightsResponse` models, `/api/dishes/{dish_slug}/insights`, `.livingkitchen/vietnamese_brussel_sprouts/insights.yaml`, `InsightPopover.jsx`, or Cook Mode's `aside` block. Close only these evidenced gaps:

1. **Gap B-1 (Schema & intake docs):** Create `.livingkitchen/_schema/insight.schema.yaml` and document `insights.yaml` authoring in `docs/recipe-intake.md`.
2. **Gap B-2 (API edge-case tests & single-item endpoints):** Add tests in `web/api/test_insights.py` for malformed YAML syntax, non-mapping YAML roots, and partial bad entries preserving valid siblings. Add single-item lookup routes (`GET /api/dishes/{slug}/ingredients/{ingredient_id}/insight`, `GET /api/dishes/{slug}/steps/{step_number}/insight`) only if justified by UI/client need.
3. **Gap B-3 (Popover UX & matching resilience):** Add `Escape` + outside-click dismissal, prevent viewport overflow on mobile, optionally support desktop hover/focus without breaking tap, and tighten ingredient matching in `IngredientTable.jsx:57-61` (prefer exact normalized match before substring fallback; support stable ingredient IDs once available).
4. **Gap B-4 (Main Directions step insights):** Render `insights.steps` (collapsible or subtle trigger) in `App.jsx:483-537` so step purpose/alternatives are accessible on the main recipe page, not only inside `CookMode.jsx`.
5. **Gap B-5 (Frontend unit tests):** Add Vitest tests verifying `InsightPopover` toggle/dismiss without toggling the parent ingredient checkbox, plus step-insight rendering in both Directions and `CookMode`.

---

## 5. Additional Repo Hygiene Findings (For Phase 1)

1. **CI test coverage gaps (`.github/workflows/ci.yml`):**
   - Line 39 runs only `python -m unittest web/api/test_api.py`, omitting `web/api/test_insights.py` and future `test_*.py` files. Switch to `python -m unittest discover -s web/api -p "test_*.py"`.
   - Line 31 runs `glob.glob('**/*.json', recursive=True)` without excluding `node_modules/`, which will fail or crawl thousands of files once frontend CI installs packages.
   - No frontend lint/test/build job exists in CI yet.
2. **Stale absolute Windows paths outside `docs/plans/`:**
   - `docs/recipe-intake.md` (lines 7, 38, 49) still hardcodes `C:/github/cooks-proving-ground`. Clean up when updating intake docs in Phase 2/3.
3. **Worktree ignore rule:**
   - Currently `.worktrees/` is excluded locally via `.git/info/exclude`. Consider adding `.worktrees/` to `.gitignore` in Phase 1 so all contributors/agents get the same protection automatically.
4. **Pre-existing `oxlint` warnings (9 warnings, 0 errors):**
   - Present in `web/ui/src/App.jsx:204`, `CookMode.jsx:35,59,74`, and `FieldNotesDrawer.jsx:16,43,101,109,103`. Non-blocking today (`exit 0`), tracked here so future reviewers distinguish pre-existing warnings from regressions.

---

## 6. Readiness Verdict

- **Baseline:** Ready (`main` @ `064d5b5`, clean worktree verified).
- **Next Recommended Dispatch:** Upon operator approval of this audit, merge `phase/0-preflight` into `main` and open `phase/1-foundation` for **Phase 1 (Vitest + RTL harness, CI parity, minimal `.livingkitchen/_schema/README.md`, `.worktrees/` ignore)**.
