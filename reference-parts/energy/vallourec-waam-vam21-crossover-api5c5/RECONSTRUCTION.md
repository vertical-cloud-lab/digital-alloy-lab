# Vallourec WAAM cross-over, 9 5/8 in 53.5 ppf VAM 21 x 7 in 32 ppf 125 ksi VAM 21 (API 5C5 CAL-IV test): reconstruction

Casing cross-over joining a 9 5/8 in string to a 7 in string with VAM 21 premium connections; Vallourec printed it by WAAM and qualified it to API 5C5 CAL-IV, passing pressure, load and thermal tests (S1).

Catalog row `vallourec-waam-vam21-crossover-api5c5` in [`../catalog.md`](../catalog.md). Process WAAM (wire arc additive manufacturing) with ultrasonic inspection, material Steel (grade not stated). **Fidelity D**: The part name fixes the two pipe sizes and weights, and API 5CT (S2) gives their OD and wall, so those are pinned; S1 gives the process, the tests and the loads but no drawing, length or connection dimensions (VAM 21 data are not public here). Its two photos (the as-deposited blank and the machined part) give proportions but no scale: a big section about 2.1 diameters long and a short cone of about 20 deg. The box OD, thread zones and overall length are plausible; threads are drawn as annular saw-teeth, not helical.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vallourec-waam-vam21-crossover-api5c5.step`](vallourec-waam-vam21-crossover-api5c5.step), [`vallourec-waam-vam21-crossover-api5c5.stl`](vallourec-waam-vam21-crossover-api5c5.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Vallourec 3D Prints WAAM Downhole Part to American Petroleum Institute Standards](https://3dprint.com/313061/vallourec-3d-prints-waam-downhole-part-to-american-petroleum-institute-standards/) (3DPrint.com, 2024-09-23) | copyrighted, cited only | 9 5/8 in 53.5 ppf VAM 21 x 7 in 32 ppf 125 ksi VAM 21 cross-over by WAAM, mostly carbon steel, ultrasonic inspection, API 5C5:2017 CAL-IV tests: about 1,000 bar internal, 600 bar external, about 500 t combined tension and compression at 95% of actual yield; passed per Vallourec; photos of the as-deposited blank on a welding table and of the machined part in a lathe (read for proportions only, no scale in either) |
| S2 | [API Specification 5CT, Casing and Tubing (pipe sizes: 9 5/8 in 53.5 ppf wall 13.84 mm; 7 in 32 ppf wall 11.51 mm)](https://www.api.org/products-and-services/standards/important-standards-announcements/api-5ct) (American Petroleum Institute, 2018) | copyrighted, cited only | OD, wall and drift of the two pipe sizes |
| S3 | [VAM 21 premium connection (Vallourec)](https://www.vallourec.com/en/products-and-solutions/oil-and-gas/vam-premium-connections) (Vallourec, n.d.) | copyrighted, cited only | VAM 21 is a premium threaded and coupled/integral connection with a metal-to-metal seal and torque shoulder; dimensions are not public in this repo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The part name gives the pipe sizes (9 5/8 in 53.5 ppf and 7 in 32 ppf); API 5CT gives OD and wall.
2. A revolved profile: the 7 in pin end with a nose and a saw-tooth thread zone, a 7 in body, a short 120 mm cone (about 20 deg, as on the blank and the machined part in S1's photos) up to a 268 mm big section 560 mm long (2.1 diameters, as in both photos) that holds the box end, with an internal tapered saw-tooth thread zone and a seal groove.
3. The inside bore follows the pipe IDs (154.8 mm and 216.8 mm), so the model keeps the full pipe bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `big_od` | 244.5 mm | S2 (9 5/8 in = 244.48 mm) | +-0.5 |
| `big_wall` | 13.84 mm | S2 (53.5 ppf: 0.545 in) | +-0.3 |
| `small_od` | 177.8 mm | S2 (7 in) | +-0.5 |
| `small_wall` | 11.51 mm | S2 (32 ppf: 0.453 in) | +-0.3 |
| `length` | 1300 mm | est.: S1's photo of the as-deposited blank shows at least about 1.3 m (its top is out of frame, scaled from its big section); the machined length is not stated | +-200 |
| `box_od` | 268 mm | est.: VAM 21 box/coupling OD for 9 5/8 in (not public) | +-6 |
| `big_len` | 560 mm | S1 photos: the big section is about 2.1 of its diameters long on both the as-deposited blank (305 of 148 px) and the machined part in the lathe | +-80 |
| `box_thread_len` | 165 mm | est. | +-30 |
| `pin_thread_len` | 120 mm | est. | +-30 |
| `thread_pitch` | 5.08 mm | est.: 5 TPI, a typical premium casing thread | +-1 |
| `thread_depth` | 1.7 mm | est. | +-0.5 |
| `pin_nose_wall` | 6.5 mm | est.: pin nose (lip) wall | +-2 |
| `cone_len` | 120 mm | S1 photos: a short cone, about 18 deg half angle on the blank (23 px over 70 px) and about 22 deg on the machined part, from the 7 in body to the big section | +-30 |

## What the evidence pins down

- pipe sizes and weights: 9 5/8 in 53.5 ppf and 7 in 32 ppf 125 ksi, both VAM 21 (part name, S1)
- OD 244.5 mm and wall 13.84 mm; OD 177.8 mm and wall 11.51 mm (S2)
- WAAM, tested to API 5C5:2017 CAL-IV at about 1,000 bar internal and 600 bar external with about 500 t of tension and compression at 95% of yield (S1)

## Still guessed

- length
- box and pin thread form and dimensions
- wall profile through the transition
- alloy grade and heat treatment
- **Plausible, not from evidence:** 1.3 m overall length
- **Plausible, not from evidence:** 268 mm box OD, taken for the whole big section
- **Plausible, not from evidence:** the inside bored straight down to the small-pipe ID through the cone
- **Plausible, not from evidence:** threads as annular saw-teeth (5 TPI, 1.7 mm deep), not helical, no torque shoulder or seal geometry
- **Plausible, not from evidence:** carbon-steel grade (S1: primarily carbon steel)

## Model and FT-1

- Bounding box 1300.0 × 267.9 × 267.8 mm, volume 14305.4 cm³ (112297.4 g in Steel (grade not stated) by handbook density; 38195.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0411x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0411 (up axis z, height 267.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0272 (up axis y, height 267.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0158 (up axis y, height 267.92 mm)
- Fine features: smallest wall 0.267 mm at 0.0411 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an axial-plane slab 11 mm thick through the box wall (thread zone, seal groove) 108 x 47 mm on T3, full size

## Printing it on FT-1

The cross-over is about 1.3 m long and 268 mm across. The full-size slab through the box wall shows the thread teeth (1.7 mm deep,
5 mm pitch) and seal groove: those are above FT-1's resolution, so it checks the thread form, not the limit. WAAM is a
very different process (millimeter beads) from FT-1's LPBF.
