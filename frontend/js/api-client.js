const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

const SahayaAPI = {
  getHeaders(includeJson = true) {
    const headers = {};
    if (includeJson) headers["Content-Type"] = "application/json";
    const token = sessionStorage.getItem("sahaya_token");
    if (token) headers["Authorization"] = `Bearer ${token}`;
    return headers;
  },

  async handleResponse(res) {
    if (res.status === 204) return null;
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const msg = Array.isArray(data.detail)
        ? data.detail.map(d => d.msg).join(", ")
        : (data.detail || "Request failed");
      throw new Error(msg);
    }
    return data;
  },

  // --- Auth ---
  async register(payload) {
    const res = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: this.getHeaders(true),
      body: JSON.stringify(payload)
    });
    return this.handleResponse(res);
  },

  async login(email, password) {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: this.getHeaders(true),
      body: JSON.stringify({ email, password })
    });
    return this.handleResponse(res);
  },

  // --- Guided Support & Directory ---
  async fetchCategories() {
    const res = await fetch(`${API_BASE_URL}/support/categories`, {
      headers: this.getHeaders(false)
    });
    return this.handleResponse(res);
  },

  async fetchDirectory(filters = {}) {
    const params = new URLSearchParams();
    if (filters.category) params.set("category", filters.category);
    if (filters.city_district) params.set("city_district", filters.city_district);
    if (filters.q) params.set("q", filters.q);
    if (filters.open_24x7) params.set("open_24x7", "true");
    const qs = params.toString() ? `?${params.toString()}` : "";
    const res = await fetch(`${API_BASE_URL}/support/directory${qs}`, {
      headers: this.getHeaders(false)
    });
    return this.handleResponse(res);
  },

  async matchSupport(payload) {
    const token = sessionStorage.getItem("sahaya_token");
    if (token) {
      const res = await fetch(`${API_BASE_URL}/support/match`, {
        method: "POST", headers: this.getHeaders(true), body: JSON.stringify(payload)
      });
      if (res.status !== 401) return this.handleResponse(res);
      sessionStorage.removeItem("sahaya_token");   // expired: continue as guest
      sessionStorage.removeItem("sahaya_user");
    }
    const guest = await fetch(`${API_BASE_URL}/support/match/guest`, {
      method: "POST", headers: this.getHeaders(true), body: JSON.stringify(payload)
    });
    return this.handleResponse(guest);
  },

  // --- Admin CRUD ---
  async adminStats() {
    const res = await fetch(`${API_BASE_URL}/admin/stats`, {
      headers: this.getHeaders(false)
    });
    return this.handleResponse(res);
  },

  async adminListOrganisations() {
    const res = await fetch(`${API_BASE_URL}/admin/organisations`, {
      headers: this.getHeaders(false)
    });
    return this.handleResponse(res);
  },

  async adminCreateOrganisation(payload) {
    const res = await fetch(`${API_BASE_URL}/admin/organisations`, {
      method: "POST",
      headers: this.getHeaders(true),
      body: JSON.stringify(payload)
    });
    return this.handleResponse(res);
  },

  async adminUpdateOrganisation(id, payload) {
    const res = await fetch(`${API_BASE_URL}/admin/organisations/${id}`, {
      method: "PUT",
      headers: this.getHeaders(true),
      body: JSON.stringify(payload)
    });
    return this.handleResponse(res);
  },

  async adminDeleteOrganisation(id) {
    const res = await fetch(`${API_BASE_URL}/admin/organisations/${id}`, {
      method: "DELETE",
      headers: this.getHeaders(false)
    });
    return this.handleResponse(res);
  }
};
