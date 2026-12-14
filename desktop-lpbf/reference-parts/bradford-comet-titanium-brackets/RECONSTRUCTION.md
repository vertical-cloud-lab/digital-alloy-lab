# Bradford Space Comet propulsion system titanium bracket (Materialise LPBF, four per unit): arm and end blocks from two product photos, scale from the M3 counterbores: reconstruction

One of four titanium brackets that connect a Bradford Space Comet water-propellant (electrothermal) propulsion unit to its host small satellite. The interface to the satellite drives the shape, which was first designed for AM in the US and is now printed by Materialise in Bremen (since 2021); more than 25 Comet units with four brackets each are in orbit, tested to NASA standards (S1).

Catalog row `bradford-comet-titanium-brackets` in [`../catalog.md`](../catalog.md). Process LPBF (Materialise Metal Competence Center, Bremen), material Ti-6Al-4V. **Fidelity C**: two clear product photos (S1) give the shape; the scale rests on reading the counterbores as M3 socket-head seats (+-30 %), checked only loosely against the 10 x 10 cm Comet-1000 envelope (S2); the plan bend and the hidden back face are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bradford-comet-titanium-brackets.step`](bradford-comet-titanium-brackets.step), [`bradford-comet-titanium-brackets.stl`](bradford-comet-titanium-brackets.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Bradford Space: Comet propulsion system 3D printed brackets (case study)](https://www.materialise.com/en/inspiration/cases/bradford-space-comet-propulsion-system-3d-printed-brackets) (Materialise, 2023-08-20) | copyrighted, cited only (photos kept in the private cache) | front-view and oblique product photos of one bracket and a photo of a Comet unit with its brackets; text: titanium, made in Bremen since 2021, four brackets per Comet, more than 25 Comet systems and more than 100 brackets in orbit, tested to NASA standards |
| S2 | [Performance and capabilities of the Comet water propulsion system (Space Propulsion 2022, paper 252)](https://web.archive.org/web/20240706202540/https://static1.squarespace.com/static/603ed12be884730013401d7a/t/626bcf7265e32e1812caae98/1651490903933/SP2022_252+Performance+and+Capabilities+of+the+Comet+Water+Propulsion+System.pdf) (Bradford Engineering, 2022) | copyrighted, cited only (not opened: the file returns 404 to the runner; quoted via a search summary) | Comet-1000 envelope about 10 x 10 x 26 cm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's front-view photo (760 x 475 px) gives the outline: a straight underside, end blocks about 125 px tall with
   a boss and a triangular window, and an arm whose top dips to about 15-18 px at the middle; two small pads sit
   under the arm about 235 px apart.
2. Scale: the boss counterbores (about 33 px) read as M3 socket-head seats (5.6 mm), giving 0.17 mm per pixel and
   a 100 mm bracket, about one side of the Comet-1000's 10 x 10 cm envelope (S2).
3. Each half is drawn in the front plane and extruded 8 mm deep; the halves are turned 12 deg in plan, as the oblique
   view shows; counterbored M3 holes go through the bosses and M3 tap drills into the pads.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `px` | 0.17 mm/px | S1 front view: the boss counterbores (about 33 px) read as 5.6 mm M3 socket-head seats; this makes the bracket about 100 mm long, one side of the 10 x 10 cm Comet-1000 envelope (S2) | +-30 % |
| `length` | 100 mm | S1 front view: about 589 px end to end, x PX | +-30 % |
| `end_h` | 21 mm | S1 front view: end blocks about 125 px tall | +-30 % |
| `arm_h` | 3 mm | S1 front view: arm about 15-18 px deep at the middle | +-1 mm |
| `bar` | 3 mm | S1 front view: bottom bar of the end blocks (est.) | +-1 mm |
| `depth` | 8 mm | S1 oblique view: the arm is a flat strip a few times wider than it is deep (est.) | +-3 mm |
| `boss_od` | 9.4 mm | S1 front view: about 55 px | +-30 % |
| `cbore` | 5.6 mm | S1: counterbore about 33 px (M3 socket head) | +-30 % |
| `cbore_d` | 3 mm | est. | +-1 mm |
| `hole` | 3.4 mm | est.: M3 clearance | +-0.5 mm |
| `pad_pitch` | 40 mm | S1 front view: pads under the arm about 235 px apart | +-30 % |
| `pad_d` | 6 mm | S1 front view: about 30 px wide (est.) | +-2 mm |
| `pad_h` | 1.8 mm | S1 front view: about 10 px | +-1 mm |
| `pad_hole` | 2.5 mm | est.: M3 tap drill in each pad | +-0.5 mm |
| `plan_angle` | 12 deg | S1 oblique view: each half turned about 10-15 deg in plan (est.) | +-6 deg |

## What the evidence pins down

- a slender arm dipping between two triangulated end blocks, a protruding counterbored boss in each end block, two small pads under the arm (S1 front view)
- the halves angled in plan so the bracket wraps around the unit (S1 oblique view and the unit photo)
- titanium, four per Comet unit, more than 100 in orbit (S1)

## Still guessed

- all dimensions within +-30 %
- the windows' exact outline (drawn as triangles)
- how the pads and bosses attach to the unit and the satellite
- **Plausible, not from evidence:** scale (+-30 %)
- **Plausible, not from evidence:** depth of the strip and end blocks
- **Plausible, not from evidence:** plan angle of the two halves
- **Plausible, not from evidence:** pad holes
- **Plausible, not from evidence:** alloy (S1 says titanium; Ti-6Al-4V assumed)

## Model and FT-1

- Bounding box 99.5 × 19.8 × 22.9 mm, volume 7.3 cm³ (32.5 g in Ti-6Al-4V by handbook density; 19.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.555x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.555 (up axis y, height 19.82 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.36 (up axis z, height 22.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.209 (up axis z, height 22.8 mm)
- Fine features: none flagged
- Full-size section that fits: one half of the bracket without the plan bend, lying on its side (about 50 x 23 x 10 mm, fits the T3 plate full size)

## Printing it on FT-1

About 100 x 20 x 23 mm with the 12 deg plan bend, so the whole bracket fits the T3 plate only scaled (0.555x, lying on
its side). One half without the bend is 10 mm thick over the boss and fits the T3 plate's 11 mm build height full
size. The part is titanium; FT-1 would print it in AlSi10Mg, so only the geometry carries over.
