import React from 'react';

export function SelectField({ id, label, value, onChange, options = [], placeholder = '' }) {
  return (
    <div className="sc-field">
      <label htmlFor={id}>{label}</label>
      <select id={id} className="sc-select" value={value} onChange={onChange}>
        {placeholder && <option value="">{placeholder}</option>}
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}
