# Siemens SGT-750 burner swirler (4th-generation DLE burner), made by LPBF: reconstruction

Swirler of the 4th-generation DLE burner of the SGT-750 industrial gas turbine (S5). Compressor air flows radially inward through the main swirler's guide vanes and picks up natural gas from injection rods in each vane slot (two manifolds, M1 and M2), while a coaxial pilot swirler sits round the Rich-Pilot-Lean core (S3). Siemens has made the SGT-750 burner swirlers by AM since 2013, with more than 30,000 h of commercial operation by 2018 (S1, S2).

Catalog row `siemens-sgt-750-am-burner-swirler` in [`../catalog.md`](../catalog.md). Process LPBF, material Hastelloy X. **Fidelity D**: Siemens publishes no swirler geometry or dimensions; the burner architecture comes from S3 and S4 (radial main swirler, two injection rods per vane slot, coaxial pilot swirler round the RPL core) and every size is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-750-am-burner-swirler.step`](siemens-sgt-750-am-burner-swirler.step), [`siemens-sgt-750-am-burner-swirler.stl`](siemens-sgt-750-am-burner-swirler.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Industrialization and current field experience of additively manufactured gas turbine components]() (Siemens (conference paper, as cited in the catalog row; not read for this reconstruction), 2018) | copyrighted, cited only | catalog row source: swirler geometry only AM could produce; commercial operation since 2013, fleet leader about 30,000 h by 2017 |
| S2 | [Siemens achieves breakthrough with 3D printed combustion component for SGT-A05 (press release)](https://www.powermag.com/press-releases/siemens-achieves-breakthrough-with-3d-printed-combustion-component-for-sgt-a05/) (Siemens, mirrored by POWER magazine, 2018-08-08) | copyrighted, cited only | more than 30,000 h of commercial operation for SGT-750 burner swirlers made by AM |
| S3 | [Experimental investigation of the 4th generation DLE burner concept: emissions and fuel flexibility performance at atmospheric conditions (GT2011-46387)](https://doi.org/10.1115/GT2011-46387) (Siemens Industrial Turbomachinery AB, ASME Turbo Expo 2011, 2011) | copyrighted, cited only | 4G-DLE burner: Rich-Pilot-Lean (RPL) core with its own air and fuel; pilot (M3) fuel injected ahead of a coaxial swirler downstream of the RPL exit; main fuel (M1, M2) from two manifolds to injection rods around the radial swirlers, two in every slot between guide vanes; Figs. 3-4 prototype views (proportions only) |
| S4 | [Experimental and numerical investigation of a combustor model (GT2011-46331)](https://doi.org/10.1115/GT2011-46331) (Siemens Industrial Turbomachinery AB, ASME Turbo Expo 2011, 2011) | copyrighted, cited only | the SGT-750 combustor has a newly designed burner with a radial swirl generator; the pilot's swirling flow affects the main swirl |
| S5 | [SGT-700 DLE combustion system extended fuel capabilities (15-IAGT-101)](https://www.eiseverywhere.com/file_uploads/59e549711e9e08aa66e5ab3e38f144ea_101Finalpaper.pdf) (Siemens Industrial Turbomachinery AB, IAGT Symposium, 2015) | copyrighted, cited only | Table 1: SGT-750, 37 MW, 4th Generation DLE |
| S6 | [Siemens: 3D printing for turbine repair (burner)](https://www.eos.info/industries/customer-success-stories/energy/siemens-3d-printing-turbine-repair-burner) (EOS customer case study, n.d.) | copyrighted, cited only | the LPBF machine EOS customized for Siemens' burner repair (EOSINT M 280), used for the plate-size argument |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 establish that the SGT-750's burner swirlers have been made by AM since 2013; S5 that the SGT-750 has
   the 4th-generation DLE burner; S4 that this burner has a radial swirl generator.
2. S3 describes the 4G-DLE burner: an RPL core with its own air and fuel, pilot (M3) fuel injected ahead of a coaxial
   swirler at the RPL exit, and main fuel (M1, M2) from two manifolds to two injection rods in every slot between
   the radial swirler's guide vanes. Its Figs. 3-4 (prototype, no dimensions) give the proportions: vane height
   about 0.22 and throat about 0.48 of the swirler OD.
3. The 230 mm OD is an estimate sized to the 250 mm build plate of the 2013 LPBF machines (EOSINT M 280 class, S6).
   The 18 straight tapered vanes at 55 deg from radial, the 36 rods (5 mm, 1.8 mm bore, 0.8 mm cross holes at two
   heights) fed from two galleries in the back plate with one inlet boss each, and the 8-vane pilot swirler are
   plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `swirler_od` | 230 mm | est.: sized to fit a 250 mm build plate of the 2013 LPBF machines (EOSINT M 280 class, S6), with S3 Fig. 4 proportions | +-30 % |
| `vane_height` | 50 mm | est.: S3 Fig. 4, vane height about 0.22 of the swirler OD | +-30 % |
| `vanes` | 18 count | est.: S3 Fig. 3 shows a ring of guide vanes (count not stated) | +-6 |
| `vane_angle` | 55 deg | plausible: tangential (radial-inflow) swirler, angle from radial | +-10 |
| `vane_le_radius` | 98 mm | est. | +-30 % |
| `vane_te_radius` | 75 mm | est. | +-30 % |
| `injection_rods` | 36 count | S3: two fuel-gas injection rods in every slot between guide vanes (2 x vane count) | +-12 |
| `manifolds` | 2 count | S3: main fuel M1 and M2 through two separate manifolds | stated |
| `rod_od` | 5 mm | est. | +-2 |
| `rod_bore` | 1.8 mm | plausible | unknown |
| `injection_hole_dia` | 0.8 mm | plausible | unknown |
| `outlet_dia` | 110 mm | est.: S3 Fig. 4, throat about 0.48 of the swirler OD | +-30 % |
| `pilot_sleeve_id` | 50 mm | est. | +-30 % |
| `pilot_vanes` | 8 count | plausible: S3 says the pilot swirler is coaxial and downstream of the RPL exit (count not stated) | unknown |
| `back_plate` | 13 mm | plausible: thick enough for the two fuel galleries | unknown |
| `front_plate` | 8 mm | plausible | unknown |

## What the evidence pins down

- SGT-750 burner swirlers made by AM, in commercial operation since 2013, more than 30,000 h (S1, S2)
- the SGT-750 uses the 4th-generation DLE burner (S5), which has a radial swirl generator (S4)
- two fuel-gas injection rods in every slot between the radial swirler's guide vanes, fed by two manifolds (M1, M2); pilot swirler coaxial downstream of the RPL exit (S3)

## Still guessed

- which swirler of the burner is the AM part (main, pilot or RPL); this model draws the main radial swirler with the pilot swirler in its center
- all sizes, the vane count and angle and the fuel holes
- the material
- **Plausible, not from evidence:** 230 mm OD, 50 mm vane height, 18 vanes at 55 deg
- **Plausible, not from evidence:** rods of 5 mm with 1.8 mm bores and 0.8 mm cross holes, fed from two annular galleries in the back plate
- **Plausible, not from evidence:** 8-vane axial pilot swirler in a 50 mm sleeve
- **Plausible, not from evidence:** material Hastelloy X (S1 does not name the alloy)

## Model and FT-1

- Bounding box 229.8 × 229.9 × 98.0 mm, volume 986.9 cm³ (8112.0 g in Hastelloy X by handbook density; 2634.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.153x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.112 (up axis z, height 98.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.153 (up axis z, height 98.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0904 (up axis z, height 98.0 mm)
- Fine features: smallest wall 0.23 mm at 0.153 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.122 mm at 0.153 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 40 deg sector of the vane row sliced 11 mm thick at z 28 to 39 (two vanes, four rods with their bores and cross holes), on the T3 plate

## Printing it on FT-1

At 230 mm across and 98 mm tall the swirler is far beyond FT-1. The useful full-size test is an 11 mm slice of a
40 deg sector through the vane row at the upper injection holes (two vanes, four rods with 1.8 mm bores and 0.8 mm
cross holes), which fits the T3 plate. The back plate with its two galleries is a second slice candidate.
