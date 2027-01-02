# Closed salt pump impeller for Kairos Power's scaled prototype loop (printed at ORNL): reconstruction

Closed impeller of the pump that circulates molten salt through the heat-source and heat-exchanger loop of Kairos Power's scaled prototype [S2]

Catalog row `ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype` in [`../catalog.md`](../catalog.md). Process metal AM (process not named; LPBF est.), material not stated (316 stainless steel assumed, the KP-FHR structural alloy; 316L density used). **Fidelity D**: No size, alloy or vane count is public; the one photo (S1, credit Kairos Power) has no scale object and could not be retrieved from the runner (the ORNL page returned a bot check). The model is a typical closed single-suction impeller at the research row's estimated 200 mm diameter.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype.step`](ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype.step), [`ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype.stl`](ornl-kairos-am-salt-pump-impeller-kp-fhr-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ORNL 3D prints key component for Kairos Power's new molten salt reactor](https://ornl.gov/organization-news/ornl-3d-prints-key-component-kairos-powers-new-molten-salt-reactor (DOE repost https://www.energy.gov/node/4530043)) (Oak Ridge National Laboratory (news); reposted by US DOE Office of Nuclear Energy as 'National Lab 3D Prints Key Component for Kairos Power's New Molten Salt Reactor', 2020-08-11) | US-gov public domain | photo of the printed impeller (credit Kairos Power); first-build success, print in less than a day, testing within days, months and thousands of dollars saved; digital manufacturing data package |
| S2 | [ORNL builds novel reactor, nuclear industry benefits from technology (feature story, EurekAlert release 514113)](https://www.eurekalert.org/news-releases/514113 (also https://www.ornl.gov/news/ornl-builds-novel-reactor-nuclear-industry-benefits-technology)) (US DOE / Oak Ridge National Laboratory, 2020-05-28) | US-gov public domain | closed pump impeller in a heat-exchanger loop moving molten salt; must withstand up to 600 C; next-day turnaround vs a month or longer for cast-and-machine; flow paths and materials matched requirements on first build |
| S3 | [A Novel Impeller for the Transformational Challenge Nuclear Reactor Program](https://barber-nichols.com/a-novel-impeller-for-the-transformational-challenge-nuclear-reactor-program/) (Barber-Nichols Inc. (company web page), 2021-07-27) | copyrighted, cited only | impeller designed by Barber-Nichols, printed in metal by ORNL; primary salt pump developed with Kairos Power since 2019 as a large-scale test demonstrator for the KP-FHR; impeller had to fit a constrained envelope |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Built with the field's shared `radial_impeller()` (nf_shapes.py): back shroud and hub, six log-spiral blades, a front shroud coned from the inlet width to the outlet width, a wear-ring neck and a keyed bore. All proportions are typical values for a moderate-specific-speed closed impeller scaled to the estimated diameter; nothing is taken from the photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_outer_diameter` | 200 mm | est.: scaled-down prototype pump; a print done in less than a day points to a small part, roughly 100-250 mm — impeller outer diameter | +-100 |
| `eye_d` | 100 mm | est.: eye about 0.5x the outlet diameter for a moderate-specific-speed closed impeller — front-shroud eye diameter | +-25 |
| `outlet_width` | 16 mm | est.: about 0.08x the outlet diameter — blade height at the outlet (b2) | +-6 |
| `inlet_width` | 24 mm | est.: about 0.12x the outlet diameter (front shroud coned toward the rim) — blade height at the inlet (b1) | +-8 |
| `blade_count` | 6 count | est.: typical; the count is not public (S1 photo only) — blade count | +-2 |
| `blade_t` | 4 mm | est.: typical cast/printed blade for a 200 mm impeller — blade thickness | +-1.5 |
| `shroud_t` | 4 mm | est. — shroud thickness | +-1.5 |
| `hub_od` | 56 mm | est.: hub around a 30 mm bore — hub boss diameter | +-10 |
| `hub_len` | 20 mm | est. — hub boss length behind the back shroud | +-10 |
| `bore_d` | 30 mm | est.: shaft bore — shaft bore | +-8 |
| `neck_h` | 14 mm | est.: wear-ring neck above the eye — eye neck height | +-6 |
| `neck_t` | 6 mm | est. — eye neck wall | +-2 |
| `beta1` | 20 deg | est.: typical inlet blade angle — blade inlet angle to the tangent | +-5 |
| `beta2` | 25 deg | est.: typical outlet blade angle — blade outlet angle to the tangent | +-5 |
| `keyway_w` | 8 mm | est.: DIN 6885 key for a 30 mm shaft — keyway width | +-2 |
| `keyway_d` | 3.3 mm | est.: DIN 6885 hub keyway depth for an 8 mm key — keyway depth | +-0.5 |

## What the evidence pins down

- closed (shrouded) impeller of a pump that moves molten salt through a heat-exchanger loop (S2)
- service up to 600 C (S2)
- designed by Barber-Nichols to fit a constrained envelope, printed at ORNL (S1, S3)

## Still guessed

- outer diameter (200 +-100 mm)
- every other dimension and the blade count
- the alloy (316-family est.)
- **Plausible, not from evidence:** the whole blade and shroud geometry: six backward-curved blades 4 mm thick, 20-25 deg angles
- **Plausible, not from evidence:** eye 100 mm, outlet width 16 mm coned up to 24 mm at the inlet
- **Plausible, not from evidence:** hub, keyed 30 mm bore and wear-ring neck

## Model and FT-1

- Bounding box 199.9 × 199.9 × 66.0 mm, volume 309.5 cm³ (2460.2 g in not stated (316 stainless steel assumed, the KP-FHR structural alloy; 316L density used) by handbook density; 826.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.179x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.167 (up axis z, height 66.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 66.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 66.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole impeller at about 0.18x on D40, or a full-size 35 mm core of the hub around the keyed bore, 15 mm tall, on D40

## Printing it on FT-1

At 200 mm it prints only at about 0.18x on FT-1, where the 4 mm blades and shrouds become 0.7 mm, still above FT-1's wall limit. The closed passages need powder removal through the outlet slots; an open variant (back shroud and blades only) is easier to clear.
