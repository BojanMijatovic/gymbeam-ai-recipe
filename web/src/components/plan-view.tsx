"use client";

import { useState } from "react";
import { CheckIcon, Loader2Icon } from "lucide-react";
import { toast } from "sonner";

import { EvidenceBadge } from "@/components/badges";
import { BrandHeadline } from "@/components/brand-headline";
import { FactChip } from "@/components/fact-chip";
import { Button } from "@/components/ui/button";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { FORMAT_LABELS, GOAL_LABELS, postJSON, type PlanPost, type RunStatus } from "@/lib/api";

/** Gate A: the AI's plan, every message tied to verified facts and every reason to the analysis' findings. */
export function PlanView({ runId, posts, status, onDone }: {
  runId: string;
  posts: PlanPost[];
  status: RunStatus;
  onDone: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const approve = async () => {
    setBusy(true);
    try {
      const r = await postJSON<{ decision: string }>(`/api/runs/${runId}/gate-a`, { action: "approve" });
      toast.success(r.decision === "edited" ? "Plan odobren s izmjenom (spremljena kao diff)" : "Plan odobren");
      onDone();
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <BrandHeadline text="Plan *triju objava*" className="text-4xl" as="h2" />
        <p className="max-w-3xl text-sm text-muted-foreground">
          AI je odabrao cilj, format i koncept za svaku objavu. Svaka poruka poziva se na činjenicu s doslovnim citatom
          (prijeđite mišem preko nje), a svaki razlog na nalaz analize brenda. Plan je na engleskom, kao i cijeli
          recept; tekst objava piše se na hrvatskom.
        </p>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        {posts.map((p, n) => (
          <article key={p.id} className="flex flex-col gap-4 rounded-2xl border border-border bg-paper p-5">
            <div className="flex items-center justify-between">
              <span className="rounded-full bg-ink px-2.5 py-1 text-[10px] font-extrabold uppercase text-paper">
                Objava {n + 1}
              </span>
              <span className="text-xs font-semibold text-muted-foreground">
                {FORMAT_LABELS[p.format] ?? p.format} · {GOAL_LABELS[p.goal] ?? p.goal}
              </span>
            </div>
            <h3 className="text-xl font-extrabold leading-tight">{p.title}</h3>
            <p className="text-sm text-ink/80">{p.summary}</p>
            <div className="flex flex-col gap-2">
              <p className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">Poruke i dokazi</p>
              {p.messages.map((m, i) => (
                <div key={i} className="flex flex-col gap-1">
                  <p className="text-sm">{m.text}</p>
                  <div className="flex flex-wrap gap-1">
                    {m.facts.map((f) => <FactChip key={f.id} runId={runId} fact={f} />)}
                  </div>
                </div>
              ))}
            </div>
            <div className="flex flex-col gap-2">
              <p className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">Zašto ova objava</p>
              {p.rationale.map((r, i) => (
                <div key={i} className="flex flex-col gap-1">
                  <p className="text-sm text-ink/80">{r.reason}</p>
                  <div className="flex flex-wrap gap-1">
                    {r.findings.map((f) => (
                      <Tooltip key={f.id}>
                        <TooltipTrigger asChild>
                          <span className="cursor-help rounded-full bg-stone px-2 py-0.5 text-[11px] font-bold tabular-nums">{f.id}</span>
                        </TooltipTrigger>
                        <TooltipContent className="max-w-sm">
                          <span className="flex flex-col gap-1">
                            <EvidenceBadge status={f.status} className="self-start" />
                            {f.statement}
                          </span>
                        </TooltipContent>
                      </Tooltip>
                    ))}
                  </div>
                </div>
              ))}
            </div>
            {p.kpi && <p className="mt-auto text-xs text-muted-foreground">KPI: {p.kpi}</p>}
          </article>
        ))}
      </div>
      <div className="sticky bottom-4 flex flex-col items-start gap-3 rounded-2xl bg-ink p-4 text-paper shadow-xl sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-paper/80">
          {status.read_only
            ? `Pokrenuto iz terminala: aplikacija ga samo prikazuje. Plan se odobrava u terminalu: uv run recipe approve --run runs/${runId} --gate plan`
            : status.demo
              ? "Demo: odobrenje primjenjuje autorovu izmjenu iz isporučenog pokretanja (jednokratni laboratorijski testovi izvan poruka o svakoj seriji). Izmjena se sprema kao diff."
              : "Gate A: odobrenjem počinje izrada objava. Odluka se bilježi u manifest."}
        </p>
        {!status.read_only && (
          <Button size="lg" className="h-11 shrink-0 rounded-full px-6 font-extrabold" onClick={approve} disabled={busy}>
            {busy ? <Loader2Icon className="animate-spin" /> : <CheckIcon />} Odobri plan
          </Button>
        )}
      </div>
    </div>
  );
}
