# ITER ICRF antenna: full-scale strap prototype, laser powder-bed fused in 316L (stand-in): reconstruction

Radiating current strap of ITER's ICRF heating antenna: carries the RF current that launches waves into the plasma, cooled by internal water channels against RF losses, plasma radiation and neutron heating.

Catalog row `iter-icrf-slm-316l-antenna-strap-prototype` in [`../catalog.md`](../catalog.md). Process L-PBF ("Sintering Laser Melting"), material 316L. **Fidelity D**: S1 gives the process, the 316L powder, 'full-scale' and an unscaled photo, but no dimension; the model is a stand-in with the photo's layout, a 220 mm width from a 2008 design scan (S3) and S2's 9 mm channel size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `iter-icrf-slm-316l-antenna-strap-prototype.step` and `iter-icrf-slm-316l-antenna-strap-prototype.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The ITER ICRF System: Latest Technological Developments, Coupling Studies and Compatibility with High Z Wall (29th IAEA Fusion Energy Conference, FEC 2023, synopsis)](https://conferences.iaea.org/event/316/contributions/29371/attachments/15525/25419/v1.0_IAEA-FEC-2023_W-Helou_Synopsis.pdf) (ITER Organization, with LPP-ERM/KMS, IPP, Politecnico di Torino, CEA IRFM, ITER India and CCFE, 2023) | copyrighted, cited only | a full-scale strap has been built by additive manufacturing (Sintering Laser Melting process, 316L powder) and successfully tested under high vacuum at elevated temperatures and high heat fluxes; fig. 2 shows it under geometrical inspection; antennas of 6 poloidal x 4 toroidal straps in triplets, 40-55 MHz CW, 45 kV peak; final design review planned for the second half of 2026 |
| S2 | [Thermal design of ITER ICH antenna straps (UKAEA preprint UKAEA-CCFE-PR(21)74, submitted to Fusion Engineering and Design)](https://scientific-publications.ukaea.uk/wp-content/uploads/UKAEA-CCFE-PR2174.PDF) (Culham Centre for Fusion Energy (UKAEA), Fusion for Energy, 2021) | UKAEA preprint, cited only | strap surface heat flux 29-245 kW/m2 (PDR) and 56-74 kW/m2 (v12a); 0.35 MW/m2 maximum on the antenna front face; 2.29 MW/m3 neutron heating in the straps; water at 83.5 C mean flow temperature, 5 MPa on the channel walls, 3 kg/s; 4 channels of 22 mm (PDR) or 28 channels of 9 mm with 1 mm walls (v12a); 316L(N) or Inconel 625; SDC-IC, 30,000 normal-operation cycles and 830 category II events |
| S3 | [Recent Progress in 3D Electromagnetic Modeling of the ITER ICRH Antenna (35th EPS Conference on Plasma Physics, P-4.107)](https://lac913.epfl.ch/epsppd3/2008/pdf/P4_107.pdf) (LPP-ERM/KMS (Royal Military Academy, Brussels), 2008) | conference paper, cited only | strap widths of 170-280 mm compared; one case with a lofted transition and a 220 mm strap |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Stand-in after the photo in S1 (fig. 2): a 220 x 300 x 24 mm strap plate with two 40 mm edge bars that stand 16 mm proud of its face and end 30 mm past its top in half-round ends; behind it, a 160 mm feeder tube (8 mm wall, open at the top) whose lower end lofts into a flat foot on the plate's back. One row of 9 mm channels at 11 mm pitch runs the length of the plate, open at both ends. Only the 220 mm width (a 2008 design value, S3) and the 9 mm channel size (S2) come from sources.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 220 mm | est.: S3's 220 mm strap width in a 2008 design scan (the prototype's width is not published) | +-50 |
| `length` | 300 mm | est.: strap plate length (not published) | +-80 |
| `plate_t` | 24 mm | est.: plate thickness, enough for 9 mm channels (not published) | +-8 |
| `bar_w` | 40 mm | est.: width of each raised, round-ended edge bar (fig. 2 of S1; no scale) | +-15 |
| `bar_proud` | 16 mm | est.: how far the edge bars stand proud of the plate face | +-8 |
| `bar_over` | 30 mm | est.: how far the edge bars run past the plate's end | +-15 |
| `chan_d` | 9 mm | S2: 9 mm cooling channels in the 2021 strap design (count and layout here assumed) | +-4 |
| `chan_pitch` | 11 mm | S2: 9 mm channels with 1 mm walls, so an 11 mm pitch in one row (est.) | +-3 |
| `tube_od` | 160 mm | est.: feeder tube outer diameter (fig. 2 of S1; no scale) | +-40 |
| `tube_wall` | 8 mm | est.: feeder tube wall | +-4 |
| `tube_gap` | 30 mm | est.: gap between the plate's back face and the feeder tube | +-20 |
| `loft_bot` | 40 mm | est.: height where the lofted transition meets the plate | +-20 |
| `loft_top` | 150 mm | est.: height where the lofted transition becomes the round tube | +-40 |

## What the evidence pins down

- a full-scale ITER ICRF strap printed by laser powder-bed fusion from 316L powder (S1)
- tested under high vacuum at elevated temperature and high heat flux (S1)
- the general layout in fig. 2 of S1: a flat strap with two raised, round-ended edge bars, and a hollow round tube behind it joined to the strap by a curved transition
- the loads and coolant conditions for the ITER straps (S2)

## Still guessed

- every dimension (S3's 220 mm width is from a 2008 design scan, not the prototype)
- the internal cooling channels: their number, size, layout and routing (S2's 9 mm is one design's)
- the shape of the transition and how the strap mounts to the housing and four-port junction
- **Plausible, not from evidence:** a 220 mm wide, 300 mm long, 24 mm thick strap plate
- **Plausible, not from evidence:** two 40 mm edge bars standing 16 mm proud and running 30 mm past the plate's end, with round ends
- **Plausible, not from evidence:** a 160 mm feeder tube with an 8 mm wall behind the plate, joined by a lofted transition
- **Plausible, not from evidence:** one row of 9 mm channels at 11 mm pitch through the plate

## Model and FT-1

- Bounding box 220.0 × 230.0 × 330.0 mm, volume 3827.7 cm³ (30429.9 g in 316L by handbook density; 10219.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0682x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.05 (up axis x, height 220.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0682 (up axis x, height 220.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0535 (up axis y, height 229.98 mm)
- Fine features: smallest wall 0.136 mm at 0.0682 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.614 mm at 0.0682 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 10 mm slice across the plate: one edge bar and five cooling channels

## Printing it on FT-1

About 220 x 230 x 330 mm, so it does not fit FT-1 whole. A full-size 10 mm slice across the plate is cut (print/): one edge bar and five 9 mm channels with 2 mm webs, printed with the channels vertical. It tests thin webs between round channels next to a thick bar, in 316L like the prototype; the sizes are stand-ins.
