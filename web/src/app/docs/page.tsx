import { Suspense } from "react";

import { AppShell } from "@/components/app-shell";
import { DocsView } from "@/components/docs-view";

// The document is chosen with ?doc=, read in the browser, so DocsView sits inside a Suspense boundary.
export default function DocsPage() {
  return (
    <AppShell>
      <Suspense fallback={<p className="text-sm text-muted-foreground">Učitavanje…</p>}>
        <DocsView />
      </Suspense>
    </AppShell>
  );
}
