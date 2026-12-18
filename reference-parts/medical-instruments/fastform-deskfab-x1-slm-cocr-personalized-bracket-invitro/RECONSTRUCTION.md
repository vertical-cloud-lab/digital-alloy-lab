# Personalized second-premolar bracket printed by SLM in CoCr (FastForm DeskFab X1; in-vitro slot study): reconstruction

A labial orthodontic bracket bonded to an upper second premolar: the archwire sits in its slot and the slot's height and wall parallelism set how much torque the wire can express. S1 printed 36 from one personalized design to test whether laser melting can hold a 0.48 mm slot as well as casting.

Catalog row `fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: The slot, the part that matters, is stated in S1's Methods (0.48 mm high, 0.66 mm deep, 2.00 mm long), as are the machine, the laser settings, the build orientation and the supports. The bracket around it came from a software library and is not dimensioned or shown to scale, so the pad and body are a typical premolar bracket: D for the part, with a B-quality slot.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.step`](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.step), [`fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.stl`](fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Slot fidelity and ligation-dependent tribology in personalized brackets made by casting versus selective laser melting: an in vitro study (Sci Rep 16:4780)](https://doi.org/10.1038/s41598-025-34810-w) (Nguyen VA, Tran MN, Pham NTM, Ha TBN, Hoang V, Vuong TQT, 2026) | CC BY 4.0 (text read through PMC12873377; no figure reproduced) | Methods: a second-premolar personalized bracket designed from a premolar crown in the Autolign library; nominal slot height 480 um (0.0189 in), depth 660 um (0.0260 in), mesiodistal slot length 2.00 mm; 72 brackets from one design. SLM: cobalt-chromium powder on a DeskFab X1 (FastForm 3D Technology), single 300 W CW fiber laser, 60 um spot, 950 mm/s, 50 um hatch, 50 um layers; built at 90 degrees with the lateral surface down and 0.4 mm support struts on it; stress-relief heat treatment; supports removed and the lateral surface deburred; 72 h rotary tumbling. Results: SLM slot height 421.47 +- 32.03 um against 480 um nominal (cast 480.88 +- 73.90 um); slot-wall angle error larger on the supported side |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the slot: 0.48 mm high, 0.66 mm deep and 2.00 mm long (mesiodistal), from one library design.
2. The pad is a 0.4 mm shell 3.2 x 3.8 mm, curved to a 9 mm radius as on a premolar's buccal face (estimated).
3. The body is a stem 2.0 mm tall opening into tie wings 3.0 mm across, 1.9 mm from the pad to the labial face and as
   wide as the slot is long (2.0 mm); the slot is cut 0.66 mm deep from the labial face, centered.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `slot_h` | 0.48 mm | S1 Methods (stated): nominal slot height 480 um (0.0189 in) | exact (design); as printed 0.421 +- 0.032 mm (S1 Results) |
| `slot_d` | 0.66 mm | S1 Methods (stated): nominal slot depth 660 um (0.0260 in) | exact (design) |
| `slot_l` | 2 mm | S1 Methods (stated): mesiodistal slot length 2.00 mm; the body is drawn as wide as the slot | exact (design) |
| `pad_w` | 3.2 mm | est.: pad width mesiodistally, a usual premolar bracket base (S1 gives none) | +-0.5 mm |
| `pad_h` | 3.8 mm | est.: pad height occlusogingivally | +-0.5 mm |
| `pad_t` | 0.4 mm | est.: pad thickness of a personalized printed base | +-0.15 mm |
| `pad_r` | 9 mm | est.: radius of the premolar's buccal convexity the pad follows (mesiodistal) | +-3 mm |
| `stem_h` | 2 mm | est.: stem height (occlusogingival) between pad and tie wings | +-0.4 mm |
| `wing_h` | 3 mm | est.: tie-wing span occlusogingivally | +-0.4 mm |
| `stem_y` | 0.7 mm | est.: stem projection from the pad before the tie wings start | +-0.3 mm |
| `body_y` | 1.9 mm | est.: bracket body projection from the pad's outer face to the labial face (in-out) | +-0.4 mm |

## What the evidence pins down

- the slot: 0.48 x 0.66 mm, 2.00 mm long (S1), printed 0.421 +- 0.032 mm high (S1 Results)
- the build: DeskFab X1, 300 W, 60 um spot, 950 mm/s, 50 um layers, at 90 degrees with the lateral surface down on 0.4 mm struts (S1)

## Still guessed

- the Autolign library bracket's outline, base and wing shape
- the premolar's buccal contour
- **Plausible, not from evidence:** the pad (3.2 x 3.8 x 0.4 mm, curved to a 9 mm radius)
- **Plausible, not from evidence:** the body: a 2.0 mm stem and tie wings 3.0 mm across, 1.9 mm from the pad to the labial face
- **Plausible, not from evidence:** the slot running the body's full width

## Model and FT-1

- Bounding box 3.2 × 2.4 × 3.8 mm, volume 0.0 cm³ (0.1 g in CoCr by handbook density; 0.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 4.65 (up axis y, height 2.36 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 6.35 (up axis y, height 2.36 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 4.69 (up axis x, height 3.2 mm)
- Fine features: smallest channel/hole 0.48 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole bracket (about 3 x 2.5 x 4 mm) at full size

## Printing it on FT-1

The bracket is about 3.2 x 2.4 x 3.8 mm and fits any FT-1 bed many times over: a plate of brackets is a direct
repeat of S1's test. The 0.48 mm slot is under FT-1's 0.80 mm "hard to clear" line for channels, which is exactly what
S1 measured (its SLM slots came out 0.42 mm high, 12 % undersize, with worse wall angles on the supported side), so
printing it at 90 degrees with the lateral surface down, as S1 did, and measuring the slot is a sharp FT-1 test.
CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
