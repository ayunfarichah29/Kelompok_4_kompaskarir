document.addEventListener("DOMContentLoaded", async () => {
  const esc = KompasApp.escapeHtml;

  try {
    const data = await KompasApp.apiRequest("/api/student/dashboard-summary");
    renderGuide(data);
    renderStats(data);
    renderCompositeScores(data.active_profile);
    renderRecommendations(data.recommendations || []);
    renderHistory(data.history || []);
  } catch (err) {
    KompasApp.showAlert("globalAlert", err.message, "danger");
  }

  function renderGuide(data) {
    const guideEl = document.getElementById("dashboardGuide");
    const steps = [];
    if (!data.profile) {
      steps.push('1) Lengkapi biodata pada menu <a href="/student/academic" class="alert-link">Profil &amp; Nilai (20%)</a>.');
    }
    if ((data.academic_count || 0) === 0) {
      steps.push('2) Input nilai mata kuliah relevan secara manual (skala 0–100) pada menu <a href="/student/academic" class="alert-link">Profil &amp; Nilai (20%)</a>.');
    }
    if (!data.active_profile) {
      steps.push('3) Isi dan kirim seluruh pernyataan skala Likert pada menu <a href="/student/assessment" class="alert-link">Asesmen Likert (80%)</a> untuk menghasilkan 3 rekomendasi profesi.');
    } else if (!data.selected_career) {
      steps.push('4) Pilih salah satu dari 3 profesi pada menu <a href="/student/recommendations" class="alert-link">3 Rekomendasi Profesi</a> untuk melihat analisis skill gap dan kegiatan pengembangan.');
    }

    if (steps.length > 0) {
      guideEl.innerHTML = `
        <div class="alert alert-info border-0 shadow-sm mb-0">
          <div class="fw-bold mb-1"><i class="bi bi-signpost-split me-1"></i> Panduan Langkah Berikutnya</div>
          <div class="small">${steps.join("<br>")}</div>
        </div>
      `;
    } else {
      guideEl.innerHTML = `
        <div class="alert alert-success border-0 shadow-sm mb-0 d-flex flex-wrap justify-content-between align-items-center gap-2">
          <div>
            <i class="bi bi-check-circle-fill me-1"></i>
            <strong>Profil &amp; analisis karier lengkap.</strong> Anda dapat memantau perkembangan skor atau memperbarui nilai &amp; asesmen kapan saja.
          </div>
          <a href="/student/skill-gap" class="btn btn-sm btn-success">Lihat Skill Gap &amp; Kegiatan</a>
        </div>
      `;
    }
  }

  function renderStats(data) {
    document.getElementById("statProfileStatus").textContent = data.profile
      ? data.profile.full_name
      : "Belum Diisi";
    document.getElementById("statAcademicCount").textContent = data.profile
      ? `NIM ${data.profile.nim} • ${data.academic_count} mata kuliah tersimpan`
      : "Silakan lengkapi profil mahasiswa";

    document.getElementById("statAssessmentStatus").textContent = data.active_profile
      ? "Selesai (Snapshot Aktif)"
      : data.has_draft
        ? "Draft Tersimpan"
        : "Belum Diisi";
    document.getElementById("statProfileVersion").textContent = data.active_profile
      ? `Versi Profil #${data.active_profile.profile_version}`
      : "Isi seluruh pernyataan skala 1–5";

    const top = (data.recommendations || [])[0];
    document.getElementById("statTopCareer").textContent = top ? top.career : "Belum Tersedia";
    document.getElementById("statTopScore").textContent = top
      ? `Skor Kecocokan: ${Number(top.match_score).toFixed(2)}%`
      : "Menunggu asesmen & nilai";

    document.getElementById("statSelectedCareer").textContent = data.selected_career
      ? data.selected_career.career_name
      : "Belum Dipilih";
    document.getElementById("statGapSummary").textContent = data.selected_career
      ? `${data.selected_career.needs_improvement_count} perlu ditingkatkan • ${data.selected_career.meets_count} memenuhi target`
      : "Pilih dari 3 rekomendasi profesi";
  }

  function renderCompositeScores(activeProfile) {
    const tbody = document.getElementById("compositeTableBody");
    const scores = activeProfile?.scores || [];
    if (!scores.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">Belum ada profil komposit aktif.</td></tr>';
      return;
    }
    tbody.innerHTML = scores.map((s) => `
      <tr>
        <td class="fw-semibold">${esc(s.competency_name)}</td>
        <td><span class="badge text-bg-light border">${esc(s.category)}</span></td>
        <td class="text-end">${Number(s.likert_score).toFixed(1)}</td>
        <td class="text-end">${Number(s.academic_score).toFixed(1)}</td>
        <td class="text-end fw-bold text-primary">${Number(s.composite_score).toFixed(1)}</td>
      </tr>
    `).join("");
  }

  function renderRecommendations(recs) {
    const el = document.getElementById("dashboardRecsList");
    if (!recs.length) {
      el.innerHTML = '<p class="text-muted small mb-0">Belum ada rekomendasi. Lengkapi nilai akademik dan kirim asesmen mandiri terlebih dahulu.</p>';
      return;
    }
    el.innerHTML = recs.map((r) => `
      <div class="d-flex justify-content-between align-items-center py-2 border-bottom">
        <div>
          <span class="badge text-bg-primary me-2">#${r.rank}</span>
          <span class="fw-semibold">${esc(r.career)}</span>
        </div>
        <span class="fw-bold text-success">${Number(r.match_score).toFixed(2)}%</span>
      </div>
    `).join("");
  }

  function renderHistory(history) {
    const tbody = document.getElementById("historyTableBody");
    if (!history.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">Belum ada riwayat perhitungan.</td></tr>';
      return;
    }
    tbody.innerHTML = history.map((h) => `
      <tr>
        <td class="fw-semibold">Versi #${h.profile_version ?? "-"}</td>
        <td>${esc(KompasApp.formatDate(h.created_at))}</td>
        <td>${esc(h.top_career)} (${h.top_match_score !== null ? Number(h.top_match_score).toFixed(2) + "%" : "-"})</td>
        <td>${h.selected_career ? esc(h.selected_career) : '<span class="text-muted">Belum dipilih</span>'}</td>
        <td>
          ${h.is_latest
            ? '<span class="badge text-bg-success">Aktif</span>'
            : '<span class="badge text-bg-secondary">Historis</span>'}
        </td>
      </tr>
    `).join("");
  }
});
