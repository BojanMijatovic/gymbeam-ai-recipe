import { Suspense } from "react";

import { AppShell } from "@/components/app-shell";
import { Home } from "@/components/home";

// Home reads ?brand= from the Projekti tab in the browser, so it sits inside a Suspense boundary (Next.js 16).
export default function Page() {
  return (
    <AppShell>
      <Suspense fallback={<p className="text-sm text-muted-foreground">Učitavanje…</p>}>
        <Home />
      </Suspense>
    </AppShell>
  );
}
