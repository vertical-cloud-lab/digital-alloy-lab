# NASA Psyche SEP chassis: EBM Ti-6Al-4V strut-truss node (one representative 4-way node): reconstruction

Structural node of the strut truss on Psyche's solar electric propulsion (SEP) chassis, the Maxar-built (Palo Alto) bus that carries the primary and secondary structure, power, Hall-thruster propulsion, thermal and guidance hardware and the high-gain antenna (S3). Each Ti-6Al-4V node, printed by EBM at Zenith Tecnica, joins several carbon-composite tubes and ties the truss to the chassis (S1, S2). Psyche launched on 2023-10-13.

Catalog row `psyche-titanium-sep-chassis-nodes` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: the role (nodes joining CFRP tubes of a strut truss), alloy and process are stated (S1, S2); the strut diameter it accepts (42 mm) is now scaled from NASA/JPL's photo of the chassis (S3) against the stated bus size (S4), with people in the frame as a cross-check; the node's own shape is not visible in any public photo, so the node stays a plausible 4-way design (grade D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`psyche-titanium-sep-chassis-nodes.step`](psyche-titanium-sep-chassis-nodes.step), [`psyche-titanium-sep-chassis-nodes.stl`](psyche-titanium-sep-chassis-nodes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively manufactured titanium components on NASA's Psyche](https://www.metal-am.com/additively-manufactured-titanium-components-on-nasas-psyche/) (Metal AM magazine (text read through the lab network), 2023-11-13) | copyrighted, cited only | Ti6Al4V nodes by PBF-EB joining the carbon composite tubes of the SEP chassis; Maxar design, strut-truss heritage |
| S2 | [Zenith Tecnica announces manufacture of 3D printed Ti6Al4V hardware with Maxar Space Systems for NASA Psyche Mission](https://zenithtecnica.com/zenith-tecnica-announces-manufacture-of-3d-printed-ti6al4v-hardware-with-maxar-space-systems-for-nasa-psyche-mission/) (Zenith Tecnica, 2023-11-06) | copyrighted, cited only (photos NASA/JPL-Caltech) | Fig. 1: SEP chassis with the CFRP strut truss and its nodes, people for scale (strut diameter estimate) |
| S3 | [NASA's Psyche spacecraft chassis arrives at the agency's JPL (PIA24474)](https://www.jpl.nasa.gov/images/pia24474-nasas-psyche-spacecraft-chassis-arrives-at-the-agencys-jpl/) (NASA/JPL-Caltech, 2021-03-28) | NASA/JPL-Caltech image (Caltech copyright; cited only, the photo is kept in the lab's private cache) | SEP chassis built by Maxar Palo Alto: primary and secondary structure, about 80 % of the spacecraft's mass; the 4176 x 2784 px photo shows the chassis on the crane with the CFRP strut truss on its left: the strut diameters are read off it against the bus face (S4) |
| S4 | [Psyche press kit: spacecraft](https://www.jpl.nasa.gov/press-kits/psyche/mission/spacecraft/) (NASA/JPL, 2023) | copyrighted, cited only (Caltech/JPL web text) | bus about 2.2 m wide and 2.4 m deep (stated): the scale for S3 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Role, alloy and process from S1 and S2 (text). No node dimension or drawing is published.
2. Strut diameter from NASA/JPL's photo PIA24474 (S3, 4176 x 2784 px): the chassis face nearest the camera spans
   800 px edge to edge and 680 px top to bottom; taken as the 2.4 m bus depth (S4; the face is wider than tall, so
   the longer plan size), that is 3.0 mm/px (2.75 mm/px, 8 % smaller, if it is the 2.2 m width). The truss on the
   chassis's left hangs at about the same depth: its lower longeron is 14 px (42 mm), thin diagonals and verticals
   8 px (24 mm). Cross-check: people behind the chassis image at 5.4 mm/px and the person in front at 2.2 mm/px for
   1.7 m, bracketing 3.0 mm/px. S2 Fig. 1 (people for scale) had given about 40 mm.
3. A representative 4-way node is drawn: a hollow hub, four spigots sized to the tube bore (tube wall 2 mm assumed)
   with 55 mm bond lands and tube-stop collars, and a bolted pad. All of this is plausible, not evidence.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `strut_od` | 42 mm | S3 photo: the truss's lower longeron is 14 px across at 3.0 mm/px, the scale of the bus face (800 px = 2.4 m, S4; if that face is the 2.2 m one, 39 mm); thin diagonals and verticals read 8 px (24 mm); S2 Fig. 1 with people for scale gave about 40 mm | +-6 |
| `tube_wall` | 2 mm | est.: CFRP strut wall | +-1 |
| `bond_length` | 55 mm | est.: bonded spigot about 1.4 x the tube diameter | +-20 |
| `spigot_wall` | 2 mm | est.: thin EBM spigot wall | +-0.8 |
| `collar_od` | 48 mm | est.: tube stop shoulder 3 mm proud of the strut | +-5 |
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
- struts about 42 mm across (lower longeron) and 24 mm (thin diagonals and verticals), scaled from the S3 photo at 3.0 mm/px against the stated 2.4 m bus face (S4); the upper longeron reads 26 px (78 mm), probably two tubes overlapping in the view

## Still guessed

- how many nodes and how many node types; their size and arms
- joint type (bonded spigot vs. sleeve vs. clevis)
- wall thicknesses and the interface to the chassis panels
- **Plausible, not from evidence:** the whole node shape: hub, four bonded spigots with tube-stop collars, a bolted pad and a hollow hub
- **Plausible, not from evidence:** strut directions (one vertical, two at 40 deg, one near-horizontal)

## Model and FT-1

- Bounding box 185.1 × 131.5 × 157.0 mm, volume 276.8 cm³ (1226.4 g in Ti-6Al-4V by handbook density; 739.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.114x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0836 (up axis y, height 131.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.114 (up axis y, height 131.52 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.108 (up axis y, height 131.52 mm)
- Fine features: smallest wall 0.228 mm at 0.114 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.753 mm at 0.114 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one spigot ring (38 mm OD, 2 mm wall) cut 11 mm tall, on the T3 plate (the 48 mm collar does not fit FT-1's beds at full size)

## Printing it on FT-1

The node is about 190 x 135 x 160 mm, so whole-part prints are about 0.1x. The useful full-size print is the
bonded-joint geometry: a spigot ring (38 mm OD, 2 mm wall) cut 11 mm tall on the T3 plate, which checks a 2 mm thin
wall around a 34 mm bore; the 48 mm tube-stop collar does not fit any FT-1 bed at full size. EBM Ti-6Al-4V leaves a
rough surface; a bond land would be machined.
