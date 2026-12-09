export function toCulinaryFraction(val) {
  if (val == null || Number.isNaN(val) || val <= 0) return '';
  const whole = Math.floor(val);
  const frac = val - whole;
  const tolerance = 0.045;

  const fractions = [
    { dec: 0.125, str: '1/8' },
    { dec: 0.25, str: '1/4' },
    { dec: 0.333, str: '1/3' },
    { dec: 0.5, str: '1/2' },
    { dec: 0.667, str: '2/3' },
    { dec: 0.75, str: '3/4' },
  ];

  if (frac < tolerance) {
    return whole > 0 ? whole.toString() : '0';
  }
  if (Math.abs(frac - 1) < tolerance) {
    return (whole + 1).toString();
  }

  for (const f of fractions) {
    if (Math.abs(frac - f.dec) <= tolerance) {
      return whole > 0 ? `${whole} ${f.str}` : f.str;
    }
  }

  return null;
}

export function formatScaledValue(baseValue, multiplier = 1) {
  if (baseValue == null || Number.isNaN(baseValue)) return '';
  const scaled = baseValue * multiplier;

  // Handle small values / culinary fractions (e.g. cups, tbsp, tsp < 5)
  if (scaled < 5) {
    const fracStr = toCulinaryFraction(scaled);
    if (fracStr) return fracStr;
  }

  if (scaled >= 100) {
    return Math.round(scaled);
  } else if (scaled >= 10) {
    return Math.round(scaled * 10) / 10;
  } else if (scaled >= 1) {
    return Math.round(scaled * 10) / 10;
  }
  return Math.round(scaled * 100) / 100;
}

export function scaleImperialQuantity(qtyImperial, multiplier = 1) {
  if (!qtyImperial || typeof qtyImperial !== 'string') return '';
  if (Math.abs(multiplier - 1.0) < 0.001) return qtyImperial;

  const trimmed = qtyImperial.trim();

  // Match mixed fraction (e.g. "1 1/2 cups")
  const mixedFracMatch = trimmed.match(/^(\d+)\s+(\d+)\/(\d+)\s*(.*)$/);
  if (mixedFracMatch) {
    const whole = parseFloat(mixedFracMatch[1]);
    const num = parseFloat(mixedFracMatch[2]);
    const den = parseFloat(mixedFracMatch[3]);
    const rest = mixedFracMatch[4];
    const val = whole + num / den;
    const scaled = formatScaledValue(val, multiplier);
    return rest ? `${scaled} ${rest}` : `${scaled}`;
  }

  // Match pure fraction (e.g. "1/4 cup")
  const fracMatch = trimmed.match(/^(\d+)\/(\d+)\s*(.*)$/);
  if (fracMatch) {
    const num = parseFloat(fracMatch[1]);
    const den = parseFloat(fracMatch[2]);
    const rest = fracMatch[3];
    const val = num / den;
    const scaled = formatScaledValue(val, multiplier);
    return rest ? `${scaled} ${rest}` : `${scaled}`;
  }

  // Match decimal or integer (e.g. "2.0 lb", "1.5 tbsp", "6.0 sticks")
  const numMatch = trimmed.match(/^(\d+(?:\.\d+)?)\s*(.*)$/);
  if (numMatch) {
    const val = parseFloat(numMatch[1]);
    const rest = numMatch[2];
    const scaled = formatScaledValue(val, multiplier);
    return rest ? `${scaled} ${rest}` : `${scaled}`;
  }

  return trimmed;
}

export function convertMetricToImperial(val, unit) {
  if (val == null || Number.isNaN(val)) return null;
  const u = (unit || '').toLowerCase().trim();
  if (u === 'g') {
    if (val >= 453.592) {
      return { val: val / 453.592, unit: 'lb' };
    }
    return { val: val / 28.3495, unit: 'oz' };
  } else if (u === 'kg') {
    return { val: val * 2.20462, unit: 'lb' };
  } else if (u === 'ml') {
    if (val >= 236.588) {
      return { val: val / 236.588, unit: 'cup' };
    } else if (val >= 14.787) {
      return { val: val / 14.787, unit: 'tbsp' };
    }
    return { val: val / 4.929, unit: 'tsp' };
  } else if (u === 'l') {
    return { val: val * 1.05669, unit: 'qt' };
  }
  return null;
}

export function convertImperialToMetric(val, unit) {
  if (val == null || Number.isNaN(val)) return null;
  const u = (unit || '').toLowerCase().trim();
  if (u === 'lb' || u === 'lbs' || u === 'pound' || u === 'pounds') {
    return { val: val * 453.592, unit: 'g' };
  } else if (u === 'oz') {
    return { val: val * 28.3495, unit: 'g' };
  } else if (u === 'cup' || u === 'cups') {
    return { val: val * 236.588, unit: 'ml' };
  } else if (u === 'tbsp' || u === 'tablespoon' || u === 'tablespoons') {
    return { val: val * 14.787, unit: 'ml' };
  } else if (u === 'tsp' || u === 'teaspoon' || u === 'teaspoons') {
    return { val: val * 4.929, unit: 'ml' };
  } else if (u === 'qt' || u === 'quart' || u === 'quarts') {
    return { val: val * 946.353, unit: 'ml' };
  }
  return null;
}

export function formatIngredientQuantity(item, multiplier = 1, unitPreference = 'both') {
  if (!item) return { primary: '', secondary: '' };

  let metricText = '';
  if (item.grams != null) {
    const scaledGrams = formatScaledValue(item.grams, multiplier);
    metricText = `${scaledGrams} grams`;
  } else if (item.qty_metric) {
    metricText = scaleImperialQuantity(item.qty_metric, multiplier);
  }

  let imperialText = '';
  if (item.qty_imperial) {
    imperialText = scaleImperialQuantity(item.qty_imperial, multiplier);
  }

  if (unitPreference === 'both') {
    if (metricText && imperialText) {
      return { primary: metricText, secondary: `(${imperialText})` };
    }
    return { primary: metricText || imperialText, secondary: '' };
  }

  if (unitPreference === 'metric') {
    if (metricText) return { primary: metricText, secondary: '' };
    return { primary: imperialText, secondary: '' };
  }

  if (unitPreference === 'imperial') {
    if (imperialText) return { primary: imperialText, secondary: '' };
    return { primary: metricText, secondary: '' };
  }

  return { primary: metricText || imperialText, secondary: '' };
}
