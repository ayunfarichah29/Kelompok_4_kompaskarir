window.KompasApp = (() => {
  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") : "";
  }

  async function ensureCsrfToken() {
    let token = getCsrfToken();
    if (!token) {
      const resp = await fetch("/api/csrf", { credentials: "same-origin" });
      if (resp.ok) {
        const data = await resp.json();
        token = data.csrf_token || "";
      }
    }
    return token;
  }

  function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function showAlert(containerId, message, type = "danger") {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!message) {
      el.innerHTML = "";
      return;
    }
    el.innerHTML = `
      <div class="alert alert-${escapeHtml(type)} alert-dismissible fade show" role="alert">
        ${escapeHtml(message)}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Tutup"></button>
      </div>
    `;
  }

  async function apiRequest(url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = { ...(options.headers || {}) };

    if (options.body && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
      headers["X-CSRFToken"] = await ensureCsrfToken();
    }

    const response = await fetch(url, {
      ...options,
      method,
      headers,
      credentials: "same-origin",
    });

    if (response.status === 401 && !url.includes("/api/auth/login")) {
      window.location.href = "/login";
      throw new Error("Sesi berakhir. Silakan login kembali.");
    }

    let payload = {};
    try {
      payload = await response.json();
    } catch (_) {
      payload = {};
    }

    if (!response.ok) {
      throw new Error(payload.error || `Permintaan gagal (${response.status}).`);
    }
    return payload;
  }

  function formatDate(isoStr) {
    if (!isoStr) return "-";
    const d = new Date(isoStr);
    if (Number.isNaN(d.getTime())) return isoStr;
    return d.toLocaleDateString("id-ID", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function bindLogoutButtons() {
    document.querySelectorAll(".js-logout-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await apiRequest("/api/auth/logout", { method: "POST" });
        } finally {
          window.location.href = "/login";
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", bindLogoutButtons);

  return {
    apiRequest,
    showAlert,
    escapeHtml,
    formatDate,
  };
})();
