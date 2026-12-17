# Hollow propeller blade demonstrator No. 2 (half scale, 1.5 m high), WAAM duplex stainless steel, 8-dof cell (Naval Group, Centrale Nantes, RAMSSES): reconstruction

Proof-of-concept blade for a monobloc propeller with hollow blades, lighter and quieter than a solid cast one; here printed as one blade (S1, S3).

Catalog row `naval-group-ecn-ramsses-hollow-blade-1p5m` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), duplex stainless filler G 22 9 3 NL, 1.5 m blade, material Duplex 2205. **Fidelity D**: S1-S3 give the blade height, scale, process, filler and the design wall thickness at full scale, but no drawing with dimensions; the outline is a Wageningen-B-like blade of the scaled 7.5 m propeller (5 blades, EAR 0.8), so the form class is right and the section details are guessed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `naval-group-ecn-ramsses-hollow-blade-1p5m.step` and `naval-group-ecn-ramsses-hollow-blade-1p5m.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hollow propeller blade by WAAM, Naval Group and Centrale Nantes (RAMSSES)](https://arxiv.org/abs/2609.17104) (Centrale Nantes / GeM; Naval Group Research; J. Laser Manuf. Process. 2021, 2021) | copyrighted, cited only | Fig. 1 monobloc propeller with hollow blades, 7.5 m diameter; WAAM in one setup on an 8-dof cell; blade No. 2 at half scale, 1.5 m high, torch kept vertical by the 8-dof cell, deviation maps of both faces |
| S2 | [Design of hollow propeller blades (SIREHNA, Naval Group)](https://zenodo.org/records/2635190/files/paperSMP19_final.pdf) (SIREHNA; Naval Group, Smart Ship Technology / SMP 2019, 2019-05) | copyrighted, cited only | hollow-blade design rules at full scale: wall 115 mm at the root, 30 mm at 0.7R, minimum 10 mm, 20 mm near the tip; KCS reference propeller (5 blades, P/D about 1, EAR 0.8); Fig. 7 hollow blade on a flat-plate root |
| S3 | [Naval Group and Centrale Nantes print the world's first hollow propeller blade](https://research.ec-nantes.fr/en/reinvent-engineering/naval-group-and-centrale-nantes-print-the-worlds-first-hollow-propeller-blade) (Ecole Centrale de Nantes, 2019-04-15) | copyrighted, cited only | demonstrator at 1/3 scale, about 1 m high, about 300 kg (blade No. 1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

blade_loft from the shared library gives the outer surface (D 3750 mm, 5 blades, root at 0.2R so the span is about 1.5 m, as in S1/S3). A cavity is lofted through the same stations, inset by the S2 wall rule (115 mm root, 30 mm at 0.7R, 20 mm tip at full scale, here scaled by 0.5) on both faces and by a larger amount at the edges, then cut from the blade and a flat root plate. Cavity volume about 20 dm3.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D_full` | 7500 mm | S1 Fig. 1: 7.5 m diameter container-ship propeller (S2 uses a 7.9 m KCS) | +-5 % |
| `scale` | 0.5 mm | S1: 0.5 downscale of a 7.5 m propeller; 3750 mm propeller | stated |
| `D` | 3750 mm | D_full x scale | +-5 % |
| `blades` | 5 count | S2: KCS propeller has 5 blades | stated |
| `height` | 1500 mm | S1: 1.5 m high (our model: 0.985R - 0.2R = about 1.47 m) | +-5 % |
| `pitch_ratio` | 0.997 mm | est.: KCS reference propeller P/D (S2 names the KCS but not its pitch in the row) | +-0.1 |
| `bar` | 0.8 mm | est.: KCS expanded area ratio 0.8 | +-0.1 |
| `skew` | 10 deg | est.: moderate skew of a container-ship propeller | +-8 |
| `wall_root` | 57.5 mm | S2: design wall 115 mm at the root at full scale, scaled | +-30 % |
| `wall_07` | 15 mm | S2: 30 mm at 0.7R at full scale, scaled | +-30 % |
| `wall_tip` | 10 mm | S2: 20 mm near the tip at full scale, scaled (minimum 10 mm) | +-30 % |
| `plate_t` | 45 mm | S2 Fig. 7 shows a flat-plate root; thickness est. | +-40 % |

## What the evidence pins down

- a hollow blade, 1.5 m high, the half of a 7.5 m container-ship propeller (S1, S3)
- WAAM with a duplex stainless filler; blade built on a flat plate in one setup (S1, S2)
- wall 115 mm at the root to 30 mm at 0.7R and 20 mm near the tip at full scale, minimum 10 mm (S2)

## Still guessed

- blade outline, pitch, skew and section thickness
- cavity shape (assumed centered, rounded edges)
- how the cavity opens at the root
- **Plausible, not from evidence:** the blade's chord, thickness, skew and pitch (a B-series-like blade, not Naval Group's design)
- **Plausible, not from evidence:** a closed internal cavity of the stated wall thickness, with edge thickening
- **Plausible, not from evidence:** flat root plate size and thickness
- **Plausible, not from evidence:** Duplex 2205 as the closest density (filler G 22 9 3 NL is a 22Cr 9Ni 3Mo duplex)

## Model and FT-1

- Bounding box 928.6 × 1181.6 × 1516.1 mm, volume 101400.7 cm³ (790925.4 g in Duplex 2205 by handbook density; 270739.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0162x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0118 (up axis x, height 928.59 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0162 (up axis x, height 928.59 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0125 (up axis y, height 1181.61 mm)
- Fine features: smallest wall 0.243 mm at 0.0162 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.648 mm at 0.0162 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm tangential slice through the blade wall at 0.7R (about 100 x 40 mm) fits T3 and tests the 3-10 mm wall and edge

## Printing it on FT-1

The blade is about 1.5 m high; it does not fit FT-1. Print a section at 0.7R: the wall there is about 15 mm and the cavity fills the middle, showing how thin hollow walls print. Mass reduction from hollowing is S1's 34% (blade No. 1).

## Notes

Distinct from demonstrator No. 1 (1 m, 6-dof robot, 34 % mass reduction). The model's cavity is closed; the real blades presumably open at the root plate to drain powder or for inspection (not stated).
