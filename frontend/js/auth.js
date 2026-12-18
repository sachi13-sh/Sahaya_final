document.addEventListener("DOMContentLoaded", () => {
  const tabLogin = document.getElementById("tabLogin");
  const tabRegister = document.getElementById("tabRegister");
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const alertBox = document.getElementById("authAlert");

  tabLogin.addEventListener("click", () => {
    tabLogin.classList.add("active");
    tabRegister.classList.remove("active");
    loginForm.style.display = "block";
    registerForm.style.display = "none";
    alertBox.innerHTML = "";
  });

  tabRegister.addEventListener("click", () => {
    tabRegister.classList.add("active");
    tabLogin.classList.remove("active");
    registerForm.style.display = "block";
    loginForm.style.display = "none";
    alertBox.innerHTML = "";
  });

  loginForm.addEventListener("submit", async e => {
    e.preventDefault();
    alertBox.innerHTML = "";
    try {
      const data = await SahayaAPI.login(
        document.getElementById("loginEmail").value,
        document.getElementById("loginPassword").value
      );
      sessionStorage.setItem("sahaya_token", data.access_token);
      sessionStorage.setItem("sahaya_user", JSON.stringify(data.user));
      window.location.href = data.user.role === "admin" ? "admin.html" : "finder.html";
    } catch (err) {
      alertBox.innerHTML = `<div class="alert-msg alert-error">${err.message}</div>`;
    }
  });

  registerForm.addEventListener("submit", async e => {
    e.preventDefault();
    alertBox.innerHTML = "";
    try {
      const data = await SahayaAPI.register({
        full_name: document.getElementById("regName").value,
        email: document.getElementById("regEmail").value,
        password: document.getElementById("regPassword").value,
        age_group: document.getElementById("regAge").value,
        city_district: document.getElementById("regCity").value || null,
        state: document.getElementById("regState").value || null
      });
      sessionStorage.setItem("sahaya_token", data.access_token);
      sessionStorage.setItem("sahaya_user", JSON.stringify(data.user));
      window.location.href = "finder.html";
    } catch (err) {
      alertBox.innerHTML = `<div class="alert-msg alert-error">${err.message}</div>`;
    }
  });
});
