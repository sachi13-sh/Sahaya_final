let selectedCategoryId = null;

async function initFinder() {
  const grid = document.getElementById("concernGrid");
  const alertBox = document.getElementById("finderAlert");

  // Pre-fill from logged-in user profile if available
  const session = getAuthSession();
  if (session && session.user) {
    if (session.user.age_group) document.getElementById("ageGroup").value = session.user.age_group;
    if (session.user.city_district) document.getElementById("cityDistrict").value = session.user.city_district;
    if (session.user.state) document.getElementById("stateName").value = session.user.state;
  }

  try {
    const categories = await SahayaAPI.fetchCategories();
    if (categories.length > 0) {
      selectedCategoryId = categories[0].id;
    }

    grid.innerHTML = categories.map((c, idx) => `
      <div class="concern-card ${idx === 0 ? "selected" : ""}" data-id="${c.id}" data-urgency="${c.default_urgency}">
        <span class="concern-icon">${c.icon}</span>
        <div>
          <div class="concern-name">${c.name}</div>
          <small style="font-weight:400; color:#555;">${c.description || ""}</small>
        </div>
      </div>
    `).join("");

    document.querySelectorAll(".concern-card").forEach(card => {
      card.addEventListener("click", () => {
        document.querySelectorAll(".concern-card").forEach(el => el.classList.remove("selected"));
        card.classList.add("selected");
        selectedCategoryId = Number(card.dataset.id);
        const defUrg = card.dataset.urgency;
        const radio = document.querySelector(`input[name="urgency"][value="${defUrg}"]`);
        if (radio) radio.checked = true;
      });
    });
  } catch (err) {
    alertBox.innerHTML = `<div class="alert-msg alert-error">Could not connect to Sahaya Backend API (${err.message}). Make sure uvicorn is running on port 8000.</div>`;
  }

  document.getElementById("guidedForm").addEventListener("submit", function (e) {
    e.preventDefault();
    if (!selectedCategoryId) {
      alertBox.innerHTML = `<div class="alert-msg alert-error">Please select a problem category first.</div>`;
      return;
    }
    const urgency = document.querySelector('input[name="urgency"]:checked').value;
    const age_group = document.getElementById("ageGroup").value;
    const city = document.getElementById("cityDistrict").value.trim();
    const state = document.getElementById("stateName").value.trim();

    const params = new URLSearchParams({
      concern: selectedCategoryId,
      urgency,
      age_group,
      city,
      state
    });
    window.location.href = `results.html?${params.toString()}`;
  });
}

document.addEventListener("DOMContentLoaded", initFinder);
