// Sahaya Global Layout, Safe Exit & Session Helpers

function esc(s){return String(s ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}

function getAuthSession() {
  const token = sessionStorage.getItem("sahaya_token");
  const userRaw = sessionStorage.getItem("sahaya_user");
  if (!token || !userRaw) return null;
  try {
    return { token, user: JSON.parse(userRaw) };
  } catch (e) {
    return null;
  }
}

function clearAuthSession() {
  sessionStorage.removeItem("sahaya_token");
  sessionStorage.removeItem("sahaya_user");
}

function renderSharedChrome() {
  const headerPlaceholder = document.getElementById("sharedHeader");
  const footerPlaceholder = document.getElementById("sharedFooter");
  const session = getAuthSession();

  const authLinksHTML = session
    ? `
      <span class="nav-user-badge">${session.user.full_name} (${session.user.role})</span>
      ${session.user.role === "admin" ? '<a href="admin.html">Admin Panel</a>' : ""}
      <button id="logoutBtn" class="nav-btn-outline" type="button">Logout</button>
    `
    : `<a href="login.html">Login / Register</a>`;

    //HEADER LINE
  if (headerPlaceholder) {
    headerPlaceholder.innerHTML = `
      <header class="site-header">
        <div class="emergency-strip">
          Immediate Danger? <a href="tel:112">Call 112</a> &nbsp;|&nbsp; Women Helpline <a href="tel:181">181</a> &nbsp;|&nbsp; Childline <a href="tel:1098">1098</a>
        </div>
        <div class="navbar">
          <a class="logo" href="index.html">Sahaya</a>
          <nav class="nav-links">
            <a href="index.html">Home</a>
            <a href="finder.html">Find Support</a>
            <a href="directory.html">Verified Directory</a>
            ${authLinksHTML}
          </nav>
          <button id="exitBtn" class="exit-btn" type="button">Exit Safely</button>
        </div>
      </header>
    `;
  }

  if (footerPlaceholder) {
    footerPlaceholder.innerHTML = `
      <footer class="site-footer">
        <p>Sahaya does not store sensitive personal narratives and does not directly dispatch emergency services.</p>
        <p>&copy; 2026 Sahaya – Guided Support Navigation System for Women and Girls</p>
      </footer>
    `;
  }

  // Bind Safe Exit on every page
  const exitBtn = document.getElementById("exitBtn");
  if (exitBtn) {
    exitBtn.addEventListener("click", function () {
      sessionStorage.clear();
      localStorage.clear();
      window.location.replace("https://www.google.com");
    });
  }

  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", function () {
      clearAuthSession();
      window.location.href = "index.html";
    });
  }
}

document.addEventListener("DOMContentLoaded", renderSharedChrome);
