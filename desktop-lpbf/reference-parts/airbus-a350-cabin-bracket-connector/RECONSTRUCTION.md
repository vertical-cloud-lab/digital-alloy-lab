# Airbus A350 XWB titanium cabin bracket connector (Concept Laser M2 cusing, Ti-6Al-4V ELI, 2014): reconstruction

A small titanium bracket connector in the A350 XWB cabin, one of the many brackets that carry cabin and flight-test installations (cables, sensors, equipment) on the fuselage structure. Concept Laser and Airbus replaced a milled aluminum part with a LaserCUSING Ti-6Al-4V ELI part more than 30 % lighter, flown on A350 XWB test aircraft in 2014 (S2, S4). Not the 2017 Arconic pylon bracket (catalog row a350-xwb-pylon-bracket-arconic).

Catalog row `airbus-a350-cabin-bracket-connector` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: no dimension, drawing or usable photo is public: the topology (a bolted pad, an upright attachment tab and bionic struts) and the size are plausible estimates for a small cabin / flight-test bracket; only the material, process and the 30 % mass saving are stated (S1, S2, S4).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-a350-cabin-bracket-connector.step`](airbus-a350-cabin-bracket-connector.step), [`airbus-a350-cabin-bracket-connector.stl`](airbus-a350-cabin-bracket-connector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review: the impact of metal additive manufacturing on the aerospace industry](https://doi.org/10.3390/met9121286) (Metals 9:1286, 2019) | CC BY 4.0 (text only used) | the row: Ti-6Al-4V, 30 % lighter, waste down from about 95 % to 5 %, installed 2014 |
| S2 | [A world first: additively manufactured titanium components now onboard the Airbus A350 XWB](https://www.etmm-online.com/a-world-first-additively-manufactured-titanium-componentsnow-onboard-the-airbus-a350-xwb-a-486310/) (ETMM (Concept Laser announcement), 2014-10-24) | copyrighted, cited only | a titanium 'bracket connector' replacing a milled aluminum part, >30 % lighter; one of 'thousands of flight test installation brackets' a new design needs; development time about 6 months to about 1 month; finalist, 2014 German Industry Innovation Award |
| S3 | [Pioneering bionic 3D printing](https://www.airbus.com/en/newsroom/news/2016-03-pioneering-bionic-3d-printing) (Airbus, 2016-03-03) | copyrighted, cited only | photo captioned 'Airbus' titanium cabin bracket ... weighs 30 percent less than the traditionally milled piece' (the image itself did not download; shape not used) |
| S4 | [Concept Laser material data sheet CL 41TI ELI (search summary)](https://www.tctmagazine.com/tct-show-exhibitors-concept-laser/) (Concept Laser, c. 2016) | copyrighted, cited only | 'bionic cabin bracket in Airbus A350 XWB built on M2 cusing', material CL 41TI ELI (Ti-6Al-4V ELI) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The sources give only the material and machine (S4), the replaced part (milled aluminum) and the mass saving
   (> 30 %, S2), and that the part belongs to the flight-test-installation bracket family (S2).
2. The model is a generic small bracket with that job: a 56 x 26 x 3 mm pad with two M4 clearance holes, an upright
   34 mm tab with a 6.4 mm attachment hole, and bionic struts and a thin web between them. Every size is an estimate.
3. Check against the 30 % saving: a titanium part 30 % lighter than an aluminum one has 0.70 x 2.70 / 4.43 = 43 % of
   its volume, i.e. it must be much more open than the milled original; the strut-and-web layout reflects that.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_len` | 56 mm | est.: plausible for a small cabin / flight-test-installation bracket; no published value | +-50 % |
| `base_wid` | 26 mm | est.: plausible for a small cabin / flight-test-installation bracket; no published value | +-50 % |
| `base_t` | 3 mm | est.: plausible for a small cabin / flight-test-installation bracket; no published value | +-1.5 |
| `tab_h` | 34 mm | est.: plausible for a small cabin / flight-test-installation bracket; no published value | +-50 % |
| `tab_t` | 3 mm | est.: plausible for a small cabin / flight-test-installation bracket; no published value | +-1.5 |
| `base_hole` | 4.2 mm | est.: M4 / #8 clearance, common for cabin brackets | +-1 |
| `tab_hole` | 6.4 mm | est.: 1/4 in or M6 attachment | +-1.5 |
| `strut_dia` | 4 mm | est.: bionic struts like those in S3's photo caption ('bionic component') | +-1.5 |
| `mass_ratio` | 0.7 - | S1, S2, S3 (stated): titanium part 30 % lighter than the milled aluminum original |  |

## What the evidence pins down

- material Ti-6Al-4V ELI (CL 41TI ELI), LaserCUSING on an M2 cusing (S4)
- replaces a milled aluminum bracket and is more than 30 % lighter (S2); 'thousands' of flight-test installation brackets per new aircraft design (S2)

## Still guessed

- what the bracket connects in the cabin
- every dimension
- the bionic layout
- **Plausible, not from evidence:** the whole shape: a pad with two fastener holes, an upright tab with one attachment hole, two pairs of struts and a thin central web
- **Plausible, not from evidence:** all sizes (about 56 x 26 x 34 mm)

## Model and FT-1

- Bounding box 56.0 × 26.0 × 34.0 mm, volume 7.5 cm³ (33.1 g in Ti-6Al-4V by handbook density; 19.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.546x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis y, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.546 (up axis y, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.345 (up axis z, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bracket fits the T3 plate's footprint lying on its side but is 26 mm tall; print it at about 0.4x, or the pad with the strut feet as a full-size 11 mm slice

## Printing it on FT-1

At about 56 x 26 x 34 mm the bracket fits the T3 plate's footprint but not its 11 mm build height. Print the whole
bracket at the scale the wrapper reports (pad down), or a full-size 11 mm slice of the pad with the strut roots. A
generic shape: use it as a stand-in for small LPBF titanium cabin brackets, not as this part's geometry.
