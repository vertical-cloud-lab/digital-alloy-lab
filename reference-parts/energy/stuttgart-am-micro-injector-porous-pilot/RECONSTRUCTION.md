# University of Stuttgart AM micro-tube fuel injector (19 tubes of 0.8 / 0.4 mm, 342 holes of 250 um), IN718 LPBF: reconstruction

Fuel injector for a fuel-flexible (hydrogen and ammonia) gas-turbine burner rig: 19 printed micro-tubes spread the fuel through 342 tiny crossflow jets at the nozzle exit, a geometry only LPBF can make at this size (S1).

Catalog row `stuttgart-am-micro-injector-porous-pilot` in [`../catalog.md`](../catalog.md). Process LPBF (TruPrint 1000, 75 W, 20 um layers, 30 um spot), material IN718. **Fidelity B**: S1 (CC BY) states the 19 micro-tubes and their 0.8 / 0.4 mm size, the 342 holes of 250 um over the last 2.0 mm, the tip diameter, the 2 mm feed bore and three winglets. The bundle and taper lengths, stem, winglet size and position, hex and overall length are scaled from S1's photos against its labeled 85 mm (+-5 %), and the tube layout and hole pattern are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`stuttgart-am-micro-injector-porous-pilot.step`](stuttgart-am-micro-injector-porous-pilot.step), [`stuttgart-am-micro-injector-porous-pilot.stl`](stuttgart-am-micro-injector-porous-pilot.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AM enabled injection systems for enhanced fuel flexibility](https://doi.org/10.1051/e3sconf/202566301012) (E3S Web of Conferences 663:01012 (IGTC 2025, University of Stuttgart), 2025) | CC BY 4.0 | sec. 3.4 and Table 4: injector I_mt,d of 19 micro-tubes, OD 800 um / ID 400 um, tip OD 6.0 mm or just below, 342 jet-in-crossflow holes of 250 um over 2.0 mm of each tube, fed by a 2 mm bore; I_mt,s the same with porous caps (porosity 0.32); crown injector I_cr of 6 curved 1.2 / 0.8 mm tubes, 85 mm overall (Fig. 3d label); three centering winglets, compression-fitting mount (sec. 3.1); 6 mm combustor nozzle with a separate AM IN718 porous pilot plate (no dimensions); LPBF on a TruPrint 1000, 75 W, 1,000 mm/s, 20 um layers, 30 um spot (Tables 2-3) |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (sec. 3.4, Table 4) states the injector: 19 micro-tubes of 0.8 / 0.4 mm, a tip of 6.0 mm or just below, a 2 mm feed
   bore, and 342 holes of 250 um over the last 2.0 mm of the tubes (18 per tube); three winglets center it (sec. 3.1).
2. S1's photos (Fig. 3c-d) are scaled by the crown injector's labeled 85 mm: the tube bundle is 5.65 mm across and 11.6 mm
   long, merging over 4 mm into a 3.2 mm stem; the winglets are 12 mm long, 36.5 mm below the tip, on a 6 mm circle; a
   hex about 11 mm across and tall sits at the base, 87 mm from the tip.
3. The tubes are laid out 1 + 6 + 12 on a 1.2 mm hexagonal pitch (5.6 mm bundle). The bore ends in a plenum under the
   taper, with a 0.4 mm passage up into each tube; each tube's 18 holes are three rings of six, and its tip is capped.
   The burner's porous pilot plate is a separate part with no stated size and is not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tubes` | 19 count | S1 sec. 3.4 (stated) | 0 |
| `tube_od` | 0.8 mm | S1 sec. 3.4 (stated) | +-0.05 |
| `tube_id` | 0.4 mm | S1 sec. 3.4 (stated) | +-0.05 |
| `holes` | 342 count | S1 Table 4 (stated; 18 per tube, derived) | 0 |
| `hole_d` | 0.25 mm | S1 sec. 3.4 (stated) | +-0.03 |
| `inj_len` | 2 mm | S1 sec. 3.4 (stated: the injection extends over 2.0 mm of each tube) | +-0.2 |
| `feed_bore` | 2 mm | S1 sec. 3.4 (stated: a 2 mm inner diameter feed tube) | +-0.1 |
| `bundle_od` | 5.6 mm | S1 sec. 3.4 ('of, or just below, 6.0 mm at the tip'); Fig. 3c measures 5.65 mm against the 85 mm label; a 1 + 6 + 12 hexagonal bundle at 1.2 mm pitch gives 5.6 mm | +-0.3 |
| `tube_pitch` | 1.2 mm | plausible: hexagonal 1 + 6 + 12 layout (not stated) | +-0.1 |
| `bundle_len` | 11.6 mm | S1 Fig. 3c (measured, scaled from Fig. 3d's 85 mm label at 7.44 px/mm, +-5 %) | +-0.6 |
| `taper_len` | 4 mm | S1 Fig. 3c (measured: where the tubes merge into the stem) | +-0.5 |
| `stem_od` | 3.2 mm | S1 Fig. 3c-d (measured, +-0.3; the reference pipe is 2.0 / 3.0 mm) | +-0.3 |
| `length` | 87 mm | S1 Fig. 3c (measured tip to hex bottom; the crown injector's labeled length is 85 mm) | +-4 |
| `wing_len` | 12 mm | S1 Fig. 3c (measured; three winglets, stated, sec. 3.1) | +-1 |
| `wing_from_tip` | 36.5 mm | S1 Fig. 3c (measured: winglets start 36.5 mm below the tip) | +-2 |
| `wing_r` | 3 mm | S1 Fig. 3c (silhouette 5.4 mm for three winglets: a tip circle of about 6 mm, the nozzle bore) | +-0.3 |
| `wing_t` | 0.5 mm | est.: winglet thickness | +-0.2 |
| `hex_af` | 9.5 mm | S1 Fig. 3c-d (measured 10.8 mm as seen, across corners or flats not known) | +-1 |
| `hex_h` | 11 mm | S1 Fig. 3c-d (measured 10-11.6 mm) | +-1 |
| `collar_od` | 7.8 mm | S1 Fig. 3d (measured cone between the stem and the hex) | +-0.5 |

## What the evidence pins down

- 19 micro-tubes, 0.8 mm OD and 0.4 mm ID; 342 jet-in-crossflow holes of 250 um over 2.0 mm (S1)
- tip 6.0 mm or just below, fed by a 2 mm bore; three centering winglets (S1)
- IN718 on a TruPrint 1000: 75 W, 1,000 mm/s, 20 um layers, 30 um spot (S1)
- the 400 um channels and 200 um pores in the record are the tube bores and the porous caps of the sibling I_mt,s (porosity 0.32); the porous pilot is a separate plate around the 6 mm nozzle with no stated size (S1)

## Still guessed

- tube layout and hole pattern
- the internal split from the bore into the tubes
- winglet thickness
- whether the hex is part of the print
- **Plausible, not from evidence:** a hexagonal 1 + 6 + 12 tube bundle at 1.2 mm pitch
- **Plausible, not from evidence:** each tube's 18 holes as three rings of six, capped tips
- **Plausible, not from evidence:** a plenum and 0.4 mm passages where the 2 mm bore splits into the tubes
- **Plausible, not from evidence:** 0.5 mm winglets; the hex printed with the injector (S1 mounts it with a compression fitting)

## Model and FT-1

- Bounding box 11.0 × 9.5 × 87.0 mm, volume 1.3 cm³ (10.8 g in IN718 by handbook density; 3.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.16 (up axis y, height 9.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.41 (up axis x, height 10.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.238 (up axis x, height 10.97 mm)
- Fine features: smallest wall 0.2 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.25 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the top 15 mm of the injector (the 19-tube bundle with its 342 holes and the taper) standing upright at full size on D40

## Printing it on FT-1

Standing up, the 87 mm injector is too tall for FT-1's 15 mm, so print its top 15 mm upright on D40: the 19 tubes with
0.2 mm walls, 0.4 mm bores and 342 holes of 250 um are below FT-1's expected limits, so this is a resolution and
powder-removal benchmark against a published LPBF part. The whole injector also fits T3 lying down (9.5 mm tall), but
its tubes and bores would then print sideways, unlike the original.
