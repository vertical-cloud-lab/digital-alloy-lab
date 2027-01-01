#!/usr/bin/env python3
"""Jan 1 reads for decisions 4 and 21 through the lab's browser rig (CLAUDE.md, "Onshape: signing in through the
browser": `rig.sh start`, `check`, `stop`): Sager's stock and price of the Omron D4NS-4CF (the beam tube halves'
switches, S5-SHELL-SW; decision 1 says buy door switches there if it has them) and Edmund Optics' stock and price of
the three Ø100 x 5 mm windows (W-29608, and the fallbacks L020 and L227).

    python3 read_jan1.py            # page text -> /tmp/jan1-reads (not committed); jan1.csv was written from it by hand

Read only: a product or search page is opened and its text read. Nothing is signed in to, added to a cart, filled in or
clicked. A page that shows a bot check stops that seller.
"""
import csv
import pathlib
import re
import sys
import time

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
CACHE = pathlib.Path("/tmp/jan1-reads")
CACHE.mkdir(exist_ok=True)
CHECK = re.compile(r"just a moment|attention required|access denied|pardon our interruption|robot check|security check|"
                   r"human verification|are you a human|captcha|request unsuccessful", re.I)
PAGES = [
    # Sager's search URL (?q= or ?Ntt=) redirects to its home page; its own search box found this page on Jan 1
    ("S5-SHELL-SW", "D4NS-4CF", "Sager", "https://www.sager.com/product/d4ns-4cf-omron-automation/3943795"),
    ("W-29608", "29-608", "Edmund Optics", "https://www.edmundoptics.com/p/100mm-dia-5mm-thick-yag-bbar-10-fused-silica-window/55528/"),
    ("L020", "29-605", "Edmund Optics", "https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-i-10-fused-silica-window/55526/"),
    ("L227", "29-606", "Edmund Optics", "https://www.edmundoptics.com/p/100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525/"),
]


def text_of(page):
    try:
        return page.inner_text("body", timeout=15000)
    except Exception:  # noqa: BLE001
        return page.content()


def main():
    rows = []
    with sync_playwright() as p:
        br = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        ctx = br.contexts[0] if br.contexts else br.new_context()
        page = ctx.new_page()
        blocked = set()
        for pid, part, seller, url in PAGES:
            if seller in blocked:
                rows.append(dict(id=pid, part_number=part, seller=seller, read_utc="", price_each_usd="", stock="",
                                 url=url, note="not read: the seller showed a bot check on an earlier page"))
                continue
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(6)
            title = page.title()
            txt = text_of(page)
            if CHECK.search(title) or (len(txt) < 1500 and CHECK.search(txt)):
                page.screenshot(path=str(CACHE / f"check-{seller.split()[0]}.png"))
                blocked.add(seller)
                rows.append(dict(id=pid, part_number=part, seller=seller, read_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                                 price_each_usd="", stock="", url=url, note=f"not read: bot check ({title[:60]})"))
                continue
            (CACHE / f"{pid}.txt").write_text(f"{url}\n{title}\n\n{txt}")
            rows.append(dict(id=pid, part_number=part, seller=seller, read_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                             price_each_usd="", stock="", url=url, note=title[:100]))
            print(pid, url, title[:80], len(txt), flush=True)
            time.sleep(3)
        page.close()
    with open(CACHE / "raw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
