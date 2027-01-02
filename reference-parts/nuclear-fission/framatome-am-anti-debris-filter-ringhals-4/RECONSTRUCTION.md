# 3D-printed anti-debris filter on a 17x17 PWR fuel-assembly bottom nozzle (Framatome with Ringhals AB, Ringhals 4): reconstruction

Debris filter on the bottom nozzle of a PWR fuel assembly: traps debris in the coolant at the base of the assembly before it can damage the fuel rods (S1).

Catalog row `framatome-am-anti-debris-filter-ringhals-4` in [`../catalog.md`](../catalog.md). Process AM, process not stated [S1] (est.: LPBF), material not stated (stainless steel assumed; 316L density used). **Fidelity D**: No dimension is public. The Framatome photo in S1 shows an assembly bottom with a finely perforated filter face, corner legs and about 25 bullet-shaped features at the 17 x 17 guide-tube positions, but the caption does not say the pictured filter is the printed one. The size is the standard 17 x 17 nozzle envelope (S4) and the lattice is from S3; the perforation and thickness are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`framatome-am-anti-debris-filter-ringhals-4.step`](framatome-am-anti-debris-filter-ringhals-4.step), [`framatome-am-anti-debris-filter-ringhals-4.stl`](framatome-am-anti-debris-filter-ringhals-4.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Framatome installs 3D-printed components at Ringhals NPP (news item)](https://neimagazine.com/?p=92290) (Nuclear Engineering International, 2025-01-06) | copyrighted, cited only | Ringhals 4, anti-debris filters, started September 2024, multi-year program, annual inspections, ECM conventional route, Framatome photo |
| S2 | [Expanding nuclear power layer by layer](https://www.ri.se/en/expanding-nuclear-power-layer-by-layer) (RISE Research Institutes of Sweden, 2024) | copyrighted, cited only | filters in four fuel bundles at Ringhals 4, mounted on bottom nozzle, about five-year fuel cycle |
| S3 | [BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 17x17 assemblies)](https://github.com/mit-crpg/BEAVRS) (MIT Computational Reactor Physics Group, 2018) | MIT license (benchmark repository) | 17x17 lattice: pin pitch 1.25984 cm, assembly pitch 21.50364 cm, guide tube outer radius 0.60198 cm |
| S4 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | 17x17 overall assembly 8.426 x 8.426 in; rod pitch 0.496 in |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 214 mm square plate (the 17 x 17 nozzle envelope, S4) with a uniform field of square openings at one third of the rod pitch (S3), cut in one boolean as a rectangular array; the 25 guide-thimble and instrument cells are filled back with solid bosses carrying screw clearance holes and short collars on the inlet face, as the bullet-shaped features in Framatome's photo (S1, not committed) suggest; the corners are notched for the nozzle legs. Viewed from below (inlet side), like the photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `filter_plate_width` | 214 mm | est.: a 17 x 17 PWR bottom nozzle is about 214 mm square (S4: 8.426 in); the ~25 features in the S1 photo match 24 guide thimbles + 1 instrument tube of a 17 x 17 lattice — filter plate width | +-5 |
| `guide_tube_positions` | 25 count | est.: S1 photo count (24 guide thimbles + 1 instrument tube for 17 x 17) — guide-tube positions | +-1 |
| `filter_thickness` | 15 mm | est.: typical bottom-nozzle debris filter plate — filter thickness | +-8 |
| `pitch` | 12.598 mm | S3 (pin pitch 1.25984 cm, stated); S4 0.496 in — 17x17 rod pitch (sets the boss pattern) | +-0.01 |
| `sub_pitch` | 4.199 mm | est.: perforation drawn as a uniform grid at one third of the rod pitch (3 x 3 openings per rod cell) — perforation pitch | +-1 |
| `opening` | 2.4 mm | est.: S1 photo shows a fine, uniform perforation (~1-3 mm, row estimate); drawn as square openings — perforation opening (square) | +-1 |
| `boss_od` | 12.6 mm | est.: solid boss filling one rod cell at each guide-thimble position (S3 guide tube OD 12.04 mm) — boss diameter | +-1.5 |
| `screw_hole` | 9 mm | est.: clearance for the thimble-screw head seen as a bullet-shaped feature in the S1 photo — screw clearance hole | +-2 |
| `collar_od` | 13.6 mm | est.: raised collar around each screw hole — collar outer diameter | +-2 |
| `collar_h` | 3 mm | est.: collars stand proud of the inlet face (S1 photo: raised bosses) — collar height below the plate | +-2 |
| `leg_notch` | 32 mm | est.: corner cut-outs clear of the nozzle corner legs (S1 photo shows the legs around the filter) — corner notch size | +-8 |

## What the evidence pins down

- anti-debris filters mounted on the bottom nozzles of four fuel assemblies at Ringhals 4, in a multi-year program from September 2024 with annual visual inspections (S1, S2)
- a finely perforated filter face around about 25 features at the guide-tube positions of a 17 x 17 lattice (photo, S1)
- 17 x 17 lattice pitch 12.598 mm (S3) and nozzle envelope 8.426 in square (S4)

## Still guessed

- whether the photo shows the printed filter
- perforation size and form
- thickness (+-8 mm)
- how the filter is fixed to the nozzle
- **Plausible, not from evidence:** perforation drawn as a uniform grid of 2.4 mm square openings at one third of the rod pitch (3 x 3 per rod cell), about 2,300 openings
- **Plausible, not from evidence:** solid bosses with 9 mm screw clearance holes and 3 mm collars at the 25 guide-thimble and instrument positions
- **Plausible, not from evidence:** 15 mm plate thickness and 32 mm corner notches for the nozzle legs

## Model and FT-1

- Bounding box 214.0 × 214.0 × 18.0 mm, volume 420.4 cm³ (3341.8 g in not stated (stainless steel assumed; 316L density used) by handbook density; 1122.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.22x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.137 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0796 (up axis z, height 18.0 mm)
- Fine features: smallest wall 0.395 mm at 0.22 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.527 mm at 0.22 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 3 x 3-cell patch with one guide-thimble boss (38 x 38 x 15 mm) fits D40 as is

## Printing it on FT-1

The filter is 214 mm square, beyond FT-1. A full-size 3 x 3-cell patch with a boss (38 x 38 x 15 mm) fits the D40 plate and carries the 2.4 mm openings with 1.8 mm ligaments; print it with the openings vertical. Finer real perforation (1-2 mm, est.) would be close to FT-1's powder-removal limit.
