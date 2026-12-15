export const STATUS_ORDER = ['idea', 'prototype', 'testing', 'proven'];

export const SORT_PRIORITY = {
  proven: 0,
  testing: 1,
  prototype: 2,
  idea: 3,
};

export const STATUS_META = {
  idea: {
    key: 'idea',
    label: 'Idea',
    pluralLabel: 'Ideas',
    shortTag: 'Idea',
    description: 'Early concept or inspiration backlog — measurements and method are still TBD.',
    bannerTitle: 'Inspiration Backlog — Not Yet a Cookable Formula',
    bannerBody:
      'This entry is an early concept with placeholder or TBD quantities. Shape an experiment and move it to Prototype when it is ready for a first trial.',
    ctaLabel: 'View Concept & Notes',
    badgeClasses: 'bg-stone-100 text-stone-700 border-stone-300 border-dashed',
    dotClasses: 'bg-stone-400',
    bannerClasses: 'bg-stone-50 border-stone-300 border-dashed text-stone-800',
    bannerAccentClasses: 'text-stone-700',
    activeFilterClasses: 'bg-stone-700 text-white border-stone-700',
    activeStepClasses: 'bg-stone-700 text-white border-stone-700',
    cardClasses: 'border-dashed border-stone-300 bg-[#fdfcfa] hover:border-stone-500',
  },
  prototype: {
    key: 'prototype',
    label: 'Prototype',
    pluralLabel: 'Prototypes',
    shortTag: 'Prototype',
    description: 'Cookable draft ready for its first kitchen trial — not yet physically cooked or vetted.',
    bannerTitle: 'Untested Prototype — Not Yet Cooked or Validated',
    bannerBody:
      'Weights, ratios, and timings are starting estimates for a first trial. Log observations in Field Notes as you cook, then advance to Testing or Proven.',
    ctaLabel: 'View Prototype & Trial Plan',
    badgeClasses: 'bg-sky-50 text-sky-800 border-sky-200',
    dotClasses: 'bg-sky-500',
    bannerClasses: 'bg-sky-50/70 border-sky-200 text-sky-950',
    bannerAccentClasses: 'text-sky-800',
    activeFilterClasses: 'bg-sky-700 text-white border-sky-700',
    activeStepClasses: 'bg-sky-700 text-white border-sky-700',
    cardClasses: 'border-sky-200/80 bg-white hover:border-sky-500',
  },
  testing: {
    key: 'testing',
    label: 'Testing',
    pluralLabel: 'In Testing',
    shortTag: 'Testing',
    description: 'Cooked in the kitchen and actively being tuned based on field trial observations.',
    bannerTitle: 'Active Kitchen Trial — Iterating Toward Proven',
    bannerBody:
      'This recipe has been cooked at least once and is actively being refined from field notes. Promote to Proven once the formula is repeatable and dialed in.',
    ctaLabel: 'View Active Trial',
    badgeClasses: 'bg-amber-50 text-amber-900 border-amber-300',
    dotClasses: 'bg-amber-500',
    bannerClasses: 'bg-amber-50/70 border-amber-300 text-amber-950',
    bannerAccentClasses: 'text-amber-900',
    activeFilterClasses: 'bg-amber-600 text-white border-amber-600',
    activeStepClasses: 'bg-amber-600 text-white border-amber-600',
    cardClasses: 'border-amber-200 bg-white hover:border-amber-500',
  },
  proven: {
    key: 'proven',
    label: 'Proven',
    pluralLabel: 'Proven',
    shortTag: 'Proven',
    description: 'Cooked, tasted, and vetted in the kitchen — reliable Proving Ground baseline.',
    bannerTitle: 'Proven Baseline',
    bannerBody: 'Cooked, tasted, and vetted for home cooks.',
    ctaLabel: 'View Full Recipe & Method',
    badgeClasses: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    dotClasses: 'bg-emerald-600',
    bannerClasses: 'bg-emerald-50/60 border-emerald-200 text-emerald-950',
    bannerAccentClasses: 'text-emerald-800',
    activeFilterClasses: 'bg-emerald-700 text-white border-emerald-700',
    activeStepClasses: 'bg-emerald-700 text-white border-emerald-700',
    cardClasses: 'border-eats-border bg-white hover:border-eats-red',
  },
};

export function getStatusMeta(status) {
  return STATUS_META[status] || STATUS_META.proven;
}
