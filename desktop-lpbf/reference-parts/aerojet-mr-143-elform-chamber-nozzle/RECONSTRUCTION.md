# Aerojet MR-143 (MPS-130 CubeSat, AF-M315E) iridium/rhenium chamber and nozzle by EL-Form (sized for 1 N, est.): reconstruction

Combustion chamber and nozzle of the MR-143, one of four small AF-M315E (HAN-based green monopropellant) thrusters on Aerojet's MPS-130 modular CubeSat propulsion system for 3U (4 kg) and 6U (10 kg) craft (S1). The iridium-lined rhenium shell, grown by EL-Form electrodeposition on a mandrel, takes the high flame temperature of AF-M315E; the catalyst bed sits in the chamber and the injector and valve attach upstream.

Catalog row `aerojet-mr-143-elform-chamber-nozzle` in [`../catalog.md`](../catalog.md). Process other (EL-Form molten-salt electrodeposition on a mandrel), material Ir/Re (iridium-lined rhenium). **Fidelity D**: no MR-143 dimension or thrust was found in readable sources; the chamber is sized from an assumed 1 N thrust and typical AF-M315E chamber pressure, and drawn as a plain catalyst chamber, conical throat and 15 deg nozzle.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aerojet-mr-143-elform-chamber-nozzle.step`](aerojet-mr-143-elform-chamber-nozzle.step), [`aerojet-mr-143-elform-chamber-nozzle.stl`](aerojet-mr-143-elform-chamber-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [New insights into EL-Form of iridium/rhenium chambers (as cited in the Edison answer)]() (conference paper (Plasma Processes / Aerojet), 2013) | copyrighted, cited only | MR-143 Ir/Re chamber-nozzle for the MPS-130 (four engines per system; 3U 4 kg and 6U 10 kg craft); MR-14X about a quarter of the volume of standard engines; component figure (not retrieved) |
| S2 | [AF-M315E Propulsion System Advances & Improvements](https://ntrs.nasa.gov/citations/20170001286) (Aerojet Rocketdyne (Masse et al.), 2016) | NTRS public release (cited only) | Aerojet's AF-M315E thrusters are 1 N (GR-1) and 20 N (GR-22) class; CubeSat AF-M315E module in work |
| S3 | [Green Propellant Infusion Mission Program Development and Technology Maturation](https://ntrs.nasa.gov/citations/20140016837) (Ball Aerospace / Aerojet Rocketdyne / NASA, 2014) | NTRS public release (cited only) | 1 N and 22 N AF-M315E thrusters; Ir/Re-class hot sections for the high flame temperature (context) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust assumed 1 N (Aerojet's CubeSat-scale AF-M315E class, S2); chamber pressure 1.4 MPa and Cf 1.75 assumed;
   At = F / (Cf Pc) gives a throat of about 0.72 mm.
2. Area ratio 50, 15 deg conical divergence, 45 deg convergence, a 6 mm catalyst chamber 14 mm long and a 0.4 mm
   Re wall are estimates for a 1 N monoprop of a quarter the usual volume (S1).
3. S1's component figure was not retrieved, so the outside is a plain shell plus a plausible attachment skirt.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 1 N | est.: 1 N class, as Aerojet's other CubeSat-scale AF-M315E thruster (GR-1, S2); the MR-143 thrust is not stated in what was read | +-50 % |
| `chamber_pressure` | 1.4 MPa | est.: typical AF-M315E monoprop chamber pressure (blow-down mid-range) | +-40 % |
| `thrust_coeff` | 1.75 - | est. | +-0.1 |
| `throat_dia` | 0.721 mm | derived: At = F/(Cf Pc) (estimate) | +-30 % |
| `area_ratio` | 50 - | est.: typical small monoprop nozzle | +-30 |
| `div_half_angle` | 15 deg | est.: conical nozzle | +-3 |
| `conv_half_angle` | 45 deg | est. | +-15 |
| `chamber_id` | 6 mm | est.: catalyst-bed bore about 8x the throat (quarter-volume MR-14X, S1) | +-2 |
| `chamber_len` | 14 mm | est.: catalyst bed length | +-5 |
| `wall` | 0.4 mm | est.: EL-Form rhenium wall with iridium liner | +-0.2 |
| `skirt_od` | 9 mm | plausible: weld/braze skirt to the injector and bed retainer | unknown |
| `skirt_len` | 3 mm | plausible | unknown |

## What the evidence pins down

- Ir/Re chamber-nozzle made by EL-Form for the MR-143 of Aerojet's MPS-130 AF-M315E CubeSat module, four engines per system (S1)
- throat about 0.72 mm for 1 N at 1.4 MPa (estimate)

## Still guessed

- thrust (1 N assumed), chamber pressure and area ratio
- catalyst-bed size
- wall thickness
- interfaces to the injector and valve
- **Plausible, not from evidence:** the attachment skirt
- **Plausible, not from evidence:** the cylindrical catalyst chamber and conical nozzle

## Model and FT-1

- Bounding box 9.0 × 9.0 × 27.8 mm, volume 0.3 cm³ (None g in Ir/Re (iridium-lined rhenium) by handbook density; 0.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis x, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.24 (up axis x, height 9.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.721 (up axis x, height 9.0 mm)
- Fine features: smallest channel/hole 0.721 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole part, full size, lying on its side on the D40 plate (28 mm long, 9 mm tall)

## Printing it on FT-1

The part is tiny: about 9 x 9 x 28 mm, so it fits the D40 bed full size lying on its side (or the T3
plate). The 0.72 mm throat and 0.4 mm wall are at FT-1's limits (0.4 mm wall near resolution; a sub-0.8 mm bore
is hard to clear of powder), which makes it a good resolution test. EL-Form Ir/Re is not a powder process; print
it in 316L or IN718 as a geometry stand-in.
