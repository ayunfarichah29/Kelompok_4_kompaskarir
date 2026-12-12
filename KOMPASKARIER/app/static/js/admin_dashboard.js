document.addEventListener("DOMContentLoaded", async () => {
  const esc = KompasApp.escapeHtml;

  let competencies = [];
  let careers = [];
  let courses = [];
  let selectedCareerId = null;
  let matrixRows = [];

  bindNavigationSync();
  await loadAllMasterData();

  function bindNavigationSync() {
    document.querySelectorAll(".js-admin-nav").forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();
        const target = link.dataset.bsTarget;
        const tabBtn = document.querySelector(`#adminTabs button[data-bs-target="${target}"]`);
        if (tabBtn) {
          bootstrap.Tab.getOrCreateInstance(tabBtn).show();
        }
        document.querySelectorAll(".js-admin-nav").forEach((l) => {
          l.classList.toggle("active", l.dataset.bsTarget === target);
        });
      });
    });

    document.querySelectorAll('#adminTabs button[data-bs-toggle="pill"]').forEach((btn) => {
      btn.addEventListener("shown.bs.tab", () => {
        const target = btn.dataset.bsTarget;
        document.querySelectorAll(".js-admin-nav").forEach((l) => {
          l.classList.toggle("active", l.dataset.bsTarget === target);
        });
      });
    });
  }

  async function loadAllMasterData() {
    try {
      const [comps, cars, users, crs, maps, qs, ress] = await Promise.all([
        KompasApp.apiRequest("/api/admin/competencies"),
        KompasApp.apiRequest("/api/admin/careers"),
        KompasApp.apiRequest("/api/admin/users"),
        KompasApp.apiRequest("/api/admin/courses"),
        KompasApp.apiRequest("/api/admin/course-mappings"),
        KompasApp.apiRequest("/api/admin/assessment-questions"),
        KompasApp.apiRequest("/api/admin/learning-resources"),
      ]);
      competencies = comps || [];
      careers = cars || [];
      courses = crs || [];

      renderCompetencyDropdowns();
      renderCareerPills();
      renderUsers(users || []);
      renderCourseDropdowns();
      renderMappings(maps || []);
      renderQuestions(qs || []);
      renderResources(ress || []);

      if (careers.length && !selectedCareerId) {
        await selectCareer(careers[0].id);
      } else if (selectedCareerId) {
        await selectCareer(selectedCareerId);
      }
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  }

  function renderCompetencyDropdowns() {
    const opts = competencies.length
      ? competencies.map((c) => `<option value="${c.id}">${esc(c.code)} - ${esc(c.name)} (${esc(c.category)})</option>`).join("")
      : '<option value="">Belum ada kompetensi</option>';

    document.getElementById("mapCompId").innerHTML = opts;
    document.getElementById("qCompId").innerHTML = opts;

    const cbContainer = document.getElementById("resCompCheckboxes");
    cbContainer.innerHTML = competencies.length
      ? competencies.map((c) => `
          <div class="form-check">
            <input class="form-check-input js-res-comp" type="checkbox" value="${c.id}" id="resComp_${c.id}">
            <label class="form-check-label small" for="resComp_${c.id}">${esc(c.name)}</label>
          </div>
        `).join("")
      : '<span class="small text-muted">Tambahkan kompetensi terlebih dahulu.</span>';
  }

  function renderCourseDropdowns() {
    document.getElementById("mapCourseId").innerHTML = courses.length
      ? courses.map((c) => `<option value="${c.id}">${esc(c.code)} - ${esc(c.name)}</option>`).join("")
      : '<option value="">Belum ada mata kuliah</option>';
  }

  function renderCareerPills() {
    const bar = document.getElementById("careerSelectorBar");
    if (!careers.length) {
      bar.innerHTML = '<span class="text-muted small">Belum ada profesi. Tambahkan profesi di atas.</span>';
      return;
    }
    bar.innerHTML = careers.map((c, idx) => `
      <button
        type="button"
        class="btn btn-sm ${selectedCareerId === c.id ? "btn-dark" : "btn-outline-secondary"} js-career-pill"
        data-id="${c.id}"
      >
        ${idx + 1}. ${esc(c.name)}
      </button>
    `).join("");

    bar.querySelectorAll(".js-career-pill").forEach((btn) => {
      btn.addEventListener("click", () => selectCareer(Number(btn.dataset.id)));
    });
  }

  async function selectCareer(careerId) {
    selectedCareerId = careerId;
    renderCareerPills();
    const rows = await KompasApp.apiRequest(`/api/admin/career-matrix?career_id=${careerId}`);
    matrixRows = (rows || []).map((r) => ({
      competency_id: r.competency_id,
      target_score: r.target_score,
      weight: r.weight,
    }));
    renderMatrixTable();
  }

  function renderMatrixTable() {
    const tbody = document.getElementById("matrixTableBody");
    const saveBtn = document.getElementById("saveMatrixBtn");
    if (!selectedCareerId) {
      tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted py-4">Pilih profesi terlebih dahulu.</td></tr>';
      saveBtn.disabled = true;
      return;
    }
    if (!matrixRows.length) {
      tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted py-4">Belum ada indikator pada profesi ini. Klik "Tambah Baris Indikator".</td></tr>';
      updateWeightBanner();
      return;
    }

    tbody.innerHTML = matrixRows.map((row, idx) => `
      <tr>
        <td>
          <select class="form-select form-select-sm js-matrix-comp" data-idx="${idx}">
            ${competencies.map((c) => `
              <option value="${c.id}" ${c.id === row.competency_id ? "selected" : ""}>
                ${esc(c.name)} (${esc(c.category)})
              </option>
            `).join("")}
          </select>
        </td>
        <td>
          <input type="number" class="form-control form-control-sm js-matrix-target" data-idx="${idx}" min="0" max="100" step="1" value="${row.target_score}">
        </td>
        <td>
          <input type="number" class="form-control form-control-sm js-matrix-weight" data-idx="${idx}" min="0.01" max="1" step="0.01" value="${row.weight}">
        </td>
        <td class="text-end">
          <button type="button" class="btn btn-sm btn-outline-danger js-matrix-remove" data-idx="${idx}">
            <i class="bi bi-x-lg"></i>
          </button>
        </td>
      </tr>
    `).join("");

    tbody.querySelectorAll(".js-matrix-comp").forEach((sel) => {
      sel.addEventListener("change", () => {
        matrixRows[Number(sel.dataset.idx)].competency_id = Number(sel.value);
      });
    });
    tbody.querySelectorAll(".js-matrix-target").forEach((inp) => {
      inp.addEventListener("input", () => {
        matrixRows[Number(inp.dataset.idx)].target_score = Number(inp.value);
        updateWeightBanner();
      });
    });
    tbody.querySelectorAll(".js-matrix-weight").forEach((inp) => {
      inp.addEventListener("input", () => {
        matrixRows[Number(inp.dataset.idx)].weight = Number(inp.value);
        updateWeightBanner();
      });
    });
    tbody.querySelectorAll(".js-matrix-remove").forEach((btn) => {
      btn.addEventListener("click", () => {
        matrixRows.splice(Number(btn.dataset.idx), 1);
        renderMatrixTable();
      });
    });

    updateWeightBanner();
  }

  function updateWeightBanner() {
    const banner = document.getElementById("weightValidationBanner");
    const saveBtn = document.getElementById("saveMatrixBtn");
    const total = matrixRows.reduce((acc, r) => acc + (Number(r.weight) || 0), 0);
    const validTargets = matrixRows.every((r) => r.target_score >= 0 && r.target_score <= 100 && r.weight > 0 && r.weight <= 1);
    const isExactOne = matrixRows.length > 0 && Math.abs(total - 1.0) <= 1e-6 && validTargets;

    if (isExactOne) {
      banner.className = "alert alert-success py-2 px-3 small fw-semibold mb-3";
      banner.textContent = `Validasi Sistem: Total Bobot Indikator = ${total.toFixed(2)} (100% VALID)`;
      saveBtn.disabled = false;
    } else {
      banner.className = "alert alert-warning py-2 px-3 small fw-semibold mb-3";
      banner.textContent = `Total Bobot Indikator saat ini = ${total.toFixed(2)} (${(total * 100).toFixed(0)}%). Total bobot wajib tepat 1.00 (100%) dan target 0–100.`;
      saveBtn.disabled = matrixRows.length === 0;
    }
  }

  document.getElementById("addMatrixRowBtn")?.addEventListener("click", () => {
    if (!competencies.length) {
      KompasApp.showAlert("adminAlert", "Tambahkan indikator kompetensi terlebih dahulu.", "warning");
      return;
    }
    const used = new Set(matrixRows.map((r) => r.competency_id));
    const nextComp = competencies.find((c) => !used.has(c.id)) || competencies[0];
    matrixRows.push({ competency_id: nextComp.id, target_score: 80, weight: 0.25 });
    renderMatrixTable();
  });

  document.getElementById("saveMatrixBtn")?.addEventListener("click", async () => {
    KompasApp.showAlert("adminAlert", "");
    try {
      const res = await KompasApp.apiRequest("/api/admin/career-matrix/batch", {
        method: "POST",
        body: JSON.stringify({ career_id: selectedCareerId, items: matrixRows }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  // Form bindings
  document.getElementById("competencyForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await KompasApp.apiRequest("/api/admin/competencies", {
        method: "POST",
        body: JSON.stringify({
          code: document.getElementById("compCode").value.trim(),
          name: document.getElementById("compName").value.trim(),
          category: document.getElementById("compCategory").value,
          description: document.getElementById("compDesc").value.trim(),
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      e.target.reset();
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  document.getElementById("careerForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await KompasApp.apiRequest("/api/admin/careers", {
        method: "POST",
        body: JSON.stringify({
          name: document.getElementById("careerName").value.trim(),
          description: document.getElementById("careerDesc").value.trim(),
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      e.target.reset();
      selectedCareerId = res.id;
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  document.getElementById("userForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await KompasApp.apiRequest("/api/admin/users", {
        method: "POST",
        body: JSON.stringify({
          identifier: document.getElementById("userIdentifier").value.trim(),
          email: document.getElementById("userEmail").value.trim(),
          role: document.getElementById("userRole").value,
          password: document.getElementById("userPassword").value,
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      e.target.reset();
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  document.getElementById("courseForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await KompasApp.apiRequest("/api/admin/courses", {
        method: "POST",
        body: JSON.stringify({
          code: document.getElementById("courseCode").value.trim(),
          name: document.getElementById("courseName").value.trim(),
          credits: Number(document.getElementById("courseCredits").value),
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      e.target.reset();
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  document.getElementById("courseMappingForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await KompasApp.apiRequest("/api/admin/course-mappings", {
        method: "POST",
        body: JSON.stringify({
          course_id: Number(document.getElementById("mapCourseId").value),
          competency_id: Number(document.getElementById("mapCompId").value),
          relevance_weight: Number(document.getElementById("mapWeight").value),
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  document.getElementById("questionForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await KompasApp.apiRequest("/api/admin/assessment-questions", {
        method: "POST",
        body: JSON.stringify({
          competency_id: Number(document.getElementById("qCompId").value),
          question_code: document.getElementById("qCode").value.trim(),
          version_no: Number(document.getElementById("qVersion").value),
          statement: document.getElementById("qStatement").value.trim(),
          is_reverse_scored: document.getElementById("qReverse").checked,
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      e.target.reset();
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  document.getElementById("resourceForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const compIds = Array.from(document.querySelectorAll(".js-res-comp:checked")).map((cb) => Number(cb.value));
    try {
      const res = await KompasApp.apiRequest("/api/admin/learning-resources", {
        method: "POST",
        body: JSON.stringify({
          title: document.getElementById("resTitle").value.trim(),
          activity_type: document.getElementById("resType").value.trim(),
          provider: document.getElementById("resProvider").value.trim(),
          url: document.getElementById("resUrl").value.trim(),
          description: document.getElementById("resDesc").value.trim(),
          competency_ids: compIds,
        }),
      });
      KompasApp.showAlert("adminAlert", res.message, "success");
      e.target.reset();
      await loadAllMasterData();
    } catch (err) {
      KompasApp.showAlert("adminAlert", err.message, "danger");
    }
  });

  function renderUsers(users) {
    const tbody = document.getElementById("usersTableBody");
    tbody.innerHTML = users.length ? users.map((u) => `
      <tr>
        <td class="fw-semibold">${esc(u.identifier)}</td>
        <td>${esc(u.email)}</td>
        <td><span class="badge text-bg-light border">${esc(u.role)}</span></td>
        <td><span class="badge ${u.is_active ? "text-bg-success" : "text-bg-secondary"}">${u.is_active ? "Aktif" : "Nonaktif"}</span></td>
        <td class="text-end">
          <button type="button" class="btn btn-sm btn-outline-secondary js-toggle-user" data-id="${u.id}">
            ${u.is_active ? "Nonaktifkan" : "Aktifkan"}
          </button>
        </td>
      </tr>
    `).join("") : '<tr><td colspan="5" class="text-center text-muted py-3">Belum ada akun.</td></tr>';

    tbody.querySelectorAll(".js-toggle-user").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await KompasApp.apiRequest(`/api/admin/users/${btn.dataset.id}/toggle`, { method: "PATCH" });
          await loadAllMasterData();
        } catch (err) {
          KompasApp.showAlert("adminAlert", err.message, "danger");
        }
      });
    });
  }

  function renderMappings(maps) {
    const tbody = document.getElementById("mappingsTableBody");
    tbody.innerHTML = maps.length ? maps.map((m) => `
      <tr>
        <td>${esc(m.course_code)} - ${esc(m.course_name)}</td>
        <td>${esc(m.competency_name)}</td>
        <td class="text-end fw-semibold">${Number(m.relevance_weight).toFixed(2)}</td>
      </tr>
    `).join("") : '<tr><td colspan="3" class="text-center text-muted py-3">Belum ada pemetaan.</td></tr>';
  }

  function renderQuestions(qs) {
    const tbody = document.getElementById("questionsTableBody");
    tbody.innerHTML = qs.length ? qs.map((q) => `
      <tr>
        <td class="fw-semibold">${esc(q.question_code)} <span class="text-muted small">v${q.version_no}</span></td>
        <td>${esc(q.competency_name)}</td>
        <td class="small">${esc(q.statement)}</td>
        <td>${q.is_reverse_scored ? '<span class="badge text-bg-warning">Reverse</span>' : '<span class="badge text-bg-light border">Normal</span>'}</td>
        <td><span class="badge ${q.is_active ? "text-bg-success" : "text-bg-secondary"}">${q.is_active ? "Aktif" : "Nonaktif"}</span></td>
        <td class="text-end">
          <button type="button" class="btn btn-sm btn-outline-secondary js-toggle-q" data-id="${q.id}">
            ${q.is_active ? "Nonaktifkan" : "Aktifkan"}
          </button>
        </td>
      </tr>
    `).join("") : '<tr><td colspan="6" class="text-center text-muted py-3">Belum ada pernyataan asesmen.</td></tr>';

    tbody.querySelectorAll(".js-toggle-q").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await KompasApp.apiRequest(`/api/admin/assessment-questions/${btn.dataset.id}/toggle`, { method: "PATCH" });
          await loadAllMasterData();
        } catch (err) {
          KompasApp.showAlert("adminAlert", err.message, "danger");
        }
      });
    });
  }

  function renderResources(ress) {
    const tbody = document.getElementById("resourcesTableBody");
    tbody.innerHTML = ress.length ? ress.map((r) => `
      <tr>
        <td>
          <div class="fw-semibold">${esc(r.title)}</div>
          <div class="small text-muted">${esc(r.description || "")}</div>
        </td>
        <td class="small">${esc(r.activity_type || "-")} &bull; ${esc(r.provider || "-")}</td>
        <td>${(r.competencies || []).map((c) => `<span class="badge text-bg-light border me-1">${esc(c.name)}</span>`).join("")}</td>
        <td><span class="badge ${r.is_active ? "text-bg-success" : "text-bg-secondary"}">${r.is_active ? "Aktif" : "Nonaktif"}</span></td>
        <td class="text-end">
          <button type="button" class="btn btn-sm btn-outline-secondary js-toggle-res" data-id="${r.id}">
            ${r.is_active ? "Nonaktifkan" : "Aktifkan"}
          </button>
        </td>
      </tr>
    `).join("") : '<tr><td colspan="5" class="text-center text-muted py-3">Belum ada kegiatan.</td></tr>';

    tbody.querySelectorAll(".js-toggle-res").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await KompasApp.apiRequest(`/api/admin/learning-resources/${btn.dataset.id}/toggle`, { method: "PATCH" });
          await loadAllMasterData();
        } catch (err) {
          KompasApp.showAlert("adminAlert", err.message, "danger");
        }
      });
    });
  }
});
