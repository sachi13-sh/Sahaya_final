import React from 'react';

export function Alert({ variant = 'info', children }) {
  return (
    <div className={`sc-alert ${variant}`} role={variant === 'error' ? 'alert' : 'status'}>
      {children}
    </div>
  );
}
