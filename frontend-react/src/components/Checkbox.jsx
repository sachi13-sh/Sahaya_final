import React from 'react';

export function Checkbox({ id, label, checked, onChange }) {
  return (
    <label htmlFor={id} className="sc-checkbox-row">
      <input id={id} type="checkbox" checked={checked} onChange={onChange} />
      <span>{label}</span>
    </label>
  );
}
