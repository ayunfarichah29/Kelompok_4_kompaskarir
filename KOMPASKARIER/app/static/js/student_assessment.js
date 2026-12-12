document.addEventListener("DOMContentLoaded", async () => {
  const esc = KompasApp.escapeHtml;
  const container = document.getElementById("questionsContainer");
  const progressBadge = document.getElementById("assessmentProgressBadge");
  const saveDraftBtn = document.getElementById("saveDraftBtn");
  const submitBtn = document.getElementById("submitAssessmentBtn");

  const LIKERT_LABELS = {
    1: "Sangat Tidak Setuju",
    2: "Tidak Setuju",
    3: "Netral",
    4: "Setuju",
    5: "Sangat Setuju",
  };

  let questions = [];
  const answers = {};

  try {
    const [qList, draftData] = await Promise.all([
      KompasApp.apiRequest("/api/student/assessment/questions"),
      KompasApp.apiRequest("/api/student/assessment/draft").catch(() => ({ answers: [] })),
    ]);
    questions = qList || [];
    (draftData.answers || []).forEach((item) => {
      answers[item.question_id] = item.score;
    });
    renderQuestions();
    updateProgress();
  } catch (err) {
    KompasApp.showAlert("assessmentAlert", err.message, "danger");
    container.innerHTML = '<div class="card card-kk p-4 text-center text-muted">Gagal memuat pernyataan asesmen.</div>';
  }

  function renderQuestions() {
    if (!questions.length) {
      container.innerHTML = '<div class="card card-kk p-4 text-center text-muted">Belum ada pernyataan asesmen aktif yang disiapkan Admin.</div>';
      return;
    }

    container.innerHTML = questions.map((q, index) => {
      const selected = answers[q.id];
      const buttons = [1, 2, 3, 4, 5].map((val) => `
        <button
          type="button"
          class="likert-btn ${selected === val ? "selected" : ""}"
          data-qid="${q.id}"
          data-score="${val}"
          aria-label="${val}: ${LIKERT_LABELS[val]}"
          aria-pressed="${selected === val}"
          title="${LIKERT_LABELS[val]}"
        >
          ${val}
        </button>
      `).join("");

      return `
        <div class="card card-kk">
          <div class="card-body">
            <p class="fw-semibold mb-0">
              <span class="text-muted me-2">${index + 1}.</span>${esc(q.statement)}
            </p>
            <div class="likert-options mt-3" role="group" aria-label="Skala jawaban pernyataan ${index + 1}">
              ${buttons}
            </div>
          </div>
        </div>
      `;
    }).join("");

    container.querySelectorAll(".likert-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const qid = Number(btn.dataset.qid);
        const score = Number(btn.dataset.score);
        answers[qid] = score;

        const group = btn.closest(".likert-options");
        group.querySelectorAll(".likert-btn").forEach((b) => {
          const val = Number(b.dataset.score);
          b.classList.toggle("selected", val === score);
          b.setAttribute("aria-pressed", String(val === score));
        });
        updateProgress();
      });
    });
  }

  function updateProgress() {
    const answeredCount = questions.filter((q) => answers[q.id] >= 1 && answers[q.id] <= 5).length;
    progressBadge.textContent = `${answeredCount} / ${questions.length} Terjawab`;
  }

  function buildPayload() {
    return Object.entries(answers).map(([question_id, score]) => ({
      question_id: Number(question_id),
      score: Number(score),
    }));
  }

  saveDraftBtn?.addEventListener("click", async () => {
    KompasApp.showAlert("assessmentAlert", "");
    try {
      const res = await KompasApp.apiRequest("/api/student/assessment/draft", {
        method: "POST",
        body: JSON.stringify({ answers: buildPayload() }),
      });
      KompasApp.showAlert("assessmentAlert", `${res.message} (${res.saved_count} jawaban disimpan).`, "info");
    } catch (err) {
      KompasApp.showAlert("assessmentAlert", err.message, "danger");
    }
  });

  submitBtn?.addEventListener("click", async () => {
    KompasApp.showAlert("assessmentAlert", "");
    const missing = questions.filter((q) => !answers[q.id]);
    if (missing.length > 0) {
      KompasApp.showAlert(
        "assessmentAlert",
        `Semua pernyataan wajib dijawab sebelum dikirim. Masih ada ${missing.length} pernyataan yang belum diisi.`,
        "warning"
      );
      return;
    }

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Menghitung Skor 80:20...';

    try {
      await KompasApp.apiRequest("/api/student/assessment/submit", {
        method: "POST",
        body: JSON.stringify({ answers: buildPayload() }),
      });
      window.location.href = "/student/recommendations";
    } catch (err) {
      KompasApp.showAlert("assessmentAlert", err.message, "danger");
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<i class="bi bi-send-check me-1"></i> Kirim Asesmen &amp; Hitung (80:20)';
    }
  });
});
