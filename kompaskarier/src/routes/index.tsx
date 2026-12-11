import { createFileRoute, Link } from "@tanstack/react-router";
import { BarChart3, BookOpen, ClipboardCheck, Compass, Target, TrendingUp } from "lucide-react";
import seed from "@/config/kompaskarier-data.json";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "KompasKarier — Prediksi Karier Mahasiswa Sains Data" },
      { name: "description", content: "Gabungkan nilai akademik dan asesmen minat untuk menemukan 3 profesi data yang paling cocok untukmu." },
      { property: "og:title", content: "KompasKarier — Prediksi Karier Sains Data" },
      { property: "og:description", content: "Temukan profesi data yang paling cocok dengan nilai akademik dan minatmu." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

const steps = [
  { icon: BookOpen, title: "Input nilai akademik", text: "Masukkan nilai 6 mata kuliah inti. Bobotnya 20% dari profil." },
  { icon: ClipboardCheck, title: "Asesmen mandiri", text: "Jawab 12 pernyataan skala Likert tentang minat & kemampuanmu. Bobot 80%." },
  { icon: Compass, title: "3 rekomendasi profesi", text: "Sistem menghitung profil komposit dan mencocokkannya dengan 5 profesi data." },
  { icon: Target, title: "Analisis skill gap", text: "Pilih profesi tujuan dan lihat skill mana yang masih perlu ditingkatkan." },
  { icon: TrendingUp, title: "Rekomendasi kegiatan", text: "Dapatkan kursus, proyek, lomba, dan sertifikasi untuk menutup gap." },
  { icon: BarChart3, title: "Dashboard & riwayat", text: "Pantau perkembangan profilmu dari setiap asesmen." },
];

function Index() {
  return (
    <main>
      <section className="mx-auto grid max-w-6xl items-center gap-12 px-4 py-16 md:grid-cols-2 md:py-24">
        <div>
          <span className="rounded-full bg-primary-soft px-3 py-1 text-xs font-semibold text-accent-foreground">Untuk mahasiswa Sains Data</span>
          <h1 className="mt-5 text-4xl font-extrabold leading-tight tracking-tight md:text-5xl">
            Arahkan langkahmu ke <span className="text-primary">karier data</span> yang paling pas.
          </h1>
          <p className="mt-5 max-w-lg text-lg text-muted-foreground">
            KompasKarier memprediksi profesi yang sesuai dengan minat, bakat, dan nilai akademikmu — lalu menunjukkan apa yang perlu kamu pelajari berikutnya.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to="/register" className="rounded-lg bg-primary px-6 py-3 font-semibold text-primary-foreground hover:bg-primary/90">Mulai tes gratis</Link>
            <Link to="/login" className="rounded-lg border border-border px-6 py-3 font-semibold hover:bg-muted">Saya sudah punya akun</Link>
          </div>
        </div>
        <div className="rounded-3xl border border-border bg-muted p-6">
          <p className="text-sm font-semibold text-muted-foreground">Contoh hasil</p>
          {[["Data Scientist", 91], ["Machine Learning Engineer", 84], ["Data Analyst", 78]].map(([n, v], i) => (
            <div key={n} className="mt-4 rounded-xl border border-border bg-card p-4">
              <div className="flex items-center justify-between">
                <span className="font-semibold"><span className="mr-2 text-primary">#{i + 1}</span>{n}</span>
                <span className="font-bold text-primary">{v}%</span>
              </div>
              <div className="mt-3 h-2 rounded-full bg-muted"><div className="h-full rounded-full bg-primary" style={{ width: `${v}%` }} /></div>
            </div>
          ))}
        </div>
      </section>

      <section className="bg-ink py-16 text-ink-foreground">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="text-3xl font-bold">Cara kerja KompasKarier</h2>
          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {steps.map((s) => (
              <div key={s.title} className="rounded-2xl border border-ink-foreground/10 p-6">
                <s.icon className="h-6 w-6 text-primary" />
                <h3 className="mt-4 font-semibold">{s.title}</h3>
                <p className="mt-2 text-sm opacity-70">{s.text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-16">
        <h2 className="text-3xl font-bold">5 profesi yang dianalisis</h2>
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {seed.professions.map((p) => (
            <div key={p.id} className="rounded-2xl border border-border p-5">
              <h3 className="font-semibold">{p.name}</h3>
              <p className="mt-2 text-sm text-muted-foreground">{p.description}</p>
            </div>
          ))}
        </div>
      </section>
      <footer className="border-t border-border py-8 text-center text-sm text-muted-foreground">© {new Date().getFullYear()} KompasKarier</footer>
    </main>
  );
}
