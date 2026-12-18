# Shell / Bonney Forge 1.5 in Class 150 flanged gate valve body (316L, ASTM F3184 S31603, printed at Shell Amsterdam): reconstruction

Isolation valve for Shell's Rotterdam Energy and Chemicals Park: a CE-marked printed 316L gate valve, certified by DNV through a Particular Material Appraisal, a first route to printed pressure-retaining valve bodies (S1, S2).

Catalog row `shell-bonney-forge-gate-valve-1p5-in-class150` in [`../catalog.md`](../catalog.md). Process Metal AM (type not stated), material 316L. **Fidelity D**: S1 and S2 give only the valve's size (1.5 in), class (150), alloy (ASTM F3184 S31603 = 316L) and certification; no AM drawing exists in public. The end flanges and face-to-face length are pinned by ASME B16.5 and B16.10 (S3, S4), but the body, hubs, gate chamber, seat pockets and bonnet neck are a typical gate valve shape. The gate, stem and bonnet are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`shell-bonney-forge-gate-valve-1p5-in-class150.step`](shell-bonney-forge-gate-valve-1p5-in-class150.step), [`shell-bonney-forge-gate-valve-1p5-in-class150.stl`](shell-bonney-forge-gate-valve-1p5-in-class150.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [DNV supports B.F.E. Bonney Forge on the CE marking for a pressure vessel printed with AM technology by Shell](https://www.dnv.com/news/2023/dnv-supports-b-f-e-bonney-forge-on-the-ce-marking-for-a-pressure-vessel-printed-with-am-technology-by-shell-247845/) (DNV, 2023-10-05) | copyrighted, cited only | 1.5 in, Class 150 gate valve, ASTM F3184 S31603 (316L), CE marking under PED 2014/68/EU via a DNV Particular Material Appraisal |
| S2 | [Certification for Shell's gate valve expected to boost use of AM for pressure components in the energy sector](https://www.metal-am.com/certification-for-shells-gate-valve-expected-to-boost-use-of-additive-manufacturing-for-pressure-components-in-energy-sector/) (Metal AM magazine, 2023) | copyrighted, cited only | printed at Shell's Energy Transition Campus Amsterdam for the Rotterdam park |
| S3 | [ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac, NSW Valve and Xintai)](https://www.wermac.org/valves/dim_valves_ff.html) (ASME, 2022) | copyrighted, cited only | flanged Class 150 gate valve NPS 1-1/2 face-to-face 165 mm (NPS 2: 178 mm) |
| S4 | [ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, 2020) | copyrighted, cited only | Class 150 NPS 1-1/2 flange: OD 127 mm, bolt circle 98.6 mm, 4 holes of 15.9 mm (for 5/8 in studs), raised face 2 mm high, 73.2 mm diameter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give size (1.5 in), Class 150 and 316L; ASME B16.10 gives 165 mm face-to-face and ASME B16.5 gives the 127 mm flange, 98.6 mm bolt circle, four 15.9 mm holes and the 73.2 mm raised face.
2. The body is a revolved profile (flange, hub, 33 mm barrel) with a vertical neck and bonnet flange, a gate chamber of 24 mm radius and a 38.1 mm bore.
3. Everything outside the standards is a typical proportion; the model is the body only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ff` | 165 mm | S3 (ASME B16.10, NPS 1-1/2 Class 150 flanged gate valve) | +-1.5 |
| `fl_od` | 127 mm | S4 (ASME B16.5 Class 150 NPS 1-1/2) | +-0.5 |
| `fl_t` | 17.5 mm | S4 (B16.5 minimum thickness 15.9 mm plus casting allowance; est.) | +-1.5 |
| `bolt_pcd` | 98.6 mm | S4 (stated: 3.88 in) | +-0.3 |
| `bolt_n` | 4 count | S4 | 0 |
| `bolt_dia` | 15.9 mm | S4 (5/8 in studs) | +-0.3 |
| `rf_dia` | 73.2 mm | S4 (raised face, 2.88 in) | +-0.3 |
| `rf_h` | 2 mm | S4 (Class 150 raised face 2 mm) | +-0.1 |
| `bore` | 38.1 mm | S1 size 1.5 in; full-port bore (est.) | +-2 |
| `body_r` | 33 mm | est.: typical gate valve body, wall about 9 mm on the cavity | +-5 |
| `hub_r` | 39 mm | est. | +-5 |
| `cavity_r` | 24 mm | est.: gate chamber | +-4 |
| `neck_h` | 62 mm | est.: centerline to bonnet flange face | +-10 |
| `bonnet_od` | 100 mm | est. | +-10 |
| `bonnet_t` | 14 mm | est. | +-3 |
| `stud_pcd` | 78 mm | est.: 4 x M10 bonnet studs | +-6 |
| `seat_r` | 23 mm | est.: seat-ring pocket | +-3 |

## What the evidence pins down

- 1.5 in, Class 150, 316L (ASTM F3184 S31603) gate valve printed at Shell's Energy Transition Campus Amsterdam, CE-marked with DNV in October 2023 (S1, S2)
- face-to-face 165 mm and the flange OD, bolt circle, bolt holes and raised face from ASME B16.10 and B16.5 (S3, S4)

## Still guessed

- body wall, hub shape and bonnet design
- seat ring and gate details
- whether the AM design departs from the forged shape
- **Plausible, not from evidence:** round body of 33 mm radius with 39 mm hubs
- **Plausible, not from evidence:** gate chamber 48 mm across with a sump 8 mm below the bore, and 4 mm seat pockets
- **Plausible, not from evidence:** round bonnet flange 100 mm with 4 stud holes and a 16 mm stem bore
- **Plausible, not from evidence:** full 38.1 mm bore

## Model and FT-1

- Bounding box 165.0 × 126.9 × 127.0 mm, volume 828.7 cm³ (6588.3 g in 316L by handbook density; 2212.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.118x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0867 (up axis y, height 126.92 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.118 (up axis y, height 126.92 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 126.96 mm)
- Fine features: none flagged
- Full-size section that fits: a 108 x 47 mm slab through the bore and one flange (11 mm thick) on T3 at full size; or the D40 circle around one flange bolt hole and the raised face

## Printing it on FT-1

The valve body is 165 x 127 x 130 mm, larger than FT-1's beds. A full-size 11 mm slab through the bore (flange, hub, chamber wall)
fits T3: it carries 16 mm bolt holes and 9 mm walls, all well above FT-1's limits, so this is a shape-fidelity and 316L
benchmark rather than a resolution test.
