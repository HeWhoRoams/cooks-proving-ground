import React from 'react';
import { getStatusMeta } from './recipeStatus';

const VARIANT_METADATA = {
  baseline: {
    title: 'Classic',
    subtitle: 'Test Kitchen Baseline',
    badge: 'Standard',
    badgeColor: 'bg-stone-100 text-stone-700 border-stone-200',
  },
  weeknight: {
    title: 'Weeknight',
    subtitle: 'Fast & Streamlined',
    badge: '30-45 Mins',
    badgeColor: 'bg-amber-50 text-amber-800 border-amber-200',
  },
  marriage: {
    title: 'Dinner Party',
    subtitle: 'Special Occasion',
    badge: 'Dinner Party',
    badgeColor: 'bg-purple-50 text-purple-800 border-purple-200',
  },
  keto: {
    title: 'Low-Carb',
    subtitle: 'Ketogenic / Low-Carb',
    badge: 'Keto / Low-Carb',
    badgeColor: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  },
  dairyfree: {
    title: 'Dairy-Free',
    subtitle: 'Dairy-Free Adaptation',
    badge: 'Dairy-Free',
    badgeColor: 'bg-blue-50 text-blue-800 border-blue-200',
  },
  vegetarian: {
    title: 'Vegetarian',
    subtitle: 'Plant-Forward',
    badge: 'Vegetarian',
    badgeColor: 'bg-green-50 text-green-800 border-green-200',
  },
  vegan: {
    title: 'Vegan',
    subtitle: '100% Plant-Based',
    badge: '100% Vegan',
    badgeColor: 'bg-teal-50 text-teal-800 border-teal-200',
  },
};

export default function VariantTabs({
  availableVariants = [],
  activeVariant,
  onSelectVariant,
  variantStatuses = {},
}) {
  const preferredOrder = ['baseline', 'weeknight', 'marriage', 'keto', 'dairyfree', 'vegetarian', 'vegan'];
  const sortedVariants = availableVariants
    .filter((v) => v !== 'field_notes' && v !== 'original')
    .sort((a, b) => {
      const idxA = preferredOrder.indexOf(a);
      const idxB = preferredOrder.indexOf(b);
      return (idxA === -1 ? 99 : idxA) - (idxB === -1 ? 99 : idxB);
    });

  return (
    <div className="w-full border-b border-eats-border bg-white shadow-2xs">
      <div className="max-w-5xl mx-auto px-4 sm:px-6">
        <div className="flex items-center space-x-1 sm:space-x-3 overflow-x-auto no-scrollbar py-2" role="tablist" aria-label="Recipe Variants">
          <span className="text-[11px] font-mono uppercase tracking-widest text-eats-muted mr-1 shrink-0 hidden sm:inline">
            Recipe Variants:
          </span>
          {sortedVariants.map((varName) => {
            const meta = VARIANT_METADATA[varName] || {
              title: varName.charAt(0).toUpperCase() + varName.slice(1),
              subtitle: 'Variant',
              badge: 'Variant',
              badgeColor: 'bg-stone-100 text-stone-600 border-stone-200',
            };
            const isActive = activeVariant === varName;

            return (
              <button
                key={varName}
                role="tab"
                aria-selected={isActive}
                onClick={() => onSelectVariant(varName)}
                className={`group py-2 px-3 sm:px-4 text-left rounded transition shrink-0 relative flex flex-col cursor-pointer ${
                  isActive
                    ? 'bg-stone-50 text-eats-black font-semibold'
                    : 'text-eats-charcoal hover:bg-stone-50/80 hover:text-eats-black'
                }`}
              >
                <div className="flex items-center space-x-2">
                  {variantStatuses[varName] && variantStatuses[varName] !== 'proven' && (
                    <span
                      title={`Status: ${getStatusMeta(variantStatuses[varName]).label}`}
                      className={`w-2 h-2 rounded-full shrink-0 ${getStatusMeta(variantStatuses[varName]).dotClasses}`}
                      aria-label={`Status: ${getStatusMeta(variantStatuses[varName]).label}`}
                    />
                  )}
                  <span className="text-xs sm:text-sm font-bold tracking-tight">
                    {meta.title}
                  </span>
                  {meta.badge && (
                    <span className={`text-[9px] font-mono px-1.5 py-0.2 rounded border uppercase font-medium ${meta.badgeColor}`}>
                      {meta.badge}
                    </span>
                  )}
                </div>
                <span className={`text-[10px] tracking-normal font-normal ${
                  isActive ? 'text-eats-red font-medium' : 'text-eats-muted'
                }`}>
                  {meta.subtitle}
                </span>

                {isActive && (
                  <span className="absolute bottom-0 left-2 right-2 h-[2.5px] bg-eats-red rounded-full" />
                )}
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
