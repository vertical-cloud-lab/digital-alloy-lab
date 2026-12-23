# Landing-gear Emergency Control Module hydraulic manifold, LPBF AlSi10Mg (Magnaghi Aeronautica / Aidro, MANUELA): reconstruction

The hydraulic manifold of a military aircraft's landing-gear Emergency Control Module: it routes hydraulic pressure to extend or retract the gear in an emergency. Magnaghi Aeronautica and Aidro redesigned the certified 2024-aluminum billet manifold (drilled passages closed by plugs) for LPBF in AlSi10Mg on an EOS M290, with smooth self-supporting channels (7 mm maximum) and a conformal 5 mm skin, more than 40 % lighter; the full-scale part passed proof, endurance, impulse-fatigue and burst tests and fluorescent penetrant inspection with no indications (S1).

Catalog row `magnaghi-aidro-landing-gear-ecm-manifold` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: topology (a valve housing, a four-bolt flanged port, six fitting ports joined by tubular channel walls, mounting tabs) from the CC BY figures of S1 (figs. 1, 5a, 6b), scaled from the stated 7 mm channel and 5 mm skin; node positions are read from an isometric view, about +-20 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`magnaghi-aidro-landing-gear-ecm-manifold.step`](magnaghi-aidro-landing-gear-ecm-manifold.step), [`magnaghi-aidro-landing-gear-ecm-manifold.stl`](magnaghi-aidro-landing-gear-ecm-manifold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and qualification of an additively manufactured manifold for aircraft landing gears applications (M. Arena, P. Ambrogiani, V. Raiola, F. Bocchetto, T. Tirelli, M. Castaldo)](https://doi.org/10.3390/aerospace10010069) (Aerospace 10(1):69 (MDPI), 2023) | CC BY 4.0 | duct redesign (fig. 1), FE model of the AM manifold (fig. 5a), inner channels (fig. 6b); 7 mm maximum channel, 5 mm initial skin, self-supporting circular channels up to 10 mm; EOS M290 AlSi10Mg; 207 bar operating, 310.5 bar proof, 517.5 bar burst; > 40 % lighter than the 2024-billet manifold |
| S2 | [Novel aluminum alloy tailored for additive manufacturing: structural characterization and qualification perspectives](https://doi.org/10.3390/app14114647) (Applied Sciences 14:4647 (MDPI), 2024) | CC BY 4.0 (text only used) | the follow-on in a high-strength AM aluminum alloy (catalog row) |

Committed reference images (public domain or openly licensed only):

- [`ref-fig5a-manifold-fe-model.jpg`](ref-fig5a-manifold-fe-model.jpg): FE model of the AM manifold: valve housing, flanged port, port bosses and tubular channel walls (S1; CC BY 4.0 (Arena et al., Aerospace 2023, 10, 69, fig. 5a))
- [`ref-fig1-duct-redesign.jpg`](ref-fig1-duct-redesign.jpg): duct network of the billet manifold and the plugs/drillings removed in the AM redesign (S1; CC BY 4.0 (Arena et al., Aerospace 2023, 10, 69, fig. 1a-b))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S1 (CC BY 4.0): fig. 1 (the billet ducts, the plugs and drillings removed, the final AM ducts),
   fig. 5a (the FE model of the AM manifold: one large valve housing, a four-bolt flanged port, about six threaded
   fitting ports on bosses, tubular channel walls and small tabs) and fig. 6b (the inner channel network).
2. Scale: S1 states a 7 mm maximum channel and a typical 5 mm initial skin, so the channel tubes are 17 mm OD. In
   fig. 5a the right-hand tube is about 80 px across, i.e. about 0.21 mm/px; boss, valve and flange sizes follow.
3. The node positions are read from fig. 5a and placed in 3D (one isometric view, so about +-20 %). Channels run
   straight between nodes (the real ducts are smooth curves), each 7 mm bore inside a 17 mm tube.
4. Port bores (14.3 mm, 18 mm deep) are an estimate for 9/16-18 fitting ports; the threads are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chan_dia` | 7 mm | S1 sec. 2 (stated): maximum internal channel diameter |  |
| `skin` | 5 mm | S1 sec. 2 (stated): typical initial metal thickness around the channels — S1: thickened by up to about 40 % or ribbed where needed | +0/+40 % |
| `tube_od` | 17 mm | S1: 7 mm channel + 2 x 5 mm skin (derived) | +-2 |
| `boss_od` | 25 mm | S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px — fitting-port bosses | +-20 % |
| `port_bore` | 14.3 mm | est.: 9/16-18 UNJF (AS5202 -6) port minor size; S1 fig. 5a shows threaded port bores | +-3 |
| `port_depth` | 18 mm | est.: typical -6 port depth | +-4 |
| `valve_od` | 44 mm | S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px; the large valve housing | +-20 % |
| `valve_bore` | 32 mm | S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px | +-20 % |
| `valve_len` | 46 mm | S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px | +-20 % |
| `flange_w` | 40 mm | S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px; four-bolt flanged port | +-20 % |
| `flange_t` | 7 mm | S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px | +-30 % |
| `flange_bolt` | 5 mm | est.: four bolts of a small flanged port (fig. 5a shows four holes) | +-1 |
| `lug_hole` | 5 mm | est.: mounting tabs (fig. 5a shows small tabs with holes) | +-1.5 |
| `p_op` | 207 bar | S1 sec. 4 (stated): DOP |  |
| `p_proof` | 310.5 bar | S1 (stated): 1.5 x DOP, 2 min |  |
| `p_burst` | 517.5 bar | S1 (stated): 2.5 x DOP, 3 s |  |

## What the evidence pins down

- 7 mm maximum channel bore and 5 mm initial skin, i.e. 17 mm tube walls (S1)
- the topology: tubular conformal channel walls between port bosses, one large valve housing and a four-bolt flanged port (S1 fig. 5a); auxiliary drillings and plugs of the billet design removed (S1 fig. 1)
- pressures: 207 bar operating, 310.5 bar proof, 517.5 bar burst (S1)

## Still guessed

- overall size within about +-20 %
- which ports are pressure, return and actuator lines
- valve cartridge internals
- **Plausible, not from evidence:** the 3D node positions: read from one isometric view (fig. 5a) and the inner-channel plot (fig. 6b); straight channel runs stand in for the smooth curved ducts of fig. 1c
- **Plausible, not from evidence:** port thread size (-6 / 9/16-18) and depth
- **Plausible, not from evidence:** the flange's bolt pattern and the mounting tabs

## Model and FT-1

- Bounding box 202.0 × 101.5 × 98.0 mm, volume 158.0 cm³ (421.9 g in AlSi10Mg by handbook density; 421.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.153x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.112 (up axis z, height 98.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.153 (up axis z, height 98.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.102 (up axis y, height 101.5 mm)
- Fine features: smallest channel/hole 0.766 mm at 0.153 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one port boss with its 17 mm channel tube and a 7 mm channel, full size, lying along the tube (about 60 x 25 x 17 mm), fits the T3 plate's 11 mm builds only as a half-tube; use the D40 plate for a full-round 17 mm tube stub

## Printing it on FT-1

At about 200 x 100 x 100 mm the manifold is far larger than FT-1's beds. The useful full-size test is a channel
stub: a 17 mm OD tube with a 7 mm self-supporting channel and one boss, printed vertically on the D40 plate (15 mm
builds) or as a horizontal half-tube on the T3 plate, to check that a 7 mm round channel builds clean without
supports in AlSi10Mg, as S1 reports for channels up to 10 mm.
