# NASA Psyche SEP chassis: EBM Ti-6Al-4V strut-truss node (one representative 4-way node): reconstruction

Structural node of the strut truss on Psyche's solar electric propulsion (SEP) chassis, the Maxar-built (Palo Alto) bus that carries the primary and secondary structure, power, Hall-thruster propulsion, thermal and guidance hardware and the high-gain antenna (S3). Each Ti-6Al-4V node, printed by EBM at Zenith Tecnica, joins several carbon-composite tubes and ties the truss to the chassis (S1, S2). Psyche launched on 2023-10-13.

Catalog row `psyche-titanium-sep-chassis-nodes` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: the role (nodes joining CFRP tubes of a strut truss), alloy and process are stated (S1, S2); the node geometry is not published, so this is a plausible 4-way node sized from the strut diameter read off a photo with people for scale (S2 Fig. 1).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`psyche-titanium-sep-chassis-nodes.step`](psyche-titanium-sep-chassis-nodes.step), [`psyche-titanium-sep-chassis-nodes.stl`](psyche-titanium-sep-chassis-nodes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively manufactured titanium components on NASA's Psyche](https://www.metal-am.com/additively-manufactured-titanium-components-on-nasas-psyche/) (Metal AM magazine (text read through the lab network), 2023-11-13) | copyrighted, cited only | Ti6Al4V nodes by PBF-EB joining the carbon composite tubes of the SEP chassis; Maxar design, strut-truss heritage |
| S2 | [Zenith Tecnica announces manufacture of 3D printed Ti6Al4V hardware with Maxar Space Systems for NASA Psyche Mission](https://zenithtecnica.com/zenith-tecnica-announces-manufacture-of-3d-printed-ti6al4v-hardware-with-maxar-space-systems-for-nasa-psyche-mission/) (Zenith Tecnica, 2023-11-06) | copyrighted, cited only (photos NASA/JPL-Caltech) | Fig. 1: SEP chassis with the CFRP strut truss and its nodes, people for scale (strut diameter estimate) |
| S3 | [NASA's Psyche spacecraft chassis arrives at the agency's JPL (PIA24474)](https://www.jpl.nasa.gov/images/pia24474-nasas-psyche-spacecraft-chassis-arrives-at-the-agencys-jpl/) (NASA/JPL-Caltech, 2021-03-28) | NASA/JPL-Caltech image (cited only; page refused the runner) | SEP chassis built by Maxar Palo Alto: primary and secondary structure, about 80 % of the spacecraft's mass |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Role, alloy and process from S1 and S2 (text). No node dimension or drawing is published.
2. Strut diameter about 40 mm, read off S2 Fig. 1 (struts about 8 px wide; a standing person about 335 px for an
   assumed 1.75 m, at about the same depth): grade D, +-15 mm.
3. A representative 4-way node is drawn: a hollow hub, four spigots sized to the tube bore (tube wall 2 mm assumed)
   with 55 mm bond lands and tube-stop collars, and a bolted pad. All of this is plausible, not evidence.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `strut_od` | 40 mm | S2 Fig. 1: struts about 8 px wide where a standing person is about 335 px (1.75 m, est.) | +-15 |
| `tube_wall` | 2 mm | est.: CFRP strut wall | +-1 |
| `bond_length` | 55 mm | est.: bonded spigot about 1.4 x the tube diameter | +-20 |
| `spigot_wall` | 2 mm | est.: thin EBM spigot wall | +-0.8 |
| `collar_od` | 46 mm | est.: tube stop shoulder 3 mm proud of the strut | +-5 |
| `collar_len` | 6 mm | est. | +-3 |
| `hub_radius` | 32 mm | est.: hub just large enough for four spigots to meet | +-8 |
| `hub_cavity_r` | 22 mm | plausible: hollow hub (EBM powder escapes through the spigot bores) | unknown |
| `spigot_offset` | 36 mm | est.: hub center to the collar | +-8 |
| `n_spigots` | 4 count | S2 Fig. 1: three to five struts meet at a node (four drawn) | +-1 |
| `pad` | 90 mm | plausible: square pad bolted to a chassis panel insert | unknown |
| `pad_thk` | 10 mm | plausible | unknown |
| `pad_bolt` | 6.6 mm | plausible: M6 clearance, four bolts | unknown |
| `neck_r` | 24 mm | plausible | unknown |

## What the evidence pins down

- Ti-6Al-4V, electron-beam powder bed fusion, Zenith Tecnica (Auckland) for Maxar (S1, S2)
- the nodes join carbon-composite tubes in the SEP chassis truss (S1, S2); flown on Psyche, launched 2023-10-13
- struts about 40 mm across (S2 Fig. 1, scaled from people; +-15 mm)

## Still guessed

- how many nodes and how many node types; their size and arms
- joint type (bonded spigot vs. sleeve vs. clevis)
- wall thicknesses and the interface to the chassis panels
- **Plausible, not from evidence:** the whole node shape: hub, four bonded spigots with tube-stop collars, a bolted pad and a hollow hub
- **Plausible, not from evidence:** strut directions (one vertical, two at 40 deg, one near-horizontal)

## Model and FT-1

- Bounding box 184.4 × 130.9 × 157.0 mm, volume 275.1 cm³ (1218.5 g in Ti-6Al-4V by handbook density; 734.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.115x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.084 (up axis y, height 130.88 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.115 (up axis y, height 130.88 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.108 (up axis y, height 130.88 mm)
- Fine features: smallest wall 0.229 mm at 0.115 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.756 mm at 0.115 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one spigot with its collar and a 20 mm stub of hub (36 mm OD, 2 mm wall) standing upright on the D40 plate, cut to 15 mm tall

## Printing it on FT-1

The node is about 184 x 131 x 157 mm, so whole-part prints are about 0.1x (0.115x on the D40 plate). The useful full-size print is the
bonded-joint geometry: a spigot ring (36 mm OD, 2 mm wall, collar 46 mm) cut 15 mm tall on the D40 plate, which
checks a 2 mm thin wall and a collar overhang. EBM Ti-6Al-4V leaves a rough surface; a bond land would be machined.
