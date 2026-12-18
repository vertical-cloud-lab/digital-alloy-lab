# Steering gear hydraulic valve block with an integrated heat exchanger, printed as one part (Pelagus 3D): reconstruction

Hydraulic valve block of a ship or offshore unit's steering gear, with the oil cooler built in; a legacy spare that Pelagus 3D redesigned so one printed part replaces a tubed assembly (S1).

Catalog row `pelagus-steering-gear-valve-block-integrated-heat-exchanger` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion), material 316L stainless steel. **Fidelity D**: no dimension is published; the layout follows S1's photo, and the sizes come from an assumed 1-1/2 in four-bolt flange, checked against the stated 6.3 kg (the model weighs about 7.2 kg).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `pelagus-steering-gear-valve-block-integrated-heat-exchanger.step` and `pelagus-steering-gear-valve-block-integrated-heat-exchanger.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ONS 2026: Aging offshore assets heighten concerns over spare-parts availability](https://www.offshore-mag.com/production/article/55399071/ons-2026-aging-offshore-assets-heighten-concerns-over-spare-parts-availability) (Offshore magazine, 2026-08-19) | copyrighted, cited only | the part: 'a steering gear hydraulic valve block with an integrated heat exchanger that was redesigned using additive manufacturing'; the original assembly 'weighed about 45 kg and consisted of multiple components connected by tubing and fittings'; laser powder bed fusion in 316L, 'a single component weighing 6.3 kg'; 'a lead time of three weeks'. Photo 'Pelagus steering gear valve' (courtesy Pelagus, 1606 x 1205 px): the as-printed part with a flanged round chamber whose wall carries a band of fins, two four-bolt flange ports, threaded port bosses and a mounting foot (layout only) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain solids from the photo's layout: a round chamber (150 mm, 4 mm wall) with a six-hole top flange and 36 thin fins on the half away from the manifold; a hollow manifold box joined to the chamber through a window; two flange pads with 38 mm bores and four tapped holes each; three threaded bosses on top; and a two-hole mounting foot. The flange is taken as a 1-1/2 in four-bolt flange, which sets the scale; with 4 mm walls the model weighs about 7.2 kg against the stated 6.3 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 6.3 kg | S1 (stated: a single component weighing 6.3 kg); the model weighs about 7.2 kg in 316L | stated |
| `flange_bolts` | 69.9 mm | est.: four-bolt flange of the SAE J518 Code 61 type for a 1-1/2 in port, 69.9 x 35.7 mm bolt spacing; sets the scale of the model | +-30 % |
| `port_bore` | 38 mm | est.: 1-1/2 in flange port bore | +-30 % |
| `chamber_d` | 150 mm | S1 photo: chamber about 1.5 flange pads across, read in proportion | +-30 % |
| `chamber_h` | 100 mm | S1 photo: in proportion to the chamber's diameter | +-30 % |
| `flange_d` | 194 mm | S1 photo: the chamber's top flange, six bolt lugs | +-30 % |
| `body` | 130 mm | S1 photo: manifold box between the flange ports and the chamber, 130 x 190 x 88 mm in proportion | +-30 % |
| `wall` | 4 mm | est.: a typical LPBF wall for a part of this size; with the sizes above it brings the model near the stated mass | +-1 mm |
| `fins` | 36 fins | S1 photo: a band of thin fins around the chamber's upper wall (the integrated heat exchanger, read as external fins); count estimated | +-10 |
| `boss_port` | 19 mm | est.: threaded ports of about G 1/2 (tapping bore 19 mm) in three bosses | +-30 % |

## What the evidence pins down

- a steering gear hydraulic valve block with an integrated heat exchanger, one LPBF part in 316L of 6.3 kg that replaced an assembly of about 45 kg joined by tubing and fittings, made in three weeks (S1)
- a flanged round chamber with a band of fins, two four-bolt flange ports, threaded port bosses and a mounting foot (S1 photo)

## Still guessed

- all dimensions
- the internal galleries and the heat exchanger's coolant path
- the vessel, operator, steering gear maker and date
- **Plausible, not from evidence:** every size (the scale rests on the assumed flange)
- **Plausible, not from evidence:** the fins as the heat exchanger (the photo shows a band of fins; the coolant path is not published)
- **Plausible, not from evidence:** 4 mm walls
- **Plausible, not from evidence:** an open manifold box behind the ports (the real galleries are not shown)
- **Plausible, not from evidence:** the port and bolt sizes

## Model and FT-1

- Bounding box 365.0 × 194.0 × 112.0 mm, volume 904.4 cm³ (no handbook density for 316L stainless steel; 2414.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0982x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0982 (up axis z, height 112.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0914 (up axis z, height 112.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0554 (up axis y, height 194.0 mm)
- Fine features: smallest wall 0.196 mm at 0.0982 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 108 x 47 x 11 mm slab through one flange port and the manifold wall shows the 4 mm walls and tapped holes at full size

## Printing it on FT-1

Full size is about 365 x 194 x 112 mm, past FT-1's beds; print a full-size slab through a flange port, or the whole block scaled to fit T3.

## Notes

Pelagus's COO described the part at ONS 2026 as an example of on-demand legacy parts; the article names no vessel, operator, steering gear maker or date, and does not say the part was installed. It is the catalog's second part with a heat-transfer function, after the Polar Endeavour ejector nozzle.
