#!/usr/bin/env python3
"""Commercial, used and kit LPBF machines as points on the desktop-LPBF Pareto front (issue 393).

Reads `listings.py` (what each listing or data sheet said) and writes
  options.csv            one row per option, in the shared Pareto format (area = commercial)
  out/breakdown.csv      every cost line and time step, low / expected / high
  out/summary.md         the tables the README quotes
  out/front.png          all-in cost against time to first print

Every assumption below is an estimate by this run unless its comment names a source. All money is USD.
Run: python3 commercial.py
"""
import csv
import datetime as dt
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bars import bars  # noqa: E402
from listings import LISTINGS  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
GATE_PATH = HERE.parent / "safety" / "gate.py"

# ---------------------------------------------------------------- read values and sources
FX = {"USD": 1.0, "EUR": 1.0820, "GBP": 1.0820 / 0.83505}  # ECB reference rates 2026-12-11 (reads/ecb-eurofxref-2026-12-11.xml)
TAX = 0.0745              # Provo sales and use tax, as fast-track/lean/lean_cost.py uses
LABOR_RATE = 30.0         # $/h placeholder for BYU hours, as fast-track/lean/lean_cost.py uses
ORDER_DAY = dt.date(2026, 12, 14)   # as fast-track/flat/schedule_flat.py and lean/
# BYU staff holidays as fast-track/flat/schedule_flat.py lists them (acadcalendar.com, not confirmed with BYU HR) + MLK Day
HOLIDAYS = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1),
            dt.date(2027, 1, 18), dt.date(2027, 2, 15)}
# Room safety items FT-1 also buys (fast-track/parts.csv): S3 Class D extinguisher $920.22 (McMaster 6435T23, read
# 2026-12-11); S4 room O2-deficiency monitor $663-1,275 (Macurco OX-6, bom.csv S7). Dropped if CB 154's own cover it.
ROOM_SAFETY = (920.22 + 663.00, 920.22 + (663.00 + 1275.00) / 2, 920.22 + 1275.00)
# US import of an additive-manufacturing machine "by metal deposit": HTS 8485.10.01.00, 2.5 % MFN (USITC via
# tariffs.wove.com); EU-origin goods pay about 10 % in all under the July 2026 EU-US deal, and USTR proposed 15 % on
# Dec 3, 2026 (Federal Register 2026-24543). Low / expected / high on the machine's value.
IMPORT_RATE = {"EU": (0.10, 0.125, 0.15),
               # China: 2.5 % + Section 301 List 3 (25 %) + the 12.5 % Section 301 duty from 2026-07-24 (CBP CSMS
               # 69326983), about 40 % per the Wove calculator (not a broker's figure)
               "CN": (0.375, 0.40, 0.45)}
MPF = (0.003464, 33.58, 651.50)     # merchandise processing fee: rate, min, max (FY2026 figures as recalled; estimate)
HMF = 0.00125                       # harbor maintenance fee, ocean only
BROKER = (400, 700, 1200)           # customs broker, entry and FDA 2877 laser-product declaration (estimate)

# ---------------------------------------------------------------- this run's estimates
NEGOTIATE = {          # multiplier on the listed price
    "list": (0.95, 1.00, 1.05),    # education discount at best, a price rise or surcharge at worst
    "from": (1.00, 1.10, 1.25),    # a 'starting at' price; the configuration we need costs more
    "band": (0.90, 1.00, 1.25),    # an aggregator's or press band, not a maker's list price
    "fixed": (1.00, 1.00, 1.00),
    "ono": (0.85, 0.95, 1.00),
}
EU_LIKE = {"CZ", "DE", "NL", "RO", "BA", "GB", "IT", "FR", "BE", "LU"}


def freight(loc, kg, mode):
    """Door to door to CB 154's dock, low / expected / high (estimate; no freight quote was requested)."""
    kg = kg or 600
    if loc == "US":
        if kg <= 60:
            return (150, 300, 600)
        if kg <= 400:
            return (800, 1500, 2500)
        if kg <= 1000:
            return (1500, 2500, 4000)
        return (2500, 4000, 6500)
    if mode == "air":           # crating, air to SLC, customs, inland
        return (6000, 9000, 14000) if kg <= 800 else (9000, 13000, 20000)
    return (3500, 5500, 8500) if kg <= 1000 else (5000, 7500, 11000)   # ocean, LCL or a 20 ft container


def rigging(kg):
    """Into CB 154 from the dock (estimate)."""
    kg = kg or 600
    if kg <= 60:
        return (0, 0, 0)
    if kg <= 400:
        return (0, 500, 1500)
    if kg <= 1000:
        return (1500, 2500, 4000)
    return (2500, 4000, 6500)


ELECTRICAL = {   # cost (low, exp, high), days from the order (low, exp, high), what Facilities does (estimate)
    "120V-15A": ((0, 0, 2000), (0, 0, 42), "an existing NEMA 5-20 if one is free; else a new 120 V 20 A circuit"),
    "120V-20A": ((0, 1500, 3500), (0, 21, 56), "1PA-12 if the MX120 isn't coming; else a new 120 V 20 A circuit"),
    "120V-35A": ((1500, 3000, 5000), (14, 28, 56), "a new 120 V 35 A circuit, hardwired (no NEMA 35 A receptacle)"),
    "240V-1ph": ((500, 2500, 5500), (7, 28, 56), "1PA-3,5 if free (208 V), or a new two-pole circuit; a buck-boost "
                                                  "transformer if the machine wants 230 V"),
    "400V-3ph": ((12000, 20000, 35000), (42, 70, 120), "a 3-phase feed, transformer and panel; the atomizer's 30 kVA "
                                                       "transformer has ~8 kVA spare and no panel"),
}
FIELD_EVAL = ((3000, 6000, 12000), (14, 28, 56))   # IFC 2024 §319.3.2 field evaluation if not UL 2011 listed (estimate)
APPROVALS_DAYS = (7, 21, 42)    # LSO registration, AM operational permit, SOPs, in parallel from the order (estimate)
PO_DAYS = {"US-new": (3, 7, 14), "US-used": (5, 10, 21), "foreign": (10, 15, 30)}   # BYU Purchasing (estimate)
SELLER_DAYS = {"used": (5, 10, 20), "request": (7, 14, 30)}       # crating and pickup for a used machine (estimate)
TRANSIT_DAYS = {"US": (3, 6, 10), "air": (7, 12, 20), "ocean": (30, 42, 60)}   # (estimate)
DELIVERY_DAYS = (1, 3, 7)          # dock to room, rigger scheduling
FIRST_BUILD_DAYS = (1, 3, 7)       # load powder, first build, remove the plate


def install(kind, basis, tested):
    """Install and commissioning: cost, days after delivery and power, BYU hours (estimate)."""
    if kind == "kit":
        return (0, 0, 0), (10, 20, 40), (60, 120, 200)
    if kind == "crowd":       # arrives built, with no installer and little support
        return (0, 0, 1000), (3, 7, 21), (40, 80, 150)
    if kind == "new":
        return (0, 2500, 8000), (3, 7, 14), (30, 50, 80)
    untested = isinstance(tested, str) and tested.startswith("no")
    cost = (5000, 10000, 18000)              # an OEM or independent service visit to recommission it
    days = (10, 21, 42)                      # waiting for that visit
    hours = (60, 100, 160)
    if untested:                             # parts and a second visit if it doesn't come up
        cost = (cost[0], cost[1] + 6000, cost[2] + 25000)
        days = (days[0], days[1] + 14, days[2] + 60)
        hours = (80, 150, 250)
    return cost, days, hours


def software(kind):
    """Build preparation and machine software (estimate). New machines ship with it; a used one may not transfer."""
    if kind in ("new", "kit", "crowd"):
        return (0, 0, 3000)
    return (0, 8000, 20000)


def consumables(bx, by, bz, shape):
    """Argon, AlSi10Mg powder for the first builds (with hazmat freight), filters and plates (estimate)."""
    area = math.pi * bx * bx / 4 if shape == "round" else bx * (by or bx)
    big = area > 20000
    argon = (150, 300, 600) if not big else (400, 800, 1500)
    powder = (300, 600, 1000) if not big else (1200, 2400, 4000)     # ~3 kg, or ~15 kg for a 250 mm bed
    parts = (200, 600, 1500) if not big else (600, 1500, 3000)
    return tuple(a + b + c for a, b, c in zip(argon, powder, parts))


# Contingency on everything but labor: 10 % as fast-track/lean/ uses, 20 % for an untested used machine (estimate).
CONTINGENCY = {"new": 0.10, "kit": 0.10, "crowd": 0.10, "used": 0.10, "used-untested": 0.20, "request": 0.10}


def add(*ts):
    return tuple(sum(x) for x in zip(*ts))


def scale(t, k):
    return tuple(x * k for x in t)


def holidays_in(days):
    end = ORDER_DAY + dt.timedelta(days=days)
    return sum(1 for h in HOLIDAYS if ORDER_DAY < h <= end)


def weeks_no_holidays(days):
    return (days - holidays_in(days)) / 7.0


# ---------------------------------------------------------------- safety
def own_screen(r):
    """This run's screen, row by row, until the safety run's gate.py lands. Returns (pass, notes)."""
    notes, ok = [], True
    if r["kind"] in ("kit", "crowd"):
        notes.append("laser: no enclosure class, interlocks or FDA report published")
        notes.append("gas: no inert gas or O2 level published")
        ok = False
    else:
        c1 = r.get("class1")
        notes.append("laser: enclosed, interlocked commercial build chamber" +
                     (" (Class 1 per the maker)" if c1 == "yes" else " (class not stated: confirm)"))
        if r["location"] != "US":
            notes.append("import: FDA 2877 declaration and the maker's 21 CFR 1040.10 report needed at entry")
        o2 = r.get("o2_ppm")
        notes.append("gas: machine O2 sensor and gas control" + (f" (spec {o2} ppm)" if o2 else " (spec not published)") +
                     "; room O2 monitor S4")
    notes.append("powder: IFC 2024 §319.3 permit, DHA, SOPs, Class D extinguisher S3; Al needs a wet or passivated filter")
    notes.append("electrical: no UL 2011 listing found, so a field evaluation (IFC §319.3.2), costed")
    if isinstance(r.get("tested"), str) and r["tested"].startswith("no"):
        notes.append("untested: interlocks and O2 control checked at recommissioning before any lasing")
    return ("yes" if ok else "no"), "; ".join(notes)


def gate(r, metrics):
    """Use the safety run's gate.py if it has landed on this branch; else this run's screen."""
    if GATE_PATH.exists():
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("gate", GATE_PATH)
            g = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(g)
            if hasattr(g, "check_commercial"):
                res = g.check_commercial(r, metrics)
                return res["pass"], res["notes"]
        except Exception as e:  # pragma: no cover - fall back, but say so
            p, n = own_screen(r)
            return p, n + f" (gate.py failed: {e})"
    return own_screen(r)


# ---------------------------------------------------------------- one option
def evaluate(r, mode="air"):
    kind = r["kind"]
    loc = r["location"]
    foreign = loc != "US"
    fx = FX[r["cur"]]
    basis = r["price_basis"]
    if basis == "request":
        machine = tuple(x * fx for x in r["price_band"])
    else:
        machine = tuple(r["price"] * fx * k for k in NEGOTIATE[basis])
    acc = (0, 0, 0)
    if r["id"] == "U-MLAB100R-CZ":        # the listing's sieve and isolation transformer (EUR 1,000 each)
        acc = (2000 * fx,) * 3
    if r["id"] == "N-MPRINT":             # MPURE powder station: MPUREpro $39,000 (Nov 2025 press); a smaller one may do
        acc = (0, 20000, 39000)
    imp = (0, 0, 0)
    if foreign or (r["origin"] == "CN" and kind == "crowd"):
        rate = IMPORT_RATE["CN" if r["origin"] == "CN" else "EU"]
        if kind == "crowd":                # a pledge may ship duty paid; the low end assumes it does
            rate = (0.0,) + tuple(rate[1:])
        duty = tuple(m * k for m, k in zip(machine, rate))
        mpf = tuple(min(max(m * MPF[0], MPF[1]), MPF[2]) for m in machine)
        hmf = tuple(m * HMF for m in machine) if mode == "ocean" else (0, 0, 0)
        imp = add(duty, mpf, hmf, BROKER)
    fr = freight(loc, r["weight_kg"], mode)
    if r["id"] == "U-EOSM100-NL":         # the refurbisher includes transport and installation (to where, unknown)
        fr = scale(fr, 0.5)
    rig = rigging(r["weight_kg"])
    el_cost, el_days, el_what = ELECTRICAL[r["supply_class"]]
    tested = r.get("tested")
    inst_cost, inst_days, hours = install(kind, basis, tested)
    sw = software(kind)
    fe_cost, fe_days = FIELD_EVAL
    cons = consumables(r["bx"], r["by"], r["bz"], r["shape"])
    goods = add(machine, acc, sw, ROOM_SAFETY, cons)
    tax = scale(goods, TAX)
    # The total is on fast-track/lean/'s basis: bought items, freight, tax, contingency and BYU labor, plus the
    # electrical work this machine needs beyond the existing 120 V circuit FT-1 assumes. The IFC §319.3.2 field
    # evaluation and the approvals apply to FT-1 as well and sit outside the total, as in lean/.
    subtotal = add(machine, acc, imp, fr, rig, el_cost, inst_cost, sw, ROOM_SAFETY, cons, tax)
    if kind == "used" and isinstance(tested, str) and tested.startswith("no"):
        ck = CONTINGENCY["used-untested"]
    elif basis == "request":
        ck = CONTINGENCY["request"]
    else:
        ck = CONTINGENCY.get(kind, 0.15)
    cont = scale(subtotal, ck)
    labor = scale(hours, LABOR_RATE)
    total = add(subtotal, cont, labor)

    # ---- time, calendar days from the order
    po = PO_DAYS["foreign" if foreign else ("US-new" if kind in ("new", "kit", "crowd") else "US-used")]
    if kind == "crowd":
        po = (1, 3, 7)                     # a card pledge
    if kind in ("new", "kit", "crowd"):
        lw = r.get("lead_weeks")
        seller = (lw[0] * 7, (lw[0] + lw[1]) * 3.5, lw[1] * 7 + 14) if lw else (7, 28, 70)
    else:
        seller = SELLER_DAYS["request" if basis == "request" else "used"]
    transit = TRANSIT_DAYS["US"] if not foreign else TRANSIT_DAYS[mode]
    in_hand = add(po, seller, transit, DELIVERY_DAYS)
    ready = tuple(max(a, b) + c for a, b, c in zip(in_hand, el_days, inst_days))
    gated = tuple(max(a, b) for a, b in zip(ready, APPROVALS_DAYS))
    first = add(gated, FIRST_BUILD_DAYS)                 # approvals in parallel, as fast-track/ assumes
    first_fe = add(gated, fe_days, FIRST_BUILD_DAYS)     # if the AHJ wants a field evaluation first (FT-1 too)
    bb = bars(r["shape"], r["bx"], r["by"], r["bz"])
    return dict(machine=machine, acc=acc, imp=imp, freight=fr, rigging=rig, electrical=el_cost, el_what=el_what,
                install=inst_cost, software=sw, field_eval=fe_cost, room_safety=ROOM_SAFETY, consumables=cons,
                tax=tax, contingency=cont, cont_k=ck, labor=labor, hours=hours, total=total, po=po, seller=seller,
                transit=transit, in_hand=in_hand, el_days=el_days, ready=ready, first=first, first_fe=first_fe, bars=bb,
                mode=mode, fe_days=fe_days)


def fmt_dims(r):
    if r["shape"] == "round":
        return f"Ø{r['bx']:g} x {r['bz']:g} mm"
    return f"{r['bx']:g} x {r['by']:g} x {r['bz']:g} mm"


def option_rows():
    rows, details = [], []
    for r in LISTINGS:
        if r["kind"] == "sold":
            continue
        kg = r["weight_kg"] or 600
        if r["location"] == "US":
            modes = ["air"]                       # domestic; the mode is unused
        elif r["kind"] == "used" and kg <= 1000:
            modes = ["air", "ocean"]
        else:
            modes = ["air"] if kg <= 800 else ["ocean"]
        for mode in modes:
            e = evaluate(r, mode)
            oid = r["id"] + ("" if len(modes) == 1 else f"-{mode}")
            b = e["bars"]
            e8 = ("flat" if b["flat_blank"] or b["flat_net"] else ("upright" if b["upright_net"] else
                  (f"tilted {b['tilt_deg']} deg only" if b["tilt_deg"] is not None else "no")))
            metrics = {
                "laser_power": f"{r['laser_n']} x {r['laser_w']} W",
                "spot": f"{r['spot_um']} um" if r.get("spot_um") else "not published",
                "build_volume": fmt_dims(r),
                "o2_spec": f"{r['o2_ppm']} ppm" if r.get("o2_ppm") else "not published",
                "gas": r.get("gas") or "not published",
                "supply": r.get("supply") or "not published",
                "bars_per_build": b["flat_blank"],
                "bars_per_build_note": "FT-1T3's 104 x 13 x 11 mm blank, flat; 3 mm gaps, 2 mm edge margin",
                "bars_flat_near_net": b["flat_net"],
                "bars_upright": b["upright_net"],
                "e8_subsize": e8,
                "time_to_first_print_days": {"low": round(e["first"][0]), "exp": round(e["first"][1]),
                                             "high": round(e["first"][2])},
                "time_to_first_print_weeks_no_holidays": {k: round(weeks_no_holidays(v), 1) for k, v in
                                                         zip(("low", "exp", "high"), e["first"])},
                "time_to_first_print_with_field_eval_weeks": {k: round(weeks_no_holidays(v), 1) for k, v in
                                                              zip(("low", "exp", "high"), e["first_fe"])},
                "field_eval_usd_outside_total": {"low": e["field_eval"][0], "exp": e["field_eval"][1],
                                                 "high": e["field_eval"][2]},
                "facility_electrical_usd_in_total": {"low": e["electrical"][0], "exp": e["electrical"][1],
                                                     "high": e["electrical"][2]},
                "machine_in_hand_days_exp": round(e["in_hand"][1]),
                "facility_power": e["el_what"],
                "weight": f"{r['weight_kg']} kg" if r.get("weight_kg") else "not published",
                "ul2011_listing": r.get("ul2011"),
                "freight_mode": mode if r["location"] != "US" else "domestic",
            }
            sp, sn = gate(r, metrics)
            note = r["notes"]
            note += (f" All-in (lean/ basis) includes Facilities electrical ${e['electrical'][1]:,.0f} expected, "
                     f"contingency {e['cont_k']:.0%}, BYU labor {e['hours'][1]} h at ${LABOR_RATE:.0f}/h and Provo tax "
                     f"{TAX:.2%} on goods; it leaves out a field evaluation (${e['field_eval'][1]:,.0f} expected, "
                     f"IFC 2024 §319.3.2), which FT-1 needs too.")
            if r["location"] != "US":
                note += f" Import {mode} freight, duty and fees ${e['imp'][1] + e['freight'][1]:,.0f} expected."
            status = r["status"]
            rows.append(dict(
                option_id=oid, area="commercial",
                description=f"{r['kind']} {r['make']} {r['model']}, {r['location']}" +
                            (f", {r['year']}" if r.get("year") and r["kind"] == "used" else ""),
                vendor=r["seller"], part_numbers=r["model"], qty=1,
                cost_low_usd=round(e["total"][0]), cost_exp_usd=round(e["total"][1]), cost_high_usd=round(e["total"][2]),
                lead_days_low=round(e["in_hand"][0]), lead_days_exp=round(e["in_hand"][1]),
                lead_days_high=round(e["in_hand"][2]),
                byu_hours=e["hours"][1], safety_pass=sp, safety_notes=sn,
                function_metrics=json.dumps(metrics, ensure_ascii=False), status=status,
                source_url=" ".join(r["src"]), read_utc=r["read"], notes=note))
            details.append((oid, r, e))
    return rows, details


FIELDS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
          "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
          "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]


def r500(x):
    return f"${int(round(x / 500.0) * 500):,}"


def write(rows, details):
    rows.sort(key=lambda x: x["cost_exp_usd"])
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    lines = ["option_id,line,low,exp,high"]
    for oid, r, e in details:
        for k in ("machine", "acc", "imp", "freight", "rigging", "electrical", "install", "software", "field_eval",
                  "room_safety", "consumables", "tax", "contingency", "labor", "total", "po", "seller", "transit",
                  "in_hand", "el_days", "ready", "first", "fe_days", "first_fe"):
            v = e[k]
            lines.append(f"{oid},{k},{v[0]:.0f},{v[1]:.0f},{v[2]:.0f}")
    (OUT / "breakdown.csv").write_text("\n".join(lines) + "\n")

    # summary table, sorted by expected all-in
    by = {oid: (r, e) for oid, r, e in details}
    md = ["| Option | Machine | Laser | Build | E8 bars a build (blank / near-net / upright) | Power in CB 154 | "
          "All-in, low / exp / high | Machine in hand | First print (weeks, no holidays) | Safety |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        r, e = by[row["option_id"]]
        b = e["bars"]
        e8 = f"{b['flat_blank']} / {b['flat_net']} / {b['upright_net']}"
        if not (b["flat_blank"] or b["flat_net"] or b["upright_net"]):
            e8 += f" (tilted {b['tilt_deg']}°)" if b["tilt_deg"] is not None else ""
        wk = [weeks_no_holidays(x) for x in e["first"]]
        md.append(f"| `{row['option_id']}` | {r['make']} {r['model']} ({r['location']}) | {r['laser_n']} x {r['laser_w']} W | "
                  f"{fmt_dims(r)} | {e8} | {r['supply_class']} | {r500(e['total'][0])} / {r500(e['total'][1])} / "
                  f"{r500(e['total'][2])} | {e['in_hand'][1]:.0f} d | {wk[0]:.1f} / {wk[1]:.1f} / {wk[2]:.1f} | "
                  f"{row['safety_pass']} |")
    (OUT / "summary.md").write_text("\n".join(md) + "\n")
    return rows


def plot(rows, details):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib missing: no plot")
        return
    by = {oid: (r, e) for oid, r, e in details}
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    colors = {"new": "#2b6cb0", "used": "#c05621", "kit": "#6b46c1", "crowd": "#2f855a"}
    for row in rows:
        r, e = by[row["option_id"]]
        x = [weeks_no_holidays(v) for v in e["first"]]
        y = [v / 1000 for v in e["total"]]
        c = colors.get(r["kind"], "#555")
        ax.plot([x[0], x[2]], [y[1], y[1]], color=c, alpha=0.35, lw=2)
        ax.plot([x[1], x[1]], [y[0], y[2]], color=c, alpha=0.35, lw=2)
        mk = "o" if e["bars"]["flat_blank"] or e["bars"]["upright_net"] else "X"
        ax.scatter([x[1]], [y[1]], s=120, color=c, marker=mk, zorder=3,
                   edgecolor="k" if row["safety_pass"] == "yes" else "none")
        ax.annotate(row["option_id"], (x[1], y[1]), textcoords="offset points", xytext=(6, 6), fontsize=10)
    ax.axhline(35, color="k", ls="--", lw=1)
    ax.text(0.5, 36, "$35,000 threshold", fontsize=11)
    for wk, lab in ((3, "3-week goal"), (6, "6-week threshold")):
        ax.axvline(wk, color="k", ls=":", lw=1)
        ax.text(wk + 0.2, ax.get_ylim()[1] * 0.95 if False else 5, lab, fontsize=11, rotation=90)
    ax.set_xlabel("Time to first print from a Dec 14 order (weeks, holidays not counted); bars span low-high", fontsize=13)
    ax.set_ylabel("All-in cost (thousand USD); bars span low-high", fontsize=13)
    ax.set_title("Commercial, used and kit LPBF machines: expected point with low-high ranges. "
                 "Blue new, orange used, purple kit, green crowdfunded; o = makes E8 sub-size bars flat or upright, X = only tilted or not at all",
                 fontsize=13)
    ax.set_ylim(0, None)
    ax.set_xlim(0, None)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "front.png")


if __name__ == "__main__":
    rows, details = option_rows()
    rows = write(rows, details)
    plot(rows, details)
    print((OUT / "summary.md").read_text())
