# Elastic Constants and Lattice Parameters

Single-crystal elastic constants and lattice parameters for fcc Al and Al₃Sc/Al₃Zr phases, separating experiment from DFT. The table also corrects the symmetry count for tetragonal D0₂₃-Al₃Zr and flags missing bulk experimental data.

Edison artifact of task `986a35fe-5f21-4c3d-8bd5-1bdeaa481584` (reference_values_al_zr_mn_cr_sc).

| Phase / structure | Method, temperature | Lattice parameter (Å) | C₁₁ (GPa) | C₁₂ (GPa) | C₄₄ (GPa) | Bulk modulus B (GPa) | Source and qualification |
|---|---|---:|---:|---:|---:|---:|---|
| fcc Al | Experiment, ≈300 K; single crystal | 4.0495 | 107.3 | 60.9 | 28.3 | 76.4 | Standard room-temperature reference values; no primary source was present in the retrieved evidence set. B = (C₁₁ + 2C₁₂)/3. |
| L1₂-Al₃Sc | Experiment, 298 K; single crystal | 4.103 | 189 | 43 | 66 | 91.7 | Single-crystal values compiled by Gupta et al.; uncertainties were not shown for this row in the extracted table (pqac-00000043, pqac-00000044). |
| L1₂-Al₃Sc | Experiment, 298 K; polycrystalline specimen interpreted as cubic constants | 4.103 | 182.6 ± 2.1 | 45.9 ± 0.6 | 68.4 ± 0.8 | 91.5 ± 1.1 | Specimen was slightly Sc-rich; values and uncertainties are from Ref. 58 as compiled by Gupta et al. (pqac-00000043, pqac-00000044). |
| L1₂-Al₃Sc | DFT-PBE, PAW-VASP, 0 K; Gupta et al. | 4.103 | 184.59 | 42.03 | 73.23 | 89.55 | Fully relaxed static-lattice calculation; VASP/PAW/PBE methodology is specified in the source (pqac-00000042, pqac-00000043). |
| L1₂-Al₃Sc | DFT-PBE, 0 K; Cao and Qiao | 4.0703 | 191.29 | 41.86 | 74.02 | 91.67 | EOS fitting also gave a = 4.0907 Å; the discrepancy between the two reported optimized lattice parameters should be retained when benchmarking (pqac-00000010). |
| L1₂-Al₃Zr | DFT-PBE, 0 K; Escobar | NR | 175.8 | 66.2 | 72.5 | 102.7 | Present calculation in Escobar’s compilation (pqac-00000009). |
| L1₂-Al₃Zr | DFT, multiple studies | 4.106 (representative PBE) | 167.6–184.0 | 60.1–66.2 | 68.0–73.8 | 95.9–104.9 | Literature calculations compiled by Escobar give individual triplets, including 176/62/68, 184/65.2/73.8 and 174.6/65.6/69.2 GPa; PBE lattice calculations give 4.106–4.107 Å (pqac-00000009, pqac-00000012). |
| L1₂-Al₃Zr | Experiment | Not directly established | NR | NR | NR | NR | L1₂-Al₃Zr is metastable, normally observed as nanoscale coherent precipitates; a bulk single-crystal experimental elastic tensor was not recovered. |
| D0₂₃-Al₃Zr | DFT / experiment | NR | NR | NR | NR | NR | No source-matched numerical elastic tensor was recovered. D0₂₃-Al₃Zr has tetragonal I4/mmm symmetry and therefore **six**, not nine, independent elastic constants: C₁₁, C₁₂, C₁₃, C₃₃, C₄₄ and C₆₆. Numerical values should not be inferred from cubic L1₂ data. |

