"""Writes options.csv for the CuDED-1 atmosphere study (issue 522) from the live reads (reads.csv), the audited
BOM (custom-ded/design/audit/bom_audited.csv) and this folder's model (atmos.py -> out/atmos.json).

    python build_options.py      # < 5 s; writes options.csv here and nothing else
"""
from __future__ import annotations

import csv
import json
import os

import atmos

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))          # custom-ded/
BOM = {r["line"]: r for r in csv.DictReader(open(os.path.join(ROOT, "design", "audit", "bom_audited.csv")))}
COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]
T = "2026-12-17"


def bom(*lines):
    s = [0.0, 0.0, 0.0]
    for ln in lines:
        r = BOM[ln]
        s = [s[0] + float(r["ext_low_usd"]), s[1] + float(r["ext_price_usd"]), s[2] + float(r["ext_high_usd"])]
    return s


def add(*parts):
    return [round(sum(p[i] for p in parts), 2) for i in range(3)]


M = atmos.run()["rows"]


def r1(x):
    return round(float(x), 1)


def metrics(key, base, **extra):
    m = M[key]
    d = dict(base)
    d.update(o2_chamber_ppm_nab=r1(m["chamber_ppm_nab"]), o2_pool_ppm=r1(m["pool_ppm_nab"]),
             minutes_to_100ppm=[r1(x) for x in m["purge_min_100"]],
             argon_m3_per_day=[r1(x) for x in m["argon_m3_day"]],
             cylinders_per_day=[round(float(x), 2) for x in m["cylinders_day"]],
             argon_usd_per_day={k: [round(float(x)) for x in v] for k, v in m["argon_usd_day"].items()})
    if "pool_ppm_nab_open_carrier" in m:
        d["o2_pool_ppm_open_carrier"] = r1(m["pool_ppm_nab_open_carrier"])
    d.update(extra)
    return json.dumps(d)


ENCL = bom(*[f"E0{i}" for i in range(1, 10)])           # the made chamber and frame, audited
HEPA, RELIEF = bom("G07"), bom("S11")
AN = [2500.0, 5260.0, 8249.0]                              # AII GPR-1500 GB / PureAire 99097 / Michell XZR401
CARRIER = [50.0, 150.0, 300.0]                             # sealed, purged hopper and PTFE/steel carrier lines: estimate
SRC_ENCL = ("custom-ded/design/audit/bom_audited.csv E01-E09 (E01 McMaster 6527K374 tube $684.36, read 2026-12-17 "
            "00:26 UTC; E02-E09 estimates), G07 (McMaster HEPA housing $107.84 + element $48.73, read 2026-12-16 23:00 "
            "UTC), S11 (estimate)")
SRC_AN = ("https://www.pureairemonitoring.com/oxygen-analyzer-0-1000ppm/ (PureAire 99097 trace O2 analyzer, zirconia, "
          "0-1000 ppm, KF-25, 4-20 mA + 2 alarm relays, 'In stock', $5,260, read 2026-12-17 04:22 UTC); "
          "https://www.instrumart.com/products/46334/aii-gpr-1500-gb-gpr-2500-gb-oxygen-monitors (AII GPR-1500 GB "
          "glovebox O2 monitor 0-10 ppm to 25 %, KF-40, from $2,500, 'Usually ships in 4-6 weeks', read 2026-12-17 04:22 "
          "UTC); https://www.instrumart.com/categories/6204 (Michell XZR401 trace O2 in inert gases from $8,249, read "
          "2026-12-17 04:15 UTC)")
ATM = "custom-ded/pareto/subsystems/atmosphere/atmos.py -> out/atmos.json (purge.py and shield.py of custom-ded/sim/stream-gas, read-only)"
FT = {"class1": True, "uv": True, "fume": True, "fits_motion": ["cartesian"]}
rows = []


def row(**k):
    k.setdefault("read_utc", f"{T} 04:30 UTC")
    rows.append(k)


# ---- fast-track rows, re-read --------------------------------------------------------------------------------------
c = add(ENCL, HEPA, RELIEF, AN, CARRIER)
row(option_id="E-DIYBOX", area="enclosure",
    label="DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent): CuDED-1's 0.38 m3 chamber, "
          "100 L/min purge, zirconia ppm O2 analyzer gating the laser, sealed and purged carrier path",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=1, lead_weeks_expected=3, lead_weeks_high=6,
    build_hours=70, wall_kw=0.3, compat="enclosure=box",
    function_metrics=metrics("E-DIYBOX", dict(FT, atmosphere="purge", gloves=False, purifier=False,
                                              analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=True)),
    safety_pass="yes",
    status="listing (frame tube, HEPA, analyzer); estimate (sheet, cutting, bellows, door, relief, carrier sealing)",
    source_url=f"{SRC_ENCL}; {SRC_AN}; {ATM}",
    notes="Fast track had $3,750/$6,500/$11,000, 3 weeks (2-5), and no chamber ppm analyzer (only the room O2 monitor "
          "in S-LASER); CuDED-1 gates the laser on the chamber analyzer (BOM G05), so it is counted here. Minutes to "
          "100 ppm: well mixed / mixing efficiency 0.7 / 15 % dead zone. The window is in S-LASER (LZ-03), the "
          "regulator, rotameter and manifold in X-GAS.")

c = add(ENCL, HEPA, RELIEF, AN, CARRIER, [200.0, 400.0, 600.0], [74.0, 461.0, 461.0])
row(option_id="E-DIYSHROUD", area="enclosure",
    label="E-DIYBOX plus a coaxial argon shroud (cup with diffuser, 15 L/min on its own flow controller); NAB gated at "
          "500 ppm in the chamber instead of 100",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=1, lead_weeks_expected=3, lead_weeks_high=6,
    build_hours=78, wall_kw=0.3, compat="enclosure=box",
    function_metrics=metrics("E-DIYBOX-SHROUD", dict(FT, atmosphere="purge", gloves=False, purifier=False,
                                                     analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=True)),
    safety_pass="yes", status="listing (as E-DIYBOX, flow controller); estimate (shroud)",
    source_url=f"as E-DIYBOX; https://store.alicat.com/products/basis.js (Alicat BASIS controller 50 SLPM $461, read "
               f"{T} 04:29 UTC); low: Dakota 6A0111BV-AB rotameter $74 (custom-ded/design/audit/bom_audited.csv G03, "
               f"read 2026-12-16); shroud $200-600 (estimate, the fast track's trailing-shield range); {ATM}",
    notes="New. The shroud only helps if it is fast (over about 5 m/s: slow shields failed in Zhang et al. 2023) and "
          "the carrier path is sealed; it costs about 3 std m3 more argon a day and saves about 5 min a purge.")

c = add(ENCL, HEPA, RELIEF, AN, CARRIER, [399.95, 500.0, 800.0], [300.0, 500.0, 800.0])
row(option_id="E-DIYCHAMBER", area="enclosure",
    label="DIY sealed chamber with glove ports and a ppm O2 analyzer (CuDED-1's chamber with its optional 8 in. ports, "
          "butyl gloves and interlocked steel port caps)",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=1, lead_weeks_expected=3, lead_weeks_high=6,
    build_hours=120, wall_kw=0.3, compat="enclosure=chamber",
    function_metrics=metrics("E-DIYBOX", dict(FT, atmosphere="sealed", gloves=True, purifier=False,
                                              analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=True)),
    safety_pass="yes", status="listing (frame tube, HEPA, analyzer, gloves); estimate (rest)",
    source_url=f"as E-DIYBOX; custom-ded/design/audit/bom_audited.csv S10 (Global Lab Supply GB08 butyl gloves "
               f"$199.95-259.90 a pair, read 2026-12-16 21:33 UTC; port rings estimate); port caps $300-800 (estimate, "
               f"as the fast track's E-SSGLOVEBOX); {ATM}",
    notes="Fast track had $8,000/$11,500/$16,000, 4 weeks (3-6). Same purge as E-DIYBOX; the ports add risk near the "
          "beam (x0.95 in the fast track) and let powder be cleaned up without opening the door.")

c = add([4930.0] * 3, [1750.0] * 3, AN, [500.0, 1000.0, 2500.0], [150.0, 300.0, 500.0], CARRIER, [0.0, 0.0, 1690.0])
row(option_id="E-SSGLOVEBOX", area="enclosure",
    label="Stainless purge glovebox, no purifier (Cleatech 2800-2-B, 30 x 24 x 26 in) + purge controller + ppm O2 "
          "analyzer, laser-window retrofit, interlocked glove-port caps",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=2, lead_weeks_expected=4, lead_weeks_high=8,
    build_hours=60, wall_kw=0.3, compat="enclosure=ssglovebox",
    function_metrics=metrics("E-SSGLOVEBOX", dict(FT, atmosphere="sealed", gloves=True, purifier=False,
                                                  analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=False,
                                                  inside_mm=[762, 610, 660])),
    safety_pass="yes",
    status="listing (box, purge controller, analyzer); estimate (retrofit, freight, lead)",
    source_url=f"https://www.cleatech.com/product/stainless-steel-glovebox-two-port-30inch/ (2800-2-B $4,930; purge "
               f"control with RH or O2 sensor $1,750; airlock $1,690; O2 monitor $650; no lead time shown; read {T} "
               f"04:21 UTC); {SRC_AN}; retrofit and freight estimates; {ATM}",
    notes="Fast track had $7,630/$10,000/$13,800, 4 weeks (2-6), with Cleatech's $650 O2 monitor in place of a ppm "
          "analyzer. 610 mm deep inside against the 750 mm CuDED-1's chamber was drawn to for the 300 x 300 mm table: "
          "a 200 x 200 mm table fits, the CuDED-1 table does not (estimate).")

gb_low = add([9800.0] * 3, [2450.0] * 3, [1500.0] * 3, [2000.0] * 3)[0]
row(option_id="E-GLOVEBOX", area="enclosure",
    label="Commercial inert glovebox with purifier (< 1 ppm O2 and H2O as sold), laser-window retrofit (steel window "
          "cover, capped interlocked ports, roof plate for the head)",
    cost_low=gb_low, cost_expected=round(25998.0 + 800.0 + 3000.0, 2), cost_high=65000.0,
    lead_weeks_low=3, lead_weeks_expected=8, lead_weeks_high=16, build_hours=60, wall_kw=0.5,
    compat="enclosure=glovebox",
    function_metrics=metrics("E-GLOVEBOX", dict(FT, atmosphere="glovebox", gloves=True, purifier=True,
                                                analyzer="the glovebox's own (0-1000 ppm, 0.1 ppm on the MTI VGB-6)",
                                                fits_cuded1=True, inside_mm=[1200, 740, 900], footprint_mm=[2000, 1000],
                                                antechamber_mm=[360, 600], first_fill_std_m3=r1(M["E-GLOVEBOX"]["first_fill_std_m3"]),
                                                p_max_kw=1.5)),
    safety_pass="yes",
    status="listing (store JSON, low and expected); listing (via lab Pi, Chinese range); estimate (high, retrofit, freight, duty)",
    source_url=(f"https://www.mtixtl.com/products/vgb6.js (MTI VGB-6-LD glovebox with BASF R3-11 Cu catalyst and "
                f"molecular-sieve purifier, 1200 x 740 x 900 mm, 1.5 kW, $25,998.00 in the store's JSON, available; the "
                f"page shows RFQ; read {T} 04:16 UTC); https://www.alibaba.com/trade/search?SearchText=glove+box+gas+purification+system+argon "
                f"(Xiamen Tmax single or dual chamber glovebox with purifier $9,800-19,800; Shenzhen Meirui Zhida $16,950 "
                f"'Delivery by Mar 22'; Guangdong Xiaowei $19,900 'Delivery by Mar 05'; Jiangpin laser-welding glovebox "
                f"<1 ppm $57,100; read {T} 04:16 UTC via lab Pi); Western makers (MBraun, Inert, VAC) quote only "
                f"(custom-ded/survey/component-prices.csv, 2026-12-16)"),
    notes="Fast track had $23,529/$35,000/$60,000, 8 weeks (4-14). Low: Tmax $9,800 + 25 % duty + $1,500 freight + "
          "$2,000 retrofit (estimates). Expected: MTI + $800 freight + $3,000 retrofit. High: a Western box with "
          "purifier, quote only ($60,000 estimate, near Jiangpin's $57,100 laser-welding box) + $5,000. Plates must pass "
          "the 360 mm antechamber (about 250 x 250 mm at most). The glass front must be covered while lasing.")

# ---- new options -----------------------------------------------------------------------------------------------------
BELLOWS_UP = [450.0, 1150.0, 2650.0]        # metal bellows in place of the $350 fabric one (E06): estimate
PURIF_PLUMB = [400.0, 900.0, 1800.0]        # Ar-H2 regeneration regulator and first cylinder, KF lines, HEPA prefilter: estimate
c = add(ENCL, HEPA, RELIEF, AN, CARRIER, BELLOWS_UP, [11000.0, 14000.0, 15598.0], [2750.0, 3500.0, 3899.5],
        [500.0, 800.0, 1500.0], PURIF_PLUMB)
row(option_id="E-PURIFCN", area="enclosure",
    label="CuDED-1's sealed chamber (metal bellows) with a bolt-on recirculating purifier from a Chinese maker (Cu "
          "catalyst and molecular sieve, blower, auto-regeneration on Ar-H2), flush to 1 % then purify",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=8, lead_weeks_expected=12, lead_weeks_high=16,
    build_hours=100, wall_kw=0.5, compat="enclosure=chamber",
    function_metrics=metrics("E-PURIF", dict(FT, atmosphere="glovebox", gloves=False, purifier=True,
                                             analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=True,
                                             purifier_o2_capacity_l=60, loop_m3_h=30, p_max_kw=1.5)),
    safety_pass="yes",
    status="listing (via lab Pi: purifier); listing (chamber parts as E-DIYBOX); estimate (duty, freight, bellows, plumbing, lead)",
    source_url=(f"https://www.alibaba.com/trade/search?SearchText=gas+purifier+for+glove+box+oxygen+removal+regeneration "
                f"(Changshu Tongrun 'H2O&O2<1PPM Regenerative Inert Gas Purifiers ... for Glove Box and Isolators' $11,000; "
                f"Beijing LabNova 'RMP-LD Automatic Gas Purification System ... Glovebox Upgrade' $12,000-16,000; "
                f"Zhengzhou Hengtong 'Automatic Recirculating Gas Purification System' $12,560-15,598; read {T} 04:17 UTC "
                f"via lab Pi); capacity and power as MTI EQ-RMP-1 (https://www.mtixtl.com/products/rmp-ld.js, 60 L O2, "
                f"2 kg H2O, 1-60 m3/h, 1.5 kW, read {T} 04:16 UTC); {SRC_ENCL}; {SRC_AN}; {ATM}"),
    notes="New. 25 % duty (estimate, as the BOM's L02). The made chamber's door gasket, feedthroughs and the fabric "
          "bellows are not glovebox-tight: leaks load the 60 L catalyst (estimate). Saves about 3-4 std m3 of argon a "
          "build day and 10-40 min a door opening; the pool O2 is set by the carrier path, not by the chamber.")

c = add(ENCL, HEPA, RELIEF, AN, CARRIER, BELLOWS_UP, [22860.0, 22860.0, 45000.0], [300.0, 600.0, 1500.0], PURIF_PLUMB)
row(option_id="E-PURIFUS", area="enclosure",
    label="As E-PURIFCN with the purifier from a US seller (MTI EQ-RMP-1 at its store price; a Western maker's unit, "
          "quote only, as the high)",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=4, lead_weeks_expected=10, lead_weeks_high=16,
    build_hours=100, wall_kw=0.5, compat="enclosure=chamber",
    function_metrics=metrics("E-PURIF", dict(FT, atmosphere="glovebox", gloves=False, purifier=True,
                                             analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=True,
                                             purifier_o2_capacity_l=60, loop_m3_h=30, p_max_kw=1.5)),
    safety_pass="yes",
    status="listing (store JSON; page RFQ); quote only (high); estimate (freight, bellows, plumbing, lead)",
    source_url=(f"https://www.mtixtl.com/products/rmp-ld.js (MTI EQ-RMP-1 'Automatic Recirculating Gas Purification "
                f"System (O2 & H2O < 1 ppm) For Glovebox', $22,860.00 in the store's JSON, not available; page shows RFQ "
                f"and 'Email for Lead Time'; read {T} 04:16 UTC); https://www.inertcorp.com/gas-purification-systems/ "
                f"(Inert Argon-1/-2 purifiers, 43 L O2 per column, 101 m3/h, retrofit to third-party boxes; Argon-10/-20 "
                f"for 'additive manufacturing chambers'; quote only; read {T} 04:23 UTC); {SRC_ENCL}; {SRC_AN}; {ATM}"),
    notes="New. High: a Western purifier at $45,000 (estimate; Inert, MBraun and VAC publish no prices).")

c = add(ENCL, [1500.0, 2500.0, 4000.0], [200.0, 400.0, 600.0], [74.0, 461.0, 461.0])
row(option_id="E-LOCAL", area="enclosure",
    label="Class 1 steel box without purge (not sealed, exhausted through HEPA for fume capture), local shielding "
          "only: the head's gas plus a 15 L/min coaxial shroud",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=1, lead_weeks_expected=3, lead_weeks_high=6,
    build_hours=60, wall_kw=0.6, compat="enclosure=box",
    function_metrics=metrics("E-LOCAL", dict(FT, atmosphere="local", gloves=False, purifier=False, analyzer="none",
                                             fits_cuded1=True,
                                             o2_pool_ppm_band=[340, 6400], o2_pool_ppm_45_10=r1(M["E-LOCAL"]["pool_ppm_nab_worst"]))),
    safety_pass="yes",
    status="listing (frame tube, flow controller); estimate (box, extraction, shroud)",
    source_url=(f"{SRC_ENCL}; HEPA extraction $1,500-4,000 (estimate; custom-ded/safety/controls-cost.csv AR-04 range); "
                f"https://store.alicat.com/products/basis.js (BASIS 50 SLPM controller $461, read {T} 04:29 UTC); "
                f"custom-ded/sim/stream-gas/README.md (open air under the 4-jet head: 1,900 ppm at 3/15 L/min, band "
                f"340-6,400; 11,000-53,000 at 4.5-6 L/min carrier); {ATM}"),
    notes="New. Passes Class 1 (the box) and fume capture if the box stays closed and exhausted; fails both design "
          "targets (NAB 100 ppm, CuNi 500 ppm) by the stream-gas model. Dense Cu-alloy deposits under local shields are "
          "published for arcs, for Meltio's laser-wire NAB and for CuCrZr powder (README, 'What NAB and CuNi need').")

c = add(ENCL, [1000.0, 2000.0, 3000.0], AN, HEPA)
row(option_id="E-TENTBOX", area="enclosure",
    label="Argon tent (silicone-glass fabric bag, about 0.1 m3) around the table inside an unsealed Class 1 steel box, "
          "with a ppm O2 analyzer",
    cost_low=c[0], cost_expected=c[1], cost_high=c[2], lead_weeks_low=2, lead_weeks_expected=4, lead_weeks_high=8,
    build_hours=90, wall_kw=0.3, compat="enclosure=box",
    function_metrics=metrics("E-TENTBOX", dict(FT, atmosphere="purge", gloves=False, purifier=False,
                                               analyzer="zirconia ppm (PureAire 99097)", fits_cuded1=True,
                                               tent_m3=0.10, fire_risk="fabric within reach of a 0.8-1 kW specular return")),
    safety_pass="yes (Class 1 by the box); fire risk from the fabric",
    status="estimate (tent: makers quote only); listing (analyzer, frame tube)",
    source_url=(f"{SRC_ENCL}; {SRC_AN}; tent $1,000-3,000 (estimate, the fast track's E-TENT; Huntingdon Fusion "
                f"Techniques and CK Worldwide flexible enclosures are quote only, WebSearch {T} 04:26 UTC); Williams et al. "
                f"RAPDASA 2019 (https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf) held a TIG tent "
                f"under 800 ppm; {ATM}"),
    notes="New. The box is needed anyway for Class 1, and sealing it costs less than the tent, so this is dominated "
          "(README). The table's 300 mm travel and the head's entry make the bag awkward.")

# ---- fast-track rows outside CuDED-1 (arc or robot only), carried unchanged -------------------------------------
ft = {r["option_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "fast-track", "options.csv")))}
for oid in ("E-BOOTH", "E-TENT", "E-ROBOTCELL"):
    r = dict(ft[oid])
    r["notes"] = (r["notes"] + " " if r["notes"] else "") + "Carried unchanged from the fast track: arc or robot-cell only, outside CuDED-1's atmosphere; not re-read."
    if oid == "E-TENT":
        r["notes"] += f" Flexible-enclosure makers (HFT, CK Worldwide) are quote only (WebSearch {T} 04:26 UTC)."
    rows.append(r)

# ---- derived and facility ------------------------------------------------------------------------------------------
g = add(bom("G01"), bom("G02"), bom("G08"), bom("G09"))
row(option_id="X-GAS", area="derived", label="Argon regulators, flowmeters, manifold and hoses",
    cost_low=g[0], cost_expected=g[1], cost_high=g[2], lead_weeks_low=1, lead_weeks_expected=1, lead_weeks_high=2,
    build_hours=6, wall_kw=0.0, compat="when=all", function_metrics="{}", safety_pass="yes",
    status="listing (regulator, rotameter); estimate (manifold, tubing)",
    source_url=(f"https://store.cyberweld.com/products/victor-gt350-two-stage-inert-gas-regulator-cga-580-0781-4263.js "
                f"(Victor GT350 CGA 580, $474.10, available, read {T} 04:21 UTC); "
                f"https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scfh-air (Dwyer "
                f"RMC-104 $180.54, '1 to 2 Weeks', read {T} 04:21 UTC); custom-ded/design/audit/bom_audited.csv G01, G02, "
                f"G08, G09 (lows and manifold, tubing estimates)"),
    notes="Fast track had $300/$700/$1,500 (estimate). Now CuDED-1's G01 + G02 + G08 + G09.")
rows.append(dict(ft["FW-EXHAUST"], notes="Carried unchanged (Facilities' estimate). The purge options vent 25-100 "
                 "std L/min (1-4 CFM) through the HEPA; E-LOCAL needs a fume-capture flow instead (estimate)."))

# argon supply: first month = 10 four-hour build days of E-DIYBOX (atmos.py)
day = M["E-DIYBOX"]["argon_m3_day"]
month = [10 * day[0], 10 * day[1], 10 * day[2]]
P = atmos.PRICES
row(option_id="X-ARCYL", area="derived",
    label="Argon, industrial, size-300 cylinders on a two-cylinder manifold: the first month (10 four-hour build days "
          "of E-DIYBOX)",
    cost_low=round(month[0] * P["wa_contract"], 2), cost_expected=round(month[1] * P["utah_stockroom"], 2),
    cost_high=round(month[2] * P["twin_mode"], 2), lead_weeks_low=0, lead_weeks_expected=1, lead_weeks_high=1,
    build_hours=0, wall_kw=0.0, compat="when=none",
    function_metrics=json.dumps(dict(argon_usd_per_m3={k: round(v, 2) for k, v in P.items()},
                                     std_m3_month=[r1(x) for x in month], fills_month=[round(x / atmos.CYL_USABLE_M3, 1) for x in month],
                                     room_o2_if_released_pct=20.0)),
    safety_pass="yes (one cylinder released leaves 20.0 % O2 in CB 154; two on a manifold 19.1 %)",
    status="listing (state contract and stockroom price lists); estimate (usage)",
    source_url=(f"https://apps.des.wa.gov/contracting/Airgas_Price.xlsx (Washington State Airgas contract: argon pure "
                f"industrial 300 cf (339 cf) $0.050375 a cf = $17.08 a fill, HP cylinder rent $2.871375 a month, delivery "
                f"$12.09 a site; read {T} 04:14 UTC); https://www.physics.utah.edu/rooms-buildings/materials-supplies/gas-cylinder-order-form/ "
                f"(University of Utah stockroom, Airgas AR 200 industrial $71.07, 7.08 std m3; 'Airgas delivery days are "
                f"Tuesday - Thursday'; read {T} 04:21 UTC); custom-ded/compare/twin.py argon_usd_m3 mode $17; "
                f"custom-ded/safety/README.md section 4; {ATM}"),
    notes="Low: Washington's contract with rent and delivery shared ($3.34 a std m3); expected: Utah's stockroom "
          "($10.04); high: the twin's mode ($17). BYU's own gas contract is not public. Welding grade is enough: UHP "
          "lowers the supply's O2 from about 5 to 1 ppm, below what the carrier path adds.")
dw_low = 261.14 + 35.2625
dw_exp = 598.41 + 30 * 2.50 + 50.0 + 25.0
dw_high = 688.17 + 30 * 3.13 + 65.0 + 45.0
row(option_id="X-ARDEWAR", area="derived",
    label="Argon, industrial liquid, one rented 180 L liquid cylinder a month (about 122-138 std m3; idle boil-off "
          "about 1.8 std m3 a day)",
    cost_low=round(dw_low, 2), cost_expected=round(dw_exp, 2), cost_high=round(dw_high, 2), lead_weeks_low=1,
    lead_weeks_expected=2, lead_weeks_high=8, build_hours=2, wall_kw=0.0, compat="when=none",
    function_metrics=json.dumps(dict(std_m3=[122.3, 138.3], argon_usd_per_m3=[round(261.14 / 122.3, 2), round(598.41 / 138.3, 2),
                                     round(688.17 / 138.3, 2)], room_o2_if_released_pct=12.3)),
    safety_pass="conditional (EHS: a full release leaves 12.3 % O2 in CB 154; outside or in a ventilated gas room, piped in)",
    status="listing (state contract list); listing, archived (E&I list, 2024); estimate (lead: EHS review)",
    source_url=(f"https://apps.des.wa.gov/contracting/Airgas_Price.xlsx (item 18, argon liquid gas pack 180LT235 dewar, "
                f"4,320 cf at $0.06045 a cf = $261.14; high liquid portable cylinder rent $35.2625 a month; read {T} 04:14 "
                f"UTC); E&I Airgas list as read by PR 294 (https://web.archive.org/web/20250328150725/https://procurement.ucf.edu/wp-content/uploads/sites/3/2024/10/Airgas-Prices-Discounts.pdf, "
                f"AR 180LT230 $598.41 tier 1 / $688.17 tier 2, rent $2.50 / $3.13 a day, delivery and hazmat $75 / $110; "
                f"read 2026-12-12 23:05 UTC, git show be8d2944:desktop-lpbf/fast-track/analysis/argon/argon_prices.csv); "
                f"custom-ded/safety/README.md section 4; custom-ded/design/gas_budget.py"),
    read_utc=f"{T} 04:14 UTC",
    notes="New. Cheaper per m3 on the national list ($4.33-4.98 against $7.35-8.45 for size-300 cylinders), dearer "
          "on Washington's ($2.14 against $1.78 gas only). One liquid cylinder in the room is the hazard the safety "
          "study flags; cylinders are the safer inventory.")

# ---- O2 analyzers (monitoring) -------------------------------------------------------------------------------------
QM = dict(gates_laser=True)
row(option_id="Q-O2ZR", area="monitoring",
    label="Chamber O2 analyzer, zirconia, 0-1000 ppm, in situ on a KF-25 port, 4-20 mA and two alarm relays (PureAire 99097)",
    cost_low=5260.0, cost_expected=5260.0, cost_high=5395.0, lead_weeks_low=1, lead_weeks_expected=1, lead_weeks_high=2,
    build_hours=4, wall_kw=0.05, compat="gas=argon",
    function_metrics=json.dumps(dict(QM, sensor="zirconia", range_ppm=[0, 1000], accuracy="2 % (1 % under 200 ppm)",
                                     sensor_life_years=10, outputs=["4-20 mA", "2 relays"], air_exposure_ok=True)),
    safety_pass="yes", status="listing",
    source_url=f"https://www.pureairemonitoring.com/oxygen-analyzer-0-1000ppm/ ($5,260; $5,395 with a 30 ft remote cable; 'In stock'; read {T} 04:22 UTC)",
    notes="Recommended for CuDED-1 (G05). Zirconia recovers from the daily door opening; reads up to 1000 ppm only, so "
          "the purge's first minutes are blind (the purge curve is fitted below 1000 ppm).")
row(option_id="Q-O2GALV", area="monitoring",
    label="Glovebox O2 monitor, 0-10 ppm to 0-25 % (AII GPR-1500 GB, KF-40), with a solenoid to isolate it while the door is open",
    cost_low=2500.0, cost_expected=2659.0, cost_high=3759.0, lead_weeks_low=4, lead_weeks_expected=5, lead_weeks_high=6,
    build_hours=6, wall_kw=0.02, compat="gas=argon",
    function_metrics=json.dumps(dict(QM, sensor="AII cell (galvanic class; the page does not name it)", range_ppm=[0, 250000],
                                     outputs="not listed", air_exposure_ok=False)),
    safety_pass="yes", status="listing",
    source_url=(f"https://www.instrumart.com/products/46334/aii-gpr-1500-gb-gpr-2500-gb-oxygen-monitors (from $2,500, "
                f"'Usually ships in 4-6 weeks', read {T} 04:22 UTC); https://www.instrumart.com/categories/6204 (AII "
                f"GPR-1100 from $3,600, read {T} 04:15 UTC); isolation solenoid $159 (custom-ded/design/audit/bom_audited.csv G04)"),
    notes="Runner-up: cheaper and reads the whole purge from 25 %, but outputs are not listed and a ppm cell left in "
          "air every day ages fast (estimate). High: GPR-1100 + solenoid.")
row(option_id="Q-O2CN", area="monitoring",
    label="Chinese trace O2 analyzer for gloveboxes (JK-210T, Alibaba), range, outputs and sensor to be confirmed",
    cost_low=3666.0, cost_expected=4582.5, cost_high=5082.5, lead_weeks_low=8, lead_weeks_expected=13, lead_weeks_high=16,
    build_hours=6, wall_kw=0.05, compat="gas=argon",
    function_metrics=json.dumps(dict(QM, sensor="not stated", range_ppm="not stated", outputs="not stated", air_exposure_ok=None)),
    safety_pass="unconfirmed (relays and 4-20 mA not stated)",
    status="listing (via lab Pi), 2026-12-16; estimate (duty, freight)",
    source_url=("https://www.alibaba.com/trade/search?SearchText=ppm+trace+oxygen+analyzer+glove+box (JK-210T $3,666, "
                "'Delivery by Mar 17', read 2026-12-16 23:25 UTC via lab Pi; custom-ded/design/audit/bom_audited.csv G05)"),
    read_utc="2026-12-16 23:25 UTC",
    notes="The audited BOM's G05. Alibaba showed a CAPTCHA to the lab Pi at 04:21 UTC today, so not re-read. Expected "
          "and high add 25 % duty and $500 freight (estimates).")
row(option_id="Q-O2ZRMI", area="monitoring",
    label="Trace O2 analyzer for inert gases, zirconia (Michell XZR401)",
    cost_low=8249.0, cost_expected=8249.0, cost_high=8249.0, lead_weeks_low=2, lead_weeks_expected=4, lead_weeks_high=8,
    build_hours=6, wall_kw=0.1, compat="gas=argon",
    function_metrics=json.dumps(dict(QM, sensor="zirconia", air_exposure_ok=True)),
    safety_pass="yes", status="listing (price); estimate (lead)",
    source_url=f"https://www.instrumart.com/categories/6204 ('Trace analyzer designed to measure oxygen as an impurity in pure inert gases such as ... argon', from $8,249, read {T} 04:15 UTC)",
    notes="The high end for every analyzer line.")

with open(os.path.join(HERE, "options.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in COLS})
print(len(rows), "rows")
