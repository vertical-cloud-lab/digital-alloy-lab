# Fuel-salt radiolysis capsule tube and down tube, and monolithic ex situ corrosion capsule (LPBF 316H, for INL): reconstruction

Radiolysis capsule: holds fuel salt while a carrier gas flows in, over the salt and out the down tube to carry radiolysis products to analysis under 8 MeV electron pulses | corrosion capsule: salt below, zeolite absorbent above a gas-permeable support; sectioned after the test to study salt corrosion of the 316H wall [S1]

Catalog row `ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules` in [`../catalog.md`](../catalog.md). Process LPBF, material 316H. **Fidelity C**: No dimension is stated. The corrosion capsule's diameters are scaled from the S1 Fig. 2 batch photo, which has a ruler in frame, and its proportions from the S1 Fig. 4 side view; the radiolysis capsule tube and down tube diameters come from the same photo, but their lengths and all walls are estimates (grade D for those).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules.step`](ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules.step), [`ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules.stl`](ornl-lpbf-316h-inl-fuel-salt-radiolysis-and-corrosion-capsules.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively Manufactured Components for Nuclear Power Applications (ORNL/TM-2026/4722)](https://www.osti.gov/biblio/3413706 (full text https://www.osti.gov/servlets/purl/3413706; ORNL page https://www.ornl.gov/?p=232479)) (Oak Ridge National Laboratory, DOE-NE AMMT program (work package 'Component Manufacturing and Demonstrations from AM 316 SS', FY26), 2026-09) | US-gov public domain | Fig. 1 radiolysis capsule parts and assembly; Fig. 2 Renishaw AM250 batch (30 capsule tubes, 15 down tubes, 20 corrosion capsules); Fig. 3 ex situ corrosion capsule; Fig. 4 17 M2-printed corrosion capsules; Fig. 5 liner print-and-machine sequence; Fig. 6 five ATR corrosion liners and two sectioned liners; Fig. 7-12 support styles, GOM 3D-scan deviation maps and in situ imaging of liner distortion |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Three separately printed 316H parts, each a solid of revolution, stood upright as printed (S1 Sec. 2.4: downward-facing hemispherical bases on supports) on a 2 mm plate that only stands in for the build plate, so they form one solid: left, the monolithic ex situ corrosion capsule; middle, the radiolysis capsule tube; right, the radiolysis down tube. Diameters are scaled from S1 Fig. 2, which shows the 30 capsule tubes, 15 down tubes and 20 corrosion capsules of one Renishaw AM250 batch next to a ruler (ruler scale applied at the front row, with ~4 % for depth); the corrosion capsule's lengths come from the side view of the 17 M2-printed capsules (S1 Fig. 4) as ratios to its body. Inside the corrosion capsule the support is a representative perforated umbrella (S1 shows a hatched lattice band), printable without supports at 45 deg, with the central fill tube passing through it into the salt chamber. The plate adds 6.3 cm3 to the model volume and mass below.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `capsule_tube_outer_diameter` | 19 mm | S1 Fig. 2 photo (ruler in frame): the 30 capsule tubes are ~0.65 of the corrosion-capsule body width at the same depth — radiolysis capsule tube OD (the research row had estimated 20 +-10 mm from the plate count) | +-1.5 |
| `capsule_tube_wall` | 1 mm | est.: thin printed wall like the corrosion-capsule neck rim in S1 Fig. 2 — radiolysis capsule tube wall | +-0.3 |
| `capsule_tube_length` | 100 mm | est.: S1 Fig. 2 shows the tubes 4-6 diameters long where not hidden; the S1 Fig. 1 schematic is not to scale — radiolysis capsule tube length (hemispherical bottom to open top) | +-30 |
| `down_tube_od` | 5 mm | S1 Fig. 2 photo, scaled from the ruler (the 15 down tubes lie next to it) — down tube OD | +-0.5 |
| `down_tube_id` | 3 mm | est.: S1 Fig. 2 open ends — down tube bore | +-0.5 |
| `down_tube_length` | 150 mm | est.: S1 Fig. 2 (about 120 mm visible) and S1 Fig. 1 (the down tube runs from above the tee to near the salt, longer than the capsule tube) — down tube length | +-30 |
| `corr_neck_od` | 19.8 mm | S1 Fig. 2 photo, open ends of the front-row capsules scaled from the ruler (19.4 mm) with ~4 % for their distance behind it — corrosion capsule neck OD | +-1.0 |
| `corr_body_od` | 29.1 mm | S1 Fig. 4 side view: body/neck width ratio 1.47, times the neck OD — corrosion capsule body OD (salt chamber) | +-2 |
| `corr_body_len` | 57 mm | S1 Fig. 4: 1.95 body diameters from the dome bottom to the shoulder — body length including the hemispherical bottom | +-5 |
| `corr_neck_len` | 38 mm | S1 Fig. 4: 1.32 body diameters from the shoulder to the neck rim — shoulder plus neck length | +-4 |
| `corr_fill_tube_od` | 6.5 mm | S1 Fig. 2 (ruler-scaled, 6.2-6.6 mm) and S1 Fig. 4 (0.23 of the body) — central fuel-salt fill tube OD | +-0.5 |
| `corr_fill_tube_id` | 3.3 mm | S1 Fig. 2 open ends, ruler-scaled — fill tube bore | +-0.5 |
| `corr_fill_tube_proud` | 6.5 mm | S1 Fig. 4: tube stands ~0.23 body diameters above the neck rim — fill tube length above the neck rim | +-2 |
| `corr_body_wall` | 1.5 mm | est.: salt-chamber wall, sectioned after the test (S1); not stated — body wall | +-0.5 |
| `corr_neck_wall` | 1 mm | est.: S1 Fig. 2 and 4 show a thin rim at the open neck — neck wall | +-0.3 |
| `support_edge_z` | 44 mm | S1 Fig. 4: a faint seam on the body ~0.45 body diameters below the shoulder, taken as where the support meets the wall — height of the support's outer lower edge above the dome bottom | +-5 |
| `support_t` | 3 mm | est.: S1 Fig. 3 hatches a band a few mm thick — gas-permeable support thickness (vertical) | +-1 |
| `support_hole_d` | 1.2 mm | est.: S1 calls the support gas-permeable and hatches it as a lattice; drawn here as axial holes — support perforation diameter | +-0.4 |
| `support_pitch` | 2.4 mm | est.: two hole diameters — support perforation pitch (square grid) | +-0.5 |
| `plate_t` | 2 mm | est.: a stand-in for the build plate, so the separately printed parts form one solid (not a part) — common base plate |  |
| `gap` | 6 mm | est.: layout spacing between the parts on the plate — spacing between parts |  |

## What the evidence pins down

- radiolysis capsule: a printed test tube with a hemispherical bottom plus a separate printed down tube; compression fittings (not printed) join them so gas flows in, over the salt and out the down tube (S1 Fig. 1)
- corrosion capsule: one piece with a domed salt chamber, a shoulder, an open neck for zeolite, a central fill tube standing above the neck and a gas-permeable support between the two chambers (S1 Fig. 3-4)
- sizes relative to a ruler and to each other (S1 Fig. 2 and 4)

## Still guessed

- radiolysis tube lengths (+-30 mm)
- the support's real lattice form and its height
- walls
- end details for the compression fittings (plain tube ends modeled)
- **Plausible, not from evidence:** the gas-permeable support drawn as a 3 mm umbrella-shaped plate rising 45 deg to the fill tube, perforated by 72 axial 1.2 mm holes (S1 hatches a lattice band; its form is not shown)
- **Plausible, not from evidence:** the fill tube ending at the underside of the support, opening into the salt chamber (S1 Fig. 3 draws it reaching the support)
- **Plausible, not from evidence:** wall thicknesses (1.0-1.5 mm)

## Model and FT-1

- Bounding box 77.1 × 41.1 × 152.0 mm, volume 25.8 cm³ (205.1 g in 316H by handbook density; 68.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.268x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.268 (up axis y, height 41.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.213 (up axis y, height 41.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.134 (up axis x, height 77.1 mm)
- Fine features: smallest wall 0.268 mm at 0.268 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.321 mm at 0.268 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the corrosion capsule's shoulder region (support, fill tube and neck root), a 15 mm slice through the axis, or the whole capsule at ~0.37x on T3

## Printing it on FT-1

None of the three fits FT-1 full size (the corrosion capsule is 29 x 101 mm, the tubes 100-150 mm long). The useful full-size test is a 15 mm tall band of the corrosion capsule through the shoulder: the perforated 45 deg support, the fill tube and the neck, on the D40 plate (29 mm across). The 1.2 mm support holes are fine for FT-1; the domes need rigid supports, as S1 found for the liners.
