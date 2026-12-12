document.addEventListener("DOMContentLoaded", async () => {
  const esc = KompasApp.escapeHtml;
  const banner = document.getElementById("selectedCareerBanner");
  const gapContainer = document.getElementById("skillGapContainer");
  const resContainer = document.getElementById("learningResourcesContainer");

  try {
    const data = await KompasApp.apiRequest("/api/student/skill-gap");
    renderHeader(data.selected_career);
    renderSkillGaps(data.skill_gaps || [], data.selected_career);
    renderResources(data.resources || [], data.skill_gaps || []);
  } catch (err) {
    KompasApp.showAlert("skillGapAlert", err.message, "danger");
  }

  function renderHeader(selected) {
    if (!selected || !selected.career_name) {
      banner.style.display = "none";
      return;
    }
    banner.style.display = "block";
    document.getElementById("selectedCareerName").textContent = selected.career_name;
    document.getElementById("selectedCareerMatch").textContent = selected.match_score !== null
      ? `${Number(selected.match_score).toFixed(2)}%`
      : "-";
  }

  function renderSkillGaps(gaps, selected) {
    if (!selected || !gaps.length) {
      gapContainer.innerHTML = `
        <div class="text-center py-4">
          <p class="text-muted mb-3">Anda belum memilih profesi dari 3 rekomendasi aktif.</p>
          <a href="/student/recommendations" class="btn btn-primary btn-sm">Pilih Profesi Terlebih Dahulu</a>
        </div>
      `;
      return;
    }

    gapContainer.innerHTML = `
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Indikator Kompetensi</th>
              <th>Skor Anda vs Target</th>
              <th class="text-end">Bobot</th>
              <th class="text-end">Selisih (Gap)</th>
              <th class="text-end">Prioritas</th>
              <th class="text-end">Status</th>
            </tr>
          </thead>
          <tbody>
            ${gaps.map((g) => {
              const needs = g.status === "NEEDS_IMPROVEMENT";
              const pct = g.target_score > 0 ? Math.min(100, (g.current_score / g.target_score) * 100) : 100;
              return `
                <tr class="${needs ? "table-danger bg-opacity-10" : ""}">
                  <td>
                    <div class="fw-semibold">${esc(g.competency)}</div>
                    <div class="small text-muted">${esc(g.category || "")}</div>
                  </td>
                  <td style="min-width: 210px;">
                    <div class="d-flex justify-content-between small mb-1">
                      <span>Skor Anda: <strong>${Number(g.current_score).toFixed(1)}</strong></span>
                      <span>Target Min: <strong>${Number(g.target_score).toFixed(1)}</strong></span>
                    </div>
                    <div class="progress" style="height: 8px;">
                      <div class="progress-bar ${needs ? "bg-danger" : "bg-success"}" style="width: ${pct.toFixed(0)}%"></div>
                    </div>
                  </td>
                  <td class="text-end">${g.weight !== null ? Number(g.weight).toFixed(2) : "-"}</td>
                  <td class="text-end fw-bold ${needs ? "text-danger" : "text-success"}">
                    ${needs ? `-${Number(g.gap_value).toFixed(1)}` : "0.0"}
                  </td>
                  <td class="text-end">${Number(g.priority_score).toFixed(2)}</td>
                  <td class="text-end">
                    <span class="badge ${needs ? "badge-needs" : "badge-meets"}">
                      ${needs ? "NEEDS_IMPROVEMENT" : "MEETS TARGET"}
                    </span>
                  </td>
                </tr>
              `;
            }).join("")}
          </tbody>
        </table>
      </div>
    `;
  }

  function renderResources(resources, gaps) {
    if (!gaps.length) {
      resContainer.innerHTML = '<p class="text-muted small mb-0">Daftar kegiatan akan muncul setelah Anda memilih profesi.</p>';
      return;
    }

    const needsCount = gaps.filter((g) => g.status === "NEEDS_IMPROVEMENT").length;
    if (needsCount === 0) {
      resContainer.innerHTML = `
        <div class="alert alert-success mb-0">
          <i class="bi bi-trophy-fill me-1"></i>
          Seluruh indikator kompetensi Anda sudah memenuhi target minimum profesi ini.
        </div>
      `;
      return;
    }

    if (!resources.length) {
      resContainer.innerHTML = `
        <div class="alert alert-light border mb-0 text-muted">
          Terdapat ${needsCount} indikator yang perlu ditingkatkan, namun belum ada katalog kegiatan aktif yang dipetakan oleh Admin.
        </div>
      `;
      return;
    }

    resContainer.innerHTML = `
      <div class="d-flex flex-column gap-3">
        ${resources.map((res, idx) => `
          <div class="p-3 border rounded-3 bg-light bg-opacity-50 d-flex flex-wrap justify-content-between align-items-center gap-3">
            <div>
              <div class="d-flex flex-wrap align-items-center gap-2 mb-1">
                <span class="badge text-bg-primary">${idx + 1}. ${esc(res.activity_type || "Kegiatan")}</span>
                ${(res.target_competencies || []).map((c) => `<span class="badge text-bg-warning">Fokus: ${esc(c)}</span>`).join("")}
              </div>
              <div class="fw-bold">${esc(res.title)}</div>
              ${res.description ? `<div class="small text-muted mt-1">${esc(res.description)}</div>` : ""}
              ${res.provider ? `<div class="small text-secondary mt-1"><i class="bi bi-building me-1"></i> ${esc(res.provider)}</div>` : ""}
            </div>
            ${res.url
              ? `<a href="${esc(res.url)}" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline-primary text-nowrap">Buka Tautan <i class="bi bi-box-arrow-up-right ms-1"></i></a>`
              : ""}
          </div>
        `).join("")}
      </div>
    `;
  }
});
