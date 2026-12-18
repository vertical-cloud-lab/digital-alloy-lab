"""The line files in lines/ and how each line's quantity is counted.

One CSV per work area, lines/<area>.csv, with these columns (LINE_FIELDS):

    area            the work area (inventory.AREAS)
    subassembly     one of SUBASSEMBLIES
    parts_csv_id    the parts.csv row (or MK-nn made part) this line belongs to or replaces
    category        one of CATEGORIES
    description     what it is, fully specified (size, material, finish, length)
    vendor          e.g. Bolt Depot, McMaster-Carr, 80/20 Inc., Digi-Key, Swagelok
    part_number     the vendor's exact part number for this exact item
    url             the page of that exact item (never a family or search page)
    count_from      model | fab | cable | fixed | part-of
    match           model: exact part names joined by " || ", or "re:<regex>" on the name
                    fab:   fab piece ids (fab/parts.py pid) joined by " || ", or "re:<regex>"
                    cable: cable keys (cad/ft_electrical.py) joined by " || ", or "re:<regex>"
    per             a number or an expression; for model lines in s (the part's solids) and L (the sum of
                    its solids' longest oriented-box sizes, mm: an extrusion's or tube's total cut length),
                    Lmax (the longest solid) and Lmin (the shortest); for fab lines
                    in q (the piece quantity), for cable lines in need, route, extra, stock (mm)
    qty_FT-0, qty_FT-1, qty_FT-1V   fixed lines only: the quantity in each configuration
    unit            each, mm, m, ft, in, kg, lb, pair, set, h, job
    count_source    CAD or estimate (model, fab and cable lines are CAD; a fixed line says which)
    count_basis     how the count was reached, in words
    pack_qty        units in one pack as sold (1 if sold each; 72 for a 6 ft length counted in inches)
    pack_usd        the price of one pack
    alt_pack_qty, alt_pack_usd   optional second way to buy it (Bolt Depot: each vs bag of 100)
    price_source    where the price came from (a reads.csv read, a repo file and its read date, an estimate)
    price_read_utc  when that price was read
    spares          optional; blank means the category rule in bom_full.py
    route           blank if bought either way; "shop" if bought only when the lab makes the made parts
                    (raw stock, shop time); "outside" if bought only when they are ordered finished
    notes

A model line's quantity in a configuration is the sum, over the part names it matches, of `per`
evaluated on that part, taking each part's largest count over the configuration's builds (model.py).
A part-of line claims model parts that come with another line's item (a supply's case, label and
screws; a vendor model's sub-bodies) so the coverage check can tell they are accounted for.
"""
from __future__ import annotations

import csv
import math
import re
from collections import defaultdict
from pathlib import Path

import model

LINES = model.HERE / "lines"
LINE_FIELDS = ["area", "subassembly", "parts_csv_id", "category", "description", "vendor", "part_number", "url",
               "count_from", "match", "per", "qty_FT-0", "qty_FT-1", "qty_FT-1V", "unit", "count_source",
               "count_basis", "pack_qty", "pack_usd", "alt_pack_qty", "alt_pack_usd", "price_source",
               "price_read_utc", "spares", "route", "notes"]
SUBASSEMBLIES = [
    "Bench and base frame", "Scan-head frame", "Laser and beam path", "Box enclosure", "Cube enclosure (FT-1V)",
    "Bed and piston drive", "Recoater", "Gas panel and argon supply", "Gas nozzle and exhaust",
    "Beam dump and cooling water", "Control cabinet and wiring", "Safety chain", "Monitoring",
    "Lab safety equipment", "Raw stock for made parts", "Services", "Build consumables",
    # issue 495 (gas-monitoring/, supply/): added last, so the rows above keep their bom_ids
    "Gas monitoring and changeover", "Powder and lab tools",
]
CATEGORIES = [
    "screw", "nut", "washer", "t-nut", "insert", "pin", "standoff", "rivet", "anchor", "bracket", "extrusion",
    "extrusion cut", "seal", "fitting", "tube", "hose", "valve", "regulator", "gas", "wire", "cable", "connector",
    "terminal", "ferrule", "gland", "din rail", "breaker", "relay", "power supply", "controller", "sensor",
    "camera", "optic", "optic mount", "instrument", "motion", "heater", "enclosure", "fan", "sheet", "label",
    "consumable", "tie", "clamp", "raw stock", "made part (outside)", "tool", "safety", "ppe", "furniture",
    "computer", "service", "major", "other",
]
SMALL = {"screw", "nut", "washer", "t-nut", "insert", "pin", "standoff", "rivet", "seal", "terminal", "ferrule",
         "tie", "anchor"}
QTY_COL = {"FT-0": "qty_FT-0", "FT-1": "qty_FT-1", "FT-1V": "qty_FT-1V"}
SAFE = {"__builtins__": {}, "ceil": math.ceil, "floor": math.floor, "round": round, "max": max, "min": min}


def read_lines(paths=None) -> list[dict]:
    out = []
    for p in sorted(paths or LINES.glob("*.csv")):
        for i, r in enumerate(csv.DictReader(open(p, newline=""))):
            r = {k: (v or "").strip() for k, v in r.items() if k}
            r["_file"], r["_row"] = Path(p).name, i + 2
            out.append(r)
    return out


def _names(match: str, universe) -> list[str]:
    if match.startswith("re:"):
        rx = re.compile(match[3:])
        return [n for n in universe if rx.search(n)]
    want = [m.strip() for m in match.split(" || ") if m.strip()]
    return [n for n in want if n in universe]


def _missing(match: str, universe) -> list[str]:
    if match.startswith("re:"):
        return [] if _names(match, universe) else [match]
    return [m.strip() for m in match.split(" || ") if m.strip() and m.strip() not in universe]


class Context:
    def __init__(self):
        self.cp = model.config_parts()
        self.all_names = {n for d in self.cp.values() for n in d}
        self.fab = list(csv.DictReader(open(model.OUT / "fab-pieces.csv")))
        self.fab_ids = {p["pid"] for p in self.fab}
        self.fab_in = {}
        for cfg in model.CONFIGS:
            pids = {r["pid"] for d in self.cp[cfg].values() for r in d.values()}
            self.fab_in[cfg] = {p["pid"]: p for p in self.fab if model.fab_in_config(p, cfg, pids)}
        self.lsum = defaultdict(list)  # (build, name) -> longest sizes of its solids
        for r in csv.DictReader(open(model.OUT / "model-solids.csv")):
            self.lsum[(r["build"], r["name"])].append(float(r["l0"]))
        self.cables = defaultdict(dict)  # cfg -> key -> row (largest need over the builds)
        crow = list(csv.DictReader(open(model.OUT / "cables.csv")))
        self.cable_keys = {c["key"] for c in crow}
        for cfg in model.CONFIGS:
            bs = set(model.BUILDS[cfg]) | {b for b, _ in model.EXTRA.get(cfg, [])}
            for c in crow:
                if c["build"] in bs:
                    old = self.cables[cfg].get(c["key"])
                    if old is None or float(c["need_mm"]) > float(old["need_mm"]):
                        self.cables[cfg][c["key"]] = c


def evaluate(line: dict, ctx: Context) -> tuple[dict, list[str], dict]:
    """({cfg: qty}, errors, {cfg: [matched names]})"""
    errs, q, hit = [], {}, {}
    cf = line.get("count_from", "")
    per = line.get("per", "") or "1"
    if cf in ("model", "part-of"):
        miss = _missing(line.get("match", ""), ctx.all_names)
        if miss:
            errs.append(f"no model part named: {miss[:3]}")
        for cfg in model.CONFIGS:
            names = _names(line.get("match", ""), ctx.cp[cfg].keys())
            hit[cfg] = names
            tot = 0.0
            for n in names:
                # the part's largest count over the configuration's builds
                best = None
                for b, row in ctx.cp[cfg][n].items():
                    s = int(row["n_solids"] or 0)
                    ls = ctx.lsum.get((b, n)) or ctx.lsum.get(("*", n)) or [0.0]
                    env = {"s": s, "L": sum(ls), "Lmax": max(ls), "Lmin": min(ls)}
                    try:
                        v = float(eval(per, SAFE, env))
                    except Exception as e:  # noqa: BLE001
                        errs.append(f"per {per!r} ({b}): {e}")
                        continue
                    best = v if best is None else max(best, v)
                tot += best or 0.0
            q[cfg] = 0.0 if cf == "part-of" else tot
    elif cf == "fab":
        miss = _missing(line.get("match", ""), ctx.fab_ids)
        if miss:
            errs.append(f"no fab piece: {miss[:3]}")
        for cfg in model.CONFIGS:
            ids = _names(line.get("match", ""), ctx.fab_in[cfg].keys())
            hit[cfg] = ids
            tot = 0.0
            for i in ids:
                try:
                    tot += float(eval(per, SAFE, {"q": int(ctx.fab_in[cfg][i]["qty"] or 1)}))
                except Exception as e:  # noqa: BLE001
                    errs.append(f"per {per!r}: {e}")
                    break
            q[cfg] = tot
    elif cf == "cable":
        miss = _missing(line.get("match", ""), ctx.cable_keys)
        if miss:
            errs.append(f"no cable key: {miss[:3]}")
        for cfg in model.CONFIGS:
            keys = _names(line.get("match", ""), ctx.cables[cfg].keys())
            hit[cfg] = keys
            tot = 0.0
            for k in keys:
                c = ctx.cables[cfg][k]
                env = {"need": float(c["need_mm"]), "route": float(c["route_mm"]), "extra": float(c["extra_mm"] or 0),
                       "stock": float(c["stock_mm"] or 0)}
                try:
                    tot += float(eval(per, SAFE, env))
                except Exception as e:  # noqa: BLE001
                    errs.append(f"per {per!r}: {e}")
                    break
            q[cfg] = tot
    elif cf == "fixed":
        for cfg in model.CONFIGS:
            v = line.get(QTY_COL[cfg], "")
            try:
                q[cfg] = float(v or 0)
            except ValueError:
                errs.append(f"{QTY_COL[cfg]} not a number: {v!r}")
                q[cfg] = 0.0
            hit[cfg] = []
    else:
        errs.append(f"count_from must be model, fab, cable, fixed or part-of, not {cf!r}")
        q = {c: 0.0 for c in model.CONFIGS}
    if cf != "part-of":
        if line.get("category") not in CATEGORIES:
            errs.append(f"category {line.get('category')!r} not in the list")
        if line.get("subassembly") not in SUBASSEMBLIES:
            errs.append(f"subassembly {line.get('subassembly')!r} not in the list")
        for k in ("pack_qty", "pack_usd", "alt_pack_qty", "alt_pack_usd"):
            v = line.get(k, "")
            if v:
                try:
                    float(v)
                except ValueError:
                    errs.append(f"{k} not a number: {v!r}")
        if line.get("route", "") not in ("", "shop", "outside"):
            errs.append("route must be blank, shop or outside")
        if line.get("count_source") not in ("CAD", "estimate"):
            errs.append("count_source must be CAD or estimate")
        if cf in ("model", "fab", "cable") and line.get("count_source") != "CAD":
            errs.append("model, fab and cable lines are counted from the CAD: count_source CAD")
    return q, errs, hit
