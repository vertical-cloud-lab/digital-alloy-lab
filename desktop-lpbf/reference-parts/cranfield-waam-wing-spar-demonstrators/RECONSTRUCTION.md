# Cranfield WAAM titanium wing spar demonstrator (1.2 m): reconstruction

Demonstrator wing spars built by Cranfield by wire + arc additive manufacturing (1.2 m titanium, over 2.5 m aluminum); a research demonstration, not flown (S1).

Catalog row `cranfield-waam-wing-spar-demonstrators` in [`../catalog.md`](../catalog.md). Process WAAM (wire + arc DED), material Ti-6Al-4V (titanium part); aluminum for the 2.5 m part (not drawn). **Fidelity D**: only the lengths (1.2 m titanium, over 2.5 m aluminum) are stated (S1); the I-section with ribs is a plausible shape tuned to about 20 kg (S2, unverified).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cranfield-waam-wing-spar-demonstrators.step`](cranfield-waam-wing-spar-demonstrators.step), [`cranfield-waam-wing-spar-demonstrators.stl`](cranfield-waam-wing-spar-demonstrators.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [WAAMMat](https://www.cranfield.ac.uk/case-studies/waammat) (Cranfield University, unknown) | copyrighted, cited only | stated lengths: 1.2 m titanium and over 2.5 m aluminum demonstrators |
| S2 | [Wire + Arc Additive Manufacturing (review) and WAAM3D article](https://www.tandfonline.com/doi/full/10.1179/1743284715Y.0000000073) (Materials Science and Technology (Taylor & Francis); Metal AM magazine, 2016) | copyrighted, cited only | 1.2 m, 20 kg Ti-6Al-4V fast-jet wing spar (via search summary, unverified) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A constant I-section spar at the stated 1.2 m length, flanges 100 x 12 mm, web 6 mm, with stiffener ribs every 100 mm, sized so the mass is near the reported 20 kg (S2, unverified). WAAM's as-built surface is rough and the real part is machined, so these are net dimensions.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 1200 mm | S1 (stated 1.2 m) | +-30 mm |
| `web_h` | 200 mm | est. | +-60 mm |
| `web_t` | 6 mm | est. | +-3 mm |
| `flange_w` | 100 mm | est. | +-30 mm |
| `flange_t` | 12 mm | est.: tuned so mass is about 20 kg | +-3 mm |
| `rib_pitch` | 100 mm | est. | +-40 mm |
| `rib_t` | 6 mm | est. | +-3 mm |
| `rib_h` | 60 mm | est. | +-20 mm |

## What the evidence pins down

- 1.2 m length of the titanium demonstrator; about 20 kg reported

## Still guessed

- cross-section, rib layout, taper
- **Plausible, not from evidence:** 200 mm web, 100 mm flanges, stiffener ribs every 100 mm
- **Plausible, not from evidence:** the over-2.5 m aluminum spar is not drawn

## Model and FT-1

- Bounding box 1200.0 × 100.0 × 200.0 mm, volume 4484.2 cm³ (None g in Ti-6Al-4V (titanium part); aluminum for the 2.5 m part (not drawn) by handbook density; 11972.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.09x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.09 (up axis y, height 100.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0297 (up axis z, height 200.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0173 (up axis z, height 200.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 100 mm long, 1:5 scale spar section (20 mm flanges, 40 mm web) on the T3 plate; the full-size web does not fit

## Printing it on FT-1

Full size is 1200 x 100 x 200 mm, impossible on FT-1. A **1:5 scale 100 mm long section** (20 mm flanges, 40 mm web, 1.2 mm web wall, 2.4 mm flanges) fits T3 on its side. LPBF is not the process here (WAAM), so this only checks the geometry.
