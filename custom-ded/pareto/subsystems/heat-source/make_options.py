"""Write options.csv for the heat-source study (issue 522) from the fast track's rows plus this study's live reads.

    python3 make_options.py        (standard library only, < 1 s; writes options.csv next to this file)

The fast track's H- rows and its circuit rows (FW-) are copied from ../../../fast-track/options.csv, then updated
with the reads logged in reads.csv (same option_id, compat and function_metrics keys; the fast track's numbers go in
`notes`). New options follow. Every number has a URL with its read date, a repo path, or the label "estimate".
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[2] / "fast-track" / "options.csv"
COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]

DUTY = 0.25          # import duty and brokerage on PRC-made lasers (estimate, as custom-ded/design/bom.csv L02;
                     # HTS 9013.20 not checked: the USITC lookup returned 403 on 2026-12-17)
FREIGHT = 300        # express freight for a 15-35 kg laser crate from China (estimate; both stores quote at checkout)
FREIGHT_SMALL = 250  # the same for a 12-16 kg air-cooled unit (estimate)
T = "2026-12-17"

# URLs read this session (reads.csv has the time of each)
SKY_RAYCUS = "https://alleriastore.com/products/raycus-fiber-laser"
SKY_JPT = "https://alleriastore.com/products/jpt-continuous-wave-fiber-lasers-800w-20000w"
SKY_MAX = "https://alleriastore.com/products/max-cw-fiber-lasers"
SKY_MAXAIR = "https://alleriastore.com/products/bfsc-series-fiber-laser"
SKY_BWT = "https://alleriastore.com/products/bwt-fiber-laser-source"
SKY_BWTAIR = "https://alleriastore.com/products/bwt-air-cooling-fiber-laser-source"
SKY_RAYAIR = "https://alleriastore.com/products/raycus-air-cooling-laser-source-for-welding"
SKY_RAYF = "https://alleriastore.com/products/raycus-f-series-lasers-high-speed-cutting"
SKY_IPG = "https://alleriastore.com/products/ipg-fiber-laser-source"
CLOUDRAY = "https://www.cloudraylaser.com/products/cloudray-1-5kw-2kw-3kw-raycus-single-module-cw-fiber-laser-source"
MAXWAVE = ("https://maxwavelaser.en.alibaba.com/product/1600487416100-913493242/New_Original_Fiber_Laser_Cutting_"
           "Machine_1000w_1500w_RFL_C1000_RFL_C1500_Raycus_laser_source.html")
RAYCUS_GUIDE = "https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf"
RAYCUS_C020H = "https://en.raycuslaser.com/view/2057.html"
RAYCUS_C025H = "https://en.raycuslaser.com/products/2000w-single-module-cw-fiber-laser.html"
RAYCUS_A1000D = "https://en.raycuslaser.com/products/1000w-medium-powered-fiber-delivered-direct-diode-lasers.html"
RAYCUS_B500D = "https://en.raycuslaser.com/products/RFL-B500D.html"
JPT_AIR = "https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w"
JPT_RACK = "https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w"
NLIGHT = "https://www.nlight.net/s/nLIGHT_AFX_Series_Product_Sheet.pdf"
IPG_HP = "https://www.ipgphotonics.com/products/lasers/industrial-cw-fiber-lasers/high-power-fiber-lasers"
EL_RAYCUS = "https://opensanctions.org/entities/trade-csl-ffca79a12fc04ee112f3098fbfd2a1b7528a23a8fe66d04f768a9171/"
EVERLAST = "https://www.everlastgenerators.com/products/powertig-210ext"
PTA_IM = "https://m.indiamart.com/proddetail/plasma-transferred-arc-welding-system-14267009588.html"
NUBURU = "https://www.semiconductor-today.com/news_items/2026/sep/nuburu-160926.shtml"
BWT_BLUE = "https://www.bwt-bj.com/en/content/details24_6995.html"
DUTY_NOTE = "expected and high include +25 % import duty and brokerage on the laser price (estimate, as bom.csv L02)"


def r0(x):
    return int(round(x))


def fm(base, **extra):
    d = dict(base)
    d.update(extra)
    return json.dumps(d)


def laser_fm(p, anti_hr=False, used=False, **extra):
    base = {"kind": "laser", "route_key": "laser_ir", "melt_source": "IR1070", "p_max_w": p, "anti_hr": anti_hr,
            "commission_weeks": [2, 4, 8], "used": used}
    return fm(base, **extra)


def main():
    ft = {r["option_id"]: r for r in csv.DictReader(open(FT, newline=""))}
    keep = [k for k in ft if k.startswith("H-")] + ["FW-1PA35", "FW-NEW208", "FW-ATOMPANEL", "FW-NEW3PH"]
    rows = {k: dict(ft[k]) for k in keep}

    def ft_note(k):
        r = ft[k]
        return (f"fast track had ${int(float(r['cost_low'])):,}/${int(float(r['cost_expected'])):,}/"
                f"${int(float(r['cost_high'])):,}, {r['lead_weeks_low']}/{r['lead_weeks_expected']}/"
                f"{r['lead_weeks_high']} weeks, wall {r['wall_kw'] or 'n/a'} kW")

    def upd(k, **kv):
        old_fm = json.loads(rows[k]["function_metrics"])
        if "fm_extra" in kv:
            old_fm.update(kv.pop("fm_extra"))
            rows[k]["function_metrics"] = json.dumps(old_fm)
        rows[k].update({c: (str(v) if not isinstance(v, str) else v) for c, v in kv.items()})

    # ---------------------------------------------------------------- re-read fast-track rows (same ids and keys)
    lo, ex, hi = 2078 + FREIGHT, (3200 + 54.85) * (1 + DUTY), 4450 * (1 + DUTY)
    upd("H-IR1000", cost_low=r0(lo), cost_expected=r0(ex), cost_high=r0(hi), lead_weeks_low=3,
        lead_weeks_expected=5, lead_weeks_high=10.5, wall_kw=4.0,
        status="listing (low: Skyfire store; expected: Alibaba via lab Pi); listing 2026-12-16 (high: eBay); "
               "data sheet (input); + import duty (estimate)",
        source_url=(f"{SKY_RAYCUS} (RFL-C1000-CE $2,078, read {T}); {MAXWAVE} (RFL-C1000 $3,200, economy shipping "
                    f"$34.85-54.85, delivery Jan 24-Feb 28, supplier's average dispatch 16 days, read {T} via the lab "
                    "Pi); https://www.ebay.com/itm/365783905821 ($4,050 + $400 delivery, read 2026-12-16, "
                    f"custom-ded/design/bom.csv L01); input: {RAYCUS_GUIDE} (Raycus CW user guide table 5: C750 "
                    f"3,000 W, C1000 4,000 W maximum, 220 V +/-10 %, QBH 50 um, read {T}); Entity List: {EL_RAYCUS} "
                    f"(BIS Entity List from 2021-07-12, read {T}); {SKY_RAYAIR} (seller: FedEx entry of Raycus lasers "
                    f"not assured, read {T}); {DUTY_NOTE}; freight $300 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=(ft_note("H-IR1000") + " (JPT's 1 kW figure). Raycus's own 1 kW figure is 4.0 kW (3.5 kW in another "
               "guide version): with the rest of CuDED-1 at full power it no longer fits a new 40 A circuit; it fits "
               "with the heater managed (power-budget method). Raycus's current English site lists no 1 kW QBH "
               "module. Raycus is on the US Entity List: ask BYU's export-control office before ordering."),
        fm_extra={"wall_w_max": 4000, "supply_v": "220 +/-10 % (198-242)", "core_um": 50, "connector": "QBH",
                  "control": "RS-232/AD/Ethernet", "cooling_w": 3000, "water_lpm": 8, "entity_list": True,
                  "back_reflection": "none stated", "ships_from": "China"})

    upd("H-IR1000AHR",
        source_url=(ft["H-IR1000AHR"]["source_url"] + f"; re-checked {T}: no Chinese 1 kW anti-high-reflection "
                    f"listing found; Raycus's F-series for highly reflective metals starts at 3 kW ({SKY_RAYF}: "
                    f"RFL-3000S-F $4,924, three-phase 380 V, 8.5 kW, read {T}); nLIGHT's protected AFX-1000 is "
                    "row H-NLIGHT1000"),
        fm_extra={"back_reflection": "anti-HR option (estimate)", "entity_list": False})

    lo, ex, hi = 1536 + FREIGHT_SMALL, (1536 + FREIGHT_SMALL) * (1 + DUTY), (2273 + FREIGHT) * (1 + DUTY) + 500
    upd("H-IR800AC", cost_low=r0(lo), cost_expected=r0(ex), cost_high=r0(hi), lead_weeks_low=3,
        lead_weeks_expected=4, lead_weeks_high=6, wall_kw=2.8,
        status="listing (Skyfire store); data sheet (input); + import duty (estimate); shipping estimate",
        source_url=(f"{SKY_JPT} (YDFLC-800-L-A $1,536; table from JPT's manuals: 14 um, 5 m cable, 5 kHz, '200-240VAC "
                    f"external switching supply', 2,700 W typical, read {T}); {JPT_AIR} (JPT: 800 W, air-cooled, "
                    f"220 VAC, 2.8 kW maximum, 12 kg, read {T}); high: {SKY_MAXAIR} (MAX JFSC-800M $2,273, 48 VDC "
                    f"input, so + $500 for a DC supply, estimate, read {T}); {DUTY_NOTE}; freight $250 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=(ft_note("H-IR800AC") + " (price an estimate). Whether JPT's 'external switching supply' comes with "
               "the laser is not stated: ask the seller. 5 m armored cable only."),
        fm_extra={"wall_w_max": 2800, "supply_v": "200-240 (external supply)", "core_um": 14, "connector": "QBH",
                  "control": "AD", "mod_khz": 5, "cable_m": 5, "entity_list": False,
                  "back_reflection": "none stated", "ships_from": "China"})

    lo, ex, hi = 1989 + FREIGHT, (1989 + FREIGHT) * (1 + DUTY), (4699 + FREIGHT) * (1 + DUTY)
    upd("H-IR1500", label="IR fiber laser 1.5 kW CW, new Chinese (Raycus RFL-C1500 class), water-cooled",
        cost_low=r0(lo), cost_expected=r0(ex), cost_high=r0(hi), lead_weeks_low=2.5, lead_weeks_expected=4,
        lead_weeks_high=6, wall_kw=5.4,
        status="listing (Skyfire store, Cloudray); data sheet (input, handheld sibling); + import duty (estimate)",
        source_url=(f"{SKY_RAYCUS} (RFL-C1500-CE (RFL-C020-CE) $1,989, read {T}); {CLOUDRAY} (Raycus 1.5 kW for "
                    f"cutting, SKU FLS01RCRFLC020CE-CN, $4,699; China warehouse, 5-7 processing days, express 3-8 "
                    f"business days; warranty excludes back-reflection damage from copper and brass, read {T}); input: "
                    f"{RAYCUS_C020H} (RFL-C020H-CE, the handheld IQB sibling: '<5.4kW', 220 VAC, read {T}); "
                    f"Entity List: {EL_RAYCUS} (read {T}); {DUTY_NOTE}; freight $300 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=(ft_note("H-IR1500") + ". The 5.4 kW is the handheld IQB module's figure; the QBH module's own figure "
               "was not found. Raycus is on the US Entity List; MAX's 1.5 kW is row H-MAX1500X."),
        fm_extra={"wall_w_max": 5400, "supply_v": "220", "core_um": 50, "connector": "QBH", "entity_list": True,
                  "back_reflection": "none stated (Cloudray's warranty excludes copper back-reflection damage)",
                  "ships_from": "China"})

    lo, ex, hi = 2364 + FREIGHT, (3348 + FREIGHT) * (1 + DUTY), (7599 + FREIGHT) * (1 + DUTY)
    upd("H-IR2000", label="IR fiber laser 2 kW CW, new Chinese (BWT/JPT/MAX/Raycus class), water-cooled",
        cost_low=r0(lo), cost_expected=r0(ex), cost_high=r0(hi), lead_weeks_low=2.5, lead_weeks_expected=4,
        lead_weeks_high=6, wall_kw=6.0,
        status="listing (Skyfire store, Cloudray); data sheet (input); + import duty (estimate)",
        source_url=(f"{SKY_BWT} (BWT 2000 W $2,364; BFL-CW2000 6.0 kW, single phase 220 V, read {T}); {SKY_MAX} "
                    f"(MAX MFSC-2000X $3,348, read {T}); {SKY_JPT} (JPT YDFLC-2000-L2-W $2,797, 6 kW, external DC "
                    f"supply, read {T}); {SKY_RAYCUS} (Raycus RFL-C2000S-CE $3,545, read {T}); {CLOUDRAY} (Raycus "
                    f"2 kW $7,599, read {T}); input: {JPT_RACK} (6 kW, read {T}), {RAYCUS_C025H} ('<6.5kW', read {T}); "
                    f"{DUTY_NOTE}; freight $300 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=(ft_note("H-IR2000") + ". At 6.0 kW it fits one 231 V phase of the interlocked atomizer panel (c'), "
               "not a 208 V 40 or 50 A circuit with the rest of the machine."),
        fm_extra={"wall_w_max": 6000, "supply_v": "220", "connector": "QBH", "entity_list": False,
                  "back_reflection": "none stated", "ships_from": "China"})

    upd("H-IR500",
        source_url=(ft["H-IR500"]["source_url"] + f"; input re-read {T}: {JPT_RACK} (YDFLC-500-L2-W 1.8 kW); no "
                    f"500 W listing at the Skyfire store, where 1 kW sources list at $1,123-2,078 ({SKY_BWT}, "
                    f"{SKY_RAYCUS}, read {T})"),
        notes=(ft["H-IR500"]["notes"] + " Re-read 2026-12-17: a 500 W source no longer costs less than a 1 kW one "
               "(1 kW lists at $1,123-2,078), so this row's price estimate is high; it is under-powered for pads anyway."),
        fm_extra={"wall_w_max": 1800, "entity_list": False})

    for k in ("H-IPG500AC", "H-IPG2000"):
        upd(k, notes=(ft[k]["notes"] + f" Not re-read {T}: used IPG listings are on eBay (403 to the runner and the "
                      "lab Pi) or gone."), fm_extra={"entity_list": False})
    upd("H-IPG1000", status="used listing (2026-12-16; gone by 2026-12-17: 410); estimate (low, high)",
        source_url=(ft["H-IPG1000"]["source_url"] + f"; re-read {T}: the machineseeker listing returns 410 gone; "
                    "a search snippet shows a used IPG YLS-1000-S2T-TR at $9,500 (https://igam.com/product/"
                    "ipg-photonics-yls-1000-s2t-tr-ytterbium-laser-system-used/, Cloudflare 403 to the runner and "
                    "the lab Pi); a new YLR-1000-U-K is row H-IPG1000NEW"),
        notes=ft["H-IPG1000"]["notes"] + " IPG gives 200-240 V and generic back-reflection protection. Web search 2026-12-17 05:08 UTC: a 2019 YLR-1000-X source asked $5,525 (was $6,500) with emission unconfirmed (eBay item 365891439878); a 2011 YLR-1000-MM-WC cutting system $10,000 (igam, sold).",
        fm_extra={"entity_list": False, "supply_v": "200-240", "back_reflection": "generic protection claimed"})

    upd("H-BLUE500",
        source_url=(ft["H-BLUE500"]["source_url"] + f"; re-read {T}: {RAYCUS_B500D} (500 W, 430-470 nm, 400 um, "
                    f"220 VAC single phase, air-cooled, RS-232/AD, no price); {BWT_BLUE} (BWT 500 W and 800 W at "
                    f"200 um, quote only); {NUBURU} (Nuburu: a 'dual-use defense & security' company, blue lasers "
                    f"through its Lyocon unit); Raycus Entity List: {EL_RAYCUS}"),
        notes=(ft["H-BLUE500"]["notes"] + " The row's model, Raycus RFL-B500D, comes from an Entity-List maker; "
               "BWT's 500-800 W blue is the other Chinese source. No public price anywhere (2026-12-17)."),
        fm_extra={"entity_list": True, "supply_v": "220 +/-10 %", "core_um": 400})
    for k in ("H-BLUE200", "H-BLUE1000", "H-GREEN1000"):
        upd(k, notes=(ft[k]["notes"] + f" Not re-read {T} (quote only)." if ft[k]["notes"] else
                      f"Not re-read {T} (quote only)."))

    upd("H-TIG200", cost_low=1369,
        source_url=(f"{EVERLAST} (PowerTIG 210EXT with W375 water cooler, cart and torch kit $1,369 (was $1,419), "
                    f"free shipping; 240 V: I1max 23.5 A, I1eff 19 A; 210 A at 60 %, read {T}); "
                    + ft["H-TIG200"]["source_url"].split("; ", 1)[1]),
        read_utc=f"{T} 04:24 UTC",
        notes=(ft_note("H-TIG200") + ". The low is now the bundle with a water cooler and cart. "
               + ft["H-TIG200"]["notes"] + " Cold wire only: it cannot feed the atomizer's powder."))

    upd("H-PTA",
        source_url=(f"{PTA_IM} (200 A PTA system, 3-phase 420 V, INR 8,00,000, Chennai; another listed PTA machine "
                    f"INR 9,50,000 at 440 V 60 Hz, read {T}; $9,412 at about 85 INR/USD, estimate); "
                    + ft["H-PTA"]["source_url"].split("; ", 1)[1]),
        read_utc=f"{T} 04:25 UTC",
        notes=(ft_note("H-PTA") + ". " + ft["H-PTA"]["notes"] + " 420-440 V three-phase: the atomizer panel's "
               "400 V three-phase (c') or a new three-phase circuit; India freight and duty not included (estimate)."))

    for k in ("H-MIGP", "H-CMT-NEW", "H-CMT-USED"):
        upd(k, notes=(ft[k]["notes"] + f" Carried from the fast track, not re-read {T}: wire only, so not a "
                      "CuDED-1 heat source."))

    # ---------------------------------------------------------------- new options
    new = []

    def add(**kv):
        r = {c: "" for c in COLS}
        r.update({c: (str(v) if not isinstance(v, str) else v) for c, v in kv.items()})
        new.append(r)

    W = "family=laser;feed=powder|wire;route=ir;phases=1;cool=water"
    A = "family=laser;feed=powder|wire;route=ir;phases=1;cool=air"
    SAFE = "conditional (Class 1 enclosure, laser kit)"

    add(option_id="H-BWT1000W", area="heat_source",
        label="IR fiber laser 1 kW CW, BWT BFL-CW1000, water-cooled, 220 V single phase",
        cost_low=r0(1123 + FREIGHT), cost_expected=r0((1123 + FREIGHT) * (1 + DUTY)),
        cost_high=r0((3200 + 54.85) * (1 + DUTY)), lead_weeks_low=3, lead_weeks_expected=4, lead_weeks_high=6,
        build_hours=6, wall_kw=3.0, compat=W,
        function_metrics=laser_fm(1000, wall_w_max=3000, supply_v="220 (single phase)", core_um="14/20/25/50",
                                  connector="QBH", control="RS232/AD", mod_khz=5, cooling_w=2500, water_lpm=10,
                                  entity_list=False, back_reflection="none stated", ships_from="China"),
        safety_pass=SAFE, status="listing (Skyfire store); + import duty (estimate); shipping estimate",
        source_url=(f"{SKY_BWT} (variant '1000w welding' $1,123; BFL-CW1000: QBH, 14/20/25/50 um, single phase "
                    f"220 V, 3.0 kW, RS232/AD, 5 kHz, 2.5 kW of cooling at > 10 L/min plus 1.5-2 L/min for the QBH, "
                    f"14.5 kg; dispatch within 15 days, 2-year warranty, CIF or DDP, read {T}); high: {MAXWAVE} "
                    f"(Raycus 1 kW $3,200 + shipping, read {T} via the lab Pi); screening: "
                    f"https://www.opensanctions.org/search/?q=BWT+Beijing (no match, read {T}); {DUTY_NOTE}; "
                    "freight $300 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=("BWT (Beijing) is a diode and fiber laser maker; no back-reflection rating published. The voltage "
               "tolerance of the water-cooled model is not stated (BWT's air-cooled models say 220 +/-20 V). The "
               "variant is labeled 'welding': confirm a QBH with a 50 um core before ordering."))

    add(option_id="H-BWT1500W", area="heat_source",
        label="IR fiber laser 1.5 kW CW, BWT BFL-CW1500, water-cooled, 220 V single phase",
        cost_low=r0(1103 + FREIGHT), cost_expected=r0((1103 + FREIGHT) * (1 + DUTY)),
        cost_high=r0((4699 + FREIGHT) * (1 + DUTY)), lead_weeks_low=3, lead_weeks_expected=4, lead_weeks_high=6,
        build_hours=6, wall_kw=4.5, compat=W,
        function_metrics=laser_fm(1500, wall_w_max=4500, supply_v="220 (single phase)", core_um="20/25/50",
                                  connector="QBH", control="RS232/AD", mod_khz=5, cooling_w=3500, water_lpm=15,
                                  entity_list=False, back_reflection="none stated", ships_from="China"),
        safety_pass=SAFE, status="listing (Skyfire store); + import duty (estimate); shipping estimate",
        source_url=(f"{SKY_BWT} (variant '1500w welding' $1,103; BFL-CW1500: QBH, 20/25/50 um, single phase 220 V, "
                    f"4.5 kW, 3.5 kW of cooling at > 15 L/min, 17 kg, read {T}); high: {CLOUDRAY} (Raycus 1.5 kW "
                    f"$4,699, read {T}); {DUTY_NOTE}; freight $300 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=("Listed below the store's 1 kW BWT: treat the price as unconfirmed until the seller quotes it. 4.5 kW "
               "with the rest of CuDED-1 fits a new 208 V 50 A circuit with every load at full power, or the "
               "interlocked atomizer panel, but not a 40 A circuit even with the heater managed."))

    add(option_id="H-BWT1500W-2X", area="heat_source",
        label="Two BWT BFL-CW1500 1.5 kW sources, one kept as a spare against a back-reflection failure",
        cost_low=r0(2 * 1103 + 400), cost_expected=r0((2 * 1103 + 400) * (1 + DUTY)),
        cost_high=r0(2 * (4699 + FREIGHT) * (1 + DUTY)), lead_weeks_low=3, lead_weeks_expected=4,
        lead_weeks_high=6, build_hours=7, wall_kw=4.5, compat=W,
        function_metrics=laser_fm(1500, wall_w_max=4500, supply_v="220 (single phase)", core_um="20/25/50",
                                  connector="QBH", entity_list=False, back_reflection="none stated; spare on the shelf",
                                  spare=True, ships_from="China"),
        safety_pass=SAFE, status="listing (Skyfire store); + import duty (estimate); shipping estimate",
        source_url=(f"{SKY_BWT} ($1,103 each, read {T}); high: {CLOUDRAY} ($4,699 each, read {T}); {DUTY_NOTE}; "
                    "freight $400 for two (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes=("At these prices a spare source costs less than an anti-back-reflection option or a protected "
               "Western laser: a burned source is swapped in a day instead of waiting 3-6 weeks. The second unit is "
               "not powered, so the circuit sees one."))

    add(option_id="H-MAX1500X", area="heat_source",
        label="IR fiber laser 1.5 kW CW, MAX MFSC-1500X, water-cooled, 220 VAC -15/+10 %",
        cost_low=r0(1970 + FREIGHT), cost_expected=r0((1970 + FREIGHT) * (1 + DUTY)),
        cost_high=r0((4699 + FREIGHT) * (1 + DUTY)), lead_weeks_low=3, lead_weeks_expected=4, lead_weeks_high=6,
        build_hours=6, wall_kw=4.5, compat=W,
        function_metrics=laser_fm(1500, wall_w_max=4500, supply_v="220 -15/+10 % (187-242)", connector="QBH",
                                  mod_khz=5, entity_list=False, back_reflection="none stated", ships_from="China"),
        safety_pass=SAFE,
        status="listing (Skyfire store); estimate (input); + import duty (estimate); shipping estimate",
        source_url=(f"{SKY_MAX} (MFSC-1500X cutting $1,970, MFSC-1500C welding $1,773; MFSC 1-2 kW: 220 VAC -15 % to "
                    f"+10 % single phase, QBH (LOC), <= 5 kHz, read {T}); input 4.5 kW: estimate, as BWT's and JPT's "
                    f"1.5 kW ({SKY_BWT}, {SKY_JPT}, read {T}); MAX's site did not answer the runner or the lab Pi; "
                    f"screening: https://www.opensanctions.org/search/?q=Maxphotonics (no match, read {T}); "
                    f"{DUTY_NOTE}; freight $300 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes="The Skyfire store recommends MAX to US buyers in place of Raycus. Read the nameplate input before "
              "sizing the circuit.")

    add(option_id="H-JPT1500AC", area="heat_source",
        label="IR fiber laser 1.5 kW CW, air-cooled, JPT YDFLC-1500-L-A, no chiller",
        cost_low=r0(2403 + FREIGHT_SMALL), cost_expected=r0((2403 + FREIGHT_SMALL) * (1 + DUTY)),
        cost_high=r0((2652 + FREIGHT) * (1 + DUTY) + 500), lead_weeks_low=3, lead_weeks_expected=4,
        lead_weeks_high=6, build_hours=6, wall_kw=4.0, compat=A,
        function_metrics=laser_fm(1500, wall_w_max=4000, wall_w_typ_manual=5400, supply_v="200-240 (external supply)",
                                  core_um=20, connector="QBH", mod_khz=5, cable_m=5, entity_list=False,
                                  back_reflection="none stated", heat_to_room_w=2500, ships_from="China"),
        safety_pass=SAFE, status="listing (Skyfire store); data sheet (input); + import duty (estimate)",
        source_url=(f"{SKY_JPT} (YDFLC-1500-L-A $2,403; JPT manuals' table: 20 um, 5 m, '5400W typical', read {T}); "
                    f"{JPT_AIR} (JPT: 4 kW maximum, 220 VAC, 17 kg, read {T}); high: {SKY_MAXAIR} (MAX JFSC-1500M "
                    f"$2,652, 5.25 kW, 48 VDC input, + $500 DC supply, estimate, read {T}); {DUTY_NOTE}"),
        read_utc=f"{T} 04:19 UTC",
        notes=("JPT's page says 4 kW maximum; the manual table on the store says 5,400 W typical. At 4.0 kW it fits a "
               "40 A circuit only with the heater managed (31.1 of 32 A, power budget); at 5.4 kW it doesn't. Read "
               "the nameplate. Air-cooled: no water for the laser, but about 2.5 kW of heat into the room (estimate)."))

    add(option_id="H-BWT800AC", area="heat_source",
        label="IR fiber laser 800 W CW, air-cooled, BWT BFL-ACW10, with its power-supply module",
        cost_low=r0(1674 + FREIGHT_SMALL), cost_expected=r0((1674 + FREIGHT_SMALL) * (1 + DUTY)),
        cost_high=r0((2273 + FREIGHT) * (1 + DUTY) + 500), lead_weeks_low=3, lead_weeks_expected=4,
        lead_weeks_high=6, build_hours=6, wall_kw=3.0, compat=A,
        function_metrics=laser_fm(800, wall_w_max=3000, supply_v="220 +/-20 (200-240)", core_um=20, connector="QBH",
                                  control="RS232/AD", mod_khz=5, qbh_gas_lpm=5, entity_list=False,
                                  back_reflection="none stated", ships_from="China"),
        safety_pass=SAFE, status="listing (Skyfire store); + import duty (estimate); shipping estimate",
        source_url=(f"{SKY_BWTAIR} (BFL-ACW10 800 W $1,674: QBH 20 um, 12 m, single phase 220 +/-20 V, 3.0 kW, "
                    f"RS232/AD, 5 kHz, N2 or Ar to the QBH at >= 5 L/min, laser 16 kg + power-supply module 3 kg; "
                    f"BFL-ACW15 1.2 kW $2,068 at 5.0 kW, read {T}); high: {SKY_MAXAIR} (MAX JFSC-800M $2,273 + DC "
                    f"supply, read {T}); {DUTY_NOTE}; freight $250 (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes="The only 800 W air-cooled listing that states its own AC power-supply module and a range covering 208 V. "
              "Its QBH takes argon from the chamber supply.")

    add(option_id="H-JPT1000W", area="heat_source",
        label="IR fiber laser 1 kW CW, JPT YDFLC-1000-L2-W module, water-cooled, with a 57.5 VDC supply bought apart",
        cost_low=r0(1182 + FREIGHT_SMALL + 600), cost_expected=r0((1182 + FREIGHT_SMALL) * (1 + DUTY) + 900),
        cost_high=r0((1182 + FREIGHT_SMALL) * (1 + DUTY) + 1500), lead_weeks_low=3, lead_weeks_expected=4,
        lead_weeks_high=8, build_hours=10, wall_kw=3.2, compat=W,
        function_metrics=laser_fm(1000, wall_w_max=3200, supply_v="57.5 VDC module; AC supply bought apart",
                                  core_um=14, connector="QBH", mod_khz=10, cooling_w=2300, water_lpm=8,
                                  entity_list=False, back_reflection="none stated", ships_from="China"),
        safety_pass=SAFE, status="listing (Skyfire store); data sheet (input); estimate (DC supply); + import duty (estimate)",
        source_url=(f"{SKY_JPT} (YDFLC-1000-L2-W $1,182; '57.5VDC typical', 3 kW, '7kg, excluding DC power supply', "
                    f"8 L/min, 2.3 kW chiller, read {T}); {JPT_RACK} (3 kW maximum, read {T}); DC supply $600-1,500 and "
                    f"its 5-8 % loss (estimates); {DUTY_NOTE}"),
        read_utc=f"{T} 04:19 UTC",
        notes="A single-mode-class 14 um module: more back-reflection-sensitive than a 50 um multimode source, and the "
              "DC supply is lab-built. Dominated by H-BWT1000W.")

    add(option_id="H-IPG1000NEW", area="heat_source", label="IPG YLR-1000-U-K, new, water-cooled, 200-240 V",
        cost_low=r0(10977 + FREIGHT), cost_expected=r0((10977 + FREIGHT) * (1 + DUTY)), cost_high=20000,
        lead_weeks_low=3, lead_weeks_expected=4, lead_weeks_high=8, build_hours=6, wall_kw=2.5, compat=W,
        function_metrics=laser_fm(1000, anti_hr=True, wall_w_max=2500, supply_v="200-240", connector="QBH",
                                  entity_list=False, back_reflection="generic protection claimed", ships_from="China"),
        safety_pass=SAFE,
        status="listing (Skyfire store, low); estimate (input, high); + import duty (estimate)",
        source_url=(f"{SKY_IPG} (YLR-1000-U-K $10,977; YLR-1500-U-K $12,197, read {T}); {IPG_HP} ('>40% Energy "
                    f"Efficiency', 'back reflection protection', read {T}); wall 2.5 kW = 1 kW / 0.40 (estimate, as "
                    "custom-ded/design/power_budget.py); high: custom-ded/design/bom.csv L01 high (a protected Western "
                    f"1 kW, estimate $20,000); duty applied as if PRC-shipped (estimate)"),
        read_utc=f"{T} 04:19 UTC",
        notes="Country of manufacture of the store's unit not stated. anti_hr is set for IPG's stated protection, "
              "which publishes no limit (safety README 1.6).")

    add(option_id="H-NLIGHT1000", area="heat_source",
        label="nLIGHT AFX-1000, new, water-cooled, hardware back-reflection protection (US maker)",
        cost_low=15000, cost_expected=20000, cost_high=30000, lead_weeks_low=6, lead_weeks_expected=10,
        lead_weeks_high=16, build_hours=6, wall_kw=3.0, compat=W,
        function_metrics=laser_fm(1000, anti_hr=True, wall_w_max=3000, supply_v="200-240 (single phase)",
                                  connector="QBH", control="hardware/RS-232/Ethernet", mod_khz=100, entity_list=False,
                                  back_reflection="hardware protection claimed", ships_from="US"),
        safety_pass=SAFE, status="estimate (quote only); data sheet (supply, protection)",
        source_url=(f"{NLIGHT} (AFX-1000/1500: 'Hardware-based back-reflection protection', 200-240 VAC single "
                    f"phase, water, QBH, <= 100 kHz, no consumption, read {T}); price: custom-ded/design/bom.csv L01 "
                    "high ($20,000, estimate); wall 3.0 kW (estimate)"),
        read_utc=f"{T} 04:17 UTC", notes="Quote only; the lab has not asked (public-repo rule: no quotes requested).")

    add(option_id="H-DD1000A", area="heat_source",
        label="Direct-diode laser 1 kW, 915 nm, fiber-coupled (QBH, 300 um), air-cooled (Raycus RFL-A1000D)",
        cost_low=3000, cost_expected=6000, cost_high=10000, lead_weeks_low=4, lead_weeks_expected=8,
        lead_weeks_high=14, build_hours=6, wall_kw=2.5, compat=A,
        function_metrics=laser_fm(1000, wall_w_max=2500, supply_v="220 +/-10 % (single phase)", core_um=300,
                                  connector="QBH", control="AD", mod_khz=5, entity_list=True,
                                  back_reflection="no gain fiber to amplify a return (estimate)", ships_from="China"),
        safety_pass=SAFE, status="estimate (quote only); data sheet (output, supply, cooling)",
        source_url=(f"{RAYCUS_A1000D} (RFL-A1000D: 1,000 W, 915 +/-10 nm, CW/modulated 50 Hz-5 kHz, QBH 300 um, "
                    f"NA 0.22, single phase 220 VAC +/-10 %, AD control, air-cooled; no consumption, no price, read "
                    f"{T}); wall 2.5 kW at 40 % (estimate, custom-ded/routes/README.md IR diode); price estimate; "
                    f"Entity List: {EL_RAYCUS}"),
        read_utc=f"{T} 04:14 UTC",
        notes=("Melt-pool margins use the 1,070 nm numbers (copper absorbs about the same or a little more at "
               "915 nm). A 300 um core makes the 1-2 mm DED spot without defocus. Raycus is on the US Entity List; "
               "JPT's direct-diode lasers start at 2 kW (DL-2000-L-W, water-cooled, listed for cladding on "
               f"{JPT_AIR}, read {T})."))

    add(option_id="FW-NEW208-50", area="facility",
        label="New 208 V 50 A two-pole circuit (40 A continuous, 8.3 kW) with lockable disconnect",
        cost_low=2500, cost_expected=4500, cost_high=9000, lead_weeks_low=4, lead_weeks_expected=8,
        lead_weeks_high=12, build_hours=0, wall_kw=0.0, compat="when=6.66<p_wall<=8.32kW", function_metrics="{}",
        safety_pass="yes", status="estimate",
        source_url=("estimate: FW-NEW208 ($2,000-8,000, custom-ded/fast-track/options.csv) + $500-1,000 for #6 AWG "
                    "copper and a 50 A breaker in place of #8 and 40 A; NEC 210.19/210.20 (80 % continuous)"),
        read_utc="2026-12-17",
        notes="Carries a 1.5 kW source of up to 4.9 kW with the rest of CuDED-1 at full power (power-budget method).")

    add(option_id="X-BUCKBOOST", area="derived",
        label="Buck-boost transformer 1 kVA, 120x240 to 12/24 V (Acme T111683 class), wired 208 to 229 V",
        cost_low=278, cost_expected=364, cost_high=693, lead_weeks_low=0.5, lead_weeks_expected=1,
        lead_weeks_high=2, build_hours=2, wall_kw=0.0, compat="when=source floor above 198 V on a 208 V circuit",
        function_metrics=json.dumps({"kva": 1.0, "load_kva_as_boost": 9.5, "v_out": 228.8}),
        safety_pass="yes", status="listing (search snippets); estimate (load rating)",
        source_url=(f"websearch {T} 04:25 UTC: Platt $278.00 (clearance), Zoro $299.99, Steiner Electric $364.39, "
                    "Crescent Electric $640.24, HESCO $692.74 for the Acme T111683; load kVA = 1 kVA x 228.8 V / 24 V "
                    "= 9.5 kVA as an autotransformer boost (estimate)"),
        read_utc=f"{T} 04:25 UTC",
        notes=("BOM line C08. Needed only for a source whose input floor is above 198 V (Raycus's 230 V +/-10 % "
               "guide). Raycus's RFL-C1000 guide read today says 220 V +/-10 % (198-242 V); BWT's air-cooled 220 "
               "+/-20 V, MAX's 187-242 V, JPT's, IPG's and nLIGHT's 200-240 V all take 208 V directly."))

    order = [k for k in keep]
    out = [rows[k] for k in order] + new
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in out:
            w.writerow({c: r.get(c, "") for c in COLS})
    print(f"wrote {len(out)} rows to options.csv")


if __name__ == "__main__":
    main()
