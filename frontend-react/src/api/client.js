const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';

const SESSION_KEY = 'Sahaya_session';

export function getStoredSession() {
  try {
    const raw = sessionStorage.getItem(SESSION_KEY) || localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setStoredSession(token, user) {
  const payload = JSON.stringify({ token, user });
  sessionStorage.setItem(SESSION_KEY, payload);
  localStorage.setItem(SESSION_KEY, payload);
}

export function clearStoredSession() {
  sessionStorage.removeItem(SESSION_KEY);
  localStorage.removeItem(SESSION_KEY);
}

function buildHeaders(isJson = true) {
  const headers = {};
  if (isJson) {
    headers['Content-Type'] = 'application/json';
  }
  const session = getStoredSession();
  if (session?.token) {
    headers['Authorization'] = `Bearer ${session.token}`;
}
  return headers;
}

async function parseResponse(res) {
  if (res.status === 401) {
    clearStoredSession();
  }
  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = { detail: text };
  }
  if (!res.ok) {
    const detail = data?.detail;
    const msg = typeof detail === 'string' ? detail : JSON.stringify(detail || `HTTP ${res.status}`);
    throw new Error(msg);
  }
  return data;
}

export const apiClient = {
  async login(email, password) {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify({ email, password }),
    });
    return parseResponse(res);
  },

  async register(payload) {
    const res = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify(payload),
    });
    return parseResponse(res);
  },

  async verifyEmail(email, otpCode) {
    const res = await fetch(`${API_BASE_URL}/auth/verify-email`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify({ email, otp_code: otpCode }),
    });
    return parseResponse(res);
  },

  async resendOtp(email) {
    const res = await fetch(`${API_BASE_URL}/auth/resend-otp`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify({ email }),
    });
    return parseResponse(res);
  },

  async fetchCategories() {
    const res = await fetch(`${API_BASE_URL}/support/categories`, {
      headers: buildHeaders(false),
    });
    return parseResponse(res);
  },

  async fetchDirectory(filters = {}) {
    const params = new URLSearchParams();
    if (filters.category) params.set('category', filters.category);
    if (filters.city_district) params.set('city_district', filters.city_district);
    if (filters.state) params.set('state', filters.state);
    if (filters.q) params.set('q', filters.q);
    if (filters.open_24x7) params.set('open_24x7', 'true');
    const qs = params.toString() ? `?${params.toString()}` : '';
    const res = await fetch(`${API_BASE_URL}/support/directory${qs}`, {
      headers: buildHeaders(false),
    });
    return parseResponse(res);
  },

  async matchSupport(payload) {
    const CATEGORY_ID_MAP = {
      DOMESTIC_VIOLENCE: 1,
      SEXUAL_HARASSMENT_ASSAULT: 2,
      CYBERCRIME_STALKING: 3,
      STALKING_THREATS: 4,
      CHILD_EXPLOITATION: 5,
      LEGAL_RIGHTS_AID: 6,
      EMOTIONAL_TRAUMA_SUPPORT: 7,
    };

    const normalizedPayload = {
      category_id:
        typeof payload.category_id === 'number'
          ? payload.category_id
          : CATEGORY_ID_MAP[payload.problem_category] || 7,
      urgency: payload.urgency || payload.urgency_level || 'P2',
      age_group: payload.age_group || 'adult_26_60',
      city_district: payload.city_district || null,
      state: payload.state || null,
      concern_summary:
        payload.concern_summary ?? payload.ephemeral_situation_text ?? null,
    };

    const session = getStoredSession();
    if (!session?.token) {
      throw new Error('Please sign in and verify your email to access support guidance.');
    }

    const res = await fetch(`${API_BASE_URL}/support/match`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify(normalizedPayload),
    });
    return parseResponse(res);
  },

  async chat(messages, language) {
    const res = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify({ messages, language }),
    });
    return parseResponse(res);
  },

  async adminStats() {
    const res = await fetch(`${API_BASE_URL}/admin/stats`, {
      headers: buildHeaders(false),
    });
    return parseResponse(res);
  },

  async adminListOrganisations() {
    const res = await fetch(`${API_BASE_URL}/admin/organisations`, {
      headers: buildHeaders(false),
    });
    return parseResponse(res);
  },

  async adminCreateOrganisation(payload) {
    const res = await fetch(`${API_BASE_URL}/admin/organisations`, {
      method: 'POST',
      headers: buildHeaders(true),
      body: JSON.stringify(payload),
    });
    return parseResponse(res);
  },

  async adminUpdateOrganisation(id, payload) {
    const res = await fetch(`${API_BASE_URL}/admin/organisations/${id}`, {
      method: 'PUT',
      headers: buildHeaders(true),
      body: JSON.stringify(payload),
    });
    return parseResponse(res);
  },

  async adminDeleteOrganisation(id) {
    const res = await fetch(`${API_BASE_URL}/admin/organisations/${id}`, {
      method: 'DELETE',
      headers: buildHeaders(false),
    });
    return parseResponse(res);
  },
};

export const saveStoredSession = setStoredSession;

