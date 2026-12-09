import React, { useId, useState } from 'react';

export default function InsightPopover({ insight, label = 'View insight' }) {
  const [open, setOpen] = useState(false);
  const id = useId();

  if (!insight) return null;

  return (
    <span className="relative inline-block ml-2 align-middle" onClick={(event) => event.stopPropagation()}>
      <button
        type="button"
        aria-expanded={open}
        aria-controls={id}
        aria-label={`${label} for ${insight.ingredient || 'this ingredient'}`}
        onClick={() => setOpen((value) => !value)}
        className="inline-flex items-center justify-center w-5 h-5 rounded-full border border-eats-red text-eats-red text-[11px] font-bold hover:bg-rose-50 focus:outline-none focus:ring-2 focus:ring-eats-red focus:ring-offset-1"
      >
        i
      </button>
      {open && (
        <div
          id={id}
          role="dialog"
          aria-label={`${insight.ingredient || 'Ingredient'} insight`}
          className="absolute z-20 left-0 top-7 w-72 max-w-[calc(100vw-3rem)] rounded-md border border-eats-border bg-white p-3 shadow-lg text-xs text-eats-charcoal"
        >
          <div className="font-serif font-bold text-eats-black mb-1">Why it matters</div>
          <p className="leading-relaxed">{insight.purpose}</p>
          {insight.substitutions?.length > 0 && (
            <div className="mt-3">
              <div className="font-semibold text-eats-black mb-1">Substitutions</div>
              <ul className="space-y-2">
                {insight.substitutions.map((option, index) => (
                  <li key={`${option.ingredient}-${index}`}>
                    <div className="font-medium">{option.ingredient}</div>
                    {option.reason && <div>{option.reason}</div>}
                    {option.tradeoffs && <div className="text-eats-muted">Tradeoff: {option.tradeoffs}</div>}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </span>
  );
}
