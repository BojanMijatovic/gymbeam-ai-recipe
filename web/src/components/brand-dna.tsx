import { EvidenceBadge } from "@/components/badges";
import type { BrandDNA } from "@/lib/api";

const COLOR_LABELS: Record<string, string> = {
  brand: "Brend",
  ink: "Tinta",
  neutral: "Neutralna",
  on_brand: "Na brendu",
  on_ink: "Na tinti",
  paper: "Papir",
};

/** W2 — the brand DNA the analysis settled on: colours with their evidence label, the font, the voice, top findings. */
export function BrandDna({ dna }: { dna: BrandDNA }) {
  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap gap-3">
        {dna.colors.map((c) => (
          <div key={c.name} className="flex w-[7.5rem] flex-col gap-1.5" title={c.why}>
            <span className="h-14 rounded-xl border border-border" style={{ background: c.hex }} />
            <span className="flex items-center justify-between text-[11px] font-bold">
              {COLOR_LABELS[c.name] ?? c.name}
              <span className="font-mono font-normal text-muted-foreground">{c.hex}</span>
            </span>
            <EvidenceBadge status={c.status} className="self-start" />
          </div>
        ))}
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl bg-background p-4">
          <p className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">Font</p>
          <p className="text-3xl font-extrabold">Aa Čć Šš Žž Đđ</p>
          <p className="text-xs text-muted-foreground">
            {dna.font.family} · naslovi {dna.font.heading_weight}, tekst {dna.font.body_weight}
          </p>
        </div>
        <div className="rounded-xl bg-background p-4">
          <p className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">Glas</p>
          <p className="text-sm">
            Obraćanje s „{dna.voice.address}“ · opis {dna.voice.caption_min}–{dna.voice.caption_max} znakova
          </p>
          {dna.voice.cta.map((c) => (
            <p key={c} className="text-xs text-muted-foreground">„{c}“</p>
          ))}
        </div>
      </div>
      <ul className="flex flex-col gap-2">
        {dna.findings.map((f) => (
          <li key={f.id} className="flex gap-2 text-sm">
            <span className="shrink-0 pt-0.5 text-[11px] font-bold text-muted-foreground tabular-nums">{f.id}</span>
            <span className="flex-1">{f.statement}</span>
            <EvidenceBadge status={f.status} className="h-fit shrink-0" />
          </li>
        ))}
      </ul>
    </div>
  );
}
