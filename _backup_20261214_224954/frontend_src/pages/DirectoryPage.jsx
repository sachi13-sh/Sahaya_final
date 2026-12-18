import React, { useEffect, useState, useCallback } from 'react';
import { useApp } from '../context/AppContext';
import { apiClient } from '../api/client';
import { AppShell } from '../components/AppShell';
import { ContactCard } from '../components/ContactCard';
import { EmptyState } from '../components/EmptyState';
import { Modal } from '../components/Modal';
import { Alert } from '../components/Alert';

const SERVICE_FILTERS = [
  { value: '', key: 'filterAll' },
  { value: 'emergency_police', key: 'filterPolice' },
  { value: 'one_stop_centre', key: 'filterOsc' },
  { value: 'childline', key: 'filterChildline' },
  { value: 'legal_aid', key: 'filterLegal' },
];

export function DirectoryPage() {
  const { t } = useApp();

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  const [searchText, setSearchText] = useState('');
  const [serviceFilter, setServiceFilter] = useState('');
  const [stateFilter, setStateFilter] = useState('');
  const [districtFilter, setDistrictFilter] = useState('');
  const [only24x7, setOnly24x7] = useState(false);
  const [sheetOpen, setSheetOpen] = useState(false);

  const loadDirectory = useCallback(async () => {
    setLoading(true);
    setErrorMsg('');
    try {
      const data = await apiClient.fetchDirectory({
        category: serviceFilter || undefined,
        state: stateFilter.trim() || undefined,
        city_district: districtFilter.trim() || undefined,
        open_24x7: only24x7 || undefined,
        q: searchText.trim() || undefined,
      });
      setItems(Array.isArray(data) ? data : []);
    } catch (err) {
      setErrorMsg(err.message || t.errorGeneric);
    } finally {
      setLoading(false);
    }
  }, [serviceFilter, stateFilter, districtFilter, only24x7, searchText, t.errorGeneric]);

  useEffect(() => {
    const timer = setTimeout(loadDirectory, 180);
    return () => clearTimeout(timer);
  }, [loadDirectory]);

  const resetFilters = () => {
    setSearchText('');
    setServiceFilter('');
    setStateFilter('');
    setDistrictFilter('');
    setOnly24x7(false);
  };

  return (
    <AppShell>
      <div className="step-fade">
        <div style={{ marginBottom: 'var(--s-5)' }}>
          <h1 className="type-page-title">{t.directoryTitle}</h1>
          <p className="type-helper" style={{ marginTop: 'var(--s-2)' }}>
            {t.directorySubtitle}
          </p>
        </div>

        <div className="dir-filter-bar">
          {/* Mobile compact bar */}
          <div className="dir-filter-mobile-trigger">
            <input
              type="search"
              className="sc-input"
              aria-label={t.searchPlaceholder}
              placeholder={t.searchPlaceholder}
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
            />
            <button
              type="button"
              className="btn-secondary"
              onClick={() => setSheetOpen(true)}
            >
              {t.filtersButton}
            </button>
          </div>

          {/* Desktop full filter bar */}
          <div className="dir-filter-desktop">
            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr', gap: 'var(--s-3)' }}>
              <input
                type="search"
                className="sc-input"
                aria-label={t.searchPlaceholder}
                placeholder={t.searchPlaceholder}
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
              />
              <input
                type="text"
                className="sc-input"
                aria-label={t.stateLabel}
                placeholder={t.stateLabel}
                value={stateFilter}
                onChange={(e) => setStateFilter(e.target.value)}
              />
              <input
                type="text"
                className="sc-input"
                aria-label={t.districtLabel}
                placeholder={t.districtLabel}
                value={districtFilter}
                onChange={(e) => setDistrictFilter(e.target.value)}
              />
            </div>

            <div className="filter-pills-row">
              {SERVICE_FILTERS.map((f) => (
                <button
                  key={f.key}
                  type="button"
                  className={`filter-pill ${serviceFilter === f.value ? 'active' : ''}`}
                  aria-pressed={serviceFilter === f.value}
                  onClick={() => setServiceFilter(f.value)}
                >
                  {t[f.key]}
                </button>
              ))}
              <button
                type="button"
                className={`filter-pill ${only24x7 ? 'active' : ''}`}
                aria-pressed={only24x7}
                onClick={() => setOnly24x7((prev) => !prev)}
              >
                {t.filter24x7}
              </button>
            </div>
          </div>
        </div>

        {/* Mobile Filter Bottom Sheet */}
        <Modal open={sheetOpen} title={t.filtersButton} onClose={() => setSheetOpen(false)} bottomSheet>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s-4)' }}>
            <div className="filter-pills-row">
              {SERVICE_FILTERS.map((f) => (
                <button
                  key={f.key}
                  type="button"
                  className={`filter-pill ${serviceFilter === f.value ? 'active' : ''}`}
                  onClick={() => setServiceFilter(f.value)}
                >
                  {t[f.key]}
                </button>
              ))}
              <button
                type="button"
                className={`filter-pill ${only24x7 ? 'active' : ''}`}
                onClick={() => setOnly24x7((prev) => !prev)}
              >
                {t.filter24x7}
              </button>
            </div>

            <input
              type="text"
              className="sc-input"
              placeholder={t.stateLabel}
              value={stateFilter}
              onChange={(e) => setStateFilter(e.target.value)}
            />
            <input
              type="text"
              className="sc-input"
              placeholder={t.districtLabel}
              value={districtFilter}
              onChange={(e) => setDistrictFilter(e.target.value)}
            />

            <div style={{ display: 'flex', gap: 'var(--s-3)', justifyContent: 'space-between' }}>
              <button type="button" className="btn-ghost" onClick={resetFilters}>
                {t.clearFilters}
              </button>
              <button type="button" className="btn-primary" onClick={() => setSheetOpen(false)}>
                {t.applyFilters}
              </button>
            </div>
          </div>
        </Modal>

        {errorMsg && <Alert variant="error">{errorMsg}</Alert>}
        {loading && <Alert variant="info">{t.loadingText}</Alert>}

        {!loading && !errorMsg && items.length === 0 && (
          <EmptyState
            title={t.emptyDirectory}
            actionLabel={t.clearFilters}
            onAction={resetFilters}
          />
        )}

        {!loading && items.length > 0 && (
          <div className={`contacts-grid ${items.length > 1 ? 'two-col' : ''}`}>
            {items.map((org) => (
              <ContactCard key={org.id} org={org} />
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
