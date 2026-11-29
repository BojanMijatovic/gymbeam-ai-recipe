"use client";

import { useEffect, useState } from "react";
import { UserPenIcon } from "lucide-react";

import { BrandHeadline } from "@/components/brand-headline";
import { getJSON } from "@/lib/api";
import { cn } from "@/lib/utils";

interface Edit {
  gate: string;
  what: string;
  file: string;
  lines: string[];
  more: number;
}

/** W6 — the human in the loop: what a person changed at the gates, as the stored diffs against the AI's version. */
export function HumanEdits({ runId }: { runId: string }) {
  const [edits, setEdits] = useState<Edit[] | null>(null);
  useEffect(() => {
    getJSON<Edit[]>(`/api/runs/${runId}/edits`).then(setEdits).catch(() => setEdits([]));
  }, [runId]);
  if (!edits || edits.length === 0) return null;
  return (
    <section className="flex flex-col gap-4 rounded-2xl border border-border bg-paper p-6">
      <BrandHeadline text="Što je *čovjek* promijenio" className="text-2xl" as="h2" />
      <p className="text-sm text-muted-foreground">
        Izmjene na kapijama, spremljene kao diff naspram AI prijedloga: recept ne ovisi ni o jednoj nezabilježenoj
        ručnoj doradi.
      </p>
      <div className="grid items-start gap-3 md:grid-cols-2">
        {edits.map((e) => (
          <details key={e.file} className="group rounded-xl bg-background p-3" open={e.gate === "Gate A"}>
            <summary className="flex cursor-pointer items-center gap-2 text-sm font-bold">
              <UserPenIcon className="size-4 text-brand" />
              <span className="rounded-full bg-ink px-2 py-0.5 text-[10px] font-extrabold uppercase text-paper">{e.gate}</span>
              {e.what}
              <span className="ml-auto text-[11px] font-normal text-muted-foreground">{e.lines.length + e.more} redaka</span>
            </summary>
            <pre className="mt-2 max-h-72 overflow-auto rounded-lg bg-paper p-2 text-[11px] leading-relaxed">
              {e.lines.map((line, i) => (
                <span key={i} className={cn("block whitespace-pre-wrap px-1",
                  line.startsWith("+") ? "bg-ok/10 text-ok" : "bg-bad/10 text-bad")}>
                  {line}
                </span>
              ))}
              {e.more > 0 && <span className="block px-1 text-muted-foreground">… još {e.more} redaka u {e.file}</span>}
            </pre>
          </details>
        ))}
      </div>
    </section>
  );
}
