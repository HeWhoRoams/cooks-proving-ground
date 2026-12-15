import React from 'react';

export default function FlavorRadar({ profile, variant = 'baseline', status = 'proven' }) {
  if (!profile || !profile.axes || profile.axes.length === 0) {
    return null;
  }

  const isProvisional = status && status !== 'proven';

  const axes = profile.axes;
  const numAxes = axes.length;
  const size = 240;
  const center = size / 2;
  const radius = center - 35;

  const angleStep = (Math.PI * 2) / numAxes;
  const points = axes.map((axis, i) => {
    const angle = i * angleStep - Math.PI / 2;
    const r = (axis.score / 10) * radius;
    const x = center + r * Math.cos(angle);
    const y = center + r * Math.sin(angle);
    return { x, y, angle, ...axis };
  });

  const polygonPath = points.map((p) => `${p.x},${p.y}`).join(' ');
  const gridLevels = [2, 4, 6, 8, 10];

  return (
    <div className="bg-white border border-eats-border rounded-lg p-5 shadow-xs">
      <div className="flex items-baseline justify-between mb-4 pb-2 border-b border-eats-border">
        <div className="flex items-baseline gap-2">
          <h3 className="text-xl font-serif font-bold text-eats-black tracking-tight">
            Flavor Notes & Balance
          </h3>
          {variant && (
            <span className="text-[10px] font-mono uppercase tracking-wider px-1.5 py-0.5 rounded bg-stone-100 text-stone-600 border border-stone-200">
              {variant}
            </span>
          )}
        </div>
        <span className="text-xs text-eats-muted uppercase tracking-wider font-mono">
          {isProvisional ? 'Provisional Estimate (0–10)' : 'Taste Profile (0–10)'}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
        {/* SVG Chart */}
        <div className="flex justify-center items-center py-1">
          <svg width={size} height={size} className="overflow-visible">
            {gridLevels.map((lvl) => {
              const r = (lvl / 10) * radius;
              return (
                <circle
                  key={lvl}
                  cx={center}
                  cy={center}
                  r={r}
                  fill="none"
                  stroke="#e6e4df"
                  strokeWidth="1"
                  strokeDasharray={lvl === 10 ? 'none' : '2 2'}
                />
              );
            })}

            {points.map((p, i) => {
              const maxR = radius;
              const lineX = center + maxR * Math.cos(p.angle);
              const lineY = center + maxR * Math.sin(p.angle);
              const labelR = radius + 18;
              const labelX = center + labelR * Math.cos(p.angle);
              const labelY = center + labelR * Math.sin(p.angle);

              return (
                <g key={i}>
                  <line
                    x1={center}
                    y1={center}
                    x2={lineX}
                    y2={lineY}
                    stroke="#dedad4"
                    strokeWidth="1"
                  />
                  <text
                    x={labelX}
                    y={labelY}
                    textAnchor="middle"
                    dominantBaseline="central"
                    className="text-[11px] font-sans font-semibold fill-eats-charcoal"
                  >
                    {p.name}
                  </text>
                </g>
              );
            })}

            {/* Polygon in Serious Eats Crimson */}
            <polygon
              points={polygonPath}
              fill="rgba(200, 16, 46, 0.12)"
              stroke="#c8102e"
              strokeWidth="2"
              className="transition-all duration-300"
            />

            {points.map((p, i) => (
              <circle
                key={i}
                cx={p.x}
                cy={p.y}
                r="3.5"
                fill="#c8102e"
                stroke="#ffffff"
                strokeWidth="1.5"
              />
            ))}
          </svg>
        </div>

        {/* Axis Breakdown */}
        <div className="space-y-2.5 text-xs">
          {axes.map((ax) => (
            <div key={ax.name} className="space-y-1">
              <div className="flex justify-between items-baseline">
                <span className="font-semibold text-eats-black capitalize">{ax.name}</span>
                <span className="font-mono text-eats-muted">{ax.score}/10</span>
              </div>
              <div className="w-full bg-stone-100 h-1 rounded-full overflow-hidden">
                <div
                  className="bg-eats-red h-full rounded-full transition-all duration-300"
                  style={{ width: `${(ax.score / 10) * 100}%` }}
                />
              </div>
              {ax.anchor && (
                <p className="text-[11px] text-eats-muted leading-tight">{ax.anchor}</p>
              )}
            </div>
          ))}
        </div>
      </div>

      {(profile.primary_texture || profile.aroma) && (
        <div className="mt-4 pt-3 border-t border-eats-border grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs text-eats-muted">
          {profile.primary_texture && (
            <div>
              <span className="font-bold text-eats-black">Texture: </span>
              {profile.primary_texture}
            </div>
          )}
          {profile.aroma && (
            <div>
              <span className="font-bold text-eats-black">Aroma: </span>
              {profile.aroma}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
