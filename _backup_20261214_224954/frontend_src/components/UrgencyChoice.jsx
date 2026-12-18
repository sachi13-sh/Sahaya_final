import React from 'react';

export function UrgencyChoice({ level, title, helper, selected = false, onSelect }) {
  return (
    <button
      type="button"
      className={`choice-tile ${selected ? 'selected' : ''}`}
      aria-pressed={selected}
      data-urgency={level}
      onClick={onSelect}
    >
      <span className="type-card-title">{title}</span>
      <span className="tile-sub">{helper}</span>
    </button>
  );
}
