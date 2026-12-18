# Huisman four-prong offshore crane hook, first WAAM prototype (80 t load test): reconstruction

Load-bearing hook for the offshore cranes of Huisman; the first WAAM crane hook prototype made with RAMLAB, before the 36 t hook installed on OOS Serooskerke (S1, S2).

Catalog row `huisman-waam-offshore-crane-hook-80t-prototype` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), material HSLA steel. **Fidelity D**: S1 to S4 give 'four-prong', the 80 t load test, a weight of 1 t and a span of 1 m (S4), but no other dimension and no photo that was scaled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `huisman-waam-offshore-crane-hook-80t-prototype.step` and `huisman-waam-offshore-crane-hook-80t-prototype.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huisman applies 3D printing technique to crane hook](https://offshore-mag.com/articles/2018/01/huisman-applies-3d-printing-technique-to-crane-hook.html) (Offshore magazine, 2018-01-16) | copyrighted, cited only | 'large four-prong hook', WAAM, printed weight close to 1,000 kg; photo 'Huisman 3D printed offshore crane hook' |
| S2 | [Huisman installs first 3D printed crane hook on offshore vessel](https://3dprintingindustry.com/news/huisman-installs-first-3d-printed-crane-hook-on-offshore-vessel-155154/) (3D Printing Industry, 2019-05-09) | copyrighted, cited only | 10-ton prototype hook taking 80 t in the load test; RAMLAB cross-section of a prong |
| S3 | [Huisman and RAMLAB initiate consortium to produce world's heaviest 3D printed steel crane hook](https://jpt.spe.org/huisman-and-ramlab-initiate-consortium-produce-worlds-heaviest-3d-printed-steel-crane-hook) (JPT / SPE, 2018-06-10) | copyrighted, cited only | 80 t SWL hook; the rendering there is of a later hollow hook |
| S4 | [Possible applications of additive manufacturing technologies in shipbuilding: a review (Ziolkowski and Dyl), Machines 8(4):84](https://doi.org/10.3390/machines8040084) (MDPI, 2020-11-27) | CC BY 4.0 | section 4.1: the RAMLAB hook for Huisman 'had four arms with a span of 1 m and its weight was 1 t', with empty spaces modeled in its interior (a hollow shell), made with DNV GL, Bureau Veritas and ABS; Fig. 10 shows a hook in its first layers (no scale) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A hub with a pin hole and four prongs, each a round bar swept along a spline that goes out, down and back in (its bottom turn follows a circle of about 115 mm radius, wider than the 85 mm bar radius, so the sweep does not fold over itself), rotated 90 deg between prongs. The reach is set so the prongs span about 1 m, the one dimension published (S4); the drop is scaled with it, and the prong diameter keeps the solid model near 0.8 t (S4 gives 1 t for the real, partly hollow hook).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 1000 kg | S1 text: printed weight close to 1,000 kg; S4: 'its weight was 1 t' (S2 calls it a 10-ton prototype) | +-20 % |
| `swl` | 80 t | S3: 80 t (load test of the prototype) | stated |
| `hub_d` | 300 mm | est.: central hub about 2x the prong diameter | +-30 % |
| `hub_h` | 260 mm | est.: hub height | +-30 % |
| `eye_d` | 110 mm | est.: pin hole for the shackle, across the hub | +-30 % |
| `prong_d` | 170 mm | est.: solid prongs about as heavy as the 1 t hook allows at a 1 m span (S4 says the real interior is hollow, so its prongs are likely fatter) | +-30 % |
| `span` | 1000 mm | S4: 'four arms with a span of 1 m' | stated (rounded) |
| `reach` | 420 mm | set so the four prongs span about 1.0 m (S4) | +-5 % |
| `drop` | 727 mm | est.: scaled with the reach from the earlier 0.9 m drop, keeping the prong shape | +-30 % |

## What the evidence pins down

- four-prong hook, WAAM in steel, load tested to 80 t (S1, S2, S3)
- printed weight close to 1,000 kg (S1), 1 t (S4)
- four arms with a span of 1 m (S4)

## Still guessed

- the form of the prongs (a four-prong grapple is assumed)
- all sizes but the span
- internal structure (hollow per S4, not modeled)
- **Plausible, not from evidence:** four round-section prongs curved out, down and in, on a cylindrical hub
- **Plausible, not from evidence:** a single cross pin hole through the hub
- **Plausible, not from evidence:** all diameters and the drop (0.73 m)
- **Plausible, not from evidence:** solid prongs (S4: the real hook has empty spaces in its interior)
- **Plausible, not from evidence:** steel grade (S1: high-grade tensile steel)

## Model and FT-1

- Bounding box 1023.6 × 1023.6 × 932.5 mm, volume 97295.1 cm³ (763766.5 g in HSLA steel by handbook density; 259777.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0161x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0118 (up axis z, height 932.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0161 (up axis z, height 932.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0161 (up axis z, height 932.53 mm)
- Fine features: none flagged
- Full-size section that fits: a 170 mm prong cross-section is too big for FT-1 at full size; print the whole hook scaled to fit T3 or D40

## Printing it on FT-1

Full size is about 1.02 x 1.02 x 0.93 m. On FT-1 print the whole hook at about 0.016x on D40 as a shape demonstrator.

## Notes

Mass and SWL are inconsistent across sources (see the catalog row); the model follows S1's 1,000 kg. The later 36 t hook is a separate row.
