import React from 'react';

export function TextField({
  id,
  label,
  type = 'text',
  value,
  onChange,
  placeholder,
  required = false,
  error = '',
  helper = '',
  autoComplete,
}) {
  return (
    <div className="sc-field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        className="sc-input"
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        required={required}
        autoComplete={autoComplete}
        aria-invalid={Boolean(error)}
      />
      {helper && !error && <span className="type-helper">{helper}</span>}
      {error && <span className="sc-field-error" role="alert">{error}</span>}
    </div>
  );
}
