# 0003: REST API Contract and Sensory Flavor Vector Visualization

The FastAPI backend exposes a clean Pydantic-typed REST API (`/api/dishes`, `/api/dishes/{dish}/variants/{variant}`, and `/api/dishes/{dish}/flavor-profile`) that parses markdown recipes, YAML frontmatter, and `.livingkitchen/` artifacts on disk into structured schemas. This centralizes parsing, unit normalization, and Quantity Token generation in Python where existing validation tests run.

The frontend presents each dish's 6-dimensional Flavor Vector (`sweet`, `sour`, `bitter`, `salty`, `umami`, `heat`) as an interactive sensory visualization and provides top-level persistent tab navigation with Dietary Badges across all 6 LivingKitchen variants while preserving the cook's chosen serving multiplier.
