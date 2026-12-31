"""Requirements for a BYU-built recoater on FT-1, worked out from the design (Sterling's request on PR 484, Dec 18).

Writes out/requirements.md (the arithmetic, every number labeled) and requirements.csv (one row a requirement).

The tight requirement is the blade's height from one stroke to the next. Each layer's powder thickness is

    t_n = s + (h_n - h_(n-1))

where s is the piston's step (30 µm) and h_n the blade's height on stroke n, both against the frame. So:

- a fixed bow along the travel (straightness) is the same in h_n and h_(n-1) and cancels from the second layer on;
  it only shapes the first powder layer;
- a stroke-to-stroke scatter sigma_h does not accumulate (the part's top is always set by the last stroke), but it
  enters every layer twice: sigma_t = sqrt(2 sigma_h^2 + sigma_p^2), sigma_p the piston's own step error.

Run: python requirements.py   (numpy only; about 2 s)
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# ---------------------------------------------------------------- inputs, each labeled
S_UM = 30.0                 # layer (piston step), µm: control/ftctl/config.py Motion.layer_mm (design)
N_LAYERS = 667              # a 20 mm build at 30 µm (this PR's loop simulation, design)
SIG_P = 0.73                # piston step error RMS, µm: BYU screw piston + 40 N spring (out/loop_sim.md, model)
SIG_P_NOSPRING = 1.11       # the same piston without the spring (out/loop_sim.md, model)
# process/README.md (base branch), AlSi10Mg starting set 255 W, 1.25 m/s, 0.10 mm hatch, 30 µm, 200 C plate:
POOL_W, POOL_D, HATCH = 176.0, 83.0, 100.0   # µm; Eagar-Tsai pool width and depth (model)
SA_LAYER = (17.9, 33.8)     # µm, DEM spread-layer roughness Sa, desktop-lpbf/powder-spreading.md (model)
D50 = (35.0, 44.0)          # µm, AlSi10Mg lots in the repo (published lot data, quoted in the repo)



def _arm_fe():
    """The BYU arm's lift at the blade, µm/N (mean along the blade), Ø40 and T3: fe/arm_fe.py (CalculiX on the arm
    held at the seat's balls, the base FE's method) plus the seat's contacts (Hertz). Falls back to the base FE plus a
    Hertz seat if the FE hasn't been run."""
    vals = []
    for bed, fallback in (("d40", 11.0 + 3.3), ("t3", 16.8 + 2.8)):
        f = OUT / f"arm_fe_{bed}.json"
        vals.append(json.loads(f.read_text())["total_lift_um_per_N_mean"] if f.exists() else fallback)
    return tuple(vals)


ARM_BYU = _arm_fe()          # µm/N, (Ø40, T3), model
ARM_ZAB = (11.0, 16.8)       # µm/N, (Ø40, T3): the hopper on the X-LSM's upright, carriage rigid (bed-recoater FE)
DRAG_SCATTER = (0.05, 0.1)   # N, the scatter of the powder's push on the blade (estimate)

# blade-height scatter, stroke to stroke, one sigma in µm (low, high) for the BYU module and the used X-LSM150A
CONTRIB = [
    # key, what, BYU (lo, hi), Zaber (lo, hi), basis
    ("guide", "guide running scatter (ball passage, clean raceways)", (0.4, 1.2), (0.4, 1.5),
     "estimate: recirculating-ball guides; the bench test (T1) measures it. Zaber publishes <3 µm along x, nothing in z"),
    ("roll", "carriage roll under the hopper's weight, its scatter (+-15 % stiffness with ball phase)", (0.1, 0.4),
     (0.2, 0.6), "model: 0.6 N·m on two blocks 30 mm apart (BYU) or one carriage (X-LSM); see roll_scatter()"),
    ("arm", "arm and hopper compliance x the scatter of the powder's push on the blade (+-0.05-0.1 N)",
     (round(ARM_BYU[0] * DRAG_SCATTER[0], 2), round(ARM_BYU[1] * DRAG_SCATTER[1], 2)),
     (round(ARM_ZAB[0] * DRAG_SCATTER[0], 2), round(ARM_ZAB[1] * DRAG_SCATTER[1], 2)),
     "model: at the blade, %.1f-%.1f µm/N for the BYU arm and its seat (fe/arm_fe.py: CalculiX by the bed-recoater "
     "FE's method, plus the seat's contacts by Hertz; out/arm_fe.md) and 11.0-16.8 µm/N for the hopper on the X-LSM's "
     "upright with the carriage rigid (this PR's requirements.csv R6, bed-recoater FE), x the DEM force's scatter "
     "(estimate)" % ARM_BYU),
    ("vib", "vibration during the strike-off (motor ripple; the hopper's vibrator is braked before the plate)", (0.1, 0.3),
     (0.1, 0.3), "estimate; config.py: the vibrator is off by the time the cord reaches the plate"),
    ("therm", "thermal drift between two strokes (box air steady to 0.1 K a minute)", (0.02, 0.05), (0.02, 0.05),
     "model: the BYU and X-LSM stacks' µm/K (the Thermal note below; thermal()) x 0.01-0.02 K between strokes"),
]


def tang(L_um: float) -> float:
    """Tang et al.'s lack-of-fusion sum (h/W)^2 + (L/D)^2; fails above 1 (process/README.md uses it)."""
    return (HATCH / POOL_W) ** 2 + (L_um / POOL_D) ** 2


def l_at_tang_one() -> float:
    return POOL_D * math.sqrt(1.0 - (HATCH / POOL_W) ** 2)


def worst_layer(sig_h: float, sig_p: float, n: int = N_LAYERS, seeds: int = 400) -> tuple[float, float]:
    """Monte Carlo: RMS and the mean worst |layer error| over an n-layer build (independent Gaussian strokes)."""
    rng = np.random.default_rng(1)
    h = rng.normal(0.0, sig_h, (seeds, n + 1))
    p = rng.normal(0.0, sig_p, (seeds, n))
    e = (h[:, 1:] - h[:, :-1]) + p
    return float(np.sqrt((e ** 2).mean())), float(np.abs(e).max(axis=1).mean())


def roll_scatter():
    """The carriage's roll under the cantilevered hopper and its scatter at the blade (model)."""
    m_kg, lever_mm = 0.52, 117.0          # hopper with 164 g of powder + arm (estimate); carriage to blade line (CAD)
    M = m_kg * 9.81 * lever_mm / 1000.0   # N·m about x
    out = {}
    # BYU: two MGN12H 30 mm apart (one rail above the other, RAIL_Z -30 and 0 in the CAD): the moment is a couple of
    # forces on the blocks
    k_block = 60.0e6                      # N/m, one MGN12H, light preload, in the load direction (estimate)
    d = 0.030
    F = M / d
    theta = 2 * (F / k_block) / d         # rad
    out["byu"] = dict(M=M, F=F, sag=theta * lever_mm * 1000, scatter=0.15 * theta * lever_mm * 1000)
    # X-LSM: one carriage on its own guide; roll stiffness not published; take 20-60 µrad per N·m (estimate)
    for k, rad_per_nm in (("zaber_lo", 20e-6), ("zaber_hi", 60e-6)):
        th = rad_per_nm * M
        out[k] = dict(M=M, sag=th * lever_mm * 1000, scatter=0.15 * th * lever_mm * 1000)
    return out


def thermal():
    """Blade height against the deck, per K of box air (model, linear expansion of the vertical stack)."""
    a_al, a_ss, a_416, a_rail = 23.6e-6, 17.3e-6, 9.9e-6, 11.8e-6   # 6061, 304, 416, rail steel (published)
    # BYU: deck to the rails' mid-height (32 mm of the 416 rail plate MK-41), the carriage up to the foot (45 mm: the
    # MGN12H block's 10 mm of steel or none of it, the rest 6061), the riser to the arm (73 mm), then down the 304
    # hopper (95 mm, T3) to the blade; low and high
    byu = tuple(32 * a_416 + blk * a_rail + (45 - blk + 73) * a_al - 95 * a_ss for blk in (10.0, 0.0))
    # X-LSM: its 21 mm body (aluminum, estimate), the MK-28 upright from z -25.7 to 95 (121 mm 6061), down the hopper
    zab = 21 * a_al + 121 * a_al - 95 * a_ss
    return tuple(v * 1e3 for v in byu), zab * 1e3   # µm/K: (BYU low, high), X-LSM


# Stiffness along x at the blade's middle, FE with the seat or the upright's foot held rigid (lower bounds on the
# compliance, so the forces below are upper bounds): the BYU arms (out/arm_fe_t3.json, out/arm_fe_d40.json, load_x)
# and the base's upright on the Zaber (pareto/bed-recoater/sim/fea/out/blade_t3.json, blade_d40.json, load_x).
ARM_X_UM_PER_N = {"T3": 11.48, "Ø40": 3.38}
UPRIGHT_X_UM_PER_N = {"T3": 18.99, "Ø40": 6.41}
SPREAD_V, RETURN_V, ZABER_TOP_V = 0.040, 0.104, 0.026   # m/s: config.py spread_speed, return_speed; the X-LSM150A's top
ACCEL = 1.0                                             # m/s2 (bench_stroke.py, 1000 mm/s2)
T3_RETURN_MM = 140.5                                    # the T3 parks, right to left (config.py PARKS)
CORNER_SS_50N = {"T3": 142.7, "Ø40": 168.1}             # MPa, the 304 hopper corner's peak at a 50 N hit (out/arm_fe.md)
SS_YIELD = 205.0                                        # MPa, 304 annealed, minimum


def crash():
    """Peak force on a hard hit at the blade, F = v sqrt(m_eff k): the moving mass on the arm's spring along x, model.

    A rigid obstacle, no damping, and the silicone cord (which a low curl meets first) left out, so upper bounds.
    Rows: (stage, lead mm, m_eff kg, spread m/s, F T3, F Ø40, return m/s, F T3, F Ø40)."""
    two_pi = 2 * math.pi

    def hit(v, m, comp):
        return [v * math.sqrt(m / (comp[b] * 1e-6)) for b in ("T3", "Ø40")]

    rows = []
    # BYU, the seat jammed: closed-loop NEMA 17 rotor 68 g·cm2 (estimate), the screw (steel), couplings and seal shaft
    j_rot, j_scr, j_cpl = 68e-7, math.pi * 7850 * 0.30 * 0.016 ** 4 / 32, 2.0e-6
    for lead, nm in ((0.010, "BYU, SFU1610, 10 mm lead, seat jammed"), (0.004, "BYU, SFU1204, 4 mm lead, seat jammed")):
        j = j_rot + (j_scr * (0.012 / 0.016) ** 4 if lead == 0.004 else j_scr) + j_cpl
        m = j * (two_pi / lead) ** 2 + 1.3              # + carriage, bracket and hopper (estimate)
        rows.append((nm, lead * 1000, m, SPREAD_V, *hit(SPREAD_V, m, ARM_X_UM_PER_N),
                     RETURN_V, *hit(RETURN_V, m, ARM_X_UM_PER_N)))
    # BYU with the magnetic kinematic breakaway: only the hopper and arm (0.5 kg) hit before the seat lets go
    rows.append(("BYU with the breakaway (hopper and arm only)", 10.0, 0.5, SPREAD_V, *hit(SPREAD_V, 0.5, ARM_X_UM_PER_N),
                 RETURN_V, *hit(RETURN_V, 0.5, ARM_X_UM_PER_N)))
    # used X-LSM150A: 0.6096 mm lead, its own small stepper 2-9 g·cm2 (estimate; Zaber doesn't publish it); the base's
    # upright; both strokes at its top speed
    for j, tag in ((2e-7, "low"), (9e-7, "high")):
        m = j * (two_pi / 0.0006096) ** 2 + 0.8
        f = hit(ZABER_TOP_V, m, UPRIGHT_X_UM_PER_N)
        rows.append((f"used X-LSM150A ({tag} rotor estimate), the base's upright", 0.6096, m, ZABER_TOP_V, *f,
                     ZABER_TOP_V, *f))
    return rows


def return_time(v):
    """Seconds for the T3 return, park to park, at speed v (m/s) with ACCEL (trapezoid)."""
    return T3_RETURN_MM / 1000 / v + v / ACCEL


def main():
    OUT.mkdir(exist_ok=True)
    L1 = l_at_tang_one()
    tang30, tang40 = tang(30.0), tang(40.0)
    rs = roll_scatter()
    t_byu, t_zab = thermal()
    cr = crash()
    lines = []
    w = lines.append
    w("# BYU-built recoater: requirements from the design")
    w("")
    w("Written by [`../requirements.py`](../requirements.py). Every number is labeled: published (with its source),")
    w("model, or estimate. Frame and parks as `control/ftctl/config.py` and `cad/ft_model.py` on the base branch.")
    w("")
    w("## 1. Blade height from stroke to stroke (the tight one)")
    w("")
    w(f"- A layer's powder thickness is t_n = s + (h_n - h_(n-1)), with s = {S_UM:.0f} µm the piston's step and h_n the")
    w("  blade's height on stroke n. A fixed bow along the travel is in both strokes and cancels from the second layer")
    w("  on. A stroke-to-stroke scatter doesn't add up over a build, but enters every layer twice.")
    w(f"- **Process margin (model):** for the AlSi10Mg starting set (255 W, 1.25 m/s, 0.10 mm hatch) the Eagar-Tsai pool")
    w(f"  is {POOL_W:.0f} µm wide and {POOL_D:.0f} µm deep at a 200 °C plate (`process/README.md`). Tang's lack-of-fusion sum is")
    w(f"  {tang30:.2f} at 30 µm, {tang40:.2f} for a 40 µm layer, and reaches 1 only at a {L1:.0f} µm layer, {L1 - S_UM:.0f} µm over")
    w("  the nominal. A blade that comes down 5 µm low on one stroke and 5 µm high on the next makes one 40 µm layer:")
    w("  it uses about a quarter of that margin.")
    w(f"- **The powder is coarser than that (model):** the DEM's spread layers have a roughness Sa of {SA_LAYER[0]:.0f}-"
      f"{SA_LAYER[1]:.0f} µm,")
    w(f"  and the lots' D50 is {D50[0]:.0f}-{D50[1]:.0f} µm. ±5 µm of blade height sits inside the powder's own texture.")
    w("")
    w("**Target: each stroke within ±5 µm of the mean at every point over the plate, and sigma <= 1.5 µm (goal ±3 µm),")
    w("measured on the bench with the hopper on (test T1).**")
    w("")
    w("What that gives over a 20 mm build (667 layers), with the BYU piston's step error (Monte Carlo, model):")
    w("")
    w("| blade sigma_h (µm) | piston sigma_p (µm) | layer RMS (µm) | worst layer, mean of 400 builds (µm) | worst as % of 30 µm |")
    w("|---:|---:|---:|---:|---:|")
    budget_rows = []
    for sh in (0.5, 1.0, 1.5, 2.0, 2.5):
        for sp in (SIG_P, SIG_P_NOSPRING):
            rms, worst = worst_layer(sh, sp)
            budget_rows.append((sh, sp, rms, worst))
            w(f"| {sh:.1f} | {sp:.2f} | {rms:.2f} | {worst:.1f} | {100 * worst / S_UM:.0f} % |")
    w("")
    w("- At sigma_h = 1.5 µm the layer RMS is about 2.2 µm (7 % of a layer) and the worst layer of a build is about")
    w("  8 µm, inside the process margin above.")
    w("- **Why 1.5 µm on the bench and not looser:** the bench test runs clean, so it sees the stage's share only. In FT-1")
    arm_b = (ARM_BYU[0] * DRAG_SCATTER[0], ARM_BYU[1] * DRAG_SCATTER[1])
    w(f"  the arm adds its own 0.55-1.7 µm on the X-LSM and {arm_b[0]:.1f}-{arm_b[1]:.1f} µm on the BYU stage (the scatter "
      "of the powder's push,")
    w(f"  next table), which brings sigma_h to about 1.6-2.3 µm (1.6-{math.hypot(1.5, arm_b[1]):.1f} µm on the BYU stage) "
      "and the layer RMS to about")
    w("  2.4-3.3 µm: right at this PR's 10 %-of-a-layer mark for the piston (P2). A looser bench mark would spend that")
    w("  margin before the powder arrives.")
    w("- **Straightness is a separate, loose number.** The first powder layer copies the bow; after that it cancels. Keep")
    w("  it within one layer, 30 µm over the T3 plate's 112 mm, or level the plate to the travel when the plate is touched")
    w("  off, and spread three to five powder-only layers before the first exposure. It's recorded in T1, not gated.")
    w("")
    w("### Where the scatter comes from (one sigma, µm)")
    w("")
    w("| source | BYU module | used X-LSM150A | basis |")
    w("|---|---:|---:|---|")
    tot = {"byu": [0.0, 0.0], "zab": [0.0, 0.0]}
    for key, what, b, z, basis in CONTRIB:
        w(f"| {what} | {b[0]:.2f}-{b[1]:.2f} | {z[0]:.2f}-{z[1]:.2f} | {basis} |")
        for i in (0, 1):
            tot["byu"][i] += b[i] ** 2
            tot["zab"][i] += z[i] ** 2
    w(f"| **root sum of squares** | **{math.sqrt(tot['byu'][0]):.1f}-{math.sqrt(tot['byu'][1]):.1f}** | "
      f"**{math.sqrt(tot['zab'][0]):.1f}-{math.sqrt(tot['zab'][1]):.1f}** | |")
    bench = {k: [math.sqrt(sum(c[j][i] ** 2 for c in CONTRIB if c[0] != "arm")) for i in (0, 1)]
             for k, j in (("byu", 2), ("zab", 3))}
    w(f"| root sum of squares without the arm (the clean bench, T1) | {bench['byu'][0]:.1f}-{bench['byu'][1]:.1f} | "
      f"{bench['zab'][0]:.1f}-{bench['zab'][1]:.1f} | no powder, so no drag on the blade |")
    w("")
    w("- Both stages carry the same hopper, but not the same arm, and the arm's share (the scatter of the powder's push")
    w("  times the arm's compliance at the blade) is as large as the guide's. On the X-LSM the hopper hangs from a 121 mm")
    w("  upright: 11.0-16.8 µm/N with the carriage taken rigid (bed-recoater FE). The BYU arm is shorter (a 60 mm riser")
    w(f"  on the T3, none on the Ø40) and sits on the kinematic seat: CalculiX by the same method gives {ARM_BYU[0]:.1f}-"
      f"{ARM_BYU[1]:.1f} µm/N")
    w("  with the seat's six ball-on-pin contacts added by Hertz (about 3 µm/N of it; `out/arm_fe.md`, model). The bench")
    w("  test runs clean, without powder, so it measures the stage's share; the arm's share shows up in FT-1's first")
    w("  layers. T1b in `tests/README.md` measures the stiffness at the blade on both stages.")
    w("- **Not counted: the BYU seat's re-seat after each dose.** The hopper's vibration motor will open the seat at")
    w("  every dose (19-36 N turning at 133-183 Hz against 2.4-3.6 N held at the motor; `out/seat_statics.md`, model).")
    w("  The vibrator stops before the plate, so the seat has the move out to settle, but its re-seat scatter then joins")
    w("  every stroke's. No model gives it; T1b's dosing run (T1 at point C with a dose before each stroke) measures it.")
    b = rs["byu"]
    w(f"- **Roll (model):** the hopper's {b['M']:.2f} N·m roll moment on two blocks 30 mm apart is a couple of "
      f"{b['F']:.0f} N, which")
    w(f"  seats both blocks the same way every stroke. The blade sags {b['sag']:.1f} µm (constant) and scatters about "
      f"{b['scatter']:.2f} µm.")
    w(f"  One X-LSM carriage, at 20-60 µrad per N·m (estimate), sags {rs['zaber_lo']['sag']:.0f}-{rs['zaber_hi']['sag']:.0f} µm "
      f"and scatters {rs['zaber_lo']['scatter']:.1f}-{rs['zaber_hi']['scatter']:.1f} µm.")
    w(f"- **Thermal (model):** the blade moves {t_byu[0]:.1f}-{t_byu[1]:.1f} µm/K (BYU stack, with its 416 rail plate) and "
      f"{t_zab:.1f} µm/K")
    w("  (X-LSM stack) against the deck as the box air warms. That is drift, not scatter: start the build once the box")
    w("  air has settled (ftctl's preheat), as for any stage.")
    w("")
    w("## 2. Travel, speed and position")
    w("")
    w("- **Travel:** the T3 parks are at x -64.0 and +76.5 (140.5 mm, `config.py PARKS`), the Ø40's at -31.1 and +35.5")
    w("  (66.6 mm). Keep the Zaber's 152.4 mm (carriage center -69.95 to +82.45), so ftctl's offset of 69.95 mm and the")
    w("  parks stay as they are, with home and over-travel switches just outside it.")
    w("- **Speed:** 40 mm/s steady over the plate, the powder studies' speed (`config.py spread_speed`); the cord reaches")
    w("  the T3 plate 25 mm after the left park, and at 1000 mm/s2 the stage is at speed in 0.8 mm. Return 40 mm/s on")
    w("  the BYU stage, not ftctl's 104, so a hit on the fresh layer stays inside the crash limit (§3).")
    w("  The used X-LSM150A tops out at 26 mm/s (Zaber's page, this PR's round 3).")
    w("- **Velocity ripple:** within ±5 % over the plate (estimate; a closed-loop stepper on a 10 mm lead runs 4 rev/s")
    w("  while spreading, far from the low-speed resonance of a NEMA 17).")
    w("- **Stopping:** ±0.5 mm at the parks (`requirements.csv` R7; the T3's blade goes 1.5 mm into the overflow slot).")
    w("  The motor's 1000-line encoder reads 2.5 µm a count on a 10 mm lead, and a C7 screw is ±50 µm per 300 mm, so a")
    w("  millimeter is easy. An inductive home repeats to about 0.05 mm (estimate).")
    w("- **Clear of the scan field:** the hopper parks where the Zaber's did, so `ft_checks`' beam checks stand. The new")
    w("  carriage bracket stays behind the hopper (y > 37), and the beam's cone narrows toward the lens axis at y -30")
    w("  as it rises.")
    w("- **Both beds:** the same travel serves the Ø40 and the T3. Each bed's hopper (MK-08 for the Ø40, MK-28 for the T3) "
      "keeps its own arm (MK-47, MK-46), and both arms drop onto the same kinematic seat on the carriage.")
    w("")
    w("## 3. Loads")
    w("")
    w("- **Spreading:** about 1.9 N (0.4 N of DEM powder drag, 0.5 kg at 1 m/s2, about 1 N of friction; this PR's R3).")
    w("  A closed-loop NEMA 17 on a 10 mm lead gives about 200 N at stall (estimate), 100 times what's needed.")
    w("- **Crash limit: 20 N at the blade.** The 5 N cap in this PR's option A protected the Thorlabs stage's carriage")
    w("  (0.7 N·m). The now plan's piston is the BYU-built screw stage: 0.123 N·m per N of side push (piston_fe.py),")
    w("  so 20 N is 2.46 N·m on blocks rated 36.26 N·m each (`pareto/byu-built/checks.md`, a factor of 14.7).")
    w("  20 N is also the thrust the bed-recoater run asked of the Zaber.")
    w("- **A motor current can't hold that limit on a ball screw (model).** In a hard crash the stored momentum hits")
    w("  before the current matters: F = v sqrt(m_eff k), with the motor's and screw's inertia reflected through the lead")
    w("  and k the stiffness along x at the blade (FE with the seat held rigid: the BYU arms %.1f µm/N on the T3 and %.1f"
      % (ARM_X_UM_PER_N["T3"], ARM_X_UM_PER_N["Ø40"]))
    w("  on the Ø40; the base's upright on the Zaber %.1f and %.1f). These are upper bounds: a rigid obstacle, no damping,"
      % (UPRIGHT_X_UM_PER_N["T3"], UPRIGHT_X_UM_PER_N["Ø40"]))
    w("  and the silicone cord, which a low curl meets first, left out. **The return is the stroke to size for:** it is")
    w("  the faster one, and it passes over the freshly scanned layer before the plate steps down (`supervisor.py`), so")
    w("  a curl from that layer meets the blade there first.")
    w("")
    w("| stage | lead (mm) | effective mass (kg) | spread (mm/s) | T3 arm (N) | Ø40 arm (N) | return (mm/s) | T3 arm (N) | Ø40 arm (N) |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for nm, lead, m, vs, fs3, fs4, vr, fr3, fr4 in cr:
        w(f"| {nm} | {lead:g} | {m:.1f} | {vs * 1000:.0f} | {fs3:.0f} | {fs4:.0f} | {vr * 1000:.0f} | {fr3:.0f} | {fr4:.0f} |")
    w("")
    brk = next(r for r in cr if r[0].startswith("BYU with the breakaway"))
    jam = cr[0]
    zl, zh = cr[-2], cr[-1]
    t104, t40, t26 = return_time(RETURN_V), return_time(SPREAD_V), return_time(ZABER_TOP_V)
    w("- So the BYU design caps a crash mechanically: the arm sits on the carriage bracket through a **magnetic kinematic")
    w("  mount** (three balls in V-grooves, two NdFeB magnets) that lets go at about 2.5-4 N along x at the blade")
    w("  (`out/seat_statics.md`, model: the blade is 91.5 mm in front of an 11 mm seat, so the twist sets the release).")
    w("  Nothing here models whether it drops back to the same height; T1b measures it. Nothing detects a release")
    w("  either: once the arm lets go the motor feels no load, so the CL42T's position-error alarm doesn't trip, and the")
    w("  build would go on without a blade until someone sees it (a sensor at the seat would catch it; none is drawn).")
    w("  The same mount makes hopper swaps quick. While spreading, the seat still holds 1.9 N more at the blade, about")
    w("  5 times the powder's drag (frictionless, model).")
    w(f"- **Even with the breakaway, the hopper and arm alone** peak at {brk[4]:.0f}-{brk[5]:.0f} N on the spread but"
      f" {brk[7]:.0f}-{brk[8]:.0f} N on a")
    w("  return at 104 mm/s (T3 and Ø40 arms, the table). **So on the BYU stage the return runs at 40 mm/s too** (ftctl's")
    w(f"  `return_speed`, a setting): the T3 return then takes {t40:.1f} s, not {t104:.1f} s, about {t40 - t104:.1f} s more a layer"
      f" and still {t26 - t40:.1f} s")
    w(f"  less than the used X-LSM150A's {t26:.1f} s at its 26 mm/s top (model, 1000 mm/s2). That keeps both strokes inside 20 N.")
    w(f"- The used X-LSM150A's fine lead makes its effective mass larger still: {zl[4]:.0f}-{zh[4]:.0f} N on the T3 and"
      f" {zl[5]:.0f}-{zh[5]:.0f} N on the Ø40,")
    w("  both strokes at its 26 mm/s top, with no breakaway on the base's upright. Its run current alone doesn't cap a")
    w("  hard crash either (model, with its rotor inertia estimated).")
    y3, y4 = (50.0 * SS_YIELD / CORNER_SS_50N[b] for b in ("T3", "Ø40"))
    w("- **A 50 N hit** (the desktop-LPBF recoater's FE case) with the seat jammed: on the T3 arm's 16 x 8 mm bar, about")
    w("  18 MPa in torsion and up to 15 MPa in bending, about 35 MPa combined, against 6061-T6's 276 MPa yield (a factor")
    w("  of about 8), and about 5 N·m on the MGN12H blocks (hand calc, `README.md`, Checks). CalculiX on the arm and")
    w("  hopper with the seat held rigid agrees away from the joints (99.9th percentile 36-45 MPa in the 6061); the")
    w("  peaks are at the sharp corner where the arm meets the hopper's end wall, 78-123 MPa in the 6061 and 143-168 MPa")
    w("  in the 304 sheet, against its 205 MPa (annealed, minimum). Nothing yields at 50 N; the hopper, the same on both")
    w("  stages, is the closest (`out/arm_fe.md`, model).")
    w(f"- **A jammed seat (or T1b's bolted-arm fallback) hits harder:** {jam[4]:.0f}-{jam[5]:.0f} N at 40 mm/s and"
      f" {jam[7]:.0f}-{jam[8]:.0f} N at 104 mm/s")
    w(f"  (the table). Scaled linearly, the 304 corner's peak reaches its yield at about {y3:.0f} N on the T3 arm and {y4:.0f} N")
    w(f"  on the Ø40's, so a jammed hit at 104 mm/s would yield it locally on either arm, and so would one at 40 mm/s on")
    w(f"  the Ø40 ({jam[5]:.0f} N, about {(jam[5] / y4 - 1) * 100:.0f} % past its {y4:.0f} N).")
    w("  That peak sits at a sharp corner in a linear model, so it is mesh-sensitive and a small plastic zone, not a")
    w("  failure; a fillet or the real riveted joint would ease it. One more reason to keep the breakaway and the slower")
    w("  return.")
    w("")
    (OUT / "requirements.md").write_text("\n".join(lines) + "\n")

    rows = [
        ("R1", "Blade height, stroke to stroke", "every stroke within ±5 µm of the mean at each point; sigma <= 1.5 µm; goal ±3 µm",
         "precision", "t_n = s + (h_n - h_(n-1)); Tang's sum %.2f at 30 µm, %.2f at 40 µm, 1.0 at %.0f µm; DEM Sa 18-34 µm; Monte Carlo: worst layer about 8 µm at 1.5 µm" % (tang30, tang40, L1),
         "requirements.py; process/README.md; powder-spreading.md; out/loop_sim.md", "model + estimate"),
        ("R2", "Straightness of the blade's path", "<= 30 µm over the T3 plate (recorded, not gated)", "accuracy (loose)",
         "cancels after the first layer; keeps the first powder layer within one layer", "this PR's requirements.csv R4", "estimate"),
        ("R3", "Thermal drift of the blade", "start after the box air settles; about %.1f-%.1f µm/K (BYU), %.1f µm/K (X-LSM)"
         % (t_byu[0], t_byu[1], t_zab), "drift",
         "linear expansion of the vertical stack", "requirements.py thermal()", "model"),
        ("R4", "Travel", "152.4 mm, carriage center -69.95 to +82.45 (the Zaber's)", "capability",
         "T3 parks -64.0 / +76.5; Ø40 -31.1 / +35.5; ftctl offset 69.95 kept", "config.py PARKS, recoater_offset_mm", "design"),
        ("R5", "Spread speed", ">= 40 mm/s steady over the plate, ripple within ±5 %", "capability",
         "the powder studies' speed; the used X-LSM150A tops out at 26 mm/s", "config.py spread_speed", "design + estimate"),
        ("R6", "Return speed", "40 mm/s on the BYU stage (ftctl's 104 mm/s would break R10 on a hit); the used X-LSM150A's top is 26 mm/s",
         "capability", "the return passes the fresh layer before the plate steps; at 40 mm/s the T3 return takes about 2.1 s more a layer",
         "config.py return_speed; supervisor.py; requirements.py crash()", "design + model"),
        ("R7", "Stopping at the parks", "±0.5 mm (T3 ±0.1 mm preferred)", "accuracy (loose)",
         "dose position, overflow, the beam's keep-out", "this PR's requirements.csv R7", "estimate"),
        ("R8", "Parking clear of the scan field", "hopper parks as drawn; bracket behind the hopper (y > 37)", "fit",
         "ft_checks beam checks", "cad/ft_model.py", "CAD"),
        ("R9", "Spreading force", "about 1.9 N; drive >= 10x", "capability", "DEM drag 0.4 N + 0.5 kg at 1 m/s2 + 1 N friction",
         "this PR's requirements.csv R3", "model + estimate"),
        ("R10", "Crash limit at the blade", "<= 20 N, by a magnetic kinematic breakaway at about 2.5-4 N along x, not by motor current, with the return at 40 mm/s",
         "capability", "BYU piston: 0.123 N·m per N on blocks rated 36.26 N·m; F = v sqrt(m_eff k) on a hard hit, upper bound: 8-15 N at 40 mm/s, 22-40 N at 104 mm/s",
         "pareto/byu-built/checks.md; requirements.py crash(); fe/seat_statics.py", "model + estimate"),
        ("R11", "A 50 N hit", "no yield in the upright, arm or carriage", "capability", "the desktop-LPBF recoater's FE case",
         "desktop-lpbf/analysis/out/fea/fea.md case 4; fe/arm_fe.py (the BYU arm, seat jammed)", "model"),
        ("R12", "Box environment", "35-39 C with the fan, 71 C without; argon at +5-20 mbar; AlSi10Mg fines", "environment",
         "Sterling's argon and powder rules", "analysis/out/fea/thermal.md; argon-review.md", "model"),
    ]
    with (HERE / "requirements.csv").open("w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["id", "requirement", "target", "kind", "basis", "source", "label"])
        cw.writerows(rows)
    print(f"wrote {OUT / 'requirements.md'} and {HERE / 'requirements.csv'}")


if __name__ == "__main__":
    main()
