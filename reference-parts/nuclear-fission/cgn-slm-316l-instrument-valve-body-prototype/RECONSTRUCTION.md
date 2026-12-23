# Instrument valve body with complex internal flow passages (CGN's first metal 3D-printed valve body), SLM trial piece: reconstruction

Pressure-retaining body of a nuclear power plant instrument valve with complex internal flow passages; CGN calls it a typical nuclear pressure-bearing part [S1]

Catalog row `cgn-slm-316l-instrument-valve-body-prototype` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting, SLM), material 316L (RCC-M Z2CND17-12). **Fidelity D**: S1 states the outer size (140 x 76 x 56 mm), which is B-quality evidence for the envelope only. No photo or drawing of the body was found, so the outer form, ports, bonnet bore and the curved internal passages are a plausible globe-pattern instrument valve drawn inside that envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cgn-slm-316l-instrument-valve-body-prototype.step`](cgn-slm-316l-instrument-valve-body-prototype.step), [`cgn-slm-316l-instrument-valve-body-prototype.stl`](cgn-slm-316l-instrument-valve-body-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D打印进入核电领域，中广核首个金属3D打印阀体诞生 (3D printing enters the nuclear power field: CGN's first metal 3D-printed valve body)](https://www.cgnpc.com.cn/cgn/c100944/2017-10/19/content_3b11bfc4da8f48d1a1ee6d07bbc90292.shtml) (China General Nuclear Power Group (CGN), group news, 2016-09-19) | copyrighted, cited only | SLM instrument valve body with complex flow passages; 140 x 76 x 56 mm; Z2CND17-12 (316L); chemistry and basic mechanical properties meet RCC-M; replaces forging plus machining |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1 gives only the envelope (140 x 76 x 56 mm), the material and that the body and its complex passages were built in one piece by SLM, replacing a forging plus machining. The model is a rounded block of that size holding a plausible globe-pattern instrument valve: socket-weld ports on the two 76 x 56 mm end faces, an inlet passage swept along a straight run and a tangent elbow up into the seat, a 24 mm bonnet chamber from the top face, and an outlet swept along a two-bend S-curve back down to the port height. The swept passages are the kind of curved routing a drilled forging cannot have, which is the point S1 makes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_length` | 140 mm | S1 (stated) — body length along the flow axis | +-1 |
| `body_width` | 76 mm | S1 (stated) — body width | +-1 |
| `body_height` | 56 mm | S1 (stated) — body height | +-1 |
| `port_bore` | 10 mm | est.: instrument valve for about 1/2 in tubing — inlet/outlet passage bore | +-4 |
| `bonnet_bore` | 24 mm | est.: typical small globe/needle instrument valve — bonnet (stem) bore | +-8 |
| `edge_r` | 5 mm | est.: rounded edges of a block body (no photo; a forged-style contoured body is equally possible) — edge radius of the block | +-5 |
| `port_z` | 20 mm | est.: ports low on the end faces so the inlet can turn up into the seat from below (globe pattern) — port centerline height above the bottom face | +-8 |
| `socket_d` | 21.8 mm | est.: ASME B16.11 socket-weld end for 1/2 in NPS pipe (21.3 mm OD); the ends are not described in S1 — socket (counterbore) diameter at each port | +-4 |
| `socket_depth` | 10 mm | est.: B16.11 minimum socket depth for 1/2 in NPS is 10 mm — socket depth | +-3 |
| `elbow_r` | 10 mm | est.: inlet passage turns up into the seat on a 1 x bore radius (the curved, not drilled, passage SLM allows) — inlet elbow centerline radius | +-4 |
| `seat_d` | 8 mm | est.: seat orifice a little under the 10 mm bore — seat orifice diameter | +-3 |
| `seat_z0` | 31 mm | est.: seat land from z 31 to 37 mm, above the inlet elbow — seat orifice bottom height | +-5 |
| `seat_len` | 6 mm | est. — seat land length | +-3 |
| `outlet_z` | 44 mm | est.: outlet leaves the bonnet chamber above the seat, then falls to the port height in an S-bend — outlet passage height where it leaves the bonnet chamber | +-5 |
| `outlet_bend_r` | 12 mm | est.: two 12 mm bends drop the outlet 24 mm from the chamber to the port — outlet S-bend centerline radius | +-4 |
| `bonnet_bolt_sq` | 46 mm | est.: four bonnet studs on a 46 mm square around the bonnet bore — bonnet stud square | +-8 |
| `bonnet_tap_d` | 6.8 mm | est.: M8 tap drill for the bonnet studs — bonnet stud tap drill | +-1.5 |
| `bonnet_tap_depth` | 14 mm | est.: 1.75 x M8 — bonnet stud hole depth | +-4 |
| `mount_tap_x` | 40 mm | est.: two panel-mounting holes under the body at +-40 mm — mounting hole offset from center | +-15 |
| `mount_tap_depth` | 10 mm | est.: leaves 5 mm under the 10 mm passages — mounting hole depth | +-3 |

## What the evidence pins down

- outer size 140 x 76 x 56 mm (S1, stated)
- one-piece SLM body with complex (non-drilled) internal flow passages (S1)
- material Z2CND17-12, the RCC-M 316L grade (S1)

## Still guessed

- everything inside the envelope: port positions and end type, bonnet arrangement, seat and passage routing
- whether the 140 mm is port-to-port or includes bosses
- **Plausible, not from evidence:** block body with 5 mm rounded edges (a contoured forged-style body is equally possible)
- **Plausible, not from evidence:** globe pattern: inlet at the -x end turning up through a 10 mm elbow into an 8 mm seat; outlet leaving the 24 mm bonnet chamber and falling to the +x port in an S-bend
- **Plausible, not from evidence:** 1/2 in socket-weld ends, four M8 bonnet stud holes and two mounting holes underneath

## Model and FT-1

- Bounding box 140.0 × 76.0 × 56.0 mm, volume 560.9 cm³ (4459.3 g in 316L (RCC-M Z2CND17-12) by handbook density; 1497.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.23x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.196 (up axis z, height 56.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.23 (up axis z, height 56.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.141 (up axis y, height 76.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 25 x 25 x 15 mm block around the seat (inlet elbow turning up into the 8 mm seat) on the D40 plate

## Printing it on FT-1

At 140 x 76 x 56 mm the body does not fit FT-1; whole, it prints at about 0.2x (D40), where the 10 mm passages become 2 mm and still clear of powder. A better test is a full-size block around the seat: the 10 mm elbow turning up into the 8 mm seat is the feature that replaces drilling. Build the passages with their axis near vertical, or accept that the horizontal 10 mm bores need a teardrop top or supports.
