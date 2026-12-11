document.addEventListener("DOMContentLoaded", async () => {
  const esc = KompasApp.escapeHtml;
  const grid = document.getElementById("recommendationsGrid");
  const banner = document.getElementById("compositeSummaryText");

  const RANK_LABELS = {
    1: { text: "#1 REKOMENDASI UTAMA", badge: "text-bg-success", btn: "btn-success" },
    2: { text: "#2 REKOMENDASI KEDUA", badge: "text-bg-primary", btn: "btn-primary" },
    3: { text: "#3 REKOMENDASI KETIGA", badge: "text-bg-secondary", btn: "btn-outline-primary" },
  };

  try {
    const data = await KompasApp.apiRequest("/api/student/recommendations");
    renderCompositeBanner(data.composite_scores || []);
    renderRecommendations(data.recommendations || []);
  } catch (err) {
    KompasApp.showAlert("recommendationsAlert", err.message, "danger");
  }

  function renderCompositeBanner(scores) {
    if (!scores.length) {
      banner.textContent = "Belum ada skor komposit aktif. Lengkapi nilai akademik dan kirim asesmen mandiri terlebih dahulu.";
      return;
    }
    banner.innerHTML = scores.map((s) => `
      <span class="me-3 d-inline-block">
        <strong>${esc(s.competency_name)}</strong> = ${Number(s.composite_score).toFixed(1)}
        <span class="text-muted">(0.8&times;${Number(s.likert_score).toFixed(1)} + 0.2&times;${Number(s.academic_score).toFixed(1)})</span>
      </span>
    `).join("");
  }

  function renderRecommendations(recs) {
    if (!recs.length) {
      grid.innerHTML = `
        <div class="col-12">
          <div class="card card-kk p-4 text-center">
            <p class="text-muted mb-3">Belum ada rekomendasi profesi. Silakan isi nilai akademik (20%) dan kirim asesmen mandiri (80%).</p>
            <div>
              <a href="/student/academic" class="btn btn-outline-primary btn-sm me-2">Isi Nilai Akademik</a>
              <a href="/student/assessment" class="btn btn-primary btn-sm">Mulai Asesmen Likert</a>
            </div>
          </div>
        </div>
      `;
      return;
    }

    grid.innerHTML = recs.map((r) => {
      const style = RANK_LABELS[r.rank] || RANK_LABELS[3];
      const explList = (r.explanation || []).map((e) => {
        const met = e.current_score >= e.target_score;
        return `
          <li class="d-flex justify-content-between align-items-center py-1 border-bottom small">
            <span>
              <i class="bi ${met ? "bi-check-circle-fill text-success" : "bi-exclamation-circle-fill text-warning"} me-1"></i>
              ${esc(e.competency_name)}
            </span>
            <span class="text-nowrap fw-semibold">
              ${Number(e.current_score).toFixed(1)} / ${Number(e.target_score).toFixed(0)}
              <span class="text-muted fw-normal">(bobot ${(e.weight * 100).toFixed(0)}%)</span>
            </span>
          </li>
        `;
      }).join("");

      return `
        <div class="col-12 col-lg-4">
          <div class="card card-kk rec-card rec-rank-${r.rank} h-100 d-flex flex-column">
            <div class="card-body d-flex flex-column">
              <div class="mb-3 text-center">
                <span class="badge ${style.badge} mb-2">${style.text}</span>
                <h2 class="h5 fw-bold mb-1">${esc(r.career)}</h2>
                <div class="match-score-display text-primary my-2">${Number(r.match_score).toFixed(2)}%</div>
                <div class="small text-muted">Skor Kecocokan</div>
              </div>

              ${r.career_description ? `<p class="small text-muted mb-3">${esc(r.career_description)}</p>` : ""}

              <div class="small fw-semibold mb-1">Rincian Indikator Pendukung:</div>
              <ul class="list-unstyled mb-4 flex-grow-1">${explList}</ul>

              <button
                type="button"
                class="btn ${style.btn} w-100 fw-semibold js-select-career"
                data-item-id="${r.item_id}"
              >
                ${r.is_selected ? '<i class="bi bi-check2-circle me-1"></i> Dipilih — Lihat Skill Gap' : 'Pilih Profesi Ini <i class="bi bi-arrow-right ms-1"></i>'}
              </button>
            </div>
          </div>
        </div>
      `;
    }).join("");

    grid.querySelectorAll(".js-select-career").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const itemId = Number(btn.dataset.itemId);
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Menghitung Skill Gap...';
        try {
          await KompasApp.apiRequest("/api/student/career-selection", {
            method: "POST",
            body: JSON.stringify({ recommendation_item_id: itemId }),
          });
          window.location.href = "/student/skill-gap";
        } catch (err) {
          KompasApp.showAlert("recommendationsAlert", err.message, "danger");
          btn.disabled = false;
          btn.innerHTML = 'Pilih Profesi Ini <i class="bi bi-arrow-right ms-1"></i>';
        }
      });
    });
  }
});
