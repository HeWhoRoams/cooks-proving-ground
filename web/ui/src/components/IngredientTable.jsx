import React from 'react';
import { formatIngredientQuantity } from './quantityUtils';
import InsightPopover from './InsightPopover';

export default function IngredientTable({
  ingredients = [],
  sections = [],
  multiplier = 1,
  checkedItems = {},
  onToggleItem,
  unitPreference = 'both',
  insights = []
}) {
  const isScaled = Math.abs(multiplier - 1.0) > 0.001;

  // Use structured sections if provided, otherwise fallback to flat ingredients list
  const activeSections = sections && sections.length > 0
    ? sections
    : [{ title: 'Ingredients', items: ingredients }];

  return (
    <div className="bg-white border border-eats-border rounded-lg p-5 shadow-xs space-y-6">
      <div className="flex justify-between items-baseline pb-3 border-b border-eats-border">
        <h3 className="text-xl font-serif font-bold text-eats-black tracking-tight">
          Ingredients
        </h3>
        {isScaled && (
          <span className="text-xs text-eats-red font-medium font-mono">
            Scaled to {Math.round(multiplier * 100)}%
          </span>
        )}
      </div>

      {activeSections.map((sec, secIdx) => {
        // Filter out any separator or empty items
        const validItems = (sec.items || []).filter(
          item => item && item.name && item.name.replace(/-/g, '').replace(/:/g, '').trim().length > 0
        );

        if (validItems.length === 0) return null;

        return (
          <div key={secIdx} className="space-y-3">
            {activeSections.length > 1 && (
              <h4 className="text-xs font-mono font-bold uppercase tracking-wider text-eats-black border-b border-stone-200 pb-1">
                {sec.title}
              </h4>
            )}

            <ul className="space-y-2">
              {validItems.map((item, itemIdx) => {
                // Find global index in ingredients array for checkbox state
                const globalIdx = ingredients.indexOf(item);
                const checkIdx = globalIdx !== -1 ? globalIdx : `${secIdx}-${itemIdx}`;
                const isChecked = Boolean(checkedItems[checkIdx]);
                const { primary, secondary } = formatIngredientQuantity(item, multiplier, unitPreference);
                const normalizedName = item.name.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
                const insight = insights.find((candidate) => {
                  const candidateName = (candidate.ingredient || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
                  return candidateName && (normalizedName.includes(candidateName) || candidateName.includes(normalizedName));
                });

                return (
                  <li
                    key={itemIdx}
                    onClick={() => onToggleItem(checkIdx)}
                    className="flex items-start space-x-3 cursor-pointer group select-none py-1 transition-colors"
                  >
                    {/* Serious Eats subtle circle checkbox */}
                    <div
                      className={`w-4 h-4 mt-0.5 rounded-full border transition flex items-center justify-center shrink-0 ${
                        isChecked
                          ? 'border-eats-red bg-eats-red'
                          : 'border-stone-400 bg-white group-hover:border-eats-black'
                      }`}
                    >
                      {isChecked && (
                        <svg className="w-2.5 h-2.5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7" />
                        </svg>
                      )}
                    </div>

                    {/* Ingredient Name FIRST, then Quantity formatted by unit preference */}
                    <div className="flex-1 text-sm leading-snug">
                      <span className={`transition-colors ${isChecked ? 'line-through text-stone-400' : 'text-eats-charcoal'}`}>
                        <span className="font-medium text-eats-black">{item.name}</span>
                        {primary && (
                          <span className="text-eats-ink ml-1.5 font-normal">
                            — <strong className="font-semibold text-eats-black">{primary}</strong>
                            {secondary && (
                              <span className="text-eats-muted ml-1 font-mono text-xs">{secondary}</span>
                            )}
                          </span>
                        )}
                        <InsightPopover insight={insight} />
                      </span>
                    </div>
                  </li>
                );
              })}
            </ul>
          </div>
        );
      })}
    </div>
  );
}
