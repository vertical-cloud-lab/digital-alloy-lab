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
import subprocess
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bars import bars  # noqa: E402
from checked import CHECKED  # noqa: E402
from listings import ALUMINUM, LISTINGS, SELLER_RECORD, SERVICE  # noqa: E402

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
# Lab-side safety items that the safety gate's bought_machine() template assumes the lab supplies (its baseline():
# a room O2 monitor with a horn/strobe at the entry and a relay that closes the supply, one cylinder on a strapped
# stand, a Class D extinguisher, OD 7 eyewear for service, Class 4 signs). Priced as the safety run's options.csv
# (claude/pareto-safety-20261212 at f46957f, unchanged at e595a77, d415fcb, a9b124f, 89f30fa, 893b567, f95ce76, 0bae5d8 and c261bff; tax and shipping in): SAF-CLASSD, SAF-O2-ROOM, SAF-O2-STROBE,
# SAF-AR-STAND, SAF-EYEWEAR, SAF-SIGNS. Already taxed, so outside the tax line below.
LAB_SAFETY = (988.78 + 594.74 + 215.92 + 600.89 + 467.34 + 90.79,
              1018.78 + 594.74 + 219.92 + 640.89 + 467.34 + 92.79,
              1048.78 + 594.74 + 227.92 + 680.89 + 482.34 + 97.79)
# Argon regulator/flowmeter, McMaster 78595A5 $334 (fast-track/parts.csv G1, read 2026-12-11); taxed
GAS_HOOKUP = (334.00, 334.00, 334.00)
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
    if kg <= 60:                # a desktop kit: courier or air parcel, either mode
        return (400, 800, 1500)
    if mode == "air":           # crating, air to SLC, customs, inland
        if kg <= 250:
            return (2000, 3500, 6000)
        return (6000, 9000, 14000) if kg <= 800 else (9000, 13000, 20000)
    if kg <= 250:
        return (1500, 2500, 4000)                                       # ocean, LCL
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
    "120V-35A": ((1500, 3000, 5000), (14, 28, 56), "a new 120 V 35 A circuit, hardwired (no NEMA 35 A receptacle), with a lockable disconnect or a breaker that takes a lock"),
    "240V-1ph": ((500, 2500, 5500), (7, 28, 56), "1PA-3,5 if free (208 V), or a new two-pole circuit; a buck-boost "
                                                  "transformer if the machine wants 230 V"),
    "400V-3ph": ((12000, 20000, 35000), (42, 70, 120), "a 3-phase feed, transformer and panel; the atomizer's 30 kVA "
                                                       "transformer has ~8 kVA spare and no panel"),
}
# IFC 2024 §319.3.2 field evaluation (no compact machine has a UL 2011 listing) and the building-exhaust run:
# safety/options.csv SAF-FIELD-EVAL and SAF-EXHAUST-RUN (estimates). Both apply to FT-1 too and stay outside the
# total, as fast-track/lean/ leaves them out; their weeks come from the gate (approval_weeks).
FIELD_EVAL = ((2500, 6000, 20000), (14, 28, 84))   # SAF-FIELD-EVAL at e595a77, 97445c1, d415fcb, a9b124f, 89f30fa, 893b567, f95ce76, 0bae5d8 and c261bff (widened by the
# safety run's Edison query). The days are used only if the gate can't be read; the gate's own schedule has the field evaluation.
EXHAUST_RUN = (300, 800, 2000)
APPROVALS_DAYS = (7, 21, 42)    # lean basis only: LSO, permit and SOPs in parallel, no field evaluation (estimate)
PO_DAYS = {"US-new": (3, 7, 14), "US-used": (5, 10, 21), "foreign": (10, 15, 30)}   # BYU Purchasing (estimate)
SELLER_DAYS = {"used": (5, 10, 20), "request": (7, 14, 30)}       # crating and pickup for a used machine (estimate)
TRANSIT_DAYS = {"US": (3, 6, 10), "air": (7, 12, 20), "ocean": (30, 42, 60)}   # (estimate)
DELIVERY_DAYS = (1, 3, 7)          # dock to room, rigger scheduling
FIRST_BUILD_DAYS = (1, 3, 7)       # load powder, first build, remove the plate


def condition(r):
    """'untested' if the listing says it wasn't tested, 'unknown' if it says nothing, else 'working'."""
    t = str(r.get("tested") or "not stated").lower()
    if t.startswith("no (") or "not been tested" in t or "untested" in t:
        return "untested"
    if t.startswith("not stated"):
        return "unknown"
    return "working"


def install(kind, basis, tested):
    """Install and commissioning: cost, days after delivery and power, BYU hours (estimate)."""
    if kind == "kit":
        return (0, 0, 0), (10, 20, 40), (60, 120, 200)
    if kind == "crowd":       # arrives built, with no installer and little support
        return (0, 0, 1000), (3, 7, 21), (40, 80, 150)
    if kind == "new":
        return (0, 2500, 8000), (3, 7, 14), (30, 50, 80)
    cost = (5000, 10000, 18000)              # an OEM or independent service visit to recommission it
    days = (10, 21, 42)                      # waiting for that visit
    hours = (60, 100, 160)
    if tested == "untested":                 # parts and a second visit if it doesn't come up
        cost = (cost[0], cost[1] + 6000, cost[2] + 25000)
        days = (days[0], days[1] + 14, days[2] + 60)
        hours = (80, 150, 250)
    elif tested == "unknown":                # the listing doesn't say: half that allowance
        cost = (cost[0], cost[1] + 3000, cost[2] + 15000)
        days = (days[0], days[1] + 7, days[2] + 40)
        hours = (70, 125, 200)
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


# Contingency on everything but labor: 10 % as fast-track/lean/ uses, 20 % for a used machine sold untested and 15 %
# for one whose listing doesn't say (estimate).
CONTINGENCY = {"new": 0.10, "kit": 0.10, "crowd": 0.10, "used": 0.10, "used-untested": 0.20, "used-unknown": 0.15,
               "request": 0.10}


def add(*ts):
    return tuple(sum(x) for x in zip(*ts))


def scale(t, k):
    return tuple(x * k for x in t)


def holidays_in(days):
    end = ORDER_DAY + dt.timedelta(days=days)
    return sum(1 for h in HOLIDAYS if ORDER_DAY < h <= end)


def weeks_no_holidays(days):
    return (days - holidays_in(days)) / 7.0


def days_for_weeks(wk):
    """Calendar days from the order that hold wk weeks of working time (holidays not counted): the inverse of
    weeks_no_holidays."""
    days = round(wk * 7)
    while days - holidays_in(days) < round(wk * 7):
        days += 1
    return days


def date_after(days):
    return (ORDER_DAY + dt.timedelta(days=round(days))).isoformat()


def workdays(days):
    """Working days (Mon-Fri, holidays not counted) in the first `days` calendar days after the order."""
    n, d = 0, ORDER_DAY
    for _ in range(int(round(days))):
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n += 1
    return n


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
    if r["kind"] == "used" and condition(r) != "working":
        notes.append("not shown working: interlocks and O2 control checked at recommissioning before any lasing")
    return ("yes" if ok else "no"), "; ".join(notes)


SAFETY_BRANCH = "claude/pareto-safety-20261212"
SAFETY_PIN = "c261bff3cd39ac2ed18c2c1697808de7d339b417"   # gate 1.15 (its last gate.py change; 12:07)


def load_gate():
    """The safety run's gate.py: ../safety/gate.py once the branches are merged, else the safety branch's file at
    SAFETY_PIN (read with git show, so `git fetch origin claude/pareto-safety-20261212` first). (module, where) or
    (None, why)."""
    if GATE_PATH.exists():
        src, where = GATE_PATH.read_text(), "desktop-lpbf/pareto/safety/gate.py"
    else:
        try:
            src = subprocess.run(["git", "show", f"{SAFETY_PIN}:desktop-lpbf/pareto/safety/gate.py"], cwd=HERE,
                                 capture_output=True, text=True, check=True).stdout
            where = f"{SAFETY_BRANCH} at {SAFETY_PIN[:7]}"
        except (OSError, subprocess.CalledProcessError):
            return None, "gate.py not found (fetch the safety branch)"
    mod = types.ModuleType("gate")
    mod.__file__ = "gate.py"
    sys.modules["gate"] = mod          # dataclasses look the module up while the file runs
    exec(compile(src, "gate.py", "exec"), mod.__dict__)
    return mod, where


GATE, GATE_WHERE = load_gate()

# Continuous current each machine draws, where its data sheet or listing gives it; else a default per supply class
# (estimate). Used only for the gate's circuit check (ELE-01: continuous load <= 80 % of the breaker).
AMPS_DOC = {"N-XM200G": 12.5,          # 1.5 kW at 120 V (2.0 kW peak)
            "N-EOSM100R": 8.0, "U-EOSM100D-BA": 8.0, "U-EOSM100-NL": 8.0, "U-MLAB100R-CZ": 7.0,
            "U-MLAB200R-US": 6.5,      # 1.5 kW at 230 V
            "U-TP1000-RO": 7.0, "N-XBUILD1000": 7.0, "N-MYSINT100": 7.4, "N-ZRAPID-ISLM160": 12.0,
            "U-DMPD100-US": 13.0,      # 2.7 kVA at 208 V
            "U-ORLAS-DE": 10.0, "N-MPRINT": 9.5, "U-SLM125HL-DE": 25.6,
            "N-AO-A30": 15.0}         # about 1.8 kW peak at 120 V (data sheet), taken as continuous
AMPS_DEFAULT = {"120V-15A": 8.0, "120V-20A": 12.0, "120V-35A": 28.0, "240V-1ph": 10.0, "400V-3ph": 25.6}


def gate_circuits(r):
    """The CB 154 circuit each supply class lands on (day0/cb154-facility.md), in the gate's schema."""
    sc = r["supply_class"]
    amps = AMPS_DOC.get(r["id"], AMPS_DEFAULT[sc])
    if sc in ("120V-15A", "120V-20A"):
        return [{"id": "1PA-12", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [amps],
                 "assigned_to": "Mastrex MX120 (planned)", "confirmed_free": "pending"}]
    if sc == "120V-35A":     # Mastrex: 120 V on a 35 A dedicated circuit; no NEMA 35 A receptacle, so hardwired
        return [{"id": "new 120 V 35 A circuit, hardwired", "volts": 120, "breaker_a": 35, "receptacle_a": None,
                 "hardwired": True, "loads_a": [amps], "assigned_to": None, "new": True}]
    if sc == "240V-1ph":     # 1PA-3,5: two-pole, 208 V and a 20 A breaker assumed (not on sheet E1.0)
        return [{"id": "1PA-3,5 (two-pole, 208 V and 20 A assumed)", "volts": 208, "breaker_a": 20, "receptacle_a": 20,
                 "loads_a": [amps], "assigned_to": "atomizer heat exchanger (Type F; may be unused)",
                 "confirmed_free": "pending"}]
    return [{"id": "new 400 V 3-phase feed, transformer and panel", "volts": 400, "breaker_a": 32, "receptacle_a": 32,
             "loads_a": [amps], "assigned_to": None, "new": True}]


def gate_check(r, prebooked=False):
    """Run the safety gate twice: as documented (what the maker or listing says), and as it would be if the seller
    supplies the laser-safety documents we ask for. Returns (strict, documented, design) or None without gate.py."""
    if GATE is None:
        return None
    kitlike = r["kind"] in ("kit", "crowd")
    common = dict(power_w=float(r["laser_w"] * r["laser_n"]), listed_ul2011=False, circuits=gate_circuits(r),
                  build_hours=4.0, field_eval_prebooked=prebooked)
    lpm = {"N-ZRAPID-ISLM160": 3.0, "K-SCRAP1": 2.4}.get(r["id"])
    if lpm:
        common["argon_lpm"] = lpm
    name = f"{r['make']} {r['model']} ({r['id']})"
    cert = str(r.get("class1", "")).startswith("yes")
    # The template's default credits a commercial machine's own chamber O2 sensor; a kit or crowdfunded machine gets
    # credit only if an O2 figure is published.
    o2 = bool(r.get("o2_ppm")) or not kitlike
    strict_d = GATE.bought_machine(name, class1_certified=True if cert else None, chamber_o2_trace=o2, **common)
    doc_d = GATE.bought_machine(name + ", if documented", class1_certified=True, chamber_o2_trace=True, **common)
    if any(c.get("hardwired") for c in common["circuits"]):
        # Gate 1.9 (ELE-05): a hardwired machine has no plug to pull, so it needs a lockable disconnect. A breaker that
        # takes a lock counts (OSHA 1910.147(b)); the 35 A circuit's estimate (FACILITY["120V-35A"]) includes it.
        for d in (strict_d, doc_d):
            d["electrical"]["isolation"] = "lockable_disconnect"
    return GATE.check(strict_d), GATE.check(doc_d), strict_d


def gate_summary(res):
    why = []
    for area in GATE.AREAS:
        for f in res["areas"][area]["failed"]:
            why.append(f"{f['rule']}: {f['why']}")
    return why


# ---------------------------------------------------------------- one option
def evaluate(r, mode="air", prebooked=False):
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
    if r["id"] == "U-MLAB100R-CZ":        # the listing's sieve and isolation transformer (€1,000 each)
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
    tested = condition(r)
    inst_cost, inst_days, hours = install(kind, basis, tested)
    sw = software(kind)
    fe_cost, fe_days = FIELD_EVAL
    cons = consumables(r["bx"], r["by"], r["bz"], r["shape"])
    goods = add(machine, acc, sw, GAS_HOOKUP, cons)
    tax = scale(goods, TAX)
    # The total is on fast-track/lean/'s basis: bought items, freight, tax, contingency and BYU labor, plus the
    # electrical work this machine needs beyond the existing 120 V circuit FT-1 assumes. The IFC §319.3.2 field
    # evaluation and the approvals apply to FT-1 as well and sit outside the total, as in lean/.
    subtotal = add(machine, acc, imp, fr, rig, el_cost, inst_cost, sw, GAS_HOOKUP, LAB_SAFETY, cons, tax)
    if kind == "used" and tested in ("untested", "unknown"):
        ck = CONTINGENCY["used-" + tested]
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
    first_lean = add(gated, FIRST_BUILD_DAYS)            # lean basis: approvals in parallel, no field evaluation
    # Gate basis (the headline): max(machine installed, the gate's parallel approvals) + the gate's after-installation
    # steps (field evaluation, then the listed inspection or the Class 1 measurement) + the first build. In weeks with
    # holidays not counted. Uses the gate run with the seller's documents: a machine that fails as documented is off
    # the front whatever its time.
    g = gate_check(r, prebooked)
    if g is not None:
        aw = g[1]["approval_weeks"]
        ready_wk = [weeks_no_holidays(x) for x in ready]
        first_wk = [max(ready_wk[i], aw["parallel"][i]) + aw["after_assembly"][i] + FIRST_BUILD_DAYS[i] / 7.0
                    for i in range(3)]
    else:
        aw = None
        first_wk = [weeks_no_holidays(x) + fe_days[i] / 7.0 for i, x in enumerate(first_lean)]
    first = tuple(days_for_weeks(w) for w in first_wk)
    bb = bars(r["shape"], r["bx"], r["by"], r["bz"])
    return dict(machine=machine, acc=acc, imp=imp, freight=fr, rigging=rig, electrical=el_cost, el_what=el_what,
                install=inst_cost, software=sw, field_eval=fe_cost, lab_safety=LAB_SAFETY, gas_hookup=GAS_HOOKUP, consumables=cons,
                tax=tax, contingency=cont, cont_k=ck, labor=labor, hours=hours, total=total, po=po, seller=seller,
                transit=transit, in_hand=in_hand, el_days=el_days, ready=ready, first=first, first_wk=first_wk,
                first_lean=first_lean, gate=g, approval_weeks=aw, bars=bb, mode=mode, fe_days=fe_days,
                exhaust=EXHAUST_RUN)


def fmt_dims(r):
    if r["shape"] == "round":
        return f"Ø{r['bx']:g} x {r['bz']:g} mm"
    return f"{r['bx']:g} x {r['by']:g} x {r['bz']:g} mm"


# CB 154 (day0/cb154-facility.md): the door's width and the floor's rating are not on record; the atomizer (about
# 300 kg on four feet) is the heaviest thing known to be in the room. A 36 x 80 in. door is this run's assumption.
DOOR_W_MM, DOOR_H_MM = 36 * 25.4, 80 * 25.4


def facility_fit(r):
    """Power, door, floor, argon and exhaust for one machine in CB 154 (screening; measure the door and ask Facilities
    for the floor rating before any order)."""
    out = {"power": {"120V-15A": "120 V, on 1PA-12 (NEMA 5-20) if the MX120 isn't coming",
                     "120V-20A": "120 V 20 A, on 1PA-12 if the MX120 isn't coming",
                     "120V-35A": "a new 120 V 35 A hardwired circuit (Facilities)",
                     "240V-1ph": "1PA-3,5 (two-pole, probably 208 V) if unused, else a new two-pole circuit",
                     "400V-3ph": "no 400 V panel: a 3-phase feed, transformer and panel"}[r["supply_class"]]}
    dims, kg = r.get("dims_mm"), r.get("weight_kg")
    if dims and dims[0] and dims[1]:
        w, d, h = dims
        narrow = min(w, d)
        out["door"] = (f"{narrow:.0f} mm narrowest side: fits a 36 in. door" if narrow <= DOOR_W_MM - 25 else
                       f"{narrow:.0f} mm narrowest side: wider than a 36 in. door (measure CB 154's door)")
        out["height"] = ("not published" if not h else f"{h:.0f} mm: under an 80 in. door frame" if h <= DOOR_H_MM - 25
                         else f"{h:.0f} mm: taller than an 80 in. door frame; tilt it in or remove parts (ask the rigger)")
    else:
        out["door"] = "dimensions not published"
    if kg:
        out["floor"] = (f"{kg} kg: no heavier than the atomizer" if kg <= 300 else
                        f"{kg} kg: heavier than the atomizer (300 kg); ask Facilities for the floor rating" if kg <= 800
                        else f"{kg} kg: well over the atomizer; floor check and a rigger with skates")
    else:
        out["floor"] = "weight not published"
    out["argon"] = ("CB 154's argon (8 bar, the atomizer's supply) or a cylinder on the strapped stand"
                    if "Ar" in str(r.get("gas") or "Ar") else "nitrogen only: a cylinder or generator")
    out["exhaust"] = "the machine's own filter; duct its gas outlet to the building exhaust nearby (gate GAS-03)"
    return out


ASK = ("the maker's Class 1 certification at this laser power (21 CFR 1040.10 report or CDRH accession number, or "
       "an IEC 60825-1 report), the interlock circuit's PL (ISO 13849-1, d or better), the viewing window's OD at "
       "1064-1070 nm")
CIRCUIT_KEY = {"120V-15A": "120V20", "120V-20A": "120V20", "120V-35A": "120V35", "240V-1ph": "208", "400V-3ph": "400V3"}


def safety_fields(r, e):
    """safety_pass, safety_notes and the safety_gate metrics, from the gate (or this run's screen without it)."""
    g = e["gate"]
    if g is None:
        sp, sn = own_screen(r)
        return sp, sn + " (safety gate not available: this run's own screen)", {"source": GATE_WHERE}
    strict, doc, _ = g
    why = gate_summary(strict)
    kitlike = r["kind"] in ("kit", "crowd")
    parts = [f"Safety gate {GATE.GATE_VERSION} ({GATE_WHERE}), as documented: " +
             ("passes." if strict["pass"] else "fails " + "; ".join(why) + ".")]
    if str(r.get("class1", "")).startswith("yes"):
        # the optimizer's siblings.py reads this exact phrase as class1_certified=True
        parts.append(f"Class 1 per the maker: {r['class1'][3:].strip(' ()')}.")
    if not strict["pass"]:
        parts.append("Passes if the seller documents " + ASK + ("" if not kitlike else
                     ", and a ppm-range chamber O2 sensor that stops the laser") + "." if doc["pass"] else
                     "Still fails with the documents: " + "; ".join(gate_summary(doc)) + ".")
    needs = [n["key"] for n in doc["needs"]]
    parts.append("Needs: " + ", ".join(needs) + f" (approvals in parallel {doc['approval_weeks']['parallel'][1]} weeks "
                 f"expected; after installation {doc['approval_weeks']['after_assembly'][1]} weeks).")
    parts.append("No UL 2011 listing found, so the IFC 2024 §319.3.2 field evaluation applies, at the final site.")
    if r["location"] != "US":
        parts.append("Import: FDA Form 2877 and the maker's laser-product report at entry.")
    if r["kind"] == "used" and condition(r) != "working":
        parts.append(("Sold untested" if condition(r) == "untested" else "Condition not stated") +
                     ": interlocks and O2 control proven at recommissioning before any lasing.")
    gm = {"version": GATE.GATE_VERSION, "source": GATE_WHERE, "pass": strict["pass"],
          "failed_rules": strict["failed_rules"], "pass_if_documented": doc["pass"],
          "failed_if_documented": doc["failed_rules"], "needs": needs,
          "approval_weeks_parallel": doc["approval_weeks"]["parallel"],
          "after_installation_weeks": doc["approval_weeks"]["after_assembly"]}
    return ("yes" if strict["pass"] else "no"), " ".join(parts), gm


def front_level(r, e, gm):
    """The fields the optimizer's space.COMMERCIAL levels use (claude/pareto-optimizer-20261212, front/space.py), so
    this row can become a `family` level as it is. Money in USD before its own site parts, tax, contingency and labor;
    durations in working days."""
    b = e["bars"]
    coupon = "e8_subsize" if (b["flat_blank"] or b["flat_net"] or b["upright_net"]) else "mini_bars"
    untaxed = add(e["imp"], e["freight"], e["rigging"], e["install"])
    goods = add(e["machine"], e["acc"], e["software"])
    return {"label": f"{r['make']} {r['model']} ({fmt_dims(r)}, {r['laser_n']} x {r['laser_w']} W, {r['supply_class']})",
            "usd": [round(goods[0]), round(goods[2])], "freight": [round(untaxed[0]), round(untaxed[2])],
            "freight_includes": "freight, import duty and fees, rigging, the install or recommissioning visit",
            "lead_wd": [workdays(e["in_hand"][0]), workdays(e["in_hand"][2])],
            "install_wd": [round(e["ready"][0] - max(e["in_hand"][0], e["el_days"][0])) * 5 // 7,
                           round(e["ready"][2] - max(e["in_hand"][2], e["el_days"][2])) * 5 // 7],
            "circuit": CIRCUIT_KEY[r["supply_class"]], "coupon": coupon,
            "coupon_text": (f"{b['flat_blank']} FT-1T3 blanks flat, {b['flat_net']} near-net flat, {b['upright_net']} "
                            "upright" if coupon == "e8_subsize" else
                            "a 100 mm sub-size E8 bar fits only tilted or not at all: smaller bars"),
            "status": r["status"], "source": " ".join(r["src"]),
            "safety_strict": gm.get("pass"), "safety_if_documented": gm.get("pass_if_documented"),
            "cond": [] if gm.get("pass") else ["seller documents " + ASK]}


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
                "time_to_first_print_weeks": {k: round(v, 1) for k, v in zip(("low", "exp", "high"), e["first_wk"])},
                "time_to_first_print_basis": ("time_to_first_print_weeks: the safety gate's basis, max(installed, "
                                              "parallel approvals) + field evaluation and inspection after installation "
                                              "+ first build. time_to_first_print_weeks_no_holidays: the first pass's "
                                              "basis, approvals 1/3/6 weeks in parallel and no field evaluation, kept "
                                              "under its first name because the optimizer's siblings.py reads it and "
                                              "adds the gate's tracks itself. Both in weeks, holidays not counted"),
                "time_to_first_print_days": {k: v for k, v in zip(("low", "exp", "high"), e["first"])},
                "first_print_date": {k: date_after(v) for k, v in zip(("low", "exp", "high"), e["first"])},
                "time_to_first_print_weeks_no_holidays": {k: round(weeks_no_holidays(v), 1) for k, v in
                                                          zip(("low", "exp", "high"), e["first_lean"])},
                "field_eval_usd_outside_total": dict(zip(("low", "exp", "high"), e["field_eval"])),
                "exhaust_run_usd_outside_total": dict(zip(("low", "exp", "high"), e["exhaust"])),
                "facility_electrical_usd_in_total": dict(zip(("low", "exp", "high"), e["electrical"])),
                "machine_in_hand_days_exp": round(e["in_hand"][1]),
                "facility_power": e["el_what"],
                "weight": f"{r['weight_kg']} kg" if r.get("weight_kg") else "not published",
                "ul2011_listing": r.get("ul2011"),
                "class1": r.get("class1"),
                "freight_mode": mode if r["location"] != "US" else "domestic",
                "cb154_fit": facility_fit(r),
                "aluminum": dict(zip(("level", "evidence", "source"), ALUMINUM[r["id"]])),
            }
            if r["id"] in SERVICE:
                rec = SELLER_RECORD[r["id"]]
                metrics["seller_service"] = dict(SERVICE[r["id"]], condition=r.get("tested"), year=r.get("year"),
                                                 hours=r.get("hours"), record=rec[0], record_source=rec[1],
                                                 record_read_utc=rec[2])
            sp, sn, gm = safety_fields(r, e)
            metrics["safety_gate"] = gm
            metrics["front_level"] = front_level(r, e, gm)
            note = r["notes"]
            note += (f" All-in (lean/ basis) includes Facilities electrical ${e['electrical'][1]:,.0f} expected, "
                     f"contingency {e['cont_k']:.0%}, BYU labor {e['hours'][1]} h at ${LABOR_RATE:.0f}/h, Provo tax "
                     f"{TAX:.2%} on goods and the lab-side safety items the gate assumes; it leaves out the field "
                     f"evaluation (${e['field_eval'][1]:,.0f} expected, IFC 2024 §319.3.2) and the exhaust run, which "
                     "FT-1 needs too.")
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
    rows.append(donor_row())
    return rows, details


LEAN_BOUGHT = (24900, 28500, 32000)   # fast-track/lean/README.md: lean FT-1's bought parts at listing prices
LEAN_FIRST_MADE = "2027-01-04"          # lean/README.md: the earliest made parts (MK-10a, MK-10c) land Jan 4-5


def donor_row():
    """Partial buy: the untested Mlab 200R (Baltimore) stripped for its chamber, recoater, build module, gas loop,
    scan head and 200 W laser to go into FT-1. Costed on the same basis as the machines."""
    r = next(x for x in LISTINGS if x["id"] == "U-MLAB200R-US")
    e = evaluate(r)
    strip_h = (40, 80, 120)                      # BYU hours to strip, label and store the parts (estimate)
    goods = e["machine"]
    sub = add(goods, e["freight"], e["rigging"], scale(goods, TAX))
    total = add(sub, scale(sub, 0.10), scale(strip_h, LABOR_RATE))
    metrics = {
        "replaces_in_ft1": "chamber, recoater, build module, gas loop, scan head and laser, if they fit FT-1 or FT-1 is "
                           "redrawn around them",
        "lean_ft1_bought_parts_usd": dict(zip(("low", "exp", "high"), LEAN_BOUGHT)),
        "donor_in_hand_days": dict(zip(("low", "exp", "high"), (round(x) for x in e["in_hand"]))),
        "ft1_earliest_made_parts": LEAN_FIRST_MADE,
        "shortens_ft1_build": "no: FT-1's schedule is set by made parts, the laser and approvals. Its scan head, lens "
                              "and scan card are already used parts on resale listings (parts.csv L3, L4, L5b), and a "
                              "used 120 V YLR-300-AC (parts.csv L1v2, about $4,300-4,800 delivered) is a far cheaper "
                              "used laser than a donor machine",
        "laser_power": "1 x 200 W (Mlab 200R)",
        "build_volume": fmt_dims(r),
    }
    return dict(
        option_id="P-DONOR-MLAB200R-US", area="commercial",
        description="partial buy: untested Concept Laser Mlab 200R (Baltimore MD) stripped for parts for FT-1",
        vendor=r["seller"], part_numbers=r["model"], qty=1,
        cost_low_usd=round(total[0]), cost_exp_usd=round(total[1]), cost_high_usd=round(total[2]),
        lead_days_low=round(e["in_hand"][0]), lead_days_exp=round(e["in_hand"][1]), lead_days_high=round(e["in_hand"][2]),
        byu_hours=strip_h[1], safety_pass="na",
        safety_notes="Parts into FT-1, so FT-1's own gate result applies; the donor's interlocks and Class 1 rating don't "
                     "carry over.",
        function_metrics=json.dumps(metrics, ensure_ascii=False), status="estimate",
        source_url=" ".join(r["src"] + ["../../fast-track/lean/README.md", "../../fast-track/parts.csv"]),
        read_utc=r["read"],
        notes="Dominated: the donor alone costs more than lean FT-1's whole bought-part list "
              f"(${LEAN_BOUGHT[1]:,} expected) and arrives later than FT-1's first made parts (Jan 4-5). Costs: price, "
              "freight, rigging, tax, 10 % contingency and 80 h of stripping at $30/h (estimate).")


FIELDS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
          "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
          "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]


def r500(x):
    return f"${int(round(x / 500.0) * 500):,}"


# FT-1 reference points, from the optimizer's run at 65c242a (claude/pareto-optimizer-20261212, run 2026-12-12 12:00
# UTC, its last, with gate 1.14 and the T3 gas BO's best case on its fine mesh; front/pareto.csv.gz, read with git
# show). Its 11:32 (a76ab84, gate 1.13), 11:03 (a7e5372) and 09:49 (d3ec915, gate 1.9) runs gave the same prices and
# weeks for both; its 09:19 run (6069ad8) the same weeks, and FT-1T3 at $55,742 / 72,782 / 104,349. Since a7e5372 its
# own bar pick is FT-1T3's twin with the g4b frame ($56,139 / 73,484 / 105,356, the same weeks, function 0.94 against
# 0.90); FT1_T3 keeps the g3, its pick at d3ec915. The optimizer evaluates every design
# with the field evaluation after assembly ("feafter", this folder's basis) and booked ahead ("fepre"), counting weeks
# from the same Dec 14 order with BYU's holidays left out. Both designs use FT-1's used 400 W laser (parts.csv L1) and
# circuit plan C (1PA-3,5 and 1PA-12).
OPT_SRC = "claude/pareto-optimizer-20261212 at 65c242a, front/pareto.csv.gz"
FT1_KNEE = {"id": "L1-box-d40-thor-slit15-g4b-byu_shop-ophir-d508-circC-feafter-c2", "what": "the optimizer's knee "
            "(Ø40 bed, first coupons; no E8 bars)", "usd": (49409, 64582, 94283), "weeks": (5.10, 8.22, 19.10),
            "weeks_prebooked": (3.60, 5.72, 13.84), "src": OPT_SRC}
FT1_T3 = {"id": "L1-box-d40_then_t3-mix_cheap-gasbo-thor-slit15-g3-byu_shop-ophir-d100-circC-feafter-c2",
          "what": "the optimizer's fastest design assembled at BYU that makes sub-size E8 bars (first bars)",
          "usd": (55872, 73024, 104704), "weeks": (5.36, 8.68, 19.75), "weeks_prebooked": (4.06, 6.18, 14.49),
          "src": OPT_SRC}


def more_less(x):
    """'$1,500 more' / '$1,500 less' / 'the same' at $500 rounding."""
    v = int(round(x / 500.0) * 500)
    return "the same cost" if v == 0 else (f"${abs(v):,} more" if v > 0 else f"${abs(v):,} less")


def whatif():
    """The closest bought machine (the MX120) under the assumptions that decide it, against FT-1T3 on the same basis.
    Writes out/whatif.md. Each line changes one thing from the base case unless it says otherwise."""
    if GATE is None:
        return None
    base = next(x for x in LISTINGS if x["id"] == "N-MX120")
    cases = [
        ("Base case (lead time 1 / 4 / 10 weeks assumed; new 120 V 35 A circuit; field evaluation booked after "
         "installation)", {}, False),
        ("In stock in the US: ships within a week", {"lead_weeks": (0, 1)}, False),
        ("Lead time 8-12 weeks (like the XM200G's 11-12)", {"lead_weeks": (8, 12)}, False),
        ("Runs on 1PA-12 (120 V 20 A) if Mastrex allows it", {"supply_class": "120V-20A"}, False),
        ("Field evaluation booked during procurement (the gate's field_eval_prebooked)", {}, True),
        ("All three: in stock, on 1PA-12, field evaluation booked ahead",
         {"lead_weeks": (0, 1), "supply_class": "120V-20A"}, True),
        ("10 % education discount", {"price": base["price"] * 0.90}, False),
    ]
    ref = ft1_reference()
    t3, t3_pre, t3_usd = FT1_T3["weeks"][1], FT1_T3["weeks_prebooked"][1], FT1_T3["usd"][1]
    lines = ["| Case | MX120 all-in, expected | MX120 first print, weeks (low / exp / high) | Against FT-1T3 "
             f"({r500(t3_usd)}, {t3:.1f} weeks; {t3_pre:.1f} if its field evaluation is booked ahead) |",
             "|---|---|---|---|"]
    out = []
    for label, ch, prebooked in cases:
        r = dict(base, **ch)
        e = evaluate(r, prebooked=prebooked)
        wk = e["first_wk"]
        ref_wk = t3_pre if prebooked else t3
        d = wk[1] - ref_wk
        lines.append(f"| {label} | {r500(e['total'][1])} | {wk[0]:.1f} / {wk[1]:.1f} / {wk[2]:.1f} | "
                     f"{more_less(e['total'][1] - t3_usd)}, {abs(d):.1f} weeks {'later' if d >= 0 else 'sooner'} |")
        out.append({"case": label, "usd_exp": round(e["total"][1]), "weeks": [round(x, 1) for x in wk]})
    lines.append("")
    lines.append(f"FT-1T3 is {FT1_T3['what']}, `{FT1_T3['id']}` ({FT1_T3['src']}): about {r500(t3_usd)} and "
                 f"{t3:.1f} weeks with the field evaluation after assembly ({t3_pre:.1f} if it is booked ahead). "
                 f"The optimizer's knee (Ø40 bed, no E8 bars) is about {r500(ref['usd'][1])} and {ref['weeks'][1]:.1f} "
                 "weeks on the same basis. Both use FT-1's used 400 W laser (L1).")
    (OUT / "whatif.md").write_text("\n".join(lines) + "\n")
    return out


def mark_front(rows, details):
    """Non-dominated machines on (expected all-in cost, expected weeks to first print, makes E8 bars), among those
    that pass the safety gate as documented, and among those that pass once the seller's documents are in. Writes
    on_front / on_front_if_documented into each row's function_metrics."""
    by = {oid: (r, e) for oid, r, e in details}
    pts = {}
    for row in rows:
        if row["option_id"] not in by:
            continue
        r, e = by[row["option_id"]]
        b = e["bars"]
        e8 = 1 if (b["flat_blank"] or b["flat_net"] or b["upright_net"]) else 0
        m = json.loads(row["function_metrics"])
        g = m.get("safety_gate", {})
        pts[row["option_id"]] = (e["total"][1], e["first_wk"][1], e8, g.get("pass"), g.get("pass_if_documented"))

    def front(keys):
        out = set()
        for k in keys:
            c, w, b = pts[k][:3]
            dominated = any(pts[j][0] <= c and pts[j][1] <= w and pts[j][2] >= b and
                            (pts[j][0] < c or pts[j][1] < w or pts[j][2] > b) for j in keys if j != k)
            if not dominated:
                out.add(k)
        return out
    strict = front([k for k, v in pts.items() if v[3]])
    doc = front([k for k, v in pts.items() if v[4]])
    for row in rows:
        if row["option_id"] not in pts:
            continue
        m = json.loads(row["function_metrics"])
        m["on_front"] = row["option_id"] in strict
        m["on_front_if_documented"] = row["option_id"] in doc
        m["front_objectives"] = "expected all-in cost, expected weeks to first print, makes sub-size E8 bars (within this area)"
        row["function_metrics"] = json.dumps(m, ensure_ascii=False)
    return strict, doc


def write(rows, details):
    rows.sort(key=lambda x: x["cost_exp_usd"])
    strict, doc = mark_front(rows, details)
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    lines = ["option_id,line,low,exp,high"]
    for oid, r, e in details:
        for k in ("machine", "acc", "imp", "freight", "rigging", "electrical", "install", "software", "gas_hookup",
                  "lab_safety", "consumables", "tax", "contingency", "labor", "total", "field_eval", "exhaust", "po",
                  "seller", "transit", "in_hand", "el_days", "ready", "first_lean", "first", "first_wk"):
            v = e[k]
            fmt = "{:.1f}" if k == "first_wk" else "{:.0f}"
            lines.append(f"{oid},{k}," + ",".join(fmt.format(x) for x in v))
    (OUT / "breakdown.csv").write_text("\n".join(lines) + "\n")

    # summary table, sorted by expected all-in
    by = {oid: (r, e) for oid, r, e in details}
    docpass = {row["option_id"] for row in rows
               if json.loads(row["function_metrics"]).get("safety_gate", {}).get("pass_if_documented")}
    md = ["| Option | Machine | Laser | Build | E8 bars a build (blank / near-net / upright) | Power in CB 154 | "
          "All-in, low / exp / high | Machine in hand | First print (weeks, no holidays) | Aluminum | Safety gate | Front |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        if row["option_id"] not in by:          # the partial-buy row has no machine model
            continue
        r, e = by[row["option_id"]]
        b = e["bars"]
        e8 = f"{b['flat_blank']} / {b['flat_net']} / {b['upright_net']}"
        if not (b["flat_blank"] or b["flat_net"] or b["upright_net"]):
            e8 += f" (tilted {b['tilt_deg']}°)" if b["tilt_deg"] is not None else ""
        wk = e["first_wk"]
        md.append(f"| `{row['option_id']}` | {r['make']} {r['model']} ({r['location']}) | {r['laser_n']} x {r['laser_w']} W | "
                  f"{fmt_dims(r)} | {e8} | {r['supply_class']} | {r500(e['total'][0])} / {r500(e['total'][1])} / "
                  f"{r500(e['total'][2])} | {e['in_hand'][1]:.0f} d | {wk[0]:.1f} / {wk[1]:.1f} / {wk[2]:.1f} | "
                  f"{ALUMINUM[r['id']][0]} | "
                  f"{'passes' if row['safety_pass'] == 'yes' else 'passes once documented' if row['option_id'] in docpass else 'fails'} | "
                  f"{'yes' if row['option_id'] in strict else 'if documented' if row['option_id'] in doc else ''} |")
    (OUT / "summary.md").write_text("\n".join(md) + "\n")
    write_used(rows, by)
    return rows


def write_used(rows, by):
    """out/used.md: each used or maker-refurbished listing's seller and its marketplace record, condition, maker
    service, software and aluminum evidence, beside its all-in and weeks (air freight where there are two rows)."""
    md = ["| Option | Machine, year, hours | Seller | Condition (listing) | Maker service | Software | Aluminum | "
          "All-in, expected | First print, weeks |", "|---|---|---|---|---|---|---|---|---|"]
    seen = set()
    for row in sorted(rows, key=lambda x: x["cost_exp_usd"]):
        oid = row["option_id"]
        if oid not in by:
            continue
        r, e = by[oid]
        if r["id"] not in SERVICE or r["id"] in seen:
            continue
        seen.add(r["id"])
        sv, al, rec = SERVICE[r["id"]], ALUMINUM[r["id"]], SELLER_RECORD[r["id"]]
        urls = rec[1].split()
        links = " ".join(f"[{i + 1}]({u})" for i, u in enumerate(urls)) if len(urls) > 1 else f"[listing]({urls[0]})"
        seller = f"{sv['seller']}. {rec[0]} ({links}, read {rec[2][:16].replace('T', ' ')} UTC)"
        al_txt = f"{al[0]}: {al[1]}" + (f" ([source]({al[2]}))" if al[2] else "")
        yh = [] if r.get("year") and str(r["year"]) in r["model"] else [str(r.get("year") or "year not stated")]
        if not (r.get("hours") and f"{r['hours']:,} h" in r["model"]):
            yh.append(f"{r['hours']:,} h" if r.get("hours") else "hours not stated")
        yh = f"; {', '.join(yh)}" if yh else ""
        md.append(f"| `{oid}` | {r['make']} {r['model']} ({r['location']}){yh} | {seller} | {r.get('tested')} | "
                  f"{sv['service']} | {sv['software']} | {al_txt} | {r500(e['total'][1])} | {e['first_wk'][1]:.1f} |")
    (OUT / "used.md").write_text("Used and maker-refurbished machines: who sells them and their record on the "
                                 "marketplace, what the listing says, who services them and whether they print "
                                 "aluminum. Sorted by expected all-in; one row per listing (the cheaper freight mode). "
                                 "A seller's record is the marketplace's own count (years listed, listings, star rating "
                                 "and its review count, badges), not an independent review.\n\n" + "\n".join(md) + "\n")


def ft1_reference():
    """The optimizer's knee on this folder's basis (field evaluation after assembly), from 65c242a's own evaluation."""
    return {"usd": FT1_KNEE["usd"], "weeks": FT1_KNEE["weeks"], "id": FT1_KNEE["id"], "src": FT1_KNEE["src"]}


# Chart tokens (dataviz reference palette, light): slots 1-3 checked all-pairs with validate_palette.js
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
KIND_COLOR = {"new": "#257de0", "used": "#f47230", "kit": "#00b894", "crowd": "#00b894"}
KIND_NAME = {"new": "new", "used": "used", "kit": "kit or crowdfunded", "crowd": "kit or crowdfunded"}
LABEL = {"N-MX100": "Mastrex MX100", "N-MX120": "Mastrex MX120 and MX100 PRO",
         "N-XM200G": "Xact Metal XM200G: passes the gate as documented",
         "U-MLAB100R-CZ-air": "Next cheapest used: Mlab 100R (CZ), EOS M 100 Dental (BA),\nMlab 200R (US, untested), DMP Dental 100 (US)",
         "U-MLAB-TR-air": "Cheapest used: a 2013 Mlab cusing in Turkey, by air (by ocean: the point to its right)",
         "K-SCRAP1": "Scrap 1 kit", "K-SNOWPOD": "SnowPod", "K-METAL1": "Metal 1.0 kit (60 W diode)",
         "N-MATRIX-SLM120D": "Matrix SLM 120D (China)", "N-FASTFORM-X1": "FastForm DeskFab X1 (China)",
         "N-FUSIONX": "Lasefinity FusionX (UK)"}
OFFSET = {"N-MX120": (10, 20), "N-MX100": (40, -35), "N-FASTFORM-X1": (246, -12), "U-MLAB100R-CZ-air": (230, -40), "K-SCRAP1": (10, -4),
          "K-SNOWPOD": (10, -4), "K-METAL1": (10, 4), "N-MATRIX-SLM120D": (10, -6), "N-XM200G": (10, 4),
          "U-MLAB-TR-air": (200, 10), "N-FUSIONX": (246, -52)}
LEADER = {"U-MLAB100R-CZ-air", "N-FASTFORM-X1", "N-MX100", "U-MLAB-TR-air", "N-MX120", "N-FUSIONX"}     # labels placed away from a crowded cluster, with a leader line


def plot(rows, details):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.ticker
        from matplotlib.lines import Line2D
        from matplotlib.patches import Patch
    except ImportError:
        print("matplotlib missing: no plot")
        return
    by = {oid: (r, e) for oid, r, e in details}
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": AXIS,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    ax.set_facecolor("#ffffff")
    # Sterling's thresholds: first print within 6 weeks and $35,000 all-in; the 3-week goal as a line
    ax.add_patch(plt.Rectangle((0, 0), 6, 35, facecolor="#efefef", edgecolor="none", zorder=0))
    ax.text(0.4, 31.5, "Thresholds:\n6 weeks, $35,000", fontsize=12, color=INK2, va="top", zorder=1)
    ax.axvline(3, color=AXIS, lw=1, zorder=0)
    ax.text(3.2, 205, "3-week goal", fontsize=12, color=INK2, rotation=90, va="top")
    for row in sorted(rows, key=lambda x: x["safety_pass"] == "yes"):
        if row["option_id"] not in by:
            continue
        r, e = by[row["option_id"]]
        x = list(e["first_wk"])
        y = [v / 1000 for v in e["total"]]
        c = KIND_COLOR.get(r["kind"], INK2)
        wa = 0.40 if row["option_id"] in LABEL or row["safety_pass"] == "yes" else 0.13
        ax.plot([x[0], x[2]], [y[1], y[1]], color=c, alpha=wa, lw=1.5, zorder=1, solid_capstyle="round")
        ax.plot([x[1], x[1]], [y[0], y[2]], color=c, alpha=wa, lw=1.5, zorder=1, solid_capstyle="round")
        b = e["bars"]
        bars_ok = bool(b["flat_blank"] or b["flat_net"] or b["upright_net"])
        strict = row["safety_pass"] == "yes"
        ax.scatter([x[1]], [y[1]], s=110 if strict else 95, marker="o" if bars_ok else "^", zorder=3,
                   facecolor=c if strict else "#ffffff", edgecolor="#ffffff" if strict else c,
                   linewidth=2.0)
        lab = LABEL.get(row["option_id"])
        if lab:
            dx, dy = OFFSET.get(row["option_id"], (10, 4))
            arrow = dict(arrowstyle="-", color=INK2, lw=0.8) if row["option_id"] in LEADER else None
            ax.annotate(lab, (x[1], y[1]), textcoords="offset points", xytext=(dx, dy), fontsize=12, color=INK,
                        ha="left" if dx >= 0 else "right", va="center" if arrow else "baseline", zorder=4,
                        arrowprops=arrow,
                        bbox=dict(boxstyle="round,pad=0.15", facecolor="#ffffff", edgecolor="none", alpha=0.85))
    for ref, lab, dy in ((FT1_KNEE, "FT-1 assembled: the optimizer's knee", -3),
                         (FT1_T3, "FT-1T3 assembled: first E8 bars", 3)):
        x, y = ref["weeks"], [v / 1000 for v in ref["usd"]]
        ax.plot([x[0], x[2]], [y[1], y[1]], color=INK, alpha=0.35, lw=1.5, zorder=1)
        ax.plot([x[1], x[1]], [y[0], y[2]], color=INK, alpha=0.35, lw=1.5, zorder=1)
        ax.scatter([x[1]], [y[1]], s=170, marker="D", facecolor=INK, edgecolor="#ffffff", linewidth=2, zorder=3)
        ax.annotate(lab, (x[1], y[1]), textcoords="offset points", xytext=(-12, dy), fontsize=12, color=INK,
                    ha="right", va="center", zorder=4,
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="#ffffff", edgecolor="none", alpha=0.9))
    ax.set_xlabel("Weeks from a Dec 14 order to first print, holidays not counted (safety gate's approvals and field "
                  "evaluation included); lines span low to high", fontsize=13)
    ax.set_ylabel("All-in cost, thousand USD (lean FT-1 basis); lines span low to high", fontsize=13)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}k"))
    ax.set_title("Buy instead of build: no commercial, used or kit machine reaches the 6-week, $35,000 corner",
                 fontsize=17, color=INK, loc="left", pad=14)
    ax.grid(color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 240)
    handles = [Patch(facecolor=KIND_COLOR["new"], label="new"), Patch(facecolor=KIND_COLOR["used"], label="used"),
               Patch(facecolor=KIND_COLOR["kit"], label="kit or crowdfunded"),
               Line2D([], [], ls="", marker="s", ms=10, mfc=INK2, mec="#ffffff", mew=2,
                      label="filled: passes the safety gate as documented"),
               Line2D([], [], ls="", marker="s", ms=10, mfc="#ffffff", mec=INK2, mew=2,
                      label="hollow: passes once the seller documents Class 1, interlock PL and window OD"),
               Line2D([], [], ls="", marker="o", ms=10, mfc=INK2, mec=INK2, mew=0, label="circle: makes sub-size E8 bars"),
               Line2D([], [], ls="", marker="^", ms=10, mfc=INK2, mec=INK2, mew=0,
                      label="triangle: an E8 bar fits only tilted, or not at all"),
               Line2D([], [], ls="", marker="D", ms=10, mfc=INK, mec="#ffffff", mew=2, label="FT-1 assembled (reference)")]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=12, labelcolor=INK)
    ax.text(0.0, -0.085, "Points past 50 weeks are clipped (crowdfunded high ends). Every value is in out/summary.md "
            "and options.csv.", transform=ax.transAxes, fontsize=11, color=INK2)
    fig.tight_layout()
    fig.savefig(OUT / "front.png", facecolor="#ffffff")
    plt.close(fig)


def write_checked():
    """out/checked.md: the machines checked but not costed (checked.py), with bars.py's E8 fit for each build."""
    md = ["| Machine | Status | Laser | Build | E8 bars a build (blank / near-net / upright) | O2 and gas | Supply | "
          "Size, weight | Price | Lead time | Why not costed | Sources |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    flat = []
    for c in CHECKED:
        if c["shape"] and c["bx"] and c["bz"]:
            b = bars(c["shape"], c["bx"], c["by"], c["bz"])
            e8 = f"{b['flat_blank']} / {b['flat_net']} / {b['upright_net']}"
            if not (b["flat_blank"] or b["flat_net"] or b["upright_net"]):
                e8 += f" (tilted {b['tilt_deg']}°)" if b["tilt_deg"] is not None else " (none fits)"
            build = (f"Ø{c['bx']} x {c['bz']} mm" if c["shape"] == "round" else f"{c['bx']} x {c['by']} x {c['bz']} mm")
        else:
            e8 = "build not published" if not c["bx"] else "build height not published"
            build = "np" if not c["bx"] else f"{c['bx']} x {c['by']} mm (height np)"
        src = " ".join(f"[{i + 1}]({u})" for i, u in enumerate(c["src"])) or "none found"
        flat.append(dict(make=c["make"], model=c["model"], status=c["status"], laser=c["laser"], build=build, e8=e8,
                         gas=c["gas"], supply=c["supply"], size=c["size"], price=c["price"], lead=c["lead"],
                         why_not_costed=c["why"], source_urls=" ".join(c["src"]), read=c["read"]))
        md.append(f"| {c['make']} {c['model']} | {c['status']} | {c['laser']} | {build} | {e8} | {c['gas']} | "
                  f"{c['supply']} | {c['size']} | {c['price']} | {c['lead']} | {c['why']} | {src} |")
    (OUT / "checked.md").write_text(
        "Machines checked but not costed: no usable price, three-phase only, not current, far above $150,000, or an "
        "unverified listing. Read by this run's research passes on 2026-12-12 from makers' pages, data sheets, "
        "resellers and press; (s) = seen only in a search extract; np = not published; nf = not found. E8 fit from "
        "bars.py, as in summary.md.\n\n" + "\n".join(md) + "\n")
    with open(OUT / "checked.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(flat[0]))
        w.writeheader()
        w.writerows(flat)


if __name__ == "__main__":
    rows, details = option_rows()
    rows = write(rows, details)
    write_checked()
    plot(rows, details)
    whatif()
    print((OUT / "summary.md").read_text())
