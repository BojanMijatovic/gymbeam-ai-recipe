"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { BookOpenIcon, ExternalLinkIcon } from "lucide-react";

import { BrandHeadline } from "@/components/brand-headline";
import { LoadError } from "@/components/load-error";
import { getJSON, type DocItem } from "@/lib/api";
import { cn } from "@/lib/utils";

const REPO = "https://github.com/BojanMijatovic/gymbeam-ai-recipe";

/** The app's docs (docs/app/*.md) rendered by the server; everything else of the repository is one link away. */
export function DocsView() {
  const wanted = useSearchParams().get("doc");
  const [list, setList] = useState<DocItem[]>([]);
  const [page, setPage] = useState<{ name: string; title: string; html: string } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const current = wanted ?? list[0]?.name;
  useEffect(() => {
    getJSON<DocItem[]>("/api/documents").then(setList).catch((e) => setError((e as Error).message));
  }, []);
  useEffect(() => {
    if (current) getJSON<{ name: string; title: string; html: string }>(`/api/documents/${current}`).then(setPage).catch(() => setPage(null));
  }, [current]);
  return (
    <div className="flex flex-col gap-6">
      <BrandHeadline text="Dokumentacija" className="text-4xl" />
      {error && <LoadError message={error} />}
      <div className="grid gap-6 lg:grid-cols-[16rem_1fr]">
        <nav className="flex flex-col gap-1 self-start rounded-2xl border border-border bg-paper p-3">
          <p className="px-2 pb-1 text-[10px] font-bold uppercase tracking-wide text-muted-foreground">Aplikacija</p>
          {list.map((d) => (
            <Link key={d.name} href={`/docs/?doc=${d.name}`}
              className={cn("flex items-center gap-2 rounded-lg px-2 py-1.5 text-sm",
                d.name === current ? "bg-brand font-bold text-ink" : "hover:bg-background")}>
              <BookOpenIcon className="size-3.5 shrink-0" /> {d.title}
            </Link>
          ))}
          <p className="px-2 pb-1 pt-3 text-[10px] font-bold uppercase tracking-wide text-muted-foreground">Recept (GitHub)</p>
          {[
            ["README", "README.md"],
            ["Odluke (D1–D59)", "docs/08_decisions.md"],
            ["Razvoj i nalazi", "docs/13_evolution.md"],
            ["Specifikacije", "docs/10_specs"],
          ].map(([label, path]) => (
            <a key={path} href={`${REPO}/blob/main/${path}`} target="_blank" rel="noreferrer"
              className="flex items-center gap-2 rounded-lg px-2 py-1.5 text-sm hover:bg-background">
              <ExternalLinkIcon className="size-3.5 shrink-0" /> {label}
            </a>
          ))}
        </nav>
        <article className="doc-prose rounded-2xl border border-border bg-paper p-6 sm:p-8"
          dangerouslySetInnerHTML={{ __html: page?.html ?? "<p>Učitavanje…</p>" }} />
      </div>
    </div>
  );
}
