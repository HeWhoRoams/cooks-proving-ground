import React from 'react';

/**
 * Universal Unit Toggle Component
 * Allows cooks to switch between Metric, Both (Test Kitchen Standard), and Imperial units.
 *
 * @param {Object} props
 * @param {'both'|'metric'|'imperial'} props.value - Active unit mode
 * @param {function} props.onChange - Handler called with new mode ('both' | 'metric' | 'imperial')
 * @param {string} [props.className] - Additional wrapper styling
 * @param {'sm'|'md'} [props.size='md'] - Sizing variant
 */
export default function UnitToggle({
  value = 'both',
  onChange,
  className = '',
  size = 'md'
}) {
  const options = [
    { id: 'metric', label: 'Metric', tip: 'Grams & Milliliters only' },
    { id: 'both', label: 'Both', tip: 'Test kitchen standard: Metric + Imperial' },
    { id: 'imperial', label: 'Imperial', tip: 'Pounds, Ounces, Cups & Spoons' },
  ];

  const sizeClasses = size === 'sm'
    ? 'text-[11px] py-1 px-2.5 min-h-[32px]'
    : 'text-xs py-1.5 px-3 min-h-[36px]';

  return (
    <div
      role="group"
      aria-label="Measurement Unit Preference"
      className={`inline-flex items-center p-0.5 bg-stone-100 border border-stone-300 rounded-lg select-none ${className}`}
    >
      {options.map((opt) => {
        const isActive = value === opt.id;
        return (
          <button
            key={opt.id}
            type="button"
            onClick={() => onChange && onChange(opt.id)}
            title={opt.tip}
            className={`${sizeClasses} font-mono font-semibold uppercase tracking-wider rounded-md transition-all cursor-pointer touch-manipulation ${
              isActive
                ? 'bg-[#111111] text-white shadow-xs'
                : 'text-stone-600 hover:text-eats-black hover:bg-stone-200/60'
            }`}
          >
            {opt.label}
          </button>
        );
      })}
    </div>
  );
}
