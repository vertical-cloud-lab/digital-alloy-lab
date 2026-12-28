# Roller shutter assembly latch (retaining hook with pin bore and spring tab): reconstruction

Latch that holds the roller brake and endcap of a cabin or galley roller shutter; replaced a polymer part that kept failing.

Catalog row `lufthansa-technik-roller-shutter-latch` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: photos only (S1, no dimensions). A small hook-and-tab latch in the 20 to 40 mm range is plausible for a galley roller-shutter brake and endcap latch; shape and size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lufthansa-technik-roller-shutter-latch.step`](lufthansa-technik-roller-shutter-latch.step), [`lufthansa-technik-roller-shutter-latch.stl`](lufthansa-technik-roller-shutter-latch.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Materialise produces certified titanium latch for Lufthansa Technik](https://3dprintingindustry.com/news/materialise-produces-certified-titanium-latch-for-lufthansa-technik-254014/) (3D Printing Industry, 2026-08-24) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 34 x 14 mm body with a hook jaw, a 4.2 mm pin hole, a 1.5 mm spring tab and a stiffening rib is a size-class placeholder for the latch.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_l` | 34 mm | est.: plausible, no published value; palm-sized part in the press photos | +-40 % |
| `body_w` | 14 mm | est.: plausible, no published value | +-40 % |
| `body_t` | 6 mm | est.: plausible, no published value | +-50 % |
| `hook_r` | 7 mm | est.: plausible, no published value | +-40 % |
| `hook_gap` | 4.5 mm | est.: plausible, no published value | +-40 % |
| `pin_dia` | 4.2 mm | est.: plausible, no published value; M4 clearance pin hole | +-30 % |
| `tab_l` | 12 mm | est.: plausible, no published value | +-40 % |
| `tab_t` | 1.5 mm | est.: plausible, no published value; thin spring tab | +-50 % |
| `rib_t` | 1.6 mm | est.: plausible, no published value | +-50 % |

## What the evidence pins down

- Materialise printed a certified titanium latch for Lufthansa Technik's roller-shutter assembly, replacing a polymer latch that repeatedly failed (2026)

## Still guessed

- every dimension
- **Plausible, not from evidence:** all geometry

## Model and FT-1

- Bounding box 49.6 × 14.0 × 9.0 mm, volume 3.3 cm³ (14.8 g in Ti-6Al-4V by handbook density; 8.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis z, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.713 (up axis z, height 9.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.414 (up axis z, height 9.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole latch, full size on T3

## Printing it on FT-1

At about 48 x 14 x 9 mm the latch fits T3 at full size, printed lying flat (9 mm tall). Its 1.5 mm tab and 1.6 mm rib are inside FT-1's resolution, so this is a good complete test print in 316L or AlSi10Mg (Ti-6Al-4V is not an FT-1 alloy yet).
