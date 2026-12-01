# Interfaces and Impurity Diffusion

Orientation-resolved coherent Al/Al₃Sc and Al/Al₃Zr interfacial energies are paired with calculated and measured Arrhenius diffusion parameters. The table highlights strong method dependence in interface energies and magnetic-state sensitivity for Cr and Mn diffusion.

Edison artifact of task `986a35fe-5f21-4c3d-8bd5-1bdeaa481584` (reference_values_al_zr_mn_cr_sc).

| Property | System / species | Method / state | (100)/(001) (mJ/m²) | (110) (mJ/m²) | (111) (mJ/m²) | Qcalc (kJ/mol) | Qexp (kJ/mol) | D₀,exp (10⁻⁴ m²/s) | Notes / source |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| Coherent interfacial energy | Al/L1₂-Al₃Sc | DFT-LDA, pseudopotential, relaxed; Asta et al. | 192 | — | 226 | — | — | — | Corresponding unrelaxed values are 201 and 264 mJ/m²; no (110) value was reported (pqac-00000024, pqac-00000027) |
| Coherent interfacial energy | Al/L1₂-Al₃Sc | EAM; Hyland et al. | 33 | 51 | 78 | — | — | — | Semiempirical EAM values are far below the DFT results and should not be treated as equivalent reference data (pqac-00000027) |
| Coherent interfacial energy | Al/L1₂-Al₃Sc | DFT-LDA, relaxed; Mao et al. | 176 | 193 | 203 | — | — | — | Orientation-resolved 0 K calculation (pqac-00000028) |
| Coherent interfacial energy | Al/L1₂-Al₃Sc | DFT-GGA, relaxed; Mao et al. | 165 | 178 | 189 | — | — | — | GGA lowers all three energies relative to LDA (pqac-00000028) |
| Coherent interfacial energy | Al/L1₂-Al₃Zr | DFT, relaxed; Huang et al. | 138 | 49 | 57 | — | — | — | Source labels the first orientation (001), symmetry-equivalent to cubic (100); values are interface—not surface—energies (pqac-00000030) |
| Diffusion | Al self-diffusion | DFT / experiment | — | — | — | 121 | 120.4–144.4 | 0.035–1.7 | Vacancy-mediated diffusion in fcc Al; experimental spread compiled by Simonovic and Sluiter (pqac-00000037) |
| Impurity diffusion in Al | Sc | DFT, non-spin-polarized / experiment | — | — | — | 147 | 173 | 5.31 | DFT underestimates the measured activation energy by 26 kJ/mol (pqac-00000037) |
| Impurity diffusion in Al | Zr | DFT, non-spin-polarized / experiment | — | — | — | 182 | 242 | 728 | Very large experimental prefactor; DFT underestimates Q by 60 kJ/mol (pqac-00000038) |
| Impurity diffusion in Al | Cr | DFT non-spin-polarized / spin-polarized; experiment | — | — | — | 241 / 200 | 253; 261.9 | 1850 | Magnetic polarization lowers calculated Q by 41 kJ/mol, but the non-spin-polarized result agrees better with high-temperature diffusion experiments (pqac-00000038, pqac-00000035) |
| Impurity diffusion in Al | Mn | DFT non-spin-polarized / spin-polarized; experiment | — | — | — | 228 / 168 | 211.4–229 | 104–1275 | Magnetic polarization lowers calculated Q by 60 kJ/mol; the non-spin-polarized result better matches experiment (pqac-00000038, pqac-00000035) |

