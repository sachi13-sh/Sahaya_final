import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getStoredSession, clearStoredSession } from "../api/client";

const API_BASE = (import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/api\/v1\/?$/, "");

export default function AdminDashboardPage() {
  const navigate = useNavigate();
  const session = getStoredSession();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadOverview = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/admin/overview`, {
        headers: session?.token ? { Authorization: `Bearer ${session.token}` } : {},
      });
      const json = await res.json();
      setData(json);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!session || session?.user?.role !== "admin") {
      navigate("/admin/login");
      return;
    }
    loadOverview();
  }, []);

  const handleDeleteUser = async (id, email) => {
    if (!window.confirm(`Remove user record ${email} from sahaya.db?`)) return;
    await fetch(`${API_BASE}/api/admin/users/${id}`, { method: "DELETE" });
    loadOverview();
  };

  const handleLogout = () => {
    clearStoredSession();
    navigate("/admin/login");
  };

  if (loading || !data) {
    return <div style={{ padding: "40px", textAlign: "center" }}>Loading Organization Database & Analytics...</div>;
  }

  const maxCount = Math.max(...(data.category_breakdown.map((c) => c.count)), 1);

  return (
    <div style={{ maxWidth: "1060px", margin: "28px auto", padding: "0 20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px", paddingBottom: "16px", borderBottom: "2px solid #0f172a" }}>
        <div>
          <div style={{ fontSize: "12px", fontWeight: 700, color: "#0369a1", textTransform: "uppercase" }}>
            Verified Organization Workspace
          </div>
          <h1 style={{ margin: "4px 0", fontSize: "24px", color: "#0f172a" }}>{data.organization.name}</h1>
          <div style={{ fontSize: "13px", color: "#475569" }}>
            Signed in as <strong>{session.user.email}</strong> · Database Engine: <strong>{data.organization.database_engine}</strong> (<code>{data.organization.database_file}</code>)
          </div>
        </div>
        <button onClick={handleLogout} style={{ padding: "9px 16px", borderRadius: "8px", border: "1px solid #cbd5e1", background: "#ffffff", fontWeight: 600, cursor: "pointer" }}>
          Sign Out of Admin
        </button>
      </div>

      {/* Summary KPI Row */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: "14px", marginTop: "20px" }}>
        <div style={{ padding: "16px", border: "1px solid #e2e8f0", borderRadius: "10px", background: "#f8fafc" }}>
          <div style={{ fontSize: "12px", color: "#64748b", fontWeight: 600 }}>REGISTERED USERS (DB)</div>
          <div style={{ fontSize: "28px", fontWeight: 700, color: "#0f172a", marginTop: "4px" }}>{data.metrics.total_registered_users}</div>
        </div>
        <div style={{ padding: "16px", border: "1px solid #e2e8f0", borderRadius: "10px", background: "#f8fafc" }}>
          <div style={{ fontSize: "12px", color: "#64748b", fontWeight: 600 }}>VERIFIED ACCOUNTS</div>
          <div style={{ fontSize: "28px", fontWeight: 700, color: "#15803d", marginTop: "4px" }}>{data.metrics.verified_users}</div>
        </div>
        <div style={{ padding: "16px", border: "1px solid #e2e8f0", borderRadius: "10px", background: "#f8fafc" }}>
          <div style={{ fontSize: "12px", color: "#64748b", fontWeight: 600 }}>SUPPORT SESSIONS ANALYZED</div>
          <div style={{ fontSize: "28px", fontWeight: 700, color: "#0369a1", marginTop: "4px" }}>{data.metrics.total_support_sessions}</div>
        </div>
        <div style={{ padding: "16px", border: "1px solid #e2e8f0", borderRadius: "10px", background: "#f8fafc" }}>
          <div style={{ fontSize: "12px", color: "#64748b", fontWeight: 600 }}>ACTIVE SQL TABLES</div>
          <div style={{ fontSize: "14px", fontWeight: 600, color: "#0f172a", marginTop: "10px" }}>{data.organization.tables.join(", ")}</div>
        </div>
      </div>

      {/* Data Analysis Graph */}
      <div style={{ marginTop: "24px", padding: "20px", border: "1px solid #e2e8f0", borderRadius: "10px", background: "#ffffff" }}>
        <h2 style={{ margin: "0 0 6px 0", fontSize: "18px", color: "#0f172a" }}>Platform Data Analysis: Issue Distribution</h2>
        <p style={{ margin: "0 0 18px 0", fontSize: "13px", color: "#64748b" }}>
          Live breakdown of support categories requested across the platform.
        </p>
        {data.category_breakdown.map((item) => {
          const pct = Math.round((item.count / maxCount) * 100);
          return (
            <div key={item.category} style={{ marginBottom: "14px" }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: "13px", fontWeight: 600, marginBottom: "4px" }}>
                <span>{item.category}</span>
                <span>{item.count} cases</span>
              </div>
              <div style={{ width: "100%", height: "14px", background: "#f1f5f9", borderRadius: "999px", overflow: "hidden" }}>
                <div style={{ width: `${pct}%`, height: "100%", background: "#0284c7", borderRadius: "999px" }} />
              </div>
            </div>
          );
        })}
      </div>

      {/* Live SQLite Database Glimpse */}
      <div style={{ marginTop: "24px", padding: "20px", border: "1px solid #e2e8f0", borderRadius: "10px", background: "#ffffff" }}>
        <h2 style={{ margin: "0 0 6px 0", fontSize: "18px", color: "#0f172a" }}>Live SQLite Database Glimpse (users table)</h2>
        <p style={{ margin: "0 0 14px 0", fontSize: "13px", color: "#64748b" }}>
          Direct view of <code>backend/sahaya.db</code>. Every registration updates this table immediately.
        </p>
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
            <thead>
              <tr style={{ background: "#f8fafc", borderBottom: "2px solid #e2e8f0", textAlign: "left" }}>
                <th style={{ padding: "10px" }}>ID</th>
                <th style={{ padding: "10px" }}>Email ID</th>
                <th style={{ padding: "10px" }}>Role</th>
                <th style={{ padding: "10px" }}>Verified</th>
                <th style={{ padding: "10px" }}>Created At</th>
                <th style={{ padding: "10px" }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {data.users.map((u) => (
                <tr key={u.id} style={{ borderBottom: "1px solid #f1f5f9" }}>
                  <td style={{ padding: "10px" }}>{u.id}</td>
                  <td style={{ padding: "10px", fontWeight: 600 }}>{u.email}</td>
                  <td style={{ padding: "10px" }}>{u.role}</td>
                  <td style={{ padding: "10px" }}>{u.is_verified ? "Yes" : "Pending"}</td>
                  <td style={{ padding: "10px" }}>{u.created_at}</td>
                  <td style={{ padding: "10px" }}>
                    {u.role !== "admin" ? (
                      <button
                        onClick={() => handleDeleteUser(u.id, u.email)}
                        style={{ padding: "4px 10px", borderRadius: "6px", border: "1px solid #fecaca", background: "#fef2f2", color: "#991b1b", cursor: "pointer", fontSize: "12px" }}
                      >
                        Delete Row
                      </button>
                    ) : (
                      <span style={{ color: "#64748b", fontSize: "12px" }}>Protected</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
