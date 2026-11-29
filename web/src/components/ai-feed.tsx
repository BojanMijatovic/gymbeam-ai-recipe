import { SparklesIcon } from "lucide-react";

import type { FeedItem } from "@/lib/api";

/** W1 — the live AI feed: every call as it happens, and a short excerpt of what Claude returned. */
export function AiFeed({ items, running }: { items: FeedItem[]; running: boolean }) {
  // While a run works the newest call is on top; a finished run reads in order, from the facts to the review.
  const latest = running ? [...items].reverse() : items;
  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="flex items-center gap-2 text-xs font-extrabold uppercase tracking-[0.18em] text-paper">
          <span className="relative flex size-2.5">
            {running && <span className="absolute inline-flex size-full animate-ping rounded-full bg-brand opacity-75" />}
            <span className="relative inline-flex size-2.5 rounded-full bg-brand" />
          </span>
          AI {running ? "upravo radi" : "je odradio"}
        </span>
        <span className="text-xs text-paper/50 tabular-nums">{items.length} poziva</span>
      </div>
      {latest.length === 0 && <p className="text-sm text-paper/60">Čeka prvi AI poziv: brif i preuzimanje stranica rade bez AI-ja.</p>}
      <ol className="flex max-h-120 flex-col gap-2 overflow-y-auto pr-1">
        {latest.map((c) => (
          <li key={`${c.task}/${c.key}/${c.started_at}`} className="rounded-xl border border-paper/10 bg-paper/5 p-3">
            <div className="flex items-start justify-between gap-3">
              <span className="flex items-center gap-2 text-sm font-bold text-paper">
                <SparklesIcon className="size-3.5 text-brand" />
                {c.label}
                <span className="font-normal text-paper/40">{c.key}</span>
              </span>
              {c.model !== "stub" && (
                <span className="shrink-0 text-[10px] text-paper/50 tabular-nums">
                  {c.seconds}s · {c.tokens.out ?? 0} tok.{c.cost_usd ? ` · $${c.cost_usd.toFixed(2)}` : ""}
                </span>
              )}
            </div>
            <p className="mt-0.5 text-[10px] text-paper/40">
              {c.model === "stub"
                ? `demo · snimljeni odgovor isporučenog pokretanja · effort ${c.effort}`
                : `${c.model} · effort ${c.effort}`}
              {c.images ? ` · ${c.images} slika` : ""}
            </p>
            <ul className="mt-1.5 flex flex-col gap-0.5">
              {c.excerpt.map((line, n) => (
                <li key={n} className="text-xs leading-snug text-paper/80">{line.replace(/\*/g, "")}</li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </div>
  );
}
