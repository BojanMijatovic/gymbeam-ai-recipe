import { CheckIcon } from "lucide-react";

import type { RunStatus } from "@/lib/api";
import { cn } from "@/lib/utils";

const STEPS = ["Brend", "Analiza", "Plan", "Objave", "Isporuka"] as const;

/** Which of the five steps the run is in, from its phases and gates. */
export function stepIndex(s: RunStatus): number {
  const done = (name: string) => s.phases.find((p) => p.name === name)?.status === "done";
  if (s.step === "done") return 5;
  if (s.step === "gate_b" || done("production") || s.current === "production" || s.current === "qa") return 3;
  if (s.step === "gate_a" || done("plan") || s.current === "plan") return 2;
  if (done("brief") || s.current === "research" || s.current === "analysis") return 1;
  return 0;
}

export function Stepper({ status }: { status: RunStatus }) {
  const at = stepIndex(status);
  return (
    <ol className="flex flex-wrap items-center gap-2">
      {STEPS.map((label, i) => (
        <li key={label} className="flex items-center gap-2">
          <span
            className={cn(
              "flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-bold uppercase tracking-wide",
              i < at && "border-ink bg-ink text-paper",
              i === at && "border-brand bg-brand text-ink",
              i > at && "border-border bg-paper text-muted-foreground",
            )}
          >
            {i < at ? <CheckIcon className="size-3.5" /> : <span className="tabular-nums">{i + 1}</span>}
            {label}
          </span>
          {i < STEPS.length - 1 && <span className="h-px w-4 bg-border" />}
        </li>
      ))}
    </ol>
  );
}
