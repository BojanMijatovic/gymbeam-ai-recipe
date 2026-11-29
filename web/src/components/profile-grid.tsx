import { BrandHeadline } from "@/components/brand-headline";
import { fileUrl, type PostView, type Slot } from "@/lib/api";

/** W5 — the profile after publishing: the three new posts (outlined) above the brand's grid as a person captured it.
 * Published 3, 2, 1, so Objava 1 is first in the grid (the same order as the delivery's calendar). */
export function ProfileGrid({ posts, grid, slots = [], handle = "gymbeamhr" }: {
  posts: PostView[];
  grid: string | null;
  slots?: Slot[];
  handle?: string;
}) {
  if (!grid) return null;
  return (
    <section className="flex flex-col gap-4 rounded-2xl border border-border bg-paper p-6 lg:flex-row lg:items-start lg:gap-8">
      <div className="flex max-w-sm flex-col gap-2">
        <BrandHeadline text="Kako će izgledati *profil*" className="text-2xl" as="h2" />
        <p className="text-sm text-muted-foreground">
          Nove objave (označene) iznad postojeće mreže profila, kako ju je snimio čovjek. Objavljuju se redom 3, 2, 1,
          pa je Objava 1 prva u mreži.
        </p>
        {slots.length > 0 && (
          <div className="mt-2 flex flex-col gap-2">
            <p className="text-[10px] font-bold uppercase tracking-wide text-muted-foreground">
              Raspored objava (kalendar isporuke, hrvatsko vrijeme)
            </p>
            {slots.map((s) => (
              <div key={s.post} className="flex flex-col rounded-xl bg-background px-3 py-2">
                <span className="text-sm font-extrabold capitalize">
                  {new Date(s.start).toLocaleString("hr-HR", {
                    weekday: "long", day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit",
                    timeZone: "Europe/Zagreb",
                  })}
                </span>
                <span className="text-xs">{s.title}</span>
              </div>
            ))}
          </div>
        )}
      </div>
      <div className="w-full max-w-[420px] overflow-hidden rounded-2xl border border-border">
        <div className="flex items-center gap-2 bg-paper px-3 py-2">
          <span className="size-6 rounded-full bg-brand" />
          <span className="text-xs font-bold">{handle}</span>
        </div>
        <div className="grid grid-cols-3 gap-[3px] bg-paper">
          {posts.map((p) => {
            const cover = p.slides[0] ?? p.media.image ?? p.media.cover;
            return cover ? (
              <img key={p.id} src={fileUrl(cover)} alt={`Nova objava: ${p.title.replace(/\*/g, "")}`}
                className="aspect-[3/4] w-full object-cover outline-3 -outline-offset-3 outline-brand" />
            ) : null;
          })}
        </div>
        <img src={fileUrl(grid)} alt="Postojeća mreža profila" className="mt-[3px] w-full" />
      </div>
    </section>
  );
}
