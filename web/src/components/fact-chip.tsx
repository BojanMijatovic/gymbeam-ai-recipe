"use client";

import { useState } from "react";
import { ExternalLinkIcon, QuoteIcon } from "lucide-react";

import { EvidenceBadge } from "@/components/badges";
import { HoverCard, HoverCardContent, HoverCardTrigger } from "@/components/ui/hover-card";
import { getJSON, type Fact, type Proof } from "@/lib/api";

/** W3 — proof on hover: the fact's verbatim quote, highlighted in the saved text of the page it came from. */
export function FactChip({ runId, fact }: { runId: string; fact: Fact }) {
  const [proof, setProof] = useState<Proof | null>(null);
  const [failed, setFailed] = useState(false);
  const load = (open: boolean) => {
    if (open && !proof && !failed)
      getJSON<Proof>(`/api/runs/${runId}/proof/${fact.id}`).then(setProof).catch(() => setFailed(true));
  };
  const host = fact.url ? new URL(fact.url).host + new URL(fact.url).pathname.replace(/\.html$/, "") : "";
  return (
    <HoverCard openDelay={120} onOpenChange={load}>
      <HoverCardTrigger asChild>
        <button type="button"
          className="inline-flex max-w-full items-center gap-1 rounded-full border border-ok/30 bg-ok/5 px-2 py-0.5 text-left text-[11px] font-semibold text-ok hover:bg-ok/10">
          <QuoteIcon className="size-3 shrink-0" />
          <span className="shrink-0 whitespace-nowrap tabular-nums">{fact.id}</span>
          <span className="truncate font-normal text-ink/80">{fact.value}</span>
        </button>
      </HoverCardTrigger>
      <HoverCardContent className="w-104" align="start">
        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">
              Doslovan citat na stranici proizvoda
            </span>
            <EvidenceBadge status={fact.status} />
          </div>
          {proof?.match ? (
            <p className="text-sm leading-relaxed text-ink/80">
              …{proof.before.slice(-140)}
              <mark className="rounded bg-brand/25 px-0.5 font-semibold text-ink">{proof.match}</mark>
              {proof.after.slice(0, 140)}…
            </p>
          ) : (
            <p className="text-sm font-medium">„{fact.quote}“</p>
          )}
          {fact.url && (
            <a href={fact.url} target="_blank" rel="noreferrer"
              className="inline-flex items-center gap-1 text-xs text-muted-foreground underline">
              {host} <ExternalLinkIcon className="size-3" />
            </a>
          )}
          <p className="text-[11px] text-muted-foreground">Kod je provjerio da citat stoji na spremljenoj stranici.</p>
        </div>
      </HoverCardContent>
    </HoverCard>
  );
}
