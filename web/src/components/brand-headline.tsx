import { cn } from "@/lib/utils";

/** A headline in the brand's idiom (D42): capitals, weight 800, and the keyword marked `*like this*` in orange,
 * the same marking the copy step writes into copy.json. Orange on white is 3.5:1, so it is used for large text only (D39). */
export function BrandHeadline({ text, className, as: Tag = "h1" }: {
  text: string;
  className?: string;
  as?: "h1" | "h2" | "h3";
}) {
  const parts = text.split(/(\*[^*]+\*)/g).filter(Boolean);
  return (
    <Tag className={cn("font-extrabold uppercase leading-[1.05] tracking-tight text-ink", className)}>
      {parts.map((part, i) =>
        part.startsWith("*") && part.endsWith("*") ? (
          <span key={i} className="text-brand">{part.slice(1, -1)}</span>
        ) : (
          <span key={i}>{part}</span>
        ),
      )}
    </Tag>
  );
}
