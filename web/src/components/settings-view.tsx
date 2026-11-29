"use client";

import { useEffect, useState } from "react";
import { CheckIcon, XIcon } from "lucide-react";

import { BrandHeadline } from "@/components/brand-headline";
import { LoadError } from "@/components/load-error";
import { TASK_NAMES } from "@/components/settings-labels";
import { getJSON, type Health } from "@/lib/api";

interface SettingsInfo {
  provider: string;
  recipe_yaml: {
    defaults?: { model?: string };
    tasks?: Record<string, { effort?: string; model?: string }>;
    llm?: Record<string, number>;
    qa?: Record<string, number>;
    fetch?: Record<string, string | number>;
    instagram?: Record<string, number>;
  };
}

function Row({ k, v }: { k: string; v: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-border py-2 text-sm last:border-0">
      <span className="text-muted-foreground">{k}</span>
      <span className="text-right font-semibold">{v}</span>
    </div>
  );
}

function Flag({ ok, yes, no }: { ok: boolean; yes: string; no: string }) {
  return (
    <span className={ok ? "flex items-center gap-1 text-ok" : "flex items-center gap-1 text-warn"}>
      {ok ? <CheckIcon className="size-3.5" /> : <XIcon className="size-3.5" />} {ok ? yes : no}
    </span>
  );
}

/** The recipe's settings, read-only: what recipe.yaml and .env say, and whether this server can run real AI. */
export function SettingsView() {
  const [s, setS] = useState<SettingsInfo | null>(null);
  const [h, setH] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    getJSON<SettingsInfo>("/api/settings").then(setS).catch((e) => setError((e as Error).message));
    getJSON<Health>("/api/health").then(setH).catch(() => setH(null));
  }, []);
  const y = s?.recipe_yaml ?? {};
  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-2">
        <BrandHeadline text="Postavke" className="text-4xl" />
        <p className="max-w-3xl text-sm text-muted-foreground">
          Samo za čitanje: recept se podešava u <code>recipe.yaml</code> i <code>.env</code>, kao i u terminalu, pa su
          postavke dio predaje i ponovljive. Model za jedno pokretanje bira se na kartici Pokretanja (<code>--model</code>).
        </p>
      </div>
      {error && <LoadError message={error} />}
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-2xl border border-border bg-paper p-5">
          <h2 className="mb-2 text-sm font-extrabold uppercase">AI: model i napor po zadatku</h2>
          <Row k="Model (recipe.yaml)" v={y.defaults?.model ?? "—"} />
          <Row k="Pružatelj (.env)" v={s?.provider ?? "—"} />
          {Object.entries(y.tasks ?? {}).map(([task, cfg]) => (
            <Row key={task} k={TASK_NAMES[task] ?? task} v={`${cfg.model ?? y.defaults?.model ?? ""} · ${cfg.effort ?? "—"}`} />
          ))}
          <Row k="Vrijeme za jedan AI poziv" v={`${y.llm?.timeout_s ?? "—"} s`} />
          <Row k="Ponovni pokušaji · popravci sheme" v={`${y.llm?.retries ?? "—"} · ${y.llm?.schema_repairs ?? "—"}`} />
        </section>
        <section className="rounded-2xl border border-border bg-paper p-5">
          <h2 className="mb-2 text-sm font-extrabold uppercase">Provjere i preuzimanje</h2>
          <Row k="Popravak po objavi (QA)" v={String(y.qa?.fix_retries_per_post ?? "—")} />
          <Row k="AI ocjena: svaka ≥ · prosjek ≥" v={`${y.qa?.rubric_min_each ?? "—"} · ${y.qa?.rubric_min_mean ?? "—"}`} />
          <Row k="Najviše hashtagova" v={String(y.instagram?.max_hashtags ?? "—")} />
          <Row k="Razmak između zahtjeva istom sajtu" v={`${y.fetch?.min_interval_s ?? "—"} s`} />
          <Row k="User-Agent (robots.txt se poštuje)" v={String(y.fetch?.user_agent ?? "—")} />
        </section>
        <section className="rounded-2xl border border-border bg-paper p-5 lg:col-span-2">
          <h2 className="mb-2 text-sm font-extrabold uppercase">Ovaj poslužitelj</h2>
          {h && (
            <>
              <Row k="Claude Code (claude) na PATH-u" v={<Flag ok={h.claude_on_path} yes="pronađen" no="nije pronađen: samo demo" />} />
              <Row k="Pokrenut izvan Claude Code sesije" v={<Flag ok={!h.nested_session} yes="da: pravi AI radi" no="ne: pravi AI ne može (ugniježđena sesija)" />} />
              <Row k="Sučelje izgrađeno (web/out)" v={<Flag ok={h.ui_built} yes="da" no="ne" />} />
              <Row k="Demo bez AI dostupan" v={<Flag ok={h.demo_available} yes="da" no="ne" />} />
              <Row k="Aktivno pokretanje" v={h.active_run ?? "nijedno"} />
            </>
          )}
        </section>
      </div>
    </div>
  );
}
