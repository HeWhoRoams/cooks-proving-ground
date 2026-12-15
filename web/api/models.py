from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field

RecipeStatus = Literal["idea", "prototype", "testing", "proven"]


class QuantityToken(BaseModel):
    raw_match: str
    base_value: float
    unit: str
    item_hint: Optional[str] = None
    metric_val: Optional[float] = None
    metric_unit: Optional[str] = None
    imperial_val: Optional[float] = None
    imperial_unit: Optional[str] = None
    is_dual: bool = False


class ProcedureStep(BaseModel):
    step_number: int
    text: str
    tokens: List[QuantityToken] = Field(default_factory=list)
    duration_minutes: Optional[int] = None


class PrepItem(BaseModel):
    id: str
    text: str
    tokens: List[QuantityToken] = Field(default_factory=list)
    category: str = "prep"  # "knife_work" | "measure_stage" | "setup"
    optional: bool = True


class PrepGroup(BaseModel):
    id: str
    title: str
    subtitle: str = ""
    items: List[PrepItem] = Field(default_factory=list)


class IngredientItem(BaseModel):
    name: str
    qty_metric: str = ""
    qty_imperial: str = ""
    unit: str = ""
    grams: Optional[float] = None
    original_text: str = ""
    section: Optional[str] = "Main Ingredients"


class IngredientSection(BaseModel):
    title: str
    items: List[IngredientItem] = Field(default_factory=list)


class MacroProfile(BaseModel):
    calories: float = 0.0
    protein: float = 0.0
    fat: float = 0.0
    carbs: float = 0.0
    net_carbs: float = 0.0
    fiber: float = 0.0
    sodium: float = 0.0
    serving_size_g: Optional[float] = None


class FlavorAxis(BaseModel):
    name: str
    score: float
    anchor: str = ""


class FlavorProfile(BaseModel):
    cuisine: str = ""
    occasion: str = ""
    servings: int = 8
    axes: List[FlavorAxis] = Field(default_factory=list)
    vector: List[float] = Field(default_factory=list)
    primary_texture: str = ""
    aroma: str = ""


class VariantRecipe(BaseModel):
    dish_slug: str
    variant_name: str
    version: int = 1
    status: RecipeStatus = "proven"
    recipe_stage: Optional[str] = None
    title: str
    overview: str = ""
    default_servings: int = 8
    why_it_works: List[str] = Field(default_factory=list)
    ingredient_sections: List[IngredientSection] = Field(default_factory=list)
    ingredients: List[IngredientItem] = Field(default_factory=list)
    mise_en_place: List[str] = Field(default_factory=list)
    prep_groups: List[PrepGroup] = Field(default_factory=list)
    prep_source: Literal["authored", "generated", "none"] = "none"
    procedure: List[ProcedureStep] = Field(default_factory=list)
    timing: Dict[str, Any] = Field(default_factory=dict)
    plating_notes: List[str] = Field(default_factory=list)
    chefs_notes: List[str] = Field(default_factory=list)
    compliance_log: List[str] = Field(default_factory=list)
    macros: Optional[MacroProfile] = None


class DishSummary(BaseModel):
    slug: str
    title: str
    description: str = ""
    category: str = "Mains"
    status: RecipeStatus = "proven"
    recipe_stage: Optional[str] = None
    variant_statuses: Dict[str, RecipeStatus] = Field(default_factory=dict)
    default_servings: int = 8
    active_time: str = ""
    total_time: str = ""
    calories: Optional[int] = None
    why_it_works_highlight: str = ""
    available_variants: List[str] = Field(default_factory=list)
    has_flavor_profile: bool = False


class UpdateRecipeStatusRequest(BaseModel):
    status: RecipeStatus
    variant: str = "baseline"


class UpdateRecipeStatusResponse(BaseModel):
    dish_slug: str
    variant: str
    status: RecipeStatus
    updated_file: str


class FieldNoteEntry(BaseModel):
    id: str = ""
    timestamp: str
    variant: str = "baseline"
    step_number: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    text: str
    author: Optional[str] = "Field Cook"
    target_file: Optional[str] = None
    status: str = "staged"  # "staged" | "issue_created"
    issue_number: Optional[int] = None
    issue_url: Optional[str] = None


class CreateFieldNoteRequest(BaseModel):
    variant: str = "baseline"
    step_number: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    text: str
    author: Optional[str] = "Field Cook"
    create_issue: bool = True


class FieldNotesResponse(BaseModel):
    dish_slug: str
    count: int = 0
    staged_count: int = 0
    notes: List[FieldNoteEntry] = Field(default_factory=list)


class VaultStatus(BaseModel):
    mode: str = "local"  # "git" | "local" | "starter"
    cookbook_title: str = "Cook's Proving Ground"
    cookbook_subtitle: str = "Personal Recipe Vault & Kitchen Notes"
    cookbook_author: str = "AutoMise"
    vault_root: str = ""
    recipes_dir: str = "recipes"
    livingkitchen_dir: str = ".livingkitchen"
    git_url: Optional[str] = None
    github_repo: Optional[str] = None
    branch: str = "main"
    commit_sha: Optional[str] = None
    last_synced: Optional[str] = None
    has_github_token: bool = False
    staged_notes_count: int = 0


class VaultSyncResult(BaseModel):
    success: bool
    message: str
    commit_sha: Optional[str] = None
    synced_at: Optional[str] = None
    issues_created: int = 0


class ConfigureVaultRequest(BaseModel):
    git_url: Optional[str] = None
    branch: Optional[str] = "main"
    local_path: Optional[str] = None
    github_repo: Optional[str] = None
    github_token: Optional[str] = None
    use_starter: bool = False


class SubstitutionOption(BaseModel):
    ingredient: str
    reason: str = ""
    tradeoffs: str = ""


class TechniqueAlternative(BaseModel):
    method: str
    reason: str = ""
    tradeoffs: str = ""


class IngredientInsight(BaseModel):
    id: str
    ingredient: str
    purpose: str = ""
    substitutions: List[SubstitutionOption] = Field(default_factory=list)


class StepInsight(BaseModel):
    id: str
    step_number: Optional[int] = None
    purpose: str = ""
    alternatives: List[TechniqueAlternative] = Field(default_factory=list)


class RecipeInsightsResponse(BaseModel):
    dish_slug: str
    ingredients: List[IngredientInsight] = Field(default_factory=list)
    steps: List[StepInsight] = Field(default_factory=list)
