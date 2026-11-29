"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Loader2Icon, RefreshCwIcon, TimerIcon } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { getJSON, postJSON, type Health, type RunStatus } from "@/lib/api";
import { cn } from "@/lib/utils";

/** New posts from the same analysis (D59): the brief, research and analysis are reused and the new run starts at the
 * plan. Measured once with real AI (20261129-1716): 10 min instead of 18; the same brief gives the same topics in new
 * wording. */
export function ReuseAction({ status }: { status: RunStatus }) {
  const router = useRouter();
  const [health, setHealth] = useState<Health | null>(null);
  const [mode, setMode] = useState<"auto" | "gates">("auto");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    getJSON<Health>("/api/health").then(setHealth).catch(() => setHealth(null));
  }, []);
  const realPossible = Boolean(health?.claude_on_path && !health?.nested_session);
  const gymbeam = (status.brief ?? "").startsWith("inputs/gymbeam-hr/");
  const demo = status.demo || !realPossible;
  if (demo && !gymbeam) return null; // the demo replays GymBeam's recorded answers only
  const start = async () => {
    if (!demo && !window.confirm("Pravi AI: oko 10 minuta i oko $2,6 po API cijeni, kao u izmjerenom pokretanju (plan, tekst i pregled; analiza se ne ponavlja). Isti brif daje iste teme s novim tekstom. Pokrenuti?")) return;
    setBusy(true);
    try {
      const run = await postJSON<RunStatus>(`/api/runs/${status.id}/reuse`, { mode, demo });
      router.push(`/run/?id=${run.id}`);
    } catch (e) {
      toast.error((e as Error).message);
      setBusy(false);
    }
  };
  return (
    <section className="flex flex-col gap-4 rounded-2xl border-2 border-brand/40 bg-paper p-6 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex flex-col gap-1">
        <span className="flex items-center gap-2 text-lg font-extrabold uppercase">
          <RefreshCwIcon className="size-5 text-brand" /> Nove objave iz iste analize
        </span>
        <span className="text-sm text-muted-foreground">
          Brif, istraživanje i analiza ovog pokretanja se ponovno koriste; novo pokretanje kreće od plana. Isti brif (proizvodi,
          ciljevi, formati) daje iste teme s novim tekstom i slajdovima.
        </span>
        <span className="flex items-center gap-1.5 text-xs font-semibold">
          <TimerIcon className="size-3.5 text-brand" />
          {demo ? "Demo: oko 1 min, bez troška" : "Pravi AI, izmjereno: 10 min umjesto 18 i $2,6 umjesto $4,5 po API cijeni"}
        </span>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {(["auto", "gates"] as const).map((m) => (
          <button key={m} type="button" onClick={() => setMode(m)}
            className={cn("rounded-full border px-3 py-1.5 text-xs font-bold",
              mode === m ? "border-brand bg-brand text-ink" : "border-border")}>
            {m === "auto" ? "Automatski" : "S mojim provjerama"}
          </button>
        ))}
        <Button className="rounded-full font-extrabold" onClick={start} disabled={busy || !health}>
          {busy ? <Loader2Icon className="animate-spin" /> : <RefreshCwIcon />} Nove objave
        </Button>
      </div>
    </section>
  );
}
