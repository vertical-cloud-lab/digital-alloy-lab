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
    dict(key="L1500a", label="1.5 kW air-cooled (JPT YDFLC-1500-L-A)", p=1500, wall=4000, cooling="air",
         supply="220 VAC", src=JPT_AIR, status="datasheet"),
    dict(key="L1500w", label="1.5 kW water-cooled (Raycus RFL-C020H-CE)", p=1500, wall=5400, cooling="water",
         supply="220 VAC", src=RAYCUS_1500H, status="datasheet ('<5400 W' maximum)"),
]
# The JPT water-cooled rack family draws 1,800 W at 500 W, 3,000 W at 1 kW and 6,000 W at 2 kW (JPT_RACK): 3.0 W of
# wall power per W of rated output above 1 kW. Used to find the largest laser a scenario can carry.
WALL_PER_W = 3.0
WALL_PER_W_IPG = 2.5      # estimate (IPG ">40 %")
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
    dict(key="feeders", label="Powder feeders x 2 (PML X3W class)", max_w=240, typ_w=60, pf=0.95,
         status="max: Powder Motion Labs X3W rated input 120 VAC x 1 A each (powdermotionlabs.com, read 2026-12-16); "
                "typical estimate"),
    dict(key="controls", label="Controls: PC, Mesa 7i96S, 24 V I/O, solenoids, O2 analyzer, camera, lights",
         max_w=200, typ_w=120, pf=0.95, status="estimate"),
    dict(key="pump", label="Cooling loop pump (Procon rotary-vane, 1/4 hp)", max_w=400, typ_w=300, pf=0.8,
         status="LPBF cooling.py PUMPS['procon190'] motor_w_in 250-400 W (branch claude/desktop-lpbf-fast-track)"),
    dict(key="extract", label="HEPA extractor for door opening and powder handling", max_w=250, typ_w=250, pf=0.8,
         status="estimate (small 100-150 CFM HEPA units draw 150-300 W)"),
]

# --------------------------------------------------------------------------------------------------------------------
# 4. CB 154 power scenarios (desktop-lpbf/fast-track/day0/cb154-facility.md on the LPBF branch: sheet E1.0)
# --------------------------------------------------------------------------------------------------------------------
SCEN = [
    dict(key="a208", label="(a) one existing two-pole 20 A circuit at 208 V (1PA-3,5 if free)", v=208, breaker=20,
         kind="1ph", note="panel 1PA is most likely 208Y/120 V; 1PA-3,5 breaker size is not on sheet E1.0 (20 A "
                          "assumed); no neutral at a two-pole outlet, so every load must take 208 V"),
    dict(key="a230", label="(a') the same circuit if it were 230-240 V", v=230, breaker=20, kind="1ph",
         note="only if the panel is 240 V; checks the voltage sensitivity"),
    dict(key="b30", label="(b) new 208 V 30 A two-pole circuit", v=208, breaker=30, kind="1ph",
         note="needs breaker space and capacity in panel 1PA (Facilities question)"),
    dict(key="b40", label="(b') new 208 V 40 A two-pole circuit", v=208, breaker=40, kind="1ph", note=""),
    dict(key="b3ph", label="(b'') new 208Y/120 V three-phase 30 A circuit", v=208, breaker=30, kind="3ph_ll",
         note="laser on L1-L2, heater on L2-L3, the rest on L3-L1"),
    dict(key="c30", label="(c) panel on the atomizer's 30 kVA transformer, atomizer at full power", v=231,
         per_phase_a=11.0, kind="3ph_ln",
         note="400Y/231 V; atomizer ~22 kVA leaves ~8 kVA, ~11 A per phase; laser on phase A, heater on B, rest on C"),
    dict(key="c30i", label="(c') same panel, DED and atomizer interlocked never to run together", v=231,
         per_phase_a=43.3 * 0.8, kind="3ph_ln", note="30 kVA / (3 x 231 V) = 43.3 A per phase; 80 % for a "
                                                     "continuous load on the new panel's feeder (estimate)"),
    dict(key="c45", label="(c'') panel on a 45 kVA transformer (the atomizer maker's recommendation)", v=231,
         per_phase_a=(45000 - 22000) / (3 * 231) * 0.8, kind="3ph_ln",
         note="45 kVA - 22 kVA = 23 kVA spare = 33.2 A per phase; 80 % for a continuous load, as in (c') (estimate)"),
]


def phasor_leg_currents(i12, i23, i31):
    """Line currents (A) for three line-to-line loads at unity-ish PF on a balanced 3-phase supply."""
    def p(mag, deg):
        return complex(mag * math.cos(math.radians(deg)), mag * math.sin(math.radians(deg)))
    a12, a23, a31 = p(i12, 30), p(i23, -90), p(i31, 150)   # delta-load currents at the line-to-line voltage angles
    return abs(a12 - a31), abs(a23 - a12), abs(a31 - a23)


def check(scen, laser, mode):
    """mode 'strict': every load at its maximum. 'managed': the controller caps the heater at its hold power while the
    laser is on (warm-up only with the laser off), as an energy-management system (NEC 750.30) would."""
    lw = laser["wall"] / 0.95          # VA, power factor 0.95 with PFC (estimate)
    other = {}
    for ld in LOADS:
        w = ld["max_w"]
        if mode == "managed" and ld.get("managed"):
            w = ld["typ_w"] * 1.15     # hold power with 15 % control margin
        other[ld["key"]] = w / ld["pf"]
    total_va = lw + sum(other.values())
    if scen["kind"] == "1ph":
        cap = scen["v"] * scen["breaker"] * 0.8
        amps = total_va / scen["v"]
        return dict(total_va=total_va, cap_va=cap, worst_a=amps, limit_a=scen["breaker"] * 0.8, fits=total_va <= cap)
    if scen["kind"] == "3ph_ll":
        i12 = lw / scen["v"]
        i23 = other["heater"] / scen["v"]
        i31 = sum(v for k, v in other.items() if k != "heater") / scen["v"]
        legs = phasor_leg_currents(i12, i23, i31)
        lim = scen["breaker"] * 0.8
        return dict(total_va=total_va, cap_va=math.sqrt(3) * scen["v"] * lim, worst_a=max(legs), limit_a=lim,
                    fits=max(legs) <= lim)
    # 3ph_ln: single-phase loads line-to-neutral at 231 V
    ia = lw / scen["v"]
    ib = other["heater"] / scen["v"]
    ic = sum(v for k, v in other.items() if k != "heater") / scen["v"]
    lim = scen["per_phase_a"]
    return dict(total_va=total_va, cap_va=3 * scen["v"] * lim, worst_a=max(ia, ib, ic), limit_a=lim,
                fits=max(ia, ib, ic) <= lim)


def largest_laser(scen, mode, wall_per_w=WALL_PER_W):
    """Largest rated laser power (W, to 50 W) whose wall draw (wall_per_w x P) still fits the scenario."""
    best = 0
    for p in range(100, 4001, 50):
        fake = dict(wall=wall_per_w * p)
        if check(scen, fake, mode)["fits"]:
            best = p
    return best


def largest_draw(scen, mode):
    """Largest laser wall draw (W, to 50 W) that still fits the scenario with the rest of the machine."""
    best = 0
    for w in range(100, 12001, 50):
        if check(scen, dict(wall=w), mode)["fits"]:
            best = w
    return best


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
                          draw_strict=largest_draw(s, "strict"), draw_managed=largest_draw(s, "managed"))
           for s in SCEN}

    with (OUT / "power-budget.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    L = []
    L.append("# CuDED-1 power budget (generated by `power_budget.py`; do not edit by hand)\n")
    L.append("Wall power of every load, then each CB 154 scenario against each laser. Continuous loads use 80 % of "
             "the breaker (NEC 210.19/210.20). **strict** = every load at its maximum; **managed** = the controller "
             "holds the heater at its 400 C hold power while the laser is on and warms the plate only with the laser "
             "off (an energy-management system, NEC 750.30). Power factor 0.95 for the laser and electronics, 0.8 for "
             "motors (estimates).\n")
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
             "Largest, managed | Largest, managed, IPG-class efficiency | Note |")
    L.append("|---|---|---|---|---|---|---|")
    for s in SCEN:
        lim = (f"{s['breaker'] * 0.8:.0f} A at {s['v']} V" if s["kind"] != "3ph_ln" else
               f"{s['per_phase_a']:.1f} A per phase at {s['v']} V")
        if s["kind"] == "3ph_ll":
            lim = f"{s['breaker'] * 0.8:.0f} A per line, 208 V 3-phase"
        b = big[s["key"]]
        f = lambda w: f"{w:,} W" if w else "none"
        L.append(f"| {s['label']} | {lim} | {b['draw_strict'] / 1000:.2f} / {b['draw_managed'] / 1000:.2f} kW | "
                 f"{f(b['strict'])} | {f(b['managed'])} | {f(b['managed_ipg'])} | {s['note']} |")
    L.append("")
    L.append(f"Largest laser = rated power P whose wall draw {WALL_PER_W:.1f} x P (JPT's water-cooled rack family: "
             f"1.8 kW at 500 W, 3.0 kW at 1 kW, 6.0 kW at 2 kW) plus the other loads fits; the IPG column uses "
             f"{WALL_PER_W_IPG} x P (estimate from IPG's '>40 %').\n")
    L.append("**Voltage.** A 208 V circuit is inside IPG's 200-240 VAC and JPT's 220 VAC +/-10 % (198-242 V, if "
             "that is JPT's tolerance: estimate), but only 0.5 % above the bottom of Raycus's 230 VAC +/-10 % "
             "(207-253 V; Raycus guide section 2.6), so a Raycus laser on 208 V needs a buck-boost transformer "
             "(208 -> 230 V) or a 231 V supply (scenario c). The atomizer transformer's 231 V line-to-neutral suits "
             "all three makers.\n")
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
        loss = la["wall"] * LASER_TYPICAL_FRACTION - la["p"] * 0.8
        to_room = loss if la["cooling"] == "air" else 0.1 * loss
        L.append(f"| {la['label']} | {to_room:,.0f} | {other_typ:,} | {to_room + other_typ:,.0f} |")
    L.append("")
    (OUT / "power-budget.md").write_text("\n".join(L) + "\n")
    (OUT / "power-budget.json").write_text(json.dumps(dict(
        heater=dict(hold_w=HOLD_W, parts=HOLD_PARTS, warmup_min=WARMUP_MIN), largest=big, rows=rows), indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    run()
