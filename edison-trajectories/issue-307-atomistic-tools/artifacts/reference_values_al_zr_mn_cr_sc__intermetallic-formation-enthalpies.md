# Intermetallic Formation Enthalpies

Literature formation enthalpies for selected Al–Zr, Al–Sc, Al–Mn, Al–Cr and Zr-based Laves phases, with method, normalization and uncertainty where available. Asterisks and daggers flag values whose formula-unit versus mole-of-atoms normalization must be checked before benchmarking.

Edison artifact of task `986a35fe-5f21-4c3d-8bd5-1bdeaa481584` (reference_values_al_zr_mn_cr_sc).

| Phase | Structure | Method | ΔHf (eV/atom) | ΔHf (kJ/mol-at) | Source reference | Notes |
|---|---|---:|---:|---:|---|---|
| Al₃Zr | D0₂₃ | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.554 | −53.5 | Clouet, Sanchez & Sigli (2002) (pqac-00000002) | Static 0 K; D0₂₃ is 23 meV/atom below L1₂. |
| Al₃Zr | D0₂₃ | DFT-PBE | −0.483 | −46.6 | Huang et al. (2019) (pqac-00000014) | Static 0 K; 41 meV/atom below L1₂ in this calculation. |
| Al₃Zr | D0₂₃ | Solution calorimetry, 298 K | −0.134* | −12.9 ± 0.3* | Maciąg (2018) (pqac-00000000, pqac-00000001) | *Obtained by treating −51.6 ± 1.2 kJ/mol as per mole of Al₃Zr formula units and dividing by four. **Normalization is disputed:** the comparison table’s extraction may instead indicate approximately −43.6 ± 2.3 kJ/mol-at (−0.452 eV/atom) (pqac-00000003). Verify against the typeset table before benchmarking. |
| Al₃Zr | L1₂, metastable | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.531 | −51.2 | Clouet, Sanchez & Sigli (2002) (pqac-00000002) | Static 0 K. |
| Al₃Zr | L1₂, metastable | DFT-PBE | −0.442 | −42.6 | Huang et al. (2019) (pqac-00000014) | Static 0 K. |
| Al₃Zr | D0₂₂, metastable | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.531 | −51.3 | Clouet, Sanchez & Sigli (2002) (pqac-00000002) | Reported as −39.04 mRy/atom; nearly degenerate with L1₂ in this calculation. |
| Al₂Zr | β/γ polymorphs | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.356 / −0.355 | −34.4 / −34.2 | Clouet, Sanchez & Sigli (2002) (pqac-00000002) | α-Al₂Zr was much less negative: −0.160 eV/atom. |
| Al₂Zr | Experimental phase | Solution calorimetry, 298 K | −0.195* | −18.8 ± 0.7* | Maciąg (2018) (pqac-00000000, pqac-00000001) | *Assumes −56.3 ± 2.2 kJ/mol was reported per formula unit and divides by three; normalization should be checked against the original table. |
| Al₃Zr₂ | Experimental phase | Solution calorimetry, 298 K | −0.124* | −11.9 ± 0.5* | Maciąg (2018) (pqac-00000000, pqac-00000001) | *Assumes −59.6 ± 2.4 kJ/mol was per formula unit and divides by five. The extracted comparison table may instead assign approximately −51.6 ± 2.4 kJ/mol-at; disputed normalization/mapping (pqac-00000003). |
| AlZr | L1₀ model | DFT-LDA, FP-LMTO; references fcc Al + fcc Zr | −0.504 | −48.7 | Clouet, Sanchez & Sigli (2002) (pqac-00000002) | Static 0 K; the paper also evaluated L1₁, CH40, D4 and Z2 models. |
| AlZr | Experimental phase | Solution calorimetry, 298 K | −0.370* | −35.7 ± 2.2* | Maciąg (2018) (pqac-00000000, pqac-00000001) | *Assumes −71.3 ± 4.4 kJ/mol was per formula unit and divides by two; normalization should be checked against the typeset table. |
| Al₃Sc | L1₂ | DFT-PBE, PAW-VASP | −0.445 | −42.9 | Gupta et al. (2021) (pqac-00000041, pqac-00000042, pqac-00000043) | Static 0 K. |
| Al₃Sc | L1₂ | DFT-FLAPW / earlier GGA | −0.500 / −0.480 / −0.453 | −48.2 / −46.3 / −43.7 | Values compiled by Gupta et al. (2021) (pqac-00000043, pqac-00000044) | Method-dependent spread; no uncertainty reported. |
| Al₃Sc | L1₂ | Experimental thermochemical value | −0.451 | −43.5 | Experimental value compiled by Gupta et al. (2021) (pqac-00000044) | Original uncertainty not shown in the extracted table. |
| Al₃Sc | L1₂ | DFT-LDA / GGA | −0.498 / −0.453 | −48.0 / −43.7 | Mao et al. (2011) (pqac-00000006) | Converted from 1.99/1.81 eV per Sc solute atom by dividing by four and assigning the exothermic sign. |
| Al₂Sc | — | Not recovered | NR | NR | — | No defensible numerical experiment/DFT value was recovered from the cited evidence; do not infer from Al₃Sc. |
| AlSc | — | Not recovered | NR | NR | — | No defensible numerical experiment/DFT value was recovered from the cited evidence. |
| Al₁₂Mn | cI26 | Spin-polarized DFT-PBE | −0.098 | −9.46 | Mihalkovič & Widom (2023) (pqac-00000007) | Static 0 K; reported stability relative to competing phases −6 meV/atom. |
| Al₆Mn | oC28 | Spin-polarized DFT-PBE | −0.171 | −16.5 | Mihalkovič & Widom (2023) (pqac-00000007) | Static 0 K; hull distance/stability reported as −13 meV/atom. |
| Al₁₁Mn₄ | aP15 | Spin-polarized DFT-PBE | −0.272 | −26.2 | Mihalkovič & Widom (2023) (pqac-00000007) | Most negative requested Al–Mn value; reported stability −33 meV/atom. |
| Al₄Mn | λ / μ polymorphs | Spin-polarized DFT-PBE | −0.192 / −0.198 | −18.5 / −19.1 | Mihalkovič & Widom (2023) (pqac-00000007) | Both models were reported 17 meV/atom above the relevant convex hull. |
| Al₈Mn₅ | assessed Al₁₅Mn₁₁-related phase | Spin-polarized DFT-PBE | −0.194 | −18.7 | Mihalkovič & Widom (2023) (pqac-00000007, pqac-00000008) | Reported 62 meV/atom above the convex hull; phase identity/stoichiometry is therefore disputed. |
| Al₇Cr / Al₄₅Cr₇ / Al₁₃Cr₂ | Al-rich Cr phase(s) | Not recovered | NR | NR | — | The alternative formulae are not interchangeable without specifying the crystallographic model; no source-matched value was recovered. |
| Al₁₁Cr₂ | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| Al₄Cr | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| Al₈Cr₅ | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| AlCr₂ | — | Not recovered | NR | NR | — | No defensible numerical value recovered. |
| Mn₂Zr | C14 Laves | Not recovered | NR | NR | — | A source-matched formation enthalpy was not recovered; magnetic order in ZrMn₂ must be specified before comparing DFT values. |
| Cr₂Zr | C14 Laves | DFT, several literature calculations | −0.0126 to −0.0736† | −1.22 to −7.10† | Compilation in Cui (2023) (pqac-00000023) | †Converted from −3.66 to −21.3 kJ/mol **of Cr₂Zr formula units** by dividing by three. The large functional/reference-state spread is disputed. |
| Cr₂Zr | C15 Laves | DFT, several literature calculations | −0.0252 to −0.111† | −2.43 to −10.7† | Compilation in Cui (2023) (pqac-00000023) | †Converted from −7.3 to −32.1 kJ/mol formula units. DFT values disagree strongly with experiment and with one another. |
| Cr₂Zr | C15 Laves | Indirect experimental thermochemistry | −0.153 ± 0.020 | −14.8 ± 1.9 | Matsui value compiled in Cui (2023) (pqac-00000023) | Reported directly per mole of atoms; substantially more exothermic than the compiled DFT results. |
| Cr₂Zr | C36 Laves | DFT, several literature calculations | −0.0222 to −0.0884† | −2.14 to −8.53† | Compilation in Cui (2023) (pqac-00000023) | †Converted from −6.42 to −25.58 kJ/mol formula units; one compiled C36 entry was flagged as potentially typographically inconsistent. |

