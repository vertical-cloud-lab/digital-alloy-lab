# Vulcain 2 / 2.1 gas-generator injector head, one-piece SLM (form-fit-function copy, ArianeGroup): reconstruction

Injector head of the gas generator that drives the Vulcain 2.1 turbopumps (Ariane 6 core stage): it meters and mixes LOX and LH2 into the GG combustion chamber, whose hot gas feeds the turbine inlet ducts. The printed head keeps the flight design's orifices and its interfaces to the feed valves, igniter and GG chamber (S1).

Catalog row `arianegroup-vulcain-2-1-gg-injector-head` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: shape and proportions read from the photo of the printed head (S1 Fig. 7), but no dimension or scale reference is published, so the absolute size (230 mm flange) is an estimate (+-30 %); the internal manifolds and elements are plausible only.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`arianegroup-vulcain-2-1-gg-injector-head.step`](arianegroup-vulcain-2-1-gg-injector-head.step), [`arianegroup-vulcain-2-1-gg-injector-head.stl`](arianegroup-vulcain-2-1-gg-injector-head.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and testing of liquid rocket engine injectors for additive manufacturing (EUCASS2017-306)](https://www.eucass.eu/doi/EUCASS2017-306.pdf) (Airbus Safran Launchers (Soller et al.), 2017) | copyrighted, cited only | Sec. 2.4: the Vulcain 2 GG injector printed by SLM with orifices, recess and interfaces unchanged (form, fit, function); Fig. 7 photo of the printed head (shape and proportions read here) and on the P8 bench; Fig. 8 the redesigned Vulcain 2.1 head; both hot-fired 2015 and 2016; IN718 and 316L material programme |
| S2 | [Vulcain 2.1 test fired, 3D printed rocket engine parts lift off 2020](https://3dprintingindustry.com/news/vulcain-2-1-test-fired-3d-printed-rocket-engine-parts-lift-off-2020-127970/) (3D Printing Industry, 2018-01-25) | copyrighted, cited only | the Vulcain 2.1 with a printed gas generator test-fired at DLR Lampoldshausen |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Fig. 7 (photo of the printed head, near side view from above) gives the proportions: dome body 0.84 x the
   flange OD, body height 0.26 x, recessed top 0.45 x, inlet flanges 0.30 x, about 36 flange bolts, 8 bolts per
   inlet flange, a ring of about 12 round features around a central boss.
2. No scale is published. The flange OD is set at 230 mm (est.) for a LOX/LH2 gas generator of about 10 kg/s;
   every other outside dimension follows from the ratios.
3. Inside (plausible): a hydrogen torus feeding the element annuli through a plenum above the face plate, the
   oxygen dome feeding the element posts, the igniter bore on the axis.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 230 mm | est.: absolute scale not published; set for a gas generator of about 10 kg/s LOX/LH2 (est.) and checked against the bench photo in S1 Fig. 7 | +-30 % |
| `flange_t` | 16.1 mm | S1 Fig. 7, flange thickness about 0.07 x its OD | +-30 % |
| `bolts` | 36 count | S1 Fig. 7, about 18 holes on the visible half | +-4 |
| `bolt_d` | 9 mm | est.: M8 clearance; S1 Fig. 7 holes about 0.04 x the OD | +-2 mm |
| `body_od` | 193.2 mm | S1 Fig. 7, dome body about 0.84 x the flange OD | +-10 % |
| `body_h` | 59.8 mm | S1 Fig. 7, body height above the flange about 0.26 x the OD | +-20 % |
| `top_flat_d` | 103.5 mm | S1 Fig. 7, recessed flat top about 0.45 x the OD | +-10 % |
| `elements` | 13 count | S1 Fig. 7: a ring of about 12 round features around a central boss on the top, read as element caps (count not stated) | +-4 |
| `element_ring_d` | 69 mm | S1 Fig. 7 | +-10 % |
| `port_flange_od` | 69 mm | S1 Fig. 7, inlet flanges about 0.30 x the OD | +-15 % |
| `port_bolts` | 8 count | S1 Fig. 7 (8 holes on each inlet flange) | exact as seen |
| `port_angle` | 55 deg | S1 Fig. 7, the two inlets about +-55 deg either side of the viewer, read as opposite (110 deg apart is equally possible) | +-20 deg |
| `port_tilt` | 25 deg | S1 Fig. 7, inlet faces tilted about 25 deg up from vertical | +-10 deg |
| `igniter_boss_d` | 16.1 mm | S1 Fig. 7, central boss | +-30 % |
| `face_t` | 10 mm | est.: injector face plate | +-4 mm |
| `wall` | 4 mm | est.: dome wall | +-1.5 mm |
| `element_lox_bore` | 4 mm | est.: LOX post bore | unknown |
| `element_annulus_od` | 9 mm | est.: hydrogen annulus outer diameter | unknown |
| `element_post_od` | 7 mm | est.: LOX post outer diameter | unknown |

## What the evidence pins down

- the topology: a domed head on a bolted flange with two flanged inlet necks and a central igniter boss, all one piece (S1 Fig. 7)
- proportions of flange, dome, top flat and inlet flanges (S1 Fig. 7, +-10-20 %)
- interfaces identical to the flight hardware (S1 Sec. 2.4)

## Still guessed

- absolute scale
- element count and pattern (S1 says orifices and recess lengths are unchanged from the flight design, not what they are)
- the inlet positions on the far side
- **Plausible, not from evidence:** internal layout: hydrogen torus manifold, central oxygen dome, 13 coax elements (12 on a ring plus one at the center), element sizes
- **Plausible, not from evidence:** which inlet feeds which manifold
- **Plausible, not from evidence:** IN718: S1's material programme covers IN718 and 316L; the flight head's alloy is not stated

## Model and FT-1

- Bounding box 232.0 × 274.5 × 117.4 mm, volume 1051.5 cm³ (8611.8 g in IN718 by handbook density; 2807.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.116x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0939 (up axis z, height 117.14 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 117.14 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0676 (up axis z, height 117.14 mm)
- Fine features: smallest wall 0.116 mm at 0.116 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.465 mm at 0.116 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 36 mm-diameter core of the face plate with the central element and igniter bore, 15 mm tall, on the D40 plate

## Printing it on FT-1

The head (about 230 mm across) is well beyond FT-1; a 0.15x whole-part print (35 mm, 12 mm tall) fits the D40 plate
as a shape model, and a full-size 36 mm core of the face plate with the central element checks the 1 mm hydrogen
annulus around a 7 mm LOX post.
