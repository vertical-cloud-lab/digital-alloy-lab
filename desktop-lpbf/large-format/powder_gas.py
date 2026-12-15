"""Powder, inline-check and gas arithmetic for the large-format concept (issue 441).

1. Powder in the machine: a full bed against local dosing inside thin printed containment walls, for the
   part archetypes of timing_model.py.
2. Local doser: how many of the lab's line tubes a moving leveler needs, per alloy and speed.
3. Packing from weighing plus profilometry: what accuracy the section-by-section packing estimate has.
4. Inline check: line rate, data rate and look-ahead for a bridge-wide profilometer.
5. Gas: a sealed chamber, an open traveling shroud, and an enclosure with per-head recirculating shrouds,
   scaled from PR 397's CFD and issue 426's argon numbers.

    python desktop-lpbf/large-format/powder_gas.py      -> out/powder_gas/powder_gas.md (+ .json)
Values carry their source in SRC below, or the word estimate.
"""

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "powder_gas"

import sys  # noqa: E402

sys.path.insert(0, str(HERE))
from timing_model import Part, read_kv  # noqa: E402

V, S = read_kv(HERE / "timing_inputs.csv")

SRC = {
    "tube_g_s": "../doser-line.md section 1.5 (line tube, 2 starts, 120 rpm)",
    "dose_weigh": "../doser-line.md: the tube is weighed before and after each line, ~1 % per layer (estimate there)",
    "slot_flow": "PR 397 (../pareto/gas-cfd/README.md): a 128 x 5 mm slot at 100 L/min holds 2.5 m/s 3 mm up over the T3 plate",
    "argon_price": "issue 426 (../fast-track/analysis/argon/README.md): $16 / std m^3 industrial, $24 UHP; sourced range $10-30",
    "loop": "issue 426 option K: a recirculating loop with a gas-tight blower and dryer, 1.1-1.7 std m^3 a build against 15 once-through",
}

# ------------------------------------------------------------------ 1. powder inventory
WALL_T = 1.5  # mm, printed containment wall (estimate)
GAP = 15.0  # mm of loose powder between the part and the containment wall, each side (estimate)
MARGIN_BED = 50.0  # mm, full-bed margin around the part (estimate)


def footprint_band_area(part, z):
    """Area that must hold powder at height z with local dosing: the part's layer grown by GAP, plus the walls."""
    if part.kind in ("ring", "nozzle"):
        ro, ri = part.radii(z)
        ro2, ri2 = ro + GAP + WALL_T, max(0.0, ri - GAP - WALL_T)
        return math.pi * (ro2**2 - ri2**2), 2 * math.pi * (ro2 + ri2) * WALL_T
    # lattices and blocks fill their box: local dosing only trims the margins
    a = (part.bx + 2 * (GAP + WALL_T)) * (part.by + 2 * (GAP + WALL_T))
    return a, 2 * (part.bx + part.by + 4 * GAP) * WALL_T


def inventory(kind, D, mat):
    part = Part(kind, D)
    rho = V[f"{mat}.rho"] * 1e-3  # g/mm^3
    phi = V["packing"]
    bed = (part.bx + 2 * MARGIN_BED) * (part.by + 2 * MARGIN_BED) * part.h
    full_kg = bed * phi * rho / 1e3
    zs = np.linspace(0, part.h, 201)
    band = [footprint_band_area(part, z) for z in zs]
    area = np.array([b[0] for b in band])
    wall = np.array([b[1] for b in band])
    vol = float(np.trapezoid(area, zs))
    wall_vol = float(np.trapezoid(wall, zs))
    solid = part.solid_volume_mm3()
    local_kg = (vol - solid - wall_vol) * phi * rho / 1e3
    return {"part": kind, "D_mm": D, "material": mat, "full_bed_kg": round(full_kg), "local_kg": round(local_kg),
            "ratio": round(full_kg / max(local_kg, 1e-9), 1), "part_kg": round(solid * rho / 1e3, 1),
            "wall_kg": round(wall_vol * rho / 1e3, 1)}


# ------------------------------------------------------------------ 2. doser tubes
def tubes_per_m(mat, t_mm, v_mm_s, fused=0.1):
    rho = V[f"{mat}.rho"] * 1e-3
    mpa = rho * t_mm * (fused + V["packing"] * (1 - fused)) * V["dose_factor"]  # g/mm^2
    need_g_s_per_m = mpa * 1000 * v_mm_s
    return need_g_s_per_m / V["tube_g_s"], need_g_s_per_m


# ------------------------------------------------------------------ 3. packing from mass and height
def packing_accuracy(mat, t_mm, mass_err=0.01, height_err_um=3.0, phi=0.55):
    """A section's packing is (laid mass) / (rho x area x powder height). The powder height over a part
    settles at t/phi; over loose powder at t."""
    for label, h in (("over the part (t/phi)", t_mm / phi), ("over loose powder (t)", t_mm)):
        rel = math.hypot(mass_err, height_err_um * 1e-3 / h)
        yield label, h * 1e3, rel, rel * phi


# ------------------------------------------------------------------ 4. inline profilometer
def profilometer(width_mm=1200, v_mm_s=100, pitch_um=50, x_res_um=50, fov_mm=240, decide_s=0.5):
    line_hz = v_mm_s / (pitch_um * 1e-3)
    n_sensors = math.ceil(width_mm / (0.9 * fov_mm))
    pts = width_mm / (x_res_um * 1e-3)
    return {"line_rate_hz": line_hz, "sensors": n_sensors, "points_per_s": pts * line_hz,
            "look_ahead_mm": v_mm_s * decide_s}


# ------------------------------------------------------------------ 5. gas
def gas():
    q_per_mm = 100.0 / 128.0  # L/min per mm of slot width at 2.5 m/s, 3 mm up (PR 397), over ~0.13 m of bed
    out = {}
    # a field 400 mm along the flow needs a thicker jet to hold 2.5 m/s that far; wall-jet decay u ~ x^-1/2
    # means flow per width grows ~ sqrt(400/128) for the same exit slot shape (estimate)
    q_head = q_per_mm * 400 * math.sqrt(400 / 128)
    out["per_head_cross_flow_L_min"] = q_head
    price = 16.0
    # open traveling shroud: the cross-flow once-through, plus skirt leakage: gap 3 mm, perimeter 1.8 m, 0.5 m/s out
    leak = 1.8 * 0.003 * 0.5 * 1000 * 60  # L/min
    out["open_shroud_once_through_per_head_m3_h"] = (q_head + leak) * 60 / 1000
    out["open_shroud_8_heads_usd_h"] = 8 * out["open_shroud_once_through_per_head_m3_h"] * price
    # recirculating shroud inside a light enclosure: loss = skirt leakage into the enclosure is not lost;
    # the enclosure loses ~2 L/min per m^2 of seam-heavy wall (estimate from issue 426's 2 L/min exhaust for FT-1's box, scaled)
    encl_area = 2 * (4 * 2 + 4 * 1.8 + 2 * 1.8)  # m^2 for a 4 x 2 x 1.8 m modular enclosure
    out["enclosure_volume_m3"] = 4 * 2 * 1.8
    out["enclosure_purge_m3"] = 4 * 2 * 1.8 * 3  # three volume changes with a low diffuser, high vent (estimate; PR 294 CFD showed better than mixing)
    out["enclosure_leak_m3_h"] = encl_area * 2.0 * 60 / 1000
    out["enclosure_100h_build_m3"] = out["enclosure_purge_m3"] + 100 * out["enclosure_leak_m3_h"]
    out["enclosure_100h_build_usd"] = out["enclosure_100h_build_m3"] * price
    # local O2 under a recirculating shroud: clean make-up Q_s at 5 ppm, entrainment from the enclosure
    for c_enc in (100, 1000, 5000):
        for frac in (0.1, 0.3):
            out[f"local_o2_ppm_enc{c_enc}_entrain{int(frac*100)}"] = (frac * c_enc + 1.0 * 5) / (1 + frac)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"inventory": [], "tubes": [], "packing": [], "profilometer": profilometer(), "gas": gas(), "sources": SRC}
    for kind in ("ring", "nozzle", "truss", "block"):
        for D in (1000, 2000):
            for mat in ("al", "ti", "in"):
                res["inventory"].append(inventory(kind, D, mat))
    for mat in ("al", "ti", "in"):
        for v in (25, 50, 100):
            n, g = tubes_per_m(mat, V[f"{mat}.t1k"], v)
            res["tubes"].append({"material": mat, "t_um": V[f"{mat}.t1k"] * 1e3, "v_mm_s": v,
                                 "g_s_per_m": round(g, 2), "tubes_per_m": round(n, 1),
                                 "tube_pitch_mm": round(1000 / n, 1)})
    for mat in ("in",):
        for label, h_um, rel, abs_phi in packing_accuracy(mat, 0.08):
            res["packing"].append({"where": label, "powder_height_um": round(h_um), "rel_err": round(rel, 3),
                                   "packing_err_abs": round(abs_phi, 3)})
    json.dump(res, open(OUT / "powder_gas.json", "w"), indent=1)
    L = ["## Powder in the machine: full bed against local dosing in printed walls", "",
         f"Full bed = part box + {MARGIN_BED:.0f} mm margin, packed at {V['packing']}. Local = the part grown by {GAP:.0f} mm "
         f"each side, inside {WALL_T} mm printed walls (estimates).", "",
         "| part | size (mm) | alloy | part (kg) | powder, full bed (kg) | powder, local (kg) | ratio | walls (kg) |",
         "|---|---|---|---|---|---|---|---|"]
    for r in res["inventory"]:
        L.append(f"| {r['part']} | {r['D_mm']} | {r['material']} | {r['part_kg']} | {r['full_bed_kg']:,} | {r['local_kg']:,} | {r['ratio']} | {r['wall_kg']} |")
    L += ["", "## Doser tubes a moving leveler needs (lab line tube, 0.27 g/s each)", "",
          "| alloy | layer (um) | leveler (mm/s) | powder (g/s per m of leveler) | tubes per m | tube pitch (mm) |",
          "|---|---|---|---|---|---|"]
    for r in res["tubes"]:
        L.append(f"| {r['material']} | {r['t_um']:.0f} | {r['v_mm_s']} | {r['g_s_per_m']} | {r['tubes_per_m']} | {r['tube_pitch_mm']} |")
    L += ["", "## Packing from the weighed dose and the measured height (IN718, 80 um layer; mass 1 %, height 3 um)", "",
          "| where | powder height (um) | relative error | packing error (absolute, at 0.55) |", "|---|---|---|---|"]
    for r in res["packing"]:
        L.append(f"| {r['where']} | {r['powder_height_um']} | {r['rel_err']} | {r['packing_err_abs']} |")
    p = res["profilometer"]
    L += ["", "## Bridge-wide profilometer (1.2 m, 100 mm/s, 50 um pitch, 240 mm field per sensor, 0.5 s to decide)", "",
          f"- line rate {p['line_rate_hz']:.0f} Hz; {p['sensors']} sensors; {p['points_per_s']/1e6:.0f} M points/s in all; "
          f"look-ahead {p['look_ahead_mm']:.0f} mm between the sensor line and the galvo field", ""]
    g = res["gas"]
    L += ["## Gas", "",
          f"- cross-flow per 400 mm head, scaled from PR 397: about {g['per_head_cross_flow_L_min']:.0f} L/min (estimate)",
          f"- open traveling shroud, once-through: {g['open_shroud_once_through_per_head_m3_h']:.0f} m^3/h a head; 8 heads cost about "
          f"${g['open_shroud_8_heads_usd_h']:,.0f} an hour at $16/m^3",
          f"- enclosure {g['enclosure_volume_m3']:.0f} m^3 with recirculating shrouds: purge {g['enclosure_purge_m3']:.0f} m^3, leak "
          f"{g['enclosure_leak_m3_h']:.1f} m^3/h; a 100 h build about {g['enclosure_100h_build_m3']:.0f} m^3 (${g['enclosure_100h_build_usd']:,.0f})",
          "- O2 under a recirculating shroud fed with clean argon, by enclosure O2 and an assumed entrainment "
          "(superseded by shroud_cfd.py's CFD, README section 7.1):", ""]
    L += ["| enclosure O2 (ppm) | 10 % entrained | 30 % entrained |", "|---|---|---|"]
    for c in (100, 1000, 5000):
        L.append(f"| {c} | {g[f'local_o2_ppm_enc{c}_entrain10']:.0f} | {g[f'local_o2_ppm_enc{c}_entrain30']:.0f} |")
    L += ["", "Sources: " + "; ".join(f"{k}: {v}" for k, v in SRC.items())]
    (OUT / "powder_gas.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
