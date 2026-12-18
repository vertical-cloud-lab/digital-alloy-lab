# Baker Hughes reverse-engineered refinery process-pump impeller (230 mm, closed, 3D printed metal, France): reconstruction

Impeller of a process centrifugal pump in a refinery in France, an obsolete spare recreated by scanning the original, reverse engineering the hydraulics and printing a replacement (S1).

Catalog row `baker-hughes-france-refinery-process-pump-impeller` in [`../catalog.md`](../catalog.md). Process 3D printed metal (type not stated), then machined and balanced, material Steel (grade not stated). **Fidelity D**: S1 states only the original external diameter (230 mm), the route (scan, reverse engineering, print, machine, balance) and the schedule; the scan and hydraulic analysis are not published. Eye, hub, shroud thickness, vane count and curve are a typical closed single-suction process-pump impeller of this size; the alloy is not stated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-france-refinery-process-pump-impeller.step`](baker-hughes-france-refinery-process-pump-impeller.step), [`baker-hughes-france-refinery-process-pump-impeller.stl`](baker-hughes-france-refinery-process-pump-impeller.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Process pump impeller case (Baker Hughes additive manufacturing)](https://bakerhughes.com/pt-br/node/114461) (Baker Hughes, c. 2025) | copyrighted, cited only | reverse-engineered refinery process-pump impeller, original external diameter 230 mm, 3D printed metal then machined and balanced, six weeks scan to installation vs about 120 days; design validated at Bari; scan and hydraulic analysis not published |
| S2 | [API Standard 610, Centrifugal Pumps for Petroleum, Petrochemical and Natural Gas Industries (12th ed.)](https://www.api.org/products-and-services/standards/important-standards-announcements/api-610-12th-edition) (American Petroleum Institute, 2021) | copyrighted, cited only | class of pump: closed impellers, wear rings, balancing to ISO 1940 G2.5 are typical |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the 230 mm external diameter and the route only.
2. A typical closed single-suction impeller: a 5 mm back shroud with hub and bored keyed shaft hole, a conical 5 mm front shroud with a wear-ring land at a 96 mm eye, and six backward-swept vanes of 4.5 mm that fill the gap between the shrouds (20 mm wide at the rim, 40 mm at the eye).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 230 mm | S1 (stated: original external diameter 230 mm) | +-1 |
| `eye_dia` | 96 mm | est.: about 0.42 x OD for a single-suction process pump | +-12 |
| `hub_dia` | 64 mm | est. | +-10 |
| `bore` | 40 mm | est.: shaft diameter for a pump of this size | +-10 |
| `hub_len` | 56 mm | est. | +-10 |
| `b2` | 20 mm | est.: outlet width between shrouds | +-5 |
| `b1` | 40 mm | est.: inlet width at the eye | +-8 |
| `shroud_t` | 5 mm | est.: typical cast/printed shroud | +-1.5 |
| `vane_n` | 6 count | est.: typical for a 230 mm process impeller | +-1 |
| `vane_t` | 4.5 mm | est. | +-1.5 |
| `vane_wrap` | 85 deg | est.: backward-swept wrap angle | +-20 |
| `vane_r_in` | 52 mm | est.: vane leading-edge radius | +-8 |
| `ring_od` | 116 mm | est.: front wear-ring land | +-12 |

## What the evidence pins down

- original external diameter 230 mm (S1)
- reverse-engineered from a scan, 3D printed, machined and balanced; scan to installation in six weeks against about 120 days (S1)
- refinery process pump in France; design validated at Baker Hughes Bari (S1)

## Still guessed

- every dimension except the OD
- vane count, curve and widths
- alloy
- whether it is open, semi-open or closed
- **Plausible, not from evidence:** closed impeller with 6 backward-swept vanes of 4.5 mm, wrap 85 deg
- **Plausible, not from evidence:** 96 mm eye, 64 mm hub, 40 mm bore with one keyway
- **Plausible, not from evidence:** 5 mm shrouds, 20 mm outlet width, conical front shroud
- **Plausible, not from evidence:** front wear-ring land, back-face balancing recess
- **Plausible, not from evidence:** steel alloy (not stated)

## Model and FT-1

- Bounding box 229.9 × 229.9 × 62.0 mm, volume 623.2 cm³ (4892.2 g in Steel (grade not stated) by handbook density; 1664.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.177x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.177 (up axis z, height 62.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.156 (up axis z, height 62.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0904 (up axis z, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut from the outer rim (both shrouds and one vane) on D40, or an 11 mm slab through a vane on T3, full size

## Printing it on FT-1

The impeller is 230 mm across, beyond FT-1's beds. A full-size rim sector with both shrouds and a vane fits the D40 circle
(15 mm tall covers the 30 mm rim thickness only partly, so print the section with the back shroud down). 4.5 mm vanes and
5 mm shrouds are easy for FT-1, so this is a shape benchmark and a closed-passage cleaning test, not a resolution test.
