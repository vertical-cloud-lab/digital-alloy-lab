# MARVEL intermediate heat exchanger downcomer (full-height design: finned tube with a top funnel): reconstruction

Inner flow tube of the MARVEL IHX liner assembly: hangs in the liner from its funnel and routes coolant down inside the liner; individually replaceable [S1]

Catalog row `ornl-lpbf-in625-in718-marvel-ihx-downcomer` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: S1 gives no downcomer dimension; its length follows from the stated ~425 mm printer height needed for a one-piece downcomer, and its diameters are scaled from photos against the liner, which is itself scaled from photos. Material is the alloy S1 recommends for the real part, 316L; the demonstrators were Inconel 625 (shortened) and Inconel 718 (full height).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-lpbf-in625-in718-marvel-ihx-downcomer.step`](ornl-lpbf-in625-in718-marvel-ihx-downcomer.step), [`ornl-lpbf-in625-in718-marvel-ihx-downcomer.stl`](ornl-lpbf-in625-in718-marvel-ihx-downcomer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fabrication of a Liner Assembly for the MARVEL Microreactor (ORNL/TM-2024/3332, M3CR-22OR0405011)](https://info.ornl.gov/sites/publications/Files/Pub211575.pdf (record https://www.ornl.gov/publication/fabrication-liner-assembly-marvel-microreactor)) (Oak Ridge National Laboratory, DOE-NE AMMT program, 2024-04) | US-gov public domain | Fig. 1 MARVEL illustration; Fig. 2 exploded view of liner and downcomer in the IHX; Table 1 printers, envelopes and alloys; Fig. 3 shortened Inconel 625 downcomer; Fig. 4-6 shortened oversize 316L LPBF liner, machining, blue-light deviation maps, fit with downcomer; Fig. 7-8 shortened 316L DED liner; Fig. 9-11 full-height Inconel 718 liner and downcomer and deviation maps |
| S2 | [MARVEL microreactor (program web page)](https://inl.gov/marvel/) (Idaho National Laboratory, 2026) | US-gov public domain | program context: MARVEL is a DOE microreactor test platform at INL |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Full-height design in its service orientation (funnel up). A revolved body (tube plus a 33-degree funnel that nests in the liner cone) carries eight radial fins that center it in the liner bore; the bore and the funnel mouth are then cut, which leaves the fins running on as gussets under the funnel. The demonstrators differ: the shortened Inconel 625 downcomer (about one-third height, EOS M290) was printed funnel-down with a waffle support filling the mouth (S1 Fig. 3); the full-height Inconel 718 downcomer was printed beside the liner in the X Line and its mouth machined (Fig. 9).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `downcomer_printed_height` | 425 mm | S1: printer needs at least ~425 mm vertical capacity for the 316L downcomer (stated), est. part height <= 425 mm; checked on S1 Fig. 9b, where the full-height downcomer is about 0.67x the ~620 mm liner standing beside it (about 415 mm) — downcomer overall length, modeled as 425 mm | +-25 |
| `shortened_downcomer_height` | 207 mm | est.: about one-third of full height like the shortened liner (S1) — shortened downcomer height (record only: the full-height design is modeled) | +-30 |
| `downcomer_outer_diameter` | 125 mm | est.: must fit inside the ~60 mm liner (est.) with clearance; scale from S1 Fig. 3 and 6; refined: the liner tube is about 133 mm OD with a 2 mm wall (see the liner row), and in S1 Fig. 9b the finned body is 0.94x the width of the liner tube beside it — diameter across the fin tips (the research row estimated 45 +-20 mm) | +-8 |
| `tube_od` | 90 mm | est.: S1 Fig. 3b and 9b, the bore is about 0.45x the funnel mouth; tube with a thin wall inside the fins — central tube outer diameter | +-12 |
| `tube_wall` | 2.5 mm | est.: thin printed wall, like the ~2 mm liner wall (S1) — central tube wall | +-1 |
| `fin_n` | 8 count | est.: S1 Fig. 3a and 9a show eight thin radial fins along the body — number of fins | +-2 |
| `fin_t` | 2.5 mm | est.: S1 Fig. 3a and 9a — fin thickness | +-1 |
| `funnel_od` | 172 mm | est.: S1 Fig. 9b, the machined funnel is about 0.76x the 219 mm upper liner cylinder in the same photo; S1 Fig. 3 and 6, the funnel flange of the shortened pair sits inside the liner flare — funnel rim outer diameter | +-15 |
| `funnel_angle` | 33 deg | est.: same as the liner cone it nests in (liner row: S1 Fig. 5 color maps) — funnel outer surface angle from the horizontal | +-5 |
| `funnel_wall` | 3 mm | est.: S1 Fig. 9b, machined funnel — funnel wall thickness | +-1 |
| `rim_land` | 4 mm | est.: short cylindrical land at the funnel rim — funnel rim land height | +-2 |

## What the evidence pins down

- finned tubular body with a funnel flange at one end (S1 Fig. 3, 6, 9)
- it slides into the liner and the funnel sits in the liner flare (S1 Fig. 6b)
- a one-piece downcomer needs about 425 mm of printer height (S1, stated)
- individually replaceable, immersed in liquid metal (S1)

## Still guessed

- every diameter (fin tips +-8 mm, funnel +-15 mm, tube +-12 mm)
- fin count and thickness
- length +-25 mm
- **Plausible, not from evidence:** eight 2.5 mm radial fins running the full length and continuing as gussets under the funnel
- **Plausible, not from evidence:** a 90 mm central tube with a 2.5 mm wall
- **Plausible, not from evidence:** a 3 mm funnel wall at 33 degrees, matching the liner cone
- **Plausible, not from evidence:** plain lower end with no feature

## Model and FT-1

- Bounding box 171.9 × 171.9 × 425.0 mm, volume 475.6 cm³ (3780.8 g in 316L by handbook density; 1269.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0796x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.064 (up axis x, height 171.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0796 (up axis x, height 171.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0462 (up axis x, height 171.89 mm)
- Fine features: smallest wall 0.199 mm at 0.0796 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm tall 90-degree ring sector of the finned tube (tube wall and two fins, about 88 x 33 mm) on T3

## Printing it on FT-1

At 425 x 172 mm the downcomer fits FT-1 only at about 0.08x, where its 2.5 mm fins would be 0.2 mm, at the edge of FT-1's resolution. Print a full-size slice instead: an 11 mm tall 90-degree ring sector of the finned tube on T3 (about 88 x 33 mm), or a 15 mm tall funnel-to-fin gusset corner on D40, to test the thin fins and the 33-degree funnel overhang. S1 printed it funnel-down on a waffle support; funnel-up avoids that support, but the funnel underside then becomes a 33-degree overhang carried by the gussets.
