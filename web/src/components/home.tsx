"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowRightIcon, BotIcon, CheckCircle2Icon, Loader2Icon, PlayIcon, ShieldCheckIcon, TriangleAlertIcon } from "lucide-react";
import { toast } from "sonner";

import { BrandHeadline } from "@/components/brand-headline";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Switch } from "@/components/ui/switch";
import {
  FORMAT_LABELS, GOAL_LABELS, getJSON, postJSON, type Brand, type FitCheck, type Health, type RunStatus,
} from "@/lib/api";
import { cn } from "@/lib/utils";

const OFFICIAL_RUN = "20261128-2123_gymbeam-hr"; // the delivered run (README, PDF), with the author's gate edits

export const STEP_LABELS: Record<string, string> = {
  running: "Radi",
  gate_a: "Čeka plan",
  gate_b: "Čeka objave",
  done: "Isporučeno",
  error: "Greška",
  stopped: "Zaustavljeno",
};

const MODES = [
  {
    id: "auto" as const,
    icon: BotIcon,
    title: "Automatski",
    text: "Jedan klik do triju objava. Kapije prolaze same samo ako nijedan blocker nije pao.",
  },
  {
    id: "gates" as const,
    icon: ShieldCheckIcon,
    title: "S mojim provjerama",
    text: "Staje na planu i na gotovim objavama: odobrite ih ili izmijenite opis prije isporuke.",
  },
];

export function Home() {
  const router = useRouter();
  const wanted = useSearchParams().get("brand");
  const [brands, setBrands] = useState<Brand[]>([]);
  const [runs, setRuns] = useState<RunStatus[]>([]);
  const [health, setHealth] = useState<Health | null>(null);
  const [mode, setMode] = useState<"auto" | "gates">("gates");
  const [demo, setDemo] = useState(false);
  const [model, setModel] = useState<"" | "sonnet">("");
  const [starting, setStarting] = useState(false);
  const [allRuns, setAllRuns] = useState(false);

  useEffect(() => {
    getJSON<Brand[]>("/api/brands").then(setBrands).catch(() => setBrands([]));
    getJSON<RunStatus[]>("/api/runs").then(setRuns).catch(() => setRuns([]));
    getJSON<Health>("/api/health")
      .then((h) => {
        setHealth(h);
        if (h.nested_session || !h.claude_on_path) setDemo(true); // real AI cannot run here
      })
      .catch(() => setHealth(null));
  }, []);

  const active = health?.active_run;
  useEffect(() => {
    if (!active) return;
    // While a run works the start button waits; it is enabled again as soon as that run ends, without a reload.
    const t = setInterval(() => {
      getJSON<Health>("/api/health").then(setHealth).catch(() => {});
      getJSON<RunStatus[]>("/api/runs").then(setRuns).catch(() => {});
    }, 3000);
    return () => clearInterval(t);
  }, [active]);

  // Without ?brand=, the project of the newest run: a new project does not change the start screen under the author.
  const recent = brands.find((b) => runs[0]?.brief?.startsWith(`inputs/${b.slug}/`));
  const brand = brands.find((b) => b.slug === wanted) ?? recent ?? brands[0];
  const demoPossible = Boolean(health?.demo_available && brand?.demo);
  const busy = health?.active_run;

  const noEvidence = Boolean(brand?.evidence && !brand.evidence.posts_yaml);

  async function start() {
    if (!brand) return;
    const real = !(demo && demoPossible);
    // Before a real run, the same shop check as on Projekti: a shop the recipe cannot read would waste the run.
    let shop = "";
    if (real && brand.products[0]) {
      setStarting(true);
      try {
        const fit = await postJSON<FitCheck>("/api/projects/check", { website_url: brand.website, product_url: brand.products[0] });
        if (!fit.ok) shop = `\n\nProvjera trgovine nije prošla (${fit.checks.filter((c) => !c.passed).map((c) => (c.detail ? `${c.label}: ${c.detail}` : c.label)).join("; ")}): ` +
          "run ne bi imao činjenica o proizvodu s doslovnim citatom.";
      } catch (e) {
        shop = `\n\nProvjera trgovine nije uspjela: ${(e as Error).message}`;
      } finally {
        setStarting(false);
      }
    }
    // A real run is confirmed, like „Nove objave“: one click would otherwise start about 18 minutes of real AI.
    if (real && !window.confirm(
      "Pokrenuti pravi AI? Cijeli run izmjereno traje oko 18 minuta i stoji oko $4,5 po API cijeni (pretplata se ne " +
      "naplaćuje po pozivu)." + (noEvidence ? `\n\nProjekt nema Instagram dokaza (posts.yaml i snimke zaslona u ` +
      `inputs/${brand.slug}/instagram/): nalazi o feedu brenda bit će UNAVAILABLE.` : "") + shop)) return;
    setStarting(true);
    try {
      const run = await postJSON<RunStatus>("/api/runs", {
        brand: brand.slug, mode, demo: demo && demoPossible, model: model || null,
      });
      router.push(`/run/?id=${run.id}`);
    } catch (e) {
      toast.error((e as Error).message);
      setStarting(false);
    }
  }

  return (
    <div className="flex flex-col gap-10">
      <section className="grid gap-8 lg:grid-cols-[1.15fr_1fr] lg:items-end">
        <div className="flex flex-col gap-4">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-muted-foreground">Instagram · 3 objave · 1 klik</p>
          <BrandHeadline text="Od brenda do *3 gotove objave*" className="text-5xl sm:text-6xl" />
          <p className="max-w-xl text-base text-muted-foreground">
            Claude Opus 5.5 čita feed brenda i stranice proizvoda, planira, piše i pregledava objave. Kod provjerava
            svaku činjenicu doslovnim citatom, primjenjuje EU pravila o zdravstvenim tvrdnjama i renderira slike i video
            sa službenim fotografijama.
          </p>
        </div>
        {brand && (
          <Card className="rounded-2xl">
            <CardContent className="flex flex-col gap-3 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-lg font-extrabold">{brand.name}</p>
                  <p className="text-sm text-muted-foreground">
                    @{brand.instagram} · {brand.website?.replace(/^https?:\/\//, "").replace(/\/$/, "")}
                  </p>
                </div>
                <span className="rounded-full bg-brand px-3 py-1 text-[10px] font-extrabold uppercase text-ink">Brif</span>
              </div>
              <p className="text-sm">{brand.audience}</p>
              <div className="flex flex-wrap gap-1.5">
                {brand.goals.map((g) => (
                  <span key={g} className="rounded-full bg-stone px-2.5 py-1 text-xs font-semibold">
                    {GOAL_LABELS[g] ?? g}
                  </span>
                ))}
                {brand.formats.map((f) => (
                  <span key={f} className="rounded-full border border-border px-2.5 py-1 text-xs">
                    {FORMAT_LABELS[f] ?? f}
                  </span>
                ))}
              </div>
              <p className="text-xs text-muted-foreground">
                {brand.products.length} proizvoda · Instagram dokazi su snimke zaslona i opisi koje je dao čovjek
              </p>
            </CardContent>
          </Card>
        )}
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {MODES.map((m) => (
          <button
            key={m.id}
            type="button"
            onClick={() => setMode(m.id)}
            className={cn(
              "flex items-start gap-4 rounded-2xl border bg-paper p-5 text-left transition",
              mode === m.id ? "border-brand ring-2 ring-brand/30" : "border-border hover:border-ink/30",
            )}
          >
            <m.icon className={cn("mt-0.5 size-6 shrink-0", mode === m.id ? "text-brand" : "text-muted-foreground")} />
            <span className="flex flex-col gap-1">
              <span className="flex items-center gap-2 font-extrabold uppercase">
                {m.title}
                {mode === m.id && <CheckCircle2Icon className="size-4 text-brand" />}
              </span>
              <span className="text-sm text-muted-foreground">{m.text}</span>
              <span className="text-xs text-muted-foreground">{demo && demoPossible ? "≈ 1 min (demo)" : "≈ 18 min s pravim AI-jem"}</span>
            </span>
          </button>
        ))}
      </section>

      <section className="flex flex-col items-start gap-4 rounded-2xl bg-ink p-6 text-paper sm:flex-row sm:items-center sm:justify-between">
        <label className="flex items-center gap-3">
          <Switch checked={demo && demoPossible} onCheckedChange={setDemo} disabled={!demoPossible} />
          <span className="flex flex-col">
            <span className="text-sm font-bold">Demo bez AI</span>
            <span className="text-xs text-paper/60">
              Ponavlja isporučeni run sa snimljenim AI odgovorima i spremljenim stranicama, bez mreže.
            </span>
            {health?.demo_available && !demoPossible && (
              <span className="text-xs text-paper/80">Za ovaj projekt demo ne postoji: ponavlja se samo isporučeni run GymBeama.</span>
            )}
          </span>
        </label>
        <div className="flex flex-wrap items-center gap-3">
          {busy && (
            <Link href={`/run/?id=${busy}`} className="text-xs text-paper/70 underline">
              Aktivni run: {busy}
            </Link>
          )}
          {brands.length > 1 && (
            <select aria-label="Projekt" value={brand?.slug} onChange={(e) => router.replace(`/?brand=${e.target.value}`)}
              className="h-10 rounded-full border border-paper/20 bg-ink px-3 text-sm text-paper">
              {brands.map((b) => <option key={b.slug} value={b.slug}>{b.name}</option>)}
            </select>
          )}
          {!(demo && demoPossible) && (
            <select aria-label="Model" value={model} onChange={(e) => setModel(e.target.value as "" | "sonnet")}
              className="h-10 rounded-full border border-paper/20 bg-ink px-3 text-sm text-paper">
              <option value="">claude-opus-5-5 (recept)</option>
              <option value="sonnet">sonnet (manji plan pretplate)</option>
            </select>
          )}
          <Button size="lg" className="h-12 rounded-full px-7 text-base font-extrabold" onClick={start}
            disabled={!brand || !health || starting || Boolean(busy)}>
            {starting ? <Loader2Icon className="animate-spin" /> : <PlayIcon />}
            Napravi 3 objave
          </Button>
        </div>
      </section>
      {noEvidence && (
        <p className="-mt-6 flex items-start gap-2 rounded-xl border border-warn/30 bg-warn/10 p-3 text-sm text-warn">
          <TriangleAlertIcon className="mt-0.5 size-4 shrink-0" />
          <span>
            Projekt nema Instagram dokaza: snimke zaslona i <code>posts.yaml</code> dodaje čovjek u{" "}
            <code>inputs/{brand?.slug}/instagram/</code> (Instagram se ne preuzima). Bez njih recept radi, ali nalazi o
            feedu brenda bit će UNAVAILABLE.
          </span>
        </p>
      )}

      {runs.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-sm font-extrabold uppercase tracking-wide">Pokretanja</h2>
          <div className="overflow-hidden rounded-2xl border border-border bg-paper">
            {(allRuns ? runs : runs.slice(0, 8)).map((r) => (
              <Link key={r.id} href={`/run/?id=${r.id}`}
                className="flex items-center justify-between gap-4 border-b border-border px-5 py-3 text-sm last:border-0 hover:bg-background">
                <span className="flex flex-col">
                  <span className="flex items-center gap-2 font-semibold tabular-nums">
                    {r.id}
                    {r.id === OFFICIAL_RUN && (
                      <span className="rounded-full bg-brand px-2 py-0.5 text-[10px] font-extrabold uppercase text-ink">
                        Predani run
                      </span>
                    )}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {r.demo ? "Demo bez AI" : r.provider === "claude_cli" ? "Pravi AI" : "Bez AI (stub)"}
                    {r.mode !== "cli" ? ` · aplikacija, ${r.mode === "auto" ? "automatski" : "s provjerama"}` : " · terminal"}
                  </span>
                </span>
                <span className="flex items-center gap-4">
                  {r.scores && r.scores.length > 0 && (
                    <span className="text-xs text-muted-foreground">AI ocjene {r.scores.join(" / ")}</span>
                  )}
                  <span className={cn("rounded-full px-2.5 py-1 text-xs font-bold",
                    r.step === "done" ? "bg-ok/10 text-ok" : r.step === "error" ? "bg-bad/10 text-bad" : "bg-stone")}>
                    {STEP_LABELS[r.step] ?? r.step}
                  </span>
                  <ArrowRightIcon className="size-4 text-muted-foreground" />
                </span>
              </Link>
            ))}
            {!allRuns && runs.length > 8 && (
              <button type="button" onClick={() => setAllRuns(true)}
                className="w-full px-5 py-3 text-left text-xs font-semibold text-muted-foreground hover:bg-background">
                Prikaži sva pokretanja ({runs.length})
              </button>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
