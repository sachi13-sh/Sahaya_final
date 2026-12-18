import React from 'react';

export function StatCard({ label, value, helper }) {
  return (
    <div className="stat-card">
      <p className="type-helper" style={{ marginBottom: 'var(--s-1)' }}>{label}</p>
      <p className="stat-value">{value}</p>
      {helper && <p className="type-helper" style={{ marginTop: 'var(--s-1)' }}>{helper}</p>}
    </div>
  );
}
