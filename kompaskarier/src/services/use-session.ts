import { useEffect, useState } from "react";
import { auth, type User } from "./storage";

/** Sesi pengguna; `ready` false sampai browser selesai memuat data. */
export function useSession() {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const sync = () => setUser(auth.current());
    sync();
    setReady(true);
    window.addEventListener("kk-change", sync);
    return () => window.removeEventListener("kk-change", sync);
  }, []);
  return { user, ready };
}

/** Memaksa render ulang ketika data berubah. */
export function useDataVersion() {
  const [v, setV] = useState(0);
  useEffect(() => {
    const f = () => setV((x) => x + 1);
    window.addEventListener("kk-change", f);
    return () => window.removeEventListener("kk-change", f);
  }, []);
  return v;
}
