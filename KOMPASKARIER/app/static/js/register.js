document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("registerForm");
  const submitBtn = document.getElementById("registerSubmitBtn");

  form?.addEventListener("submit", async (event) => {
    event.preventDefault();
    KompasApp.showAlert("registerAlert", "");

    const password = document.getElementById("registerPassword").value;
    const passwordConfirm = document.getElementById("registerPasswordConfirm").value;
    if (password !== passwordConfirm) {
      KompasApp.showAlert("registerAlert", "Konfirmasi kata sandi tidak sama.", "warning");
      return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = "MEMBUAT AKUN...";
    try {
      await KompasApp.apiRequest("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          nim: document.getElementById("registerNim").value.trim(),
          full_name: document.getElementById("registerName").value.trim(),
          email: document.getElementById("registerEmail").value.trim(),
          study_program: document.getElementById("registerProgram").value.trim(),
          semester: Number(document.getElementById("registerSemester").value),
          password,
        }),
      });
      window.location.href = "/student/dashboard";
    } catch (error) {
      KompasApp.showAlert("registerAlert", error.message, "danger");
      submitBtn.disabled = false;
      submitBtn.textContent = "BUAT AKUN";
    }
  });
});
