#!/usr/bin/env python3
"""Set each candidate billboard in the navy column, at its layout size, side by side.

    python billboard_options.py      # -> billboard-options.png

Adapted from robot-arms PR 102 (f33242e). Each panel is the poster's navy column (17.6 in wide)
with the billboard at 124 pt in a 15.5 in box, so the line breaks and the number of lines are
what the poster would get. To use one, copy its markup into the <h1 class="bill"> in poster.html.
"""
from __future__ import annotations

import functools
import http.server
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "billboard-options.png"

# <strong> = the subject (black weight); class="tw" = the twist (yellow); &nbsp; keeps words together
OPTIONS = [
    # 1, on the poster: Sterling's idea, made conditional (nothing is screened yet)
    '<strong>Automated corrosion screening</strong> could help get <span class="nw">3D-printed</span> copper alloys <strong class="tw">onto Navy ships sooner</strong>',
    # 2, closest to Sterling's wording
    '<strong>Automated corrosion screening</strong> could help get new <span class="nw">3D-printed</span> alloys <strong class="tw">onto Navy ships</strong>',
    # 3, sailing
    'A robot that <strong>tests corrosion overnight</strong> could help <span class="nw">3D-printed</span> copper parts <strong class="tw">set sail sooner</strong>',
    # 4, the hour and the month
    'Testing seawater corrosion <strong>in an hour, not a month</strong>, could speed <span class="nw">3D-printed</span> copper alloys <strong class="tw">onto Navy ships</strong>',
    # 5, the propeller
    'Before a <span class="nw">3D-printed</span> propeller goes to sea, <strong>a robot could screen its alloy</strong> <strong class="tw">overnight</strong>',
    # 6, sailing pun first
    '<strong class="tw">Smooth sailing</strong> for <span class="nw">3D-printed</span> ship parts: <strong>a robot that screens copper alloys</strong> for corrosion overnight',
    # 7, Edison's question (rubber-duck-2)
    'Could <strong>a robot’s <span class="nw">one-hour</span> test</strong> predict how <span class="nw">3D-printed</span> Navy copper alloys <strong class="tw">fare in a month of seawater?</strong>',
    # 8, in progress, sailing
    'Our benchtop robot is learning to <strong>test ship alloys overnight</strong>, so <span class="nw">3D-printed</span> parts can <strong class="tw">set sail sooner</strong>',
]

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: "PosterSans"; font-weight: 400; src: url("fonts/PosterSans-Regular.woff2") format("woff2"); }
@font-face { font-family: "PosterSans"; font-weight: 900; src: url("fonts/PosterSans-Black.woff2") format("woff2"); }
html, body { margin: 0; background: #fff; }
.grid { display: grid; grid-template-columns: repeat(4, 17.6in); gap: 0.6in; padding: 0.6in; width: max-content; }
.col { position: relative; width: 17.6in; height: 17.2in; background: #0b1f3a; }
.n { position: absolute; left: 1.3in; top: 0.55in; font: 700 40pt "PosterSans", sans-serif; color: #f5b887; }
.bill { position: absolute; left: 1.3in; top: 1.6in; width: 15.5in; margin: 0;
        font: 400 124pt/1.13 "PosterSans", sans-serif; color: #fff; }
.bill strong { font-weight: 900; }
.bill .tw { color: #f5b887; }
.bill .nw { white-space: nowrap; }
</style></head><body><div class="grid">
""" + "".join(f'<div class="col"><span class="n">{i}</span><h1 class="bill">{o}</h1></div>\n' for i, o in enumerate(OPTIONS, 1)) + "</div></body></html>"


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    from playwright.sync_api import sync_playwright

    page_file = HERE / "_billboard_options.html"
    page_file.write_text(PAGE)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(HERE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            width_px = int((4 * 17.6 + 5 * 0.6) * 96)
            page = browser.new_page(viewport={"width": width_px, "height": 800}, device_scale_factor=2400 / width_px)
            page.goto(f"http://127.0.0.1:{server.server_port}/{page_file.name}", wait_until="networkidle")
            page.evaluate("document.fonts.ready.then(() => true)")
            page.screenshot(path=str(OUT), full_page=True)
            browser.close()
    finally:
        server.shutdown()
        page_file.unlink(missing_ok=True)
    print(f"{OUT.name} written ({len(OPTIONS)} options)")


if __name__ == "__main__":
    main()
