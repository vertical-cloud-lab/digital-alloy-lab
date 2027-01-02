# Zimmer Biomet TiTHON staple with OsseoTi, 20 mm bridge, 15 mm legs (AM Ti-6Al-4V): reconstruction

Bridges a small-bone fusion or osteotomy in the hand or foot: its two legs are driven into the bone on either side of the joint or cut and the bridge holds them together while the bone grows into the porous section.

Catalog row `zimmer-biomet-tithon-staple-osseoti` in [`../catalog.md`](../catalog.md). Process additive manufacturing (OsseoTi; process not named in S1), material Ti-6Al-4V. **Fidelity B**: bridge width and leg length are stated sizes (S1); the sections and the porous region's location are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zimmer-biomet-tithon-staple-osseoti.step`, `zimmer-biomet-tithon-staple-osseoti.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K151615, TiTHON Staple with OsseoTi Technology](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K151615.pdf) (US FDA (510(k) summary), 2015-10-02) | US-gov public record | 510(k) summary: bridge widths 15, 20, 25 mm and leg lengths 7, 10, 15, 20 mm; Ti-6Al-4V OsseoTi construct |
| S2 | [OsseoTi Porous Metal Technology](https://www.zimmerbiomet.com/medical-professionals/common/our-science/osseoti-porous-metal.html) (Zimmer Biomet, 2026) | copyrighted, cited only | OsseoTi in general: 3D printed with solid and porous regions; pore size and porosity |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bridge box with rounded ends; each leg a cylinder with a conical tip and a thicker sleeve (the porous region) under the bridge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bridge` | 20 mm | S1 (stated widths 15, 20, 25 mm); taken as the bridge's overall length | exact |
| `leg_len` | 15 mm | S1 (stated leg lengths 7, 10, 15, 20 mm); from the bridge underside to the tip | exact |
| `bridge_h` | 2.5 mm | est.: bridge height (research hints) | +-0.8 |
| `bridge_w` | 3 mm | est.: bridge depth front to back | +-1 |
| `leg_d` | 2 mm | est.: solid leg diameter (research hints) | +-0.5 |
| `sleeve_d` | 2.8 mm | est.: diameter over the porous OsseoTi sleeve | +-0.5 |
| `sleeve_len` | 7 mm | est.: porous sleeve length below the bridge (location not published) | +-3 |
| `tip_len` | 2.5 mm | est.: conical tip | +-1 |

## What the evidence pins down

- 20 mm bridge, 15 mm legs (S1)
- OsseoTi pore size and porosity for OsseoTi in general (S2)

## Still guessed

- which part is porous
- bridge and leg sections
- whether 20 mm is the overall bridge length or the leg spacing
- **Plausible, not from evidence:** round legs with conical tips
- **Plausible, not from evidence:** bridge section
- **Plausible, not from evidence:** porous sleeves on the upper legs
- **Plausible, not from evidence:** the porous region is drawn solid in the envelope; see the lattice section

## Model and FT-1

- Bounding box 20.0 × 3.0 × 17.5 mm, volume 0.3 cm³ (1.2 g in Ti-6Al-4V by handbook density; 0.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.69 (up axis y, height 3.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.41 (up axis y, height 3.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.857 (up axis z, height 17.5 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: The whole staple, lying on its side.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole staple lying on its side, with both legs flat on the plate, and the lattice coupon beside it.

## Regulatory route

- Regulator: FDA 510(k) K151615 (2015-10-02)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **voronoi** (OsseoTi is a stochastic structure from CT-derived trabecular geometry (S2); a periodic Voronoi foam stands in)
- Sourced pore um: 475 (S2 (OsseoTi in general, average pore size; not TiTHON specific))
- Sourced porosity pct: 70 (S2 (OsseoTi in general; not TiTHON specific))
- Modeled: cell 1.85 x 1.85 x 1.85 mm, strut 0.283 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.1 %, pore size 476 um (mean local thickness), largest sphere 840 um, mean void intercept 809 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.283 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.476 mm full size: near FT-1's resolution (< 0.8 mm, est.)
