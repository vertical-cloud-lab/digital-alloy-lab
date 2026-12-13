# Safran Arrius 2E hydro-mechanical unit (HMU), additively manufactured housing (plausible topology): reconstruction

The fuel control of the Arrius 2E turboshaft (Airbus H140): the hydro-mechanical unit pumps fuel from the aircraft system and meters it to the injectors on the FADEC's command, with shutoff and overspeed functions. Safran makes its housing by additive manufacturing, almost 2 kg lighter than the milled unit, with shapes only AM allows that improve rigidity and the pump's suction capacity (S1).

Catalog row `safran-arrius-2e-additive-hmu` in [`../catalog.md`](../catalog.md). Process metal AM (process not named; LPBF assumed), material AlSi10Mg. **Fidelity D**: the OEM page states only that the HMU is additively manufactured, almost 2 kg lighter than the milled unit, stiffer and better at suction (S1); the housing layout, sizes and alloy are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-arrius-2e-additive-hmu.step`](safran-arrius-2e-additive-hmu.step), [`safran-arrius-2e-additive-hmu.stl`](safran-arrius-2e-additive-hmu.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Arrius 2E helicopter engine HMU in additive manufacturing](https://www.safran-group.com/products-services/hmu-arrius-2e.md) (Safran, c. 2025) | copyrighted, cited only | the Arrius 2E (Airbus H140) has an additively manufactured HMU, almost 2 kg lighter than the milled unit with the same functionality; AM-only shapes improve rigidity and suction capacity |
| S2 | [Safran obtains certification for LEAP engine lubrication unit made using additive manufacturing](https://www.safran-group.com/pressroom/safran-obtains-certification-leapr-engine-lubrication-unit-made-using-additive-manufacturing-2019-06-17.md) (Safran, 2019-06-17) | copyrighted, cited only | context only: Safran's certified AM fluid-equipment housings are aluminum (LEAP lubrication unit casing); the HMU's alloy is not stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function (an HMU with the same function as the milled unit), the 2 kg saving and the reasons
   (rigidity, suction). No figure or dimension is public.
2. The model is a plausible HMU housing for a small turboshaft: a 110 mm accessory-gearbox flange, a two-gear pump
   cavity, a smooth 14 mm suction passage from the inlet port, a metering-valve bore under an actuator pad, a
   shutoff-valve bore leading to the outlet port, discharge and bypass passages, and conformal 4 mm walls around
   every passage (the shape AM allows in place of a milled block).
3. Every size is an estimate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass_saving` | 2 kg | S1 (stated): 'almost 2 kg' lighter than the milled unit |  |
| `flange_d` | 110 mm | est.: plausible for a small-turboshaft HMU housing; no published value; accessory-gearbox mounting flange | +-30 % |
| `flange_t` | 8 mm | est.: plausible for a small-turboshaft HMU housing; no published value | +-3 |
| `flange_bolt` | 6.6 mm | est.: M6 clearance, 6 bolts | +-1 |
| `pump_gear_d` | 34 mm | est.: plausible for a small-turboshaft HMU housing; no published value; gear-pump bores (two meshing gears) | +-30 % |
| `pump_depth` | 28 mm | est.: plausible for a small-turboshaft HMU housing; no published value | +-30 % |
| `wall` | 4 mm | est.: plausible for a small-turboshaft HMU housing; no published value; conformal wall around passages | +-1.5 |
| `suction_d` | 14 mm | est.: plausible for a small-turboshaft HMU housing; no published value; smooth suction passage (S1: AM improves suction capacity) | +-30 % |
| `disch_d` | 8 mm | est.: plausible for a small-turboshaft HMU housing; no published value; discharge and bypass passages | +-30 % |
| `mv_bore` | 16 mm | est.: plausible for a small-turboshaft HMU housing; no published value; metering-valve bore | +-30 % |
| `mv_len` | 90 mm | est.: plausible for a small-turboshaft HMU housing; no published value | +-30 % |
| `sov_bore` | 14 mm | est.: plausible for a small-turboshaft HMU housing; no published value; shutoff / pressurizing valve bore | +-30 % |
| `port_bore` | 14 mm | est.: plausible for a small-turboshaft HMU housing; no published value; inlet and outlet fitting ports | +-30 % |
| `motor_pad` | 50 mm | est.: plausible for a small-turboshaft HMU housing; no published value; metering-valve actuator (stepper or torque motor) pad | +-30 % |

## What the evidence pins down

- the HMU is additively manufactured, almost 2 kg lighter than the milled unit, with the same function; its AM-only shapes improve rigidity and suction (S1)

## Still guessed

- every dimension and passage
- whether the pump is inside the HMU
- alloy and process
- **Plausible, not from evidence:** the whole housing: a 110 mm gearbox flange, a two-gear pump cavity, a smooth 14 mm suction passage, a 16 mm metering-valve bore under an actuator pad, a shutoff-valve bore with the outlet port, discharge and bypass passages, two stiffening struts
- **Plausible, not from evidence:** AlSi10Mg: Safran's certified AM fluid-equipment casings are aluminum (S2); the HMU alloy is not stated

## Model and FT-1

- Bounding box 204.3 × 119.0 × 86.0 mm, volume 233.9 cm³ (624.6 g in AlSi10Mg by handbook density; 624.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.16x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.128 (up axis z, height 86.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.16 (up axis z, height 86.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.096 (up axis y, height 118.99 mm)
- Fine features: none flagged
- Full-size section that fits: the inlet port with the first 40 mm of the 14 mm suction passage and its 4 mm wall, full size, lying along the passage (about 40 x 30 x 22 mm) on the D40 plate

## Printing it on FT-1

The housing (about 210 x 120 x 90 mm) is far beyond FT-1. A full-size coupon of the suction passage (14 mm bore, 4 mm
conformal wall, about 22 mm tall lying down) fits the D40 plate and tests a self-supporting round channel in
AlSi10Mg; print the passage with its axis horizontal and a teardrop top if the 14 mm round sags.
