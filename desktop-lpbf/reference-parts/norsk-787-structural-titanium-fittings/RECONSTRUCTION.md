# 787 forward-fuselage access-door latch back-up fitting (RPD near-net preform, envelope): reconstruction

787 forward-fuselage access-door latch back-up fitting, one of the first AM structural titanium parts on a commercial aircraft (RPD, a wire-plasma deposition).

Catalog row `norsk-787-structural-titanium-fittings` in [`../catalog.md`](../catalog.md). Process DED-wire-plasma, material Ti-6Al-4V. **Fidelity D**: no drawing or size is published; only that the aft galley floor fitting is about 33 cm (S3) and that these are RPD preforms machined at Spirit AeroSystems. A near-net back-up fitting plate with bosses is an estimated envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`norsk-787-structural-titanium-fittings.step`](norsk-787-structural-titanium-fittings.step), [`norsk-787-structural-titanium-fittings.stl`](norsk-787-structural-titanium-fittings.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Norsk Titanium to deliver the world's first FAA-approved 3D-printed structural titanium components to Boeing](https://businesswire.com/news/home/20170410005330/en/Norsk-Titanium-Deliver-World%E2%80%99s-FAA-Approved-3D-Printed-Structural) (Norsk Titanium (Business Wire), 2017-04-10) | copyrighted, cited only | context and stated facts only; no image committed |
| S2 | [Norsk Titanium delivers 3D printed titanium components for Boeing 787 Dreamliner (Leonardo)](https://3dprint.com/277658/norsk-titanium-delivers-3d-printed-titanium-components-for-boeing-787-dreamliner/) (3DPrint.com, 2021-01-11) | copyrighted, cited only | context and stated facts only; no image committed |
| S3 | [Norsk Titanium starts qualification of 3D printed production at Spirit](https://3dprintingindustry.com/news/norsk-titanium-starts-qualification-of-3d-printed-production-at-spirit-136380/) (3D Printing Industry, 2018) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 260 x 110 mm preform plate (12 mm) with two bored bosses and three ribs is drawn as a generic back-up fitting; the process leaves machining stock (3 mm assumed) that is not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 260 mm | est.: plausible, no published value; same class as the 33 cm galley fitting (S3) | +-40 % |
| `wid` | 110 mm | est.: plausible, no published value | +-40 % |
| `plate_t` | 12 mm | est.: plausible, no published value | +-50 % |
| `boss_od` | 48 mm | est.: plausible, no published value | +-40 % |
| `boss_h` | 30 mm | est.: plausible, no published value | +-40 % |
| `boss_bore` | 18 mm | est.: plausible, no published value | +-40 % |
| `rib_t` | 8 mm | est.: plausible, no published value | +-50 % |
| `rib_h` | 22 mm | est.: plausible, no published value | +-50 % |
| `stock` | 3 mm | RPD net shape leaves 2 to 4 mm machining stock (typical, est.) | +-50 % |

## What the evidence pins down

- Norsk Titanium delivered RPD Ti-6Al-4V structural parts for the Boeing 787, the first FAA-approved AM structural titanium parts (2017); one is a back-up fitting for a forward-fuselage access-door latch machined by Spirit AeroSystems

## Still guessed

- actual shape and dimensions; machining stock
- **Plausible, not from evidence:** all geometry

## Model and FT-1

- Bounding box 260.1 × 110.1 × 42.1 mm, volume 512.3 cm³ (2269.5 g in Ti-6Al-4V by handbook density; 1367.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.262x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.262 (up axis z, height 42.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.136 (up axis y, height 110.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0799 (up axis y, height 110.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 80 x 50 mm, 11 mm tall piece of the plate with one boss, at full size on T3

## Printing it on FT-1

At 260 x 110 x 42 mm the fitting needs about 0.26 scale on T3 as a whole (boss bores 4.7 mm, ribs 2 mm). Print one boss with its rib stub at full size on T3 instead. RPD is a wire process, so LPBF output is a geometry stand-in.
