# Where the parts sit and how they're tested (issue 571, thread 2 of DAL issue 568)

Rendered assemblies and test-sequence animations for the six anchor parts of
[DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568). Work in progress on
[issue 571](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/571).

The anchor parts' meshes come from
[aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts) (read only,
cloned into `/tmp/aero`). Everything around them is built in `scripts/` from public dimensions, and each component
carries a fidelity grade on the catalog's scale: **A** maker's CAD, **B** dimensioned drawing or stated dimensions,
**C** photos or figures scaled from a known dimension, **D** envelope or plausible shape.

## The six shots

| ID | Anchor part (grade) | System built around it | Script |
|---|---|---|---|
| `P1-injector` | NASA 1.2K lbf LOX/GH2 shear-coax injector PC020 (C) | 1.2K lbf thrust chamber: GRCop-84 channel-cooled chamber, nozzle, torch igniter, LOX and GH2 feeds, Pc tap, thrust stand | [`p1_injector.py`](scripts/p1_injector.py) |
| `P2-tank` | SDL / Velo3D half-ESPA Ti-6Al-4V tank (C) | ESPA ring (62 in, six 15 in ports), ESPA-class microsatellite bus, propulsion deck, feed system, four thrusters | [`p2_tank.py`](scripts/p2_tank.py) |
| `P3-fuelnozzle` | GE LEAP fuel nozzle tip (D) | LEAP-class annular TAPS combustor: case, liners, dome and swirler cups, 19 nozzles, manifold, turbine nozzle | [`p3_fuelnozzle.py`](scripts/p3_fuelnozzle.py) |
| `P4-pylonbracket` | Arconic A350 XWB pylon bracket (C) | Wing segment, pylon primary box (spars, ribs, side panels), engine mounts, fairings, Trent XWB nacelle | [`p4_pylonbracket.py`](scripts/p4_pylonbracket.py) |
| `P5-kickbracket` | F-22 cockpit kick-panel bracket (C) | Chined forward fuselage, canopy, tub, consoles, instrument panel, ejection seat, pedals, kick panels | [`p5_kickbracket.py`](scripts/p5_kickbracket.py) |
| `P6-horn` | PolarCube 118.75 GHz corrugated feed horn (B) | 3U CubeSat (CDS envelope), spinning offset reflector, receiver, calibration target, boards, UHF antennas | [`p6_horn.py`](scripts/p6_horn.py) |

## How it is built

- [`scripts/lib.py`](scripts/lib.py): Blender helpers. Every material has two per-object controls read from the
  object's custom properties, `ghost` (solid to X-ray) and `hl` (orange rim highlight), so occluders can be
  ghosted and the anchor highlighted by keyframes. Section cuts are live boolean cutters parented to the cut part.
- [`scripts/shot.py`](scripts/shot.py): builds one scene and renders the exploded still or the assembly animation,
  and measures the anchor's visibility per frame.
- Renderer: Blender 4.5 LTS, Cycles on the runner's CPU (4 cores), at most 3 render workers at once. Draft
  animations: 960 x 540, 6 samples with OpenImageDenoise, 12 frames per second.

## Visibility

`measure_visibility` in [`lib.py`](scripts/lib.py) samples 900 points on the anchor's surface (area weighted). For
each frame it keeps the samples that face the camera and are not hidden by the anchor itself, then counts how many
are inside the frame and not hidden by any opaque object (ghosted objects, `ghost` >= 0.5, do not count). The
visible fraction is that count over the camera-facing samples. The minimum per shot is reported below.

_Status: in progress. Results, stills, the release links and the test-sequence order land here as they finish._
