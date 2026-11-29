import { cn } from "@/lib/utils";

/** The data labels of the analysis (S00 §2), in the delivery viewer's status colours. */
export function EvidenceBadge({ status, className }: { status?: string | null; className?: string }) {
  const tone =
    status === "VERIFIED" ? "bg-ok/10 text-ok" : status === "ASSUMPTION" ? "bg-warn/10 text-warn" : "bg-stone text-muted-foreground";
  return (
    <span className={cn("inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-bold tracking-wide", tone, className)}>
      {status ?? "—"}
    </span>
  );
}

const SEVERITY: Record<string, string> = {
  blocker: "bg-bad text-paper",
  major: "bg-warn/15 text-warn",
  minor: "bg-stone text-muted-foreground",
};

export function SeverityBadge({ severity }: { severity: string }) {
  return (
    <span className={cn("rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide", SEVERITY[severity])}>
      {severity}
    </span>
  );
}

export function QaStatus({ status }: { status?: string | null }) {
  const label =
    status === "passed" ? "Prošlo" : status === "passed_with_majors" ? "Prošlo, s napomenama" : status === "blocked" ? "Blokirano" : "—";
  const tone = status === "passed" ? "text-ok" : status === "blocked" ? "text-bad" : "text-warn";
  return <span className={cn("text-xs font-bold", tone)}>{label}</span>;
}
