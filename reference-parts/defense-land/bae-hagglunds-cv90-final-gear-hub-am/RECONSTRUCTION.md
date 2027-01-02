# CV90 final-gear hub, wire arc additive manufactured and machined in BAE Systems Hagglunds' Microfactory: reconstruction

Hub of the final gear in the CV90's final drive, between the reduction gearing and the track sprocket (its internal spline takes a shaft, its bolted flange the mating part). BAE Systems Hagglunds printed one by wire arc DED in its Microfactory, the containerized print-and-machine cell built with Saab for making certified spares near the front; it runs on a Swedish Army CV90 beside a conventional hub (S1).

Catalog row `bae-hagglunds-cv90-final-gear-hub-am` in [`../catalog.md`](../catalog.md). Process Wire arc DED (WAAM, six-axis robot and two-axis turntable), then five-axis machining, material HSLA steel. **Fidelity C**: proportions read from S1's photo of a printed hub cut in half (a display piece: flanged cup with a stepped outer wall, an annular groove and a splined sleeve), with the scale set by the stated 'around 25 kg' and checked against the flange's tapped holes, which read as M12 at that scale. The photo's caption does not name the part; it is the one placed with the hub paragraph. The steel is not published; a high-strength low-alloy WAAM steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `bae-hagglunds-cv90-final-gear-hub-am.step` and `bae-hagglunds-cv90-final-gear-hub-am.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield](https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield) (EDR Magazine, 2026-05-04) | copyrighted, cited only (photos kept out of the repo) | the hub ('the hub to the final gear of a CV90, an around 25 kg piece that was printed and post-produced and is now running on a Swedish Army vehicle', beside a conventionally made one); the process (Wire Arc Additive Manufacturing on a six-axis robot with a two-axis turntable, then a five-axis machine brings the piece to tolerance; 2.5-5 kg/h; items about 1 m and 300 kg); and the photo placed with that paragraph (BSH_AM_04): a printed hub cut in half, from which the proportions are read |
| S2 | [Additive Manufacturing: The future of spare parts](https://www.baesystems.com/en/story/additive-manufacturing-the-future-of-spare-parts) (BAE Systems, 2024-11-06) | copyrighted, cited only | the BAE/Saab Microfactory program and its lead-time aim (about 30 to 4 weeks) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo BSH_AM_04, placed with the hub paragraph, shows a printed and machined hub cut in half. Ratios of the
   flange diameter are read off the cut face (the camera looks down about 27 deg, read from the flange's ellipse):
   flange 0.088 thick, wall meeting the flange at 0.437 radius, bottom 0.46 across, height 0.42, groove radii 0.326
   and 0.237 down to 0.19, sleeve top at 0.11, bore 0.173 radius with about 48 spline teeth.
2. The profile is revolved, and the scale is set so the solid weighs the stated 25 kg in steel: a 320 mm flange.
   The 18 flange holes then read as M12 tapped holes, which agrees.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_d` | 320 mm | set so the finished solid weighs the stated 'around 25 kg' in steel (3180 cm3); M12 tapped holes, which read 0.041 of the flange diameter, give 290-340 mm and agree — sets the scale; every other length is a ratio read from S1's photo | +-10 % |
| `flange_t` | 28.16 mm | S1 photo, flange 0.088 of its diameter thick (foreshortening corrected) | +-20 % |
| `wall_top_r` | 139.84 mm | S1, the outer wall meets the flange underside at 0.437 of the flange diameter from the axis | +-8 % |
| `bottom_od` | 146.56 mm | S1, the hub's bottom is 0.46 of the flange diameter across | +-10 % |
| `height` | 134.4 mm | S1, flange top to bottom 0.42 of the flange diameter (foreshortening corrected) | +-12 % |
| `steps` | 5 count | S1, the outer wall's section is a staircase of about five steps (left near-net, est.) | +-2 |
| `recess_r` | 115.2 mm | S1, the flange's machined top ring ends at a shoulder about 0.36 of the diameter from the axis | +-10 % |
| `groove_or` | 104.32 mm | S1, the annular groove between wall and sleeve: outer radius | +-10 % |
| `groove_ir` | 75.84 mm | S1, groove inner radius (the sleeve's outside) | +-10 % |
| `groove_depth` | 59.52 mm | S1, the groove bottom sits 0.19 of the diameter below the flange top | +-15 % |
| `sleeve_top` | 35.2 mm | S1, the splined sleeve's top lip sits 0.11 of the diameter below the flange top | +-20 % |
| `bore_r` | 55.36 mm | S1, bore radius (spline roots) 0.173 of the flange diameter | +-10 % |
| `spline_n` | 48 count | S1, about 24-26 internal spline teeth across the visible half | +-6 |
| `spline_h` | 4 mm | est.: tooth height for a spline of this pitch | +-1.5 mm |
| `spline_len` | 60.8 mm | S1, the splined band is about 0.19 of the diameter long | +-20 % |
| `lip_r` | 48 mm | S1, a lip at the bottom of the bore, slightly inside the spline roots | +-15 % |
| `bolt_n` | 18 count | S1, nine tapped holes across the visible half of the flange | +-2 |
| `bolt_pcd` | 284.8 mm | S1, holes on a circle 0.89 of the flange diameter | +-5 % |
| `tap_drill` | 10.2 mm | M12 tapping drill (the holes read 13 mm across at their chamfers) | +-2 mm |

## What the evidence pins down

- the hub's topology: a bolted flange ring (about 18 tapped holes), a conical stepped wall, an annular groove and an internally splined sleeve (S1 photo)
- about 25 kg, WAAM-printed and machined on the Microfactory's machines, in service on one Swedish Army CV90 in a side-by-side trial (S1)

## Still guessed

- absolute size (from the mass and the thread size)
- the steel
- how the hub sits in the final drive (spline to the final gear's shaft, flange to the sprocket or carrier, est.)
- **Plausible, not from evidence:** the stepped outer wall as an exact staircase (S1's cut face shows about five steps)
- **Plausible, not from evidence:** spline tooth form and length; flat-bottomed tapped holes
- **Plausible, not from evidence:** an axisymmetric hub (the photo shows one half)

## Model and FT-1

- Bounding box 319.8 × 319.9 × 134.4 mm, volume 3114.3 cm³ (24447.4 g in HSLA steel by handbook density; 8315.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.112x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0818 (up axis z, height 134.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.112 (up axis z, height 134.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.065 (up axis z, height 134.4 mm)
- Fine features: smallest wall 0.379 mm at 0.112 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 47 mm wide, 11 mm thick radial slice of the wall, groove and splined sleeve, full size on T3

## Printing it on FT-1

At about 320 x 320 x 134 mm the hub is far beyond FT-1's beds (about 0.15x whole on the T3 plate). The useful
full-size piece is a radial slice of the cut face, 11 mm thick, about 108 x 47 mm: the flange, the stepped wall,
the groove and a few spline teeth, which is what S1's sectioned display piece shows. The real hub is WAAM steel,
machined; an LPBF slice tests the geometry, not the bead structure.
