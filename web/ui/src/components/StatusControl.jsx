import React from 'react';
import { CheckCircle2, Compass, FlaskConical, Lightbulb, Loader2 } from 'lucide-react';
import { STATUS_ORDER, getStatusMeta } from './recipeStatus';

const STATUS_ICONS = {
  idea: Lightbulb,
  prototype: Compass,
  testing: FlaskConical,
  proven: CheckCircle2,
};

export default function StatusControl({
  status = 'proven',
  variant = 'baseline',
  updating = false,
  error = null,
  onChangeStatus,
}) {
  const currentMeta = getStatusMeta(status);
  const CurrentIcon = STATUS_ICONS[currentMeta.key] || CheckCircle2;
  const showBanner = currentMeta.key !== 'proven';

  return (
    <div className="space-y-3">
      {/* Contextual Proving Ground Notice for Non-Proven Recipes */}
      {showBanner && (
        <div
          role="status"
          className={`rounded-lg border px-4 py-3.5 flex items-start gap-3 shadow-2xs ${currentMeta.bannerClasses}`}
        >
          <CurrentIcon
            size={18}
            strokeWidth={2}
            className={`shrink-0 mt-0.5 ${currentMeta.bannerAccentClasses}`}
            aria-hidden="true"
          />
          <div className="space-y-1 text-xs sm:text-sm">
            <div className={`font-mono font-bold uppercase tracking-wider text-[11px] ${currentMeta.bannerAccentClasses}`}>
              {currentMeta.bannerTitle}
            </div>
            <p className="font-serif leading-relaxed opacity-90">
              {currentMeta.bannerBody}
            </p>
          </div>
        </div>
      )}

      {/* Interactive Proving Ground Stage Switcher */}
      <div className="bg-white border border-eats-border rounded-lg px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-2xs">
        <div className="flex items-center gap-2">
          <span className="text-[10px] font-mono font-bold uppercase tracking-widest text-eats-muted">
            Proving Ground Stage
          </span>
          {variant !== 'baseline' && (
            <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-stone-100 text-stone-600 border border-stone-200">
              {variant}
            </span>
          )}
          {updating && (
            <Loader2 size={13} className="animate-spin text-eats-red" aria-label="Saving status" />
          )}
        </div>

        <div className="flex flex-wrap items-center gap-1.5" role="group" aria-label="Recipe Proving Ground Status">
          {STATUS_ORDER.map((stageKey, index) => {
            const stageMeta = getStatusMeta(stageKey);
            const StageIcon = STATUS_ICONS[stageKey];
            const isActive = currentMeta.key === stageKey;

            return (
              <React.Fragment key={stageKey}>
                <button
                  type="button"
                  disabled={updating}
                  aria-pressed={isActive}
                  onClick={() => {
                    if (!isActive && onChangeStatus) {
                      onChangeStatus(stageKey);
                    }
                  }}
                  title={stageMeta.description}
                  className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded border text-[11px] font-mono font-semibold uppercase tracking-wider transition cursor-pointer disabled:opacity-60 ${
                    isActive
                      ? `${stageMeta.activeStepClasses} shadow-2xs`
                      : 'bg-stone-50 text-stone-600 border-stone-200 hover:border-stone-400 hover:text-eats-black'
                  }`}
                >
                  <StageIcon size={12} strokeWidth={2.2} aria-hidden="true" />
                  <span>{stageMeta.label}</span>
                </button>
                {index < STATUS_ORDER.length - 1 && (
                  <span className="text-stone-300 text-xs select-none hidden sm:inline" aria-hidden="true">
                    →
                  </span>
                )}
              </React.Fragment>
            );
          })}
        </div>
      </div>

      {error && (
        <div className="text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded px-3 py-2 font-mono">
          Could not update status: {error}
        </div>
      )}
    </div>
  );
}
