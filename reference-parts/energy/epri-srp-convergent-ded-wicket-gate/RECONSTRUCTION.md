# EPRI/SRP wicket gate: wire-arc DED leaf printed onto a forged 316L bar (replaces a CF3M casting): reconstruction

Wicket gate of a hydropower turbine: one of the movable vanes ringing the runner that meter the water flow. The leaf was printed by wire-arc DED onto a forged 316L bar instead of casting the whole gate in CF3M, which cut wire use by about half against a full DED build; one gate went into SRP's century-old plant in its 2025 outage (S1).

Catalog row `epri-srp-convergent-ded-wicket-gate` in [`../catalog.md`](../catalog.md). Process wire arc DED (Lincoln Electric Additive Solutions), leaf printed onto a forged bar, material 316L. **Fidelity C**: S1's photo of the casting labels the leaf chord (18 in), the leaf height (10.2 in) and the stem diameter (4 in), which the machined AM gate matches within about 10 % in S1's photo of it. The section's thickness distribution behind the stem and the stem's place along the chord are measured from S1's transverse section with its 1 in scale bar, and the stem length is scaled from the casting photo. The nose half of the section and the lower stub are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-srp-convergent-ded-wicket-gate.step`](epri-srp-convergent-ded-wicket-gate.step), [`epri-srp-convergent-ded-wicket-gate.stl`](epri-srp-convergent-ded-wicket-gate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [How EPRI's convergent approach proves the potential of large-area DED 3D printing](https://3dprint.com/324049/how-epris-convergent-approach-proves-the-potential-of-large-area-ded-3d-printing/) (3DPrint.com, 2026-02-19) | copyrighted, cited only | text and four figures: Fig. 1, the CF3M casting (about 550 lb before machining) with labeled leaf (18 in and 10.2 in) and shaft (4 in diameter); Fig. 2, the DED build on a round 316L bar; Fig. 3, the machined AM gate; Fig. 4, a transverse section of the AM gate with a 1 in scale bar. About 250 lb of wire and 2.5 days of printing per gate at Lincoln Electric Additive Solutions; a full DED build was judged over 140 % of the casting cost; one gate destructively evaluated, one installed in SRP's 2025 outage |
| S2 | [Edison literature search: geothermal, hydro and plant spares]() (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo of the CF3M casting labels the leaf (18 in chord, 10.2 in along the stem) and the shaft (4 in diameter).
   Scaled by that diameter, the long stem runs about 36 in beyond the leaf (+-15 % for perspective).
2. S1's transverse section of the AM gate has a 1 in scale bar. A row-by-row scan of its outline gives the thickness from
   the stem axis to the pointed edge: 4.55 in at the axis, a maximum of 4.8 in 2-3 in behind it, then 3.74 in at 6 in,
   2.30 in at 8 in and 1.18 in at 9 in, with the edge at 9.47 in. The nose half is not shown and is modeled as an
   ellipse from the thickest station to the nose, which sits at 18 in minus 9.47 in.
3. The leaf is extruded 10.2 in along the stem; the 4 in stem runs through it, 36 in out on one side and an estimated
   150 mm on the other. In the AM gate the stem is the forged bar the leaf was printed onto; the model is one solid.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord` | 457 mm | S1 Fig. 1: 'leaf 18 in' labeled on the casting; S1 Fig. 3 gives about 18.3 in for the machined AM gate (scaled from its 4 in stem, +-10 %) | +-5 |
| `leaf_h` | 259 mm | S1 Fig. 1: 'leaf 10.2 in' labeled on the casting (the leaf's height along the stem); Fig. 3 gives about 11.0 in for the AM gate, +-10 % | +-10 |
| `stem_d` | 102 mm | S1 Fig. 1: 'shaft 4 in diameter' labeled; the AM gate's forged bar is about 4.3 in (109 mm) before machining (S1 Fig. 4, measured) | +-2 |
| `tail` | 241 mm | S1 Fig. 4: stem axis to the pointed (trailing) edge, 9.47 in, measured against the 1 in scale bar (+-3 %); so the stem sits 0.47 of the chord from the nose (Fig. 3 gives about 0.45) | +-8 |
| `tmax` | 122 mm | S1 Fig. 4: maximum section thickness about 4.8 in, 2 to 3 in behind the stem axis, measured against the scale bar (+-3 %); thickness / chord 0.27 | +-4 |
| `stem_up` | 900 mm | S1 Fig. 1: the long stem runs about 35-36 in beyond the leaf, scaled from its labeled 4 in diameter (+-15 %, perspective) | +-135 |
| `stem_lo` | 150 mm | est.: the short lower stub behind the casting's leaf in Fig. 1 is not measurable | +-60 |

## What the evidence pins down

- leaf chord 18 in, leaf height 10.2 in and a 4 in shaft, labeled on the casting (S1 Fig. 1)
- the leaf was printed by wire-arc DED onto a round 316L forged bar running through it; about 250 lb of wire and 2.5 days of printing per gate (S1)
- section thickness from the stem to the pointed edge, maximum about 4.8 in (S1 Fig. 4, scale bar)
- stem axis about 0.45-0.47 of the chord from the nose; long stem about 36 in beyond the leaf (S1 Figs. 1, 3, 4)
- CF3M casting about 550 lb before machining; one AM gate installed in SRP's 2025 outage (S1)

## Still guessed

- the nose half of the section
- camber (small)
- the lower stub and the stem ends
- the AM gate's leaf height, which S1's photo puts closer to 11 in
- **Plausible, not from evidence:** an elliptical nose half of the section (S1's section photo shows only the tail half)
- **Plausible, not from evidence:** a symmetric section without camber (S1's half section is nearly symmetric)
- **Plausible, not from evidence:** one stem diameter end to end, no keyway or lever seat; a 150 mm lower stub
- **Plausible, not from evidence:** flat leaf ends without fillets to the stem

## Model and FT-1

- Bounding box 1309.0 × 121.9 × 457.5 mm, volume 19556.1 cm³ (155470.7 g in 316L by handbook density; 52214.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0837x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0837 (up axis y, height 121.94 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0273 (up axis y, height 121.94 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0158 (up axis y, height 121.94 mm)
- Fine features: smallest channel/hole 0 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0 mm at 0.0837 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slab across the leaf (the whole hydrofoil section) at about 0.23x on T3; or the last 45 mm of the pointed edge, full size on T3

## Printing it on FT-1

The gate is about 1.3 m long with a 457 x 122 mm leaf section, far beyond FT-1. An 11 mm slab of the whole section at
about 0.23x fits T3 (105 x 28 mm) and shows the section shape; the pointed edge's last 45 mm fits T3 at full size and is
the thin, heat-sensitive end of a wire-arc build.
