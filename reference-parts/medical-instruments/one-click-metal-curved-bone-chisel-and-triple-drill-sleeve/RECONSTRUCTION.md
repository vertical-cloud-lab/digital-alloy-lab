# LPBF curved bone chisel and triple drill sleeve (One Click Metal, 2026 showcase): reconstruction

Orthopedic instruments that hospitals such as Lerdsin Hospital in Bangkok prototype on their own LPBF machine: the curved chisel cuts, shapes or removes bone, and the triple drill sleeve keeps the drill aligned when drilling into bone for fixation screws.

Catalog row `one-click-metal-curved-bone-chisel-and-triple-drill-sleeve` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: S1's text says what the two instruments are and its photos show their shapes, but no dimension, scale or alloy is given. The shapes follow the photos; every size comes from an assumed scale (a 10 mm sleeve tube and a 10 mm chisel handle) and is an estimate. The alloy is assumed (316L).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.step`](one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.step), [`one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.stl`](one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [One Click Metal showcases surgical tools made with Additive Manufacturing](https://www.metal-am.com/one-click-metal-showcases-surgical-tools-made-with-additive-manufacturing/) (Metal AM magazine, 2026-01-06) | copyrighted, cited only | text and photos read on 2026-12-18 in the Wayback copy of 2026-01-09: hospitals such as Lerdsin Hospital in Bangkok use metal AM to prototype surgical instruments, among them a curved chisel that cuts, shapes or removes bone and a triple drill sleeve that keeps drilling aligned when placing screws; photos of both (no scale). Names 316L and Ti6Al4V as the usual alloys for reusable instruments, not which one these are |
| S2 | [One Click Metal enables patient-specific implants at Lerdsin Hospital](https://www.metal-am.com/one-click-metal-enables-patient-specific-implants-at-lerdsin-hospital/) (Metal AM magazine, 2026-01-29) | copyrighted, cited only | read on 2026-12-18 in the Wayback copy of 2026-01-30: the hospital's on-site PBF-LB machine from One Click Metal, with 200 W fiber lasers |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's text names the two tools and its two photos show their shapes; no number is published. Proportions were read
   from the photos in pixels and scaled by an assumed 10 mm sleeve tube (4 px/mm) and 10 mm chisel handle (2.5 px/mm).
2. Chisel: a 12 mm knob, a 56 x 10 x 8 mm handle with two 2 mm through-slots, a 10 mm neck tapering to a 7.2 x 2.5 mm
   blade, straight for 50 mm and then curving down through 50 deg on a 105 mm radius; about 206 mm long.
3. Sleeve: a 72 mm tube, 10 mm across with a 7.2 mm bore open at the tip, a 13.8 mm collar, a 9 mm middle sleeve with a
   12 mm collar, and a 5.5 mm rod ending in a 7.5 mm knob, 103 mm in all. A 4.5 mm handle leaves the second collar, runs
   18 mm out from the axis and then 47 mm at 60 deg toward the knob end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_od` | 10 mm | est.: outer sleeve diameter (assumed; it sets the sleeve photo's scale at 4 px/mm) | +-3 mm |
| `tube_id` | 7.2 mm | est.: outer sleeve bore, open at the tip in S1's photo | +-2 mm |
| `tube_len` | 72 mm | S1 photo, est. scale: outer tube 288 px at 4 px/mm | +-20 mm |
| `collar_a_d` | 13.8 mm | S1 photo, est. scale: 55 px | +-4 mm |
| `collar_b_d` | 12 mm | S1 photo, est. scale: 48 px | +-4 mm |
| `rod_d` | 5.5 mm | S1 photo, est. scale: inner rod 22 px | +-2 mm |
| `knob_d` | 7.5 mm | S1 photo, est. scale: knob 30 px | +-2 mm |
| `handle_d` | 4.5 mm | S1 photo, est. scale: handle 18 px | +-1.5 mm |
| `handle_len` | 47 mm | S1 photo, est. scale: long arm about 190 px after a 12 mm stub | +-15 mm |
| `handle_deg` | 60 deg | S1 photo: long arm at roughly 60 deg to the sleeve axis, toward the knob end | +-15 deg |
| `ch_handle_w` | 10 mm | est.: chisel handle width (assumed; it sets the chisel photo's scale at 2.5 px/mm) | +-3 mm |
| `ch_handle_t` | 8 mm | est.: chisel handle thickness (the photo shows one face) | +-3 mm |
| `ch_handle_len` | 56 mm | S1 photo, est. scale: handle 140 px | +-15 mm |
| `slot_w` | 2 mm | S1 photo, est.: two long slots side by side along the handle | +-0.7 mm |
| `blade_w` | 7.2 mm | S1 photo, est. scale: blade 18 px | +-2.5 mm |
| `blade_t` | 2.5 mm | est.: blade thickness (not visible in the photo) | +-1 mm |
| `blade_straight` | 50 mm | S1 photo, est. scale: straight blade 125 px | +-15 mm |
| `blade_arc_r` | 105 mm | S1 photo, est. scale: blade curves through about 50 deg over 230 px | +-35 mm |
| `blade_arc_deg` | 50 deg | S1 photo: the blade turns through about 50 deg | +-12 deg |

## What the evidence pins down

- a curved bone chisel and a triple drill sleeve, LPBF instruments that hospitals such as Lerdsin Hospital prototype with One Click Metal machines (S1)
- their shapes (S1 photos): a knobbed chisel handle with two long slots and a blade that curves along its length; a long open tube with two collars, a knobbed inner rod and a bent side handle
- Lerdsin's on-site PBF-LB machine has 200 W fiber lasers (S2)

## Still guessed

- all dimensions
- alloy
- the blade's cutting bevel (not drawn)
- how the sleeve's parts nest inside the outer tube
- the chisel handle's cross-section
- **Plausible, not from evidence:** every dimension, from the assumed scales
- **Plausible, not from evidence:** 316L as the alloy
- **Plausible, not from evidence:** the sleeve read as three nested parts (outer tube, a collared middle sleeve and a knobbed inner rod), fused into one body here
- **Plausible, not from evidence:** the chisel blade curving in its thickness plane
- **Plausible, not from evidence:** the two instruments are drawn 35 mm apart in one file; they are separate parts

## Model and FT-1

- Bounding box 206.4 × 102.0 × 45.2 mm, volume 12.4 cm³ (98.7 g in 316L by handbook density; 33.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.243x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.243 (up axis z, height 45.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.173 (up axis z, height 45.21 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.101 (up axis z, height 45.21 mm)
- Fine features: smallest wall 0.341 mm at 0.243 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.487 mm at 0.243 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the chisel's slotted handle (56 x 10 x 8 mm) or the sleeve's first 40 mm of tube, each lying flat on the T3 plate

## Printing it on FT-1

Neither instrument fits FT-1 whole: the chisel is about 206 mm long and the sleeve with its handle about 110 x 68 mm.
The chisel's slotted handle (56 x 10 x 8 mm, without its knob) fits the T3 plate lying flat and tests the 2 mm slots and
webs; the sleeve's first 40 mm of tube (10 mm across) fits it too and tests the 1.4 mm tube wall and the 7.2 mm bore.
316L is a stand-in for an alloy S1 does not name.
