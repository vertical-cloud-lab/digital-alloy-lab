# Siemens SGT-400 additively manufactured turbine blade (Materials Solutions, full-load engine test 2017): reconstruction

Rotor blade of the turbine of the Siemens SGT-400 13 MW industrial gas turbine: 180 g, run at 13,000+ rpm with gas over 1,250 C and an 11 t centrifugal load. In 2017 Siemens and Materials Solutions ran printed blades of the conventional design and of a new design with revised internal cooling at full load, the first full-load engine test of AM turbine blades (S1).

Catalog row `siemens-sgt-400-am-turbine-blades` in [`../catalog.md`](../catalog.md). Process LPBF (EOS), material Mar-M-247. **Fidelity C**: proportions read off the Siemens press photo (S1); absolute size from the stated 180 g blade mass (S3), consistent with the stated 480 m/s tip speed and 11 t load (S1, S2); airfoil sections, cavity and fir-tree detail are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-400-am-turbine-blades.step`](siemens-sgt-400-am-turbine-blades.step), [`siemens-sgt-400-am-turbine-blades.stl`](siemens-sgt-400-am-turbine-blades.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Siemens achieves breakthrough with 3D printed gas turbine blades (press release, reposted)](https://idw-online.de/en/news669487) (Siemens AG via idw-online, 2017-03-14) | copyrighted, cited only | SGT-400, 13,000 rpm, gas over 1,250 C, over 1,600 km/h, 11 t load, cooling air over 400 C; polycrystalline nickel superalloy powder; Materials Solutions, Worcester; photos idw newsimage 285588 (blades in a disc) and 285589 (single blade) |
| S2 | [Emerging technology awards: manufacturing](https://www.asme.org/) (ASME Mechanical Engineering magazine, 2017) | copyrighted, cited only | 13,600 rpm and a blade tip speed of 480 m/s |
| S3 | [Siemens 3D prints power turbine blades](https://digitalengineering247.com/article/siemens-3d-prints-power-turbine-blades) (Digital Engineering 24/7 (Reuters interview), 2017) | copyrighted, cited only | 'the blade weighs 180 grams' (Siemens AM team lead) |
| S4 | [A review on the processing of aero-turbine blade using 3D print techniques](https://doi.org/10.3390/jmmp6010016) (J. Manuf. Mater. Process., 2022) | CC BY 4.0 | summary of the Siemens test conditions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Proportions from S1's single-blade photo (413 x 550 px): airfoil 220 px, platform 200 px (240 with seal
   wings), shank and root 255 px tall and 190 px axially.
2. Scale from the 180 g mass (S3): a first build at 0.194 mm/px weighed 309 g in Mar-M-247 (8.54 g/cm3), so all
   lengths were scaled by 0.835 to 0.162 mm/px (+-10 %): span 36 mm, platform 32 mm, root 31 mm axially,
   overall about 80 mm, 21 cm3.
3. Check: with the center of mass near 0.29-0.30 m, 180 g at 13,600 rpm pulls about 10.5-11 t, as S1 states, and
   the tip sits at about 0.33 m, as the 480 m/s tip speed (S2) gives.
4. The airfoil is three lofted spline sections (hub, mid, tip); the cavity is an inner offset of them (1.3 mm
   walls) fed by a slot up through the root; 14 trailing-edge slots follow the photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass_ref` | 180 g | S3 (stated 180 g) | +-5 % |
| `tip_radius` | 335 mm | derived: 480 m/s at 13,600 rpm (S2) gives 337 mm; 1,600 km/h at 13,000 rpm (S1) 326 mm | +-10 |
| `span` | 35.6 mm | S1 photo 220 px x 0.162 mm/px (scale from the 180 g mass) | +-12 % |
| `hub_chord` | 28.4 mm | S1 photo, airfoil root about 0.8 x the platform's axial length (foreshortened est.) | +-20 % |
| `tip_chord` | 25 mm | S1 photo, slight taper | +-20 % |
| `hub_turning` | 105 deg | est.: HP rotor blade (inlet 40 deg, exit -65 deg) | +-15 deg |
| `tip_turning` | 90 deg | est. | +-15 deg |
| `hub_tmax` | 0.22 - | est.: thickness/chord at the hub | +-0.04 |
| `tip_tmax` | 0.16 - | est. | +-0.04 |
| `te_thk` | 1 mm | est.: cooled trailing edge with a slot row (S1 photo) | +-0.3 |
| `platform_ax` | 32.4 mm | S1 photo, platform 200 px axially without the seal wings | +-12 % |
| `platform_tan` | 23.4 mm | derived: pitch at the platform radius for about 65 blades (est.) | +-20 % |
| `platform_t` | 3.3 mm | S1 photo | +-1.5 |
| `seal_wing` | 5.2 mm | S1 photo, seal wings project about 20 px fore and aft | +-2 |
| `shank_h` | 15.4 mm | S1 photo, shank 95 px tall | +-15 % |
| `shank_tan` | 10 mm | est. | +-3 |
| `root_h` | 25.9 mm | S1 photo, root block 160 px tall | +-15 % |
| `root_ax` | 30.8 mm | S1 photo, root 190 px axially | +-12 % |
| `root_tan` | 21.7 mm | est.: fir-tree width (the disc photo shows about 3 lobes per side) | +-5 |
| `fir_lobes` | 3 count | S1 photo 285588 (blades in a disc), about 3 lobes per side | +-1 |
| `cavity_wall` | 1.3 mm | plausible: hollow airfoil, cavity offset 1.3 mm inside the section from 12 to 70 % of the camber | unknown |
| `te_slots` | 14 count | S1 photo, a row of slots along the trailing edge (about 14 visible) | +-4 |
| `te_slot` | 0.8 mm | est. | +-0.3 |

## What the evidence pins down

- blade mass 180 g (S3), matched by the model's volume; tip radius about 0.33 m from the stated tip speed (S1, S2)
- layout from S1's photo: tapered, twisted airfoil with a slot row along the trailing edge, platform with seal wings fore and aft, a shank and a root about as tall as the airfoil
- full-load test at 13,000-13,600 rpm, gas over 1,250 C, 11 t centrifugal load (S1, S2)

## Still guessed

- stage, blade count (about 65 from the platform pitch, est.)
- internal cooling layout (S1: a new design with revised internal cooling was tested)
- fir-tree profile
- **Plausible, not from evidence:** airfoil sections (circular-arc camber, 105-90 deg turning, NACA-like thickness) and their stacking
- **Plausible, not from evidence:** the hollow cavity (1.3 mm walls, 12-70 % of the camber) open at the tip rim and fed by a slot through the root
- **Plausible, not from evidence:** three-lobe fir tree (S1's own blade photo shows an unmachined block root)
- **Plausible, not from evidence:** alloy: S1 says only 'polycrystalline nickel superalloy'; Mar-M-247 is used for the mass estimate

## Model and FT-1

- Bounding box 41.8 × 23.4 × 80.2 mm, volume 21.2 cm³ (180.9 g in Mar-M-247 by handbook density; 56.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.47x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.47 (up axis y, height 23.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.42 (up axis y, height 23.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.257 (up axis x, height 41.8 mm)
- Fine features: smallest wall 0.376 mm at 0.47 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.376 mm at 0.47 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm span slice of the airfoil (28 mm chord, cavity and trailing-edge slots), full size on the T3 plate

## Printing it on FT-1

At about 41 x 23 x 80 mm the blade is beyond FT-1 whole. Full size, an 11 mm slice of the airfoil (28 mm chord,
cavity and trailing-edge slots) lies on the T3 plate and tests the 0.8 mm slots and the thin trailing edge; or
the platform and root (32 x 23 mm, cut 11 mm thick) as a fir-tree accuracy check. Lying on its side the whole
blade needs about 0.45x on the T3 plate.
