async function showResults() {
  const params = new URLSearchParams(window.location.search);
  const concernId = Number(params.get("concern")) || 1;
  const urgency = params.get("urgency") || "P1";
  const ageGroup = params.get("age_group") || "adult_26_60";
  const city = params.get("city") || "";
  const state = params.get("state") || "";

  const titleEl = document.getElementById("resultTitle");
  const metaEl = document.getElementById("resultMeta");
  const bannerEl = document.getElementById("banner");
  const stepsEl = document.getElementById("stepsList");
  const serviceEl = document.getElementById("serviceList");
  const privacyEl = document.getElementById("privacyNotice");

  try {
    const data = await SahayaAPI.matchSupport({
      category_id: concernId,
      urgency,
      age_group: ageGroup,
      city_district: city || null,
      state: state || null
    });

    titleEl.textContent = `${data.category.icon} ${data.category.name}`;
    metaEl.textContent = `Urgency: ${data.urgency} | Location Filter: ${data.location_applied} | Matched in ${data.response_time_ms} ms`;

    if (data.emergency_alert.is_emergency) {
      bannerEl.innerHTML = `
        <div class="banner banner-emergency">
          <strong>${data.emergency_alert.headline}</strong>
          <a href="tel:${data.emergency_alert.primary_helpline}">Call ${data.emergency_alert.primary_helpline} Now</a>
          <p style="font-size:0.85rem; margin-top:6px;">${data.emergency_alert.disclaimer}</p>
        </div>`;
    } else {
      bannerEl.innerHTML = `
        <div class="banner banner-calm">
          <strong>${data.emergency_alert.headline}</strong>
          <p style="font-size:0.85rem; margin-top:6px;">${data.emergency_alert.disclaimer}</p>
        </div>`;
    }

    stepsEl.innerHTML = data.actionable_steps.map(step => `<li>${step}</li>`).join("");

    serviceEl.innerHTML = data.recommended_services.map(s => `
      <div class="service-card">
        <div style="flex:1;">
          <h3>${s.name}</h3>
          <span class="badge">${s.category}</span>
          <span class="badge">${s.service_type}</span>
          ${s.open_24x7 ? '<span class="badge badge-green">24x7 Available</span>' : `<span class="badge">${s.operating_hours}</span>`}
          <p style="margin-top:10px; font-size:0.93rem;"><strong>Why recommended:</strong> ${s.relevance_reason}</p>
          <p style="margin-top:6px; font-size:0.9rem;"><strong>How to approach:</strong> ${s.approach_steps}</p>
          ${s.address ? `<p style="margin-top:6px; font-size:0.86rem; color:#444;"><strong>Address:</strong> ${s.address}</p>` : ""}
          <p class="verified">
            Verified: ${s.last_verified_date} &nbsp;|&nbsp;
            Coverage: ${s.is_national ? "All India (National)" : `${s.city_district || ""}, ${s.state || ""}`}
            ${s.official_url ? ` &nbsp;|&nbsp; <a href="${s.official_url}" target="_blank" rel="noopener noreferrer" style="color:var(--purple); font-weight:600;">Official Portal &nearr;</a>` : ""}
          </p>
        </div>
        <a class="call-btn" href="tel:${s.contact_number}">Call ${s.contact_number}</a>
      </div>
    `).join("");

    privacyEl.textContent = `Privacy Guarantee: ${data.privacy_notice}`;
  } catch (err) {
    titleEl.textContent = "Unable to Load Recommendations";
    bannerEl.innerHTML = `<div class="banner banner-emergency">${err.message}. Please ensure the backend server is running at http://127.0.0.1:8000.</div>`;
  }
}

document.addEventListener("DOMContentLoaded", showResults);
