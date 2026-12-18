import React from 'react';

export function ChoiceCard({ title, helper, selected = false, onSelect }) {
  return (
    <button
      type="button"
      className={`choice-tile ${selected ? 'selected' : ''}`}
      aria-pressed={selected}
      onClick={onSelect}
    >
      <span className="type-card-title">{title}</span>
      {helper && <span className="tile-sub">{helper}</span>}
    </button>
  );
}
