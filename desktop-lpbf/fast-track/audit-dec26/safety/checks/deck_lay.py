"""How wide is the reflection off a machined deck? A simple estimate from the finish.

The feed marks are taken as a one-directional lay of pitch L, smooth along the marks, with one of two shapes:

  sine      z = a sin(2 pi x / L), Ra = 2 a / pi. Largest slope pi^2 Ra / L. A mirror facet tilted by s turns the
            reflected ray by 2 s, so the streak ends sharply at +-2 pi^2 Ra / L rad (1,131 x Ra / L degrees), and
            the light piles up at its two ends (the slope of a sine spends most of its time near the extremes).
  scallops  circular arcs meeting at cusps, as a round-nosed insert or a fly cutter leaves: z = x^2 / (2 R).
            Height h = L^2 / (8 R), Ra = 0.2566 h, largest slope 4 h / L = 15.6 Ra / L. The streak ends at
            +-31.2 Ra / L rad (1,787 x Ra / L degrees) and is evenly bright along its length.

Correction, Dec 29. The first version of this script took the sine's RMS slope and quoted "the 1/e^2 half-width of a
Gaussian of that RMS", 1,600 x Ra / L degrees. For the sine that is 1.41 times beyond the largest deflection the
surface can make, and it put the brightest part in the middle where a sine lay puts it at the ends. A cold re-read
of the audit found it. The two shapes above bracket the earlier figure; the direction (smoother is worse) and which
finishes hold are unchanged.

To compare with lid_lobe.py, whose streaks are Gaussian: each streak is laid on the lid (216.5 mm above the deck,
the CAD's height), blurred by the beam's own spot there (1/e^2 radius 2.645 mm), and its brightest point is matched
to the Gaussian streak with the same peak. That is the "equivalent" half-angle in the last columns. It is on the
safe side for the sine: its bright ends are short, and a short hot zone loses heat sideways better than the middle
of a long streak.

This is an estimate, not a measurement: real feed marks are neither shape exactly, a face mill leaves crossing
arcs (which spread the light in two directions, the safer case), fine roughness on top of the lay scatters more,
and the drawing's Ra is a ceiling, not a target. It shows which way the finish pushes lid_lobe.py's answer.

lid_lobe.py, 14 gauge lid, 360 W: a streak of +-4 deg holds at any absorptance; +-2 deg goes in 32 s at absorptance
0.80; +-1 deg in 12 to 57 s; +-0.5 deg in 9 to 81 s.
"""
import json
import math
from pathlib import Path

import numpy as np

L_LID = 216.5          # mm, deck top (z -52.7) to the lid's underside (z 163.82, the CAD)
W_LID = 2.645          # mm, the beam's 1/e^2 radius on the lid after the deck (checks/out/fullfield.md: Ø5.29)

CASES = [  # (label, Ra in um, lay pitch in mm)
    ("drawing's ceiling, fine feed: Ra 3.2, 0.2 mm marks", 3.2, 0.2),
    ("drawing's ceiling, coarse feed: Ra 3.2, 0.5 mm marks", 3.2, 0.5),
    ("ordinary fly-cut face: Ra 1.6, 0.5 mm marks", 1.6, 0.5),
    ("good fly-cut face: Ra 0.8, 0.5 mm marks", 0.8, 0.5),
    ("fine fly-cut face: Ra 0.4, 0.5 mm marks", 0.4, 0.5),
    ("wiper insert: Ra 0.4, 1.0 mm marks", 0.4, 1.0),
]


def equivalent_gaussian_deg(edge_rad, shape):
    """Half-angle of the Gaussian streak (lid_lobe.py's kind) with the same peak line brightness on the lid."""
    b = L_LID * math.tan(edge_rad)                       # streak half-length on the lid, mm
    n = 200001
    x = np.linspace(-b, b, n)
    if shape == "sine":                                  # light per unit length ~ 1 / sqrt(b^2 - x^2)
        th = np.linspace(-math.pi / 2, math.pi / 2, n)   # x = b sin(th) spreads the light evenly in th
        src = b * np.sin(th)
        wts = np.full(n, 1.0 / n)
    else:                                                # even along the streak
        src = x
        wts = np.full(n, 1.0 / n)
    grid = np.linspace(-b - 4 * W_LID, b + 4 * W_LID, 4001)
    dens = np.zeros_like(grid)
    step = max(1, n // 4000)
    for xs, wt in zip(src[::step], wts[::step] * step):  # blur by the spot: Gaussian line profile, 1/e^2 radius W_LID
        dens += wt * math.sqrt(2 / math.pi) / W_LID * np.exp(-2 * (grid - xs) ** 2 / W_LID ** 2)
    peak = float(dens.max())                             # per mm, for unit power
    ax = math.sqrt(2 / math.pi) / peak                   # 1/e^2 radius of the Gaussian streak with that peak
    return math.degrees(math.atan(math.sqrt(max(ax * ax - W_LID * W_LID, 0.0)) / L_LID))


def main():
    rows = []
    for label, ra_um, lay_mm in CASES:
        ra = ra_um * 1e-3
        edge_sine = 2 * math.pi ** 2 * ra / lay_mm       # rad
        edge_scal = 2 * 4 * (ra / 0.2566) / lay_mm       # rad
        rows.append(dict(case=label,
                         sine_edge_deg=round(math.degrees(edge_sine), 1),
                         scallop_edge_deg=round(math.degrees(edge_scal), 1),
                         sine_equiv_gauss_deg=round(equivalent_gaussian_deg(edge_sine, "sine"), 1),
                         scallop_equiv_gauss_deg=round(equivalent_gaussian_deg(edge_scal, "scallop"), 1)))
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    (out / "deck_lay.json").write_text(json.dumps(rows, indent=1))
    lines = ["| Finish | Streak's edge, sine marks, deg | Streak's edge, scalloped marks, deg | Gaussian streak with the same peak on the lid: sine marks, deg | scalloped marks, deg |",
             "|---|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['case']} | ±{r['sine_edge_deg']} | ±{r['scallop_edge_deg']} | ±{r['sine_equiv_gauss_deg']} | ±{r['scallop_equiv_gauss_deg']} |")
    lines += ["",
              "Edges: 1,131 × Ra ÷ pitch degrees (sine), 1,787 × Ra ÷ pitch degrees (scallops), Ra and pitch in the same unit.",
              "The build plates' blast (RMS slope 0.2 in every direction, issue 451) is a round lobe of about ±23° RMS, "
              "for comparison.",
              "lid_lobe.py, 14 gauge, 360 W: a Gaussian streak of ±4° holds at any absorptance; ±2° goes in 32 s at 0.80; "
              "±1° in 12 to 57 s."]
    (out / "deck_lay.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
