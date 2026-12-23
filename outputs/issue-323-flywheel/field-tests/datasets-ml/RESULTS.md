# Issue 323 field test: open data sets and ML for flywheel-rotor metallurgy

Data sets and ML models checked against one question: can alloy choice, composition, microstructure and
cleanliness improve the vibration and stability of a flywheel rotor? Run on 2026-12-04 on a CPU-only
runner (4 shared cores). Every number below comes from the scripts in this folder. Raw third-party data
were downloaded to `/tmp/data/...` and are not committed. Only derived results are committed.

## Contents

| File | What it is |
|---|---|
| `00_download.sh` | Every download URL, with the sha256 of each file as fetched |
| `01_matbench_steels.py` → `matbench_steels_results.json`, `matbench_steels_oof.csv`, `fig_matbench_steels_parity.png` | Composition → yield strength |
| `02_nims_fatigue.py` → `nims_fatigue_results.json`, `nims_fatigue_oof.csv`, `nims_inclusion_pdp.csv`, `fig_nims_parity_importance.png`, `fig_nims_partial_dependence.png` | Composition + processing + inclusions → fatigue strength at 10⁷ cycles |
| `03_elastic_tensors.py` → `elastic_tensor_results.json`, `elastic_specific_modulus.csv`, `fig_elastic_specific_modulus.png` | DFT E/ρ map |
| `04a_unbalance_features.py`, `04b_unbalance_analysis.py`, `04c_unbalance_figures.py` → `unbalance_results.json`, `unbalance_1x_amplitude.csv`, `unbalance_1x_amplitude_all.csv`, `unbalance_accuracy_vs_speed.csv`, `fig_unbalance_1x_vs_speed.png`, `fig_unbalance_classifier.png` | Rotor unbalance vibration data: physics check and classifiers |
| `05_mpea.py` → `mpea_results.json`, `fig_mpea_strength_modulus.png` | MPEA strength, modulus and density summary |
| `_style.py` | Shared plot style |

To re-run, use `python -I <script> <data path> <out dir>` (full list at the end of `00_download.sh`), with
the venv's scikit-learn 1.9, torch 2.15 (CPU), matminer 0.8.0 and pymatgen. matminer 0.8.0 imports a
private pymatgen name that pymatgen has since renamed (`ImportError: cannot import name '_pt_data'`).
`01_matbench_steels.py` patches this in place with the first 118 entries of `_PT_DATA`.

## Sources

| Data set | Source | Licence | Size, rows |
|---|---|---|---|
| matbench_steels | Matbench v0.1 (Dunn et al. 2020, *npj Comput. Mater.* 6:138, doi:10.1038/s41524-020-00406-3), originally Citrine dataset 153092; `https://ml.materialsproject.org/projects/matbench_steels.json.gz` | as distributed by matminer/Matbench | 8.8 kB, 312 |
| NIMS fatigue | Agrawal et al. 2014, *IMMI* 3:8, doi:10.1186/2193-9772-3-8, Additional file 1: `https://static-content.springer.com/esm/art%3A10.1186%2F2193-9772-3-8/MediaObjects/40192_2013_16_MOESM1_ESM.xlsx`. The article page (`link.springer.com`) answers curl with a JavaScript "Client Challenge", but the static-content URL downloads directly. | article CC BY; data from NIMS (not redistributed here) | 91 kB, 437 × 27 |
| elastic_tensor_2015 | de Jong et al. 2015, *Sci. Data* 2:150009, doi:10.1038/sdata.2015.9; matminer → `https://ndownloader.figshare.com/files/13220603` | CC BY 4.0 (Sci. Data) | 1181 |
| Fraunhofer unbalance | Mey et al. 2020, "Machine Learning-Based Unbalance Detection of a Rotating Shaft Using Vibration Data", ETFA 2020, doi:10.1109/ETFA46521.2020.9212000, arXiv:2005.12742. Fordatis `https://fordatis.fraunhofer.de/handle/fordatis/151` (v1 zip at `.../bitstream/fordatis/151.2/1/fraunhofer_eas_dataset_for_unbalance_detection_v1.zip`, current version 151.3 = doi:10.24406/fordatis/65.3) | CC BY 4.0 | 2.67 GB zip, 12.3 GB of CSV; 10 files, 5 columns, 4096 Hz |
| MPEA | Borg et al. 2020, *Sci. Data* 7:430, doi:10.1038/s41597-020-00768-9; `github.com/CitrineInformatics/MPEA_dataset` @ d31e2510 | Apache-2.0 (repo) | 332 kB, 1545 |

Fordatis did not block the runner. The HEAD request returned `Content-Length: 2671806282`, and the
download took 116 s at about 23 MB/s.

---

## 1. matbench_steels: composition → yield strength

**Domain.** 312 steels with yield strengths of 1006–2510 MPa (median 1344). Every entry is an
ultra-high-strength steel. Grouping by atomic fraction (rule in the script) gives:

- 153 stainless (Cr ≥ 10 at%);
- 60 maraging-type (Ni ≥ 10 and Co ≥ 5 at%);
- 85 other high-Co/Ni secondary-hardening steels;
- 14 Cr-Mo-V(-Co) tool-steel-type compositions (about 7 Cr, 6 Mo, 1 V and 5 Co wt%).

None is a Q&T low-alloy steel.

Median contents are Co 6.8, Ni 8.1, Cr 9.7 and Mo 1.3 at%. The data give no heat treatment or
microstructure, only composition.

**Models.** Features are Magpie ElementProperty (132) plus the at% of the 14 elements. Hyper-parameters
were tuned in an inner 3-fold grid search. The outer folds are Matbench's own, KFold(5, shuffle, seed
18012019). The dummy baseline reproduces the leaderboard's Dummy MAE to four digits (229.74 MPa), which
confirms the folds are the same.

| Model (nested 5-fold CV) | MAE (MPa) | RMSE (MPa) | R² (pooled) |
|---|---|---|---|
| RandomForest, Magpie + at% | 95.5 ± 9.0 | 140.1 | 0.78 |
| GradientBoosting, Magpie + at% | **85.4 ± 11.1** | 132.6 | 0.80 |
| Dummy (mean) | 229.7 ± 9.7 | | |

The Matbench leaderboard for matbench_steels (matbench.materialsproject.org, read 2026-12-04) reports
these mean MAEs: Atomic-AffQRF 75.5, TabPFN-HYD 76.6, TPOT-Mat 79.9, MODNet v0.1.12 87.8, RF-SCM/Magpie
103.5, CrabNet 107.3 and Dummy 229.7 MPa. Our gradient-boosting model therefore sits near MODNet, and
our RF beats the leaderboard's RF-SCM/Magpie entry.

**Flywheel steels.** Compositions are mid-spec nominal values in wt%. Handbook yields are typical
heat-treated values.

| Steel | RF (± tree spread) | GB | Handbook yield | Nearest training steel |
|---|---|---|---|---|
| AISI 4340 | 1451 ± 250 | 1436 | 860–1675 (650 °C → 205 °C temper) | 11.0 at% away, further than any steel in the set is from its own nearest neighbour (in-set median 0.65, 95th percentile 3.1 at%) |
| 300M | 1485 ± 260 | 1519 | ≈1586 (230 ksi design minimum) to ≈1700 | 9.5 at% away, out of domain |
| 18Ni(300) maraging | 1561 ± 342 | 1518 | ≈1790–2070 (aged 480 °C) | 1.3 at% away, in domain (71st percentile) |

- **4340 and 300M (Q&T low-alloy rotor steels) are out of domain.** The set holds no Q&T low-alloy
  steel, and none of its entries lies within 9 at% of either, so their predictions are extrapolations.
  The 4340 value lands inside the handbook band only because that band spans the whole tempering range.
- **18Ni(300) is in domain but is under-predicted by 230–550 MPa.** Its nearest neighbour, a maraging
  composition with less Co and Ti, is listed at 1013 MPa, which looks like a solution-annealed (un-aged)
  condition. Composition-only data mix heat-treatment states, so the error floor of roughly 85 MPa MAE
  is set by the missing processing variables as much as by the model.
- The leading RF importances are Magpie `avg_dev NUnfilled` and at% Ti, Si and C. Ti is the
  precipitation former in maraging steels.

## 2. NIMS fatigue: cleanliness and processing → fatigue strength at 10⁷ cycles

**Data.** 437 steels with rotating-bending fatigue strengths of 225–1190 MPa (median 505). They split
into 378 through-hardened and tempered, 48 carburized, hardened and tempered, and 11 normalized carbon
steels. There are 25 inputs: 9 elements, 12 processing variables (the value 30 stands for "step not
done"), the reduction ratio, and the inclusion area fractions dA, dB and dC (% area, JIS point counting):

- dA, sulfide inclusions: mean 0.047, max 0.13 % area; non-zero in 95% of rows;
- dB, alumina stringers: mean 0.003, max 0.05; non-zero in 22% of rows;
- dC, globular oxides: mean 0.008, max 0.058; non-zero in 50% of rows.

The file has **no tensile strength or hardness**, so the fatigue-to-tensile ratio cannot be computed from
it. That would need the per-heat NIMS fatigue data sheets (fds.nims.go.jp), which this run did not try to
match.

| Model (10-fold CV × 3 repeats) | R² | MAE (MPa) | RMSE (MPa) | Pearson r |
|---|---|---|---|---|
| Gradient boosting, 25 inputs | **0.984 ± 0.001** | 15.5 | 23.6 | 0.992 |
| Random forest | 0.980 | 18.2 | 26.1 | 0.990 |
| Ridge (linear) | 0.965 | 24.6 | 34.6 | 0.983 |
| Gradient boosting **without dA, dB, dC** | 0.984 | 15.5 | 23.6 | 0.992 |

Agrawal et al. 2014 reported "R² values over 0.97" for neural networks, decision trees and multivariate
polynomial regression. We reproduce that level, slightly higher with gradient boosting.

**Permutation importance** (drop in held-out R²): Cr 0.242, tempering temperature TT 0.130, C 0.054,
carburizing time Ct 0.033, normalizing temperature NT 0.030, tempering time Tt 0.029. The inclusion
terms are dA 0.003, dB 0.0004 and dC 0.0006.

**Partial dependence**, from the 5th to the 95th percentile of each input (`nims_inclusion_pdp.csv`,
`fig_nims_partial_dependence.png`):

- dA, 0.008 → 0.10 % area: **+5.8 MPa**
- dB, 0 → 0.02: **−4.0 MPa**
- dC, 0 → 0.03: **+5.9 MPa**
- TT, 160 → 650 °C: **−122 MPa**

On the hardened subset (TT ≤ 450 °C, n = 57) dA gives +30.5, dB −1.7 and dC +3.0 MPa. The sign of dA is
the opposite of the physical expectation, which suggests confounding with grade rather than a causal
effect. When the out-of-fold residual of a model that never saw the inclusion terms is regressed on
dA, dB and dC, R² is 0.0015.

**Verdict:** in this data set, measured inclusion area fraction moves the 10⁷-cycle fatigue strength by
about 1% (±6 MPa against a 553 MPa mean). Composition and tempering explain the rest.

**Comparison with Murakami's √area model,** σ_w = 1.56 (HV + 120) / (√area)^(1/6), with σ_w in MPa and
√area in µm:

| HV | √area 10 µm | 20 µm | 50 µm | 100 µm |
|---|---|---|---|---|
| 400 | 553 | 492 | 423 | 377 |
| 500 | 659 | 587 | 504 | 449 |
| 600 | 765 | 682 | 585 | 521 |

Going from a 10 µm to a 100 µm largest inclusion costs about 32% of the fatigue limit, far more than the
NIMS data show. The two agree once three points are taken into account:

1. Murakami's model uses the **largest** inclusion in the stressed volume (extreme-value statistics),
   not the mean area fraction. A low area fraction does not rule out one large oxide.
2. Most NIMS steels sit at strength levels where the matrix limits fatigue (σ_w ≈ 1.6 HV), not the
   inclusions.
3. The test stops at 10⁷ cycles. Inclusion-initiated "fish-eye" failures dominate in the gigacycle
   regime.

The data set is therefore blind to exactly the regime that matters for a flywheel.

## 3. elastic_tensor_2015: specific stiffness E/ρ

E = 9KG/(3K+G) from the VRH averages, and density from the relaxed structure. All 1181 entries have
K > 0 and G > 0. The median E/ρ over the whole set is 20.0 MJ/kg (`elastic_specific_modulus.csv` has
all rows, with category metal_element, reinforcement or other).

| Metal (room-temperature polymorph) | E DFT (GPa) | E expt. (GPa) | DFT error | E/ρ DFT (MJ/kg) | E/ρ expt. (MJ/kg) |
|---|---|---|---|---|---|
| Fe (bcc, mp-13) | 194.7 | 211 | −7.7% | 24.0 | 26.8 |
| Al (fcc, mp-134) | 65.3 | 70 | −6.7% | 24.0 | 25.9 |
| Ti (hcp, mp-46) | 123.2 | 116 | +6.2% | 26.9 | 25.7 |
| Ni (fcc, mp-23) | 245.6 | 200 | +22.8% | 27.5 | 22.4 |
| Mg (hcp, mp-153) | 44.9 | 45 | −0.2% | 25.5 | 25.9 |
| Co (hcp, mp-54) | 269.6 | 209 | +29.0% | 30.0 | 23.5 |
| Cu (fcc, mp-30) | 86.8 | 130 | −33.2% | 9.9 | 14.5 |
| Be (hcp, mp-87) | 334.2 | 287 | +16.4% | 177.0 | 155.1 |

The experimental values are typical room-temperature polycrystal handbook values. PBE is within ±8% for
Fe, Al, Ti and Mg. It over-stiffens Ni and Co (+23% and +29%) and badly under-stiffens Cu (−33%,
probably a poorly converged entry). Use DFT E/ρ for ranking, not design.

**Reinforcement phases present (DFT E/ρ, MJ/kg):** B6O 184, SiC 137, TiB2 127, Si3N4 98, AlN 94,
Al2O3 94, TiC 88, VC 86, MgO 81, NbC 64, WC 44, Mo2C 43, TaC 37, HfC 34.

**Not in the data set:** B4C, ZrB2, ZrC, TiN, cubic BN, AlB2, CrB2, HfB2, Al4C3, Be2C.

**Verdict.** Fe, Ti, Al and Mg sit at 25.7–26.8 MJ/kg experimentally, which confirms the expected
"E/ρ ≈ 25–27 for structural metals". Only Be (155) or a stiff second phase moves it. The Voigt/Reuss
bounds below are computed here; real composites fall between them:

| Composite | E/ρ bounds (MJ/kg) | vs. unreinforced metal |
|---|---|---|
| Al + 20 vol% SiC | 30–51 | ~26 |
| Ti + 20 vol% TiB2 | 31–46 | ~26 |
| Fe + 12 vol% TiB2 | 31–34 | 26.8 |

Fe + 12 vol% TiB2 is the "high-modulus steel" idea, a +15 to +27% gain.

## 4. Fraunhofer rotating-shaft unbalance data

**The rig.** An electronically commutated DC motor drives a 12 mm shaft through a coupling into a roller
bearing block, with a 3D-printed nylon disc of 52 mm diameter that holds the unbalance weights. There
are 3 vibration sensors (PCB M607A11 accelerometers) on the bearing block and the motor mount, sampled
at 4096 Hz. The added unbalances U = m·r are:

| Level | U (g·mm) | Mass × radius |
|---|---|---|
| 0 | 0 | none |
| 1 | 45.9 | 3.281 g at 14 mm |
| 2 | 60.7 | 3.281 g at 18.5 mm |
| 3 | 75.5 | 3.281 g at 23 mm |
| 4 | 152.1 | 6.614 g at 23 mm |

Development runs (D) cover 630–2330 rpm; evaluation runs (E) cover 1060–1900 rpm, recorded after the
unbalance holder was taken apart and reassembled. Following the paper, the first 50,000 samples of each
file were dropped and the rest cut into 1 s windows of 4096 samples. That gives 32,166 D windows and
8,359 E windows, matching Table I of the paper exactly (6438/6434/6434/6430/6430 and
1670/1673/1669/1672/1675). The 1× amplitude is the Hann-windowed spectral peak within ±1 Hz of the
measured rotation frequency (4× zero padding).

**Physics check** (`fig_unbalance_1x_vs_speed.png`, `unbalance_1x_amplitude*.csv`):

- **Linear in U at fixed speed, for a same-radius change.** Levels 3 and 4 use the same 23 mm radius,
  and U doubles between them (×2.01). If the weight sits at the same angle, the 1× amplitude should
  double too. The measured ratio, median over speed bins, is:
  - D runs: 2.24 on sensor 1 (10th–90th percentile 1.72–3.00), 2.62 on sensor 2, 2.11 on sensor 3;
  - E runs: 1.88, 1.90 and 1.89.

  Fitting a straight line in U across all five levels gives a median R² of only 0.85 (sensor 1).
- **Small unbalances are not monotone in amplitude.** In D, level 2 is *below* level 1 (median
  A2/A1 = 0.55). In E, level 1 equals level 0 (A1/A0 = 1.00). The added mass adds vectorially to the
  bare rig's own residual unbalance, and their relative phase can change when the holder is reassembled. Our inference, assuming 1×
  amplitude ∝ |residual + U| and an unchanged residual magnitude, is that the residual is roughly
  20–35 g·mm, the same size as the smallest test unbalance. Amplitude alone cannot rank small unbalances;
  that needs a once-per-revolution phase reference.
- **Not ∝ ω² over the speed range.** All levels peak near 1500–1525 rpm (25 Hz), a structural resonance
  of the rig. The paper also reports accuracy dips near 1200 and 1550 rpm.
  - Below 1000 rpm the 1× acceleration rises as ω^3.8–4.0 on sensor 2. That matches force ∝ Uω² times the
    accelerometer's ω² in the stiffness-controlled regime.
  - On sensors 1 and 3 it rises as ω^5.6–6.0, because the rise toward the resonance adds to that.
  - Above 1700 rpm the exponents fall to between −2.9 and +2.0.

  Normalizing by Uω² does not collapse the levels: the median coefficient of variation across levels
  1–4 is 0.32. Unbalance response is the force Uω² times the machine's frequency response, and the
  rig's resonances dominate the speed dependence.

**Classifiers: train on D, test on E** (`unbalance_results.json`, `fig_unbalance_classifier.png`).
"Binary" means any unbalance vs none, the paper's task. "5-class" means level 0–4, which the paper does
not report. The last column is recall for levels 0, 1, 2, 3, 4 in the binary task.

| Features → model | Binary accuracy | 5-class accuracy | Binary recall, levels 0–4 |
|---|---|---|---|
| rpm, std and kurtosis of sensor 1 → RF (paper's 3-feature baseline) | 0.774 | 0.513 | 0.83, 0.58, 0.78, 0.69, 1.00 |
| same, 3 sensors (paper's 7-feature baseline) | 0.821 | 0.525 | 0.94, 0.44, 0.73, 1.00, 1.00 |
| rpm + 1×/2×/3× amplitudes, std, kurtosis (3 sensors) → RF | 0.816 | 0.550 | 0.99, 0.39, 0.70, 1.00, 1.00 |
| log FFT 1–400 Hz, sensor 1, + rpm → RF | 0.992 | **0.786** | 0.96, 1.00, 1.00, 1.00, 1.00 |
| 2048 FFT coefficients, sensor 1 → fully connected net, 2 hidden layers (128, 64), 3 seeds | **0.992** (0.989–0.994) | 0.761 | 1.00, 0.98, 1.00, 0.99, 1.00 |

- **The paper's numbers reproduce.** Mey et al. report that the unbalance-free class is recognized at
  82.2% (3 features) and 94.6% (7 features); we get 82.5% and 94.4%. Their best binary accuracy,
  0.986 with an FFT net of 2 hidden layers, sits next to our 0.992. Their CNN on raw windows reached 0.940
  (2 blocks) and their tsfresh + RF 0.932. We did not train a CNN on raw data: the CPU was shared, and
  the FFT net already matches the paper's best.
- **5-class:** levels 0 and 4 are recognized almost perfectly (recall 0.995 and 1.000). The RF puts
  82% of level-2 windows (60.7 g·mm) into level 1 (45.9 g·mm). Accuracy is lowest at 1200–1400 rpm
  (0.71–0.73, against 0.77–0.89 elsewhere).
- **The 1× amplitude alone is not enough.** Order features give only 0.82 binary and 0.55 5-class
  accuracy; the whole spectrum shape is what carries the information.

**ISO 21940-11 framing.** The balance grade is G = e·ω with e = U/M. The paper gives U and speed but
**not the rotating mass M**, so G cannot be computed for this rig. U·ω = G·M is listed in
`unbalance_results.json`:

- The smallest unbalance, 45.9 g·mm at 1600 rpm, gives U·ω = 7.7 kg·mm/s. That is the G6.3 limit
  of a 1.2 kg rotor, the G2.5 limit of a 3.1 kg rotor, or the G1 limit of a 7.7 kg rotor.
- If the rig's rotating parts (12 mm shaft, coupling, nylon disc, motor rotor) weigh well under 1 kg, as
  seems likely, every test unbalance is coarser than G6.3 for this rig.

For scale, a 100 kg flywheel rotor at 20,000 rpm (ω = 2094 s⁻¹) is allowed these residual unbalances:

| Grade | Allowed U (g·mm) | Shift of the mass centre |
|---|---|---|
| G6.3 | 301 | 3.0 µm |
| G2.5 | 119 | 1.2 µm |
| G1 | 48 | 0.48 µm |

Those are the same size as this data set's test unbalances.

## 5. MPEA data set: strength, modulus, density

1545 rows. 722 have a room-temperature yield strength: 435 measured in compression and 287 in tension.

| | Tension (n = 287) | Compression (n = 435) |
|---|---|---|
| Specific yield YS/ρ, median (kN·m/kg) | 67 | 171 |
| 90th percentile | 143 | 267 |
| Maximum | 210 | 423 |
| Entries above 250 | 0 | 61 |
| Median by structure | BCC 109, FCC 47 | BCC 153, FCC 40 |

Reference values from typical handbook data:

| Alloy | YS/ρ (kN·m/kg) |
|---|---|
| 18Ni(300) maraging | 250 |
| 4340, Q&T 205 °C | 213 |
| Ti-6Al-4V, annealed | 199 |
| 7075-T6 | 179 |

The best result measured in tension is Al0.476Co0.476Cr0.476Fe0.476Ni1 at 1490 MPa, ρ 7.1, 16%
elongation, which gives 210 kN·m/kg. That is about the level of 4340 and below maraging steel. The
high specific strengths come only from compression tests of BCC/refractory MPEAs, which are often brittle
in tension.

Measured E/ρ (60 alloys) has a median of 19.7 MJ/kg (10th–90th percentile 6.6–28.3). The data set's
rule-of-mixtures E/ρ (221 alloys) has a median of 23.0. One Al-rich alloy reaches 38.3; it was not
checked against its source. **MPEAs do not beat steels on specific stiffness, and in tension they do not
yet beat maraging steel on specific strength.**

---

## What the data say about flywheel metallurgy

- **Stiffness is not a lever in the alloy chemistry.** E/ρ of Fe, Ti, Al and Mg is 25.7–26.8 MJ/kg
  (experiment), and MPEAs have a median of 20–23. Critical speeds (∝ √(E/ρ)) and elastic growth at a
  given tip speed (∝ ρv²/E) are therefore set by geometry for any monolithic structural alloy. Only Be or
  a ceramic second phase raises E/ρ: TiB2 or SiC reinforcement gives about 31–51 MJ/kg as bounds.
- **Fatigue strength is set by processing first.** In NIMS, Cr and tempering temperature dominate
  (tempering from 160 to 650 °C costs 122 MPa of fatigue strength), and models reach R² 0.98. Pick the
  temper for the cyclic stress first. Composition-only strength models (matbench_steels) cannot do this
  and do not cover Q&T rotor steels such as 4340 and 300M at all.
- **Cleanliness needs better data, not more ML on these data.** Inclusion area fraction adds nothing at
  10⁷ cycles (±6 MPa).
  - At 300–500 Hz (18,000–30,000 rpm), any stress that alternates once per revolution passes 10⁹ cycles
    in 23–39 days of running. Examples are a shaft under a stationary side load (the rotating-bending case
    the NIMS tests mimic), bearing races, and a fretting hub fit. That is the gigacycle regime.
  - There the largest inclusion governs. In Murakami's model, a 10 → 100 µm inclusion costs ~32% of the
    fatigue limit at any hardness.
  - To quantify it, measure maximum inclusion size by extreme-value statistics (e.g. ASTM E2283) on
    candidate VIM/VAR or ESR heats, and run VHCF tests.
- **Unbalance is a dimensional-stability problem as much as a detection problem.** The Fraunhofer
  data show the vibration chain working as expected: 1× amplitude roughly doubles with U at fixed speed,
  a resonance shapes the speed dependence, and ML on FFT detects even 46 g·mm with >98% recall. But
  small unbalances cannot be ranked without phase, because they add vectorially to the residual. On a
  100 kg rotor at 20,000 rpm the entire G2.5 budget is a 1.2 µm shift of the mass centre. Microstructural
  dimensional instability (retained-austenite transformation, residual-stress relaxation, creep or
  fretting at the hub fit) can therefore spend the balance budget in service. Stabilizing heat
  treatments (sub-zero treatment, stress relief, low retained austenite) are the clearest place where
  metallurgy acts on rotor vibration. These data sets do not measure it directly; this is an inference.

## What was blocked or not done

- The Springer article page answers `curl` with a JavaScript "Client Challenge" and was not readable.
  The supplementary file came directly from `static-content.springer.com` after probing the usual
  `MOESM1` name (`MOESM2` and `MOESM3` return 403).
- NIMS: no tensile strength or hardness in the file, so no fatigue/tensile ratio. Inclusion **size** is
  not given either, so the Murakami model cannot be fitted directly.
- matminer 0.8.0 and the installed pymatgen are incompatible (`ImportError: cannot import name
  '_pt_data'`, then `ValueError: Unexpected atomic number Z=119`). We patched this in the script instead
  of downgrading.
- Fraunhofer: no rotor mass in the paper or README, so there is no G grade for the rig. No 1-D CNN on raw
  windows was trained (time and shared CPU).
- elastic_tensor_2015 lacks B4C, ZrB2, ZrC, TiN and cubic BN. Its Cu entry is 33% too soft against
  experiment.
