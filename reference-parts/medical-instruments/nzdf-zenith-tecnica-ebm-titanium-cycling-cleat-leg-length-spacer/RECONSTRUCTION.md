# EBM titanium cycling cleat leg-length spacer (NZDF engineers / Zenith Tecnica): reconstruction

Raises the foot of the shorter leg on the pedal, between the shoe cleat and the pedal, so the rider keeps a steady pedaling rhythm with less pain (S1).

Catalog row `nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: S1 states: a slim EBM titanium spacer on the pedal, against the shoe's cleat, made to close a leg-length difference of nearly an inch, weighing about 0.1 lb (45 g), with no drawing or dimensions. The 25.4 mm height comes from that difference; the footprint (70 x 50 mm), walls, bolt pattern and windows are estimates for a typical three-bolt road cleat, thinned until the model weighs about what S1 states: D. The alloy grade is not stated (Ti-6Al-4V is an estimate).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer.step`](nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer.step), [`nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer.stl`](nzdf-zenith-tecnica-ebm-titanium-cycling-cleat-leg-length-spacer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Small step, big impact: 3D-printed part helps military vet compete](https://www.ge.com/news/reports/small-step-big-impact-3d-printed-part-helps-military-vet-compete) (GE Reports, 2020-11-10) | copyrighted | part description, process, maker, mass, outcome; photos; the leg-length difference of about an inch sets the 25.4 mm height; the 45 g mass is a check |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the purpose, the process, a leg-length difference of nearly an inch and a mass of about 0.1 lb (45 g).
   Nothing else.
2. The body is a 70 x 50 x 25.4 mm shell: a 1.5 mm top plate, 1.2 mm side walls and a 5 mm rim on the pedal, open
   in the middle underneath.
3. Three 8 mm tubes run from the top plate to the pedal around the 5.3 mm bolt holes (a triangle: two holes 28 mm
   apart, one 24 mm ahead on the centerline; est.). Windows 50 mm long cut through the long walls and 30 mm wide
   through the ends.
4. The walls were thinned until the model weighs about 53 g in Ti-6Al-4V, near the stated 45 g.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 25.4 mm | S1 (stated): compensates a leg-length difference of nearly an inch; the height is taken as that difference | +-6 mm |
| `len` | 70 mm | est.: typical road-cleat footprint length | +-10 mm |
| `wid` | 50 mm | est.: typical road-cleat footprint width | +-10 mm |
| `plate_t` | 1.5 mm | est.: top plate under the cleat, thin so the part comes near the stated 45 g | +-0.5 mm |
| `rim_w` | 5 mm | est.: width of the bottom rim on the pedal (the bottom is otherwise open) | +-2 mm |
| `wall_t` | 1.2 mm | est.: side wall thickness, thin for the same reason | +-0.4 mm |
| `bolt_d` | 5.3 mm | est.: M5 clearance for the cleat bolts | +-0.3 mm |
| `boss_d` | 8 mm | est.: tube around each bolt hole, from the top plate down to the pedal | +-2 mm |
| `pitch_x` | 28 mm | est.: the three bolt holes form a triangle: two rear holes 28 mm apart across the width; Look-style road pattern, spacing from memory, not a drawing | +-6 mm |
| `pitch_y` | 24 mm | est.: the front hole sits 24 mm ahead of the rear pair on the centerline | +-6 mm |
| `mass` | 45 g | S1 (stated): the spacer weighs about one-tenth of a pound (the earlier body-filler one about half a pound); used as a check on the estimated walls | +-10 g |

## What the evidence pins down

- a slim EBM titanium spacer on the pedal, against the cleat (S1)
- a height of about one inch from the stated leg-length difference (S1)
- a mass of about 45 g (S1)

## Still guessed

- the footprint, wall and plate thicknesses
- the real bolt pattern and any pedal-side recess
- the alloy grade and the lightening topology
- **Plausible, not from evidence:** a 70 x 50 x 25.4 mm shell: a 1.5 mm top plate, 1.2 mm side walls and a 5 mm bottom rim, open underneath
- **Plausible, not from evidence:** a three-hole bolt triangle (an estimate, Look-style) with tubes from the top plate to the pedal
- **Plausible, not from evidence:** rectangular lightening windows in the sides

## Model and FT-1

- Bounding box 70.0 × 50.0 × 25.4 mm, volume 12.0 cm³ (53.1 g in Ti-6Al-4V by handbook density; 32.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.433x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.433 (up axis z, height 25.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 25.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.279 (up axis y, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 1:2 scale copy (35 x 25 x 12.7 mm) on the T3 plate, or a 10 mm-tall slice of the body at full size

## Printing it on FT-1

The spacer is 70 x 50 mm in plan and 25.4 mm tall: it does not fit the D40 plate at full size and is taller than T3's
11 mm builds, so print at 1:2 on D40 or print a 10 mm-tall slice of the body. At full size the 1.2 mm walls and the
5.3 mm holes are well above FT-1's limits. The model weighs about 53 g in Ti-6Al-4V, near the 45 g S1 states, so its
wall and plate thicknesses are about right for its footprint.
