import { Link } from "@tanstack/react-router";
import type { ReactNode } from "react";
import { useSession } from "@/services/use-session";
import type { Role, User } from "@/services/storage";

/** Membatasi halaman untuk peran tertentu (UC01: otorisasi). */
export function Guard({ role, children }: { role: Role; children: (u: User) => ReactNode }) {
  const { user, ready } = useSession();
  if (!ready) return <div className="p-10 text-center text-muted-foreground">Memuat…</div>;
  if (!user || user.role !== role)
    return (
      <div className="mx-auto max-w-md p-10 text-center">
        <h1 className="text-xl font-bold">Akses dibatasi</h1>
        <p className="mt-2 text-muted-foreground">Silakan masuk sebagai {role === "ADMIN" ? "admin" : "mahasiswa"} untuk membuka halaman ini.</p>
        <Link to="/login" className="mt-6 inline-block rounded-lg bg-primary px-5 py-2.5 font-semibold text-primary-foreground">Masuk</Link>
      </div>
    );
  return <>{children(user)}</>;
}

export const card = "rounded-2xl border border-border bg-card p-6";
export const input = "w-full rounded-lg border border-input bg-background px-3 py-2.5 text-sm outline-hidden focus:border-primary focus:ring-3 focus:ring-primary/15";
export const btn = "inline-flex items-center justify-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 disabled:opacity-50";
export const btnGhost = "inline-flex items-center justify-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium hover:bg-muted";

export function Bar({ value, className = "bg-primary" }: { value: number; className?: string }) {
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
      <div className={`h-full rounded-full ${className}`} style={{ width: `${Math.min(100, Math.max(0, value))}%` }} />
    </div>
  );
}
