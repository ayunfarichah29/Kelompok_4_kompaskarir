import { Link } from "@tanstack/react-router";
import { ClipboardCheck } from "lucide-react";
import { Bar, Guard, btn, card } from "../Guard";
import { SKILLS, assessments, data } from "@/services/storage";
import { useDataVersion } from "@/services/use-session";

// UC09: Lihat Dashboard & Riwayat
export function DashboardPage() {
  useDataVersion();
  return (
    <Guard role="STUDENT">
      {(user) => {
        const history = assessments.history(user.id);
        const latest = history[0];
        const professions = data.list("professions");
        const name = (id: number) => professions.find((p) => p.id === id)?.name ?? "—";
        return (
          <main className="mx-auto max-w-6xl space-y-6 px-4 py-10">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <div>
                <p className="text-sm text-muted-foreground">Selamat datang,</p>
                <h1 className="text-3xl font-bold">{user.name}</h1>
              </div>
              <Link to="/asesmen" className={btn}><ClipboardCheck className="h-4 w-4" /> Mulai asesmen baru</Link>
            </div>
            {!latest ? (
              <div className={`${card} text-center`}>
                <h2 className="text-lg font-semibold">Belum ada asesmen</h2>
                <p className="mt-2 text-muted-foreground">Isi nilai akademik dan asesmen mandiri untuk mendapat 3 rekomendasi profesi.</p>
              </div>
            ) : (
              <div className="grid gap-6 md:grid-cols-2">
                <div className={card}>
                  <h2 className="font-semibold">Profil komposit terbaru</h2>
                  <div className="mt-4 space-y-3">
                    {Object.entries(SKILLS).map(([k, label]) => (
                      <div key={k}>
                        <div className="mb-1 flex justify-between text-sm"><span>{label}</span><span className="font-semibold">{latest.profile[k] ?? 0}</span></div>
                        <Bar value={latest.profile[k] ?? 0} />
                      </div>
                    ))}
                  </div>
                </div>
                <div className={card}>
                  <h2 className="font-semibold">Rekomendasi teratas</h2>
                  <ol className="mt-4 space-y-3">
                    {latest.ranking.map((r, i) => (
                      <li key={r.professionId} className="flex items-center justify-between rounded-xl bg-muted p-3">
                        <span><b className="mr-2 text-primary">#{i + 1}</b>{name(r.professionId)}</span>
                        <b className="text-primary">{r.match}%</b>
                      </li>
                    ))}
                  </ol>
                  {latest.chosenProfessionId && <p className="mt-4 text-sm">Profesi tujuan: <b>{name(latest.chosenProfessionId)}</b></p>}
                  <Link to="/hasil/$id" params={{ id: String(latest.id) }} className={`${btn} mt-5 w-full`}>Lihat detail & skill gap</Link>
                </div>
              </div>
            )}
            {history.length > 0 && (
              <div className={card}>
                <h2 className="font-semibold">Riwayat asesmen</h2>
                <div className="mt-4 divide-y divide-border">
                  {history.map((h) => (
                    <Link key={h.id} to="/hasil/$id" params={{ id: String(h.id) }} className="flex items-center justify-between gap-4 py-3 hover:text-primary">
                      <span className="text-sm">{new Date(h.createdAt).toLocaleString("id-ID")}</span>
                      <span className="text-sm font-medium">{name(h.ranking[0]?.professionId ?? 0)} · {h.ranking[0]?.match ?? 0}%</span>
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </main>
        );
      }}
    </Guard>
  );
}
