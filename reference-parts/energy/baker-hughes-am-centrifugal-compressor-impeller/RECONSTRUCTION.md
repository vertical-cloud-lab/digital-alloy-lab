# Baker Hughes topology-optimized closed centrifugal-compressor impeller (IN718, LPBF, EOS M400): reconstruction

Rotating impeller of a process-gas centrifugal compressor stage: the topology-optimized hub cut the mass by about 30% and the rotor-dynamic response was checked by modal analysis (S1).

Catalog row `baker-hughes-am-centrifugal-compressor-impeller` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, EOS M400), material IN718. **Fidelity D**: S1 (Meli et al., open access) gives the method, the alloy, the machine, the 30% mass saving and the 45 deg build orientation, but no overall size, blade data or dimension was read from it; the closed-impeller form (250 mm, 10 backward-swept blades, hub pockets for the topology-optimized hub) is a typical shape for the class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-am-centrifugal-compressor-impeller.step`](baker-hughes-am-centrifugal-compressor-impeller.step), [`baker-hughes-am-centrifugal-compressor-impeller.stl`](baker-hughes-am-centrifugal-compressor-impeller.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A general framework for designing 3D impellers using topology optimization and additive manufacturing (Meli, Furferi, Rindi, Ridolfi, Volpe, Buonamici)](https://doi.org/10.1109/ACCESS.2020.2982841) (IEEE Access 8:60259-60269, 2020) | CC BY 4.0 | static and modal topology optimization of a closed centrifugal-compressor impeller, printed in IN718 on an EOS M400 (DMLS); about 30% lighter than the reference impeller; recommended build orientation about 45 deg to horizontal; optimized geometry in Fig. 10, printed prototype in Fig. 11, results in Tables 6-7; read through search summaries and the Edison answer, not the full text |
| S2 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 reports the method (static and modal topology optimization), IN718 on an EOS M400, a mass saving near 30% and a
   recommended build angle of about 45 deg; no dimensions.
2. A typical 250 mm closed impeller is drawn: revolved hub and 4 mm shroud around a gas path, ten backward-swept
   blades of constant 3.5 mm thickness trimmed to the path, and a plain bore.
3. Eight sector pockets are cut from the back face under the gas path as a stand-in for the organic optimized hub.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 250 mm | est.: typical process-gas compressor stage (S1's size not read) | +-40 % |
| `blades` | 10 count | est.: not read from S1 | +-4 |
| `b2` | 14 mm | est.: exit passage width | +-5 |
| `eye_dia` | 132 mm | est. | +-25 |
| `height` | 95 mm | est. | +-20 |
| `bore` | 44 mm | est. | +-10 |
| `blade_t` | 3.5 mm | est. | +-1 |
| `shroud_t` | 4 mm | est. | +-1.5 |
| `hub_pockets` | 8 count | plausible: stands in for the topology-optimized hub lightening (S1 Fig. 10 is organic) | +-4 |
| `pocket_depth` | 10 mm | plausible: leaves a 10 mm hub skin under the gas path | +-4 |
| `mass_saving` | 30 % | S1 (stated, vs the reference impeller) | +-5 |

## What the evidence pins down

- closed 3D centrifugal-compressor impeller with a topology-optimized hub, printed in IN718 on an EOS M400 (S1)
- about 30% lighter than the reference impeller (S1)
- recommended build orientation about 45 deg to horizontal (S1)

## Still guessed

- every dimension
- blade count, shape and twist
- the topology-optimized hub's shape
- heat-treatment and finishing route (HIP and annealing only discussed as typical)
- **Plausible, not from evidence:** 250 mm outside diameter, 95 mm tall, 44 mm plain bore
- **Plausible, not from evidence:** ten constant-thickness backward-swept blades between hub and shroud (the real blade is 3D-twisted)
- **Plausible, not from evidence:** eight sector pockets in the hub back face standing in for the organic topology-optimized hub of S1 Fig. 10
- **Plausible, not from evidence:** 4 mm shroud, 14 mm exit passage

## Model and FT-1

- Bounding box 250.0 × 249.9 × 95.0 mm, volume 1647.4 cm³ (13492.1 g in IN718 by handbook density; 4398.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.143x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.116 (up axis z, height 95.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.143 (up axis z, height 95.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0832 (up axis z, height 95.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut from the rim through hub, two blades and the shroud, full size on D40

## Printing it on FT-1

The impeller (about 250 mm) is far beyond FT-1. A full-size sector at the rim with two blades fits the D40 circle (the exit
passage is 14 mm tall, just under D40's 15 mm build height). S1 recommends printing at about 45 deg to the horizontal to
support the shroud; print the section with the back face down. IN718 is a nickel alloy outside FT-1's first alloys.
