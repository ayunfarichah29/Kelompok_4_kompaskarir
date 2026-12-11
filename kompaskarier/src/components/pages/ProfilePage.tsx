import { useState, type FormEvent } from "react";
import { Guard, btn, card, input } from "../Guard";
import { data, type User } from "@/services/storage";

// UC02: Kelola Profil Mahasiswa
function Form({ user }: { user: User }) {
  const [saved, setSaved] = useState(false);
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    data.updateUser(user.id, {
      name: String(f.get("name")).trim().slice(0, 100) || user.name,
      nim: String(f.get("nim")).trim().slice(0, 20),
      university: String(f.get("university")).trim().slice(0, 120),
      semester: Number(f.get("semester")) || 1,
      bio: String(f.get("bio")).trim().slice(0, 500),
    });
    setSaved(true);
  }
  return (
    <form onSubmit={submit} className={`${card} space-y-4`} onChange={() => setSaved(false)}>
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="text-sm font-medium">Nama lengkap<input name="name" defaultValue={user.name} className={`${input} mt-1`} /></label>
        <label className="text-sm font-medium">Email<input value={user.email} disabled className={`${input} mt-1 opacity-60`} /></label>
        <label className="text-sm font-medium">NIM<input name="nim" defaultValue={user.nim ?? ""} className={`${input} mt-1`} /></label>
        <label className="text-sm font-medium">Semester<input name="semester" type="number" min={1} max={14} defaultValue={user.semester ?? 1} className={`${input} mt-1`} /></label>
      </div>
      <label className="block text-sm font-medium">Universitas<input name="university" defaultValue={user.university ?? ""} className={`${input} mt-1`} /></label>
      <label className="block text-sm font-medium">Minat & tujuan karier<textarea name="bio" rows={3} defaultValue={user.bio ?? ""} className={`${input} mt-1`} /></label>
      <div className="flex items-center gap-3"><button className={btn}>Simpan profil</button>{saved && <span className="text-sm text-success">Profil tersimpan.</span>}</div>
    </form>
  );
}

export function ProfilePage() {
  return (
    <Guard role="STUDENT">
      {(user) => (
        <main className="mx-auto max-w-3xl px-4 py-10">
          <h1 className="mb-6 text-3xl font-bold">Profil Mahasiswa</h1>
          <Form user={user} />
        </main>
      )}
    </Guard>
  );
}
