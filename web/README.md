# LivingKitchen Web Companion

A responsive, kitchen-optimized companion web application for browsing recipes, comparing dietary variants, dynamically scaling serving sizes with always-inline instruction quantities, and tracking active cooking progress in Cook Mode.

---

## Architecture

- **Backend (`web/api`)**: Python FastAPI. Directly parses markdown recipes and `.livingkitchen/` artifacts on disk into Pydantic models. Reuses tested calculations from `scripts/compute_macros.py`.
- **Frontend (`web/ui`)**: React + Vite + Tailwind CSS. Features reactive quantity chips, interactive 6-axis sensory radar visualization, and an interactive full-screen Cook Mode with Screen Wake Lock API and local state persistence.

---

## Quick Start

### 1. Start the FastAPI Backend
```powershell
# From repo root
pip install -r web/api/requirements.txt
uvicorn web.api.main:app --reload --port 8000
```
API runs at: `http://127.0.0.1:8000` (docs at `http://127.0.0.1:8000/docs`).

### 2. Start the React Frontend (Development)
```powershell
cd web/ui
npm install
npm run dev
```
UI runs at: `http://localhost:5173`. In development mode, Vite automatically proxies `/api` calls to the FastAPI backend.

### 3. Production Build
```powershell
cd web/ui
npm run build
```
Once built, the FastAPI server will automatically serve the compiled single-page application at `http://127.0.0.1:8000/`.

---

## Running Backend Tests
```powershell
python -m unittest web/api/test_api.py
```
