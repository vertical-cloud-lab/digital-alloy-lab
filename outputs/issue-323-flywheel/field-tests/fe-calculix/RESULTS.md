# CalculiX + gmsh field test: spinning flywheel disks (issue #323)

Can open-source FE reproduce the closed-form theory used to size flywheel disks, and what does it say about
alloy choice? This slice tests CalculiX (`ccx`) with gmsh meshes on three problems: rotating-disk stress (Lamé),
spinning-disk vibration (Kirchhoff plate + Southwell), and the thick baseline rotor for each alloy in
[`../materials.json`](../materials.json). All numbers below come from the scripts and result files in this folder.

## What was installed and run

| Tool | Version | Source |
|---|---|---|
| CalculiX CrunchiX `ccx` | 2.21 (Debian `calculix-ccx 2.21-1build1`, SPOOLES solver, ARPACK eigensolver) | apt |
| gmsh (Python API) | 4.15.2 | pip, venv `/tmp/sci` |
| numpy / scipy / sympy / pandas / matplotlib | 2.5.5 / 1.18.1 / 1.14.0 / 3.1.2 / 3.11.2 | pip, Python 3.12.16 |

No ccx Python wrapper was needed. [`fecommon.py`](fecommon.py) has the gmsh meshers, a deck writer and a fixed-width
`.frd`/`.dat` reader (about 60 lines). [`modal.py`](modal.py) has the modal runs, mode classification and the Kirchhoff
theory.

```bash
export OMP_NUM_THREADS=2              # ccx run dirs go to /tmp/fe323 (override with FE323_RUNROOT)
/tmp/sci/bin/python task1_lame.py            # axisymmetric stress vs Lamé, convergence, energy, K
/tmp/sci/bin/python task2_spinning_disk.py   # thin disk: speed sweep, Southwell, Campbell, Coriolis test
/tmp/sci/bin/python task3_thick_alloys.py    # thick baseline disk, 6 alloys, at rest and at own max speed
/tmp/sci/bin/python task4_cyclic_sector.py   # bonus: 15-degree cyclic-symmetry sector (static + modal)
```

`decks/*.inp.gz` are the final ccx input decks. To rerun one, `gunzip` it and run `ccx -i <job>`.
Runtimes were measured on 2 threads of a shared 4-CPU runner (load average 12–14 from other jobs), so they are
pessimistic. The large `.frd` and `.dat` files were left in `/tmp`.

## Task 1: rotating-disk stress, CalculiX vs Lamé

Baseline 4340 disk: R = 0.80 m, t = 0.15 m, E = 205 GPa, ν = 0.29, ρ = 7850 kg/m³, ω = 539 rad/s (5147 rpm).
The models are axisymmetric CAX8 (gmsh transfinite quad8) with `*DLOAD … CENTRIF, ω²` about the y axis, using the full
thickness and u_z = 0 on the mid-plane (exact by symmetry). The annular variant has a 0.10 m bore.

![σr, σθ vs r](fig1_stress_fe_vs_lame.png)

| Mesh (through-thickness × radial elements) | DOF solid / annular | Solid centre σr = σθ (MPa) | vs Lamé 600.25 | Annular bore σθ (MPa) | vs Lamé 1204.55 |
|---|---|---|---|---|---|
| CAX8 2 × 11 / 2 × 9 | 186 / 154 | 602.66 | +0.40 % | 1231.81 | +2.26 % |
| CAX8 4 × 21 / 4 × 19 | 606 / 550 | 601.76 | +0.25 % | 1219.33 | +1.23 % |
| CAX8 8 × 43 / 8 × 37 | 2 270 / 1 958 | 601.48 | +0.20 % | 1210.46 | +0.49 % |
| CAX8 16 × 85 / 16 × 75 | 8 566 / 7 566 | 601.41 | +0.19 % | 1206.89 | +0.19 % |
| CAX8 32 × 171 / 32 × 149 | 33 646 / 29 334 | 601.40 | +0.19 % | 1205.82 | +0.11 % |
| CAX6 free triangles, h = t/16 | 13 506 / 11 806 | 601.40 | +0.19 % | 1203.61 | −0.08 % |

- **Mid-plane agreement.** On the finest mesh, the largest |FE − Lamé| along the whole mid-plane is 0.20 % of the peak
  for the solid disk (σr and σθ) and 0.11 % for the annular disk. The rim hoop stress is 259.32 MPa (Lamé 259.08,
  +0.09 %). The annular bore hoop stress is 2.007× the solid-disk centre stress in Lamé, exactly
  2[1 + (1−ν)a²/((3+ν)b²)], and 2.009× in the FE.
- **The residual +0.19 % is real 3-D physics, not discretisation error.** The solid-disk centre converges to 601.39 MPa,
  not to 600.25. Solving the spinning thick disk exactly as a 3-D polynomial (sympy, in `task1_lame.py`) gives
  Δσr = Δσθ = ν(1+ν)ρω²(c² − 3z²)/[6(1−ν)], where c = t/2. This is the classical thick-disk correction (cf. Timoshenko
  & Goodier, *Theory of Elasticity*, the rotating disk treated as a 3-D problem). It is uniform in r: +1.13 MPa at the
  mid-plane and −2.25 MPa at the faces. On the axis, CalculiX matches Lamé plus this term to within 0.037 MPa at every
  z (601.39 at the mid-plane, 598.01 at the faces).
- **Where the thick disk departs from plane stress.** Through the thickness, σ varies by +0.19 % / −0.38 % of the centre
  stress. Near the rim, the polynomial solution meets σr = 0 only on average, so the FE shows a Saint-Venant boundary
  layer about one thickness deep (σz = −1.56 MPa at the rim mid-plane, σr at the rim ≤ 0.04 MPa). For t/R = 0.19 the
  plane-stress Lamé solution is therefore accurate to better than 0.4 % for sizing.
- **Bonus: a 3-D cyclic sector reproduces this** (15° C3D20R sector, `*CYCLIC SYMMETRY MODEL, N=24`, 23.8 k DOF). The
  bore hoop stress is 1203.06 MPa (−0.12 % vs Lamé), with a 5.3 MPa spread over θ that comes from nodal averaging on 7.5°
  elements.

**Stored energy and shape factor K = eρ/σmax** (e = E/m; σmax is the peak von Mises stress, which equals the peak
principal stress at both critical points):

| | Solid disk | Annular disk (a/b = 0.125) |
|---|---|---|
| mass, polar moment of inertia | 2 367.5 kg, 757.6 kg m² | 2 330.5 kg, 757.4 kg m² |
| peak stress at 539 rad/s, Lamé / FE | 600.3 / 601.4 MPa (centre) | 1204.6 / 1205.7 MPa (bore) |
| speed where the peak reaches 600 MPa (0.6 σy) | 538.9 rad/s | 380.4 rad/s |
| energy at that speed | **30.6 kWh, 12.9 Wh/kg** | **15.2 kWh, 6.5 Wh/kg** |
| K from Lamé / from FE | 0.6079 / 0.6067 | 0.3077 / 0.3074 |
| K closed form | 2/(3+ν) = 0.6079 (ν = 0.29); 0.6061 (ν = 0.30) | (a²+b²)/[(3+ν)b² + (1−ν)a²] = 0.3077; pin-hole limit 1/(3+ν) = 0.3040 (0.3030 at ν = 0.30) |

The textbook values check out. 0.606 is 2/(3+ν) at ν = 0.30. 0.305 matches a small finite bore (a/b = 0.1, ν = 0.30 gives
0.3054); the true pin-hole limit is 0.303. For a thin ring, e = v²/2 and σθ = ρv², so K = 0.5 exactly. A bore halves the
energy that can be stored at the same peak stress.

## Task 2: thin spinning disk, CalculiX vs Kirchhoff and Southwell

Validation disk: 4340 steel, outer radius b = 0.50 m, t = 0.010 m, clamped at r = a = 0.10 m (all nodes through the
thickness), free rim. The FE model is a full 360° C3D20R mesh: a gmsh r–z rectangle revolved in structured steps,
16 radial × 1 through the thickness × 96 around, 33.7 k DOF. It runs a `*STEP, NLGEOM / *STATIC / CENTRIF` step and
then `*STEP, PERTURBATION / *FREQUENCY` (20 modes) at Ω = 0, 100, …, 600 rad/s, taking 17–32 s per speed.

Nodal diameters n come from a Fourier fit of the mid-plane rim displacements. Nodal circles s come from sign changes
along the radius through the antinode, and are meaningful for flexural modes only. All n = 1–4 modes appeared as
degenerate pairs, with a split of at most 1e-8 Hz.

**Theory.** The Kirchhoff characteristic equation of the clamped–free annular plate (J, Y, I, K Bessel functions,
4 × 4 determinant) was solved in `modal.py`. As a check, the same code gives λ² = 10.2158, 21.2604 and 34.8770 for a
clamped solid plate (n = 0, 1, 2), matching Leissa, *Vibration of Plates* (NASA SP-160), Table 2.1: 10.2158, 21.26,
34.88. For a/b = 0.2 and ν = 0.29 it gives λ² (s = 0) = 5.171, 4.812, 6.478, 12.678 and 21.958 for n = 0…4, and
(s = 1) = 32.26, 34.51, 41.96, 55.44 and 74.25. No published table value was checked for this annulus. First-order
Southwell coefficients come from a Rayleigh quotient of the Bessel mode shape with the plane-stress membrane field of a
spinning annulus that has u_r(a) = 0.

| n | f₀ Kirchhoff (Hz) | f₀ FE 33.7 k DOF | f₀ FE 104 k DOF (24 × 2 × 128) | fine vs Kirchhoff | λn, FE fit (R²) | λn, Rayleigh theory | backward critical speed: FE fit / FE direct / theory |
|---|---|---|---|---|---|---|---|
| 0 | 50.75 | 51.01 | 50.79 | +0.09 % | 0.886 (0.9999) | 0.923 | none (no travelling wave) |
| 1 | 47.22 | 47.50 | 47.22 | +0.01 % | 1.253 (1.0000) | 1.272 | none, because λ₁ > 1 = n² |
| 2 | 63.57 | 63.64 | 63.43 | −0.22 % | 2.303 (1.0000) | 2.306 | **307.0 / 307.7 / 306.9 rad/s (2932 rpm)** |
| 3 | 124.41 | 124.12 | 124.04 | −0.30 % | 3.883 (1.0000) | 3.895 | 344.8 / 346.4 / 346.0 rad/s (3293 rpm) |
| 4 | 215.48 | 214.69 | 214.62 | −0.40 % | 5.868 (1.0000) | 5.896 | 423.8 / 424.7 / 425.9 rad/s (4047 rpm) |

The s = 1 family at rest (coarse mesh) is also within −0.47 % to +0.31 % of Kirchhoff (n = 0…3).

The Southwell relation ωn² = ωn0² + λn Ω² fits the FE data with R² ≥ 0.9999. The local slope between adjacent speeds is
constant to within ±0.3 % for n = 2–4 and ±1.4 % for n = 1. For n = 0 it drifts from 0.86 to 0.93, a mild
non-linearity, which is why the fitted λ₀ is 4 % below the first-order value.

Stationary-frame frequencies are f ± nΩ/2π. The backward wave stands still in the fixed frame at
Ω_cr = ωn0/√(n² − λn). The lowest critical speed is n = 2 at 2930 rpm, then n = 3 at 3290 rpm and n = 4 at 4050 rpm;
the three estimates in the table agree to within 0.7 %.

![Campbell diagram](fig2_campbell_thin_disk.png)

**`*COMPLEX FREQUENCY, CORIOLIS` test** at Ω = 400 rad/s, run after `*FREQUENCY, STORAGE=YES` (deck
`decks/task2_thin_disk_w400_coriolis.inp.gz`). It ran to completion and wrote complex eigenvalues, a MAC table and an
"EIGENMODE TURNING DIRECTION (F/B)" table, but also printed:

```
*WARNING in coriolissolve: not all requested
         eigenvalues found
         number of requested eigenvalues:          16
         number of eigenvalues found:          11
```

It returned one eigenvalue per degenerate pair: 85.882, 115.735, 176.552 and 264.456 Hz for n = 1…4, against 85.871,
115.711, 176.510 and 264.392 Hz without Coriolis, a shift of only +0.013 % to +0.024 %. No forward/backward split in the
rotating frame was resolved. That is consistent with Kirchhoff theory: Coriolis forces act on in-plane velocities only,
so transverse plate modes see them only through the small rotary-inertia terms. The forward/backward split that matters,
±nΩ/2π, is kinematic and had to be added in post-processing, because ccx results are in the rotating frame.

## Task 3: thick baseline disk (t = 0.15 m) for each alloy

The disk is b = 0.80 m and t = 0.15 m, clamped at the shaft radius 0.10 m (a rigid shaft). The full 360° C3D20R mesh is
10 × 3 × 48 (23.2 k DOF), run at rest and prestressed at each alloy's own maximum speed (solid-disk centre stress =
0.6 σy), 16–30 s per run. The CFRP hoop material was excluded because it is anisotropic and an isotropic disk model of
it would not be meaningful.

**Mesh check.** The cyclic sector models (task 4) give the following for 4340 at rest:

| Model | DOF | n = 0 | n = 1 | n = 2 | n = 3 | n = 4 |
|---|---|---|---|---|---|---|
| full 360°, 10 × 3 × 48 | 23.2 k | 240.25 | 188.64 | 309.58 | 662.21 | 1107.14 Hz |
| sector, 12 × 3 × 96-equivalent | 2.7 k | 240.12 | 188.44 | 309.54 | 662.19 | 1107.02 Hz |
| sector, 20 × 5 × 144-equivalent | 9.6 k | 239.72 | 187.90 | 309.43 | 662.15 | 1106.92 Hz |

The production mesh is within 0.4 % of the finest model. At 539 rad/s the full and sector models agree to within
0.08 %. The first in-plane mode, torsion at 228.4 Hz, sits between the n = 1 and n = 0 flexural modes.

**Kirchhoff is not adequate here** (t/b = 0.19): it over-predicts the FE frequencies by 5.6, 13.5, 7.2, 8.1 and 12.2 %
for n = 0…4.

![thick disk by alloy](fig3_thick_disk_alloys.png)

| Alloy | E/ρ (MJ/kg) | εy = σy/E | max speed (rpm) | f_rot,max (Hz) | n = 1 (lowest) at rest → at max speed (Hz) | n = 2 at rest → at max (Hz) | lowest critical (n = 2), rad/s | Ω_cr / Ω_max | (Ω_cr/Ω_max)·√εy |
|---|---|---|---|---|---|---|---|---|---|
| AISI 4340 Q&T | 26.1 | 0.49 % | 5146 | 85.8 | 188.6 → 208.7 | 309.6 → 335.1 | 1465 | 2.72 | 0.190 |
| 18Ni(300) maraging | 23.8 | 1.00 % | 7016 | 116.9 | 180.3 → 217.6 | 294.4 → 342.3 | 1391 | **1.89** | 0.189 |
| Ti-6Al-4V | 25.7 | 0.77 % | 6378 | 106.3 | 189.8 → 219.7 | 303.3 → 341.9 | 1424 | 2.13 | 0.187 |
| Al 7075-T6 | 25.5 | 0.70 % | 6063 | 101.1 | 188.4 → 215.8 | 302.8 → 338.0 | 1423 | 2.24 | 0.188 |
| Fe-TiB2 HMS (approx. props) | 32.2 | 0.23 % | 3923 | 65.4 | 209.0 → 219.9 | 344.8 → 358.4 | 1634 | **3.98** | 0.190 |
| Mn-Cu M2052 (approx. props) | 7.4 | 0.56 % | 2928 | 48.8 | 101.0 → 113.1 | 164.9 → 180.3 | 779 | 2.54 | 0.189 |

- **√(E/ρ) scaling holds.** Frequency ratios to 4340 are 0.951–0.958 for maraging (√(E/ρ) ratio 0.954), 0.98–1.02 for
  Ti-6Al-4V and Al 7075 (0.993 and 0.988), 1.106–1.114 for Fe-TiB2 (1.111) and 0.533–0.537 for Mn-Cu (0.534). The
  largest deviation over all modes and alloys is 2.5 % (Ti-6Al-4V, n = 0), which is the ν effect. The two-point
  Southwell coefficients are nearly alloy-independent (λ₂ = 2.21–2.24), because they depend only on geometry and ν.
- **No disk critical speed is near any alloy's maximum speed.** The lowest backward-wave critical speed is n = 2, at
  1.9× (maraging) to 4.0× (Fe-TiB2) the alloy's own maximum speed. The n = 1 backward wave never reaches zero (λ₁ ≈ 1.08
  > 1). The lowest disk mode is n = 1 for every alloy: 180–220 Hz for the structural alloys and 101–113 Hz for Mn-Cu,
  1.5–3.2× the rotation frequency at maximum speed.
- **The margin collapses onto one number.** Ω_cr/Ω_max·√(σy/E) = 0.189 ± 0.002 for all six alloys. The maximum speed
  scales as √(σy/ρ) and the disk frequencies as √(E/ρ), so the margin depends only on the yield strain (plus geometry
  and ν).
- **Caveat on the clamp.** The rigid clamp at r = 0.10 m ignores shaft and bearing compliance. The n = 0 and n = 1 disk
  modes couple to the shaft's axial and bending motion, so their values here are upper bounds; n ≥ 2 modes are
  self-equilibrated and unaffected.

## CalculiX verdict

**What works, and is validated:**

- Axisymmetric CAX8 and CAX6 elements with a CENTRIF static load match Lamé to 0.1–0.2 %. The remaining gap is the true
  3-D thick-disk term, reproduced to within 0.04 MPa.
- `*STATIC NLGEOM` CENTRIF followed by `*STEP, PERTURBATION *FREQUENCY` gives prestressed (stress-stiffened) modes
  correctly. Zero-speed frequencies are within 0.4 % of Kirchhoff, Southwell coefficients within 0.1–4 % of the Rayleigh
  theory, and critical speeds within 0.7 %. Every NLGEOM static step converged in 2 iterations.
- `*CYCLIC SYMMETRY MODEL` with `*TIE, CYCLIC SYMMETRY` works for both the static and the
  `*SELECT CYCLIC SYMMETRY MODES, NMIN=0, NMAX=4` modal runs, at rest and prestressed. It labels each mode with its nodal
  diameter directly and agrees with the full 360° model to within 0.1 %, at about a ninth of the DOF.

**Limitations and errors hit, quoted:**

1. Cyclic models do not allow SPCs on the dependent face:
   `*ERROR in cascade: the DOF corresponding to node 125 in direction 3 is detected on the dependent side of a MPC and a SPC`
   (with a similar error for the clamp, node 1 in direction 1). The fix is to drop dependent-face nodes from the
   boundary-condition sets.
2. `*COMPLEX FREQUENCY, CORIOLIS` runs, but returned 11 of 16 requested eigenvalues (see the warning quoted in task 2):
   one per degenerate pair, with no resolved rotating-frame split. Treat it as working but unverified for the gyroscopic
   splitting of plate modes. A spinning-shaft or in-plane-mode case would be needed to test it properly.
3. There is no Campbell diagram, critical-speed or nodal-diameter post-processing for full models; we scripted it from
   the `.frd` file. No `.frd` reader ships with ccx (we did not install pygccx or ccx2paraview). Our first mode
   classifier used a 1e-7 m node tolerance. Nodes from gmsh's revolve sit up to about 1e-6·b off the nominal radius, so
   it silently mislabelled the thick-disk modes until the tolerance was relaxed to 1e-5·b. Anyone reusing these tools
   should watch for this.
4. A harmless warning appears in every NLGEOM run: `*WARNING reading *STATIC: the minimum increment 0.0000000000000000
   is smaller then 1.e-6 times the step time; the minimum increment is changed`.
5. Two gmsh issues. Its hex20 node order differs from CalculiX C3D20, so `fecommon.py` reorders the mid-edge nodes
   geometrically; its quad8 order already matches CAX8. Revolving through 360° leaves a duplicate seam, which we merge.
6. Not tested: damping (`*MODAL DAMPING`), thermal loads, plasticity or overspeed, and composites.

## What this means for flywheel metallurgy

- **Energy is set by geometry and specific strength.** FE confirms K = 0.61 (solid) vs 0.31 (bored) to 0.2 %. A bore
  halves the storable energy (30.6 vs 15.2 kWh for this rotor at a 600 MPa peak), so it is worth having metallurgy that
  allows a solid, shaft-integral forging: through-hardenability and centre-line cleanliness in a 150 mm section. The peak
  stress sits at the centre of the mid-plane, which is also where a quenched forging is softest and most segregated.
  That property gradient matters more than the 3-D stress effect, which is only +0.19 % / −0.38 % through the thickness.
- **Stiffness-to-density shifts vibration only through √(E/ρ).** 4340, Ti-6Al-4V and Al 7075 give the same disk
  frequencies to within about 2 %. Fe-TiB2 (+23 % E/ρ vs 4340 with these values) raises them 11 %. Mn-Cu M2052 halves them, so it fits as a damper
  ring or bearing support rather than as the rotor body.
- **The critical-speed margin is a yield-strain property:** Ω_cr/Ω_max ≈ 0.19/√(σy/E) at fixed shape. Raising strength
  (maraging, εy = 1 %) buys energy (∝ σy/ρ) but cuts the disk-mode margin to 1.9×. High-modulus, moderate-strength
  Fe-TiB2 has a 4.0× margin but less energy. The alloy target is "higher E at a given σy/ρ", which is what TiB2 or
  other stiff-particle steels offer.
- **For the thick baseline rotor, disk (plate) vibration is not the limiting instability** for any alloy: the margins
  are ≥ 1.9× and Kirchhoff is off by 6–14 %, so 3-D FE is needed for numbers. Stability is a rotordynamic question
  (shaft E/ρ, bearings and damping, with η entering as modal damping ζ ≈ η/2), which this slice does not cover. Thin
  disks do hit backward-wave criticals inside the speed range (n = 2 at 2930 rpm here); there, the Southwell coefficient
  and damping decide.

**Approximations to keep in mind:** linear-elastic isotropic materials with nominal handbook properties (the Fe-TiB2 and
Mn-Cu values are flagged as approximate in `materials.json`); a rigid clamp at the shaft radius; no damping or
temperature; plane-stress Lamé and Kirchhoff theory as the closed-form references; first-order (Rayleigh) Southwell
coefficients; and two-point Southwell fits for the thick disks.

## Files

- Scripts: `fecommon.py`, `modal.py`, `task1_lame.py`, `task2_spinning_disk.py`, `task3_thick_alloys.py`,
  `task4_cyclic_sector.py`
- Results: `results/task1_*` (convergence, mid-plane profiles, summary with energy/K and through-thickness data),
  `results/task2_*` (rotating- and stationary-frame frequencies, all classified modes, Southwell fits, theory, Coriolis
  output), `results/task3_*` (per-alloy, per-mode table and summary), `results/task4_cyclic_sector.json`
- Decks: `decks/*.inp.gz` (final CAX8 stress runs, thin-disk modal and Coriolis runs, 4340 thick disk at max speed,
  cyclic sectors)
- Figures: `fig1_stress_fe_vs_lame.png`, `fig2_campbell_thin_disk.png`, `fig3_thick_disk_alloys.png`
