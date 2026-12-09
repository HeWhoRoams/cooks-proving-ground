import React, { useState, useEffect } from 'react';
import { RenderTokenizedText } from './QuantityChip';
import ServingStepper from './ServingStepper';
import UnitToggle from './UnitToggle';

export default function CookMode({
  recipe,
  servings,
  defaultServings,
  onServingsChange,
  onClose,
  activeStep,
  setActiveStep,
  completedSteps,
  setCompletedSteps,
  unitPreference = 'both',
  onUnitPreferenceChange,
  stepInsights = [],
}) {
  const steps = recipe.procedure || [];
  const currentStepData = steps[activeStep] || steps[0];
  const currentInsight = stepInsights.find((insight) => insight.step_number === currentStepData?.step_number);
  const multiplier = servings / defaultServings;

  const [wakeLockActive, setWakeLockActive] = useState(false);
  const [timeLeft, setTimeLeft] = useState(null);
  const [timerRunning, setTimerRunning] = useState(false);

  useEffect(() => {
    let wakeLockSentinel = null;

    async function requestWakeLock() {
      if ('wakeLock' in navigator) {
        try {
          wakeLockSentinel = await navigator.wakeLock.request('screen');
          setWakeLockActive(true);
          wakeLockSentinel.addEventListener('release', () => {
            setWakeLockActive(false);
          });
        } catch {
          setWakeLockActive(false);
        }
      }
    }

    requestWakeLock();

    return () => {
      if (wakeLockSentinel) {
        wakeLockSentinel.release().catch(() => {
          // The sentinel may already be released by the browser.
        });
      }
    };
  }, []);

  useEffect(() => {
    if (currentStepData && currentStepData.duration_minutes) {
      setTimeLeft(currentStepData.duration_minutes * 60);
      setTimerRunning(false);
    } else {
      setTimeLeft(null);
      setTimerRunning(false);
    }
  }, [activeStep, currentStepData]);

  useEffect(() => {
    let interval = null;
    if (timerRunning && timeLeft > 0) {
      interval = setInterval(() => {
        setTimeLeft((prev) => prev - 1);
      }, 1000);
    } else if (timeLeft === 0 && timerRunning) {
      setTimerRunning(false);
    }
    return () => clearInterval(interval);
  }, [timerRunning, timeLeft]);

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'ArrowRight' || e.key === 'PageDown') {
        if (activeStep < steps.length - 1) setActiveStep(activeStep + 1);
      } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
        if (activeStep > 0) setActiveStep(activeStep - 1);
      } else if (e.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [activeStep, steps.length, onClose, setActiveStep]);

  const toggleStepDone = (idx) => {
    setCompletedSteps((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const formatTimer = (secs) => {
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m}:${s < 10 ? '0' : ''}${s}`;
  };

  return (
    <div className="fixed inset-0 z-50 bg-eats-sand flex flex-col justify-between text-eats-charcoal select-none overflow-hidden font-sans">
      {/* Editorial Header */}
      <header className="px-6 py-4 border-b border-eats-border flex items-center justify-between bg-white shadow-xs">
        <div className="flex items-center space-x-3">
          <span className="text-xs font-mono uppercase tracking-widest text-eats-red font-bold">
            Cook Mode
          </span>
          <span className="text-stone-300">|</span>
          <h2 className="text-sm font-serif font-bold truncate max-w-sm sm:max-w-md text-eats-black">
            {recipe.title}
          </h2>
        </div>

        <div className="flex items-center space-x-3 sm:space-x-4">
          <UnitToggle
            value={unitPreference}
            onChange={onUnitPreferenceChange}
            size="sm"
            className="hidden sm:inline-flex"
          />

          <div className="text-xs font-mono text-eats-muted hidden md:inline">
            {wakeLockActive ? 'Screen Awake' : 'Normal Sleep'}
          </div>

          <button
            onClick={onClose}
            className="text-xs font-medium uppercase tracking-wider text-eats-muted hover:text-eats-black px-3 py-1.5 border border-eats-border rounded hover:bg-stone-50 transition cursor-pointer"
          >
            Exit Cook Mode
          </button>
        </div>
      </header>

      {/* Progress Line */}
      <div className="w-full bg-stone-200 h-1 relative">
        <div
          className="bg-eats-red h-full transition-all duration-300"
          style={{ width: `${((activeStep + 1) / steps.length) * 100}%` }}
        />
      </div>

      {/* Main Step Canvas */}
      <main className="flex-1 max-w-3xl w-full mx-auto px-4 sm:px-6 py-4 sm:py-8 flex flex-col justify-start md:justify-center overflow-y-auto">
        <div className="flex items-baseline justify-between mb-4">
          <span className="text-base font-serif font-bold text-eats-black">
            Step {activeStep + 1} of {steps.length}
          </span>

          <button
            onClick={() => toggleStepDone(activeStep)}
            className={`text-xs font-medium px-3 py-1 rounded transition border ${
              completedSteps[activeStep]
                ? 'bg-emerald-50 border-emerald-300 text-emerald-800'
                : 'border-eats-border bg-white text-eats-muted hover:text-eats-black'
            }`}
          >
            {completedSteps[activeStep] ? 'Completed' : 'Mark Step Done'}
          </button>
        </div>

        {/* Step Text with Editorial Serif & Always-Inline Scaled Quantities */}
        <div className="bg-white border border-eats-border rounded-lg p-6 sm:p-10 shadow-sm mb-6">
          <p className="text-xl sm:text-2xl font-serif leading-relaxed text-eats-black">
            <RenderTokenizedText
              text={currentStepData?.text || ''}
              tokens={currentStepData?.tokens || []}
              multiplier={multiplier}
              unitPreference={unitPreference}
            />
          </p>
        </div>

        {currentInsight && (
          <aside className="bg-stone-50 border border-eats-border rounded-lg p-4 mb-6 text-sm" aria-label="Step insight">
            <div className="font-serif font-bold text-eats-black mb-1">Why this step matters</div>
            <p className="text-eats-charcoal leading-relaxed">{currentInsight.purpose}</p>
            {currentInsight.alternatives?.length > 0 && (
              <div className="mt-3">
                <div className="font-semibold text-eats-black mb-1">Technique alternatives</div>
                <ul className="space-y-2 text-xs">
                  {currentInsight.alternatives.map((alternative, index) => (
                    <li key={`${alternative.method}-${index}`}>
                      <span className="font-medium">{alternative.method}: </span>
                      {alternative.reason}
                      {alternative.tradeoffs && <span className="text-eats-muted"> Tradeoff: {alternative.tradeoffs}</span>}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </aside>
        )}

        {/* Timer if duration present */}
        {timeLeft != null && (
          <div className="bg-white border border-eats-border rounded-lg p-4 flex items-center justify-between mb-6 max-w-sm mx-auto w-full shadow-xs">
            <div>
              <div className="text-[10px] font-mono uppercase tracking-wider text-eats-muted">Timer</div>
              <div className="text-2xl font-mono font-bold text-eats-black">
                {formatTimer(timeLeft)}
              </div>
            </div>

            <div className="flex items-center space-x-2">
              <button
                onClick={() => setTimerRunning(!timerRunning)}
                className={`px-4 py-1.5 rounded text-xs font-semibold uppercase tracking-wider transition ${
                  timerRunning
                    ? 'border border-eats-border text-eats-charcoal hover:bg-stone-100'
                    : 'bg-eats-red text-white hover:bg-eats-red-dark'
                }`}
              >
                {timerRunning ? 'Pause' : 'Start'}
              </button>
              <button
                onClick={() => {
                  setTimerRunning(false);
                  setTimeLeft(currentStepData.duration_minutes * 60);
                }}
                className="px-2.5 py-1.5 text-xs text-eats-muted hover:text-eats-black"
                title="Reset Timer"
              >
                Reset
              </button>
            </div>
          </div>
        )}

        {/* Centered Controls: Unit Toggle & Serving Stepper */}
        <div className="flex flex-wrap items-center justify-center gap-4">
          <UnitToggle
            value={unitPreference}
            onChange={onUnitPreferenceChange}
            size="md"
          />
          <ServingStepper
            servings={servings}
            defaultServings={defaultServings}
            onChange={onServingsChange}
          />
        </div>
      </main>

      {/* Footer Navigation */}
      <footer className="px-6 py-4 border-t border-eats-border bg-white flex items-center justify-between">
        <button
          onClick={() => setActiveStep(Math.max(0, activeStep - 1))}
          disabled={activeStep === 0}
          className="px-5 py-2 rounded text-sm font-medium border border-eats-border text-eats-charcoal hover:bg-stone-50 disabled:opacity-30 disabled:hover:bg-transparent transition"
        >
          Previous Step
        </button>

        {/* Mobile step indicator */}
        <div className="sm:hidden text-xs font-mono font-bold text-eats-charcoal">
          {activeStep + 1} / {steps.length}
        </div>

        {/* Desktop step dot indicators */}
        <div className="hidden sm:flex items-center space-x-2">
          {steps.map((_, idx) => (
            <button
              key={idx}
              onClick={() => setActiveStep(idx)}
              className={`w-2.5 h-2.5 rounded-full transition-all ${
                idx === activeStep
                  ? 'bg-eats-red scale-125'
                  : completedSteps[idx]
                  ? 'bg-emerald-600'
                  : 'bg-stone-300 hover:bg-stone-400'
              }`}
              title={`Step ${idx + 1}`}
            />
          ))}
        </div>

        <button
          onClick={() => {
            if (activeStep < steps.length - 1) {
              setActiveStep(activeStep + 1);
            } else {
              onClose();
            }
          }}
          className="px-5 py-2 rounded text-sm font-semibold bg-eats-red hover:bg-eats-red-dark text-white transition shadow-xs"
        >
          {activeStep === steps.length - 1 ? 'Finish Recipe' : 'Next Step →'}
        </button>
      </footer>
    </div>
  );
}
