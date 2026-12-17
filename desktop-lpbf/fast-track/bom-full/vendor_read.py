"""Read vendor product pages through the lab Pi's browser rig, one caller at a time.

The rig (byu-vcl's rig.sh: Xvfb, a SOCKS tunnel through a lab Pi, headed Chrome with DevTools on
127.0.0.1:9222) must already be running. Every read is appended to reads.csv next to this file.

    python vendor_read.py url URL [URL ...]          # title, final URL and the price lines of each page
    python vendor_read.py links URL REGEX            # links on a page whose text or href matches REGEX
    python vendor_read.py boltdepot SPEC [SPEC ...]  # Bolt Depot metric socket screws by spec
          SPEC = head:grade:diameter:pitch:length, e.g. button:18-8:6:1.0:12  (head: cap, button, flat;
          grade: 18-8 or 316)

Rules this script enforces (CLAUDE.md, the request on PR 294):
- only the vendor sites in ALLOW are opened: the tunnel relays everything the browser loads;
- a page that shows a bot check or an access block is recorded once, with one screenshot, and that
  site is never opened again in this run (no retries, no workarounds). McMaster-Carr answered
  "Access has been restricted" on 2026-12-16 and is listed in BLOCKED from the start;
- a lock serializes callers, since several workers share the one browser.
"""
from __future__ import annotations

import csv
import fcntl
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
READS = HERE / "reads.csv"
STATE = Path("/tmp/vr")
LOCK = STATE / "rig.lock"
BLOCKED_FILE = STATE / "blocked.txt"
FIELDS = ["read_utc", "vendor", "query", "url", "final_url", "title", "status", "product_no", "each_usd",
          "pack_usd", "pack_qty", "bulk_usd", "bulk_qty", "price_lines"]

ALLOW = {
    "8020.net", "digikey.com", "boltdepot.com", "automationdirect.com", "mouser.com", "misumi-ec.com",
    "swagelok.com", "thorlabs.com", "edmundoptics.com", "alliedelec.com", "newark.com", "grainger.com",
    "uline.com", "globalindustrial.com", "mscdirect.com", "phoenixcontact.com", "tameson.com",
    "speedymetals.com", "onlinemetals.com", "midweststeelsupply.com", "metalsdepot.com", "trcelectronics.com",
    "adafruit.com", "pishop.us", "digilent.com", "labfacility.com", "zaber.com", "kele.com", "brennaninc.com",
    "omega.com", "coleparmer.com", "idec.com", "weidmueller.com", "alliedelec.com", "sager.com",
    "galco.com", "wolfautomation.com", "lcom.com", "l-com.com", "fastenal.com", "zoro.com", "accu.co.uk",
    "trimcraftaviationrc.com", "albanycountyfasteners.com", "rs-online.com", "us.rs-online.com",
    "mcmaster.com", "woodcraft.com", "strongtie.com", "homedepot.com", "parker.com", "gems.com",
    "gemssensors.com", "eksmaoptics.com", "standa.lt", "machinevisiondirect.com", "picotech.com",
    "solutionsdirectonline.com", "saginawcontrol.com", "justrite.com", "denios.us", "safetyemporium.com",
    "jmacsupply.com", "pcbpiezotronics.com", "teknic.com", "ebmpapst.us", "sensata.com", "igus.com",
    # second pass (23:15Z): makers' and distributors' own product pages named in the gap briefs
    "bambulab.com", "beeplastic.com", "professionalplastics.com", "curbellplastics.com", "idealvac.com",
    "lesker.com", "escooptics.com", "accuglassproducts.com", "hummel.com", "panduit.com", "murrelektronik.com",
    "harting.com", "ampcosafetytools.com", "safetysign.com", "cleatech.com", "airgas.com",
    "harrisproductsgroup.com", "teyuchiller.com", "platt.com", "wireandcableyourway.com", "pexco.com",
    "crydom.com", "winford.com", "waveshare.com", "partssource.com", "sustainablesupply.com", "instrumart.com",
    "globaltestsupply.com", "canakit.com", "dwyeromega.com", "raptorsupplies.com", "tcdirect.com",
    "raspberrypi.com", "esco.com", "nailgundepot.com", "unistrut.us",
}
BLOCKED_START = {"mcmaster.com"}
BLOCK = re.compile(r"just a moment|access (has been |is )?(restricted|denied)|captcha|verify you are (a )?human|"
                   r"unusual (traffic|activity|in your)|are you a robot|press (&|and) hold|checking your browser|"
                   r"you have been blocked|request blocked|bot (check|detection)", re.I)
PRICE = re.compile(r"\$\s?\d[\d,]*(\.\d+)?")


def site(url: str) -> str:
    host = urlparse(url).hostname or ""
    for d in sorted(ALLOW, key=len, reverse=True):
        if host == d or host.endswith("." + d):
            return d
    return ""


def blocked() -> set[str]:
    s = set(BLOCKED_START)
    if BLOCKED_FILE.exists():
        s |= {l.strip() for l in BLOCKED_FILE.read_text().splitlines() if l.strip()}
    return s


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def append(rows: list[dict]) -> None:
    new = not READS.exists()
    with open(READS, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


def money(s: str) -> str:
    m = PRICE.search(s or "")
    return m.group(0).replace("$", "").replace(",", "").strip() if m else ""


def parse_boltdepot(text: str) -> dict:
    """The first product row under Bolt Depot's 'Prod. #' header."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for i, l in enumerate(lines):
        if l.startswith("Prod. #"):
            hdr = [h.strip() for h in l.split("\t")]
            for row in lines[i + 1:i + 4]:
                cells = [c.strip() for c in row.split("\t")]
                if cells and re.fullmatch(r"\d{3,6}", cells[0]):
                    d = dict(zip(hdr, cells))
                    out = {"product_no": cells[0]}
                    for key, (pk, qk) in {"Each price": ("each_usd", None), "Bag price": ("pack_usd", "pack_qty"),
                                          "Box price": ("pack_usd", "pack_qty"), "Bulk price": ("bulk_usd", "bulk_qty")}.items():
                        v = d.get(key, "")
                        if v:
                            out[pk] = money(v)
                            if qk:
                                m = re.search(r"/\s*([\d,]+)", v)
                                out[qk] = m.group(1).replace(",", "") if m else ""
                    return out
    return {}


def read(pg, url: str, query: str = "") -> dict:
    s = site(url)
    rec = {"read_utc": now(), "vendor": s, "query": query, "url": url}
    if not s:
        rec["status"] = "refused: not a vendor site on the allow list"
        return rec
    if s in blocked():
        rec["status"] = "skipped: site blocked the rig earlier"
        return rec
    try:
        pg.goto(url, wait_until="domcontentloaded", timeout=45000)
    except Exception as e:  # noqa: BLE001
        rec["status"] = f"error: {str(e)[:80]}"
        return rec
    text = ""
    for _ in range(15):
        time.sleep(1)
        try:
            text = pg.inner_text("body")
        except Exception:  # noqa: BLE001
            continue
        if PRICE.search(text) or BLOCK.search(text[:4000]):
            break
    rec["final_url"] = pg.url
    rec["title"] = pg.title()[:160]
    # a challenge page can say so only in its title (Digi-Key's Cloudflare "Just a moment...", 2026-12-16)
    m = BLOCK.search(text[:4000]) or BLOCK.search(rec["title"])
    if m:
        rec["status"] = f"blocked: {m.group(0)}"
        shot = STATE / f"blocked-{s}-{int(time.time())}.png"
        pg.screenshot(path=str(shot))
        with open(BLOCKED_FILE, "a") as f:
            f.write(s + "\n")
        return rec
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    pl = [l[:140] for l in lines if PRICE.search(l)][:8]
    rec["price_lines"] = " | ".join(pl)
    if s == "boltdepot.com":
        rec.update(parse_boltdepot(text))
    rec["status"] = "ok" if pl else "ok: no price on the page"
    return rec


def boltdepot_url(spec: str) -> str:
    head, grade, dia, pitch, length = spec.split(":")
    hs = {"cap": "Socket_cap", "button": "Button", "flat": "Flat"}[head]
    g = {"18-8": "18--8", "316": "316"}[grade]
    return ("https://boltdepot.com/Browse?Units=Metric&Category=Socket_screws"
            f"&F_Head_style={hs}&F_Material=Stainless_steel&F_Grade={g}"
            f"&F_Diameter={dia}mm&F_Thread_pitch={pitch}mm&F_Length={length}mm")


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in {"url", "links", "boltdepot"}:
        print(__doc__)
        return 2
    from playwright.sync_api import sync_playwright

    STATE.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        with sync_playwright() as p:
            b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            ctx = b.contexts[0]
            pg = ctx.pages[0] if ctx.pages else ctx.new_page()
            if argv[0] == "links":
                url, rx = argv[1], re.compile(argv[2], re.I)
                rec = read(pg, url, "links")
                print(rec.get("status"), "|", rec.get("title", ""))
                if rec.get("status", "").startswith("ok"):
                    seen = set()
                    for a in pg.query_selector_all("a"):
                        h = a.get_attribute("href") or ""
                        t = (a.inner_text() or "").strip().replace("\n", " ")
                        if (rx.search(h) or rx.search(t)) and h not in seen:
                            seen.add(h)
                            print(f"  {t[:70]} | {h[:180]}")
                append([rec])
                return 0
            out = []
            for q in argv[1:]:
                url = boltdepot_url(q) if argv[0] == "boltdepot" else q
                rec = read(pg, url, q if argv[0] == "boltdepot" else "")
                out.append(rec)
                print(f"{rec.get('status')} | {rec.get('vendor')} | {q}\n  title: {rec.get('title', '')}\n"
                      f"  final: {rec.get('final_url', '')}\n  product: {rec.get('product_no', '')} each {rec.get('each_usd', '')} "
                      f"pack {rec.get('pack_usd', '')}/{rec.get('pack_qty', '')} bulk {rec.get('bulk_usd', '')}/{rec.get('bulk_qty', '')}\n"
                      f"  prices: {rec.get('price_lines', '')[:400]}")
                time.sleep(2)
            append(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
