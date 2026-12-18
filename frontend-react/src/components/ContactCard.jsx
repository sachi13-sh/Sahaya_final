import React, { useState } from 'react';
import { useApp } from '../context/AppContext';

const SERVICE_TYPE_LABELS = {
  emergency_police: 'Police',
  women_helpline: 'Women helpline',
  one_stop_centre: 'One Stop Centre',
  childline: 'Childline',
  legal_aid: 'Legal aid',
  cyber_cell: 'Cyber cell',
  ngo_shelter: 'Shelter & NGO',
  medical_hospital: 'Medical aid',
};

function getOfficialWebsiteUrl(value) {
  if (typeof value !== 'string' || !value.trim()) return null;

  try {
    const url = new URL(value.trim());
    if (url.protocol === 'http:' || url.protocol === 'https:') return url.href;
    console.error('Ignoring support-service website URL with an unsupported protocol.');
  } catch (error) {
    console.error('Ignoring invalid support-service website URL.', error);
  }

  return null;
}

export function ContactCard({ org }) {
  const { t } = useApp();
  const [expanded, setExpanded] = useState(false);

  const officialWebsiteUrl = getOfficialWebsiteUrl(org.official_url);
  const primaryNumber = org.helpline_number || org.phone_number || org.contact_number || '112';
  const telHref = `tel:${String(primaryNumber).replace(/[^0-9+]/g, '')}`;
  const locationText = org.is_national
    ? t.allIndia
    : [org.city_district, org.state].filter(Boolean).join(', ');
  const serviceLabel = SERVICE_TYPE_LABELS[org.service_type] || org.service_type;
  const callText = t.callLabel.replace('{number}', primaryNumber);

  return (
    <article className="contact-card">
      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s-3)' }}>
        <div className="contact-meta-row">
          <span className="pill-tag">{serviceLabel}</span>
          {(org.is_verified ?? org.verification_status === 'verified') && (
            <span className="verified-badge">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" aria-hidden="true">
                <polyline points="20 6 9 17 4 12" />
              </svg>
              {t.verifiedBadge}
            </span>
          )}
          {(org.is_24x7 ?? org.open_24x7) && <span className="pill-tag">24x7</span>}
        </div>

        <h3 className="type-card-title" style={{ fontSize: 21 }}>
          {org.name}
        </h3>

        <p style={{ fontSize: 15, color: 'var(--ink-soft)' }}>
          {locationText}
          {org.operating_hours ? ` · ${org.operating_hours}` : ''}
        </p>

        {org.address && (
          <p style={{ fontSize: 15, color: 'var(--ink)' }}>{org.address}</p>
        )}

        {officialWebsiteUrl && (
          <a
            className="contact-website"
            href={officialWebsiteUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            {t.visitOfficialWebsite}
          </a>
        )}

        {(org.how_to_approach || org.approach_steps || org.description) && (
          <div>
            <button
              type="button"
              className="reach-toggle"
              aria-expanded={expanded}
              onClick={() => setExpanded((prev) => !prev)}
            >
              {t.howToReachIt}
              <span aria-hidden="true">{expanded ? '−' : '+'}</span>
            </button>

            {expanded && (
              <div className="reach-panel" style={{ marginTop: 'var(--s-2)' }}>
                {(org.how_to_approach || org.approach_steps) && (
                  <p style={{ marginBottom: org.description ? 'var(--s-2)' : 0 }}>
                    {org.how_to_approach || org.approach_steps}
                  </p>
                )}
                {org.description && <p className="type-helper">{org.description}</p>}
              </div>
            )}
          </div>
        )}
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s-2)' }}>
        <a href={telHref} className="btn-call">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z" />
          </svg>
          {callText}
        </a>
      </div>
    </article>
  );
}
