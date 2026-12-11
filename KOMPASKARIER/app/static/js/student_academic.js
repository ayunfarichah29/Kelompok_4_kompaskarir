document.addEventListener("DOMContentLoaded", async () => {
  const esc = KompasApp.escapeHtml;
  const profileForm = document.getElementById("profileForm");
  const academicForm = document.getElementById("academicForm");
  const courseSelect = document.getElementById("courseSelect");
  const tableBody = document.getElementById("academicTableBody");

  await Promise.all([loadProfile(), loadCourses()]);
  await loadRecords();

  async function loadProfile() {
    try {
      const p = await KompasApp.apiRequest("/api/student/profile");
      if (p && p.nim) {
        document.getElementById("fullName").value = p.full_name || "";
        document.getElementById("nim").value = p.nim || "";
        document.getElementById("studyProgram").value = p.study_program || "Sains Data";
        document.getElementById("semester").value = p.semester || 1;
      }
    } catch (err) {
      KompasApp.showAlert("profileAlert", err.message, "danger");
    }
  }

  async function loadCourses() {
    try {
      const courses = await KompasApp.apiRequest("/api/student/courses");
      if (!courses.length) {
        courseSelect.innerHTML = '<option value="">Belum ada data mata kuliah dari Admin</option>';
        return;
      }
      courseSelect.innerHTML = '<option value="">-- Pilih Mata Kuliah --</option>' +
        courses.map((c) => `<option value="${c.id}">${esc(c.code)} - ${esc(c.name)} (${c.credits} SKS)</option>`).join("");
    } catch (err) {
      KompasApp.showAlert("academicAlert", err.message, "danger");
    }
  }

  async function loadRecords() {
    try {
      const rows = await KompasApp.apiRequest("/api/student/academic-records");
      document.getElementById("academicCountBadge").textContent = `${rows.length} Mata Kuliah Tersimpan`;
      document.getElementById("academicNextHint").textContent = rows.length > 0
        ? `Status: ${rows.length} Mata Kuliah Tersimpan. Lanjut ke menu Asesmen Likert (80%) untuk menghitung profil komposit.`
        : "Belum ada nilai tersimpan. Lengkapi profil lalu tambahkan nilai mata kuliah terlebih dahulu.";

      if (!rows.length) {
        tableBody.innerHTML = '<tr><td colspan="5" class="text-center text-muted py-4">Belum ada nilai akademik yang diinput.</td></tr>';
        return;
      }

      tableBody.innerHTML = rows.map((r) => `
        <tr>
          <td>
            <div class="fw-semibold">${esc(r.course_code)} - ${esc(r.course_name)}</div>
            <div class="small text-muted">${r.credits} SKS</div>
          </td>
          <td>Sem ${r.semester_taken}</td>
          <td class="fw-bold">${Number(r.numeric_score).toFixed(1)}</td>
          <td>
            ${(r.competencies || []).length
              ? r.competencies.map((c) => `<span class="badge text-bg-light border me-1">${esc(c)}</span>`).join("")
              : '<span class="text-muted small">Belum dipetakan</span>'}
          </td>
          <td class="text-end">
            <button type="button" class="btn btn-sm btn-outline-danger js-delete-record" data-id="${r.id}" title="Hapus nilai">
              <i class="bi bi-trash"></i>
            </button>
          </td>
        </tr>
      `).join("");

      tableBody.querySelectorAll(".js-delete-record").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await KompasApp.apiRequest(`/api/student/academic-records/${btn.dataset.id}`, { method: "DELETE" });
            KompasApp.showAlert("academicAlert", "Nilai akademik berhasil dihapus.", "success");
            await loadRecords();
          } catch (err) {
            KompasApp.showAlert("academicAlert", err.message, "danger");
          }
        });
      });
    } catch (err) {
      tableBody.innerHTML = `<tr><td colspan="5" class="text-center text-muted py-4">${esc(err.message)}</td></tr>`;
    }
  }

  profileForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    KompasApp.showAlert("profileAlert", "");
    const payload = {
      full_name: document.getElementById("fullName").value.trim(),
      nim: document.getElementById("nim").value.trim(),
      study_program: document.getElementById("studyProgram").value.trim(),
      semester: Number(document.getElementById("semester").value),
    };
    if (!payload.full_name || !payload.nim || !payload.study_program || payload.semester < 1) {
      KompasApp.showAlert("profileAlert", "Semua kolom profil wajib diisi dengan valid.", "warning");
      return;
    }
    try {
      const res = await KompasApp.apiRequest("/api/student/profile", {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      KompasApp.showAlert("profileAlert", res.message || "Profil tersimpan.", "success");
      await loadRecords();
    } catch (err) {
      KompasApp.showAlert("profileAlert", err.message, "danger");
    }
  });

  academicForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    KompasApp.showAlert("academicAlert", "");
    const courseId = Number(courseSelect.value);
    const semesterTaken = Number(document.getElementById("semesterTaken").value);
    const numericScore = Number(document.getElementById("numericScore").value);

    if (!courseId || semesterTaken < 1 || Number.isNaN(numericScore) || numericScore < 0 || numericScore > 100) {
      KompasApp.showAlert("academicAlert", "Pilih mata kuliah, isi semester valid, dan masukkan nilai rentang 0–100.", "warning");
      return;
    }

    try {
      const res = await KompasApp.apiRequest("/api/student/academic-records", {
        method: "POST",
        body: JSON.stringify({
          course_id: courseId,
          semester_taken: semesterTaken,
          numeric_score: numericScore,
        }),
      });
      KompasApp.showAlert("academicAlert", res.message || "Nilai akademik tersimpan.", "success");
      document.getElementById("numericScore").value = "";
      await loadRecords();
    } catch (err) {
      KompasApp.showAlert("academicAlert", err.message, "danger");
    }
  });
});
