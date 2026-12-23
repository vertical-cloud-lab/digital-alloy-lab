# Audit: desktop LPBF simulations cut down to fit a runner (issue 503)

**Answer.** All the desktop LPBF and feedstock-mechanisms simulations ran on a 4-core GitHub Actions runner,
usually on 1–2 shared cores, in seconds to about an hour each. Nothing besides DEM has run on ORC: the one ORC
brief, `fast-track/analysis/coupled/orc/BRIEF.md`, says "written, not submitted". Five cuts are big enough that a
full-fidelity answer could change a decision. Ranked:

1. **The melt pool rests on one analytic kernel.** Every process window (fast track, issue 390 at 300 W, issue
   450 at 200 W) comes from the Eagar–Tsai conduction kernel in `fast-track/process/meltpool.py`. That kernel has
   no fluid flow, no recoil, no powder and a fitted absorptivity A = 0.20. These windows set the laser, the spot,
   the speed, hatch and layer, which alloys open at 200 W, the keyhole margin behind the back-reflection limits,
   and the absorbed share that sets the build-time dwell.
2. **The purge time disagrees with itself.** The values are 3.1 min (3D CFD), 14.6 min (`ftctl`) and 13–31 min
   (the purge study).
   - All three are box averages to 1000 ppm, not 100 ppm.
   - The CFD is laminar on 35,374 cells, with Courant numbers up to 30. It ran 3.5 min and extrapolated the rest.
   - `ftctl` is a well-mixed model slowed by a factor of 3, and it purges at 27 L/min, not 20.
   - The study is a well-mixed model with a 2–5× placeholder penalty.

   `ftctl`'s timeout, argon use and the diffuser/vent ports (parts.csv G9) rest on it.
3. **Nothing models part-scale distortion.** No simulation covers plate bow, residual stress or curl. The 104 mm
   T3 bar ends are the untested recoater-crash case. Only stiffness bounds exist: 1.15–2.0 N per 30 µm of blade
   lift, and 3.09 N·m on the stage for a 25 N crash against its 3.0 N·m limit.
4. **The cross-flow shear margin comes from steady RANS.** The over-bed shear comes from steady k-ω SST, with a
   2D sweep for the nozzle Pareto. The T3 peak shear is 0.121 Pa (simulated), against a 0.118 Pa powder pick-up
   band (estimate). Instantaneous peaks from LES would settle whether 86–110 L/min lifts powder. Spatter tracks
   have no turbulent dispersion.
5. **The bed thermal transients are truncated and layer-averaged.** They cover 110 of 333 layers (Ø40) and 24 of
   366 (T3). The dwell, and so the 5.5–11 h T3 build time, rides on the absorbed share A = 0.3–0.6, which is
   unmeasured. A better A comes from item 1, not from a finer thermal mesh.

Lower: microstructure (Scheil, Kou index and the cooling rates from `fd_check.py`), the window and thermal lens,
frame modes and drift (their uncertainty is joint stiffness and room temperature, which needs measurement more
than compute), and the 0-D leak budget. DEM is left to issues 501 and 502.

**What this session reruns on ORC** is items 1–4 plus microstructure. Item 5 is updated from item 1's absorbed
share. The open solvers for VOF melt pools, variable-density species and FE mechanics are CPU codes, so those run as
CPU arrays on `m12` (zen3, 128 cores a node). The L40S GPUs (`m13l`) run ExaCA with Finch, a GPU heat transfer
code coupled to a cellular automaton, for microstructure.

Labels used below: **simulated** (a solver's output), **model** (an analytic or 0-D result), **estimate**
(an assumed input or a hand number), **measured**. Paths are relative to `desktop-lpbf/` unless they start
with `feedstock-mechanisms/`. Costs are core-hours (core-h) or GPU-hours (GPU-h). They are estimates made with
the repo's measured OpenFOAM rates (3.6–6.7 × 10⁻⁶ core-s per cell-iteration for steady RANS, 1.9 × 10⁻⁵ core-s
per cell-step for the buoyant species solver) unless marked otherwise.

## Ranked list

"Sens." is how much a better answer could change a decision.

| Rank | Simulation | Method and resolution now | Cut to fit compute | Decisions resting on it | Full-fidelity version and cost (estimate) | Sens. |
|---:|---|---|---|---|---|---|
| 1 | Melt pool and process windows (`fast-track/process/meltpool.py`, `fast-track/analysis/configurations/process_model.py`, `process_window.py`, `pareto/process/`, `200w-induction/models/meltpool_200w.py`) | Eagar–Tsai Gaussian surface source on a half-space, 1,200-point τ grid; maps over 100–400 W and 0.1–3 m/s; criteria: King ΔH/h_s = 30 (keyhole), Tang (lack of fusion), L/W > π (balling) | "Eagar-Tsai has no latent heat, no Marangoni flow and no powder layer. One absorptivity covers both modes, so keyhole depths are underestimated" (`fast-track/process/README.md:769`); "The model has no keyhole physics"; the 76 µm spot is "an extrapolation in spot size"; A fitted to 15 published tracks (±17 % on width) | 300 W laser and the 110 µm defocused spot (issue 390); 255–261 W, 1.25 m/s, 0.10 mm hatch, 30 µm layer; the five-cube first-build ladder; which of 8 Al alloys open at 200 W (issue 450); keyhole onset ≈ 310 W·√(v/1 m/s) at 76 µm, which feeds the back-reflection keep-out. Known miss: it calls Martucci's > 99 % dense 95 W sets lack of fusion (Tang 1.6–1.8) | Powder-resolved VOF melt pool with ray-traced Fresnel absorption, recoil and Marangoni (laserbeamFoam) on a DEM-style bed. 1.2 × 0.4 × 0.3 mm at 2.5 µm is 9.2 M cells, with Δt ≈ 50 ns (capillary and CFL limits), so 1 ms is 2 × 10⁴ steps, about 250 core-h per track. 9 alloys × 3 powers × 3 spots is about 20k core-h | **High** |
| 2 | Purge to 1000/100 ppm (`fast-track/analysis/cfd/make_case.py --kind buoyant`, `out/cfd/results.md` R3.3; `fast-track/control/ftctl/hw/sim.py:181-193` with `config.py:16-27`; `fast-track/fast_track.py:39-42,104-114`) | 3D transient `rhoReactingBuoyantFoam` (O₂, N₂, Ar), laminar, 35,374 cells (6–19 mm), Courant up to 30, 3.5 min run; `ftctl`: 0-D well mixed ÷3 with a 150 ppm leak floor; study: 0-D well mixed × 2–5 | CFD: coarse mesh "smear[s] the argon/air interface"; 3.5 of ~5 min run, the tail "extrapolated"; no mesh check; "A buoyant run through the port itself was not affordable"; the door vent "Not run"; species diffuse with Sc = 1 (D 30 % low). The 0-D penalties are placeholders ("until the O2 log of the first purge") | `ftctl`'s 14.6 min to 1000 ppm (simulated in `ftctl`), its 3600 s purge timeout and argon use (1.2 m³ per 2 mm build); the low diffuser plus high vent (parts.csv G9, not in the CAD yet); the analyzer on the vent line; the chamber Pareto's purge times | Transient 3D variable-density species with LES (WALE) at about 2 mm (about 3 M cells), Courant ≤ 1, 10 min of purge: 3 M × 6 × 10⁴ steps × 1.9 × 10⁻⁵ core-s ≈ 950 core-h per case; plus a mesh ladder, the 27 L/min flow and the door vent, 3–5k core-h | **High** for `ftctl`; Medium for the design |
| 3 | Plate and coupon distortion and residual stress | Not modeled. Only free expansion (≈ 1.4 µm/K of surface lift, "an estimate, not from the FE", `out/fea/thermal.md:288`) and stiffness models of the blade and piston (`pareto/bed-recoater/sim/fea/`) | "Not done: … thermal stress in the lid, window and plate" (`out/fea/struct.md:506`); "left uncoupled: … the plate stack's thermal stress" (`coupled/README.md:818`) | Whether T3's 104 × 13 × 11 mm bars curl into the blade; the 200 °C preheat being enough; the Tier B 500 °C reserve; the dwell | Thermo-elasto-plastic FE with element activation, about 10 layers per step: about 0.3–0.5 M elements, 40–120 core-h a case; a 6-case matrix (A 0.3/0.45/0.6, dwell on/off) is 200–700 core-h | **High** |
| 4 | Cross-flow over the bed, shear and spatter (`pareto/gas-cfd/`, `fast-track/analysis/cfd/` R3.2, `ft1t3.md`, `configurations/gas_*.py`, `gas_spatter.py`, `coupled/q3_gas/`) | Steady k-ω SST, 0.24–1.48 M cells (3D picks up to 1.45 M); the Pareto sweep is 76 points in **2D** (6–12k cells) with GP surrogates; spatter one-way in the steady field | "A time-averaged transient run was set up … but not run for lack of CPU time"; "The sweep is 2D" (3D peak shear 12–15 % higher); "A steady RANS model of unsteady jets … does not pin down" local values; spatter has "no turbulent dispersion" | 45 × 4 mm slot at 27 L/min (Ø40); T3's 120 × 4 mm slot at 86 L/min, and the Pareto pick of 128 × 5 mm at 100–110 L/min; air knife, hole rows and fans rejected; the shear margin (15–25 % to the 0.118 Pa pick-up band, estimate); window fouling by fume ("expect the slide to foul faster") | Wall-resolved LES of the slot jet over the bed, about 15 M cells, Δt 25 µs, 0.5 s of averaging: about 1k core-h per case. Spatter and fume as Lagrangian parcels and a scalar in the LES | **Medium–High** |
| 5 | Bed thermal transients and dwell (`fast-track/analysis/fea/ft_thermal.py`, `configurations/thermal_fe.py`, `pareto/process/thermal_pareto.py`, `coupled/q1_bed/`) | Own 3D linear-tet FE, 37–125k nodes, implicit Euler with a PI heater; laser as a uniform flux over the footprints | "the melt pool is not resolved"; no element activation; transients cover 110 of 333 layers (Ø40) and 24 of 366 (T3); "The absorbed share (30–60 %) is not measured", which doubles the dwell; mesh changes < 1 % | 6 × 50 W heaters and the HRP-600-24 supply; the +5 K dwell (T3 build 4.0 → 8.3–10.5 h); `ftctl`'s 225 °C fault | Leverage is through A (item 1), not resolution. A full 367-layer transient on the existing mesh is about 10–30 core-h | **Medium** (High through A) |
| 6 | Back reflection (`analysis/optics/back-reflection/`) | Kirchhoff physical optics on 1024² height maps plus 400–800 Monte Carlo rays per point; keyhole as a geometric paraboloid 35–280 µm deep (estimate) | Ideal f-theta (no lens prescription); pool and blast shapes are estimates | 30 mm lens-axis offset; 15 mm keep-out; 100 mm/s speed floor; 1° head tilt | Time-resolved keyhole surfaces from item 1 fed to the same trace: a by-product of item 1's runs plus about 1 core-h of tracing | High for laser safety; the BRDF and k need measurement too |
| 7 | Microstructure (`feedstock-mechanisms/scripts/scheil_powders.py`, `spec_window_scheil.py`; `200w-induction/models/kou_index.py`, `fd_check.py`) | pycalphad Scheil with the open MatCalc databases (24 samples per alloy); Kou index; steady moving-frame conduction (2–10 µm grid) for cooling rates | Classic Scheil (about 70 % balanced accuracy); "No Marangoni flow, evaporation or keyhole"; the 500-sample sweep (12–20 CPU-h) and phase field are "ready but not run" | 6061, 7075 and 2024 crack ("FT-1's 200 °C plate will not stop hot cracking"); cells 43–49 % coarser at the matched preheat | ExaCA on melt-pool thermal histories, run on GPUs with Finch: 1–5 GPU-h per alloy per condition | **Medium** |
| 8 | Window and thermal lens (`analysis/optics/thermal_lens*.py`, `configurations/thermal_window.py`, `coupled/q2_window/window.py`) | CalculiX CAX8 axisymmetric, layer-mean beam | "thin-plate 2D solves of layer 1 only"; the 9.53 mm window is "beyond the thin-plate model" | Replace sooted slides; never park the beam; coated slide | 3D transient FE with scan-resolved absorption: a few core-h per layer, which fits a runner | Low |
| 9 | Frame modes and drift (`fast-track/analysis/fea/ft_joints.py`, `ft_fixture.py`, `coupled/q4_structure/frame_drift.py`) | CalculiX modal, 97–447k nodes; linear thermoelastic drift, 139k nodes | Joint stiffness is "estimated"; the bed's growth is not in the drift model | Mode 1 at 33.7 Hz as drawn, 62 Hz with the g4b fix; hold the room to ±2 K | Bigger meshes would not help; a tap test and a room log would | Low (compute) |
| 10 | The coupled FT-1T3 RANS campaign (`coupled/orc/BRIEF.md`, `cases.csv`) | Ready-to-run ORC campaign: 57 steady RANS and preCICE jobs, a mesh ladder to 2.8 M cells | It is the ORC version of the runner's xcoarse and medium sweeps | Q1–Q4's answers (shear verdict, hold flows, slide temperature) | 173 core-h (216 with reruns), sized in `sizing.md` | Medium; item 4's LES covers its main question |
| 11 | 0-D leak budget (`fast-track/analysis/cfd/o2_budget.py`) | Analytic | Every input is an estimate | +5–10 mbar, ≥ 10 L/min during a build | Needs a measured leak rate, not compute | Medium (measurement) |
| 12 | Old and superseded models: the PR 266 low-profile chamber CFD (`analysis/cfd/`), PR 266 thermal modules (`analysis/thermal_module.py`, `thermal_laser.py`), spot scaling (`optics.md` §9) | SST on 0.17–0.44 M cells; CalculiX axisymmetric | Box-only geometry; 2D axisymmetric | Superseded by the fast track | — | Low |

DEM (powder spreading, the doser line, the feed piston and the slit studies) is inventoried in the section on
powder and mechanisms below. It is not rerun here: issues 501 (DEM calibration) and 502 (FT-1 spreading in 3D)
cover it.

## Why the three purge times disagree

All three numbers are the time for the **box average** to fall from air to **1000 ppm** O₂, the threshold at
which `ftctl` allows a layer to start (`config.py`: `o2_start_ppm = 1000`). All three are for the FT-1 Saginaw
box, which holds about 23.5 L of gas.

| | 3.1 min | 14.6 min | 13–31 min |
|---|---|---|---|
| Where | `fast-track/analysis/out/cfd/results.md` R3.3, copied into `fast-track/README.md`, `pareto/chamber/README.md:34`, `pareto/front/space.py:565` | `fast-track/control/README.md:51` | `fast-track/README.md:826-830`, `fast_track.py purge()` |
| Method | 3D transient, variable density (argon is 1.39× denser than air), laminar, 35k cells (simulated) | 0-D well mixed toward a leak floor: C = C_ss + (C₀ − C_ss)·exp(−Qt / (3.0 V)) (model) | 0-D perfect mixing × 2–5 (model; the 2–5 is "a placeholder until the O2 log of the first purge") |
| Flow | 20 L/min in a 40 × 40 mm diffuser low on the left wall, out a 40 × 20 mm vent high on the right wall (neither is in the CAD) | 27 L/min: once-through mode maps `ARGON` to `build_flow_Lpm`, not `purge_flow_Lpm` = 20 | 20 L/min |
| Leaks | None | Floor of 150 ppm (estimate) | None |
| To 100 ppm | ≈ 4.9 min (extrapolated) | Never: the floor is above 100 ppm | 18–45 min |

They differ for four reasons:
- **Displacement against mixing.** In the CFD, argon fills the box from the floor and displaces the air, about
  2× faster than perfect mixing (`pareto/chamber/out/purge0d.md` fits k = 0.483). The two 0-D models assume mixing
  is 2–5× slower than perfect. That is a factor of about 6.
- **Different flows.** `ftctl` purges at 27 L/min, not 20.
- **The CFD's ports are assumed, not drawn.** Purging as drawn, through the slot nozzle and out the collector,
  gave 33–50 min to 1000 ppm in round 2's non-buoyant runs.
- **Only `ftctl` has a leak floor.**

The full-fidelity rerun is `hifi/purge/`.

## Inventory by area

### Gas flow, purge and chamber CFD

Repo-wide, the CFD used OpenFOAM v2406 (`opencfd/openfoam-run:2406`), on 2 shared cores of the runner.

| # | Simulation | Method and mesh | Cut (repo's words where given) | Ran | Decisions | Full version (estimate) | Sens. |
|---|---|---|---|---|---|---|---|
| G1 | PR 266 low-profile chamber cross-flow (`analysis/cfd/`, `gas-flow.md`) | Steady simpleFoam SST, 174–443k cells | "Every part is an axis-aligned box"; isothermal; slide purge "one flow (10 L/min), coarse mesh only" | 9–16 min a case | 180–250 L/min, perforated plates (superseded by FT-1) | LES, ~1k core-h | Low |
| G2 | FT-1 cross-flow, rounds 2–3 (`fast-track/analysis/cfd/`, R3.2) | Steady laminar and SST, 237,541 and 245,939 cells, 8 cells across the 4 mm slot | "A time-averaged transient run was set up … but not run for lack of CPU time"; one mesh; no spatter | About 15 min, 2 ranks | 45 × 4 mm slot at 27 L/min, 2.5 m/s: "No change needed" | LES, about 15 M cells, ~1k core-h | Low–Medium |
| G3 | Passive purge (round 2 §2.1) | Steady laminar, then `scalarTransportFoam` on the frozen flow, 32,743 cells | "Argon is given air's density here" | 2.5–4 min | Slot-only purge too slow → add a diffuser | Superseded by G4 | Low |
| G4 | **Buoyant purge** (R3.3, R3.6) | `rhoReactingBuoyantFoam`, laminar, 32,743–35,374 cells (6–19 mm) | Courant 15–30; tail extrapolated; door vent and port exhaust "Not run"/"not affordable" | 444 s to 27 min | **3.1 min**; diffuser and vent (G9); purge before heating | See rank 2 | **High** |
| G5 | O₂ leak budget (`o2_budget.py`) | 0-D | Analytic, inputs estimated | < 10 s | +5–10 mbar, ≥ 10 L/min | Measurement | Medium |
| G6 | Leak scalar on the cross-flow (R3.5) | SST plus 2 passive scalars | "Stopped before the box filled" | 1.5 GB cap | Exhaust analyzer reads conservatively | ~10 core-h | Low |
| G7 | Hot-bed cross-flow (R3.7) | `buoyantSimpleFoam`, 245,939 cells | Steady; no radiation; plume read at one iteration | 20 min | Slide fouls faster; 3.9 W convective loss | Transient plume LES, 1–2k core-h | Medium |
| G8 | FT-1T3 manifold (`ft1t3.md`, `post_t3.py`) | Steady SST, 0.21–1.48 M cells | "A steady RANS model of unsteady jets … does not pin down" local values; no GCI | Runner | MK-27e screens, MK-27f pin, 86 L/min | URANS/LES of the distributor, 1–3k core-h | Medium |
| G9 | Configuration study (`configurations/gas_*.py`) | SST, 0.23–1.55 M cells; spatter one-way, no dispersion | 1 core a case; T3 fine "cut to 650" iterations | Runner | FT-0 / FT-1 / FT-1V / T3 comparison | — | Low |
| G10 | Nozzle Pareto (`pareto/gas-cfd/`) | Half chamber, symmetry plane, SST; **2D** 76-point sweep (6–12k cells) with SAAS-GP surrogates; 3D picks up to 1.45 M | "The sweep is 2D"; "one pitch of an endless row"; coarser meshes "to fit the six hours" | 1–2 cores a case | 128 × 5 slot at 100–110 L/min (T3); 55 × 5 at 43–47 L/min (Ø40) | 3D sweep plus LES checks, 5–10k core-h | **Medium–High** |
| G11 | Argon fixes and loop (`fast-track/analysis/argon/`) | 2D center-plane SST plus two 3D coarse runs; loop analytic | 2D for ranking | ~10 min a batch | 3 mm slot rejected (0.144 Pa); loop 1.1–1.7 std m³ per build | 3D slot cases | Medium |
| G12 | Coupled Q2/Q3 gas (`coupled/q3_gas/`, `cht/`) | `buoyantSimpleFoam` SST, 86.5k–1.18 M cells; preCICE on xcoarse only | "The runner coupled the xcoarse gas only" | Fine mesh 54 min on 2 cores | "Buoyancy changes nothing"; slide purge cools a sooted slide ~30 K | The ORC brief, 173 core-h | Low–Medium |
| G13 | 0-D purge models (`fast_track.py purge()`, `ftctl hw/sim.py`, `pareto/chamber/sim/purge0d.py`, `budgets.py`, `analysis/seals/vacuum_purge.py`) | Analytic | — | Seconds | Purge table, `ftctl` timeout, chamber ranking | — | High (they disagree) |

### Melt pool, process windows, optics and microstructure

| # | Simulation | Method | Cut | Ran | Decisions | Full version (estimate) | Sens. |
|---|---|---|---|---|---|---|---|
| M1 | Eagar–Tsai windows | See rank 1 | See rank 1 | 0.15 s a pool | See rank 1 | See rank 1 | **High** |
| M2 | 3D conduction check (`200w-induction/models/fd_check.py`) | Steady moving frame, temperature-dependent k and c_p, latent heat; 2–10 µm grid graded to 1.5 mm | "No Marangoni flow, evaporation or keyhole"; property curves estimated | ~4 min | T₀* = (T_liq + 200)/2 holds within 5 %; pools 4–23 % smaller; cells 43–49 % coarser | AdditiveFOAM or Finch thermal history plus ExaCA, about 1,300 core-h or a few GPU-h | Medium |
| M3 | Plate thermal FE (`pareto/process/thermal_pareto.py`, `configurations/thermal_fe.py`) | Linear tets, 37–125k nodes; uniform flux | Absorbed share 30–60 % unmeasured | 72–1,707 s | +10 K limits (8.1 / 14.5 / 43.1 / 45.5 W); three bars in 5.5–11.1 h | Through A (rank 1) | Medium |
| M4 | Thermal lens | See rank 8 | | | | | Low |
| M5 | Back reflection | See rank 6 | | 30 s – 25 min | | | High (safety) |
| M6 | Spot and keyhole-number scaling (`optics.md:800-910`, `analysis/optics/beam_path.py`) | Gaussian ABCD, Gan Ke ∝ P/√(v r³) | Scaling only | — | The old 96 µm pick for 500 W | — | Low |
| M7 | Scheil and Kou index | See rank 7 | | 12–54 s a sample | | | Medium |
| M8 | Spatter tracking (`configurations/gas_spatter.py`) | One-way droplets in a steady SST field | "no turbulent dispersion", no collisions or cooling, assumed launch sets | Runner | Nozzle choice | In the rank-4 LES | Medium |
| M9 | `feedstock-mechanisms/scripts/droplet_model.py`, `analysis/thermal_laser.py`, `monitoring_optics.py`, `layer_light.py`, `pareto/process/telecentricity.py` | Lumped or geometric | Lumped by design ("no nucleation undercooling") | Seconds – 11 min | Atomizer droplet sizes, monitoring layout | — | Low |

The candidate alloys (from `200w-induction/models/alloys.py`) are AlSi10Mg, 6061, 7075, 2024, Al-Mg (a 5083 proxy
for Scalmalloy), 1100, Al-Ce and Al-Fe, plus 316L. 6061, 7075 and 2024 are the cracking-prone ones (Kou indices
4,848 / 4,152 / 3,309 °C, model). The planned spots are 76 µm in focus, 110 µm defocused (recommended) and
150 µm. The planned powers are 200, 300 and 400 W.

### Thermal and structural FEA

| # | Simulation | Method and mesh | Cut | Ran | Decisions | Sens. |
|---|---|---|---|---|---|---|
| T1 | Bed FE (`fast-track/analysis/fea/ft_thermal.py`) | 3D linear tets, 55.7k (Ø40) and 70–80k (T3) nodes, steady plus implicit-Euler transients with a PI heater | Uniform flux; no activation; 110 of 333 and 24 of 366 layers; box air prescribed; contact 2,000 W/m²K (estimate) | 1.5–20 min, 4 shared cores | Heater count, supply, PEEK spacers, box fan, 201.7 °C setpoint, dwell | **High** |
| T2 | Configuration sweep (`configurations/thermal_fe.py`, `thermal_table.py`, `pareto/bed-recoater/sim/thermal/thermal_scaling.py`) | Wraps T1; 39–125k nodes | One core; "stopped at its two-hour limit"; laser transients "did not run"; other plates scaled "an estimate" | 72–1,707 s | 14.5 W (Ø40) and 45.5 W (T3) for +10 K | **High** |
| T3 | Q1 column (`coupled/q1_bed/column.py`, `twoway.py`) | 2 lumped nodes plus a 1D fin, 367 layers | "Everything is layer-averaged" | Seconds | +5 K dwell mandatory: 4.0 → 8.3–10.5 h | **High** |
| T4 | Q1 3D bed (`q1_bed/bed_ccx.py`) | CalculiX C3D8, 26–29k elements, steady superposition | Built to 5.5 mm only; mechanical step is linear growth only | Minutes | Confirms T3 within ~10 % | Low–Medium |
| T5 | preCICE bed–gas (`coupled/precice/`) | Robin–Robin, 86.5k-cell gas | Densities × 0.01, steady answer only; xcoarse gas | 13–15 min | One-way coupling suffices | Low |
| T6 | PR 266 modules (`analysis/thermal_module.py`, `thermal_laser.py`) | CalculiX CAX8, 1 mm | 2D axisymmetric; laser time-averaged | 11–24 min | Superseded line; Tier B needs a steel or ceramic block | Medium |
| T7 | Window (`q2_window/window.py`, `thermal_window.py`) | CAX8 steady thermo-mechanical | Axisymmetric; layer-mean beam | Seconds | ≤ 1.62 MPa against 6.9 MPa; focus shift ≤ 0.074 mm | Low–Medium |
| T8 | Induction plate, chiller, box air, `mech_checks.py`, `safety_calcs.py` | 1 mm finite differences or lumped | Lumped by design | ≤ 224 s | CW-5000DI chiller; box air 39/71 °C | Low (box air Medium) |
| S1 | Frame modal (`ft_joints.py`, `ft_fixture.py`) | CalculiX modal, 97–447k nodes | Joints as springs of "estimated" stiffness | 25–335 s | 33.7 Hz as drawn, 62 Hz with the g4b fix | High, but needs a tap test |
| S2 | Frame drift (`q4_structure/frame_drift.py`) | Linear thermoelastic, 139k nodes | "the bed's own growth is not in it" | 206 s | 5 K room rise → 37 µm spot, 77 µm focus | Medium–High (room log) |
| S3 | Frame, lid, mast, cabinet, seals (`ft_struct.py`, `struct_cfg.py`, `analysis/fea/fea.py`, `ft_mast.py`) | C3D10, S8R, B32R; 16–281k nodes | Bonded joints; "SPOOLES on the 265,000-node lid passed 4.2 GB before it was killed" | Up to 1.5 h | 24 mm heater plate; door return ≥ 15 mm | Low–Medium |
| S4 | Hot-swap lug (`analysis/hotswap/hotswap_fea.py`) | Active-set contact | Uniform 200 °C plate; PCG after the 10 GB cap | Runner | L75 lug safety factor 0.96/0.72 hot | Medium |
| S5 | Blade and piston (`pareto/bed-recoater/sim/fea/blade_fe.py`, `piston_fe.py`) | Quadratic tets, 47.6k and 142.3k elements | "All joints bonded… lower bounds on the compliance" | Runner | 1.15–2.0 N per layer of lift; 25 N crash → 3.09 N·m against 3.0 | Medium |
| S6 | Plate bow, residual stress, coupon curl | **Not modeled** | See rank 3 | — | See rank 3 | **High** |

Two inconsistencies turned up:
- `coupled/orc/BRIEF.md` says the xfine jobs take "about 6 h each on 8 cores", while `cases.csv` gives 7.47 core-h
  each, which is about 1 h.
- `fast-track/README.md` §3.5 says the heater plate is 28 mm, while the FE stack is 6 + 24 = 30 mm.

### Powder, mechanisms, robotics and feedstock

Outside DEM, most of these cuts are guessed constants (damping, a damper rate, a droplet's ejection speed, an open
thermodynamic database), not missing compute. Each full version costs 20 core-h or less, except droplet phase
field and a 3D atomization flow simulation. The runner's limit is written down in
`analysis/rerun_all.sh:3`: "the runner has 4 cores and 15 GB; one run on this branch died of OOM with several
simulations at once".

| # | Simulation | Method | Cut | Ran | Decisions | Full version (estimate) | Sens. |
|---|---|---|---|---|---|---|---|
| P1 | Scheil and equilibrium (`feedstock-mechanisms/scripts/scheil_powders.py`) | pycalphad, open MatCalc databases, 1 K steps | Database, not compute: "Treat the NAB numbers as a qualitative phase sequence" | 45 s | Figure B freezing ranges | Thermo-Calc with back-diffusion, ≈ 2.5 core-h (the license is the cost) | Medium |
| P2 | Droplet cooling (`feedstock-mechanisms/scripts/droplet_model.py`) | 0-D ODE (`solve_ivp`), 180 cases | "No nucleation undercooling is modeled"; ejection speed "is unmeasured"; such models overpredict cooling 10–12× | Seconds | NAB cooling rates against the 10³ K/s β′ threshold (no hardware decision) | Monte Carlo nucleation ≈ 2.5 core-h; 2D phase field ≈ 3 GPU-h a size | Medium |
| P3 | Spec-window Scheil sweep (`feedstock-mechanisms/scripts/spec_window_scheil.py`, `feedstock-mechanisms/orc/`) | Latin hypercube | 24 of 500 samples per alloy ("ready to run, not yet run on ORC"); minor elements left out | 15 min | NAB α fraction 0–0.16; ICP-OES moved up | 12–20 core-h (repo) | Low–Medium |
| P4 | 200 W induction models (`200w-induction/models/atomizer_powder.py`, `furnace_casting.py`, `kou_index.py`, `induction_em.py`) | Fits, lumped heat balances, closed-form Scheil, axisymmetric EM | Lumped by design | ≤ 27 s | Yield 53–60 g of 15–63 µm Al from 169 g; melt under argon only; the crack ranking | 3D atomization CFD 10⁴–10⁵ core-h (measuring the powder is cheaper) | Low–Medium |
| P5 | Whole-machine MuJoCo check (`analysis/mujoco_check.py`) | 0.5 ms step, ≤ 24 convex hulls a part | "Convex decomposition is coarse"; door drop with "contacts off" | 3,444 s | Door stop torque 13.4 N·m; piston force 5.12 N | ~10 core-h | Low |
| P6 | Door damper (`analysis/robot/door_mj.py`) | MuJoCo | Damper constant "an assumption" | — | 2.49 s stop with 6597K124 | A bench test | Medium |
| P7 | Robot operations (`analysis/robot/robot_ops.py`, `ops.py`, `cell.py`) | MuJoCo 2 ms; exact-mesh collision checks | No contact dynamics for the 40–158 N force steps | 1,614 s | Bayonet plate, build module out and overflow jar fail; 61.8 % of wrist-1 torque | Dynamic contact with pose perturbations, ~15 core-h | Medium |
| P8 | FT-1 robot access (`fast-track/feed-piston/mujoco/robot_access.py`) | Straight-line exits | Concave solids filled in; no planner | — | FT-1 can't be refilled by the robot through its door | The `ops.py` method, ~0.5 core-h | Medium |
| P9 | Doser gantry (`analysis/doser-line/gantry_mujoco.py`) | MuJoCo 20 µs | Bridge as hinge springs; ripple and damping assumed | — | 120 rpm and a 0.55–0.67 s settle | Bridge FE modes, 1–2 core-h | Medium |
| P10 | Hopper arm and motor (`analysis/powder/deposit/motor_mujoco.py`, `configurations/powder_motor_316l.py`) | RK4, 20 µs | Arm as three springs, powder a rigid lump, 3 % damping assumed | — | "No voltage does both jobs", hence pulse-then-stroke and the issue 422 feed piston | Shell FE of arm and hopper, 2–5 core-h (fits a runner) | **High** (an arm twice as stiff gives −292 to +421 µm, `powder-deposit.md:166`) |
| P11 | Recoat sequencing (`fast-track/feed-piston/mujoco/sequence.py`, `two-sided-recoat/layer_time.py`) | MuJoCo | "The parts are boxes" | — | 5.68 against 6.04 s a layer | — | Low |
| P12 | Pareto front (`pareto/front/evaluate.py`) | 316,851 designs plus NSGA-II; scores are lookups | Six toggles held fixed | ~4 min | The knee at $75,000 and 6.7 weeks | ~7.5 core-h | Medium |
| P13 | Room O₂ and dust (`safety_calcs.py`) | Perfect mixing; Kst 151 bar·m/s | No argon pooling at the floor; MEC "from memory" | Seconds | A 300 ft³ cylinder takes an assumed 30 m³ room to 15.3 % O₂ | Room release CFD ≈ 63 core-h a scenario | Medium (O₂) |

P10 is the one High item here, and it needs a better arm model (a few core-h on a runner), not ORC.

**DEM** (listed only; issues 501 and 502 rerun it). All of it ran on 1–2 runner cores with LAMMPS or LIGGGHTS, with
contact stiffness softened to 0.2–5 MPa against ~75 GPa.

| Item | Cut | Rests on it | Full version (estimate) | Sens. |
|---|---|---|---|---|
| `analysis/powder/dem_spread.py` | 3.8–9.4k grains; "absolute numbers as lower bounds" | 100 µm gap, 50 mm/s | ~600 core-h | Medium |
| `analysis/powder/deposit/calib.py` | Grains 4–8× real size; Hall cone "not run" | Cohesion 1 mJ/m², rolling friction 0.2 | Real size is ~4,000× the cost | High |
| `analysis/powder/deposit/hopper_dem.py` | 1 mm slice, grains 6× real size | 0.60 g a stroke | 13–40 GPU-h | High |
| `analysis/powder/deposit/spread_dem.py` | 12.9k grains, 1 MPa | Pulse and brake | 0.7–2.1 GPU-h | Medium |
| `pareto/bed-recoater/sim/dem/` | 1 MPa; grains 6× real size | Cord beats blade; 1.5 mm slit | ~1,600 core-h a case | High |
| `analysis/doser-line/dem/` | Parcels 11× real size | Ø10 tube, 120 rpm | ~21 core-h at 4× | Medium |
| `fast-track/two-sided-recoat/recoat_dem.py` | "softened… for speed" | Stay one-sided | Small | Low |
| `fast-track/feed-piston/dem/` | One layer | Chamber ≈ hopper | 640 core-h (repo) | Low–Medium |

The ORC job specs already in the repo (`feedstock-mechanisms/orc/`, `analysis/doser-line/orc/`,
`analysis/powder/deposit/gpu/`, `fast-track/feed-piston/cluster/`, `fast-track/analysis/coupled/orc/`) have not
run. `feedstock-mechanisms/orc/` fetches a branch, `claude/feedstock-prelim-20261215`, that is not on origin.

## What a full-fidelity pass costs, and where it runs

| Study (folder) | Solver | Hardware | Size (estimate) |
|---|---|---|---|
| `hifi/meltpool/` | laserbeamFoam (VOF, ray-traced Fresnel absorption, recoil, Marangoni), OpenFOAM v2506 in Apptainer | `m12`, 64–128 cores per track | ~250 core-h per powder-resolved track at 2.5 µm; a mesh ladder at 5 / 3.5 / 2.5 µm on the reference case |
| `hifi/microstructure/` | ExaCA with Finch (Kokkos/CUDA) | `m13l` L40S | 1–5 GPU-h per alloy and condition |
| `hifi/purge/` | `rhoReactingBuoyantFoam` with WALE LES, OpenFOAM v2506 in Apptainer, the repo's own geometry and case writer | `m12`, 128 cores per case | ~1k core-h per case at 2 mm |
| `hifi/crossflow/` | pimpleFoam LES of the slot jet, with spatter and fume | `m12` | ~1k core-h per case |
| `hifi/distortion/` | Thermo-elasto-plastic FE with element activation (CalculiX) | `m12` | 40–120 core-h per case |

The open solvers for VOF melt pools, variable-density species and FE plasticity have no GPU path, so the GPUs go
to ExaCA with Finch. Each study folder's README records what actually ran, its job IDs and its cost.
