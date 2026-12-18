async function loadDirectory(filters = {}) {
  const listEl = document.getElementById("directoryList");
  listEl.innerHTML = "<p>Loading verified organisations...</p>";

  try {
    const orgs = await SahayaAPI.fetchDirectory(filters);
    if (orgs.length === 0) {
      listEl.innerHTML = `<div class="banner banner-calm">No verified organisations matched your filter criteria. Try clearing the city or category filter to view national helplines.</div>`;
      return;
    }

    listEl.innerHTML = orgs.map(o => `
      <div class="service-card">
        <div style="flex:1;">
          <h3>${o.name}</h3>
          <span class="badge">${o.category}</span>
          <span class="badge">${o.service_type}</span>
          ${o.open_24x7 ? '<span class="badge badge-green">24x7</span>' : `<span class="badge">${o.operating_hours}</span>`}
          <p style="margin-top:8px; font-size:0.93rem;">${o.description}</p>
          <p style="margin-top:6px; font-size:0.88rem;"><strong>How to access:</strong> ${o.approach_steps}</p>
          <p class="verified">
            Last Verified: ${o.last_verified_date} &nbsp;|&nbsp;
            Location: ${o.is_national ? "Pan-India (National)" : `${o.address || ""} (${o.city_district}, ${o.state})`}
            ${o.official_url ? ` &nbsp;|&nbsp; <a href="${o.official_url}" target="_blank" rel="noopener noreferrer" style="color:var(--purple); font-weight:600;">Website &nearr;</a>` : ""}
          </p>
        </div>
        <a class="call-btn" href="tel:${o.contact_number}">Call ${o.contact_number}</a>
      </div>
    `).join("");
  } catch (err) {
    listEl.innerHTML = `<div class="banner banner-emergency">Failed to load directory: ${err.message}</div>`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  loadDirectory();
  document.getElementById("filterForm").addEventListener("submit", e => {
    e.preventDefault();
    loadDirectory({
      q: document.getElementById("searchQuery").value,
      category: document.getElementById("filterCategory").value,
      city_district: document.getElementById("filterCity").value
    });
  });
});
