"""Power budget of the desktop LPBF machine on CB 154's circuits (Pareto study, controls and electrical; issue 392).

For each laser option and for the machine around it (PC, scan-head supplies, heater supply, 24 V control, Pi, Zaber,
sensors), the current on each circuit, which CB 154 circuit each load can use, whether a new single-pole 20 A circuit
is needed, the heater supply for each plate size, the plug and disconnect, and the NFPA 70 (2023 NEC) points Facilities
would check.

Two ways of counting the machine's current, both kept:
- load-based: what the loads draw at their worst (every heater on in the warm-up, the galvos' 6 A peaks, the PC and
  the Zaber supply at their nameplate maximum), from `fast-track/cad/out/electrical.json` (`ft_electrical.py check`,
  #352/#364), at 115 VAC;
- nameplate: the sum of each supply's rated input current from its data sheet (Mean Well quotes 115 VAC, full load).
  This is what a strict reading of a panel's ratings adds up to, and none of the supplies runs near its rating.

Sources (also in README.md):
- laser input power: `fast-track/sourcing/power_120v_check.py` CANDIDATES (data sheets; power factor 0.95; 48 V
  supply 92 % efficient), IPG's YLR data sheet rev. 2/26 for which models take 100-240 V;
- supplies: Mean Well data sheets LRS-350, HRP-600, SDR-240, SDR-480, HDR-150, HDR-60, RSP-1000 (AC current at
  115 VAC, cold-start inrush, leakage at 240 VAC), read 2026-12-12;
- heaters by bed: `fast-track/cad/ft_electrical.py` HEATERS/HELD_W, `analysis/out/fea/thermal.md` (Ø40) and
  `thermal_t3.md` (T3 and Ø25);
- circuits: `fast-track/day0/cb154-facility.md` (R4939 sheet E1.0);
- code: the 2023 NEC, which Utah Code 15A-2-103 adopts (version effective 2026-07-01).

Run: python desktop-lpbf/pareto/controls/power_budget.py   (writes out/power-budget.md and out/power-budget.json)
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1] / "fast-track"
OUT = HERE / "out"

V_NOM, V_LOW = 120.0, 115.0            # NEC nominal; Mean Well's data-sheet line voltage
PF_LASER, ETA_48V = 0.95, 0.92         # as power_120v_check.py
CONT = 0.80                            # NEC 210.19/210.20(A), 210.23(B)(1): continuous and cord-and-plug loads <= 80 %

# --------------------------------------------------------------------------------------------------------------------
# Mean Well data sheets (read 2026-12-12 from meanwell.com/Upload/PDF/<series>/<series>-SPEC.PDF)
# rated_A: output; ac_A_115: "AC CURRENT (Typ.)" at 115 VAC, full load; inrush_115: cold start; leak_240: leakage
# current at 240 VAC (None: class II, no FG terminal); eta, pf: at the load, 115 VAC (ft_electrical.SUPPLY, #352)
SUPPLIES = {
    "LRS-350-24": dict(V=24.0, rated_A=14.6, ac_A_115=6.8, inrush_115=60.0, leak_240=2.0, eta=0.88, pf=0.55,
                       pfc=False, note="no PFC; 115/230 V selector switch (set to 115 V); 150 % peak for 1 s"),
    "HRP-600-24": dict(V=24.0, rated_A=27.0, ac_A_115=7.6, inrush_115=35.0, leak_240=1.2, eta=0.85, pf=0.99,
                       pfc=True, note="PFC > 0.99 at 115 VAC full load; 85-264 VAC"),
    "SDR-480-24": dict(V=24.0, rated_A=20.0, ac_A_115=5.0, inrush_115=40.0, leak_240=0.8, eta=0.93, pf=0.98,
                       pfc=True, note="DIN rail, PFC; 90-264 VAC"),
    "RSP-1000-24": dict(V=24.0, rated_A=40.0, ac_A_115=12.0, inrush_115=25.0, leak_240=2.0, eta=0.90, pf=0.98,
                        pfc=True, note="PFC 0.98 at 115 VAC full load"),
    "SDR-240-24": dict(V=24.0, rated_A=10.0, ac_A_115=2.6, inrush_115=33.0, leak_240=1.0, eta=0.91, pf=0.99,
                       pfc=True, note="DIN rail, PFC"),
    "HDR-150-15": dict(V=15.0, rated_A=9.5, ac_A_115=3.0, inrush_115=35.0, leak_240=None, eta=0.89, pf=0.55,
                       pfc=False, note="class II, no PFC; two in series for the head's +-15 V"),
    "HDR-60-5": dict(V=5.0, rated_A=6.5, ac_A_115=1.2, inrush_115=30.0, leak_240=None, eta=0.87, pf=0.5,
                     pfc=False, note="class II, no PFC; the Pi's 5 V"),
    # right-sized, PFC alternatives (data sheets read 2026-12-12)
    "HRP-150-15": dict(V=15.0, rated_A=10.0, ac_A_115=1.7, inrush_115=35.0, leak_240=1.0, eta=0.88, pf=0.99,
                       pfc=True, note="PFC > 0.99 at 115 VAC; 10 A against the galvos' 6 A peaks"),
    "HRP-150-48": dict(V=48.0, rated_A=3.2, ac_A_115=1.7, inrush_115=35.0, leak_240=1.0, eta=0.90, pf=0.99,
                       pfc=True, note="for the Zaber stages (0.95 + 0.35 A max at 48 V) in place of the PS14S brick"),
    "SDR-120-24": dict(V=24.0, rated_A=5.0, ac_A_115=1.4, inrush_115=35.0, leak_240=1.0, eta=0.90, pf=0.99,
                       pfc=True, note="DIN rail, PFC; the 24 V control load is ~3.3 A (electrical.json)"),
}

PC_A = 3.0          # the PC's label (NAMEPLATE_B's first row); the load model in electrical.json counts it too
MONITOR_A = 1.5     # a common 24 in. monitor's rated input: Dell's P2225H/P2425H/P2725H user guide, 100-240 VAC,
#                     1.5 A typical (reads.csv dell_p2425h_ug); the lab's own monitor's label governs. electrical.json
#                     has no monitor, so machine_currents() adds it to the load-based figures at this rating too.
# The machine's AC loads other than the laser (circuit B in fast-track/control/power-budget.csv): nameplate input
# current at 115 VAC and the source. Load-based currents come from electrical.json. "Machine" figures below include
# the PC and monitor; "cabinet" figures leave both out.
NAMEPLATE_B = [
    ("PC (Dell Pro Tower QCT1250, 180 W supply)", 3.0, "Dell owner's manual: 3 A max input (ft_electrical.PC_A)"),
    ("Monitor (24 in., Dell P2425H class)", MONITOR_A, "Dell P2225H/P2425H/P2725H user guide: 1.5 A typical"),
    ("2 x HDR-150-15 (scan head +-15 V)", 2 * 3.0, "Mean Well HDR-150: 3 A/115 VAC each"),
    ("HDR-60-5 (Pi 5 and HATs)", 1.2, "Mean Well HDR-60: 1.2 A/115 VAC"),
    ("SDR-240-24 (24 V control: G9SE, PIDs, valves, O2, lamps, fan, vibrator)", 2.6, "Mean Well SDR-240: 2.6 A/115 VAC"),
    ("Zaber PS14S-48V37 (both stages)", 2.5, "EA1170 series max input (ft_electrical.ZABER_A)"),
    ("Photodiode, AE decoupler and other adapters", 0.2, "power-budget.csv: LDS12B ~6 W, DCPL2 70 mA at 28 V"),
]
# The same machine with every supply right-sized and power-factor corrected: what a strict nameplate sum can reach
NAMEPLATE_B_RIGHT = [
    ("PC (Dell Pro Tower QCT1250, 180 W supply)", 3.0, "as above"),
    ("Monitor (24 in., Dell P2425H class)", MONITOR_A, "as above"),
    ("2 x HRP-150-15 (scan head +-15 V, PFC)", 2 * 1.7, "Mean Well HRP-150: 1.7 A/115 VAC each"),
    ("HDR-60-5 (Pi 5 and HATs)", 1.2, "Mean Well HDR-60: 1.2 A/115 VAC"),
    ("SDR-120-24 (24 V control, PFC)", 1.4, "Mean Well SDR-120: 1.4 A/115 VAC"),
    ("HRP-150-48 (Zaber stages, PFC)", 1.7, "Mean Well HRP-150: 1.7 A/115 VAC"),
    ("Photodiode, AE decoupler and other adapters", 0.2, "as above"),
]

# --------------------------------------------------------------------------------------------------------------------
# Heaters by bed: 24 V 50 W cartridges (parts.csv H1). held_W: at 200 C, argon on (FE).
BEDS = {
    "d25": dict(name="Ø25 sleeve in the Ø40 well", n=5, W=50.0, held_W=57.1, area_mm2=math.pi / 4 * 24.8 ** 2,
                src="thermal_t3.md, Ø25: one 50 W axial cartridge (7.4 W held) + the Ø40 block's 4 x 50 W (49.7 W)"),
    "d40": dict(name="Ø40 plate", n=6, W=50.0, held_W=56.8, area_mm2=math.pi / 4 * 39.8 ** 2,
                src="ft_electrical.HEATERS d40 (2 plate + 4 block); thermal.md: 56.8 W held"),
    "t3": dict(name="T3, 112 x 51 plate (three sub-size E8 bars)", n=8, W=50.0, held_W=108.5, area_mm2=112.0 * 51.0,
               src="ft_electrical.HEATERS t3 (4 + 4); thermal_t3.md: 106-108.5 W held with the argon on, 86.8 W idle"),
}
# Larger plates, if another run makes plate size a variable: heater power scaled from the T3's 400 W by plate area
# (an estimate: the same warm-up time and the same heat loss per area; an FE should replace it).
LARGER = {"p100": ("100 x 100 mm plate (estimate)", 100.0 * 100.0),
          "p120": ("120 x 120 mm plate (estimate)", 120.0 * 120.0)}

# --------------------------------------------------------------------------------------------------------------------
# Lasers: (id, name, input kind, value, supply range, cooling, basis). kind "W" AC input power; "VA@100" current at
# 100 V from the sheet's range; "DC" 48 V module input power through a 48 V supply; "label" the label's current at
# 200-240 V. From power_120v_check.py CANDIDATES, with the 200-240 V units added.
LASERS = [
    ("L1v1", "IPG YLR-300-AC, new", "W", 1000.0, "100-240", "air", "GoPhotonics 1000 W; IPG sheet 2/26: 100-240 V"),
    ("L1v2", "IPG YLR-300-AC, used (as-is)", "W", 1000.0, "100-240", "air", "as L1v1"),
    ("L1v3", "IPG YLR-200-AC, used", "W", 700.0, "100-240", "air", "GoPhotonics 700 W"),
    ("L1v4", "SPI redPOWER QUBE AC 300", "VA@100", 12.0, "100-240", "air", "SPI sheet: 5-12 A over 100-240 V"),
    ("L1v5", "SPI redPOWER QUBE AC 500", "VA@100", 20.0, "100-240", "air", "SPI sheet: 8-20 A over 100-240 V"),
    ("L1v7", "IPG YLM-200-AC + 48 V supply", "DC", 600.0, "100-240", "air", "IPG YLM-SM sheet: 48 V DC, 600 W"),
    ("L1v6", "IPG YLM-300-AC + 48 V supply", "DC", 900.0, "100-240", "air", "IPG YLM-SM sheet: 900 W"),
    ("L1v6b", "IPG YLM-400-AC + 48 V supply", "DC", 1200.0, "100-240", "air", "IPG YLM-SM sheet: 1200 W"),
    ("L1v8", "JPT CW-300 SM + 48 V supply", "DC", 1200.0, "100-240", "air", "JPT sheet: 1200 W max"),
    ("L1v8b", "JPT CW-500 SM + 48 V supply", "DC", 2000.0, "100-240", "air", "JPT sheet: 2000 W max"),
    ("L1v9", "Raycus RFL-C330-LM + 48 V supply", "DC", 48.0 * 30.0, "100-240", "water",
     "Laser Resale 7955: 48 V DC, 30 A max"),
    ("L1", "IPG YLR-400-SM-EOS, used (the plan before 2026-12-11)", "label", 10.0, "200-240", "water (probably)",
     "label: 1/N/PE 200-240 VAC, 10 A (parts.csv L1)"),
    ("L1b", "IPG YLR-200-SM-EOS, refurbished (the listed backup)", "label", 10.0, "200-240", "water",
     "type plate in the listing photos: 1/N/PE 230 VAC, 10 A (parts.csv L1b, #348); not 110-230 V as the older sheet"),
    ("L1e", "IPG YLR-500-AC, used", "W", 1600.0, "200-240", "air",
     "IPG sheet 2/26: 500 W air-cooled is 200-240 V (GoPhotonics and the listing say 100-240 V: settle on the label)"),
]
CHILLER = dict(name="recirculating chiller, TEYU CW-5200 class (~1.4 kW cooling)", A=6.7, V=110.0,
               src="power-budget.csv circuit C: CW-5200 0.57-0.79 kW, 0.5-6.7 A at 110 V (vendor page)")


def laser_amps(kind, value, volts):
    """Current at `volts` for a laser at full output."""
    if kind == "W":
        return value / (volts * PF_LASER)
    if kind == "VA@100":
        return value * 100.0 / volts
    if kind == "DC":
        return value / ETA_48V / (volts * PF_LASER)
    if kind == "label":                 # a 200-240 V label's current; at 208 V it is at most that
        return value
    raise ValueError(kind)


# --------------------------------------------------------------------------------------------------------------------
# CB 154 (day0/cb154-facility.md, R4939 sheet E1.0). Panel 1PA's voltage is most likely 208Y/120 V (not on the sheet).
CB154 = {
    "1PA-12": dict(V=120, A=20, recept="NEMA 5-20R", planned="Mastrex MX120 (its maker asks for 35 A; whether it was "
                   "bought isn't recorded)", free="only if the MX120 isn't coming"),
    "1PA-3,5": dict(V=208, A=None, recept="Type F (Schuko), two-pole", planned="atomizer's heat exchanger, which its "
                    "maker says plugs into the induction module", free="may be unused; breaker size not on the sheet"),
    "1PA-14": dict(V=120, A=20, recept="NEMA 5-20R (NEMA 12 housing)", planned="particle sizer", free="no"),
    "1PA-10": dict(V=120, A=20, recept="NEMA 5-20R (NEMA 12 housing)", planned="tensile tester", free="no"),
    "1PA-16": dict(V=120, A=20, recept="NEMA 5-20R (NEMA 12 housing)", planned="glovebox (115 V 15 A + 10 A "
                   "feedthrough)", free="no"),
    "1PA-4": dict(V=120, A=20, recept="NEMA 5-20R (NEMA 12 housing)", planned="explosion-proof vacuum", free="no"),
    "1PA-18": dict(V=120, A=20, recept="NEMA 5-20R (NEMA 12 housing)", planned="dehumidifier (runs all the time)",
                   free="no"),
    "1PA-20": dict(V=120, A=20, recept="GFCI", planned="counter", free="no: a GFCI counter circuit"),
}


def load_electrical():
    p = FT / "cad" / "out" / "electrical.json"
    d = json.loads(p.read_text())
    out = {}
    for k, v in d["states"].items():
        pw = v["power"]
        out[k] = dict(peak_A=pw["mains_A"], held_A=pw["held_mains_A"], parts=pw["mains_parts"],
                      heater_psu=v["contents"].get("heater_psu"), bed=v["contents"].get("bed"))
    return out


def heater_ac(supply, dc_W, volts):
    """AC current drawn by a heater supply delivering dc_W, at `volts`."""
    s = SUPPLIES[supply]
    return dc_W / s["eta"] / (volts * s["pf"])


def heater_table():
    rows = []
    beds = dict(BEDS)
    per_area = BEDS["t3"]["n"] * BEDS["t3"]["W"] / BEDS["t3"]["area_mm2"]
    for key, (name, area) in LARGER.items():
        W = per_area * area
        beds[key] = dict(name=name, n=math.ceil(W / 50.0), W=50.0, held_W=BEDS["t3"]["held_W"] * area /
                         BEDS["t3"]["area_mm2"], area_mm2=area, src=f"T3's {per_area:.4f} W/mm2 installed, scaled "
                         "by area (estimate)")
    for key, b in beds.items():
        W = b["n"] * b["W"]
        I_dc = W / 24.0
        for sup in ("LRS-350-24", "HRP-600-24", "SDR-480-24", "RSP-1000-24"):
            s = SUPPLIES[sup]
            use = I_dc / s["rated_A"]
            ok = use <= 1.0
            rows.append(dict(bed=key, bed_name=b["name"], cartridges=b["n"], heater_W=W, heater_A_24V=round(I_dc, 2),
                             held_W=round(b["held_W"], 1), supply=sup, supply_rated_A=s["rated_A"],
                             use_pct=round(100 * use), fits=ok,
                             ac_warmup_A_115=round(heater_ac(sup, W, V_LOW), 2),
                             ac_held_A_115=round(heater_ac(sup, b["held_W"], V_LOW), 2),
                             ac_nameplate_A_115=s["ac_A_115"], inrush_A_115=s["inrush_115"], pfc=s["pfc"],
                             src=b["src"]))
    return rows


def choose_heater(rows, bed):
    """Smallest supply (by nameplate input) that carries every cartridge at once with >= 10 % headroom."""
    ok = [r for r in rows if r["bed"] == bed and r["use_pct"] <= 90]
    return min(ok, key=lambda r: r["ac_nameplate_A_115"]) if ok else None


def machine_currents(el, heater_rows):
    """Circuit B (the machine without the laser) per bed and heater supply: load-based peak and held, nameplate.

    "Machine" values include the PC and monitor (the monitor added to electrical.json's load figures at its 1.5 A
    rating, as the load model takes the PC at its label); "cabinet" values leave both out."""
    base = el["FT-1"]                                   # T3 bed, HRP-600-24
    hrp_t3 = dict(base["parts"])["HRP-600-24"]
    no_heat_peak = base["peak_A"] - hrp_t3 + MONITOR_A  # everything but the heater supply, at its worst (+ monitor)
    t3_held_heat = base["peak_A"] - base["held_A"]      # what the heaters' warm-up adds over held, T3
    no_heat_held = base["held_A"] - (hrp_t3 - t3_held_heat) + MONITOR_A
    np_other = sum(a for _, a, _ in NAMEPLATE_B)
    np_right = sum(a for _, a, _ in NAMEPLATE_B_RIGHT)
    PCM = PC_A + MONITOR_A
    out = []
    for r in heater_rows:
        if not r["fits"]:
            continue
        peak = no_heat_peak + r["ac_warmup_A_115"]
        held = no_heat_held + r["ac_held_A_115"]
        nameplate = np_other + r["ac_nameplate_A_115"]
        right = np_right + r["ac_nameplate_A_115"]
        out.append(dict(bed=r["bed"], supply=r["supply"], peak_A=round(peak, 1), held_A=round(held, 1),
                        nameplate_A=round(nameplate, 1), nameplate_right_sized_A=round(right, 1),
                        cabinet_peak_A=round(peak - PCM, 1), cabinet_held_A=round(held - PCM, 1),
                        cabinet_nameplate_A=round(nameplate - PCM, 1),
                        cabinet_nameplate_right_sized_A=round(right - PCM, 1),
                        with_pc_and_monitor_right_sized_A=round(right, 1),
                        fits_20A_cabinet_right_sized=right - PCM <= CONT * 20 + 1e-9,
                        fits_20A_cabinet_load=held - PCM <= CONT * 20 + 1e-9 and peak - PCM <= 20.0,
                        fits_20A_cabinet_as_drawn=nameplate - PCM <= CONT * 20 + 1e-9,
                        fits_20A_with_pc_and_monitor=right <= CONT * 20 + 1e-9,
                        fits_20A_right_sized=right <= CONT * 20 + 1e-9,
                        fits_20A_load=held <= CONT * 20 + 1e-9 and peak <= 20.0,
                        fits_20A_nameplate=nameplate <= CONT * 20 + 1e-9,
                        fits_15A_load=held <= CONT * 15 + 1e-9 and peak <= 15.0))
    return out, dict(no_heat_peak=round(no_heat_peak, 2), no_heat_held=round(no_heat_held, 2),
                     nameplate_other=round(np_other, 1),
                     nameplate_other_right_sized=round(np_right, 1), check_t3_peak=base["peak_A"], check_t3_held=base["held_A"])


PC_INRUSH_A = 30.0   # estimate: no figure published for the Dell's supply


def inrush_sum(supplies, pc=True):
    """Peak cold-start inrush if every supply is switched on at once (Mean Well's typical values; the PC ~30 A,
    estimate). A C-curve breaker trips magnetically at 5-10 x its rating, a D curve at 10-20 x."""
    return sum(SUPPLIES[s]["inrush_115"] * n for s, n in supplies) + (PC_INRUSH_A if pc else 0.0)


def leakage_sum(supplies, extra_mA=0.0):
    """Leakage at 120 V: each supply's 240 V figure scaled by 120/240 (an estimate: leakage through the Y capacitors
    scales with voltage), plus extra_mA for the PC, laser or others."""
    return sum((SUPPLIES[s]["leak_240"] or 0.0) * 0.5 * n for s, n in supplies) + extra_mA


def laser_table():
    rows = []
    for pid, name, kind, value, rng, cool, basis in LASERS:
        a120 = laser_amps(kind, value, V_NOM) if rng == "100-240" else None
        a208 = laser_amps(kind, value, 208.0)
        if rng == "100-240":
            own = 20 if a120 <= CONT * 20 else (30 if a120 <= CONT * 30 else None)
        else:
            own = None
        rows.append(dict(id=pid, laser=name, supply_V=rng, cooling=cool, A_120=None if a120 is None else round(a120, 1),
                         A_208=round(a208, 1), own_120V_circuit_A=own,
                         shares_20A_with_machine=False if a120 is None else None,
                         plug_120=("NEMA 5-20P (12 AWG cord)" if own == 20 else
                                   "NEMA 5-30P or L5-30P (10 AWG cord)" if own == 30 else "n/a: 208/240 V only"),
                         plug_208="NEMA 6-15P or 6-20P on a two-pole circuit", chiller=cool.startswith("water"),
                         basis=basis))
    return rows


def plans(lasers, machine):
    """Circuit plans per laser: which CB 154 circuit each load uses and how many new circuits are needed."""
    m20 = [m for m in machine if m["bed"] == "t3" and m["supply"] == "HRP-600-24"][0]
    out = []
    for L in lasers:
        both_120 = L["A_120"] is not None
        chill = L["chiller"]
        options = []
        # A: laser on 1PA-12 (MX120 not coming), machine on a new 1-pole 20 A circuit
        if both_120 and L["own_120V_circuit_A"] == 20:
            options.append(dict(plan="A", laser_on="1PA-12 (existing NEMA 5-20R)", machine_on="new 1-pole 20 A, 5-20R",
                                new_circuits=1, needs="the MX120 not coming"))
            options.append(dict(plan="D", laser_on="new 1-pole 20 A, 5-20R", machine_on="new 1-pole 20 A, 5-20R",
                                new_circuits=2, needs="nothing from existing circuits"))
            options.append(dict(plan="B", laser_on="new 1-pole 20 A, 5-20R", machine_on="1PA-12 (existing 5-20R)",
                                new_circuits=1, needs="the MX120 not coming"))
        if L["own_120V_circuit_A"] == 30:
            options.append(dict(plan="E", laser_on="new 1-pole 30 A, 5-30R (10 AWG)", machine_on="1PA-12 (existing 5-20R)",
                                new_circuits=1, needs="the MX120 not coming; a 30 A circuit is about as much work as a "
                                "two-pole 208 V one"))
            options.append(dict(plan="E2", laser_on="new 1-pole 30 A, 5-30R (10 AWG)",
                                machine_on="new 1-pole 20 A, 5-20R", new_circuits=2, needs="two breaker spaces"))
        if not both_120:
            options.append(dict(plan="F", laser_on="new two-pole 208 V 15-20 A, NEMA 6-15R/6-20R, lockable disconnect",
                                machine_on="1PA-12 (existing 5-20R)", new_circuits=1, needs="the MX120 not coming; "
                                "two breaker spaces in 1PA"))
            options.append(dict(plan="F2", laser_on="new two-pole 208 V 15-20 A", machine_on="new 1-pole 20 A, 5-20R",
                                new_circuits=2, needs="three breaker spaces in 1PA"))
        # C: laser on 1PA-3,5 at 208 V (receptacle changed), machine on 1PA-12: no new circuit
        options.append(dict(plan="C", laser_on="1PA-3,5 at 208 V (Type F receptacle changed to NEMA 6-15R/6-20R)",
                            machine_on="1PA-12 (existing 5-20R)", new_circuits=0,
                            needs="1PA-3,5 unused, its breaker <= 20 A (IPG) and >= the laser's label; the MX120 "
                                  "not coming"))
        options.append(dict(plan="C2", laser_on="1PA-3,5 at 208 V (receptacle changed)",
                            machine_on="new 1-pole 20 A, 5-20R", new_circuits=1, needs="1PA-3,5 unused"))
        for o in options:
            o["chiller_on"] = None
            if chill:
                a = L["A_120"] if (both_120 and "1PA-3,5" not in o["laser_on"]) else None
                if a is not None and a + CHILLER["A"] <= CONT * 20 and L["own_120V_circuit_A"] == 20:
                    o["chiller_on"] = "the laser's 20 A circuit (sum %.1f A of 16 A)" % (a + CHILLER["A"])
                else:
                    o["chiller_on"] = "another new 1-pole 20 A circuit (6.7 A)"
                    o["new_circuits"] += 1
            o["laser_A"] = L["A_120"] if "1PA-3,5" not in o["laser_on"] else L["A_208"]
            o["machine_A_peak"], o["machine_A_held"], o["machine_A_nameplate"] = (m20["peak_A"], m20["held_A"],
                                                                                    m20["nameplate_A"])
        out.append(dict(laser_id=L["id"], laser=L["laser"], options=options))
    return out


def shared_check(lasers, machine):
    """Can the laser and the machine share one 20 A circuit? (They can't: listed so the reason is on record.)"""
    m = [x for x in machine if x["bed"] == "t3" and x["supply"] == "HRP-600-24"][0]
    rows = []
    for L in lasers:
        if L["A_120"] is None:
            continue
        rows.append(dict(laser=L["laser"], laser_A=L["A_120"], sum_held=round(L["A_120"] + m["held_A"], 1),
                         sum_peak=round(L["A_120"] + m["peak_A"], 1), limit=CONT * 20,
                         fits=L["A_120"] + m["held_A"] <= CONT * 20))
    return rows


NEC = [
    ("Continuous load", "NEC 210.19, 210.20(A)", "A build runs 2-11 h, so it is a continuous load (3 h or more): each "
     "circuit's held load must stay at or under 80 % of its breaker (16 A on 20 A). Laser 8.8 A; the cabinet by load "
     "8.0 A held and 11.0 A for the 10-15 min warm-up (T3, as drawn; table above); with the PC and the monitor at its "
     "1.5 A rating, 12.5 and 15.5 A (electrical.json gives 10.8 and 14.0 A with the PC but no monitor)."),
    ("One cord-and-plug load", "NEC 210.23(B)(1); Table 210.21(B)(2); 409.20; NFPA 79", "No single cord-and-plug load "
     "over 80 % of the branch circuit (16 A on 20 A); the sum on a multi-outlet 20 A circuit also 16 A. The load is the "
     "rated input current, not a measured one: 409.20 sizes a control panel's supply from the sum of its loads' "
     "full-load ratings, and NFPA 79 marks a power supply by its input-current rating (Edison check, "
     "edison/wiring-hours-and-fla/). So the cabinet counts 20.1 A as drawn and 12.9 A right-sized, and the PC and "
     "monitor add about 4.5 A wherever they plug in."),
    ("Equipment fastened in place", "NEC 210.23(B)(2)", "If the laser or the cabinet is fastened in place (bolted to a "
     "bench or rack) on a circuit that also feeds cord-and-plug equipment, it may take only 50 % of the circuit (10 A on "
     "20 A). The laser's 8.8 A passes; its label current isn't published. Keep both cord-and-plug and not fastened, or "
     "give a fastened one its own circuit."),
    ("Receptacle rating", "NEC 210.21(B)(1)", "A single receptacle on an individual branch circuit is rated at least "
     "the circuit: a 20 A circuit gets a NEMA 5-20R (a 5-15P still fits its T-slot)."),
    ("Cord size and use", "NEC 400.5, 400.10, 400.12, 240.5", "The cabinet's cord is protected only by the 20 A branch "
     "breaker, so use 12 AWG (SJOOW 12/3) with the 5-20P, not the 14 AWG drawn (C6). Cords only to connect equipment "
     "that is moved or serviced; never through walls, doors or ceilings, never as fixed wiring; no extension cords; "
     "a relocatable power tap (UL 1363) only as its listing allows, never daisy-chained (OSHA 1910.303(b)(2))."),
    ("Listing and approval", "NEC 110.2, 110.3(B); OSHA 1910.303(a), 1910.399", "The laser, PC and supplies carry "
     "listings or recognitions; the assembled machine and its cabinet don't. Facilities may ask for a field evaluation "
     "(NFPA 791) or a panel built and labeled to UL 508A. OSHA also accepts custom-made equipment with test data the "
     "employer keeps: bond continuity, insulation resistance at 500 VDC and functional tests (EL-TEST-RECORD, about "
     "3 h, estimate). Ask before ordering the cabinet."),
    ("Panel and machine markings", "NEC 409.110, 670.3", "If Facilities treats the cabinet as an industrial control "
     "panel or the machine as industrial machinery: mark supply voltage, phase, full-load current (load-based 14.0 A "
     "peak), short-circuit current rating (the FAZ breakers' 10 kA) and enclosure type on the cabinet."),
    ("Disconnect", "NEC 110.22, 422.33(A) by analogy; NFPA 79; OSHA 1910.147(a)(2)(iii)", "Cord-and-plug: the plug is "
     "the disconnect, locked out with a plug lockout (Master Lock 487) so it stays under the operator's control; "
     "mark the laser's receptacle as its disconnect (IPG asks for a breaker of 20 A or less marked as the laser's)."),
    ("Working space", "NEC 110.26(A)", "If the cabinet is serviced energized: 900 mm (3 ft) clear in front, 760 mm "
     "(30 in.) wide, 2.0 m high (0-150 V to ground)."),
    ("Grounding and bonding", "NEC 250.114, 250.138", "Every cord-and-plug part grounded through its cord's EGC; the "
     "cabinet, box, frame and stages bonded (the powder's static bonding is NFPA 77's and the lab's 0.1 ohm SOP)."),
    ("GFCI", "NEC 210.8(B)", "A receptacle within 1.8 m (6 ft) of a sink or in a damp location needs GFCI (5 mA trip). "
     "The cabinet's supplies leak about 1 mA at 120 V (data sheets, scaled); the PC (up to 3.5 mA allowed by IEC "
     "62368-1) and the laser (not published) add to it, and the switching supplies' filters can trip a GFCI on "
     "start-up: keep the machine off GFCI circuits (1PA-20)."),
    ("Hazardous location", "NEC 500, 502; NFPA 484, 499, 652", "Aluminum powder is a Class II, Group E dust. If EHS's "
     "dust hazard analysis classifies any part of CB 154, the laser, cabinet and PC must stay outside it (none is "
     "rated for Class II). The renovation's NEMA 12 receptacle housings keep dust out; they are not Class II rated."),
    ("Inrush", "NEC 240 (coordination; not a code limit)", "Every supply switched on at once draws ~170-210 A cold-start "
     "peak (data sheets; ~30 A more if the PC shares the cord, estimate), under 1 ms (about 40 A2s): near the magnetic trip of a C-curve 20 A "
     "breaker (100-200 A). US plug-in breakers (QO, BR) are UL 489 with maker-specific curves, so it is a credible but "
     "not certain nuisance trip (Edison check; Collin and Djokic 2024, doi:10.24084/repqj08.503). Switch Q1-Q4 on in "
     "turn, which lowers the peak at the panel's 20 A breaker too; a D-curve Q1 (FAZ-D20-2) keeps only the cabinet's own "
     "breaker from tripping."),
]


def main():
    OUT.mkdir(exist_ok=True)
    el = load_electrical()
    ht = heater_table()
    mach, mbase = machine_currents(el, ht)
    lasers = laser_table()
    pl = plans(lasers, mach)
    sh = shared_check(lasers, mach)
    sup_all = [("HDR-150-15", 2), ("HDR-60-5", 1), ("SDR-240-24", 1), ("HRP-600-24", 1)]
    inrush = inrush_sum(sup_all)
    sup_right = [("HRP-150-15", 2), ("HDR-60-5", 1), ("SDR-120-24", 1), ("HRP-150-48", 1), ("SDR-480-24", 1)]
    inrush_right = inrush_sum(sup_right, pc=False)
    leak = leakage_sum(sup_all)
    res = dict(sources=dict(electrical_json="desktop-lpbf/fast-track/cad/out/electrical.json",
                            mean_well="https://www.meanwell.com/Upload/PDF/<series>/<series>-SPEC.PDF (2026-12-12)",
                            lasers="desktop-lpbf/fast-track/sourcing/power_120v_check.py",
                            cb154="desktop-lpbf/fast-track/day0/cb154-facility.md"),
               machine_base=mbase, machine=mach, heaters=ht, lasers=lasers, plans=pl, shared=sh,
               inrush_peak_A=round(inrush), inrush_supplies_as_drawn_A=round(inrush - PC_INRUSH_A),
               inrush_right_sized_cabinet_A=round(inrush_right), inrush_pc_A=PC_INRUSH_A,
               leakage_mA_120=round(leak, 2),
               choice={b: (choose_heater(ht, b) or {}).get("supply") for b in list(BEDS) + list(LARGER)},
               cb154=CB154, nec=[dict(point=a, section=b, what=c) for a, b, c in NEC])
    (OUT / "power-budget.json").write_text(json.dumps(res, indent=1))
    (OUT / "power-budget.md").write_text(report(res))
    print(report(res))
    return res


def report(r):
    L = ["# Power budget on CB 154's circuits (written by power_budget.py)", "",
         "Currents at 115 VAC for the machine (Mean Well's data-sheet line) and 120 V for the lasers (NEC nominal); "
         "80 % of the breaker for continuous loads.", ""]
    mb = r["machine_base"]
    L += ["## The machine without the laser (circuit B)", "",
          f"From `electrical.json` (FT-1, T3 bed, HRP-600-24): {mb['check_t3_peak']} A at the warm-up peak, "
          f"{mb['check_t3_held']} A held, with the PC but no monitor. Without the heater supply, and with the monitor "
          f"added at its {MONITOR_A} A rating: {mb['no_heat_peak']} A peak, {mb['no_heat_held']} A held. Nameplate "
          f"inputs other than the heater supply, with the PC and monitor: {mb['nameplate_other']} A as drawn, "
          f"{mb['nameplate_other_right_sized']} A with PFC supplies sized to the load (2 x HRP-150-15, SDR-120-24, "
          "HRP-150-48 for the stages).", "",
          "`fast-track/control/power-budget.csv` gives circuit B as 15.2 A, and the 120 V laser study, the safety "
          "gate's baseline and the optimizer use that figure. It is not a nameplate sum: only its heater row (the "
          "HRP-600-24's rated 7.6 A) is a rated input. The other rows are peak loads at the supply (the PC and monitor "
          "400 W, the scan head 200 W, 24 V control 140 W, the stages 70 W, the Pi 27 W, the adapters 15 W). It "
          "passes the 16 A limit like the right-sized cabinet does, but the cabinet as drawn does not.", "",
          f"The table gives the cabinet alone. The PC ({PC_A} A label) and its monitor ({MONITOR_A} A, Dell's rating for a "
          "common 24 in. monitor) "
          f"add {PC_A + MONITOR_A} A wherever they plug in, which no cabinet here can take beside it on 16 A, so they go "
          "on the laser's circuit or the counter circuit 1PA-20. The load columns are `electrical.json`'s model less "
          "the PC's 3.0 A (it has no monitor). The 20 A columns test the 16 A continuous limit; the by-load one also keeps the warm-up "
          "peak under 20 A.", "",
          "| Bed | Heater supply | Cabinet peak (warm-up) | Cabinet held | Cabinet nameplate, as drawn | Cabinet "
          "nameplate, right-sized | With the PC and monitor, right-sized | 20 A, by load | 20 A, as drawn | 20 A, "
          "right-sized | 20 A, right-sized with the PC and monitor |", "|---|---|---:|---:|---:|---:|---:|---|---|---|---|"]
    yn = lambda b: "yes" if b else "no"
    for m in r["machine"]:
        L.append(f"| {m['bed']} | {m['supply']} | {m['cabinet_peak_A']} A | {m['cabinet_held_A']} A | "
                 f"{m['cabinet_nameplate_A']} A | {m['cabinet_nameplate_right_sized_A']} A | "
                 f"{m['with_pc_and_monitor_right_sized_A']} A | {yn(m['fits_20A_cabinet_load'])} | "
                 f"{yn(m['fits_20A_cabinet_as_drawn'])} | {yn(m['fits_20A_cabinet_right_sized'])} | "
                 f"{yn(m['fits_20A_with_pc_and_monitor'])} |")
    L += ["", "## Heater supply by plate", "",
          "| Bed | Cartridges | Heaters | At 24 V | Supply | Use | AC, warm-up | AC, held | Nameplate input | Inrush |",
          "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|"]
    for h in r["heaters"]:
        L.append(f"| {h['bed_name']} | {h['cartridges']} | {h['heater_W']:.0f} W | {h['heater_A_24V']} A | {h['supply']} | "
                 f"{h['use_pct']} %{'' if h['fits'] else ' (over)'} | {h['ac_warmup_A_115']} A | {h['ac_held_A_115']} A | "
                 f"{h['ac_nameplate_A_115']} A | {h['inrush_A_115']:.0f} A |")
    L += ["", "Chosen (smallest nameplate input with 10 % headroom): " +
          ", ".join(f"{k}: {v}" for k, v in r["choice"].items()), "",
          "## Lasers", "", "| Laser | Supply | Cooling | At 120 V | At 208 V | Own 120 V circuit | Plug at 120 V |",
          "|---|---|---|---:|---:|---|---|"]
    for x in r["lasers"]:
        a120 = f"{x['A_120']} A" if x["A_120"] is not None else "n/a"
        own = f"{x['own_120V_circuit_A']} A" if x["own_120V_circuit_A"] else "none at 120 V"
        L.append(f"| {x['laser']} | {x['supply_V']} V | {x['cooling']} | {a120} | {x['A_208']} A | {own} | {x['plug_120']} |")
    L += ["", "## Laser and machine on one 20 A circuit", "", "| Laser | Laser | + machine held (with the PC and monitor) | + machine peak | Limit | Fits |",
          "|---|---:|---:|---:|---:|---|"]
    for s in r["shared"]:
        L.append(f"| {s['laser']} | {s['laser_A']:.1f} A | {s['sum_held']} A | {s['sum_peak']} A | {s['limit']:.0f} A | "
                 f"{'yes' if s['fits'] else 'no'} |")
    L += ["", "## Circuit plans for the YLR-300-AC", "", "| Plan | Laser on | Machine on | New circuits | Needs |",
          "|---|---|---|---:|---|"]
    for p in r["plans"]:
        if p["laser_id"] != "L1v1":
            continue
        for o in p["options"]:
            L.append(f"| {o['plan']} | {o['laser_on']} | {o['machine_on']} | {o['new_circuits']} | {o['needs']} |")
    L += ["", f"Inrush if every supply in the cabinet starts at once: about {r['inrush_supplies_as_drawn_A']} A peak "
          f"with the supplies as drawn (data sheets), {r['inrush_peak_A']} A with the PC on the same circuit "
          f"(~{r['inrush_pc_A']:.0f} A for the PC, estimate); about {r['inrush_right_sized_cabinet_A']} A with the "
          f"right-sized set, which has one supply more. Leakage of the cabinet's supplies at 120 V: about {r['leakage_mA_120']} mA "
          "(half their 240 V figures, estimate), before the PC and the laser.", "", "## NFPA 70 (2023 NEC) points", "",
          "| Point | Where | What Facilities would check |", "|---|---|---|"]
    for n in r["nec"]:
        L.append(f"| {n['point']} | {n['section']} | {n['what']} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
