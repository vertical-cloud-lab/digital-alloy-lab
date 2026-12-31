#!/usr/bin/env python3
"""Re-read price, stock and lead time for the lines whose sellers refuse a plain HTTP client, through the lab's
browser rig: headed Chrome on a virtual display, its traffic sent out through a lab Pi (see "Onshape: signing in
through the browser" in the repo's CLAUDE.md for `rig.sh start`, `check` and `stop`).

    python3 shop/jan4-final/reads/read_rig.py fetch [seller ...]   # open the pages, keep each in the cache
    python3 shop/jan4-final/reads/read_rig.py parse                # cache -> reads/rig.csv (also run by fetch)
    python3 shop/jan4-final/reads/read_rig.py one <url>            # open one page and print what was seen
    python3 shop/jan4-final/reads/read_rig.py look <url> ...       # pages not on the list (a possible equal)

Read only: a product page is opened and read. Nothing is signed in to, added to a cart, filled in or clicked.
One page at a time, and at least 2 to 4 s between two pages of the same seller. A page that shows a bot check, a
CAPTCHA or a login wall stops that seller: one screenshot is kept under /tmp/rig-shots/ and the seller's other
lines are written as "not read".

The lines read are those of status BUY, HOLD, ONLY IF or PICK that have a link and no read of today (Dec 29, or
$RIG_TODAY) in `shop/out/jan4-final.csv`: the rows `read_pages.py` wrote as "not read". Digi-Key and Mouser are
left to `read_dk_mouser.py`. A page that is not of one part (a dead link, a search with no result, a catalog
filter, a policy page) is written as "not read" with the reason, so the line does not claim a read.

`rig.csv` has the columns of `pages.csv` and the same rule for a price: it is written only when the page is of the
part the line names and the price is within 30 % of the list's; otherwise the line keeps its price and the stock
cell says what the page showed, for a person to check (a pack, a length or a variant can differ).

The cache (/tmp/rig-work/cache, or $RIG_CACHE) holds each page's text and HTML and is not committed.
"""
import csv
import json
import os
import pathlib
import random
import re
import sys
import time
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[2]
CACHE = pathlib.Path(os.environ.get("RIG_CACHE", "/tmp/rig-work/cache"))
SHOTS = pathlib.Path("/tmp/rig-shots")
CDP = "http://127.0.0.1:9222"
SKIP = ("Digi-Key", "Mouser")
FIELDS = ["id", "part_number", "read_utc", "how", "price_each_usd", "stock", "lead", "url", "note"]
HOW = "the seller's page (browser rig)"
TODAY = os.environ.get("RIG_TODAY", "2026-12-29")      # the day of the reads that are left alone

# a page that is a check, not a product: its title, or a short body with one of these phrases
CHECK_TITLE = re.compile(r"just a moment|attention required|access denied|pardon our interruption|robot check|"
                         r"security check|human verification|are you a human|vercel security checkpoint|"
                         r"access to this page has been denied|request unsuccessful|bot verification|"
                         r"verify your identity|captcha|403 forbidden|request blocked", re.I)
CHECK_BODY = re.compile(r"verify(ing)? (that )?you are (a )?human|press (&|and) hold|are you a robot|unusual traffic|"
                        r"checking your browser|enable javascript and cookies to continue|captcha|"
                        r"access denied|you have been blocked|request unsuccessful|not a robot|"
                        r"failed to verify your browser|pardon our interruption", re.I)
LOGIN = re.compile(r"/(login|signin|sign-in|account/login|checkpoint|errors/validatecaptcha)\b", re.I)
CHECK_ANY = re.compile(r"click the button below to continue shopping|enter the characters you see below|"
                       r"unauthorized AI agent", re.I)


def now():
    return time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())


def host(url):
    h = urllib.parse.urlsplit(url).netloc.lower()
    return re.sub(r"^(www|shop|ph)\.", "", h)


def key(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def first_token(pn):
    m = re.match(r"[^\s(;,+]+", pn.strip())
    return m.group(0) if m else ""


def fnum(v):
    try:
        return float(str(v).replace(",", "").replace("$", "").strip())
    except (TypeError, ValueError):
        return None


def todo_lines(extra=()):
    rows = list(csv.DictReader(open(FT / "shop/out/jan4-final.csv", newline="", encoding="utf-8")))
    out = []
    for r in rows:
        # not read today, or read by this script (so that a second run after the list is rebuilt reads the same lines)
        want = (r["status"] in ("BUY", "HOLD", "ONLY IF", "PICK")
                and (r["read_utc"][:10] < TODAY or "browser rig" in r["read_by"])) or r["id"] in extra
        if want and r["url"].startswith("http") and r["vendor_cart"] not in SKIP:
            out.append(r)
    return out


def list_price(r):
    """The line's price before this script's read: once the list is rebuilt with rig.csv, the line carries the read
    price and its change note keeps the old one ('re-read 2026-12-29: $7.06 each, was $6.64')."""
    was = re.findall(r"re-read \d{4}-\d\d-\d\d: \$[\d,.]+ each, was \$([\d,.]+\d)", r["changes"])
    if "browser rig" in r["read_by"] and was:
        return fnum(was[-1])
    return fnum(r["price_each_usd"])


# ---------------------------------------------------------------- the browser
def looks_like_check(title, text, url):
    """Why this page is a check or a wall, or ''."""
    if CHECK_TITLE.search(title or ""):
        return f"the page's title is {title.strip()[:60]!r}"
    if len(text) < 1500 and CHECK_BODY.search(text):
        return f"the page says {CHECK_BODY.search(text).group(0)!r}"
    if CHECK_ANY.search(text):
        return f"the page says {CHECK_ANY.search(text).group(0)!r}"
    if LOGIN.search(urllib.parse.urlsplit(url).path):
        return "the page is a sign-in or checkpoint page"
    return ""


def open_page(page, url, settle=9.0):
    """Go to url, wait for it to settle, and return what the page shows. Nothing is clicked or typed."""
    status = 0
    try:
        resp = page.goto(url, wait_until="domcontentloaded", timeout=60000)
        status = resp.status if resp else 0
    except Exception as e:  # noqa: BLE001
        return dict(url=url, final_url=page.url, status=0, title="", text="", html="", ld=[],
                    error=str(e).split("\n")[0][:120], check="")
    t0 = time.time()
    last, same = -1, 0
    title = text = ""
    while time.time() - t0 < settle:
        time.sleep(1.0)
        try:
            title = page.title()
            text = page.evaluate("() => document.body ? document.body.innerText : ''")
        except Exception:  # noqa: BLE001   (a navigation in flight)
            continue
        if looks_like_check(title, text, page.url):
            break                                   # a check: stop looking at once, nothing is waited out
        same = same + 1 if len(text) == last else 0
        last = len(text)
        if same >= 2 and len(text) > 400 and time.time() - t0 > 2.5:
            break
    try:
        html = page.content()
        ld = page.evaluate("() => [...document.querySelectorAll('script[type=\"application/ld+json\"]')]"
                           ".map(s => s.textContent)")
    except Exception:  # noqa: BLE001
        html, ld = "", []
    return dict(url=url, final_url=page.url, status=status, title=title, text=text, html=html, ld=ld, error="",
                check=looks_like_check(title, text, page.url) or
                (f"the page answered HTTP {status}" if status in (401, 403, 429) else ""))


def fetch(sellers, extra=(), limit=0, refetch=False):
    from playwright.sync_api import sync_playwright

    CACHE.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    queues = {}
    for r in todo_lines(extra):
        if sellers and not any(s.lower() in r["vendor_cart"].lower() for s in sellers):
            continue
        c = CACHE / f"{r['id']}.json"
        if c.exists() and not refetch and not json.loads(c.read_text()).get("error"):
            continue                                # kept from an earlier run (a network error is tried again)
        queues.setdefault(host(r["url"]), []).append(r)
    if limit:
        queues = {h: q[:limit] for h, q in queues.items()}
    stopped = {}
    for p in CACHE.glob("_stopped-*.json"):
        d = json.loads(p.read_text())
        stopped[d["host"]] = d["why"]
    next_ok = {h: 0.0 for h in queues}
    n = errors = 0
    seen = {}                                       # a link two lines share is opened once
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        while any(queues.values()):
            live = [h for h, q in queues.items() if q]
            h = min(live, key=lambda x: next_ok[x])
            wait = next_ok[h] - time.time()
            if wait > 0:
                time.sleep(wait)
            r = queues[h].pop(0)
            if h in stopped:
                d = dict(url=r["url"], final_url="", status=0, title="", text="", html="", ld=[], error="",
                         check="", skipped=f"the seller was stopped: {stopped[h]}")
            elif r["url"] in seen:
                d = dict(seen[r["url"]])
            else:
                d = open_page(page, r["url"])
                seen[r["url"]] = d
                next_ok[h] = time.time() + random.uniform(2.0, 4.0)
                errors = errors + 1 if d["error"] else 0
                if errors >= 5:
                    raise SystemExit("five pages in a row did not load: is the rig up? (rig.sh check)")
                if d["check"]:
                    stopped[h] = d["check"]
                    try:
                        page.screenshot(path=str(SHOTS / f"{h}.png"))
                    except Exception:  # noqa: BLE001
                        pass
                    (CACHE / f"_stopped-{h}.json").write_text(json.dumps(dict(host=h, why=d["check"], at=now())))
            d.update(id=r["id"], part_number=r["part_number"], read_utc=now(), host=h)
            (CACHE / f"{r['id']}.json").write_text(json.dumps(d))
            n += 1
            print(f"{n:3d} {r['id']:14s} {h:24s} {d['status']} {len(d['text']):6d} chars "
                  f"{(d['check'] or d.get('skipped') or d['error'] or d['title'])[:70]}", flush=True)
            if n % 5 == 0:
                parse(quiet=True)
        try:
            page.goto("about:blank")
        except Exception:  # noqa: BLE001
            pass
    parse()


# ---------------------------------------------------------------- reading a page
def squeeze(t):
    return re.sub(r"[ \t]*\n\s*", "\n", (t or "").replace("\xa0", " "))


def tokens(pn):
    """The part number's first word, and any later word of five or more characters that has a digit."""
    out = [first_token(pn)] if len(key(first_token(pn))) >= 4 else []
    for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9./-]*", pn)[1:]:
        if len(key(w)) >= 5 and re.search(r"\d", w):
            out.append(w)
    return out


def is_part(pn, *ident):
    k = key(" ".join(str(i) for i in ident))
    return any(key(w) in k for w in tokens(pn))


def read_boltdepot(t, r, d):
    pn = first_token(r["part_number"])
    m = re.search(rf"(?m)^{re.escape(pn)}\t([^\n]*)\n(Add)?", t)
    if not m:
        return dict(prices=[], stock="no price row for the product number on the page", match=False)
    row = m.group(1)
    prices = [(fnum(v), " each") for v in re.findall(r"\$([\d,.]+) / ea", row)]
    prices += [(fnum(v), f" per {n}") for v, n in re.findall(r"\$([\d,.]+) / ([\d,]+)", row)]
    bad = re.search(r"out of stock|discontinued|no longer|unavailable|back ?order\w*|special order", t, re.I)
    stock = (f"the page says '{bad.group(0)}'" if bad else
             "no stock text on the page (a price row with an Add button)" if m.group(2) else
             "no stock text on the page, and no Add button on the price row")
    return dict(prices=prices, stock=stock, match=True, extra="; ".join(f"${v:,.2f}{u}" for v, u in prices))


def read_fastenal(t, r, d):
    m = re.search(r"Online Price\n\$([\d,.]+)\n/ ([^\n]+)\n(?:Unit Price:\n\$([\d,.]+)\n/ ([^\n]+)\n)?", t)
    sku = re.search(r"\nSKU\n(\S+)", t)
    match = is_part(r["part_number"], sku.group(1) if sku else "", d["title"], d["final_url"])
    if not m:
        return dict(prices=[], stock="no price on the page", match=match)
    prices = [(fnum(m.group(1)), f" / {m.group(2)}")]
    if m.group(3):
        prices.append((fnum(m.group(3)), f" / {m.group(4)}"))
    seg = t[m.end():]
    seg = seg[:seg.find("Alternative Items")] if "Alternative Items" in seg else seg[:400]
    sc = re.search(r"Supply Chain\n([^\n]+)\n((?:[^\n]+\n)*)", seg)
    stock = sc.group(1) if sc else ""
    rest = [x for x in (sc.group(2).split("\n") if sc else []) if x and not x.startswith(("Some restrictions", "Fastenal Uses"))]
    lead, i = [], 0
    while i < len(rest):                     # 'Direct Ship' / 'Ships TOMORROW' come as pairs of lines
        if rest[i] in ("In-Branch Pick-Up", "Local Delivery", "Direct Ship") and i + 1 < len(rest):
            val = rest[i + 1] if rest[i + 1] != "Free" or i + 2 >= len(rest) else rest[i + 2]
            lead.append(f"{rest[i]}: {val}")
            i += 2 if val == rest[i + 1] else 3
        elif rest[i].startswith("This item ships"):
            lead.append(rest[i])
            i += 1
        else:
            i += 1
    pack = (prices[0][0], f"sold as a {m.group(2)} for ${prices[0][0]:,.2f}") if m.group(3) else None
    return dict(prices=prices, stock=stock, lead="; ".join(lead), match=match, pack=pack,
                extra=", ".join(f"${v:,.2f}{u}" for v, u in prices))


def read_mcmaster(t, r, d):
    pn = first_token(r["part_number"]).rstrip(",")
    qty = fnum(r["qty"]) or 1
    lens = re.search(r"Choose a Length, ft\.\n((?:[\d /]+\n)+)", t)
    lens = [x.strip() for x in lens.group(1).strip().split("\n")] if lens else []

    def feet(x):
        return sum(float(a) / float(b) if b else float(a) for a, b in re.findall(r"(\d+)(?:/(\d+))?", x))

    extra = ""
    m = re.search(rf"{re.escape(pn)}\n\$([\d,.]+) (each|per [^\n]+)\n", t)
    if m:
        prices = [(fnum(m.group(1)), " " + m.group(2))]
    else:
        m = re.search(rf"{re.escape(pn)}\n((?:[^\n$]+\n\$[\d,.]+\n)+)", t)
        if m:                                   # breaks: '1-14 each' / $45.58 / '15 or more' / $38.75
            tiers = [(q.strip(), fnum(v)) for q, v in re.findall(r"([^\n$]+)\n\$([\d,.]+)\n", m.group(1))]
            extra = ", ".join(f"${v:,.2f} ({q})" for q, v in tiers)

            def at(n):                          # the break that holds n
                best = tiers[0]
                for q, v in tiers:
                    lo = re.match(r"(\d+)", q)
                    if lo and n >= float(lo.group(1)):
                        best = (q, v)
                return best
            if "ft." in tiers[0][0] and lens:   # by the foot: a price a length offered
                prices = [(round(feet(x) * at(feet(x))[1], 2), f" for {x} ft.") for x in lens]
                prices += [(v, f" per ft. ({q})") for q, v in tiers]
            else:
                q, v = at(qty)
                prices = [(v, f" ({q})")]
        else:
            m = re.search(rf"{re.escape(pn)}\n?\t?\$?([\d,.]+(?:\t\$?[\d,.]+)+)", t)   # a catalog row: a price a length
            vals = [fnum(v.strip("$")) for v in m.group(1).split("\t")] if m else []
            after = re.search(r"Choose a Length, ft\.\n((?:[\d /]+\n)+)", t[m.end():m.end() + 400]) if m else None
            ls = [x.strip() for x in after.group(1).strip().split("\n")] if after else []
            prices = [(v, f" for {ls[i]} ft." if len(ls) == len(vals) else " (one of the row's lengths)")
                      for i, v in enumerate(vals)]
    if not prices:
        if "Filter by" in t[:6000]:
            return dict(dead="the link opens McMaster's catalog filter, not one part (no part number is picked on the line)")
        return dict(prices=[], stock="no price for the part on the public page", match=True)
    s2 = re.search(r"\n((?:Delivers|Ships|Backordered|Currently|Out of stock|Discontinued|No longer)[^\n]*)\n",
                   t[m.end() - 1:m.end() + 120])
    return dict(prices=prices, stock=s2.group(1) if s2 else "no delivery text until a length or quantity is chosen",
                lead="", match=pn.lower() in d["final_url"].lower() or pn in t,
                extra=extra or ", ".join(f"${v:,.2f}{u}" for v, u in prices[:6]))


def read_msc(t, r, d):
    m = re.search(r"Web Price\n\$([\d,.]+) ([^\n]+)\nTotal\n\$([\d,.]+)\n", t)
    ids = " ".join(re.findall(r"(?:MSC|Mfr)# ?(\S+)", t[:3000]))
    match = is_part(r["part_number"], ids, d["title"], d["final_url"])
    if not m:
        return dict(prices=[], stock="no price on the page", match=match)
    unit = {"ea.": "each"}.get(m.group(2), m.group(2).rstrip("."))
    prices = [(fnum(m.group(1)), " " + unit)]
    seg = t[m.end():m.end() + 700]
    mult = re.search(r"Enter in multiples of (\d+)", seg)
    if mult and abs(fnum(m.group(3)) - fnum(m.group(1))) > 0.005:
        prices.append((fnum(m.group(3)), f" for the least order of {mult.group(1)}"))
    seg = seg[seg.find("Add to Cart") + 12:] if "Add to Cart" in seg else seg
    seg = seg[:seg.find("Add to List")] if "Add to List" in seg else seg[:200]
    ls = [x.strip() for x in seg.split("\n") if x.strip() and not re.match(
        r"Enter |Apply|Disclaimer|Lead times are estimates|Item cut", x.strip())]
    pack = (fnum(m.group(3)), f"sold in multiples of {mult.group(1)} (${fnum(m.group(3)):,.2f} for the least order)") \
        if mult and len(prices) > 1 else None
    return dict(prices=prices, stock=ls[0] if ls else "", lead="; ".join(ls[1:3]), match=match, pack=pack,
                extra=", ".join(f"${v:,.2f}{u}" for v, u in prices))


def read_speedy(t, r, d):
    name = re.search(r"Now In: [^\n]*\n([^\n]+)", t)
    name = name.group(1).strip() if name else ""
    base = re.search(r"Base Price:\s*\n?\$([\d,.]+)", t)
    cuts = [(fnum(v), f" for {n} in.") for n, v in re.findall(r'(?m)^(\d+)"\n[^\n]*\n[\d.]+ lbs\nPrice: \$([\d,.]+)', t)]
    plates = [(fnum(v), f" for a {a} x {b} in. plate") for a, b, v in re.findall(
        r'(?m)^(\d+)"x(\d+)" Plate\n[^\n]*\n[\d.]+ lbs\nPrice: \$([\d,.]+)', t)]
    if plates and not (base or cuts):               # a plate page: the sizes it stocks, each with a price
        return dict(prices=plates, stock="no stock text on the page (an order form is shown for every size)",
                    match=False, name=name, extra=", ".join(f"${v:,.2f}{u}" for v, u in plates))
    want = re.search(r"\((\d+) in\.\)", r["part_number"])
    if want:
        prices = [c for c in cuts if c[1] == f" for {want.group(1)} in."]
    else:
        prices = [(fnum(base.group(1)), " per inch")] if base else []
        if re.match(r"pc?-\d+", r["part_number"]):          # the line names the page: a stock length can be meant
            prices += cuts
    extra = ", ".join(f"${v:,.2f}{u}" for v, u in ([(fnum(base.group(1)), " per inch")] if base else []) + cuts)
    if not (base or cuts):
        return dict(prices=[], stock="no price on the page (a list of sizes, not one size)" if "Now In:" in t else
                    "no price on the page", match=False, name=name)
    return dict(prices=prices, stock="no stock text on the page (an order form is shown for every length)",
                match=is_part(r["part_number"], d["final_url"], name), name=name, extra=extra)


def read_thorlabs(t, r, d):
    m = re.search(r"\nPrice\n\$([\d,.]+)\nAvailable\n([^\n]+)", t)
    match = is_part(r["part_number"], d["title"], d["final_url"])
    if not m:
        return dict(prices=[], stock="no price on the page", match=match)
    return dict(prices=[(fnum(m.group(1)), " each")], stock=f"Available: {m.group(2)}", match=match)


def read_uline(t, r, d):
    pn = first_token(r["part_number"])
    m = re.search(rf"(?m)^{re.escape(pn)}\t([^\n]*)((?:\n[^\n]*){{0,3}})", t)
    if not m:
        return dict(prices=[], stock="the model number has no row on the page", match=False)
    head = t[max(0, m.start() - 260):m.start()]
    per = re.search(r"PRICE PER ([A-Z]+)", head)
    unit = f" per {per.group(1).lower()}" if per else " each"
    tiers = re.search(r"\n((?:\d[\d,]*\+?\t?)+)\n$", head)
    qs = tiers.group(1).split("\t") if tiers else []
    vals = [fnum(v) for v in re.findall(r"\$([\d,.]+)", m.group(1))]
    prices = [(v, f"{unit} at {qs[i]}" if i < len(qs) else unit) for i, v in enumerate(vals)]
    ok = "IN STOCK\nSHIPS TODAY" in head and "ADD" in (m.group(1) + m.group(2))
    stock = "In stock, ships today (the column's heading, with an Add button on the row)" if ok else \
        "the row has no Add button under 'In stock, ships today': " + " ".join((m.group(1) + m.group(2)).split())[-80:]
    minq = re.search(r"\(MIN\.? (\d+)\)", head)
    return dict(prices=prices, stock=stock, match=True, lead="",
                extra=", ".join(f"${v:,.2f}{u}" for v, u in prices) + (f"; least order {minq.group(1)}" if minq else ""))


def read_edmund(t, r, d):
    m = re.search(r"Stock #(\S+) ([^\n]+)\n", t)
    if not m:
        return dict(prices=[], stock="no stock number on the page", match=False)
    seg = t[m.end():m.end() + 400]
    p = re.search(r"Qty 1(?:-\d+)?\t\$([\d,.]+)", seg) or re.search(r"\$([\d,.]+)", seg)
    stock = m.group(2).strip()
    if stock.upper() == "CONTACT US":
        stock = "'Contact Us' in place of a stock count: not in stock"
    return dict(prices=[(fnum(p.group(1)), " each")] if p else [], stock=stock,
                match=is_part(r["part_number"], m.group(1)))


TEXT_RULES = {  # host: (price, stock, lead) regexes on the page's text; {pn} is the line's part number
    "canakit.com": (r"(?m)^{pn}\n\$([\d,.]+)", r"\n(In Stock|Out of Stock|Sold Out|Back ?order[^\n]*)\n", ""),
    "dwyeromega.com": (r"\$([\d,.]+) / each\nItem# {pn}", r"\n(\d+ In Stock|Out of Stock|In Stock)\n",
                       r"\n(Additional stock ships in [^\n]+)"),
    "globaltestsupply.com": (r"Sale Price\t\$([\d,.]+)", r"Availability\t([^\n]+)", ""),
    "partssource.com": (r"Your price:\n\$([\d,.]+)", "", r"\n(Ships? [^\n]+)"),
    "krackeler.com": (r"{pn}[^\n]*\n\$([\d,.]+)", "", ""),
    "nailgundepot.com": (r"SKU {pn}\n\$([\d,.]+)", r"\n(In Stock|Out of Stock|Back ?order[^\n]*)\n", ""),
    "omc-stepperonline.com": (r"(?m)^{pn}\n(?:[^\n$]*\n){{0,7}}\$([\d,.]+)", r"(?m)^{pn}\n(In Stock|Out of Stock)$", ""),
    "winford.com": (r"(?m)^{pn}\t[^\n]*?\$([\d,.]+)", r"(All of the above items are normally stocked)", ""),
    "l-com.com": (r"{pn}\nAvailable to Ship\n[\d,]+\n(?:[^\n$]*\n){{0,3}}\$([\d,.]+)", r"(Available to Ship\n[\d,]+)", ""),
    "gemssensors.com": ("", "", r"(Lead time:\n[^\n]+)"),
    "conrad.com": ("", r"(\d[\d,.]* (?:meter|pieces?) in stock)", r"(Dispatches on [^\n]+)"),
}


def read_generic(t, r, d):
    """The page's structured data (as read_pages.py reads it), then the host's text rule."""
    from read_pages import offers, products

    prods = []
    for b in d["ld"]:
        try:
            prods += products(json.loads(b.strip()))
        except ValueError:
            continue
    pn = r["part_number"]
    out = dict(prices=[], stock="", lead="", match=is_part(pn, d["title"], d["final_url"]), name=d["title"])
    for p in prods:
        ident = " ".join(str(p.get(k, "")) for k in ("sku", "mpn", "name", "productID", "model"))
        if is_part(pn, ident) or len(prods) == 1:
            offs = offers(p)
            out["prices"] = [(v, "") for v in sorted({fnum(o.get("price") or o.get("lowPrice")) for o in offs} - {None})]
            out["stock"] = ", ".join(sorted({str(o.get("availability", "")).split("/")[-1] for o in offs} - {""}))
            out["match"] = out["match"] or is_part(pn, ident)
            break
    eur = re.search(rf"{re.escape(first_token(pn))}[^\n]*\n(?:[^\n€]*\n){{0,6}}€ ?([\d.,]+)\n([^\n]*)", t)
    if eur:                                         # a price in euros is said, never taken
        out["said"] = f"the page shows € {eur.group(1)} ({eur.group(2).strip(' .')}), not a dollar price"
    rule = TEXT_RULES.get(d["host"])
    if rule:
        flag = out["stock"]                         # the structured data's flag, kept in brackets after the page's text
        for w in tokens(pn) or [pn]:
            px, sx, lx = (x.format(pn=re.escape(w)) if x else "" for x in rule)
            m = re.search(px, t) if px else None
            if m and not out["prices"]:
                out["prices"] = [(fnum(m.group(1)), "")]
                out["match"] = True if "{pn}" in rule[0] else out["match"]
            m = re.search(sx, t) if sx else None
            if m:
                out["stock"] = " ".join(m.group(1).split()) + (f" ({flag})" if flag else "")
            m = re.search(lx, t) if lx else None
            if m and not out["lead"]:
                out["lead"] = " ".join(m.group(1).split())
            if out["prices"]:
                break
    return out


READERS = {"boltdepot.com": read_boltdepot, "fastenal.com": read_fastenal, "mcmaster.com": read_mcmaster,
           "mscdirect.com": read_msc, "speedymetals.com": read_speedy, "thorlabs.com": read_thorlabs,
           "uline.com": read_uline, "edmundoptics.com": read_edmund}


def row_for(r, d):
    """One row of rig.csv for the list's line r and the cached page d (None: never opened)."""
    out = dict(id=r["id"], part_number=r["part_number"], read_utc=(d or {}).get("read_utc", now()), how="not read",
               price_each_usd="", stock="", lead="", url="", note="")
    if d is None:
        out["note"] = "not opened"
        return out
    if d.get("skipped"):
        out["note"] = d["skipped"]
        return out
    check = d.get("check") or looks_like_check(d["title"], d["text"], d["final_url"])
    if check:
        out["note"] = f"a bot check or a wall, so the seller was stopped: {check}"
        return out
    if d["error"]:
        out["note"] = f"the page did not load: {d['error']}"
        return out
    t = squeeze(d["text"])
    if d["status"] == 404 or d["final_url"].rstrip("/").endswith("/404"):
        out["note"] = "dead link: the page answered HTTP 404"
        return out
    if re.search(r"search|[?&]q=", d["final_url"], re.I) and re.search(r"\b0 results\b|no results found", t, re.I):
        out["note"] = "dead link: the seller's search finds nothing for the part number"
        return out
    if "/policies/" in d["final_url"]:
        out["note"] = "the link is a policy page, not a product: nothing to read"
        return out
    g = READERS.get(d["host"], read_generic)(t, r, d)
    if g.get("dead"):
        out["note"] = g["dead"]
        return out
    old = list_price(r)
    ps = [p for p in g["prices"] if p[0] is not None]
    near = [p for p in ps if old and abs(p[0] - old) <= 0.30 * old]
    match = g["match"] or bool(old and any(abs(p[0] - old) <= 0.005 * old for p in ps))   # to the cent: the same item
    stock = g.get("stock") or "the page gives no stock flag"
    if g.get("said"):
        stock += "; " + g["said"]
    if match and near:
        best = min(near, key=lambda p: abs(p[0] - old))
        out["price_each_usd"] = f"{best[0]:.2f}"
        if g.get("pack") and abs(best[0] - g["pack"][0]) > 0.005 * best[0]:
            stock += "; " + g["pack"][1]            # the price taken is the unit price: the page sells a pack
    elif ps:
        shown = ", ".join(f"${v:,.2f}{u}" for v, u in ps[:4])
        why = "the page's part number was not matched" if not match else "a pack, length or variant may differ"
        stock += f"; the page shows {shown} against the list's ${old:,.2f} ({why}: check)" if old else \
            f"; the page shows {shown}"
    elif not READERS.get(d["host"]) and not g.get("stock") and not g.get("lead"):
        out["note"] = "the page loaded but no price or stock could be read from it"
        return out
    name = g.get("name") or d["title"]
    out.update(how=HOW, stock=stock, lead=g.get("lead", ""),
               note=(name.strip()[:110] + (f" | {g['extra']}" if g.get("extra") else "")).strip(" |"))
    return out


def parse(quiet=False):
    res, pages, walls = [], {}, {}
    for r in todo_lines():
        c = CACHE / f"{r['id']}.json"
        d = pages[r["id"]] = json.loads(c.read_text()) if c.exists() else None
        why = d and not d.get("skipped") and (d.get("check") or looks_like_check(d["title"], d["text"], d["final_url"]))
        if why:
            walls.setdefault(d["host"], why)
    for r in todo_lines():
        d = pages[r["id"]]
        if d and d["host"] in walls and not d.get("skipped"):
            d["check"] = walls[d["host"]]        # every line of a seller that showed a check is left unread
        res.append((r, row_for(r, d)))
    done = [(r, o) for r, o in res if o["note"] != "not opened"]
    with open(HERE / "rig.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(o for _, o in done)
    if quiet:
        return
    ok = [(r, o) for r, o in done if o["how"] != "not read"]
    print(f"{len(res)} lines: {len(ok)} read, {len(done) - len(ok)} not read, {len(res) - len(done)} not opened yet")
    by = {}
    for r, o in done:
        b = by.setdefault(r["vendor_cart"], [0, 0, 0])
        b[0 if o["how"] != "not read" else 1] += 1
        b[2] += bool(o["price_each_usd"])
    for v, (a, n, p) in sorted(by.items(), key=lambda kv: -sum(kv[1][:2])):
        print(f"  {v:24s} read {a:3d} (price taken {p:3d}), not read {n}")
    print("\nprice moved (taken, over 0.5 %):")
    for r, o in ok:
        new, old = fnum(o["price_each_usd"]), list_price(r)
        if new and old and abs(new - old) > 0.005 * old:
            print(f"  {o['id']} {r['vendor_cart']} {r['part_number'][:30]}: ${old:,.2f} -> ${new:,.2f} ({(new - old) / old:+.1%})")
    print("\nprice not taken:")
    for r, o in ok:
        if not o["price_each_usd"]:
            print(f"  {o['id']} {r['vendor_cart']} {r['part_number'][:30]} x{r['qty']} list ${list_price(r)}: {o['stock'][:230]}")
    print("\nstock and lead (other than plain in stock):")
    for r, o in ok:
        s = o["stock"].split(";")[0] + " | " + o["lead"]
        if not re.match(r"(no stock text on the page|In stock, ships today|Delivers tomorrow \||In Stock \| *$|Available: Today)", s):
            print(f"  {o['id']} {r['vendor_cart']} {r['part_number'][:30]}: {s[:200]}")
    print("\nnot read:")
    for r, o in done:
        if o["how"] == "not read":
            print(f"  {o['id']} {r['vendor_cart']} {r['part_number'][:30]}: {o['note'][:150]}")


def look(urls, show=r"\$\s?\d|in stock|out of stock|backorder|ships|deliver|lead time|availab"):
    """Open pages that are not on the list (a possible equal for a line that is out of stock) and print the lines
    of each that hold a price or a stock word. The same rules: one page at a time, a pause, a check stops the seller."""
    from playwright.sync_api import sync_playwright

    CACHE.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    stopped = {json.loads(p.read_text())["host"] for p in CACHE.glob("_stopped-*.json")}
    last = {}
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for url in urls:
            h = host(url)
            if h in stopped:
                print(f"== {url}\n   not opened: the seller was stopped")
                continue
            time.sleep(max(0.0, last.get(h, 0) + random.uniform(2.0, 4.0) - time.time()))
            d = open_page(page, url)
            last[h] = time.time()
            if d["check"]:
                stopped.add(h)
                page.screenshot(path=str(SHOTS / f"{h}.png"))
                (CACHE / f"_stopped-{h}.json").write_text(json.dumps(dict(host=h, why=d["check"], at=now())))
            name = "_look-" + re.sub(r"[^a-z0-9]+", "-", url.lower())[-60:]
            (CACHE / f"{name}.json").write_text(json.dumps(dict(d, read_utc=now(), host=h)))
            t = squeeze(d["text"]).split("\n")
            print(f"== {url}\n   {d['status']} {d['title'][:80]!r} {d['check'] or d['error']} -> {name}")
            keep = sorted({j for i, line in enumerate(t) if re.search(show, line, re.I) for j in range(max(0, i - 2), i + 2)})
            for j in keep[:90]:
                print("   " + t[j][:160])
        page.goto("about:blank")


def one(url):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0]
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        d = open_page(page, url)
        print(json.dumps({k: (v if k not in ("html", "text") else len(v)) for k, v in d.items() if k != "ld"}, indent=1))
        print(d["text"][:3000])
        CACHE.mkdir(parents=True, exist_ok=True)
        (CACHE / "_one.json").write_text(json.dumps(d))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    args = sys.argv[2:]
    if cmd == "fetch":
        lim = 0
        if "--limit" in args:
            i = args.index("--limit")
            lim = int(args[i + 1])
            del args[i:i + 2]
        fetch(args, limit=lim)
    elif cmd == "parse":
        parse()
    elif cmd == "one":
        one(args[0])
    elif cmd == "look":
        look(args)
    else:
        raise SystemExit(__doc__)
