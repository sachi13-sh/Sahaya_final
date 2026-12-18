import React, { useState } from 'react';
import { AppShell } from '../components/AppShell';
import { ProgressBar } from '../components/ProgressBar';
import { ChoiceCard } from '../components/ChoiceCard';
import { UrgencyChoice } from '../components/UrgencyChoice';
import { EmergencyBanner } from '../components/EmergencyBanner';
import { ContactCard } from '../components/ContactCard';
import { Alert } from '../components/Alert';

const SWATCHES = [
  { name: '--sky-top', hex: '#f6d5c0' },
  { name: '--sky-bottom', hex: '#fbeee0' },
  { name: '--paper', hex: '#fffaf4' },
  { name: '--sand', hex: '#f6e4d3' },
  { name: '--ink', hex: '#3a2a33' },
  { name: '--ink-soft', hex: '#6b5560' },
  { name: '--sun', hex: '#e9825b' },
  { name: '--terracotta', hex: '#c4572f' },
  { name: '--marigold', hex: '#f2c14e' },
  { name: '--maroon', hex: '#7a1e2c' },
  { name: '--teal', hex: '#2f5d62' },
  { name: '--danger', hex: '#b3261e' },
];

export function StyleguidePage() {
  const [selectedChoice, setSelectedChoice] = useState('a');

  return (
    <AppShell>
      <div className="step-fade" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s-6)' }}>
        <div>
          <p className="type-eyebrow">DESIGN SYSTEM</p>
          <h1 className="type-page-title">Sahaya Sunrise Tokens & Components</h1>
        </div>

        <section className="paper-card">
          <h2 className="type-card-title" style={{ marginBottom: 'var(--s-4)' }}>Color Tokens</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(150px, 1fr))', gap: 'var(--s-3)' }}>
            {SWATCHES.map((s) => (
              <div key={s.name} style={{ border: '1px solid var(--line)', borderRadius: 'var(--r-md)', overflow: 'hidden' }}>
                <div style={{ height: 56, background: s.hex }} />
                <div style={{ padding: 'var(--s-2)' }}>
                  <p style={{ fontSize: 13, fontWeight: 700 }}>{s.name}</p>
                  <p className="type-helper">{s.hex}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        <section className="paper-card" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s-4)' }}>
          <h2 className="type-card-title">Typography & Buttons</h2>
          <p className="type-hero">Hero Serif Headline</p>
          <p className="type-page-title">Page Title Serif</p>
          <p className="type-card-title">Card Title Serif</p>
          <p>Body Sans Regular (17px mobile / 19px desktop, line-height 1.55)</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--s-3)' }}>
            <button type="button" className="btn-primary">Primary Pill</button>
            <button type="button" className="btn-secondary">Secondary Outline</button>
            <button type="button" className="btn-ghost">Ghost Link</button>
            <a href="tel:181" className="btn-call">Call 181</a>
          </div>
        </section>

        <section className="paper-card">
          <ProgressBar currentStep={2} totalSteps={4} />
          <div className="choice-grid">
            <ChoiceCard
              title="Selected Choice Card"
              helper="Warm sun coral fill with white text."
              selected={selectedChoice === 'a'}
              onSelect={() => setSelectedChoice('a')}
            />
            <UrgencyChoice
              level="P1"
              title="Unselected Urgency Tile"
              helper="Quiet sand fill with dark aubergine text."
              selected={selectedChoice === 'b'}
              onSelect={() => setSelectedChoice('b')}
            />
          </div>
        </section>

        <EmergencyBanner />

        <Alert variant="info">Informational status alert with teal accent.</Alert>
        <Alert variant="error">Error alert with crimson accent.</Alert>

        <ContactCard
          org={{
            id: 1,
            name: 'Sakhi One Stop Centre – Hubballi',
            service_type: 'one_stop_centre',
            helpline_number: '181',
            city_district: 'Hubballi',
            state: 'Karnataka',
            operating_hours: '24x7',
            address: 'KIMS Hospital Campus, Vidyanagar, Hubballi',
            how_to_approach: 'Walk in directly or call 181 for free shelter, medical care, and police assistance.',
            is_verified: true,
            is_24x7: true,
          }}
        />
      </div>
    </AppShell>
  );
}
