#!/usr/bin/env python3
"""Chapter 1 of the every-step video (issue 476): Ordering.

Writes storyboard.json, order-path.csv and assets/*.png in this folder from the repo's own files, so every number on
screen traces to a file:

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch1/build_storyboard.py

Sources (see README.md for the full list):
- PR 473's fastener-level BOM, pinned at PR473 below. Its committed outputs (bom-full.csv, cart-by-vendor.csv,
  summary.json) are older than its own line files in the same commit, so this script extracts that commit's
  bom-full/ folder to /tmp/es/ch1/pr473 and merges the line files with PR 473's own code (lines.py, model.py,
  bom_full.py's spares and pack rules), adding one configuration: the video's build path.
- ../../../../parts.csv (the fast track's parts list with prices, availability and read times).
- ../../../../orders/out/*.csv (the mock orders and arrivals of issue 363), day0/README.md, README §3.8, §3.10, §3.10a.
- PR 466's shop routes (pinned at PR466) for the pieces cut outside.

The build path is the one chapters 2-6 build: S1 -> S2 -> FT-0 -> FT-1 with its Ø40 bed, to FT-1's first coupons.
PR 473's "FT-1" also carries the T3 and Ø25 beds (FT-1T3) and leaves out FT-0's own parts; this script counts
the path's builds instead, and lists FT-1T3's and FT-1V's extra lines only as totals.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FT = ROOT / "desktop-lpbf/fast-track"
REL = "desktop-lpbf/fast-track/video/every-step/ch1"
SCR = Path("/tmp/es/ch1")
ES_DIR = Path("/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/video/every-step")

PR473 = "e8119b720668a9619f900ca4eefdc1084712ce71"   # origin/claude/full-bom-ft1-20261216: electrical area done, README generated
PR466 = "ae57309b71cee0856ed8c302b51126a42ca607a5"   # origin/claude/issue-455-20261216-0210: order list and break plan
PATH_BUILDS = ["S1", "S2", "FT-0", "FT-1/d40"]          # the video's build path, in the model's build names
PATH_STATES = {"S1", "S2", "FT-0", "FT-1"}              # the same, in fab/parts.py's states
PATH_STAGES = ("S1", "S2", "FT-0", "FT-1")              # the same, in the mock schedule's stages
# parts.csv lines that only FT-1T3 (the T3 and Ø25 beds and their 86 L/min gas line) buys, as mock_orders.py splits
# them out of FT-1's (G1b, G2b, G3b, H2b, H4b, F1t, F1e, MON1b) plus F2d, FT-1T3's shop time
T3_IDS = {"G1b", "G2b", "G3b", "H2b", "H4b", "F1t", "F1e", "MON1b", "F2d"}
DROPPED = {"L10": "Dropped on 2026-12-16 (issue 455): the building's chilled water instead (chapter 5)"}
PCARD_LIMIT = 3500.0

US = {"aluminium": "aluminum", "Aluminium": "Aluminum", "fibreglass": "fiberglass", "Fibreglass": "Fiberglass",
      "fibre": "fiber", "colour": "color", "centre": "center", "grey": "gray", "metre": "meter", "litre": "liter",
      "anodis": "anodiz", "Anodis": "Anodiz", "galvanis": "galvaniz", "polaris": "polariz", "labelled": "labeled",
      "modelling": "modeling", "licence": "license", "behaviour": "behavior", "analyse": "analyze", "optimis": "optimiz",
      "organis": "organiz", "neighbour": "neighbor", "favour": "favor", "travelled": "traveled"}


def us(s: str) -> str:
    for k, v in US.items():
        s = re.sub(rf"\b{k}", v, s)
    return s


def money(x: float, cents: bool | None = None) -> str:
    if x is None:
        return "-"
    if cents is None:
        cents = abs(x) < 100
    return f"${x:,.2f}" if cents else f"${x:,.0f}"


def r500(x: float) -> int:
    return int(round(x / 500.0) * 500)


def say_money(x: float) -> str:
    """A price as narration says it: over $1,000 rounded to the nearest $500."""
    if x >= 1000:
        return f"about ${r500(x):,}"
    if x >= 100:
        return f"about ${int(round(x / 10.0) * 10)}"
    return f"${x:.0f}"


def num(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def day(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])


def dshort(s: str) -> str:
    return day(s).strftime("%a %b %-d")


def dsay(s: str) -> str:
    return day(s).strftime("%A, %B %-d")


def git(*args) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def read_csv_text(text: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text)))


# ------------------------------------------------------------------------------------------- PR 473's BOM
def extract_pr473() -> Path:
    dst = SCR / "pr473"
    bf = dst / "desktop-lpbf/fast-track/bom-full"
    stamp = dst / ".commit"
    if not (bf / "bom_full.py").exists() or not stamp.exists() or stamp.read_text().strip() != PR473:
        dst.mkdir(parents=True, exist_ok=True)
        tar = git("archive", PR473, "desktop-lpbf/fast-track/bom-full", "desktop-lpbf/fast-track/parts.csv")
        subprocess.run(["tar", "-x", "-C", str(dst)], input=tar, check=True)
        stamp.write_text(PR473)
    return bf


def path_bom() -> dict:
    """PR 473's line files merged per configuration, with the video's path added as configuration 'PATH'."""
    bf = extract_pr473()
    sys.path.insert(0, str(bf))
    import model  # noqa: E402  (PR 473's)
    import lines as L  # noqa: E402
    import bom_full as BF  # noqa: E402

    model.BUILDS["PATH"] = list(PATH_BUILDS)
    model.PCOL["PATH"] = "FT1"
    model.CONFIGS[:] = list(model.BUILDS)
    L.QTY_COL["PATH"] = "qty_FT-1"
    orig = model.fab_in_config

    def fab_in(piece, cfg, pids):
        if cfg != "PATH":
            return orig(piece, cfg, pids)
        if piece["state"] not in PATH_STATES or model._wrong_enclosure(piece["mk"] or "MK-", piece["name"], "FT-1"):
            return False
        return (not piece["mk"]) or piece["mk"] in pids

    model.fab_in_config = fab_in
    ctx = L.Context()
    lines = [r for r in L.read_lines() if not r["_file"].endswith("-holes.csv")]
    merged: dict = {}
    errors = 0
    for r in lines:
        q, errs, _ = L.evaluate(r, ctx)
        errors += bool(errs)
        if r.get("count_from") == "part-of":
            continue
        if r.get("count_from") == "fixed":
            pid = r.get("parts_csv_id", "")
            f0, f1 = num(r.get("qty_FT-0")), num(r.get("qty_FT-1"))
            if pid in T3_IDS or pid == "F2a":
                # F2a: FT-0's shop hours are inside F2b's, which counts S1 onward to FT-1 through FT-0
                q["PATH"] = 0.0
            else:
                q["PATH"] = max(f0, f1)
        k = BF.key_of(r)
        m = merged.setdefault(k, {"lines": [], "q": defaultdict(float), "qo": defaultdict(float)})
        m["lines"].append(r)
        rt = r.get("route", "")
        for c in model.CONFIGS:          # as PR 473's bom_full.py: shop-route and outside-route quantities apart
            if rt in ("", "shop"):
                m["q"][c] += q[c]
            if rt in ("", "outside"):
                m["qo"][c] += q[c]
    rows = []
    for k, m in merged.items():
        r0 = m["lines"][0]
        best = max(m["lines"], key=lambda lr: (bool(lr.get("pack_usd")), lr.get("price_read_utc", "")))
        cat = r0.get("category", "")
        ov = max((lr.get("spares", "") for lr in m["lines"]), key=lambda s: BF.fnum(s, -1))
        row = {"vendor": r0.get("vendor", "").strip(), "part_number": r0.get("part_number", "").strip(),
               "description": r0.get("description", "").strip(), "category": cat, "unit": r0.get("unit", "each"),
               "subassembly": " | ".join(sorted({lr.get("subassembly", "") for lr in m["lines"]})),
               "ids": sorted({i for lr in m["lines"] for i in (lr.get("parts_csv_id") or "").split()}),
               "route": BF.route_of({lr.get("route", "") for lr in m["lines"]}),
               "count_source": "/".join(sorted({lr.get("count_source", "") for lr in m["lines"]})),
               "price_source": best.get("price_source", ""), "price_read_utc": best.get("price_read_utc", ""),
               "url": best.get("url", "") or r0.get("url", ""), "n_lines": len(m["lines"]),
               "notes": " || ".join(sorted({lr.get("notes", "") for lr in m["lines"] if lr.get("notes")}))}
        for c in model.CONFIGS:
            for qk, sfx in (("q", ""), ("qo", "_out")):
                qty = m[qk][c]
                if row["unit"] in BF.COUNTABLE:
                    qty = math.ceil(round(qty, 6))
                sp = BF.spares_for(cat, qty, ov) if qty > 0 else 0.0
                b = BF.buy(qty + sp, best)
                row[f"qty_{c}{sfx}"], row[f"spares_{c}{sfx}"] = round(qty, 3), sp
                row[f"packs_{c}{sfx}"], row[f"ext_{c}{sfx}"] = b["packs"], b["ext"]
                row[f"pack_qty_{c}{sfx}"], row[f"pack_usd_{c}{sfx}"] = b["pack_qty"], b["pack_usd"]
        rows.append(row)

    def tot(cfg, sfx):
        return sum((r[f"ext_{cfg}{sfx}"] or 0) for r in rows if r[f"qty_{cfg}{sfx}"] > 0)

    def uniq(cfg, sfx=""):
        return sum(1 for r in rows if r[f"qty_{cfg}{sfx}"] > 0 and r["category"] != "service")

    out = {"rows": rows, "lines": len(lines), "line_errors": errors}
    for cfg in ("FT-0", "FT-1", "FT-1V", "PATH"):
        out[cfg] = {"unique": uniq(cfg), "unique_out": uniq(cfg, "_out"), "shop": round(tot(cfg, ""), 2),
                    "outside": round(tot(cfg, "_out"), 2),
                    "unpriced": sum(1 for r in rows if r[f"qty_{cfg}"] > 0 and r[f"ext_{cfg}"] is None)}
    committed = json.loads(git("show", f"{PR473}:desktop-lpbf/fast-track/bom-full/out/summary.json"))
    out["committed"] = {"unique": committed["FT-1"]["unique_parts"], "pieces": committed["FT-1"]["pieces"],
                        "shop": committed["totals"]["FT-1"]["shop"], "outside": committed["totals"]["FT-1"]["outside"],
                        "rows": committed["rows"], "pcsv_low": committed["parts_csv"]["FT-1"]["low"],
                        "pcsv_high": committed["parts_csv"]["FT-1"]["high"]}
    return out


# ------------------------------------------------------------------------------------------- the repo's lists
def parts_csv() -> dict:
    return {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv", newline=""))}


def mock() -> dict:
    o = FT / "orders/out"
    return {"orders": list(csv.DictReader(open(o / "orders.csv", newline=""))),
            "boxes": list(csv.DictReader(open(o / "boxes.csv", newline=""))),
            "stages": {r["stage"]: r for r in csv.DictReader(open(o / "stages.csv", newline=""))}}


def pr466_routes() -> list[dict]:
    return read_csv_text(git("show", f"{PR466}:desktop-lpbf/fast-track/shop/out/routes.csv").decode())


# ------------------------------------------------------------------------------------------- text helpers
NO_VENDOR = "No vendor chosen yet"


def vname(v: str) -> str:
    return v if v else NO_VENDOR


def vsay(v: str) -> str:
    """A vendor's name as narration says it."""
    if not v:
        return "Lines with no vendor chosen yet"
    s = re.sub(r"\s*\(.*?\)", "", v).strip()
    m = re.match(r"eBay:\s*(.+)", s)
    if m:
        return f"{m.group(1)}, on eBay"
    return s


def short_item(desc: str, pn: str = "", maxlen: int = 92) -> str:
    s = us(desc.strip())
    if pn:
        s = re.sub(r"\s*\((?:McMaster|Brennan|Swagelok|Parker|Thorlabs|Uline|Edmund|Esco|Macurco|Alpha Omega)?\s*"
                   + re.escape(pn) + r"[^()]*\)", "", s)
    s = re.sub(r"\s+", " ", s).strip(" ,;:")
    if len(s) > maxlen:
        cut = s[:maxlen - 1]
        cut = cut[:cut.rfind(" ")] if " " in cut[40:] else cut
        s = cut.rstrip(" ,;:(") + "…"
    return s


def qty_str(r: dict, cfg: str = "PATH") -> str:
    q, sp, u = r[f"qty_{cfg}"], r[f"spares_{cfg}"], r["unit"]
    if u == "mm":
        s = f"{q / 1000:.2f} m"
    elif u == "each":
        s = f"{q:g}"
    elif u == "in":
        s = f"{q:g} in."
    else:
        s = f"{q:g} {u}"
    if sp:
        s += f" +{sp:g}"
    return s


def price_tag(r: dict, cfg: str = "PATH") -> str:
    if r[f"ext_{cfg}"] is None:
        return "gap"
    ps = (r.get("price_source") or "").strip().lower()
    return "estimate" if ps.startswith("estimate") or ps.startswith("est.") else "source"


SUBSAY = {"Bench and base frame": "the bench and base frame", "Scan-head frame": "the scan-head frame",
          "Laser and beam path": "the laser and beam path", "Box enclosure": "the box",
          "Bed and piston drive": "the bed and piston", "Recoater": "the recoater",
          "Gas panel and argon supply": "the gas panel", "Gas nozzle and exhaust": "the gas nozzle and exhaust",
          "Beam dump and cooling water": "the beam dump and its water", "Control cabinet and wiring": "the cabinet",
          "Safety chain": "the safety chain", "Monitoring": "monitoring", "Lab safety equipment": "the lab's safety kit",
          "Raw stock for made parts": "stock for the made parts", "Services": "services",
          "Build consumables": "consumables"}


def subs_of(rows: list[dict]) -> list[str]:
    c = defaultdict(float)
    for r in rows:
        for s in r["subassembly"].split(" | "):
            c[s] += (r["ext_PATH"] or 0) + 0.01
    return [s for s, _ in sorted(c.items(), key=lambda x: -x[1])]


def join_words(ws: list[str]) -> str:
    ws = [w for w in ws if w]
    if len(ws) <= 1:
        return "".join(ws)
    return ", ".join(ws[:-1]) + " and " + ws[-1]


def plural(n: int, w: str) -> str:
    return f"{n} {w}" if n == 1 else f"{n} {w}s"


NUMW = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
        10: "ten"}


def nword(n: int) -> str:
    return NUMW.get(n, str(n))


# What each vendor's order is for, in a sentence (the rest get a generic one from their sub-assemblies).
VNOTE = {
    "Bolt Depot": "The loose screws, nuts and washers. Every one is counted from the model, plus ten percent spares, at least two of each kind.",
    "80/20 Inc.": "The extrusion, cut to length by 80/20, with its brackets, pivots and T-nuts, for the bench frame and the scan-head frame.",
    "McMaster-Carr": "Stock, gas fittings and valves, the HEPA filter, the Class D extinguisher and the listed dust vacuum.",
    "Thorlabs": "The monitoring optics: filters, the dichroic and the photodiode, the raking lights and their drivers, and the laser safety glasses.",
    "Uline": "Most of the lab's safety kit: sealed powder storage, respirators and filters, gloves, lockout, first aid and the eyewash.",
    "Zaber": "The two stages: the recoater's 152 mm stage and the piston's 20 mm lift. Both go on one purchase order.",
    "Speedy Metals": "Aluminum and stainless bar and tube, cut to length, for the pieces the shop makes.",
    "Swagelok": "Compression fittings for the gas panel and the purge lines.",
    "Parker Hannifin": "Push-on hose and fittings for the beam dump's cooling water.",
    "Brennan Industries": "Stainless tube fittings for the exhaust.",
    "Digi-Key": "Small electrical parts: switches, the fan and guard, glands, the temperature switches and threadlocker.",
    "Harris Products (Lincoln Electric)": "Brass gas parts for the cylinder side of the argon line.",
    "SendCutSend": "Laser-cut and bent sheet pieces.",
    "Global Industrial": "The maple-top workbench, two flame-resistant lab coats and the grounding wires.",
    "JMAC Supply": "The room's oxygen-deficiency monitor and its bump-test kit.",
    "Safety Emporium": "The Class D agent and the bronze dustpan for the powder spill kit.",
    "PartsSource": "Non-sparking powder tools: an aluminum bronze scoop and spatula.",
    "Cleatech": "An inert glovebox for loading powder, if the lab has none free. It's built to order.",
    "Pico Technology": "The eight-channel PicoScope that records the photodiode, the acoustic sensor and the laser gate on one clock.",
    "Edmund Optics": "The chamber window: 100 mm fused silica with a near-infrared coating.",
    "Esco Optics": "The cover slide under the window, which takes the spatter and is replaced.",
    "EKSMA Optics": "The water-cooled beam dump for the full-power test. It read out of stock.",
    "Solutions Direct (Saginaw)": "The stainless NEMA 4X box that becomes the build chamber, and a second latch.",
    "Justrite": "The two-cylinder gas stand, with its panel on top.",
    "Instrumart (Alpha Omega)": "A sample pump for the trace analyzer, needed only if the box's slight overpressure can't push gas through it.",
    "eBay: OCO Industrial (El Paso TX)": "The laser: a used 400 W single-mode fiber laser from a surplus dealer, shipped by freight in a 100 lb crate.",
    "eBay (Leander TX)": "The scan head: a used hurrySCAN 25 with its input stack.",
    "eBay": "Two used items: the f-theta lens and the trace oxygen analyzer.",
    "eBay (China)": "The acoustic-emission sensor, with about two weeks in transit.",
    "local gas supplier": "The first argon cylinder: rental and fill.",
    "BYU shop": "Shop time for the pieces the lab makes, from S1 to FT-1.",
    "": "Each is priced from a similar part, as an estimate, until a vendor is chosen.",
}


# ------------------------------------------------------------------------------------------- the order list (PR 466)
DAY0 = dt.date(2026, 12, 17)                 # order-now.md: "Order now, on Thu Dec 17"
OFF = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1)}
# BYU receiving days skip weekends and these: order_list.py's HOLIDAYS, so the dates here are the order list's own
NEED = {"S1": "2026-12-28", "S2": "2027-01-04", "FT-0": "2027-01-07", "FT-1": "2027-01-11"}   # order-now.md §9


def add_bd(d0: dt.date, n: int) -> dt.date:
    d, k = d0, 0
    while k < n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in OFF:
            k += 1
    return d


def order_list() -> dict:
    rows = read_csv_text(git("show", f"{PR466}:desktop-lpbf/fast-track/shop/out/order-now.csv").decode())
    out = {}
    for r in rows:
        lo, hi = r["lead_bd_low"].strip(), r["lead_bd_high"].strip()
        d0 = day(r["order_by"]) if r["order_by"] else DAY0
        # in hand if ordered on the row's own order-by date (for order-now rows that is Dec 17, and the late date is
        # then the order list's own arrives_by_if_ordered_dec17)
        r["early"] = add_bd(d0, round(float(lo))).isoformat() if lo else ""
        r["late"] = add_bd(d0, round(float(hi))).isoformat() if hi else ""
        if r["late"] and d0 == DAY0 and r["arrives_by_if_ordered_dec17"]:
            assert r["late"] == r["arrives_by_if_ordered_dec17"][:10], (r["id"], r["late"], r["arrives_by_if_ordered_dec17"])
        out[r["id"]] = r
    return out


def unmd(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s.replace("**", "").replace("<br>", "; ").strip()


def md_table(md: str, heading: str) -> list[dict]:
    lines = md.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith(heading))
    hdr, rows = None, []
    for ln in lines[i + 1:]:
        if ln.startswith("#"):
            break
        if not ln.startswith("|"):
            if rows:
                break          # the first table after the heading only
            continue
        cells = [unmd(c) for c in ln.strip().strip("|").split("|")]
        if hdr is None:
            hdr = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        rows.append(dict(zip(hdr, cells)))
    return rows


# ------------------------------------------------------------------------------------------- the storyboard
class Story:
    def __init__(self):
        self.beats: list[dict] = []

    def add(self, section, heading, say, visual, facts=None, gap="", min_s=None):
        assert len(facts or []) <= 6, heading
        b = {"id": f"1.{len(self.beats) + 1:04d}", "section": section, "heading": heading, "say": say,
             "visual": visual, "facts": facts or [], "gap": gap}
        if min_s:
            b["min_s"] = min_s
        self.beats.append(b)
        return b


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def chunks(xs, n):
    """Split into the fewest pieces of at most n, as even as possible (21 rows: 7, 7, 7, not 10, 10, 1)."""
    if not xs:
        return []
    k = math.ceil(len(xs) / n)
    size = math.ceil(len(xs) / k)
    return [xs[i:i + size] for i in range(0, len(xs), size)]


CATW = {"t-nut": "T-nuts", "extrusion cut": "cut charges", "raw stock": "stock", "din rail": "DIN rail",
        "power supply": "power supplies", "made part (outside)": "made parts", "ppe": "protective gear",
        "optic mount": "optic mounts", "consumable": "consumables", "gas": "gas", "service": "services",
        "safety": "safety gear", "tool": "tools", "other": "other parts", "major": "major parts",
        "furniture": "furniture", "heater": "heaters", "motion": "stages", "wire": "wire", "cable": "cables"}


def catwords(rows: list[dict]) -> str:
    seen = []
    for r in rows:
        c = r["category"]
        w = CATW.get(c) or (c + ("es" if c.endswith(("s", "sh", "ch", "x")) else "s"))
        if w not in seen:
            seen.append(w)
    return join_words(seen[:4])


def pay_of(vendor: str, total: float) -> str:
    if vendor.startswith("eBay"):
        return "P-card (eBay: ask)"
    if vendor == "BYU shop":
        return "internal"
    if vendor.startswith("lab"):
        return "made in the lab"
    if total > PCARD_LIMIT:
        return "Workday req. (> $3,500)"
    return "P-card"


# What is checked when a box arrives, beyond the count and the damage check every box gets. Keyed by parts.csv id;
# each check names its source. "Measure on arrival" items are README §3.10a's list (#364).
CHECKS = {
    "L1": [("The label: maker, date, 200-240 VAC 10 A; the IPG warranty seals", "source", "parts.csv L1"),
           ("Hours and any test record, read over RS-232", "source", "sourcing 2026-12-11 §7"),
           ("Collimator on the fiber: measure its diameter before MK-22b's bore is cut", "source", "laser-optics FIDELITY"),
           ("Drawn Ø27.4 mm, +2.1/-1.8", "model", "laser-optics FIDELITY"),
           ("Rear plugs (interlock, modulation, analog) and front features: scaled from photos", "source", "README §3.10a"),
           ("Power: full power into the dump at S2, inside the 30-day guarantee", "source", "order-now.md §1a")],
    "L3": [("Aperture 25 mm, water cooling, the input stack (turret, 45° mirror block)", "source", "day0 §4"),
           ("The correction table or calibration sheet: does it come with the head?", "gap", "day0 §4"),
           ("Test with the RTC4 as a pair, inside both return windows", "source", "order-now.md §1a")],
    "L4": [("f = 254 mm, 1064 nm, M85 x 1 thread to the head", "source", "order-now.md §1a"),
           ("30-day warranty: measure the head's own objective with the guide laser first", "source", "order-now.md §1a")],
    "L5b": [("The card's revision; the D-subs' heights on the bracket", "source", "electronics FIDELITY"),
            ("PCIe, not PCI; driver package and .ctb files with it?", "gap", "day0 §4"),
            ("30-day returns, buyer pays", "source", "order-now.md §1")],
    "C1": [("A Dell tower: the slot plane's depth and the board's face", "source", "electronics FIDELITY")],
    "C5": [("The Zaber supply: the label's model code, the feet, the DC boot", "source", "electronics FIDELITY"),
           ("Both cords' lengths (1.8 m each drawn)", "estimate", "electronics FIDELITY")],
    "L9": [("The banjos: the eye, the bolt's head, the hose over the barb", "source", "laser-optics FIDELITY")],
    "MON8": [("The PicoScope: depth, bumpers, frames, recess, BNC necks, grooves", "source", "monitoring FIDELITY")],
    "MON8b": [("The L-com cable: which way is up against the scope's port", "source", "monitoring FIDELITY")],
    "MON6": [("One Labfacility patch thermocouple, measured", "source", "monitoring FIDELITY")],
    "H1": [("Heater leads: the sleeve's and braid's diameters, the sleeve's length", "source", "motion-powder FIDELITY")],
    "G10b": [("The Justrite stand: the panel's height and holes, the bracket", "source", "gas-vacuum FIDELITY")],
    "G1b": [("The 25GX regulator's body, and its fittings' lengths", "source", "gas-vacuum FIDELITY")],
    "G8": [("The PMP-24 pump's outline, unless the maker sends a drawing", "source", "gas-vacuum FIDELITY")],
    "G5": [("Used analyzer: no arrival check is written yet", "gap", "-")],
    "E4": [("Every 80/20 length against the cut list", "estimate", "v4 PROCEDURE"),
           ("Ends untapped if ordered cut only: tapped in the shop", "source", "order-now.md §9")],
    "E1": [("The box: the door, latches and walls before any hole is cut (chapter 2)", "estimate", "-")],
    "L8b": [("The window and cover slide: no chips, coating side marked", "estimate", "-")],
    "M1d": [("The stages: model codes, travel, and their cables", "estimate", "-")],
    "M2": [("The stages: model codes, travel, and their cables", "estimate", "-")],
}
GENERIC = [("Open with a box cutter; count every line against the packing slip and the order", "estimate"),
           ("Look for damage; photograph the label and any damage", "estimate"),
           ("Each part to its own place on the staging tables; fasteners stay in their bags", "source")]
V4CLIP = "desktop-lpbf/fast-track/video/v4/out/chapters/ch1-720p.mp4"
V4T = {"C1": (12.0, 17.9), "L4": (30.0, 35.0), "L7": (36.8, 44.38), "L6": (46.18, 55.72), "MON4": (57.52, 63.7),
       "E1": (84.52, 104.42), "L5b": (106.22, 110.32), "L1": (112.12, 118.86), "L3": (120.66, 128.8),
       "E4": (134.8, 160.86)}   # v4 out/timeline.json, chapter 1's unpack events


def build() -> dict:
    B = path_bom()
    ON = order_list()
    om = git("show", f"{PR466}:desktop-lpbf/fast-track/shop/order-now.md").decode()
    rows = B["rows"]
    path = [r for r in rows if r["qty_PATH"] > 0]
    dropped = [r for r in path if any(i in DROPPED for i in r["ids"])]
    path = [r for r in path if not any(i in DROPPED for i in r["ids"])]
    made = [r for r in path if r["vendor"] == "BYU shop" or r["vendor"].startswith("lab")]
    buy = [r for r in path if not (r["vendor"] == "BYU shop" or r["vendor"].startswith("lab"))]
    for r in buy:
        ons = [ON[i] for i in r["ids"] if i in ON]
        act = [o for o in ons if o["group"] in ("now", "soon")]
        r["_ride"] = False
        if act:
            r["_order"] = min(o["order_by"] for o in act)
            r["_group"] = "now" if any(o["group"] == "now" for o in act) else "soon"
            r["_early"] = min((o["early"] for o in act if o["early"]), default="")
            r["_late"] = max((o["late"] for o in act if o["late"]), default="")
            r["_nolead"] = any(not o["late"] for o in act)
            sts = [o["first_needed_state"] for o in act if o["first_needed_state"] in PATH_STAGES]
            r["_state"] = min(sts, key=PATH_STAGES.index) if sts else ""
            r["_wait"] = ""
        elif ons and all(o["group"] == "wait" for o in ons):
            r["_group"], r["_order"], r["_wait"] = "wait", "", ons[0]["wait_on"] or "a decision"
        else:
            r["_group"], r["_order"], r["_wait"] = "", "", ""
    first = {}
    for r in sorted([r for r in buy if r["_order"]], key=lambda r: r["_order"]):
        first.setdefault(r["vendor"], r)
    for r in buy:
        if r["_group"] == "":
            f0 = first.get(r["vendor"])
            if f0:
                for k in ("_order", "_group", "_early", "_late", "_nolead", "_state"):
                    r[k] = f0[k]
                r["_ride"] = True
            else:
                r["_group"] = "nodate"
    orders = defaultdict(list)
    for r in buy:
        if r["_group"] in ("now", "soon"):
            orders[(r["_order"], r["vendor"])].append(r)
    waits = defaultdict(list)
    for r in buy:
        if r["_group"] == "wait":
            waits[r["_wait"]].append(r)
    nodate = [r for r in buy if r["_group"] == "nodate"]

    def tot(rs):
        return sum((r["ext_PATH"] or 0) for r in rs)

    def okey(k):
        rs = orders[k]
        return (k[0], 0 if any(r["_group"] == "now" for r in rs) else 1, -tot(rs), k[1])

    okeys = sorted(orders, key=okey)
    path_total = tot(path)
    buy_total = tot(buy)
    n_vendors = len({r["vendor"] for r in buy})
    unpriced = [r for r in path if r["ext_PATH"] is None]
    t3 = [r for r in rows if r["qty_FT-1"] > 0 and r["qty_PATH"] == 0]
    v1 = [r for r in rows if r["qty_FT-1V"] > 0 and r["qty_PATH"] == 0 and r["qty_FT-1"] == 0]
    S = Story()

    # ------------------------------------------------------------------ title and scope
    S.add("Ordering", "", "Chapter one: ordering. Before anything is made or assembled, every part has to be bought, "
          "and every box has to be checked when it arrives. This chapter goes through the whole order, line by line, "
          "vendor by vendor.",
          {"type": "title", "text": "Chapter 1 · Ordering",
           "sub": "Every line the build path buys, vendor by vendor; when each box arrives; and how it is received"})
    S.add("Scope", "What this chapter covers",
          "The order here is for the build path the next chapters follow: S1, S2, FT-0, then FT-1 with its 40 mm bed, "
          "up to the first coupons. FT-1T3's third bed and FT-1V's vacuum cube have lines of their own. They're "
          "counted, but not listed one by one.",
          {"type": "list", "title": "The build path: S1 → S2 → FT-0 → FT-1 (Ø40 bed), to first coupons", "rows": [
              {"text": "Day 0 (Thu Dec 17): who orders, how it's paid, what's urgent", "value": ""},
              {"text": "Every line, in the order the orders go out", "value": f"{len(buy)} lines", "tag": "model"},
              {"text": "Lines waiting on a decision, and the dropped chiller", "value": f"{sum(len(v) for v in waits.values()) + len(dropped)} lines", "tag": "model"},
              {"text": "Made parts: outside-cut pieces, shop stock, shop time", "value": ""},
              {"text": "When each box arrives, against the dates it's needed", "value": ""},
              {"text": "Receiving: what's checked in each box, and where it goes", "value": ""},
              {"text": "Counted, not listed: FT-1T3 and FT-1V lines", "value": f"{len(t3)} + {len(v1)} lines", "tag": "model"}]},
          [F("Build path", "S1, S2, FT-0, FT-1", "source"), F("Beds", "Ø40 only", "source"), F("BOM", "PR 473 @ e8119b7", "source"),
           F("Order list", "PR 466 @ ae57309", "source"), F("Not here", "FT-1T3, FT-1V", "source")], min_s=8)
    S.add("Scope", "Three lists, one order",
          f"Three files describe this order. Parts dot csv prices FT-1 at {say_money(B['committed']['pcsv_low'])} to "
          f"{say_money(B['committed']['pcsv_high'])}. The full bill of materials counts every screw from the model: "
          f"{say_money(B['FT-1']['shop'])} for FT-1 with all three beds. And the order list from issue 455 says when "
          "each line has to be ordered.",
          {"type": "table", "title": "What each list says about FT-1", "cols": ["List", "Lines", "Cost", "What it is"],
           "rows": [["parts.csv (FT-1 column)", "kits", f"{money(B['committed']['pcsv_low'])}–{money(B['committed']['pcsv_high'])}", "priced kits, read Dec 9-13"],
                    ["PR 473 full BOM: FT-1, 3 beds", f"{B['FT-1']['unique']}", f"{money(B['FT-1']['shop'])}", "every part, from the model; shop route"],
                    ["… outside route", f"{B['FT-1']['unique_out']}", f"{money(B['FT-1']['outside'])}", "made parts bought finished"],
                    ["This chapter: the build path", f"{B['PATH']['unique']}", f"{money(B['PATH']['shop'])}", "S1 to FT-1, Ø40 bed, FT-0 included"],
                    ["… less the dropped chillers", f"{B['PATH']['unique'] - len(dropped)}", f"{money(B['PATH']['shop'] - tot(dropped))}", "what this chapter lists"],
                    ["PR 466 order list", f"{len(ON)} rows", "now $18,500 · soon $20,500", "order-by dates, live reads Dec 16"]],
           "tags": ["source", "source", "source", "model", "model", "source"]},
          [F("BOM lines merged", f"{B['lines']}", "source"), F("BOM rows", f"{len(rows)}", "source"),
           F("Path rows", f"{len(path) + len(dropped)}", "model"), F("Path vendors", f"{n_vendors}", "model")],
          min_s=9)

    # ------------------------------------------------------------------ day 0
    sec = "Day 0 · Thu Dec 17"
    S.add(sec, "", "Day zero is Thursday, December 17. Nothing has been ordered yet.",
          {"type": "title", "text": "Day 0: Thursday, December 17", "sub": "Who orders, how it's paid, and what can't wait"})
    S.add(sec, "Who orders, and who approves",
          "ME Orders places the orders, and the lab's P I approves them. No agent run orders anything. The order "
          "list sorts every line into four groups: order now, order soon, wait for a decision, and dropped.",
          {"type": "list", "title": "The order list (issue 455), read live on Dec 16", "rows": [
              {"text": "Order now, on Thu Dec 17", "value": "21 rows, ~$18,500", "tag": "source"},
              {"text": "Order soon, each by its own date (Dec 17 to Jan 5)", "value": "61 rows, ~$20,500", "tag": "source"},
              {"text": "Wait: each row hangs on one decision", "value": "17 rows, ~$16,000", "tag": "source"},
              {"text": "Dropped: L10, the chiller (building chilled water instead)", "value": "1 row", "tag": "source"},
              {"text": "Outside-cut pieces at OSH Cut and SendCutSend", "value": "$803.45", "tag": "source"},
              {"text": "Placed by ME Orders; approved by the lab's PI", "value": ""},
              {"text": "Ordered so far", "value": "nothing", "tag": "source"}]},
          [F("Order day", "Thu Dec 17", "source"), F("Read", "Dec 16, 22:00-22:41 UTC", "source"),
           F("Who orders", "ME Orders"), F("Approves", "the lab's PI")], min_s=9)
    big = sorted([(v, tot([r for r in buy if r["vendor"] == v])) for v in {r["vendor"] for r in buy}],
                 key=lambda x: -x[1])
    over = [(v, t) for v, t in big if t > PCARD_LIMIT]
    S.add(sec, "Paying: the card and the requisition",
          "A purchasing card covers up to $3,500 a transaction, and one purchase can't be split to fit under it. "
          "Anything bigger goes on a Workday requisition, which takes about ten days. Zaber's two stages come to "
          "about $6,000, so that requisition starts on day zero.",
          {"type": "list", "title": "BYU's rules (Purchasing's pages)", "rows": [
              {"text": "P-card: up to $3,500 a transaction", "value": "$3,500", "tag": "source"},
              {"text": "Don't split one purchase to fit under the limit", "value": ""},
              {"text": "Per month: $10,000 a card ($20,000 custodian card)", "value": "$10,000", "tag": "source"},
              {"text": "Workday requisition: about 10 days", "value": "~10 days", "tag": "source"},
              {"text": "Zaber's two stages on one order: requisition, start Dec 17", "value": "~$6,000", "tag": "source"},
              {"text": "Can eBay listings go on a P-card? No public page says", "value": "ask", "tag": "gap"}]},
          [F("Card limit", "$3,500 a purchase", "source"), F("Requisition", "about 10 days", "source"),
           F("Sources", "purchasing.byu.edu; day0 §4", "source")], gap="Open with BYU Purchasing: eBay on a P-card", min_s=8)
    S.add(sec, "Orders over the card limit",
          f"In the full list, {nword(len(over))} vendors' orders come to more than the card allows. Each needs a "
          "requisition, or orders that go out on different dates as the parts are needed. Ask ME Orders which.",
          {"type": "table", "title": "Path total by vendor, over $3,500", "cols": ["Vendor", "Path total", "Lines", "Pays by"],
           "rows": [[vname(v), money(t), str(sum(1 for r in buy if r["vendor"] == v)), pay_of(v, t)] for v, t in over[:10]],
           "tags": ["model"] * min(10, len(over))},
          [F("Vendors over", f"{len(over)}", "model"), F("Limit", "$3,500", "source"),
           F("README §3.8", "McMaster, Zaber need POs", "source")], min_s=len(over) + 1)

    nowids = [i for i, o in ON.items() if o["group"] == "now"]
    one = ["L1", "L3", "L4", "L5b", "G5"]

    def onrow(i):
        o = ON[i]
        late = " (late)" if o["late_for_need_by"] == "yes" else ""
        price = money(num(o["price_today_usd"])) + (" est." if o["price_is_estimate"] else "")
        inh = dshort(o["late"]) + late if o["late"] else "no lead shown"
        return [i, short_item(o["item"], maxlen=52), price, inh]

    S.add(sec, "Order now: the used one-offs",
          "First, the used one-offs that can sell out: the laser, the scan head, the f-theta lens, the scan card and "
          "the trace oxygen analyzer. All five were still listed on December 16, at about $5,000 together.",
          {"type": "table", "title": "Used one-offs: price and stock as read Dec 16", "cols": ["Line", "Item", "Price today", "In hand by"],
           "rows": [onrow(i) for i in one], "tags": ["source"] * 5},
          [F("Together", "about $5,000", "source"), F("Laser", "OCO: 1 in stock", "source"),
           F("Scan head", "'LAST ONE'", "source"), F("Analyzer", "'LAST ITEM'", "source"),
           F("First needed", "S1, Mon Dec 28", "source")], min_s=8)
    S.add(sec, "One-offs: fallbacks, and what must match",
          "Each one-off has a fallback. The head, the card, the lens and the cable have to match: the card drives "
          "the head's X Y 2 100 protocol, and the lens screws onto the head's 85 mm thread. Buy the head and the card "
          "together, and test them as a pair inside both return windows.",
          {"type": "table", "title": "Fallbacks (order-now.md §1a)", "cols": ["One-off", "First choice", "Next-best fallback"],
           "rows": [[x["one-off"], short_item(x["first choice (today)"], maxlen=60), short_item(x["next-best fallback (today)"], maxlen=60)]
                    for x in md_table(om, "### 1a.")], "tags": ["source"] * 5},
          [F("Must match", "L3, L5b, L7, L6, C1", "source"), F("Lens thread", "M85 x 1", "source"),
           F("Laser guarantee", "30 days from delivery", "source"), F("Backups", "about $5,500 more", "source")], min_s=10)
    rest = [i for i in nowids if i not in one]
    for k, ch in enumerate(chunks(rest, 8)):
        S.add(sec, f"Order now: flagged stock ({k + 1} of {len(chunks(rest, 8))})",
              ("Then the lines whose stock or lead time was flagged: the layer camera is out of stock, the beam dump "
               "reads out of stock, the window says contact us, the gas stand ships in sixty business days, and "
               "Zaber's lead times may run long over the holidays.") if k == 0 else
              ("The rest of the order-now group: the heater controls, because the seller has only four controllers "
               "for the three needed, the supplies that ship with the stages, and a cordset that's out until January 18."),
              {"type": "table", "title": "Why now (order-now.md §1)", "cols": ["Line", "Item", "Why now", "In hand by"],
               "rows": [[i, short_item(ON[i]["item"], maxlen=44), short_item(ON[i]["why_now"], maxlen=44),
                         (dshort(ON[i]["late"]) + (" (late)" if ON[i]["late_for_need_by"] == "yes" else "")) if ON[i]["late"] else "no lead shown"]
                        for i in ch], "tags": ["source" if ON[i]["late"] else "gap" for i in ch]},
              [F("Rows", f"{len(ch)} of {len(rest)}", "source"), F("Order by", "Thu Dec 17", "source"),
               F("Late", f"{sum(1 for i in ch if ON[i]['late_for_need_by'] == 'yes')}", "source")], min_s=len(ch) + 1)

    wt = md_table(om, "## 3. Wait")
    S.add(sec, "Wait: each row hangs on one decision",
          "Seventeen lines wait on a decision: Facilities' answers on the chilled-water tie-in, whether the lab has a "
          "free glovebox and a spare P C, the feed-piston study, what the room already has, and the T3 bed.",
          {"type": "table", "title": "Waiting (order-now.md §3)", "cols": ["Decision", "Line", "Price today", "Decide by"],
           "rows": [[short_item(x["decision"], maxlen=50), x["id"], x["price today"], x["decide by"]] for x in wt[:10]],
           "tags": ["source"] * min(10, len(wt))},
          [F("Rows", f"{len(wt)}", "source"), F("About", "$16,000", "source"),
           F("Biggest", "chilled water, T3 bed", "source")], gap="Open with Facilities: the chilled-water tie-in and the 208/240 V circuit",
          min_s=12)
    if len(wt) > 10:
        S.add(sec, "Wait, continued",
              "The rest wait on what the room already has, checked with E H S, and on the T3 bed.",
              {"type": "table", "title": "Waiting, continued", "cols": ["Decision", "Line", "Price today", "Decide by"],
               "rows": [[short_item(x["decision"], maxlen=50), x["id"], x["price today"], x["decide by"]] for x in wt[10:20]],
               "tags": ["source"] * len(wt[10:20])},
              [F("Rows", f"{len(wt) - 10} more", "source")], min_s=len(wt[10:20]) + 1)
    S.add(sec, "Dropped, and the circuit that isn't an order",
          "The chiller is dropped. The laser will be cooled from the building's chilled water, which chapter five "
          "installs. The laser's 208 volt circuit isn't an order, but it gates the laser's first light, and that has "
          "to happen inside the seller's 30-day guarantee.",
          {"type": "table", "title": "Dropped from the full BOM's path lines", "cols": ["Line", "Item", "Vendor", "Cost"],
           "rows": [["L10", short_item(r["description"], maxlen=60), vname(r["vendor"]), money(r["ext_PATH"] or 0)] for r in dropped],
           "tags": ["source"] * len(dropped)},
          [F("Dropped", "2026-12-16", "source"), F("Instead", "L10w, building loop", "source"),
           F("Circuit", "208/240 V, 15 A, 2-pole", "source"), F("Guarantee", "30 days from delivery", "source")],
          gap="Open with Facilities: the laser's 208/240 V circuit", min_s=8)
    S.add(sec, "Requests only a person can send",
          "Day zero also has requests no order covers: the laser safety office, environmental health and safety with "
          "the fire marshal, Facilities for the circuit, Purchasing about eBay, and the export control office. As "
          "the repo stands, none has been sent.",
          {"type": "table", "title": "Day-0 requests (day0/README.md)", "cols": ["To", "What", "Status"],
           "rows": [["The LSO's office (RMS)", "registration, SOP, eyewear, interlock proof", "not sent"],
                    ["EHS and the Fire Marshal", "aluminum powder and argon", "not sent"],
                    ["Physical Facilities", "a 208/240 V, 15 A two-pole circuit", "not sent"],
                    ["Sellers and makers", "hours, labels, correction tables", "not sent"],
                    ["BYU Purchasing", "eBay on a P-card?", "not sent"],
                    ["BYU's metal-AM lab", "their Class 4 SOP as a template", "not sent"],
                    ["Export control office", "2B910 before MON10 is ordered", "not sent"]],
           "tags": ["gap"] * 7},
          [F("Sent", "none", "source"), F("Source", "day0/README.md", "source")], gap="Not sent yet: every day-0 request", min_s=9)
    q4 = md_table(open(FT / "day0/README.md").read(), "## 4. Questions")
    S.add(sec, "Questions for sellers, before paying",
          "Before paying, ask each seller what the listing doesn't say: the laser's hours, label and back-reflection "
          "protection, whether the head's correction table comes with it, and whether the card comes with its driver.",
          {"type": "table", "title": "day0/README.md §4", "cols": ["To", "Ask"],
           "rows": [[short_item(x["To"], maxlen=40), short_item(x["Ask"], maxlen=110)] for x in q4 if "FT-1V" not in x["To"]][:10],
           "tags": ["gap"] * min(10, len([x for x in q4 if "FT-1V" not in x["To"]]))},
          [F("Asked so far", "none", "source")], gap="Not asked yet: the sellers' questions", min_s=10)
    return {"S": S, "B": B, "ON": ON, "om": om, "orders": orders, "okeys": okeys, "waits": waits, "nodate": nodate,
            "made": made, "buy": buy, "dropped": dropped, "path": path, "t3": t3, "v1": v1, "tot": tot,
            "unpriced": unpriced, "n_vendors": n_vendors, "buy_total": buy_total, "path_total": path_total}


SUBORD = {s: i for i, s in enumerate(["Bench and base frame", "Scan-head frame", "Laser and beam path", "Box enclosure",
                                      "Bed and piston drive", "Recoater", "Gas panel and argon supply",
                                      "Gas nozzle and exhaust", "Beam dump and cooling water",
                                      "Control cabinet and wiring", "Safety chain", "Monitoring",
                                      "Lab safety equipment", "Raw stock for made parts", "Services",
                                      "Build consumables"])}


def row_cells(r: dict) -> list[str]:
    item = short_item(r["description"], r["part_number"])
    if r.get("_ride"):
        item += " ·"
    return [qty_str(r), item, r["part_number"] or "-", money(r["ext_PATH"]) if r["ext_PATH"] is not None else "no price"]


def in_hand(rs: list[dict]) -> tuple[str, str]:
    e = min((r["_early"] for r in rs if r.get("_early")), default="")
    l_ = max((r["_late"] for r in rs if r.get("_late")), default="")
    return e, l_


def orders_section(c: dict):
    S, orders, okeys, tot = c["S"], c["orders"], c["okeys"], c["tot"]
    buy = c["buy"]
    sec0 = "The order"
    vt = defaultdict(float)
    for r in buy:
        vt[vname(r["vendor"])] += r["ext_PATH"] or 0
    c["vendor_totals"] = sorted(vt.items(), key=lambda x: -x[1])
    S.add(sec0, "The whole order, by vendor",
          f"Here is the whole order for the build path: {len(buy)} lines from {c['n_vendors']} vendors, "
          f"{say_money(c['buy_total'])}, with the lab making its own parts. Next, every line, in the order the "
          "orders go out.",
          {"type": "image", "path": f"{REL}/assets/vendors.png"},
          [F("Lines", f"{len(buy)}", "model"), F("Vendors", f"{c['n_vendors']}", "model"),
           F("Bought", money(c["buy_total"]), "model"), F("Shop time", money(tot(c['made'])), "model"),
           F("Not in it", "tax, shipping"), F("Prices", "PR 473's reads", "source")], min_s=8)
    dates = sorted({k[0] for k in okeys})
    for d in dates:
        ks = [k for k in okeys if k[0] == d]
        rs_all = [r for k in ks for r in orders[k]]
        sec = f"Order by {dshort(d)}"
        e, l_ = in_hand(rs_all)
        nnow = sum(1 for k in ks if any(r["_group"] == "now" for r in orders[k]))
        S.add(sec, f"Orders that go out by {dshort(d)}",
              f"By {dsay(d)}: {plural(len(ks), 'order')}, {len(rs_all)} lines, {say_money(tot(rs_all))}."
              + (f" {nword(nnow).capitalize()} of them hold an order-now line." if nnow else ""),
              {"type": "list", "title": f"Order by {dshort(d)}", "rows": [
                  {"text": "Orders (one vendor, one date)", "value": f"{len(ks)}", "tag": "model"},
                  {"text": "Lines", "value": f"{len(rs_all)}", "tag": "model"},
                  {"text": "Cost", "value": money(tot(rs_all)), "tag": "model"},
                  {"text": "Orders holding an order-now line", "value": f"{nnow}", "tag": "source"},
                  {"text": "In hand, if ordered Dec 17", "value": f"{dshort(e)} to {dshort(l_)}" if e and l_ else "-", "tag": "source"}]},
              [F("Order by", dshort(d), "source"), F("Orders", f"{len(ks)}", "model")], min_s=6)
        small = []
        for k in ks:
            rs = sorted(orders[k], key=lambda r: (SUBORD.get(r["subassembly"].split(" | ")[0], 99), r["category"], r["description"]))
            if len(rs) <= 2:
                small.extend(rs)
                continue
            v = k[1]
            t = tot(rs)
            e, l_ = in_hand(rs)
            st = min((r["_state"] for r in rs if r.get("_state")), key=PATH_STAGES.index, default="")
            now = any(r["_group"] == "now" for r in rs)
            nolead = any(r.get("_nolead") for r in rs)
            parts = chunks(rs, 10)
            for j, ch in enumerate(parts):
                head = vname(v) if len(parts) == 1 else f"{vname(v)} ({j + 1} of {len(parts)})"
                if j == 0:
                    note = VNOTE.get(v) or ("For " + join_words([SUBSAY.get(s, s.lower()) for s in subs_of(rs)[:3]]) + ".")
                    say = f"{vsay(v)}: {plural(len(rs), 'line')}, {say_money(t)}. {note}"
                    if any(r.get("_ride") for r in rs) and not c.get("_said_ride"):
                        say += " Lines marked with a dot ride along: the order list has no row of their own."
                        c["_said_ride"] = True
                else:
                    say = f"{vsay(v)}, continued: {catwords(ch)}."
                facts = [F("Order by", dshort(k[0]) + (" · now" if now else ""), "source"),
                         F("Lines", f"{len(rs)}" + (f" · {10 * j + 1}-{10 * j + len(ch)} here" if len(parts) > 1 else ""), "model"),
                         F("Order total", money(t), "model"),
                         F("In hand", f"{dshort(e)} to {dshort(l_)}", "source") if (e and l_) else F("In hand", "no lead shown", "gap"),
                         F("First needed", f"{st}, {dshort(NEED[st])}", "source") if st else F("First needed", "-"),
                         F("Pays by", pay_of(v, t), "estimate")]
                S.add(sec, head, say,
                      {"type": "table", "title": f"{vname(v)}: order by {dshort(k[0])}", "cols": ["Qty", "Item", "Part no.", "Cost"],
                       "rows": [row_cells(r) for r in ch], "tags": [price_tag(r) for r in ch]},
                      facts, gap=("No lead time shown on the page: ask the seller" if (nolead and j == 0) else ""),
                      min_s=len(ch) + 1)
        for j, ch in enumerate(chunks(small, 10)):
            vs = []
            for r in ch:
                if vsay(r["vendor"]) not in vs:
                    vs.append(vsay(r["vendor"]))
            e, l_ = in_hand(ch)
            names = join_words(vs[:4]) + (", and more" if len(vs) > 4 else "")
            S.add(sec, f"Small orders by {dshort(d)}" + (f" ({j + 1} of {len(chunks(small, 10))})" if len(small) > 10 else ""),
                  f"Smaller orders, one or two lines each: {names}.",
                  {"type": "table", "title": f"One- and two-line orders, by {dshort(d)}", "cols": ["Vendor", "Qty", "Item", "Cost"],
                   "rows": [[vname(r["vendor"]), qty_str(r), short_item(r["description"], r["part_number"], maxlen=70),
                             money(r["ext_PATH"]) if r["ext_PATH"] is not None else "no price"] for r in ch],
                   "tags": [price_tag(r) for r in ch]},
                  [F("Order by", dshort(d), "source"), F("Lines", f"{len(ch)}", "model"),
                   F("Cost", money(tot(ch)), "model"),
                   F("In hand", f"{dshort(e)} to {dshort(l_)}", "source") if (e and l_) else F("In hand", "no lead shown", "gap"),
                   F("Pays by", "P-card each")], min_s=len(ch) + 1)


def wait_name(dec: str) -> str:
    short = {"the feed piston": "the feed-piston study", "a spare PC": "a spare PC", "a glovebox": "a free glovebox",
             "the sample-flow test": "the sample-flow test on G5", "acoustic emission": "acoustic emission",
             "what CB 154 already has": "what CB 154 already has"}
    for k, v in short.items():
        if dec.startswith(k):
            return v
    return short_item(re.split(r"[:(]", dec)[0], maxlen=40)


WSAY = {"what CB 154 already has": "{n} lines wait on what CB 154 already has: the Class D extinguisher, the room's "
                                   "oxygen monitor, the listed vacuum, first aid and the eyewash. E H S checks the room first.",
        "the T3 bed": "{n} lines wait on the T3 bed: the two-cylinder header and the bigger exhaust line. The full bill of "
                      "materials counts them for the 40 mm bed too, so the two lists disagree here.",
        "acoustic emission": "{n} lines wait because acoustic emission isn't needed for first coupons: the sensor, its "
                             "power and its cables.",
        "the feed-piston study": "{n} lines wait on the feed-piston study: a rising piston may replace the hopper, and "
                                 "these are the hopper's parts."}


def waits_section(c: dict):
    S, waits, tot = c["S"], c["waits"], c["tot"]
    sec = "Waiting on a decision"
    big = [(d, rs) for d, rs in waits.items() if len(rs) > 2]
    small = [(d, rs) for d, rs in waits.items() if len(rs) <= 2]
    for dec, rs in sorted(big, key=lambda x: -tot(x[1])):
        parts = chunks(sorted(rs, key=lambda r: r["description"]), 10)
        for j, ch in enumerate(parts):
            S.add(sec, f"Waits on {wait_name(dec)}" + (f" ({j + 1} of {len(parts)})" if len(parts) > 1 else ""),
                  (WSAY.get(wait_name(dec), "These lines wait on one decision: {dec}.").format(n=nword(len(rs)).capitalize() if len(rs) <= 10 else len(rs), dec=dec)
                   + f" Together, {say_money(tot(rs))}.") if j == 0 else "Continued.",
                  {"type": "table", "title": short_item(f"Waits on {dec}", maxlen=70), "cols": ["Vendor", "Qty", "Item", "Cost"],
                   "rows": [[vname(r["vendor"]), qty_str(r), short_item(r["description"], r["part_number"], maxlen=70),
                             money(r["ext_PATH"]) if r["ext_PATH"] is not None else "no price"] for r in ch],
                   "tags": [price_tag(r) for r in ch]},
                  [F("Lines", f"{len(rs)}", "model"), F("Cost", money(tot(rs)), "model"),
                   F("Group", "wait", "source")], gap="Waiting on a decision: " + wait_name(dec),
                  min_s=len(ch) + 1)
    if small:
        rs = [(d, r) for d, x in sorted(small, key=lambda x: -tot(x[1])) for r in x]
        S.add(sec, "Waits on smaller decisions",
              "Three single lines wait too: the glovebox, if the lab has none free; a new P C, if there's no spare "
              "with a free slot; and the analyzer's sample pump, if the box's pressure alone can't push gas through it.",
              {"type": "table", "title": "One line, one decision", "cols": ["Decision", "Vendor", "Item", "Cost"],
               "rows": [[wait_name(d), vname(r["vendor"]), short_item(r["description"], r["part_number"], maxlen=50),
                         money(r["ext_PATH"]) if r["ext_PATH"] is not None else "no price"] for d, r in rs],
               "tags": [price_tag(r) for _, r in rs]},
              [F("Lines", f"{len(rs)}", "model"), F("Cost", money(sum((r["ext_PATH"] or 0) for _, r in rs)), "model"),
               F("Group", "wait", "source")], gap="Waiting on decisions: glovebox, spare PC, sample flow",
              min_s=len(rs) + 2)
    if c["nodate"]:
        rs = sorted(c["nodate"], key=lambda r: (r["vendor"], r["description"]))
        parts = chunks(rs, 10)
        for j, ch in enumerate(parts):
            S.add(sec, "Lines with no order date" + (f" ({j + 1} of {len(parts)})" if len(parts) > 1 else ""),
                  ("These lines are in the full bill of materials but have no row in the order list, and their vendor "
                   "has no other order to ride along with: O-rings, grease and threadlocker, a clamp collar, and two "
                   "laser-cut pieces.") if j == 0 else "Continued.",
                  {"type": "table", "title": "No order date yet", "cols": ["Vendor", "Qty", "Item", "Cost"],
                   "rows": [[vname(r["vendor"]), qty_str(r), short_item(r["description"], r["part_number"], maxlen=70),
                             money(r["ext_PATH"]) if r["ext_PATH"] is not None else "no price"] for r in ch],
                   "tags": [price_tag(r) for r in ch]},
                  [F("Lines", f"{len(rs)}", "model"), F("Cost", money(tot(rs)), "model")],
                  gap="No order date: not in the order list", min_s=len(ch) + 1)


def made_section(c: dict):
    S, om, tot = c["S"], c["om"], c["tot"]
    sec = "Made parts"
    oc = md_table(om, "## 5. Outside-cut")
    pathoc = [x for x in oc if x["state"] in PATH_STAGES]
    S.add(sec, "", "The made parts. The shop makes most of them; some are cut outside; their stock and the shop's "
          "time are part of the order too.",
          {"type": "title", "text": "Made parts: what is bought for them",
           "sub": "Outside-cut pieces, shop stock, gauges and shop time (chapter 2 makes them)"})
    for j, ch in enumerate(chunks(pathoc, 10)):
        S.add(sec, f"Outside-cut pieces ({j + 1} of {len(chunks(pathoc, 10))})",
              ("The shop plan sends the flat plates and the bent sheet out. OSH Cut in Spanish Fork cuts the plates, "
               "and its will-call pickup saves the shipping days. SendCutSend cuts and bends the sheet. They're "
               "ordered with S1's parts on December 17.") if j == 0 else
              "The hopper's sheet pieces wait on the feed-piston study, and the sensor hold-down waits on acoustic emission.",
              {"type": "table", "title": "Outside-cut pieces, S1 to FT-1 (order-now.md §5)", "cols": ["Piece", "State", "Vendor", "Price", "In hand by"],
               "rows": [[short_item(x["piece"], maxlen=48), x["state"], x["vendor"], x["price"],
                         x["in hand by"] if x["in hand by"] != "-" else "waits: " + short_item(x["waits on"], maxlen=24)] for x in ch],
               "tags": ["source"] * len(ch)},
              [F("Pieces", f"{len(pathoc)}", "source"), F("S1 to FT-1", "$803.45", "source"),
               F("Order by", "Thu Dec 17", "source"), F("OSH Cut", "2-4 bd, will-call", "source"),
               F("SendCutSend", "4-7 bd", "source")], min_s=len(ch) + 1)
    st = md_table(om, "## 6. Stock")
    for j, ch in enumerate(chunks(st, 10)):
        S.add(sec, f"Stock for the shop's pieces ({j + 1} of {len(chunks(st, 10))})",
              ("Stock for the pieces made in the shop comes from McMaster on December 17, in hand by Monday, "
               "December 21. Most sizes don't have a part number chosen yet. The full bill of materials buys the same "
               "stock from Speedy Metals instead.") if j == 0 else "The rest of the stock, for FT-0's and FT-1's pieces.",
              {"type": "table", "title": "Shop stock (order-now.md §6)", "cols": ["Stock", "For", "First needed", "Read Dec 16"],
               "rows": [[short_item(x["stock"], maxlen=58), x["pieces"], x["first needed"], short_item(x["read today"], maxlen=34)] for x in ch],
               "tags": ["gap" if "not read" in x["read today"] else "source" for x in ch]},
              [F("Rows", f"{len(st)}", "source"), F("Vendor", "McMaster"), F("Order by", "Thu Dec 17", "source"),
               F("In hand", "Mon Dec 21", "source"),
               F("Part numbers", f"{sum(1 for x in st if 'PN not read' in x['part number'] or 'not read' in x['read today'])} not chosen", "gap")],
              gap="Not chosen yet: most stock part numbers; the BOM and the order list name different vendors",
              min_s=len(ch) + 1)
    gg = md_table(om, "## 7. Gauges")
    S.add(sec, "Gauges for the shop's checks",
          "The shop's measurement gates need gauges: thread plugs for the first tapped holes in S1, and a bore gauge "
          "for the well block's 40 mm bore. One thread gauge reads seven to eight weeks.",
          {"type": "table", "title": "Gauges (order-now.md §7)", "cols": ["Gauge", "Buy", "First needed", "Read Dec 16"],
           "rows": [[short_item(x["gauge"], maxlen=44), short_item(x["buy"], maxlen=24), x["first needed"], short_item(x["price, stock and lead today"], maxlen=40)] for x in gg[:10]],
           "tags": ["gap" if "not read" in x["price, stock and lead today"] else "source" for x in gg[:10]]},
          [F("Gauges", f"{len(gg)}", "source"), F("From", "tooling-bom.csv")], min_s=len(gg[:10]) + 1)
    shop = [r for r in c["made"] if r["vendor"] == "BYU shop"]
    if shop:
        r = shop[0]
        S.add(sec, "Shop time: 81 to 165 hours",
              f"The shop's time is priced too: 81 to 165 hours from S1 to FT-1, {say_money(r['ext_PATH'] or 0)} at the "
              "midpoint. It isn't bought from a vendor, but it is charged to the build.",
              {"type": "list", "title": "BYU shop time (parts.csv F2b, PR 473's line)", "rows": [
                  {"text": "Hours, S1 to FT-1 with its Ø40 bed", "value": "81-165 h", "tag": "model"},
                  {"text": "Rate", "value": "$65/h", "tag": "source"},
                  {"text": "Cost at the midpoint", "value": money(r["ext_PATH"] or 0), "tag": "model"},
                  {"text": "FT-0's own pieces", "value": "inside these hours", "tag": "model"},
                  {"text": "The break plan's people-hours in the shop", "value": "65-157 h", "tag": "model"}]},
              [F("Who", "a machinist and students"), F("Plan", "break-plan.md")], min_s=6)
    S.add(sec, "The build powder isn't on any list",
          "One thing no list orders is the powder itself. The lean costing allows one kilogram of aluminum alloy powder, "
          "about $70 to $194, plus hazmat freight. It's needed before FT-0's first powder layer.",
          {"type": "list", "title": "AlSi10Mg powder for first tracks", "rows": [
              {"text": "In parts.csv", "value": "no", "tag": "gap"},
              {"text": "In PR 473's full BOM", "value": "no", "tag": "gap"},
              {"text": "In the order list", "value": "no", "tag": "gap"},
              {"text": "Lean costing: 1 kg, $70-194/kg", "value": "$70-194", "tag": "source"},
              {"text": "Hazmat freight (UN1309, class 4.1)", "value": "$50-150", "tag": "estimate"},
              {"text": "Needed for", "value": "FT-0's first layer"}]},
          [F("Amount", "400-825 g used", "source"), F("Source", "lean/README.md")],
          gap="Not on any order list: the build powder", min_s=7)


# ------------------------------------------------------------------------------------------- arrivals
def arrival_rows(c: dict) -> list[dict]:
    """The order list's order-now and order-soon rows that the build path first needs."""
    return [o for o in c["ON"].values() if o["group"] in ("now", "soon") and o["first_needed_state"] in PATH_STAGES]


def arrivals_section(c: dict):
    S, om = c["S"], c["om"]
    sec = "Arrivals"
    rows = arrival_rows(c)
    late = [o for o in rows if o["late_for_need_by"] == "yes"]
    after = [o for o in rows if o["after_jan6"] == "yes"]
    nolead = [o for o in rows if not o["late"]]
    c["arr"] = {"rows": rows, "late": late, "after": after, "nolead": nolead}
    S.add(sec, "", "When the boxes arrive. If each order goes out on its order-by date, the sellers' own lead times "
          "say when it lands, and the schedule says when each state first needs it.",
          {"type": "title", "text": "When the boxes arrive",
           "sub": "Each order-list row, if ordered on its date, against the day its state first needs it"})
    S.add(sec, "What lands when",
          f"Each bar is one row of the order list, from the earliest to the latest arrival its page gives, grouped by "
          f"the state that first needs it. The white lines are those dates. {len(late)} rows, in amber, land late.",
          {"type": "image", "path": f"{REL}/assets/arrivals.png", "full": True}, min_s=14)
    def lrow(o):
        return [o["id"], short_item(o["item"], maxlen=40), f"{o['first_needed_state']}, {dshort(o['need_by'])}",
                dshort(o["late"]) if o["late"] else "no date shown"]

    key = lambda o: (PATH_STAGES.index(o["first_needed_state"]), o["late"] or "9999", o["id"])  # noqa: E731
    lt = sorted(late + [o for o in after if o not in late], key=key)
    s1 = [o for o in lt if o["first_needed_state"] == "S1"]
    later = [o for o in lt if o["first_needed_state"] != "S1"]
    LSAY = [("S1's late rows are the bench and its hardware, the frame's 80/20 lengths, the laser and the scan card. "
             "The 80/20 lengths are the slowest, so they're ordered cut only, and the shop taps the ends."),
            ("After S1: the gas stand ships in sixty business days, so the cylinders go on wall brackets until it "
             "comes. The layer camera and the raking lights land after FT-0's date, and one recoater cordset is out "
             "until January 18.")]
    for j, ch in enumerate([s1, later]):
        if not ch:
            continue
        S.add(sec, "Late for S1" if j == 0 else "Late after S1, or after the break",
              LSAY[j],
              {"type": "table", "title": "In hand after their state's date (order-now.md)",
               "cols": ["Line", "Item", "Needed", "In hand by"], "rows": [lrow(o) for o in ch[:10]],
               "tags": ["source"] * len(ch[:10])},
              [F("Late for their state", f"{len(late)}", "source"), F("In hand after Jan 6", f"{len(after)}", "source"),
               F("Ordered", "Thu Dec 17", "source"), F("Dates", "lead time's high end", "estimate")],
              min_s=len(ch[:10]) + 1)
    nl = sorted(nolead, key=key)
    for j, ch in enumerate(chunks(nl, 10)):
        S.add(sec, f"No lead time on the page ({j + 1} of {len(chunks(nl, 10))})",
              (f"{len(nl)} rows show no lead time on their pages. The order list puts them on December 17, so they "
               "get the most time; ask each seller for a date.") if j == 0 else
              "The rest of the rows with no date: FT-0's gas parts, the argon cylinder, and the room's safety kit.",
              {"type": "table", "title": "No lead time shown (order-now.md)", "cols": ["Line", "Item", "Needed", "In hand by"],
               "rows": [lrow(o) for o in ch], "tags": ["gap"] * len(ch)},
              [F("Rows", f"{len(nl)}", "source"), F("Ordered", "Thu Dec 17", "source")],
              gap="No date on the page: ask the sellers", min_s=len(ch) + 1)
    hol = md_table(om, "## 8. Holiday")
    S.add(sec, "Holiday closures and cut-offs",
          "BYU and its mail room close December 24 and 25, and December 31 and January 1. That leaves eleven days "
          "before January 7 when both BYU and the carriers work. Zaber warns its lead times may run long until "
          "January 4.",
          {"type": "table", "title": "Closures and cut-offs, read Dec 16 (order-now.md §8)", "cols": ["Who", "Closed", "Cut-offs"],
           "rows": [[x["who"], short_item(x["closed"], maxlen=46), short_item(x["cut-offs and lead times (as the page says)"], maxlen=70)]
                    for x in hol][:10], "tags": ["source"] * min(10, len(hol))},
          [F("BYU closed", "Dec 24-25, Dec 31-Jan 1", "source"), F("Delivery days", "Dec 17-18, 21-23, 28-30, Jan 4-6", "source"),
           F("Zaber", "longer leads until Jan 4", "source"), F("Not readable", "FedEx, Thorlabs, Digi-Key, McMaster", "gap")],
          min_s=10)
    bp = git("show", f"{PR466}:desktop-lpbf/fast-track/shop/break-plan.md").decode()
    cp = md_table(bp, "## Critical path")
    S.add(sec, "The critical path: parts and approvals",
          "The break plan's answer: the shop isn't the critical path; parts and approvals are. Outside the team's "
          "control are the laser safety officer's registration, the circuit, the chilled water and E H S's review. "
          "First tracks come about January 13 at the earliest, and first coupons about January 25.",
          {"type": "table", "title": "Critical path (break-plan.md)", "cols": ["Step", "Earliest", "Waits on"],
           "rows": [[short_item(x["Step"], maxlen=44), short_item(x["Earliest"], maxlen=30),
                     short_item(re.sub(r"Sterling \(ME Orders\)", "ME Orders", x["Waits on"]), maxlen=70)] for x in cp][:10],
           "tags": ["estimate"] * min(10, len(cp))},
          [F("First tracks (FT-0)", "about Wed Jan 13", "estimate"), F("First coupons (FT-1)", "about Mon Jan 25", "estimate"),
           F("Shortest path", "14 working days", "estimate"), F("Source", "break-plan.md")],
          gap="Not yet asked: LSO registration and SOP, the circuit, chilled water, EHS's review", min_s=14)


# ------------------------------------------------------------------------------------------- receiving
GO_SHOP = "117 EB, the shop"
GO_LAB = "CB 154, the build's lab"


def goes_to(v: str, rs: list[dict]) -> str:
    if v == "Speedy Metals" or all(r["category"] == "raw stock" for r in rs):
        return GO_SHOP
    if v == "80/20 Inc.":
        return "117 EB to tap, then CB 154"
    return "CB 154"


def box_check(rs: list[dict]) -> tuple[str, str]:
    ids = []
    for r in rs:
        for i in r["ids"]:
            if i in CHECKS and i not in ids:
                ids.append(i)
    if ids:
        t, tag, _ = CHECKS[ids[0]][0]
        more = sum(len(CHECKS[i]) for i in ids) - 1
        return short_item(t, maxlen=46) + (f" (+{more})" if more else ""), tag
    if any(r["category"] == "made part (outside)" for r in rs):
        return "each piece against its drawing", "estimate"
    if any(r["unit"] == "mm" for r in rs):
        return "lengths against the cut list", "estimate"
    return "count and damage", "estimate"


def receiving_section(c: dict):
    S, orders, okeys, tot = c["S"], c["orders"], c["okeys"], c["tot"]
    sec = "Receiving"
    S.add(sec, "", "Receiving. Every box is opened, counted against its packing slip and checked for damage. Some "
          "parts are measured before anything is cut to fit them, and the used ones are tested inside their return "
          "windows.",
          {"type": "title", "text": "Receiving: every box", "sub": "What's checked when each box arrives, and where it goes"})
    S.add(sec, "Opening a box",
          "Each box is opened with a box cutter, and every line is counted against the packing slip and the order. "
          "Damage is photographed, with the label. Each part goes to its own place on the staging tables, and "
          "fasteners stay in their bags until they're used.",
          {"type": "clip", "path": V4CLIP, "t0": 36.8, "t1": 44.38, "crop": "v4", "caption": "v4 chapter 1: a Digi-Key box (mock)"},
          [F("1", GENERIC[0][0][:40], GENERIC[0][1]), F("2", "damage: photo with the label", GENERIC[1][1]),
           F("3", "to the staging tables", GENERIC[2][1]), F("Fasteners", "stay in their bags", "source"),
           F("Tool", "box cutter", "source")],
          gap="No receiving procedure in the repo yet: these steps are this chapter's", min_s=9)
    # README §3.10a is a bulleted list; its rows, by parts.csv id:
    meas = [("L1", "the collimator on the fiber", "its diameter, before MK-22b's bore is cut (drawn Ø27.4)"),
            ("L9", "the beam dump's banjos", "the eye, the bolt's head, the hose over the barb"),
            ("L1", "the laser's chassis", "rear plugs and front features (scaled from photos)"),
            ("H1", "the heater cartridges' leads", "sleeve and braid diameters, sleeve length"),
            ("G10b", "the Justrite gas stand", "the panel's height and holes; the bracket"),
            ("G2b", "the Harris header and bracket", "the valve's height over the pipe; legs and holes"),
            ("G1b", "the 25GX regulator", "its body; the header outlet parts' lengths"),
            ("G8", "the PMP-24 sample pump", "its outline, unless the maker sends a drawing"),
            ("C1", "the Dell tower", "the slot plane's depth; the board's face"),
            ("L5b", "the used RTC4", "its revision; the D-subs' heights"),
            ("C5", "the Zaber PS14S supply", "the label's model code, the feet, the DC boot"),
            ("MON8", "the PicoScope 4824A", "depth, bumpers, frames, recess, BNC necks, grooves"),
            ("MON8b", "the L-com USB cable", "which way is up against the scope's port"),
            ("MON6", "one patch thermocouple", "measured once")]
    for j, ch in enumerate(chunks(meas, 7)):
        S.add(sec, f"Measure on arrival ({j + 1} of {len(chunks(meas, 7))})",
              ("Fourteen parts were drawn from photos or estimates, because their makers publish no drawing. Each is "
               "measured when it arrives, before anything is cut to fit it. The laser's collimator comes first: the "
               "mount's bore is cut to it.") if j == 0 else
              ("The rest are the electronics and the monitoring: the P C's slot, the scan card's revision, the stage "
               "supply, the oscilloscope and its cable."),
              {"type": "table", "title": "README §3.10a, Measure on arrival (#364)", "cols": ["Line", "Part", "Measure"],
               "rows": [[i, p, w] for i, p, w in ch], "tags": ["source"] * len(ch)},
              [F("Parts", f"{len(meas)}", "source"), F("Why", "drawn from photos (grade C)", "source"),
               F("After", "redrawn: grade B", "source"), F("Tool", "calipers", "source")], min_s=len(ch) + 1)
    one = [("L1", "The laser", "The laser comes by freight, in a hundred-pound crate. Read its label and its hours "
                               "over the serial port, check the warranty seals, and measure the collimator before its "
                               "mount is cut. It has to be fired inside the seller's 30-day guarantee."),
           ("L3", "The scan head", "The scan head: check the aperture, the water cooling and the input stack, and ask "
                                  "whether its correction table comes with it. It's tested with the scan card, as a "
                                  "pair, inside both return windows."),
           ("L4", "The f-theta lens", "The lens: 254 millimeter focal length, for 1064 nanometers, on the head's 85 "
                                     "millimeter thread. Before its 30 days run out, the guide laser checks it against "
                                     "the head's own objective."),
           ("L5b", "The scan card", "The used RTC4 scan card: read its revision, measure the connectors' heights, and "
                                   "check it's the PCI Express version. Returns are 30 days, buyer pays."),
           ("C1", "The PC", "The P C needs a free full-height PCI Express slot for the card. Measure the slot plane's "
                            "depth and the board's face; the cabinet's drawing depends on them."),
           ("E1", "The box", "The stainless box that becomes the chamber: check the door, the latches and the walls "
                             "before any hole is cut. Chapter two cuts it."),
           ("E4", "The 80/20 lengths", "The 80/20 lengths: check each one against the cut list. Ordered cut only, their "
                                     "ends go to the shop to be tapped.")]
    for i, h, say in one:
        k = next((k for k in okeys if any(i in r["ids"] for r in orders[k])), None)
        rs = orders[k] if k else []
        o = c["ON"].get(i, {})
        facts = [F("Check", short_item(t, maxlen=56), tag) for t, tag, _ in CHECKS.get(i, [])][:4]
        if o.get("late"):
            facts.append(F("In hand by", dshort(o["late"]) + (" (late)" if o.get("late_for_need_by") == "yes" else ""), "source"))
        else:
            facts.append(F("In hand by", "no date shown", "gap"))
        facts.append(F("Goes to", goes_to(k[1] if k else "", rs) if rs else "CB 154", "estimate"))
        t0, t1 = V4T[i]
        t1 = min(t1, t0 + 9.0)
        S.add(sec, h + f" ({i})", say,
              {"type": "clip", "path": V4CLIP, "t0": t0, "t1": t1, "crop": "v4", "caption": "v4 chapter 1 (mock arrival)"},
              facts[:6], min_s=9)
    boxes = sorted(okeys, key=lambda k: (max((r["_late"] for r in orders[k] if r.get("_late")), default="9999"), k[1]))
    for j, ch in enumerate(chunks(boxes, 10)):
        cells, tags = [], []
        for k in ch:
            rs = orders[k]
            e, l_ = in_hand(rs)
            chk, tg = box_check(rs)
            cells.append([dshort(l_) if l_ else "no date", short_item(vname(k[1]), maxlen=30), f"{len(rs)}", chk,
                          goes_to(k[1], rs).split(",")[0]])
            tags.append(tg)
        first = dshort(max((r["_late"] for r in orders[ch[0]] if r.get("_late")), default="")) if any(r.get("_late") for r in orders[ch[0]]) else "no date"
        last = dshort(max((r["_late"] for r in orders[ch[-1]] if r.get("_late")), default="")) if any(r.get("_late") for r in orders[ch[-1]]) else "no date"
        S.add(sec, f"Box by box ({j + 1} of {len(chunks(boxes, 10))})",
              (f"Here is every box, in the order it lands: {len(boxes)} orders. Each gets the count and the damage "
               "check; the column says what else. Stock goes to the shop in one-seventeen E B; the rest goes to the "
               "build's lab, C B one-fifty-four.") if j == 0 else
              f"Boxes landing {first if first != 'no date' else 'with no date'}" + (f" to {last}." if last != first else "."),
              {"type": "table", "title": "Every box, in the order it lands", "cols": ["In hand", "Box", "Lines", "Check on arrival", "Goes to"],
               "rows": cells, "tags": tags},
              [F("Boxes", f"{len(boxes)}", "model"), F("Here", f"{10 * j + 1}-{10 * j + len(ch)}", "model"),
               F("In hand", "lead high end", "estimate"), F("Goes to", "by this chapter", "estimate")],
              min_s=len(ch) + 1)
    S.add(sec, "Where it goes, and what waits",
          "Stock and gauges go to the shop. Everything else goes to the build's lab, sorted by the state that first "
          "needs it. The cylinders go on wall brackets until the gas stand comes. Powder and argon wait for E H S's "
          "review, and the laser isn't powered until the laser safety officer's registration.",
          {"type": "list", "title": "Where things go (this chapter's plan)", "rows": [
              {"text": "Stock, gauges and the 80/20 ends to tap", "value": "117 EB", "tag": "estimate"},
              {"text": "Everything else, by the state that first needs it", "value": "CB 154", "tag": "estimate"},
              {"text": "Argon cylinders: S22's wall brackets until G10b", "value": "CB 154", "tag": "source"},
              {"text": "Laser: crated until S1's bench, unpowered until the LSO", "value": "CB 154", "tag": "estimate"},
              {"text": "Powder: not ordered; stored as EHS says", "value": "gap", "tag": "gap"},
              {"text": "Used parts: tested inside their 30-day windows", "value": "30 days", "tag": "source"},
              {"text": "Fire the laser by about Jan 21-29", "value": "Jan 21-29", "tag": "source"}]},
          [F("Shop", "117 EB", "source"), F("Build's lab", "CB 154", "source"), F("Return windows", "30 days", "source")],
          gap="No receiving address or storage plan in the repo yet", min_s=9)


# ------------------------------------------------------------------------------------------- wrap-up
def wrapup_section(c: dict):
    S, B, tot = c["S"], c["B"], c["tot"]
    sec = "Wrap-up"
    thor = sum((r["ext_PATH"] or 0) for r in c["buy"] if r["vendor"] == "Thorlabs")
    l5b = c["ON"]["L5b"]
    pc = parts_csv()
    S.add(sec, "Where the lists disagree",
          "The lists don't always agree. The full bill of materials buys the shop's stock from Speedy Metals, and the "
          "order list from McMaster. It still carries two chillers, which the order list dropped. And Thorlabs' share "
          "came out twice what the parts list guessed.",
          {"type": "table", "title": "Disagreements between the lists", "cols": ["What", "One list", "The other"],
           "rows": [["Shop stock", "BOM: Speedy Metals", "order list: McMaster"],
                    ["Chillers (L10)", f"BOM: 2 lines, {money(tot(c['dropped']))}", "order list: dropped"],
                    ["FT-1's chiller", "BOM: for an air-cooled YLR-300-AC", "L1: a water-cooled YLR-400"],
                    ["Thorlabs order", "README §3.8: about $2,500", f"BOM path: {money(thor)}"],
                    ["L5b, the scan card", f"parts.csv: {money(num(pc['L5b']['unit_low']))}", f"order list: {money(num(l5b['price_today_usd']))}"],
                    ["L1, the laser", f"parts.csv: {money(num(pc['L1']['unit_low']))} (eBay)", f"order list: {money(num(c['ON']['L1']['price_today_usd']))} (OCO's store)"],
                    ["T3 gas parts (G2b, G3b)", "BOM: in FT-1's Ø40 build", "order list: wait for the T3 bed"],
                    ["Day 0", "orders/ mock: Mon Dec 14, 53 boxes", "order list: Thu Dec 17"],
                    ["FT-0's shop hours", "parts.csv: F2a, its own line", "here: inside F2b's hours"],
                    ["Build powder", "lean/: 1 kg", "no list orders it"]],
           "tags": ["source", "source", "source", "model", "source", "source", "model", "source", "model", "gap"]},
          [F("BOM", "PR 473 @ e8119b7", "source"), F("Order list", "PR 466 @ ae57309", "source"),
           F("parts.csv", "this branch", "source")], min_s=12)
    t3c = sum((r["ext_FT-1"] or 0) for r in c["t3"])
    v1c = sum((r["ext_FT-1V"] or 0) for r in c["v1"])
    S.add(sec, "Counted, not listed: FT-1T3 and FT-1V",
          f"Two variants have lines of their own. FT-1T3 adds the T3 and 25 millimeter beds and a bigger gas line: "
          f"{len(c['t3'])} more lines, {say_money(t3c)}. FT-1V, the vacuum cube, has {len(c['v1'])} lines no other "
          f"build uses, {say_money(v1c)}. Neither is ordered in this chapter.",
          {"type": "table", "title": "Variants outside the build path (PR 473's configurations)", "cols": ["Build", "Lines", "Cost", "Whole build"],
           "rows": [["The build path (this chapter)", f"{B['PATH']['unique']}", money(B['PATH']['shop']), money(B['PATH']['shop'])],
                    ["FT-1T3: extra lines", f"{len(c['t3'])}", money(t3c), "-"],
                    ["FT-1 as PR 473 counts it (3 beds, no FT-0)", f"{B['FT-1']['unique']}", "-", money(B['FT-1']['shop'])],
                    ["FT-1V: lines only it uses", f"{len(c['v1'])}", money(v1c), money(B['FT-1V']['shop'])]],
           "tags": ["model", "model", "source", "model"]},
          [F("FT-1T3 extra", money(t3c), "model"), F("FT-1V only", money(v1c), "model"),
           F("FT-1V whole", money(B['FT-1V']['shop']), "source")], min_s=9)
    S.add(sec, "What this chapter couldn't show",
          "Some things no file says yet. Nothing has been ordered, so the arrivals are the sellers' lead times, not "
          "tracking numbers. The receiving steps and where boxes go are this chapter's own. And every request on day "
          "zero is still to be sent.",
          {"type": "list", "title": "Gaps", "rows": [
              {"text": "Nothing ordered: arrivals are lead times, not tracking", "value": "gap", "tag": "gap"},
              {"text": "No receiving procedure or storage plan in the repo", "value": "gap", "tag": "gap"},
              {"text": "Day-0 requests and sellers' questions: not sent", "value": "gap", "tag": "gap"},
              {"text": f"Lines with no order date: {len(c['nodate'])}", "value": money(tot(c['nodate'])), "tag": "gap"},
              {"text": "Rows with no lead time on the page", "value": f"{len(c['arr']['nolead'])}", "tag": "gap"},
              {"text": "Build powder: on no list", "value": "gap", "tag": "gap"},
              {"text": "Most shop-stock part numbers not chosen", "value": "gap", "tag": "gap"},
              {"text": "eBay on a P-card: ask Purchasing", "value": "gap", "tag": "gap"},
              {"text": "Prices: tax and shipping not included", "value": "gap", "tag": "gap"}]},
          [F("Gaps", "9", "gap")], min_s=10)
    S.add(sec, "Next: making the parts",
          f"That's the order: {len(c['buy'])} lines from {c['n_vendors']} vendors, about "
          f"${r500(c['buy_total']):,} before tax and shipping, and most of it in hand by early January. Chapter two "
          "makes the parts the shop cuts, starting with the stock that lands on December 21.",
          {"type": "title", "text": "Next: Chapter 2 · Making parts", "sub": "Stock in hand Mon Dec 21; S1's pieces by Mon Dec 28"})


# ------------------------------------------------------------------------------------------- charts
BG, INK, INK2, GRID, AXIS = "#0d1117", "#efefef", "#9c9c9c", "#303030", "#474747"
BLUE, WARN, OTHER = "#338ced", "#fbb315", "#6e7681"   # dataviz reference: dark slot 1; status "warning" (late), labeled


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 20, "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": AXIS, "figure.facecolor": BG,
                         "axes.facecolor": BG, "savefig.facecolor": BG})
    return plt


def short_vendor(v: str) -> str:
    named = {"eBay: OCO Industrial (El Paso TX)": "eBay: the laser (OCO)", "eBay (Leander TX)": "eBay: the scan head",
             "eBay": "eBay: lens, O2 analyzer", "eBay (China)": "eBay: AE sensor",
             "eBay (Sacramento CA)": "eBay: the RTC4 card"}
    if v in named:
        return named[v]
    if not v or v == NO_VENDOR:
        return "No vendor chosen yet"
    s = re.sub(r"\s*\(.*?\)", "", v).strip()
    return {"Harris Products": "Harris", "Brennan Industries": "Brennan"}.get(s, s) or v


def draw_vendors(c: dict, out: Path):
    plt = _plt()
    from matplotlib.ticker import MultipleLocator
    vt = c["vendor_totals"]
    n = 15
    top, rest = vt[:n], vt[n:]
    labels = [short_vendor(v) for v, _ in top] + [f"{len(rest)} other vendors"]
    vals = [t for _, t in top] + [sum(t for _, t in rest)]
    cols = [BLUE] * len(top) + [OTHER]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.34, 0.085, 0.60, 0.775])
    ys = list(range(len(vals)))[::-1]
    ax.axvline(PCARD_LIMIT, color=INK2, lw=2, ls=(0, (4, 4)), zorder=1)
    ax.barh(ys, vals, height=0.62, color=cols, zorder=2)
    for yi, v in zip(ys, vals):
        ax.text(v + max(vals) * 0.012, yi, money(v), va="center", ha="left", fontsize=20, color=INK, zorder=3,
                bbox=dict(facecolor=BG, edgecolor="none", pad=1.0))
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=20, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.6, len(vals) + 0.35)
    ax.text(PCARD_LIMIT, len(vals) - 0.05, "P-card limit, $3,500", fontsize=20, color=INK2, va="center", ha="center",
            bbox=dict(facecolor=BG, edgecolor="none", pad=1.0), zorder=3)
    ax.set_xlim(0, max(vals) * 1.22)
    ax.xaxis.set_major_locator(MultipleLocator(4000))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x / 1000:.0f}k" if x else "$0"))
    ax.tick_params(axis="x", labelsize=20)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1, zorder=0)
    ax.set_axisbelow(True)
    fig.text(0.02, 0.955, f"Bought lines on the build path, by vendor: {money(c['buy_total'])} (model)", fontsize=24,
             color=INK, weight="bold")
    fig.text(0.02, 0.91, "PR 473's lines × its prices (read Dec 9-16). No tax or shipping; no chillers, no shop time.",
             fontsize=18, color=INK2)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=100)
    plt.close(fig)


def _wrap(parts: list[str], head: str, width: int, sep: str = "; ") -> list[str]:
    out, line = [], head
    for ptxt in parts:
        if len(line) + len(ptxt) > width and line != head:
            out.append(line.rstrip(sep))
            line = "   "
        line += ptxt + sep
    out.append(line.rstrip(sep))
    return out


def draw_arrivals(c: dict, out: Path):
    plt = _plt()
    import matplotlib.dates as mdates
    rows = c["arr"]["rows"]
    X0, X1 = dt.date(2026, 12, 16), dt.date(2027, 2, 2)
    TX = dt.date(2027, 1, 12)            # where each lane's notes start
    fig = plt.figure(figsize=(18.4, 8.8), dpi=100)
    ax = fig.add_axes([0.135, 0.075, 0.85, 0.725])
    d = mdates.date2num
    x = X0
    while x < X1:
        if x in OFF:
            ax.axvspan(d(x), d(x + dt.timedelta(days=1)), color="#2a2f37", lw=0, zorder=0)
        elif x.weekday() >= 5:
            ax.axvspan(d(x), d(x + dt.timedelta(days=1)), color="#161b22", lw=0, zorder=0)
        x += dt.timedelta(days=1)
    lanes = []
    for st in PATH_STAGES:
        rs = sorted([o for o in rows if o["first_needed_state"] == st],
                    key=lambda o: (o["late"] or "9999", o["early"] or "", o["id"]))
        lates = defaultdict(list)
        for o in rs:
            if o["late"] and o["late_for_need_by"] == "yes":
                lates[o["late"]].append(o["id"])
        nod = sorted(o["id"] for o in rs if not o["late"])
        txt = []
        if lates:
            txt += _wrap([f"{', '.join(sorted(v))} ({day(k).strftime('%b %-d')})" for k, v in sorted(lates.items())],
                         "Late: ", 41)
        if nod:
            txt += _wrap(nod, "No date on the page: ", 41, ", ")
        dated = [o for o in rs if o["late"]]
        h = max(0.62 * len(dated), 4.2 * len(txt) + 1.0, 7.0)
        lanes.append((st, rs, dated, txt, h))
    y = 0.0
    yt, yl = [], []
    for st, rs, dated, txt, h in lanes:
        step = h / max(len(dated), 1)
        for i, o in enumerate(dated):
            yy = y + (i + 0.5) * step
            e = day(o["early"]) if o["early"] else day(o["late"])
            l_ = day(o["late"])
            col = WARN if o["late_for_need_by"] == "yes" else BLUE
            if e >= X1:      # off the chart: an arrow at the right edge
                ax.annotate("", xy=(d(X1), yy), xytext=(d(X1) - 2.5, yy),
                            arrowprops=dict(arrowstyle="-|>", color=col, lw=3), zorder=4)
                continue
            xe, xl = d(e) + 0.5, d(min(l_, X1 - dt.timedelta(days=1))) + 0.5
            ax.plot([xe, xl], [yy, yy], color=col, lw=4.0, solid_capstyle="round", zorder=3)
            if l_ >= X1:
                ax.annotate("", xy=(d(X1), yy), xytext=(xl - 1.0, yy),
                            arrowprops=dict(arrowstyle="-|>", color=col, lw=3), zorder=4)
        need = day(NEED[st])
        ax.plot([d(need) + 0.5] * 2, [y + 0.1, y + h - 0.1], color=INK, lw=3, zorder=5)
        if txt:
            ax.text(d(TX), y + 0.5, "\n".join(txt), fontsize=20, color=INK, va="top", ha="left", zorder=6,
                    linespacing=1.2)
        yt.append(y + h / 2)
        yl.append(f"{st}: {len(rs)} rows\nneeded {need.strftime('%b %-d')}")
        ax.axhline(y + h + 0.5, color=AXIS, lw=1)
        y += h + 1.0
    ax.set_ylim(y - 0.5, -0.5)
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=20, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(d(X0), d(X1))
    ticks = [dt.date(2026, 12, 17), dt.date(2026, 12, 21), dt.date(2026, 12, 28), dt.date(2027, 1, 4),
             dt.date(2027, 1, 11), dt.date(2027, 1, 18), dt.date(2027, 1, 25), dt.date(2027, 2, 1)]
    ax.set_xticks([d(t) + 0.5 for t in ticks])
    ax.set_xticklabels([t.strftime("%b %-d") for t in ticks], fontsize=20)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    for h0, h1 in ((dt.date(2026, 12, 24), dt.date(2026, 12, 26)), (dt.date(2026, 12, 31), dt.date(2027, 1, 2))):
        ax.text((d(h0) + d(h1)) / 2, 1.006, "BYU closed", transform=ax.get_xaxis_transform(), ha="center",
                va="bottom", fontsize=18, color=INK2)
    fig.text(0.012, 0.955, "When the order-list rows land, if each is ordered on its order-by date (estimate)",
             fontsize=24, color=INK, weight="bold")
    fig.text(0.012, 0.912, "Each bar: earliest to latest arrival from the seller's lead time, read Dec 16 (PR 466). "
             "One row per line; late rows named at right.", fontsize=18, color=INK2)
    for lx, col, lab, lw in ((0.012, BLUE, "in hand by its state's date", 5), (0.30, WARN, "late for its state's date", 5),
                             (0.565, INK, "the date its state first needs it", 3)):
        fig.lines.append(plt.Line2D([lx, lx + 0.03], [0.862, 0.862], color=col, lw=lw, transform=fig.transFigure,
                                    figure=fig))
        fig.text(lx + 0.036, 0.862, lab, fontsize=20, color=INK2, va="center")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=100)
    plt.close(fig)


# ------------------------------------------------------------------------------------------- main
def write_order_csv(c: dict, out: Path):
    cols = ["vendor", "order_by", "group", "ride_along", "first_needed", "in_hand_early", "in_hand_late", "ids",
            "part_number", "description", "subassembly", "category", "unit", "qty", "spares", "packs", "ext_usd",
            "price_source", "price_read_utc", "url"]
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in sorted(c["path"] + c["dropped"], key=lambda r: (r.get("_order") or "9999", r["vendor"], r["description"])):
            g = "dropped" if r in c["dropped"] else ("made" if r in c["made"] else r.get("_group", ""))
            w.writerow([r["vendor"], r.get("_order", ""), g, "yes" if r.get("_ride") else "", r.get("_state", ""),
                        r.get("_early", ""), r.get("_late", ""), " ".join(r["ids"]), r["part_number"], r["description"],
                        r["subassembly"], r["category"], r["unit"], r["qty_PATH"], r["spares_PATH"], r["packs_PATH"],
                        "" if r["ext_PATH"] is None else round(r["ext_PATH"], 2), r["price_source"], r["price_read_utc"],
                        r["url"]])


def main():
    sys.path.insert(0, str(ES_DIR))
    try:
        from es import heavy_slot
    except Exception:  # noqa: BLE001  (es.py lives in the main checkout; the slot only paces shared runners)
        from contextlib import nullcontext as heavy_slot  # type: ignore
    c = build()
    orders_section(c)
    waits_section(c)
    made_section(c)
    arrivals_section(c)
    receiving_section(c)
    wrapup_section(c)
    with heavy_slot("ch1 charts"):
        draw_vendors(c, HERE / "assets/vendors.png")
        draw_arrivals(c, HERE / "assets/arrivals.png")
    S = c["S"]
    for b in S.beats:
        b["say"] = us(b["say"])
        b["heading"] = us(b["heading"])
    doc = {"chapter": 1, "title": "Ordering", "beats": S.beats}
    (HERE / "storyboard.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    write_order_csv(c, HERE / "order-path.csv")
    B = c["B"]
    print(f"beats {len(S.beats)}; path lines {len(c['path'])} (bought {len(c['buy'])}, made {len(c['made'])}, "
          f"dropped {len(c['dropped'])}); bought {money(c['buy_total'])}; path {money(B['PATH']['shop'])}; "
          f"FT-1 check {B['FT-1']['unique']} / {money(B['FT-1']['shop'])} vs committed {B['committed']['unique']} / "
          f"{money(B['committed']['shop'])}")


if __name__ == "__main__":
    main()
