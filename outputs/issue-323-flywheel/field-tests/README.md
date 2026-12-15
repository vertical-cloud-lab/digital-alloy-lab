# Flywheel rotor: simulations, data sets, equations and ML models, field-tested

Issue [#323](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323), follow-up of 2026-12-04:
*identify simulations, data sets, and theories/equations on vibration analysis tied to microstructure
and composition; download, install and field-test them; animated visualization.*

All of it ran on the GitHub Actions runner on 2026-12-04 (4 CPUs, Python 3.12 venv). The common test case
is a **generic solid steel flywheel, not any vendor's design**: an AISI 4340 disk, Ø 1.6 m × 0.15 m,
2.4 t, on a 0.2 m shaft with a 1 m bearing span. Its centre stress reaches 0.6 σ_y (600 MPa) at
5,146 rpm (431 m/s tip speed), where it stores 30.6 kWh. It was run on active magnetic bearings
(k = 2×10⁷ N/m) and on stiff rolling bearings (5×10⁸ N/m). Alloy inputs are in [`materials.json`](materials.json).

![animation](animation/flywheel_field_tests.gif)

[MP4, 1280×720, about 97 s](animation/flywheel_field_tests.mp4) · script: [`animation/make_animation.py`](animation/make_animation.py)
(every scene reads the field-test outputs below)

## What the field tests say

The rotor's alloy has little effect on where the critical speeds fall. On magnetic bearings the
criticals are rigid-body modes, set by bearing stiffness and rotor mass, not modulus: Fe–TiB₂
(+23 % E/ρ) moves them **3 %**, and a 25× change in bearing stiffness moves them **3.4×**. Ti and Al
move them only because a rotor of the same size is 2–3× lighter. Shaft-bending modes scale with
√(E/ρ), which is nearly the same (24–27 MJ/kg) for steel, Ti, Al and Mg. Where metallurgy matters is how much energy the
rotor can hold, how long it lasts, and how well it **keeps its balance**. Ranked by size of effect on
the baseline:

1. **Strength/density sets the energy.** At the same size, 18Ni(300) maraging stores 58 kWh against
   31 kWh for 4340. But at its 1,140 MPa design stress the largest tolerable inclusion drops from
   √area 258 µm to 44 µm (Murakami).
2. **Cleanliness and inspection set the life.** Cycling between 50 % and 100 % speed, a 1 mm flaw at the
   disk centre bursts it after 2.7–3.7×10⁴ cycles in 4340 and 3.5×10³ in maraging (Paris law). Flaws
   under about 0.1 mm (4340) or 0.03 mm (maraging) do not grow.
3. **Dimensional stability is where metallurgy meets vibration.** 4340 quenched to 20 °C keeps about
   4.3 % retained austenite. If that transforms in service, the disk grows 0.46 mm in radius; at 10 %
   asymmetry that is a balance quality of **G8.3** (e·Ω = 8.3 mm/s; ISO 21940-11 grades run G1, G2.5, G6.3, …), against a G2.5 target. A −80 °C treatment brings it to G2.8,
   and a ≥500 °C temper removes most of it.
4. **Through-hardening limits the section.** 4340 has D_I ≈ 168 mm and through-hardens about 83 mm of
   plate in oil. On the 50 %-martensite criterion, a 150 mm disk passes only in 300M, or in 4330V with
   a violent water quench. NiCrMoV rotor steels such as 26NiCrMoV14-5 are designed to harden to bainite,
   which this criterion does not credit. The ASTM A255 factors were coded from memory and need checking
   against the standard.
5. **Thermal properties (α/k).** A 1 K difference across the shaft bows it 7.7 µm, which on its own
   is balance grade G4. For the same heat flux, Ti-6Al-4V bows 4.6× more than 4340 because of its
   low conductivity.
6. **Texture moves stiffness more than composition does.** In one bcc steel, in-plane E runs from
   181 to 234 GPa (−8 % to +5 % in frequency). An AM-type ⟨100⟩ build texture drops the axial modulus to
   140 GPa. A full-field FFT solve agrees with the Hill average to within 1 %.
7. **Specific stiffness.** Fe–TiB₂ high-modulus steel gives +21 % E/ρ and +10 % bending frequency. That
   matters only where shaft bending sets a critical: on stiff bearings the 4340 rotor has one at
   3,875 rpm, inside the operating band.
8. **Keep damping out of the rotor.** Damping that rotates with the shaft drives forward whirl above
   Ω_th = ω_n(1 + 2ζ/η). On lightly damped bearings, a Mn–Cu rotor (η = 0.03) goes unstable at
   1.67 ω_n; steel (η = 3×10⁻⁴) would need 68 ω_n. High-damping alloys belong in bearing supports and
   damper rings. To measure a steel's η ≈ 10⁻⁴, use a parametric fit (pyEMA) or a long ring-down:
   half-power peak picking on a 1 s hammer record reads 2–3.5× too high.

Edison's review comes to the same overall picture. Each link of composition → microstructure →
property has been validated on coupons, and property → rotor response on rotors, but **nobody has
closed the chain on a spinning flywheel**. No open flywheel spin-test data set exists, and no ML model
maps composition to damping.

## What was installed and field-tested

| | Tool / model (version) | Field test | Checked against | Verdict | Folder |
|---|---|---|---|---|---|
| Rotordynamics | **ROSS** 3.0.0 (Petrobras, Python) | baseline rotor: Campbell, criticals, log dec, G2.5/G1 unbalance, alloy swap | hand calcs: rigid-rotor gyroscopics exact; Jeffcott formula is 6.9 % high (shaft mass and shear, which ROSS includes) | **works**. It cannot show rotating-damping instability (damping is fixed in the stationary frame); added by hand, threshold within 0.2 %. `whirl_direction()` mislabels modes | [`rotordynamics-ross/`](rotordynamics-ross/RESULTS.md) |
| Structural FE | **CalculiX** 2.21 + **gmsh** 4.15.2 | spinning-disk stress, prestressed modes, 3-D cyclic sector | Lamé: +0.19 % solid, +0.11 % bore; Kirchhoff/Bessel ≤0.4 %; Southwell fits R² ≥ 0.9999 | **works**. `*COMPLEX FREQUENCY, CORIOLIS` ran but did not split forward/backward modes | [`fe-calculix/`](fe-calculix/RESULTS.md) |
| Rotor stability theory | Jeffcott rotor with rotating + stationary damping (SciPy) | threshold table, run-ups for steel vs Mn–Cu | eigenvalue sign change within ±0.1 % of the formula | **works** | [`theory/`](theory/RESULTS.md) |
| Damping theory | Zener thermoelastic, Snoek relaxation | rotor sections at 86 Hz | closed form | TED ≈ 10⁻⁸: **negligible** for rotor sections | [`theory/`](theory/RESULTS.md) |
| Fatigue / fracture | Murakami √area, Paris law with threshold (Barsom constants) | charge/discharge cycling, R = 0.25 | closed form | **works** (embedded penny crack, no residual stress) | [`theory/`](theory/RESULTS.md) |
| Texture → stiffness | **orix** 0.15 + pymatgen + Voigt/Reuss/Hill | Fe and α-Ti, 4 textures | single-crystal limits | **works** | [`materials-models/`](materials-models/RESULTS.md) |
| Full-field homogenization | **DAMASK** 3.1.0 (conda-forge) | 100-grain textured Fe | n/a | **installs, solver fails** at HDF5 result init on 3 builds (also on its own example) | [`damask/`](damask/RESULTS.md) |
| Full-field homogenization | Moulinec–Suquet FFT (written here) | same polycrystals | Voigt/Reuss/Hill of the same grains | **works**: within 1 % of Hill | [`damask/`](damask/RESULTS.md) |
| Composite stiffness | Hashin–Shtrikman bounds, Fe–TiB₂ | 0–30 vol % | measured 289–293 GPa at 30 vol % sits inside the 280–296 band | **works** | [`materials-models/`](materials-models/RESULTS.md) |
| Steel metallurgy | ASTM A255 D_I, Andrews M_s/Ae3, Koistinen–Marburger | 4340, 300M, 4330V, 26NiCrMoV14-5 | ±25 °C (M_s), ±20 % (D_I) | **works**; A255 factors to verify | [`materials-models/`](materials-models/RESULTS.md) |
| CALPHAD | **pycalphad** 0.12 + MatCalc `mc_fe` (ODbL) | 4340 equilibria | known Ae1/Ae3 | **works after a sanitizer** (7 kinds of TDB errors): Ae1 ≈ 670 °C, Ae3 ≈ 730–740 °C. Maraging: implausible (no Ni₃Ti) | [`materials-models/`](materials-models/RESULTS.md) |
| Precipitation | **kawin** | its Al₃Zr example | example output | runs; no open maraging mobility data | [`materials-models/`](materials-models/RESULTS.md) |
| ML potentials | **MACE-MP-0**, MACE-MPA-0, MACE-OMAT-0, **CHGNet** 0.3.0 | elastic constants of Fe, Ni, Al, Ti, TiB₂ | experiment | **not usable for 1–5 % alloying effects**: mean E errors 12–59 %; for bcc Fe from −65 % (CHGNet) to +28 % (MACE-OMAT-0); MACE-MP-0 calls α-Ti unstable, CHGNet bcc Fe | [`materials-models/`](materials-models/RESULTS.md) |
| ML on property data | scikit-learn RF / GBM | matbench steels, NIMS fatigue | Matbench leaderboard; Agrawal 2014 | GBM MAE 85.4 MPa (leaderboard best 75.5, MODNet 87.8); NIMS R² 0.984 (paper > 0.97) | [`datasets-ml/`](datasets-ml/RESULTS.md) |
| Modal testing / damping measurement | **pyEMA** 0.31 (LSCF), ring-down, half-power | synthetic hammer tests, η = 3×10⁻⁴ and 3×10⁻² | known damping | **pyEMA and ring-down within 2 %**; half-power is 2–3.5× high for steel on a 1 s record | [`vibration-ema/`](vibration-ema/RESULTS.md) |
| ML on vibration data | FFT + random forest / small NN | Fraunhofer unbalance rig | Mey et al. 2020: 98.6 % | 99.2 % binary, 78.6 % for 5 classes | [`datasets-ml/`](datasets-ml/RESULTS.md) |

## Data sets downloaded and analysed

| Data set | Source, licence | Size | What it showed |
|---|---|---|---|
| matbench_steels | Matbench v0.1 / Citrine, via matminer | 312 steels | All ultra-high-strength steels (stainless, maraging-type, Co/Ni). 4340 and 300M are **out of domain**; 18Ni(300) predicted at 1,518–1,561 MPa against 1,790–2,070 in handbooks |
| NIMS fatigue | Agrawal et al. 2014, [doi:10.1186/2193-9772-3-8](https://doi.org/10.1186/2193-9772-3-8), Additional file 1; NIMS data, not redistributed | 437 heats | Tempering temperature swings predicted fatigue strength by up to 132 MPa; the inclusion area fractions dA/dB/dC by ≤10 MPa. Dropping them leaves R² unchanged. The file has inclusion area fractions, not inclusion sizes, so it cannot test Murakami |
| Materials Project elastic tensors | de Jong et al. 2015, [doi:10.1038/sdata.2015.9](https://doi.org/10.1038/sdata.2015.9), CC BY 4.0 | 1,181 | Fe, Ti, Al and Mg have E/ρ of 24–27 MJ/kg; only Be (177) and ceramics such as TiB₂ (127) or SiC (137) move it. DFT error on E: Fe −8 %, Ni +23 %, Cu −33 % |
| Fraunhofer unbalance | Mey et al. 2020, [Fordatis 151](https://fordatis.fraunhofer.de/handle/fordatis/151), CC BY 4.0 | 2.67 GB, 10 runs | Doubling the unbalance raises the 1× amplitude 1.9–2.2×. A rig resonance near 1,500 rpm dominates the speed dependence. Small unbalances can't be ranked by amplitude alone, because they add vectorially to the rig's residual: that needs phase |
| MPEA mechanical | Borg et al. 2020, [doi:10.1038/s41597-020-00768-9](https://doi.org/10.1038/s41597-020-00768-9), Apache-2.0 | 1,545 rows | Best specific yield in tension is 210 kN·m/kg, below 18Ni(300) maraging at about 250; median E/ρ is 19.7 MJ/kg. Nothing there beats maraging steel for a rotor |
| AMB high-speed machinery | Harvard Dataverse [`luthstdata`](https://dataverse.harvard.edu/dataverse/luthstdata) (Rayhan et al. 2025, [doi:10.1109/ACCESS.2025.3586026](https://doi.org/10.1109/ACCESS.2025.3586026)), CC BY 4.0 and CC0 | 10 files, 25.7 MB | One AMB test rig with an 18.6 kg rotor: a 14 s run-up to only 300 rpm, a lift-up test, a rotor model and the bearing and PID constants. There are no unbalance runs, fault labels or material data, and its 56–91 µm 1× orbit is sensor-target runout, not unbalance. It is good for replacing guessed AMB stiffness and damping in a ROSS model, not as a vibration benchmark ([`datasets-amb/`](datasets-amb/RESULTS.md)) |

## Equations implemented

| Equation | Links | File |
|---|---|---|
| Lamé rotating disk, solid and bored; e = Kσ/ρ (K 0.606 solid, 0.305 bored) | strength, density → energy, stress | `fe-calculix/task1_lame.py`, `animation/` |
| Jeffcott rotor with rotating damping: Ω_th = ω_n(1 + c_e/c_i); hysteretic: unstable above ω_n iff η > 2ζ | loss factor → whirl stability | `theory/jeffcott_internal_damping.py` |
| Rigid rotor on springs with gyroscopics; forward conical frequency approaches (I_p/I_d)Ω | inertia → Campbell diagram | `rotordynamics-ross/task4_validation.py` |
| Kirchhoff annular plate (Bessel), Southwell ω² = ω₀² + λΩ², backward-wave critical speeds | E/ρ, thickness → disk modes | `fe-calculix/task2_spinning_disk.py` |
| Zener TED, Snoek relaxation (τ = τ₀e^{H/RT}) | thermal properties, interstitial C → damping | `theory/damping_fatigue_thermal.py` |
| Murakami √area with mean stress; Paris law da/dN = C(ΔK^m − ΔK_th^m) | hardness, inclusion size → fatigue limit and life | `theory/damping_fatigue_thermal.py` |
| Thermal bow δ = αΔT L²/(8D); balance grade G = eΩ (ISO 21940-11) | α/k → synchronous unbalance | `theory/damping_fatigue_thermal.py` |
| Voigt/Reuss/Hill texture averaging; Zener anisotropy A = 2C₄₄/(C₁₁ − C₁₂) | texture → E, frequencies | `materials-models/texture_modulus.py` |
| Moulinec–Suquet FFT elasticity | microstructure → effective stiffness | `damask/fft_homogenization.py` |
| Hashin–Shtrikman bounds | TiB₂ fraction → E/ρ | `materials-models/fe_tib2_bounds.py` |
| Grossmann D_I (ASTM A255), Andrews M_s and Ae3, Koistinen–Marburger | composition → hardenability, retained austenite → unbalance growth | `materials-models/steel_equations.py` |

## Not tested, and why

- **Licensed or commercial:** XLTRC2 (Texas A&M Turbomachinery Laboratory), DyRoBeS, MADYN 2000, ARMD,
  ANSYS Rotordynamics, Abaqus, Thermo-Calc with TC-PRISMA, full MatCalc, DEFORM, Sysweld, JMatPro.
- **Too heavy for this run:** Code_Aster, MOOSE, PRISMS-Plasticity, Elmer (eddy-current rotor heating),
  OpenModelica and Chrono multibody codes.
- **Not open data:** the Mg-alloy damping set behind Bayesian active-learning work is "on request".
  Edison found **no open flywheel spin-test data set** and no open table of loss factors against
  composition.

## Literature (Edison)

- [`../edison-sim-theory/answer.md`](../edison-sim-theory/answer.md) (`LITERATURE_HIGH`): the theory and the codes, a table of
  where each link from composition to rotor stability has been validated and where it breaks, and a
  ranked list of what to implement first. Its first four picks (the Jeffcott eigenproblem, e = Kσ/ρ,
  Murakami, ROSS) are all field-tested here.
- [`../edison-datasets-ml/answer.md`](../edison-datasets-ml/answer.md) (`LITERATURE`): open data sets and pretrained models,
  with licences, and a note on which data sets are only "on request".
- Full trajectories: `task_verbose.json` in each folder.

## Reproduce

```bash
uv venv /tmp/sci --python 3.12 && VIRTUAL_ENV=/tmp/sci uv pip install numpy scipy matplotlib pandas scikit-learn \
  ross-rotordynamics pycalphad kawin orix pymatgen matminer "setuptools<81" gmsh scikit-fem meshio imageio-ffmpeg
VIRTUAL_ENV=/tmp/sci uv pip install torch --index-url https://download.pytorch.org/whl/cpu && VIRTUAL_ENV=/tmp/sci uv pip install mace-torch chgnet ase
sudo apt-get install -y calculix-ccx libglu1-mesa ffmpeg       # CalculiX, gmsh's GL dependency
/tmp/sci/bin/python theory/jeffcott_internal_damping.py         # each folder's RESULTS.md lists its scripts
/tmp/sci/bin/python animation/make_animation.py                 # needs the other folders' outputs
```

Raw downloads stayed in `/tmp/data/` and are not committed. Each folder has the script that fetches them.
