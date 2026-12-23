# ESA miniaturized Ka-band beam-forming network breadboard (5 TX + 5 RX E-H dividers, WR-51 / WR-34): reconstruction

Beam-forming network behind a Ka-band multi-beam satellite antenna: each element splits one transmit or receive channel among the four horns of a beam's cluster. SWISSto12 and Thales Alenia Space France printed the ten elements (five transmit, five receive) as one interleaved metal block for ESA, cutting the mass from about 1.15 kg to 360-400 g (S1).

Catalog row `esa-ka-band-beamforming-network-breadboard` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material AlSi10Mg. **Fidelity D**: ESA's project page states the element count (5 TX, 5 RX, interleaved), the element type (a hybrid E-H divider feeding a 4-horn cluster), the common-port waveguides (WR-51 TX, WR-34 RX, so those cross-sections are exact) and the mass (360-400 g) (S1, S2); no photo, drawing or size is public, so the cell layout, pitches and block size are plausible. The drawn block weighs about 390 g in AlSi10Mg, inside the stated range.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`esa-ka-band-beamforming-network-breadboard.step`](esa-ka-band-beamforming-network-breadboard.step), [`esa-ka-band-beamforming-network-breadboard.stl`](esa-ka-band-beamforming-network-breadboard.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Miniaturised Ka Band Beam Forming Networks Using Additive Manufacturing Techniques](https://resilience.esa.int/?p=18496) (ESA (ARTES project page; SWISSto12 S.A., Thales Alenia Space - France), 2021) | copyrighted, cited only (project summary; no figures used) | stated: a breadboard of 5 TX and 5 RX BFN elements, interleaved to shrink the footprint; each element a hybrid E-H divider (a 5-port device), each beam made by a cluster of 4 horns, 2 antennas; common ports standard WR51 (TX) and WR34 (RX); SLM, all-metal monolithic; 360-400 g vs about 1.15 kg conventional |
| S2 | [Rectangular waveguide standards: WR-51 (15-22 GHz) inner 12.954 x 6.477 mm; WR-34 (22-33 GHz) inner 8.636 x 4.318 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard (EIA), n/a) | standard dimensions (cited only) | guide cross-sections of the TX and RX networks |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1): 5 TX and 5 RX elements, interleaved; each a hybrid E-H divider, one common port to four horns; common
   ports WR51 (TX) and WR34 (RX); 360-400 g, one SLM part.
2. Each element is drawn as a two-level divider in its own guide size (S2): the common port enters through the floor,
   splits along X, rises and splits along Y, and four output stubs leave through the top face at a 16 mm (TX) or
   11 mm (RX) pitch (about one wavelength at 20 and 30 GHz).
3. Ten 31 mm square cells in a 5 x 2 checkerboard (TX and RX alternating), 22 mm tall: 155 x 62 x 22 mm. The
   AlSi10Mg mass of this block, about 390 g, is inside the stated 360-400 g: a check on the envelope,
   not proof of it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tx_a` | 12.954 mm | S2 WR-51 inner width; S1 names WR51 for the TX common port (stated) | standard |
| `tx_b` | 6.477 mm | S2 WR-51 inner height | standard |
| `rx_a` | 8.636 mm | S2 WR-34 inner width; S1 names WR34 for the RX common port (stated) | standard |
| `rx_b` | 4.318 mm | S2 WR-34 inner height | standard |
| `n_tx` | 5 count | S1 (stated) | exact |
| `n_rx` | 5 count | S1 (stated) | exact |
| `n_out` | 4 count | S1: each beam from a cluster of 4 horns, each element a 5-port E-H divider (stated) | exact |
| `tx_pitch` | 16 mm | est.: TX output pitch, about one wavelength at 19-20 GHz and room for WR-51 side by side | +-3 |
| `rx_pitch` | 11 mm | est.: RX output pitch, about one wavelength at 28-30 GHz | +-2 |
| `cell` | 31 mm | est.: square cell per element (TX divider plus 1 mm walls); RX cells drawn the same size so the two kinds interleave as a checkerboard | +-5 |
| `height` | 22 mm | est.: floor, first split, second splits and output stubs stacked with 1.5-3 mm walls; chosen with the cell size so the block's mass falls in S1's 360-400 g | +-5 |
| `floor` | 3 mm | est.: floor around the common ports (flange face) | +-1 |
| `web` | 1.5 mm | est.: wall between the two divider levels | +-0.5 |
| `mass_stated` | 380 g | S1: 360-400 g (stated); the model's AlSi10Mg mass is checked against it | +-20 |

## What the evidence pins down

- 5 TX and 5 RX elements, interleaved, each a 5-port hybrid E-H divider feeding 4 horns (S1)
- common ports WR-51 (TX) and WR-34 (RX) (S1), so 12.954 x 6.477 mm and 8.636 x 4.318 mm (S2)
- mass 360-400 g against about 1.15 kg conventional; one monolithic SLM part (S1)

## Still guessed

- the real layout and envelope
- the output interfaces to the horns
- mounting features
- **Plausible, not from evidence:** the 5 x 2 checkerboard layout and the 31 mm square cells (S1 says only that TX and RX elements are interleaved)
- **Plausible, not from evidence:** output pitches, the two-level divider routing and the 1.5-3 mm walls
- **Plausible, not from evidence:** the output guides drawn in the same size as each element's common port
- **Plausible, not from evidence:** AlSi10Mg (S1 says all-metal, SLM)

## Model and FT-1

- Bounding box 155.0 × 62.0 × 22.0 mm, volume 146.1 cm³ (390.1 g in AlSi10Mg by handbook density; 390.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.229 (up axis y, height 62.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.133 (up axis y, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: one TX and one RX cell side by side, cut 11 mm tall from the floor (62 x 31 x 11 mm, common ports and the first split), on the T3 plate

## Printing it on FT-1

The block is 155 x 62 x 22 mm: longer and deeper than the T3 plate (108 x 47 mm usable) and taller than its 11 mm
builds. Full-size option: two cells (one TX, one RX) cut 11 mm tall from the floor, which holds the WR-51 and WR-34
common ports and the first split (6.5 and 4.3 mm tall channels with 1.5-3 mm walls). Ka-band losses need smooth walls
(roughness well under 1 um); as-printed walls are rougher, so use the print for geometry and powder removal, and
plate or smooth for RF.
