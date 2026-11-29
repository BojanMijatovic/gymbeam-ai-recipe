"use client";

import { useState } from "react";
import { ChevronLeftIcon, ChevronRightIcon } from "lucide-react";

import { fileUrl, type PostView } from "@/lib/api";
import { cn } from "@/lib/utils";

/** The post as a follower sees it: carousel slides in order, the image, or the reel with its cover. */
export function PhoneFrame({ post, handle }: { post: PostView; handle?: string }) {
  handle = handle || "profil";
  const [i, setI] = useState(0);
  const slides = post.slides;
  const reel = post.media.reel;
  const firstLines = post.caption.split("\n").filter(Boolean).slice(0, 2).join(" ");
  return (
    <div className="mx-auto w-full max-w-[300px] rounded-[2.2rem] border-[9px] border-ink bg-ink shadow-xl">
      <div className="overflow-hidden rounded-[1.7rem] bg-paper">
        <div className="flex items-center gap-2 px-3 py-2">
          <span className="size-6 rounded-full bg-brand" />
          <span className="text-xs font-bold">{handle}</span>
        </div>
        <div className={cn("relative bg-stone", reel ? "aspect-[9/16]" : "aspect-[4/5]")}>
          {reel ? (
            <video src={fileUrl(reel)} poster={post.media.cover ? fileUrl(post.media.cover) : undefined} controls
              playsInline muted loop className="size-full object-cover" />
          ) : slides.length > 0 ? (
            <>
              <img src={fileUrl(slides[i])} alt={`${post.title}, slajd ${i + 1}`} className="size-full object-cover" />
              {i > 0 && (
                <button type="button" onClick={() => setI(i - 1)} aria-label="Prethodni slajd"
                  className="absolute left-2 top-1/2 grid size-7 -translate-y-1/2 place-items-center rounded-full bg-paper/90 shadow">
                  <ChevronLeftIcon className="size-4" />
                </button>
              )}
              {i < slides.length - 1 && (
                <button type="button" onClick={() => setI(i + 1)} aria-label="Sljedeći slajd"
                  className="absolute right-2 top-1/2 grid size-7 -translate-y-1/2 place-items-center rounded-full bg-paper/90 shadow">
                  <ChevronRightIcon className="size-4" />
                </button>
              )}
            </>
          ) : post.media.image ? (
            <img src={fileUrl(post.media.image)} alt={post.title} className="size-full object-cover" />
          ) : null}
        </div>
        {slides.length > 1 && (
          <div className="flex items-center justify-center gap-1 pt-2">
            {slides.map((s, n) => (
              <button key={s} type="button" onClick={() => setI(n)} aria-label={`Slajd ${n + 1}`}
                className={cn("size-1.5 rounded-full", n === i ? "bg-brand" : "bg-stone")} />
            ))}
            <span className="ml-1.5 text-[10px] font-bold text-muted-foreground tabular-nums">{i + 1}/{slides.length}</span>
          </div>
        )}
        <p className="line-clamp-3 px-3 pb-3 pt-2 text-[11px] leading-snug">
          <span className="font-bold">{handle}</span> {firstLines} <span className="text-muted-foreground">… više</span>
        </p>
      </div>
    </div>
  );
}
