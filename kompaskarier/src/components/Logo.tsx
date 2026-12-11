export function Logo() {
  return (
    <span className="inline-flex items-center gap-2 font-extrabold tracking-tight text-foreground">
      <svg viewBox="0 0 32 32" className="h-8 w-8" aria-hidden>
        <rect width="32" height="32" rx="8" className="fill-primary" />
        <circle cx="16" cy="16" r="9" fill="none" className="stroke-primary-foreground" strokeWidth="2" />
        <path d="M16 9l3 7-3 7-3-7z" className="fill-primary-foreground" />
      </svg>
      Kompas<span className="text-primary">Karier</span>
    </span>
  );
}
