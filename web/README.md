# web — the recipe's browser UI

Next.js (App Router, TypeScript, Tailwind, shadcn/ui), built as a static export that the recipe's FastAPI server serves. Plan, scope and API: [docs/15_web_app.md](../docs/15_web_app.md).

```bash
uv run recipe app                 # from the repository root: builds web/out once, then serves http://127.0.0.1:8000
cd web && pnpm install && pnpm build   # build the UI by hand
NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000 pnpm dev   # development on :3000 against `uv run recipe app --no-open`
```

The look comes from the project: the brand tokens of the delivered run, the delivery viewer's status colours, D39 contrast and the posts' own font file (`templates/fonts/Inter-Variable.ttf`, copied to `public/fonts/` by the scripts).
