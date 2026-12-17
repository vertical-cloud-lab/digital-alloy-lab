# Fire-protection water pump impeller (108 mm, reverse-engineered replacement): reconstruction

Rotating impeller of a fire protection pump that is in constant rotating operation and provides water pressure for the plant's fire protection system [S1]

Catalog row `siemens-am-fire-pump-impeller-krsko` in [`../catalog.md`](../catalog.md). Process metal powder bed fusion (LPBF assumed), material stainless steel (grade not stated; 316L density used). **Fidelity C**: The 108 mm outer diameter is stated (S1, S2, S5); the eye, neck, bore and length are scaled from Siemens' photo of the original, a polymer prototype and the printed impeller side by side (S4). Blade count, angles and thickness are hidden between the shrouds and estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-am-fire-pump-impeller-krsko.step`](siemens-am-fire-pump-impeller-krsko.step), [`siemens-am-fire-pump-impeller-krsko.stl`](siemens-am-fire-pump-impeller-krsko.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Siemens sets milestone: first 3D printed part operating in nuclear power plant](https://press.siemens.com/global/en/pressrelease/siemens-sets-milestone-first-3d-printed-part-operating-nuclear-power-plant) (Siemens AG (press release PR2017030221PSEN), 2017-03-09) | copyrighted, cited only | 108 mm diameter, fire protection pump in constant rotation, testing and CT scan, infographic |
| S2 | [Siemens prints part for Krško plant](https://www.world-nuclear-news.org/articles/siemens-prints-part-for-krsko-plant) (World Nuclear News, 2017-03-09) | copyrighted, cited only | 108 mm, original from 1981, OEM out of business, Finspång printing, operating since January |
| S3 | [First 3D-printed part in nuclear plant](https://www.thechemicalengineer.com/news/first-3d-printed-part-in-nuclear-plant/) (The Chemical Engineer (IChemE), 2017-03) | copyrighted, cited only | stainless steel, 30 h print, sandblasted, machined and balanced (page returned 403 to the fetcher; facts taken from the search-engine extract of the page) |
| S4 | [Siemens nuclear power plant part (3D-printed impeller at Krško)](https://3dprint.com/167384/siemens-nuclear-power-plant-part/) (3DPrint.com, 2017-03) | copyrighted, cited only | photo (Image: Siemens) of original impeller, polymer prototype and printed metal replacement side by side |
| S5 | [Siemens first 3D printed part installed in Slovenia's Krško nuclear power plant](https://www.power-technology.com/news/newssiemens-first-3d-printed-part-installed-in-slovenias-krko-nuclear-power-plant-5760138) (Power Technology, 2017-03-09) | copyrighted, cited only | metallic 108 mm impeller, fire protection water pump, constant rotation |
| S6 | [NRC Activities in Advanced Manufacturing Technologies (LWRS Spring Meeting)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC Office of Nuclear Reactor Regulation, 2025-04-29) | US-gov public domain | slide 6: 'Installation of AM water impeller - Slovenia' listed among international developments |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The press release gives only the 108 mm diameter. Siemens' photo (S4) shows the original 1981 impeller, a blue polymer prototype and the printed metal impeller side by side; the neck, eye and bore were scaled from it against the 108 mm diameter (+-10 % in the plane). The closed impeller is built with the field's shared `radial_impeller()` builder (nf_shapes.py): back shroud and hub, six log-spiral blades, a coned front shroud and a raised eye neck, then the keyed bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_outer_diameter` | 108 mm | S1, S2, S5 (stated) — impeller outer diameter | +-0.5 |
| `eye_neck_outer_diameter` | 52 mm | est.: scaled from S4 photo, neck ~0.48 of OD measured horizontally on the metal part — eye neck (suction wear-ring land) outer diameter | +-6 |
| `shaft_bore_diameter` | 23 mm | est.: scaled from S4 photo, bore ~0.21 of OD — shaft bore diameter | +-4 |
| `eye_inner_diameter` | 42 mm | est.: S4 photo, inner edge of raised neck ~0.39 of OD — eye (inlet) inner diameter | +-6 |
| `eye_neck_axial_height_above_front_shroud` | 8 mm | est.: S4 oblique photo — eye neck axial height above front shroud | +-4 |
| `overall_axial_length` | 30 mm | est.: S4 oblique photo, shroud-to-shroud plus neck and hub — overall axial length | +-8 |
| `outlet_width` | 7 mm | est.: S4 photo, outlet slots narrow relative to OD — outlet width (between shrouds) | +-3 |
| `blade_count` | 6 count | est.: ~3 outlets visible on the near half in S4 photo — blade count | +-2 |
| `keyway_width` | 6 mm | est.: typical DIN 6885 key for ~22-25 mm shaft; keyway notch visible in S4 — keyway width | +-2 |
| `shroud_t` | 3 mm | est.: typical cast/printed shroud for a 108 mm impeller — back and front shroud thickness | +-1 |
| `inlet_width` | 10 mm | est.: front shroud cones down from the eye to the 7 mm outlet; fills the 30 mm overall length — blade height at the inlet (b1) | +-3 |
| `hub_od` | 36 mm | est.: hub around the 23 mm bore with a 6.5 mm wall, inside the 42 mm eye — hub boss diameter | +-5 |
| `hub_len` | 6 mm | est.: closes the 30 mm overall length (30 = hub 6 + shroud 3 + inlet 10 + shroud 3 + neck 8) — hub boss length behind the back shroud | +-4 |
| `blade_t` | 3 mm | est.: typical blade thickness at this size — blade thickness | +-1 |
| `beta1` | 20 deg | est.: typical inlet blade angle for a low-specific-speed fire pump — blade inlet angle to the tangent | +-5 |
| `beta2` | 25 deg | est.: typical outlet blade angle — blade outlet angle to the tangent | +-5 |
| `keyway_depth` | 2.8 mm | est.: DIN 6885 hub keyway depth for a 6 mm key — keyway depth into the hub | +-0.5 |

## What the evidence pins down

- 108 mm outer diameter (stated)
- closed single-suction impeller with a raised eye neck and a keyed bore (photo S4)
- proportions of neck, eye and bore relative to the 108 mm diameter (photo S4)

## Still guessed

- blade count, shape and thickness
- shroud thicknesses and the axial length (+-8 mm)
- exact alloy (stainless, grade not stated)
- **Plausible, not from evidence:** six backward-curved blades with 20-25 deg angles, 3 mm thick
- **Plausible, not from evidence:** front shroud coned from a 10 mm inlet width to the 7 mm outlet
- **Plausible, not from evidence:** hub boss 36 mm across and 6 mm long behind the back shroud

## Model and FT-1

- Bounding box 107.9 × 108.0 × 30.0 mm, volume 63.9 cm³ (508.4 g in stainless steel (grade not stated; 316L density used) by handbook density; 170.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.367x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.332 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.193 (up axis z, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 36 mm core of the impeller (hub, eye neck and blade roots) on the D40 plate, or the whole impeller at 0.33x

## Printing it on FT-1

The 108 mm impeller does not fit FT-1 whole (the T3 plate is 51 mm deep). Print it at about 0.42x on T3 (45 mm across, 13 mm tall would exceed 11 mm, so lay it hub-down at 0.36x), or print the full-size 36 mm core on the D40 plate to test the blade roots and eye neck. The closed blade passages need powder removal through the outlets; leave them open by printing the back shroud and blades only (an open-impeller coupon).
