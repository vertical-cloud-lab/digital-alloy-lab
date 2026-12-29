"""FT-1 safety audit (Dec 26), check 11: how much 1070 nm light is loose inside the box, on the dump and in a build.

The Class 1 check planned with the LSO measures "every seam and window ... at full power" with the beam in the dump
(day0/safety-equipment.md, step 10). A dump absorbs nearly everything. A build does not: the powder bed scatters
about half the beam. This script compares the two, as an integrating-sphere estimate:

    wall irradiance = scattered power / (inside area x (1 - wall reflectance))

and gives what a person would get through an opening with a straight view of the bed (the camera port's bore, if it
were left open), against the eye limit of 5 mW/cm2 for 10 s or longer at 1070 nm.

    python enclosure_light.py      # prints, and writes out/enclosure_light.md
"""
from __future__ import annotations

import math
from pathlib import Path

MPE = 5.0                                   # mW/cm2, eye, 1070 nm, t >= 10 s
AEL_MW = 1.95                               # Class 1 limit through a 7 mm aperture
W, D, H = 0.4064, 0.3048, 0.2032            # the box, 16 x 12 x 8 in
A_IN = 2 * (W * D + W * H + D * H)          # m2 (the deck and blocks take some away; kept whole)


def wall(p_scatter_w: float, rho_wall: float) -> float:
    """mW/cm2 on the walls from p_scatter_w of diffuse light."""
    return p_scatter_w / (A_IN * (1.0 - rho_wall)) * 0.1


def view(p_w: float, rho_bed: float, r_m: float, off_deg: float) -> float:
    """mW/cm2 at distance r from a diffusely reflecting spot, viewed off_deg from the bed's normal."""
    return rho_bed * p_w * math.cos(math.radians(off_deg)) / (math.pi * r_m ** 2) * 0.1


def main() -> None:
    rows = []
    cases = [("beam in the dump, 400 W (target reflects under 3.5 %, plus about 1 % from the dump's lens)", 400 * 0.045),
             ("build on powder, 250 W (bed scatters 40-60 %)", 250 * 0.5),
             ("build on powder, 400 W", 400 * 0.5)]
    md = ["| Case | Light loose in the box, W | On the walls and seams, mW/cm² (wall reflectance 0.5 / 0.7) | Times the eye limit |", "|---|---:|---|---|"]
    for label, p in cases:
        lo, hi = wall(p, 0.5), wall(p, 0.7)
        md.append(f"| {label} | {p:.0f} | {lo:.0f} / {hi:.0f} | {lo / MPE:.0f} / {hi / MPE:.0f} |")
        rows.append((label, p, lo, hi))
    ratio = cases[2][1] / cases[0][1]
    md += ["", f"A build puts {cases[1][1] / cases[0][1]:.0f} to {ratio:.0f} times more loose light on the seams than the dump does.", ""]
    v = view(400, 0.5, 0.35, 36.6)
    md += ["| Straight view of the bed through an open Ø23 mm bore (the camera port's axis, 36.6° off vertical) | mW/cm² | Times the eye limit |", "|---|---:|---:|",
           f"| eye 0.35 m from the spot, 400 W, bed reflectance 0.5 | {v:.0f} | {v / MPE:.0f} |",
           f"| the same behind a filter of optical density 5 | {v * 1e-5 * 1000:.2f} µW/cm² | {v * 1e-5 / MPE:.0e} |"]
    out = Path(__file__).with_name("out")
    out.mkdir(exist_ok=True)
    (out / "enclosure_light.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\ninside area {A_IN:.3f} m2")


if __name__ == "__main__":
    main()
