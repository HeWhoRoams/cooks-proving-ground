import React from 'react';
import { Clock, ListChecks, RotateCcw, Scale, Scissors } from 'lucide-react';
import { RenderTokenizedText } from './QuantityChip';

const GROUP_ICONS = {
  knife_work: Scissors,
  measure_stage: Scale,
  setup: Clock,
};

export default function PrepSection({
  prepGroups = [],
  completedPrep = {},
  onTogglePrep,
  onResetPrep,
  multiplier = 1,
  unitPreference = 'both',
}) {
  const validGroups = (prepGroups || []).filter(
    (g) => g && Array.isArray(g.items) && g.items.length > 0
  );

  if (validGroups.length === 0) {
    return null;
  }

  const totalItems = validGroups.reduce((sum, g) => sum + g.items.length, 0);
  const completedCount = validGroups.reduce(
    (sum, g) => sum + g.items.filter((item) => Boolean(completedPrep[item.id])).length,
    0
  );
  const isScaled = Math.abs(multiplier - 1.0) > 0.001;

  const gridColsClass =
    validGroups.length === 1
      ? 'grid-cols-1'
      : validGroups.length === 2
      ? 'grid-cols-1 md:grid-cols-2'
      : 'grid-cols-1 md:grid-cols-3';

  return (
    <section
      aria-labelledby="recipe-prep-heading"
      className="pt-6 border-t border-eats-border"
    >
      <div className="bg-white border border-eats-border rounded-lg p-6 shadow-xs space-y-5">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 pb-4 border-b border-eats-border">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2.5">
              <h2
                id="recipe-prep-heading"
                className="text-2xl font-serif font-bold text-eats-black tracking-tight"
              >
                Prep
              </h2>
              <span className="text-[10px] font-mono uppercase tracking-wider px-2 py-0.5 rounded bg-stone-100 text-stone-600 border border-stone-200 font-semibold">
                Optional · Ahead of Time
              </span>
              {isScaled && (
                <span className="text-[10px] font-mono uppercase tracking-wider text-eats-red font-semibold">
                  Scaled to {Math.round(multiplier * 100)}%
                </span>
              )}
            </div>
            <p className="text-xs sm:text-sm text-eats-muted font-serif leading-relaxed max-w-2xl">
              Cutting, measuring, and staging you can do ahead of time to make cooking easier.
            </p>
          </div>

          <div className="flex items-center gap-3 shrink-0 self-start">
            <span className="text-xs text-eats-muted font-mono">
              {completedCount} of {totalItems} prepped
            </span>
            {completedCount > 0 && onResetPrep && (
              <button
                type="button"
                onClick={onResetPrep}
                className="inline-flex items-center gap-1 text-[11px] font-mono uppercase tracking-wider text-stone-500 hover:text-eats-red border border-stone-200 hover:border-eats-red rounded px-2 py-1 transition cursor-pointer"
                title="Clear checked prep items"
              >
                <RotateCcw size={11} aria-hidden="true" />
                <span>Reset</span>
              </button>
            )}
          </div>
        </div>

        {/* Grouped Prep Checklists */}
        <div className={`grid ${gridColsClass} gap-6`}>
          {validGroups.map((group) => {
            const Icon = GROUP_ICONS[group.id] || GROUP_ICONS[group.items[0]?.category] || ListChecks;

            return (
              <div
                key={group.id}
                className="bg-[#fbfaf8] border border-eats-border rounded-lg p-4 space-y-3 flex flex-col"
              >
                <div className="space-y-0.5 pb-2 border-b border-stone-200/80">
                  <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-eats-black flex items-center gap-1.5">
                    <Icon size={13} className="text-eats-red shrink-0" aria-hidden="true" />
                    <span>{group.title}</span>
                  </h3>
                  {group.subtitle && (
                    <p className="text-[11px] text-eats-muted leading-snug">
                      {group.subtitle}
                    </p>
                  )}
                </div>

                <ul className="space-y-2.5 flex-1">
                  {group.items.map((item) => {
                    const isDone = Boolean(completedPrep[item.id]);

                    return (
                      <li key={item.id}>
                        <button
                          type="button"
                          onClick={() => onTogglePrep && onTogglePrep(item.id)}
                          aria-pressed={isDone}
                          className="w-full text-left flex items-start space-x-2.5 cursor-pointer group select-none py-0.5 transition-colors"
                        >
                          <span
                            className={`w-4 h-4 mt-0.5 rounded-full border transition flex items-center justify-center shrink-0 ${
                              isDone
                                ? 'border-emerald-600 bg-emerald-600'
                                : 'border-stone-400 bg-white group-hover:border-eats-red'
                            }`}
                          >
                            {isDone && (
                              <svg
                                className="w-2.5 h-2.5 text-white"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                                aria-hidden="true"
                              >
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  strokeWidth="3"
                                  d="M5 13l4 4L19 7"
                                />
                              </svg>
                            )}
                          </span>
                          <span
                            className={`flex-1 text-xs sm:text-sm font-serif leading-relaxed ${
                              isDone
                                ? 'line-through text-stone-400'
                                : 'text-eats-charcoal group-hover:text-eats-black'
                            }`}
                          >
                            <RenderTokenizedText
                              text={item.text}
                              tokens={item.tokens}
                              multiplier={multiplier}
                              isCompleted={isDone}
                              unitPreference={unitPreference}
                            />
                          </span>
                        </button>
                      </li>
                    );
                  })}
                </ul>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
