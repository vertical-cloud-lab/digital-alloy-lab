# 3D-printed stainless steel pump impeller, 190 mm diameter: reconstruction

Impeller of a pump in the chemical water treatment system at Dukovany, installed September 2023 [S1]

Catalog row `cez-am-chemical-water-treatment-pump-impeller-dukovany` in [`../catalog.md`](../catalog.md). Process metal 3D printing (process not stated), material austenitic stainless steel (grade not stated; 316L density used). **Fidelity C**: The 190 mm diameter and "several kilograms" are stated (S1). The eye wear ring, eye, hub nose, keyed bore, periphery thickness and outlet width were scaled from CEZ's oblique press photos against that diameter (+-5 mm). Blade count and shape, inlet width and the rear hub are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cez-am-chemical-water-treatment-pump-impeller-dukovany.step`](cez-am-chemical-water-treatment-pump-impeller-dukovany.step), [`cez-am-chemical-water-treatment-pump-impeller-dukovany.stl`](cez-am-chemical-water-treatment-pump-impeller-dukovany.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Technici v jaderne elektrarne Dukovany prave montuji nahradni dil vyrobeny 3D tiskem (Dukovany technicians are installing a 3D-printed spare part)](https://www.cez.cz/cs/pro-media/tiskove-zpravy/technici-v-jaderne-elektrarne-dukovany-prave-montuji-nahradni-dil-vyrobeny-3d-tiskem-182015) (CEZ, 2023-09-22) | copyrighted, cited only | impeller diameter 190 mm, several kg, austenitic stainless steel, tests, photo gallery |
| S2 | [CEZ uses modern 3D technologies including metal 3D printing in nuclear and hydroelectric power plants](https://www.cez.cz/en/media/press-releases/cez-uses-modern-3d-technologies-including-metal-3d-printing-in-nuclear-and-hydroelectric-power-plants.-the-new-idea-saves-time-and-money-176551) (CEZ, 2023-02-22) | copyrighted, cited only | SKODA JS partnership, 600 kg capacity, 4,159 parts, non-nuclear use, lab testing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

CEZ states the 190 mm diameter, the austenitic stainless steel and "several kilograms" (S1). The researcher scaled the eye wear ring, eye, hub nose, bore, rim thickness and outlet width from CEZ's two oblique gallery photos, correcting the vertical extents for the ~47 deg view. The closed impeller is built with the field's `radial_impeller()` (nf_shapes.py): 6 mm back and front shrouds (half of the 21 mm rim less the 9 mm outlet), six log-spiral blades, a front shroud coned up from the 9 mm outlet to a 20 mm inlet width, and a 17 mm eye wear ring; then a 34 mm hub nose inside the eye and the 17 mm keyed bore. The model weighs about 3.4 kg in 316L, consistent with "several kilograms".

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_outer_diameter` | 190 mm | S1 (stated) — impeller outer diameter | +-1 |
| `eye_wear_ring_outer_diameter` | 90 mm | S1 photo 'obezne-kolo-vyrobene-3d-tiskem.jpg' scaled from the 190 mm OD (ring 543 px vs OD 1145 px, near-horizontal chords) — eye wear-ring outer diameter | +-6 |
| `eye_inner_diameter` | 80 mm | S1 same photo, scaled from OD — eye (inlet) inner diameter | +-6 |
| `hub_nose_outer_diameter` | 34 mm | S1 same photo, scaled from OD (hub sits deeper, perspective shrink ~5%) — hub nose outer diameter | +-5 |
| `shaft_bore_diameter` | 17 mm | S1 same photo, scaled from OD; keyway visible — shaft bore diameter (keyed) | +-4 |
| `axial_thickness_at_periphery` | 21 mm | S1 same photo; ellipse minor/major 0.74 gives ~47 deg view, vertical extents divided by cos(47 deg) — axial thickness at periphery (both shrouds + passage) | +-5 |
| `outlet_width_b2` | 9 mm | S1 same photo, outlet slot height corrected for view angle — outlet width b2 | +-3 |
| `blade_count` | 6 count | est.: 4 leading edges visible through the eye over about 3/4 of the circle in the S1 photos; 5 or 6 likely — blade count | +-1 |
| `mass` | 3.5 kg | est.: 'several kilograms' [S1] — mass | +-1.5 |
| `shroud_t` | 6 mm | derived: (21 mm axial thickness at the periphery - 9 mm outlet width) / 2, both from the S1 photo — back and front shroud thickness | +-2 |
| `eye_ring_height` | 17 mm | S1 photo (researcher read the machined eye wear ring as ~15-20 mm tall) — eye wear-ring height above the front shroud | +-4 |
| `inlet_width_b1` | 20 mm | est.: the front shroud curves up from the 9 mm outlet toward the eye (S1 photo); typical b1/b2 ~2 for this size — blade height at the inlet | +-6 |
| `hub_back_d` | 40 mm | est.: hub boss behind the back shroud around the 17 mm bore — rear hub boss diameter | +-8 |
| `hub_back_len` | 12 mm | est.: short rear hub boss — rear hub boss length | +-6 |
| `hub_nose_h` | 20 mm | est.: hub nose rises from the back shroud to about the eye plane; S1 photo shows it sitting a little below the eye ring — hub nose height above the back shroud | +-6 |
| `blade_t` | 4 mm | est.: typical blade thickness for a 190 mm cast-style impeller — blade thickness | +-1.5 |
| `beta1` | 20 deg | est.: typical inlet blade angle to the tangent for a small process pump — blade inlet angle | +-5 |
| `beta2` | 25 deg | est.: typical outlet blade angle to the tangent — blade outlet angle | +-5 |
| `keyway_w` | 5 mm | est.: DIN 6885 key for a 12-17 mm shaft (keyway visible in the S1 photo) — keyway width | +-1 |
| `keyway_d` | 2.3 mm | est.: DIN 6885 hub keyway depth for a 5 x 5 key — keyway depth into the hub | +-0.5 |

## What the evidence pins down

- 190 mm outer diameter, austenitic stainless, several kilograms (S1, stated)
- closed single-suction impeller with a machined eye wear ring, hub nose and keyed bore (S1 photos)
- eye ring ~90/80 mm, hub nose ~34 mm, bore ~17 mm, 21 mm thick at the rim with ~9 mm outlets (scaled from S1 photos)

## Still guessed

- blade count (+-1), angles and thickness
- inlet width and the shape of the front shroud
- rear hub and keyway size
- alloy grade and printing process (not stated)
- **Plausible, not from evidence:** six backward-curved blades, 4 mm thick, 20-25 deg to the tangent (4 leading edges seen through the eye)
- **Plausible, not from evidence:** front shroud coned from a 20 mm inlet width to the 9 mm outlet
- **Plausible, not from evidence:** rear hub boss 40 mm across and 12 mm long

## Model and FT-1

- Bounding box 189.9 × 189.9 × 61.0 mm, volume 379.5 cm³ (None g in austenitic stainless steel (grade not stated; 316L density used) by handbook density; 1013.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.188x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.18 (up axis z, height 61.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.188 (up axis z, height 61.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.11 (up axis z, height 61.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice of the rim (the 6 mm back shroud with 5 mm of blade roots) as a ~100 x 47 mm sector on T3, or the 34 mm hub nose with its keyed bore on D40

## Printing it on FT-1

At 190 mm across and ~61 mm tall the impeller does not fit FT-1 whole (best about 0.18x on T3, height-limited, which puts the blades near 0.7 mm). Print full-size sections instead: a rim sector on T3 (back shroud down, blade roots up) to check the 4 mm blades and their fillets, or the hub nose with its keyed 17 mm bore on D40. The closed passages of the whole impeller need powder removal through the 9 mm outlets.
