import React from 'react';
import { useApp } from '../context/AppContext';

export function ProgressBar({ currentStep = 1, totalSteps = 4 }) {
  const { t } = useApp();
  const eyebrow = t.stepEyebrow
    .replace('{step}', String(currentStep))
    .replace('4', String(totalSteps));

  return (
    <div>
      <div
        className="progress-segments"
        role="progressbar"
        aria-valuemin={1}
        aria-valuemax={totalSteps}
        aria-valuenow={currentStep}
      >
        {Array.from({ length: totalSteps }).map((_, i) => (
          <div
            key={i}
            className={`progress-segment ${i < currentStep ? 'filled' : ''}`}
          />
        ))}
      </div>
      <p className="type-eyebrow" style={{ marginBottom: 'var(--s-2)' }}>
        {eyebrow}
      </p>
    </div>
  );
}
