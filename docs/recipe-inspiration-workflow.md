# Recipe Inspiration Workflow

This workflow is for ideas that are interesting enough to capture but are not ready to become finished recipes.

## Stages

### 1. Inspiration backlog
Capture the idea without pretending the recipe is solved.

Record:
- Working title
- The food or technique that inspired it
- The desired eating experience
- One or two open questions

Repository output:
- `recipes/<slug>/original.md`
- `recipes/<slug>/baseline.md` with `status: idea` (legacy `status: placeholder` is also recognized as `idea`)

### 2. Shape the experiment
Before cooking, define the smallest useful test.

Record:
- The main hypothesis
- What must be learned in this cook
- The variables to hold constant
- The variables to change
- A rough ingredient and equipment list

Repository output:
- `recipes/<slug>/baseline.md` with `status: prototype`
- `.livingkitchen/<slug>/flavor_profile.md`

The baseline may contain starting estimates or `TBD` quantities. It is a test plan, not a claim that the recipe is proven.

### 3. Cook and observe
Cook the smallest practical batch. Do not try to perfect every dimension at once.

Record field notes for:
- Texture and structure
- Timing and temperature
- Seasoning and flavor balance
- Failure points
- Changes worth testing next

Repository output:
- `recipes/<slug>/field_notes.md`
- `.livingkitchen/<slug>/field_notes.jsonl`
- Update `status: testing` in `recipes/<slug>/baseline.md` (directly in Markdown or via the Proving Ground stage switcher in AutoMise)

### 4. Evaluate
After the cook, decide what happened.

Use one of these outcomes:
- **Iterate:** the idea is promising and needs another test.
- **Promote:** the recipe is reliable enough to become a canonical baseline.
- **Branch:** the core idea works but needs a distinct variant.
- **Park:** keep the idea, but stop active work for now.
- **Discard:** the idea is not worth further effort.

### 5. Promote or park
A promoted recipe (`status: proven`) should have:
- Measured ingredients
- Repeatable procedure
- Timing and serving information
- A completed flavor profile
- Nutrition only when the ingredient data is good enough

A parked idea should retain its notes and open questions so it can be resumed without reconstructing the original thinking.

## To-do list convention

Use the todo item text to show the current stage:

- `Inspiration — <recipe>`
- `Shape experiment — <recipe>`
- `Ready to cook — <recipe>`
- `Evaluate cook — <recipe>`
- `Promote baseline — <recipe>`
- `Park — <recipe>`

The todo list tracks the next action, while the repository files preserve the recipe's thinking and evidence.

## Current interpretation

The current coleslaw and stuffing-bread sandwich entries are **inspiration backlog** items. Mac n Cheese is an existing recipe that belongs in the **iterate/evaluate** queue rather than being duplicated as a new placeholder.
