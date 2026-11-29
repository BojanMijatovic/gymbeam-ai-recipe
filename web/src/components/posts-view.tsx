"use client";

import { useState } from "react";
import { CheckIcon, EyeIcon, Loader2Icon, SaveIcon, XIcon } from "lucide-react";
import { toast } from "sonner";

import { QaStatus, SeverityBadge } from "@/components/badges";
import { BrandHeadline } from "@/components/brand-headline";
import { PhoneFrame } from "@/components/phone-frame";
import { RubricBars } from "@/components/rubric-bars";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { FORMAT_LABELS, GOAL_LABELS, fileUrl, postJSON, type PostView, type RunStatus } from "@/lib/api";
import { cn } from "@/lib/utils";

const CAPTION_MIN = 150;
const CAPTION_MAX = 450; // the brand's own caption range, measured by code (brand_tokens.json)

function CaptionEditor({ runId, post, editable, onSaved }: {
  runId: string;
  post: PostView;
  editable: boolean;
  onSaved: () => void;
}) {
  const [text, setText] = useState(post.caption);
  const [saving, setSaving] = useState(false);
  const length = text.trim().length;
  const changed = text.trim() !== post.caption.trim();
  const save = async () => {
    setSaving(true);
    try {
      await postJSON(`/api/runs/${runId}/gate-b`, { action: "caption", post: post.id, text });
      toast.success(`Opis ${post.id} spremljen; izmjena se bilježi kao diff, a pravila jezika i tvrdnji provjeravaju se pri isporuci.`);
      onSaved();
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setSaving(false);
    }
  };
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <span className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">
          Opis objave {post.caption_edited && <span className="ml-1 text-brand">· izmijenio čovjek</span>}
        </span>
        <span className={cn("text-[11px] tabular-nums", length < CAPTION_MIN || length > CAPTION_MAX ? "text-warn" : "text-muted-foreground")}>
          {length} znakova · brend {CAPTION_MIN}–{CAPTION_MAX}
        </span>
      </div>
      <Textarea value={text} onChange={(e) => setText(e.target.value)} rows={8} disabled={!editable}
        className="resize-y bg-background text-sm leading-relaxed" />
      {editable && changed && (
        <Button size="sm" variant="secondary" className="self-end rounded-full" onClick={save} disabled={saving}>
          {saving ? <Loader2Icon className="animate-spin" /> : <SaveIcon />} Spremi opis
        </Button>
      )}
    </div>
  );
}

function PostCard({ runId, post, n, editable, onSaved, handle }: {
  handle?: string;
  runId: string;
  post: PostView;
  n: number;
  editable: boolean;
  onSaved: () => void;
}) {
  const failed = post.qa?.results.filter((r) => !r.passed) ?? [];
  const passed = (post.qa?.results.length ?? 0) - failed.length;
  return (
    <article className="grid items-start gap-6 rounded-2xl border border-border bg-paper p-5 lg:grid-cols-[300px_1fr]">
      <PhoneFrame post={post} handle={handle} />
      <div className="flex flex-col gap-5">
        <div className="flex flex-col gap-1">
          <div className="flex items-center gap-2">
            <span className="rounded-full bg-ink px-2.5 py-1 text-[10px] font-extrabold uppercase text-paper">Objava {n}</span>
            <span className="text-xs font-semibold text-muted-foreground">
              {FORMAT_LABELS[post.format] ?? post.format} · {GOAL_LABELS[post.goal] ?? post.goal}
            </span>
            <QaStatus status={post.qa?.status} />
          </div>
          <BrandHeadline text={post.title} className="text-2xl" as="h3" />
        </div>
        {post.qa && (
          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-xl bg-background p-4">
              <RubricBars rubric={post.qa.rubric} mean={post.qa.rubric_mean} />
            </div>
            <div className="flex flex-col gap-2 rounded-xl bg-background p-4">
              <span className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wide text-muted-foreground">
                <EyeIcon className="size-3.5" /> Oko recenzenta
              </span>
              {post.reference ? (
                <div className="flex gap-3">
                  {/* the feed image the AI reviewer compared this post with */}
                  <img src={fileUrl(post.reference.url)} alt={`Najbliža referenca iz feeda: ${post.reference.file}`}
                    className="h-28 w-24 shrink-0 rounded-lg object-cover" />
                  <p className="text-xs leading-snug text-ink/80">
                    <span className="font-bold">Najbliža referenca iz feeda ({post.reference.file}).</span>{" "}
                    {post.reference.note}
                  </p>
                </div>
              ) : null}
              {post.qa.top_improvement && (
                <p className="text-xs leading-snug text-muted-foreground">
                  <span className="font-bold text-ink">Prijedlog AI recenzenta:</span> {post.qa.top_improvement}
                </p>
              )}
            </div>
          </div>
        )}
        {post.qa && (
          <div className="flex flex-col gap-1.5">
            <span className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">
              Provjere · {passed} prošlo{failed.length ? ` · ${failed.length} s napomenom` : ""}
            </span>
            {failed.map((r) => (
              <div key={r.check} className="flex items-start gap-2 text-xs">
                <XIcon className="mt-0.5 size-3.5 shrink-0 text-warn" />
                <span className="shrink-0 whitespace-nowrap font-bold tabular-nums">{r.check}</span>
                <SeverityBadge severity={r.severity} />
                <span className="line-clamp-2 text-ink/80" title={r.message}>
                  {r.check === "QA-CRE-01"
                    ? "AI ocjena ispod cilja: svaka ocjena ≥ 3 i prosjek ≥ 4 (bilješka recenzenta je gore)"
                    : [r.message, ...r.details].join(" · ")}
                </span>
              </div>
            ))}
            {failed.length === 0 && (
              <p className="flex items-center gap-1.5 text-xs text-ok"><CheckIcon className="size-3.5" /> Sve provjere su prošle</p>
            )}
          </div>
        )}
        <CaptionEditor runId={runId} post={post} editable={editable} onSaved={onSaved} />
      </div>
    </article>
  );
}

/** Gate B: the finished posts with the checks and the AI review; a caption can be edited before the delivery. */
export function PostsView({ runId, posts, status, onDone, onSaved, handle }: {
  handle?: string;
  runId: string;
  posts: PostView[];
  status: RunStatus;
  onDone: () => void;
  onSaved: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const editable = status.step === "gate_b" && !status.read_only; // a terminal run is shown, never changed
  const blocked = posts.some((p) => p.qa?.status === "blocked");
  const approve = async () => {
    setBusy(true);
    try {
      await postJSON(`/api/runs/${runId}/gate-b`, { action: "approve" });
      toast.success("Objave odobrene: slijedi isporuka");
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
        <BrandHeadline text="Tri *gotove objave*" className="text-4xl" as="h2" />
        <p className="max-w-3xl text-sm text-muted-foreground">
          Službene fotografije bez izmjena, tekst u fontu i bojama brenda. Kod je provjerio formate, činjenice,
          tvrdnje i jezik; AI recenzent je ocijenio svaku objavu u odnosu na feed brenda.
        </p>
      </div>
      {posts.map((p, i) => (
        <PostCard key={p.id} runId={runId} post={p} n={i + 1} editable={editable} onSaved={onSaved} handle={handle} />
      ))}
      {status.step === "gate_b" && status.read_only && (
        <p className="rounded-2xl bg-ink p-4 text-sm text-paper/80">
          Pokrenuto iz terminala: aplikacija ga samo prikazuje. Objave se odobravaju u terminalu: uv run recipe approve
          --run runs/{runId} --gate posts
        </p>
      )}
      {editable && (
        <div className="sticky bottom-4 flex flex-col items-start gap-3 rounded-2xl bg-ink p-4 text-paper shadow-xl sm:flex-row sm:items-center sm:justify-between">
          <p className="text-sm text-paper/80">
            {blocked
              ? "Jedna objava ima blocker: isporuka nije moguća dok se ne ispravi."
              : "Gate B: odobrenjem nastaje isporuka (pregled, opisi, kalendar). Izmijenjeni opisi ostaju zabilježeni."}
          </p>
          <Button size="lg" className="h-11 shrink-0 rounded-full px-6 font-extrabold" onClick={approve} disabled={busy || blocked}>
            {busy ? <Loader2Icon className="animate-spin" /> : <CheckIcon />} Odobri objave
          </Button>
        </div>
      )}
    </div>
  );
}
