import { Link, useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import { Menu, X } from "lucide-react";
import { Logo } from "./Logo";
import { useSession } from "@/services/use-session";
import { auth } from "@/services/storage";

export function SiteHeader() {
  const { user } = useSession();
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();
  const link = "rounded-md px-3 py-2 text-sm font-medium text-muted-foreground hover:text-foreground";
  const active = { className: "text-primary" };

  const items = !user ? (
    <>
      <Link to="/login" className={link} activeProps={active}>Masuk</Link>
      <Link to="/register" className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:bg-primary/90">Daftar</Link>
    </>
  ) : (
    <>
      {user.role === "STUDENT" ? (
        <>
          <Link to="/dashboard" className={link} activeProps={active}>Dashboard</Link>
          <Link to="/asesmen" className={link} activeProps={active}>Asesmen</Link>
          <Link to="/profil" className={link} activeProps={active}>Profil</Link>
        </>
      ) : (
        <Link to="/admin" className={link} activeProps={active}>Panel Admin</Link>
      )}
      <button
        className="rounded-lg border border-border px-4 py-2 text-sm font-medium hover:bg-muted"
        onClick={() => { auth.logout(); setOpen(false); void navigate({ to: "/" }); }}
      >Keluar</button>
    </>
  );

  return (
    <header className="sticky top-0 z-30 border-b border-border bg-background/90 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
        <Link to="/"><Logo /></Link>
        <nav className="hidden items-center gap-1 md:flex">{items}</nav>
        <button className="md:hidden" aria-label="Menu" onClick={() => setOpen(!open)}>{open ? <X /> : <Menu />}</button>
      </div>
      {open && <nav className="flex flex-col gap-1 border-t border-border p-4 md:hidden" onClick={() => setOpen(false)}>{items}</nav>}
    </header>
  );
}
