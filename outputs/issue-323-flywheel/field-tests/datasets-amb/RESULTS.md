# Issue 323 field test: the LUT open AMB high-speed-machinery data sets

An Edison literature search pointed to "Open Access Datasets for Active Magnetic Bearing High-Speed
Machinery" (Rayhan et al. 2025, *IEEE Access* 13:116491–116507, doi:10.1109/ACCESS.2025.3586026, CC BY
4.0). The data are in LUT University's Harvard Dataverse collection
[`luthstdata`](https://dataverse.harvard.edu/dataverse/luthstdata), partly mirrored on Mendeley Data
(doi:10.17632/6pyh35bjmx.1). Question: can these data help with flywheel rotor vibration and stability
on magnetic bearings? Run on 2026-12-04 on a CPU-only runner. The whole collection is 25.7 MB, so all
of it was downloaded to `/tmp/data/amb` (not committed) and every file was checked against its Dataverse
MD5. Only derived results are committed here.

## Contents

| File | What it is |
|---|---|
| `00_inventory_download.py` → `inventory.csv` | Walks the collection with the public Dataverse API, lists every file (size, MD5, licence, description, download URL) and downloads it |
| `01_operation_data.py` → `operation_summary.json`, `rotational_1x_per_rev.csv`, `liftup_metrics.csv`, `fig_rotational_test.png`, `fig_liftup.png` | The rotation test (speed, 1× per revolution, orbits, spectra, current check) and the lift-up test |
| `02_rotor_model.py` → `rotor_model_summary.json`, `campbell_pid.csv`, `amb_effective_coeffs.csv`, `fig_rotor_model.png`, `fig_axial_id.png` | The shared rotor model closed with the published PID: modes, Campbell diagram, bearing coefficients, sensitivity; the LQG controller; the axial identification tables |
| `_style.py` | Plot style (copy of `../datasets-ml/_style.py`) |

Re-run: `python -I 00_inventory_download.py /tmp/data/amb <this folder>`, then
`python -I 01_operation_data.py /tmp/data/amb/files <this folder>` and the same for `02_rotor_model.py`.
Needs numpy, scipy, pandas, matplotlib and `mat-io` 1.0.2, which decodes the MATLAB `table` and `ss`
objects in two of the `.mat` files (scipy cannot). The `.mlx` live scripts are zip archives; only their
XML text and images were read, nothing was executed.

## 1. What the collection holds

Three sub-collections: `[LUT_HST]_FIRI` (five data sets), `[LUT_HST]_3AMB` (one) and
`[LUT_HST]_Code` (empty). Ten files, 25,716,937 bytes in total:

| Data set (DOI 10.7910/…) | Licence | File | Size | Content |
|---|---|---|---|---|
| FIRI_OD (DVN/PQ7GV4) | CC BY 4.0 | `[LUT_HST]_FIRI_OD_Rotational_test.mat` | 24.0 MB | One 14.3 s record, "0–300 rpm with LQG controller" |
| | | `[LUT_HST]_FIRI_OD_Liftup_test.mat` | 1.3 MB | Lift-up from the touchdown bearings, experiment and simulation |
| FIRI_MD (DVN/YBDYCV) | CC BY 4.0 | `[LUT_HST]_FIRI_MD_data.mat` | 6 kB | Reduced rotor-AMB model: Am, Bm, Gm, Ca, Cs, Ta, Ks, Ki, wb |
| FIRI_CD (DVN/UMYVZJ) | CC BY 4.0 | `[LUT_HST]_FIRI_CD_LQGdata.mat` | 11 kB | LQG controller (MATLAB `ss`) |
| FIRI_DF (DVN/Y7HSTK) | CC BY 4.0 | four `.mlx` files | 450 kB | Text descriptions: model, PID controller, lift-up plotting script, identification metadata |
| FIRI_ID (DVN/OJ2WDL) | CC0 1.0 | `LUT_HST_FIRI_AXIAL_ID` (.csv/.tab) | 2 kB | Axial-AMB frequency response, 1–46 Hz |
| 3AMB_AXIAL_ID (DVN/EFBYV1) | CC0 1.0 | `LUT_HST_3AMB_AXIAL_ID` (.csv/.tab) | 2 kB | Axial-AMB frequency response of a second machine, 1–44 Hz |

The paper's abstract describes the content as "identification results, operational data, and design
data" for one machine, to support control, modelling and data-driven work. It is not a fault or
condition-monitoring benchmark.

**What is not in it:**

- no labelled fault classes, so no classifier was trained and there are no paper accuracies to
  compare against;
- no unbalance runs, no balancing data, and no tachometer or once-per-revolution channel;
- no rotor-drop or touchdown events (the lift-up is the reverse);
- no run above 300 rpm, so no critical-speed passage;
- no rotor material, density, dimensions, rated speed or temperatures. The model file holds only
  reduced matrices, and the rotor layout figure has no dimensions;
- not the radial identification data set that `DF_ID_metadata.mlx` describes (46 columns, excitations at
  the N-end and D-end x and y axes). The only identification data published are the two axial tables,
  and their units are not stated.

## 2. The rotation test (`fig_rotational_test.png`)

- **Channels.** Ten coil currents (positive and negative coil for D-end x and y, N-end x and y, and
  axial) and an axial position, all at 20 kHz. Four radial displacements (D-end and N-end, x and y) at
  2 kHz. The last four columns are exact duplicates of the displacements, exported for orbit plots.
  The time columns are in ms.
- **Bias and static load.** The bias current is 8.0 A on every radial axis (6.0 A axial). The vertical
  control currents (2.79 A D-end, 2.51 A N-end) times Ki = 26.08 N/A carry 138 N, which is 14.1 kg. The
  model's rotor mass is 18.56 kg, so the currents account for only 76% of it. The effective Ki, the axis
  orientation or the model mass is off, and anyone calibrating against these data has to resolve that
  first.
- **Speed.** There is no speed channel. Taken from the angle of the orbit, the speed ramps from about 95
  to 300 rpm in 2.7 s and then holds at 300 rpm (5th–95th percentile 295–304) for 11.5 s, giving 66
  revolutions in all. The D-end and N-end estimates agree to a median of 0.8 rpm.
- **Synchronous response.** At 300 rpm (5.0 Hz) the 1× amplitude is 67 µm (D-end x), 91 µm (D-end y),
  56 µm (N-end x) and 66 µm (N-end y). The 2× amplitude is 6–13 µm. Harmonics of the 5 Hz rotation
  stand more than 5× above the local floor up to 9×, and the odd ones up to 25× (125 Hz). With 1× and
  2× removed, the remaining displacement rms is 2.9–4.5 µm.
  - Over the ramp the 1× grows as speed^2.1–2.2. It keeps growing at constant speed: D-end y is 66 µm in
    the first revolution at 300 rpm and 91 µm at steady state.
- **The 1× is not a mass-unbalance response.** The 1× control current is 1.9–2.7 A per axis, which is
  50–70 N of AMB force per axis at 5 Hz.
  - Cancelling the negative stiffness at that orbit takes only Ks·x = 12–19 N (0.45–0.73 A).
  - Moving 18.6 kg on an 80 µm orbit at 5 Hz takes about 1.5 N.
  - With the bearing stiffness of about 0.40 MN/m at 5 Hz from section 4, an 80 µm orbit would need a
    mass eccentricity of about 3.5 mm. That is physically implausible.

  So the orbit is either target runout (out-of-roundness) that the controller chases, or a synchronous
  excitation particular to this test. The non-circular, faceted orbit shape fits runout. The collection
  documents neither, nor whether unbalance compensation was active.

## 3. The lift-up test (`fig_liftup.png`, `liftup_metrics.csv`)

The columns are time and the horizontal and vertical displacement at sensors 1 and 2, in µm. The
experiment was sampled at 2 kHz. The script text says "50 µs sample time", which is true only of the
simulation (20 kHz).

| | Rest on TDB (µm) | Rise 10–90% (ms) | Peak (µm) | Overshoot | Settling to ±5%, from the 10% point (ms) |
|---|---|---|---|---|---|
| Sensor 1, experiment | −530 | 15.0 | 129 | 24% | 75 |
| Sensor 1, simulation | −528 | 19.0 | 147 | 28% | 67 |
| Sensor 2, experiment | −494 | 15.0 | 42 | 8.5% | 47 |
| Sensor 2, simulation | −495 | 17.0 | 38 | 7.6% | 41 |

- **Touchdown-bearing radial clearance** is therefore about 0.50–0.53 mm. Both rest positions are
  vertical; the horizontal offsets at rest are −19 and +44 µm.
- **Simulation against experiment.** With the depositors' own 1.4145 s time shift, the RMSE between them
  is 19 µm (sensor 1) and 17 µm (sensor 2) over 2.1–2.4 s.
- **Use.** This is a clean, documented step response for validating a rotor-AMB model with gravity. It is
  not a drop test: the rotor starts at rest on the touchdown bearings and does not rotate.

## 4. The shared model, closed with the published PID (`fig_rotor_model.png`)

**The model** (`FIRI_MD_data.mat`) is a 49-node Timoshenko beam, SEREP-reduced to 14 translational
DoFs: x and y at the AMBs (nodes 8, 41), the sensors (10, 38), the touchdown bearings (5, 44) and the
unbalance or thrust-disc node (33).

- Mass 18.56 kg.
- Free-free bending modes at 252, 514, 1204, 1970 and 2847 Hz.
- Ks = 208,670 N/m, Ki = 26.08 N/A, current-loop bandwidth 380 Hz.
- The `Gm` block is M⁻¹G: M·Gm, not Gm itself, is skew-symmetric.
- Structural damping is roughly stiffness-proportional, β ≈ 1.9 µs.

**The LQG controller** decodes as a discrete state-space model: Ts = 50 µs, 36 states, inputs r1–r4
(references) and y(5)–y(8) (the sensor DoFs), and outputs zr(1–4). Its observer contains the model's
253, 514, 1204, 1970 and 2847 Hz modes.

**Our reconstruction.** We closed the model with the DE and NDE PID, low-pass and lead/lag filters
listed in `DF_PIDcontrol.mlx`. The filter frequencies are taken as rad/s, and the integral term is left
out because no T_I is given. There is no sampling delay. Results:

- **Rigid-body modes** at 45.7 Hz (ζ 0.47) and 46.3 Hz (ζ 0.71). That puts the rigid-body critical
  speeds at about 2,740–2,780 rpm, and they are well damped.
- **First bending mode** at 246–254 Hz with ζ ≈ 0.009–0.010. It meets the 1× line at about
  14,750–15,250 rpm.
- **Second bending mode** at 500–530 Hz (ζ 0.02), meeting the 1× line at about 30,000–32,000 rpm.
- **Two modes shaped by the controller filters**, at 180 Hz (ζ 0.19) and 282 Hz (ζ 0.08), meet the 1× line
  at about 11,000 and 17,000 rpm.
- **Stability.** The minimum damping ratio stays at 0.009 from 0 to 40,000 rpm, with no instability.
  The model has no cross-coupled or rotating-damping terms, so it cannot show the internal-damping
  instability examined in `../rotordynamics-ross/` and `../theory/`.
- **Sensitivity peak** is 13.3 dB (maximum singular value) at 246 Hz: 7.1 dB on the DE axes and 12.5 dB
  on the NDE axes. On ISO 14839-3 that is zone A for DE and zone C for NDE. These are idealized
  figures, and sampling, delay and sensor filters would lower the real margins. The collection does
  not include the measured sensitivity functions that would confirm them.
- **Bearing coefficients per bearing** (`amb_effective_coeffs.csv`):
  - at 5 Hz, k ≈ 0.40 MN/m and c ≈ 1.9–2.1 kN·s/m;
  - at 30 Hz, k ≈ 0.53–0.54 MN/m and c ≈ 1.7–2.0 kN·s/m;
  - at 100 Hz, k ≈ 1.1–1.9 MN/m.
- **Air gap.** For a differentially driven AMB, Ks/Ki = i0/g0. The logged bias of 8.0 A then gives
  g0 = 8.0 × 26.08 / 208,670 = 1.00 mm, which is twice the touchdown clearance. ROSS's
  `MagneticBearingElement` (ross 3.0.0: g0, i0, ag, nw, alpha, kp_pid, kd_pid, ki_pid, or
  `controller_transfer_function`) asks for exactly these quantities.

## What this can and cannot do for an alloy-design lab

- **It contains no material variation and no material information at all**: no alloy, density,
  modulus, damping capacity or temperature. It cannot rank alloys or test whether a metallurgical
  change reduces vibration.
- **It can calibrate the rotor-bearing side of our models.** It gives a complete, real AMB set: Ks, Ki,
  bias, air gap (inferred), current bandwidth, the PID structure and gains, a validated lift-up response
  and a reduced rotor with five bending modes. That is enough to replace the guessed AMB stiffness in
  `../rotordynamics-ross/` with a measured-machine controller, or to check our closed-loop code against
  the depositors' lift-up simulation.
  - It cannot calibrate a flywheel rotor itself. The FIRI rotor is an 18.6 kg high-speed machine rotor,
    not a disk-dominated flywheel, and its geometry and material are not given, so ROSS can only reuse
    the reduced matrices or fit a substitute shaft to 18.56 kg and 252/514 Hz.
- **It cannot serve as an unbalance or dimensional-stability benchmark.** It has one 66-revolution
  run at 300 rpm with no phase reference and no known unbalance. Its 60–90 µm synchronous orbit is not
  a mass-unbalance response. Nothing is repeated over time, so drift such as creep growth or a
  balance shift from microstructural change cannot be seen. For unbalance, the Fraunhofer data in
  `../datasets-ml/` remain the better benchmark, and neither data set is a flywheel.
- **Verdict:** it is useful as an AMB-controller and model-validation reference: small (26 MB), openly
  licensed and well described. It is not useful for flywheel unbalance, critical-speed passage,
  touchdown or material-effect questions. What the issue needs is high-speed run-ups with a keyphasor on
  a flywheel rotor, and that will have to be measured or requested from the authors.
