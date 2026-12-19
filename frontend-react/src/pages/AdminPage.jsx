import React, { useEffect, useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { apiClient } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatCard } from '../components/StatCard';
import { DataTable } from '../components/DataTable';
import { Modal } from '../components/Modal';
import { TextField } from '../components/TextField';
import { SelectField } from '../components/SelectField';
import { Checkbox } from '../components/Checkbox';
import { Alert } from '../components/Alert';

const SERVICE_TYPES = [
  { value: 'emergency_police', label: 'Emergency Police' },
  { value: 'women_helpline', label: 'Women Helpline' },
  { value: 'one_stop_centre', label: 'Sakhi One Stop Centre' },
  { value: 'childline', label: 'Childline' },
  { value: 'legal_aid', label: 'Legal Aid (DLSA / NALSA)' },
  { value: 'cyber_cell', label: 'Cyber Crime Cell' },
  { value: 'ngo_shelter', label: 'NGO / Shelter Home' },
  { value: 'medical_hospital', label: 'Medical / Hospital' },
];

const EMPTY_FORM = {
  name: '',
  service_type: 'one_stop_centre',
  phone_number: '',
  helpline_number: '',
  address: '',
  city_district: '',
  state: '',
  operating_hours: '24x7',
  is_24x7: true,
  is_national: false,
  is_verified: true,
  supported_categories: 'DOMESTIC_VIOLENCE,LEGAL_RIGHTS_AID',
  service_tier: 'A',
  how_to_approach: '',
  description: '',
};

export function AdminPage() {
  const { session, showToast } = useApp();
  const navigate = useNavigate();

  const [stats, setStats] = useState(null);
  const [orgs, setOrgs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  const [modalOpen, setModalOpen] = useState(false);
  const [editingOrg, setEditingOrg] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const loadAdminData = useCallback(async () => {
    setLoading(true);
    setErrorMsg('');
    try {
      const [statsRes, orgsRes] = await Promise.all([
        apiClient.adminStats(),
        apiClient.adminListOrganisations(),
      ]);
      setStats(statsRes);
      setOrgs(Array.isArray(orgsRes) ? orgsRes : []);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!session?.user || session.user.role !== 'admin') {
      navigate('/login');
      return;
    }
    loadAdminData();
  }, [session, navigate, loadAdminData]);

  const openCreate = () => {
    setEditingOrg(null);
    setForm(EMPTY_FORM);
    setModalOpen(true);
  };

  const openEdit = (org) => {
    setEditingOrg(org);
    setForm({
      name: org.name || '',
      service_type: org.service_type || 'one_stop_centre',
      phone_number: org.phone_number || '',
      helpline_number: org.helpline_number || '',
      address: org.address || '',
      city_district: org.city_district || '',
      state: org.state || '',
      operating_hours: org.operating_hours || '24x7',
      is_24x7: Boolean(org.is_24x7),
      is_national: Boolean(org.is_national),
      is_verified: Boolean(org.is_verified),
      supported_categories: org.supported_categories || '',
      service_tier: org.service_tier || 'A',
      how_to_approach: org.how_to_approach || '',
      description: org.description || '',
    });
    setModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setErrorMsg('');
    const tierClean = (form.service_tier || '').trim().toUpperCase();
    const payload = {
      ...form,
      service_tier: tierClean,
      phone_number: form.phone_number.trim() || null,
      helpline_number: form.helpline_number.trim() || null,
      address: form.address.trim() || null,
      city_district: form.city_district.trim() || null,
      state: form.state.trim() || null,
      how_to_approach: form.how_to_approach.trim() || null,
      description: form.description.trim() || null,
    };

    try {
      if (editingOrg) {
        await apiClient.adminUpdateOrganisation(editingOrg.id, payload);
        showToast('Organisation updated');
      } else {
        await apiClient.adminCreateOrganisation(payload);
        showToast('Organisation added');
      }
      setModalOpen(false);
      await loadAdminData();
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (org) => {
    if (!window.confirm(`Remove "${org.name}" from the directory?`)) return;
    try {
      await apiClient.adminDeleteOrganisation(org.id);
      showToast('Organisation removed');
      await loadAdminData();
    } catch (err) {
      setErrorMsg(err.message);
    }
  };

  const columns = [
    { key: 'name', label: 'Organisation' },
    { key: 'service_type', label: 'Type' },
    {
      key: 'helpline_number',
      label: 'Number',
      render: (r) => r.helpline_number || r.phone_number || '—',
    },
    {
      key: 'city_district',
      label: 'Location',
      render: (r) => (r.is_national ? 'All India' : [r.city_district, r.state].filter(Boolean).join(', ') || '—'),
    },
    {
      key: 'is_verified',
      label: 'Status',
      render: (r) => (r.is_verified ? 'Verified' : 'Unverified'),
    },
    {
      key: 'actions',
      label: 'Actions',
      sortable: false,
      render: (r) => (
        <div style={{ display: 'flex', gap: 'var(--s-2)' }}>
          <button type="button" className="btn-ghost" onClick={() => openEdit(r)}>
            Edit
          </button>
          <button
            type="button"
            className="btn-ghost"
            style={{ color: 'var(--danger)' }}
            onClick={() => handleDelete(r)}
          >
            Delete
          </button>
        </div>
      ),
    },
  ];

  return (
    <AppShell>
      <div className="step-fade">
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 'var(--s-3)', marginBottom: 'var(--s-5)' }}>
          <div>
            <h1 className="type-page-title">Verified directory administration</h1>
            <p className="type-helper">Manage verified support services and review anonymized system metrics.</p>
          </div>
          <button type="button" className="btn-primary" onClick={openCreate}>
            Add organisation
          </button>
        </div>

        {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

        {stats && (
          <div className="stats-row">
            <StatCard label="Total listings" value={stats.directory?.total_organisations ?? 0} />
            <StatCard label="Verified listings" value={stats.directory?.verified_organisations ?? 0} />
            <StatCard label="24x7 services" value={stats.directory?.active_24x7_services ?? 0} />
            <StatCard label="Anonymized guidance sessions" value={stats.usage_metrics_anonymized?.total_guidance_sessions ?? 0} />
          </div>
        )}

        {loading ? (
          <Alert variant="info">Loading directory records...</Alert>
        ) : (
          <DataTable columns={columns} rows={orgs} />
        )}

        <Modal
          open={modalOpen}
          title={editingOrg ? 'Edit organisation' : 'Add verified organisation'}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={handleSave}>
            <TextField
              id="org-name"
              label="Organisation name"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
          {errorMsg && <Alert variant="error">{errorMsg}</Alert>}
          <TextField
            label="Service tier (A, B, or C only)"
            value={form.service_tier}
            onChange={(e) => setForm({ ...form, service_tier: e.target.value })}
            placeholder="A, B, or C"
            required
          />
            <SelectField
              id="org-type"
              label="Service type"
              value={form.service_type}
              onChange={(e) => setForm({ ...form, service_type: e.target.value })}
              options={SERVICE_TYPES}
            />
            <TextField
              id="org-helpline"
              label="Helpline number"
              value={form.helpline_number}
              onChange={(e) => setForm({ ...form, helpline_number: e.target.value })}
            />
            <TextField
              id="org-phone"
              label="Landline / local phone"
              value={form.phone_number}
              onChange={(e) => setForm({ ...form, phone_number: e.target.value })}
            />
            <TextField
              id="org-state"
              label="State"
              value={form.state}
              onChange={(e) => setForm({ ...form, state: e.target.value })}
            />
            <TextField
              id="org-city"
              label="City or district"
              value={form.city_district}
              onChange={(e) => setForm({ ...form, city_district: e.target.value })}
            />
            <TextField
              id="org-address"
              label="Address"
              value={form.address}
              onChange={(e) => setForm({ ...form, address: e.target.value })}
            />
            <TextField
              id="org-cats"
              label="Supported categories (comma-separated codes)"
              required
              value={form.supported_categories}
              onChange={(e) => setForm({ ...form, supported_categories: e.target.value })}
            />
            <TextField
              id="org-approach"
              label="How to reach it"
              value={form.how_to_approach}
              onChange={(e) => setForm({ ...form, how_to_approach: e.target.value })}
            />
            <Checkbox
              id="org-verified"
              label="Verified service"
              checked={form.is_verified}
              onChange={(e) => setForm({ ...form, is_verified: e.target.checked })}
            />
            <Checkbox
              id="org-24x7"
              label="Open 24x7"
              checked={form.is_24x7}
              onChange={(e) => setForm({ ...form, is_24x7: e.target.checked })}
            />
            <Checkbox
              id="org-national"
              label="National (All India) helpline"
              checked={form.is_national}
              onChange={(e) => setForm({ ...form, is_national: e.target.checked })}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 'var(--s-3)', marginTop: 'var(--s-4)' }}>
              <button type="button" className="btn-ghost" onClick={() => setModalOpen(false)}>
                Cancel
              </button>
              <button type="submit" className="btn-primary" disabled={saving}>
                {saving ? 'Saving...' : 'Save'}
              </button>
            </div>
          </form>
        </Modal>
      </div>
    </AppShell>
  );
}
