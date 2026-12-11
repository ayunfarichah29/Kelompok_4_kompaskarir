import { useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import { Guard, btn, btnGhost, card, input } from "../Guard";
import { COURSES, SKILLS, assessments, data, type User } from "@/services/storage";

const LIKERT = ["Sangat tidak setuju", "Tidak setuju", "Netral", "Setuju", "Sangat setuju"];

// UC03 (nilai akademik 20%) + UC04 (asesmen Likert 80%) → UC05 dihitung otomatis.
function Wizard({ user }: { user: User }) {
  const navigate = useNavigate();
  const questions = data.list("questions");
  const [step, setStep] = useState<1 | 2>(1);
  const [grades, setGrades] = useState<Record<string, number>>({});
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const gradesOk = COURSES.every((c) => { const g = grades[c.id]; return g !== undefined && g >= 0 && g <= 100; });
  const answered = questions.filter((q) => answers[q.id] !== undefined).length;

  function finish() {
    const r = assessments.submit(user.id, grades, answers);
    void navigate({ to: "/hasil/$id", params: { id: String(r.id) } });
  }

  return (
    <main className="mx-auto max-w-3xl px-4 py-10">
      <p className="text-sm font-semibold text-primary">Langkah {step} dari 2</p>
      <h1 className="mt-1 text-3xl font-bold">{step === 1 ? "Input nilai akademik" : "Asesmen mandiri"}</h1>
      <p className="mt-2 text-muted-foreground">
        {step === 1 ? "Masukkan nilai akhir (0–100) mata kuliah berikut. Bobot 20% dari profil komposit." : "Seberapa setuju kamu dengan pernyataan berikut? Bobot 80% dari profil komposit."}
      </p>
      {step === 1 ? (
        <div className={`${card} mt-6 grid gap-4 sm:grid-cols-2`}>
          {COURSES.map((c) => (
            <label key={c.id} className="text-sm font-medium">
              {c.name} <span className="text-xs text-muted-foreground">({SKILLS[c.skill]})</span>
              <input type="number" min={0} max={100} className={`${input} mt-1`} value={grades[c.id] ?? ""}
                onChange={(e) => setGrades({ ...grades, [c.id]: Number(e.target.value) })} />
            </label>
          ))}
          <div className="sm:col-span-2"><button className={btn} disabled={!gradesOk} onClick={() => setStep(2)}>Lanjut ke asesmen</button></div>
        </div>
      ) : (
        <div className="mt-6 space-y-4">
          {questions.map((q, i) => (
            <fieldset key={q.id} className={card}>
              <legend className="sr-only">Pertanyaan {i + 1}</legend>
              <p className="font-medium"><span className="mr-2 text-primary">{i + 1}.</span>{q.text}</p>
              <div className="mt-4 grid grid-cols-5 gap-2">
                {LIKERT.map((l, idx) => (
                  <button key={l} type="button" title={l} aria-label={`${l} (${idx + 1})`}
                    onClick={() => setAnswers({ ...answers, [q.id]: idx + 1 })}
                    className={`rounded-lg border px-1 py-2 text-xs font-medium ${answers[q.id] === idx + 1 ? "border-primary bg-primary text-primary-foreground" : "border-border hover:bg-muted"}`}>
                    <span className="block text-base font-bold">{idx + 1}</span><span className="hidden sm:block">{l}</span>
                  </button>
                ))}
              </div>
            </fieldset>
          ))}
          <div className="sticky bottom-0 flex items-center justify-between gap-3 border-t border-border bg-background py-4">
            <button className={btnGhost} onClick={() => setStep(1)}>Kembali</button>
            <span className="text-sm text-muted-foreground">{answered}/{questions.length} terjawab</span>
            <button className={btn} disabled={answered < questions.length} onClick={finish}>Lihat hasil</button>
          </div>
        </div>
      )}
    </main>
  );
}

export function AssessmentPage() {
  return <Guard role="STUDENT">{(u) => <Wizard user={u} />}</Guard>;
}
