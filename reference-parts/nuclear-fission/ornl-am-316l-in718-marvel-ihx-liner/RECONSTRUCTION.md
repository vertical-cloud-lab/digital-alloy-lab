# MARVEL intermediate heat exchanger liner (full-height design: thin-walled tube, low-angle cone, upper cylinder): reconstruction

Replaceable liner inside each of the four MARVEL intermediate heat exchanger housings: heat passes from the liquid-metal coolant through the housing and the 2 mm liner wall, with a 0.05-0.15 mm gap between them; the downcomer hangs inside it [S1]

Catalog row `ornl-am-316l-in718-marvel-ihx-liner` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: S1 states the overall length (~620 mm), the ~2 mm wall and the housing clearance, but no diameter. The diameters, cone and closed end are scaled from S1 photos and blue-light color maps against the stated length, and the tube diameter is confirmed independently against the stated 0.75 in DED build stub (S1 Fig. 7a). Material is the design alloy, 316L (S1); the full-height demonstrator was printed in Inconel 718 and the shortened ones in 316L.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-am-316l-in718-marvel-ihx-liner.step`](ornl-am-316l-in718-marvel-ihx-liner.step), [`ornl-am-316l-in718-marvel-ihx-liner.stl`](ornl-am-316l-in718-marvel-ihx-liner.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fabrication of a Liner Assembly for the MARVEL Microreactor (ORNL/TM-2024/3332, M3CR-22OR0405011)](https://info.ornl.gov/sites/publications/Files/Pub211575.pdf (record https://www.ornl.gov/publication/fabrication-liner-assembly-marvel-microreactor)) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2024-04) | US-gov public domain | Fig. 1 MARVEL illustration; Fig. 2 exploded view of liner and downcomer in the IHX; Table 1 printers, envelopes and alloys; Fig. 3 shortened Inconel 625 downcomer; Fig. 4-6 shortened oversize 316L LPBF liner, machining, blue-light deviation maps, fit with downcomer; Fig. 7-8 shortened 316L DED liner; Fig. 9-11 full-height Inconel 718 liner and downcomer and deviation maps |
| S2 | [MARVEL microreactor (program web page)](https://inl.gov/marvel/) (Idaho National Laboratory, 2026) | US-gov public domain | program context: MARVEL is a DOE microreactor test platform at INL |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Full-height design, revolved as one 2 mm wall about the axis: a semi-elliptical closed end, a 133 mm tube, a 33-degree cone and a 219 mm upper cylinder, open at the top, 620 mm overall. Diameters and the upper-cylinder height are scaled from the full-height liner photo (S1 Fig. 10) against the stated 620 mm length; the cone angle and closed-end depth from the color maps of the machined shortened liner (S1 Fig. 5), because on the full-height part the cone is hidden in its support skirt. The demonstrators differ: the shortened liners are about one-third height (cone and closed end with a short tube); the LPBF one was printed 3 mm oversize on each wall in 316L and machined (S1 Fig. 4-5); the DED one was printed net shape in 316L onto a 0.75 in stub with about 2.4 mm walls (Fig. 7-8); and the full-height Inconel 718 liner was printed as a lower liner and a separate upper ring, then assembled (Fig. 9).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_length` | 620 mm | S1 (stated ~620 mm) — overall length (full height) | +-10 |
| `wall_thickness` | 2 mm | S1 (stated ~2 mm) — wall thickness | +-0.3 |
| `radial_clearance_to_housing` | 0.1 mm | S1 (stated 0.05-0.15 mm) — radial clearance to housing (record only: the housing is not modeled) | +-0.05 |
| `shortened_liner_length` | 207 mm | est.: about one-third of ~620 mm (S1) — shortened liner length (record only: the full-height design is modeled) | +-20 |
| `bottom_stub_diameter` | 19.05 mm | S1 (stated 0.75 in stub the DED liner was built on) — bottom stub diameter (DED build); used here only as a scale check, the stub is a build fixture and is not modeled | +-0.1 |
| `liner_outer_diameter` | 133 mm | est.: not stated; scale from S1 Fig. 4-9 photos (the shortened LPBF liner fit the 250 mm M2 plate with 3 mm stock per side); refined: S1 Fig. 10 photo of the full-height liner, tube 124 px against 577 px for the stated ~620 mm length; checked on S1 Fig. 7a, where the DED liner tube is 7.0x the stated 0.75 in (19.05 mm) stub = 133 mm — liner tube outer diameter (the research row estimated 60 +-25 mm) | +-8 |
| `upper_od` | 219 mm | S1 Fig. 10 photo, scaled: upper cylinder 1.645x the tube width (204 px vs 124 px) — upper cylinder outer diameter | +-12 |
| `upper_h` | 133 mm | S1 Fig. 10 photo, scaled: upper cylinder 0.215 of the overall length — upper cylinder height | +-10 |
| `cone_angle` | 33 deg | S1 Fig. 5b-c color maps of the machined shortened liner (the clean view of the cone; on the full-height liner of Fig. 10 the cone is hidden in its support skirt), cone rise 34 px over 52 px of radius; S1 sec. 1 calls it a significant low-angle conical overhang — cone angle from the horizontal | +-5 |
| `dome_depth` | 28 mm | S1 Fig. 5b color map: the closed end is about 0.42x the tube radius deep (56 px over a 133.5 px radius), drawn semi-elliptical — closed bottom end depth | +-8 |

## What the evidence pins down

- ~620 mm overall length, ~2 mm walls, 0.05-0.15 mm clearance to the IHX housing (S1, stated)
- long tube, a low-angle conical overhang near the top and a wider upper cylinder (S1 Fig. 2, 9, 10)
- tube diameter: two independent photo scalings agree (620 mm length in Fig. 10; 19.05 mm stub in Fig. 7a), both 133 mm
- one closed end (S1 Fig. 5, 8)

## Still guessed

- diameters +-6 %, cone angle +-5 deg, closed-end shape and depth
- how the upper cylinder joins the cone (the full-height demonstrator was printed as a lower liner and a separate upper liner ring and assembled, S1 Fig. 9)
- **Plausible, not from evidence:** semi-elliptical closed end (the color map shows a rounded end about 0.42x the tube radius deep)
- **Plausible, not from evidence:** plain open top edge with no lip or flange

## Model and FT-1

- Bounding box 218.9 × 218.9 × 620.0 mm, volume 624.9 cm³ (4968.0 g in 316L by handbook density; 1668.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.056x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0503 (up axis x, height 218.86 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.056 (up axis y, height 218.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0325 (up axis y, height 218.93 mm)
- Fine features: smallest wall 0.112 mm at 0.056 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 35 mm arc of the cone-to-tube transition (2 mm wall, 33-degree overhang) on D40, 15 mm tall

## Printing it on FT-1

The 620 mm liner fits FT-1 only at about 0.05x, where the 2 mm wall would be 0.1 mm, below FT-1's resolution. Print a full-size piece instead: a 35 mm wide, 15 mm tall arc of the wall where the tube turns into the 33-degree cone. That is the low-angle overhang S1 identifies as the hard feature (it needed supports and caused elliptical distortion on the full-height print).
