"""How wide is the reflection off a machined deck? A simple estimate from the finish.

A faced surface is modeled as a sinusoidal lay: z = a sin(2 pi x / L), with Ra = 2 a / pi.
Its RMS slope is sqrt(2) pi a / L = 6.98 Ra / L. A mirror facet tilted by s turns the reflected ray
by 2 s, so across the lay the reflection is a streak whose RMS half-angle is 2 x the RMS slope; the 1/e^2
half-width of a Gaussian of that RMS is 2 x RMS. Along the lay the surface is taken as smooth.

This is an estimate, not a measurement: real feed marks are not sinusoids, a face mill leaves crossing arcs
(which spread the light in two directions, the safer case), and the drawing's Ra is a ceiling, not a target.
It is here to show which way the finish pushes the answer of lid_lobe.py: smoother is worse.

Compare with lid_lobe.py (14 gauge lid, 360 W): a streak of +-4 deg holds at any absorptance; +-2 deg goes in
32 s at absorptance 0.80; +-1 deg in 12 to 57 s; +-0.5 deg in 9 to 81 s.
"""
import json
import math
from pathlib import Path

CASES = [  # (label, Ra in um, lay period in mm)
    ("drawing's ceiling, fine feed: Ra 3.2, 0.2 mm marks", 3.2, 0.2),
    ("drawing's ceiling, coarse feed: Ra 3.2, 0.5 mm marks", 3.2, 0.5),
    ("ordinary fly-cut face: Ra 1.6, 0.5 mm marks", 1.6, 0.5),
    ("good fly-cut face: Ra 0.8, 0.5 mm marks", 0.8, 0.5),
    ("fine fly-cut face: Ra 0.4, 0.5 mm marks", 0.4, 0.5),
    ("wiper insert: Ra 0.4, 1.0 mm marks", 0.4, 1.0),
    ("build plates' blast, for comparison: RMS slope 0.2 in every direction", None, None),
]


def main():
    rows = []
    for label, ra_um, lay_mm in CASES:
        if ra_um is None:
            slope = 0.2
        else:
            slope = math.sqrt(2) * math.pi * (math.pi * ra_um * 1e-3 / 2) / lay_mm   # = 6.98 Ra / L
        rms_deg = math.degrees(2 * slope)
        rows.append(dict(case=label, rms_slope_rad=round(slope, 4), streak_rms_half_deg=round(rms_deg, 2),
                         streak_e2_half_deg=round(2 * rms_deg, 1)))
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    (out / "deck_lay.json").write_text(json.dumps(rows, indent=1))
    lines = ["| Finish | RMS slope, rad | Streak half-width, RMS, deg | Streak half-width at 1/e², deg |", "|---|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['case']} | {r['rms_slope_rad']} | {r['streak_rms_half_deg']} | {r['streak_e2_half_deg']} |")
    (out / "deck_lay.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
