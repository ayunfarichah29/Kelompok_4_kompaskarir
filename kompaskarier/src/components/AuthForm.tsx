import { Link, useNavigate } from "@tanstack/react-router";
import { useState, type FormEvent } from "react";
import { z } from "zod";
import { auth } from "@/services/storage";
import { btn, card, input } from "./Guard";

const schema = z.object({
  name: z.string().trim().min(2, "Nama minimal 2 karakter").max(100),
  email: z.string().trim().email("Email tidak valid").max(255),
  password: z.string().min(6, "Kata sandi minimal 6 karakter").max(100),
});

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const isReg = mode === "register";

  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const v = { name: String(f.get("name") ?? "User"), email: String(f.get("email") ?? ""), password: String(f.get("password") ?? "") };
    try {
      const parsed = schema.safeParse(v);
      if (!parsed.success) throw new Error(parsed.error.issues[0]?.message ?? "Data tidak valid");
      const u = isReg ? auth.register(parsed.data.name, parsed.data.email, parsed.data.password) : auth.login(v.email, v.password);
      void navigate({ to: u.role === "ADMIN" ? "/admin" : "/dashboard" });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Terjadi kesalahan");
    }
  }

  return (
    <main className="flex min-h-[calc(100vh-4rem)] items-center justify-center bg-muted px-4 py-12">
      <form onSubmit={submit} className={`${card} w-full max-w-md space-y-4`}>
        <h1 className="text-2xl font-bold">{isReg ? "Buat akun mahasiswa" : "Masuk ke KompasKarier"}</h1>
        {isReg && (
          <label className="block text-sm font-medium">Nama lengkap<input name="name" className={`${input} mt-1`} required /></label>
        )}
        <label className="block text-sm font-medium">Email<input name="email" type="email" className={`${input} mt-1`} required /></label>
        <label className="block text-sm font-medium">Kata sandi<input name="password" type="password" className={`${input} mt-1`} required /></label>
        {error && <p className="rounded-lg bg-destructive/10 p-3 text-sm text-destructive">{error}</p>}
        <button className={`${btn} w-full`}>{isReg ? "Daftar" : "Masuk"}</button>
        <p className="text-center text-sm text-muted-foreground">
          {isReg ? "Sudah punya akun? " : "Belum punya akun? "}
          <Link to={isReg ? "/login" : "/register"} className="font-semibold text-primary">{isReg ? "Masuk" : "Daftar"}</Link>
        </p>
        {!isReg && (
          <div className="rounded-lg bg-primary-soft p-3 text-xs text-accent-foreground">
            Akun demo — Admin: admin@kompaskarier.id / admin123 · Mahasiswa: mahasiswa@kompaskarier.id / mahasiswa123
          </div>
        )}
      </form>
    </main>
  );
}
