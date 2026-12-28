# GEnx-2B PDOS bracket, CoCr LPBF (shape from GE's photo, size estimated): reconstruction

Bracket on the GEnx-2B (747-8) nacelle's power door opening system (PDOS), which opens the engine's cowl doors for maintenance; the clevis carries the actuator end. GE printed it in cobalt-chrome on Concept Laser M2 Cusing machines at Auburn, four per build (one set per four-engine 747-8), replacing a bracket machined from a nickel superalloy block with about 50 % scrap; FAA approved in 2018 (S1).

Catalog row `ge-genx-2b-pdos-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome. **Fidelity D**: the topology follows GE's photo of the printed bracket (S1), but no dimension is stated and the photo has no scale object; the overall length (about 210 mm) is only bounded by S1's four interlocked brackets per M2 Cusing plate, and every other size is a proportion read from the photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-genx-2b-pdos-bracket.step`](ge-genx-2b-pdos-bracket.step), [`ge-genx-2b-pdos-bracket.stl`](ge-genx-2b-pdos-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [GE receives FAA approval for 3D printed engine bracket](https://3dprint.com/229050/ge-receives-faa-approval-for-3d-printed-engine-bracket/) (3DPrint.com, 2018-11-02) | copyrighted, cited only | GE's product photo of the printed bracket (the shape: arm, clevis, window, hub boss, rear bar, fin, stepped base); cobalt-chrome replacing a nickel superalloy; about 10 % lighter; four brackets printed per build, held by an interlocking design on one plate of a Concept Laser M2 Cusing at GE's Auburn plant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from GE's product photo in S1 (a three-quarter view on a dark background): tapered arm with a long window, slotted clevis end, round hub boss, square rear bar, thin fin and a stepped base flange. 2. Proportions read from the photo relative to the overall length (about +-30 %, the view is foreshortened). 3. Scale: none in the photo. S1 says four brackets, interlocked, share one M2 Cusing plate (about 250 mm square by the maker's build envelope), so the overall length is drawn as about 210 mm, under that bound. 4. Hidden features (pin bore, bolt holes, far side) are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_len` | 209 mm | est.: S1 puts four brackets, interlocked, on one M2 Cusing plate (about 250 mm square by the maker's published build envelope), so each is well under 250 mm long; about 210 mm is drawn (clevis tip to base flange), not a measurement | +-50 mm |
| `arm_len` | 110 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): hub center to clevis center, about 0.55 of the overall length | +-30 % |
| `arm_w_root` | 34 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method) | +-30 % |
| `arm_w_tip` | 22 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method) | +-30 % |
| `arm_h_root` | 40 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): top face 1.2 x the root width above the base | +-30 % |
| `clevis_r` | 13 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): rounded end, a little wider than the arm tip | +-30 % |
| `clevis_gap` | 5 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): the horizontal slot between the two ears | +-2 mm |
| `pin_hole` | 8 mm | est.: clevis pin bore (hidden in S1's photo) | +-3 mm |
| `window_len` | 55 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): the long window through the arm | +-30 % |
| `window_h` | 8 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method) | +-3 mm |
| `hub_dia` | 38 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): the round boss on top of the hub | +-30 % |
| `bar_sq` | 18 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): the square rear bar | +-30 % |
| `bar_len` | 75 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): rear bar from the hub center | +-30 % |
| `fin_t` | 3.5 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): the thin triangular fin behind the hub | +-1.5 mm |
| `fin_rise` | 28 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): fin apex above the hub top | +-40 % |
| `base_t` | 8 mm | est.: proportion read from S1's photo (no scale object), overall size bounded by S1 (see method): the stepped base flange | +-3 mm |
| `bolt` | 6.6 mm | est.: clearance for 1/4 in or M6 fasteners (not visible in S1's photo) | +-1 mm |

## What the evidence pins down

- the topology from GE's photo (S1): a tapered arm with a long lightening window ending in a rounded clevis with a horizontal slot, a round boss on the hub, a square rear bar, a thin triangular fin and a stepped base flange
- four brackets per build on a Concept Laser M2 Cusing, so each is well under 250 mm long (S1)
- cobalt-chrome, replacing a nickel superalloy part, about 10 % lighter (S1)

## Still guessed

- every dimension (scale and proportions within about 30 %)
- bolt pattern and pin size
- the mounting faces and which actuator the clevis carries
- **Plausible, not from evidence:** all absolute sizes (one assumed overall length scales the photo's proportions)
- **Plausible, not from evidence:** the hidden faces: the far side of the arm, the clevis pin bore, the underside of the base and the bolt holes
- **Plausible, not from evidence:** wall thicknesses inside the hub (drawn solid)

## Model and FT-1

- Bounding box 209.0 × 65.0 × 76.0 mm, volume 218.8 cm³ (None g in cobalt-chrome by handbook density; 584.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.169x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.169 (up axis y, height 65.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.169 (up axis z, height 76.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0984 (up axis z, height 76.0 mm)
- Fine features: none flagged
- Full-size section that fits: the clevis end with 60 mm of the windowed arm at full size on the T3 plate (lying on its side)

## Printing it on FT-1

About 209 x 65 x 76 mm as drawn: too large for every FT-1 bed at full size; the whole bracket fits at about 0.17x on D40. Better: print the clevis end and the windowed arm root at full size lying on its side on T3 (the 5 mm clevis slot and the 3.5 mm fin are the features to check).
