"""Deterministic rendering: Jinja2 HTML/CSS templates → PNG (Playwright) and frames → MP4 (ffmpeg).

Product photos and the logo are placed as-is (only scaled down / positioned, never edited — R-15).
All on-image text is rendered from the copy with the brand font, so Croatian diacritics are exact.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape
from playwright.sync_api import Page, sync_playwright

from recipe.settings import REPO_ROOT, TEMPLATES_DIR

FEED = (1080, 1350)
REEL = (1080, 1920)
FPS = 30
KEYWORD = re.compile(r"\*([^*\n]+?)\*")


UNIT_AFTER_NUMBER = re.compile(r"(\d)([\u00a0 ])(g|kg|mg|µg|ml|l)(?!\w)")


def _units_lower(html: str) -> str:
    """Headlines are set in capitals, but units keep their case: '22 g', never '22 G' (seen by the reviewer)."""
    return UNIT_AFTER_NUMBER.sub(r'\1\2<span class="nt">\3</span>', html)


def keyword_html(text: str | None) -> Markup:
    """D42, the brand's headline idiom: '*čist*' marks the one word set in the accent colour. The text is escaped
    first, so only the marker becomes markup; a stray asterisk is dropped."""
    if not text:
        return Markup("")
    html = KEYWORD.sub(r'<span class="kw">\1</span>', str(escape(text)))
    return Markup(_units_lower(html.replace("*", "")))


def words_html(text: str | None, t0: float = 0.0, step: float = 0.06, start: float = 0.12) -> Markup:
    """Reel headlines appear word by word (D42 motion): each word is a span with its own animation delay, and a word
    in the marked keyword pops in. Words joined by a non-breaking space move together."""
    if not text:
        return Markup("")
    words, inside = [], False
    for i, token in enumerate(str(text).split(" ")):
        html, buf, has_kw = "", "", False
        for ch in token + "\0":
            if ch in "*\0":
                if buf:
                    html += f'<span class="kw">{escape(buf)}</span>' if inside else str(escape(buf))
                    has_kw |= inside
                    buf = ""
                if ch == "*":
                    inside = not inside
            else:
                buf += ch
        cls = "w pop" if has_kw else "w"
        words.append(f'<span class="{cls}" style="animation-delay: {t0 + start + i * step:.2f}s">{_units_lower(html)}</span>')
    return Markup(" ".join(words))


# A colour cue per flavour (third review: the flavour board read as a flat banner). Fixed mapping from words in the
# shop's flavour name, most specific first; illustrative only, never a product claim. Unknown flavours get none.
FLAVOUR_COLOURS = [
    (r"bijel\w* čokolad|white chocolate", "#EFE3C8"), (r"čokolad|kakao|chocolate", "#5B3A29"),
    (r"keks|cookie", "#3E3A36"), (r"karamel|caramel", "#C6873A"), (r"vanilij|vanilla", "#F2DFA7"),
    (r"banan", "#F6D24A"), (r"borovnic|blueberr", "#5A4E9C"), (r"jagod|strawberr", "#E2474E"),
    (r"malin|raspberr", "#D8345F"), (r"limun|limet|lemon|lime", "#C8DC52"), (r"mango|marakuj", "#F6A33A"),
    (r"jabuk|apple", "#8CC152"), (r"kokos|coconut", "#F4F1EA"), (r"kav[aeiu]|coffee|espresso", "#6F4E37"),
    (r"pistac", "#A3C46F"), (r"bez okusa|unflavou?red", "#E6E6E6"),
]


def flavour_colour(name: str | None) -> str | None:
    low = (name or "").lower()
    return next((c for pattern, c in FLAVOUR_COLOURS if re.search(pattern, low)), None)


def band_style(name: str | None) -> str:
    """A flavour-coloured band along the bottom of a tile, like the colour band on a pack (inset: no layout change)."""
    colour = flavour_colour(name)
    return f"box-shadow: inset 0 -12px 0 {colour};" if colour else ""


def swatch_style(name: str | None) -> str:
    """CSS for a flavour tile's number circle: the flavour's colour, a readable number on it, and a thin outline when
    the colour is too light to show on a white tile. Empty when the name matches no flavour word."""
    colour = flavour_colour(name)
    if not colour:
        return ""
    ink = "#FFFFFF" if contrast(colour, "#FFFFFF") >= contrast(colour, "#000000") else "#000000"
    outline = " box-shadow: inset 0 0 0 3px rgba(0,0,0,0.14);" if contrast(colour, "#FFFFFF") < 1.3 else ""
    return f"background: {colour}; color: {ink};{outline}"


_env = Environment(loader=FileSystemLoader([str(TEMPLATES_DIR), str(TEMPLATES_DIR / "feed"),
                                            str(TEMPLATES_DIR / "reel")]),
                   undefined=StrictUndefined, autoescape=True)
_env.filters["kw"] = keyword_html
_env.filters["words"] = words_html
_env.filters["swatch"] = swatch_style
_env.filters["band"] = band_style


def file_url(p: Path) -> str:
    return p.resolve().as_uri()


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio of two #RRGGBB colours."""
    def lum(hexv: str) -> float:
        ch = [int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def small_text_on(bg: str, preferred: str, *options: str) -> str:
    """Small text needs 4.5:1. Keep the brand's choice when it passes, else take the option with the most contrast."""
    return preferred if contrast(preferred, bg) >= 4.5 else max(options, key=lambda x: contrast(x, bg))


def base_vars(tokens: dict, logo: Path | None, w: int, h: int) -> dict:
    t = {k: v["hex"] for k, v in tokens["colors"].items()}
    # D24 roles → template CSS variables (accent = brand blocks, primary = ink/dark, background = paper)
    c = {"accent": t["brand"], "primary": t["ink"], "background": t["paper"], "text": t["ink"],
         "text_on_accent": t["on_brand"], "text_on_primary": t["on_ink"], "neutral": t["neutral"],
         # large headlines keep the brand's on-brand colour; text under ~48 px gets one that passes 4.5:1 (D39)
         "text_on_accent_small": small_text_on(t["brand"], t["on_brand"], t["ink"], t["paper"]),
         # D42: the keyword in a headline on the brand colour must differ from the rest of the headline
         # (ink when the headline is light, paper when the analysis chose dark text on the brand colour)
         "kw_on_accent": t["ink"] if contrast(t["on_brand"], t["ink"]) >= 3 else t["paper"]}
    font_file = REPO_ROOT / tokens["typography"]["files"][tokens["typography"]["heading_family"]]
    return {"c": c, "w": w, "h": h, "font_url": file_url(font_file),
            "heading_weight": tokens["typography"]["heading_weight"],
            "body_weight": tokens["typography"]["body_weight"],
            "logo_url": file_url(logo) if logo else ""}


_MEASURE_JS = """
() => {
  const out = {texts: [], images: []};
  document.querySelectorAll('.txt').forEach(el => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (r.width === 0 || r.height === 0 || cs.visibility === 'hidden') return;
    const sc = el.closest('.scene');
    out.texts.push({text: el.innerText, x: r.x, y: r.y, w: r.width, h: r.height,
                    font_size: parseFloat(cs.fontSize), overflow: el.dataset.overflow === '1',
                    font_family: cs.fontFamily, scene: sc ? sc.id : null});
  });
  document.querySelectorAll('.card img, .logo img, img.photo').forEach(img => {
    const r = img.getBoundingClientRect();
    const sc = img.closest('.scene');
    const box = (img.closest('.card') || img).getBoundingClientRect();   // the visible card, not just the img
    out.images.push({src: img.getAttribute('src'), w: r.width, h: r.height,
                     natural_w: img.naturalWidth, natural_h: img.naturalHeight,
                     x: box.x, y: box.y, box_w: box.width, box_h: box.height,
                     is_logo: !!img.closest('.logo'), is_photo: img.classList.contains('photo'),
                     scene: sc ? sc.id : null});
  });
  return out;
}
"""


class Renderer:
    def __init__(self):
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch()

    def close(self) -> None:
        self.browser.close()
        self._pw.stop()

    def _page(self, w: int, h: int) -> Page:
        return self.browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)

    def render_still(self, template: str, variables: dict, html_path: Path, png_path: Path) -> dict:
        html = _env.get_template(f"{template}.html.j2").render(**variables)
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(html, encoding="utf-8")
        page = self._page(variables["w"], variables["h"])
        try:
            page.goto(file_url(html_path))
            page.evaluate("() => window.__ready")
            page.wait_for_timeout(50)
            measure = page.evaluate(_MEASURE_JS)
            png_path.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(png_path), full_page=False)
        finally:
            page.close()
        return measure

    def render_reel(self, variables: dict, html_path: Path, out_mp4: Path, cover_png: Path,
                    duration_s: float, measure_at: list[float]) -> dict:
        html = _env.get_template("reel.html.j2").render(**variables)
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(html, encoding="utf-8")
        frames_dir = out_mp4.parent / "frames"
        shutil.rmtree(frames_dir, ignore_errors=True)
        frames_dir.mkdir(parents=True)
        page = self._page(*REEL)
        measures = []
        try:
            page.goto(file_url(html_path))
            page.evaluate("() => window.__ready")
            n = int(round(duration_s * FPS))
            measure_frames = {int(t * FPS) for t in measure_at}
            for i in range(n):
                page.evaluate(f"() => window.__seek({i * 1000 / FPS:.3f})")
                page.screenshot(path=str(frames_dir / f"{i:04d}.png"))
                if i in measure_frames:
                    m = page.evaluate(_MEASURE_JS)
                    m["t"] = round(i / FPS, 2)
                    measures.append(m)
            shutil.copy2(frames_dir / f"{int(min(1.2, duration_s / 2) * FPS):04d}.png", cover_png)
        finally:
            page.close()
        encode_mp4(frames_dir, out_mp4)
        shutil.rmtree(frames_dir, ignore_errors=True)  # frames are not kept (package size, S05)
        return {"scenes": measures}


def encode_mp4(frames_dir: Path, out_mp4: Path) -> None:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found — install it (brew install ffmpeg)")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames_dir / "%04d.png"),
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
           "-shortest", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18",
           "-preset", "medium", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd, check=True)
