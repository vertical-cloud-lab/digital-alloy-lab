# Rudder stock of USS Essex (LHD 2): typical forged-steel stock with two cold-sprayed bearing journal bands (repair, not a new part): reconstruction

Steel shaft that turns the rudder of an amphibious assault ship; the bearing journals carry its side loads. Existing part restored in dry dock by cold spray, avoiding 24 days (S1, S2).

Catalog row `swrmc-lhd2-essex-rudder-stock-bearing-journals-cold-spray` in [`../catalog.md`](../catalog.md). Process Cold spray additive repair of the bearing journals of existing forged rudder stocks (S1, S2), material AISI 4340. **Fidelity D**: S1 and S2 give only job totals (23 h, about 220 lb of powder) and no image or dimension; the stock is a typical large-ship rudder stock and the powder total only cross-checks the order of magnitude of the build-up.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `swrmc-lhd2-essex-rudder-stock-bearing-journals-cold-spray.step` and `swrmc-lhd2-essex-rudder-stock-bearing-journals-cold-spray.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cold Spray Repair Process](https://www.navsea.navy.mil/Media/News/Article-View/Article/3496074/cold-spray-repair-process/) (Southwest Regional Maintenance Center / NAVSEA, 2023-04-18) | US-gov public domain | two rudder stock bearing journals of USS Essex repaired by cold spray; 23 h of spraying, close to 220 lb of powder, 80,000 cu ft nitrogen; text only |
| S2 | [NCMS for NAVSEA 05T, cold spray repair of both Essex rudder stocks](https://ncms.org/?p=48845) (National Center for Manufacturing Sciences, 2025-10-09) | copyrighted, cited only | port and starboard rudder stocks restored; 24 dry-dock days avoided; text only |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical large rudder stock stands in: a flange and cone at the rudder end, a straight journal section, a slightly smaller upper stock and a keyed head, with two cold-sprayed bands. Powder total (S1) cross-checks the order of the build-up thickness.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `stock_len` | 6000 mm | est.: rudder stock of a 40,000 t amphibious ship, crosshead to rudder palm, about 6 m | +-1500 mm |
| `journal_d` | 500 mm | est.: large-ship rudder stock at the bearings, 0.4 to 0.6 m (class-society stock-diameter rules give roughly 0.4-0.6 m for a rudder this size) | +-120 mm |
| `upper_d` | 420 mm | est.: stock above the upper bearing, a bit smaller | +-100 mm |
| `head_d` | 340 mm | est.: crosshead or tiller end with a keyway | +-80 mm |
| `head_len` | 600 mm | est.: tiller fit length | +-150 mm |
| `taper_len` | 700 mm | est.: cone to the rudder, 1:10 to 1:8 taper on diameter | +-200 mm |
| `flange_d` | 800 mm | est.: coupling or palm flange to the rudder | +-200 mm |
| `flange_t` | 110 mm | est.: coupling flange thickness | +-30 mm |
| `key_w` | 80 mm | est.: keyway width for a 340 mm shaft | +-20 mm |
| `journal_len` | 650 mm | est.: journal band length per bearing | +-200 mm |
| `jour1_at` | 1500 mm | est.: upper (carrier or neck) bearing from the top | +-500 mm |
| `jour2_at` | 3300 mm | est.: lower bearing from the top | +-700 mm |
| `spray_t` | 3 mm | est.: build-up before final machining; cross-check below | +-2 mm |

## What the evidence pins down

- the repair is on rudder stock bearing journals of USS Essex (LHD 2), both stocks (S1, S2)
- cold spray, 23 hours of spraying, close to 220 lb of powder, 80,000 cu ft of nitrogen (S1)

## Still guessed

- every dimension and the shape of the stock
- alloy of the stock and of the powder
- which journals and how much of each was built up
- the thickness of the build-up
- **Plausible, not from evidence:** a 6 m stock with a 500 mm journal, a taper to a flange and a keyed head
- **Plausible, not from evidence:** two journal bands of 650 mm with a 3 mm build-up (drawn proud; the real repair is machined flush)
- **Plausible, not from evidence:** an axial hole at the top
- **Plausible, not from evidence:** AISI 4340 as a stand-in for a forged rudder stock steel (not stated)

## Model and FT-1

- Bounding box 6000.0 × 799.7 × 799.4 mm, volume 1149106.9 cm³ (9020488.9 g in AISI 4340 by handbook density; 3068115.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0138x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0138 (up axis z, height 799.39 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0059 (up axis y, height 799.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0034 (up axis y, height 799.7 mm)
- Fine features: none flagged
- Full-size section that fits: the 500 mm shaft is far too big for FT-1; the interface of interest is a thin layer on a steel substrate, so a 39 mm sector coupon of 3 mm sprayed layer on a steel plate is the useful print piece

## Printing it on FT-1

800 x 800 x 6000 mm: no. A cold spray repair is not an LPBF process; there is no meaningful FT-1 piece of the stock itself.

## Notes

An additive repair of an existing part. Not stated: stock material, powder alloy, size. Non-nuclear (steering gear). The 220 lb figure is for the job (both stocks); at an estimated 70 % deposition efficiency it implies a build-up of the order of 2-4 mm over the two journals, consistent with the drawn 3 mm.
