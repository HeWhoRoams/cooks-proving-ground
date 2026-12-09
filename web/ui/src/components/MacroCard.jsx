import React, { useState } from 'react';

export default function MacroCard({ macros, servings = 8 }) {
  const [viewMode, setViewMode] = useState('serving'); // 'serving' | 'batch'

  if (!macros) {
    return null;
  }

  const factor = viewMode === 'batch' ? servings : 1.0;
  const formatVal = (val, decimals = 0) => {
    if (val == null) return '—';
    const computed = val * factor;
    return decimals > 0 ? computed.toFixed(decimals) : Math.round(computed).toLocaleString();
  };

  return (
    <div className="bg-white border border-eats-border rounded-lg p-5 shadow-xs text-eats-charcoal">
      <div className="flex items-baseline justify-between mb-3 pb-2 border-b-2 border-eats-black">
        <h3 className="text-lg font-serif font-bold text-eats-black tracking-tight">
          Estimated Nutrition {viewMode === 'serving' ? '(per serving)' : `(full batch of ${servings})`}
        </h3>

        <div className="inline-flex text-xs border border-eats-border rounded overflow-hidden">
          <button
            onClick={() => setViewMode('serving')}
            className={`px-2 py-0.5 transition ${
              viewMode === 'serving'
                ? 'bg-eats-black text-white font-medium'
                : 'text-eats-muted hover:text-eats-black bg-stone-50'
            }`}
          >
            Per Serving
          </button>
          <button
            onClick={() => setViewMode('batch')}
            className={`px-2 py-0.5 transition ${
              viewMode === 'batch'
                ? 'bg-eats-black text-white font-medium'
                : 'text-eats-muted hover:text-eats-black bg-stone-50'
            }`}
          >
            Total Batch ({servings})
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-y-3 gap-x-4 text-xs">
        <div className="border-b border-stone-200 pb-1">
          <div className="text-eats-muted uppercase tracking-wider text-[10px]">Calories</div>
          <div className="text-lg font-bold font-serif text-eats-black">{formatVal(macros.calories)}</div>
        </div>
        <div className="border-b border-stone-200 pb-1">
          <div className="text-eats-muted uppercase tracking-wider text-[10px]">Protein</div>
          <div className="text-lg font-bold font-serif text-eats-black">{formatVal(macros.protein, 1)} g</div>
        </div>
        <div className="border-b border-stone-200 pb-1">
          <div className="text-eats-muted uppercase tracking-wider text-[10px]">Total Fat</div>
          <div className="text-lg font-bold font-serif text-eats-black">{formatVal(macros.fat, 1)} g</div>
        </div>
        <div className="border-b border-stone-200 pb-1">
          <div className="text-eats-muted uppercase tracking-wider text-[10px]">Net Carbs</div>
          <div className="text-lg font-bold font-serif text-eats-black">{formatVal(macros.net_carbs, 1)} g</div>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between text-[11px] text-eats-muted mt-3 pt-2">
        <span>Carbohydrates: <strong className="text-eats-black">{formatVal(macros.carbs, 1)} g</strong></span>
        <span>Dietary Fiber: <strong className="text-eats-black">{formatVal(macros.fiber, 1)} g</strong></span>
        <span>Sodium: <strong className="text-eats-black">{formatVal(macros.sodium)} mg</strong></span>
        {macros.serving_size_g && viewMode === 'serving' && (
          <span>Serving Size: <strong className="text-eats-black">{Math.round(macros.serving_size_g)} g</strong></span>
        )}
      </div>
    </div>
  );
}
