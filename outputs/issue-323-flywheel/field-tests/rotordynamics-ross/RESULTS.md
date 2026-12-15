# ROSS rotordynamics field test (issue 323)

Can the alloy (composition, microstructure) change the vibration and stability of a solid-disk
flywheel rotor? This folder tests the open-source rotordynamics code
[ROSS](https://github.com/petrobras/ross) on the generic rotor in `../materials.json`.

## What was installed and run

- `ross-rotordynamics 3.0.0` (`import ross as rs`), Python 3.12.16, numpy 2.5.5, scipy 1.18.1,
  matplotlib 3.11.2, in the venv `/tmp/sci`. Importing ROSS prints REFPROP/CoolProp warnings,
  which don't affect anything here.
- Scripts (run from this folder with `OMP_NUM_THREADS=2 /tmp/sci/bin/python <script>`):

| Script | What it does | Writes |
|---|---|---|
| `ross_common.py` | builds the rotor, classifies modes, finds critical speeds | (module) |
| `task1_baseline_4340.py` | 4340 baseline: Campbell, criticals, log dec, ISO unbalance response | `baseline_4340.json`, `campbell_baseline_4340.csv`, `unbalance_baseline_4340.csv` |
| `task2_material_swap.py` | six alloys × two bearing sets | `material_swap.json`, `material_swap.csv`, `critical_speeds.csv` |
| `task3_internal_damping.py` | ROSS shaft damping vs a rotating-damping term added by hand | `internal_damping.json`, `internal_damping_logdec.csv` |
| `task4_validation.py` | hand-calculation checks | `validation.json` |
| `make_figures.py` | figures 1-4 | `fig1..fig4*.png` |

All scripts together take about 5 minutes. After a ~4-5 s warm-up on the first call,
`run_modal` takes ~15 ms for this 66-DOF model.

**Model.** 10 Timoshenko `ShaftElement`s (Ø 0.20 m, 0.1 m each, span 1.0 m, shear, rotary
inertia and gyroscopics on). At mid-span (node 5) sits a rigid `DiskElement` for the solid disk
(R 0.80 m, t 0.15 m): m = ρπR²t, Ip = mR²/2, Id = m(3R² + t²)/12. One isotropic
`BearingElement` at each end. Shaft and disk use the same alloy. Max speed is
ω_max² = 8σ_allow/((3+ν)ρR²) with σ_allow = 0.6σ_y. For 4340 that gives 538.9 rad/s
(5146 rpm). The operating band is 0.5-1.0 × ω_max (2573-5146 rpm).

For 4340: disk m = 2367.5 kg, Ip = 757.6 kg·m², Id = 383.2 kg·m², Ip/Id = 1.977. The whole rotor
is 2614.1 kg (shaft 246.6 kg), with Ip = 758.8 and Id = 404.4 kg·m² about the CG, so Ip/Id = 1.876.

**Approximations to keep in mind.**
- The disk is rigid, so disk plate modes and the disk-to-shaft joint flexibility are missing.
- The shaft is a uniform Ø 0.20 m all the way through. The real integral hub would make the
  central 0.15 m much stiffer, so this model is conservative (soft) for bending.
- The shaft volume inside the disk (37 kg, 1.6 %) is counted twice.
- Bearings have constant k and c: no AMB controller, no frequency dependence, no
  negative-stiffness term.

**Mode classification** (our own, in `ross_common.modes`):
- shaft strain-energy fraction E_shaft/(E_shaft + E_bearing) below 0.2 is rigid-body; 0.2-0.5 is
  bearing + shaft; 0.5 or more is shaft bending;
- the shape is symmetric (translational/cylindrical) or antisymmetric (tilt/conical) about
  mid-span.

We also recompute whirl from the eigenvector (amplitude-weighted orbit sense). It agrees with
ROSS on all 7 modes where ROSS gives a clear label. We had to recompute it because ROSS often
labels conical modes "Mixed" (see the ROSS verdict below).

## Task 1: baseline AISI 4340 (figures 1 and 3)

| | AMB (k 2e7 N/m, c 2e4 N·s/m) | Stiff rolling (k 5e8 N/m, c 2e3 N·s/m) |
|---|---|---|
| Modes at ~0 rpm | 19.17 Hz cylindrical (rigid, 5 % shaft energy); 24.50 Hz conical (rigid); 552.7 / 555.0 Hz shaft bending (95 %) | 64.56 Hz translational, shaft bending (57 % shaft energy); 82.4 Hz tilt (57 %); next ~800 Hz |
| Forward criticals, 0-6175 rpm | **1150 rpm**, cylindrical (log dec 0.36) | **3875 rpm**, translational shaft bending (log dec 0.0022), **inside the operating band** |
| Backward criticals | 861 rpm conical; 1150 rpm cylindrical | 2874 rpm tilt; 3872 rpm translational |
| First shaft-bending forward critical | 32,747 rpm (6.4 × max speed) | 3875 rpm (0.75 × max speed) |
| Forward-tilt frequency ÷ speed at 0.5 / 1.0 / 1.2 × max | 2.04 / 1.92 / 1.90 (tends to Ip/Id) | 3.12 / 2.34 / 2.23 |
| Lowest log dec in the band | 0.132 (backward conical at max speed); forward conical 0.25 → 0.16; cylindrical 0.36 | 0.0019 (all modes 0.002-0.003) |
| ROSS `run_critical_speed` (rad/s) | 90.2 B, 120.6 B, 120.6 F, then 3316 B, 3373 B, 3443 F or "Mixed"* | 300.9 "Mixed", 405.5 B, 405.8 F, then 4861 B, 4905 B, 5103 F or "Mixed"* |

\* The whirl label of the sixth critical came out "Forward" in two runs and "Mixed" in a third,
with identical inputs; the frequencies agreed to 5e-9.

**Forward conical mode.** ROSS shows the classic flywheel result. Because Ip/Id ≈ 1.9-2.0, the
forward conical (tilt) branch rises faster than the 1× line, at about Ip/Id × speed, so it is
never crossed with either bearing set. The backward conical branch is crossed (861 and 2874 rpm),
but synchronous unbalance on isotropic bearings does not excite it.

**Unbalance response** (ISO 21940-11, e_per = G/ω_max, static unbalance at the disk with
U = m_rotor·e_per; orbits are circular, |x| = |y| to 1e-7 µm):

| Grade | e_per | U | AMB peak disk amp / bearing force (at 1152 rpm) | AMB at max speed | Stiff peak (3875 rpm) | Stiff at max speed |
|---|---|---|---|---|---|---|
| G2.5 | 4.64 µm | 12.1 kg·mm | 40.7 µm / 777 N | 4.9 µm / 109 N | 6.9 mm / 1.46 MN (linear model; physically a rub/failure) | 11.1 µm / 2.36 kN |
| G1 | 1.86 µm | 4.85 kg·mm | 16.3 µm / 311 N | 1.96 µm / 43.7 N | 2.8 mm / 583 kN | 4.4 µm / 945 N |

On AMBs the rotor runs supercritical. It spins about its mass centre (amplitude ≈ e_per), and
each bearing carries about 3 % of the 3.5 kN (G2.5) unbalance force. On stiff bearings with
ζ ≈ 0.035 %, the critical in the band cannot be tolerated. The response is linear, so G1 is 0.4 × G2.5
everywhere.

## Task 2: material swap, fixed geometry (figure 2, `material_swap.csv`, `critical_speeds.csv`)

The rotor is the same in (a) and (b). Margin = (first bending critical − max speed)/max speed;
negative means the critical lies below max speed and has to be passed on run-up.
(a) uses the 4340 max speed (5146 rpm). (b) uses each alloy's own max speed from its own
σ_allow.

| Alloy | E/ρ (MJ/kg) | Own max (rpm) | Rotor mass (kg) | AMB cyl / con (Hz) | AMB 1st fwd crit (rpm) | AMB bending crit (rpm) | AMB margin (a) / (b) | Stiff 1st (bending) crit (rpm) | Stiff margin (a) / (b) |
|---|---|---|---|---|---|---|---|---|---|
| Mn-Cu M2052 | 7.45 | 2928 | 2414 | 18.70 / 23.95 | 1122 | 18,632 | +262 % / +536 % | 2498 | −51.5 % / −14.7 % (in own band) |
| 18Ni(300) maraging | 23.75 | 7016 | 2664 | 18.95 / 24.23 | 1137 | 31,279 | +508 % / +346 % | 3754 | −27.1 % / −46.5 % (in band) |
| Al 7075-T6 | 25.52 | 6063 | 936 | 30.64 / 39.10 | 1838 | 33,310 | +547 % / +449 % | 4501 | −12.5 % / −25.8 % (in band) |
| Ti-6Al-4V | 25.73 | 6378 | 1475 | 25.01 / 31.93 | 1501 | 32,946 | +540 % / +417 % | 4268 | −17.1 % / −33.1 % (in band) |
| AISI 4340 Q&T | 26.11 | 5146 | 2614 | 19.17 / 24.50 | 1150 | 32,747 | +536 % / +536 % | 3875 | −24.7 % / −24.7 % (in band) |
| Fe-TiB2 HMS | 32.21 | 3923 | 2481 | 19.74 / 25.23 | 1185 | 36,250 | +604 % / +824 % | 4155 | −19.3 % (in band) / **+5.9 %** (above own max) |

- **AMB, rigid-body modes.** These are set by bearing stiffness over rotor mass (and inertia).
  E hardly matters. Going from 4340 to Fe-TiB2 (E/ρ +23 %) moves the cylindrical mode +3.0 %, and
  +2.6 % of that is the lower density. Mn-Cu's E/ρ is 3.5 × lower, yet the mode drops only 2.5 %.
  The light alloys shift these modes most (Al +60 %, Ti +30 %) because their rotors weigh less.
  No forward critical falls in any alloy's band.
- **AMB, first bending critical.** It scales almost exactly with √(E/ρ): maraging 0.955 × 4340,
  against √ratio 0.954; Fe-TiB2 1.107 × against 1.111. It sits 3.6-9.2 × above max speed for every
  alloy, Mn-Cu included.
- **Stiff bearings.** The first critical is a shaft-bending mode (53-84 % shaft strain energy).
  It responds to the alloy: Mn-Cu −36 %, Al +16 %, Ti +10 %, Fe-TiB2 +7 %, maraging −3 % against
  4340. Shaft E, disk mass and the bearing stiffness in series all count, so alloys with equal E/ρ
  still differ (lighter rotor means a higher critical). It lands inside the operating band for 5 of
  6 alloys in (a). In (b), Fe-TiB2 is the only alloy that clears its own max speed (+5.9 %), and only
  because its low yield strength caps it at 3923 rpm.
- Higher strength raises the max speed (18Ni 7016 rpm, Fe-TiB2 3923 rpm). Running faster narrows
  the bending margin but leaves the AMB rigid-body picture unchanged.

## Task 3: internal (rotating) damping (figure 4)

**What ROSS 3.0 does.** Shaft damping is `ShaftElement(alpha, beta)`, which gives
`C = alpha*M + beta*K` (`shaft_element.py`, `ShaftElement.C`). It is added to the rotor damping
matrix, and the state matrix is `A = [[0, I], [-M^-1 K, -M^-1 (C + speed*G)]]`
(`rotor_assembly.py`, `Rotor.A`). `Rotor(alpha=, beta=)` does the same thing at rotor level.
Nowhere is there a speed-proportional circulatory (skew) stiffness. So all shaft and material
damping in ROSS acts in the stationary frame.

**Test A: built-in β on the stiff-bearing 4340 rotor.** ω₁ = 405.6 rad/s, and β = η/ω₁. The
forward translational log dec, from the critical up to 3 × critical:

| Shaft damping | β (s) | log dec at ω₁ | at 2ω₁ | at 3ω₁ |
|---|---|---|---|---|
| none | 0 | 0.00218 | 0.00218 | 0.00218 |
| η = 3e-4 (4340) | 7.40e-7 | 0.00272 | 0.00272 | 0.00272 |
| η = 0.03 (M2052-level) | 7.40e-5 | 0.0561 | 0.0561 | 0.0560 |

The log dec does **not** fall above the critical. It stays flat (+0.3 % to −0.2 % over 1-3 ω₁),
so ROSS's shaft damping always stabilises. Rotating-damping theory says the opposite: its
contribution to forward whirl changes sign above ω_n.

Two ROSS quirks showed up at η = 0.03:
- High FE modes become overdamped. `run_modal` sorts modes by damped frequency, so the overdamped
  modes (wd = 0) filled all 12 requested modes. The fix was `num_modes = ndof` plus discarding
  modes with wd ≤ 1e-6 or ζ ≥ 0.5.
- At 10 of 49 speeds below 0.6 ω₁, the near-degenerate forward/backward translational pair could
  not be told apart by whirl. Those speeds are left as NaN in the CSV.

**Test B: rotating damper added by hand.** The test case is the 4340 rotor on rigid bearings
(1e12 N/m), with ω_n = 534.5 rad/s. At the disk node we added an external damper c_e and a
speed-tabulated `BearingElement` with cxx = cyy = c_i, kxy = +c_i·Ω and kyx = −c_i·Ω. That is the
force −c_i(ż − iΩz) for spin x → y, which is ROSS's forward direction. c_i = 26,591 N·s/m, about
1 % damping ratio.

| c_e/c_i | Theory Ω_th = ω_n(1 + c_e/c_i) | ROSS forward log dec = 0 at | Error |
|---|---|---|---|
| 0.25 | 668.2 rad/s | 669.0 rad/s | +0.13 % |
| 0.5 | 801.8 rad/s | 803.0 rad/s | +0.15 % |
| 1.0 | 1069.0 rad/s | 1071.2 rad/s | +0.20 % |

With the cross-coupling sign flipped, the backward mode goes unstable instead (at 667.3, 800.6 and
1066.9 rad/s), which confirms the sign convention.

**Verdict.** ROSS 3.0 cannot capture internal-damping instability natively, and its
`ShaftElement(beta)` damping will always look stabilising. A Jeffcott-type rotating damper can be
added by hand, as above, and then reproduces the classical threshold to 0.2 %. A full
distributed version (a circulatory matrix built from the shaft K, including the rotational DOFs)
would need custom code on top of ROSS's matrices. We did not do that here.

## Task 4: validation against hand calculations (`validation.json`)

**(a) Jeffcott check**: rigid bearings (1e12 N/m), mid-span disk, k = 48EI/L³ = 7.728e8 N/m.

| Case | Hand (rad/s) | ROSS (rad/s) | Error |
|---|---|---|---|
| Massless shaft, Euler-Bernoulli: √(48EI/(L³m_disk)) | 571.34 | 571.23 | −0.02 % |
| + shaft mass (Rayleigh, 17/35 m_shaft) | 557.42 | 557.30 | −0.02 % |
| + shear (Timoshenko, Cowper κ = 0.886) and rotary inertia | 534.55 | 534.52 | −0.004 % |

The simple Jeffcott formula overpredicts the full ROSS model by **+6.9 %**. Shaft mass accounts
for −2.5 % and shear for −4.1 %. The disk's rotary inertia plays no part in this symmetric mode.
Mesh: 2, 3, 5, 10 and 20 elements per side give 534.527 → 534.525 rad/s, so the mesh is converged.

**(b) Rigid rotor on two springs** (AMB k, a = L/2, no bearing damping). The restoring moment of
two springs at ±a is 2ka² (= 1e7 N·m/rad), not ka²/2, so the tilt equation is
Id ω² ∓ Ip Ω ω − 2ka² = 0. This gives ω_f,b = (±IpΩ + √((IpΩ)² + 8 Id k a²))/(2Id). The
cylindrical mode is √(2k/m).

| Speed | Mode | Hand (rad/s) | ROSS, near-rigid shaft (E × 1e4) | ROSS, real 4340 shaft |
|---|---|---|---|---|
| ~0 | cylindrical | 123.70 | 123.70 (0.000 %) | 120.58 (−2.5 %) |
| ~0 | conical fwd / bwd | 158.19 / 156.31 | exact (0.000 %) | −2.5 % / −2.5 % |
| 0.5 ω_max | conical fwd / bwd | 550.50 / 44.92 | exact (≤ 0.001 %) | −0.1 % / −4.9 % |
| ω_max | conical fwd / bwd | 1035.06 / 23.89 | exact (≤ 0.001 %) | −0.1 % / −5.2 % |

Critical speeds against hand calculation:
- cylindrical: √(2k/m) = 123.7 rad/s (1181 rpm) by hand, 120.4 rad/s (1150 rpm) in ROSS;
- backward conical: √(2ka²/(Id + Ip)) = 92.7 rad/s (885 rpm) by hand, 90.1 rad/s (861 rpm) in ROSS;
- forward conical: none, since Ip > Id.

The 2.5-3 % gap is the shaft's flexibility in series with the AMB stiffness.

## ROSS verdict

**What works.**
- Installs cleanly (pip), and the Python API suits scripted parameter sweeps.
- Timoshenko elements, gyroscopics, Campbell, modal, critical-speed and unbalance analyses all
  work.
- It matches the closed-form results to ≤ 0.02 % (Jeffcott, Rayleigh, shear, rigid-rotor
  gyroscopics), and the mesh converges with only 2 elements per side.
- Speed-tabulated bearing coefficients make it extensible: that is how we added the rotating
  damper.

**Limitations.**
- No rotating (internal) damping: material damping is modelled as stationary, so the main
  stability effect of microstructure damping above the first critical cannot be predicted
  without custom terms.
- The disk is rigid: no disk or plate modes, no hub flexibility, no centrifugal stress or
  stress-stiffening coupling.
- Only isotropic linear materials; nothing for anisotropic CFRP rims or amplitude-dependent
  damping (M2052's η depends strongly on strain amplitude).
- This test used no AMB controller. ROSS has a `bearings/magnetic` module, which we did not
  exercise.

**Quirks and bugs we hit** (no crashes):
- `whirl_direction()` labels many conical/tilt modes "Mixed", even in `run_critical_speed`
  output (300.9 rad/s backward tilt). The disk node sits near the mode's nodal point, so we
  recomputed whirl ourselves. For some modes the label also changed between identical runs
  ("Forward" vs "Mixed" for 3443 and 5103 rad/s).
- With large stiffness-proportional damping, overdamped modes (wd = 0) fill the `num_modes` list
  that `run_modal` returns.
- The first `run_modal` call takes ~4-5 s.
- Importing ROSS prints REFPROP/CoolProp warnings.

## Answer to the material question (for this rotor)

- **On soft magnetic bearings, the bearings and the rotor's mass set the rigid-body modes, not
  the alloy's stiffness.** Changing E/ρ by +23 % (Fe-TiB2) or −71 % (Mn-Cu) moves the cylindrical
  and conical modes by only +3 % and −2.5 %, and most of those changes come from density. A 25 ×
  stiffer bearing moves the first mode 3.4 × (19 → 65 Hz) and turns it into a shaft-bending mode.
  Bearing stiffness outweighs the alloy's modulus by about two orders of magnitude.
- **Alloy modulus matters only for the shaft-bending modes.** These scale with √(E/ρ). On AMBs
  they sit 3.6-9.2 × above max speed for every alloy. Fe-TiB2's +23 % E/ρ buys +11 % in a margin
  that is already very large. 4340, Ti-6Al-4V and Al 7075 are within 2.3 % in E/ρ, and their
  bending criticals are within 1.7 %.
- **Density and strength matter more than modulus.** Density sets the rotor mass, and therefore
  the rigid-body frequencies and bearing loads. Strength sets the max speed. Fe-TiB2's low yield
  in `materials.json` cuts its max speed to 3923 rpm, which outweighs its stiffness benefit for
  energy storage.
- **Gyroscopics, not the alloy, keep the forward conical mode out of reach.** It is never crossed
  because Ip/Id ≈ 2 for a disk-type rotor.
- **Damping alloys need a model ROSS doesn't have.** If M2052-level damping (η ≈ 0.03) were in
  the rotating shaft, it would destabilise forward whirl above the first critical, because rotating
  internal damping does that. ROSS would wrongly show it as stabilising (Test A), and the
  hand-added term (Test B) shows the threshold falls to ω_n(1 + c_e/c_i). In a supercritical
  flywheel, high-damping alloys therefore belong in the stationary parts (bearing supports,
  damper rings), where they really do add damping.
