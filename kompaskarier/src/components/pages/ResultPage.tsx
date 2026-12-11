import { Link } from "@tanstack/react-router";
import { Bar, Guard, btn, card } from "../Guard";
import { SKILLS, assessments, data } from "@/services/storage";
import { recommendActivities, skillGap } from "@/services/prediction";
import { useDataVersion } from "@/services/use-session";

// UC06 (3 rekomendasi), UC07 (pilih profesi & skill gap), UC08 (rekomendasi kegiatan)
export function ResultPage({ id }: { id: number }) {
  useDataVersion();
  return (
    <Guard role="STUDENT">
      {(user) => {
        const r = assessments.get(id);
        if (!r || r.userId !== user.id) return <p className="p-10 text-center">Hasil tidak ditemukan.</p>;
        const professions = data.list("professions");
        const chosenId = r.chosenProfessionId ?? r.ranking[0]?.professionId;
        const chosen = professions.find((p) => p.id === chosenId);
        const gaps = chosen ? skillGap(r.profile, chosen) : [];
        const acts = recommendActivities(gaps, data.list("activities"));
        return (
          <main className="mx-auto max-w-6xl space-y-8 px-4 py-10">
            <div>
              <p className="text-sm text-muted-foreground">Asesmen {new Date(r.createdAt).toLocaleString("id-ID")}</p>
              <h1 className="text-3xl font-bold">3 rekomendasi profesi untukmu</h1>
            </div>
            <div className="grid gap-4 md:grid-cols-3">
              {r.ranking.map((rk, i) => {
                const p = professions.find((x) => x.id === rk.professionId);
                const sel = rk.professionId === chosenId;
                return (
                  <button key={rk.professionId} onClick={() => assessments.choose(r.id, rk.professionId)}
                    className={`${card} text-left transition ${sel ? "border-primary ring-3 ring-primary/15" : "hover:border-primary/50"}`}>
                    <div className="flex items-center justify-between"><span className="text-sm font-bold text-primary">#{i + 1}</span><span className="text-2xl font-extrabold text-primary">{rk.match}%</span></div>
                    <h2 className="mt-2 text-lg font-semibold">{p?.name ?? "Profesi dihapus"}</h2>
                    <p className="mt-1 text-sm text-muted-foreground">{p?.description}</p>
                    <p className="mt-4 text-xs font-semibold">{sel ? "✓ Profesi tujuan" : "Pilih sebagai tujuan"}</p>
                  </button>
                );
              })}
            </div>
            {chosen && (
              <div className="grid gap-6 md:grid-cols-2">
                <section className={card}>
                  <h2 className="font-semibold">Analisis skill gap — {chosen.name}</h2>
                  <div className="mt-4 space-y-4">
                    {gaps.map((g) => (
                      <div key={g.skill}>
                        <div className="mb-1 flex justify-between text-sm">
                          <span>{SKILLS[g.skill] ?? g.skill}</span>
                          <span>{g.score} / {g.target} {g.gap > 0 ? <b className="text-destructive">(−{g.gap})</b> : <b className="text-success">✓</b>}</span>
                        </div>
                        <Bar value={(g.score / Math.max(g.target, 1)) * 100} className={g.gap > 0 ? "bg-primary" : "bg-success"} />
                      </div>
                    ))}
                  </div>
                </section>
                <section className={card}>
                  <h2 className="font-semibold">Rekomendasi kegiatan</h2>
                  {acts.length === 0 ? <p className="mt-4 text-sm text-muted-foreground">Semua target skill terpenuhi. Hebat!</p> : (
                    <ul className="mt-4 space-y-3">
                      {acts.map((a) => (
                        <li key={a.id} className="rounded-xl bg-muted p-3">
                          <span className="rounded-full bg-primary-soft px-2 py-0.5 text-xs font-semibold text-accent-foreground">{a.type}</span>
                          <p className="mt-1 font-medium">{a.title}</p>
                          <p className="text-xs text-muted-foreground">Meningkatkan: {SKILLS[a.skill] ?? a.skill}</p>
                        </li>
                      ))}
                    </ul>
                  )}
                </section>
              </div>
            )}
            <Link to="/dashboard" className={btn}>Kembali ke dashboard</Link>
          </main>
        );
      }}
    </Guard>
  );
}
