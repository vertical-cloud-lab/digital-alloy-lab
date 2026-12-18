# Internally cooled 6 mm surgical bone drill (Toolcraft / IFW, 1.4404 stainless, laser melted then ground): reconstruction

A bone-drilling instrument with a closed coolant loop inside it: water runs down one channel along the helix to just behind the cutting edge and back up the other to a non-rotating attachment on the spindle, so the drill stays cool without fluid entering the wound. In IFW's tests on artificial and bovine bone it cut the temperature by around 70 %.

Catalog row `toolcraft-ifw-bone-drill-internal-cooling` in [`../catalog.md`](../catalog.md). Process LPBF, then ground, material 316L. **Fidelity C**: The 6 mm bit is stated (S1) and the 1.2 mm channels come from a search snippet (S2); the fluted length (89 mm) and shank (47 mm) are scaled from S1's photo of the drill using the 6 mm bit, and the closed coolant loop (in along the helix, back to the holder) follows S1's text and schematic. The flute shape, helix angle, point and port positions are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`toolcraft-ifw-bone-drill-internal-cooling.step`](toolcraft-ifw-bone-drill-internal-cooling.step), [`toolcraft-ifw-bone-drill-internal-cooling.stl`](toolcraft-ifw-bone-drill-internal-cooling.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal additively manufactured bone drill with integrated cooling channels improves surgical processes](https://www.metal-am.com/metal-additively-manufactured-bone-drill-integrated-cooling-channels-improves-surgical-processes/) (Metal AM magazine, reporting toolcraft and IFW (Leibniz University Hannover), 2017-07-10) | copyrighted, cited only (read through the lab's browser rig) | text: modeled on a conventional bone drill with a 6 mm bit; closed coolant circuit inside the tool, along the helix and back to the tool holder; non-rotating pre-spindle attachment with inflow and outflow; 1.4404, machined to final size; about 70 % lower bone temperature; photo of the drill in its coolant holder; schematic of the inflow and outflow channels joined near the tip |
| S2 | [3D printed medical drills keep bone cool during surgery](https://additivemanufacturing.media/articles/3d-printed-medical-drills-keep-bone-cool-during-surgery) (Additive Manufacturing (Gardner), 2017-09-22) | copyrighted, cited only | full text read on 2026-12-18 (earlier runs saw only the introduction): internal circular cooling channels of 1.2 mm diameter; 1.4404 (316L) stainless steel |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 6 mm bit and describes a closed loop (in along the helix, back to the holder); S2's snippet gives
   1.2 mm channels. S1's photo shows the drill in its holder: the 6 mm bit is 9.25 px across, so the fluted part
   (137 px) is about 89 mm and the plain shank (73 px) about 47 mm.
2. The fluted part is a 6 mm round with two flute notches swept along a helix of 2.7 turns (a 30 deg helix, est.);
   the two 1.2 mm channels follow the same helix, and a cross-bore joins them 4.5 mm behind the point.
3. The shank carries the two channels straight, each fed by a radial port in a ring groove (8 and 16 mm from its end,
   est.) where the non-rotating attachment supplies and collects the coolant. The tip is a 118 deg cone (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `drill_dia` | 6 mm | S1 (stated): modeled on a conventional bone drill with a 6 mm diameter bit | +-0.05 mm |
| `channel_dia` | 1.2 mm | S2 search snippet: internal circular cooling channels 1.2 mm in diameter | +-0.1 mm |
| `channel_offset` | 1.2 mm | est.: channel axes 1.2 mm off the drill axis so two 1.2 mm channels clear the flutes | +-0.3 mm |
| `flute_len` | 89 mm | S1 photo, scaled from the 6 mm bit: fluted part 137 px from the point at 0.65 mm/px | +-10 mm |
| `shank_len` | 47 mm | S1 photo, scaled: plain shank 73 px from the flutes to the holder's collar | +-6 mm |
| `shank_dia` | 6 mm | S1 photo: the shank looks as wide as the bit | +-0.7 mm |
| `flute_r` | 1.45 mm | est.: radius of the two flute notches | +-0.3 mm |
| `twist_deg` | 983 deg | est.: a 30 deg helix on a 6 mm drill has a 32.6 mm lead; 89 mm / 32.6 mm = 2.7 turns | +-180 deg |
| `point_len` | 1.8 mm | est.: 118 deg point on a 6 mm drill: 3 / tan(59 deg) | +-0.3 mm |
| `port_in` | 8 mm | S1 schematic: inflow ring near the shank end (est. 8 mm from it) | +-4 mm |
| `port_out` | 16 mm | S1 schematic: outflow ring next to it (est. 16 mm from the shank end) | +-4 mm |
| `cross_dia` | 1.08 mm | est.: the cross-bore a shade under the 1.2 mm channels (two equal bores meeting at a T are tangent, which the CAD kernel handles badly) | +-0.2 mm |
| `turn_back` | 4.5 mm | S1 schematic: the two channels join just behind the point (est. 4.5 mm from the tip) | +-2 mm |

## What the evidence pins down

- 6 mm bit (S1) and 1.2 mm channels (S2 snippet)
- 1.4404 (316L), additively made then machined (S1)
- a closed loop: coolant goes in along the helix and back to the holder, none reaches the wound (S1)
- about 136 mm of drill outside the holder: 89 mm fluted, 47 mm shank (S1 photo, scaled)

## Still guessed

- channel paths and port positions
- flute and point geometry
- the shank inside the holder
- **Plausible, not from evidence:** flute shape (two circular notches) and a 30 deg helix (2.7 turns)
- **Plausible, not from evidence:** inflow and outflow ports 8 and 16 mm from the shank end, in 1.5 mm ring grooves
- **Plausible, not from evidence:** the cross-bore joining the two channels 4.5 mm behind the point
- **Plausible, not from evidence:** 118 deg point

## Model and FT-1

- Bounding box 136.0 × 6.0 × 6.0 mm, volume 3.0 cm³ (24.0 g in 316L by handbook density; 8.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.843x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.843 (up axis y, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.263 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.153 (up axis z, height 6.0 mm)
- Fine features: none flagged
- Full-size section that fits: the distal 100 mm (fluted part with the loop's turn-back) lying flat on the T3 plate

## Printing it on FT-1

The drill is about 136 mm long and 6 mm across, longer than the T3 plate's 108 mm. Its distal 100 mm (all the flutes,
the turn-back of the coolant loop and 11 mm of shank) fits T3 lying flat, 6 mm tall. The 1.2 mm channels are above
FT-1's 0.8 mm hole line, so the test is whether a closed 1.2 mm loop inside a 6 mm fluted round prints open and can be
cleared of powder (it has no outlet near the tip, so clearing it is the hard part). 316L is the real alloy (1.4404);
the original was machined to final size after printing.
