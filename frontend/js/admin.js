let cachedOrgs = [];

function resetOrgForm() {
  document.getElementById("editOrgId").value = "";
  document.getElementById("formHeading").textContent = "Add New Support Organisation";
  document.getElementById("orgForm").reset();
  document.getElementById("orgVerifiedDate").value = new Date().toISOString().split("T")[0];
  document.getElementById("orgOpen24x7").checked = true;
}

async function refreshAdminDashboard() {
  const alertBox = document.getElementById("adminAlert");
  try {
    const [stats, orgs] = await Promise.all([
      SahayaAPI.adminStats(),
      SahayaAPI.adminListOrganisations()
    ]);
    cachedOrgs = orgs;

    document.getElementById("statsGrid").innerHTML = `
      <div class="stat-box">
        <div class="stat-num">${stats.directory.verified_organisations}</div>
        <div class="stat-label">Verified Organisations</div>
      </div>
      <div class="stat-box">
        <div class="stat-num">${stats.directory.pending_or_archived}</div>
        <div class="stat-label">Pending / Archived</div>
      </div>
      <div class="stat-box">
        <div class="stat-num">${stats.engine.active_matching_rules}</div>
        <div class="stat-label">Active Matching Rules</div>
      </div>
      <div class="stat-box">
        <div class="stat-num">${stats.usage_metrics_anonymized.total_guidance_sessions}</div>
        <div class="stat-label">Anonymized Guidance Sessions</div>
      </div>
    `;

    document.getElementById("adminOrgTableBody").innerHTML = orgs.map(o => `
      <tr>
        <td><strong>${o.name}</strong></td>
        <td>${o.category}</td>
        <td>${o.contact_number}</td>
        <td>${o.is_national ? "National" : `${o.city_district || ""}, ${o.state || ""}`}</td>
        <td><span class="badge ${o.verification_status === "verified" ? "badge-green" : ""}">${o.verification_status}</span></td>
        <td>${o.last_verified_date}</td>
        <td>
          <button type="button" class="btn-sm btn-edit" onclick="editOrg(${o.id})">Edit</button>
          <button type="button" class="btn-sm btn-del" onclick="deleteOrg(${o.id})">Delete</button>
        </td>
      </tr>
    `).join("");
  } catch (err) {
    alertBox.innerHTML = `<div class="alert-msg alert-error">${err.message}. Please log in with an Administrator account.</div>`;
  }
}

window.editOrg = function (id) {
  const org = cachedOrgs.find(o => o.id === id);
  if (!org) return;
  document.getElementById("editOrgId").value = org.id;
  document.getElementById("formHeading").textContent = `Edit Organisation: ${org.name}`;
  document.getElementById("orgName").value = org.name;
  document.getElementById("orgCategory").value = org.category;
  document.getElementById("orgServiceType").value = org.service_type;
  document.getElementById("orgContact").value = org.contact_number;
  document.getElementById("orgCity").value = org.city_district || "";
  document.getElementById("orgState").value = org.state || "";
  document.getElementById("orgHours").value = org.operating_hours;
  document.getElementById("orgStatus").value = org.verification_status;
  document.getElementById("orgVerifiedDate").value = org.last_verified_date;
  document.getElementById("orgUrl").value = org.official_url || "";
  document.getElementById("orgAddress").value = org.address || "";
  document.getElementById("orgDescription").value = org.description;
  document.getElementById("orgSteps").value = org.approach_steps;
  document.getElementById("orgIsNational").checked = org.is_national;
  document.getElementById("orgOpen24x7").checked = org.open_24x7;
  window.scrollTo({ top: 0, behavior: "smooth" });
};

window.deleteOrg = async function (id) {
  if (!confirm("Delete this support organisation record permanently?")) return;
  const alertBox = document.getElementById("adminAlert");
  try {
    await SahayaAPI.adminDeleteOrganisation(id);
    alertBox.innerHTML = `<div class="alert-msg alert-success">Organisation deleted and matching cache refreshed.</div>`;
    refreshAdminDashboard();
  } catch (err) {
    alertBox.innerHTML = `<div class="alert-msg alert-error">${err.message}</div>`;
  }
};

document.addEventListener("DOMContentLoaded", () => {
  const session = getAuthSession();
  if (!session || session.user.role !== "admin") {
    window.location.href = "login.html";
    return;
  }

  resetOrgForm();
  refreshAdminDashboard();

  document.getElementById("resetFormBtn").addEventListener("click", resetOrgForm);

  document.getElementById("orgForm").addEventListener("submit", async e => {
    e.preventDefault();
    const alertBox = document.getElementById("adminAlert");
    const editId = document.getElementById("editOrgId").value;

    const payload = {
      name: document.getElementById("orgName").value.trim(),
      category: document.getElementById("orgCategory").value,
      service_type: document.getElementById("orgServiceType").value.trim(),
      contact_number: document.getElementById("orgContact").value.trim(),
      city_district: document.getElementById("orgCity").value.trim() || null,
      state: document.getElementById("orgState").value.trim() || null,
      operating_hours: document.getElementById("orgHours").value.trim() || "24x7",
      verification_status: document.getElementById("orgStatus").value,
      last_verified_date: document.getElementById("orgVerifiedDate").value,
      official_url: document.getElementById("orgUrl").value.trim() || null,
      address: document.getElementById("orgAddress").value.trim() || null,
      description: document.getElementById("orgDescription").value.trim(),
      approach_steps: document.getElementById("orgSteps").value.trim(),
      is_national: document.getElementById("orgIsNational").checked,
      open_24x7: document.getElementById("orgOpen24x7").checked
    };

    try {
      if (editId) {
        await SahayaAPI.adminUpdateOrganisation(Number(editId), payload);
        alertBox.innerHTML = `<div class="alert-msg alert-success">Organisation updated successfully.</div>`;
      } else {
        await SahayaAPI.adminCreateOrganisation(payload);
        alertBox.innerHTML = `<div class="alert-msg alert-success">New support organisation added to directory.</div>`;
      }
      resetOrgForm();
      refreshAdminDashboard();
    } catch (err) {
      alertBox.innerHTML = `<div class="alert-msg alert-error">${err.message}</div>`;
    }
  });
});
