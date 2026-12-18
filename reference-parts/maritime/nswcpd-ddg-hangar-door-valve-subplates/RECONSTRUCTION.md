# Helicopter hangar door valve subplate (DDG 86, 91, 103): typical D05-size four-port hydraulic subplate (stand-in, 316L): reconstruction

Mounting manifold for a hangar door operating valve on an Arleigh Burke-class destroyer (S1; ship equipment, not an aircraft part).

Catalog row `nswcpd-ddg-hangar-door-valve-subplates` in [`../catalog.md`](../catalog.md). Process Additive manufacturing (process and whether metal are not stated), S1, material 316L. **Fidelity D**: S1 names the part and its cost savings only (no photo, size, alloy or process; 'metal' is not even confirmed); the model is a typical D05 hydraulic subplate with four valve ports, cross-drilled to side ports.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nswcpd-ddg-hangar-door-valve-subplates.step` and `nswcpd-ddg-hangar-door-valve-subplates.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NSWCPD helo hangar door team earns NAVSEA Readiness Generation Award](https://www.dvidshub.net/news/570334/nswcpd-helo-hangar-door-team-earns-navsea-readiness-generation-award) (NSWC Philadelphia Division via DVIDS, 2026-07-20) | US-gov public domain | additively manufactured valve subplates for the hangar door; per-valve cost $100,000 to $10,000, 6 valves per ship, 196 subplates planned; no geometry, alloy or process |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A four-port subplate stands in: a 130 x 75 x 38 mm block with four 10.5 mm valve ports on its top face, each cross-drilled to a 3/4 in side port, four tapped M6 bolt holes for the valve and two for mounting.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 130 mm | est.: a subplate for a D05 (NFPA D05 / ISO 4401-05) directional valve is about 130 mm long | +-25 mm |
| `W` | 75 mm | est.: D05 valve footprint about 75 mm wide | +-12 mm |
| `H` | 38 mm | est.: thick enough for side ports | +-8 mm |
| `port_x` | 18 mm | est.: port spacing along the plate (P, A, B, T about 18 mm apart, D05-like) | +-4 mm |
| `port_y` | 10 mm | est.: port offset off the long axis | +-3 mm |
| `valve_port` | 10.5 mm | est.: D05 valve port on the mounting face | +-1 mm |
| `side_bore` | 14 mm | plausible: cross-drilled passage to the side port | +-3 mm |
| `side_port` | 21 mm | est.: counterbore for a 3/4 in side port fitting | +-3 mm |
| `bolt` | 5 mm | standard: M6 tap drill; ISO 4401-05 (D05) valves mount with four M6 bolts (tapped blind holes, 22 mm deep, est.) | +-0.2 mm |
| `mount` | 11 mm | est.: M10 clearance for plate mounting | +-1 mm |

## What the evidence pins down

- AM valve subplates let the hangar door valves be replaced by lower-cost valves, $100,000 down to $10,000 each, six valves per ship (S1)
- 196 subplates planned across fiscal years (S1)

## Still guessed

- everything about the geometry
- whether the part is metal, and its alloy and process
- the valve pattern it carries
- **Plausible, not from evidence:** a D05-style hydraulic subplate with P, A, B, T ports
- **Plausible, not from evidence:** 316L as a stand-in (the material is not stated)
- **Plausible, not from evidence:** cross-drilled passages to 3/4 in side ports

## Model and FT-1

- Bounding box 130.0 × 75.0 × 38.0 mm, volume 332.6 cm³ (2644.1 g in 316L by handbook density; 888.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.289x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.289 (up axis z, height 38.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.246 (up axis z, height 38.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.154 (up axis y, height 75.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole subplate (130 x 75 x 38 mm) is too large for T3 in height and width; a full-size 75 x 45 x 11 mm slice through two ports and their cross-drilled passages fits T3

## Printing it on FT-1

130 x 75 x 38 mm: too tall for FT-1 (11 mm on T3, 15 mm on D40). Print it at about 0.29x on T3 or a full-size slice at mid-height through the cross-drilled passages, to test clearing 14 mm internal channels of powder.

## Notes

Placeholder. The subplate may not be metal (S1 does not say).
