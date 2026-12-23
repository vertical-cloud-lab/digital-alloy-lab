"""Writes options.csv and feedstocks.csv for the CuDED-1 feeder study (issue 522).

    python3 build_options.py        # numpy only, < 2 s

Every price is a live read (2026-12-17, see reads.csv), a reused read with its original date, or labeled
"estimate". The cost of an import is the listed price plus freight plus duty, with the duty rate of the design's
BOM line L02 (0 % low, if the seller ships duty paid; 25 % expected; 50 % high; all estimates) and freight of
$0 / $400 / $800 per crated feeder (estimate). Box coverage comes from feedmodel.py (model). Heel, response and
rate floors are per feeder type in TYPES below, each an estimate or a published figure (README, section 3).
"""
import csv
import json
from pathlib import Path

from feedmodel import MASTERS, coverage

HERE = Path(__file__).resolve().parent
COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]
T = "2026-12-17"
DUTY = (0.0, 0.25, 0.50)          # BOM L02's allowance for PRC-made parts (estimate)
FREIGHT = (0.0, 400.0, 800.0)     # per crated feeder, China to Provo by air (estimate)


def imported(fob_each, n):
    """Installed cost of n imported feeders: fob x n x (1 + duty) + n x freight, for low / expected / high."""
    return tuple(round(f * n * (1 + d) + n * fr, 2) for f, d, fr in zip(fob_each, DUTY, FREIGHT))


def add(*parts):
    return tuple(round(sum(p[i] for p in parts), 2) for i in range(3))


def scale(p, k):
    return tuple(round(x * k, 2) for x in p)


# ---- sourced inputs ----------------------------------------------------------------------------------------
# Chinese single-hopper disc feeders, USD each, FOB. Low and expected: the design audit's Alibaba reads through the
# lab Pi (2026-12-16 23:25 UTC; Alibaba showed a CAPTCHA on 2026-12-17, so they were not re-read). High: Suzhou
# Nistar's Pem01 on Made-in-China, read live 2026-12-17 04:16 UTC.
CN_FOB = (2000.0, 3250.0, 7800.0)
# One dual-hopper Chinese unit, FOB: Xinhong XHSF-2 $4,400-4,600 and Wuhan CS TEC double feeder $6,499 (Alibaba,
# 2026-12-16, audit); high: the top of Nanjing Aurora's range on Made-in-China ($9,302-15,503, live 2026-12-17).
CN2_FOB = (4400.0, 6499.0, 15503.0)
CN_LEAD = (4, 10.5, 12.5)  # low: air freight (estimate); expected/high: Alibaba "Delivery by Feb 28" / "by Mar 11"
# Lab-built small-lot weighing feeder (BOM H05), parts per unit. Bought parts read live 2026-12-17: load cell
# $15.50 (SparkFun TAL220B), NAU7802 $5.95 (Adafruit 4538), NEMA 17 $35.12 (Pololu 2267), Tic T249 stepper
# controller $54.95 (Pololu 3138) = $111.52; hopper, disc, sealed housing, fittings and MCU share: estimate.
LAB_PARTS_READ = 15.50 + 5.95 + 35.12 + 54.95
LAB_UNIT = (300.0, 450.0, 800.0)          # BOM H05's low / expected / high (estimate), incl. the parts above
LAB_LEAD = (1, 2, 4)                       # in-stock parts; Pololu allows backorders (estimate for the high)
LAB_H_FIRST, LAB_H_COPY, LAB_H_GROOVE = 90, 30, 30   # build hours (estimate; F-POW2LAB had 120 for two)
# Carrier mass-flow controllers: Alicat BASIS BC-010L controller $405 (live 2026-12-17); low: Dakota 6A0111BV-AB
# rotameter $74 (BOM G03, read 2026-12-16); high: Alicat MC-10SLPM-D $1,705 (audit, 2026-12-16).
MFC = (74.0, 405.0, 1705.0)
PML_X3E = (6000.0, 12000.0, 18000.0)   # quote only; the BOM's H03 high case of $12,000 each (estimate)
PML_X3W = (4000.0, 8000.0, 12000.0)    # quote only (estimate)

URL_AUDIT = ("custom-ded/design/audit/bom_audited.csv line H03 (Alibaba via the lab Pi, 2026-12-16 23:25 UTC: "
             "Shenzhen YC-Mech NTO $3,250 'Delivery by Feb 28'; Zhengzhou Iris $2,000; Xinhong XHSF-2 $4,400-4,600; "
             "Wuhan CS TEC double feeder $6,499; Demark $3,385.52 'delivery by Mar 11')")
URL_NISTAR = ("https://www.made-in-china.com/showroom/886aef4cb417e822/product-detailrpLYVyvKSFkd/"
              "China-Rotary-Disk-Pneumatic-Powder-Feeder-Pem01.html (Nistar Pem01, $7,800, MOQ 1, read 2026-12-17)")
URL_NISTAR2 = ("https://www.made-in-china.com/showroom/886aef4cb417e822/product-detailxULYhNoCEFkI/"
               "China-Rotary-Disk-Pneumatic-Powder-Feeder-Pem02.html (Nistar Pem02, $8,200, read 2026-12-17)")
URL_AURORA = ("https://auroralaser.en.made-in-china.com/product/fwutTDSGuxkA/"
              "China-Powder-Feeder-for-Laser-Cladding-Machine.html (Nanjing Aurora, $9,302-15,503, read 2026-12-17)")
URL_GREEN = ("https://www.greenstone-tech.com/machinery-equipment/greenstone-gst-sf-series-high-precision-laser-"
             "powder-feeder-system-gas-carrier-type-sealed-hopper-optional-heating-agitation-for-laser-cladding-"
             "metal-3d-printing/ (GST-SF1/SF2: 1.5/2/3 L hoppers, 1-300 g/min, +/-1 %, quote only, read 2026-12-17)")
URL_LAB = ("https://www.sparkfun.com/load-cell-5kg-straight-bar-tal220b.html (TAL220B $15.50, read 2026-12-17); "
           "https://www.adafruit.com/product/4538 (NAU7802 $5.95, read 2026-12-17); "
           "https://www.pololu.com/product/2267 (NEMA 17 $35.12, read 2026-12-17); "
           "https://www.pololu.com/product/3138 (Tic T249 $54.95, read 2026-12-17); "
           "custom-ded/design/bom.csv line H05 (rest of the unit, estimate)")
URL_MFC = ("https://store.alicat.com/products/basis.js (BASIS controller 10 SLPM $405, read 2026-12-17); "
           "custom-ded/design/audit/bom_audited.csv line G03 (Dakota rotameter $74, Alicat MC-10SLPM-D $1,705, "
           "2026-12-16)")
URL_PML = ("https://www.powdermotionlabs.com/ (X3E 0.01-15 g/min, 200/500 mL, 24 VDC 150 mA; X3W 0.5-30 g/min, "
           "0.7/1.1/2.2 L; no price, quote only, read 2026-12-17)")
URL_UCD = ("https://escholarship.org/uc/item/0x2464vf (UC Davis thesis: a disc hopper with 5 m of hose was given a "
           "60 s dwell to reach steady state; read 2026-12-17)")
URL_COV = "custom-ded/pareto/subsystems/feeders/feedmodel.py (box coverage with rate floors, model)"

# ---- feeder types: per-hopper metrics (estimates unless the README's section 3 names a source) ---------------
# heel_g: powder a hopper cannot feed at a steady rate, g at 4.5 g/cm3 apparent (expected, [low, high]);
# rate: [floor, max] g/min for one hopper; response_s: settling to +/-5 % after a set-point step, at the nozzle
# with 1.5 m of hose (expected, [low, high]); cv_pct: short-term scatter, 1 sigma; kw: wall power per hopper.
TYPES = {
    "CN": dict(hopper_ml=1500, heel_g=70, heel_g_range=[20, 500], rate=[1.0, 300.0], response_s=20,
               response_s_range=[10, 60], cv_pct=2, weighs=False, kw=0.1),
    "LAB": dict(hopper_ml=150, heel_g=8, heel_g_range=[3, 20], rate=[0.03, 3.0], response_s=6,
                response_s_range=[3, 15], cv_pct=3, weighs=True, kw=0.03),
    "LABBIG": dict(hopper_ml=300, heel_g=12, heel_g_range=[4, 30], rate=[0.5, 8.0], response_s=6,
                   response_s_range=[3, 15], cv_pct=3, weighs=True, kw=0.03),
    "X3E": dict(hopper_ml=200, heel_g=15, heel_g_range=[5, 50], rate=[0.01, 15.0], response_s=3,
                response_s_range=[1, 10], cv_pct=2, weighs=False, kw=0.004),
    "X3W": dict(hopper_ml=700, heel_g=30, heel_g_range=[10, 100], rate=[0.5, 30.0], response_s=5,
                response_s_range=[2, 15], cv_pct=2, weighs=False, kw=0.12),
    "TWIN": dict(hopper_ml=1500, heel_g=70, heel_g_range=[20, 500], rate=[1.0, 150.0], response_s=20,
                 response_s_range=[10, 60], cv_pct=2, weighs=False, kw=0.1),
    "GTV": dict(hopper_ml=500, heel_g=40, heel_g_range=[10, 150], rate=[1.0, 100.0], response_s=20,
                response_s_range=[10, 60], cv_pct=2, weighs=True, kw=0.1),
    "9MP": dict(hopper_ml=4000, heel_g=300, heel_g_range=[100, 800], rate=[5.0, 200.0], response_s=30,
                response_s_range=[15, 90], cv_pct=3, weighs=False, kw=0.1),
    "VIB": dict(hopper_ml=100, heel_g=10, heel_g_range=[3, 30], rate=[0.02, 5.0], response_s=4,
                response_s_range=[1, 15], cv_pct=5, weighs=True, kw=0.03),
    "AUG": dict(hopper_ml=150, heel_g=20, heel_g_range=[10, 60], rate=[0.3, 10.0], response_s=8,
                response_s_range=[3, 20], cv_pct=8, weighs=True, kw=0.03),
    "US": dict(hopper_ml=20, heel_g=5, heel_g_range=[2, 15], rate=[0.005, 1.0], response_s=2,
               response_s_range=[1, 5], cv_pct=10, weighs=False, kw=0.01),
}
ATOMIZER_MASTERS = {"Al-50Cu", "Cu-30Mn"}    # made in the rePOWDER in 0.5-1 kg charges (alloy-discovery.md)
NOMINAL = {1: 0.0, 2: 0.0, 3: 0.047, 4: 0.40}  # alloy-discovery.md section 4, +/-0.5 wt%, no rate floors


def channel_metrics(types):
    """Function metrics for a set of feeders; types lists one feeder type per master (MASTERS order) or fewer."""
    t = [TYPES[k] for k in types]
    m = dict(channels=len(types), channel_types=types, hopper_ml=[x["hopper_ml"] for x in t],
             heel_g=[x["heel_g"] for x in t], rate_g_min=[x["rate"] for x in t],
             response_s=max(x["response_s"] for x in t),
             response_s_range=[max(x["response_s_range"][0] for x in t), max(x["response_s_range"][1] for x in t)],
             cv_pct=[x["cv_pct"] for x in t], weighs=[x["weighs"] for x in t], carrier="Ar")
    if len(types) >= 5:
        cov = coverage([x["rate"][0] for x in t[:5]], [x["rate"][1] for x in t[:5]])
        atom = [t[i]["heel_g"] for i, mname in enumerate(MASTERS) if mname in ATOMIZER_MASTERS]
        m.update(box_coverage_pct=round(100 * cov, 1), coverage_basis="model, rate floors, 6 g/min total",
                 heel_g_atomizer_lot=max(atom), heel_frac_lot=round(max(atom) / 500.0, 3),
                 minor_channels_ok=bool(cov >= 0.95))
    else:
        m.update(box_coverage_pct=round(100 * NOMINAL[len(types)], 1),
                 coverage_basis="nominal, alloy-discovery.md, no rate floors",
                 heel_g_atomizer_lot=max(x["heel_g"] for x in t), heel_frac_lot=round(max(x["heel_g"] for x in t) / 500.0, 3),
                 minor_channels_ok=False)
    return m


def fm(types, **k):
    d = dict(k)
    d.update(channel_metrics(types))
    return json.dumps(d, separators=(", ", ": "))


rows = []


def row(oid, area, label, cost, lead, hours, kw, compat, metrics, status, src, notes="",
        safety="yes (with powder handling)", read=T + " 04:19 UTC"):
    rows.append(dict(option_id=oid, area=area, label=label, cost_low=cost[0], cost_expected=cost[1],
                     cost_high=cost[2], lead_weeks_low=lead[0], lead_weeks_expected=lead[1],
                     lead_weeks_high=lead[2], build_hours=hours, wall_kw=kw, compat=compat,
                     function_metrics=metrics, safety_pass=safety, status=status, source_url=src,
                     read_utc=read, notes=notes))


SMALL_CN = ("unknown: the listings state no hopper volume, heel or 0-10 V input; disc feeders of this class have "
            "1.5-3 L hoppers (Greenstone GST-SF)")

# ---- the fast track's rows, re-read --------------------------------------------------------------------------
row("F-POW1", "feed", "1 commercial powder feeder (Chinese disc or scraper type)", imported(CN_FOB, 1), CN_LEAD, 12,
    0.15, "feed=powder", fm(["CN"], n_feeders=1, powder=True, diy=False, small_lot=SMALL_CN),
    "listing (low, expected: 2026-12-16); listing (high, live); duty and freight estimate",
    "; ".join([URL_AUDIT, URL_NISTAR, URL_GREEN]),
    "Fast track had $5,000/$8,000/$15,000 and 3/5/8 weeks (estimate from a range). Now the listed price x (1 + "
    "duty) + freight (L02's 0/25/50 %; $0/400/800; estimates). Alibaba not re-read: CAPTCHA on 2026-12-17.")
row("F-POW2", "feed", "2 commercial powder feeders (one dual-hopper unit, Greenstone GST-SF2 class)",
    imported(CN2_FOB, 1), CN_LEAD, 16, 0.2, "feed=powder",
    fm(["CN", "CN"], n_feeders=2, powder=True, diy=False, small_lot="poor: 2 x 1.5-3 L hoppers"),
    "listing (low, expected: 2026-12-16; high: live 2026-12-17); duty and freight estimate",
    "; ".join([URL_AUDIT, URL_AURORA, URL_GREEN]),
    "Fast track had $7,000/$12,000/$20,000 and 3/5/8 weeks (estimate, quote only). Greenstone is still quote only.")
row("F-POW2CN", "feed", "2 Chinese single-hopper disc feeders (0.5-1 L hoppers, Ar carrier, 0-10 V speed input)",
    imported(CN_FOB, 2), CN_LEAD, 16, 0.2, "feed=powder",
    fm(["CN", "CN"], n_feeders=2, powder=True, diy=False, small_lot=SMALL_CN),
    "listing (low, expected: 2026-12-16, not re-readable 2026-12-17); listing (high, live); duty and freight estimate",
    "; ".join([URL_AUDIT, URL_NISTAR, URL_NISTAR2, URL_GREEN]),
    "Fast track had $6,500/$6,500/$12,000 and 2/4/8 weeks. The NTO listing showed 'Delivery by Feb 28' when read "
    "on 2026-12-16 (10.5 weeks), not 4; duty and freight were not carried. The 0.5-1 L hopper is the BOM's "
    "assumption, not on any listing.")
row("F-POW4", "feed", "4 commercial powder feeders (two dual-hopper units)", imported(CN2_FOB, 2), CN_LEAD, 24, 0.4,
    "feed=powder", fm(["CN"] * 4, n_feeders=4, powder=True, diy=False, small_lot="poor: 4 x 1.5-3 L hoppers"),
    "listing (low, expected: 2026-12-16; high: live 2026-12-17); duty and freight estimate",
    "; ".join([URL_AUDIT, URL_AURORA]), "Fast track had $14,000/$24,000/$40,000 and 3/6/10 weeks (estimate).")
row("F-POW2LAB", "feed", "Lab-built 2-hopper powder feeder (stepper disc or auger, 50-200 mL hoppers for 0.5 kg "
    "atomizer lots)", add(scale(LAB_UNIT, 2), scale(MFC, 2), (200.0, 300.0, 600.0)), LAB_LEAD, 120, 0.2,
    "feed=powder", fm(["LAB", "LAB"], n_feeders=2, powder=True, diy=True, small_lot="good: sized for 0.5 kg lots"),
    "listing (bought parts, MFCs); estimate (machined parts, mixer)", "; ".join([URL_LAB, URL_MFC]),
    "Fast track had $1,500/$3,000/$6,000 and 2/3/5 weeks (estimate). Now 2 x BOM H05 units + 2 carrier MFCs + "
    "$200/300/600 of Y-mixer, fittings and MCU (estimate). Flow pulsation from sagging hoses (US 4540120).")

# ---- new options ---------------------------------------------------------------------------------------------
row("F-POW1LAB", "feed", "1 lab-built small-lot weighing feeder (BOM H05: stepper disc, 150 mL hopper on a load cell, "
    "sealed housing; no MFC)", LAB_UNIT, LAB_LEAD, LAB_H_FIRST, 0.03, "feed=powder",
    fm(["LAB"], n_feeders=1, powder=True, diy=True, small_lot="good: 150 mL hopper, heel measured by the load cell"),
    "listing (bought parts); estimate (rest)", URL_LAB,
    f"Bought parts read live: ${LAB_PARTS_READ:.2f}. The design's development unit; the building block of "
    "F-POW3CL, F-POW5MIX, F-POW5MIX1 and F-POW5LAB.")
row("F-POW3CL", "feed", "CuDED-1 as designed: 2 Chinese disc feeders + 1 lab-built weighing feeder (BOM H03 + H05)",
    add(imported(CN_FOB, 2), LAB_UNIT), CN_LEAD, 16 + LAB_H_FIRST, 0.23, "feed=powder",
    fm(["CN", "CN", "LAB"], n_feeders=3, powder=True, diy=True, n_lab=1, first_wall_feeder="bought disc feeder",
       build_hours_before_first_wall=16,
       small_lot="mixed: one 150 mL weighing feeder for an atomizer lot; two disc feeders with unstated hoppers"),
    "listing (2026-12-16 and live); estimate (lab unit's rest, duty, freight)",
    "; ".join([URL_AUDIT, URL_NISTAR, URL_LAB]),
    "Needs X-CH3 (a third carrier MFC and channel), which the BOM lacks.")
SETS = [
    ("F-POW5CN", "5 Chinese single-hopper disc feeders (Cu, Monel 400, Al-50Cu, Fe, Cu-30Mn)", ["CN"] * 5,
     imported(CN_FOB, 5), CN_LEAD, 40, dict(diy=False, small_lot="poor for the two atomizer masters"),
     "listing (2026-12-16 and live); duty and freight estimate", "; ".join([URL_AUDIT, URL_NISTAR, URL_GREEN, URL_COV]),
     "Plus X-CH5. At a 1 g/min floor (Greenstone GST-SF's published range) the solute channels can't run at the "
     "0.03-2.7 g/min the box needs at 6 g/min total, so it reaches under 1 % of the box (model)."),
    ("F-POW6DUAL", "3 Chinese dual-hopper disc feeders (6 hoppers, one spare)", ["CN"] * 5, imported(CN2_FOB, 3),
     CN_LEAD, 36, dict(diy=False, small_lot="poor: 6 x 1.5-3 L hoppers"),
     "listing (2026-12-16 and live); duty and freight estimate", "; ".join([URL_AUDIT, URL_AURORA, URL_COV]),
     "Plus X-CH5 (one hopper idle). Same rate-floor limit as F-POW5CN."),
    ("F-POW5MIX", "Buy two, build three: 2 Chinese disc feeders (Cu, Monel 400) + 3 lab-built weighing feeders "
     "(Al-50Cu, Fe, Cu-30Mn)", ["CN", "CN", "LAB", "LAB", "LAB"], add(imported(CN_FOB, 2), scale(LAB_UNIT, 3)),
     CN_LEAD, 16 + LAB_H_FIRST + 2 * LAB_H_COPY, dict(diy=True, n_lab=3, small_lot="good for the atomizer lots"),
     "listing (2026-12-16 and live); estimate (lab units' rest, duty, freight)",
     "; ".join([URL_AUDIT, URL_NISTAR, URL_LAB, URL_COV]),
     "Plus X-CH5. Monel on a disc feeder with a 1 g/min floor can't make 0.5-11 wt% Ni at 6 g/min total, so "
     "about 65 % of the box (model)."),
    ("F-POW5MIX1", "Buy one, build four: 1 Chinese disc feeder (Cu base, and the first walls) + 4 lab-built "
     "weighing feeders (Monel 400, Al-50Cu, Fe, Cu-30Mn)", ["CN", "LAB", "LAB", "LAB", "LAB"],
     add(imported(CN_FOB, 1), scale(LAB_UNIT, 4)), CN_LEAD, 8 + LAB_H_FIRST + 3 * LAB_H_COPY,
     dict(diy=True, n_lab=4, small_lot="good: every solute master, including both atomizer lots, in a 150 mL "
          "weighing feeder"),
     "listing (2026-12-16 and live); estimate (lab units' rest, duty, freight)",
     "; ".join([URL_AUDIT, URL_NISTAR, URL_LAB, URL_COV]),
     "Plus X-CH5. The bought disc feeder carries the first walls (one alloy at 6-15 g/min) and later the Cu base "
     "(1.4-5.9 g/min); the four lab-built feeders, one design, carry the solutes at 0.03-2.7 g/min. They are not "
     "on the first wall's critical path."),
    ("F-POW5LAB", "Build five: 5 lab-built weighing feeders (one design, two groove sizes: 0.03-3 and 0.5-8 g/min)",
     ["LABBIG", "LAB", "LAB", "LAB", "LAB"], scale(LAB_UNIT, 5), LAB_LEAD,
     LAB_H_FIRST + 4 * LAB_H_COPY + LAB_H_GROOVE, dict(diy=True, n_lab=5, n_lab_designs=2, small_lot="good"),
     "listing (bought parts); estimate (rest)", "; ".join([URL_LAB, URL_COV]),
     "Plus X-CH5. The first wall then depends on a lab-built feeder (the fast track's F-POW2LAB case: 28.5 weeks, "
     "risk 0.46)."),
    ("F-POW5PML", "5 Powder Motion Labs feeders: 1 X3W (Cu) + 4 X3E (Monel 400, Al-50Cu, Fe, Cu-30Mn)",
     ["X3W", "X3E", "X3E", "X3E", "X3E"], add(scale(PML_X3W, 1), scale(PML_X3E, 4)), (4, 8, 16), 40,
     dict(diy=False, small_lot="good: 200/500 mL (X3E), 0.7 L (X3W)"), "quote only; estimate (price, lead)",
     "; ".join([URL_PML, URL_COV]),
     "No public price: X3E at the BOM's H03 high-case estimate of $12,000 each, X3W $8,000 (estimates). 'Near-instant' "
     "on and off per the maker (no figure). Plus X-CH5."),
    ("F-POW6TWIN", "3 Oerlikon Metco Twin 150 volumetric disc feeders (6 hoppers)", ["TWIN"] * 5,
     (45000.0, 75000.0, 120000.0), (6, 12, 20), 36, dict(diy=False, small_lot="poor: thermal-spray hoppers"),
     "quote only; estimate",
     "https://www.oerlikon.com/ecoma/files/20160602_Metco_PR_Twin150.pdf (two hoppers, UDP/IP or PROFIBUS, no price, "
     "read 2026-12-17); https://www.oerlikon.com/metco/en/products-services/coating-equipment/thermal-spray/feeders/ "
     "(no specs or prices, read 2026-12-17); " + URL_COV,
     "$15,000-40,000 per twin unit (estimate, no public price); hopper volume and rate floor are not on the pages "
     "read (1 g/min assumed, estimate). Plus X-CH5."),
    ("F-POW5GTV", "5 GTV PF disc feeders with 0.5 L hoppers (no stirrer), one line each", ["GTV"] * 5,
     (50000.0, 75000.0, 125000.0), (6, 10, 16), 40, dict(diy=False, small_lot="fair: 0.5 L hopper option; a scale "
                                                          "on the PLC version"),
     "quote only; estimate",
     "https://www.gtv-mbh.de/en/equipment-technology/feeding-systems.html (disc, 0.5/1.5/5/8 L hoppers, S7 PLC with "
     "a scale, no price, read 2026-12-17); " + URL_COV,
     "$10,000-25,000 per line (estimate, no public price). Rate floor not published (1 g/min assumed, estimate). "
     "Plus X-CH5."),
    ("F-USED9MP", "Used Sulzer Metco 9MP fluidized-bed feeders (thermal spray), one per channel", ["9MP"] * 5,
     (5000.0, 42495.0, 50000.0), (1, 2, 4), 60, dict(diy=False, used=True, small_lot="poor: fluidized bed"),
     "used listing (2026-12-16); estimate (low, rates, heel)",
     "custom-ded/design/used-market.csv (eBay 198728031194, Sulzer Metco 9MP pre-owned $8,499, read 2026-12-16); "
     "https://surplusrecord.com/listing/sulzer-metco-60c-powder-feeder-unit-1009448/ (Metco 60C $1,000, sold, read "
     "2026-12-17 via the lab Pi); " + URL_COV,
     "Five at the eBay price; low: five older Metco units at the 60C's $1,000 (sold). Fails the rate floor and "
     "the small-lot need."),
    ("F-POW5VIB", "5 lab-built vibratory feeders (small hopper over a vibrating channel, on a load cell)",
     ["VIB"] * 5, (1000.0, 2000.0, 4000.0), LAB_LEAD, 220, dict(diy=True, n_lab=5, n_lab_designs=1, small_lot="good"),
     "estimate",
     "https://www.aliexpress.us/w/wholesale-laser-cladding-powder-feeder.html (generic electromagnetic vibrating "
     "feeders $157.79-207.19, not sealed for argon, read 2026-12-17 via the lab Pi); " + URL_COV,
     "$200/400/800 per unit (estimate). Rate drifts with hopper level and humidity, so it needs the load cell; "
     "the argon-tight housing around a vibrating tray is the hard part."),
    ("F-POW5AUG", "5 lab-built micro-auger (screw) feeders on load cells", ["AUG"] * 5, (1000.0, 2000.0, 4000.0),
     LAB_LEAD, 220, dict(diy=True, n_lab=5, n_lab_designs=1, small_lot="fair: powder held in the flights"),
     "estimate",
     "https://www.aliexpress.us/w/wholesale-laser-cladding-powder-feeder.html (screw-conveyor feeders 20-120 rpm "
     "$29.99-59.99, read 2026-12-17 via the lab Pi); " + URL_COV,
     "An auger delivers one flight per turn; at 0.03-0.3 g/min that pulse lasts seconds, so its usable floor is "
     "taken as 0.3 g/min (estimate)."),
    ("F-POW5US", "2 Chinese disc feeders (Cu, Monel 400) + 3 lab-built ultrasonic capillary feeders (Al-50Cu, Fe, "
     "Cu-30Mn)", ["CN", "CN", "US", "US", "US"], add(imported(CN_FOB, 2), (600.0, 1500.0, 3000.0)), CN_LEAD, 166,
     dict(diy=True, n_lab=3, small_lot="good, but 20 mL hoppers need refills"),
     "listing (disc feeders); estimate (ultrasonic units)", "; ".join([URL_AUDIT, URL_COV]),
     "Ultrasonic capillary feeders $200/500/1,000 each (estimate). Their 1 g/min top is marginal for Al-50Cu at "
     "9.5 wt% Al (1.1 g/min)."),
]
# Which feeder prints the first walls (one alloy, 6-15 g/min), and the build hours that must come before them.
# The fast track's model charges a lab-built feeder's risk, density and commissioning to the first wall and puts
# every build hour before it; for the mixed sets only the bought feeder is on that path (estimate of hours).
FIRST_WALL = {"F-POW5CN": ("bought disc feeder", 40), "F-POW6DUAL": ("bought disc feeder", 36),
              "F-POW5MIX": ("bought disc feeder", 16), "F-POW5MIX1": ("bought disc feeder", 8),
              "F-POW5LAB": ("lab-built feeder, large groove", LAB_H_FIRST + LAB_H_GROOVE),
              "F-POW5PML": ("bought X3W", 40), "F-POW6TWIN": ("bought Twin 150", 36),
              "F-POW5GTV": ("bought GTV PF", 40), "F-USED9MP": ("used 9MP", 60),
              "F-POW5VIB": ("lab-built vibratory feeder", 100), "F-POW5AUG": ("lab-built auger", 100),
              "F-POW5US": ("bought disc feeder", 16)}
for oid, label, types, cost, lead, hours, extra, status, src, notes in SETS:
    kw = round(sum(TYPES[t]["kw"] for t in types), 3)
    fw, fw_h = FIRST_WALL[oid]
    row(oid, "feed", label, cost, lead, hours, kw, "feed=powder",
        fm(types, n_feeders=len(types) if oid not in ("F-POW6DUAL", "F-POW6TWIN") else 6, powder=True,
           first_wall_feeder=fw, build_hours_before_first_wall=fw_h, **extra),
        status, src, notes)

# ---- derived lines for the mixing hardware --------------------------------------------------------------------
row("X-CH3", "derived", "Third feeder channel: one more carrier MFC, I/O (USB stepper controller or 0-10 V) and "
    "hose; the BOM's G03 has two carrier MFCs", add(MFC, (50.0, 100.0, 200.0), (20.0, 50.0, 100.0)), (1, 2, 3), 6,
    0.01, "when=feeders>=3", json.dumps(dict(channels_added=1)), "listing (MFC); estimate (I/O, hose)", URL_MFC,
    "Needed by F-POW3CL.", safety="yes")
row("X-CH5", "derived", "Five-channel set: 3 more carrier MFCs (Alicat BASIS 10 SLPM), a 5-inlet Y-mixer ahead of "
    "the 1-to-4 splitter (lab-made), I/O for channels 3-5, hoses and fittings",
    add(scale(MFC, 3), (150.0, 300.0, 600.0), (100.0, 200.0, 400.0), (50.0, 100.0, 250.0)), (1, 2, 3), 16, 0.02,
    "when=feeders>=5", json.dumps(dict(channels_added=3, mixer_inlets=5)),
    "listing (MFCs); estimate (mixer, I/O, hoses)",
    URL_MFC + "; custom-ded/design/bom.csv line H04 (1-to-4 splitter and Y mixer, $200, estimate); "
    "https://www.made-in-china.com/products-search/hot-china-products/Laser_Cladding_Powder_Splitter.html (no "
    "powder splitter listed, read 2026-12-17)",
    "The 5-inlet mixer replaces H04's Y-mixer (lab-made, 316L, estimate $150/300/600); I/O $100/200/400 and hoses "
    "$50/100/250 (estimates).", safety="yes")

# ---- feedstocks: the five masters ------------------------------------------------------------------------------
POWDER_DUTY, POWDER_FREIGHT = DUTY, (0.0, 150.0, 300.0)   # courier for 5-10 kg of powder from China (estimate)
RUN = (10.0 + 30.0 + 50.0, 17.5 + 4.5 * 17.0 + 100.0, 25.0 + 6.0 * 30.2 + 150.0)   # one atomizer run (twin.py)
FEED = [
    dict(master="Cu", channel="base (balance)", rate_need_g_min="1.4-5.9", source="buy", lot_kg=5,
         seller_low="SaiShu Technology (Made-in-China)", price_low_usd_kg=26.0, moq_low_kg=5,
         seller_exp="Atlantic Equipment Engineers CU-115-S (US stock)", price_exp_usd_kg=324.0, moq_exp_kg=0.5,
         size_cut="150-50 um (AEE); not stated (SaiShu)", route="gas atomized, spherical",
         lot_usd=(5 * 26.0, 5 * 324.0 + 50.0, 5 * 324.0 + 150.0), lead_weeks="1 (AEE, UPS); 2-6 from China (estimate)",
         rho_true=8.96, rho_apparent="4.9-5.4 (estimate, 55-60 % of true)",
         atomizer="yes, 215 C margin at 1,300 C, but hard: poor wetting, viewport fogging (feedstock.md)",
         notes="99.5 % Cu; AEE asks 500 g minimum and says quantities may be limited. Reflective: catchment differs "
               "from the alloys, so calibrate per master.",
         url="https://micronmetals.com/product/copper-powder-spherical-2/ ($324.00 for 1 kg, 150-50 um, read "
             "2026-12-17); https://www.made-in-china.com/products-search/hot-china-products/Spherical_Copper_Powder.html "
             "(SaiShu $26-42/kg, 5 kg MOQ; Rheniumet $20-30/kg, 10 kg MOQ; read 2026-12-17)"),
    dict(master="Monel 400", channel="Ni carrier", rate_need_g_min="0.045-2.7", source="buy", lot_kg=10,
         seller_low="Shandong Titanium Nickel Special Steel (Made-in-China)", price_low_usd_kg=65.50, moq_low_kg=10,
         seller_exp="same listing, top of range", price_exp_usd_kg=68.20, moq_exp_kg=10,
         size_cut="not stated: ask for 45-150 um", route="not stated (ask for gas atomized)",
         lot_usd=(10 * 65.50, 10 * 68.20 * 1.25 + 150.0, 10 * 68.20 * 1.5 + 300.0),
         lead_weeks="2-6 (estimate)", rho_true=8.80, rho_apparent="4.8-5.3 (estimate)",
         atomizer="no: liquidus above the rePOWDER's 1,300 C ceiling (alloy-discovery.md)",
         notes="Density within 2 % of Cu, so little density segregation in the stream; Ni comes pre-alloyed, avoiding "
               "the unmelted elemental Ni of Williams et al. 2025.",
         url="https://www.made-in-china.com/products-search/hot-china-products/Monel_400_Powder.html ($65.50-68.20/kg, "
             "10 kg MOQ, read 2026-12-17; the audit's listing of 2026-12-17 00:24 UTC)"),
    dict(master="Al-50Cu", channel="Al carrier", rate_need_g_min="0.06-1.14", source="atomize", lot_kg=1,
         seller_low="no powder listing found (Made-in-China, AEE)", price_low_usd_kg=None, moq_low_kg=None,
         seller_exp="rePOWDER run, 1 kg charge of Al and Cu", price_exp_usd_kg=None, moq_exp_kg=None,
         size_cut="45-150 um sieved from the run", route="ultrasonic atomization in-house",
         lot_usd=RUN, lead_weeks="1-3 (atomizer schedule, estimate)", rho_true=4.15,
         rho_apparent="2.3-2.5 (estimate)",
         atomizer="yes: liquidus about 600 C (alloy-discovery.md, estimate)",
         notes="Half the density of the other masters: a premixed hopper would segregate, its own feeder doesn't; per "
               "disc turn it delivers about half the mass, and its particles follow the gas, so calibrate its catchment. "
               "Al-rich combustible dust (NFPA 484). Brittle intermetallic (theta Al2Cu).",
         url="https://www.made-in-china.com/products-search/hot-china-products/Copper_Aluminum_Alloy_Powder.html (none, "
             "read 2026-12-17); custom-ded/compare/twin.py (charge $10-25/kg, argon 3-6 m3 at $10-30.2, consumables "
             "$50-150 a run, estimates)"),
    dict(master="Fe", channel="Fe carrier", rate_need_g_min="0.03-0.27", source="buy", lot_kg=2,
         seller_low="Shanghai Laiwu (Made-in-China), 15-45 um only", price_low_usd_kg=4.50, moq_low_kg=1,
         seller_exp="MSE Supplies MSE PRO pure Fe, 45-105 um (MP0412)", price_exp_usd_kg=274.95, moq_exp_kg=1,
         size_cut="45-105 um (MSE; 45-150 um on request); 15-45 um (Laiwu)", route="gas atomized, spherical",
         lot_usd=(2 * 4.50, 2 * 274.95 + 50.0, 2 * 274.95 * 1.5 + 100.0), lead_weeks="MSE out of stock at the read; "
         "2-6 (estimate)", rho_true=7.87, rho_apparent="4.3-4.7 (estimate)",
         atomizer="no: melts at 1,538 C, above the 1,300 C ceiling",
         notes="The smallest flow of the five (0.03-0.27 g/min at 6 g/min total): the channel that sets the feeder's "
               "rate floor. Blending it 1:9 with Cu powder (densities 7.9 and 9.0) would raise that tenfold.",
         url="https://www.msesupplies.com/products/mse-pro-pure-iron-fe-metal-powder-for-additive-manufacturing-3d-"
             "printing-2.js ($274.95 per kg 45-105 um, not available; $307.95 0-25 um; read 2026-12-17); "
             "https://www.made-in-china.com/products-search/hot-china-products/Spherical_Iron_Powder.html (Laiwu "
             "$2.80-4.50/kg 15-45 um, read 2026-12-17)"),
    dict(master="Cu-30Mn", channel="Mn carrier", rate_need_g_min="0.1-0.8", source="atomize", lot_kg=1,
         seller_low="no Cu-Mn powder or CuMn30 master alloy listing with a price found", price_low_usd_kg=None,
         moq_low_kg=None, seller_exp="rePOWDER run, 1 kg charge of Cu and Mn", price_exp_usd_kg=None, moq_exp_kg=None,
         size_cut="45-150 um sieved from the run", route="ultrasonic atomization in-house", lot_usd=RUN,
         lead_weeks="1-3 (atomizer schedule, estimate)", rho_true=8.35, rho_apparent="4.6-5.0 (estimate)",
         atomizer="yes: liquidus about 880 C (alloy-discovery.md, estimate)",
         notes="Mn oxidizes and evaporates: store under argon, check Mn by ICP per lot, and measure Mn loss in the pool. "
               "Mn powder is combustible (BOM P04 note).",
         url="https://www.made-in-china.com/products-search/hot-china-products/Copper_Manganese_Alloy_Powder.html "
             "(none, read 2026-12-17); https://www.made-in-china.com/products-search/hot-china-products/"
             "Copper_Manganese_Master_Alloy.html (none, read 2026-12-17)"),
]
FCOLS = ["master", "channel", "rate_need_g_min", "source", "lot_kg", "seller_low", "price_low_usd_kg", "moq_low_kg",
         "seller_exp", "price_exp_usd_kg", "moq_exp_kg", "size_cut", "route", "lot_usd_low", "lot_usd_expected",
         "lot_usd_high", "lead_weeks", "rho_true_g_cm3", "rho_apparent_g_cm3", "atomizer", "notes", "url", "read_utc"]
with open(HERE / "feedstocks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=FCOLS)
    w.writeheader()
    for d in FEED:
        lo, ex, hi = (round(x, 2) for x in d["lot_usd"])
        w.writerow({**{k: d.get(k) for k in FCOLS if k in d}, "lot_usd_low": lo, "lot_usd_expected": ex,
                    "lot_usd_high": hi, "rho_true_g_cm3": d["rho_true"], "rho_apparent_g_cm3": d["rho_apparent"],
                    "read_utc": T + " 04:19-04:23 UTC"})
masters = add(*[tuple(x) for x in (d["lot_usd"] for d in FEED)])
row("X-CONS-POWDER", "derived", "Consumables to the first wall, powder routes (5-10 kg gas-atomized Cu-alloy or Cu "
    "powder, argon, substrates)", (800.0, 1500.0, 3000.0), (1, 2, 4), 0, 0.0, "when=powder", "{}",
    "estimate (unchanged); powder prices in feedstocks.csv", "custom-ded/pareto/subsystems/feeders/feedstocks.csv",
    "Kept at the fast track's numbers: a bought CuNi or NAB lot still has no public price (BOM P02). The five-master "
    "campaign's first lots are X-MASTERS5.", safety="yes")
row("X-MASTERS5", "derived", "First lots of the five masters: Cu 5 kg, Monel 400 10 kg, Fe 2 kg bought; Al-50Cu and "
    "Cu-30Mn atomized in-house (one 1 kg charge each)", masters, (1, 3, 6), 8, 0.0, "when=feeders>=5", "{}",
    "listing (Cu, Monel, Fe); estimate (atomizer runs, freight, duty)",
    "custom-ded/pareto/subsystems/feeders/feedstocks.csv (sum of the lot prices)",
    "Replaces BOM P04's elemental Cu, Ni, Al, Fe and Mn (1-2 kg each, $300): alloy-discovery.md advises against "
    "elemental Ni, and elemental Al and Mn are combustible fine powders.", safety="yes")

with open(HERE / "options.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(f"options.csv: {len(rows)} rows; feedstocks.csv: {len(FEED)} rows; X-MASTERS5 {masters}")
