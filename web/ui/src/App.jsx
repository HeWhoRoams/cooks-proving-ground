import React, { useState, useEffect } from 'react';
import { NotebookPen } from 'lucide-react';
import VariantTabs from './components/VariantTabs';
import ServingStepper from './components/ServingStepper';
import UnitToggle from './components/UnitToggle';
import MacroCard from './components/MacroCard';
import FlavorRadar from './components/FlavorRadar';
import IngredientTable from './components/IngredientTable';
import { RenderTokenizedText } from './components/QuantityChip';
import CookMode from './components/CookMode';
import HomePage from './components/HomePage';
import FieldNotesDrawer from './components/FieldNotesDrawer';
import VaultStatusBar from './components/VaultStatusBar';
import StatusBadge from './components/StatusBadge';
import StatusControl from './components/StatusControl';
import PrepSection from './components/PrepSection';
import { getStatusMeta } from './components/recipeStatus';

export default function App() {
  const [dishes, setDishes] = useState([]);
  const [selectedDishSlug, setSelectedDishSlug] = useState(() => {
    return window.location.hash.replace('#', '').trim() || '';
  });
  const [activeVariant, setActiveVariant] = useState('baseline');
  const [recipe, setRecipe] = useState(null);
  const [flavorProfile, setFlavorProfile] = useState(null);
  const [insights, setInsights] = useState({ ingredients: [], steps: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [servings, setServings] = useState(8);
  const [unitPreference, setUnitPreference] = useState(() => {
    try {
      return localStorage.getItem('cooks_proving_ground_unit_pref') || 'both';
    } catch {
      return 'both';
    }
  });
  const [isCookMode, setIsCookMode] = useState(false);
  const [activeCookStep, setActiveCookStep] = useState(0);

  const [checkedIngredients, setCheckedIngredients] = useState({});
  const [completedSteps, setCompletedSteps] = useState({});
  const [completedPrep, setCompletedPrep] = useState({});

  const [isNotesOpen, setIsNotesOpen] = useState(false);
  const [noteTargetStep, setNoteTargetStep] = useState(null);
  const [noteCount, setNoteCount] = useState(0);

  const [vaultStatus, setVaultStatus] = useState(null);
  const [syncingVault, setSyncingVault] = useState(false);
  const [updatingStatus, setUpdatingStatus] = useState(false);
  const [statusError, setStatusError] = useState(null);

  const refreshVaultAndDishes = () => {
    fetch('/api/vault/status')
      .then((res) => (res.ok ? res.json() : null))
      .then((statusData) => {
        if (statusData) setVaultStatus(statusData);
      })
      .catch(() => {});

    return fetch('/api/dishes')
      .then((res) => {
        if (!res.ok) throw new Error('Failed to load dishes');
        return res.json();
      })
      .then((data) => {
        setDishes(data);
        setLoading(false);
        return data;
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
        return [];
      });
  };

  const handleSyncVault = async () => {
    if (syncingVault) return;
    setSyncingVault(true);
    try {
      await fetch('/api/vault/sync', { method: 'POST' });
      await refreshVaultAndDishes();
    } finally {
      setSyncingVault(false);
    }
  };

  const handleConfigureVault = async (cfgPayload) => {
    const res = await fetch('/api/vault/configure', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(cfgPayload),
    });
    if (res.ok) {
      const newStatus = await res.json();
      setVaultStatus(newStatus);
      const updatedDishes = await refreshVaultAndDishes();
      if (selectedDishSlug && !updatedDishes.some((d) => d.slug === selectedDishSlug)) {
        handleSelectDish('');
      }
    }
  };

  // Persist unit preference across sessions
  useEffect(() => {
    try {
      localStorage.setItem('cooks_proving_ground_unit_pref', unitPreference);
    } catch {
      // Local storage may be unavailable in restricted contexts.
    }
  }, [unitPreference]);

  // Sync field notes count whenever dish or notes modal changes
  useEffect(() => {
    if (!selectedDishSlug) return;
    fetch(`/api/dishes/${selectedDishSlug}/notes`)
      .then((res) => (res.ok ? res.json() : { count: 0 }))
      .then((data) => setNoteCount(data.count || 0))
      .catch(() => setNoteCount(0));
    fetch('/api/vault/status')
      .then((res) => (res.ok ? res.json() : null))
      .then((s) => {
        if (s) setVaultStatus(s);
      })
      .catch(() => {});
  }, [selectedDishSlug, isNotesOpen]);

  useEffect(() => {
    refreshVaultAndDishes();
  }, []);

  // Listen for hash change for browser navigation
  useEffect(() => {
    const onHashChange = () => {
      const hashSlug = window.location.hash.replace('#', '').trim();
      setLoading(Boolean(hashSlug));
      setError(null);
      setSelectedDishSlug(hashSlug);
      setActiveVariant('baseline');
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  const handleSelectDish = (slug) => {
    setLoading(Boolean(slug));
    setError(null);
    setStatusError(null);
    setSelectedDishSlug(slug);
    setActiveVariant('baseline');
    if (slug) {
      window.location.hash = slug;
    } else {
      window.location.hash = '';
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  useEffect(() => {
    if (!selectedDishSlug) return;

    const recipePromise = fetch(`/api/dishes/${selectedDishSlug}/variants/${activeVariant}`)
      .then((res) => {
        if (!res.ok) throw new Error(`Could not load variation '${activeVariant}'`);
        return res.json();
      });

    const fpPromise = fetch(`/api/dishes/${selectedDishSlug}/flavor-profile?variant=${encodeURIComponent(activeVariant)}`)
      .then((res) => (res.ok ? res.json() : null))
      .catch(() => null);

    const insightsPromise = fetch(`/api/dishes/${selectedDishSlug}/insights`)
      .then((res) => (res.ok ? res.json() : { ingredients: [], steps: [] }))
      .catch(() => ({ ingredients: [], steps: [] }));

    Promise.all([recipePromise, fpPromise, insightsPromise])
      .then(([recipeData, fpData, insightsData]) => {
        setRecipe(recipeData);
        setFlavorProfile(fpData);
        setInsights(insightsData || { ingredients: [], steps: [] });

        const savedKey = `cook_state_${selectedDishSlug}_${activeVariant}`;
        try {
          const saved = JSON.parse(localStorage.getItem(savedKey) || '{}');
          setCheckedIngredients(saved.checkedIngredients || {});
          setCompletedSteps(saved.completedSteps || {});
          setCompletedPrep(saved.completedPrep || {});
          if (saved.activeCookStep != null) {
            setActiveCookStep(saved.activeCookStep);
          }

          if (saved.servings) {
            setServings(saved.servings);
          } else if (recipe && recipe.default_servings) {
            // Preserve the cook's chosen serving multiplier across variant changes
            const currentMultiplier = servings / recipe.default_servings;
            const newDefault = recipeData.default_servings || 8;
            setServings(Math.max(1, Math.round(newDefault * currentMultiplier)));
          } else {
            setServings(recipeData.default_servings || 8);
          }
        } catch {
          setServings(recipeData.default_servings || 8);
        }
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, [selectedDishSlug, activeVariant]);

  useEffect(() => {
    if (!selectedDishSlug || !activeVariant) return;
    const savedKey = `cook_state_${selectedDishSlug}_${activeVariant}`;
    const payload = { checkedIngredients, completedSteps, completedPrep, servings, activeCookStep };
    try {
      localStorage.setItem(savedKey, JSON.stringify(payload));
    } catch {
      // Local storage may be unavailable in private browsing or restricted contexts.
    }
  }, [selectedDishSlug, activeVariant, checkedIngredients, completedSteps, completedPrep, servings, activeCookStep]);

  const handleUpdateRecipeStatus = async (newStatus) => {
    if (!selectedDishSlug || updatingStatus) return;
    setUpdatingStatus(true);
    setStatusError(null);
    try {
      const res = await fetch(`/api/dishes/${encodeURIComponent(selectedDishSlug)}/status`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus, variant: activeVariant }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `HTTP ${res.status}`);
      }
      const data = await res.json();
      setRecipe((prev) => (prev ? { ...prev, status: data.status } : prev));
      setDishes((prev) =>
        prev.map((d) => {
          if (d.slug !== selectedDishSlug) return d;
          const nextVariantStatuses = {
            ...(d.variant_statuses || {}),
            [activeVariant]: data.status,
          };
          return {
            ...d,
            status: activeVariant === 'baseline' ? data.status : d.status,
            variant_statuses: nextVariantStatuses,
          };
        })
      );
    } catch (err) {
      setStatusError(err.message);
    } finally {
      setUpdatingStatus(false);
    }
  };

  const toggleIngredient = (idx) => {
    setCheckedIngredients((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const toggleStep = (idx) => {
    setCompletedSteps((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const togglePrepItem = (itemId) => {
    setCompletedPrep((prev) => ({
      ...prev,
      [itemId]: !prev[itemId],
    }));
  };

  const resetPrepItems = () => {
    setCompletedPrep({});
  };

  const currentDish = dishes.find((d) => d.slug === selectedDishSlug);
  const availableVariants = currentDish?.available_variants || ['baseline'];
  const multiplier = recipe ? servings / (recipe.default_servings || 8) : 1.0;

  // Render Home Page if no dish is selected
  if (!selectedDishSlug) {
    return (
      <>
        <VaultStatusBar
          vaultStatus={vaultStatus}
          onSync={handleSyncVault}
          onConfigure={handleConfigureVault}
          syncing={syncingVault}
        />
        <HomePage
          dishes={dishes}
          onSelectDish={handleSelectDish}
          cookbookSubtitle={vaultStatus?.cookbook_subtitle}
        />
      </>
    );
  }

  if (loading && !recipe) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-eats-sand text-eats-charcoal">
        <div className="text-center font-serif text-lg text-eats-muted">
          Loading Recipe...
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-eats-sand text-eats-charcoal flex flex-col font-sans">
      <VaultStatusBar
        vaultStatus={vaultStatus}
        onSync={handleSyncVault}
        onConfigure={handleConfigureVault}
        syncing={syncingVault}
      />
      {/* Serious Eats Header Masthead */}
      <header className="border-b border-eats-border bg-white sticky top-0 z-30 shadow-2xs">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-4 flex flex-wrap items-center justify-between gap-3">
          <div className="cursor-pointer" onClick={() => handleSelectDish('')} title="Return to Home">
            <div className="text-2xl sm:text-3xl font-serif font-black tracking-tighter text-eats-black">
              COOK'S <span className="text-eats-red">PROVING GROUND</span>
            </div>
            <div className="text-[10px] uppercase font-mono tracking-widest text-eats-muted">
              {vaultStatus?.cookbook_subtitle || 'Personal Recipe Vault & Kitchen Notes'}
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => handleSelectDish('')}
              className="text-xs font-semibold uppercase tracking-wider text-stone-600 hover:text-eats-red px-2.5 sm:px-3 py-1.5 border border-eats-border rounded hover:bg-stone-50 transition cursor-pointer"
            >
              <span className="sm:hidden">← All</span>
              <span className="hidden sm:inline">← All Recipes</span>
            </button>

            {dishes.length > 1 && (
              <select
                value={selectedDishSlug}
                onChange={(e) => {
                  handleSelectDish(e.target.value);
                }}
                className="bg-stone-50 border border-eats-border text-eats-black text-xs rounded px-2.5 py-1.5 font-medium outline-none cursor-pointer max-w-[150px] sm:max-w-xs truncate"
              >
                {dishes.map((d) => (
                  <option key={d.slug} value={d.slug}>
                    {d.status && d.status !== 'proven'
                      ? `${d.title} [${getStatusMeta(d.status).shortTag}]`
                      : d.title}
                  </option>
                ))}
              </select>
            )}

            <button
              onClick={() => {
                setNoteTargetStep(null);
                setIsNotesOpen(true);
              }}
              className="px-3 py-1.5 sm:py-2 rounded bg-[#111111] hover:bg-[#c8102e] text-white font-semibold text-xs tracking-wider uppercase transition shadow-xs flex items-center space-x-1.5 cursor-pointer"
              title="Open Field Notebook"
            >
              <NotebookPen size={13} aria-hidden="true" />
              <span>Notes</span>
              {noteCount > 0 && (
                <span className="bg-[#c8102e] text-white text-[10px] px-1.5 py-0.5 rounded-full font-mono font-bold">
                  {noteCount}
                </span>
              )}
            </button>

            <button
              onClick={() => setIsCookMode(true)}
              className="px-3 sm:px-4 py-1.5 sm:py-2 rounded bg-eats-red hover:bg-eats-red-dark text-white font-semibold text-xs tracking-wider uppercase transition shadow-xs cursor-pointer"
            >
              <span className="sm:hidden">Cook</span>
              <span className="hidden sm:inline">Start Cook Mode</span>
            </button>
          </div>
        </div>
      </header>

      {/* Top-Level Persistent Variant Tabs Navigation */}
      <VariantTabs
        availableVariants={availableVariants}
        activeVariant={activeVariant}
        variantStatuses={currentDish?.variant_statuses}
        onSelectVariant={(v) => {
          setLoading(true);
          setError(null);
          setStatusError(null);
          setActiveVariant(v);
        }}
      />

      {/* Main Recipe Article Container */}
      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-8">
        {error && (
          <div className="mb-6 p-4 rounded bg-rose-50 border border-rose-200 text-rose-800 text-sm">
            {error}
          </div>
        )}

        {recipe && (
          <article className="space-y-8">
            {/* Category Breadcrumbs & Header */}
            <div className="space-y-3 pb-4">
              <div className="text-[11px] font-mono uppercase tracking-widest text-eats-muted flex items-center space-x-2">
                <button
                  onClick={() => handleSelectDish('')}
                  className="hover:text-eats-red transition cursor-pointer"
                >
                  Recipes
                </button>
                <span>/</span>
                <span>{currentDish?.category || 'Mains'}</span>
                <span>/</span>
                <span className="text-eats-black font-semibold">{currentDish?.title}</span>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <h1 className="text-3xl sm:text-5xl font-serif font-bold text-eats-black tracking-tight leading-tight">
                  {recipe.title}
                </h1>
                <StatusBadge status={recipe.status} />
              </div>

              {recipe.overview && (
                <p className="text-base sm:text-lg text-eats-ink font-serif leading-relaxed pt-2 max-w-3xl">
                  {recipe.overview}
                </p>
              )}
            </div>

            {/* Proving Ground Lifecycle Control & Untested Banner */}
            <StatusControl
              status={recipe.status}
              variant={activeVariant}
              updating={updatingStatus}
              error={statusError}
              onChangeStatus={handleUpdateRecipeStatus}
            />

            {/* Why This Recipe Works (Classic Serious Eats Feature) */}
            {recipe.why_it_works && recipe.why_it_works.length > 0 && (
              <div className="bg-[#fcfbf9] border-l-4 border-eats-red border-y border-r border-eats-border rounded-r-lg p-5 shadow-2xs space-y-3">
                <h2 className="text-base sm:text-lg font-serif font-bold text-eats-black tracking-tight flex items-center space-x-2">
                  <span>Why This Recipe Works</span>
                </h2>
                <ul className="space-y-2 text-xs sm:text-sm text-eats-charcoal leading-relaxed font-serif">
                  {recipe.why_it_works.map((point, idx) => (
                    <li key={idx} className="flex items-start space-x-2.5">
                      <span className="text-eats-red font-bold text-base leading-none select-none">•</span>
                      <span>{point}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recipe Metadata Bar & Yield Scaler */}
            <div className="bg-white border border-eats-border rounded-lg p-4 sm:p-5 flex flex-wrap items-center justify-between gap-4 shadow-xs">
              <div className="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs sm:text-sm">
                <div>
                  <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Active Time</span>
                  <span className="font-semibold text-eats-black">{currentDish?.active_time || '30 mins'}</span>
                </div>
                <div>
                  <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Total Time</span>
                  <span className="font-semibold text-eats-black">{currentDish?.total_time || '1 hr'}</span>
                </div>
                <div>
                  <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Yield</span>
                  <span className="font-semibold text-eats-black">{recipe.default_servings || 8} servings</span>
                </div>
                {recipe.macros?.calories && (
                  <div>
                    <span className="text-eats-muted uppercase tracking-wider text-[10px] block font-mono">Calories</span>
                    <span className="font-semibold text-eats-black">{Math.round(recipe.macros.calories)} kcal</span>
                  </div>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <UnitToggle
                  value={unitPreference}
                  onChange={setUnitPreference}
                  size="sm"
                />
                <ServingStepper
                  servings={servings}
                  defaultServings={recipe.default_servings || 8}
                  onChange={setServings}
                />
              </div>
            </div>

            {/* Core Recipe Layout (Two Columns: Ingredients Left, Directions Right) */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
              {/* Left Column: Ingredients Divided into Sections (5 cols) */}
              <div className="lg:col-span-5 space-y-6">
                <IngredientTable
                  ingredients={recipe.ingredients}
                  sections={recipe.ingredient_sections}
                  multiplier={multiplier}
                  checkedItems={checkedIngredients}
                  onToggleItem={toggleIngredient}
                  unitPreference={unitPreference}
                  insights={insights.ingredients}
                />

                {/* Mise en Place if present */}
                {recipe.mise_en_place && recipe.mise_en_place.length > 0 && (
                  <div className="bg-white border border-eats-border rounded-lg p-5 shadow-xs">
                    <h3 className="text-lg font-serif font-bold text-eats-black mb-3">
                      Before You Begin
                    </h3>
                    <ul className="space-y-2 text-xs text-eats-charcoal">
                      {recipe.mise_en_place.map((m, idx) => (
                        <li key={idx} className="flex items-start space-x-2">
                          <span className="text-eats-red font-bold">—</span>
                          <span>{m}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {/* Right Column: Directions (7 cols) */}
              <div className="lg:col-span-7 space-y-6">
                <div className="bg-white border border-eats-border rounded-lg p-6 shadow-xs">
                  <div className="flex justify-between items-baseline mb-6 pb-3 border-b border-eats-border">
                    <h2 className="text-2xl font-serif font-bold text-eats-black tracking-tight">
                      Directions
                    </h2>
                    <span className="text-xs text-eats-muted font-mono">
                      {Object.values(completedSteps).filter(Boolean).length} of {recipe.procedure.length} steps completed
                    </span>
                  </div>

                  <ol className="space-y-6">
                    {recipe.procedure.map((step, idx) => {
                      const isDone = Boolean(completedSteps[idx]);

                      return (
                        <li key={idx} className="flex items-start space-x-4">
                          <button
                            type="button"
                            onClick={() => toggleStep(idx)}
                            className={`w-9 h-9 sm:w-8 sm:h-8 rounded-full text-xs font-serif font-bold flex items-center justify-center shrink-0 mt-0.5 border transition cursor-pointer touch-manipulation ${
                              isDone
                                ? 'bg-emerald-600 border-emerald-600 text-white'
                                : 'border-stone-400 text-eats-charcoal hover:border-eats-red hover:text-eats-red'
                            }`}
                            title="Click to mark step completed"
                          >
                            {step.step_number}
                          </button>

                          <div className="flex-1 space-y-1">
                            {/* Normal natural sentence prose with ALWAYS-INLINE scaled quantities */}
                            <p className={`text-sm sm:text-base leading-relaxed font-serif ${isDone ? 'line-through text-stone-400' : 'text-eats-charcoal'}`}>
                              <RenderTokenizedText
                                text={step.text}
                                tokens={step.tokens}
                                multiplier={multiplier}
                                isCompleted={isDone}
                                unitPreference={unitPreference}
                              />
                            </p>

                            <div className="flex flex-wrap items-center gap-x-3 pt-1">
                              <button
                                type="button"
                                onClick={() => {
                                  setNoteTargetStep(step.step_number);
                                  setIsNotesOpen(true);
                                }}
                                className="text-[11px] font-mono font-medium text-stone-400 hover:text-eats-red flex items-center space-x-1 transition cursor-pointer"
                                title={`Log field note for Step ${step.step_number}`}
                              >
                                <NotebookPen size={11} aria-hidden="true" />
                                <span>Note Step {step.step_number}</span>
                              </button>

                              {step.duration_minutes && (
                                <div className="text-xs text-eats-muted font-mono">
                                  • Duration: {step.duration_minutes} minutes
                                </div>
                              )}
                            </div>
                          </div>
                        </li>
                      );
                    })}
                  </ol>
                </div>

                {/* Chef's Notes & Kitchen Tips */}
                {recipe.chefs_notes && recipe.chefs_notes.length > 0 && (
                  <div className="bg-stone-50 border border-eats-border rounded-lg p-5 shadow-xs space-y-2">
                    <h3 className="text-base font-serif font-bold text-eats-black">
                      Chef's Notes &amp; Kitchen Tips
                    </h3>
                    <ul className="space-y-1.5 text-xs text-eats-charcoal font-serif">
                      {recipe.chefs_notes.map((note, idx) => (
                        <li key={idx} className="flex items-start space-x-2">
                          <span className="text-eats-red font-bold">—</span>
                          <span>{note}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>

            {/* Bottom Row: The Flavor Profile & Nutrition Facts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 pt-6 border-t border-eats-border">
              {flavorProfile && (
                <FlavorRadar
                  profile={flavorProfile}
                  variant={activeVariant}
                  status={recipe.status}
                />
              )}
              <MacroCard macros={recipe.macros} servings={servings} />
            </div>

            {/* Optional Ahead-of-Time Prep Section */}
            <PrepSection
              prepGroups={recipe.prep_groups}
              completedPrep={completedPrep}
              onTogglePrep={togglePrepItem}
              onResetPrep={resetPrepItems}
              multiplier={multiplier}
              unitPreference={unitPreference}
            />
          </article>
        )}
      </main>

      {/* Full-Screen Cook Mode */}
      {isCookMode && recipe && (
        <CookMode
          recipe={recipe}
          servings={servings}
          defaultServings={recipe.default_servings || 8}
          onServingsChange={setServings}
          onClose={() => setIsCookMode(false)}
          activeStep={activeCookStep}
          setActiveStep={setActiveCookStep}
          completedSteps={completedSteps}
          setCompletedSteps={setCompletedSteps}
          unitPreference={unitPreference}
          onUnitPreferenceChange={setUnitPreference}
          stepInsights={insights.steps}
        />
      )}

      {/* Footer */}
      <footer className="border-t border-eats-border bg-white py-8 text-center text-xs text-eats-muted">
        <div className="max-w-5xl mx-auto px-4 space-y-1.5">
          <div className="text-sm font-serif font-bold text-eats-black tracking-tight cursor-pointer" onClick={() => handleSelectDish('')}>
            COOK'S <span className="text-eats-red">PROVING GROUND</span>
          </div>
          <p className="text-[11px] font-mono text-stone-400">
            {vaultStatus?.cookbook_subtitle || 'Personal Recipe Vault & Kitchen Notes'}
          </p>
        </div>
      </footer>
      {/* Floating Field Notes Button for Tablet / Phone */}
      {selectedDishSlug && (
        <button
          type="button"
          onClick={() => {
            setNoteTargetStep(null);
            setIsNotesOpen(true);
          }}
          className="fixed bottom-6 right-6 z-40 bg-[#111111] hover:bg-[#c8102e] text-white px-4 py-3 rounded-full shadow-2xl flex items-center space-x-2 border border-stone-700 transition cursor-pointer active:scale-95"
          title="Open Field Notebook"
        >
          <NotebookPen size={15} aria-hidden="true" />
          <span className="text-xs font-serif font-bold uppercase tracking-wider hidden sm:inline">
            Field Notes
          </span>
          {noteCount > 0 && (
            <span className="bg-[#c8102e] text-white text-[10px] px-1.5 py-0.5 rounded-full font-mono font-bold">
              {noteCount}
            </span>
          )}
        </button>
      )}

      {/* Field Notes Slide-Out Drawer */}
      <FieldNotesDrawer
        isOpen={isNotesOpen}
        onClose={() => setIsNotesOpen(false)}
        dishSlug={selectedDishSlug}
        dishTitle={currentDish?.title || recipe?.title || ''}
        activeVariant={activeVariant}
        totalSteps={recipe?.procedure?.length || 0}
        targetStep={noteTargetStep}
        setTargetStep={setNoteTargetStep}
      />
    </div>
  );
}
