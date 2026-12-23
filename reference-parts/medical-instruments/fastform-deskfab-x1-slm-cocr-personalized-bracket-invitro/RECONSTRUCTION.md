# Personalized second-premolar bracket printed by SLM in CoCr (FastForm DeskFab X1; in-vitro slot study): reconstruction

A labial orthodontic bracket bonded to an upper second premolar: the archwire sits in its slot and the slot's height and wall parallelism set how much torque the wire can express. S1 printed 36 from one personalized design to test whether laser melting can hold a 0.48 mm slot as well as casting.

Catalog row `fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity C**: The slot, the part that matters, is stated in S1's Methods (0.48 mm high, 0.66 mm deep, 2.00 mm long), as are the machine, the laser settings, the build orientation and the supports. The pad outline and the bracket body's blocks are scaled from S1's fig. 1A (the design seen from the facial side) against the 2.00 mm slot length; the slot opening then reads 0.45 mm against the stated 0.48 mm. Only the in-out depths (pad thickness, wing and ledge projection) are estimates, since no side view is shown: grade C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.step`](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.step), [`fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.stl`](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Slot fidelity and ligation-dependent tribology in personalized brackets made by casting versus selective laser melting: an in vitro study (Sci Rep 16:4780)](https://doi.org/10.1038/s41598-025-34810-w) (Nguyen VA, Tran MN, Pham NTM, Ha TBN, Hoang V, Vuong TQT, 2026) | CC BY 4.0 (text read through PMC12873377; fig. 1 and 2 measured from the publisher's image files, not reproduced) | Methods: a second-premolar personalized bracket designed from a premolar crown in the Autolign library; nominal slot height 480 um (0.0189 in), depth 660 um (0.0260 in), mesiodistal slot length 2.00 mm; 72 brackets from one design. SLM: cobalt-chromium powder on a DeskFab X1 (FastForm 3D Technology), single 300 W CW fiber laser, 60 um spot, 950 mm/s, 50 um hatch, 50 um layers; built at 90 degrees with the lateral surface down and 0.4 mm support struts on it; stress-relief heat treatment; supports removed and the lateral surface deburred; 72 h rotary tumbling. Results: SLM slot height 421.47 +- 32.03 um against 480 um nominal (cast 480.88 +- 73.90 um); slot-wall angle error larger on the supported side. Fig. 1A (the casting-pattern design, facial view): the pad outline, the two wings either side of the slot, the D-shaped end of one wing and a lower ledge beside the other, measured at 78 px/mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the slot: 0.48 mm high, 0.66 mm deep and 2.00 mm long (mesiodistal), from one library design.
2. Fig. 1A of S1 shows the design from the facial side with the slot running up the page through the body's full
   width. The body is therefore 2.00 mm tall in the figure (160 px), which sets the scale at 78 px/mm; the slot
   opening then measures 35 px, 0.45 mm, against the stated 0.48 mm.
3. The pad outline is traced from the figure (5.0 mm mesiodistally, 4.7 mm occlusogingivally, a rounded outline
   from the premolar crown it was designed on), drawn as a 0.4 mm shell curved to a 9 mm radius (both estimated).
4. Across the body, from the figure: a 0.64 mm ledge, a 0.96 mm wing, the 0.48 mm slot and a 1.48 mm wing whose outer
   corners are rounded to 0.55 mm; 3.6 mm in all. The wings stand 1.9 mm off the pad and the ledge 1.0 mm
   (estimates: the figure has no side view), and the slot is cut 0.66 mm deep from the wings' labial face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `slot_h` | 0.48 mm | S1 Methods (stated): nominal slot height 480 um (0.0189 in); fig. 1A at 78 px/mm reads 0.45 mm | exact (design); as printed 0.421 +- 0.032 mm (S1 Results) |
| `slot_d` | 0.66 mm | S1 Methods (stated): nominal slot depth 660 um (0.0260 in) | exact (design) |
| `slot_l` | 2 mm | S1 Methods (stated): mesiodistal slot length 2.00 mm; fig. 1A shows the slot running the body's full width, so the body is 2.00 mm mesiodistally (the scale for the rest) | exact (design) |
| `pad_md` | 5 mm | S1 fig. 1A, scaled from the slot length: the pad outline spans 390 px mesiodistally (traced, a rounded outline from the premolar crown it was designed on) | +-0.4 mm |
| `pad_og` | 4.7 mm | S1 fig. 1A, scaled: 366 px occlusogingivally | +-0.4 mm |
| `pad_t` | 0.4 mm | est.: pad thickness of a personalized printed base (a side view is not shown) | +-0.15 mm |
| `pad_r` | 9 mm | est.: radius of the premolar's buccal convexity the pad follows (mesiodistal) | +-3 mm |
| `wing_a` | 0.96 mm | S1 fig. 1A, scaled: the wing on the step side of the slot, 75 px | +-0.15 mm |
| `wing_b` | 1.48 mm | S1 fig. 1A, scaled: the wing on the other side of the slot, 117 px, its outer corners rounded (a D-shaped end) | +-0.15 mm |
| `wing_b_r` | 0.55 mm | S1 fig. 1A, scaled: the D end's corner radius, about 43 px | +-0.15 mm |
| `step_w` | 0.64 mm | S1 fig. 1A, scaled: a lower ledge beside the first wing, 50 px | +-0.15 mm |
| `step_y` | 1 mm | est.: the ledge's projection from the pad (it reads lower than the wings in fig. 1A's shading; no side view is shown) | +-0.3 mm |
| `body_y` | 1.9 mm | est.: wing projection from the pad's outer face to the labial face (in-out; no side view) | +-0.4 mm |

## What the evidence pins down

- the slot: 0.48 x 0.66 mm, 2.00 mm long (S1), printed 0.421 +- 0.032 mm high (S1 Results)
- the pad outline, 5.0 x 4.7 mm, traced from fig. 1A; the body 3.6 mm across: a 0.64 mm ledge, a 0.96 mm wing, the slot and a 1.48 mm wing with a D-shaped end (fig. 1A, scaled)
- the build: DeskFab X1, 300 W, 60 um spot, 950 mm/s, 50 um layers, at 90 degrees with the lateral surface down on 0.4 mm struts (S1)

## Still guessed

- every in-out depth (no side view)
- the premolar's buccal contour under the pad
- which side is occlusal
- **Plausible, not from evidence:** the pad's 0.4 mm thickness and its 9 mm mesiodistal curvature (the real base copies the premolar's surface)
- **Plausible, not from evidence:** the wings' 1.9 mm projection from the pad and the ledge's 1.0 mm
- **Plausible, not from evidence:** no tie-wing undercuts are drawn: the facial view cannot show them

## Model and FT-1

- Bounding box 5.0 × 2.7 × 4.7 mm, volume 0.0 cm³ (0.2 g in CoCr by handbook density; 0.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 4.1 (up axis y, height 2.68 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 5.59 (up axis y, height 2.68 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 3.78 (up axis y, height 2.68 mm)
- Fine features: smallest channel/hole 0.48 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole bracket (5.0 x 2.7 x 4.7 mm) at full size

## Printing it on FT-1

The bracket is 5.0 x 2.7 x 4.7 mm and fits any FT-1 bed many times over: a plate of brackets is a direct
repeat of S1's test. The 0.48 mm slot is under FT-1's 0.80 mm "hard to clear" line for channels, which is exactly what
S1 measured (its SLM slots came out 0.42 mm high, 12 % undersize, with worse wall angles on the supported side), so
printing it at 90 degrees with the lateral surface down, as S1 did, and measuring the slot is a sharp FT-1 test.
CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
