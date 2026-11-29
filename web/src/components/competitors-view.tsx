"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { SwordsIcon } from "lucide-react";

import { EvidenceBadge } from "@/components/badges";
import { LoadError } from "@/components/load-error";
import { BrandHeadline } from "@/components/brand-headline";
import { FORMAT_LABELS, GOAL_LABELS, getJSON, type Benchmark, type FeedMetrics } from "@/lib/api";

const ROWS: { label: string; value: (m: FeedMetrics) => string }[] = [
  { label: "Objava u uzorku", value: (m) => String(m.posts) },
  { label: "Reelovi", value: (m) => String(m.reels) },
  { label: "Slike i karuseli", value: (m) => String(m.photo_or_carousel) },
  { label: "Opis, medijan znakova", value: (m) => String(m.caption_median) },
  { label: "Emoji po opisu, medijan", value: (m) => String(m.emoji_median) },
  { label: "Objave s „vi“ / s „ti“", value: (m) => `${m.vi_posts} / ${m.ti_posts}` },
  { label: "Suradnje", value: (m) => String(m.collab_posts) },
  { label: "Najčešći hashtagovi", value: (m) => m.top_hashtags.slice(0, 4).join(" ") || "—" },
];

/** The competitor benchmark (D41) as a page: what code measured on both feeds, what the AI analysis concluded, and
 * how each planned post differs. */
export function CompetitorsView() {
  const [b, setB] = useState<Benchmark | null | undefined>(undefined);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    getJSON<Benchmark | null>("/api/competitors").then(setB).catch((e) => setError((e as Error).message));
  }, []);
  const intro = (
    <div className="flex flex-col gap-2">
      <BrandHeadline text="Konkurencija" className="text-4xl" />
      <p className="max-w-3xl text-sm text-muted-foreground">
        Isti dokazi kao za brend (snimke zaslona i opisi koje daje čovjek; Instagram se ne preuzima). Kod mjeri oba
        feeda, AI analiza ih uspoređuje (DIM-12), a plan za svaku objavu mora reći po čemu se razlikuje.
        {b && (
          <>
            {" "}Prikazano je najnovije pokretanje s konkurentima:{" "}
            <Link href={`/run/?id=${b.run}`} className="underline">{b.run}</Link> (analiza i plan).
          </>
        )}
      </p>
    </div>
  );
  const howTo = (
    <div className="max-w-3xl rounded-xl border border-border bg-paper p-4 text-sm">
      <p className="font-bold">Kako dodati konkurenta</p>
      <ol className="mt-1 list-decimal pl-5 text-muted-foreground">
        <li>U brif projekta upišite <code>competitors</code>: Instagram profil, mapu dokaza i zašto baš taj konkurent (najviše 3).</li>
        <li>
          Snimke zaslona i <code>posts.yaml</code> konkurenta spremite u <code>inputs/&lt;projekt&gt;/competitors/&lt;profil&gt;/</code>,
          kao za brend; Instagram se ne preuzima.
        </li>
        <li>Pokrenite recept s tim brifom: ovdje se prikazuje usporedba iz najnovijeg pokretanja s konkurentima.</li>
      </ol>
      <p className="mt-1 text-xs text-muted-foreground">
        Pretraga konkurenata nije ugrađena; prijedlozi konkurenata od AI-ja u planu su za sljedeću verziju.
      </p>
    </div>
  );
  if (error)
    return (
      <div className="flex flex-col gap-4">
        {intro}
        <LoadError message={error} />
      </div>
    );
  if (b === undefined) return <p className="text-sm text-muted-foreground">Učitavanje…</p>;
  if (b === null)
    return (
      <div className="flex flex-col gap-4">
        {intro}
        <p className="text-sm">
          Još nema pokretanja s konkurentima: dodajte ih u brif (<code>competitors</code>, D41) s istim dokazima kao za brend.
        </p>
        {howTo}
      </div>
    );
  return (
    <div className="flex flex-col gap-8">
      {intro}
      <div className="grid gap-4 md:grid-cols-[1fr_2fr]">
        {b.competitors.map((c) => (
          <div key={c.handle} className="flex h-fit flex-col gap-2 rounded-2xl bg-ink p-5 text-paper">
            <SwordsIcon className="size-5 text-brand" />
            <p className="text-lg font-extrabold">@{c.handle}</p>
            <p className="text-sm text-paper/70">{c.note}</p>
            {c.cta[0] && <p className="text-xs text-paper/50">Poziv na akciju: „{c.cta[0]}“</p>}
          </div>
        ))}
        <div className="overflow-hidden rounded-2xl border border-border bg-paper">
          <table className="w-full text-sm">
            <thead className="bg-background text-left text-[11px] uppercase tracking-wide text-muted-foreground">
              <tr>
                <th className="px-4 py-2.5 font-bold">Mjera (kod)</th>
                <th className="px-4 py-2.5 font-bold text-brand">@{b.brand.handle}</th>
                {b.competitors.map((c) => <th key={c.handle} className="px-4 py-2.5 font-bold">@{c.handle}</th>)}
              </tr>
            </thead>
            <tbody>
              {ROWS.map((r) => (
                <tr key={r.label} className="border-t border-border">
                  <td className="px-4 py-2 text-muted-foreground">{r.label}</td>
                  <td className="px-4 py-2 font-semibold tabular-nums">{r.value(b.brand)}</td>
                  {b.competitors.map((c) => <td key={c.handle} className="px-4 py-2 tabular-nums">{r.value(c)}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <section className="flex flex-col gap-3">
        <BrandHeadline text="Što je *AI analiza* zaključila" className="text-2xl" as="h2" />
        {b.findings.map((f) => (
          <div key={f.id} className="flex gap-3 rounded-xl border border-border bg-paper p-4 text-sm">
            <span className="shrink-0 font-bold tabular-nums text-muted-foreground">{f.id}</span>
            <span className="flex-1">{f.statement}</span>
            <EvidenceBadge status={f.status} className="h-fit shrink-0" />
          </div>
        ))}
      </section>
      <section className="flex flex-col gap-3">
        <BrandHeadline text="Po čemu se *objave razlikuju*" className="text-2xl" as="h2" />
        <div className="grid gap-4 lg:grid-cols-3">
          {b.plan.map((p, i) => (
            <div key={p.id} className="flex flex-col gap-2 rounded-2xl border border-border bg-paper p-5">
              <span className="text-[10px] font-extrabold uppercase text-muted-foreground">
                Objava {i + 1} · {FORMAT_LABELS[p.format] ?? p.format} · {GOAL_LABELS[p.goal] ?? p.goal}
              </span>
              <p className="font-extrabold">{p.title}</p>
              <p className="text-sm text-ink/80">{p.differs ?? "—"}</p>
            </div>
          ))}
        </div>
      </section>
      {howTo}
    </div>
  );
}
