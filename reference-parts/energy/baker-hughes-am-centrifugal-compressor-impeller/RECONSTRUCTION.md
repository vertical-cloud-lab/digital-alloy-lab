# Baker Hughes topology-optimized closed 3D centrifugal-compressor impeller (IN718, LPBF, EOS M400): reconstruction

Rotating impeller of a process-gas multistage barrel compressor stage (390 mm, 15,120 rpm): topology optimization cut the mass by almost 30% and moved the vane modes away from the vane-passing frequency (S1).

Catalog row `baker-hughes-am-centrifugal-compressor-impeller` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, EOS M400), material IN718. **Fidelity C**: S1 (Meli et al., CC BY 4.0, read in full) states the 390 mm diameter, 15 vanes, 15,120 rpm and the 0.16 flow coefficient, and its baseline-model figure, scaled from the 390 mm, gives the eye, eye seal, hub nose and bore. The axial profile, exit width and blade shape are plausible for that flow coefficient, and back-face blind holes stand in for the optimized hub, so the model is a C, not a B.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-am-centrifugal-compressor-impeller.step`](baker-hughes-am-centrifugal-compressor-impeller.step), [`baker-hughes-am-centrifugal-compressor-impeller.stl`](baker-hughes-am-centrifugal-compressor-impeller.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A general framework for designing 3D impellers using topology optimization and additive manufacturing (Meli, Furferi, Rindi, Ridolfi, Volpe, Buonamici)](https://doi.org/10.1109/ACCESS.2020.2982841) (IEEE Access 8:60259-60269, 2020) | CC BY 4.0 | read in full (the University of Florence repository copy, flore.unifi.it): Table 2, the case-study impeller: flow coefficient 0.16, Mach 1.00, external diameter 390 mm, 15 vanes; 15,120 rpm at full capacity; Fig. 6, a 3D impeller in a multistage barrel compressor; Fig. 7, the baseline model (measured); static and modal topology optimization cut the peak stress from 905 to 680 MPa and the displacement from 0.17 to 0.14 mm and moved modes 9-14 away from the 3,780 Hz vane-passing frequency, with mass down almost 30%; printed in IN718 on an EOS M400 (400 x 400 x 400 mm), disk at about 45 deg to the horizontal; Fig. 11, the printed prototype |
| S2 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (read in full) states the case-study impeller: 390 mm diameter, 15 vanes, flow coefficient 0.16, Mach 1.00 and
   15,120 rpm; it was printed in IN718 on an EOS M400 at about 45 deg.
2. S1 Fig. 7 (the baseline model seen from the eye; horizontal diameters are not foreshortened) is scaled from the 439 px
   outside diameter: eye 342 px (304 mm), grooved eye seal 357 px (317 mm), hub nose 171 px (152 mm), bore 157 px (140 mm).
3. The meridional profile is drawn for a high-flow 3D impeller: 31 mm exit width, 126 mm overall, a 5 mm shroud and a 22 mm
   hub disc at the tip; fifteen backward-swept vanes of constant 4 mm thickness are trimmed to the gas path.
4. Two rings of fifteen blind holes in the back face stand in for the optimized hub; they remove 10% of the solid model's mass (S1 reports
   almost 30% for the real optimization, which also reshaped the shroud and vane roots).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 390 mm | S1 Table 2: external diameter 390 mm (stated) | +-0.5 |
| `blades` | 15 count | S1 Table 2 and text: 15 vanes (stated) | exact |
| `speed` | 15120 rpm | S1: 15,120 rpm at full capacity (stated) | exact |
| `flow_coefficient` | 0.16 - | S1 Table 2 (stated) | exact |
| `eye_dia` | 304 mm | S1 Fig. 7: the shroud eye is 342 px across against the 439 px outside diameter | +-8 |
| `eye_seal_dia` | 317 mm | S1 Fig. 7: the grooved eye seal, 357 px | +-8 |
| `nose_dia` | 152 mm | S1 Fig. 7: the hub nose, 171 px | +-6 |
| `bore` | 140 mm | S1 Fig. 7: the bore at the nose, 157 px | +-6 |
| `b2` | 31 mm | plausible: exit width about 0.08 of the diameter for a 0.16 flow coefficient | +-6 |
| `height` | 126 mm | plausible: about a third of the diameter for a high-flow 3D impeller | +-15 |
| `blade_t` | 4 mm | plausible | +-1 |
| `shroud_t` | 5 mm | plausible | +-1.5 |
| `hub_pockets` | 15 count | plausible: blind holes per ring (two rings, 34 mm and 26 mm), standing in for the topology-optimized hub (S1 Fig. 10b) | +-5 |
| `pocket_skin` | 8 mm | plausible: hub skin left under the gas path | +-3 |
| `mass_saving` | 30 % | S1: overall mass reduced by almost 30% (stated) | +-5 |

## What the evidence pins down

- closed 3D impeller of a multistage barrel compressor, re-designed by static and modal topology optimization and printed in IN718 on an EOS M400 (S1)
- 390 mm diameter, 15 vanes, flow coefficient 0.16, Mach 1.00, 15,120 rpm (S1 Table 2 and text)
- eye about 304 mm, eye seal 317 mm, hub nose 152 mm, bore 140 mm (scaled from S1 Fig. 7)
- mass down almost 30%; peak stress 905 to 680 MPa; displacement 0.17 to 0.14 mm; modes 9-14 moved off the 3,780 Hz vane-passing frequency (S1)
- printed with the disk at about 45 deg to the horizontal (S1)

## Still guessed

- the axial profile and exit width
- the vanes' 3D shape and thickness
- the optimized hub's shape
- heat-treatment and finishing route (S1 names HIP and annealing as typical)
- **Plausible, not from evidence:** the meridional profile: 126 mm tall, 31 mm exit width, 22 mm hub disc at the tip, 5 mm shroud
- **Plausible, not from evidence:** fifteen constant-thickness (4 mm) backward-swept vanes with a 62 deg wrap, trimmed to the gas path (the real vanes are 3D-twisted into the eye)
- **Plausible, not from evidence:** two rings of fifteen blind holes (34 mm at 224 mm and 26 mm at 316 mm pitch diameter) in the hub back face, with an 8 mm skin, standing in for the organic topology-optimized hub of S1 Fig. 10b
- **Plausible, not from evidence:** four 1.5 mm labyrinth grooves on the eye seal

## Model and FT-1

- Bounding box 390.0 × 389.9 × 126.0 mm, volume 4582.0 cm³ (37526.9 g in IN718 by handbook density; 12234.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0918x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0873 (up axis z, height 126.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0918 (up axis z, height 126.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0533 (up axis z, height 126.0 mm)
- Fine features: smallest wall 0.367 mm at 0.0918 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: print/rim-window-11mm, an 11 x 108 x 47 mm slab just inside the rim at full size on T3: hub disc, two vanes and the shroud over the 31 mm exit

## Printing it on FT-1

The impeller (390 mm) is far beyond FT-1, which S1's own build (an EOS M400, 400 mm cube, disk at about 45 deg) shows is a
big-machine part. A full-size slab of the rim with the hub disc, two vanes and the shroud over the 31 mm exit fits T3 lying
on its side. IN718 is a nickel alloy outside FT-1's first alloys.
