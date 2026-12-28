# UTC duplex fuel injector body cast around an AM sacrificial core (US 9,975,169 B2): reconstruction

Duplex (liquid plus natural gas) fuel injector for a gas turbine combustor, mounted on the diffuser case by flange 106 with the tip 108 in the combustor swirler. S1's point is the method: the injector's nested passages and insulating volumes are printed as one self-supporting refractory-metal (Mo, Nb, Ta, W) or ceramic core by DMLS, the body is cast around it, and the core is leached out, replacing a multi-piece brazed build-up.

Catalog row `utc-additive-core-duplex-fuel-injector-patent-us9975169` in [`../catalog.md`](../catalog.md). Process investment or die casting around an LPBF (DMLS) refractory-metal sacrificial core, material IN625. **Fidelity C**: outside proportions measured on S1 FIG. 3 and internal layering from FIG. 4-5 (public domain), scaled by reading inlet 100 as a 1/2 in tube end (+-30 %); S1 states no dimension; the flange plan shape, bolt holes and counterbore are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utc-additive-core-duplex-fuel-injector-patent-us9975169.step`](utc-additive-core-duplex-fuel-injector-patent-us9975169.step), [`utc-additive-core-duplex-fuel-injector-patent-us9975169.stl`](utc-additive-core-duplex-fuel-injector-patent-us9975169.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US 9,975,169 B2, Additive manufactured fuel nozzle core for a gas turbine engine (J. Xu)](https://patents.google.com/patent/US9975169B2/en) (United Technologies Corp. (now RTX), USPTO, 2018-05-22) | US patent (public domain drawings) | FIG. 3 (outside of the duplex injector: inlets 100 and 102, flange 106, support 104, tip 108), FIG. 4 (section: tube 124, walls 126 and 130, helical member 128, volumes 132 and 134), FIG. 5 (section 5-5), FIG. 6-7 (sacrificial cores); text: refractory-metal (Mo, Nb, Ta, W) DMLS core, layers 0.0127-0.0254 mm, powder 10-74 um, casting then leaching |

Committed reference images (public domain or openly licensed only):

- [`ref-us9975169-fig4.png`](ref-us9975169-fig4.png): S1 FIG. 4, section of the duplex injector body with the internal geometry, downsized to 1200 px (S1; US patent drawing (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (Google Patents, read 2026-12-13) gives the layout in words and FIG. 3-5 and no dimensions. Widths and
   heights of the outside were measured on the full-resolution sheet of FIG. 3 with a dark-pixel scan.
2. Scale: inlet 100 is a plain tube end, 162 px across at its neck; read as a 1/2 in tube, 0.0784 mm/px
   (+-30 %): 127 mm tall body, 15.6 mm support, 35 mm flange, 13.7 mm tip reaching 39 mm from the axis.
3. Internal radii from FIG. 4-5 as fractions of the support OD: liquid bore 3.2 mm in a 4.6 mm tube, gas annulus
   to 7.2 mm, 0.6 mm walls 126 and 130 around a 0.4 mm inner volume, outer volume to a 0.9 mm outer wall.
4. The passages are swept down the support, round a 9 mm bend and out the tip; the helix (6 mm pitch) runs
   40 mm in the straight part; the volumes are sealed annuli along the support.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `inlet_neck_ref` | 12.7 mm | assumed: inlet 100's neck in S1 FIG. 3 read as a 1/2 in tube end (162 px) | 3/8 in would scale everything by 0.75 |
| `body_height` | 126.8 mm | S1 FIG. 3, 1618 px from the top of inlet 100 to the bottom of the support | +-30 % (scale assumption) |
| `stem_od` | 15.6 mm | S1 FIG. 3, support 104 below the bowl, 199 px | +-30 % |
| `flange_w` | 35.2 mm | S1 FIG. 3, mount flange 106, 449 px | +-30 % |
| `flange_d` | 56 mm | est.: an oblong two-bolt flange, long across the drawing plane so the bolts clear the bowl (S1 shows it edge-on only) | +-10 |
| `flange_t` | 4 mm | S1 FIG. 3-4, flange about 0.25 x the stem OD thick | +-1.5 |
| `flange_top_z` | 39 mm | S1 FIG. 3, 498 px below the top of inlet 100 | +-30 % |
| `bowl_dia` | 32.6 mm | S1 FIG. 3, widest part of the support just below the flange, 416 px | +-30 % |
| `bowl_bottom_z` | 67.5 mm | S1 FIG. 3, bowl necks down to the stem 861 px below the top | +-30 % |
| `neck_dia` | 12.7 mm | = the scale reference | +-30 % |
| `gas_inlet_angle` | 28 deg | S1 FIG. 3, inlet 102 rises at about 28 deg from horizontal | +-5 deg |
| `gas_inlet_z` | 26.2 mm | S1 FIG. 3, branch of inlet 102 meets the neck axis 334 px below the top | +-30 % |
| `gas_inlet_len` | 25 mm | S1 FIG. 3, inlet 102 ends about 22 mm from the axis | +-30 % |
| `gas_inlet_dia` | 12 mm | S1 FIG. 3, about 0.95 x the neck | +-30 % |
| `tip_dia` | 13.7 mm | S1 FIG. 3, nozzle tip 108, 175 px | +-30 % |
| `tip_reach` | 39 mm | S1 FIG. 3, tip end 398 px beyond the stem's side, about 39 mm from the stem axis | +-30 % |
| `tip_z` | 116.2 mm | S1 FIG. 3, tip axis 1482 px below the top | +-30 % |
| `tip_collar_dia` | 19.3 mm | S1 FIG. 3, collar where the tip leaves the support, 246 px | +-30 % |
| `liquid_bore` | 3.2 mm | S1 FIG. 5, passage 120 about 0.2 x the stem OD | +-1 |
| `tube_124_od` | 4.6 mm | S1 FIG. 4-5 | +-1 |
| `gas_annulus_od` | 7.2 mm | S1 FIG. 4-5, passage 122 between tube 124 and first wall 126 | +-1.5 |
| `wall_126` | 0.6 mm | S1 FIG. 4 (thin walls drawn at about 0.04 x the stem OD) | +-0.3 |
| `volume_132_gap` | 0.4 mm | S1 FIG. 4, inner volume 132 drawn as a thin gap | +-0.2 |
| `wall_130` | 0.6 mm | S1 FIG. 4, second wall 130 (heat shield) | +-0.3 |
| `outer_wall` | 0.9 mm | S1 FIG. 4-5, support 104 outer wall | +-0.4 |
| `helix_pitch` | 6 mm | S1 FIG. 4, helical member 128 crosses each side about every 3 mm | +-2 |
| `helix_rib_w` | 0.6 mm | est. | +-0.3 |
| `bend_radius` | 9 mm | S1 FIG. 4, passages turn 90 deg into the tip on about this centerline radius | +-3 |
| `tip_counterbore` | 9 mm | est.: seat for the nozzle insert and swirler brazed in later (S1 step 208) | +-2 |
| `bolt_hole` | 5.5 mm | est.: two #10 bolts | +-1 |

## What the evidence pins down

- the duplex layout: liquid in a central tube 124 (passage 120), gas in the annulus 122 around it with a helical member 128, wrapped by the first wall 126, inner volume 132, second wall 130 (heat shield) and outer volume 134 inside the support 104 (S1 text, FIG. 4-5)
- the passages bend 90 deg in the foot of the support into the tip 108; inlet 100 on the axis, inlet 102 branching at about 28 deg; flange 106 between the head and the bowl (S1 FIG. 3-4)
- outside proportions (stem, flange, bowl, tip and their heights) measured on FIG. 3 to about +-5 %

## Still guessed

- absolute scale (hinges on the inlet 100 tube size)
- wall and gap thicknesses inside (FIG. 4 is schematic)
- transverse structures 138 other than the helix
- the cast-in core prints and the nozzle insert and swirler brazed into the tip (not drawn)
- **Plausible, not from evidence:** oblong two-bolt flange (S1 shows it edge-on), bolt size
- **Plausible, not from evidence:** the tip counterbore for the brazed nozzle insert and swirler; the gas plenum where inlet 102 joins
- **Plausible, not from evidence:** single-start helical member at a 6 mm pitch; volumes 132 and 134 sealed at both ends
- **Plausible, not from evidence:** body alloy IN625 (S1 names only the core's refractory metals)

## Model and FT-1

- Bounding box 56.7 × 56.0 × 126.8 mm, volume 35.9 cm³ (302.6 g in IN625 by handbook density; 95.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.268x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.196 (up axis y, height 56.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.268 (up axis y, height 56.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.163 (up axis x, height 56.6 mm)
- Fine features: smallest wall 0.161 mm at 0.268 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.107 mm at 0.268 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slice across the support (15.6 mm OD, with tube, gas annulus, helix, walls and both volumes) on the D25 sleeve, full size

## Printing it on FT-1

The body is a casting in S1, and the AM part is its core: the negative of passages 120 and 122 and volumes
132 and 134, printed in a refractory metal. On FT-1 either is a geometry study. Full size, an 11 mm slice across
the 15.6 mm support fits the D25 sleeve and shows the nested walls (0.6 mm) and the 0.4 mm inner gap, which is
at FT-1's limit and, as a sealed volume, would trap powder: print it open-ended. The tip 108 (14 mm, 32 mm long)
fits the T3 plate lying down. The whole injector would need about 0.08x.
