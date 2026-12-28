# Alloyed 300 N, 3 kg drone turbojet (static structure as one printable solid): reconstruction

A small turbojet for 2.5 m-class drones (MGI Engineering's SkyShark among the customers), made by the UK startup Alloyed with its own digital design and alloy work, 3D printing and CNC machining. The 300 N, 3 kg engine was designed and bench-tested in 2025, flight-tested from an airfield near Oxford and began deliveries in 2026, with a 1,100 N variant in testing (S1).

Catalog row `alloyed-300n-turbojet` in [`../catalog.md`](../catalog.md). Process LPBF (not stated; 3D printing plus CNC machining), material IN718. **Fidelity D**: only thrust (300 N), mass (3 kg), the engine's sections and the production route (3D printing plus CNC machining) are published (S1); the casing, vane rings and their sizes are a generic turbojet of that class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`alloyed-300n-turbojet.step`](alloyed-300n-turbojet.step), [`alloyed-300n-turbojet.stl`](alloyed-300n-turbojet.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [U.K. startup eyes faster design and production process for turbojet drone engines](https://aerospaceamerica.aiaa.org/u-k-startup-eyes-faster-design-production-process-for-turbojet-drone-engines/) (Aerospace America (AIAA), 2026-10-22) | copyrighted, cited only | 3 kg, 300 N engine with a compressor, combustion chamber and turbine, ramping to higher-rate production; 1,100 N variant in testing; digital modeling, 3D printing and CNC machining; proprietary aluminum, nickel, niobium and magnesium alloys; first engine fired within 10 weeks in early 2025; deliveries began 2026; flight tests from an airfield near Oxford; MGI Engineering's SkyShark drone (2.5 m) is a customer |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives thrust (300 N) and mass (3 kg) and names the compressor, combustion chamber and turbine, plus the route
   (3D printing and CNC machining); nothing is dimensioned.
2. The static structure of a generic 300 N single-spool centrifugal turbojet is drawn as one solid: a 132 mm casing
   350 mm long, 0.8 mm walls, intake struts and bearing hub, a diffuser vane ring, the shaft tunnel, an NGV ring and
   an exhaust cone, with the same layout as the AECC 160 kgf reconstruction (catalog row
   aecc-3d-printed-turbojet-drone) scaled to this class.
3. Mass check: the drawn static structure is 272 cm3, 2.2 kg in IN718, which would leave too little of the stated
   3 kg for the rotor, combustor and accessories; the real cold-section casing is probably aluminum (Alloyed works
   with aluminum alloys, S1) or thinner, so treat the walls as upper bounds.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 300 N | S1 (stated) |  |
| `mass` | 3 kg | S1 (stated): whole engine |  |
| `case_od` | 132 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value | +-15 % |
| `length` | 350 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value | +-20 % |
| `wall` | 0.8 mm | est.: thin printed casing wall consistent with a 3 kg engine (see method) | +-0.3 |
| `inlet_hub_d` | 36 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value; front bearing housing | +-25 % |
| `n_inlet_struts` | 4 - | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value |  |
| `diff_r_in` | 46 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value; diffuser vane ring inner radius (compressor tip about 42 mm) | +-20 % |
| `n_diff_vanes` | 19 - | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value |  |
| `vane_t` | 1 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value | +-0.3 |
| `tunnel_d` | 32 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value; shaft tunnel | +-25 % |
| `ngv_r_in` | 30 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value | +-20 % |
| `ngv_r_out` | 50 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value; turbine tip about 49 mm radius | +-20 % |
| `n_ngv` | 15 - | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value |  |
| `nozzle_exit_d` | 92 mm | est.: sized for a 300 N single-spool centrifugal turbojet (this class is typically about 130 mm across and 350 mm long); no published value | +-20 % |

## What the evidence pins down

- 300 N thrust and 3 kg mass (S1)
- compressor, combustion chamber and turbine; printed and CNC-machined parts (S1)

## Still guessed

- every dimension
- the combustor (not drawn) and the rotating parts (not drawn)
- alloys
- **Plausible, not from evidence:** the layout and every size: 132 mm x 350 mm casing with 0.8 mm walls, 4 intake struts, a 19-vane diffuser ring, a 15-vane NGV ring, exhaust cone on 4 struts
- **Plausible, not from evidence:** which parts are printed: S1 does not say; a one-piece casing with integral vane rings is drawn as the kind of part a printed small turbojet consolidates
- **Plausible, not from evidence:** IN718: Alloyed develops its own alloys (S1); the hot-section alloy is not named

## Model and FT-1

- Bounding box 350.0 × 137.8 × 137.9 mm, volume 272.4 cm³ (2230.9 g in IN718 by handbook density; 727.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.097x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0798 (up axis y, height 137.81 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.097 (up axis z, height 137.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0563 (up axis z, height 137.87 mm)
- Fine features: smallest wall 0.0776 mm at 0.097 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: an 11 mm ring slice through the diffuser vane ring (132 mm across) does not fit the 108 mm T3 plate; print a 60-degree sector of it, or the NGV ring (about 104 mm across) as a ring slice

## Printing it on FT-1

At about 138 x 138 x 350 mm the structure is larger than FT-1's beds. The NGV ring (about 104 mm across, 14 mm deep)
nearly fits the T3 plate as an 11 mm slice; a 60-degree sector of the diffuser ring fits easily. Both test 1.0 to
1.5 mm vanes and 0.8 mm walls at full size.
