# Copper-nickel globe valve body for US Navy submarines: wire-arc DED by Lincoln Electric, assembled by Hunt Valve: reconstruction

Seawater-service globe valve body (service not stated) offered for every US submarine class under MSTIC; reportedly the first AM valve assembly installed on a US submarine (S1).

Catalog row `huntvalve-lincoln-cuni-submarine-valve-assembly` in [`../catalog.md`](../catalog.md). Process Wire-arc DED (Lincoln Electric), machined; assembled by Hunt Valve, material CuNi 70/30 (C71500). **Fidelity C**: outline read from the finished valve's photo (S1), scaled so the body is about 20 kg of the stated 32 kg assembly (the bonnet nuts agree); the socket ends follow ASME B16.11 for NPS 2; the inside is a plain globe pattern.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `huntvalve-lincoln-cuni-submarine-valve-assembly.step` and `huntvalve-lincoln-cuni-submarine-valve-assembly.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hunt Valve to produce first additively manufactured valve assembly for US Navy submarines](https://www.metal-am.com/hunt-valve-to-produce-first-additively-manufactured-valve-assembly-for-us-navy-submarines/) (Metal AM, 2024-04-09) | copyrighted, cited only | 32 kg assembly, CuNi body by Lincoln Electric (wire arc), approved for any submarine class; photo hunt-valve.png (580 x 288 px, courtesy Fairbanks Morse Defense): left, the body being deposited; right, the finished valve side-on, used for the outline |
| S2 | [Navy Expands 3D Printing to Frontline Fleet Operations in 2025](https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025) (NSWC Carderock / NAVSEA via DVIDS, 2026-01-21) | US-gov public domain | Hunt Valve among the partners expanding the fleet's AM catalog |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from the finished valve in S1's photo pair (right half, enlarged 2x): 455 px between the port ends, ports 140 px across with their axes 105 px above the bottom, a round upper body 295 px across and 110 px tall, and a flat-faced lower chamber about 230 px wide and 120 px tall. With no printed dimension, the scale (0.6 mm/px) makes the CuNi body about 20 kg, leaving about 12 kg of the stated 32 kg for the other parts; the bonnet nuts (42 px, 25 mm) agree with 1/2-5/8 in studs. The left photo (the body mid-deposition) shows the same round top, side bosses and boxy lower body.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ftf` | 273 mm | S1 photo: 455 px port end to port end, at 0.6 mm/px | +-20 % |
| `port_od` | 84 mm | S1 photo: socket-weld ends 140 px across (fits NPS 2 sockets) | +-20 % |
| `body_d` | 177 mm | S1 photo: round upper body 295 px across | +-20 % |
| `upper_h` | 66 mm | S1 photo: round part 110 px tall below the bonnet joint | +-20 % |
| `lower_h` | 72 mm | S1 photo: flat-faced lower chamber 120 px tall | +-20 % |
| `lower_w` | 138 mm | S1 photo: lower chamber about 230 px wide | +-20 % |
| `lower_d` | 124 mm | est.: lower chamber depth, its flat face is seen head-on | +-25 % |
| `port_z` | 63 mm | S1 photo: port axes 105 px above the bottom | +-20 % |
| `mass_assembly` | 32 kg | S1 (stated) | stated |
| `socket_d` | 61.1 mm | standard: ASME B16.11 socket bore for NPS 2 (pipe OD 60.3 mm) | +-0.3 mm |
| `socket_depth` | 16 mm | standard: B16.11 minimum socket depth for NPS 2 is 16 mm | min |
| `bore` | 49 mm | est.: NPS 2 Sch 80 bore | +-5 mm |
| `bonnet_bore` | 90 mm | est.: bonnet bore for the disc and guide | +-15 mm |
| `lower_chamber` | 64 mm | est.: inlet chamber under the seat partition | +-10 mm |
| `seat_d` | 50 mm | est.: full-port seat for NPS 2 | +-8 mm |
| `n_studs` | 10 studs | S1 photo: about 10 bonnet nuts | +-2 |
| `stud_tap` | 13.5 mm | est.: tap drill for 5/8 in studs | +-2 mm |
| `wall` | 12 mm | est.: wire-arc DED wall after machining | +-4 mm |

## What the evidence pins down

- bolted-bonnet globe valve with a round upper body, a flat-faced lower chamber and two plain round ends marked A and B; bronze handwheel (S1 photo)
- 32 kg assembly; CuNi body by wire-arc DED; approved for any US submarine class (S1)

## Still guessed

- absolute size (+-20 %; no printed dimension)
- end connection type and size
- every internal passage
- **Plausible, not from evidence:** NPS 2 socket-weld ends (B16.11 sockets)
- **Plausible, not from evidence:** globe-pattern inside: inlet chamber under a partition with a 50 mm seat, outlet from the bonnet chamber
- **Plausible, not from evidence:** ten tapped stud holes for the bolted bonnet
- **Plausible, not from evidence:** 70/30 CuNi (S1 says copper-nickel only)
- **Plausible, not from evidence:** 12 mm walls

## Model and FT-1

- Bounding box 273.0 × 177.0 × 138.0 mm, volume 2431.7 cm³ (21739.3 g in CuNi 70/30 (C71500) by handbook density; 6492.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.109x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0797 (up axis z, height 138.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.109 (up axis z, height 138.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0728 (up axis z, height 138.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the port axes, trimmed to 108 x 47 mm around the seat and partition, fits T3 at full size

## Printing it on FT-1

About 273 x 177 x 138 mm: too big for FT-1 at full size. Print the whole body at about 0.13x on D40, or a full-size 108 x 47 x 11 mm slab through the seat partition and one socket end, which tests CuNi walls and the B16.11 socket at LPBF resolution.

## Notes

The service is not stated. Only the body is modeled; the bonnet, handwheel, stem, disc and studs are conventional parts made by Hunt Valve (S1).
