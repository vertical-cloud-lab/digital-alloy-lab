# EU-DEMO limiter concept: LPBF W-6Ta / W lattice armor target (L6 lattice), Kh-50 plasma-pulse tested: reconstruction

Lattice armor test target for a sacrificial DEMO limiter, printed in tungsten alloys.

Catalog row `eu-demo-lpbf-tungsten-lattice-limiter-targets` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity C**: the lattice's ligament length and radius are stated in S1; the target's size is scaled from S1 fig. 3b's 10 mm scale bar, and the cell topology is drawn as a simple cubic stand-in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `eu-demo-lpbf-tungsten-lattice-limiter-targets.step` and `eu-demo-lpbf-tungsten-lattice-limiter-targets.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development and testing of an additively manufactured lattice for DEMO limiters (Nucl. Fusion 62, 036022)](https://doi.org/10.1088/1741-4326/ac486a) (UKAEA with IPP Garching; tests at NSC KIPT Kharkiv, 2022) | CC BY 4.0 | sec. 2.1 lattice parameters (L6: ligament 0.556 mm, radius 0.25 mm, aspect ratio 0.5); fig. 2 lattice faces; fig. 3b four targets in the holder with a 10 mm scale bar; sec. 2.3 Kh-50 tests and the rear calorimeter hole |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

An 11.3 mm square block, 10 mm tall, with a 2 mm solid base; above it, three orthogonal sets of 0.4 mm square pores at 0.9 mm pitch leave a simple cubic lattice of 0.5 mm struts, standing in for S1's L6 lattice. A 3 mm hole enters the base from the rear for the calorimeter.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `face` | 11 mm | est.: S1 fig. 3b, face diagonal about 15 mm against the 10 mm scale bar | +-1.5 |
| `height` | 10 mm | est.: S1 calls them lattice cubes; height not stated | +-3 |
| `strut` | 0.5 mm | S1 sec. 2.1: L6 ligament radius 0.25 mm, drawn as 0.5 mm square struts | +-0.05 |
| `pitch` | 0.9 mm | est.: about 12 cells across the face in S1 fig. 3b (L6 ligament length 0.556 mm) | +-0.2 |
| `base` | 2 mm | est.: solid base that carries the calorimeter hole (S1 sec. 2.3) | +-1 |
| `hole_d` | 3 mm | est.: rear calorimeter hole; size not stated | +-1 |

## What the evidence pins down

- LPBF W-6 wt% Ta and pure W lattice targets, L6 lattice: 0.556 mm ligaments of 0.25 mm radius (S1)
- Kh-50: five 0.25 ms pulses at each of 1.8, 2.3 and up to 3 MJ/m2, 500 C base temperature (S1)

## Still guessed

- the cell topology
- the target's outer size (+-15 %)
- the base and hole
- **Plausible, not from evidence:** simple cubic lattice of 0.5 mm square struts at 0.9 mm pitch (the real L6 cell differs)
- **Plausible, not from evidence:** 2 mm solid base with a 3 mm calorimeter hole
- **Plausible, not from evidence:** 10 mm height

## Model and FT-1

- Bounding box 11.3 × 11.3 × 10.0 mm, volume 0.9 cm³ (16.8 g in W by handbook density; 2.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.5 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.33 (up axis x, height 11.3 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole target

## Printing it on FT-1

Fits FT-1 whole at full size (11 x 11 x 10 mm on D25 or T3). The 0.5 mm struts and 0.4 mm pores sit at FT-1's resolution, which is the point: it shows how far a laser lattice of this scale holds its shape.
