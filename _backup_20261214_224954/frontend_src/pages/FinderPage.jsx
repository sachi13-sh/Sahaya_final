import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { apiClient } from '../api/client';
import { AppShell } from '../components/AppShell';
import { ProgressBar } from '../components/ProgressBar';
import { ChoiceCard } from '../components/ChoiceCard';
import { UrgencyChoice } from '../components/UrgencyChoice';
import { SelectField } from '../components/SelectField';
import { Alert } from '../components/Alert';

const FALLBACK_CATEGORIES = [
  { code: 'DOMESTIC_VIOLENCE', name: 'Domestic violence', description: '' },
  { code: 'CYBERCRIME_STALKING', name: 'Online abuse', description: '' },
  { code: 'SEXUAL_HARASSMENT_ASSAULT', name: 'Sexual assault or harassment', description: '' },
  { code: 'CHILD_EXPLOITATION', name: 'Child in danger', description: '' },
  { code: 'LEGAL_RIGHTS_AID', name: 'Legal help', description: '' },
  { code: 'EMOTIONAL_TRAUMA_SUPPORT', name: 'Something else', description: '' },
];

const URGENCY_CODES = ['P0', 'P1', 'P2', 'P3'];
const AGE_CODES = ['minor_under_18', 'young_adult_18_25', 'adult_26_60', 'senior_60_plus'];

const INDIAN_STATES = [
  'Karnataka',
  'Maharashtra',
  'Delhi',
  'Tamil Nadu',
  'Telangana',
  'Kerala',
  'Uttar Pradesh',
  'West Bengal',
  'Gujarat',
  'Rajasthan',
];

const DISTRICTS_BY_STATE = {
  Karnataka: ['Hubballi', 'Dharwad', 'Bengaluru', 'Mysuru', 'Mangaluru', 'Belagavi'],
  Maharashtra: ['Mumbai', 'Pune', 'Nagpur', 'Nashik'],
  Delhi: ['New Delhi', 'South Delhi', 'North Delhi'],
  'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai'],
  Telangana: ['Hyderabad', 'Warangal'],
  Kerala: ['Kochi', 'Thiruvananthapuram', 'Kozhikode'],
};

export function FinderPage() {
  const { t, session } = useApp();
  const navigate = useNavigate();

  const [step, setStep] = useState(1);
  const [categories, setCategories] = useState(FALLBACK_CATEGORIES);
  const [problemCategory, setProblemCategory] = useState('');
  const [urgencyLevel, setUrgencyLevel] = useState('');
  const [ageGroup, setAgeGroup] = useState(session?.user?.age_group || '');
  const [stateName, setStateName] = useState(session?.user?.state || '');
  const [cityDistrict, setCityDistrict] = useState(session?.user?.city_district || '');
  const [ephemeralText, setEphemeralText] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    apiClient
      .fetchCategories()
      .then((list) => {
        if (active && Array.isArray(list) && list.length > 0) {
          setCategories(list);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  const handleSubmit = async (skipLoc = false) => {
    setSubmitting(true);
    setErrorMsg('');
    const payload = {
      problem_category: problemCategory || 'EMOTIONAL_TRAUMA_SUPPORT',
      urgency_level: urgencyLevel || 'P2',
      age_group: ageGroup || null,
      state: skipLoc ? null : stateName.trim() || null,
      city_district: skipLoc ? null : cityDistrict.trim() || null,
      ephemeral_situation_text: ephemeralText.trim() || null,
    };

    try {
      const response = await apiClient.matchSupport(payload);
      // Pass matched guidance via in-memory router state ONLY (no URL query params)
      navigate('/results', { state: { guidance: response, queryPayload: payload } });
    } catch (err) {
      setErrorMsg(err.message || t.errorGeneric);
      setSubmitting(false);
    }
  };

  const districtSuggestions = DISTRICTS_BY_STATE[stateName] || [];

  return (
    <AppShell showHeroScene>
      <div className="finder-card-wrap step-fade">
        <div className="paper-card">
          <ProgressBar currentStep={step} totalSteps={4} />

          {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

          {step === 1 && (
            <div className="step-fade">
              <div className="step-header">
                <h1 className="type-page-title">{t.step1Title}</h1>
                <p className="type-helper">{t.step1Helper}</p>
              </div>

              <div className="choice-grid">
                {categories.map((cat) => {
                  const localized = t.categories[cat.code];
                  return (
                    <ChoiceCard
                      key={cat.code}
                      title={localized ? localized.name : cat.name}
                      helper={localized ? localized.description : cat.description}
                      selected={problemCategory === cat.code}
                      onSelect={() => setProblemCategory(cat.code)}
                    />
                  );
                })}
              </div>

              <div className="step-nav">
                <button type="button" className="btn-ghost" onClick={() => navigate('/')}>
                  {t.back}
                </button>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={!problemCategory}
                  onClick={() => setStep(2)}
                >
                  {t.continue}
                </button>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="step-fade">
              <div className="step-header">
                <h1 className="type-page-title">{t.step2Title}</h1>
                <p className="type-helper">{t.step2Helper}</p>
              </div>

              <div className="choice-grid">
                {URGENCY_CODES.map((code) => {
                  const item = t.urgencyOptions[code];
                  return (
                    <UrgencyChoice
                      key={code}
                      level={code}
                      title={item.title}
                      helper={item.helper}
                      selected={urgencyLevel === code}
                      onSelect={() => setUrgencyLevel(code)}
                    />
                  );
                })}
              </div>

              <div className="step-nav">
                <button type="button" className="btn-ghost" onClick={() => setStep(1)}>
                  {t.back}
                </button>
                <button
                  type="button"
                  className="btn-primary"
                  disabled={!urgencyLevel}
                  onClick={() => setStep(3)}
                >
                  {t.continue}
                </button>
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="step-fade">
              <div className="step-header">
                <h1 className="type-page-title">{t.step3Title}</h1>
                <p className="type-helper">{t.step3Helper}</p>
              </div>

              <p style={{ fontWeight: 600, fontSize: 15, marginBottom: 'var(--s-2)' }}>
                {t.ageLabel}
              </p>
              <div className="choice-grid" style={{ marginBottom: 'var(--s-5)' }}>
                {AGE_CODES.map((code) => {
                  const item = t.ageOptions[code];
                  return (
                    <ChoiceCard
                      key={code}
                      title={item.title}
                      helper={item.helper}
                      selected={ageGroup === code}
                      onSelect={() => setAgeGroup(code)}
                    />
                  );
                })}
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: 'var(--s-3)' }}>
                <SelectField
                  id="finder-state"
                  label={t.stateLabel}
                  value={stateName}
                  onChange={(e) => {
                    setStateName(e.target.value);
                    setCityDistrict('');
                  }}
                  placeholder={t.selectStatePlaceholder}
                  options={INDIAN_STATES.map((st) => ({ value: st, label: st }))}
                />

                <div className="sc-field">
                  <label htmlFor="finder-district">{t.districtLabel}</label>
                  <input
                    id="finder-district"
                    className="sc-input"
                    list="district-options"
                    value={cityDistrict}
                    onChange={(e) => setCityDistrict(e.target.value)}
                    placeholder={t.selectDistrictPlaceholder}
                  />
                  {districtSuggestions.length > 0 && (
                    <datalist id="district-options">
                      {districtSuggestions.map((d) => (
                        <option key={d} value={d} />
                      ))}
                    </datalist>
                  )}
                </div>

                <div className="sc-field">
                  <label htmlFor="finder-ephemeral">{t.ephemeralNoteLabel}</label>
                  <textarea
                    id="finder-ephemeral"
                    className="sc-textarea"
                    maxLength={500}
                    value={ephemeralText}
                    onChange={(e) => setEphemeralText(e.target.value)}
                  />
                  <span className="type-helper">{t.ephemeralNoteHelper}</span>
                </div>
              </div>

              <div className="step-nav" style={{ flexWrap: 'wrap' }}>
                <button type="button" className="btn-ghost" onClick={() => setStep(2)}>
                  {t.back}
                </button>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--s-3)', alignItems: 'center' }}>
                  <button
                    type="button"
                    className="btn-ghost"
                    disabled={submitting}
                    onClick={() => handleSubmit(true)}
                  >
                    {t.skipLocation}
                  </button>
                  <button
                    type="button"
                    className="btn-primary"
                    disabled={submitting}
                    onClick={() => handleSubmit(false)}
                  >
                    {submitting ? t.loadingText : t.seeOptions}
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
