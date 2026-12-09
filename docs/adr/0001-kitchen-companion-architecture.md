# 0001: Kitchen Companion Frontend Architecture & Data Layer

We are building the Recipe Book web interface as a standalone **Kitchen Companion** web application using a Python FastAPI backend and a React/Tailwind frontend, completely decoupled from the AI recipe generation pipeline.

The backend reads directly from the repository's markdown and JSON files on disk (`recipes/<dish>/` and `.livingkitchen/<dish>/`) with no external database, preserving git versioning as the single source of truth and enabling zero-overhead reuse of existing Python macro calculation scripts (`scripts/compute_macros.py`). The frontend emphasizes kitchen usability through an interactive "Cook Mode" with real-time serving scaling that dynamically recomputes both macronutrient profiles and inline ingredient quantities directly inside procedural instruction steps.
