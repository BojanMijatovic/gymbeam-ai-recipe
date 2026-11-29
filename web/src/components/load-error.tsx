import { TriangleAlertIcon } from "lucide-react";

/** A failed request said as such, never shown as an empty page (an older server answers 404 to newer routes). */
export function LoadError({ message }: { message: string }) {
  return (
    <p className="flex items-start gap-2 rounded-xl border border-bad/30 bg-bad/10 p-3 text-sm text-bad">
      <TriangleAlertIcon className="mt-0.5 size-4 shrink-0" />
      <span>
        Poslužitelj nije vratio podatke ({message}). Ako je pokrenut prije zadnje promjene koda, zaustavite ga i ponovno
        pokrenite <code>uv run recipe app</code>.
      </span>
    </p>
  );
}
