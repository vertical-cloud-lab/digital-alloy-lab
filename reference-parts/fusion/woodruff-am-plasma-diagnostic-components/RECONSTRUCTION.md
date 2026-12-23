# Woodruff Scientific LPBF tungsten RFA probe head for Alcator C-Mod (cooled variant, grade D): reconstruction

Edge-plasma diagnostic probe head that faces the full parallel heat flux at the last closed flux surface.

Catalog row `woodruff-am-plasma-diagnostic-components` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS), material W. **Fidelity D**: S1 states the slit length, the 0.5 mm cooling-channel depth and the variants, but no outer dimensions; the head shape is a plausible ridge-type RFA head.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `woodruff-am-plasma-diagnostic-components.step` and `woodruff-am-plasma-diagnostic-components.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacture of plasma diagnostic components (DOE SBIR Phase II final report)](https://www.osti.gov/servlets/purl/1433180) (Woodruff Scientific, 2018-04-16) | US-government-funded report, cited only | AM W RFA head run in C-Mod edge melted (fig. 1); slit length ~1.5 mm; cooling channel 0.5 mm behind the surface; 0.4 GW/m2 at the LCFS |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A ridge-type probe head: a block with chamfers forming a plasma-facing ridge, a slit through each sloped face into an analyzer cavity, and a helium channel along the ridge 0.5 mm below it (the cooled variant).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `w` | 20 mm | est.: head width | +-8 |
| `l` | 28 mm | est.: head length along the probe axis | +-10 |
| `h` | 16 mm | est.: head height | +-6 |
| `tip_ch` | 6 mm | est.: chamfers forming the plasma-facing ridge | +-3 |
| `slit_l` | 1.5 mm | S1: slit length approx. 1.5 mm | +-0.3 |
| `slit_w` | 0.3 mm | est.: slit width | +-0.2 |
| `cav_d` | 6 mm | est.: analyzer cavity behind each slit | +-2 |
| `cool_d` | 1.2 mm | est.: helium channel diameter | +-0.5 |
| `cool_depth` | 0.5 mm | S1: channel 0.5 mm behind the plasma-facing surface | +-0 |

## What the evidence pins down

- LPBF tungsten RFA heads in three variants (one piece; Cu/Ag heat-sink cavity; He channel 0.5 mm below the surface) (S1)
- an AM head run in C-Mod's edge melted at hot spots and caused a disruption (S1)
- the probe reciprocates to the last closed flux surface at about 0.4 GW/m2 (S1)

## Still guessed

- the whole outer shape
- the grids and the internal analyzer layout
- **Plausible, not from evidence:** the head envelope and ridge chamfers
- **Plausible, not from evidence:** analyzer cavities
- **Plausible, not from evidence:** slit width

## Model and FT-1

- Bounding box 28.0 × 20.0 × 16.0 mm, volume 7.5 cm³ (144.5 g in W by handbook density; 20.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.938x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.938 (up axis z, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.645 (up axis y, height 20.0 mm)
- Fine features: smallest channel/hole 0.3 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.281 mm at 0.938 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: whole part, full size

## Printing it on FT-1

About 28 x 20 x 16 mm, so it fits FT-1's D40 bed. The 0.3 mm slit and the 0.5 mm wall over the channel are below or near FT-1's limits: print it to see which survive.
