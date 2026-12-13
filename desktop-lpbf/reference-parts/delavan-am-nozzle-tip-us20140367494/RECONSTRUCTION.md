# Delavan additively manufactured dual-fuel nozzle tip (nozzle body 125, US 2014/0367494 A1): reconstruction

Nozzle tip of an industrial dual-fuel (gas and liquid) fuel injector for a gas turbine combustor; S1 redesigns the brazed seven-piece tip of an Allison 501-K injector (shroud, sleeve, end ring, cast swirler, air lip, inner air sleeve, atomizer) as one DMLS body. Gas from the feed arm's central passage runs in the shroud wall and jets into the swirled air; main liquid fuel films off the fuel conic; a separate pressure atomizer in the central air channel is the pilot.

Catalog row `delavan-am-nozzle-tip-us20140367494` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS), material IN625. **Fidelity C**: topology and proportions from the patent's sectioned FIG. 2-4 (public domain); absolute scale from reading the gas inlet fitting 118 as a -8 AN fitting (+-25 %); vane, port and strut counts are estimates; no dimension is stated anywhere in S1.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`delavan-am-nozzle-tip-us20140367494.step`](delavan-am-nozzle-tip-us20140367494.step), [`delavan-am-nozzle-tip-us20140367494.stl`](delavan-am-nozzle-tip-us20140367494.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [US 2014/0367494 A1, Additively manufactured nozzle tip for fuel injector (M. R. Donovan)](https://patents.google.com/patent/US20140367494A1/en) (Delavan Inc. (USPTO application 13/918,437), 2014-12-18) | US patent (public domain drawings) | FIG. 2 (whole injector: feed arm, inlet fittings, nozzle tip 116), FIG. 3 (section of the monolithic nozzle body 125), FIG. 4 (body with the pressure atomizer 162); text: circuits, ports, vanes, DMLS, 0.02 mm layers, Co-Cr or Ni-base powders, prior art for the Allison 501-K |

Committed reference images (public domain or openly licensed only):

- [`ref-us20140367494-fig3.png`](ref-us20140367494-fig3.png): S1 FIG. 3, section of the monolithic nozzle body 125 with reference numerals, downsized to 1200 px (S1; US patent drawing (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (Google Patents, read 2026-12-13) gives the circuit layout in words and in sectioned FIG. 2-4, with no
   dimensions. Proportions were read off the full-resolution sheets relative to the shroud OD.
2. Scale: the gas inlet fitting 118 at the top of the feed arm (FIG. 2) is a male flared fitting. Read as a -8 AN
   fitting (3/4-16 UNF, 19.05 mm thread), its 280 px against the tip's 500 px gives a 34 mm shroud OD (+-25 %).
3. Radial stack from the drawing: shroud wall 2.0, gas slot 1.4, sleeve wall 2.4, air mixing channel to a 15 mm
   swirler, 8 mm pilot bore, 0.6 mm liquid annulus; lip converging to r 9 over 4 mm; conic 1 mm proud.
4. Stem at 27 deg (FIG. 2, feed arm to tip axis), its outer edge meeting the shroud OD. The back of the body is
   left open for the air and the feed tubes, which leaves the stem as a trough where it joins the shell.
5. Counts (8 vanes at 40 deg, 8 gas and 8 liquid ports, 3 struts) are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fitting_thread_ref` | 19.05 mm | assumed: fitting 118 in S1 FIG. 2 read as a -8 AN fitting (3/4-16 UNF) | a -6 or -10 fitting would scale everything by 0.75 or 1.17 |
| `shroud_od` | 34 mm | S1 FIG. 2, 500 px vs 280 px for the fitting thread | +-25 % (scale assumption) and +-5 % (reading) |
| `tip_length` | 37 mm | S1 FIG. 2, shroud lip to the start of the stem about 1.1 x the shroud OD | +-25 % |
| `shroud_wall` | 2 mm | S1 FIG. 2-3, hatched shroud wall about 0.06 x OD | +-0.7 |
| `gas_slot` | 1.4 mm | S1 FIG. 2-3, outer gas passage 144 drawn as a narrow slot about 0.04 x OD | +-0.5 |
| `sleeve_wall` | 2.4 mm | S1 FIG. 2-3, outer sleeve 142 about 0.07 x OD | +-0.7 |
| `lip_exit_r` | 9 mm | S1 FIG. 3, air lip 152 converges to about 0.53 x the shroud radius | +-1.5 |
| `lip_len` | 4 mm | S1 FIG. 3 | +-1.5 |
| `swirler_od` | 15 mm | S1 FIG. 2-4, air swirler 145 about 0.45 x the shroud OD | +-2 |
| `pilot_bore` | 8 mm | S1 FIG. 4, pilot air channel 170 holding the pressure atomizer 162, about 0.24 x OD | +-1.5 |
| `fuel_annulus_r` | 5.7 mm | S1 FIG. 3, liquid fuel transfer annulus 155 midway through the swirler wall | +-0.8 |
| `fuel_annulus_w` | 0.6 mm | S1 FIG. 3, drawn as a thin slot | +-0.3 |
| `conic_len` | 4 mm | S1 FIG. 3, fuel conic 160 at the forward end of the inner air sleeve 154 | +-1.5 |
| `conic_tip_r` | 5 mm | S1 FIG. 3 | +-1 |
| `conic_proud` | 1 mm | S1 FIG. 2, the conic stands slightly proud of the air lip | +-1 |
| `vane_count` | 8 count | est.: S1 FIG. 3 shows 3 vanes 148 on the near half | +-2 |
| `vane_angle` | 40 deg | est.: typical swirl vane angle; S1 FIG. 3 shows inclined vanes | +-10 deg |
| `vane_thk` | 1 mm | est. | +-0.3 |
| `vane_len` | 6 mm | S1 FIG. 3, about 0.18 x OD axially | +-2 |
| `gas_port_count` | 8 count | est.: S1 says 'a plurality of circumferentially disposed gas exit ports 150' | +-4 |
| `gas_port_dia` | 1 mm | S1 FIG. 3, round port 150 about 0.03 x OD | +-0.4 |
| `fuel_port_count` | 8 count | est.: 'a plurality of radially outwardly extending fuel exit ports 158' | +-4 |
| `fuel_port_dia` | 0.6 mm | est.: not resolved in S1 FIG. 3 | +-0.3 |
| `stem_angle` | 27 deg | S1 FIG. 2, feed arm 112 axis to nozzle tip axis | +-5 deg |
| `stem_od` | 18 mm | S1 FIG. 3, stem about 0.55-0.7 x the shroud OD (perspective) | +-4 |
| `stem_len` | 34 mm | S1 FIG. 3, stem about 1 x the shroud OD long beyond the shell | +-8 |
| `stem_gas_bore` | 3 mm | est.: bore carrying gas from the feed arm's passage 122 into passage 144 | +-1.5 |
| `strut_count` | 3 count | plausible: back struts carrying the swirler (not shown in S1) | unknown |
| `liquid_socket_dia` | 2 mm | est.: socket for the main liquid feed tube 124 at fuel inlet 156 | +-0.8 |

## What the evidence pins down

- one monolithic body with: outer shroud 140 and outer sleeve 142 bridged at the ends with the gas passage 144 between them; air swirler 145 with radial vanes 148 to the sleeve; integral inner air sleeve 154 with the liquid annulus 155, exit ports 158 and fuel conic 160; air lip 152; central pilot air channel 170 for a separate pressure atomizer 162 (S1 text and FIG. 3-4)
- gas ports 150 upstream of the vanes; liquid ports 158 downstream; stem at about 27 deg to the tip axis
- proportions relative to the shroud OD (+-5-10 % reading error on a sectioned perspective drawing)

## Still guessed

- absolute scale: hinges on the fitting size (a -6 or -10 fitting gives a 26 or 40 mm shroud)
- the hidden half (S1 shows half sections only), vane twist, port sizes
- the feed arm 112, inlet fittings and pressure atomizer are not drawn (not part of the AM body)
- **Plausible, not from evidence:** three back struts carrying the air swirler (S1 only shows the vanes 148 joining it to the sleeve)
- **Plausible, not from evidence:** vane count (8), angle (40 deg) and flat-plate shape; gas and liquid port counts (8 each)
- **Plausible, not from evidence:** the socket for liquid feed tube 124 at fuel inlet 156, and the stem's gas bore joining passage 144
- **Plausible, not from evidence:** the stem cut away by the open back (S1 FIG. 3 shows a hollow stem; how air enters the body is not described), material IN625 (S1 says Co-Cr or Ni-base powders)

## Model and FT-1

- Bounding box 48.5 × 34.1 × 72.5 mm, volume 26.0 cm³ (219.4 g in IN625 by handbook density; 69.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.441x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.324 (up axis y, height 34.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.441 (up axis y, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.278 (up axis x, height 48.45 mm)
- Fine features: smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.265 mm at 0.441 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the exit end of the tip (lip, vanes, conic, ports), 34 mm across and 15 mm tall, full size on the D40 plate

## Printing it on FT-1

The whole body (about 50 x 34 x 76 mm with the stem) is too tall for FT-1, but the business end is not: a 15 mm
slice of the tip from the exit face down (shroud, gas slot, vanes, swirler, liquid annulus and conic) is 34 mm
across and fits the D40 plate at full size, exit face up. That keeps the features that matter for an AM nozzle:
the 0.6 mm annulus and ports (near FT-1's limit for powder removal), 1 mm vanes at 40 deg, and the converging lip
(a 30 deg-from-horizontal overhang that needs a check). Print in 316L or IN625 if available; AlSi10Mg for a shape
check.
