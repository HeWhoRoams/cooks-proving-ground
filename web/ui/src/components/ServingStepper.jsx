import React from 'react';

export default function ServingStepper({ servings, defaultServings = 8, onChange }) {
  const isModified = servings !== defaultServings;

  return (
    <div className="flex items-center space-x-3 text-sm text-eats-charcoal">
      <span className="font-semibold text-eats-black uppercase tracking-wider text-xs font-mono">
        Yield:
      </span>

      <div className="inline-flex items-center border border-eats-border rounded-lg bg-white overflow-hidden shadow-xs">
        <button
          onClick={() => onChange(Math.max(1, servings - 1))}
          disabled={servings <= 1}
          className="w-10 h-10 flex items-center justify-center text-eats-charcoal hover:text-eats-black hover:bg-stone-100 active:bg-stone-200 disabled:opacity-30 transition font-mono text-lg font-bold cursor-pointer touch-manipulation"
          aria-label="Decrease servings"
        >
          –
        </button>

        <span className="px-4 py-2 font-semibold text-eats-black text-center min-w-[80px] text-sm">
          {servings} {servings === 1 ? 'serving' : 'servings'}
        </span>

        <button
          onClick={() => onChange(Math.min(36, servings + 1))}
          disabled={servings >= 36}
          className="w-10 h-10 flex items-center justify-center text-eats-charcoal hover:text-eats-black hover:bg-stone-100 active:bg-stone-200 disabled:opacity-30 transition font-mono text-lg font-bold cursor-pointer touch-manipulation"
          aria-label="Increase servings"
        >
          +
        </button>
      </div>

      {isModified && (
        <button
          onClick={() => onChange(defaultServings)}
          className="text-xs text-eats-red underline hover:text-eats-red-dark transition"
        >
          Reset to {defaultServings}
        </button>
      )}
    </div>
  );
}
