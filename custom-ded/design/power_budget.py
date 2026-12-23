"""CuDED-1 power budget: wall power of each component and which laser fits which CB 154 power scenario (issue 469).

Run:  python custom-ded/design/power_budget.py        (standard library only, < 1 s)
Writes out/power-budget.md, out/power-budget.csv and out/power-budget.json next to this file.

Every number below has a source link, comes from the small heater model in this file, or says "estimate".
Circuit rules: a branch circuit carrying a continuous load (3 h or more, which every build is) may be loaded to
80 % of its breaker rating (NEC 210.19(A)/210.20(A): conductors and breaker sized at 125 % of the continuous load).
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# --------------------------------------------------------------------------------------------------------------------
# 1. Lasers: maximum wall draw from the makers' data sheets (read 2026-12-16)
# --------------------------------------------------------------------------------------------------------------------
JPT_RACK = "https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w"
JPT_AIR = "https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-air-cooled-800-2000w"
RAYCUS_C = "https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf"
RAYCUS_1500H = "https://en.raycuslaser.com/view/2057.html"
RAYCUS_C1000 = "https://rustan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf"   # read 2026-12-17
IPG_YLR = "https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf"
IPG_EFF = "https://www.ipgphotonics.com/products/lasers/industrial-cw-fiber-lasers/high-power-fiber-lasers"

LASERS = [
    # key, label, rated W, max wall W, cooling, supply, source
    dict(key="L750a", label="800 W air-cooled (JPT YDFLC-800-L-A)", p=800, wall=2800, cooling="air",
         supply="220 VAC", src=JPT_AIR, status="datasheet"),
    dict(key="L750w", label="750 W water-cooled (Raycus RFL-C750, older single-mode series)", p=750, wall=3750,
         cooling="water", supply="230 VAC +/-10 %", src=RAYCUS_C, status="datasheet (table 4)"),
    dict(key="L1000w", label="1 kW water-cooled (JPT YDFLC-1000-L2-W)", p=1000, wall=3000, cooling="water",
         supply="220 VAC", src=JPT_RACK, status="datasheet"),
    dict(key="L1000ipg", label="1 kW water-cooled (IPG YLR-1000)", p=1000, wall=2500, cooling="water",
         supply="200-240 VAC", src=IPG_YLR + " ; " + IPG_EFF,
         status="estimate: IPG gives no consumption; 'typically >40 % efficient' for YLS -> 1,000 W / 0.40"),
    dict(key="L1000r", label="1 kW water-cooled (Raycus RFL-C1000, the BOM's L01)", p=1000, wall=4000,
         cooling="water", supply="220 VAC +/-10 %", src=RAYCUS_C1000,
         status="datasheet (user guide Table 5, 'Max. Power Consumption 4000 W'; Table 3, power capacity 4.0 kW)"),
    dict(key="L1500a", label="1.5 kW air-cooled (JPT YDFLC-1500-L-A)", p=1500, wall=4000, cooling="air",
         supply="220 VAC", src=JPT_AIR, status="datasheet"),
    dict(key="L1500w", label="1.5 kW water-cooled (Raycus RFL-C020H-CE)", p=1500, wall=5400, cooling="water",
         supply="220 VAC", src=RAYCUS_1500H, status="datasheet ('<5400 W' maximum)"),
]
# The JPT water-cooled rack family draws 1,800 W at 500 W, 3,000 W at 1 kW and 6,000 W at 2 kW (JPT_RACK): 3.0 W of
# wall power per W of rated output at 1-2 kW, but 3.6 W/W at 500 W. jpt_wall() interpolates between those points and
# holds 3.6 W/W below 500 W, so the largest-laser search doesn't flatter lasers under 1 kW. Used to find the largest
# laser a scenario can carry.
JPT_WALL_POINTS = [(500, 1800), (1000, 3000), (2000, 6000)]
WALL_PER_W = 3.0          # JPT at 1-2 kW (text only; the search uses jpt_wall)


def jpt_wall(p):
    """Wall draw (W) of a JPT-class water-cooled laser of rated power p (W), from JPT_WALL_POINTS."""
    pts = JPT_WALL_POINTS
    if p <= pts[0][0]:
        return pts[0][1] / pts[0][0] * p
    for (p0, w0), (p1, w1) in zip(pts, pts[1:]):
        if p <= p1:
            return w0 + (w1 - w0) * (p - p0) / (p1 - p0)
    (p0, w0), (p1, w1) = pts[-2], pts[-1]
    return w1 + (w1 - w0) / (p1 - p0) * (p - p1)


WALL_PER_W_IPG = 2.5      # estimate (IPG ">40 %")
WALL_PER_W_RAYCUS = 4.0   # Raycus RFL-C1000: 4,000 W at 1 kW (RAYCUS_C1000, Table 5); the 1.5 kW RFL-C020H-CE is 3.6
LASER_TYPICAL_FRACTION = 0.8   # wall draw while depositing CuNi/NAB at ~80 % of rated power (estimate)

# --------------------------------------------------------------------------------------------------------------------
# 2. Substrate heater: hold power at 400 C and warm-up time (a lumped model; all inputs are estimates)
# --------------------------------------------------------------------------------------------------------------------
SIGMA = 5.670e-8
HEATER = dict(
    installed_w=1500,          # 6 x 250 W cartridge heaters, 1/2 in. x 6 in. (estimate; bom.csv)
    plate=(0.200, 0.200, 0.025), plate_rho=7850, plate_cp=550,      # steel plate (cp mean 20-400 C, estimate)
    sub=(0.150, 0.150, 0.012), sub_rho=8900, sub_cp=390,             # CuNi 90/10 substrate (estimate)
    eps_top=0.45,              # oxidized steel / CuNi under argon (estimate; 0.3-0.6)
    h_conv=6.0,                # W/m2K natural convection in argon plus purge (estimate: argon k is 0.7 x air)
    ins_k=0.08, ins_t=0.025,   # calcium-silicate board under the plate, W/m K and m (estimate)
    t_set=400.0, t_room=25.0,
)


def heater_loss(t, h=HEATER):
    a_top = h["plate"][0] * h["plate"][1]
    a_edge = 2 * (h["plate"][0] + h["plate"][1]) * h["plate"][2]
    tk, tr = t + 273.15, h["t_room"] + 273.15
    rad = h["eps_top"] * SIGMA * (tk ** 4 - tr ** 4) * (a_top + a_edge)
    conv = h["h_conv"] * (t - h["t_room"]) * (a_top + a_edge)
    cond = h["ins_k"] / h["ins_t"] * (t - h["t_room"]) * a_top
    return rad + conv + cond, dict(radiation=rad, convection=conv, conduction=cond)


def heater_warmup(h=HEATER, dt=5.0):
    m_cp = (math.prod(h["plate"]) * h["plate_rho"] * h["plate_cp"] + math.prod(h["sub"]) * h["sub_rho"] * h["sub_cp"])
    t, s = h["t_room"], 0.0
    while t < h["t_set"] and s < 6 * 3600:
        q = h["installed_w"] - heater_loss(t)[0]
        if q <= 0:
            return None
        t += q * dt / m_cp
        s += dt
    return s / 60.0


HOLD_W, HOLD_PARTS = heater_loss(HEATER["t_set"])
WARMUP_MIN = heater_warmup()

# --------------------------------------------------------------------------------------------------------------------
# 3. Everything else on the machine (max for circuit sizing, typical while depositing)
# --------------------------------------------------------------------------------------------------------------------
LOADS = [
    dict(key="heater", label="Substrate heater, 400 C (6 x 250 W cartridges)", max_w=HEATER["installed_w"],
         typ_w=round(HOLD_W), pf=1.0, status=f"installed power estimate; hold power {HOLD_W:.0f} W from the model "
                                              "in this file", managed=True),
    dict(key="motion", label="Motion: 3 closed-loop NEMA 23 drives on a 48 V 350 W supply", max_w=400, typ_w=120,
         pf=0.95, status="estimate (supply rating / 0.88 efficiency; typical from steppers' holding current)"),
    dict(key="feeders", label="Powder feeders x 2 (PML X3W class)", max_w=240, typ_w=60, pf=0.95, v120=True,
         status="max: Powder Motion Labs X3W rated input 120 VAC x 1 A each (powdermotionlabs.com, read 2026-12-16); "
                "typical estimate"),
    dict(key="controls", label="Controls: PC, Mesa 7i96S, 24 V I/O, solenoids, O2 analyzer, camera, lights",
         max_w=200, typ_w=120, pf=0.95, v120=True, status="estimate (120 V: the PC and the 24 V supplies)"),
    dict(key="pump", label="Cooling loop pump (Procon rotary-vane, 330 gph on a 1/3 hp 230 V motor; BOM W02)",
         max_w=400, typ_w=300, pf=0.8, status="cooling.md and BOM W02: 300-400 W"),
    dict(key="extract", label="HEPA extractor for door opening and powder handling", max_w=250, typ_w=250, pf=0.8,
         v120=True, status="estimate (small 100-150 CFM HEPA units draw 150-300 W at 120 V)"),
]

# --------------------------------------------------------------------------------------------------------------------
# 4. CB 154 facts behind the scenarios, each with its status (issue 512, 2026-12-17)
# --------------------------------------------------------------------------------------------------------------------
# Three sources:
# - "drawing": sheet E1.0 (2026-05-29) of BYU Facilities work order R4939, as summarized in
#   desktop-lpbf/fast-track/day0/cb154-facility.md on PR 294's branch (the drawing is in a private lab repo);
# - "photo": the room as built, from the PI's seven videos of 2026-12-16, read frame by frame in byu-vcl PR 441
#   (PHOTO below, public). Where the two differ, the photo wins;
# - "Facilities": the walkthrough of 2026-12-17 (morning) with Facilities' electrical designer and an electrician, as
#   Sterling recorded it in issue 455 (WALK below, public). It confirmed 208 V at the sink's twist-lock, ruled out
#   220/240 V without a transformer, offered FT-1's laser a new circuit, and Sterling's work order for FT-1 followed
#   (Dec 17-18). It didn't name the panels, or settle the twist-lock's or 1PA-12's use.
# When Facilities answers custom-ded/day0/facilities-questions.md, change the value here, set status to "confirmed by
# Facilities (date)", and rerun: every scenario below is derived from this table.
E10 = "sheet E1.0"
E10_LONG = ("sheet E1.0 (2026-05-29) of BYU Facilities work order R4939, as summarized in "
            "desktop-lpbf/fast-track/day0/cb154-facility.md on PR 294's branch")
PHOTO = "https://github.com/vertical-cloud-lab/byu-vcl/blob/32cb492/docs/lab-tour/electrical/README.md"
PH = "byu-vcl PR 441's read of the PI's videos of 2026-12-16"
WALK = "https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455#issuecomment-7810836166"
WK = "Facilities' walkthrough of 2026-12-17, as recorded in issue 455"
SUGGEST = ("Sterling's follow-up in issue 512, "
           "https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512#issuecomment-7810837835")
FACILITY = {
    "panel_1pa_volts": dict(value=208, status="inferred from Facilities' walkthrough (2026-12-17)",
                            source="Facilities confirmed 208 V at the sink's twist-lock and said 220/240 V would need a "
                            "transformer, so 208 V single-phase is the design voltage (" + WK + ", " + WALK + "). That "
                            "makes panel 1PA 208Y/120 V all but certain, but the walkthrough didn't name a panel; its "
                            "bus rating, load and spare spaces are still not known", question="A1"),
    "circuit_1pa35_amps": dict(value=20, status="assumed", source="two-pole circuit 1PA-3,5; breaker size not on "
                               + E10 + ". Its Type F receptacle was never installed: the box beside the heat exchanger "
                               "has a blank cover (" + PH + "). FT-1's laser no longer needs it: Facilities offered a "
                               "new 208 V circuit through an existing conduit instead, and Sterling's work order asks "
                               "for it with a 20 A two-pole breaker (" + WK + "); custom-ded/day0/circuits.py allocates "
                               "both machines' circuits", question="A2"),
    "circuit_1pa35_live": dict(value=None, status="unknown", source="whether 1PA-3,5 was pulled to the blank-covered "
                               "box C3 beside the heat exchanger and is live (True/False). Since the walkthrough it "
                               "picks no plan: if live and free it could take the DED's own chiller (only if the "
                               "chilled-water tie-in is refused) or be retired", question="A2"),
    "twistlock_amps": dict(value=30, status="photo; 208 V confirmed by Facilities (2026-12-17)",
                           source="a Hubbell 30 A twist-lock under a plate engraved '120/208V 3Ø 5W' in the sink "
                           "backsplash (" + PH + "); Facilities confirmed it is 208 V (" + WK + "); not on " + E10 +
                           "; its panel, breaker and use are not known", question="A7"),
    "twistlock_free": dict(value=None, status="unknown", source="whether the twist-lock's circuit is free and may be "
                           "dedicated to the DED (True/False); it isn't on " + E10 + ", so what it was installed for "
                           "isn't known, and the walkthrough notes don't say. It picks the plan in "
                           "custom-ded/day0/circuits.py", question="A7"),
    "xfmr_kva": dict(value=45, status="photo", source="nameplate: Federal Pacific T48LH40-45, 45 kVA, 480 V delta to "
                     "400Y/231 V, 4.30 % impedance, 455 lb (" + PH + "). " + E10 + " drew 30 kVA", question="B2"),
    "xfmr_secondary_volts": dict(value=400, status="photo", source="nameplate: 400Y/231 V; taps from 433 to 504 V on "
                                 "the 480 V side", question="B2"),
    "xfmr_secondary_ocpd_amps": dict(value=40, status="photo", source="a Square D VH362 60 A fused disconnect, "
                                     "'from x former to equipment', with three Bussmann FRS-R-40 (40 A, Class RK5) "
                                     "(" + PH + "); as " + E10, question="B3"),
    "xfmr_secondary_switch_amps": dict(value=60, status="photo", source="the VH362 is a 60 A switch, so it takes "
                                       "fuses up to 60 A if the conductors allow", question="B3"),
    "xfmr_primary_breaker_amps": dict(value=40, status="drawing", source=E10 + ": a 40 A three-pole breaker, not seen. "
                                      "The feeder's disconnect, a Square D VHU362 (60 A, 600 V, not fused), is labeled "
                                      "'1LH-2,4,6 Feeds X-former': panel 1LH, where E1.0 says 1LA (" + PH + ")",
                                      question="B1"),
    "xfmr_primary_switch_amps": dict(value=60, status="photo", source="the VHU362 is a 60 A switch", question="B1"),
    "iec60309_listed_amps": dict(value=30, status="assumed", source="the atomizer's red IEC 60309 receptacle: E1.0 "
                                 "says 32 A, its rating isn't legible (" + PH + "), and North American listings rate "
                                 "IEC 60309 '32 A' devices at 30 A (estimate). NEC 210.21(B)(1) wants a receptacle "
                                 "rated at least its circuit's 40 A fuses, so B3 asks what it is; a DED sharing it "
                                 "(route c'1) is held to 80 % of 30 A", question="B3"),
    "atomizer_amps": dict(value=32, status="maker", source="atomizer nameplate, 400 V three-phase 32 A (LPBF "
                          "cb154-facility.md); about 22 kVA", question="B4"),
    "atomizer_continuous": dict(value=False, status="assumed", source="estimate: the induction module draws its "
                                "32 A only while melting, part of a run (a run takes about 6 h of a day in "
                                "custom-ded/compare/'s twin), so not a continuous load under NEC 100 (3 h or more "
                                "at its maximum)", question="B4"),
    "panel_1pa_spare_spaces": dict(value=None, status="unknown", source="not on " + E10 + "; no panel appears in the "
                                   "videos", question="A3"),
    "circuit_1pa12_free": dict(value=None, status="unknown", source=E10 + " drew 1PA-12 (NEMA 5-20R) for a planned 120 V "
                               "metal printer (Mastrex MX120), whose maker asked for a 35 A circuit; whether the printer "
                               "was bought isn't recorded (LPBF cb154-facility.md). Only custom-ded/day0/circuits.py "
                               "uses it: the LPBF's 120 V circuit B (15.2 A peak) needs a 20 A circuit with nothing "
                               "else on it", question="A9"),
    "panel_1lh_spare_amps": dict(value=None, status="unknown", source="panel 1LH's rating, load and spare spaces are "
                                 "not known", question="B1"),
    "new_208_circuit_usd": dict(value=1000, status="Facilities' figure (2026-12-17)", source="about $1,000 and about "
                                "a day of work for a new 208 V circuit of about 30 A to FT-1's laser, inside the "
                                "enclosure, run through an existing conduit, once the work order is in; under PF's "
                                "$5,000 line, so it skips most of the approval and estimate steps (" + WK + ", " + WALK +
                                "). custom-ded/day0/circuits.py checks routes.py's cost model against it", question="E1"),
    "ft1_work_order_filed": dict(value="requested", status="work order, 2026-12-17/18", source="Sterling's work order "
                                 "for FT-1 asks for a 20 A two-pole breaker for its laser (IPG asks for 20 A or less) on "
                                 "that new 208 V circuit, a lockable disconnect near the machine, and a dedicated 120 V "
                                 "20 A circuit for its TEYU CW-6000DN chiller (" + WK + "). Facilities picks the laser's "
                                 "receptacle from its cut sheet; NEMA L6-20R was suggested (" + SUGGEST + ")",
                                 question="A8"),
}


def fact(key):
    return FACILITY[key]["value"]


def xfmr_fla(kva, volts=None):
    """Full-load current per phase of a three-phase transformer (A)."""
    return kva * 1000 / (math.sqrt(3) * (volts or fact("xfmr_secondary_volts")))


def secondary_limit(kva, sec_ocpd, pri_ocpd, atomizer_on):
    """Current (A) per phase a continuous DED load may draw from the transformer's secondary.

    Three limits, each less the atomizer's 32 A when it runs:
    - the transformer's nameplate current (a continuous rating);
    - the secondary's fuses, which must carry the non-continuous load plus 125 % of the continuous one
      (NEC 210.20(A), 215.3);
    - the primary's breaker in panel 1LH, the same way, referred to the secondary by the 480:400 V ratio. That
      assumes balanced loading, which is conservative for a load on one phase: a delta primary shares it between two
      lines.
    With the atomizer counted as continuous, its current takes the 125 % too."""
    fla = xfmr_fla(kva)
    atom = fact("atomizer_amps") if atomizer_on else 0.0
    pri_eq = pri_ocpd * 480 / fact("xfmr_secondary_volts")
    by_xfmr = fla - atom
    if fact("atomizer_continuous"):
        by_sec, by_pri = sec_ocpd / 1.25 - atom, pri_eq / 1.25 - atom
    else:
        by_sec, by_pri = (sec_ocpd - atom) / 1.25, (pri_eq - atom) / 1.25
    lim = max(0.0, min(by_xfmr, by_sec, by_pri))
    return lim, dict(xfmr_fla=fla, by_xfmr=by_xfmr, by_sec=by_sec, by_pri=by_pri, pri_eq=pri_eq, kva=kva,
                     sec_ocpd=sec_ocpd, pri_ocpd=pri_ocpd, atomizer_on=atomizer_on)


V1PA = fact("panel_1pa_volts")
KVA, SEC, PRI = fact("xfmr_kva"), fact("xfmr_secondary_ocpd_amps"), fact("xfmr_primary_breaker_amps")
LIM = {
    "c40": secondary_limit(KVA, SEC, PRI, atomizer_on=True),      # as found
    "c40i": secondary_limit(KVA, SEC, PRI, atomizer_on=False),    # as found, never both at once
    "c60": secondary_limit(KVA, 60, PRI, atomizer_on=True),       # secondary fuses raised to 60 A only
    "c60p60": secondary_limit(KVA, 60, 60, atomizer_on=True),     # secondary fuses and primary breaker at 60 A
    "c80p70": secondary_limit(KVA, 80, 70, atomizer_on=True),     # the transformer's full rating
}
# Never both at once, but the DED behind a 30 A device: the shared IEC 60309 receptacle (c'1, at its 30 A listing) or a
# 30 A breaker for the DED in a panel on the secondary (c'3). 80 % of 30 A for a continuous load.
LIM["c40i30"] = (min(LIM["c40i"][0], 0.8 * fact("iec60309_listed_amps")),
                 dict(LIM["c40i"][1], device_a=fact("iec60309_listed_amps")))


def _lim_note(key):
    lim, p = LIM[key]
    atom = f", less the atomizer's {fact('atomizer_amps')} A" if p["atomizer_on"] else " with the atomizer off"
    return (f"per phase at 231 V{atom}: transformer {p['xfmr_fla']:.1f} A -> {p['by_xfmr']:.1f} A; the secondary's "
            f"{p['sec_ocpd']:.0f} A fuses at 125 % of a continuous load -> {p['by_sec']:.1f} A; the primary's "
            f"{p['pri_ocpd']:.0f} A breaker ({p['pri_eq']:.0f} A referred to the secondary) -> {p['by_pri']:.1f} A; "
            f"so {lim:.1f} A")


# --------------------------------------------------------------------------------------------------------------------
# 5. CB 154 power scenarios, derived from FACILITY
# --------------------------------------------------------------------------------------------------------------------
SCEN = [
    dict(key="a208", label=f"(a) one existing two-pole {fact('circuit_1pa35_amps')} A circuit at {V1PA} V "
                           "(1PA-3,5 if free)", v=V1PA, breaker=fact("circuit_1pa35_amps"),
         kind="1ph", note="panel 1PA is 208Y/120 V (inferred from Facilities' walkthrough); 1PA-3,5 breaker size is not on sheet "
                          "E1.0 (20 A assumed); no neutral at a two-pole outlet, so every load must take 208 V. FT-1's "
                          "laser gets a new circuit instead (Facilities' walkthrough)"),
    dict(key="a230", label="(a') the same circuit if it were 230-240 V", v=230, breaker=fact("circuit_1pa35_amps"),
         kind="1ph", note="checks the voltage sensitivity only: Facilities says 220/240 V needs a transformer"),
    dict(key="b30", label=f"(b) new {V1PA} V 30 A two-pole circuit", v=V1PA, breaker=30, kind="1ph",
         note="needs breaker space and capacity in panel 1PA (Facilities question A3)"),
    dict(key="b40", label=f"(b') new {V1PA} V 40 A two-pole circuit", v=V1PA, breaker=40, kind="1ph", neutral=True,
         note="#8 Cu, 2-pole 40 A breaker, lockable disconnect (custom-ded/day0/out/routes.md)"),
    dict(key="b50", label=f"(b'50) new {V1PA} V 50 A two-pole circuit", v=V1PA, breaker=50, kind="1ph", neutral=True,
         note="as (b') with a 50 A breaker: #8 Cu at 75 C and the same 14-50R; what the BOM's Raycus RFL-C1000 "
              "needs with every load at its maximum"),
    dict(key="b60", label=f"(b'60) new {V1PA} V 60 A two-pole circuit", v=V1PA, breaker=60, kind="1ph", neutral=True,
         note="#6 Cu; what a 1.5 kW laser needs on 208 V single-phase (decision 3)"),
    dict(key="b3ph", label=f"(b'') a 208Y/120 V three-phase {fact('twistlock_amps')} A circuit: the twist-lock "
                           "already in the sink backsplash if it is free, or a new one", v=V1PA,
         breaker=fact("twistlock_amps"), kind="3ph_ll",
         note="laser on L1-L2, heater on L2-L3, the rest on L3-L1; the twist-lock's panel and breaker are not known "
              "(Facilities question A7)"),
    dict(key="c40", label="(c) the 45 kVA transformer as found (40 A primary breaker, 40 A secondary fuses), "
                          "atomizer at full power", v=231, per_phase_a=LIM["c40"][0], kind="3ph_ln",
         note="laser on phase A, heater on B, rest on C; " + _lim_note("c40")),
    dict(key="c40i", label="(c') the 45 kVA transformer as found, DED and atomizer interlocked never to run together",
         v=231, per_phase_a=LIM["c40i"][0], kind="3ph_ln",
         note="one receptacle and two plugs, a double-throw switch, or a panel with key-interlocked breakers "
              "(custom-ded/day0/out/routes.md); " + _lim_note("c40i")),
    dict(key="c40i30", label="(c'1, c'3) as (c'), the DED behind a 30 A device: the atomizer's receptacle (30 A "
                             "listing, assumed) or a 30 A breaker in a panel on the secondary", v=231,
         per_phase_a=LIM["c40i30"][0], kind="3ph_ln",
         note="80 % of 30 A per phase; question B3 settles the receptacle's rating"),
    dict(key="c60", label="(c60) both running: a panel on the secondary, its fuses raised to 60 A, the primary breaker "
                          "left at 40 A", v=231, per_phase_a=LIM["c60"][0], kind="3ph_ln",
         note="if the secondary conductors allow 60 A (question B3); " + _lim_note("c60")),
    dict(key="c60p60", label="(c'') both running: a panel on the secondary, its fuses and the primary breaker raised "
                             "to 60 A", v=231, per_phase_a=LIM["c60p60"][0], kind="3ph_ln",
         note="no new transformer; both 60 A disconnects stay; if the primary and secondary conductors allow 60 A "
              "(questions B1, B3); " + _lim_note("c60p60")),
    dict(key="c80p70", label="(c''80) both running at the transformer's full rating: 80 A secondary, 70 A primary",
         v=231, per_phase_a=LIM["c80p70"][0], kind="3ph_ln",
         note="both 60 A disconnects replaced with 100 A ones and larger conductors; " + _lim_note("c80p70")),
]


def phasor_leg_currents(i12, i23, i31):
    """Line currents (A) for three line-to-line loads at unity-ish PF on a balanced 3-phase supply."""
    def p(mag, deg):
        return complex(mag * math.cos(math.radians(deg)), mag * math.sin(math.radians(deg)))
    a12, a23, a31 = p(i12, 30), p(i23, -90), p(i31, 150)   # delta-load currents at the line-to-line voltage angles
    return abs(a12 - a31), abs(a23 - a12), abs(a31 - a23)


def _slots(laser, mode, loads=None):
    """VA of the laser, of the loads on the heater's leg and of the rest. A load with slot='heater' (the heater, or a
    chiller of the DED's own) shares the heater's leg or phase on the three-phase scenarios."""
    lw = laser["wall"] / 0.95          # VA, power factor 0.95 with PFC (estimate)
    other, slot = {}, {}
    for ld in (LOADS if loads is None else loads):
        w = ld["max_w"]
        if mode == "managed" and ld.get("managed"):
            w = ld["typ_w"] * 1.15     # hold power with 15 % control margin
        other[ld["key"]] = w / ld["pf"]
        slot[ld["key"]] = ld.get("slot", "heater" if ld["key"] == "heater" else "rest")
    heat = sum(v for k, v in other.items() if slot[k] == "heater")
    rest = sum(v for k, v in other.items() if slot[k] == "rest")
    return lw, heat, rest, other


def _legs_1ph(scen, lw, heat, rest, other, loads):
    """The two legs of a two-pole circuit (A). The 208 V loads draw the same current in both. With a neutral
    (scen['neutral']: the new circuits b', b'50, b'60), the 120 V loads (v120) go line to neutral, the largest first
    onto the lighter leg; their current is added to the 208 V current arithmetically, which slightly overstates the
    phasor sum (30 degrees apart at unity power factor). Without one (1PA-3,5's two-pole outlet), every load takes
    208 V."""
    if not scen.get("neutral"):
        i = (lw + heat + rest) / scen["v"]
        return (i, i)
    ln = sorted((va for ld in (LOADS if loads is None else loads) if ld.get("v120")
                 for va in [other[ld["key"]]]), reverse=True)
    base = (lw + heat + rest - sum(ln)) / scen["v"]
    leg = [0.0, 0.0]
    for va in ln:
        leg[leg.index(min(leg))] += va
    v_ln = scen["v"] / math.sqrt(3)
    return (base + leg[0] / v_ln, base + leg[1] / v_ln)


def line_currents(scen, laser, mode, loads=None):
    """Current in each line conductor (A) of the DED's supply in a scenario: two for a two-pole circuit, three for the
    three-phase ones. custom-ded/day0/circuits.py adds these to panel 1PA's phases."""
    lw, heat, rest, other = _slots(laser, mode, loads)
    if scen["kind"] == "1ph":
        return _legs_1ph(scen, lw, heat, rest, other, loads)
    if scen["kind"] == "3ph_ll":
        return phasor_leg_currents(lw / scen["v"], heat / scen["v"], rest / scen["v"])
    return (lw / scen["v"], heat / scen["v"], rest / scen["v"])


def check(scen, laser, mode, loads=None):
    """mode 'strict': every load at its maximum. 'managed': the heater capped at its hold power while the laser is on
    (warm-up only with the laser off). NEC 670.4(A) counts resistance heating at 125 % of its full-load rating,
    whatever else runs, so 'managed' counts only if Facilities accepts a hardwired cap as the heater's rating
    (question A10). `loads` replaces LOADS (section 7 uses it for a DED with a chiller of its own)."""
    lw, heat, rest, other = _slots(laser, mode, loads)
    total_va = lw + sum(other.values())
    if scen["kind"] == "1ph":
        legs = _legs_1ph(scen, lw, heat, rest, other, loads)
        lim = scen["breaker"] * 0.8
        return dict(total_va=total_va, cap_va=scen["v"] * lim, worst_a=max(legs), limit_a=lim, fits=max(legs) <= lim)
    if scen["kind"] == "3ph_ll":
        legs = phasor_leg_currents(lw / scen["v"], heat / scen["v"], rest / scen["v"])
        lim = scen["breaker"] * 0.8
        return dict(total_va=total_va, cap_va=math.sqrt(3) * scen["v"] * lim, worst_a=max(legs), limit_a=lim,
                    fits=max(legs) <= lim)
    # 3ph_ln: single-phase loads line-to-neutral at 231 V
    ia, ib, ic = lw / scen["v"], heat / scen["v"], rest / scen["v"]
    lim = scen["per_phase_a"]
    return dict(total_va=total_va, cap_va=3 * scen["v"] * lim, worst_a=max(ia, ib, ic), limit_a=lim,
                fits=max(ia, ib, ic) <= lim)


def largest_laser(scen, mode, wall_per_w=jpt_wall, loads=None):
    """Largest rated laser power (W, to 50 W) whose wall draw still fits the scenario. wall_per_w is a function of P
    (jpt_wall, the default) or a constant in W per W (the IPG and Raycus classes, known at 1 kW only)."""
    wall = wall_per_w if callable(wall_per_w) else (lambda p: wall_per_w * p)
    best = 0
    for p in range(100, 4001, 50):
        fake = dict(wall=wall(p))
        if check(scen, fake, mode, loads)["fits"]:
            best = p
    return best


def largest_draw(scen, mode, loads=None):
    """Largest laser wall draw (W, to 50 W) that still fits the scenario with the rest of the machine."""
    best = 0
    for w in range(100, 12001, 50):
        if check(scen, dict(wall=w), mode, loads)["fits"]:
            best = w
    return best


# --------------------------------------------------------------------------------------------------------------------
# 7. If the DED gets a chiller of its own (issue 512, 2026-12-17)
# --------------------------------------------------------------------------------------------------------------------
# The DED is designed on building chilled water through a plate exchanger (design/cooling.md: "a chiller on its own
# circuit: last resort"). The LPBF has since moved to a chiller of its own to stay under FT-1's $35,000 cap, and its
# chilled-water loop waits for a later budget (PR 294's budget-35k/README.md, "Cooling"), so the DED may be the only
# machine asking Facilities for the tie-in. If Facilities refuses it, this is the DED's load with TEYU's chiller for a
# 1 kW fiber laser in place of the loop pump.
TEYU_CWFL1000 = "https://www.teyuchiller.com/dual-circuit-process-water-chiller-cwfl-1000-for-fiber-laser_fl4.html"
OWN_CHILLER = dict(key="chiller", label="Chiller of its own: TEYU CWFL-1000BNP (60 Hz), in place of the loop pump",
                   max_w=3250, typ_w=1600, pf=0.95, slot="heater",
                   status="max: TEYU's CWFL-1000 page (" + TEYU_CWFL1000 + ", read 2026-12-17): AC 1P 220-240 V, "
                          "2.3-15.6 A at 60 Hz, max power consumption 3.25 kW (heaters 0.55 + 1 kW), pump 0.48 kW; "
                          "typical while depositing: compressor and pump with the heaters off, estimate")
LOADS_OWN_CHILLER = [ld for ld in LOADS if ld["key"] != "pump"] + [OWN_CHILLER]
TEYU_CWFL1500 = "https://www.teyuchiller.com/process-cooling-chiller-cwfl-1500-for-fiber-laser_fl5.html"


def room_heat_tie_in(laser):
    """Section 4: heat into the room while depositing with the DED on the building's chilled water. Air-cooled
    lasers put their whole loss into the room, water-cooled ones about 10 % (estimate); the other loads' typical draw
    all ends up in the room."""
    loss = laser["wall"] * LASER_TYPICAL_FRACTION - laser["p"] * 0.8
    to_room = loss if laser["cooling"] == "air" else 0.1 * loss
    return to_room + sum(ld["typ_w"] for ld in LOADS)


def room_heat_own_chiller(laser):
    """Heat into the room while depositing if the DED has a chiller of its own. With no building water, everything
    the DED and its chiller draw ends up in the room, the laser's light too (as heat in the part, the chamber and the
    water): the laser's typical wall draw, the other loads' typical draw without the loop pump (the chiller has its
    own), and the chiller's typical draw."""
    pump_typ = next(ld["typ_w"] for ld in LOADS if ld["key"] == "pump")
    return (laser["wall"] * LASER_TYPICAL_FRACTION + sum(ld["typ_w"] for ld in LOADS) - pump_typ
            + OWN_CHILLER["typ_w"])


def run():
    OUT.mkdir(exist_ok=True)
    rows = []
    for s in SCEN:
        for la in LASERS:
            for mode in ("strict", "managed"):
                r = check(s, la, mode)
                rows.append(dict(scenario=s["key"], scenario_label=s["label"], laser=la["key"], laser_label=la["label"],
                                 mode=mode, total_kva=round(r["total_va"] / 1000, 2),
                                 worst_amps=round(r["worst_a"], 1), limit_amps=round(r["limit_a"], 1),
                                 fits="yes" if r["fits"] else "no"))
    big = {s["key"]: dict(strict=largest_laser(s, "strict"), managed=largest_laser(s, "managed"),
                          managed_ipg=largest_laser(s, "managed", WALL_PER_W_IPG),
                          strict_raycus=largest_laser(s, "strict", WALL_PER_W_RAYCUS),
                          draw_strict=largest_draw(s, "strict"), draw_managed=largest_draw(s, "managed"))
           for s in SCEN}

    with (OUT / "power-budget.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    L = []
    L.append("# CuDED-1 power budget (generated by `power_budget.py`; do not edit by hand)\n")
    L.append("Wall power of every load, then each CB 154 scenario against each laser. Continuous loads use 80 % of "
             "the breaker (NEC 210.19/210.20). **strict** = every load at its maximum; **managed** = the heater held "
             "at its 400 C hold power while the laser is on, warming the plate only with the laser off. NEC 670.4(A) "
             "counts resistance heating at 125 % of its full-load rating whatever else runs, so **managed** counts "
             "only if Facilities accepts a hardwired cap (a contactor that drops cartridges while the laser is "
             "enabled) as the heater's rating (question A10); the routes are chosen on **strict**. On a new two-pole "
             "circuit with a neutral, the 120 V loads (feeders, controls, extractor) go line to neutral, split across "
             "the two legs. Power factor 0.95 for the laser and electronics, 0.8 for motors (estimates).\n")
    L.append("## 1. Loads\n")
    L.append("| Load | Max, W | Typical while depositing, W | Source or status |")
    L.append("|---|---|---|---|")
    for la in LASERS:
        L.append(f"| Laser: {la['label']} | {la['wall']:,} | {round(la['wall'] * LASER_TYPICAL_FRACTION):,} | "
                 f"{la['status']}; [{la['src'].split(' ; ')[0].split('/')[2]}]({la['src'].split(' ; ')[0]}); cooling "
                 f"{la['cooling']}, supply {la['supply']} |")
    for ld in LOADS:
        L.append(f"| {ld['label']} | {ld['max_w']:,} | {ld['typ_w']:,} | {ld['status']} |")
    other_max = sum(ld["max_w"] for ld in LOADS)
    other_typ = sum(ld["typ_w"] for ld in LOADS)
    L.append(f"| **Everything but the laser** | **{other_max:,}** | **{other_typ:,}** | sum |")
    L.append("")
    L.append(f"Heater model (this file, inputs are estimates): hold at {HEATER['t_set']:.0f} C takes **{HOLD_W:.0f} W** "
             f"(radiation {HOLD_PARTS['radiation']:.0f}, convection {HOLD_PARTS['convection']:.0f}, conduction "
             f"{HOLD_PARTS['conduction']:.0f} W) for a 200 x 200 x 25 mm steel plate and a 150 x 150 x 12 mm CuNi "
             f"substrate; warm-up from 25 C on {HEATER['installed_w']} W takes **{WARMUP_MIN:.0f} min**.\n")
    L.append("## 2. Which laser fits which scenario\n")
    L.append("| Scenario | Limit | Laser wall draw that fits, strict / managed | Largest laser that fits, strict | "
             "Largest, managed | Largest, managed, IPG-class efficiency | Largest, strict, Raycus-class | Note |")
    L.append("|---|---|---|---|---|---|---|---|")
    for s in SCEN:
        lim = (f"{s['breaker'] * 0.8:.0f} A at {s['v']} V" if s["kind"] != "3ph_ln" else
               f"{s['per_phase_a']:.1f} A per phase at {s['v']} V")
        if s["kind"] == "3ph_ll":
            lim = f"{s['breaker'] * 0.8:.0f} A per line, 208 V 3-phase"
        b = big[s["key"]]
        f = lambda w: f"{w:,} W" if w else "none"
        L.append(f"| {s['label']} | {lim} | {b['draw_strict'] / 1000:.2f} / {b['draw_managed'] / 1000:.2f} kW | "
                 f"{f(b['strict'])} | {f(b['managed'])} | {f(b['managed_ipg'])} | {f(b['strict_raycus'])} | "
                 f"{s['note']} |")
    L.append("")
    L.append("Largest laser = rated power P whose wall draw plus the other loads fits. The JPT columns interpolate "
             "JPT's water-cooled rack family (1.8 kW at 500 W, 3.0 kW at 1 kW, 6.0 kW at 2 kW; 3.6 W per W below "
             f"500 W); the IPG column uses {WALL_PER_W_IPG} x P (estimate from IPG's '>40 %'), and the Raycus column "
             f"{WALL_PER_W_RAYCUS} x P (the RFL-C1000's user guide: 4,000 W at 1 kW). Those two are known at 1 kW "
             "only, so their results well under 1 kW are optimistic.\n")
    L.append("**Voltage.** A nominal 208 V is inside IPG's 200-240 VAC, JPT's 220 VAC +/-10 % (198-242 V, if that "
             "is JPT's tolerance: estimate) and the Raycus RFL-C1000's 220 V +/-10 % (198-242 V; its user guide, "
             "Tables 3 and 5), but only 0.5 % above the floor of the older RFL-C750's 230 VAC +/-10 % (207-253 V; "
             "its guide, section 2.6). And ANSI C84.1 lets a 208Y/120 V system deliver as little as 187 V at the "
             "equipment (Range A utilization voltage, as PacifiCorp's standard 1C.2.1 reproduces it: "
             "https://www.pacificpower.net/content/dam/pcorp/documents/en/pp-rmp/power-quality-standards/1C_2_1_PF.pdf), "
             "below every maker's floor. So a laser on a 208 V circuit should get a buck-boost transformer (BOM C08) "
             "unless a reading at the panel shows the voltage holds above the laser's floor (Facilities question A6; "
             "custom-ded/day0/out/routes.md checks the ranges), or a 231 V supply (scenarios c). The transformer's "
             "231 V line-to-neutral is inside every maker's range at nominal. Judged on the same 90-105 % basis as "
             "the 208 V circuit, it runs from about 202-206 V under load to 243 V with no load: over IPG's 240 V "
             "and JPT's and the RFL-C1000's 242 V only at the top of the 480 V range, which its taps (433-504 V on "
             "the 480 V side, about 2.5 % apart, on the nameplate) can trim, and under the older RFL-C guides' "
             "207 V only at the bottom (routes.md section 4).\n")
    L.append("## 3. Each laser in each scenario (worst conductor current against its limit)\n")
    hdr = "| Laser | " + " | ".join(s["key"] for s in SCEN) + " |"
    L.append("Columns: " + "; ".join(f"**{s['key']}** = {s['label']}" for s in SCEN) + ".\n")
    for mode in ("strict", "managed"):
        L.append(f"**{mode}**\n")
        L.append(hdr)
        L.append("|---|" + "---|" * len(SCEN))
        for la in LASERS:
            cells = []
            for s in SCEN:
                r = check(s, la, mode)
                cells.append(f"{'fits' if r['fits'] else 'no'} ({r['worst_a']:.1f}/{r['limit_a']:.1f} A)")
            L.append(f"| {la['label']} | " + " | ".join(cells) + " |")
        L.append("")
    L.append("## 4. Heat into the room while depositing (for HVAC)\n")
    L.append("Air-cooled lasers put their whole loss into the room; water-cooled ones about 10 % (estimate). Everything "
             "else's typical draw ends up in the room, except the heater's share carried off by the argon exhaust "
             "(ignored).\n")
    L.append("| Laser | Laser loss to room, W | Other loads, W | Total, W |")
    L.append("|---|---|---|---|")
    for la in LASERS:
        total = room_heat_tie_in(la)
        L.append(f"| {la['label']} | {total - other_typ:,.0f} | {other_typ:,} | {total:,.0f} |")
    L.append("")
    L.append("## 5. The CB 154 facts behind the scenarios, and their status\n")
    L.append("Every scenario above is derived from this table (`FACILITY` in `power_budget.py`). **Facilities' "
             "walkthrough of 2026-12-17 confirmed 208 V at the sink, ruled out 220/240 V without a transformer and gave a figure for a new 208 V circuit; the "
             "rest is still open** ([issue 455](" + WALK + ")). The questions are in "
             "`custom-ded/day0/facilities-questions.md`; when an answer comes, change the value and its status in "
             "`FACILITY` and rerun. \"Drawing\" means " + E10_LONG + "; \"maker\" means the atomizer's nameplate as "
             "recorded there.\n")
    L.append("| Fact | Value | Status | Source | Question |")
    L.append("|---|---|---|---|---|")
    for k, v in FACILITY.items():
        val = "not known" if v["value"] is None else v["value"]
        L.append(f"| `{k}` | {val} | {v['status']} | {v['source']} | {v['question']} |")
    L.append("")
    L.append("**How the transformer scenarios are limited.** A DED load on the atomizer transformer's secondary must "
             "stay within three limits on each phase: the transformer's nameplate current (a continuous rating), the "
             "secondary's fuses and the primary's breaker, each less the atomizer's 32 A when it runs. A fuse or "
             "breaker must carry the non-continuous load plus 125 % of the continuous one (NEC 210.20(A), 215.3). "
             f"The transformer is {KVA} kVA ({xfmr_fla(KVA):.1f} A per phase), but the 40 A secondary fuses and the "
             "40 A primary breaker hold it to less than that, so **the fuses set (c) and (c'), and raising them (with "
             "the primary breaker) is all that (c'') needs: no new transformer**:\n")
    for key in ("c40", "c40i", "c60", "c60p60", "c80p70"):
        s_ = next(x for x in SCEN if x["key"] == key)
        L.append(f"- {s_['label']}: {_lim_note(key)}.")
        if key == "c40i":
            s30 = next(x for x in SCEN if x["key"] == "c40i30")
            L.append(f"- {s30['label']}: as (c'), then 80 % of the {fact('iec60309_listed_amps')} A device, so "
                     f"{LIM['c40i30'][0]:.1f} A (question B3).")
    L.append("")
    L.append("## 6. What changed on 2026-12-17 (issue 512)\n")
    L.append("PR 471's version took sheet E1.0's 30 kVA, applied 80 % to the transformer's spare kVA and left out the "
             "40 A secondary fuses. Since then: (1) the fuses are on the drawing and in the photos (Bussmann FRS-R-40), "
             "and (2) **the transformer's nameplate reads 45 kVA** (Federal Pacific T48LH40-45, " + PHOTO + "): the "
             "45 kVA the atomizer's maker recommended is what was installed. Rederived from the facts in section 5:\n")
    L.append("| Scenario | PR 471 (2026-12-16) | Now | Why |")
    L.append("|---|---|---|---|")
    L.append(f"| (c) atomizer running, as found | 30 kVA: 11.0 A per phase; 800 W | {LIM['c40'][0]:.1f} A per phase; "
             f"{big['c40']['strict'] or 'none'} | the 40 A fuses leave {LIM['c40'][0]:.1f} A for a continuous load "
             "after the atomizer's 32 A |")
    L.append(f"| (c') interlocked, as found | 30 kVA: 34.6 A per phase; 2,500 W | {LIM['c40i'][0]:.1f} A per phase; "
             f"{big['c40i']['strict']:,} W | 80 % of the 40 A fuses |")
    L.append(f"| (c'') both running | a new 45 kVA transformer and a panel: 26.6 A per phase; 1,900 W | the installed "
             f"45 kVA, a panel, 60 A secondary fuses and a 60 A primary breaker: {LIM['c60p60'][0]:.1f} A per phase; "
             f"{big['c60p60']['strict']:,} W | no transformer to buy; the 60 A fuses set it. At the transformer's full "
             f"rating (row c''80): {LIM['c80p70'][0]:.1f} A, {big['c80p70']['strict']:,} W |")
    L.append(f"| (b'') a 208Y/120 V three-phase 30 A circuit | new: 1,200 W | the same, and **one may already exist**: "
             f"the 30 A twist-lock in the sink backsplash; {big['b3ph']['strict']:,} W strict | if its circuit is free "
             "(question A7) |")
    L.append("| Lasers | JPT and IPG at 1 kW | adds the BOM's Raycus RFL-C1000 at 4,000 W from its user guide: on (b') "
             f"it fits only with the heater managed ({check(next(x for x in SCEN if x['key'] == 'b40'), next(la for la in LASERS if la['key'] == 'L1000r'), 'managed')['worst_a']:.1f} of 32 A) | "
             "the 1 kW Raycus draws a third more than JPT's 1 kW |")
    L.append("")
    L.append("README.md, decisions.md (2, 3), architecture.md (section 9), fast-track/inputs.py (FW-ATOMPANEL) and "
             "compare/twin.py still quote the PR 471 numbers; they are outside issue 512's files, so the session "
             "that merges the children should update them.\n")
    L.append("Later the same day: the LPBF moved to a chiller of its own on a new 120 V 20 A circuit (PR 294, "
             "budget-35k), and Facilities walked CB 154 that morning ([issue 455](" + WALK + ")). They confirmed "
             "208 V at the sink (220/240 V would need a transformer) and offered FT-1's laser a new 208 V circuit through an "
             "existing conduit, about $1,000 and a day of work; Sterling's work order asks for it with a 20 A two-pole "
             "breaker and a lockable disconnect, plus FT-1's chiller circuit. So FT-1 no longer needs 1PA-3,5, and "
             "row (a) is no one's plan. custom-ded/day0/circuits.py allocates the room's circuits to both machines; "
             "section 7 below is the DED's load if it too needs a chiller.\n")
    # 7. a chiller of the DED's own
    jpt = next(la for la in LASERS if la["key"] == "L1000w")
    ray = next(la for la in LASERS if la["key"] == "L1000r")
    oc_max = sum(ld["max_w"] for ld in LOADS_OWN_CHILLER)
    oc_typ = sum(ld["typ_w"] for ld in LOADS_OWN_CHILLER)
    L.append("## 7. If the DED gets a chiller of its own\n")
    L.append("The DED is designed on building chilled water through a plate exchanger, with a chiller as the last "
             "resort ([`cooling.md`](../cooling.md) section 1). The LPBF now uses a chiller of its own to stay under "
             "FT-1's $35,000 hardware cap and has put its chilled-water loop on the later list (PR 294's "
             "`desktop-lpbf/fast-track/budget-35k/README.md`, \"Cooling\"), so the DED may be the only machine asking "
             "Facilities for the tie-in. If Facilities refuses it, TEYU's chiller for a 1 kW fiber laser, the "
             "CWFL-1000BNP (60 Hz), takes the loop pump's place: single-phase 220-240 V, 2.3-15.6 A, 3.25 kW at most "
             "with its two heaters (0.55 and 1 kW), pump 0.48 kW ([TEYU's page](" + TEYU_CWFL1000 + "), read "
             "2026-12-17), and 1.6 kW typical while depositing with the heaters off (estimate). Everything but the "
             f"laser then comes to **{oc_max:,} W** at most ({other_max:,} W on the tie-in), {oc_typ:,} W typical. "
             "Two ways to wire it:\n")
    L.append("- **On the DED's own circuit**, with the chiller on the heater's leg or phase:\n")
    L.append("| Scenario | 1 kW JPT-class, strict / managed | BOM's Raycus 1 kW, strict / managed | Largest laser, strict "
             "(JPT-class / Raycus-class) | Same on the tie-in |")
    L.append("|---|---|---|---|---|")
    for s_ in SCEN:
        if s_["key"] in ("a230", "c40", "c60", "b30"):
            continue
        cells = []
        for la in (jpt, ray):
            a = check(s_, la, "strict", LOADS_OWN_CHILLER)
            b = check(s_, la, "managed", LOADS_OWN_CHILLER)
            cells.append(f"{'fits' if a['fits'] else 'no'} ({a['worst_a']:.1f}/{a['limit_a']:.1f} A) / "
                         f"{'fits' if b['fits'] else 'no'} ({b['worst_a']:.1f} A)")
        lj = largest_laser(s_, "strict", jpt_wall, LOADS_OWN_CHILLER)
        lr = largest_laser(s_, "strict", WALL_PER_W_RAYCUS, LOADS_OWN_CHILLER)
        f = lambda w: f"{w:,} W" if w else "none"
        L.append(f"| {s_['label']} | {cells[0]} | {cells[1]} | {f(lj)} / {f(lr)} | "
                 f"{f(big[s_['key']]['strict'])} / {f(big[s_['key']]['strict_raycus'])} |")
    L.append("")
    L.append("- **On a circuit of its own:** a two-pole 20 A circuit (15.6 A at most, so 19.5 A at 125 %; #12 copper; "
             "25 A for the CWFL-1500 below, whose 16.5 A maximum is 20.6 A at 125 %; the nameplate's minimum "
             "circuit ampacity decides). "
             "Its 220-240 V rating is above a 208 V circuit's nominal value, so on panel 1PA it needs a buck-boost "
             "(as BOM C08 does for the laser) unless a reading shows the voltage holds; the transformer's 231 V "
             "suits it at nominal. The DED's own circuit then loses the loop pump and carries the table in section 2 a little "
             "more easily.\n")
    ipg = next(la for la in LASERS if la["key"] == "L1000ipg")
    rh_lo, rh_hi = room_heat_own_chiller(ipg), room_heat_own_chiller(ray)
    L.append("**Is the CWFL-1000 big enough?** TEYU sizes it for \"fiber laser system up to 1kW\" and its optics, with "
             "a 2 L/min optics circuit, and gives no cooling capacity on the page. The DED's design duty is 4.25 kW "
             "with the powder nozzle and the cooled plate on the loop (cooling.md), so it may need the next size, the "
             "CWFL-1500BNP: 2.3-16.5 A at 60 Hz, 3.59 kW at most ([TEYU's page](" + TEYU_CWFL1500 + "), read "
             "2026-12-17). That is 0.34 kW and 0.9 A more than the table above (its 16.5 A maximum is 20.6 A at "
             "125 %, so a 25 A circuit on its own, unless its nameplate's minimum circuit ampacity says less).\n")
    t_lo, t_hi = room_heat_tie_in(ipg), room_heat_tie_in(ray)
    L.append("Either way the room takes everything the DED and its chiller draw: with no building water, the heat "
             "the tie-in would have carried off and the chiller's own "
             f"{OWN_CHILLER['typ_w'] / 1000:.1f} kW (estimate) stay in the room. That is the laser's typical wall draw "
             "plus the rest of the machine's (without the loop pump) plus the chiller's: **about "
             f"{rh_lo / 1000:.1f}-{rh_hi / 1000:.1f} kW into the room (IPG to Raycus class), against "
             f"{t_lo / 1000:.1f}-{t_hi / 1000:.1f} kW on the tie-in** (section 4). "
             "The LPBF's chiller adds 1.9-2.5 kW (PR 294's budget-35k): a question for Facilities' HVAC "
             "(custom-ded/day0/out/circuits.md section 7, facilities-questions.md F5).\n")
    (OUT / "power-budget.md").write_text("\n".join(L) + "\n")
    (OUT / "power-budget.json").write_text(json.dumps(dict(
        heater=dict(hold_w=HOLD_W, parts=HOLD_PARTS, warmup_min=WARMUP_MIN), largest=big, rows=rows,
        facility=FACILITY, secondary_limits={k: dict(amps_per_phase=v[0], **v[1]) for k, v in LIM.items()}),
        indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    run()
