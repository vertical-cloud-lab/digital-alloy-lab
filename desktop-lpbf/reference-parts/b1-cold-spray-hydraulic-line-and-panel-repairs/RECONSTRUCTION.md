# B-1 cold-spray repair coupons: hydraulic tube sleeve and skin panel patch: reconstruction

Cold-spray repairs applied to B-1 hydraulic lines and panels; in service for about 3,000 flight hours, no formal certification (S1).

Catalog row `b1-cold-spray-hydraulic-line-and-panel-repairs` in [`../catalog.md`](../catalog.md). Process Cold spray (repair), material Hydraulic tube and panel alloys not stated; aluminum stand-in. **Fidelity D**: S1 is text only and gives no geometry; the two coupons are envelopes of the repair types it names.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`b1-cold-spray-hydraulic-line-and-panel-repairs.step`](b1-cold-spray-hydraulic-line-and-panel-repairs.step), [`b1-cold-spray-hydraulic-line-and-panel-repairs.stl`](b1-cold-spray-hydraulic-line-and-panel-repairs.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Army researchers develop cold-spray system, transition to industry](https://www.army.mil/article/148465/Army_researchers_develop_cold_spray_system__transition_to_industry/) (US Army, 2015-05) | US-gov public domain | B-1 repairs (hydraulic lines and panels) in service about 3,000 flight hours; text only, no certification |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two repair coupons: a hydraulic tube with a cold-sprayed sleeve band, and a skin panel with a blended-out pocket filled by a deposit (separate solids). All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_od` | 19.05 mm | est.: 3/4 in hydraulic tube | +-6 mm |
| `tube_wall` | 1.2 mm | est. | +-0.5 mm |
| `tube_len` | 120 mm | est. | +-40 mm |
| `sleeve_len` | 30 mm | est.: sprayed repair band | +-15 mm |
| `sleeve_thk` | 1 mm | est. | +-0.6 mm |
| `panel_l` | 90 mm | est. | +-40 mm |
| `panel_w` | 60 mm | est. | +-25 mm |
| `panel_t` | 2 mm | est.: skin panel | +-0.8 mm |
| `patch_dia` | 24 mm | est. | +-10 mm |
| `patch_depth` | 1 mm | est. | +-0.6 mm |

## What the evidence pins down

- Army cold-spray repairs of B-1 hydraulic lines and panels flew about 3,000 hours (S1)

## Still guessed

- everything geometric
- **Plausible, not from evidence:** a 3/4 in tube with a 30 mm sprayed band
- **Plausible, not from evidence:** a 90 x 60 x 2 mm skin panel with a patched 24 mm pocket
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 120.0 × 90.5 × 45.5 mm, volume 20.5 cm³ (None g in Hydraulic tube and panel alloys not stated; aluminum stand-in by handbook density; 54.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.256x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.242 (up axis z, height 45.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.256 (up axis z, height 45.52 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.166 (up axis y, height 90.51 mm)
- Fine features: smallest wall 0.307 mm at 0.256 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the 90 x 60 x 2 mm panel patch coupon at full size on the T3 plate (60 mm is wider than 51 mm, so print a 50 x 50 mm square)

## Printing it on FT-1

The tube is 120 mm long and the panel 90 x 60 mm; neither fits T3 (112 x 51 mm) whole except the tube lying down (120 mm too long). Print the **tube cut to 100 mm** and a **50 x 50 mm panel with the patch** at full size. The 2 mm panel and 1.2 mm tube wall are above the 0.4 mm threshold but thin plates warp, so add a base.
