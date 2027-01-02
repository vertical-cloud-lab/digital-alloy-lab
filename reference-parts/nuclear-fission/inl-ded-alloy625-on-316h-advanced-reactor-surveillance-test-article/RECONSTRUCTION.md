# Additive-manufacturing-integrated flat surveillance test article (AMSTA): DED Alloy 625 drivers on a wrought 316H specimen, with 316H columns: reconstruction

Self-loading surveillance coupon: the thermal expansion mismatch between the Alloy 625 drivers and the 316H gauge imposes a controlled cyclic strain on the 316H specimen during plant temperature cycles, so creep-fatigue and corrosion-fatigue damage can be monitored in the reactor environment [S1]

Catalog row `inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article` in [`../catalog.md`](../catalog.md). Process DED (powder, laser) of Alloy 625 onto wrought 316H, then EDM, machining and laser welding, material Alloy 625 (DED drivers) with wrought 316H specimen and columns; 8.2 g/cm3 blended density. **Fidelity B**: The driver-specimen outline is a dimensioned drawing (S1 Fig. 2c: 50 x 52 mm, 4 mm flanges, 13.8 mm recesses, 6.70 mm shoulder, 3.00 mm gauge, R1.80 transitions) and the 10 mm plate and deposit sizes are stated in the text; only the slice thickness, the column-to-stem slot and the gauge width (derived from the shoulder and R1.80) are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article.step`](inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article.step), [`inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article.stl`](inl-ded-alloy625-on-316h-advanced-reactor-surveillance-test-article.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Demonstration and Validation of Surveillance Test Articles for Monitoring Material Degradation in Advanced Nuclear Reactors (INL/RPT-26-95089)](https://www.osti.gov/biblio/17428147 (full text https://www.osti.gov/servlets/purl/17428147)) (Idaho National Laboratory, 2026-09) | US-gov public domain | Fig. 2 AMSTA fabrication steps (Alloy 625 DED blocks on 316H plate, EDM sectioning, driver-specimen dimensions in Fig. 2c, schematic Fig. 2d, finished article with 316H columns Fig. 2e); thermal-cycling strain data; 404 h FLiNaK exposure; Fig. 15 DED interface micrographs and EDS; Fig. 26 creep at 700 C/130 MPa; Fig. 8 machined CISTA (not AM) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The I-shaped driver-specimen slice is drawn from the dimensioned outline of S1 Fig. 2c as one polyline (flanges, 22.4 mm stems, then the 316H specimen across the 10 mm plate: 6.70 mm shoulders, R1.80 arcs, a 3.00 mm gauge), extruded to an estimated 1.5 mm. The two 316H columns fill the recesses with a 1 mm slot to the stem and are fused to the flanges where S1 Fig. 2e shows the welds. The DED deposit blocks of Fig. 2a (55 x 16 x 30 mm) are recorded as dimensions but are machined away; the model is the finished article.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ded_alloy_625_block_length` | 55 mm | S1 Sec. 2.1 (stated nominal) — DED Alloy 625 block length | +-1 |
| `ded_block_width` | 16 mm | S1 Sec. 2.1 (stated nominal) — DED block width | +-1 |
| `ded_block_height` | 30 mm | S1 Sec. 2.1 (stated nominal) — DED block height | +-1 |
| `316h_plate_thickness` | 10 mm | S1 Sec. 2.1 (stated) — 316H plate thickness | +-0.1 |
| `article_width` | 50 mm | S1 Fig. 2c (dimensioned drawing of the driver-specimen assembly) — overall width | +-0.1 |
| `article_height` | 52 mm | S1 Fig. 2c — overall height | +-0.1 |
| `flange_t` | 4 mm | S1 Fig. 2c — driver flange (end bar) thickness | +-0.1 |
| `recess_w` | 13.8 mm | S1 Fig. 2c (13.80 from the outer edge to the driver stem, both sides) — recess width beside the stem | +-0.1 |
| `shoulder_w` | 6.7 mm | S1 Fig. 2c — 316H specimen shoulder width | +-0.05 |
| `gauge_l` | 3 mm | S1 Fig. 2c detail B — reduced gauge length | +-0.05 |
| `transition_r` | 1.8 mm | S1 Fig. 2c detail B (R1.80 between shoulder and gauge) — gauge transition radius | +-0.05 |
| `slice_t` | 1.5 mm | est.: not stated; S1 Fig. 2b shows about ten driver-specimen slices cut by EDM across the 16 mm wide deposit — article thickness (out of plane) | +-0.5 |
| `column_gap` | 1 mm | est.: S1 Fig. 2e-f, a narrow slot between each column and the driver stem — slot between column and stem | +-0.5 |

## What the evidence pins down

- outline 50 x 52 mm with 4 mm driver flanges and 13.8 mm recesses (S1 Fig. 2c)
- 316H specimen through the 10 mm plate thickness, shoulder 6.70 mm, gauge 3.00 mm long with R1.80 transitions (S1 Fig. 2c, sec. 2.1)
- Alloy 625 deposited as 55 x 16 x 30 mm blocks on both faces of the 316H plate, then cut into slices by EDM (S1 sec. 2.1, Fig. 2a-b)
- two wrought 316H columns in the recesses, laser-welded to the drivers (S1 Fig. 2e)

## Still guessed

- article thickness (+-0.5 mm)
- gauge width 3.1 mm (from the shoulder width and the R1.80 transition)
- weld bead shape (columns are simply fused to the flanges)
- **Plausible, not from evidence:** 1.5 mm article thickness (not stated)
- **Plausible, not from evidence:** 1 mm slot between each column and the driver stem
- **Plausible, not from evidence:** small R0.50 and R1.00 corner fillets of Fig. 2c are left sharp

## Model and FT-1

- Bounding box 50.0 × 1.5 × 52.0 mm, volume 3.5 cm³ (28.7 g in Alloy 625 (DED drivers) with wrought 316H specimen and columns; 8.2 g/cm3 blended density by handbook density; 9.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.94x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.94 (up axis y, height 1.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.496 (up axis y, height 1.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis x, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole article at 0.94x on T3 (it is 52 mm tall against the 47 mm usable plate depth), or the full-size driver-specimen slice without columns turned to fit

## Printing it on FT-1

At 50 x 52 x 1.5 mm the article lies flat on the T3 plate at 0.94x (the plate is 47 mm deep inside the margins). An all-LPBF version would print the drivers and specimen in one alloy, which defeats the expansion mismatch; FT-1 is better used for the Alloy 625 driver alone, or for a bimetallic coupon if FT-1 can switch powders.
