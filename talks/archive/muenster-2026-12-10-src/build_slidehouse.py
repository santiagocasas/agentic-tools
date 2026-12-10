"""WARNING: retired. The SlideHouse HTML (slides_muenster-2026-12-10/index.html)
is now the source of truth for this talk. Running this script overwrites it
and discards every edit made since the import (commit ee7b2b0). See README.md.

Build a SlideHouse / Slides.com-style deck from the Marp source.

Usage:
    python build_slidehouse.py [--runtime PATH_TO/slides_demo] [--fit fit.json]

Reads ``slides.md`` (Marp) next to this script and writes
``slides_muenster-2026-12-10/index.html``: one ``<section>`` per slide, every
title, text column, image and note as an absolutely positioned ``.sl-block``
on a 1280x720 canvas, so each element can be edited, copied and pasted in
SlideHouse. Speaker notes go into ``<aside class="notes">``.

The reveal.js / Slides.com runtime (``lib/``) is copied from a SlideHouse
checkout (``examples/slides_demo``) when ``--runtime`` is given and the deck
does not have it yet.

``--fit`` takes a JSON map {slide_index: font_scale} produced by a measuring
pass, so that long slides shrink their body text instead of overflowing.

Note: this script regenerates index.html. Do not run it while you have
unsaved SlideHouse edits; and after you start editing in SlideHouse, treat
the HTML as the source.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
DECK = HERE / "slides_muenster-2026-12-10"
W, H = 1280, 720
ACCENT = "#00549F"
INK = "#1F1F1F"
MUTED = "#666666"
FOOTER = "Small agents, traceable science · Münster, 10 Dec 2026"

MD = markdown.Markdown(extensions=["tables", "fenced_code", "md_in_html", "nl2br"])


def md(text: str) -> str:
    MD.reset()
    text = re.sub(r'<div class="([\w-]+)">', r'<div class="\1" markdown="1">', text.strip())
    # python-markdown needs a blank line before a list that follows a paragraph line
    text = re.sub(r"(?m)^(?![-*] |\s*$)(.+)\n(- )", r"\1\n\n\2", text)
    return MD.convert(text)


def parse(source: str):
    body = source.split("\n---\n", 1)[1]
    body = body.split("</style>", 1)[1]
    raw_slides = re.split(r"\n---\n", body)
    slides = []
    for raw in raw_slides:
        directives, notes = {}, []
        for c in re.findall(r"<!--(.*?)-->", raw, flags=re.S):
            c = c.strip()
            m = re.fullmatch(r"_?(\w+)\s*:\s*(.*)", c)
            if m and m.group(1) in {"class", "paginate", "footer"}:
                directives[m.group(1)] = m.group(2).strip().strip('"')
            else:
                notes.append(c)
        raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S).strip()
        slides.append({"raw": raw, "dir": directives, "notes": "\n\n".join(notes)})
    return slides


def esc_attr(s: str) -> str:
    return html.escape(s, quote=True)


class Blocks:
    def __init__(self, sid: str):
        self.sid, self.n, self.out = sid, 0, []

    def _id(self):
        self.n += 1
        return f"{self.sid}b{self.n}"

    def text(self, inner, left, top, width, size, color=INK, align="left", z=10, cls=""):
        extra = f' {cls}' if cls else ''
        self.out.append(
            f'  <div class="sl-block" data-block-type="text" style="width: {width}px; height: auto; '
            f'left: {left}px; top: {top}px;" data-block-id="{self._id()}">\n'
            f'    <div class="sl-block-content{extra}" style="z-index: {z}; color: {color}; '
            f'font-size: {size}px; text-align: {align};">{inner}</div>\n  </div>')

    def rect(self, left, top, width, height, fill):
        self.out.append(
            f'  <div class="sl-block" data-block-type="shape" style="width: {width}px; height: {height}px; '
            f'left: {left}px; top: {top}px;" data-block-id="{self._id()}">\n'
            f'    <div class="sl-block-style" style="z-index: 1; opacity: 1;"><div class="sl-block-content" '
            f'data-shape-type="rectangle" style="z-index: 1;"><svg xmlns="http://www.w3.org/2000/svg" '
            f'width="100%" height="100%" preserveAspectRatio="none" viewBox="0 0 {width} {height}">'
            f'<rect class="shape-element" x="0" y="0" width="{width}" height="{height}" fill="{fill}"></rect>'
            f'</svg></div></div>\n  </div>')

    def image(self, src, left, top, width, height, alt=""):
        self.out.append(
            f'  <div class="sl-block" data-block-type="image" style="width: {width}px; height: {height}px; '
            f'left: {left}px; top: {top}px;" data-block-id="{self._id()}">\n'
            f'    <div class="sl-block-content" style="z-index: 10;"><img data-src="{src}" alt="{esc_attr(alt)}" '
            f'style="object-fit: contain; width: 100%; height: 100%;"></div>\n  </div>')


IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def image_size(path: Path):
    from struct import unpack
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = unpack(">II", head[16:24])
    return w, h


def fit_box(path, max_w, max_h):
    iw, ih = image_size(HERE / path)
    s = min(max_w / iw, max_h / ih)
    return int(iw * s), int(ih * s)


def split_divs(raw: str):
    """Split a slide body into (kind, content) chunks: cols blocks vs plain markdown."""
    chunks, pos = [], 0
    for m in re.finditer(r'<div class="(cols3?)">(.*?)\n</div>\s*\n</div>', raw, flags=re.S):
        chunks.append(("md", raw[pos:m.start()]))
        inner = m.group(2) + "\n</div>"
        cols = re.findall(r'<div(?: class="(?:box|small|tiny)")?>(.*?)</div>', inner, flags=re.S)
        boxed = '<div class="box">' in inner
        chunks.append((m.group(1), (cols, boxed)))
        pos = m.end()
    chunks.append(("md", raw[pos:]))
    return [(k, c) for k, c in chunks if k != "md" or c.strip()]


def build_slide(i: int, s: dict, scale: float) -> str:
    raw, cls = s["raw"], s["dir"].get("class", "")
    sid = f"s{i:02d}"
    b = Blocks(sid)
    bg = ACCENT if cls == "part" else "#ffffff"
    title = ""
    m = re.match(r"^(#{1,2})\s+(.*)$", raw, flags=re.M)

    if cls == "part":
        h1 = re.search(r"^#\s+(.*)$", raw, flags=re.M)
        h2 = re.search(r"^##\s+(.*)$", raw, flags=re.M)
        b.text(f"<b>{h1.group(1)}</b>", 100, 250, 1080, 60, color="#ffffff")
        if h2:
            b.text(h2.group(1), 100, 350, 1080, 34, color="#ffffff")
        title = h1.group(1)
    elif cls == "lead":
        b.rect(0, 0, 24, H, ACCENT)
        h1 = re.search(r"^#\s+(.*)$", raw, flags=re.M)
        h2 = re.search(r"^##\s+(.*)$", raw, flags=re.M)
        rest = re.sub(r"^#{1,2}\s+.*$", "", raw, flags=re.M).strip()
        text_w = 1080
        for tag in re.findall(r"<img[^>]*position:\s*absolute[^>]*>", rest):
            rest = rest.replace(tag, "")
            st = dict(re.findall(r"([\w-]+):\s*(\d+)px", tag))
            iw, ih = int(st.get("width", 150)), int(st.get("height", 150))
            left = W - int(st["right"]) - iw if "right" in st else int(st.get("left", 0))
            left = max(left, W - iw - 75)  # keep clear of the 1080px-wide title/subtitle blocks
            itop = H - int(st["bottom"]) - ih if "bottom" in st else int(st.get("top", 0))
            clean = re.sub(r"position:\s*absolute;?|(top|bottom|left|right):\s*\d+px;?", "", tag)
            b.text(clean, left, itop, iw + 12, 16, z=20)
            text_w = min(text_w, left - 100 - 30)
        top = 150
        b.text(f"<b>{h1.group(1)}</b>", 100, top, 1080, 54, color=ACCENT)
        top += 90
        if h2:
            b.text(h2.group(1), 100, top, 1080, 34, color="#333333")
            top += 80
        b.rect(100, top, 240, 6, ACCENT)
        top += 40
        if rest:
            b.text(md(rest), 100, top, text_w, int(24 * scale))
        title = h1.group(1)
    else:
        h = re.search(r"^##\s+(.*)$", raw, flags=re.M)
        title = h.group(1) if h else ""
        title = re.sub(r"^<p>(.*)</p>$", r"\1", md(title), flags=re.S)
        b.rect(0, 0, 24, H, ACCENT)
        b.text(f"<b>{title}</b>", 64, 40, 1150, 40, color=ACCENT)
        body = re.sub(r"^##\s+.*$", "", raw, count=1, flags=re.M).strip()

        # background-right image (Marp ![bg right:NN% contain])
        bgm = re.search(r"!\[bg right:(\d+)%[^\]]*\]\(([^)]+)\)", body)
        content_w = 1150
        if bgm:
            frac = int(bgm.group(1)) / 100
            iw = int(W * frac)
            src = bgm.group(2)
            w, h = fit_box(src, iw - 30, H - 40)
            b.image(src, W - iw + (iw - w) // 2, (H - h) // 2, w, h, alt=title)
            body = body.replace(bgm.group(0), "").strip()
            content_w = W - iw - 64 - 30

        # inline image(s): place under the title, text follows
        top = 120
        im = IMG_RE.search(body)
        cols_at = body.find('<div class="cols')
        if im and cols_at != -1 and im.start() > cols_at:
            im = None  # handled per column below
        if im and not bgm:
            src = im.group(2)
            w, h = fit_box(src, content_w, 470)
            b.image(src, 64 + (content_w - w) // 2, top, w, h, alt=im.group(1))
            top += h + 15
            body = body.replace(im.group(0), "").strip()

        size = int(26 * scale)
        for kind, chunk in split_divs(body):
            if kind == "md":
                # small/tiny captions become their own block at the bottom
                caps = re.findall(r'<div class="(small|tiny)">(.*?)</div>', chunk, flags=re.S)
                main = re.sub(r'<div class="(small|tiny)">.*?</div>', "", chunk, flags=re.S).strip()
                if main:
                    b.text(md(main), 64, top, content_w, size, cls="sh-body")
                    top = None  # following blocks are positioned by the fit pass
                for c_cls, c in caps:
                    fs = int((18 if c_cls == "small" else 15) * scale)
                    b.text(md(c), 64, "__CAP__", content_w, fs, color=MUTED, cls="sh-caption")
            else:
                cols, boxed = chunk
                n = len(cols)
                gap = 30
                cw = (content_w - gap * (n - 1)) // n
                for k, c in enumerate(cols):
                    cim = IMG_RE.search(c)
                    if cim:
                        w, h = fit_box(cim.group(2), cw, 430)
                        c = c.replace(cim.group(0), f'<img src="{cim.group(2)}" alt="{esc_attr(cim.group(1))}" '
                                      f'style="width:{w}px;height:{h}px;display:block;margin:0 auto;">')
                    inner = md(c)
                    if boxed:
                        inner = f'<div class="sh-box">{inner}</div>'
                    b.text(inner, 64 + k * (cw + gap), top if top is not None else "__NEXT__",
                           cw, size, cls="sh-body")
                top = None
        b.text(FOOTER, 64, 680, 800, 14, color="#999999")

    out = [f'<section data-id="{sid}" data-title="{esc_attr(re.sub("<[^>]+>", "", title))}" '
           f'data-background-color="{bg}">']
    out += resolve_positions(b.out)
    if s["notes"]:
        out.append(f'  <aside class="notes">{md(s["notes"])}</aside>')
    out.append("</section>")
    return "\n".join(out)


def resolve_positions(blocks):
    """Stack blocks whose top is __NEXT__/None below the previous body, and captions at the bottom.

    Heights are unknown before rendering, so we use a coarse estimate here; the
    measuring pass (fit.json) shrinks fonts if anything still overflows.
    """
    resolved, cursor = [], 120
    for blk in blocks:
        mtop = re.search(r"top: ([^;]+)px;", blk)
        t = mtop.group(1)
        if t == "None" or t == "__NEXT__":
            blk = blk.replace(f"top: {t}px;", f"top: {cursor}px;", 1)
        elif t == "__CAP__":
            blk = blk.replace("top: __CAP__px;", "top: 0px;", 1).replace(
                'class="sl-block"', 'class="sl-block sh-cap-pending"', 1)
        else:
            try:
                cursor = max(cursor, int(t))
            except ValueError:
                pass
        resolved.append(blk)
    return resolved


STYLE = f"""
.reveal .sl-block .sl-block-content {{ font-family: Montserrat, Helvetica, sans-serif; line-height: 1.35; }}
.reveal .sl-block[data-block-type="text"] ul, .reveal .sl-block[data-block-type="text"] ol
  {{ margin: 0; padding-left: 1.2em; }}
.reveal .sl-block[data-block-type="text"] li {{ margin-bottom: 0.3em; }}
.reveal .sl-block[data-block-type="text"] p {{ margin: 0 0 0.45em 0; }}
.reveal .sl-block-content h3 {{ font-size: 1em; margin: 0 0 0.3em 0; color: {ACCENT}; }}
.reveal .sl-block-content table {{ border-collapse: collapse; width: 100%; font-size: 0.82em;
  border-top: 2px solid {INK}; border-bottom: 2px solid {INK}; }}
.reveal .sl-block-content th, .reveal .sl-block-content td {{ padding: 5px 12px; text-align: left; vertical-align: top; }}
.reveal .sl-block-content thead th {{ border-bottom: 1px solid {INK}; color: {ACCENT}; font-weight: 700; }}
.reveal .sl-block-content code {{ font-family: "Courier New", monospace; font-size: 0.88em; background: #f2f4f7; padding: 0 4px; border-radius: 3px; }}
.reveal .sl-block-content pre {{ background: #f6f8fa; border: 1px solid #e1e4e8; border-radius: 6px; padding: 10px 14px;
  font-size: 0.62em; line-height: 1.35; white-space: pre-wrap; word-break: break-all; overflow: hidden; margin: 0 0 0.5em 0; text-align: left; box-shadow: none; width: auto; }}
.reveal .sl-block-content pre code {{ background: none; padding: 0; font-size: 1em; }}
.reveal .sl-block-content blockquote {{ margin: 0 0 0.5em 0; padding: 4px 18px; border-left: 4px solid #ccc;
  color: #444; font-style: italic; width: auto; background: none; box-shadow: none; }}
.reveal .sl-block-content .rule {{ border-left: 5px solid {ACCENT}; padding-left: 22px; }}
.reveal .sl-block-content .sh-box {{ border: 2px solid #ddd; border-radius: 10px; padding: 12px 18px; }}
.reveal .sl-block-content .prelim {{ color: #b5470b; font-weight: bold; }}
.reveal .sl-block-content .small {{ font-size: 0.72em; }}
.reveal .sl-block-content .tiny {{ font-size: 0.58em; color: {MUTED}; }}
.reveal .sl-block-content kbd {{ border: 1px solid #aaa; border-radius: 3px; padding: 0 5px; font-size: 0.85em; }}
"""


def build(fit: dict) -> str:
    slides = parse((HERE / "slides.md").read_text())
    sections = [build_slide(i + 1, s, fit.get(str(i + 1), 1.0)) for i, s in enumerate(slides)]
    cfg = {"deck": {"id": 1, "slug": "muenster-2026-12-10",
                    "title": "Small agents, traceable science",
                    "description": "Münster, 10 Dec 2026", "width": W, "height": H, "margin": 0.05,
                    "notes": {}, "theme_font": "montserrat", "font_typekit": None, "font_google": None,
                    "user": {"username": "santiagocasas", "name": "Santiago Casas"}},
           "theme": {"font_typekit": None, "font_google": None}}
    return f"""<!DOCTYPE html>
<html class="sl-root decks export offline loaded"><head>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover, minimal-ui">
<meta charset="utf-8">
<title>Small agents, traceable science</title>
<meta name="description" content="Münster, CMTC / CDSC, 10 December 2026">
<link rel="stylesheet" type="text/css" href="lib/offline-v2.css">
<style>{STYLE}</style>
</head>
<body class="reveal-viewport theme-font-montserrat theme-color-white-blue">
<div class="reveal"><div class="slides">

{chr(10).join(sections)}

</div></div>
<script>
var SLConfig = {json.dumps(cfg)};
SLConfig.fonts_url = 'lib/fonts/';
</script>
<script src="lib/reveal.js"></script>
<script src="lib/reveal-plugins.js"></script>
<script src="lib/offline.js"></script>
<script>
Reveal.initialize({{
  width: {W}, height: {H}, margin: 0.05,
  hash: true, controls: true, progress: true, mouseWheel: false,
  showNotes: false, slideNumber: true, fragmentInURL: true,
  autoSlide: 0, autoSlideStoppable: true,
  autoAnimateMatcher: SL.deck.AutoAnimate.matcher,
  center: false, shuffle: false, loop: false, rtl: false,
  navigationMode: 'default', transition: 'slide', backgroundTransition: 'slide',
  highlight: {{ escapeHTML: false }},
  plugins: [ RevealZoom, RevealNotes, RevealMarkdown, RevealHighlight ]
}});
</script>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", type=Path, help="a Slides.com/SlideHouse deck folder to copy lib/ from")
    ap.add_argument("--fit", type=Path, help="JSON layout from layout_pass.py")
    a = ap.parse_args()
    DECK.mkdir(exist_ok=True)
    if a.runtime and not (DECK / "lib").exists():
        shutil.copytree(a.runtime / "lib", DECK / "lib")
    img_dst = DECK / "img"
    img_dst.mkdir(exist_ok=True)
    for f in (HERE / "img").iterdir():
        if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".svg"}:
            shutil.copy2(f, img_dst / f.name)
    fit = json.loads(a.fit.read_text()) if a.fit and a.fit.exists() else {}
    html_out = build(fit.get("scale", {}))
    # positions measured by layout_pass.py (block id -> top), applied last
    for bid, top in fit.get("tops", {}).items():
        html_out = re.sub(rf'(style="[^"]*?top: )\d+(px;"[^>]*data-block-id="{bid}")',
                          rf"\g<1>{top}\2", html_out)
    html_out = html_out.replace('class="sl-block sh-cap-pending"', 'class="sl-block"')
    (DECK / "index.html").write_text(html_out)
    print(f"wrote {DECK / 'index.html'}")


if __name__ == "__main__":
    main()
