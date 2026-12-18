import React from 'react';
import { useApp } from '../context/AppContext';

export function GuidanceSteps({ steps = [], legalNotes = [] }) {
  const { t } = useApp();

  return (
    <section className="paper-card" style={{ marginBottom: 'var(--s-5)' }}>
      <h2 className="type-page-title" style={{ fontSize: 26 }}>
        {t.whatYouCanDo}
      </h2>

      <ol className="guidance-list">
        {steps.map((step, index) => (
          <li key={index}>{step}</li>
        ))}
      </ol>

      <div className="rights-panel">
        <h3 className="type-card-title" style={{ marginBottom: 'var(--s-2)' }}>
          {t.yourRightsTitle}
        </h3>
        <p style={{ fontSize: 15, lineHeight: 1.6, marginBottom: legalNotes.length ? 'var(--s-3)' : 0 }}>
          {t.yourRightsBody}
        </p>
        {legalNotes.length > 0 && (
          <ul style={{ paddingLeft: 'var(--s-5)', display: 'flex', flexDirection: 'column', gap: 'var(--s-2)', fontSize: 15 }}>
            {legalNotes.map((note, idx) => (
              <li key={idx}>{note}</li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
