# Full-scale MARVEL intermediate heat exchanger liner, powder DED in 316L (RPMi for PNNL, feasibility build): reconstruction

Thin-walled liner of a MARVEL intermediate heat exchanger, with the downcomer inside it (S2); this full-scale DED build was a feasibility demonstration, left unmachined and used for NDE (S1)

Catalog row `pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner` in [`../catalog.md`](../catalog.md). Process powder DED (laser, 1070 W), material 316L. **Fidelity C**: The as-built wall (0.085 in) and the model minimum wall are stated in S1; the overall length is stated for the same component in S2, and the diameters and upper-cylinder height are the photo scalings already made for that component in ../ornl-am-316l-in718-marvel-ihx-liner. The DED-specific funnel angle and the chamfered base are scaled from S1 Fig. 50-51; the base and funnel thicknesses, which S1 says were increased, are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner.step`](pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner.step), [`pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner.stl`](pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Benchmark Study Matrix for Microreactor Geometries Relevant to Multiple Developers (PNNL-36686, M3CT-24PN1307031), Section 5.0 'Full Scale 316L SS Microreactor Heat Exchange Liner: Preliminary Results'](https://www.osti.gov/servlets/purl/2481593) (Pacific Northwest National Laboratory, DOE-NE AMMT program, 2024-09) | US-gov public domain | Section 1.1 and 5.0 text; Figs. 49-51 (build photos, finished liner, scan deviation map); Table 1 schedule (full-scale liner, 316L, December 2023) |
| S2 | [Fabrication of a Liner Assembly for the MARVEL Microreactor (ORNL/TM-2024/3332, M3CR-22OR0405011)](https://info.ornl.gov/sites/publications/Files/Pub211575.pdf) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2024-04) | US-gov public domain | same component: overall length about 620 mm, 2 mm design wall, exploded view of the IHX liner assembly (Fig. 2) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Revolved wall, axis vertical, closed narrow end down as it was built (S1 Fig. 49). The envelope (620 mm length, 133 mm tube, 219 mm upper cylinder 133 mm tall) is the one ../ornl-am-316l-in718-marvel-ihx-liner established for the same MARVEL liner from S2. What is specific to this DED build comes from S1: the 2.16 mm wall; a 45 deg chamfered closed base (Fig. 50, 51), drawn 6 mm thick; and a steeper funnel than the ORNL design (about 55 deg from the plane normal to the axis in Fig. 50), drawn 4 mm thick because S1 says base and funnel were thickened to avoid warpage.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 2.16 mm | S1 sec. 5.0 (stated: wall increased from 0.063 to 0.085 in for DED) — wall thickness as built (DED), tube and upper cylinder | +-0.25 |
| `wall_requested` | 1.6 mm | S1 sec. 5.0 (stated 0.063 in) — wall thickness MARVEL requested (record only) | +-0.05 |
| `wall_model_min` | 2.24 mm | S1 Fig. 51 caption (stated 0.088 in nominal minimum wall of the scan-comparison model) — model minimum wall (record only) | +-0.05 |
| `overall_length` | 620 mm | S2 (stated ~620 mm for the full-height liner; same component), as used in ../ornl-am-316l-in718-marvel-ihx-liner — overall length | +-30 |
| `tube_od` | 133 mm | S2 photos scaled against the stated 620 mm length and the 0.75 in DED build stub, as established in ../ornl-am-316l-in718-marvel-ihx-liner (the research row estimated 110 mm from S1 Fig. 50 alone) — lower tube outer diameter | +-8 |
| `upper_od` | 219 mm | S2 Fig. 10 scaled, as in ../ornl-am-316l-in718-marvel-ihx-liner; S1 Fig. 50 gives a similar ratio (1.5-1.65 x the tube, oblique view) — upper cylinder outer diameter | +-12 |
| `upper_h` | 133 mm | S2 Fig. 10 scaled, as in ../ornl-am-316l-in718-marvel-ihx-liner — upper cylinder height | +-10 |
| `cone_angle` | 55 deg | S1 Fig. 50 scaled: along the tilted axis the funnel rises about 1.5 units per unit of radius (a lower bound, since the axis is foreshortened); steeper than the 33 deg ORNL design, as a DED build growing outward needs (S1 says the funnel was modified for DED) — funnel angle from the plane normal to the axis | +-8 |
| `base_chamfer` | 16.5 mm | S1 Fig. 50 and Fig. 51: 45 deg chamfer at the narrow end, about 0.12 of the tube diameter radially; the end face about 0.75 of the tube diameter — radial size of the 45 deg base chamfer | +-5 |
| `base_t` | 6 mm | est.: S1 says the base was thickened to avoid warpage (no value); drawn about 3 walls thick and closed, as the ORNL design is closed at this end — closed base thickness | +-3 |
| `funnel_t` | 4 mm | est.: S1 says the funnel was thickened to avoid warpage (no value) — funnel wall thickness (normal to the cone) | +-1.5 |
| `chamfer_t` | 4 mm | est.: wall of the 45 deg base flare, thickened with the base — base flare wall thickness (normal to the flare) | +-1.5 |

## What the evidence pins down

- wall 0.085 in (2.16 mm) as built, raised from the requested 0.063 in; scan model minimum 0.088 in (S1)
- narrow tube with a 45 deg chamfered end, a funnel and a wider upper cylinder, open at the top (S1 Fig. 49-51)
- same component and envelope as the ORNL liner: about 620 mm long (S2)

## Still guessed

- diameters (+-6 %) and upper-cylinder height, carried over from the ORNL reconstruction of the same component
- funnel angle (+-8 deg) and the size of the base chamfer, from an oblique photo
- base and funnel thicknesses
- **Plausible, not from evidence:** closed flat base 6 mm thick (S1 says only that the base was thickened; the dark end face in Fig. 51 could also be read as an opening)
- **Plausible, not from evidence:** funnel wall 4 mm and base-flare wall 4 mm (thickened, values not given)

## Model and FT-1

- Bounding box 218.9 × 218.9 × 620.0 mm, volume 798.8 cm³ (6350.4 g in 316L by handbook density; 2132.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0557x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0503 (up axis x, height 218.86 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0557 (up axis y, height 218.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0323 (up axis y, height 218.93 mm)
- Fine features: smallest wall 0.12 mm at 0.0557 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 35 mm arc of the funnel-to-tube junction (4 mm funnel, 2.16 mm tube wall) on D40, 15 mm tall

## Printing it on FT-1

The 620 mm liner fits FT-1 only at about 0.05x, where the 2.16 mm wall would be about 0.1 mm, below FT-1's resolution. Print a full-size piece instead: a 35 mm arc of the wall where the tube meets the funnel, 15 mm tall on the D40 plate, or the 45 deg base flare. In LPBF the 55 deg funnel is self-supporting; the 2.16 mm DED wall is far thicker than FT-1 needs, so the same piece at the requested 1.6 mm wall is the more useful comparison.
