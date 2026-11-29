"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import {
  CalendarIcon, CheckIcon, CircleIcon, DownloadIcon, ExternalLinkIcon, ImageIcon, Loader2Icon, PauseIcon,
  PlayIcon, SquareIcon, XIcon,
} from "lucide-react";
import { toast } from "sonner";

import { AiFeed } from "@/components/ai-feed";
import { BrandDna } from "@/components/brand-dna";
import { BrandHeadline } from "@/components/brand-headline";
import { HumanEdits } from "@/components/human-edits";
import { PlanView } from "@/components/plan-view";
import { PostsView } from "@/components/posts-view";
import { ProfileGrid } from "@/components/profile-grid";
import { ReuseAction } from "@/components/reuse-action";
import { Stepper } from "@/components/stepper";
import { Button } from "@/components/ui/button";
import {
  fileUrl, getJSON, postJSON, useRunEvents, type BrandDNA, type FeedItem, type Phase, type PlanPost, type PostView,
  type RunStatus, type Slot,
} from "@/lib/api";
import { cn } from "@/lib/utils";

const DECISIONS: Record<string, string> = {
  approved: "odobreno",
  edited: "odobreno s izmjenom",
  auto: "automatski (bez blockera)",
};

function PhaseRow({ phase }: { phase: Phase }) {
  const s = phase.status;
  const icon =
    s === "done" ? <CheckIcon className="size-4 text-brand" />
    : s === "running" ? <Loader2Icon className="size-4 animate-spin text-brand" />
    : s === "waiting_gate" ? <PauseIcon className="size-4 text-brand" />
    : s === "failed" ? <XIcon className="size-4 text-bad" />
    : <CircleIcon className="size-4 text-paper/25" />;
  const seconds = phase.started_at && phase.ended_at
    ? Math.round((new Date(phase.ended_at).getTime() - new Date(phase.started_at).getTime()) / 1000) : null;
  return (
    <li className="flex items-center justify-between gap-3 py-1.5">
      <span className={cn("flex items-center gap-2.5 text-sm", s === "pending" ? "text-paper/40" : "text-paper")}>
        {icon} {phase.label}
      </span>
      <span className="text-[11px] text-paper/50 tabular-nums">
        {phase.calls > 0 && `${phase.calls} AI · `}
        {seconds !== null ? `${seconds}s` : s === "running" ? "radi…" : s === "waiting_gate" ? "čeka vas" : ""}
      </span>
    </li>
  );
}

function ProgressView({ status, feed, dna }: { status: RunStatus; feed: FeedItem[]; dna: BrandDNA | null }) {
  const running = status.job.running;
  const act = async (what: "cancel" | "resume") => {
    try {
      await postJSON(`/api/runs/${status.id}/${what}`);
      toast.success(what === "cancel" ? "Zaustavljeno" : "Nastavlja se");
    } catch (e) {
      toast.error((e as Error).message);
    }
  };
  return (
    <div className="flex flex-col gap-6">
      <div className="grid gap-6 rounded-3xl bg-ink p-6 text-paper lg:grid-cols-[18rem_1fr]">
        <div className="flex flex-col gap-5">
          <BrandHeadline text={running ? "Recept *radi*" : status.step === "error" ? "Zaustavljeno *greškom*" : "Recept *čeka*"}
            className="text-3xl text-paper" as="h2" />
          <ol className="divide-y divide-paper/10">{status.phases.map((p) => <PhaseRow key={p.name} phase={p} />)}</ol>
          <div className="grid grid-cols-3 gap-2">
            {[
              ["AI poziva", String(status.totals.calls)],
              ["API cijena", status.demo ? "—" : `$${status.totals.cost_usd.toFixed(2)}`],
              ["AI vrijeme", status.demo ? "—" : `${status.totals.api_s}s`],
            ].map(([k, v]) => (
              <div key={k} className="rounded-xl bg-paper/5 p-2.5">
                <p className="text-lg font-extrabold tabular-nums">{v}</p>
                <p className="text-[10px] uppercase tracking-wide text-paper/50">{k}</p>
              </div>
            ))}
          </div>
          <p className="text-[11px] text-paper/50">
            {status.demo
              ? "Demo: snimljeni AI odgovori isporučenog pokretanja na spremljenim stranicama, bez mreže i bez troška."
              : `Pravi AI: ${status.model_used ?? "claude-opus-5-5"} kroz Claude Code. Cijena je API ekvivalent; s pretplatom se ne naplaćuje po pozivu.`}
          </p>
          <div className="flex gap-2">
            {running ? (
              <Button variant="secondary" size="sm" className="rounded-full" onClick={() => act("cancel")}>
                <SquareIcon /> Prekini
              </Button>
            ) : (status.step === "stopped" || status.step === "error") && (status.read_only ? (
              <span className="text-[11px] text-paper/50">Pokrenuto iz terminala: nastavlja se u terminalu (uv run recipe run --run runs/{status.id}).</span>
            ) : (
              <Button size="sm" className="rounded-full" onClick={() => act("resume")}>
                <PlayIcon /> Nastavi
              </Button>
            ))}
          </div>
        </div>
        <AiFeed items={feed} running={running} />
      </div>
      {dna && (
        <section className="flex flex-col gap-4 rounded-2xl border border-border bg-paper p-6">
          <BrandHeadline text="DNK *brenda*" className="text-2xl" as="h2" />
          <p className="text-sm text-muted-foreground">Što su analiza (AI) i izmjere (kod) utvrdile o brendu, s oznakom dokaza.</p>
          <BrandDna dna={dna} />
        </section>
      )}
      {status.log.length > 0 && (
        <details className="rounded-2xl border border-border bg-paper p-4 text-xs">
          <summary className="cursor-pointer font-bold">Zapis pokretanja</summary>
          <pre className="mt-2 max-h-64 overflow-auto whitespace-pre-wrap font-mono text-[11px] text-muted-foreground">
            {status.log.join("\n")}
          </pre>
        </details>
      )}
    </div>
  );
}

function DeliveryView({ status, posts, feed, dna, grid, slots, handle }: {
  handle?: string;
  status: RunStatus;
  posts: PostView[];
  feed: FeedItem[];
  dna: BrandDNA | null;
  grid: string | null;
  slots: Slot[];
}) {
  const base = `/api/runs/${status.id}`;
  const links = [
    { href: `${base}/files/delivery/index.html`, icon: ExternalLinkIcon, label: "Otvori isporuku", primary: true },
    { href: `${base}/delivery.zip`, icon: DownloadIcon, label: "Preuzmi paket (ZIP)" },
    { href: `${base}/files/delivery/raspored_objava.ics`, icon: CalendarIcon, label: "Kalendar objava (.ics)",
      download: "raspored_objava.ics" },
    { href: `${base}/files/delivery/pregled_objava.jpg`, icon: ImageIcon, label: "Pregled svih slajdova" },
  ];
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <BrandHeadline text="Isporuka *spremna*" className="text-5xl" as="h2" />
        <p className="text-sm text-muted-foreground">
          {status.totals.calls} AI poziva ·{" "}
          {status.demo ? "demo bez AI troška" : `$${status.totals.cost_usd.toFixed(2)} API ekvivalent`} · plan:{" "}
          {DECISIONS[status.gates.A ?? ""] ?? "—"} · objave: {DECISIONS[status.gates.B ?? ""] ?? "—"}
        </p>
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        {posts.map((p, i) => {
          const cover = p.slides[0] ?? p.media.image ?? p.media.cover;
          return (
            <div key={p.id} className="overflow-hidden rounded-2xl border border-border bg-paper">
              {cover && <img src={fileUrl(cover)} alt={p.title} className="aspect-[4/5] w-full object-cover" />}
              <div className="flex flex-col gap-1 p-4">
                <span className="text-[10px] font-extrabold uppercase text-muted-foreground">Objava {i + 1}</span>
                <span className="text-sm font-bold">{p.title.replace(/\*/g, "")}</span>
                <span className="text-xs text-muted-foreground">AI ocjena {p.qa?.rubric_mean?.toFixed(1)}</span>
              </div>
            </div>
          );
        })}
      </div>
      <div className="flex flex-wrap gap-3">
        {links.map((l) => (
          <Button key={l.label} asChild size="lg" variant={l.primary ? "default" : "secondary"} className="rounded-full font-bold">
            <a href={fileUrl(l.href)} target="_blank" rel="noreferrer" download={"download" in l ? l.download : undefined}>
              <l.icon /> {l.label}
            </a>
          </Button>
        ))}
      </div>
      <ProfileGrid posts={posts} grid={grid} slots={slots} handle={handle} />
      <ReuseAction status={status} />
      <HumanEdits runId={status.id} />
      {feed.length > 0 && (
        <section className="rounded-3xl bg-ink p-6">
          <AiFeed items={feed} running={false} />
        </section>
      )}
      {dna && (
        <section className="flex flex-col gap-4 rounded-2xl border border-border bg-paper p-6">
          <BrandHeadline text="DNK *brenda*" className="text-2xl" as="h2" />
          <BrandDna dna={dna} />
        </section>
      )}
    </div>
  );
}

export function RunView() {
  const id = useSearchParams().get("id");
  const { data, missing } = useRunEvents(id);
  const [plan, setPlan] = useState<PlanPost[] | null>(null);
  const [posts, setPosts] = useState<PostView[] | null>(null);
  const [dna, setDna] = useState<BrandDNA | null>(null);
  const [grid, setGrid] = useState<string | null>(null);
  const [handle, setHandle] = useState<string | undefined>(undefined);
  const [slots, setSlots] = useState<Slot[]>([]);
  const status = data?.status;
  const step = status?.step;
  const analysisDone = status?.phases.find((p) => p.name === "analysis")?.status === "done";

  const loadPosts = useCallback(() => {
    if (id) getJSON<{ posts: PostView[]; grid: string | null; schedule?: Slot[]; handle?: string | null }>(`/api/runs/${id}/posts`)
        .then((r) => {
          setPosts(r.posts);
          setGrid(r.grid ?? null);
          setHandle(r.handle ?? undefined);
          setSlots(r.schedule ?? []);
        })
        .catch(() => {});
  }, [id]);

  useEffect(() => {
    if (id && analysisDone && !dna) getJSON<{ dna: BrandDNA | null }>(`/api/runs/${id}/insights`).then((r) => setDna(r.dna)).catch(() => {});
  }, [id, analysisDone, dna]);
  useEffect(() => {
    if (id && step === "gate_a") getJSON<{ posts: PlanPost[] }>(`/api/runs/${id}/plan`).then((r) => setPlan(r.posts)).catch(() => {});
    if (step === "gate_b" || step === "done") loadPosts();
  }, [id, step, loadPosts]);

  if (!id) return <p>Nedostaje ID pokretanja. <Link href="/" className="underline">Natrag</Link></p>;
  if (missing)
    return (
      <p className="text-sm">
        Pokretanje <code>{id}</code> ne postoji. <Link href="/" className="underline">Natrag na Pokretanja</Link>
      </p>
    );
  if (!status) return <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2Icon className="size-4 animate-spin" /> Povezivanje…</p>;

  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Stepper status={status} />
          <span className="text-xs text-muted-foreground tabular-nums">
            {status.id} · {status.demo ? "Demo bez AI" : "Pravi AI"} ·{" "}
            {status.mode === "auto" ? "automatski" : status.mode === "gates" ? "s provjerama" : "pokrenut iz terminala"}
          </span>
        </div>
      </div>
      {step === "gate_a" && plan ? (
        <PlanView runId={status.id} posts={plan} status={status} onDone={() => setPlan(null)} />
      ) : step === "gate_b" && posts ? (
        <PostsView runId={status.id} posts={posts} status={status} onDone={() => setPosts(null)} onSaved={loadPosts} handle={handle} />
      ) : step === "done" && posts ? (
        <DeliveryView status={status} posts={posts} feed={data?.feed ?? []} dna={dna} grid={grid} slots={slots} handle={handle} />
      ) : (
        <ProgressView status={status} feed={data?.feed ?? []} dna={dna} />
      )}
    </div>
  );
}
