# ORNL/Sandia Auto Indexer vane-motor rotor (18Ni300 maraging steel, LPBF, topology optimized): reconstruction

Rotor of the Auto Indexer, a downhole vane motor in a geothermal percussion-drilling tool: it rotates the bit between hammer blows, and topology optimization cut the inertia by about half (S1, S3).

Catalog row `ornl-sandia-auto-indexer-vane-motor-rotor` in [`../catalog.md`](../catalog.md). Process LPBF (AddUp FormUp 350), material Maraging 300. **Fidelity D**: S1 (a US government work) states the process, alloy, machine, post-processing, the topology-optimization goal (about 50% less rotational inertia) and that printed masses were within 1.6% of CAD. No overall size or drawing was read; a 60 mm x 90 mm slotted rotor with lightening voids is a typical vane-motor rotor shape, with the voids standing in for the optimized topology.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-sandia-auto-indexer-vane-motor-rotor.step`](ornl-sandia-auto-indexer-vane-motor-rotor.step), [`ornl-sandia-auto-indexer-vane-motor-rotor.stl`](ornl-sandia-auto-indexer-vane-motor-rotor.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Geothermal additive manufacturing case study (Geothermal Rising 2021; Polsky et al.)](https://doi.org/10.2172/1888139) (ORNL and Sandia National Laboratories, OSTI, 2021) | US government work | topology-optimized Auto Indexer vane-motor rotor; LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel; post-machined and nitrided; about 50% lower rotational inertia; printed masses within 1.6% of CAD; read through the Edison literature answer |
| S2 | [Study of additive manufacturing applications to geothermal technologies: final project report](https://doi.org/10.2172/1778076) (ORNL and Sandia, OSTI, 2021) | US government work | context: AM for geothermal drilling tools |
| S3 | [Edison literature search: geothermal, hydropower, wind, grid and plant spares](../edison/geothermal-hydro-plant-spares/answer.md) (this repository, edison/geothermal-hydro-plant-spares/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the process, alloy and the inertia result; the rotor's size and shape are not read.
2. A 60 mm x 90 mm cylinder with 28 mm journals at both ends carries six axial vane slots and a shaft bore.
3. Six 14 mm lightening cavities (with 4 mm radial depowdering ports through the lands) stand in for the topology-optimized voids.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rotor_dia` | 60 mm | est.: downhole vane motor for a ~100 mm tool | +-25 % |
| `rotor_len` | 90 mm | est. | +-25 % |
| `stub_dia` | 28 mm | est. | +-6 |
| `stub_len` | 22 mm | est. | +-8 |
| `vane_slots` | 6 count | plausible | +-2 |
| `slot_w` | 3.2 mm | plausible | +-0.6 |
| `slot_d` | 11 mm | plausible | +-3 |
| `lighten_holes` | 6 count | plausible: stand-in for the topology-optimized voids | +-2 |
| `lighten_dia` | 14 mm | plausible | +-4 |
| `lighten_pcd` | 34 mm | plausible | +-6 |
| `inertia_saving` | 50 % | S1 (stated, topology optimization) | +-10 |

## What the evidence pins down

- topology-optimized rotor of the Auto Indexer downhole vane motor, which turns a percussion bit between blows (S1)
- LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel (S1)
- machined and nitrided after printing (S1)
- about 50% lower rotational inertia; printed masses within 1.6% of CAD (S1)

## Still guessed

- all dimensions
- the optimized voids' shape
- vane slot count and geometry
- journal and shaft details
- **Plausible, not from evidence:** 60 mm rotor, 90 mm long, with 28 mm journals
- **Plausible, not from evidence:** six 3.2 mm vane slots 11 mm deep
- **Plausible, not from evidence:** six 14 mm lightening cavities with 4 mm radial depowdering ports
- **Plausible, not from evidence:** 6 mm shaft bore

## Model and FT-1

- Bounding box 60.0 × 60.0 × 134.0 mm, volume 188.2 cm³ (1505.8 g in Maraging 300 by handbook density; 502.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.25x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis x, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.25 (up axis x, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.152 (up axis y, height 60.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut from the rotor's cross-section through the slots and cavities, full size on D40 (the rotor is 60 mm across, so cut a 15 mm slab and trim)

## Printing it on FT-1

The rotor (60 mm across, 90 mm long) does not fit FT-1 whole. The most useful print is a 15 mm slab of the rotor, trimmed
to the D40 circle, with the cavities and slots at full size, standing on its axis. 18Ni300 maraging steel is close to FT-1's
steel targets (316L and 17-4PH first). Cavities of 14 mm with 4 mm ports are easy for FT-1.
