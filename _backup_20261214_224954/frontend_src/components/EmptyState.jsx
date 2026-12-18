import React from 'react';

export function EmptyState({ title, body, actionLabel, onAction }) {
  return (
    <div className="empty-state">
      <h3 className="type-card-title" style={{ fontSize: 22 }}>{title}</h3>
      {body && <p className="type-helper" style={{ maxWidth: 460 }}>{body}</p>}
      {actionLabel && onAction && (
        <button type="button" className="btn-secondary" onClick={onAction}>
          {actionLabel}
        </button>
      )}
    </div>
  );
}
