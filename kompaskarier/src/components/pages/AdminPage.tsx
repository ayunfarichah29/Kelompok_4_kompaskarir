import { useState } from "react";
import { Trash2 } from "lucide-react";
import { Guard, btn, btnGhost, card, input } from "../Guard";
import { SKILLS, assessments, data, type Question, type Role, type User } from "@/services/storage";
import type { Activity, Profession } from "@/services/prediction";
import { useDataVersion } from "@/services/use-session";

const TABS = [
  ["akun", "Akun & Peran"],
  ["profesi", "Profesi, Target & Bobot"],
  ["instrumen", "Instrumen Asesmen"],
  ["kegiatan", "Katalog Kegiatan"],
] as const;
type Tab = (typeof TABS)[number][0];
const skillKeys = Object.keys(SKILLS);

function SkillSelect({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <select className={input} value={value} onChange={(e) => onChange(e.target.value)}>
      {skillKeys.map((k) => <option key={k} value={k}>{SKILLS[k]}</option>)}
    </select>
  );
}

// UC10
function Accounts({ me }: { me: User }) {
  const users = data.list("users");
  return (
    <div className={`${card} overflow-x-auto`}>
      <table className="w-full text-sm">
        <thead><tr className="text-left text-muted-foreground"><th className="py-2">Nama</th><th>Email</th><th>Peran</th><th>Asesmen</th><th /></tr></thead>
        <tbody className="divide-y divide-border">
          {users.map((u) => (
            <tr key={u.id}>
              <td className="py-3 font-medium">{u.name}</td>
              <td>{u.email}</td>
              <td>
                <select className="rounded-md border border-input bg-background px-2 py-1" value={u.role} disabled={u.id === me.id}
                  onChange={(e) => data.updateUser(u.id, { role: e.target.value as Role })}>
                  <option value="STUDENT">STUDENT</option><option value="ADMIN">ADMIN</option>
                </select>
              </td>
              <td>{assessments.history(u.id).length}</td>
              <td className="text-right">
                {u.id !== me.id && (
                  <button aria-label={`Hapus ${u.name}`} className="text-destructive" onClick={() => confirm(`Hapus akun ${u.name}?`) && data.remove("users", u.id)}><Trash2 className="h-4 w-4" /></button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// UC11
function Professions() {
  const list = data.list("professions");
  const blank = (): Profession => ({ id: 0, name: "", description: "", targets: Object.fromEntries(skillKeys.map((k) => [k, 60])), weights: Object.fromEntries(skillKeys.map((k) => [k, 1])) });
  const [edit, setEdit] = useState<Profession | null>(null);
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">Sistem merekomendasikan 3 teratas dari {list.length} profesi.</p>
        <button className={btn} onClick={() => setEdit(blank())}>Tambah profesi</button>
      </div>
      {edit && (
        <div className={`${card} space-y-3`}>
          <input className={input} placeholder="Nama profesi" value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} />
          <textarea className={input} placeholder="Deskripsi" value={edit.description} onChange={(e) => setEdit({ ...edit, description: e.target.value })} />
          <div className="grid gap-3 sm:grid-cols-2">
            {skillKeys.map((k) => (
              <div key={k} className="grid grid-cols-[minmax(0,1fr)_5rem_4rem] items-center gap-2 text-sm">
                <span className="truncate">{SKILLS[k]}</span>
                <input aria-label={`Target ${SKILLS[k]}`} type="number" min={0} max={100} className={input} value={edit.targets[k] ?? 0}
                  onChange={(e) => setEdit({ ...edit, targets: { ...edit.targets, [k]: Number(e.target.value) } })} />
                <input aria-label={`Bobot ${SKILLS[k]}`} type="number" min={0} max={5} className={input} value={edit.weights[k] ?? 1}
                  onChange={(e) => setEdit({ ...edit, weights: { ...edit.weights, [k]: Number(e.target.value) } })} />
              </div>
            ))}
          </div>
          <p className="text-xs text-muted-foreground">Kolom: target skor (0–100) · bobot kepentingan (0–5)</p>
          <div className="flex gap-2">
            <button className={btn} disabled={!edit.name.trim()} onClick={() => { data.upsert("professions", edit); setEdit(null); }}>Simpan</button>
            <button className={btnGhost} onClick={() => setEdit(null)}>Batal</button>
          </div>
        </div>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        {list.map((p) => (
          <div key={p.id} className={card}>
            <div className="flex items-start justify-between gap-2">
              <div><h3 className="font-semibold">{p.name}</h3><p className="text-sm text-muted-foreground">{p.description}</p></div>
              <div className="flex shrink-0 gap-2">
                <button className={btnGhost} onClick={() => setEdit(p)}>Ubah</button>
                <button aria-label={`Hapus ${p.name}`} className="text-destructive" onClick={() => confirm("Hapus profesi?") && data.remove("professions", p.id)}><Trash2 className="h-4 w-4" /></button>
              </div>
            </div>
            <div className="mt-3 flex flex-wrap gap-2 text-xs">
              {skillKeys.map((k) => <span key={k} className="rounded-full bg-muted px-2 py-1">{SKILLS[k]}: {p.targets[k] ?? 0} ×{p.weights[k] ?? 1}</span>)}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// UC12 & UC13 – daftar sederhana dengan skill
function SimpleList<T extends Question | Activity>({ table, rows, label, extra }: {
  table: "questions" | "activities"; rows: T[]; label: (r: T) => string;
  extra?: { key: "type"; placeholder: string };
}) {
  const [text, setText] = useState("");
  const [skill, setSkill] = useState(skillKeys[0] ?? "");
  const [type, setType] = useState("Kursus");
  function add() {
    if (!text.trim()) return;
    if (table === "questions") data.upsert("questions", { id: 0, text: text.trim().slice(0, 300), skill });
    else data.upsert("activities", { id: 0, title: text.trim().slice(0, 200), skill, type: type.trim() || "Kursus" });
    setText("");
  }
  return (
    <div className="space-y-4">
      <div className={`${card} grid gap-3 md:grid-cols-[minmax(0,1fr)_14rem_auto]`}>
        <input className={input} placeholder={table === "questions" ? "Pernyataan Likert baru" : "Judul kegiatan"} value={text} onChange={(e) => setText(e.target.value)} />
        <div className="flex gap-2">
          <SkillSelect value={skill} onChange={setSkill} />
          {extra && <input className={input} placeholder={extra.placeholder} value={type} onChange={(e) => setType(e.target.value)} />}
        </div>
        <button className={btn} onClick={add}>Tambah</button>
      </div>
      <div className={`${card} divide-y divide-border p-0`}>
        {rows.map((r) => (
          <div key={r.id} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-6 py-3">
            <div className="min-w-0">
              <p className="text-sm font-medium">{label(r)}</p>
              <p className="text-xs text-muted-foreground">{SKILLS[r.skill] ?? r.skill}{"type" in r ? ` · ${r.type}` : ""}</p>
            </div>
            <button aria-label="Hapus" className="text-destructive" onClick={() => data.remove(table, r.id)}><Trash2 className="h-4 w-4" /></button>
          </div>
        ))}
      </div>
    </div>
  );
}

export function AdminPage() {
  useDataVersion();
  const [tab, setTab] = useState<Tab>("akun");
  return (
    <Guard role="ADMIN">
      {(me) => (
        <main className="mx-auto max-w-6xl px-4 py-10">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <h1 className="text-3xl font-bold">Panel Admin</h1>
            <button className={btnGhost} onClick={() => confirm("Kembalikan semua data ke awal?") && data.reset()}>Reset data demo</button>
          </div>
          <div className="mt-6 grid grid-cols-2 gap-4 md:grid-cols-4">
            {[["Pengguna", data.list("users").length], ["Asesmen", assessments.all().length], ["Pertanyaan", data.list("questions").length], ["Kegiatan", data.list("activities").length]].map(([l, v]) => (
              <div key={l} className="rounded-2xl bg-ink p-5 text-ink-foreground"><p className="text-sm opacity-70">{l}</p><p className="text-3xl font-bold">{v}</p></div>
            ))}
          </div>
          <div className="mt-8 flex gap-2 overflow-x-auto border-b border-border">
            {TABS.map(([k, l]) => (
              <button key={k} onClick={() => setTab(k)} className={`shrink-0 border-b-2 px-4 py-2 text-sm font-medium ${tab === k ? "border-primary text-primary" : "border-transparent text-muted-foreground"}`}>{l}</button>
            ))}
          </div>
          <div className="mt-6">
            {tab === "akun" && <Accounts me={me} />}
            {tab === "profesi" && <Professions />}
            {tab === "instrumen" && <SimpleList table="questions" rows={data.list("questions")} label={(r) => r.text} />}
            {tab === "kegiatan" && <SimpleList table="activities" rows={data.list("activities")} label={(r) => r.title} extra={{ key: "type", placeholder: "Jenis" }} />}
          </div>
        </main>
      )}
    </Guard>
  );
}
