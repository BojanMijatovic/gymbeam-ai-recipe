"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { TriangleAlertIcon } from "lucide-react";

import { EXPECTED_API_VERSION, getJSON, type Health } from "@/lib/api";
import { cn } from "@/lib/utils";

const TABS = [
  { href: "/", label: "Pokretanja", match: (p: string) => p === "/" || p.startsWith("/run") },
  { href: "/projects/", label: "Projekti", match: (p: string) => p.startsWith("/projects") },
  { href: "/competitors/", label: "Konkurencija", match: (p: string) => p.startsWith("/competitors") },
  { href: "/settings/", label: "Postavke", match: (p: string) => p.startsWith("/settings") },
  { href: "/docs/", label: "Dokumentacija", match: (p: string) => p.startsWith("/docs") },
];

function Tabs() {
  const path = usePathname() ?? "/";
  return (
    <nav className="mx-auto flex w-full max-w-6xl gap-1 overflow-x-auto px-6">
      {TABS.map((t) => (
        <Link key={t.href} href={t.href}
          className={cn("whitespace-nowrap border-b-2 px-3 py-2.5 text-sm font-bold transition",
            t.match(path) ? "border-brand text-ink" : "border-transparent text-muted-foreground hover:text-ink")}>
          {t.label}
        </Link>
      ))}
    </nav>
  );
}

/** Header and the server's health: a real AI run needs Claude Code on PATH and a server started outside Claude Code. */
export function AppShell({ children }: { children: React.ReactNode }) {
  const [health, setHealth] = useState<Health | null>(null);
  useEffect(() => {
    getJSON<Health>("/api/health").then(setHealth).catch(() => setHealth(null));
  }, []);
  const warn = health && (health.nested_session || !health.claude_on_path);
  const stale = health && health.api_version !== EXPECTED_API_VERSION;
  return (
    <div className="flex min-h-full flex-1 flex-col">
      <header className="sticky top-0 z-20 border-b border-border bg-paper/90 backdrop-blur">
        <div className="mx-auto flex h-14 w-full max-w-6xl items-center justify-between px-6">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="grid size-8 place-items-center rounded-lg bg-brand text-ink">
              <svg viewBox="0 0 64 64" className="size-5" aria-hidden>
                <path d="M32 12l4.6 13.4L50 30l-13.4 4.6L32 48l-4.6-13.4L14 30l13.4-4.6z" fill="currentColor" />
              </svg>
            </span>
            <span className="text-sm font-extrabold uppercase tracking-tight">
              AI recept <span className="text-muted-foreground">· GymBeam HR</span>
            </span>
          </Link>
          <span className="hidden text-xs text-muted-foreground sm:block">
            claude-opus-5-5 · isti recept kao u terminalu
          </span>
        </div>
        <Tabs />
      </header>
      {stale && (
        <div className="border-b border-bad/30 bg-bad/10">
          <div className="mx-auto flex max-w-6xl items-start gap-2 px-6 py-2 text-xs text-bad">
            <TriangleAlertIcon className="mt-0.5 size-4 shrink-0" />
            Poslužitelj radi sa starijim kodom od sučelja, pa neke kartice ne mogu učitati podatke. Zaustavite ga
            (Ctrl+C u njegovom Terminalu) i ponovno pokrenite <code>uv run recipe app</code>.
          </div>
        </div>
      )}
      {warn && (
        <div className="border-b border-warn/30 bg-warn/10">
          <div className="mx-auto flex max-w-6xl items-start gap-2 px-6 py-2 text-xs text-warn">
            <TriangleAlertIcon className="mt-0.5 size-4 shrink-0" />
            {health?.nested_session
              ? "Server je pokrenut iz Claude Code sesije, pa pravi AI koraci ne mogu raditi (ugniježđena sesija). Demo bez AI radi; za pravi AI pokrenite `uv run recipe app` u običnom terminalu."
              : "Claude Code (`claude`) nije pronađen. Demo bez AI radi; za pravi AI instalirajte Claude Code i prijavite se."}
          </div>
        </div>
      )}
      <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col px-6 py-8">{children}</main>
      <footer className="border-t border-border py-4 text-center text-[11px] text-muted-foreground">
        Činjenice su doslovni citati sa stranica proizvoda, provjereni kodom · ocjene su AI recenzenta, ne ljudi
      </footer>
    </div>
  );
}
