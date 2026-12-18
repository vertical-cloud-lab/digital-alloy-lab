# Custom titanium canal earmold / CIC shell, 0.45 mm wall (Hoerluchs, Ti-6Al-4V): reconstruction

Seals and holds a hearing-aid receiver or sound tube in the ear canal; the 0.4 to 0.5 mm titanium wall leaves more room for the receiver than a resin earmold (S1, S2).

Catalog row `hoerluchs-trumpf-ti64-laser-printed-titanium-earmold` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: S1 and S2 state wall thicknesses of 0.4 to 0.5 mm, S3 says Ti-6Al-4V on a TRUMPF TruPrint 1000; every earmold is patient-specific. The outline here is a typical adult canal earmold (about 20 mm long) with a 0.45 mm wall, a 1.5 mm sound bore and an open concha end, all estimates: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`hoerluchs-trumpf-ti64-laser-printed-titanium-earmold.step`](hoerluchs-trumpf-ti64-laser-printed-titanium-earmold.step), [`hoerluchs-trumpf-ti64-laser-printed-titanium-earmold.stl`](hoerluchs-trumpf-ti64-laser-printed-titanium-earmold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Titanium earmoulds](https://hoerluchs.com/en/?p=24184) (Hörluchs (maker page), 2026) | copyrighted | product lines, in-house 3D laser production, wall thickness, ISO 13485, lead time; 0.4 and 0.5 mm wall values used |
| S2 | [Titan-Otoplastiken (product flyer)](https://www.euha.org/content/uploads/2022/03/horlichs-titan-otoplastiken.pdf?x72458) (Hörluchs, distributed via EUHA, 2021) | copyrighted | wall thickness, in-house titanium line, CIC shells for Signia Active Pro, titanium ITE power shells, Smart Socket |
| S3 | [Custom earmoulds (example part)](https://www.trumpf.com/en_GB/solutions/example-parts/custom-earmoulds/) (TRUMPF, ) | copyrighted | read on 2026-12-18 in the Wayback copy of 2025-09-07 (the live page blocks the runner): Ti6Al4V, created by Hörluchs, TruPrint 1000, printed walls half as thick as plastic earmolds |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give the wall (0.4 to 0.5 mm), S3 the alloy; the shape of a real earmold comes from each ear scan.
2. A generic canal is lofted through elliptical sections (five stations, densified to 13) along a gently bent axis (6 x 5 mm tip, 8 x 6 mm first
   bend, widening to a 14 x 10 mm concha bowl at 17 mm, 20 mm long).
3. The cavity is a second loft of the same sections 0.45 mm smaller, which leaves the large end open; a 1.5 mm bore
   goes through the closed tip.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 0.45 mm | S1, S2 (stated): walls of 0.4 mm (CIC shells) to 0.5 mm (generally); 0.45 mm used | +-0.05 mm |
| `len` | 20 mm | est.: canal plus concha length of a typical canal earmold | +-8 mm |
| `bore` | 1.5 mm | est.: sound bore | +-0.5 mm |
| `tip_a` | 3 mm | est.: canal tip semi-axis, long (a 6 x 5 mm second-bend section of a typical adult canal) | +-0.6 mm |
| `tip_b` | 2.5 mm | est.: canal tip semi-axis, short | +-0.5 mm |
| `mid_a` | 4 mm | est.: semi-axis at the canal's first bend (8 x 6 mm) | +-0.8 mm |
| `mid_b` | 3 mm | est.: semi-axis at the first bend, short | +-0.6 mm |
| `bowl_a` | 7 mm | est.: semi-axis of the concha bowl (14 x 10 mm) | +-2 mm |
| `bowl_b` | 5 mm | est.: semi-axis of the concha bowl, short | +-1.5 mm |

## What the evidence pins down

- wall thickness 0.4 to 0.5 mm in titanium (S1, S2)
- Ti-6Al-4V on a TruPrint 1000 (S3)

## Still guessed

- every outer dimension, as each earmold is made from the patient's ear scan
- the bore size and any vent or tubing socket
- **Plausible, not from evidence:** a bent, tapering canal with elliptical sections, widening into a concha bowl
- **Plausible, not from evidence:** a closed canal tip with a 1.5 mm sound bore
- **Plausible, not from evidence:** an open large end where the receiver or tubing enters

## Model and FT-1

- Bounding box 10.8 × 13.6 × 20.0 mm, volume 0.2 cm³ (1.1 g in Ti-6Al-4V by handbook density; 0.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.02 (up axis x, height 10.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.39 (up axis x, height 10.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.933 (up axis x, height 10.83 mm)
- Fine features: none flagged
- Full-size section that fits: the whole earmold, about 11 x 14 x 20 mm, at full size on the D25 sleeve

## Printing it on FT-1

A 0.45 mm wall is just above FT-1's near-resolution limit of 0.40 mm and the 1.5 mm bore is above the 0.8 mm
hole limit, so this is a good thin-wall test. Print with the open end up (tip down) so the hollow needs no
supports; the cavity must be cleared of powder through the open end.
