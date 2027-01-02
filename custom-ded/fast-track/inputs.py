"""Inputs for the copper DED fast track and Pareto study (issue 469).

Writes three CSV files next to this script:

- options.csv    one row per subsystem option (LPBF-style columns, as in desktop-lpbf/pareto/*/options.csv)
- evidence.csv   expected relative density by route, alloy class and power, from the published record
- inputs/meltpool_fusion_power.csv   minimum fusion power per alloy, source and preheat, copied from the
                 melt-pool worker's table (custom-ded/sim/meltpool/process_windows.csv, v = 10 mm/s)

Every number has a source (URL or a file in this repo) or is labeled "estimate". Prices quoted from other
workers' tables keep their URL and the file they came from. Run:

    /tmp/venv312/bin/python custom-ded/fast-track/inputs.py [--meltpool PATH]

then custom-ded/fast-track/pareto.py.
"""
import argparse
import csv
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
DED = HERE.parent
READ = "2026-12-16"

# Files from the parallel workers of issue 469 (paths as they will be after the merge into custom-ded/)
SURVEY = "custom-ded/survey/component-prices.csv"
USED = "custom-ded/survey/used-market.csv"
RECORD = "custom-ded/survey/cu-ded-record.csv"
ROUTES = "custom-ded/routes/routes.csv"
SAFETY = "custom-ded/safety/controls-cost.csv"
LABFIT = "custom-ded/lab-fit/robots.md"
MELT = "custom-ded/sim/meltpool/process_windows.csv"
PR294 = "PR 294 (branch claude/desktop-lpbf-fast-track)"
PR245 = "PR 245 survey (equipment/printer-survey/ded-options.md)"
WS = "https://www.weldersupply.com"

COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]


def opt(oid, area, label, cost, lead, build_h, wall_kw, compat, fm, safety, status, src, notes, read=READ):
    return dict(option_id=oid, area=area, label=label, cost_low=cost[0], cost_expected=cost[1],
                cost_high=cost[2], lead_weeks_low=lead[0], lead_weeks_expected=lead[1], lead_weeks_high=lead[2],
                build_hours=build_h, wall_kw=wall_kw, compat=compat, function_metrics=json.dumps(fm),
                safety_pass=safety, status=status, source_url=src, read_utc=read, notes=notes)


O = []
# ---------------------------------------------------------------------------------------------------------------
# Heat sources. For lasers wall_kw is the nameplate input (what Facilities sizes a circuit for); for arc sources it
# is blank because the setting, and so the draw, follows the alloy (pareto.py: arc power = 1.3 x the melt-pool
# model's fusion power on a wall, at least p_min_w, at most p_max_w; draw = arc power / 0.81).
# ---------------------------------------------------------------------------------------------------------------
LAS = "family=laser;feed=powder|wire"
O += [
    opt("H-TIG200", "heat_source", "AC/DC pulse TIG, 200 A class, single-phase 208/240 V",
        (1369, 3999, 7144), (0.5, 1, 2), 8, "",
        "family=arc;route=tig;feed=wire_cold;phases=1;cool=torch",
        dict(kind="arc", route_key="tig_wire", melt_source="GTAW", eff_factor=1.0, p_min_w=600, p_max_w=3200,
             i1eff_208_a=21.9, commission_weeks=[1, 2, 4], used=False),
        "conditional (arc kit, UV shield, fume capture)", "listing",
        "https://www.everlastgenerators.com/products/powertig-210ext (Everlast PowerTIG 210EXT $1,369; 240 V: I1max "
        f"23.5 A, I1eff 19 A); {WS}/C/159/ESAB?pageNumber=2&pageSize=24&sort=0 (ESAB Rebel EMP 205ic AC/DC $3,999); "
        f"{WS}/C/854/ACDCTIGWelders?pageNumber=2&pageSize=24&sort=0 (Miller Dynasty 210 $7,144; Miller recommends a "
        "40 A breaker); read 2026-12-16",
        "200 A x 16 V = 3.2 kW arc at most (estimate). Lift-arc start preferred: HF start upset steppers in the "
        "Cal State LA gantry (survey systems.md, doi 10.3390/jmmp6010003)."),
    opt("H-MIGP", "heat_source", "Pulsed MIG, 200-250 A class, single-phase 208/240 V",
        (1649, 4391, 5134), (0.5, 1, 2), 8, "",
        "family=arc;route=mig;feed=wire_mig;phases=1;cool=any",
        dict(kind="arc", route_key="mig_pulsed", melt_source="GTAW", eff_factor=0.875, p_min_w=2000,
             p_max_w=5000, i1eff_208_a=25.0, commission_weeks=[1, 2, 4], used=False),
        "conditional (arc kit, UV shield, fume capture)", "listing",
        f"{WS}/C/36/MigWelding (Millermatic 255, 208/240 V 1-phase, 230 A at 60 %, pulsed: $4,391; with running gear "
        "$5,134); https://everlastgenerators.com/cyclone-263pi (Everlast Cyclone 263Pi $1,649, 240 V 1-phase, I1eff "
        f"38 A); arc power: {RECORD} W08 (NAB by pulsed GMAW at about 1 kW, doi 10.3390/met10020215) and W17 "
        "(4.4-7.4 kW, doi 10.3390/ma9080652); i1eff_208_a 25 A for the Millermatic 255 is an estimate",
        "eff_factor 0.875 = GMAW arc efficiency about 0.8 over GTAW about 0.7 (estimate); p_min 2 kW for a stable "
        "pulsed transfer on 0.9-1.2 mm Cu-alloy wire (estimate)."),
    opt("H-CMT-NEW", "heat_source", "Fronius TPS 320i with CMT package, new (3-phase)",
        (23768, 24942, 27500), (1, 2, 6), 10, "",
        "family=arc;route=cmt;feed=wire_mig;phases=3;cool=torch;v400=1",
        dict(kind="arc", route_key="cmt", melt_source="GTAW", eff_factor=0.875, p_min_w=1000, p_max_w=9600,
             commission_weeks=[1, 1.5, 3], used=False),
        "conditional (arc kit, UV shield, fume capture)", "catalog (low, expected); estimate (high)",
        f"https://www.fronius.com/-/media/usa/pw/downloads/iws_industrial_welding_catalog_2025.pdf (TPS 320i CMT "
        f"package $23,768-24,942, via {SURVEY}); high +10 % for a robot interface (estimate)",
        "3-phase only, so it always needs a new circuit in CB 154. Rental $1,440/month (Fronius rental catalog, "
        "via the survey)."),
    opt("H-CMT-USED", "heat_source", "Fronius TPS 4000 CMT TransPuls Synergic, refurbished, with a used CMT drive "
        "and torch (3-phase)", (5662, 9000, 15000), (1, 3, 6), 16, "",
        "family=arc;route=cmt;feed=wire_mig;phases=3;cool=torch;v400=1",
        dict(kind="arc", route_key="cmt", melt_source="GTAW", eff_factor=0.875, p_min_w=1000, p_max_w=9600,
             commission_weeks=[1, 2, 4], used=True),
        "conditional (arc kit, UV shield, fume capture)", "used listing (low); estimate (expected, high)",
        "https://www.machineseeker.com/fronius+tps+4000+cmt+%2A+austria+%2A-fronius+welding+machine+400+a/i-6706738 "
        "(TPS 4000 CMT robot set with VR 1550 or VR 7000 CMT feeder, EUR 5,290 + VAT = $5,662 at 1.0704); "
        f"https://www.machineseeker.ie/fronius-tps+4000+cmt+transpulssynergic/i-16532901 (EUR 4,700 + VAT, via {USED}); "
        "CMT torch, freight and import: estimate",
        "Accessories not specified in the listing; the CMT wire drive and torch are what make it CMT."),
    opt("H-PTA", "heat_source", "Plasma transferred arc (PTA) for powder: console + plasma and pilot supply + "
        "torch, 200-300 A (3-phase)", (9412, 15000, 35000), (2, 4, 8), 24, "",
        "family=arc;route=pta;feed=powder;phases=3;cool=torch",
        dict(kind="arc", route_key="pta_powder", melt_source="PTA", eff_factor=1.0, p_min_w=1000, p_max_w=5000,
             commission_weeks=[2, 3, 6], used=False),
        "conditional (arc kit, UV shield, fume capture, powder handling)", "listing (low); estimate",
        f"https://m.indiamart.com/proddetail/plasma-transferred-arc-welding-system-14267009588.html (200 A PTA "
        f"system $9,412, via {SURVEY}); {ROUTES} PTA-powder (Chinese CNC hardfacing $5k-50k; DIY $15k-35k, "
        "estimate)",
        "Wants the coarse 50-150 um powder fraction (routes.csv); 200 A x 25 V = 5 kW arc (estimate)."),
]
IR_NOTE = ("wall_kw: nameplate input at about 31-33 % wall-plug efficiency (estimate; routes worker uses 35 %, "
           "custom-ded/routes/wall_power.py). Check the label: on 1PA-3,5 it must read <= 16 A at 208 V.")
O += [
    opt("H-IR500", "heat_source", "IR fiber laser 500 W CW, new Chinese (Raycus/MAX class), water-cooled",
        (1800, 2500, 3500), (2, 3, 5), 6, 1.8, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=500, anti_hr=False,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit)", "estimate",
        "price: estimate (no 500 W listing read); input: JPT YDFLC-500-L2-W max 1.8 kW at 220 V "
        "(https://www.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w)", IR_NOTE),
    opt("H-IR1000", "heat_source", "IR fiber laser 1 kW CW, new Chinese (Raycus RFL-C1000 class), water-cooled",
        (3277, 3900, 4500), (2, 3, 5), 6, 3.0, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=1000, anti_hr=False,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit)", "listing",
        "https://reach.dog/shop/wavetopsign/products/wavetopsign-raycus-original-fiber-laser-source-1000w-single-"
        f"module ($3,277); https://china.org.ru/product/1601230058084 ($3,900-4,500); via {SURVEY}; input: JPT "
        "YDFLC-1000-L2-W max 3 kW at 220 V (https://www.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-"
        "6000w); Raycus 1.2 kW < 3.5 kW (https://en.raycuslaser.com/products/1200w-single-module-cw-fiber-laser.html)",
        IR_NOTE),
    opt("H-IR1000AHR", "heat_source", "IR fiber laser 1 kW CW, anti-high-reflection version, new Chinese",
        (3900, 5000, 7000), (2, 4, 6), 6, 3.2, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=1000, anti_hr=True,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit)", "estimate",
        "estimate: standard 1 kW price (above) + 20-55 % for the anti-high-reflection option",
        "Back reflection off polished Cu: about 810 W onto the fiber core at 1 kW square to the beam "
        "(custom-ded/safety/README.md); anti-HR sources tolerate more return."),
    opt("H-IR800AC", "heat_source", "IR fiber laser 800 W CW, air-cooled, new Chinese (JPT YDFLC-800-L-A class), "
        "no chiller", (2500, 3300, 4000), (2, 3, 5), 6, 2.7, LAS + ";route=ir;phases=1;cool=air",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=800, anti_hr=False,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit)", "estimate (price); data sheet (input)",
        "input 2.7 kW at 220 V, air-cooled, -10 to 40 C, < 15 kg "
        "(https://www.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w); price: estimate below "
        f"the STYLECNC LW1200A air-cooled handheld welder with a JPT 800-1500 W source, $3,300-4,000 complete "
        f"(https://www.stylecnc.com/laser-welding-machine/price.html, via {SURVEY})",
        "Air-cooled source: the head still needs a small water loop (C-RAD)."),
    opt("H-IR1500", "heat_source", "IR fiber laser 1.5 kW CW, new Chinese (Raycus/MAX class), water-cooled",
        (1680, 3900, 5600), (2, 3, 5), 6, 5.4, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=1500, anti_hr=False,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit)", "listing",
        "https://tangchengwuxi.en.made-in-china.com/product/mQxRKGyTsVhO/China-Max-Fiber-Laser-Source-Mfsc-1500X-"
        "Single ($1,590-1,680, probably a teaser price); https://m.indiamart.com/axionray/fiber-laser-source.html "
        f"(Raycus RFL-C1500S $3,900; MAX 1-1.5 kW $5,600); via {SURVEY}; input: JPT 1.5 kW max 4.5 kW, Raycus "
        "RFL-C020H < 5.4 kW (https://en.raycuslaser.com/view/2057.html); the model takes Raycus's 5.4 kW, as the design "
        "worker's custom-ded/design/out/power-budget.md", IR_NOTE),
    opt("H-IR2000", "heat_source", "IR fiber laser 2 kW CW, new Chinese (Raycus/MAX/Reci class), water-cooled",
        (5300, 7600, 8800), (2, 3, 5), 6, 6.5, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=2000, anti_hr=False,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit)", "listing",
        f"alibaba.com/product-introduction/Manufacturer-Max-Laser-Source-2000w-Fiber_1600566247346.html (MAX 2 kW "
        f"$5,300, via {ROUTES}); https://china.org.ru/product/1600454448849 (Raycus RFL-C2000 $7,963-8,800); "
        f"https://fortunelaser.en.made-in-china.com/product/POjfTSGAYHkr (Reci FSC2000 $7,600-8,350); via {SURVEY}; "
        "input: JPT 2 kW max 6 kW, Raycus RFL-C025H < 6.5 kW "
        "(https://en.raycuslaser.com/products/2000w-single-module-cw-fiber-laser.html)", IR_NOTE),
    opt("H-IPG500AC", "heat_source", "IPG YLR-500-AC, used, air-cooled (500 W single-mode)",
        (7000, 10500, 14000), (1, 2, 4), 6, 1.6, LAS + ";route=ir;phases=1;cool=air",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=500, anti_hr=False,
             commission_weeks=[2, 4, 8], used=True),
        "conditional (Class 1 enclosure, laser kit)", "used listing",
        f"{PR294} desktop-lpbf/fast-track/analysis/out/configurations/configurations.csv rows L1c (Laser Resale, "
        "asking $14,000) and L1e (eBay, Seoul, $4,999.90 + about $2,000 delivery); input 1.6 kW from the same file",
        "Air-cooled source: no chilled-water loop for the laser itself (the head still needs water)."),
    opt("H-IPG1000", "heat_source", "IPG YLR-1000, used, water-cooled",
        (8000, 9900, 13000), (2, 3, 6), 6, 3.5, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=1000, anti_hr=False,
             commission_weeks=[2, 4, 8], used=True),
        "conditional (Class 1 enclosure, laser kit)", "used listing (expected); estimate (low, high)",
        f"https://www.machineseeker.nz/ipg-ylr-1000-k/i-16148718 (2020 unit, EUR 8,500 + VAT = $9,900, via {USED}); "
        "high adds freight and import (estimate)", "wall_kw 3.5 (estimate); verify the label."),
    opt("H-IPG2000", "heat_source", "IPG YLR-2000, used, water-cooled",
        (8000, 12000, 18000), (2, 4, 8), 6, 6.5, LAS + ";route=ir;phases=1;cool=water",
        dict(kind="laser", route_key="laser_ir", melt_source="IR1070", p_max_w=2000, anti_hr=False,
             commission_weeks=[2, 4, 8], used=True),
        "conditional (Class 1 enclosure, laser kit)", "estimate",
        "https://seller.alibaba.com/blogs/2026/southeast-asia/laser-equipment/ipg-ylr-2000-fiber-laser-guide-alibaba-"
        f"b2b ($8,000-15,000, unsourced seller blog, via {SURVEY}); estimate", "Order of magnitude only."),
    opt("H-BLUE200", "heat_source", "Blue 445 nm fiber-coupled diode laser, 200 W (RPMC RPK445 R6 class)",
        (15625, 20313, 30000), (4, 8, 14), 6, 1.0, LAS + ";route=blue;phases=1;cool=water",
        dict(kind="laser", route_key="laser_blue", melt_source="B450", p_max_w=200, anti_hr=True,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit with 450 nm eyewear)", "listing (low, expected); estimate (high)",
        f"https://rpmclasers.com/?p=25425 (RPK445 R6 100-200 W, $15,625-20,312.50, via {SURVEY})",
        "wall_kw at 20 % wall-plug (BWT 1 kW blue draws < 5 kW: RPMC R1Z0 data sheet, via routes.csv)."),
    opt("H-BLUE500", "heat_source", "Blue 430-470 nm fiber-coupled diode laser, 500 W (Raycus RFL-B500D, air-cooled)",
        (35000, 50000, 80000), (8, 12, 20), 6, 2.5, LAS + ";route=blue;phases=1;cool=air",
        dict(kind="laser", route_key="laser_blue", melt_source="B450", p_max_w=500, anti_hr=True,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit with 450 nm eyewear)", "estimate (quote only)",
        f"quote only (RPMC, Laserline LDMblue, Sintec STK-450-500; via {SURVEY}; Raycus RFL-B500D: 220 V single "
        "phase, air-cooled, no price, https://en.raycuslaser.com/products/RFL-B500D.html); estimate at the 200 W unit's "
        "$100/W; blue costs 'several hundred per cent' more than IR (https://meltio3d.com/blue-lasers-for-laser-"
        "wire-deposition/)", "Single-source and long-quote risk (Nuburu distress, PR 245 survey)."),
    opt("H-BLUE1000", "heat_source", "Blue 445-450 nm fiber-coupled diode laser, 1 kW",
        (60000, 100000, 150000), (8, 14, 24), 6, 5.0, LAS + ";route=blue;phases=1;cool=water",
        dict(kind="laser", route_key="laser_blue", melt_source="B450", p_max_w=1000, anti_hr=True,
             commission_weeks=[2, 4, 8], used=False),
        "conditional (Class 1 enclosure, laser kit with 450 nm eyewear)", "estimate (quote only)",
        f"quote only (RPMC RPK 1 kW, Laserline LDMblue 1000-100, Sintec STK-450-1000; via {SURVEY}); estimate; "
        "input < 5 kW (RPMC R1Z0 data sheet, via routes.csv)", ""),
    opt("H-GREEN1000", "heat_source", "Green 515 nm laser, 1 kW (TRUMPF TruDisk 1020 class)",
        (150000, 250000, 400000), (12, 20, 30), 8, 8.0, LAS + ";route=green;phases=3;cool=water",
        dict(kind="laser", route_key="laser_green", melt_source="G515", p_max_w=1000, anti_hr=True,
             commission_weeks=[3, 5, 10], used=False),
        "conditional (Class 1 enclosure, laser kit with 515 nm eyewear)", "estimate (quote only)",
        f"https://trumpf.com/en_GB/products/lasers/disk-lasers/trudisk-with-green-wavelength (quote only, via "
        f"{SURVEY}); routes.csv: > $200k for 1 kW green (estimate)", "wall_kw at 12 % (estimate)."),
]

# ---------------------------------------------------------------------------------------------------------------
# Feed
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("F-COLDWIRE", "feed", "Cold-wire feeder (TIG wire or off-axis laser wire)", (618, 1700, 3950), (1, 2, 4),
        8, 0.1, "feed=wire_cold", dict(n_feeders=0, powder=False, diy=False, small_lot="n/a (wire)"),
        "yes", "listing",
        "https://rhktech.en.made-in-china.com/product/vZrGhWxOEFVm (Inwelt TIGO200 $595-618); "
        "https://arc-zone.com/cold-wire-feeder-px20tig (Profax PX-20 $1,700-1,956); https://www.arc-zone.com/"
        f"profax-cold-wire (CK WF-5 $3,950); via {SURVEY}", ""),
    opt("F-MIGWIRE", "feed", "MIG/CMT wire feeder, part of the welding package", (0, 0, 0), (0, 0, 0), 0, 0.0,
        "feed=wire_mig", dict(n_feeders=0, powder=False, diy=False, small_lot="n/a (wire)"), "yes",
        "included", "priced in the heat-source line", ""),
    opt("F-POW1", "feed", "1 commercial powder feeder (Chinese disc or scraper type)", (5000, 8000, 15000),
        (3, 5, 8), 12, 0.15, "feed=powder", dict(n_feeders=1, powder=True, diy=False,
                                                 small_lot="poor: 1.5-3 L hoppers (Greenstone GST-SF)"),
        "yes (with powder handling)", "estimate from a range",
        f"https://b2bwiki.baidu.com/en/encyclopedic/laser-cladding-powder-feeder ($5,000-20,000 range, via {SURVEY}); "
        f"{ROUTES} LP-DED-IR ($5k-15k, estimate)", "No minimum charge published (PR 245 survey)."),
    opt("F-POW2", "feed", "2 commercial powder feeders (one dual-hopper unit, Greenstone GST-SF2 class)",
        (7000, 12000, 20000), (3, 5, 8), 16, 0.2, "feed=powder",
        dict(n_feeders=2, powder=True, diy=False, small_lot="poor: 2 x 1.5-3 L hoppers"),
        "yes (with powder handling)", "estimate (quote only)",
        f"https://www.greenstone-tech.com/machinery-equipment/greenstone-gst-sf-series-high-precision-laser-powder-"
        f"feede (GST-SF2, quote only, via {SURVEY}); estimate from the single-feeder range", ""),
    opt("F-POW2CN", "feed", "2 Chinese single-hopper disc feeders (0.5-1 L hoppers, Ar carrier, 0-10 V speed input)",
        (6500, 6500, 12000), (2, 4, 8), 16, 0.2, "feed=powder",
        dict(n_feeders=2, powder=True, diy=False, small_lot="fair: 2 x 0.5-1 L hoppers"),
        "yes (with powder handling)", "listing (expected); high estimate",
        "custom-ded/design/audit/bom_audited.csv line H03 (Shenzhen YC-Mech NTO disc feeder, $3,250 each, Alibaba "
        "listing, read 2026-12-16; the design worker's audit); high: the F-POW2 range (estimate)",
        "The design worker's CuDED-1 feeders. Lead from China (estimate)."),
    opt("F-POW4", "feed", "4 commercial powder feeders (two dual-hopper units)", (14000, 24000, 40000), (3, 6, 10),
        24, 0.4, "feed=powder", dict(n_feeders=4, powder=True, diy=False, small_lot="poor: 4 x 1.5-3 L hoppers"),
        "yes (with powder handling)", "estimate", "estimate: two F-POW2 units", ""),
    opt("F-POW2LAB", "feed", "Lab-built 2-hopper powder feeder (stepper disc or auger, 50-200 mL hoppers for 0.5 kg "
        "atomizer lots)", (1500, 3000, 6000), (2, 3, 5), 120, 0.2, "feed=powder",
        dict(n_feeders=2, powder=True, diy=True, small_lot="good: sized for 0.5 kg lots"),
        "yes (with powder handling)", "estimate",
        "estimate (steppers, drivers, machined discs, rotameters or two argon mass-flow controllers, Y-mixer)",
        "Flow pulsation from sagging hoses (US 4540120, via custom-ded/lab-fit/robots.md)."),
]

# ---------------------------------------------------------------------------------------------------------------
# Head
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("D-TIG", "head", "Machine TIG torch (water-cooled) + wire guide and mount", (250, 600, 1500), (1, 1, 2), 12,
        0.0, "head=tig", dict(mass_kg=1.5, diy=False, needs_water=True), "yes", "listing + estimate",
        "https://everlastgenerators.com/catalog/tig/tig-torches-1 (NOVA 20 water-cooled torch $149); wire guide, "
        "machine-torch body and mount: estimate", ""),
    opt("D-MIG", "head", "Machine MIG torch, straight neck, with its mount (pulsed MIG)",
        (300, 700, 1500), (1, 1, 2), 8, 0.0, "head=mig", dict(mass_kg=1.5, diy=False, needs_water=False),
        "yes", "estimate", "estimate", ""),
    opt("D-CMT", "head", "Mount for the CMT torch and drive (the torch comes with the CMT source)",
        (100, 300, 800), (1, 1, 2), 8, 0.0, "head=cmt", dict(mass_kg=3.0, diy=False, needs_water=True),
        "yes", "estimate", "estimate (bracket and cable support only)", ""),
    opt("D-PTA", "head", "PTA powder torch mount, powder hoses and splitter (torch priced with the console)",
        (300, 800, 2000), (1, 2, 3), 12, 0.0, "head=pta", dict(mass_kg=4.8, diy=False, needs_water=True), "yes",
        "estimate", f"estimate; machine torch 4.8 kg with hose pack (Castolin GAP E 52, via {ROUTES})", ""),
    opt("D-CNCOAX", "head", "Chinese coaxial powder cladding head with optics (QBH, collimator, focus lens, window "
        "drawer, 4-jet nozzle)", (3000, 5000, 15000), (3, 5, 8), 24, 0.0, "head=laser_powder",
        dict(mass_kg=5.0, diy=False, needs_water=True, p_max_w=6000), "yes", "listing (expected); range",
        f"https://china.org.ru/product/1601243056909 (coaxial head to 8 kW, about $4,000, via {SURVEY} and "
        f"{ROUTES}); https://b2bwiki.baidu.com/en/encyclopedic/extended-cladding-laser-head ($3,000-15,000)", ""),
    opt("D-WCOAX", "head", "Western coaxial powder head (Fraunhofer ILT COAX / Precitec YC52 class)",
        (20000, 35000, 60000), (6, 10, 16), 16, 0.0, "head=laser_powder",
        dict(mass_kg=4.0, diy=False, needs_water=True, p_max_w=4000), "yes", "estimate (quote only)",
        f"quote only (Precitec YC52 at U. Alberta, via {SURVEY}); estimate", ""),
    opt("D-LABNOZ", "head", "Lab-made coaxial nozzle + bought optics (QBH collimator and focus module)",
        (1000, 2000, 4000), (2, 3, 5), 100, 0.0, "head=laser_powder",
        dict(mass_kg=3.0, diy=True, needs_water=True, p_max_w=2000), "yes", "estimate", "estimate",
        "Osaka's lab-built multi-beam blue heads and the RRCAT IR head show lab-built heads work, but powder "
        "focus and capture took iterations (survey systems.md)."),
    opt("D-OFFAXWIRE", "head", "Off-axis wire nozzle + laser optics (QBH welding head)", (1500, 3000, 6000),
        (2, 4, 6), 40, 0.0, "head=laser_wire", dict(mass_kg=3.0, diy=False, needs_water=True, p_max_w=3000),
        "yes", "estimate", "estimate", "Off-axis wire is direction-dependent; walls need the wire leading."),
]

# ---------------------------------------------------------------------------------------------------------------
# Motion
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("M-UR12E", "motion", "The lab's UR12e moved off its MiR250 onto a fixed, dowel-pinned pedestal, carrying the "
        "head (shared with other projects)", (1000, 2500, 5000), (1, 2, 4), 60, 0.5, "motion=robot",
        dict(kind="robot", shared=True, payload_kg=12, fits=["booth", "robotcell"]), "conditional (guarding)",
        "estimate",
        f"{LABFIT} (do not deposit with the arm on its MiR250: 4-26 mm docking error; head + hoses 52-64 % of "
        "payload)", "Sharing penalty: the arm serves other projects (schedule +1-4 weeks, risk x0.9, estimate)."),
    opt("M-CNCCONV", "motion", "Used benchtop CNC mill converted (head on the spindle mount)", (4000, 7000, 11000),
        (1, 3, 6), 100, 0.4, "motion=cartesian",
        dict(kind="cartesian", shared=False, payload_kg=20, fits=["booth", "box", "chamber"]), "yes",
        "estimate; listing (high)",
        f"used price: estimate (no used unit found); high: https://tormach.com/440m (Tormach 440M from $8,963, the "
        f"PCNC 440 is retired) + conversion parts; {LABFIT} (leaky enclosure, powder in the ways)", ""),
    opt("M-LINKIT", "motion", "Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller",
        (1500, 2500, 5000), (2, 3, 5), 60, 0.4, "motion=cartesian",
        dict(kind="cartesian", shared=False, payload_kg=10, fits=["booth", "box", "chamber", "glovebox", "ssglovebox"]),
        "yes",
        "estimate", f"estimate; layout as custom-ded/design/parts-for-cad.md P4-P5 (XY table, Z head); wall 0.4 kW as "
        "custom-ded/design/out/power-budget.md (three closed-loop NEMA 23 drives on a 48 V 350 W supply / 0.88, "
        "estimate)", ""),
    opt("M-PRECSTAGE", "motion", "Precision motorized stages, XYZ (Zaber/Newport class)", (9408, 11819, 26500),
        (2, 4, 8), 30, 0.3, "motion=cartesian",
        dict(kind="cartesian", shared=False, payload_kg=25, fits=["booth", "box", "chamber", "glovebox", "ssglovebox"]),
        "yes",
        "listing",
        "https://www.zaber.com/products/linear-stages/X-LSM-E (3 x X-LSM200 $3,136); https://www.zaber.com/products/"
        "linear-stages/X-LRQ-E (2 x X-LRQ300 $4,077 + X-LRQ150 $3,515 + supplies); https://www.newport.com/p/ILS250CC "
        "(3 x ILS250CC $7,215 + controller, estimate)", "X-LSM carries 25 kg, X-LRQ 100 kg (Zaber pages)."),
]

# ---------------------------------------------------------------------------------------------------------------
# Enclosure and atmosphere
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("E-BOOTH", "enclosure", "Welding-curtain booth + fume arm with HEPA + local shielding (arc only)",
        (3220, 5700, 12600), (1, 2, 3), 16, 1.1, "enclosure=booth",
        dict(class1=False, uv=True, fume=True, atmosphere="local", fits_motion=["robot", "cartesian"]),
        "arc only", "estimate",
        "https://www.vevor.com/welding-screens-c_10055/vevor-welding-screen-with-frame-3-panel-6-x-6-welding-curtain-"
        f"screen-12-wheels-p_010468304860 (3-panel screens $146-186); {WS}/C/79/FumeExtraction (Lincoln Prism Mobile "
        f"10 ft arm $4,904; Miller Filtair 130 $2,648); high: {SAFETY} AR-02 + AR-04 (estimates); trailing shield "
        "$200-600 (estimate)", "Laser in a booth fails the gate (CB 154 cannot become a laser-controlled area)."),
    opt("E-TENT", "enclosure", "Welding-curtain booth + fume arm + flexible argon tent around the work (arc only)",
        (4220, 7700, 15600), (1, 2, 3), 24, 1.1, "enclosure=booth",
        dict(class1=False, uv=True, fume=True, atmosphere="purge", fits_motion=["robot", "cartesian"]),
        "arc only", "estimate",
        f"E-BOOTH (above) + a flexible argon enclosure, $1,000-3,000 ({ROUTES} README (b)2, estimate); Williams et al. "
        "(RAPDASA 2019) held under 800 ppm O2 in such a tent (https://site.rapdasa.org/wp-content/uploads/2020/04/"
        "237-Williams.pdf)", "The tent vents into the booth's fume arm; not Class 1, so no lasers."),
    opt("E-DIYBOX", "enclosure", "DIY Class 1 steel box with argon flow purge (beam enclosed, window, HEPA vent)",
        (3750, 6500, 11000), (2, 3, 5), 70, 0.3, "enclosure=box",
        dict(class1=True, uv=True, fume=True, atmosphere="purge", fits_motion=["cartesian"]), "yes", "estimate",
        f"{SAFETY} LZ-01 steel panels $3,000-8,000 and LZ-03 window $250-1,500; gas panel and HEPA $500-1,500 "
        "(estimate)", "PR 294's purge box reached 100-1000 ppm O2 by flow (CFD)."),
    opt("E-DIYCHAMBER", "enclosure", "DIY sealed chamber with glove ports and a ppm O2 analyzer",
        (8000, 11500, 16000), (3, 4, 6), 120, 0.3, "enclosure=chamber",
        dict(class1=True, uv=True, fume=True, gloves=True, atmosphere="sealed", fits_motion=["cartesian"]), "yes",
        "estimate + listing",
        "https://www.instrumart.com/categories/6204 (trace O2 analyzers from $3,600, AII GPR-1100); "
        f"https://www.cleatech.com/product/trace-oxygen-monitor-0-1000ppm/ ($5,080, via {SURVEY}); "
        "https://plas-labs.com/store/gloves/one-piece-gloves (butyl gloves $553-712); steel chamber as "
        "custom-ded/design/parts-for-cad.md (0.38 m3), estimate", ""),
    opt("E-SSGLOVEBOX", "enclosure", "Stainless purge glovebox, no purifier (Cleatech 2800-2-B class, 30 x 24 x 26 in) "
        "+ purge controller + O2 monitor, laser-window retrofit, interlocked glove-port caps", (7630, 10000, 13800),
        (2, 4, 6), 50, 0.3,
        "enclosure=ssglovebox",
        dict(class1=True, uv=True, fume=True, gloves=True, atmosphere="sealed", fits_motion=["cartesian"]), "yes",
        "listing + estimate",
        "https://www.cleatech.com/product/stainless-steel-glovebox-two-port-30inch/ ($4,930; O2/RH purge controller "
        "$1,750; O2 monitor $650); laser window (https://lasersafety.com/product/p5p21-window/, $109-2,499), "
        "feedthroughs, an exhaust port and interlocked steel glove-port caps ($300-800): estimate",
        "Same inside size as the design worker's 0.38 m3 chamber (30 x 24 x 26 in = 0.31 m3); purge only, so "
        "100-1000 ppm O2 (estimate). Gloves are not laser barriers: the ports are capped and interlocked while "
        "the laser can fire."),
    opt("E-GLOVEBOX", "enclosure", "Commercial inert glovebox with purifier (< 10 ppm O2), laser-window retrofit",
        (23529, 35000, 60000), (4, 8, 14), 40, 0.5, "enclosure=glovebox",
        dict(class1=True, uv=True, fume=True, gloves=True, atmosphere="glovebox", fits_motion=["cartesian"]), "yes",
        "listing (low); estimate",
        f"https://m.indiamart.com/proddetail/glove-box-with-ppm-control-2859425415391.html (VBCC, 10 ppm, $23,529, "
        f"via {SURVEY}); used 2023 VTI pair $28,000 and used PurgeLab 1250 $40,000 ({USED})",
        "Fume loads the purifier; only small stages fit (estimate)."),
    opt("E-ROBOTCELL", "enclosure", "Class 1 walk-in robot cell (laser-rated walls, roof, interlocked door)",
        (11499, 20000, 40000), (2, 4, 8), 50, 0.3, "enclosure=robotcell",
        dict(class1=True, uv=True, fume=False, atmosphere="local", fits_motion=["robot", "cartesian"]), "yes",
        "listing (low); estimate",
        f"https://lasersafety.com/product-category/barriers/welding-booths/ (Laservision USA, $11,499-14,999, via "
        f"{SURVEY}; open roof, roof kit extra: https://lasersafety.com/product/large-enclosures/); "
        f"{SAFETY} LZ-02 $20,000-40,000 (estimate)", "Cannot be inerted (lab-fit: 104-167 std m3 of argon)."),
]

# ---------------------------------------------------------------------------------------------------------------
# Cooling (no chiller in CB 154)
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("C-NONE", "cooling", "None / air", (0, 0, 0), (0, 0, 0), 0, 0.0, "cooling=air",
        dict(provides="air", capacity_kw=0), "yes", "n/a", "", ""),
    opt("C-PHX", "cooling", "Brazed-plate heat-exchanger loop on building chilled water (no chiller)",
        (4000, 4750, 5500), (2, 4, 8), 24, 0.4, "cooling=building_water",
        dict(provides="building_water", capacity_kw=5.6), "yes", "estimate (PR 294)",
        f"{PR294} desktop-lpbf/fast-track/cooling/README.md (#411): building loop $4,000-5,500 incl. Facilities; "
        "draw capped at 8 L/min; pump motor input 250-400 W (PR 294 cooling.py PUMPS['procon190']), taken at 400 W "
        "as custom-ded/design/out/power-budget.md", "Facilities tie-in was a hold in PR 294; capacity 8 L/min x 10 K = 5.6 kW "
        "(estimate)."),
    opt("C-RAD", "cooling", "Closed-loop torch cooler with air radiator (no compressor)", (449, 600, 1130),
        (0.5, 1, 2), 4, 0.3, "cooling=torch_loop", dict(provides="torch_loop", capacity_kw=1.5), "yes", "listing",
        "https://everlastgenerators.com/catalog/accessories-and-equipment/water-coolers (PowerCool W350 $449, 120 V "
        f"2.3 A; W400 $549); {WS}/C/73/WeldingMachineAccessories (Miller Coolmate 1S $1,130)",
        "Cools a torch or a laser head's nozzle and optics, not a laser source."),
]

# ---------------------------------------------------------------------------------------------------------------
# Safety and controls packages, built from the safety worker's controls-cost.csv lines
# ---------------------------------------------------------------------------------------------------------------
ARC = (2834, 4884, 6934)          # AR-03 + AR-05 + AR-07 + GS-01 + GS-02 + PW-04 (low, midpoint, high)
LASER = (6678, 10946, 15214)      # LZ-03 + LZ-04 + LZ-05 + LZ-06 + LZ-08 + LZ-09 + LZ-11 + GS-01 + GS-02 + PW-04
ROBOT = (3000, 4500, 6000)        # RB-01 safety scanner
O += [
    opt("S-NONE", "safety", "No safety package (shown so the gate's failure is on record)", (0, 0, 0), (0, 0, 0), 0,
        0.0, "safety=none", dict(covers=[]), "no", "n/a", "", "Fails the gate for every heat source."),
    opt("S-ARC", "safety", "Arc basics: helmets, FR gear, arc interlock, O2 monitor with argon cut-off, cylinder "
        "restraints, P100 masks", ARC, (1, 2, 3), 12, 0.0, "safety=arc", dict(covers=["arc"]), "yes",
        "estimate + listing", f"{SAFETY} AR-03, AR-05, AR-07, GS-01, GS-02, PW-04", ""),
    opt("S-LASER", "safety", "Laser Class 1 kit: interlock chain, key, lit sign, OD 7+ eyewear, camera window, "
        "back-reflection photodiode, beam dump, thermal switches, O2 monitor; LSO SOP", LASER, (1, 2, 4), 30, 0.0,
        "safety=laser", dict(covers=["laser"]), "yes", "estimate + listing",
        f"{SAFETY} LZ-03, LZ-04, LZ-05, LZ-06, LZ-08, LZ-09, LZ-11, GS-01, GS-02, PW-04",
        "450/515 nm eyewear (LZ-07) is added for blue and green."),
    opt("S-ARC-ROBOT", "safety", "Arc basics + robot guarding (safety scanner tied to the UR12e and the arc stop)",
        tuple(a + b for a, b in zip(ARC, ROBOT)), (1, 2, 4), 24, 0.0, "safety=arc|robot",
        dict(covers=["arc", "robot"]), "yes", "estimate + listing", f"{SAFETY} as S-ARC + RB-01", ""),
    opt("S-LASER-ROBOT", "safety", "Laser Class 1 kit + robot guarding", tuple(a + b for a, b in zip(LASER, ROBOT)),
        (1, 2, 4), 42, 0.0, "safety=laser|robot", dict(covers=["laser", "robot"]), "yes", "estimate + listing",
        f"{SAFETY} as S-LASER + RB-01", ""),
]

# ---------------------------------------------------------------------------------------------------------------
# Preheat
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("P-NONE", "preheat", "No substrate preheat", (0, 0, 0), (0, 0, 0), 0, 0.0, "preheat=25",
        dict(t0_c=25), "yes", "n/a", "", ""),
    opt("P-HEAT400", "preheat", "400 C heater plate (cartridge heaters, steel plate, PID, insulation)",
        (400, 1320, 2060), (1, 2, 3), 12, 1.2, "preheat=400", dict(t0_c=400), "yes", "listing + estimate",
        "https://torreypinesscientific.com/product/digital-programmable-hot-plate/ (EchoTherm programmable hot plates "
        "$1,320-2,060, 450 C, 115 V, 400-1,400 W); low: DIY cartridge-heater plate, estimate",
        "Same idea as PR 294's 400 C hot block for low-power Al (desktop-lpbf/200w-induction/README.md)."),
]

# ---------------------------------------------------------------------------------------------------------------
# Derived lines: added by pareto.py from the configuration, not chosen
# ---------------------------------------------------------------------------------------------------------------
O += [
    opt("X-POWDER", "derived", "Powder handling set (powder-fed only): PAPR, grounding and bonding, sealed storage, "
        "combustible-dust vacuum and Class D extinguisher if the room's can't be shared", (3500, 6555, 24610),
        (1, 2, 4), 8, 0.0, "when=powder", {}, "required for powder", "estimate + listing",
        f"{SAFETY} PW-01 (room glovebox shared: $0 low/expected), PW-02, PW-03, PW-05, PW-06", ""),
    opt("X-EYEWEAR-VIS", "derived", "450/515 nm eyewear, 4 pairs (blue or green only)", (360, 580, 800),
        (1, 1, 2), 0, 0.0, "when=blue|green", {}, "required for blue/green", "listing", f"{SAFETY} LZ-07", ""),
    opt("X-CONTROLS", "derived", "PC, I/O and wiring between motion, source, feeder and interlocks",
        (500, 1200, 2500), (1, 1, 2), 30, 0.3, "when=all", {}, "yes", "estimate", "estimate", ""),
    opt("X-GAS", "derived", "Argon regulators, flowmeters, manifold and hoses", (300, 700, 1500), (1, 1, 2), 6,
        0.0, "when=all", {}, "yes", "estimate", "estimate", ""),
    opt("X-CONS-WIRE", "derived", "Consumables to the first wall, wire routes (Cu-alloy wire spools, argon, "
        "substrates)", (300, 800, 1500), (1, 1, 2), 0, 0.0, "when=wire", {}, "yes", "estimate", "estimate", ""),
    opt("X-CONS-POWDER", "derived", "Consumables to the first wall, powder routes (5-10 kg gas-atomized Cu-alloy or "
        "Cu powder, argon, substrates)", (800, 1500, 3000), (1, 2, 4), 0, 0.0, "when=powder", {}, "yes",
        "estimate", "estimate", "Atomizer powder replaces bought powder once the machine works."),
    opt("FW-1PA35", "facility", "Re-use circuit 1PA-3,5 (208 V two-pole 20 A, 16 A continuous): receptacle change",
        (300, 600, 1200), (1, 2, 4), 0, 0.0, "when=p208<=3.33kW", {}, "yes", "estimate (PR 294)",
        f"{PR294} desktop-lpbf/pareto/controls/options.csv EL-CIRC-C", "Needs 1PA-3,5 confirmed unused."),
    opt("FW-NEW120", "facility", "New 120 V 20 A circuit for the auxiliaries (over 1.92 kW on 120 V)",
        (800, 2000, 4000), (2, 4, 8), 0, 0.0, "when=p120>1.92kW", {}, "yes", "estimate (PR 294)",
        f"{PR294} desktop-lpbf/pareto/controls/options.csv EL-CIRC-A ($800-4,000, 2-8 weeks)",
        "Residential floor: wiring run $302-365 + outlet $297-360 "
        "(https://www.homewyse.com/services/cost_to_install_electrical_wiring.html)."),
    opt("FW-NEW208", "facility", "New 208 V 40 A two-pole circuit (32 A continuous, 6.7 kW) with lockable disconnect",
        (2000, 4000, 8000), (4, 8, 12), 0, 0.0, "when=3.33<p_wall<=6.66kW", {}, "yes", "estimate",
        "estimate; the design worker's custom-ded/design/bom.csv F02 allows $1,000-8,000 ($2,500 expected) for the same "
        "circuit (scenario b')", "4-12 weeks per the issue 469 brief (estimate)."),
    opt("FW-ATOMPANEL", "facility", "Panel on the atomizer's 30 kVA 400Y/231 V transformer, interlocked so the DED "
        "and the atomizer never run together (34.6 A per phase)", (3000, 5000, 8000), (2, 6, 12), 0, 0.0,
        "when=p_source<=7.6kW on one 231 V phase, or a 400 V three-phase source", {}, "yes", "estimate",
        "custom-ded/design/architecture.md section 9 and out/power-budget.md (scenario c': 7.6 kW for the source with "
        "the atomizer off); cost: custom-ded/design/bom.csv F02 high, $8,000 (estimate)",
        "Needs the PI's agreement: the atomizer can't run while the DED does."),
    opt("FW-NEW3PH", "facility", "New 3-phase circuit with disconnect (3-phase sources or over 6.7 kW)",
        (3000, 6000, 12000), (4, 8, 12), 0, 0.0, "when=3ph|p208>8.3kW", {}, "yes", "estimate",
        f"estimate; {SAFETY} AR-06 dedicated welding circuit $2,000-10,000 (estimate)", ""),
    opt("FW-EXHAUST", "facility", "Exhaust connection: chamber vent and fume exhaust ducted to the building exhaust",
        (3000, 6000, 12000), (2, 4, 8), 0, 0.0, "when=all", {}, "yes", "estimate", f"{SAFETY} GS-03 (estimate)", ""),
    opt("AP-FIELDEVAL", "approval", "Field evaluation of a lab-built AM machine (IFC 2024 section 319 / UL 2011)",
        (2500, 6000, 20000), (1, 3, 8), 0, 0.0, "when=powder|laser (arc wire: 50 %)", {}, "yes", "estimate",
        f"{SAFETY} AP-01; {PR294} desktop-lpbf/pareto/safety/README.md (2-8 weeks after assembly)",
        "Weeks counted after the build; ask the Fire Marshal whether arc wire on argon counts."),
    opt("AP-LSO", "approval", "LSO review of the built Class 1 machine", (0, 0, 0), (1, 2, 6), 0, 0.0,
        "when=laser", {}, "yes", "estimate", "estimate (PR 294 listed LSO/EHS approval > 3 weeks as a risk)", ""),
    opt("AP-EHS-ARC", "approval", "EHS review of arc, fume and nickel controls", (0, 0, 0), (0.5, 1, 3), 0, 0.0,
        "when=arc", {}, "yes", "estimate", "estimate", ""),
    opt("AP-ROBOT", "approval", "Robot cell risk assessment", (0, 0, 0), (0.5, 1, 2), 0, 0.0, "when=robot", {},
        "yes", "estimate", "estimate", ""),
]

# ---------------------------------------------------------------------------------------------------------------
# Density evidence: expected relative density (%) and its spread, by route, alloy class and power band.
# sd is the spread used for P(density >= 99 %); it grows as the evidence moves from peer-reviewed at the same power
# and alloy (P) to vendor or preprint (V, PP) to inference (I).
# ---------------------------------------------------------------------------------------------------------------
INF = 1e9
EV = [
    # route_key, alloy_class, p_lo_w, p_hi_w, density, sd, level, refs, basis
    ("tig_wire", "cu_alloy", 0, INF, 99.0, 0.8, "P/I",
     "https://doi.org/10.1007/s11663-017-1071-0; https://doi.org/10.3390/coatings13071228",
     f"{RECORD} W27 (GTAW twin-wire Cu-Al), W07 (TIG + laser CuCrZr, no pores); GTAW is the standard weld process "
     "for ERCuNi and ERCuNiAl (inference); no GTAW-WAAM density number for NAB or CuNi found"),
    ("mig_pulsed", "cu_alloy", 0, INF, 99.5, 0.4, "P",
     "https://doi.org/10.3390/met10020215; https://doi.org/10.3390/ma9080652",
     f"{RECORD} W08 (NAB by pulsed GMAW at about 1 kW, full density) and W17 (NAB, pulsed spray, 'fully dense')"),
    ("cmt", "cu_alloy", 0, INF, 99.4, 0.4, "P",
     "https://doi.org/10.3390/ma17040876; https://doi.org/10.3390/ma17010050; https://doi.org/10.3390/met10091164",
     f"{RECORD} W09 (CuNi 70/30, no pores by OM), W10 (CuNi 90/10, small edge microporosity), W21 (NAB)"),
    ("pta_powder", "cu_alloy", 0, INF, 98.8, 1.0, "P/I",
     "https://doi.org/10.1016/j.wear.2019.203102; https://doi.org/10.3390/ma14040789",
     f"{ROUTES} PTA-powder: Al-bronze overlays made, density not reported; W-Cu 'only a few isolated pores'"),
    ("laser_ir_powder", "cu_alloy", 0, 700, 98.7, 0.8, "V/PP",
     "https://www.phillipscorp.com/wp-content/uploads/2026/04/InssTek-Materials-Database.pdf; "
     "https://arxiv.org/abs/2110.00103; https://doi.org/10.3390/ma18184301",
     f"{RECORD} L36 (InssTek Al-bronze 98.9 %), L37 (Al-bronze blends at 308-500 W average), L23 (Cu-38Ni pulsed "
     "0.4-0.47 kW, dense with preheat); PR 245: dense bulk CuNi/NAB at <= 500 W plausible, not published"),
    ("laser_ir_powder", "cu_alloy", 700, 1300, 99.5, 0.5, "PP/P",
     "https://doi.org/10.1088/1757-899X/1296/1/012036; https://doi.org/10.1016/j.addlet.2023.100136; "
     "https://doi.org/10.1007/s00170-019-03553-0",
     f"{RECORD} L29 (NAB > 99.8 % from rePOWDER powder), L38 (CuSn10 at 600-1100 W), L22 (CuNi 70/30 pre-alloyed "
     "nearly dense at 1 kW peak)"),
    ("laser_ir_powder", "cu_alloy", 1300, INF, 99.6, 0.4, "P",
     "https://doi.org/10.1186/s10033-022-00807-z; https://doi.org/10.3390/jmmp7040151",
     f"{RECORD} L27 (NAB, 3 kW class, defect-free) and L14 (CuCrZr 99.99 % at 1.1-2 kW, a harder alloy)"),
    ("laser_ir_wire", "cu_alloy", 0, 900, 98.0, 1.5, "I", "", "inference: below the published laser-wire NAB powers"),
    ("laser_ir_wire", "cu_alloy", 900, INF, 99.3, 0.6, "V/PP/P",
     "https://meltio3d.com/wp-content/uploads/2026/09/Meltio_Marine_Bronze_ErCuNiAl_datasheet_v9_25-09-2026.pdf; "
     "https://programmaster.org/PM/PM.nsf/ApprovedAbstracts/753C5FF848FE53C885258B5B001B4244; "
     "https://doi.org/10.3390/met11071023",
     f"{RECORD} W19 (Meltio IR 1.1 kW NAB, no CT voids), Oregon State 600-1200 W NAB ({PR245}), W12 (9 kW NAB "
     "98.8 %)"),
    ("laser_blue_powder", "cu_alloy", 0, 400, 98.5, 1.2, "I", "", "inference; no blue powder NAB/CuNi record"),
    ("laser_blue_powder", "cu_alloy", 400, INF, 99.3, 0.8, "I",
     "https://www.programmaster.org/PM/PM.nsf/ApprovedAbstracts/A484837CF70F5FAC85258CB4007428A7",
     f"inference: higher absorptivity than IR; blue wire CuNi 70/30 at 0.7-1 kW had weak interlayer fusion ({PR245})"),
    ("laser_blue_wire", "cu_alloy", 800, INF, 99.6, 0.5, "V",
     "https://meltio3d.com/wp-content/uploads/2026/09/Meltio_Marine_Bronze_ErCuNiAl_datasheet_v9_25-09-2026.pdf",
     f"{RECORD} W18 (Meltio blue 1 kW NAB 99.98 %)"),
    ("laser_blue_wire", "cu_alloy", 0, 800, 98.5, 1.2, "I", "", "inference"),
    ("laser_green_powder", "cu_alloy", 0, INF, 99.0, 1.2, "I", "", "inference; no green Cu-alloy DED record"),
    ("laser_green_wire", "cu_alloy", 0, INF, 99.0, 1.2, "I", "", "inference"),
    ("tig_wire", "pure_cu", 0, INF, 97.5, 1.5, "P/T",
     "https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf; "
     "https://run.unl.pt/bitstreams/5a814136-0d18-4048-975d-bd1d4f4e7c06/download",
     f"{ROUTES} README (a)1: 99.99 % Cu wire under a local torch shield was porous (Williams et al., RAPDASA "
     f"2019); {RECORD} W29 (GTAW pure Cu, pores; thesis). Density not given: 97.5 is an estimate", "local"),
    ("tig_wire", "pure_cu", 0, INF, 99.5, 0.6, "P",
     "https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf",
     f"{ROUTES} README (a)1: TIG with cold 99.99 % Cu wire in an argon tent below 800 ppm O2 at 125-150 A: no "
     "visible pores and 102 % IACS 45 mm above the steel base (Williams et al., RAPDASA 2019, one conference paper); "
     "102 % IACS implies full density (inference)", "inert"),
    ("mig_pulsed", "pure_cu", 0, INF, 99.0, 0.8, "P/I",
     "https://doi.org/10.3390/app14209188",
     f"{RECORD} W01 (CMT+Pulse on ERCu-type wire: 0.28 % pore area with a short arc, 3.98 % with a long one); "
     "pulsed MIG without CMT inferred"),
    ("cmt", "pure_cu", 0, INF, 99.5, 0.5, "P",
     "https://doi.org/10.3390/app14209188; https://doi.org/10.1177/09544089241245116",
     f"{RECORD} W01 (0.28 % pores), W05 (straight pure-Cu CMT wall); wire is ERCu-type (about 98 % Cu)"),
    ("pta_powder", "pure_cu", 0, INF, 97.0, 2.0, "I", "",
     f"{ROUTES} PTA-powder: no pure-Cu data; Cu partly boiled off in W-Cu PTA claddings"),
    ("laser_ir_powder", "pure_cu", 0, 1400, 95.0, 2.5, "I", "https://doi.org/10.1016/j.jmapro.2020.09.008",
     f"{PR245}: no dense IR DED of pure Cu at <= 500 W found; RRCAT needed 22.5 kJ/g at 2 kW ({RECORD} L01)"),
    ("laser_ir_powder", "pure_cu", 1400, 1900, 97.5, 1.5, "I", "", "inference between the 1 kW and 2 kW records"),
    ("laser_ir_powder", "pure_cu", 1900, INF, 99.5, 0.6, "P", "https://doi.org/10.1016/j.jmapro.2020.09.008",
     f"{RECORD} L01 (about 99.9 % at 2 kW fiber, RRCAT)"),
    ("laser_ir_wire", "pure_cu", 0, 1900, 95.0, 2.5, "I", "", "inference"),
    ("laser_ir_wire", "pure_cu", 1900, INF, 98.0, 1.5, "I", "", "inference"),
    ("laser_blue_powder", "pure_cu", 0, 300, 97.5, 1.5, "P", "https://doi.org/10.1007/s00170-024-14789-w",
     f"{RECORD} L03 (0.1 % porosity at 180 W, multi-beam, single layers on steel, 36 % capture)"),
    ("laser_blue_powder", "pure_cu", 300, 800, 98.5, 1.5, "P", "https://doi.org/10.1016/j.jmapro.2022.11.064",
     f"{RECORD} L02 (650 W: 99.6 % on a 1,000 mm3 part, 94.1 % on 8,000 mm3)"),
    ("laser_blue_powder", "pure_cu", 800, INF, 99.3, 0.8, "PP/P",
     "https://doi.org/10.1117/12.2506007; https://doi.org/10.1016/j.matlet.2024.137082",
     f"{RECORD} L11 (1 kW blue cladding of pure Cu), L09 (3.5 kW blue, no significant pores)"),
    ("laser_blue_wire", "pure_cu", 0, INF, 98.0, 1.5, "PP/V", "https://doi.org/10.1117/12.3001994",
     f"{RECORD} W04 (blue 500 W wire, single layer); Meltio pure Cu in development"),
    ("laser_green_powder", "pure_cu", 0, INF, 97.5, 2.0, "P", "https://doi.org/10.1007/s00170-020-05117-z",
     f"{RECORD} L10 (green 515 nm: physics only, 0.73 % of power into melting on a Cu substrate)"),
    ("laser_green_wire", "pure_cu", 0, INF, 97.0, 2.0, "I", "", "inference"),
]
EV_COLS = ["route_key", "alloy_class", "p_lo_w", "p_hi_w", "density_pct", "sd_pct", "evidence_level", "refs",
           "basis", "atm"]   # atm: "" any; "local" torch shield only; "inert" tent, box, chamber or glovebox


def write_meltpool(src):
    """Keep v = 10 mm/s rows for the alloys and sources the model uses."""
    import pandas as pd
    df = pd.read_csv(src)
    keep = df[(df.v_mm_s == 10.0) & df.alloy.isin(["Cu", "NAB", "CuNi90", "CuNi70"])]
    cols = ["alloy", "source", "T0_C", "v_mm_s", "P_fusion_thick", "P_fusion_wall", "P_fusion_thick_lowA",
            "P_fusion_thick_highA", "P_fusion_wall_lowA", "P_fusion_wall_highA"]
    out = HERE / "inputs" / "meltpool_fusion_power.csv"
    out.parent.mkdir(exist_ok=True)
    keep[cols].to_csv(out, index=False)
    (HERE / "inputs" / "README.md").write_text(
        "# Inputs copied from other folders\n\n"
        f"`meltpool_fusion_power.csv`: rows of `{MELT}` (the melt-pool worker's model, issue 469) at v = 10 mm/s for "
        "Cu, NAB, CuNi 90/10 and CuNi 70/30, read 2026-12-16. `P_fusion_wall` is the power the model needs to fuse "
        "onto a wall, `P_fusion_thick` onto a thick plate of the same alloy (W of beam for lasers, W of arc for GTAW "
        "and PTA). Refresh with `inputs.py --meltpool <path to process_windows.csv>`.\n")
    return len(keep)


# Import duty and brokerage on lasers made in China: +25 % on the expected and high price; the low end assumes the
# seller ships duty paid. Estimate, the same allowance as the design worker's custom-ded/design/bom.csv line L02
# (the tariff on HTS 9013.20 was not checked).
DUTY = 0.25
DUTY_IDS = ["H-IR500", "H-IR1000", "H-IR1000AHR", "H-IR800AC", "H-IR1500", "H-IR2000"]


def add_duty(rows):
    for o in rows:
        if o["option_id"] in DUTY_IDS:
            o["cost_expected"] = int(round(o["cost_expected"] * (1 + DUTY), -1))
            o["cost_high"] = int(round(o["cost_high"] * (1 + DUTY), -1))
            o["status"] += "; + import duty (estimate)"
            o["source_url"] += ("; expected and high include +25 % import duty and brokerage (estimate, as "
                                "custom-ded/design/bom.csv L02)")
    return rows


def main():
    add_duty(O)
    ap = argparse.ArgumentParser()
    ap.add_argument("--meltpool", default=str(DED / "sim" / "meltpool" / "process_windows.csv"))
    a = ap.parse_args()
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for o in O:
            w.writerow(o)
    with open(HERE / "evidence.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(EV_COLS)
        for e in EV:
            e = tuple(e) + (("",) if len(e) == 9 else ())
            w.writerow(["inf" if x == INF else x for x in e])
    (DED / "pareto").mkdir(exist_ok=True)
    shutil.copy(HERE / "options.csv", DED / "pareto" / "options.csv")
    n = None
    if Path(a.meltpool).exists():
        n = write_meltpool(a.meltpool)
    print(f"options.csv: {len(O)} rows; evidence.csv: {len(EV)} rows; meltpool rows: "
          f"{n if n is not None else 'kept (source not found)'}")


if __name__ == "__main__":
    main()
