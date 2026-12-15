import os
import re
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from web.api.models import (
    ConfigureVaultRequest,
    DishSummary,
    FlavorProfile,
    RecipeStatus,
    VariantRecipe,
    CreateFieldNoteRequest,
    FieldNoteEntry,
    FieldNotesResponse,
    UpdateRecipeStatusRequest,
    UpdateRecipeStatusResponse,
    VaultStatus,
    VaultSyncResult,
    RecipeInsightsResponse,
)
from web.api.notes import get_field_notes, append_field_note
from web.api.parser import (
    list_dishes,
    parse_flavor_profile,
    parse_recipe_markdown,
    read_recipe_frontmatter,
    resolve_recipe_status,
    update_recipe_status_frontmatter,
)
from web.api.flavor_engine import enrich_flavor_profile
from web.api.insights import load_recipe_insights
from web.api.vault import vault

app = FastAPI(
    title="AutoMise Engine — Cook's Proving Ground API",
    description="Deterministic culinary compiler, telemetry & kitchen companion backend",
    version="5.0.0",
)

# Enable CORS for local Vite development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

RECIPES_DIR = os.getenv("RECIPES_DIR", "recipes")
LIVINGKITCHEN_DIR = os.getenv("LIVINGKITCHEN_DIR", ".livingkitchen")


def _active_dirs():
    return vault.resolve_dirs(RECIPES_DIR, LIVINGKITCHEN_DIR)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "version": "5.0.0"}


@app.get("/api/vault/status", response_model=VaultStatus)
def get_vault_status():
    return vault.get_status(RECIPES_DIR, LIVINGKITCHEN_DIR)


@app.post("/api/vault/sync", response_model=VaultSyncResult)
def sync_vault_recipes():
    return vault.sync_recipes()


@app.post("/api/vault/configure", response_model=VaultStatus)
def configure_vault_source(req: ConfigureVaultRequest):
    return vault.configure(req)


_SAFE_SLUG_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


def _validate_identifier(value: str, label: str) -> str:
    if not value or not _SAFE_SLUG_RE.match(value):
        raise HTTPException(status_code=400, detail=f"Invalid {label}: '{value}'")
    return value


@app.get("/api/dishes", response_model=List[DishSummary])
def get_all_dishes(status: Optional[RecipeStatus] = None):
    recipes_dir, lk_dir = _active_dirs()
    dishes = list_dishes(recipes_dir=recipes_dir, livingkitchen_dir=lk_dir)
    if status is not None:
        dishes = [d for d in dishes if d.status == status]
    return dishes


@app.patch("/api/dishes/{dish_slug}/status", response_model=UpdateRecipeStatusResponse)
def update_dish_status(dish_slug: str, req: UpdateRecipeStatusRequest):
    _validate_identifier(dish_slug, "dish slug")
    _validate_identifier(req.variant, "variant")
    if req.variant in ("original", "field_notes"):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot modify status on protected file '{req.variant}.md'",
        )

    recipes_dir, _ = _active_dirs()
    recipe_path = os.path.join(recipes_dir, dish_slug, f"{req.variant}.md")
    if not os.path.isfile(recipe_path):
        raise HTTPException(
            status_code=404,
            detail=f"Variant '{req.variant}' not found for dish '{dish_slug}'",
        )

    try:
        updated_status = update_recipe_status_frontmatter(recipe_path, req.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating recipe status: {str(e)}")

    return UpdateRecipeStatusResponse(
        dish_slug=dish_slug,
        variant=req.variant,
        status=updated_status,
        updated_file=f"recipes/{dish_slug}/{req.variant}.md",
    )


@app.get("/api/dishes/{dish_slug}")
def get_dish_details(dish_slug: str):
    recipes_dir, lk_dir = _active_dirs()
    dish_dir = os.path.join(recipes_dir, dish_slug)
    if not os.path.exists(dish_dir):
        raise HTTPException(status_code=404, detail=f"Dish '{dish_slug}' not found")

    dishes = list_dishes(recipes_dir=recipes_dir, livingkitchen_dir=lk_dir)
    target = next((d for d in dishes if d.slug == dish_slug), None)
    if not target:
        raise HTTPException(status_code=404, detail=f"Dish '{dish_slug}' not found")
    return target


@app.get("/api/dishes/{dish_slug}/insights", response_model=RecipeInsightsResponse)
def get_dish_insights(dish_slug: str):
    _, lk_dir = _active_dirs()
    return load_recipe_insights(dish_slug, lk_dir)


@app.get("/api/dishes/{dish_slug}/variants/{variant_name}", response_model=VariantRecipe)
def get_recipe_variant(dish_slug: str, variant_name: str):
    recipes_dir, _ = _active_dirs()
    recipe_path = os.path.join(recipes_dir, dish_slug, f"{variant_name}.md")
    if not os.path.exists(recipe_path):
        raise HTTPException(
            status_code=404,
            detail=f"Variant '{variant_name}' not found for dish '{dish_slug}'",
        )

    fallback_status: RecipeStatus = "proven"
    if variant_name != "baseline":
        baseline_path = os.path.join(recipes_dir, dish_slug, "baseline.md")
        if os.path.exists(baseline_path):
            baseline_fm = read_recipe_frontmatter(baseline_path)
            fallback_status = resolve_recipe_status(baseline_fm, default_status="proven")

    try:
        return parse_recipe_markdown(
            dish_slug,
            variant_name,
            recipe_path,
            fallback_status=fallback_status,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing recipe: {str(e)}")


@app.get("/api/dishes/{dish_slug}/flavor-profile", response_model=Optional[FlavorProfile])
def get_dish_flavor_profile(dish_slug: str, variant: str = "baseline"):
    recipes_dir, lk_dir = _active_dirs()
    fp_path = os.path.join(lk_dir, dish_slug, "flavor_profile.md")
    dish_recipes_dir = os.path.join(recipes_dir, dish_slug)

    if not os.path.exists(fp_path) and not os.path.exists(dish_recipes_dir):
        raise HTTPException(
            status_code=404,
            detail=f"Flavor profile not found for dish '{dish_slug}'",
        )

    base_fp = parse_flavor_profile(dish_slug, fp_path) if os.path.exists(fp_path) else None

    baseline_path = os.path.join(dish_recipes_dir, "baseline.md")
    orig_path = os.path.join(dish_recipes_dir, "original.md")
    variant_path = os.path.join(dish_recipes_dir, f"{variant}.md")

    baseline_recipe = None
    if os.path.exists(baseline_path):
        try:
            baseline_recipe = parse_recipe_markdown(dish_slug, "baseline", baseline_path)
        except Exception:
            baseline_recipe = None
    if (not baseline_recipe or not baseline_recipe.ingredients) and os.path.exists(orig_path):
        try:
            baseline_recipe = parse_recipe_markdown(dish_slug, "original", orig_path)
        except Exception:
            pass

    variant_recipe = baseline_recipe
    if variant != "baseline" and os.path.exists(variant_path):
        try:
            variant_recipe = parse_recipe_markdown(dish_slug, variant, variant_path)
        except Exception:
            variant_recipe = baseline_recipe

    fp = enrich_flavor_profile(base_fp, variant_recipe, baseline_recipe)
    if not fp:
        raise HTTPException(status_code=500, detail="Could not parse flavor profile")
    return fp


@app.get("/api/dishes/{dish_slug}/notes", response_model=FieldNotesResponse)
def get_dish_notes(dish_slug: str):
    recipes_dir, lk_dir = _active_dirs()
    dish_dir = os.path.join(recipes_dir, dish_slug)
    if not os.path.exists(dish_dir):
        raise HTTPException(status_code=404, detail=f"Dish '{dish_slug}' not found")
    return get_field_notes(dish_slug, recipes_dir=recipes_dir, livingkitchen_dir=lk_dir)


@app.post("/api/dishes/{dish_slug}/notes", response_model=FieldNoteEntry)
def create_dish_note(dish_slug: str, req: CreateFieldNoteRequest):
    recipes_dir, lk_dir = _active_dirs()
    dish_dir = os.path.join(recipes_dir, dish_slug)
    if not os.path.exists(dish_dir):
        raise HTTPException(status_code=404, detail=f"Dish '{dish_slug}' not found")
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Note text cannot be empty")
    return append_field_note(dish_slug, req, recipes_dir=recipes_dir, livingkitchen_dir=lk_dir)


@app.post("/api/dishes/{dish_slug}/notes/sync-issues", response_model=VaultSyncResult)
def sync_dish_notes_to_issues(dish_slug: str):
    _, lk_dir = _active_dirs()
    created = vault.flush_staged_notes(dish_slug=dish_slug, override_lk_dir=lk_dir)
    status = vault.get_status(RECIPES_DIR, LIVINGKITCHEN_DIR)
    if not status.has_github_token or not status.github_repo:
        return VaultSyncResult(
            success=False,
            message="Configure a GitHub repository and Personal Access Token (GITHUB_TOKEN) to push staged notes to GitHub Issues.",
            issues_created=0,
        )
    return VaultSyncResult(
        success=True,
        message=f"Pushed {created} staged note(s) to GitHub Issues on {status.github_repo}.",
        commit_sha=status.commit_sha,
        synced_at=status.last_synced,
        issues_created=created,
    )


# Mount UI static build if dist exists
dist_dir = os.path.join("web", "ui", "dist")
if os.path.exists(dist_dir):
    app.mount("/", StaticFiles(directory=dist_dir, html=True), name="static")
