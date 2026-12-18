import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { saveStoredSession } from "../api/client";

const API_BASE = (import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/api\/v1\/?$/, "");

export default function AdminLoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAdminSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/admin/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(
          data.detail ||
            "Access Denied: You are not allowed. You are not trusted by this organization."
        );
        setLoading(false);
        return;
      }
      saveStoredSession(data.access_token, data.user);
      window.location.assign("/admin");
    } catch (err) {
      setError("Unable to reach organization verification server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: "460px", margin: "48px auto", padding: "28px", border: "1px solid #e2e8f0", borderRadius: "12px", background: "#ffffff" }}>
      <div style={{ fontSize: "12px", fontWeight: 700, letterSpacing: "0.08em", color: "#991b1b", textTransform: "uppercase", marginBottom: "6px" }}>
        Restricted Organization Portal
      </div>
      <h1 style={{ fontSize: "24px", margin: "0 0 8px 0", color: "#0f172a" }}>Admin Sign In</h1>
      <p style={{ fontSize: "14px", color: "#475569", marginBottom: "20px" }}>
        Only authorized organization administrators with verified credentials may access database records and analytics.
      </p>

      {error && (
        <div role="alert" style={{ padding: "12px 14px", marginBottom: "16px", borderRadius: "8px", background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b", fontSize: "14px", fontWeight: 600 }}>
          {error}
        </div>
      )}

      <form onSubmit={handleAdminSubmit}>
        <label style={{ display: "block", fontSize: "13px", fontWeight: 600, marginBottom: "6px", color: "#1e293b" }}>
          Organization Admin Email
        </label>
        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="admin@sheconnect.org"
          style={{ width: "100%", padding: "10px 12px", marginBottom: "14px", borderRadius: "8px", border: "1px solid #cbd5e1", fontSize: "14px" }}
        />

        <label style={{ display: "block", fontSize: "13px", fontWeight: 600, marginBottom: "6px", color: "#1e293b" }}>
          Admin Password
        </label>
        <input
          type="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Enter organization password"
          style={{ width: "100%", padding: "10px 12px", marginBottom: "18px", borderRadius: "8px", border: "1px solid #cbd5e1", fontSize: "14px" }}
        />

        <button
          type="submit"
          disabled={loading}
          style={{ width: "100%", padding: "11px", borderRadius: "8px", border: "none", background: "#0f172a", color: "#ffffff", fontWeight: 600, fontSize: "15px", cursor: "pointer" }}
        >
          {loading ? "Verifying Trust Credentials..." : "Enter Organization Dashboard"}
        </button>
      </form>

      <div style={{ marginTop: "18px", paddingTop: "14px", borderTop: "1px solid #f1f5f9", display: "flex", justifyContent: "space-between", fontSize: "13px" }}>
        <Link to="/login" style={{ color: "#2563eb", textDecoration: "none" }}>← Member Sign In / Register</Link>
        <Link to="/" style={{ color: "#64748b", textDecoration: "none" }}>Home</Link>
      </div>
    </div>
  );
}
