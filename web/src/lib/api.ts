"use client";

import { useEffect, useState } from "react";

// Same origin when FastAPI serves the built UI; NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000 under `next dev`.
export const API = process.env.NEXT_PUBLIC_API_BASE ?? "";

export type Step = "running" | "gate_a" | "gate_b" | "done" | "error" | "stopped";

export interface Phase {
  name: string;
  label: string;
  status: string;
  started_at?: string | null;
  ended_at?: string | null;
  calls: number;
  error?: string | null;
}

export interface RunStatus {
  id: string;
  created_at?: string;
  brief?: string;
  provider?: string;
  mode: "auto" | "gates" | "cli";
  read_only?: boolean;
  model_used?: string | null;
  demo: boolean;
  brand?: string;
  step: Step;
  current?: string | null;
  job: { running: boolean; exit_code: number | null };
  phases: Phase[];
  gates: { A: string | null; B: string | null };
  totals: { calls: number; cost_usd: number; api_s: number };
  delivered: boolean;
  log: string[];
  scores?: number[];
}

export interface FeedItem {
  phase: string;
  task: string;
  label: string;
  key: string;
  model?: string;
  effort?: string;
  started_at?: string;
  seconds: number;
  tokens: { in?: number; out?: number };
  cost_usd?: number;
  images?: number;
  excerpt: string[];
}

export interface Fact {
  id: string;
  value?: string;
  quote?: string;
  status?: string;
  attribute?: string;
  url?: string;
}

export interface PlanPost {
  id: string;
  format: string;
  goal: string;
  kpi?: string;
  title?: string;
  summary?: string;
  product?: string;
  cta?: string;
  messages: { text?: string; placement?: string; facts: Fact[] }[];
  rationale: { reason?: string; findings: { id: string; statement: string; status: string }[] }[];
}

export interface QAResult {
  check: string;
  severity: "blocker" | "major" | "minor";
  passed: boolean;
  message: string;
  details: string[];
}

export interface PostView {
  id: string;
  format: string;
  goal: string;
  kpi?: string;
  concept?: string;
  title: string;
  alt_text?: string;
  slides: string[];
  media: Record<string, string>;
  caption: string;
  caption_edited: boolean;
  qa: {
    status?: string;
    rubric: Record<string, number>;
    rubric_mean?: number;
    notes?: string;
    top_improvement?: string;
    caption_reviewed?: boolean;
    results: QAResult[];
  } | null;
  reference: { file: string; url: string; note: string } | null;
}

export interface BrandDNA {
  colors: { name: string; hex: string; status: string; why: string }[];
  font: { family?: string; heading_weight?: number; body_weight?: number };
  voice: { address?: string; caption_min?: number; caption_max?: number; cta: string[] };
  summary: string[];
  findings: { id: string; statement: string; status: string }[];
}

export interface Proof {
  id: string;
  value?: string;
  quote?: string;
  status?: string;
  url?: string;
  before: string;
  match: string;
  after: string;
}

export interface Brand {
  slug: string;
  name: string;
  instagram: string;
  website: string;
  products: string[];
  goals: string[];
  audience?: string;
  formats: string[];
  demo: boolean;
  evidence?: { screenshots: number; posts: number; posts_yaml: boolean };
}

// The API this UI was built for (recipe/api/app.py API_VERSION); an older server is reported, not shown as empty.
export const EXPECTED_API_VERSION = 4;

export interface Slot {
  post: string;
  title: string;
  start: string;
  notes: string[];
}

export interface Health {
  api_version?: number;
  provider: string;
  claude_on_path: boolean;
  nested_session: boolean;
  ui_built: boolean;
  demo_available: boolean;
  active_run: string | null;
}

export interface Project {
  slug: string;
  name: string;
  instagram: string;
  website: string;
  products: string[];
  goals: string[];
  formats: string[];
  variants: string[];
  competitors: { handle: string; note: string }[];
  evidence: { screenshots: number; posts: number; posts_yaml: boolean };
  runs: RunStatus[];
}

export interface FitCheck {
  ok: boolean;
  product_name: string | null;
  checks: { id: string; label: string; passed: boolean; detail: string }[];
  note: string;
}

export interface FeedMetrics {
  handle: string;
  name?: string;
  note?: string;
  posts: number;
  reels: number;
  photo_or_carousel: number;
  caption_median: number;
  emoji_median: number;
  vi_posts: number;
  ti_posts: number;
  collab_posts: number;
  top_hashtags: string[];
  cta: string[];
}

export interface Benchmark {
  run: string;
  brand: FeedMetrics;
  competitors: FeedMetrics[];
  findings: { id: string; statement: string; status: string }[];
  plan: { id: string; format: string; goal: string; title: string; differs: string | null }[];
}

export interface DocItem {
  name: string;
  title: string;
}

export async function getJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${API}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `${res.status} ${path}`);
  return res.json();
}

export async function postJSON<T>(path: string, body: unknown = {}): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `${res.status} ${path}`);
  return res.json();
}

export const fileUrl = (path: string) => `${API}${path}`;

/** The run as it changes: one server-sent event per change, from the manifest and the AI responses. */
export function useRunEvents(runId: string | null) {
  const [data, setData] = useState<{ status: RunStatus; feed: FeedItem[] } | null>(null);
  const [connected, setConnected] = useState(false);
  const [missing, setMissing] = useState(false);
  useEffect(() => {
    if (!runId) return;
    const source = new EventSource(`${API}/api/runs/${runId}/events`);
    source.onopen = () => setConnected(true);
    source.onerror = () => {
      setConnected(false); // EventSource reconnects by itself, unless the run does not exist
      fetch(`${API}/api/runs/${runId}`)
        .then((r) => {
          if (r.status === 404) {
            setMissing(true);
            source.close();
          }
        })
        .catch(() => {});
    };
    source.onmessage = (e) => setData(JSON.parse(e.data));
    return () => source.close();
  }, [runId]);
  return { data, connected, missing };
}

export const FORMAT_LABELS: Record<string, string> = { carousel: "Karusel", image: "Slika", reel: "Reel", story: "Story" };
export const GOAL_LABELS: Record<string, string> = {
  saves: "Spremanja",
  comments: "Komentari",
  purchase_interest: "Interes za kupnju",
  education: "Edukacija",
  reactions: "Reakcije",
  product_presentation: "Predstavljanje proizvoda",
};
export const RUBRIC_LABELS: Record<string, string> = {
  goal_fit: "Cilj",
  brand_fit: "Brend",
  hook: "Udica",
  clarity: "Jasnoća",
  readability: "Čitljivost",
  coherence: "Cjelina",
};
