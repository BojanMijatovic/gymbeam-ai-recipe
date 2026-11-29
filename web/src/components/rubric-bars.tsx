import { RUBRIC_LABELS } from "@/lib/api";
import { cn } from "@/lib/utils";

/** W4 — the AI reviewer's six rubric scores (1–5). Labelled as AI: the same model family scores what it wrote. */
export function RubricBars({ rubric, mean }: { rubric: Record<string, number>; mean?: number }) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-baseline justify-between">
        <span className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">AI ocjena</span>
        <span className="text-2xl font-extrabold tabular-nums">
          {mean?.toFixed(1)}
          <span className="text-sm text-muted-foreground">/5</span>
        </span>
      </div>
      {Object.keys(RUBRIC_LABELS).filter((k) => k in rubric).map((k) => [k, rubric[k]] as const).map(([k, v]) => (
        <div key={k} className="grid grid-cols-[5.5rem_1fr_1.5rem] items-center gap-2 text-xs">
          <span className="text-muted-foreground">{RUBRIC_LABELS[k] ?? k}</span>
          <span className="h-2 overflow-hidden rounded-full bg-stone">
            <span className={cn("block h-full rounded-full", v >= 4 ? "bg-ok" : v >= 3 ? "bg-warn" : "bg-bad")}
              style={{ width: `${(v / 5) * 100}%` }} />
          </span>
          <span className="text-right font-bold tabular-nums">{v}</span>
        </div>
      ))}
    </div>
  );
}
