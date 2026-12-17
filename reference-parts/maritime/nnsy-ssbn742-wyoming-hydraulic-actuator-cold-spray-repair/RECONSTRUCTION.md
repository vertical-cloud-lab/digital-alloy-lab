# Hydraulic actuator of USS Wyoming (SSBN 742): typical cylinder with end caps, rod and clevis eye, and a cold-spray repair band on the rod (repair, not a new part): reconstruction

Hydraulic actuator of an Ohio-class submarine (function not stated, treated as non-nuclear, est.); an existing part returned to service by cold spray (S1).

Catalog row `nnsy-ssbn742-wyoming-hydraulic-actuator-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process Cold spray additive repair of an existing actuator (S1), material 17-4PH. **Fidelity D**: S1 says only that a hydraulic actuator was repaired by cold spray (replacement lead time over 10 months); no image, dimension, alloy or repair location is published, so the actuator is a typical cylinder with a rod and clevis.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nnsy-ssbn742-wyoming-hydraulic-actuator-cold-spray-repair.step` and `nnsy-ssbn742-wyoming-hydraulic-actuator-cold-spray-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Eye on Innovation: The coolest team brings cold spray to NNSY](https://www.navy.mil/Press-Office/News-Stories/display-news/Article/2239797/eye-on-innovation-the-coolest-team-brings-cold-spray-to-nnsy) (Norfolk Naval Shipyard via navy.mil, 2019-09-12) | US-gov public domain | hydraulic actuator for USS Wyoming repaired by cold spray with Penn State ARL; first shipboard component repaired this way at NNSY; replacement lead time over 10 months; NAVSEA-approved repair instruction; text only |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical double-acting cylinder stands in, visibly different from the Seawolf block actuator: barrel, two end caps with ports, piston and rod, clevis eye, and a cold-sprayed band on the rod.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `barrel_od` | 140 mm | est.: barrel of a medium hydraulic cylinder | +-40 mm |
| `barrel_id` | 100 mm | est.: cylinder bore | +-30 mm |
| `barrel_len` | 380 mm | est.: barrel length | +-120 mm |
| `cap_t` | 45 mm | est.: end cap thickness | +-15 mm |
| `cap_od` | 170 mm | est.: end cap square-ish flange diameter | +-40 mm |
| `rod_d` | 60 mm | est.: piston rod | +-20 mm |
| `rod_out` | 260 mm | est.: rod extended length beyond the cap | +-100 mm |
| `eye_od` | 100 mm | est.: clevis eye outer diameter | +-25 mm |
| `eye_bore` | 40 mm | est.: pin bore | +-12 mm |
| `eye_w` | 50 mm | est.: eye width | +-15 mm |
| `port_d` | 20 mm | est.: service ports in the end caps | +-6 mm |
| `repair_len` | 90 mm | est.: worn or scored zone on the rod restored by cold spray (S1 does not say where) | +-40 mm |
| `repair_t` | 1.5 mm | est.: build-up before machining back | +-1 mm |
| `repair_at` | 100 mm | est.: repair zone start from the rod's cap end | +-60 mm |

## What the evidence pins down

- a hydraulic actuator of USS Wyoming (SSBN 742) was repaired by cold spray with Penn State ARL, the first shipboard component repaired this way at NNSY (S1)
- traditional repair failed and a replacement took over 10 months (S1)

## Still guessed

- every dimension and the actuator's form (cylinder vs. block)
- alloy
- where the damage and repair were
- which system it serves (non-nuclear, est.)
- **Plausible, not from evidence:** a 140 mm barrel with a 100 mm bore, 380 mm long, with end caps and tie lugs
- **Plausible, not from evidence:** a 60 mm rod with a clevis eye
- **Plausible, not from evidence:** a 90 mm repair band with a 1.5 mm build-up on the rod (drawn proud; the real repair is machined flush)
- **Plausible, not from evidence:** 17-4PH as a stand-in (not stated)

## Model and FT-1

- Bounding box 820.0 × 169.8 × 170.0 mm, volume 7011.2 cm³ (54687.2 g in 17-4PH by handbook density; 18719.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0648x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0648 (up axis y, height 169.76 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0431 (up axis z, height 170.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.025 (up axis z, height 170.0 mm)
- Fine features: none flagged
- Full-size section that fits: the half section shows the piston and bore; a 39 mm ring-sector coupon of rod with the 1.5 mm layer is the useful FT-1 piece

## Printing it on FT-1

170 x 170 x 800 mm: no. A cold spray repair is not an LPBF process; the useful FT-1 piece is a full-size ring-sector coupon of rod wall with the sprayed layer, or the clevis eye at 0.4x.

## Notes

An additive repair of an existing part. Non-nuclear status is an estimate (S1 does not name the system); if the actuator turns out to serve a reactor or propulsion plant, drop it.
