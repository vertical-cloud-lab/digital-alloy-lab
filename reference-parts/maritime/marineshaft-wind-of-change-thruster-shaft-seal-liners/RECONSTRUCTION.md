# Shaft seal liner (one of two), tunnel thruster of M/V Wind of Change, duplex, sealing surface rebuilt by Stellite laser cladding: reconstruction

Sleeve on a tunnel thruster's shaft that the shaft seal's lips run on; its worn sealing surface was rebuilt with Stellite by laser cladding (S1).

Catalog row `marineshaft-wind-of-change-thruster-shaft-seal-liners` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED) of Stellite on a duplex liner after the worn chromium layer was machined off; 3 layers of 0.8 mm; machined back to size, material Duplex 2205. **Fidelity B**: S1 states the liner's outside diameter, bore and length and the clad build (3 layers of 0.8 mm); a plain sleeve is fully defined by those three numbers, so only the edge chamfers are guessed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-wind-of-change-thruster-shaft-seal-liners.step` and `marineshaft-wind-of-change-thruster-shaft-seal-liners.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Urgent repair of two Duplex Shaft seal liners for Tunnel Thruster](https://cyprusshippingnews.com/2024/03/08/urgent-repair-of-two-duplex-shaft-seal-liners-for-tunnel-thruster/) (Cyprus Shipping News (MarineShaft's case note), 2024-03-08) | copyrighted, cited only | 'Each liner measured Ø339,85/270 x 185,5 mm'; duplex liners; vessel M/V Wind of Change docked in Poland, liners shipped to the Danish workshop; chromium layer machined off, liquid penetrant test, Stellite laser cladding at 0.8 mm per layer, 3 layers, machined back to the original dimensions, second penetrant test; 4 days |
| S2 | [Urgent repair of crankshaft coupling end and shaft seal liners (MarineShaft press release)](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/urgent-repair-of-crankshaft-coupling-end-and-shaft-seal-liners/) (Ship Technology (GlobalData), undated (page seen 2026-12-18)) | copyrighted, cited only | the same liner case (size, Stellite, 3 layers, penetrant tests, 4 days); read with a fetch tool because the page refuses the runner |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain sleeve at the stated size (S1): 339.85 mm outside, 270 mm bore, 185.5 mm long. The repair removed the chromium surface and laser-clad 3 layers of Stellite (2.4 mm) before machining back to the original diameter, so the clad layer lies inside the drawn outside diameter and is not a separate solid. Only the edge chamfers are guessed.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 339.85 mm | S1, S2 stated: 'Ø339,85/270 x 185,5 mm' (outside diameter, the sealing surface) | +-0 (stated) |
| `bore` | 270 mm | S1, S2 stated: the 270 mm in 'Ø339,85/270' (bore) | +-0 (stated) |
| `length` | 185.5 mm | S1, S2 stated: 185.5 mm long | +-0 (stated) |
| `layer_t` | 0.8 mm | S1 stated: each laser-cladding layer adds 0.8 mm | stated |
| `n_layers` | 3 count | S1 stated: 3 layers rebuilt the liner to its original dimensions | stated |
| `chamfer` | 1.5 mm | est.: edge chamfers on the outside (not described) | +-1 mm |

## What the evidence pins down

- each liner Ø339.85 / 270 x 185.5 mm (S1, S2)
- chromium surface machined off, then 3 Stellite layers of 0.8 mm laser-clad and machined back to the original size (S1)
- penetrant tests before and after; the job took 4 days (S1)

## Still guessed

- which grade of duplex and of Stellite
- the clad band's length along the liner (the sealing track), drawn as the whole outside
- seal grooves, keys or set-screw holes, if any (none described)
- **Plausible, not from evidence:** 1.5 mm chamfers on the outside edges (not described)
- **Plausible, not from evidence:** duplex grade drawn as 2205 (S1 says only 'Duplex')
- **Plausible, not from evidence:** Stellite layer not separated in the solid (it lies within the stated outside diameter)

## Model and FT-1

- Bounding box 185.5 × 339.9 × 339.9 mm, volume 6203.1 cm³ (48384.4 g in Duplex 2205 by handbook density; 16562.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0809x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0593 (up axis x, height 185.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0809 (up axis x, height 185.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0612 (up axis x, height 185.5 mm)
- Fine features: none flagged
- Full-size section that fits: the liner is 340 mm across; a full-size 11 mm-thick radial slab through the 35 mm wall (35 x 100 x 11 mm, cut along the length) fits T3 and could carry a Stellite-type hardfacing over a duplex base

## Printing it on FT-1

340 mm across and 185.5 mm long, so it is far above FT-1 whole. A full-size radial slab through the wall (35 mm radially, up to 100 mm along the liner, 11 mm thick) fits T3, and a duplex or Stellite coupon could test the clad-over-base zone; the part itself is a cladding repair, not powder bed.

## Notes

Both liners are the same size (S1); one is modeled. The client and the liner maker are not named; the vessel is named but its type is not.
