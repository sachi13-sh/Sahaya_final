import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { apiClient } from '../api/client';
import { AppShell } from '../components/AppShell';
import { ProgressBar } from '../components/ProgressBar';
import { EmergencyBanner } from '../components/EmergencyBanner';
import { GuidanceSteps } from '../components/GuidanceSteps';
import { ContactCard } from '../components/ContactCard';
import { Alert } from '../components/Alert';

export function ResultsPage() {
  const { t } = useApp();
  const location = useLocation();
  const navigate = useNavigate();

  const initialGuidance = location.state?.guidance || null;
  const [guidance, setGuidance] = useState(initialGuidance);
  const [loading, setLoading] = useState(!initialGuidance);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    if (initialGuidance) return;
    let active = true;
    apiClient
      .matchSupport({
        problem_category: 'EMOTIONAL_TRAUMA_SUPPORT',
        urgency_level: 'P2',
      })
      .then((res) => {
        if (active) {
          setGuidance(res);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (active) {
          setErrorMsg(err.message || t.errorGeneric);
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [initialGuidance, t.errorGeneric]);

  const showEmergency = Boolean(
    guidance?.is_immediate_emergency || guidance?.emergency_alert?.is_emergency
  );
  const orgs = guidance?.recommended_organisations || guidance?.recommended_services || [];
  const steps = guidance?.action_steps || guidance?.actionable_steps || [];
  const legalNotes = guidance?.legal_awareness_notes || [];

  return (
    <AppShell>
      <div className="step-fade" style={{ maxWidth: 960, margin: '0 auto' }}>
        <div style={{ marginBottom: 'var(--s-5)' }}>
          <ProgressBar currentStep={4} totalSteps={4} />
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 'var(--s-3)' }}>
            <div>
              <h1 className="type-page-title">{t.step4Title}</h1>
              <p className="type-helper">{t.step4Helper}</p>
            </div>
            <button type="button" className="btn-ghost" onClick={() => navigate('/finder')}>
              {t.startOver}
            </button>
          </div>
        </div>

        {loading && <Alert variant="info">{t.loadingText}</Alert>}
        {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

        {!loading && guidance && (
          <>
            {showEmergency && <EmergencyBanner />}

            <GuidanceSteps
              steps={steps}
              legalNotes={legalNotes}
            />

            <div className={`contacts-grid ${orgs.length > 1 ? 'two-col' : ''}`}>
              {orgs.map((org) => (
                <ContactCard key={org.id} org={org} />
              ))}
            </div>

            <div style={{ marginTop: 'var(--s-6)', display: 'flex', flexWrap: 'wrap', gap: 'var(--s-4)', alignItems: 'center' }}>
              <Link to="/directory" className="btn-secondary">
                {t.heroDirectory}
              </Link>
              <button type="button" className="btn-ghost" onClick={() => navigate('/finder')}>
                {t.startOver}
              </button>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
}
