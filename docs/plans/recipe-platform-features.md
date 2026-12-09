# Cook's Proving Ground Product Features — Implementation Plan

> **Execution handoff & precedence:** See [`agent-execution-roadmap.md`](agent-execution-roadmap.md) for local-agent task boundaries, baseline handling, hybrid worktree/PR workflow, independent review gates, phase order, validation, and merge criteria. Where this design doc and `agent-execution-roadmap.md` disagree, the roadmap and Phase 0 audit govern execution.
>
> **For local coding agents:** Follow the Operating Contract and Handoff Template in `agent-execution-roadmap.md`.

**Goal:** Turn Cook's Proving Ground into a recipe-as-code platform with mobile access, ingredient/step explanations, forked recipe lineage with dynamic fractal family ranking, optional ingredient commerce, and community discovery.

**Architecture:** Cook's Proving Ground is the single repository containing the cookbook vault and integrated AutoMise application. The existing engine remains stable while these features are added through additive API, parser, UI, and metadata layers. Recipe lineage and explanatory metadata belong in the vault; runtime aggregation, search, and UI orchestration remain part of the integrated application.

**Tech Stack:** Markdown/YAML recipe artifacts, Python/FastAPI, Pydantic, React 19, Vite, Tailwind, Vitest, Capacitor, SQLite (personal beta, replaceable with hosted Postgres/service persistence later), GitHub provenance.

**Repository & Runtime:**
- Monorepo (vault + AutoMise): `cooks-proving-ground` (use repo-relative paths in code and scripts)
- Local runtime: `http://127.0.0.1:8000` (configurable via `VITE_API_BASE_URL` for mobile/hosted deployments)

---

## Cross-Cutting Design Rules

1. **Do not mutate the base recipe for a meaningful experiment.** Create a child fork and record the parent.
2. **Keep recipe content Git-friendly.** Human-readable YAML/Markdown remains the durable source of truth.
3. **Keep generated/runtime state separate.** Ratings, delivery quotes, sessions, and user-specific data must not pollute recipe Markdown.
4. **Preserve provenance.** Every fork, explanation, rating, and recommendation needs an author/source and timestamp.
5. **No purchase without confirmation.** Commerce recommendations may be shown automatically; checkout must be explicit.
6. **Mobile is a presentation/runtime layer.** Capacitor wraps the existing web app; it does not duplicate the recipe engine.
7. **Feature flags on demand (deferred by default).** Do not add speculative feature flags up front; introduce a flag only when a phase genuinely needs to hide unfinished controls during rollout.

## Phase 0: Foundation and Data Contracts

### Task 0.1: Establish the feature metadata layout

**Files:**
- Create: `.livingkitchen/_schema/recipe_features.yaml`
- Create: `.livingkitchen/_schema/README.md`
- Modify: `README.md`

Define the stable metadata concepts:

```yaml
recipe_schema_version: 2
features:
  lineage: true
  insights: true
  community: false
  commerce: false
  mobile: false
```

Document that recipe-specific metadata lives under `.livingkitchen/<slug>/` and that user/community/runtime data does not belong in `baseline.md`.

**Validation:** YAML parses; existing recipes remain readable; `git diff --check` passes.

### Task 0.2: Feature flags and API configuration *(Deferred)*

> **Deferred per `agent-execution-roadmap.md`:** Do not implement `GET /api/features` or `web/api/settings.py` speculatively in Phase 1. Introduce deterministic feature flags only when a later phase needs to gate incomplete UI controls. Phase 1 instead focuses on adding `vitest` + React Testing Library and aligning `.github/workflows/ci.yml`.

---

# Plan A — Capacitor Mobile Shell

**Goal:** Package the existing AutoMise web UI for iOS and Android (connecting to a configurable `VITE_API_BASE_URL` for local/LAN or beta-hosted FastAPI) and expose native timers, notifications, haptics, and lifecycle behavior without rewriting the engine. Native project placement (`web/ui/ios` & `web/ui/android` vs. repo root) is finalized in the Phase 6 ADR.

### Task A.1: Create the Capacitor workspace

**Files:**
- Modify: `web/ui/package.json`
- Create: `web/ui/capacitor.config.ts`
- Create: `mobile/README.md`
- Modify: `.gitignore`

Add Capacitor core, CLI, iOS, and Android dependencies. Configure the web directory as `web/ui/dist`, set a stable app ID, and document that native projects are generated artifacts only after the web build succeeds.

**Validation:** `npm ci`; `npm run build`; `npx cap doctor`.

### Task A.2: Add native platform projects

**Files:**
- Create: `ios/`
- Create: `android/`
- Modify: `mobile/README.md`

Run `npx cap add ios` and `npx cap add android`. Do not change recipe or API behavior. Document required Xcode/Android Studio versions and local build commands.

**Validation:** `npx cap sync`; platform projects load; web assets copy into both projects.

### Task A.3: Implement timer and notification abstraction

**Files:**
- Create: `web/ui/src/native/timers.js`
- Create: `web/ui/src/native/notifications.js`
- Create: `web/ui/src/native/haptics.js`
- Create: `web/ui/src/native/platform.js`
- Test: `web/ui/src/native/*.test.js`

Use browser fallbacks when Capacitor is unavailable. Define a small interface:

```js
startTimer({ id, label, durationSeconds, recipeSlug, stepNumber })
cancelTimer(id)
notifyTimerComplete(timer)
vibrate(pattern)
```

Persist active timers locally so app restarts can recover state. Keep timer scheduling separate from recipe parsing.

**Validation:** browser fallback tests pass; timer state survives reload; native calls are isolated behind adapters.

### Task A.4: Connect Cook Mode to native timers

**Files:**
- Modify: `web/ui/src/components/CookMode.jsx`
- Modify: `web/ui/src/App.jsx`
- Create: `web/ui/src/components/TimerTray.jsx`

Add “Start timer” actions to timed procedure steps. Show active timers globally, allow cancellation, and deep-link back to the recipe/step when a timer fires.

**Validation:** existing Cook Mode behavior remains intact; browser timer flow works; `npm run build` and lint pass.

### Task A.5: Mobile acceptance pass

**Files:**
- Modify: `mobile/README.md`
- Create: `mobile/acceptance-checklist.md`

Verify cold start, offline shell loading, timer completion while backgrounded, notification permission denial, orientation changes, and safe API failure handling.

---

# Plan B — Ingredient and Step Insight Layer

**Goal:** Make every ingredient and procedure step explainable, tappable, and connected to substitutions and technique alternatives.

### Task B.1: Define insight metadata

**Files:**
- Create: `.livingkitchen/_schema/insight.schema.yaml`
- Create: `.livingkitchen/<slug>/insights.yaml` for pilot recipe
- Modify: `docs/recipe-intake.md`

Define IDs stable across edits:

```yaml
ingredients:
  - id: sauce.fish_sauce
    ingredient: Fish Sauce
    purpose: "Primary salty umami backbone"
    substitutions:
      - ingredient: soy_sauce
        reason: "Provides salt and umami but less fermented depth"
        tradeoffs: "Darker color; less marine complexity"
steps:
  - id: fry.sprouts
    purpose: "Drive off moisture and create crisp leaves"
    alternatives:
      - method: roast
        reason: "Lower oil use, but less shattering crispness"
```

### Task B.2: Extend API models and parser

**Files:**
- Modify: `web/api/models.py`
- Modify: `web/api/parser.py`
- Create: `web/api/insights.py`
- Test: `web/api/test_insights.py`

Add `IngredientInsight`, `StepInsight`, `SubstitutionOption`, and `TechniqueAlternative` models. Load metadata defensively: missing insight files return empty insight objects, never a 500.

Add endpoints:

```text
GET /api/dishes/{slug}/insights
GET /api/dishes/{slug}/ingredients/{ingredient_id}/insight
GET /api/dishes/{slug}/steps/{step_number}/insight
```

### Task B.3: Add ingredient hover/tap UI

**Files:**
- Modify: `web/ui/src/components/IngredientTable.jsx`
- Create: `web/ui/src/components/InsightPopover.jsx`
- Create: `web/ui/src/components/SubstitutionList.jsx`

Desktop uses hover/focus; mobile uses tap. Ensure keyboard and screen-reader access. Do not make the ingredient checkbox and insight trigger compete for the same click target.

### Task B.4: Add procedure-step insights

**Files:**
- Modify: `web/ui/src/components/CookMode.jsx`
- Modify: `web/ui/src/components/QuantityChip.jsx`
- Create: `web/ui/src/components/StepInsightPanel.jsx`

Allow a user to inspect why a step exists, what it accomplishes, and what alternatives change. Preserve quantity scaling and completion interactions.

**Acceptance:** an ingredient and a procedure step in the Brussels sprouts pilot both expose purpose, substitution/alternative, and tradeoff content on desktop and mobile layouts.

---

# Plan C — First-Class Recipe Forks, Lineage & Fractal Family Hierarchy

**Goal:** Represent meaningful variations as flat sibling fork bundles with explicit parentage and facets (`primary_branch`, `flavor_focus`) instead of mutating the base into version 2.0, enabling a navigable fractal pyramid that surfaces top contenders per branch and flavor profile.

### Task C.1: Define fork metadata and identity rules

**Files:**
- Create: `.livingkitchen/_schema/lineage.schema.yaml`
- Create: `.livingkitchen/vietnamese_brussel_sprouts/lineage.yaml`
- Modify: `docs/recipe-intake.md`

Define:

```yaml
recipe_id: vietnamese_brussel_sprouts
family_id: vietnamese_brussel_sprouts
parent_id: null
parent_variant: null
primary_branch: classic
flavor_focus: [umami, bright]
fork_type: base
fork_reason: "Original recipe"
source_commit: 6e2ebaf
changed_ingredients: []
changed_steps: []
status: active
```

Child example:

```yaml
recipe_id: vietnamese_brussel_sprouts_vegan_spicy
family_id: vietnamese_brussel_sprouts
parent_id: vietnamese_brussel_sprouts
parent_variant: baseline
primary_branch: vegan
flavor_focus: [spicy, umami]
fork_type: experiment
fork_reason: "Swap fish sauce for mushroom-soy glaze and add bird's eye chili heat"
changed_ingredients: [coconut_nuoc_cham.fish_sauce, garnish.thai_chili]
status: experimental
```

### Task C.2: Add lineage discovery, ranked pyramid, and comparison API

**Files:**
- Modify: `web/api/models.py`
- Create: `web/api/lineage.py`
- Modify: `web/api/main.py`
- Test: `web/api/test_lineage.py`

Standardize all endpoints under `/api/dishes/...`:

```text
GET /api/dishes                              # family roots by default (+ fork_count, top_contender); ?include_forks=true for all nodes
GET /api/dishes/{slug}/lineage               # ancestors, siblings, children, family graph
GET /api/dishes/{slug}/family/ranked?branch=&flavor=&sort=  # tiered fractal pyramid (base-first fallback until Plan D ratings exist)
GET /api/dishes/{slug}/compare/{other_slug}  # normalized ingredient, step, timing, and flavor-vector diff
```

Return a tree plus normalized diffs for ingredients, steps, timing, tags, and expected effects. Detect cycles and duplicate recipe IDs during vault validation.

### Task C.3: Add fork creation tooling

**Files:**
- Create: `docs/fork-template.yaml`
- Create: `scripts/create_recipe_fork.py`
- Test: `tests/test_create_recipe_fork.py`

The tool copies a parent recipe bundle into a new flat sibling slug (`recipes/<new_slug>/` + `.livingkitchen/<new_slug>/`), writes `lineage.yaml` (supporting `--branch`, `--flavor-focus`, `--parent-variant`), and refuses to overwrite an existing slug. It must not modify the parent. It should support `--dry-run` and emit the changed-file list.

### Task C.4: Add fractal family and comparison UI

**Files:**
- Create: `web/ui/src/components/RecipeFamilyMap.jsx`
- Create: `web/ui/src/components/RecipeCompare.jsx`
- Modify: `web/ui/src/App.jsx`

Render a navigable layered family pyramid: Tier 0 (Family Apex / top overall contender), Tier 1 (primary branches such as Classic, Vegan, Keto), and Tier 2+ (recursive subvariants grouped/filterable by `flavor_focus` such as Spicy, Sweet, Umami, Mild). Highlight the current node, allow parent/child comparison, and navigate directly to any fork.

**Acceptance:** create a Brussels sprouts child fork (and nested subvariant fork) with at least two changes, display the family pyramid, and show an accurate diff without changing the base recipe.

---

# Plan D — Community Ratings, Tags, and Discovery

**Goal:** Let personal-beta invitees discover, tag, and rate recipe forks—dynamically ranking contenders across the fractal dish family pyramid—without losing attribution or mutating Git-controlled recipes. Designed for local/self-hosted SQLite + invite-token throttling now, behind a clean store/identity interface for future hosted multi-user deployment.

### Task D.1: Define community data model

**Files:**
- Create: `web/api/community_models.py`
- Create: `web/api/community_store.py`
- Create: `web/api/migrations/001_community.sql`
- Test: `web/api/test_community_store.py`

Use a separate SQLite database or configured service database, never recipe Markdown. Minimum tables:

- `users`
- `recipe_ratings`
- `recipe_tags`
- `recipe_comments`
- `recipe_reports`
- `fork_attributions`

Ratings should include overall, flavor, texture, difficulty, repeatability, and value. Store one rating per user per recipe revision/fork, with timestamps and moderation status.

### Task D.2: Add community API

**Files:**
- Create: `web/api/community.py`
- Modify: `web/api/main.py`
- Test: `web/api/test_community.py`

Endpoints (standardized under `/api/dishes/...` for dish-scoped operations):

```text
GET  /api/dishes/{slug}/community/summary
POST /api/dishes/{slug}/community/ratings
GET  /api/dishes/{slug}/community/comments
POST /api/dishes/{slug}/community/comments
GET  /api/community/discover?tag=&branch=&flavor=&sort=&min_rating=
POST /api/community/reports
```

Use confidence-smoothed aggregate statistics (Bayesian/Wilson damping) with explicit sample counts and uncertainty indicators, and plug those scores into `GET /api/dishes/{slug}/family/ranked` so top contenders dynamically lead overall, per `primary_branch`, and per `flavor_focus`. Never present a five-star average without showing how many ratings it represents. Apply invite-token validation and per-token rate limiting/throttling.

### Task D.3: Add tags and discovery UI

**Files:**
- Create: `web/ui/src/components/CommunityPanel.jsx`
- Create: `web/ui/src/components/TagBrowser.jsx`
- Create: `web/ui/src/components/RatingForm.jsx`
- Modify: `web/ui/src/App.jsx`

Display lineage-aware ratings: distinguish a base recipe from a fork, show author/fork attribution, and link directly to the recipe node.

### Task D.4: Add moderation and provenance controls

**Files:**
- Create: `web/api/moderation.py`
- Test: `web/api/test_moderation.py`
- Modify: `docs/recipe-intake.md`

Implement report states, hidden/deleted content states, author attribution, and audit records. Community content must never silently rewrite a Git-controlled recipe.

**Acceptance:** a user can tag/rate a fork, see aggregate results with sample size, discover it by tag, and report a comment without affecting the underlying recipe files.

---

# Plan E — Optional Ingredient Commerce Hook

**Goal:** Recommend and optionally source ingredients that materially improve a recipe while showing complete fees and requiring explicit purchase confirmation.

### Task E.1: Define recommendation and provider contracts

**Files:**
- Create: `web/api/commerce_models.py`
- Create: `web/api/commerce_providers.py`
- Test: `web/api/test_commerce_models.py`

Define provider-neutral models:

```python
class IngredientRecommendation(BaseModel):
    ingredient_id: str
    reason: str
    confidence: float
    alternatives: list[str] = []

class DeliveryQuote(BaseModel):
    provider: str
    item_total: Decimal
    delivery_fee: Decimal
    service_fee: Decimal
    taxes: Decimal
    tip: Decimal = Decimal("0")
    total: Decimal
    eta_min_minutes: int | None
    eta_max_minutes: int | None
    expires_at: datetime | None
```

Never store payment credentials or card data in the application. Provider tokens belong in the connector/vault system.

### Task E.2: Store recipe-specific recommendations

**Files:**
- Create: `.livingkitchen/_schema/commerce.schema.yaml`
- Create: `.livingkitchen/vietnamese_brussel_sprouts/commerce.yaml`
- Modify: `docs/recipe-intake.md`

Recommendations must state why the ingredient improves the dish and distinguish required, recommended, and optional items. Include affiliate disclosure text and a no-commerce flag.

### Task E.3: Add provider adapter boundary

**Files:**
- Create: `web/api/commerce.py`
- Create: `web/api/providers/mock_delivery.py`
- Modify: `web/api/main.py`
- Test: `web/api/test_commerce.py`

Start with a mock provider and deterministic quote fixtures. Add real providers only behind explicit connectors and user authorization. Expose:

```text
GET /api/dishes/{slug}/commerce/recommendations
POST /api/commerce/quotes
POST /api/commerce/checkout-intent
```

`checkout-intent` must create only a reviewable intent; it must not place an order.

### Task E.4: Add commerce UI

**Files:**
- Create: `web/ui/src/components/IngredientRecommendation.jsx`
- Create: `web/ui/src/components/DeliveryQuoteCard.jsx`
- Create: `web/ui/src/components/CheckoutReview.jsx`
- Modify: `web/ui/src/components/IngredientTable.jsx`

Show recommendation rationale, provider, stock/availability, ETA, item substitutions, itemized fees, affiliate disclosure, and final total. Require a second explicit confirmation before any provider checkout call.

### Task E.5: Privacy and safety validation

**Files:**
- Create: `web/api/test_commerce_security.py`
- Modify: `docs/README.md` if present, otherwise create `docs/commerce.md`

Test missing location, missing provider credentials, stale quotes, out-of-stock items, price changes, denied permission, and checkout cancellation. Default to no purchase and no credential collection.

**Acceptance:** a user can see why an ingredient is recommended, request a quote, inspect the full total, and cancel without any order being placed.

---

# Integration, Delivery Order & Validation

Follow the exact phase sequence, ADR gates, hybrid worktree/PR workflow, and verified validation commands in [`agent-execution-roadmap.md`](agent-execution-roadmap.md):

1. Pre-Phase-0 inclusive baseline + Phase 0 read-only audit.
2. Phase 1 minimal foundation, Vitest harness, and CI parity (feature flags deferred).
3. Phase 2 Plan C dish family lineage and fractal pyramid (base-first fallback).
4. Phase 3 Plan B close evidenced insight gaps from Phase 0 audit.
5. Phase 4 Plan D personal-beta community ratings, tags, throttling, and dynamic fractal ranking (ADR-gated).
6. Phase 5 Plan E optional commerce mock and review-only checkout intent (ADR-gated).
7. Phase 6 Plan A Capacitor mobile shell with configurable `VITE_API_BASE_URL` (ADR-gated).

Do not parallelize tasks that modify `web/api/main.py` or `web/ui/src/App.jsx` before shared contracts are merged on the active phase branch. No feature is complete until existing recipe loading, Cook Mode, field notes, vault sync, and the full Validation Baseline in `agent-execution-roadmap.md` pass.

# Non-Goals for the First Release

- No automatic recipe mutation from community ratings.
- No unmoderated public recipe publishing.
- No direct payment-card handling.
- No provider-specific delivery integration before the mock contract is tested.
- No rewrite of the AutoMise parser or recipe engine merely to support these features.
