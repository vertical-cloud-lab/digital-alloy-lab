# Marotta MV286A chilled-water solenoid valve body (IN625 LPBF), USS Sampson (DDG 102): reconstruction

Body of the solenoid valve that switches chilled water to a cooling load on an Arleigh Burke-class destroyer; the first AM parts to get Navy part numbers and NSNs (S3).

Catalog row `marotta-ddg102-mv286a-chilled-water-valve` in [`../catalog.md`](../catalog.md). Process LPBF (PBF-LB), machined ends and bonnet seat, material IN625. **Fidelity C**: the body outline (through tube with union ends, rounded lower bowl, square upper block) is scaled from Marotta's photo (S1), with a standard cable gland and union nut as the scale; bores, seat and walls are those of a 3/4 in pilot-type solenoid valve.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marotta-ddg102-mv286a-chilled-water-valve.step` and `marotta-ddg102-mv286a-chilled-water-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Marotta Reduces Lead Time 70% with First Additive Manufactured Valve Aboard a U.S. Navy Destroyer](https://marotta.com/marotta-reduces-lead-time-70-with-first-additive-manufactured-valve-aboard-a-u-s-navy-destroyer/) (Marotta Controls, 2025-07-29) | copyrighted, cited only | model MV286A, IN625 LPBF, MIL-S-901E shock and MIL-STD-167-1 vibration; graphic AM-Valve.png (the valve side-on, 1600 x 900 px) used to scale the body outline |
| S2 | [Marotta installs PBF-LB AM water valve aboard US Navy ship](https://www.metal-am.com/marotta-installs-pbf-lb-am-water-valve-aboard-us-navy-ship/) (Metal AM, 2025-08-06) | copyrighted, cited only | the same valve photo (courtesy Marotta Controls); PBF-LB in IN625 |
| S3 | [Navy's MIB Program Celebrates Year of Focused Effort to Strengthen Maritime Industrial Capability and Capacity](https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity) (Maritime Industrial Base Program via DVIDS, 2025-10-02) | US-gov public domain | USS Sampson (DDG 102) operated with three AM chilled-water valves; first AM parts with NSNs |
| S4 | [Navy Expands 3D Printing to Frontline Fleet Operations in 2025](https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025) (NSWC Carderock / NAVSEA via DVIDS, 2026-01-21) | US-gov public domain | the valve as a lead-time win for destroyers (no geometry) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from Marotta's graphic (S1, AM-Valve.png, 1600 x 900 px): the valve is shown side-on at about 0.6 mm/px, taken from the cable gland (about 40 px for an M20 gland's 24 mm nut) and checked against the union nuts (about 88 px, 52 mm across corners, a 3/4 in union). The gray AM body is about 167 px between the nut faces, 123 px wide at the lower bowl and 76 px from the flow axis to the top of the square block; the threaded ends inside the nuts are estimated. The body is drawn as a through tube on the flow axis, a vertical bowl with a rounded bottom, and a square block with chamfered corners that carries the bonnet bore. Inside, a pilot-type layout: the inlet bore enters a chamber around a raised seat tube, and the outlet bore drops at an angle into a chamber under the partition, so the flow passes the seat.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_len` | 125 mm | S1 photo: about 167 px between the union nut faces plus the two threaded ends hidden in the nuts (est. 21 mm each) at 0.6 mm/px | +-25 mm |
| `end_od` | 44 mm | S1 photo: neck where the body enters the union nut, about 73 px | +-9 mm |
| `end_len` | 21 mm | est.: union thread engagement hidden in the nut | +-6 mm |
| `pipe_nps` | 0.75 in | est.: union ends of a 3/4 in chilled-water branch (row: 1/2-1 in) | 1/2-1 |
| `bore` | 20 mm | est.: 3/4 in tube ID | +-5 mm |
| `bowl_d` | 74 mm | S1 photo: lower body about 123 px wide | +-15 mm |
| `bowl_depth` | 37 mm | S1 photo: bottom of the body about 62 px below the flow axis | +-8 mm |
| `bowl_fillet` | 16 mm | S1 photo: rounded bottom outline | +-6 mm |
| `block_w` | 75 mm | S1 photo: square upper block, about 125 px wide, the same width as the brass bonnet ring | +-15 mm |
| `block_d` | 70 mm | est.: near-square block seen at an angle | +-15 mm |
| `block_h` | 46 mm | S1 photo: top face about 76 px above the flow axis | +-9 mm |
| `block_chamfer` | 10 mm | S1 photo: chamfered vertical corners | +-4 mm |
| `bonnet_bore` | 48 mm | est.: bore for the brass bonnet ring and the solenoid's plunger tube | +-8 mm |
| `bonnet_depth` | 26 mm | est. | +-8 mm |
| `chamber_d` | 40 mm | est.: valve chamber under the diaphragm | +-8 mm |
| `seat_d` | 18 mm | est.: seat orifice of a 3/4 in pilot-operated solenoid valve | +-4 mm |
| `seat_tube_od` | 26 mm | est. | +-4 mm |
| `lower_d` | 34 mm | est.: outlet chamber under the partition | +-8 mm |
| `wall` | 5 mm | est.: pressure wall of a cast-brass body replaced by IN625 (S1) | +-2 mm |

## What the evidence pins down

- inline solenoid valve with union ends, gray AM body marked MAROTTA with a flow arrow, brass bonnet ring and solenoid box on top (S1, S2)
- IN625 LPBF, replaces a sand-cast brass body; shock and vibration qualified (S1)
- three installed on USS Sampson (DDG 102), April 2025 (S1, S3)

## Still guessed

- absolute size (no stated dimension; scale from a cable gland and union nut, +-20 %)
- all internal passages, the seat and the bonnet interface
- **Plausible, not from evidence:** 3/4 in union ends with 20 mm bores
- **Plausible, not from evidence:** globe-pattern inside: inlet chamber around a raised seat tube, outlet chamber under the partition
- **Plausible, not from evidence:** four bonnet screw holes
- **Plausible, not from evidence:** 5 mm walls

## Model and FT-1

- Bounding box 125.0 × 74.0 × 83.0 mm, volume 335.6 cm³ (2832.2 g in IN625 by handbook density; 896.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.203x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.149 (up axis y, height 74.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.203 (up axis y, height 74.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.157 (up axis y, height 74.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the flow axis and seat, trimmed to 108 x 47 mm (seat tube, partition and both bores) fits T3 at full size

## Printing it on FT-1

The body is about 125 x 75 x 83 mm, too big for FT-1 at full size. Print the whole body at about 0.13x on T3, or a full-size 11 mm slab cut through the flow axis and trimmed to 108 x 47 mm: it holds the 5 mm walls, the seat tube and the bores that matter for IN625 porosity (the reason the cast brass bodies were rejected, S1).

## Notes

Only the gray AM body is modeled. The brass union nuts and tailpieces, the brass bonnet ring and the solenoid box are bought or legacy parts.
