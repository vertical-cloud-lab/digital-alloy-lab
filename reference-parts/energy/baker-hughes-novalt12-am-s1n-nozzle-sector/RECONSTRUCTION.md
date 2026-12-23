# Baker Hughes NovaLT12 S1N first-stage nozzle sector (DMLM, NP110), doublet sector of a 22-sector ring: reconstruction

First-stage high-pressure turbine nozzle of the Baker Hughes NovaLT12 (about 12 MW) gas turbine: a ring of 22 sectors that turns the combustor gas onto the first rotor. Baker Hughes prints sectors by DMLM in NP110; five AM sectors ran more than 20,000 h in a commercial unit by 2023 (S1).

Catalog row `baker-hughes-novalt12-am-s1n-nozzle-sector` in [`../catalog.md`](../catalog.md). Process DMLM, material CM247LC. **Fidelity D**: Tripoli et al. (S1) give the 22-sector ring, process, alloy family and test record, but no dimension is published; the ring size comes from the ~12 MW class and the airfoil, platforms and cooling are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-novalt12-am-s1n-nozzle-sector.step`](baker-hughes-novalt12-am-s1n-nozzle-sector.step), [`baker-hughes-novalt12-am-s1n-nozzle-sector.stl`](baker-hughes-novalt12-am-s1n-nozzle-sector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing Gas Turbine High Pressure Nozzles: Design and Validation (Tripoli, Wluka, Colantoni, Del Turco)]() (Baker Hughes / Nuovo Pignone, 11th International Gas Turbine Conference (IGTC 2023), 2023) | copyrighted, cited only | NovaLT12 S1N cooled nozzle ring of 22 sectors; DMLM in NP110 (gamma-prime Ni superalloy of the Rene 108 / CM247LC family, patent EP3426811B1), HIP, heat treatment and machining; prototype ring with cast and AM 'rainbow' sectors completed 56 cycles and 81 firing hours; five AM sectors in a commercial NovaLT12 ran more than 20,000 h, borescope every 8,000 h; trailing-edge hub fillet the most demanding location; geometry in Figs. 2-5 (as cited in the Edison answers; no dimensions) |
| S2 | [Nickel-based superalloy for additive manufacturing (patent EP3426811B1)](https://patents.google.com/patent/EP3426811B1) (Baker Hughes, n.d.) | copyrighted, cited only | NP110 alloy (as cited in the Edison answer; not read here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the ring (22 sectors), process, alloy family and validation, with figures but no dimensions.
2. The ring is sized from the ~12 MW class: 150 mm inner radius, 38 mm span, 42 mm chord, 360/22 = 16.4 deg per
   sector, taken as a doublet.
3. Airfoil: cambered NACA-like section turning 70 deg; hollow with a 1.6 mm wall, four film rows of 0.6 mm holes and
   8 trailing-edge slots; platforms 4 mm; all plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `sectors` | 22 count | S1: 22 sectors in the S1N ring | stated |
| `airfoils_per_sector` | 2 count | est.: doublet sectors, 44 vanes (S1 states sectors, not vanes per sector) | +-1 |
| `r_in` | 150 mm | est.: ~12 MW class, first-stage nozzle | +-20 % |
| `span` | 38 mm | est. | +-30 % |
| `chord` | 42 mm | est. | +-30 % |
| `turning` | 70 deg | est.: typical first-stage nozzle | +-10 deg |
| `tmax` | 0.3 - | est. | +-0.05 |
| `te_thk` | 1.4 mm | est. | +-0.5 |
| `platform_t` | 4 mm | est. | +-1.5 |
| `cavity_wall` | 1.6 mm | plausible | +-0.6 |
| `film_hole` | 0.6 mm | plausible | unknown |
| `film_rows` | 4 count | plausible: film rows on the airfoil | +-2 |
| `te_slots` | 8 count | plausible | +-4 |

## What the evidence pins down

- 22 sectors in the NovaLT12 S1N ring; five AM sectors in a commercial unit (S1)
- DMLM in NP110 (Rene 108 / CM247LC family), then HIP, heat treatment and machining (S1, S2)
- prototype ring with cast and AM sectors: 56 cycles, 81 firing hours; commercial: more than 20,000 h, borescope every 8,000 h (S1)
- the trailing-edge hub fillet is the most demanding location (S1)

## Still guessed

- all dimensions
- airfoils per sector
- the internal cooling scheme
- platform detail
- **Plausible, not from evidence:** 150 mm inner radius, 38 mm span, 42 mm chord, two airfoils per sector
- **Plausible, not from evidence:** a hollow airfoil with 0.6 mm film holes and 8 trailing-edge slots, feed open through the outer platform
- **Plausible, not from evidence:** plain platforms with two hooks (the real ones have seals and splitlines)
- **Plausible, not from evidence:** density: NP110 is a proprietary gamma-prime Ni superalloy of the Rene 108 / CM247LC family, so CM247LC's density is used

## Model and FT-1

- Bounding box 53.3 × 58.5 × 54.0 mm, volume 36.6 cm³ (313.0 g in CM247LC by handbook density; 97.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.281x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.206 (up axis x, height 53.31 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.281 (up axis x, height 53.31 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.278 (up axis z, height 54.0 mm)
- Fine features: smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.169 mm at 0.281 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one airfoil with its platform strips cut to 11 mm of span (42 mm chord, hollow wall and film holes) full size on the T3 plate

## Printing it on FT-1

The sector (about 80 x 55 x 38 mm) is too tall for FT-1's 11 mm build. A full-size 11 mm span slice of one airfoil
fits the T3 plate; the 0.6 mm film holes are under FT-1's clearing limit and the 1.6 mm wall is fine.
