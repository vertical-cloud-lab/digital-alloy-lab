# Structure stream (issue 558): modal FEA to head-to-bed spot error, plus H1 and H2

**What ran.** The repo's gantry-on-bench model (`analysis/fea/ft_fixture.py`, CalculiX 2.24, C3D10, 12 mm frame / 25 mm bench
mesh, 30 modes) with the design as drawn on the anchored Global bench (g4b, B10 knee braces, MK-09 at 10.37 kg) as baseline.
Variants change one thing (`sims/structure/make_abl_fixture.py` patches the repo script into `abl_fixture.py`). ORC array
16499270 (m12, 8 cores, ~6 min each, 13 tasks); mesh check 16499473 (9/18 mm, 447k nodes). Each mode is converted to head-to-bed
spot error by base-excitation modal superposition (`random_response.py`): mass-normalized participation from a lumped mass
matrix, zeta 2 %, floor motion on x, y and z, spot error = in-plane head minus bed at the plate's center.

**Headline** (peak = 3 sigma of the in-plane error; VC-A floor 50 um/s, ISO office floor 400 um/s; first mode = first with the
spot moving by half the motion or more, the repo's own line). Labels: modes `simulated`, spot error `model`.

| Ablation | First head-vs-bed mode | Peak error, VC-A | Peak error, office | 23-40 Hz band, um per mg of floor |
|---|---|---|---|---|
| baseline (as drawn) | 33.3 Hz | 5.9 um | 47 um | 2.4 |
| S1 no 45-deg braces (8 base + 2 front knee) | 30.5 Hz | 6.3 | 50 | 2.2 |
| S1a base knee braces only | 33.0 Hz | 4.2 | 34 | 1.0 |
| **S1b front knee braces only** | **24.2 Hz** | **9.9** | **79** | 5.0 |
| S2 no foot plates and fender washers | 32.6 Hz (23.5 at share 0.4) | 6.5 | 52 | 3.8 |
| S4 relax_60Hz: as drawn vs a 60 Hz frame (welded steel, rigid base, 66.7 Hz) | 33.3 vs 66.7 Hz | 5.9 vs 4.4 | 47 vs 35 | 2.4 vs 0.07 |
| S6 generic bench (1 in. particleboard top, E 3.5 GPa) | 58.6 Hz (21.9 at share 0.4) | 4.0 | 32 | 1.7 |
| F1 half the screws (joints x 0.5; x 0.25 in the next row) | 33.0; 31.4 Hz | 6.8; 6.9 | 55; 55 | 3.3; 2.6 |
| F2 welded steel + 2 in. steel plate in the bench top | 54.7 Hz | 1.9 | 15 | 0.7 |
| F2b welded steel on the bench top | 50.6 Hz (35.4 at share 0.4) | 1.4 | 11 | 0.7 |
| H1 no bed heater, T25 vs T200 (issue 503, `simulated`) | | in-build curl 19.1 vs 14.3 um | 30 um layer: 0.64 vs 0.48 | after release: bow 0.88 vs 0.67 mm, bar curl 0.61 vs 0.47 mm |
| H2 no bed insulation, steel or Al standoffs (200 C bed, fan; `simulated`) | | heater +5.7 / +8.3 W on 108.7 W | piston stage 29.6 -> 30.1 / 30.4 C (rating 50), recoater stage 37.5 -> 40.3 / 41.3 C | rope metal: under 0.1 W |

**Reading it.**
- The as-drawn frame has a spot error of 2 um RMS at VC-A and 16 um at the office floor, 0.03 and 0.2 of the 76 um spot. Peak at the office floor is 47 um: inside the 76 and 110 um spots, over half the 76 um spot (38 um, the assumed limit).
- **The front knee braces (2 of the ten 30-2565 supports) are what holds the frame.** Removing them drops the first mode to 24 Hz and doubles the error (S1b). Removing B10's eight base knee braces does not hurt: the error falls by a quarter (S1a), the same as the repo's finding that B10 does not raise the head-against-bed mode. So the ten supports are not one decision: the base eight can go, the front two stay.
- S1, S2 and F1 raise the error by 7-17 %, inside the model's uncertainty (mesh 20 %, damping 2x).
- S4: the 60 Hz rule buys a 25 % lower RMS spot error from floor vibration (4.4 vs 5.9 um at VC-A), but 35 times less transmission of a floor tone in the fans' and pump's band. The repo has the forcing frequencies and no amplitudes, so that band is a transfer figure per mg, not a prediction. A rigid-base frame is the only one that clears 60 Hz, and it is an upper bound.
- S6: a softer, thinner top did not worsen the error here: its modes drop to 20-30 Hz, where head and bed ride together (share 0.42-0.45, under the 0.5 line). Not a benefit to bank: the line is fragile.
- F2: welded steel cuts the error to a third, but on this bench the best case is 54.7 Hz, under 60 Hz, as in fixturing.md.

**Acceptance limits.** Spots 76 um (IPG 5 mm beam; README, coupled/README Q4) and 110 um (the other spot size in the brief). The repo
has no vibration or spot-error limit; the nearest is `analysis/coupled/README.md` Q4, which reads 37 um of drift as half a spot.
**Assumed here:** peak error <= half the spot (38 um at 76 um). The 60 Hz minimum is `analysis/out/fea/fixturing.md` (round 3).
The repo has no floor spectrum (grep of fixturing.md, README, coupled/ for VC-, floor, um/s, PSD found none), so the generic
VC-A and ISO office velocities are used: 1/3-octave RMS velocity flat 8-80 Hz, constant acceleration below 8 Hz, out to 100 Hz.

**Checks.** Frequencies match fixturing.md: 7.14 kg 33.8 Hz (33.7 there), 10.37 kg 33.3 (33.2), welded steel on a rigid base 66.7 (66.9).
Mesh 9/18 mm: frequencies within 1 %, RMS error 20 % lower (1.57 vs 1.96 um). Damping: zeta 1 % raises and 4 % lowers every error
by about 1.5x and 0.65x (CSV notes); the ranking holds.

**Caveats.**
- Joint classes are the repo's estimates (3 kN m/rad bracket); F1 maps half the screws to half the joint stiffness, an assumption.
- ccx 2.24 failed ("add_bo_st") on mass elements at rigid-body nodes, so the head and the box are one point mass each on a spring (1e7 N/mm) to their rigid body, without their own rotary inertia (under 1 % of m r^2). Frequencies still match the repo.
- 30 modes (to about 200 Hz) hold 65 % of the mass, no residual-mode correction. Floor motion is equal in x, y and z (real floors are usually weaker horizontally: conservative). Scanner reaction and stage motion are not modeled.
- H2: the script fixes box air per case and pins the stage bodies, so stage temperatures are understated if the real box warms; the recoater stage is over 50 C in still air even as drawn (64-67 C); piston-stage numbers carry about 1 K of mesh noise.
- S2 models the post foot as a single-bracket joint (3 kN m/rad) straight on the maple, not the 5/8 in. plate. S1's "ten supports" are read as B10's 8 + the 2 front gantry knee braces (30-2565); the back knee braces (30-3030, 14014 pivots) stay.
- H1 is issue 503's runs (no new run); 30 um is a recoater-strike bound, not a repo limit.

Files: `structure_results.csv`, `summary.json`, `modal_json/` (per-case modes and participation), `fig1_spot_error.png`, `fig2_modes.png`,
`fig3_h1_distortion.png`, `h2/`. Scripts: `sims/structure/`. ORC outputs: `out/structure-modal/<case>/` (PROVENANCE.json), zstd archives in `structure/archive/`.
