# Reverse osmosis pump drive bushing, USS Somerset (LPD 25): flanged hollow cylinder printed and machined aboard (size est.): reconstruction

Bushing or insert between a shaft and the large toothed drive pulley of a reverse osmosis pump that makes the crew's drinking water (S1, S2).

Catalog row `lpd25-ro-pump-drive-bushing` in [`../catalog.md`](../catalog.md). Process Metal hybrid additive/subtractive machine (wire deposition, est.), cut from its baseplate and machined aboard (S1, S2), material 316L. **Fidelity D**: S2's photos show the form (a short hollow cylinder that fits into a toothed pulley's center bore) but no dimension or reference to scale it; every size is an estimate and the flange and key are plausible. Secondary reports say stainless steel; no primary source does.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lpd25-ro-pump-drive-bushing.step` and `lpd25-ro-pump-drive-bushing.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printer solves engineering challenges onboard USS Somerset](https://www.dvidshub.net/news/476635/3d-printer-solves-engineering-challenges-onboard-uss-somerset) (US Navy via DVIDS, 2024-07-19) | US-gov public domain | a critical component of the reverse osmosis pump shattered; metal hybrid machine; no dimensions |
| S2 | [Sailor and Marine adjust final fitting of 3D printed component aboard USS Somerset (DVIDS image 8537212)](https://www.dvidshub.net/image/8537212/sailor-and-marine-adjust-final-fitting-3d-printed-component-aboard-uss-somerset) (US Navy via DVIDS, 2024-07-16) | US-gov public domain | the printed part fitted into the center bore of a large toothed pulley, with a smaller toothed pulley on the deck; also images 8537198 and 8537207 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2's photos show a short cylinder as tall as it is wide and, fitted by two people, a part going into the center of a large toothed belt pulley. A flanged bushing stands in, with a bore, a keyway and four flange screw holes; the size follows the cylinder's look against the people in the photos.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 90 mm | S2 photos: cylinder fits the pulley's center bore; the large pulley is about 400 mm across (est.), the bore about a quarter of that | +-25 mm |
| `id` | 60 mm | est.: shaft bore, about two thirds of the OD | +-15 mm |
| `len` | 80 mm | S2/8537198: about as tall as it is wide | +-20 mm |
| `flange_od` | 115 mm | est.: retaining flange on one end (typical for a pulley bushing) | +-20 mm |
| `flange_t` | 8 mm | est. | +-3 mm |
| `key_w` | 8 mm | est.: standard key for a 60 mm shaft is 18 mm; a small 8 mm key is used for the smaller drive | +-3 mm |
| `key_d` | 3.5 mm | est. | +-1 mm |
| `bolts` | 4 - | est.: flange screws | +-2 |

## What the evidence pins down

- a shattered RO pump drive component was replaced by a metal part printed on a hybrid machine and machined aboard (S1)
- the printed part is a short cylinder that fits into the center bore of a toothed pulley (S2)

## Still guessed

- every dimension
- whether it is hollow with a keyway and flange
- alloy
- **Plausible, not from evidence:** 60 mm bore with a small keyway
- **Plausible, not from evidence:** a retaining flange with four screw holes
- **Plausible, not from evidence:** 316L (secondary reports: stainless steel)

## Model and FT-1

- Bounding box 114.9 × 115.0 × 80.0 mm, volume 311.9 cm³ (2479.7 g in 316L by handbook density; 832.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.188x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.138 (up axis z, height 80.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.188 (up axis z, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.181 (up axis z, height 80.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bushing (115 x 115 x 80 mm) is too big for FT-1; a full-size 40 x 40 x 11 mm sector of the wall and flange, with the keyway, fits T3 or D40

## Printing it on FT-1

115 x 115 x 80 mm: no. Print a quarter-section wall and flange coupon at full size, or the whole bushing at about 0.19x on D40.

## Notes

A placeholder; the size should be refined if the sailors' drawing or a better photo is published.
