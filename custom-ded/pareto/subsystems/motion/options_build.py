"""Write options.csv for the CuDED-1 motion study (issue 522) from the priced parts below.

    python3 options_build.py        # about 1 s; writes options.csv next to this file

Each option is a whole XYZ motion subsystem as installed (axes, drives, supply, covers, switches, cables and the
step/dir card the fast track's M-LINKIT calls its controller), so a row can replace M-LINKIT in a scratch copy of
custom-ded/fast-track/options.csv. Live reads are logged in reads.csv; everything else is labeled estimate.
"""
import csv
import json
from pathlib import Path

import motion_model as mm

HERE = Path(__file__).resolve().parent
R = "2026-12-17"          # read date of this session's live reads
DUTY = 0.25               # import duty allowance on Chinese mechanical parts (estimate, the BOM's L02 allowance)
GBP_USD = 1.27            # exchange rate (estimate, not read)

# ---- parts read live (reads.csv) --------------------------------------------------------------------------------
FSL120 = 766.00           # FUYU FSL120, 1-99 pieces, Alibaba (Chengdu Fuyu Technology), 04:29
FSL120_AE = 913.19        # 'For FSL120 ... 100kg ... 1500mm' on AliExpress, 04:16 (upper bound per axis)
HGR20_300 = 157.53        # AliExpress 'CNC HGR20 SFU1605 ... Stroke 300mm', 04:18
HGR20_HD = 264.69         # AliExpress '250kg Heavy Duty ... Dust Cover HGR20 Double Track ... 4*HGH20', 04:18
HGR20_Z = 357.77          # AliExpress 'Z Axis Linear Module Sliding Table HGR20 ... 1605 1610', 04:18
HGR20_HI = 392.12         # AliExpress 'MHTNC HGH20CA HGR20 ... SFU1605 SFU1610 ... L100mm To 2000mm', 04:18
TBI_LO, TBI_HI = 169.10, 349.80   # TBI JTG12 120 mm module, Alibaba, 04:24 (range over length and screw)
TBI_SHIP_LO, TBI_SHIP_HI = 4.25, 24.25
KNK_KD_HI = 689.99        # KNK KD fully sealed 70-120 kg, top of $199.99-689.99, Alibaba, 04:23
CBEAM_GBP_LO, CBEAM_GBP = 125.10, 128.76   # Ooznest C-Beam screw drive, 344 mm travel, 04:27
# drives (StepperOnline through the lab Pi, 04:14-04:15)
CL_KIT_30, CL_KIT_20 = 64.34, 58.66        # 1-CL57T-S30A-V41, 1-CL57T-S20-V41
BRAKE_20, BRAKE_12, CL_DRV = 68.10, 62.95, 36.39   # 23HS30-5004D-E1000-B280, 23HS22-4004D-E1000-B280, CL57T-V41
A6, A6_BRAKE = 98.43, 121.56                # A6-RS400H2A1-M17, A6-RS400H2B1-M17 (pulse/RS485/analog input)
T6, T6_BRAKE = 192.56, 240.70               # T6-RS400H2A3-M17S, T6-RS400H2B3-M17S
PSU = 36.11               # Mean Well LRS-350-48 at TRC (price audit, 2026-12-16 22:55Z; re-read refused 429 today)
MESA = 149.00             # Mesa 7I96S (out of stock), 04:14
MESA_HI = 219.00          # the BOM's C01 high
ZABER_LRQ300, ZABER_LRQ150, ZABER_LSM200 = 4077.0, 3515.0, 3136.0   # zaber.com, 04:14 and 04:25
COVERS = (250.0, 360.0, 600.0)  # BOM M05: screw covers, 6 switches, drag chain, cables (estimate; spiral steel
                                # screw covers list at $13.65-41.19 on AliExpress, 04:27)

FIT_TABLE = ["booth", "box", "chamber", "glovebox", "ssglovebox"]

U = dict(
    fuyu="https://www.alibaba.com/product-detail/_60770139692.html (FUYU FSL120, $766 for 1-99 pieces, 100 kg horizontal, 50 kg vertical, 0.01 mm, ocean freight from $0.84/kg with a 50 kg minimum and 17-24 days, read 2026-12-17)",
    fuyu_ae="https://www.aliexpress.us/w/wholesale-FSL120-ball-screw-linear-module.html ('For FSL120 ... 100kg ... 1500mm' $908.49-913.19, read 2026-12-17)",
    fuyu_spec="https://www.fuyumotion.com/heavy-duty-compact-ball-screw-linear-axis-robot-arm-product/ (FSL120: 50-1500 mm, 0.01 mm, 100 kg, G1610/G2020, fully enclosed, no price, read 2026-12-17)",
    so_cl="https://www.omc-stepperonline.com/search/CL57T (1-CL57T-S30A-V41 $64.34, 1-CL57T-S20-V41 $58.66, CL57T-V41 $36.39, read 2026-12-17)",
    so_brake="https://www.omc-stepperonline.com/search/closed%20loop%20brake%20nema%2023 (23HS30-5004D-E1000-B280 $68.10, 23HS22-4004D-E1000-B280 $62.95, read 2026-12-17)",
    so_servo="https://www.omc-stepperonline.com/search/servo%20motor%20kit%20400w (A6-RS400H2A1-M17 $98.43, A6-RS400H2B1-M17 with brake $121.56, T6 $192.56 and $240.70, read 2026-12-17)",
    psu="https://www.trcelectronics.com/View/Mean-Well/LRS-350-48.shtml (LRS-350-48 $36.11, price audit 2026-12-16; 429 on 2026-12-17)",
    mesa="https://store.mesanet.com/index.php?route=product/product&path=83_85&product_id=374 (7I96S $149, out of stock, read 2026-12-17)",
    covers="https://www.aliexpress.us/w/wholesale-ball-screw-bellows-dust-cover.html (spiral steel screw covers $13.65-41.19, read 2026-12-17)",
    hgr="https://www.aliexpress.us/w/wholesale-HGR20-SFU1610-ball-screw-linear-module-300mm.html (HGR20/SFU1605 300 mm $157.53; 250 kg heavy-duty table with dust cover $264.69; HGR20 Z module $357.77; MHTNC $392.12; search-page prices, read 2026-12-17)",
    tbi="https://www.alibaba.com/product-detail/Width-120mm-Embedded-Rail-TBI-Ball_1601142437077.html (TBI JTG12, $169.10-349.80, shipping $4.25-24.25, guaranteed delivery Jan 23-Feb 21, read 2026-12-17)",
    knk="https://www.alibaba.com/product-detail/KNK-KTH-Width-40-120mm-Dust_1601935446701.html (KNK KTH dust-proof $89.99-459.99; KNK KD fully sealed 70-120 kg $199.99-689.99; ocean 17-24 days, read 2026-12-17)",
    velmex="https://velmex.com/product/bislide-motorized-lead-screw (MN10: 136 kg horizontal, 45 kg vertical, 56.5 N m cantilever, 4 um repeatability, 0.013 mm backlash, -18 to 82 C; price by RFQ, read 2026-12-17)",
    kk_used="https://nextdayautomation.com/products/used-hiwin-kk8610c-340-linear-motion-ball-screw-single-axis-robot-t-225mm-lead-10mm (used KK8610C-340, 225 mm travel, $400, read 2026-12-17)",
    kk_proax="https://proax.ca/en/product/2131016/hiwkk8610c340a2fecs0 (KK8610C-340A2-FECS0, Price N/A, read 2026-12-17)",
    misumi="https://us.misumi-ec.com/vona2/result/?Keyword=single%20axis%20actuator%20ball%20screw%20300mm (34 single-axis actuators, cover option, 0-43 days to ship; prices not rendered, read 2026-12-17)",
    cbeam="https://ooznest.co.uk/?s=c-beam+linear+actuator&post_type=product (C-Beam screw drive, 344 mm travel, GBP 125.10-128.76, read 2026-12-17)",
    zlrq="https://www.zaber.com/products/linear-stages/X-LRQ-E (X-LRQ300 $4,077, X-LRQ150 $3,515, 1-5 days, built-in controller, read 2026-12-17)",
    zlrq_spec="https://www.zaber.com/products/linear-stages/X-LRQ-E/specs?part=X-LRQ300HL-E01 (55 um accuracy, <5 um repeatability, <25 um backlash, 30 N m moments, 0-50 C, read 2026-12-17)",
    zlsm="https://www.zaber.com/products/linear-stages/X-LSM-E (X-LSM200 $3,136, 25 kg, 55 N thrust, 1-5 days, read 2026-12-17)",
    newport="https://www.newport.com/p/ILS250CC (ILS250CC $7,215, 3 weeks, 250 mm, 250 N; IMS300CC $9,042, 8 weeks, read 2026-12-17)",
    tormach="https://tormach.com/440m (440M from $8,963, travel 254 x 159 x 254 mm, table 68 kg, read 2026-12-17)",
)


def rest(kind="cl"):
    """Drives, supply, covers/switches/cables and the step/dir card, (low, expected, high)."""
    if kind == "cl":
        low = 2 * CL_KIT_20 + BRAKE_12 + CL_DRV + PSU + COVERS[0] + MESA
        exp = 2 * CL_KIT_30 + BRAKE_20 + CL_DRV + PSU + COVERS[1] + MESA
        high = 900.0 + 90.0 + COVERS[2] + MESA_HI          # BOM M03 high (Teknic ClearPath class), M04 high
    elif kind == "servo":
        low = 2 * A6 + A6_BRAKE + 20.0 + COVERS[0] + MESA   # + AC fusing and filter (estimate)
        exp = 2 * A6 + A6_BRAKE + 30.0 + COVERS[1] + MESA
        high = 2 * T6 + T6_BRAKE + 60.0 + COVERS[2] + MESA_HI
    else:
        raise ValueError(kind)
    return low, exp, high


def row(oid, label, cost, lead, hours, wall_kw, fm, status, sources, notes, compat="motion=cartesian",
        safety="yes", read_utc=f"{R} 04:30 UTC"):
    fm = dict(fm)
    fm.setdefault("shared", False)
    err = mm.nozzle_error_um(fm)
    fm["nozzle_err_um"] = err["total"]
    fm["risk"] = mm.risk(fm)
    fails = mm.gates(fm, wall_kw)
    fm["gates_failed"] = fails
    return dict(option_id=oid, area="motion", label=label,
                cost_low=round(cost[0], 2), cost_expected=round(cost[1], 2), cost_high=round(cost[2], 2),
                lead_weeks_low=lead[0], lead_weeks_expected=lead[1], lead_weeks_high=lead[2],
                build_hours=hours, wall_kw=wall_kw, compat=compat, function_metrics=json.dumps(fm),
                safety_pass=safety, status=status, source_url="; ".join(sources), read_utc=read_utc, notes=notes)


def options():
    rows = []
    rcl, rsv = rest("cl"), rest("servo")
    trav = [300, 300, 200]

    # ---- the fast track's rows, re-read -----------------------------------------------------------------------
    mods = 3 * FSL120 * (1 + DUTY)
    rows.append(row(
        "M-LINKIT", "Ballscrew XYZ linear-module kit (300 mm, closed-loop steppers) + controller: CuDED-1's build, "
        "2 x FUYU FSL120 300 mm (XY table) + FSL120 200 mm Z, 3 x CL57T closed-loop NEMA 23 (Z with brake), "
        "48 V supply, covers and switches, Mesa 7I96S",
        (mods + 42 + rcl[0], mods + 300 + rcl[1], 3 * FSL120_AE * (1 + DUTY) + 600 + rcl[2]),
        (3, 6, 10), 60, 0.4,
        dict(kind="cartesian", payload_kg=100, fits=FIT_TABLE, payload_v_kg=50, z_moment_nm=None,
             repeatability_um=20, backlash_um=20, k_roll_nm_per_deg=1500, speed_mm_s=200, travel_mm=trav,
             step_dir=True, sealing="enclosed", max_temp_c=60, z_brake=True, drive="closed-loop stepper",
             p_ingress=0.10, p_thermal=0.05, p_integration=0.10, p_supply=0.15),
        "listing (modules, drives, card); estimate (freight, duty, covers, lead)",
        [U["fuyu"], U["fuyu_ae"], U["fuyu_spec"], U["so_cl"], U["so_brake"], U["psu"], U["mesa"], U["covers"]],
        "fast track had $1,500/$2,500/$5,000 and 2/3/5 weeks (estimate). Modules at FUYU's own listing ($766 each, "
        "the BOM estimated $350 and $300) plus 25 % duty (estimate) and freight ($42 ocean minimum to $600, "
        "estimate); high uses the AliExpress FSL120 listing ($913.19). Lead: 17-24 days ocean transit as listed "
        "plus production and customs (estimate); high covers the Chinese New Year closure (estimate). The listing "
        "says 'with motor'; the closed-loop kits are still counted. Repeatability: FUYU gives 0.01-0.02 mm; "
        "backlash and roll stiffness are estimates."))

    rows.append(row(
        "M-PRECSTAGE", "Precision motorized stages, XYZ (Zaber/Newport class)",
        (3 * ZABER_LSM200, 2 * ZABER_LRQ300 + ZABER_LRQ150 + 150, 26500), (1, 1, 3), 30, 0.3,
        dict(kind="cartesian", payload_kg=100, fits=FIT_TABLE, payload_v_kg=20, z_moment_nm=30,
             repeatability_um=5, backlash_um=25, k_roll_nm_per_deg=1180, speed_mm_s=110, travel_mm=trav,
             step_dir=False, sealing="unstated", max_temp_c=50, z_brake=False, drive="integrated controller",
             p_ingress=0.15, p_thermal=0.15, p_integration=0.40, p_supply=0.05),
        "listing", [U["zlrq"], U["zlrq_spec"], U["zlsm"], U["newport"]],
        "fast track had $9,408/$11,819/$26,500 and 2/4/8 weeks: prices unchanged on 2026-12-17, lead now 1-5 days "
        "(Zaber) to 3 weeks (Newport). For CuDED-1 it fails three gates: the stages have built-in controllers "
        "(no step/dir input stated, so LinuxCNC can't drive them), the Z's 30 N m moment rating is under the head's "
        "44 N m on its 300 mm arm (X-LRQ, 200 N continuous thrust), and the low case's X-LSM carries 25 kg and "
        "55 N, under the 29 kg table and the 15 kg head. Zaber's operating range is 0-50 C."))

    rows.append(row(
        "M-CNCCONV", "Used benchtop CNC mill converted (head on the spindle mount)", (4000, 7000, 11000), (1, 3, 6),
        100, 0.4,
        dict(kind="cartesian", payload_kg=68, fits=["booth", "box", "chamber"], payload_v_kg=20, z_moment_nm=None,
             repeatability_um=20, backlash_um=25, k_roll_nm_per_deg=20000, speed_mm_s=100,
             travel_mm=[254, 159, 254], step_dir=True, sealing="mill ways (leaky)", max_temp_c=60, z_brake=False,
             drive="mill", fits_cuded1=False,
             p_ingress=0.30, p_thermal=0.05, p_integration=0.30, p_supply=0.10),
        "estimate; listing (high)", [U["tormach"]],
        "fast track's numbers kept (no used unit found; eBay refuses automated reads). The Tormach 440M behind its "
        "high case travels 254 x 159 x 254 mm, under the 300 x 300 mm gate, and a mill does not fit CuDED-1's "
        "0.38 m3 chamber; a mill with 300 mm of Y (a Haas Mini Mill class, 406 x 305 x 254 mm) is a larger machine "
        "(used price not read: Machinio refused, 403).", read_utc=f"{R} 04:25 UTC"))

    rows.append(row(
        "M-UR12E", "The lab's UR12e moved off its MiR250 onto a fixed, dowel-pinned pedestal, carrying the head "
        "(shared with other projects)", (1000, 2500, 5000), (1, 2, 4), 60, 0.5,
        dict(kind="robot", shared=True, payload_kg=12, fits=["booth", "robotcell"], travel_mm=[600, 600, 600],
             repeatability_um=50, backlash_um=0, k_roll_nm_per_deg=1000, step_dir=False, fits_cuded1=False,
             p_ingress=0.20, p_thermal=0.05, p_integration=0.40, p_supply=0.0),
        "estimate", ["custom-ded/lab-fit/robots.md (do not deposit with the arm on its MiR250: 4-26 mm docking "
                     "error; head + hoses 52-64 % of payload)"],
        "fast track's row unchanged (the lab owns the arm; nothing to re-read). Off CuDED-1 by decision 7: the arm "
        "needs a walk-in Class 1 cell, not the 0.38 m3 chamber, and its own controller, not step/dir.",
        compat="motion=robot", safety="conditional (guarding)", read_utc="2026-12-16"))

    # ---- new options ------------------------------------------------------------------------------------------
    rows.append(row(
        "M-FSLSERVO", "As M-LINKIT (2 x FUYU FSL120 XY + FSL120 Z) with 400 W AC servos on step/dir "
        "(StepperOnline A6, 17-bit absolute encoders, IP67 motors; Z with brake), no 48 V supply",
        (mods + 42 + rsv[0], mods + 300 + rsv[1], 3 * FSL120_AE * (1 + DUTY) + 600 + rsv[2]),
        (3, 6, 10), 66, 0.6,
        dict(kind="cartesian", payload_kg=100, fits=FIT_TABLE, payload_v_kg=50, z_moment_nm=None,
             repeatability_um=20, backlash_um=20, k_roll_nm_per_deg=1500, speed_mm_s=200, travel_mm=trav,
             step_dir=True, sealing="enclosed; IP67 motors", max_temp_c=60, z_brake=True, drive="AC servo",
             p_ingress=0.08, p_thermal=0.05, p_integration=0.15, p_supply=0.15),
        "listing (modules, drives, card); estimate (freight, duty, covers, AC fusing, lead)",
        [U["fuyu"], U["fuyu_ae"], U["so_servo"], U["mesa"], U["covers"]],
        "Servo kits cost $85 more than the closed-loop set (live) and drop the 48 V supply; they run on 220 V AC "
        "(estimate, input not read) and need tuning (+6 h, estimate). Wall power 0.6 kW with the drives' current "
        "limits set (estimate; 3 x 400 W rated). IP67 motors suit a powder chamber better than open NEMA 23 frames."))

    hd = (2 * HGR20_HD + HGR20_Z) * (1 + DUTY)
    rows.append(row(
        "M-HGR20", "Generic double-rail sliding tables (HGR20 rails, 4 HGH20CA blocks, SFU1605/1610 C7 screw), "
        "300 mm XY + 200 mm Z, with steel spiral screw covers and rail wipers; 3 x CL57T, 48 V supply, Mesa 7I96S",
        (3 * HGR20_300 * (1 + DUTY) + rcl[0], hd + 50 + 150 + rcl[1], 3 * HGR20_HI * (1 + DUTY) + 150 + 150 + rcl[2]),
        (2, 4, 8), 90, 0.4,
        dict(kind="cartesian", payload_kg=250, fits=FIT_TABLE, payload_v_kg=50, z_moment_nm=None,
             repeatability_um=30, backlash_um=50, k_roll_nm_per_deg=3000, speed_mm_s=100, travel_mm=trav,
             step_dir=True, sealing="open: covers added", max_temp_c=80, z_brake=True, drive="closed-loop stepper",
             p_ingress=0.30, p_thermal=0.05, p_integration=0.20, p_supply=0.10),
        "listing (search-page prices, variant not shown); estimate (duty, rail covers, lead)",
        [U["hgr"], U["covers"], U["so_cl"], U["so_brake"], U["psu"], U["mesa"]],
        "Cheapest table that meets the load: the heavy-duty listing claims 250 kg. AliExpress product pages render "
        "no data through the lab Pi, so the stroke variant behind each search-page price is not confirmed. Open "
        "rails need covers ($150 added, estimate) and the C7 rolled single-nut screws have more backlash (50 um, "
        "estimate). Lead not shown on the search page (estimate)."))

    rows.append(row(
        "M-CNMOD", "Chinese enclosed or semi-enclosed ball-screw modules from other makers (TBI JTG12 120 mm, "
        "KNK KD fully sealed 70-120 kg class), 300 mm XY + 200 mm Z; 3 x CL57T, 48 V supply, Mesa 7I96S",
        (3 * TBI_LO * (1 + DUTY) + 3 * TBI_SHIP_LO + rcl[0], 3 * 260.0 * (1 + DUTY) + 3 * TBI_SHIP_HI + rcl[1],
         3 * KNK_KD_HI * (1 + DUTY) + 150 + rcl[2]),
        (5, 7, 10), 70, 0.4,
        dict(kind="cartesian", payload_kg=70, fits=FIT_TABLE, payload_v_kg=20, z_moment_nm=None,
             repeatability_um=20, backlash_um=20, k_roll_nm_per_deg=1000, speed_mm_s=200, travel_mm=trav,
             step_dir=True, sealing="enclosed or semi-enclosed", max_temp_c=60, z_brake=True,
             drive="closed-loop stepper",
             p_ingress=0.15, p_thermal=0.05, p_integration=0.20, p_supply=0.15),
        "listing (ranges); estimate (expected module price, duty, lead)",
        [U["tbi"], U["knk"], U["so_cl"], U["so_brake"], U["psu"], U["mesa"]],
        "Listings give ranges over length and screw; $260 a module (expected) is an estimate inside TBI's "
        "$169.10-349.80. Alibaba guarantees TBI's delivery for Jan 23-Feb 21 (5-9 weeks). Load, repeatability and "
        "sealing are the listings' claims or estimates (KNK: 70-120 kg, fully sealed)."))

    rows.append(row(
        "M-VELMEX", "Velmex BiSlide MN10 lead-screw stages (15 in. XY, 10 in. Z, E01 screw) with way covers, "
        "driven by 3 x CL57T closed-loop NEMA 23 (Z with brake), 48 V supply, Mesa 7I96S",
        (3 * 900 + 3 * 100 + rcl[0], 3 * 1600 + 3 * 150 + rcl[1], 3 * 2500 + 3 * 250 + rcl[2]),
        (2, 3, 6), 50, 0.4,
        dict(kind="cartesian", payload_kg=136, fits=FIT_TABLE, payload_v_kg=45, z_moment_nm=56.5,
             repeatability_um=4, backlash_um=13, k_roll_nm_per_deg=10272, speed_mm_s=50, travel_mm=trav,
             step_dir=True, sealing="way covers", max_temp_c=82, z_brake=True, drive="closed-loop stepper",
             p_ingress=0.20, p_thermal=0.05, p_integration=0.05, p_supply=0.10),
        "data sheet (specs); estimate (price: quote only; lead)",
        [U["velmex"], U["so_cl"], U["so_brake"], U["psu"], U["mesa"]],
        "Velmex publishes no prices (RFQ); $900-2,500 a stage and $100-250 a way cover are estimates. Specs are "
        "Velmex's: 136 kg horizontal, 45 kg vertical, 56.5 N m cantilever, 4 um repeatability, 0.013 mm backlash "
        "(E01), 0.076 mm straight line, -18 to 82 C, and 0.000011 degrees of deflection per in-lb (10,272 N m per "
        "degree). Motors are sold separately, so any step/dir drive runs it. A lead screw at 0.1 in. per turn gives "
        "about 50 mm/s (estimate), enough for 5-20 mm/s deposition. US-made: no duty."))

    rows.append(row(
        "M-KKHIWIN", "HIWIN KK86/KK100 single-axis robots, C grade with cover strip, 300 mm XY + 200 mm Z, NEMA 23 "
        "flange; 3 x CL57T, 48 V supply, Mesa 7I96S",
        (3 * 900 + rcl[0], 3 * 1300 + rcl[1], 3 * 1800 + rcl[2]), (2, 4, 8), 50, 0.4,
        dict(kind="cartesian", payload_kg=60, fits=FIT_TABLE, payload_v_kg=20, z_moment_nm=None,
             repeatability_um=10, backlash_um=20, k_roll_nm_per_deg=1000, speed_mm_s=300, travel_mm=trav,
             step_dir=True, sealing="cover strip", max_temp_c=80, z_brake=True, drive="closed-loop stepper",
             p_ingress=0.15, p_thermal=0.05, p_integration=0.05, p_supply=0.10),
        "estimate (quote only)", [U["kk_proax"], U["kk_used"]],
        "No new KK price is public (Proax: 'Price N/A'); $900-1,800 an axis is an estimate. A used KK8610C-340 "
        "lists at $400 but travels 225 mm. Payload and stiffness are estimates."))

    rows.append(row(
        "M-USCAT", "US catalog single-axis ball-screw actuators with covers (MISUMI, Thomson, Lintech class), "
        "300 mm XY + 200 mm Z; 3 x CL57T, 48 V supply, Mesa 7I96S",
        (3 * 1000 + rcl[0], 3 * 1500 + rcl[1], 3 * 2500 + rcl[2]), (1, 3, 7), 50, 0.4,
        dict(kind="cartesian", payload_kg=50, fits=FIT_TABLE, payload_v_kg=20, z_moment_nm=None,
             repeatability_um=10, backlash_um=20, k_roll_nm_per_deg=1000, speed_mm_s=300, travel_mm=trav,
             step_dir=True, sealing="cover", max_temp_c=60, z_brake=True, drive="closed-loop stepper",
             p_ingress=0.15, p_thermal=0.05, p_integration=0.05, p_supply=0.10),
        "estimate (prices not rendered or quote only)", [U["misumi"]],
        "MISUMI lists 34 screw-driven single-axis actuators with a cover option and 0-43 days to ship, but its "
        "prices render only in a browser session; Thomson and Lintech were not read. All numbers are estimates."))

    rows.append(row(
        "M-CBEAM", "V-slot C-Beam lead-screw actuators (OpenBuilds class; Ooznest), 344 mm travel, NEMA 23; "
        "3 x CL57T, 48 V supply, Mesa 7I96S (for comparison)",
        (3 * CBEAM_GBP_LO * GBP_USD + 50 + rcl[0], 3 * CBEAM_GBP * GBP_USD + 80 + rcl[1],
         3 * CBEAM_GBP * GBP_USD + 150 + rcl[2]), (1, 2, 4), 50, 0.4,
        dict(kind="cartesian", payload_kg=15, fits=FIT_TABLE, payload_v_kg=10, z_moment_nm=None,
             repeatability_um=50, backlash_um=50, k_roll_nm_per_deg=100, speed_mm_s=100, travel_mm=[344, 344, 344],
             step_dir=True, sealing="open V-wheels", max_temp_c=60, z_brake=True, drive="closed-loop stepper",
             p_ingress=0.50, p_thermal=0.05, p_integration=0.10, p_supply=0.05),
        "listing (actuators); estimate (exchange rate, freight, payload)",
        [U["cbeam"], "https://openbuildspartstore.com/ (redirects to openbuilds.com, which did not resolve, "
         "2026-12-17)", U["so_cl"], U["psu"], U["mesa"]],
        "GBP at 1.27 USD (estimate). The OpenBuilds store's domain no longer resolves; Ooznest sells the same "
        "C-Beam parts. V-wheels on an open extrusion carry about 15 kg (estimate) and foul with powder: off the "
        "front by the table-payload gate."))

    g4 = 4 * FSL120 * (1 + DUTY)
    drv4 = (3 * CL_KIT_20 + BRAKE_12 + CL_DRV, 3 * CL_KIT_30 + BRAKE_20 + CL_DRV)
    rows.append(row(
        "M-GANTRY", "Gantry over a fixed plate: 4 x FUYU FSL120 (two Y, one X, one Z) moving the head over the "
        "heater, hose and fiber chains in the chamber; 4 closed-loop drives, 48 V supply, Mesa 7I96S",
        (g4 + 60 + drv4[0] + PSU + 400 + MESA, g4 + 400 + drv4[1] + PSU + 600 + MESA,
         4 * FSL120_AE * (1 + DUTY) + 800 + 1200 + 90 + 900 + MESA_HI), (3, 6, 10), 90, 0.5,
        dict(kind="cartesian", layout="gantry", payload_kg=100, fits=["booth", "box"], payload_v_kg=50,
             z_moment_nm=None, repeatability_um=20, backlash_um=20, k_roll_nm_per_deg=1500, speed_mm_s=200,
             travel_mm=trav, step_dir=True, sealing="enclosed, above the melt pool", max_temp_c=60, z_brake=True,
             drive="closed-loop stepper", fits_cuded1=False,
             p_ingress=0.30, p_thermal=0.15, p_integration=0.20, p_supply=0.15),
        "listing (modules, drives, card); estimate (freight, duty, chains, lead)",
        [U["fuyu"], U["fuyu_ae"], U["so_cl"], U["so_brake"], U["psu"], U["mesa"],
         "custom-ded/design/architecture.md section 5 (a moving head needs a chamber about 1 m tall, 0.6 m3)"],
        "The layout CuDED-1 rejected: the heater and plate stand still, but the fiber, four powder hoses, three "
        "water lines and the gas line flex inside the chamber, the axes sit over the melt pool's plume and "
        "rebounding powder, and the chamber grows to about 0.6 m3 (more argon per purge). Chamber cost not "
        "included here."))
    return rows


COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]

if __name__ == "__main__":
    rows = options()
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        fm = json.loads(r["function_metrics"])
        print(f"{r['option_id']:12s} ${r['cost_low']:>9,.0f} ${r['cost_expected']:>9,.0f} ${r['cost_high']:>9,.0f} "
              f"{r['lead_weeks_expected']:>3} wk  err {fm['nozzle_err_um']:6.1f} um  risk {fm['risk']:.2f}  "
              f"gates {fm['gates_failed']}")
