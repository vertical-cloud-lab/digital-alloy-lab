# Hydraulic actuator of USS Seawolf (SSN 21): typical bored block body with a cold-spray repair pad (repair, not a new part): reconstruction

Hydraulic actuator of an attack submarine (system not stated, treated as non-nuclear, est.); an existing part returned to service by cold spray (S1).

Catalog row `nnsy-ssn21-seawolf-hydraulic-actuators-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process Cold spray additive repair of an existing actuator, robot-applied on a turntable (S1), material 17-4PH. **Fidelity D**: S1 says only that a hydraulic actuator (then a second) was repaired by cold spray and mentions interconnected bores; size, shape, alloy and repair location are not published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nnsy-ssn21-seawolf-hydraulic-actuators-cold-spray-repair.step` and `nnsy-ssn21-seawolf-hydraulic-actuators-cold-spray-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NNSY Cold Spray Team repairs hydraulic actuators for USS Seawolf](https://www.dvidshub.net/news/printable/404761) (Norfolk Naval Shipyard via DVIDS, 2021-09-09) | US-gov public domain | emergent cold spray repair of a hydraulic actuator, then a second one; two weeks; robot on a turntable; polymer mockup for masking; interconnected bores; text only, no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A typical manifold-style actuator body stands in: a block with a main bore, cross-drilled interconnecting passages, service ports, mounting holes and a round cold-sprayed pad on one face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 320 mm | est.: actuator body length | +-100 mm |
| `W` | 150 mm | est.: body width | +-50 mm |
| `H` | 130 mm | est.: body height | +-40 mm |
| `main_bore` | 70 mm | est.: main cylinder bore of a medium hydraulic actuator | +-25 mm |
| `cross_bore` | 16 mm | est.: interconnecting passages (S1: interconnected bores) | +-6 mm |
| `port_d` | 24 mm | est.: SAE-style service ports | +-8 mm |
| `repair_d` | 60 mm | est.: round repair zone on a sealing face (S1 does not say where) | +-25 mm |
| `repair_t` | 1.5 mm | est.: build-up before machining back | +-1 mm |

## What the evidence pins down

- a hydraulic actuator of USS Seawolf, repaired by cold spray by NNSY in two weeks, and a second one found to need the same repair (S1)
- interconnected bores, so the repair needed masking (S1)

## Still guessed

- every dimension and the form of the actuator
- alloy
- where the repair is
- the system it serves (treated as non-nuclear, est.)
- **Plausible, not from evidence:** a 320 x 150 x 130 mm block with a 70 mm main bore
- **Plausible, not from evidence:** 16 mm cross passages and 24 mm ports
- **Plausible, not from evidence:** a 60 mm round repair pad, 1.5 mm proud (the real repair is machined flush)
- **Plausible, not from evidence:** 17-4PH as a stand-in (not stated)

## Model and FT-1

- Bounding box 320.0 × 150.0 × 131.5 mm, volume 4788.1 cm³ (37347.1 g in 17-4PH by handbook density; 12784.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.102x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0837 (up axis z, height 131.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 131.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0609 (up axis y, height 150.0 mm)
- Fine features: none flagged
- Full-size section that fits: the half section through the main bore shows the interconnected passages; a 39 mm cube corner with a port, a cross bore and a 1.5 mm sprayed pad fits D40

## Printing it on FT-1

320 x 150 x 130 mm: no. A cold spray repair is not an LPBF process; the useful FT-1 piece is a full-size 39 mm coupon of body wall with a 1.5 mm sprayed layer.

## Notes

An additive repair of two existing actuators; the model shows one. The 3-D printed polymer mockup in S1 is not the part. Non-nuclear status is an estimate: if the actuator turns out to serve a reactor or propulsion plant it must be dropped.
