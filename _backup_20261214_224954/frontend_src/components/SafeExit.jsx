import React from 'react';
import { useApp } from '../context/AppContext';

export function SafeExit() {
  const { t, triggerSafeExit } = useApp();

  return (
    <button
      type="button"
      className="btn-safe-exit"
      onClick={triggerSafeExit}
      aria-label={`${t.safeExit}. Press Escape twice to leave immediately.`}
    >
      {t.safeExit}
    </button>
  );
}
