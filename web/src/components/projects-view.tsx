"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowRightIcon, CheckIcon, FolderPlusIcon, Loader2Icon, SearchCheckIcon, XIcon } from "lucide-react";
import { toast } from "sonner";

import { BrandHeadline } from "@/components/brand-headline";
import { LoadError } from "@/components/load-error";
import { STEP_LABELS } from "@/components/home";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { FORMAT_LABELS, GOAL_LABELS, getJSON, postJSON, type FitCheck, type Project } from "@/lib/api";
import { cn } from "@/lib/utils";

const GOALS = ["saves", "comments", "purchase_interest", "education", "reactions", "product_presentation"];
const FORMATS = ["carousel", "image", "reel"];

function Field({ label, children, hint }: { label: string; children: React.ReactNode; hint?: string }) {
  return (
    <label className="flex flex-col gap-1.5 text-sm">
      <span className="text-[11px] font-bold uppercase tracking-wide text-muted-foreground">{label}</span>
      {children}
      {hint && <span className="text-[11px] text-muted-foreground">{hint}</span>}
    </label>
  );
}

const input = "h-10 rounded-lg border border-border bg-background px-3 text-sm outline-none focus:border-brand";

function NewProject({ onCreated }: { onCreated: () => void }) {
  const [form, setForm] = useState({ brand_name: "", slug: "", instagram_handle: "", website_url: "", products: "",
    audience: "", must_avoid: "" });
  const [goals, setGoals] = useState<string[]>(["saves", "comments", "purchase_interest"]);
  const [formats, setFormats] = useState<string[]>(FORMATS);
  const [fit, setFit] = useState<FitCheck | null>(null);
  const [busy, setBusy] = useState<"check" | "save" | null>(null);
  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setForm({ ...form, [k]: e.target.value });
    if (k === "website_url" || k === "products") setFit(null); // a result always belongs to the URLs shown
  };
  const toggle = (list: string[], v: string, setter: (l: string[]) => void) =>
    setter(list.includes(v) ? list.filter((x) => x !== v) : [...list, v]);
  const firstProduct = form.products.split(/[\n,]/).map((s) => s.trim()).find(Boolean) ?? "";

  const check = async () => {
    setFit(null);
    setBusy("check");
    try {
      setFit(await postJSON<FitCheck>("/api/projects/check", { website_url: form.website_url, product_url: firstProduct }));
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setBusy(null);
    }
  };
  const save = async () => {
    if (!fit && !window.confirm("Trgovina još nije provjerena („Provjeri trgovinu“). Spremiti projekt bez provjere?")) return;
    if (fit && !fit.ok && !window.confirm("Recept ovu trgovinu ne može pouzdano čitati. Ipak spremiti projekt?")) return;
    setBusy("save");
    try {
      const r = await postJSON<{ slug: string; brief: string }>("/api/projects", { ...form, goals, formats });
      toast.success(`Projekt spremljen: ${r.brief}`);
      onCreated();
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setBusy(null);
    }
  };

  return (
    <section className="flex flex-col gap-5 rounded-2xl border border-border bg-paper p-6">
      <div className="flex items-center gap-2">
        <FolderPlusIcon className="size-5 text-brand" />
        <h2 className="text-lg font-extrabold uppercase">Novi projekt</h2>
      </div>
      <p className="text-sm text-muted-foreground">
        Pitanja brifa (kao <code>recipe brief</code>). Prije spremanja aplikacija provjerava brif istom shemom kao faza
        brifa, a „Provjeri trgovinu“ kaže može li recept čitati stranice proizvoda.
      </p>
      <div className="grid gap-4 md:grid-cols-2">
        <Field label="Naziv brenda"><input className={input} value={form.brand_name} onChange={set("brand_name")} /></Field>
        <Field label="Mapa projekta" hint="mala slova, brojke i crtice, npr. moj-brend-hr">
          <input className={input} value={form.slug} onChange={set("slug")} />
        </Field>
        <Field label="Instagram profil"><input className={input} value={form.instagram_handle} onChange={set("instagram_handle")} placeholder="@brend" /></Field>
        <Field label="Web-trgovina"><input className={input} value={form.website_url} onChange={set("website_url")} placeholder="https://" /></Field>
        <Field label="Stranice proizvoda (1–5)" hint="jedna po retku">
          <Textarea rows={3} value={form.products} onChange={set("products")} className="bg-background" />
        </Field>
        <Field label="Publika (neobavezno)">
          <Textarea rows={3} value={form.audience} onChange={set("audience")} className="bg-background" />
        </Field>
        <Field label="Ciljevi (1–3)">
          <div className="flex flex-wrap gap-1.5">
            {GOALS.map((g) => (
              <button key={g} type="button" onClick={() => toggle(goals, g, setGoals)}
                className={cn("rounded-full border px-2.5 py-1 text-xs font-semibold",
                  goals.includes(g) ? "border-brand bg-brand text-ink" : "border-border")}>
                {GOAL_LABELS[g] ?? g}
              </button>
            ))}
          </div>
        </Field>
        <Field label="Formati">
          <div className="flex flex-wrap gap-1.5">
            {FORMATS.map((f) => (
              <button key={f} type="button" onClick={() => toggle(formats, f, setFormats)}
                className={cn("rounded-full border px-2.5 py-1 text-xs font-semibold",
                  formats.includes(f) ? "border-brand bg-brand text-ink" : "border-border")}>
                {FORMAT_LABELS[f] ?? f}
              </button>
            ))}
          </div>
        </Field>
        <Field label="Izbjegavati (neobavezno)" hint="jedno po retku ili odvojeno zarezom">
          <Textarea rows={2} value={form.must_avoid} onChange={set("must_avoid")} className="bg-background" />
        </Field>
      </div>
      {fit && (
        <div className={cn("flex flex-col gap-1.5 rounded-xl p-4", fit.ok ? "bg-ok/10" : "bg-warn/10")}>
          <p className={cn("text-sm font-bold", fit.ok ? "text-ok" : "text-warn")}>
            {fit.ok ? `Recept može čitati ovu trgovinu${fit.product_name ? `: ${fit.product_name}` : ""}` : "Recept ovu trgovinu ne može pouzdano čitati"}
          </p>
          {fit.checks.map((c) => (
            <p key={c.id} className="flex items-center gap-2 text-xs">
              {c.passed ? <CheckIcon className="size-3.5 text-ok" /> : <XIcon className="size-3.5 text-bad" />}
              {c.label} <span className="text-muted-foreground">{c.detail}</span>
            </p>
          ))}
          <p className="text-[11px] text-muted-foreground">{fit.note}</p>
        </div>
      )}
      <div className="flex flex-wrap gap-3">
        <Button variant="secondary" className="rounded-full" onClick={check} disabled={!form.website_url || !firstProduct || busy !== null}>
          {busy === "check" ? <Loader2Icon className="animate-spin" /> : <SearchCheckIcon />} Provjeri trgovinu
        </Button>
        <Button className="rounded-full font-bold" onClick={save} disabled={!form.slug || !form.brand_name || busy !== null}>
          {busy === "save" ? <Loader2Icon className="animate-spin" /> : <FolderPlusIcon />} Spremi projekt
        </Button>
      </div>
      <p className="text-[11px] text-muted-foreground">
        Instagram dokaze dodaje čovjek: snimke zaslona i <code>posts.yaml</code> u <code>inputs/&lt;mapa&gt;/instagram/</code>{" "}
        (vidi <code>inputs/gymbeam-hr/instagram/posts.example.yaml</code>). Instagram se nikad ne preuzima automatski.
      </p>
    </section>
  );
}

export function ProjectsView() {
  const [projects, setProjects] = useState<Project[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<string[]>([]);
  const load = () =>
    getJSON<Project[]>("/api/projects")
      .then((p) => {
        setProjects(p);
        setError(null);
      })
      .catch((e) => setError((e as Error).message));
  useEffect(() => {
    load();
  }, []);
  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-2">
        <BrandHeadline text="Projekti" className="text-4xl" />
        <p className="max-w-3xl text-sm text-muted-foreground">
          Svaki brend je jedna mapa u <code>inputs/</code> s brifom i Instagram dokazima. Novi brend ne traži promjenu
          koda, ako njegova trgovina objavljuje schema.org podatke proizvoda i ako objavljuje na hrvatskom.
        </p>
      </div>
      {error && <LoadError message={error} />}
      {projects === null && !error && <p className="text-sm text-muted-foreground">Učitavanje…</p>}
      {projects?.map((p) => (
        <section key={p.slug} className="flex flex-col gap-4 rounded-2xl border border-border bg-paper p-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h2 className="text-2xl font-extrabold">{p.name}</h2>
              <p className="text-sm text-muted-foreground">
                @{p.instagram} · {p.website} · mapa <code>inputs/{p.slug}/</code>
              </p>
            </div>
            <Button asChild className="rounded-full font-bold">
              <Link href={`/?brand=${p.slug}`}>Napravi 3 objave <ArrowRightIcon /></Link>
            </Button>
          </div>
          <div className="grid gap-3 sm:grid-cols-4">
            {[
              ["Proizvodi", String(p.products.length)],
              ["Instagram objave", `${p.evidence.posts} (${p.evidence.screenshots} snimki)`],
              ["Konkurenti", p.competitors.map((c) => c.handle).join(", ") || "—"],
              ["Brifovi", p.variants.join(", ")],
            ].map(([k, v]) => (
              <div key={k} className="rounded-xl bg-background p-3">
                <p className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">{k}</p>
                <p className="text-sm font-semibold">{v}</p>
              </div>
            ))}
          </div>
          <div className="flex flex-wrap gap-1.5">
            {p.goals.map((g) => <span key={g} className="rounded-full bg-stone px-2.5 py-1 text-xs font-semibold">{GOAL_LABELS[g] ?? g}</span>)}
            {p.formats.map((f) => <span key={f} className="rounded-full border border-border px-2.5 py-1 text-xs">{FORMAT_LABELS[f] ?? f}</span>)}
          </div>
          <div className="overflow-hidden rounded-xl border border-border">
            {(expanded.includes(p.slug) ? p.runs : p.runs.slice(0, 6)).map((r) => (
              <Link key={r.id} href={`/run/?id=${r.id}`}
                className="flex items-center justify-between gap-3 border-b border-border px-4 py-2.5 text-sm last:border-0 hover:bg-background">
                <span className="flex items-center gap-2 tabular-nums">
                  {r.id}
                  {r.id === "20261128-2123_gymbeam-hr" && (
                    <span className="rounded-full bg-brand px-2 py-0.5 text-[10px] font-extrabold uppercase text-ink">Predani run</span>
                  )}
                </span>
                <span className="flex items-center gap-3 text-xs">
                  {r.scores && r.scores.length > 0 && <span className="text-muted-foreground">AI ocjene {r.scores.join(" / ")}</span>}
                  <span className="rounded-full bg-stone px-2 py-0.5 font-bold">{STEP_LABELS[r.step] ?? r.step}</span>
                </span>
              </Link>
            ))}
            {!expanded.includes(p.slug) && p.runs.length > 6 && (
              <button type="button" onClick={() => setExpanded([...expanded, p.slug])}
                className="w-full px-4 py-2.5 text-left text-xs font-semibold text-muted-foreground hover:bg-background">
                Prikaži sva pokretanja ({p.runs.length})
              </button>
            )}
            {p.runs.length === 0 && <p className="px-4 py-3 text-sm text-muted-foreground">Još nema pokretanja.</p>}
          </div>
        </section>
      ))}
      <NewProject onCreated={load} />
    </div>
  );
}
