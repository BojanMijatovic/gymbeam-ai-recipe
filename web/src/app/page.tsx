import { BrandHeadline } from "@/components/brand-headline";
import { Button } from "@/components/ui/button";

// Phase 0 placeholder: checks the theme, the font and the static export. Phase 2 replaces it with the home screen.
export default function Home() {
  return (
    <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col gap-6 px-6 py-16">
      <p className="text-sm font-semibold text-muted-foreground">AI recept · GymBeam HR</p>
      <BrandHeadline text="Od brenda do *3 objave*" className="text-5xl" />
      <div className="flex gap-3">
        <Button className="rounded-full px-6">Napravi 3 objave</Button>
        <Button variant="secondary" className="rounded-full px-6">Demo bez AI</Button>
      </div>
    </main>
  );
}
