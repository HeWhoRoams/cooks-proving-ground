import React from 'react';
import { CheckCircle2, Compass, FlaskConical, Lightbulb } from 'lucide-react';
import { getStatusMeta } from './recipeStatus';

const STATUS_ICONS = {
  idea: Lightbulb,
  prototype: Compass,
  testing: FlaskConical,
  proven: CheckCircle2,
};

export default function StatusBadge({ status = 'proven', size = 'sm', showIcon = true }) {
  const meta = getStatusMeta(status);
  const Icon = STATUS_ICONS[meta.key] || CheckCircle2;

  const sizeClasses =
    size === 'xs'
      ? 'text-[9px] px-1.5 py-0.5 gap-1'
      : 'text-[10px] px-2 py-0.5 gap-1';

  const iconSize = size === 'xs' ? 10 : 12;

  return (
    <span
      title={meta.description}
      className={`inline-flex items-center rounded border font-mono font-bold uppercase tracking-wider shrink-0 ${sizeClasses} ${meta.badgeClasses}`}
    >
      {showIcon && <Icon size={iconSize} strokeWidth={2.25} aria-hidden="true" />}
      <span>{meta.label}</span>
    </span>
  );
}
