import React from 'react';
import {
  formatScaledValue,
  convertMetricToImperial,
  convertImperialToMetric,
} from './quantityUtils';

export default function QuantityChip({
  token,
  baseValue,
  unit,
  multiplier = 1,
  isCompleted = false,
  unitPreference = 'both',
}) {
  const isScaled = Math.abs(multiplier - 1.0) > 0.001;
  const effectiveBase = token ? token.base_value : baseValue;
  const effectiveUnit = token ? token.unit : unit;

  let displayContent;

  if (token && token.is_dual) {
    const metricScaled = formatScaledValue(token.metric_val, multiplier);
    const imperialScaled = formatScaledValue(token.imperial_val, multiplier);

    if (unitPreference === 'metric') {
      displayContent = (
        <>
          <span>{metricScaled}</span>{' '}
          <span className="font-normal text-eats-muted text-xs">{token.metric_unit}</span>
        </>
      );
    } else if (unitPreference === 'imperial') {
      displayContent = (
        <>
          <span>{imperialScaled}</span>{' '}
          <span className="font-normal text-eats-muted text-xs">{token.imperial_unit}</span>
        </>
      );
    } else {
      // Both mode
      displayContent = (
        <>
          <span>{metricScaled}</span>{' '}
          <span className="font-normal text-eats-muted text-xs">{token.metric_unit}</span>{' '}
          <span className="font-normal text-eats-muted text-xs font-mono">
            ({imperialScaled} {token.imperial_unit})
          </span>
        </>
      );
    }
  } else {
    // Single measurement
    const scaledVal = formatScaledValue(effectiveBase, multiplier);

    if (unitPreference === 'imperial') {
      const conv = convertMetricToImperial(effectiveBase * multiplier, effectiveUnit);
      if (conv) {
        const convVal = formatScaledValue(conv.val, 1);
        displayContent = (
          <>
            <span>{convVal}</span>{' '}
            <span className="font-normal text-eats-muted text-xs">{conv.unit}</span>
          </>
        );
      } else {
        displayContent = (
          <>
            <span>{scaledVal}</span>{' '}
            <span className="font-normal text-eats-muted text-xs">{effectiveUnit}</span>
          </>
        );
      }
    } else if (unitPreference === 'metric') {
      const conv = convertImperialToMetric(effectiveBase * multiplier, effectiveUnit);
      if (conv) {
        const convVal = formatScaledValue(conv.val, 1);
        displayContent = (
          <>
            <span>{convVal}</span>{' '}
            <span className="font-normal text-eats-muted text-xs">{conv.unit}</span>
          </>
        );
      } else {
        displayContent = (
          <>
            <span>{scaledVal}</span>{' '}
            <span className="font-normal text-eats-muted text-xs">{effectiveUnit}</span>
          </>
        );
      }
    } else {
      displayContent = (
        <>
          <span>{scaledVal}</span>{' '}
          <span className="font-normal text-eats-muted text-xs">{effectiveUnit}</span>
        </>
      );
    }
  }

  if (isCompleted) {
    return (
      <span className="font-normal opacity-60 text-stone-400 line-through">
        {displayContent}
      </span>
    );
  }

  const tooltip = isScaled
    ? `Original recipe: ${token?.raw_match || `${effectiveBase} ${effectiveUnit}`}`
    : `${token?.raw_match || `${effectiveBase} ${effectiveUnit}`}`;

  return (
    <span
      className={`font-semibold inline-block transition-colors ${
        isScaled
          ? 'text-eats-black bg-eats-red-light px-1 py-0.5 rounded border border-eats-red/20'
          : 'text-eats-black border-b border-stone-300'
      }`}
      title={tooltip}
    >
      {displayContent}
    </span>
  );
}

export function RenderTokenizedText({
  text,
  tokens,
  multiplier = 1,
  isCompleted = false,
  unitPreference = 'both',
}) {
  if (!tokens || tokens.length === 0) {
    return <span>{text}</span>;
  }

  const elements = [];
  let lastIndex = 0;

  tokens.forEach((token, idx) => {
    const foundIndex = text.indexOf(token.raw_match, lastIndex);
    if (foundIndex !== -1) {
      if (foundIndex > lastIndex) {
        elements.push(
          <span key={`text-${idx}`}>{text.substring(lastIndex, foundIndex)}</span>
        );
      }
      elements.push(
        <QuantityChip
          key={`chip-${idx}`}
          token={token}
          baseValue={token.base_value}
          unit={token.unit}
          multiplier={multiplier}
          isCompleted={isCompleted}
          unitPreference={unitPreference}
        />
      );
      lastIndex = foundIndex + token.raw_match.length;
    }
  });

  if (lastIndex < text.length) {
    elements.push(
      <span key="text-end">{text.substring(lastIndex)}</span>
    );
  }

  return <span className="leading-relaxed">{elements}</span>;
}
