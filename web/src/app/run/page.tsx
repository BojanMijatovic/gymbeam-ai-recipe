import { Suspense } from "react";

import { AppShell } from "@/components/app-shell";
import { RunView } from "@/components/run-view";

// The run's ID is in the query (/run/?id=…): a static export has no dynamic routes. RunView reads it in the
// browser, so it sits inside a Suspense boundary (Next.js 16, useSearchParams).
export default function RunPage() {
  return (
    <AppShell>
      <Suspense fallback={<p className="text-sm text-muted-foreground">Učitavanje…</p>}>
        <RunView />
      </Suspense>
    </AppShell>
  );
}
