# DEM calibration of the lab's powders at real particle size (issue 501)

> **Status, 2026-12-18 01:20 UTC: in progress** (ORC session 3, started 23:26 UTC on 2026-12-17).
> [`params/posterior_v1.json`](params/posterior_v1.json) rev 2 is in (AlSi10Mg at 1 MPa, packing and heap angle).
> Rev 3 adds the last five heap runs. The spreading sensitivity, the stiffness ladder and the lab lots' bulk maps are
> running on ORC. Every number below is labeled: *simulated* (this DEM), *measured* (lab data), *literature*,
> *model* (a formula) or *estimate*.

## The answer so far

**Which parameters.** Commercial gas-atomized AlSi10Mg (20–63 µm, the lab's reference powder), simulated at real
particle size with the full size distribution, in 3D, at E_sim = 1 MPa, fitted to its apparent density, tap density
and angle of repose (literature):

| parameter | median | 5–95 % | v0 prior range | pinned by |
|---|---|---|---|---|
| work of adhesion w (mJ/m²) | **0.40** | 0.19–0.66 | 0.02–2 | apparent and tap density, heap angle |
| sliding friction μ, particle–particle | **0.46** | 0.29–0.59 | 0.2–0.6 | heap angle (partly) |
| sliding friction μ, particle–wall | 0.41 | 0.22–0.58 | 0.2–0.6 | nothing yet |
| rolling resistance μ_r | **0.11** | 0.02–0.19 | 0.01–0.2 | heap angle, Hausner ratio (partly) |
| restitution e | 0.45 | 0.31–0.66 | 0.3–0.7 | nothing (and nothing needs it) |

*Simulated (GP emulators of 116 real-size DEM rows, MCMC) against literature targets.* ν and ρ are the real values;
E is softened to 1 MPa (below). The posterior predicts poured packing 0.536 (0.51–0.56), tapped packing 0.586
(0.57–0.61) and a heap angle of 33° (25–43°) against targets of 0.506, 0.599 and 32° *(simulated)*.

**How sure we are.** w is pinned: the data remove 92 % of its prior variance (in log w). Particle–particle friction
and rolling resistance lose a third of theirs; wall friction and restitution nothing. w and μ_r trade off
(posterior correlation −0.51): more rolling resistance with less cohesion fits nearly as well. μ_r leans to the top
of its v0 range; widening that range to 0.32 moves μ_r's median to 0.15 and w's to 0.35 mJ/m², so w is robust and
μ_r is not *(simulated)*. Four caveats:

1. **The targets are literature values for a commercial powder**, not measurements of our lots. Every lab lot keeps
   the v0 prior until it has its own apparent density, tap density and angle of repose (cheap tests below).
2. **These are effective values for E_sim = 1 MPa.** A softer contact is larger and dissipates more when it forms, so
   the same w sticks more at 1 MPa than at 70 GPa. Use them in 1 MPa runs (issue 502 runs at 1 MPa). The stiffness
   ladder (running) says how far bulk responses move between 1 MPa and 5 GPa at fixed w.
3. **The simulated tap test compacts less than the real one.** 20 taps at 3 g give a Hausner ratio of at most 1.13
   in the whole design box *(simulated)*; the vendor's numbers give 1.18 (1.09–1.24, *literature*) from a standard
   tap test, which taps until the volume stops changing. The fit carries a model-discrepancy term of 0.02 on each
   packing target for this, and still lands 0.03 above the apparent density.
4. **The DEM heap is small.** Its column is 1.3 mm tall; literature heaps are tens of mm, and cohesion steepens a
   small heap more. Above w ≈ 1 mJ/m² the 1.3 mm column doesn't collapse at all (63–69°) *(simulated)*. A heap-scale
   check at twice the size is running; until it is in, the heap target carries a 5° model discrepancy.

![Calibration design](figures/cal_alsi10mg_E1M.png)

*Simulated responses of the 64-point design against w, colored by rolling resistance; the band is the target ± 2σ
(measurement and model discrepancy). Packing falls and the heap steepens with w; at w > 1 mJ/m² the column stands.*

![Posterior](figures/post_alsi10mg_E1M.png)

*Posterior samples (v1 rev 2) over the v0 prior range (gray).*

**What changes from the old DEM** ([`powder-spreading.md` §3](../../powder-spreading.md#3-dem-liggghts-38-one-core),
LIGGGHTS 3.8 on one core):

| | old DEM (issue 260) | this calibration |
|---|---|---|
| cohesion | two bracketing levels, Γ = 0.2 and 1.0 mJ/m², not fitted | w = 0.57 mJ/m² (0.19–1.07), fitted to bulk density |
| contact law | SJKR, scaled so the pull-off force matches JKR | JKR itself (contact radius, pull-off 1.5πwR*, hysteresis), Mindlin tangential, capped rolling torque |
| size | 6 bins, 22.6–56.4 µm (fines below 20 µm cut) | the full measured distribution of each lot, 29–40 classes, down to 10–15 µm |
| domain | 0.4 mm periodic strip, 3,800–9,400 particles | 3D cups, columns and a 1 mm × 5 mm lane: 57k–165k particles per AlSi10Mg run, about 450k for the fine lot *(estimate)* |
| stiffness | 0.5 MPa (one 5 MPa check) | 1 MPa, with a ladder at 5 and 50 MPa (500 MPa and 5 GPa queued) |
| parameter search | none | Sobol designs, GP emulators, MCMC, Sobol sensitivity indices |

So the calibrated cohesion sits between the old two levels. The old "drier" case (0.2 mJ/m²) is near the bottom of
the 90 % interval and the "cohesive" one (1.0) near the top. The old DEM's conclusion that cohesion matters more
than the recoater settings stands to be tested by the spreading sensitivity (running).

## What to measure next (cheap tests)

None of the lab lots has a flow, density or repose measurement (`feedstock-mechanisms/data/evidence_map.csv`). The
emulators for three lots (9fxeqt, abc57t −63 µm, lo7ty1 −63 µm) are being built now, so each measurement below
turns into a posterior within minutes. In order of value:

| test | what it pins *(simulated Sobol indices)* | kit and cost | protocol |
|---|---|---|---|
| apparent density | w (total index 0.86) | 25 cm³ cup or a 10 mL graduated cylinder, a funnel, a 0.01 g balance; minutes, ~30 g of powder | ASTM B212 (Hall funnel) or B417 (Carney funnel, for powders that won't flow through Hall's 2.5 mm hole); 3 repeats |
| tap density | w (0.92); with apparent density, the Hausner ratio adds μ_r (0.47) | the same graduated cylinder, tapped by hand or on a cheap tapper | ASTM B527: tap until the volume stops changing, log the volume every 50 taps |
| column collapse | μ, μ_r (rev 2 will say how much) | a 3–6 mm ID glass tube on a glass plate, a phone camera on a macro clip | fill the tube to twice its diameter, lift it quickly (the DEM removes the wall at once), photograph the heap from the side. The DEM column is only 1.3 mm tall (32 D50), and cohesion matters more in a small heap, so the lab tube should be as small as is practical; a 3 mm tube filled 6 mm is about 1 M AlSi10Mg grains per parameter set, under an hour per set on one L40S *(estimate)* |
| rotating jar | dynamic friction and cohesion | a 50 mm glass jar, half full, on a roller at 2–10 rpm, phone video | read the dynamic angle and the avalanche size |

## How it works

**Contact model** (`sim/dem_multi.py`, a custom force model in Chrono DEM-Engine). Hertz normal elasticity with JKR
adhesion (work of adhesion w; contact forms at zero overlap and breaks at the JKR critical separation), viscous
damping from the restitution e, a Mindlin tangential spring with history capped by μ, and type-A rolling resistance
(a torque μ_r R* N against relative rolling). Two fixes made it stable for 10 µm grains at 1 MPa (session 3):

1. **Rolling torque cap.** The constant torque reversed a fine grain's spin by 1,000–10,000 rad/s in one step
   *(model estimate)*. It is now capped at the torque that stops the pair's relative rolling within one step.
2. **JKR-aware time step.** A large JKR contact (a/R ≈ 0.25 at w = 4 mJ/m² and 1 MPa) has a tangential spring that
   outruns 0.2 × the Rayleigh time. The step is now the smaller of that and 0.25/ω of the stiffest JKR contact: up to
   1.9× smaller at 1 MPa, and unchanged at 50 MPa and above *(model)*. A run that still diverges is re-run at half
   the step, at most twice.

**Real size.** Each powder's size classes come from its measured per-particle SEM sizes (7 lab lots, as atomized
and −63 µm), or from the vendor's specification for AlSi10Mg (log-normal model), in `psd/`. Particles are spheres;
rolling resistance stands in for shape and satellites.

**Superimposed parameter sets.** One GPU run carries K = 4 parameter sets as non-interacting copies that start from
the same particle positions (common random numbers), so differences between sets are differences in parameters, not
in packing luck.

**Tests.**
- *Pack:* pour into a cup (radius 12 D50, fill 20 D50), then 20 taps at 100 Hz and 3 g in chunks of 5, each
  followed by a 0.01 s settle → poured and tapped packing, Hausner ratio.
- *Heap:* fill a column (radius 16 D50, height 32 D50), remove the wall at once (column collapse) → flank angle.
- *Spread:* one pass of the FT-1 recoater (a Ø3 mm silicone cord: E 3 MPa, ν 0.45, μ 0.8, e 0.3) at a 80 µm gap
  and 40 mm/s over a 1 mm × 5 mm lane, dose factor 2.5 → layer packing, coverage, roughness, voids, size
  segregation, agglomerates.

**Calibration.** A 64-point scrambled Sobol design in (log w, μ_pp, μ_pw, log μ_r, e) per powder, test and
stiffness, plus 8 replicate rows with other seeds for the noise level. A Gaussian-process emulator (Matérn 5/2 plus
white noise) per response; MCMC (emcee, 40 walkers) with the v0 prior and a Gaussian likelihood whose variance adds the
target's uncertainty, the model discrepancy, the seed-to-seed noise and the emulator's own variance. `sim/calibrate.py`.

**Sensitivity.** Sobol first-order and total indices from the emulators (Saltelli sampling, Jansen estimators,
bootstrap ranges), `sim/sensitivity.py`. Spreading uses its own 128-point design in 8 dimensions (particle–particle
and particle–wall parameters separate).

## The powder-doser data

The powder-doser repo has the only flow measurements of these powders. They are used here as a consistency check,
not as calibration targets, for two reasons:

- **A real-size twin of the doser is out of reach.** Its tube (Ø21 mm bore, 10.4 mm pitch flight around an Ø8 mm
  core, about 8 turns) holds about 47 million AlSi10Mg grains *(estimate)*, days of GPU time per revolution.
- **The AlSi10Mg doser data hardly depend on cohesion.** At 30 rpm AlSi10Mg doses 48.9, 230.9 and 338.9 mg/rev at
  0, 22.5 and 45° tilt *(measured, n = 6 each)*. Normalized to 45°, that is 0.14 / 0.68 / 1, against 0.15 / 0.65 / 1
  for table salt, which is not cohesive *(measured)*. The tilt response is set by how full the flights run, not by the
  contacts, so it can't pin w or μ.

What the doser does show is the clogging of lot 9fxeqt (as atomized): 0.17 g/s for the first 7 s, then 0.011 g/s
as chunks block the exit, and nothing at 10–15° tilt *(measured)*. Its exit is an annulus 1.07 mm wide, which is
6.6 × 9fxeqt's volume D50 and 3.6 × its largest grains, against 26 × and 15 × for AlSi10Mg *(calc)*. Silo
experiments with spheres jam often when the orifice is below about 5 grain diameters
([Zuriguel 2005](https://doi.org/10.1103/PhysRevE.71.051303)), and agglomerates are larger still, so 9fxeqt's clog
is plausibly geometric as much as cohesive. A real-size DEM of the last few millimetres of the cone (about 44k–125k
grains of 9fxeqt, *estimate*) would separate the two; it is not in this session.

## Forces left out, with numbers

Per pair of equal 42 µm AlSi10Mg grains *(model, `params/posterior_v0.json` → `cohesion_estimates`)*: weight
1.0 × 10⁻⁹ N. Rough-surface van der Waals (10–200 nm asperities) 4 × 10⁻⁹ to 3 × 10⁻⁸ N, an equivalent w of
0.08–0.6 mJ/m². A capillary bridge at one 50 nm asperity 3.5 × 10⁻⁸ N. Both are folded into the one fitted w, so
humidity shows up as a larger w. Electrostatic image force 5.5 × 10⁻¹⁴ N at 10⁻⁶ C/kg and 5.5 × 10⁻¹² N at
10⁻⁵ C/kg; it reaches the weight only at 1.4 × 10⁻⁴ C/kg, which grounded metal powders rarely carry, so it is left
out. Smooth-sphere van der Waals (1.6 × 10⁻⁶ N) would be 1,600× the weight; the roughness is what keeps these
powders flowable at all.

## Running and still to come

- `posterior_v1.json` rev 2 (heap angle), then the stiffness ladder figure and the time-step check.
- Spreading sensitivity (Sobol) for AlSi10Mg, abc57t −63 µm (coarse) and lo7ty1 −63 µm (fine, irregular).
- Bulk maps of 9fxeqt (as atomized), abc57t −63 µm and lo7ty1 −63 µm → `posterior_v2.json`.
- A cross-check of the contact model in LAMMPS (GRANULAR package, which has JKR; LIGGGHTS 3.8 does not).

## Files

- `params/`: `posterior_v0.json` (the prior, per powder) and `posterior_v1.json` (calibrated; see its `revision`,
  `coverage` and `for_issue_502` keys).
- `targets/`: calibration targets per powder, with labels.
- `psd/`: size classes per powder (`sim/psd_prep.py`).
- `sim/`: the driver (`dem_multi.py`), designs (`campaign_cal.py`, `campaign_spread.py`), fitting
  (`calibrate.py`, `make_posterior.py`), sensitivity (`sensitivity.py`), figures (`figures.py`), and the ORC queue:
  `lane.py` workers claim lines of one append-only `tasks.txt`; `worker.sbatch` (4-GPU node), `worker1.sbatch`
  (1 GPU), `worker_sb1.sbatch` / `worker_sbL.sbatch` (preemptible standby P100 / L40S); `promote.py`, `reorder.py`,
  `requeue_failed.py`, `requeue_stale.py`, `dtcheck.py`, `qstat.py`.
- `runs/session2_smoke/`: session 2's debug, benchmark and smoke logs (node names removed).
