# Coupled heat, gas-flow and stress model of FT-1's chamber (issue 424)

Every number and figure here is **SIMULATED** (2026-12-12). None has been measured on FT-1.

This folder couples FT-1T3's gas, bed, optics and box walls two ways. It follows the model autonomous-cnt-growth
built for its reaction cell (PR 70, Ping J, `simulation/coupled-cht/`): OpenFOAM for the gas, CalculiX for the
solids, and preCICE between them, with a scripted fixed-point exchange where preCICE isn't needed. For each question
it says whether the coupling changes the answer.

It builds on these one-way models:
- the gas CFD (`../cfd/`, `../../../pareto/gas-cfd/`);
- the bed's thermal FE (`../fea/ft_thermal.py`, `../out/fea/thermal_t3.md`);
- the optics (`../../process/out/ft1t3-optics.md`);
- the 300 W process sets (`../../../pareto/process/out/thermal_300w.md`);
- the structure FE (`../fea/ft_struct.py`).

## The answer table

300 W, AlSi10Mg, absorptivity A 0.45 unless named, REF nozzle at 86 L/min, plate 200 °C. **One-way:** each model
takes fixed values from the others. **Two-way:** they exchange temperatures and heat fluxes until both sides agree:
- preCICE, for the gas and the 3D bed;
- scripted fixed-point loops, for the column, the box walls and the window.

"As designed" means the box fan on and ftctl's dwell. "Bound" leaves both out.

| Question | One-way | Two-way | Limit | Verdict |
|---|---|---|---|---|
| **Q1. Plate's rise over a build** (no dwell) | +29.6 K: 229.6 °C. At A 0.6: +61.1 K. 3D steady substrate 225.7 °C | +29.2 K; +59.1 K at A 0.6. preCICE 3D substrate 224.6 °C (−1.1 K) | ftctl's 225 °C plate fault; the CN708's 240 °C | **Over the fault from A 0.45 without a dwell.** ftctl's +5 K dwell is needed (8.1–8.3 h builds at A 0.45, 10.3–10.5 h at A 0.6). Two-way moves it by 2 K at most: **one-way is enough** |
| **Q1. Growth per layer** | Worst layer 5.0 µm (7.2 at A 0.6). Over the build: 35 µm (73), 7 µm with the dwell | 4.9 µm (7.2) | 3 µm, a tenth of the 30 µm layer; the recoater's 40–60 µm gap | **The first 5–7 layers come out 3–7 µm thin, all inside the gap.** Two-way changes it under 0.1 µm. Only the nozzle choice moves it: the OPT nozzle at 100 L/min adds 0.4 µm and about an hour of dwell |
| **Q2. Absorbed power, window and slide temperature** (2 % soot on the slide) | Absorbed: window 0.11 W, slide 5.2 W (0.10 W clean). Window center 68.4 °C, ring 41.0 °C, slide 152 °C | As designed (the dwell halves the slide's 5.2 W to 2.6 W): 50.4 / 39.2 / 102.5 °C. Bound: 77.1 / 57.9 / 158.5 °C | ftctl's ring warning 55 °C, fault 65 °C | **Under the warning as designed.** But soot moves the ring only 1.6–3.2 K: add an IR thermometer on the slide, or trip on the coaxial photodiode |
| **Q2. Stress** | ≤ 1.23 MPa | ≤ 1.07 MPa; 1.62 MPa over a chilled ring | Fused silica 6.9 MPa | **A quarter of the limit at worst** |
| **Q2. Focus shift** (thermal lens, layer mean) | ≤ 0.066 mm | 0.033 mm as designed; 0.074 mm worst | 3.88 mm Rayleigh range | **2 % of it.** Only a beam parked on the axis reaches 2.1 mm |
| **Q2. With and without the argon purge** | Slide purge: sooted slide 152 → 126 °C | Bound: slide purge 158.5 → 129.8 °C, ring 1–2 K. Cross-flow cut to 5 L/min while scanning: slide +2–5 K, ring +0.5 K | – | **A slide purge cools the sooted slide by about 30 K; the cross-flow barely reaches the window.** Neither is needed for a limit |
| **Q3. Buoyancy and removal** | Ri ≈ 0.03. Fume caught 96–98 %, spatter back 6–8 % (four meshes). Hot bed vs isothermal: sheet speed +8 %, spatter about 1 point | Box walls coupled: plate heat 16.93 W and peak shear 0.119 Pa, both unchanged | – | **Buoyancy changes nothing. One-way is enough.** OPT at 100 L/min (600 k cells): fume 99.6 %, spatter 5.4 % |
| **Q3. Gas shear on the powder** | Mean 0.056 Pa; 99th percentile 0.116 Pa; peak 0.121 Pa (four meshes to 1.18 M cells, ±0.3 %) | 0.0564 / 0.119 Pa (x-coarse, box walls coupled) | Pick-up band for 63 µm AlSi10Mg: 0.0525–0.1179 Pa (center 0.079 Pa); Shen 2020's 3.5 m/s | **Settled on the gas side: no general lifting at 86 L/min.** Under 1 % of the plate passes the band's top, by 2–3 %; at Provo's 85.6 kPa none does (peak 0.111 Pa). The powder's cohesion is what's open: a 10-minute blow test settles it |
| **Q4. Viton** (window gasket, gland O-rings) | Ring 38–41 °C | As designed: ring 38–47 °C, gland 41–50 °C. Bound: ring 55–58 °C | 200 °C | **Over 150 K of margin** |
| **Q4. Camera port in the lid** (the viewport) | Lid 53–67 °C bare | As designed: 35–49 °C bare, 32–43 °C painted. Bound: 53–68 °C | Pi HQ camera 50 °C | **1.2 K of margin at A 0.3, bare.** Paint the lid's outside, or stand the camera off it |
| **Q4. Chamber walls and door gasket** | 44–67 °C | As designed: 31–49 °C | Silicone sponge, about 200 °C | **Large margin** |
| **Q4. Box air at ftctl's probe** | 35–37 °C | As designed: 37–41 °C (A 0.6–0.3). Bound (no fan): 45–49 °C. 5 L/min dwell hold: 35–37 °C (fan), 52 °C (no fan) | ftctl's hold 45 °C, fault 50 °C; Zaber stages 50 °C | **Two-way changes this answer when the fan is off:** the walls then heat the gas, to the hold. **The box fan is required** |
| **Q4. Frame drift at the spot** | Room +5 K: 37 µm on the bed, 77 µm of focus. Lid plume: 15–36 µm. Lopsided room: 66 µm | The frame takes the coupled lid temperatures; nothing feeds back | The 76 µm spot and 0.10 mm hatch | **Half a spot for 5 K of room drift.** Hold the room to ±2 K over a build, or re-reference mid-build |
| **Q4. Chilled water (issue 411)** | Head: 9–22 µm on the loop; 18–45 µm on a radiator chiller; out of SCANLAB's range on air. Frame: 5 µm from the head's own heat | – | Spot and hatch, as above | **The loop halves the head's drift.** It barely moves the frame |

**Where two-way coupling changes the answer:**
1. **The nozzle choice (Q1).** Each nozzle cools the plate differently, which a single film coefficient misses.
2. **The box air with the fan off (Q4).** The walls heat the gas, taking ftctl's probe to its 45 °C hold.
3. **The window ring (Q2), through the lid.** As designed the two-way lid runs 40 °C, as the one-way model assumed.
   Without the fan it runs 61 °C, and takes the ring to ftctl's 55 °C warning.

**Everywhere else, two-way moves the answer by 2 K or less, and one-way is enough.** That covers the plate's rise, the
growth, the shear, the removal and the stress.

## How the pieces are coupled

| Piece | Tool | One-way | Two-way |
|---|---|---|---|
| Gas in the half chamber | OpenFOAM v2406 `buoyantSimpleFoam`: argon by Sutherland's law, k-ω SST, gravity on; the DAL Pareto study's T3 mesh, 86.5 k to 1.18 M cells ([`cht/gas_case.py`](cht/gas_case.py)) | The DAL isothermal study (`simpleFoam`, constant density) | The bed hot at its coupled temperature; the box walls at the temperatures the scattered light gives them |
| Bed (plate stack, well block, bars, powder) | CalculiX 2.21 (`ccx_preCICE` 2.20 when coupled), 3D C3D8 heat transfer, about 29 k elements; plus a two-node transient column model of the same bed under ftctl's PI control ([`q1_bed/`](q1_bed/)) | The thermal FE's flat-plate correlation for the gas (17.9 W/m²K, 45 °C jet) | **preCICE 3.5.0**: the CalculiX bed and the OpenFOAM gas swap the sink temperature and the film coefficient every coupling window (Robin-Robin, serial-explicit; [`precice/`](precice/)). The column model uses the CFD's heat-transfer law, iterated with the box gas |
| Window and cover slide | CalculiX CAX8 axisymmetric disks, the pocket between them, the beam's layer-mean absorption, the lens from dn/dT and bulge ([`q2_window/window.py`](q2_window/window.py)) | Box gas 35 °C, lid 40 °C, bed 200 °C | The gas under the slide from the heated CFD; the lid and walls from Q4's exchange; the bed at its coupled temperature |
| Box walls and lid | Monte Carlo first bounce of the bed's reflected light, an integrating-cavity balance, outside natural convection and radiation ([`q4_structure/box.py`](q4_structure/box.py)) | Fixed gas side | Fixed-point exchange with the CFD: the walls' temperatures go into the gas case, and the gas's near-wall temperatures and film coefficients come back. Two passes ([`q4_structure/box_cfd.py`](q4_structure/box_cfd.py)) |
| Scan head and gantry | Lumped head on chilled water, against SCANLAB's drift specs ([`sweep/rs.py`](sweep/rs.py) `head`); gantry thermal FE ([`q4_structure/frame_drift.py`](q4_structure/frame_drift.py)) | | |

**Why both preCICE and the scripted exchange.** The preCICE toolchain was built and validated on the runner
([`precice/INSTALL.md`](precice/INSTALL.md)), so the bed couples through it the way the CNT model's reactor does. The
box walls change by about 1 K between passes, and the window sits in a pocket the gas barely reaches. For those, a
scripted fixed-point exchange converges in two passes, and a time-step coupling would add cost and nothing else.

## Q1. The bed and plate over a build at 300 W

**What was modeled.** AlSi10Mg at the 300 W set: 8,329 J a layer, 39.5 s layers with no dwell, and 5.6 s of recoat.
The 86 L/min cross-flow runs while recoating and scanning; ftctl drops it to the 5 L/min hold in dwells.

**"Growth"** is how far the bed's top rises against the recoater between two recoats. The powder layer after it is
that much thinner than 30 µm.

**The models:**
- [`q1_bed/column.py`](q1_bed/column.py): the plate stack and the well block as two nodes, with the thermal FE's T3 heat
  capacities and conductances. The heaters run under ftctl's PI gains. The rod is a transient fin, and the bars grow
  30 µm a layer.
- [`q1_bed/bed_ccx.py`](q1_bed/bed_ccx.py): the same bed as a 3D CalculiX model, calibrated so the held set point
  draws the FE's 31.3 W (plate) and 77.2 W (block).

### One-way (the gas as the thermal FE's correlation)

| Case (AlSi10Mg) | Plate rise | Block | Growth over the build | Worst layer (layer 1) | Layers > 3 µm | Plate-to-bore closing (of 200 µm) | Build |
|---|---:|---:|---:|---:|---:|---:|---:|
| A 0.3, no dwell | +15.3 K | 200.8 °C | 18 µm | 2.9 µm | 0 | 40 µm | 4.0 h |
| A 0.45, no dwell | +29.6 K | 201.5 °C | 35 µm | 5.0 µm | 5 | 78 µm | 4.0 h |
| A 0.6, no dwell | +61.1 K | 218.7 °C (heater off) | 73 µm | 7.2 µm | 7 | 112 µm | 4.0 h |
| A 0.45, ftctl's +5 K dwell | +5.0 K | 200.5 °C | 7 µm | 4.5 µm | 1 | 13 µm | 8.3 h |
| A 0.6, ftctl's +5 K dwell | +5.0 K | 200.5 °C | 7 µm | 5.2 µm | 1 | 14 µm | 10.5 h |
| A 0.6, block 20 K under | +61.1 K | 218.7 °C | 73 µm | 4.2 µm | 4 | 112 µm | 4.0 h |
| 316L, A 0.6, no dwell | +79.6 K | 233.8 °C | 95 µm | 11.6 µm | 7 | 121 µm | 5.9 h |

- **Growth per kelvin.** The plate stack grows 0.66 µm/K (22 mm of 6061 plus the rod's 8 mm in its socket). The rod
  adds about 0.6 µm/K more as its top warms, and the bars add up to 0.23 µm/K once 11 mm is built.
- **The planned interlayer time can't hold the plate.** With no dwell the plate passes ftctl's 225 °C plate/block
  fault at A 0.45 (229.6 °C). At A 0.6 it also passes the CN708's 240 °C latching limit (261 °C). So ftctl's dwell is
  not optional at 300 W: it holds the plate to +5 K and stretches a 4.0 h build to 8.3–10.5 h.
- **The first layers take the growth.** The plate's time constant is 3 to 5 layers, so the first layer's powder is 4.5
  to 7 µm thin (11.6 µm for 316L), and the next six layers are 3 to 6 µm thin.
  - After 10 to 15 layers, each layer grows under 1 µm.
  - That is well inside the recoater's 40–60 µm gap (the DEM's), but the first few layers of a part are under-filled
    by up to a quarter.
  - The dwell holds the total to 7 µm but doesn't stop the first layer's rise, which comes before the plate is over
    the band. Preheating the plate by the expected rise would, as would a few laser-off dwells in the first layers.
- **These match the thermal FE's 300 W rows to a few kelvin:** +18.9 / +62.6 K at A 0.3 / 0.6 with no dwell, against
  +15.3 / +61.1 K here.
- **The 3D CalculiX bed agrees with the column at steady state.** With the layer-mean laser on a bed built to 5.5 mm
  (`out/q1/bed3d_oneway.json`), the substrate settles at 213.4, 225.7 and 254.3 °C for A 0.3, 0.45 and 0.6. At A 0.6
  the block's heater turns off and the block thermocouple reads 217.5 °C. The column's rises are about 10 % higher
  because they are transient peaks.

### Two-way

**1. The column model with the CFD's heat-transfer law** ([`q1_bed/twoway.py`](q1_bed/twoway.py)).
- Over the plate, the heated CFD gives 16.9 W at 200 °C and 22.3 W at 255 °C. That is h = 17.2 W/m²K, referenced to
  27.8 °C. The FE's correlation is 17.9 W/m²K against a 45 °C jet.
- The table compares one-way and two-way (`out/q1/twoway_column.json`).

| Case | Plate rise | Growth over the build | Worst layer | Build |
|---|---:|---:|---:|---:|
| A 0.3, no dwell | +15.3 → +14.9 K | 18.1 → 17.6 µm | 2.86 → 2.79 µm | 4.0 h |
| A 0.45, no dwell | +29.6 → +29.2 K | 35.1 → 34.6 µm | 5.00 → 4.92 µm | 4.0 h |
| A 0.6, no dwell | +61.1 → +59.1 K | 73.0 → 70.6 µm | 7.23 → 7.15 µm | 4.0 h |
| A 0.45, +5 K dwell | +5.0 K | 6.9 µm | 4.53 → 4.50 µm | 8.31 → 8.14 h |
| A 0.6, +5 K dwell | +5.0 K | 7.4 µm | 5.17 → 5.14 µm | 10.51 → 10.31 h |

- **The box running 10 K warmer** (two-way Q4 gives +5 K without the box fan, +1–3 K as designed) adds about 1 µm to the worst layer: 5.0 → 6.0 µm at A 0.45
  and 7.2 → 8.2 µm at A 0.6. The plate holds in the dwell, but the block runs warmer and grows more.
- **The nozzle couples to the bed.** The OPT slot (128 × 5 mm at 100 L/min, the Pareto pick in Q3) cools the plate
  less: h = 10.8 W/m²K against 17.2, because its jet's core rides higher. The column with that h:

| Case | REF 86 L/min (two-way) | OPT 100 L/min (two-way) |
|---|---:|---:|
| A 0.45, no dwell: plate rise / worst layer | +29.2 K / 4.92 µm | +32.1 K / 5.37 µm |
| A 0.6, no dwell: plate rise / worst layer | +59.1 K / 7.15 µm | +76.5 K / 7.62 µm |
| A 0.45, +5 K dwell: build | 8.1 h | 9.2 h |
| A 0.6, +5 K dwell: build | 10.3 h | 11.6 h |

  So the Pareto pick's lower shear and better fume capture cost about an hour more of dwell per build. Under the
  dwell, the worst layer moves by 0.1–0.2 µm.

**2. preCICE, the CalculiX bed against the OpenFOAM gas, every coupling window** ([`precice/`](precice/README.md)).

- **The setup.** The 3D CalculiX bed (`bed_ccx.write_precice_solid`, a half model on the symmetry plane) is coupled to
  the xcoarse heated gas case through preCICE 3.5.0, using the OpenFOAM adapter 1.4.0 and `ccx_preCICE` 2.20.
  - Each side sends the other a sink temperature and a film coefficient (Robin-Robin) on the bed's top, every coupling
    window. A window is 5 SIMPLE iterations of the gas and one pseudo-transient CalculiX increment.
  - The run is 200 windows, serial-explicit.
- **Every case reached a steady coupled state.** Over the last 50 windows, the interface heat changed by under
  0.01 W and both probes by under 0.05 K.

| Case | Heat from the bed into the gas (fluid / solid side) | Substrate top center: one-way → two-way | Block thermocouple: one-way → two-way | Outlet (mass-weighted) | Wall time |
|---|---:|---:|---:|---:|---:|
| Idle at the set point | 24.3 / 24.5 W (one-way 24.5 W) | 200.0 → 199.5 °C | 200.0 → 200.0 °C | 53.0 °C | 13 min |
| A 0.45, layer mean | 26.4 / 27.0 W (one-way 26.8 W) | 225.7 → 224.6 °C | 200.0 → 199.7 °C | 54.5 °C | 14 min |
| A 0.6, layer mean | 29.9 / 30.6 W (one-way 30.6 W) | 254.3 → 253.2 °C | 217.5 → 217.5 °C | 57.0 °C | 14 min |

- **Two-way coupling through preCICE moves the substrate by 0.5–1.2 K**, the same direction and size as the
  column model's two-way change.
- The two sides' heat differs by 1–2.5 % because the nearest-neighbor mapping between the 612 gas faces and the 504
  solid faces is not conservative.
- **Why Robin-Robin and explicit** ([`precice/README.md`](precice/README.md)):
  - With the solid reading temperature, the aluminum bed's conductance (10³–10⁴ W/m²K) dwarfs the gas's (about 20),
    and the exchange diverges.
  - With the solid reading heat flux, the adapter would overwrite the laser's face load on the same faces.
  - The question is a steady, layer-averaged state, so explicit coupling suffices once the windows stop changing.
- **Implicit coupling gives the same answer** (A 0.6; [`precice/out/A0.6_implicit/`](precice/out/A0.6_implicit/result.json)).
  - The run used serial-implicit with IQN-ILS, the CNT model's scheme, restarted from the explicit state for 150
    windows. The OpenFOAM adapter accepts its checkpointing with steady `buoyantSimpleFoam`.
  - Every window converged within the 8-iteration cap: 6, 4, then 3, then 1 iteration a window. That is 1.28 times
    explicit's coupling iterations.
  - It ends at 253.14 / 217.48 °C (substrate / block), against explicit's 253.15 / 217.49 °C, with the same heat into
    the gas to 0.01 W.
  - Explicit is enough here.

**Verdict.**
- **For the nozzle as drawn, two-way coupling moves the plate's rise by at most 2 K and the worst layer by under
  0.1 µm, so one-way is enough for Q1.** The gas carries 21–27 W of the 63–126 W the laser leaves in the bed. A 4 %
  change in that 20 % share is lost in the uncertainty of the absorptivity, which moves the answer by a factor of two.
- **Where two-way does change Q1 is the nozzle choice.** The FE's single correlation can't see that a different
  nozzle cools the plate differently. The OPT nozzle adds 3–17 K of rise without a dwell, and about an hour of dwell
  per build.
- **What matters is the absorptivity, the power and the interlayer time.** The response surface (below) shows how
  much power or delay it takes to bring the worst layer under 3 µm (a tenth of the layer).

## Q2. The laser window and the optics

**The model** ([`q2_window/window.py`](q2_window/window.py)). Two CalculiX axisymmetric disks (CAX8):
- the Ø100 × 5 mm fused-silica window, with its seat;
- the Ø101.6 × 1 mm cover slide under it, with its seat;
- the 18 mm pocket between them (conduction and radiation), and the bed's radiation from below.

**The beam** is the 300 W layer mean: the hatch sweeps a 21–24 mm disk for 33.9 s of the 39.5 s layer. A parked
beam on the axis is the bound.

**The thermal lens** is the intensity-weighted parabola of dn/dT ∫ΔT dz plus the bulge. The focus shift is that lens
power times F² (F = 254.4 mm). Fused silica's design tensile limit is 6.9 MPa (1,000 psi).

**Absorbed power** (`out/q2/window.json`; the 300 W layer mean, with the beam on for 86 % of the planned layer, or
43 % with ftctl's dwell at A 0.45):

| Window and slide | Window | Slide |
|---|---:|---:|
| Clean (200 ppm a face) | 0.11 W (0.05 W as designed) | 0.10 W (0.05 W) |
| Bound on the coatings, 0.1 % a face | 0.52 W | 0.52 W |
| Slide sooted 1 % / 2 % | 0.11 W | 2.6 / 5.2 W (1.3 / 2.6 W as designed) |
| Beam parked on the axis, clean (300 W continuous) | 0.12 W | 0.12 W |

The bed's reflected light that crosses the window (11.7–22.4 W, Q4) is not in these loads. Through a clean slide it
would add under 0.01 W; through a 2 %-sooted one, 0.2–0.4 W, under a tenth of the beam's 5.2 W.

**The f-theta is outside the heated zone.** It sits above the window in the scan head's own housing on chilled water
(Q4). The window takes 11.7–22.4 W of the bed's reflected light and passes most of it up the beam tube (Q4), so that
light, not conduction, is what reaches the optics.

### One-way (box gas 35 °C, h 4 W/m²K under the slide, lid 40 °C, bed 200 °C)

| Case (300 W, layer mean) | Window max / seat | Window stress | Window focus shift | Slide max / seat | Slide stress | Slide focus shift |
|---|---:|---:|---:|---:|---:|---:|
| Clean (200 ppm a face) | 38.5 / 37.9 °C | 0.02 MPa | 0.002 mm | 44.3 / 40.1 °C | 0.06 MPa | 0.001 mm |
| Bound, 0.1 % a face | 46.6 / 38.7 °C | 0.08 MPa | 0.019 mm | 57.6 / 40.3 °C | 0.21 MPa | 0.003 mm |
| Slide sooted, 1 % | 52.0 / 39.5 °C | 0.13 MPa | 0.026 mm | 104.5 / 40.6 °C | 0.70 MPa | 0.010 mm |
| Slide sooted, 2 % | 68.4 / 41.0 °C | 0.31 MPa | 0.052 mm | 152.2 / 41.0 °C | 1.23 MPa | 0.014 mm |
| Parked on the axis, bound (steady) | 51.3 / 37.9 °C | 0.04 MPa | 2.09 mm | 82.0 / 40.1 °C | 0.07 MPa | 2.03 mm |

### Two-way

The gas under the slide comes from the heated CFD (43.5 °C, against 37 °C one-way). The lid and walls come from Q4's
walls↔gas exchange: as designed (box fan, ftctl's dwell), the lid runs 39.8 °C at A 0.45; in the bound (no fan,
planned duty), 61 °C, with the walls at 50 °C and the bed at its coupled 229 °C. "Purge" is the slide
purge FT-1 can add (25 °C argon across the slide, h 12 W/m²K). "Cross-flow off" is ftctl's 5 L/min hold in a dwell.

| Gas side and lid | Clean: window center / ring | Clean: slide | 2 % soot: window center / ring | 2 % soot: slide | Worst stress (window, slide) | Focus shift, 2 % soot |
|---|---:|---:|---:|---:|---:|---:|
| One-way: box gas 35 °C, lid 40 °C, bed 200 °C | 38.5 / 37.9 °C | 44.3 °C | 68.4 / 41.0 °C | 152.2 °C | 0.31, 1.23 MPa | 0.066 mm |
| One-way with the slide purge | 38.2 / 37.4 °C | 39.7 °C | 57.9 / 39.7 °C | 125.5 °C | 0.18, 0.95 MPa | 0.049 mm |
| **Two-way, as designed: box fan on, ftctl's dwell, A 0.45** (lid 39.8 °C, gas under the slide 39.4 °C, bed 205 °C, light × 0.50) | 38.2 / 37.6 °C | 41.6 °C | 50.4 / 39.2 °C | 102.5 °C | 0.12, 0.67 MPa | 0.033 mm |
| **Two-way, as designed, A 0.3** (lid 48.8 °C, gas 41.2 °C, light × 0.70) | 46.0 / 44.9 °C | 48.6 °C | 61.2 / 47.1 °C | 126.5 °C | 0.14, 0.83 MPa | 0.044 mm |
| Two-way bound: planned duty, no fan, bare lid (lid 61 °C, gas 43.5 °C, bed 229 °C) | 56.7 / 54.9 °C | 60.6 °C | 77.1 / 57.9 °C | 158.5 °C | 0.20, 1.07 MPa | 0.059 mm |
| Bound, lid painted outside (lid 50 °C) | 47.3 / 46.1 °C | 50.6 °C | 72.9 / 49.2 °C | 155.9 °C | 0.24, 1.13 MPa | 0.063 mm |
| Bound, window ring on the 22 °C chilled-water loop (ring seat 25 °C) | 33.6 / 26.5 °C | 48.9 °C | 65.9 / 29.7 °C | 154.9 °C | 0.49, 1.62 MPa | 0.074 mm |
| Bound, with a slide purge (25 °C argon across the slide, h 12 W/m²K) | 56.1 / 54.0 °C | 60.1 °C | 65.2 / 56.2 °C | 129.8 °C | 0.13, 0.93 MPa | 0.042 mm |
| Bound, cross-flow down to 5 L/min while scanning (a fault; gas under the slide 60.6 °C) | 57.1 / 55.4 °C | 63.0 °C | 79.7 / 58.4 °C | 163.2 °C | 0.22, 1.10 MPa | 0.060 mm |

"Ring" is the window's seat, where ftctl's window thermocouple sits. Stress is the maximum principal stress over both load cases.

**Verdict.**
- **Stress is never a concern.** The worst layer-mean case is 1.6 MPa in a sooted slide over a chilled ring, a
  quarter of the 6.9 MPa limit.
- **The layer-mean lens is small:** at most 0.074 mm, 2 % of the 3.88 mm Rayleigh range.
  - The lens that matters is the transient one within a hatch: 0.74–1.48 mm with a sooted slide at 300 W
    (`../../process/out/ft1t3-optics.md`).
  - It builds in seconds, before the gas can carry much heat away, so the gas coupling only touches the slow part.
  - A parked beam is the bound: 2.09 mm whatever the gas does.
- **Two-way coupling changes the window's temperature through the lid, and the operating point decides by how much.**
  The scattered light heats the lid, and the window ring follows the lid.
  - As designed (box fan on, ftctl's dwell), the lid runs 40–49 °C at A 0.45–0.3, and the ring 38–45 °C: under ftctl's
    55 °C warning, as one-way said.
  - Without the fan, at the planned duty, the lid reaches 61 °C and the ring 55 °C with a clean slide: at the
    warning, from the lid alone.
- **ftctl's window thermocouple can't see soot.** Going from a clean slide to 2 % soot heats the slide by 60–110 K and
  the window's center by 12–32 K, but the ring by only 1.6–3.2 K.
  - The ring tracks the lid instead. The lid moves the ring by 17 K between the design operating point and the bound, so
    the 55 °C warning flags lid heat, not fouling.
  - Fused silica is opaque at 8–14 µm, so an IR thermometer aimed at the slide's center would read its face directly:
    40 °C clean, 100–160 °C sooted.
  - The coaxial photodiode's transmitted power catches the same fouling, so either would work, where the ring cannot.
- **The argon purge.** A slide purge (25 °C argon across the slide) takes a 2 %-sooted slide from 152–159 to
  126–130 °C and the window's center down by 10–12 K. The ring changes by only 1–2 K. The cross-flow itself barely
  reaches the slide: dropping it to 5 L/min while scanning raises the slide by 2–5 K.
- **The chilled-water loop (issue 411) on the window ring** holds the ring at 27–30 °C whatever the lid does. It does
  little for the sooted slide (155 °C), and it would blind the ring thermocouple further.
- **The seats stay far below the FKM gasket's 200 °C** in every case (26–58 °C).

## Q3. The gas over a hot bed

**The model** ([`q3_gas/runs.py`](q3_gas/runs.py), [`cht/gas_case.py`](cht/gas_case.py)). The DAL Pareto study's
T3 half chamber (`../../../pareto/gas-cfd/`) runs as a `buoyantSimpleFoam` case:
- the bed (the well block's top, 136 × 91 mm) is hot;
- the deck is at 40 °C, and the nozzle and collector at the thermal FE's 46 and 79 °C;
- gravity is on;
- argon follows Sutherland's law, with k-ω SST.

The spatter and fume numbers come from the Pareto study's tracker (`gpost.py`: 2 alloys × 5 sizes × 1,800 particles
a size).

**The cases:**

| Case (REF nozzle, 86 L/min unless noted) | Sheet 3 mm up | Share ≥ 2.5 m/s | Fume caught | AlSi10Mg spatter back on the plate and part | Plate: heat to gas / h / shear mean, max | Gas under the slide / box mean / outlet |
|---|---:|---:|---:|---:|---:|---:|
| Isothermal (no heat), xcoarse | 2.45 m/s | 66 % | 96.0 % | 6.2 % | – | – |
| Bed 200 °C, gravity on, xcoarse | 2.64 m/s | 74 % | 95.8 % | 7.6 % | 16.9 W / 18.1 / 0.057, 0.119 Pa | 37.0 / 45.2 / 63.8 °C |
| Bed 200 °C, gravity off, xcoarse | 2.63 m/s | 73 % | 94.8 % | 7.7 % | 16.9 W / 18.1 / 0.056, 0.119 Pa | 37.2 / 45.6 / 62.4 °C |
| Bed 255 °C (A 0.6's plateau), xcoarse | 2.65 m/s | 76 % | 95.7 % | 7.1 % | 22.3 W / 17.9 / 0.057, 0.122 Pa | 37.7 / 47.9 / 75.1 °C |
| Bed 200 °C, coarse (202 k cells) | 2.64 m/s | 74 % | 96.7 % | 6.4 % | 17.0 W / 18.2 / 0.056, 0.120 Pa | 35.6 / 46.9 / 57.5 °C |
| Bed 200 °C, medium (485 k cells) | 2.64 m/s | 75 % | 97.6 % | 6.5 % | 17.0 W / 18.2 / 0.056, 0.121 Pa | 35.5 / 47.2 / 57.7 °C |
| Bed 200 °C, fine (1.18 M cells) | 2.66 m/s | 79 % | 98.3 % | 5.8 % | 17.1 W / 18.3 / 0.056, 0.121 Pa | 35.5 / 46.8 / 58.8 °C |
| The 5 L/min hold (ftctl's dwell flow, laser off), xcoarse | 0.11 m/s | 0 % | 64 % | 47 % | 3.9 W / 4.2 / 0.002, 0.003 Pa | 43.1 / 51.8 / 74.8 °C |
| REF at 60 L/min, xcoarse | 1.83 m/s | 0 % | 96.6 % | 11.9 % | 13.7 W / 14.6 / 0.033, 0.070 Pa | 37.8 / 45.3 / 69.5 °C |
| REF at 60 L/min, medium | 1.83 m/s | 0 % | 97.6 % | 11.1 % | 13.8 W / 14.7 / 0.033, 0.071 Pa | 35.5 / 48.0 / 61.3 °C |
| REF at 75 L/min, medium (held out of the fit) | 2.30 m/s | 18 % | 97.4 % | 7.9 % | 15.7 W / 16.8 / 0.046, 0.099 Pa | 35.3 / 47.5 / 59.1 °C |
| REF at 110 L/min, xcoarse | 3.39 m/s | 100 % | 96.1 % | 5.0 % | 19.7 W / 21.1 / 0.083, 0.172 Pa | 37.6 / 45.1 / 61.3 °C |
| REF at 110 L/min, medium | 3.40 m/s | 100 % | 98.0 % | 4.9 % | 19.9 W / 21.3 / 0.082, 0.175 Pa | 36.6 / 46.9 / 55.8 °C |
| OPT slot (128 × 5 mm) at 70 L/min, xcoarse (123 k cells) | 1.83 m/s | 0 % | 97.8 % | 11.1 % | 8.9 W / 9.6 / 0.027, 0.046 Pa | 37.0 / 47.8 / 77.8 °C |
| OPT at 70 L/min, medium | 1.85 m/s | 0 % | 99.9 % | 10.6 % | 9.0 W / 9.7 / 0.027, 0.049 Pa | 37.2 / 48.2 / 79.0 °C |
| OPT at 85 L/min, medium (held out of the fit) | 2.26 m/s | 0 % | 99.1 % | 7.1 % | 9.9 W / 10.6 / 0.035, 0.065 Pa | 36.2 / 47.7 / 64.9 °C |
| **OPT at 100 L/min** (the Pareto pick), xcoarse | 2.63 m/s | 84 % | 98.8 % | 6.4 % | 10.6 W / 11.4 / 0.043, 0.076 Pa | 35.6 / 47.0 / 64.2 °C |
| OPT at 100 L/min, coarse (249 k cells) | 2.64 m/s | 86 % | 98.7 % | 4.8 % | 10.7 W / 11.5 / 0.044, 0.080 Pa | 34.6 / 47.5 / 61.0 °C |
| OPT at 100 L/min, medium (600 k cells) | 2.66 m/s | 89 % | 99.6 % | 5.4 % | 10.8 W / 11.5 / 0.045, 0.083 Pa | 35.7 / 47.3 / 60.9 °C |
| OPT at 130 L/min, xcoarse | 3.41 m/s | 100 % | 99.4 % | 4.6 % | 12.2 W / 13.1 / 0.064, 0.113 Pa | 35.8 / 46.6 / 58.0 °C |
| OPT at 130 L/min, medium | 3.44 m/s | 100 % | 99.9 % | 4.0 % | 12.4 W / 13.3 / 0.066, 0.122 Pa | 37.2 / 46.9 / 57.2 °C |
| REF at Provo's 85.6 kPa, xcoarse | 2.63 m/s | 73 % | 96.4 % | 7.3 % | 15.3 W / 16.4 / 0.052, 0.110 Pa | 37.5 / 45.2 / 66.9 °C |
| REF at Provo's 85.6 kPa, medium | 2.64 m/s | 75 % | 97.5 % | 6.6 % | 15.4 W / 16.4 / 0.052, 0.111 Pa | 35.3 / 47.6 / 59.2 °C |

**Buoyancy changes nothing that matters.** The Richardson number over the plate, gβΔT·L/U², is about 0.03, and gravity on or off
gives the same h (18.1 W/m²K), the same shear and the same spatter to within the tracker's scatter.

**The hot bed changes the gas a little, through its expansion, not its buoyancy:**
- The near-floor sheet speeds up by 8 % (2.45 → 2.64 m/s at 3 mm).
- Spatter landing back on the plate and part rises by 1.4 points on the xcoarse mesh (6.2 → 7.6 %), and is 6.4 % on
  the coarse mesh.
- Fume capture is unchanged (96 %).

**The 5 L/min hold** runs only in dwells, with the laser off, so its spatter numbers never happen in a build. What it
changes is the box: the gas under the slide is 43 °C and the box mean 52 °C, though ftctl's box-air probe reads
only 35–37 °C (Q2, Q4).

### The three-bar bed's shear, settled

The DAL Pareto study (isothermal) left the plate's peak shear oscillating with the mesh: 0.140, 0.128 and 0.132 Pa
on its coarse, medium and fine meshes. That peak sits at the top of the 63 µm AlSi10Mg pick-up band, 0.0525–0.1179 Pa
(Shao & Lu 2000).

The heated runs converge, on four meshes from 86.5 k to 1.18 M cells, each refined by 1.33–1.34
([`validate/validate.py`](validate/validate.py)). "Convergence" is over the finest three:

| Plate (heated bed, REF, 86 L/min) | xcoarse 86.5 k | coarse 202 k | medium 485 k | fine 1.18 M | Convergence | Isothermal study (coarse / medium / fine) |
|---|---:|---:|---:|---:|---|---:|
| Shear, area mean | 0.0566 Pa | 0.0564 Pa | 0.0562 Pa | 0.0564 Pa | ±0.2 % (oscillatory) | 0.060 / 0.061 / 0.060 Pa |
| Shear, 99th percentile by area | 0.1147 Pa | 0.1163 Pa | 0.1156 Pa | 0.1160 Pa | ±0.3 % (oscillatory) | 0.113 / 0.114 / 0.113 Pa |
| Shear, peak | 0.1189 Pa | 0.1203 Pa | 0.1209 Pa | 0.1207 Pa | ±0.3 % (oscillatory). The coarser three extrapolate to 0.1213 Pa (order 3.0, GCI 0.4 %) | 0.140 / 0.128 / 0.132 Pa |
| Share of the plate over 0.118 Pa | 0.27 % | 0.60 % | 0.79 % | 0.65 % | ±15 % (oscillatory) | 0.10 / 0.33 / 0.38 % |
| Heat into the gas | 16.93 W | 16.98 W | 17.03 W | 17.11 W | ±0.4 % | – |
| Sheet 3 mm up | 2.638 m/s | 2.635 m/s | 2.645 m/s | 2.664 m/s | ±0.5 % | 2.60 / 2.63 / 2.65 m/s |

**Where the shear is high.** Along the flow, the shear peaks 12–20 mm downstream of the slot: the plate's nozzle-side
third, at 0.10–0.12 Pa. It falls to 0.03 Pa at the collector side.

**The verdict on the three-bar bed:**
- **The gas side is now settled.** The shear is mesh-converged. Against the isothermal study, the hot bed lowers its
  peak by 5–14 % and its mean by 6–8 %.
- **Against the pick-up threshold:**
  - The plate's mean (0.056 Pa) sits at the band's bottom, and its 99th percentile (0.116 Pa) just under the top.
  - 0.6–0.8 % of the plate (that nozzle-side strip) passes the band's top, by 2–3 %.
  - The band's center, Kok et al.'s recommended cohesion, puts the 63 µm threshold at 0.079 Pa. The nozzle-side third
    is over that; the rest of the plate is under it.
  - 20–40 µm AlSi10Mg needs 0.06–0.31 Pa, and 316L needs 0.09–0.33 Pa across the cohesion range.
- **The measured speed limit says the same.** Shen et al. (2020) measured Al-alloy powder (about 60 µm) lifting from
  about 3.5 m/s near the plate. The sheet here runs at 2.64 m/s, 25 % under that.
- **So: no general lifting at 86 L/min.** At worst, the coarse fraction moves on the plate's nozzle-side third, if
  the powder is at the low-cohesion end. What is still open is the powder's cohesion, not the gas. A 10-minute blow
  test at 86 L/min on a spread layer, imaged under the raking lights, settles it.
- **One spot to watch: the 7 mm of block top between the slot and the plate.** It sees 0.15–0.17 Pa, growing with
  the mesh, as the isothermal study's 0.15–0.19 Pa did. Powder the recoater leaves there will blow onto the plate's
  leading edge.

- **At Provo's 85.6 kPa the shear drops 8 %** (the cases above). The rotameter reads 86 L/min in the box, so the speeds
  are the same and the argon is less dense.
  - On the medium mesh the plate's peak falls from 0.121 to 0.111 Pa, and none of the plate passes the 63 µm band's
    top (0.8 % does at sea level).
  - The plate's film coefficient drops 10 % (18.2 → 16.4 W/m²K), about what cutting the flow to 73 L/min does. By
    Q1's flow axis, that adds about 0.1 µm to the worst layer.
- **The OPT nozzle (the Pareto pick: a 128 × 5 mm slot at 100 L/min) does better on every gas count over the plate**
  at the same sheet speed (2.63 m/s, x-coarse):
  - peak shear 0.077 Pa against 0.119 Pa;
  - fume caught 98.8 % against 95.8 %;
  - spatter back 6.4 % against 7.6 %.

  The thicker slot carries the jet's core higher, so the floor sees less shear for the same speed 3 mm up.
- **OPT on three meshes** (123 k, 249 k and 600 k cells; `out/q3/opt100_*.json`):
  - The plate's peak shear rises 0.0765 → 0.0798 → 0.0826 Pa, matching the Pareto study's isothermal 0.082–0.083 Pa.
  - The fume capture holds at 98.7–99.6 %, and the spatter return at 4.8–6.4 %.
  - The plate's film coefficient moves 1.3 % (11.39 → 11.53 W/m²K), so Q1's OPT rows stand.
  - On the medium meshes, OPT against REF: peak shear 0.083 against 0.121 Pa, fume caught 99.6 against 97.6 %,
    spatter back 5.4 against 6.5 %.
- **OPT's costs** are the plate's cooling (Q1: about an hour more of dwell per build) and a harder scour just past its
  slot's lip.
  - The lip itself reads 0.6–0.9 Pa, growing with the mesh, as in the Pareto study's isothermal runs (0.65–0.95 Pa):
    a singularity at the lip.
  - From 2 mm downstream, the Pareto study has 0.20–0.26 Pa on OPT's block top, against 0.15–0.19 Pa for REF.
  - Either way, powder left on the block top will move.

### Verdict

- **One-way is enough for the gas over the bed.** Buoyancy adds nothing, and the bed's heat moves the sheet speed by
  8 %, spatter return by about 1 point, and the shear by under 10 %.
- **Two-way coupling matters for the gas only through the box walls (Q4), and only with the box fan off.** Then the
  walls heat the gas, and ftctl's box-air probe reads 45–49 °C, at or over its hold (52 °C in the 5 L/min dwell hold,
  past the fault). As designed, with the fan and the dwell, it reads 37–41 °C.

## Q4. Seals, walls and structure

### The box walls: the scattered light, two ways with the gas

**Where the light goes.** At A 0.45 the bed reflects 116 W of the 300 W beam, layer-averaged at the planned duty
([`q4_structure/box.py`](q4_structure/box.py)). A Monte Carlo first bounce from the bars, then an integrating-cavity
balance, puts that light on the box:

| Surface | Share of the first bounce |
|---|---:|
| Lid | 49 % |
| The two x sides | 12 % |
| The nozzle and collector sides | 6 % each |
| Window | 12 % |

The 304 walls absorb 35 % of what reaches them, and the bed absorbs its A. Outside, the walls lose heat by natural
convection and radiation (emissivity 0.2 for bare 304, 0.9 painted).

**The design adds two things that cool the walls:**
- **The 120 mm fan on the box**, modeled as 9 W/m²K of forced convection, mixed with natural convection.
- **ftctl's dwell**, which stretches the build and so cuts the layer-averaged light:
  - to 70 % of the planned duty at A 0.3;
  - to 49 % at A 0.45;
  - to 39 % at A 0.6.

The "bound" rows below leave both out.

**The two-way loop** ([`q4_structure/box_cfd.py`](q4_structure/box_cfd.py)) runs in a loop:
1. The wall temperatures go into the heated gas case.
2. The gas's near-wall temperatures and film coefficients come back.

Both versions converged in two passes; the last box solve moved by under 0.2 K.

**ftctl's box-air reading** comes from [`q4_structure/box_air_probe.py`](q4_structure/box_air_probe.py). It samples
the gas at MON6's probe tip, which enters through the back wall at x 110, 30 mm up, and runs 60 mm in. Three
placements bracket the tip in the idealized chamber.

| A 0.45, bare 304 | One-way (walls cooled from outside only) | Two-way bound (no fan, planned duty) | **Two-way as designed (fan, dwell)** |
|---|---:|---:|---:|
| Lid | 59.8 °C | 61.0 °C | **38.9 °C** |
| x side / nozzle side / collector side | 49.8 / 48.8 / 48.6 °C | 50.5 / 49.4 / 49.1 °C | **33.6 / 33.2 / 33.2 °C** |
| Gas at ftctl's box-air probe | 35.0–35.9 °C (x-coarse), 34.5–37.4 °C (medium) | 44.5–46.2 °C | **38.2–38.7 °C** |
| Box gas, volume mean | 45.2 °C | 50.5 °C | 47.0 °C |
| Gas under the window slide | 37.0 °C | 43.5 °C | 40.2 °C |
| Outlet | 63.8 °C | 63.3 °C | 62.7 °C |
| Walls' heat into the gas | −6 W (the gas warms the walls) | +5.7 W | −2.2 W |

**Why the volume mean misleads.** The plume over the 200 °C plate skews the box gas's mean: 11 % of the cells are
over 50 °C. The gas along the walls, and at the probe, runs 34–40 °C as designed. That is close to ftctl's 35 °C
ambient ("box air with the fan on the box: 9–14 K rise").

**The two-way exchange at each absorptivity** (bare 304; `out/q4/box_cfd_*.json`, `out/q4/box_air_probe.json`):

| Two-way case | Lid | Sides | Gas at ftctl's probe | Box gas mean | Gas under the slide | Walls' heat into the gas |
|---|---:|---:|---:|---:|---:|---:|
| As designed, A 0.3 (the hottest box) | 48.2 °C | 38.5–39.3 °C | **40.7–40.8 °C** | 48.6 °C | 41.2 °C | +0.8 W |
| As designed, A 0.45 | 38.9 °C | 33.2–33.6 °C | **38.2–38.7 °C** | 47.0 °C | 40.2 °C | −2.2 W |
| As designed, A 0.45, coarse mesh (202 k cells) | 38.9 °C | 33.3–33.6 °C | **37.1–37.7 °C** | 48.3 °C | 38.6 °C | −1.9 W |
| As designed, A 0.6 | 33.9 °C | 30.5–30.6 °C | **36.9–37.4 °C** | 46.1 °C | 39.3 °C | −3.8 W |
| Bound, A 0.3 | 68.8 °C | 54.0–55.8 °C | **45.7–48.7 °C** | 51.6 °C | 44.6 °C | +8.1 W |
| Bound, A 0.45 | 61.0 °C | 49.1–50.5 °C | **44.5–46.2 °C** | 50.5 °C | 43.5 °C | +5.7 W |

The rows are x-coarse (86.5 k cells) unless named. On the coarse mesh the walls move under 0.1 K, and the probe reads
1 K lower, so the margins above stand.

**Wall temperatures by absorptivity** ([`out/q4/box_fan_dwell.json`](out/q4/box_fan_dwell.json); two-way gas side):

| A | Bound: lid, bare / painted | Bound: sides, bare | **As designed: lid, bare / painted** | **As designed: sides, bare / painted** |
|---|---:|---:|---:|---:|
| 0.3 | 68.3 / 55.2 °C | 53.9–55.7 °C | **48.8 / 42.7 °C** | **38.7–39.4 / 35.0–35.5 °C** |
| 0.45 | 61.0 / 50.0 °C | 49.1–50.5 °C | **39.8 / 36.1 °C** | **33.6–33.9 / 31.3–31.5 °C** |
| 0.6 | 53.5 / 44.6 °C | 44.2–45.1 °C | **35.0 / 32.5 °C** | **30.8–31.1 / 29.3–29.5 °C** |

A lower absorptivity runs the box hotter, because more light leaves the bed. A 0.3 is the worst case for the box.

### Against the limits

| Part | Limit | One-way | Two-way bound (no fan, planned duty) | **Two-way as designed (fan, dwell)** | Margin as designed |
|---|---|---:|---:|---:|---|
| FKM window gasket and the rod's gland O-rings (Viton) | 200 °C | Window ring 38–41 °C | Ring 55–58 °C; gland under 90 °C | **Ring 38–47 °C; gland 41–50 °C** (thermal FE, with the fan) | Over 150 K |
| Door gasket (silicone sponge, poured in place) | Not published; silicone sponge is usually rated about 200 °C | 44–67 °C | 44–68 °C | **31–49 °C** | Large |
| Camera port in the lid (Pi HQ camera: 0–50 °C) | 50 °C | Lid 53–67 °C bare | Lid 53–68 °C bare, 45–55 °C painted | **Lid 35–49 °C bare, 32–43 °C painted** | **1.2 K at A 0.3, bare.** Paint the lid, or stand the camera off it |
| Box air (ftctl hold / fault; the Zaber stages are rated 0–50 °C) | 45 / 50 °C | 35–37 °C at the probe | 45–49 °C at the probe (A 0.45–0.3) | **37–41 °C at the probe (A 0.6–0.3)** | 4 K to the hold at A 0.3 |
| Box air in ftctl's 5 L/min dwell hold (laser off) | 45 / 50 °C | – | 52 °C with the bound's hot walls | **35–37 °C** with fan-cooled walls | 8 K |
| Window ring (ftctl `window_warn` / `fault`) | 55 / 65 °C | 38 °C clean | 55 °C clean, 58 °C sooted | **38–39 °C at A 0.45; 45–47 °C at A 0.3** | 8 K to the warning |
| Beam tube (ftctl `beam_tube_fault`) | 60 °C | 11.7–22.4 W of reflected light leaves up through the window | – | – | Not modeled: a risk to check |

**The viewport.** FT-1 has no viewing window at first (the fast-track README: "A camera looks through the lid
instead"), so the camera's lid port is its viewport. A laser viewing panel (Thorlabs LW1P1/M) added later to a side
wall would sit at the sides' 31–39 °C as designed (54–56 °C without the fan).

**Verdict.**
- **Two-way coupling changes Q4's answer only if the box fan is off.** The walls move by about 1 K between one-way and
  two-way, because the light sets them. But without the fan, the walls heat the gas instead of cooling it.
  - The probe then reads 45–46 °C at A 0.45 and 46–49 °C at A 0.3: at or over ftctl's hold. ftctl would pause
    between most layers.
  - In the 5 L/min dwell hold, it reads 52 °C, past the fault.
- **As designed, the box fan and the dwell keep everything inside its limit.** The walls run 31–49 °C, and the
  probe reads 37–41 °C, 4 K under the hold at worst (A 0.3). Two-way coupling then adds only 1–5 K over one-way.
- **The box fan is required, not optional.** It is what keeps the box air under ftctl's hold.
- **The tightest margin is the camera on the lid at A 0.3: 1.2 K.** Paint the outside of the lid (emissivity 0.9;
  42.7 °C), or mount the camera on a standoff in the fan's air.
- **ftctl's box-air probe reads the near-wall gas, not the plume.** Against it, ftctl's 45 / 50 °C thresholds hold
  as designed.

### Thermal drift at the spot

[`q4_structure/frame_drift.py`](q4_structure/frame_drift.py) applies thermal loads to the structure FE's gantry model
(`../fea/ft_struct.py` case 4c_model, the README's frame to build: four 45 mm posts, braces, the g3 head mount):
- CalculiX C3D10, 70,627 elements, 6061 at 23.6 µm/m·K, feet fixed;
- the head is a rigid body on its footprint, 348 mm above the bed.

The spot's shift is the head's rigid motion carried down to the bed (`out/q4/frame_drift.json`).
- A finer mesh (92 k elements) moves T2 by 1.3 µm.
- Under gravity alone, it reproduces the structure FE's main sag term at the spot: 7.1 µm here, 7.2 µm there. The
  small terms differ by up to 2 µm.
- The braces are meshed at a 14.9 mm outer radius instead of 15, because gmsh can't mesh a tube tangent to the
  front beam. That lowers their bending stiffness by about 3 %.

| Load case (K over 22 °C) | Spot shift on the bed (x, y) | Focus shift | What it stands for |
|---|---:|---:|---|
| T1: the whole frame +5 K | −3, −37 µm | +77 µm | The room drifting over a build |
| T2: beams and head mount +8 K, posts +2 K | +6, −15 µm | +29 µm | The warm plume off the lid, under the head |
| T3: as T2, with the head mount +12 K at its bottom to +6 K at its top | +19, −31 µm | +19 µm | The same plume, stratified |
| T4: front posts +4 K, back posts 0, beams and mount +2 K | −3, −66 µm | +45 µm | A lopsided room (a warm wall in front) |
| T5: the head's footprint +20 K, conducting into its mount | −5, −1 µm | 0 µm | An air-cooled head heating its own mount |

**Reading it against the coupled model:**
- **As designed, the lid runs 39 °C** (two-way, fan, dwell), so the air under the head is a few kelvin over the room.
  That is the T2–T3 scale: 15–36 µm.
- **The room is the bigger term.** A 5 K drift gives 37 µm, and a lopsided 4 K gives 66 µm, so the frame wants a
  room held to ±1–2 K, or a mid-build recalibration.
- **The head's own heat barely moves the frame** (T5: 5 µm). So the chilled-water loop (issue 411) does its work
  inside the head, on the galvos' drift (below), not on the frame.
- **The focus shifts (19–77 µm) are 2 % of the 3.88 mm Rayleigh range.** T1's +77 µm is the head rising with the
  frame. The bed's own growth isn't modeled, and would cancel part of it.
- **One thing to check in the structure model:** the back-left knee brace moves 321 µm in T1, several times its free
  growth. Its bonding to the frame may be partial. It doesn't carry the head, so the spot's numbers stand.

### The scan head on chilled water (issue 411)

The hurrySCAN 25 takes 60 W while scanning and 20 W idle, through about 30 W/K to its water. Its drift is SCANLAB's
offset of 15–30 µrad/K and gain of 25–100 ppm/K: the 2025 sheet's worst case, and the older sheet's typical one.
Over a 56 mm half field at F = 254.4 mm, the spot drift at the plate's edge is:

| Cooling | Head's swing | Spot drift at the plate's edge |
|---|---:|---:|
| The building loop (issue 411; 22 °C, trips at 20.5 and 25.5 °C) or a compressor chiller, inlet held to ±0.3 K (assumed) | 1.7 K | **9–22 µm** at 5 L/min (8.7–29 µm over 0.5–7 L/min) |
| A radiator chiller that follows the room, ±2 K | 3.4 K | 18–45 µm |
| No water: natural convection | About 40 K over the room | Outside SCANLAB's 15–35 °C range |

- **The building loop halves the head's drift** compared with a radiator chiller. Without any water, the head runs
  outside SCANLAB's range, so cooling is needed whichever source supplies it.
- The flow matters little above 2 L/min. The head's own conductance and the inlet's wander set the swing.
- **On the frame, the loop's effect is small** (T5 above: 5 µm). Its value is inside the head. The frame's drift is
  set by the room.

## Response surfaces

Each surface is a quadratic fitted to the runs marked on it, except the gas plot's diamonds, which are held out ([`sweep/rs.py`](sweep/rs.py)): a full quadratic in two
variables for growth and the window, and a quadratic in flow for each nozzle for the gas.
The fits and the runs are in `out/sweep/`.

**Plate growth per layer** (Q1, the column model; power × added interlayer delay, at A 0.45 and 0.6, 86 L/min):

![Worst layer's growth against laser power and interlayer delay](figures/rs_q1_growth.png)

- At 300 W with no added delay, the worst layer is 4.9 µm (A 0.45) or 7.2 µm (A 0.6).
- To bring it under 3 µm takes about 210 W or about 28 s of added delay at A 0.45, and about 160 W or about 60 s at
  A 0.6.
- The argon flow barely matters: 60 → 110 L/min moves the A 0.45 worst layer from 5.12 to 4.76 µm
  (`out/sweep/column.json` has the flow axis).
- Fits: R² 0.998–0.999, worst miss 0.11–0.21 µm.

**Window temperature and focus shift** (Q2; laser power × the slide's soot, with the window ring on the chilled loop
or under a bare 65 °C lid):

![Window temperature and focus shift against laser power and slide soot](figures/rs_q2_window.png)

- With the ring on the 22 °C loop, the window's center stays under 55 °C up to about 1.5 % soot at 300 W.
- Under a bare 65 °C lid it starts at 60 °C clean, and passes 65 °C at about 1.1 % soot.
- ftctl reads its 55 / 65 °C thresholds on the ring, which barely sees the soot (Q2). The dashed lines mark those
  values on the center, for reference.
- Focus shift: 0.06–0.07 mm at 300 W with 2 % soot, whatever the lid.
- Fits: R² 0.944 under the 65 °C lid (worst miss 2.4 K; the window's response bends when the slide's heat starts to
  dominate), 0.995–1.000 elsewhere.

**Spatter removal and shear** (Q3; argon flow × nozzle, heated bed):

![Spatter back on the bed, fume caught and peak plate shear against argon flow, for the REF and OPT nozzles](figures/rs_q3_gas.png)

- **Inlet geometry** is the nozzle: REF, the slot as drawn, against OPT, the DAL Pareto study's optimum.
- **Flow.** REF ran at 60, 86 and 110 L/min, and OPT at 70, 100 and 130 L/min, with the bed at 200 °C. Each ran on
  the medium mesh (485 k cells for REF, 600 k for OPT: the solid lines and the table) and on x-coarse (dashed).
- **The fits are exact quadratics through three runs each, so one run per nozzle was held out to test them** (the
  diamonds; `checks` in `out/sweep/gas.json`):
  - REF at 75 L/min: the fit misses the peak shear by 0.1 % (0.0987 against 0.0986 Pa), the spatter return by 0.15
    points (8.1 against 7.9 %) and the fume capture by 0.17 points;
  - OPT at 85 L/min: the peak shear by 0.2 % (0.0649 against 0.0648 Pa), the spatter return by 0.44 points (7.5
    against 7.1 %) and the fume capture by 0.53 points (99.6 against 99.1 %).
  - The shear curves can be read as they are. The fume curves' bends are inside the tracker's scatter: read fume
    capture as flat.
- **Group B of the ORC sweep** reruns both nozzles on the fine mesh at six flows (60–130 L/min) and three bed
  temperatures (200, 230 and 260 °C).
- **What the medium mesh changed:**
  - x-coarse read the peak shear low, by 1–2 % for REF and by 7–8 % for OPT;
  - it read the spatter return high, by 0.1–1.1 points, and the fume capture low, by 0.5–2.1 points;
  - the trends, and the ranking of the two nozzles, are the same on both meshes.

| Nozzle, flow (medium mesh) | Spatter back on the bed (Al) | Fume caught | Peak shear on the plate | Sheet 3 mm up | Plate's film coefficient |
|---|---:|---:|---:|---:|---:|
| REF, 60 L/min | 11.1 % | 97.6 % | 0.071 Pa | 1.83 m/s | 14.7 W/m²K |
| **REF, 86 L/min (design)** | **6.5 %** | **97.6 %** | **0.121 Pa** | **2.64 m/s** | **18.2 W/m²K** |
| REF, 110 L/min | 4.9 % | 98.0 % | 0.175 Pa | 3.40 m/s | 21.3 W/m²K |
| OPT, 70 L/min | 10.6 % | 99.9 % | 0.049 Pa | 1.85 m/s | 9.7 W/m²K |
| **OPT, 100 L/min** | **5.4 %** | **99.6 %** | **0.083 Pa** | **2.66 m/s** | **11.5 W/m²K** |
| OPT, 130 L/min | 4.0 % | 99.9 % | 0.122 Pa | 3.44 m/s | 13.3 W/m²K |

- **Spatter return falls with flow for both nozzles.** With REF it more than halves from 60 to 110 L/min (11.1 →
  4.9 %).
- **Fume capture is flat with flow:** 97.6–98.0 % for REF, and 99.6–99.9 % for OPT.
- **The plate's peak shear reaches the 63 µm pick-up band's top (0.118 Pa)** at about 85 L/min with REF, just under
  its design flow, and at about 127 L/min with OPT. On x-coarse, OPT had stayed under it up to 130 L/min.
- **OPT at 100 L/min against REF at 86 L/min:**
  - the same sheet speed (2.66 against 2.64 m/s);
  - 32 % less peak shear (0.083 against 0.121 Pa);
  - two more points of fume caught (99.6 against 97.6 %), and one fewer of spatter back (5.4 against 6.5 %).
  - **Its cost is the plate's cooling** (11.5 against 18.2 W/m²K): 3–17 K more rise and about an hour more of dwell
    (Q1). That trade is where two-way coupling earns its keep.

**Spot drift from the scan head on chilled water** (Q4; water flow × the inlet's wander):

![Spot drift at the plate's edge against chilled-water flow](figures/rs_q4_head_drift.png)

## Close-ups

Each is labeled SIMULATED, with the tool and settings on the figure ([`figures/make_closeups.py`](figures/make_closeups.py)).

**The plate's temperature field** (3D CalculiX bed, A 0.6, layer-mean laser, built to 5.5 mm, heaters as ftctl holds them):

![Plate temperature field](figures/closeup_plate_temperature.png)

**The window and slide: temperature and stress** (CalculiX CAX8; slide sooted 2 %; 300 W layer mean).

As designed (box fan, ftctl's dwell, A 0.45: lid 40 °C, gas under the slide 39.4 °C):

![Window temperature and stress as designed](figures/closeup_window_T_stress_design.png)

The two-way bound (no box fan, planned duty: lid 61 °C, gas under the slide 43.5 °C):

![Window temperature and stress, the bound](figures/closeup_window_T_stress.png)

**Streamlines over the bed** (OpenFOAM buoyantSimpleFoam; REF nozzle, 86 L/min, bed 200 °C; symmetry plane, colored by gas temperature):

![Streamlines over the bed](figures/closeup_gas_streamlines.png)

## Validation

**1. Mesh convergence.** The heated gas case was run on four meshes: 86.5 k, 202 k, 485 k and 1.18 M cells, each
refined by 1.33–1.34 (Q3's table, `out/validation.json`; GCI per Celik et al. 2008, the Pareto study's `gci.py`).
- **The plate's shear is mesh-converged.** Over the finest three meshes:
  - the mean, 99th-percentile and peak shear agree to within ±0.2–0.3 %;
  - the peak reads 0.1203, 0.1209 and 0.1207 Pa;
  - the coarser three meshes extrapolate to 0.1213 Pa (order 3.0, GCI 0.4 %), 0.5 % over the fine mesh's value.
- The plate's heat and h move by ±0.4 %, and the sheet speed by ±0.5 %. Each creeps up 0.4–0.7 % a level.
- **Not converged:**
  - The fume capture rises a point a level (96.7, 97.6, 98.3 %). The fine mesh's 98.3 % is the best value.
  - The share of the plate over the band's top is 0.6–0.8 % (±15 %, oscillatory).
  - The spatter return scatters ±6 %, which is the tracker's scatter.
  - The outlet temperature is 63.8 °C on xcoarse, then 57.5–58.8 °C. Use coarse or finer for it.
- ORC's group A repeats the ladder there and extends it to 2.8 M cells (below).

**2. The DAL models this builds on.**

| Quantity | DAL model | Coupled model | Difference |
|---|---|---|---|
| Plate shear: mean / 99th percentile / peak | Pareto study, isothermal, medium: 0.061 / 0.114 / 0.128 Pa | Heated, medium: 0.056 / 0.116 / 0.121 Pa | −8 / +2 / −5 % |
| Sheet 3 mm up | Isothermal, medium: 2.63 m/s | Heated, medium: 2.64 m/s | +0.6 % |
| Film coefficient over the plate | Thermal FE's flat-plate correlation: 17.9 W/m²K (45 °C jet) | CFD: 17.2 W/m²K referenced to 27.8 °C (18.2 against the inlet) | −4 % |
| Bed's heat into the gas, idle at 200 °C | FE correlation: 21.5 W | CFD: 24.4 W; preCICE: 24.3 W | +13 % |
| Outlet gas | FE energy balance: 62.6 °C | CFD: 57.7 °C (medium) | −4.9 K |
| Plate rise at 300 W, A 0.3 / 0.6, no dwell | Thermal FE: +18.9 / +62.6 K | Column: +15.3 / +61.1 K; 3D bed at steady state: +13.4 / +54.3 K | −1.5 to −8 K |
| Held set point's heater powers | FE: 31.3 / 77.2 W | 3D CalculiX bed, calibrated with two film coefficients: 31.30 / 77.20 W | Fitted |

**3. Published LPBF chamber measurements and wall-jet laws** (DOIs in `validate/validate.py`).

| Measurement | Published | Here | Reading |
|---|---|---|---|
| Gas speed near the plate | EOS M290 with nitrogen (Weaver et al. 2021, NIST AMS 100-43): 3.5 m/s peak at 25 mm, about 2 m/s at 10 mm mid-plate. A commercial machine (Schniedenharn et al. 2018): 1–4 m/s at 5–30 mm. Renishaw AM250 (Philo et al. 2017): 0.6–1.7 m/s plate mean at 3 mm | 2.64 m/s mean at 3 mm; 2.0–3.2 m/s range | Inside the range commercial machines run at, nearer the plate than most |
| Speed for good parts, and for lifting powder | Shen et al. 2020 (EOS M290, Hastelloy X): plume attenuation below 1 m/s, best parts at 2.1 m/s. Pick-up from about 3.5 m/s for about 60 µm Al alloy; they suggest staying under 2.5 m/s for Al | 2.64 m/s | Above their best-part speed. 5 % over their Al ceiling, and 25 % under the measured pick-up |
| Wall shear along the plate | Plane turbulent wall jet (Wygnanski et al. 1992, via Naqavi et al. 2018): τ = 0.17 Pa at x/h 4.4 down to 0.057 Pa at x/h 11.9, for this slot's 2.99 m/s and h 4 mm | 0.099 → 0.031 Pa, mean across the plate | 60–70 % of the law at x/h 4–11 on all three meshes, falling faster after that, where the collector lifts the jet. The slot's Reynolds number (about 800) and x/h ≤ 14 are below where the law was fitted (7,500 and up, x/h > 20), so this checks magnitude, not detail |
| Gas temperature above the plate | NIST, nitrogen over an 80 °C plate: θ = 0.23 at 4.1 mm, 0.03 at 20 mm | θ = 0.01–0.02 at 4.1 mm (medium, coarse) | Not like for like: NIST's jet is centered 22.5 mm up, and this one sweeps the plate at 2.6 m/s, so the heated layer here is under 4 mm thick |
| Powder pick-up shear | Shao & Lu (2000) in Kok et al.'s (2012) form: 0.053–0.118 Pa for 63 µm AlSi10Mg; 0.11–0.31 Pa for 20 µm | Plate mean 0.056, p99 0.116, peak 0.121 Pa | Q3's verdict |
| Window lens | No published focus shift per watt absorbed for a protective window. Whole focusing heads: 0.1–0.2 mm/kW (Ream, EWI, 2015). Sooted LPBF windows: transient shifts up to 8.3 mm in 1 s (Praetzsch et al. 2026) | Layer mean 0.06 mm at 300 W with 2 % soot; 2.09 mm with the beam parked | The layer mean matches the heads' scale. The soot transients match the hatch-scale lens in `../../process/out/ft1t3-optics.md` |
| Chamber wall temperature | None published. Neiva et al. (2020) assume walls at 93 °C at 280 W in an EOSINT M280, as a model input | At 300 W: lid 35–49 °C and sides 31–39 °C as designed (box fan, dwell; bare 304); lid 45–68 °C and sides 37–56 °C without them | Same order, cooler as designed |

**4. The coupling.**
- **The preCICE toolchain** ([`precice/INSTALL.md`](precice/INSTALL.md)):
  - A CalculiX test with a Python Robin partner returned the exact wall values (350.000000 K and 10,000 W/m²).
  - preCICE's flow-over-heated-plate tutorial (two meshes) agreed to 0.06 % between Aitken and IQN-ILS acceleration,
    and two ranks matched one.
- **The bed through preCICE** agrees with the one-way and column models to 0.5–1.2 K. Explicit and implicit
  (IQN-ILS) coupling reach the same state to 0.01 K.
- **The box exchange** converged in two passes, to 0.2 K.

**What isn't validated.**
- No measured FT-1 temperatures exist yet. ftctl's thermocouples on the plate, block, window ring and box air will
  give the first ones. The answer table's limits name which thermocouple checks which number.
- The absorptivity (0.3–0.6) is an input, not a result. Boley et al. (2015) compute 0.22 for aluminum powder before
  it melts, and Trapp et al. (2017) measure it doubling once the powder melts. So AlSi10Mg likely sits near the low
  end, which runs the bed cooler (Q1) and the box hotter (Q4).

## The large 3D sweep: ready-to-run ORC jobs (not submitted)

[`orc/BRIEF.md`](orc/BRIEF.md) is the brief for the approval-gated ORC session. **Nothing has run on ORC.** The jobs
are Slurm arrays over [`orc/cases.csv`](orc/cases.csv): [`orc/cht_sweep.sbatch`](orc/cht_sweep.sbatch) runs the gas
cases, and [`orc/precice_bed.sbatch`](orc/precice_bed.sbatch) runs the preCICE bed. Both use Apptainer images, since
ORC's nodes have no Docker.

| Group | Jobs | CPU-hours | What it settles |
|---|---:|---:|---|
| A: the mesh ladder to 2.8 M cells | 6 | 22 | The GCI of the plate's peak shear on the finest pair |
| B: both nozzles × 6 flows × 3 bed temperatures, fine mesh, plus Provo's pressure | 38 | 98 | Q3's response surface at 1.18 M cells instead of 485–600 k |
| C: 5–30 L/min holds with the hot walls | 3 | 12 | Q2's cross-flow-off row |
| D: preCICE bed ↔ fine gas, A 0.3 / 0.45 / 0.6, both nozzles | 6 | 20 | Q1's two-way row at the fine mesh |
| E: box walls ↔ gas at the fine mesh: the design point at A 0.3 / 0.45 / 0.6, and the bound at A 0.45 | 4 | 21 | Q4's wall temperatures and the box-air probe |
| **Total** | **57** | **173** (216 with 25 % for reruns) | About 39 GB of fields |

**Sizing.** The cost per cell-iteration (3.6–6.7 × 10⁻⁶ core-s) is measured on the runner on four meshes, then scaled
for ORC ([`orc/size_jobs.py`](orc/size_jobs.py), [`orc/sizing.md`](orc/sizing.md)).

**Provenance.** [`orc/provenance.py`](orc/provenance.py) and [`orc/lib.sh`](orc/lib.sh) follow CLAUDE.md's ORC
provenance and retention rules:
- a `PROVENANCE.json` for each job, and a `MANIFEST.csv` for the campaign;
- an environment lock with the images' sha256;
- every written time kept as a dated checkpoint;
- usernames, paths and hosts scrubbed, and a scan before anything leaves ORC.

## Reproduce

All of it runs on a 4-core runner with Docker. The OpenFOAM image is `opencfd/openfoam-dev:2406`; the preCICE image is
built from [`precice/Dockerfile`](precice/Dockerfile) as [`precice/INSTALL.md`](precice/INSTALL.md) describes. The
Python is 3.12 with numpy, scipy and matplotlib. CalculiX 2.21 (`ccx`) must be on PATH for the window and the bed.

```bash
cd desktop-lpbf/fast-track/analysis/coupled
export CPL_RUNS=/tmp/cpl                          # where the gas cases are written (the default)
python q1_bed/column.py run                       # Q1 one-way (out/q1/oneway_*.json)
python q1_bed/bed_ccx.py calibrate                # the 3D bed's film coefficients against the FE's 31.3 / 77.2 W
python q3_gas/runs.py run h200_xc h255_xc nog200_xc hold5_xc h200_c h200_m   # Q3 cases (out/q3/), about 1 h on 2 cores
python q3_gas/runs.py run ref60_xc ref110_xc opt70_xc opt100_xc opt130_xc h200_provo_xc hold5_walls_xc   # the sweep
python q3_gas/runs.py run h200_f                  # the fine mesh, 1.18 M cells: 54 min on 2 cores
python q3_gas/runs.py run opt100_c opt100_m       # the OPT nozzle's mesh check (600 k cells: 27 min on 2 cores)
python q3_gas/runs.py run ref60_m ref110_m opt70_m opt130_m   # the flow sweep on the medium mesh (23–28 min each on 2 cores)
NP=4 python q3_gas/runs.py run h200_provo_m      # Provo's 85.6 kPa on the medium mesh (11 min on 4 cores)
NP=4 python q3_gas/runs.py run ref75_m opt85_m   # held out of the gas fits (11 and 14 min on 4 cores)
python q1_bed/twoway.py                           # Q1 two-way (out/q1/twoway_column.json)
python q2_window/window.py run --coupled out/q2/coupled_states.json   # Q2 one-way and two-way rows
python q4_structure/box.py && python q4_structure/box_cfd.py 0.45 0.35 0.2 2   # Q4 walls: one-way, two-way bound
python q4_structure/box_cfd.py 0.45 0.35 0.2 2 heat_xcoarse 9 0.495            # two-way as designed (fan, dwell)
python q4_structure/box_cfd.py 0.3 0.35 0.2 2 heat_xcoarse 9 0.7008695652173913   # as designed at A 0.3 (and 0.6: 0.3909)
CPL_RES=coarse python q4_structure/box_cfd.py 0.45 0.35 0.2 2 h200_c 9 0.4950859950859951   # the coarse-mesh check
python q4_structure/box.py fan                    # walls by absorptivity with the fan and the dwell
python q4_structure/box_air_probe.py $CPL_RUNS    # what ftctl's box-air probe reads in each case
python q4_structure/frame_drift.py                # the gantry's thermal drift (needs cadquery, gmsh, shapely)
python sweep/rs.py column && python sweep/rs.py window && python sweep/rs.py head && python sweep/rs.py gas && python sweep/rs.py plots
python validate/validate.py                       # out/validation.json
python figures/make_closeups.py plate && python figures/make_closeups.py window design && python figures/make_closeups.py window bound
python figures/make_closeups.py gas $CPL_RUNS/h200_m
```

The preCICE cases are built and run as [`precice/README.md`](precice/README.md) describes.

## Done and not done

**Done**
- A coupled model of FT-1T3's chamber in this folder:
  - the gas in OpenFOAM v2406 `buoyantSimpleFoam`;
  - the bed as a column model and a 3D CalculiX model;
  - the window and slide in CalculiX CAX8;
  - the box walls under the bed's scattered light;
  - the scan head on chilled water.
- The preCICE 3.5.0 toolchain (OpenFOAM adapter 1.4.0, `ccx_preCICE` 2.20), built on the runner and validated.
- **The bed coupled two ways through preCICE** (idle, A 0.45, A 0.6, serial-explicit), and checked against implicit
  IQN-ILS coupling on A 0.6 (the same state to 0.01 K). Scripted fixed-point exchanges couple the column, the box
  walls and the window.
- All four questions answered, one-way against two-way, with a verdict on each (the answer table).
- **The three-bar bed's shear settled on the gas side**, mesh-converged on four meshes up to 1.18 M cells (the fine
  mesh ran on the runner, 54 minutes on 2 cores).
- **Mesh checks on two more answers:**
  - the OPT nozzle (the Pareto pick) on three meshes, up to 600 k cells;
  - the design-point box exchange on the coarse mesh.

  Both hold.
- **Sweeps and response surfaces:**
  - power × interlayer delay × argon flow for growth;
  - power × soot × lid for the window and focus shift;
  - flow × nozzle for spatter and shear, on the medium mesh (485 k / 600 k cells) and on x-coarse, tested against a
    run held out of each fit;
  - chilled-water flow × inlet wander for the head's drift.
- **Validation:** against the DAL CFD and thermal FE, published LPBF gas speeds and pick-up thresholds, the plane
  wall-jet law and NIST's chamber temperatures.
- **Q4 at the design operating point** (box fan, ftctl's dwell), with what ftctl's box-air probe would read, sampled
  from the CFD at its place in the CAD.
- **The gantry's thermal drift at the spot**: a CalculiX FE of the four-post frame under five thermal load cases.
- Three close-ups, labeled SIMULATED, with the tool and settings on each.
- The large 3D sweep as ready-to-run Slurm jobs, with a brief sized in CPU-hours (`orc/`). **Not submitted.**

**Not done**
- **Nothing ran on ORC.** These wait for it:
  - the extra-fine mesh (2.8 M cells);
  - the sweep, the box exchange and the preCICE bed at the fine mesh.

  Only the REF fine mesh ran here, on the runner.
- **Everything is layer-averaged.** Two things are left uncoupled:
  - the transient within a layer: the hatch-scale lens, and the first layer's rise in 3D;
  - the plate stack's thermal stress.
- **The box fan is modeled as h = 9 W/m²K on every face.** That is an upper bound for one 120 mm fan. Its real
  coverage isn't in the design files.
- The 11.7–22.4 W of reflected light that leaves up through the window, toward ftctl's beam-tube sensor, is not
  modeled past the window.
- **Inlet geometry:** only the REF and OPT nozzles. The laser's duty is swept only through the interlayer delay and
  power, not the scan fill.
- 316L appears only in Q1's one-way rows.
- **A known preCICE glitch, not fixed.** A 750 s CalculiX step ended 2 × 10⁻¹² s short of preCICE's end time, so
  `ccx_preCICE` got a zero-length increment and ran out of memory after the last window. The 1000 s default ends
  cleanly. Making the solid's step one window longer than the coupling would avoid it; that fix is untested.
- No FT-1 measurements exist to check any of this against. Each limit in the answer table names the thermocouple
  that checks it.
