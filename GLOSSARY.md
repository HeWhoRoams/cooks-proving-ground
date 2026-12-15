# LivingKitchen Context Glossary

The domain model and canonical terminology for the LivingKitchen Recipe Book and its web companion.

## Language

**Dish**:
A distinct culinary recipe bundle represented as a flat directory under `recipes/<slug>/` (paired with `.livingkitchen/<slug>/`) containing a truth source, baseline, and optional derived dietary variants.
_Avoid_: Meal, recipe folder, food item

**Dish Family**:
A root Dish together with all of its descendant Fork Nodes sharing the same `family_id`, navigable as a dynamic ranked pyramid (overall apex → primary dietary branches → recursive flavor subvariants).
_Avoid_: Recipe group, recipe tree, folder tree

**Fork Node**:
A first-class child Dish bundle (`recipes/<fork_slug>/` + `.livingkitchen/<fork_slug>/`) created from a parent Dish or Fork with explicit `lineage.yaml` parentage (`family_id`, `parent_id`, `primary_branch`, `flavor_focus`), without mutating its parent.
_Avoid_: Overwriting baseline, version 2.0

**Variant** *(Dietary Variant)*:
An in-bundle deterministic `.md` adaptation of a single Dish node targeting a dietary or operational constraint (`baseline.md`, `weeknight.md`, `marriage.md`, `vegetarian.md`, `vegan.md`, `dairy_free.md`, `keto.md`). Distinct from a first-class **Fork Node**.
_Avoid_: Version, modification, fork (for in-bundle `.md` files)

**Truth Source**:
The authoritative human-authored or human-modified recipe document (`original.md` or an explicitly flagged baseline) from which all downstream variants are synthesized.
_Avoid_: Raw recipe, input file, draft

**Cook Mode**:
An interactive, distraction-free kitchen interface featuring step-by-step progression, ingredient checkboxes, timers, screen wake lock, and real-time portion scaling.
_Avoid_: Reader view, execution mode, presentation mode

**Inline Quantities**:
The mandatory, explicit restatement of measured ingredient amounts directly inside procedural instruction steps (e.g., "Add 15 g neutral oil"), dynamically scaled when serving sizes change.
_Avoid_: Ingredient pointers, step references, implied amounts

**Quantity Token**:
A structured, parsed data representation of an ingredient measurement inside procedural text that scales reactively with the serving ratio while strictly protecting non-scaling values (temperatures, durations, step numbers).
_Avoid_: Measurement tag, amount chip, regex swap

**Flavor Vector**:
The 6-dimensional numerical sensory model characterizing a dish across `[sweet, sour, bitter, salty, umami, heat]` on a 1–10 scale, visualized via sensory radar and axis charts.
_Avoid_: Taste score, flavor rating, profile numbers

**Dietary Badge**:
Visual indicator tags displayed on recipe cards and variant tab switchers highlighting dietary certifications and constraints (e.g., Vegetarian, Vegan, Dairy-Free, Keto, Weeknight, Marriage).
_Avoid_: Filter tag, category icon, diet label

**Macro Profile**:
The deterministic per-serving macronutrient totals (Calories, Protein, Fat, Carbohydrates, Net Carbs, Fiber, Sodium) computed from ingredient gram weights against reference nutritional data.
_Avoid_: Nutrition facts, dietary stats, calorie count

**Batch Macros**:
The cumulative macronutrient totals for the entire prepared recipe, scaling linearly with the selected serving count.
_Avoid_: Total dish calories, pot nutrition, gross macros

**Prep Section** *(Make-Ahead Prep)*:
The optional, portion-scaled ahead-of-time checklist rendered at the bottom of a recipe (`Knife Work & Cutting`, `Measure & Stage`, `Advance Setup`), parsed from an explicit `## Prep` Markdown section when authored or deterministically derived from the active variant's ingredients and procedure. Distinct from `Before You Begin`, which holds critical technique or safety prerequisites.
_Avoid_: Required pre-steps, static prep notes

**Cook State**:
The transient, client-side persisted state of an active cooking session (checked ingredients, active procedural step, active timers, selected serving count).
_Avoid_: Session cache, user progress, temporary cookies

**Proving Ground Stage** *(Recipe Status)*:
The 4-stage empirical lifecycle recorded in a recipe file's YAML frontmatter (`status: idea | prototype | testing | proven`):
- `idea` — Inspiration backlog or incomplete concept (`TBD` quantities or method).
- `prototype` — Cookable draft or starting formula ready for its first kitchen trial, not yet physically cooked.
- `testing` — Cooked at least once and actively iterating based on field notes.
- `proven` — Cooked, tasted, and vetted as a repeatable baseline.
_Avoid_: Placeholder, finished, done

**Kitchen Companion**:
The separate web application module dedicated exclusively to recipe browsing, variant inspection, portion scaling, and kitchen execution, cleanly decoupled from the AI recipe generation pipeline.
_Avoid_: Recipe generator UI, admin console
