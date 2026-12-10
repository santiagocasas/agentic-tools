"""WARNING: retired. The SlideHouse HTML (slides_muenster-2026-12-10/index.html)
is now the source of truth for this talk. Running this script overwrites it
and discards every edit made since the import (commit ee7b2b0). See README.md.

Measure the generated SlideHouse deck in Chromium and stack its blocks.

Run after build_slidehouse.py; it rewrites fit.json and rebuilds until every
slide's body fits above the footer. Needs Playwright with Chromium.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
DECK = HERE / "slides_muenster-2026-12-10" / "index.html"
FIT = HERE / "fit.json"
BOTTOM = 665

MEASURE = """
() => {
  const out = [];
  document.querySelectorAll('.reveal .slides > section').forEach((sec, i) => {
    const blocks = [];
    sec.querySelectorAll(':scope > .sl-block').forEach(b => {
      const c = b.querySelector('.sl-block-content');
      blocks.push({id: b.dataset.blockId, type: b.dataset.blockType,
                   left: b.offsetLeft, top: b.offsetTop, width: b.offsetWidth,
                   height: Math.max(b.offsetHeight, c ? c.scrollHeight : 0),
                   cls: c ? c.className : ''});
    });
    out.push(blocks);
  });
  return out;
}
"""


def build(fit):
    FIT.write_text(json.dumps(fit, indent=1))
    subprocess.run([sys.executable, str(HERE / "build_slidehouse.py"), "--fit", str(FIT)], check=True,
                   stdout=subprocess.DEVNULL)


def measure(page):
    page.goto(DECK.as_uri())
    page.wait_for_timeout(1500)
    # make every slide laid out (reveal hides non-current slides with display:none)
    page.add_style_tag(content=".reveal .slides > section { display: block !important; }")
    page.wait_for_timeout(300)
    return page.evaluate(MEASURE)


def stack(blocks):
    tops, cursor = {}, 120
    for b in blocks:
        if b["type"] == "image" and b["top"] <= 125 and b["left"] + b["width"] / 2 < 700:
            cursor = max(cursor, b["top"] + b["height"] + 15)
    prev_left, row_top, row_bottom = None, cursor, cursor
    for b in blocks:
        if "sh-body" in b["cls"]:
            if prev_left is not None and b["left"] > prev_left:
                top = row_top
            else:
                row_top = top = cursor
                row_bottom = cursor
            tops[b["id"]] = top
            row_bottom = max(row_bottom, top + b["height"] + 16)
            cursor = row_bottom
            prev_left = b["left"]
        elif "sh-caption" in b["cls"]:
            tops[b["id"]] = cursor
            cursor += b["height"] + 6
            prev_left = None
    end = cursor
    return tops, end


def main():
    fit = {"scale": {}, "tops": {}}
    build(fit)
    with sync_playwright() as p:
        browser = p.chromium.launch(**({"executable_path": os.environ["CHROME_PATH"]} if os.environ.get("CHROME_PATH") else {}))
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        for it in range(8):
            data = measure(page)
            tops, over = {}, []
            for i, blocks in enumerate(data, start=1):
                t, end = stack(blocks)
                tops.update(t)
                if end > BOTTOM:
                    over.append((i, end))
            fit["tops"] = tops
            for i, end in over:
                s = fit["scale"].get(str(i), 1.0)
                fit["scale"][str(i)] = round(s * max(0.8, (BOTTOM - 120) / (end - 120)) * 0.99, 3)
            build(fit)
            print(f"pass {it}: overflowing slides {over}")
            if not over:
                break
        browser.close()


if __name__ == "__main__":
    main()
