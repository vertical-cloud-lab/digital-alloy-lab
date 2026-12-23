# LPBF pure copper helix heat-sink mockup for a high-current cyclotron solid target (INFN-LNL LARAMED, medical radionuclides): reconstruction

Test piece for the water-cooled heat sink behind an isotope-enriched solid target in a 70 MeV, up to 500 uA cyclotron (up to 35 kW of beam) that INFN-LNL's LARAMED project uses to make medical radionuclides such as 67Cu, 47Sc and 155Tb. Each channel carries a printed, twisted cross that swirls the water; of the three printed mockups (two lattices and this one) it dissipated the most heat, with an effective heat transfer coefficient of 26.2 kW/m2K.

Catalog row `infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup` in [`../catalog.md`](../catalog.md). Process LPBF (SISMA MySint100 PM), grown on a machined OFHC copper support, material pure copper (99.8 wt% Cu). **Fidelity B**: S1 dimensions the block (19.35 x 18 x 6 mm) and states the channel count, rows, diameter and spacing and the divider's twist (half pitch 18 mm, half a turn), so the model follows stated values. The divider thickness is derived from the stated 0.9 mm hydraulic diameter and the row stagger is read from Fig. 4. The slight curvature of the top face in Fig. 4 and the machined support disc are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup.step`](infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup.step), [`infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup.stl`](infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Experimental and numerical characterization of pure copper heat sinks produced by laser powder bed fusion (Materials & Design 214 (2022) 110415)](https://doi.org/10.1016/j.matdes.2022.110415) (Sciacca G, Sinico M, Cogo G, Bigolaro D, Pepato A, Esposito J (INFN-LNL, Univ. Padova, INFN Padova, KU Leuven), 2022-01) | CC BY 4.0 | read in full (KU Leuven repository copy): sec. 2.1 and Figs. 2 and 4 give the helix mockup's 19.35 x 18 x 6 mm block, 11 channels on two rows at 3.1 mm center to center, 2.8 mm diameter, and the twisted cross divider (half pitch 18 mm, twist ratio 6.4, 0.5 revolutions); sec. 4 gives the 0.9 mm channel hydraulic diameter; sec. 2.2 the process (SISMA MySint100 PM, 99.8 % Cu 10-35 um powder, 20 um layers, grown on a machined OFHC copper support) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 dimensions the block (19.35 x 18 x 6 mm) and states 11 channels on two rows at 3.1 mm center to center, 2.8 mm
   across; Fig. 4 shows six channels in one row and five in the other, staggered, so the rows are placed 2.68 mm apart
   (every neighbor 3.1 mm away) and centered in the 6 mm height, leaving 0.26 mm skins top and bottom.
2. Each channel holds a cross-shaped divider that turns half a revolution over the 18 mm length (S1: half pitch 18 mm,
   twist ratio 6.4). Its 0.5 mm thickness is derived from the 0.9 mm hydraulic diameter S1 gives for the channels.
3. The crosses are twist-extruded and fused to the channel walls; the machined OFHC support disc under the block is not
   part of the printed piece and is left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len_x` | 19.35 mm | S1 Fig. 2 and Fig. 4 (dimensioned): block width across the channels | exact |
| `len_y` | 18 mm | S1 Fig. 2 and Fig. 4 (dimensioned): block length along the channels (= the 18 mm half pitch) | exact |
| `len_z` | 6 mm | S1 Fig. 2 and Fig. 4 (dimensioned): block height | exact |
| `n_ch` | 11 - | S1 sec. 2.1 (stated): 11 channels arranged on two rows | exact |
| `ch_d` | 2.8 mm | S1 sec. 2.1 and Fig. 4 (stated): channel diameter | exact |
| `ch_pitch` | 3.1 mm | S1 sec. 2.1 (stated): channels 3.1 mm apart center to center; taken as the spacing within a row and between the staggered rows | exact (layout read from Fig. 4) |
| `half_pitch` | 18 mm | S1 Fig. 4 table (stated): twisted cross half pitch 18 mm, twist ratio 6.4, 0.5 revolutions | exact |
| `cross_t` | 0.5 mm | derived: a 0.5 mm cross in a 2.8 mm channel gives the 0.9 mm hydraulic diameter S1 states for the helix channels (each quarter: area 0.90 mm2, wetted perimeter 4.0 mm) | +-0.1 mm |
| `rows` | 6 + 5, staggered mm | S1 Fig. 4 (read): six channels in one row and five in the other, offset by half a pitch; the rows are 2.68 mm apart so every neighbor is 3.1 mm away | layout as drawn |

## What the evidence pins down

- 19.35 x 18 x 6 mm block (S1 Figs. 2, 4)
- 11 channels of 2.8 mm on two rows at 3.1 mm (S1)
- a cross divider in each channel turning half a turn over the 18 mm length (S1 Fig. 4)
- pure copper by LPBF on a SISMA MySint100 PM, 20 um layers, grown onto a machined OFHC support (S1)

## Still guessed

- the divider thickness
- the exact row positions
- the top face's slight curvature
- **Plausible, not from evidence:** 0.5 mm cross divider (derived from the hydraulic diameter)
- **Plausible, not from evidence:** staggered rows 2.68 mm apart
- **Plausible, not from evidence:** flat top face

## Model and FT-1

- Bounding box 19.4 × 18.0 × 6.0 mm, volume 1.4 cm³ (None g in pure copper (99.8 wt% Cu) by handbook density; 3.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.35 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.833 (up axis y, height 18.0 mm)
- Fine features: smallest wall 0.25 mm full size: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole mockup, 19.35 x 18 x 6 mm, lying flat on D40 or T3

## Printing it on FT-1

The whole mockup is 19.35 x 18 x 6 mm and fits D40 and T3 lying flat. Pure copper reflects about 70 % of a 1070 nm laser,
which S1 overcame with fine powder and 20 um layers; FT-1 can print the same geometry in one of its alloys to test the
twisted 0.5 mm dividers inside 2.8 mm channels, the 0.26 mm skins, and whether the powder clears from the four helical
sub-channels of each bore.
