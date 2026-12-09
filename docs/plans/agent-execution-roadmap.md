# Recipe Platform — Local-Agent Execution Roadmap

> **Purpose:** Turn [recipe-platform-features.md](recipe-platform-features.md) into bounded, reviewable implementation work for local coding agents in the `cooks-proving-ground` monorepo (cookbook vault + integrated AutoMise application).
>
> **Authority & Precedence:** This document is the execution contract, phase order, and architecture baseline. [recipe-platform-features.md](recipe-platform-features.md) remains the detailed product design source; wherever the two disagree (route naming, feature flags, parallelism, file paths), **this roadmap and the Phase 0 audit win**. Hermes model/profile settings live outside this repository and are out of scope.

---

## Locked Architectural Decisions

1. **Flat bundles + Lineage Graph + Fractal Ranked Pyramid (Dish Family Model):**
   - Every base dish and every fork is a standard flat bundle (`recipes/<slug>/` + `.livingkitchen/<slug>/`) so the existing parser, flavor engine, macro engine, insights, and Cook Mode work unchanged.
   - Existing in-folder `.md` files (`baseline.md`, `keto.md`, `weeknight.md`, etc.) remain built-in **Dietary Variants** of their node.
   - `.livingkitchen/<slug>/lineage.yaml` captures `recipe_id`, `family_id` (root dish slug), `parent_id`, optional `parent_variant`, `primary_branch` (e.g., `classic`, `vegan`, `keto`, `dairy_free`, `weeknight`), `flavor_focus` (subvariant facets aligned with the 6-axis `FlavorVector`, e.g., `spicy`, `sweet`, `umami`, `mild`), `fork_type`, `fork_reason`, `source_commit`, and `status`.
   - Static lineage lives in Git; dynamic ranking lives in runtime SQLite (Phase 4) and projects each dish family into a navigable **fractal pyramid** (Tier 0: Family Apex / Best Overall → Tier 1: Primary Branch leaders → Tier 2+: Flavor/subvariant leaders recursively), using confidence-smoothed scoring (Bayesian/Wilson) with visible sample counts. Before ratings exist (Phase 2), the ranker falls back deterministically to base-first/curated order.
2. **Unified API Contract (`/api/dishes/...`):**
   - Standardize all endpoints under `/api/dishes/...` (do not split into `/api/recipes/...`).
   - `GET /api/dishes` returns **family roots by default** (with `fork_count` and `top_contender` summary); `?include_forks=true` returns all nodes.
3. **Local Personal Beta Now → Hosted Multi-User Later:**
   - Phase 4 targets personal beta invites on a local/self-hosted deployment: isolated SQLite outside recipe Markdown, lightweight invite-token/pseudonymous contributor identity, rate limiting/throttling, and a moderation queue—behind a clean store/identity boundary so hosted Postgres + auth can replace it later without touching the Git vault or UI contracts.
   - Phase 6 (Capacitor) uses a configurable `VITE_API_BASE_URL` so mobile devices can connect to a LAN or beta-hosted FastAPI instance.
4. **Defer Feature Flags; Add Frontend Tests Early:**
   - Do **not** build `GET /api/features` or speculative feature flags in Phase 1; introduce a flag only when a phase genuinely needs to hide unfinished UI.
   - Add `vitest` + React Testing Library in Phase 1 and update `.github/workflows/ci.yml` to run all Python and frontend checks.
5. **Hybrid Git Workflow (Local Worktrees per Task, 1 GitHub PR per Phase):**
   - Cut one phase branch from `main` (`phase/<N>-<slug>`).
   - Implement each bounded task in a dedicated local git worktree (`phase/<N>-<slug>-t<M>`).
   - Record Gate 1 & Gate 2 review verdicts in `docs/plans/status/phase-<N>.md` on the phase branch.
   - Operator merges approved task branches locally into the phase branch, then opens **one GitHub PR into `main`** at Phase completion (Gate 3) so GitHub Actions CI validates Linux + Python matrix before `main` moves.

---

## Pre-Phase-0 Blocker: Inclusive Baseline Commit

As of commit `6e2ebaf`, `main` contains only the initial cookbook vault (`.gitignore`, `.livingkitchen/`, `README.md`, `cookbook.yaml`, `recipes/`). The AutoMise app (`web/`), `living_kitchen/`, `scripts/`, `tests/`, `docs/`, `.github/`, `tims_coleslaw/`, and 23 updated `flavor_profile.md` files are currently uncommitted in the primary checkout.

- **Required before any worktree or Phase 0 agent starts:** The operator creates a clean, inclusive committed baseline on `main` (leaving nothing behind, while keeping `.gitignore` exclusions such as `node_modules/`, `web/ui/dist/`, `__pycache__/`, and `.automise/` untracked). Recommended split: Commit 1 for cookbook vault/flavor-profile updates + `tims_coleslaw`, Commit 2 for AutoMise (`web/`, `living_kitchen/`, `scripts/`, `tests/`, `docs/`, `.github/`).
- Once baselined, **no agent ever edits the primary checkout directly**.

---

## Agent Operating Contract

Every agent assignment must obey these rules without restating them across sections:

1. **Isolation:** Work exclusively in a dedicated task worktree branched from the active phase branch. Never touch the primary checkout, never reset/stash/modify unrelated files, and never merge or push to `main` without explicit operator approval.
2. **Engine stability:** Keep existing recipe parsing, scaling, flavor calculation, Cook Mode, and vault sync behavior intact. Add features additively.
3. **Preflight before edits:** Report base commit/branch, clean worktree check, target files inspected, and baseline test status before changing code.
4. **Test discipline:** Write focused tests first for behavior changes, then run the full applicable Validation Baseline. Never claim a check passed unless you ran it; mark unavailable platform checks as `unverified`.
5. **Completion report:** Return branch/base commit, changed files, exact commands and results, commit hash, assumptions, and remaining risks.

---

## Review and Merge Gates

Use a **read-only reviewer agent distinct from the implementer** for Gates 1 and 2. **Escalation cap:** If a task fails Gate 1 or Gate 2 twice (2 review-fix cycles), stop and escalate to the operator rather than looping.

- **Gate 1 — Spec & Safety:** Verify every acceptance criterion against the actual diff, confirm scope/backward compatibility/source-of-truth boundaries, and verify no unrelated files or secrets are included. Verdict: `PASS` or blocking gaps.
- **Gate 2 — Code Quality & Validation:** After Gate 1 passes, inspect error paths, edge cases, UI accessibility, test quality, and regressions; independently run or verify the Validation Baseline. Verdict: `APPROVED` or `REQUEST_CHANGES` with file/line evidence. Record both verdicts in `docs/plans/status/phase-<N>.md`.
- **Gate 3 — Phase Integration & Merge Readiness (GitHub PR):** After all tasks in a phase pass Gates 1–2 and merge into `phase/<N>-<slug>`, verify target `main` compatibility, run full Validation Baseline, open a GitHub PR to `main`, confirm `.github/workflows/ci.yml` passes, and get operator merge approval. After merge, read back `main` and run runtime smoke checks.

---

## Execution Phases

Do not parallelize tasks that modify the same API router (`web/api/main.py`) or top-level UI shell (`web/ui/src/App.jsx`) until contracts are merged on the phase branch.

### Phase 0 — Repository & Plan Preflight (Read-Only)

**Deliverable:** `docs/plans/phase-0-audit.md` (no application code changes).

- Verify the committed inclusive baseline on `main` and confirm worktrees contain `web/`, `tests/`, `scripts/`, and `docs/`.
- Audit every task in [recipe-platform-features.md](recipe-platform-features.md) against current code in a fixed table: `Task ID | Status (implemented/partial/not started/obsolete/blocked) | Evidence | Repo Conflicts`.
- Specifically audit the existing Plan B pilot (`web/api/insights.py`, `web/api/test_insights.py`, `.livingkitchen/vietnamese_brussel_sprouts/insights.yaml`, `InsightPopover.jsx`, `IngredientTable.jsx`, `CookMode.jsx`) and produce an exact gap list rather than redoing it.
- Flag any stale paths, route names, or schema mismatches remaining in docs.

**Gate:** Operator approves `docs/plans/phase-0-audit.md`.

### Phase 1 — Minimal Foundation, Test Harness & CI Parity

**Goal:** Establish reliable automated testing and schema docs without speculative flags.

1. Add `vitest` + `@testing-library/react` + `jsdom` to `web/ui/package.json` with a smoke test verifying existing component rendering (`npm test`).
2. Align `.github/workflows/ci.yml`:
   - Discover all `web/api/test_*.py` tests (not just `test_api.py`).
   - Exclude `node_modules` from the recursive JSON validation step.
   - Add a frontend job running `npm ci`, `npm run lint`, `npm test`, and `npm run build` in `web/ui`.
3. Add minimal `.livingkitchen/_schema/README.md` documenting sidecar metadata layout (only what Phase 2–3 require; **no** `GET /api/features` yet).

**Acceptance:** All Python tests (`tests/` + `web/api/`), frontend unit tests, lint, build, and GitHub Actions CI pass cleanly; existing runtime behavior is unchanged.

### Phase 2 — Dish Family Lineage & Fractal Hierarchy (Plan C)

**Reference:** [recipe-platform-features.md](recipe-platform-features.md) (Plan C), governed by Locked Decisions #1 and #2.

Bounded task order:
1. **Schema & validation:** Define `.livingkitchen/_schema/lineage.schema.yaml` (`recipe_id`, `family_id`, `parent_id`, `parent_variant`, `primary_branch`, `flavor_focus`, `fork_type`, `fork_reason`, `source_commit`, `status`), add pilot `lineage.yaml` for `vietnamese_brussel_sprouts`, update `docs/recipe-intake.md`, and add validation/cycle/duplicate-ID tests.
2. **Lineage, comparison & ranked-family API:** Implement `web/api/lineage.py` and endpoints:
   - `GET /api/dishes` (defaults to family roots with `fork_count` + `top_contender`; `?include_forks=true` for flat list)
   - `GET /api/dishes/{slug}/lineage`
   - `GET /api/dishes/{slug}/family/ranked?branch=&flavor=&sort=` (returns the tiered fractal pyramid; uses deterministic base-first/curated ranking until Phase 4 ratings exist)
   - `GET /api/dishes/{slug}/compare/{other_slug}` (normalized ingredient, step, timing, and flavor-vector diff)
3. **Fork-creation CLI:** Implement `docs/fork-template.yaml` and `scripts/create_recipe_fork.py` with `--dry-run`, collision refusal, facet flags (`--branch`, `--flavor-focus`, `--parent-variant`), and tests proving the parent bundle is never mutated.
4. **Fractal Family & Comparison UI:** Add navigable pyramid/family explorer (`RecipeFamilyMap.jsx`) and side-by-side comparison (`RecipeCompare.jsx`) with keyboard/mobile accessibility and Vitest coverage.
5. **E2E acceptance test:** Create a Brussels sprouts child fork with at least two changes (and a nested subvariant fork), verify family navigation, accurate diff, and unchanged base.

**Acceptance:** Multi-level family ancestry and diffs are accurate; cycles/duplicates fail safely; fork creation never mutates parents; legacy dishes without `lineage.yaml` remain fully usable.

### Phase 3 — Close Plan B Insight Gaps

**Reference:** [recipe-platform-features.md](recipe-platform-features.md) (Plan B) + `docs/plans/phase-0-audit.md`.

- Close only evidenced gaps from the Phase 0 audit; do not duplicate existing models, `/api/dishes/{slug}/insights`, or `InsightPopover.jsx`.
- Add missing schema documentation (`.livingkitchen/_schema/insight.schema.yaml`), single-item routes if justified, desktop hover/focus + mobile tap polish, and Vitest + API edge-case tests.
- Coordinate ingredient/step IDs with Phase 2 fork lineage and document any remaining name/step-number matching limitations.

**Acceptance:** Brussels sprouts pilot exposes ingredient and step purpose, substitutions/alternatives, and tradeoffs cleanly on desktop and mobile without regressing checkboxes, scaling, or Cook Mode.

### Phase 4 — Personal-Beta Community Ratings, Tags & Dynamic Pyramid Ranking (Plan D)

**Pre-phase ADR gate:** Before dispatching code tasks, approve a short ADR (`docs/adr/0004-beta-community-and-ranking.md`) pinning invite-token/contributor identity, throttling limits, moderation states, and the confidence-smoothed ranking formula.

Bounded task order:
1. **Isolated persistence:** Implement `web/api/community_models.py`, `web/api/community_store.py`, and SQLite migration (`web/api/migrations/001_community.sql`) stored outside Git-tracked recipe files (e.g., `.automise/community.db`), behind a clean store interface ready for future hosted Postgres.
2. **Community API + throttling/moderation:** Implement endpoints under `/api/dishes/{slug}/community/...` and `/api/community/discover` with invite-token validation, rate limiting, sample counts, confidence intervals, and auditable report/hidden states.
3. **Plug dynamic ratings into fractal ranking:** Wire SQLite ratings + tags into `GET /api/dishes/{slug}/family/ranked` so top contenders dynamically rise to the apex per overall score, `primary_branch` (`Best Vegan`, `Best Keto`), and `flavor_focus` (`Best Spicy`, `Best Umami`, etc.).
4. **UI + invariance tests:** Add rating/tag/discovery UI wired to the fractal pyramid, plus tests proving community writes never mutate recipe or `.livingkitchen/` source files.

**Acceptance:** Beta invitees can rate/tag forks, see ranked pyramid leaders with sample counts and fork attribution, and report comments with zero mutation to recipe files.

### Phase 5 — Optional Commerce Hook (Plan E)

**Pre-phase ADR gate:** Approve a short ADR confirming privacy boundaries, disclosure copy, and checkout-intent expiry rules.

Bounded task order:
1. Define provider-neutral, decimal-safe recommendation and quote contracts (`commerce_models.py`, `commerce_providers.py`) + `.livingkitchen/_schema/commerce.schema.yaml` and Brussels sprouts pilot `commerce.yaml`.
2. Implement deterministic mock delivery provider and API routes (`/api/dishes/{slug}/commerce/recommendations`, `/api/commerce/quotes`, `/api/commerce/checkout-intent`) with tests for missing location/credentials, stale quotes, out-of-stock/price changes, denial, and cancellation.
3. Add recommendation, itemized quote, affiliate disclosure, and checkout-review UI with Vitest coverage.
4. Keep `checkout-intent` review-only; defer real delivery providers until the mock flow is accepted.

**Acceptance:** Users can inspect rationale, itemized fees/total, and cancel without placing an order; zero payment credentials are stored.

### Phase 6 — Capacitor Mobile Shell (Plan A)

**Pre-phase ADR gate:** Approve a short ADR pinning `VITE_API_BASE_URL` configuration (LAN / beta-hosted FastAPI + CORS/TLS) and native project placement (`web/ui/ios` & `web/ui/android` vs. repo root).

Bounded task order:
1. Add configurable `VITE_API_BASE_URL` across frontend API calls and verify Vite 8 + Capacitor compatibility.
2. Configure Capacitor in `web/ui/`, document local Xcode/Android Studio prerequisites in `mobile/README.md`, and generate native projects without altering web behavior.
3. Implement browser/native adapters (`timers.js`, `notifications.js`, `haptics.js`, `platform.js`) with local persistence and Vitest browser-fallback tests.
4. Connect `CookMode.jsx` + `TimerTray.jsx` to the timer adapter and execute device/emulator acceptance checks where toolchains exist.

**Acceptance:** Web app remains intact; denied permissions and API failures degrade safely; background timers are only claimed supported after real target-platform verification.

---

## Validation Baseline

Run from the repository root (PowerShell or bash). All commands below were verified passing prior to baseline commit:

- **Script & intake tests:** `python -m unittest discover -s tests -v`
- **API & insights tests:** `python -m unittest discover -s web/api -p "test_*.py" -v`
- **Python syntax check:** `python -m compileall -q web/api scripts`
- **JSON validation (excluding `node_modules`):**
  `python -c "import json, glob, os; files=[f for f in glob.glob('**/*.json', recursive=True) if 'node_modules' not in f.split(os.sep)]; [json.load(open(f, encoding='utf-8')) for f in files]; print(f'OK: {len(files)} JSON files')"`
- **Macro smoke test:** `python scripts/compute_macros.py --macro-ref living_kitchen/global_memory/global_macro_reference.json --ingredients examples/starter_cookbook/recipes/pan_seared_ribeye/ingredients_mapping.json --servings 2`
- **Frontend (from `web/ui`):** `npm run lint`, `npm test` (once Phase 1 adds Vitest), `npm run build` *(do not overwrite `package-lock.json` unless adding an approved dependency)*
- **Repo hygiene:** `git diff --check` and inspect `git diff --stat`
- **Runtime smoke (when server is running):** `GET /api/health`, `GET /api/vault/status`, `GET /api/dishes`, plus feature routes

Record unavailable platform-dependent checks (e.g., iOS/Android emulators) as `unverified`, never `passed`.

---

## Agent Handoff Template

```text
Project: Cook's Proving Ground (cooks-proving-ground)
Contract: docs/plans/agent-execution-roadmap.md (applies in full)
Design ref: docs/plans/recipe-platform-features.md#[section]
Phase / Task: Phase [N] — Task [M]: [one bounded deliverable]
Worktree / Branch: [phase/<N>-<slug>-t<M>] off [phase/<N>-<slug> @ <commit>]
Scope / Allowed files: [exact repo-relative paths]
Acceptance criteria: [observable behaviors]
Validation commands: [focused tests + applicable Validation Baseline]
Review log target: docs/plans/status/phase-[N].md
```

---

## Completion Definition

A **task** is complete when its acceptance criteria pass Gate 1 + Gate 2 (recorded in `docs/plans/status/phase-<N>.md`) and is merged into `phase/<N>-<slug>`. A **phase** is complete when Gate 3 passes (GitHub PR CI green, operator merge approved, `main` read back, and runtime smoke checks verified).
