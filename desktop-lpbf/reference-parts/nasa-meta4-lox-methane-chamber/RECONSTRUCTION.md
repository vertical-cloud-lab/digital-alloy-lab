# NASA MSFC META4 4K lbf LOX/methane regeneratively cooled chamber (LPBF GRCop-84, two sections, bolted joint): reconstruction

Regeneratively cooled LOX/liquid-methane thrust chamber for lander-class in-space engines, MSFC Test Stand 115: liquid methane enters an aft manifold, cools the throat section, crosses over at the bolted mid-section joint into the barrel channels and feeds the 40-element swirl-coax injector as gas. META4 #1 (welded joint, PG055) 4 starts, 26 s; META4 #2 (bolted joint, PH135) 17 starts, 141 s with throttling from 285 to 150 psig (S1).

Catalog row `nasa-meta4-lox-methane-chamber` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity C**: the exterior (overall length, waisted barrel section, joint flanges, neck, aft flange, flange diameters, bolt counts) is scaled from NASA's photo of units #1 and #2 (S1 Fig. 15), with the scale set by the bore (5.71 in, from the stated 4 in META4X4 bore being 30 % smaller; 'close to 6 in' in S2) plus an estimated 5.5 mm wall stack at the barrel waist (+-5 %); the throat follows from the stated 4K lbf and the stated nominal 285 psig (S1 Fig. 16) with an estimated Cf; the throat position, exit size and convergence are read from the photos; channels and manifold cavities are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-meta4-lox-methane-chamber.step`](nasa-meta4-lox-methane-chamber.step), [`nasa-meta4-lox-methane-chamber.stl`](nasa-meta4-lox-methane-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 1 (PF037 Methane 4K injector: 40 swirl-coax elements, Pc 175-335 psia); Table 2 hot-fire record; META4X4 'chamber diameter reduced by 30%'; Fig. 15 photo of units #1 and #2 (proportions); Fig. 16 'Nominal Pc = 285 psig'; Fig. 14 aft flange |
| S2 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | META4 text: injector-end inner diameter close to 6 in, META4x4 4 in; two printed sections; aft inlet manifold with welded closeout; forward open manifold and welded copper flange; Fig. 20 (aft end on TS115) |
| S3 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (JPC 2017 slides)](https://ntrs.nasa.gov/citations/20170008942) (NASA MSFC, 2017-07-10) | US-gov public domain | slide 10: 'Full length - 4K-lbf thrust methane chamber' photo (aft flange and throat neck of unit #1) |
| S4 | [Performance and Stability Analyses of Rocket Thrust Chambers with Oxygen/Methane Propellants (JPC 2010)](https://ntrs.nasa.gov/citations/20100034924) (NASA MSFC, 2010-07-25) | US-gov public domain | MSFC's in-house 28- and 40-element LOX/LCH4 swirl-coax injectors ran in 5.66 in diameter combustor hardware (the 'available, high performance injector' of S2) |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig15-units.jpg`](ref-ntrs-20180006344-fig15-units.jpg): S1 Fig. 15: META4 units #1 (welded joint) and #2 (bolted joint) standing on their aft flanges; the photo the exterior is scaled from (S1; US-gov public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Bore: S1 says META4X4's chamber diameter is 30 % smaller than META4's and S2 gives META4X4 a 4 in bore, so META4's
   is 4 / 0.7 = 5.71 in; S2's 'close to 6 in' and MSFC's 5.66 in LOX/LCH4 injector hardware (S4) agree.
2. Throat: At = F / (Cf Pc) with the 4K lbf class, the nominal 285 psig printed on S1 Fig. 16 (about 300 psia) and an
   estimated Cf of 1.40 for a short sea-level nozzle.
3. Exterior: S1 Fig. 15 shows units #1 and #2 standing on their aft flanges (the 12-bolt aft flange seen end-on in S1
   Fig. 14 / S2 Fig. 20 is the ring they stand on; the forward flange and fuel manifold are on top, as the slide's
   labels say). Widths and heights of unit #2 were measured in pixels; the scale comes from the barrel waist (205 px),
   taken as the bore plus a 5.5 mm wall stack each side; heights are divided by cos 15 deg for the camera's elevation.
4. Inside: barrel to the convergence, a 25 deg cone (the neck's exterior tapers at about 18 deg), the throat just inside
   the aft flange where the photo puts it, then a short bell to an exit about 0.6 of the aft flange's diameter (S2 Fig.
   20). The barrel length then gives L* of about 33 in, a normal LOX/CH4 value.
5. Channels, manifold cavities and bolt sizes are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 4000 lbf | S1/S2: 4K lbf class (stated) | nominal |
| `Dc` | 145.1 mm | S1: META4X4 has a 4 in bore and a chamber diameter 'reduced by 30%' from META4, so 4 / 0.7 = 5.71 in; S2: 'close to 6 in'; S4: MSFC's 40-element LOX/LCH4 injectors ran in 5.66 in hardware (derived from stated numbers) — S1 Table 1 lists 6.6 in for the PF037 Methane 4K injector, which contradicts both statements; read as a misprint of 5.66 | +-0.1 in |
| `pc` | 300 psia | S1 Fig. 16: 'Nominal Pc = 285 psig' on META4 #2, so about 300 psia (stated); throttled to 150 psig | +-5 |
| `cf` | 1.4 - | est.: sea-level test with a short nozzle (area ratio about 2.5) | +-0.06 |
| `Dt` | 88.4 mm | derived: At = F / (Cf Pc) from the stated thrust class and nominal Pc | +-5 % (from Cf) |
| `mm_per_px` | 0.761 mm/px | S1 Fig. 15 (unit #2), scale set by the barrel waist = bore + 2 x wall stack | +-5 % |
| `waist_px` | 205 px | S1 Fig. 15, unit #2: barrel exterior at its waist (measured) | +-6 px |
| `wall_stack` | 5.5 mm | est.: 1 mm hot wall + 2.5 mm channel + 2 mm outer wall at the barrel waist | +-1.5 |
| `persp` | 1.035 - | S1 Fig. 15: camera about 15 deg above the units (top-face ellipses about 0.26 of their width), so heights are divided by cos 15 deg | +-0.02 |
| `L_overall` | 410 mm | S1 Fig. 15, unit #2: forward flange top to aft flange bottom, 550 px, less about 25 mm of flange top faces seen from above (scaled) | +-25 |
| `fwd_flange_od` | 279 mm | S1 Fig. 15, unit #2: forward flange / separate fuel manifold ring, 366 px (scaled) | +-6 % |
| `fwd_flange_t` | 20 mm | S1 Fig. 15, unit #2: knurled copper ring 25 px (scaled) | +-5 |
| `skin_r` | 91 / 82 / 78 / 85 / 99 mm | S1 Fig. 15, unit #2: barrel exterior radius at z 20, 60, 100, 140, 175 mm (240, 215, 205, 225, 260 px, scaled); the barrel section is waisted | +-5 % |
| `joint_z` | 210 mm | S1 Fig. 15, unit #2: bolted joint plane between the copper (barrel-side) and dark (throat-side) flanges (scaled) | +-15 |
| `joint_flange_od` | 245 mm | S1 Fig. 15, unit #2: 322 px (scaled) | +-6 % |
| `joint_flange_t` | 35 mm | S1 Fig. 15, unit #2: copper flange side 45 px (scaled); holds the crossover manifold | +-6 |
| `joint_flange2_t` | 12 mm | S1 Fig. 15, unit #2: dark flange below it, 15 px (scaled) | +-4 |
| `joint_bolts` | 16 count | S1 Fig. 15, unit #2: 8 bolt heads on the visible half (counted) | +-2 |
| `joint_bc` | 225 mm | S1 Fig. 15, unit #2: bolt heads span about 296 px (scaled) | +-12 |
| `joint_hole` | 7.1 mm | est.: 1/4 in bolts (heads about 12 px) | +-2 |
| `sleeve_r` | 80 mm | S1 Fig. 15, unit #2: brass-colored ring below the joint, 210 px (scaled) | +-5 % |
| `sleeve_len` | 51 mm | S1 Fig. 15, unit #2: 65 px (scaled) | +-6 |
| `neck_r_aft` | 63.5 mm | S1 Fig. 15, unit #2: neck where it enters the aft flange, 167 px (scaled) | +-5 % |
| `aft_flange_od` | 236 mm | S1 Fig. 15, units #1 and #2: aft flange (stands on the table), 310 px (scaled) | +-6 % |
| `aft_flange_t` | 43 mm | S1 Fig. 15, unit #2: cylindrical side 55 px (scaled); conical back face above it | +-6 |
| `aft_cone_len` | 37 mm | S1 Fig. 15 / S2 Fig. 20: conical back face from the neck to the flange rim (scaled, corrected for the view from above) | +-10 |
| `aft_bolts` | 12 count | S1 Fig. 14 and S2 Fig. 20: 12 bolt holes on the aft flange face; S1 Fig. 15: 12 oval openings where they break out on the conical back face (counted) | exact |
| `aft_bc_frac` | 0.88 - | S2 Fig. 20 / S1 Fig. 14: bolt circle about 0.88-0.92 of the aft flange OD (measured) | +-0.04 |
| `aft_hole` | 16 mm | S1 Fig. 15: openings about 20 px wide (scaled) | +-3 |
| `De` | 142 mm | S2 Fig. 20 / S1 Fig. 14: exit opening about 0.6 of the aft flange OD (0.57 across, 0.69 along the oblique view; scaled) | +-10 % |
| `z_throat` | 334 mm | S1 Fig. 15: just inside the aft flange, aft of the neck (the neck's exterior at the flange rim is still about 127 mm across); scaled position | +-15 |
| `conv_half_angle` | 25 deg | est.: the neck exterior tapers at about 18 deg in S1 Fig. 15; a 25 deg wall fits inside it with the channel stack | +-7 deg |
| `R1_over_Rt` | 1 - | est.: barrel-to-cone blend radius over throat radius | 0.5-1.5 |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `bell_theta_n` | 28 deg | est. |  |
| `bell_theta_e` | 14 deg | est. |  |
| `hot_wall` | 1 mm | est. | +-0.3 |
| `chan_h` | 2.5 mm | est. | unknown |
| `chan_w_barrel` | 2.2 mm | est.: narrows by the radius ratio to about 1.4 mm at the throat | unknown |
| `chan_count` | 96 count | plausible, not published | unknown |
| `L_cyl` | 248.7 mm | derived: barrel length that puts the throat at the scaled position | +-20 |
| `Lstar` | 32.2 in | derived from this contour (check: typical LOX/CH4 values are 30-50 in) | +-15 % |

## What the evidence pins down

- bore 5.71 in; nominal Pc 285 psig with 4,000 lbf and Cf 1.40 gives a 3.48 in throat (contraction ratio 2.69)
- overall about 410 mm on the photo; barrel 249 mm to the convergence; L* 32 in; exit about 142 mm (area ratio 2.6), a short sea-level test nozzle inside the aft flange
- two printed sections joined at a bolted 16-bolt flange pair about half way along (S1 Fig. 15)
- coolant (liquid methane) enters an aft manifold, crosses over at the mid-section joint and leaves at the forward end into the injector (S1, S2)

## Still guessed

- Cf, so the throat (+-5 %)
- the wall stack that sets the photo scale (+-1.5 mm, so +-2 % on every scaled size)
- throat position and convergence angle (hidden inside the neck and aft flange)
- channel count and sizes
- bolt sizes
- **Plausible, not from evidence:** 96 channels (2.2 mm wide at the barrel, about 1.4 mm at the throat, 2.5 mm tall, 1 mm hot wall), run straight through the joint plane
- **Plausible, not from evidence:** manifold cavities: forward open manifold, crossover at the joint, aft inlet manifold (positions only)
- **Plausible, not from evidence:** bell contour of the short nozzle
- **Plausible, not from evidence:** S2's 'unique coolant channel features' (restrictions that kept the two-phase methane stable) are not drawn
- **Plausible, not from evidence:** the separate forward fuel manifold of unit #2 is drawn as one ring with the forward flange

## Model and FT-1

- Bounding box 278.7 × 278.9 × 410.0 mm, volume 5121.9 cm³ (45124.2 g in GRCop-84 by handbook density; 13675.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0538x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0395 (up axis x, height 278.74 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0538 (up axis x, height 278.74 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0429 (up axis y, height 278.87 mm)
- Fine features: smallest wall 0.0538 mm at 0.0538 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0737 mm at 0.0538 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall slice of the throat section wall (about 100 mm of arc) on the T3 plate

## Printing it on FT-1

About 280 mm across the forward flange and 410 mm long, META4 is beyond FT-1 whole. A full-size 10 mm slice of the
throat wall (1.4 mm channels under a 1 mm hot wall) fits the T3 plate. GRCop-84 stand-in: 316L or AlSi10Mg.
