document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("loginForm");
  const identifierInput = document.getElementById("identifier");
  const passwordInput = document.getElementById("password");
  const toggleBtn = document.getElementById("togglePassword");
  const submitBtn = document.getElementById("loginSubmitBtn");

  toggleBtn?.addEventListener("click", () => {
    const isHidden = passwordInput.type === "password";
    passwordInput.type = isHidden ? "text" : "password";
    toggleBtn.innerHTML = isHidden ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
  });

  form?.addEventListener("submit", async (e) => {
    e.preventDefault();
    KompasApp.showAlert("loginAlert", "");
    const identifier = identifierInput.value.trim();
    const password = passwordInput.value;

    if (!identifier || !password) {
      KompasApp.showAlert("loginAlert", "Identitas pengguna dan kata sandi wajib diisi.", "warning");
      return;
    }

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Memproses...';

    try {
      const res = await KompasApp.apiRequest("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ identifier, password }),
      });
      if (res.user?.role === "ADMIN") {
        window.location.href = "/admin/dashboard";
      } else {
        window.location.href = "/student/dashboard";
      }
    } catch (err) {
      KompasApp.showAlert("loginAlert", err.message, "danger");
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<i class="bi bi-box-arrow-in-right me-1"></i> MASUK KE SISTEM';
    }
  });
});
