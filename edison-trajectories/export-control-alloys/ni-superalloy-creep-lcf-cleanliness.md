# Edison LITERATURE: ni-superalloy-creep-lcf-cleanliness

Task `6ce23781-2abf-487d-8e3d-193451999db6`, submitted 2026-11-30T19:43:17+00:00, status success. Full trajectory in [`ni-superalloy-creep-lcf-cleanliness.json`](ni-superalloy-creep-lcf-cleanliness.json) (e-mail addresses removed).

## Query

Nickel superalloys made by laser powder bed fusion, electron beam melting, or powder metallurgy (HIP, or extrusion and isothermal forging of gas-atomized powder): IN718, IN625, Haynes 282, CM247LC, Rene 65, Rene 88DT, ME3, RR1000, IN100. (1) What stress-rupture lives are reported at 650 C under about 676-690 MPa, and does any reach 10,000 hours? (2) What low-cycle fatigue lives are reported at about 550 C with a maximum stress near 1095 MPa (R about 0, or equivalent strain ranges)? (3) What powder cleanliness levels are reported for gas-atomized superalloy powder, as ceramic or non-metallic inclusions larger than about 100 micrometres per kilogram or per billion particles, for turbine-disk powder versus typical AM powder? Give numbers, test conditions and citations, and say plainly when no data exist.

## Answer

Question: Nickel superalloys made by laser powder bed fusion, electron beam melting, or powder metallurgy (HIP, or extrusion and isothermal forging of gas-atomized powder): IN718, IN625, Haynes 282, CM247LC, Rene 65, Rene 88DT, ME3, RR1000, IN100. (1) What stress-rupture lives are reported at 650 C under about 676-690 MPa, and does any reach 10,000 hours? (2) What low-cycle fatigue lives are reported at about 550 C with a maximum stress near 1095 MPa (R about 0, or equivalent strain ranges)? (3) What powder cleanliness levels are reported for gas-atomized superalloy powder, as ceramic or non-metallic inclusions larger than about 100 micrometres per kilogram or per billion particles, for turbine-disk powder versus typical AM powder? Give numbers, test conditions and citations, and say plainly when no data exist.

## 1. Stress rupture near 650 °C and 676–690 MPa

**No verified test of a listed powder-derived alloy reached 10,000 h under these conditions.** The directly documented results below are in hours, not predictions of long-term service life.

| Alloy and route | Test and reported smooth-specimen rupture life |
|---|---|
| IN718, laser powder-bed fusion (LPBF), HIP and heat treated | At **650 °C/690 MPa**, McLouth reports 114.2 ± 17.0, 132.3 ± 7.5, 109.3 ± 19.9, and **161.3 ± 17.2 h** for four vertically built scan/focus conditions. Two horizontal-build conditions gave 134.7 ± 3.8 and 150.0 ± 0 h. Modified heat treatments gave **66.1 ± 11.9 to 139.5 ± 21.9 h**. A separately tested *wrought*, not powder-derived, comparator gave 184.5 ± 0.7 h. These are smooth-bar creep-rupture results; the substantially shorter notched-bar results are not interchangeable. (mclouth2020microstructuralcontroland pages 128-132, mclouth2020microstructuralcontroland pages 138-142, mclouth2020microstructuralcontroland pages 195-200) |
| IN718, gas-atomized powder consolidated by HIP | At **1200 °F/100 ksi** (approximately **649 °C/689 MPa**), Habel reports, after an 1800 °F solution treatment and aging, **47 and 61 h** for argon-atomized standard- and low-carbon powder; nitrogen-atomized variants gave **20–78 h**. These are **single tests per condition**. Higher-temperature solution treatments yielded an approximately **60–170 h** range for the argon-atomized variants; the source does not resolve every value in that range in accessible text. (habel2001microstructureandmechanical pages 1-4, habel2001microstructureandmechanical pages 8-11) |
| Modified-composition IN718, LPBF | A **carbon- and yttrium-modified** alloy—not ordinary specification IN718—gave **182.15 h at 650 °C/690 MPa**. Its designation was 0.06Y-HC; it should not be presented as a result for unmodified IN718. (chen2026anovelmicroalloying pages 3-5) |

For **IN625, Haynes 282, CM247LC, René 65, René 88DT, ME3, RR1000 and IN100**, I could not verify a measured rupture life at the specified *combination* of temperature and stress for the stipulated powder-processing routes. **No data located is not evidence that these alloys cannot reach 10,000 h**; it means a 10,000-h claim at this condition is unsupported by the verified results here. René 65 is also commonly described as a *cast-and-wrought* alternative to powder-metallurgy disk alloys, so an unspecified René 65 result would not establish the requested powder route.

## 2. Low-cycle fatigue near 550 °C and 1095 MPa peak stress

The closest individually tabulated match is **LPBF IN718 tested at 1000 °F (538 °C)** by Sausto and colleagues. Their machined, solution-treated and double-aged specimens underwent **strain-controlled** axial cycling at **0.5 Hz and strain ratio Rε = 0**, not constant-peak-stress cycling. Appendix tables report midlife stress amplitude σa, stress ratio Rσ and failure cycles; the peak stresses below are calculated as **σmax = 2σa/(1 − Rσ)**. Consequently, Rε = 0 must **not** be described as Rσ = 0. (sausto2020anisotropicmechanicaland pages 8-12, sausto2020anisotropicmechanicaland pages 12-16, sausto2020anisotropicmechanicaland pages 42-42)

| Build orientation and specimen | Imposed total strain range Δε | Calculated midlife σmax | Measured failure life |
|---|---:|---:|---:|
| Vertical Z1 | 0.90% | **≈1,094 MPa** | **11,671 cycles** |
| Vertical Z3 | 0.90% | ≈1,076 MPa | 7,765 cycles |
| Vertical Z4 | 1.10% | ≈1,100 MPa | 7,130 cycles |
| Vertical Z6 | 0.90% | ≈1,086 MPa | 4,660 cycles |

All four values are derived from the specimen-specific amplitudes and **measured** failure cycles in the same appendix; differences in strain range, stress response and defect population preclude treating them as replicates at a prescribed 1,095-MPa stress. (sausto2020anisotropicmechanicaland pages 42-42) Electron-beam-PBF IN718 has published **550 °C, Rε = 0**, strain-controlled fatigue tests over **0.5–2.0% strain ranges**, with pronounced build-orientation effects, but the retrieved results do not establish an individual life *paired with a measured ≈1,095-MPa peak*; no stress-matched number is supplied for that route. (kjellsson2022hightemperaturefatigue pages 4-5, kjellsson2022hightemperaturefatigue pages 11-12, kjellsson2022hightemperaturefatigue pages 12-14) A separate LPBF study reports 44,020 cycles as-machined and 295,161 cycles shot-peened at **550 °C**, but its **650-MPa maximum stress, Rσ = 0.1 and 10 Hz** make those figures **inapplicable** to the requested 1,095-MPa comparison. (bianchetti2022fatigueperformanceat pages 1-4) I found no verified matching specimen-level fatigue lives for the other eight named alloys.

## 3. Powder cleanliness: what can and cannot be quantified

A historical turbine-disk powder specification cited in the retrieved literature calls for **fewer than 20 ceramic particles per kilogram of powder**. This is a *specified cleanliness limit*, **not** a measured average for all turbine-disk powder and, without a verified size cutoff in the available passage, **not demonstrably a count specifically above 100 µm**. (sausto2020anisotropicmechanicaland pages 42-42) Published inclusion-seeding experiments instead deliberately added **6,000 alumina–magnesia particles per kilogram** of Astroloy powder; that is an experimental contamination level, **not** typical production cleanliness. Neither number should be assigned to ordinary AM feedstock. The available evidence includes observations of nonmetallic aluminum-oxide inclusions in electron-beam-PBF IN718, but supplies **no representative, size-resolved AM-powder count of ceramic inclusions >≈100 µm per kg or per billion metal particles**. Thus a numerical turbine-disk-versus-*typical AM powder* comparison on that common basis **does not exist in the evidence verified here**. (kjellsson2022hightemperaturefatigue pages 5-7)

Counts per kilogram cannot be converted to counts per billion powder particles without a **specified powder particle-size distribution, density, sampling method and inclusion-size definition**. Moreover, an overall oxygen concentration, an oxide observed in a built part, and a count of discrete >100-µm ceramic contaminants measure different things. The defensible contrast is a historically documented disk-powder cleanliness *limit* versus **no verified corresponding typical-AM-powder numerical rate**, rather than an invented ratio.

References

1. (mclouth2020microstructuralcontroland pages 128-132): TDW McLouth. Microstructural control and elevated temperature mechanical properties of inconel 718 manufactured by selective laser melting. Unknown journal, 2020.

2. (mclouth2020microstructuralcontroland pages 138-142): TDW McLouth. Microstructural control and elevated temperature mechanical properties of inconel 718 manufactured by selective laser melting. Unknown journal, 2020.

3. (mclouth2020microstructuralcontroland pages 195-200): TDW McLouth. Microstructural control and elevated temperature mechanical properties of inconel 718 manufactured by selective laser melting. Unknown journal, 2020.

4. (habel2001microstructureandmechanical pages 1-4): U. Habel. Microstructure and mechanical properties of hip pm 718. Superalloys, pages 593-604, Jan 2001. URL: https://doi.org/10.7449/2001/superalloys\_2001\_593\_604, doi:10.7449/2001/superalloys\_2001\_593\_604. This article has 8 citations.

5. (habel2001microstructureandmechanical pages 8-11): U. Habel. Microstructure and mechanical properties of hip pm 718. Superalloys, pages 593-604, Jan 2001. URL: https://doi.org/10.7449/2001/superalloys\_2001\_593\_604, doi:10.7449/2001/superalloys\_2001\_593\_604. This article has 8 citations.

6. (chen2026anovelmicroalloying pages 3-5): Rui-Zhi Chen, Lin Zhou, Huan Zhang, Xiangyu Zhao, Yi Liu, Pei-Sen Lv, Di Wu, Jun Xie, F. Sun, Jing-Jing Liang, Li-Rong Liu, and Jin-Guo Li. A novel microalloying strategy for superior creep performance in lpbf inconel 718 superalloy. Materials Research Letters, 14:501-509, Feb 2026. URL: https://doi.org/10.1080/21663831.2026.2630942, doi:10.1080/21663831.2026.2630942. This article has 9 citations and is from a peer-reviewed journal.

7. (sausto2020anisotropicmechanicaland pages 8-12): F. Sausto, G. Marchese, E. Bassini, M. Calandri, S. Biamino, D. Ugues, S. Foletti, and S. Beretta. Anisotropic mechanical and fatigue behaviour of inconel718 produced by slm in lcf and high‐temperature conditions. Fatigue & Fracture of Engineering Materials & Structures, 44:271-292, Nov 2020. URL: https://doi.org/10.1111/ffe.13373, doi:10.1111/ffe.13373. This article has 39 citations and is from a peer-reviewed journal.

8. (sausto2020anisotropicmechanicaland pages 12-16): F. Sausto, G. Marchese, E. Bassini, M. Calandri, S. Biamino, D. Ugues, S. Foletti, and S. Beretta. Anisotropic mechanical and fatigue behaviour of inconel718 produced by slm in lcf and high‐temperature conditions. Fatigue & Fracture of Engineering Materials & Structures, 44:271-292, Nov 2020. URL: https://doi.org/10.1111/ffe.13373, doi:10.1111/ffe.13373. This article has 39 citations and is from a peer-reviewed journal.

9. (sausto2020anisotropicmechanicaland pages 42-42): F. Sausto, G. Marchese, E. Bassini, M. Calandri, S. Biamino, D. Ugues, S. Foletti, and S. Beretta. Anisotropic mechanical and fatigue behaviour of inconel718 produced by slm in lcf and high‐temperature conditions. Fatigue & Fracture of Engineering Materials & Structures, 44:271-292, Nov 2020. URL: https://doi.org/10.1111/ffe.13373, doi:10.1111/ffe.13373. This article has 39 citations and is from a peer-reviewed journal.

10. (kjellsson2022hightemperaturefatigue pages 4-5): Henrik Kjellsson, Arun Ramanathan Balachandramurthi, Johan Moverare, and Thomas Hansson. High temperature fatigue performance of electron beam powder bed fusion manufactured alloy 718. Metallurgical and Materials Transactions A, 53:2496-2514, Apr 2022. URL: https://doi.org/10.1007/s11661-022-06681-7, doi:10.1007/s11661-022-06681-7. This article has 7 citations.

11. (kjellsson2022hightemperaturefatigue pages 11-12): Henrik Kjellsson, Arun Ramanathan Balachandramurthi, Johan Moverare, and Thomas Hansson. High temperature fatigue performance of electron beam powder bed fusion manufactured alloy 718. Metallurgical and Materials Transactions A, 53:2496-2514, Apr 2022. URL: https://doi.org/10.1007/s11661-022-06681-7, doi:10.1007/s11661-022-06681-7. This article has 7 citations.

12. (kjellsson2022hightemperaturefatigue pages 12-14): Henrik Kjellsson, Arun Ramanathan Balachandramurthi, Johan Moverare, and Thomas Hansson. High temperature fatigue performance of electron beam powder bed fusion manufactured alloy 718. Metallurgical and Materials Transactions A, 53:2496-2514, Apr 2022. URL: https://doi.org/10.1007/s11661-022-06681-7, doi:10.1007/s11661-022-06681-7. This article has 7 citations.

13. (bianchetti2022fatigueperformanceat pages 1-4): C Bianchetti, P Kanouté, and C Davoine. Fatigue performance at 550 c of shot peened and oxidized inconel 718 additively manufactured by laser-powder bed fusion (l-pbf). Unknown journal, 2022.

14. (kjellsson2022hightemperaturefatigue pages 5-7): Henrik Kjellsson, Arun Ramanathan Balachandramurthi, Johan Moverare, and Thomas Hansson. High temperature fatigue performance of electron beam powder bed fusion manufactured alloy 718. Metallurgical and Materials Transactions A, 53:2496-2514, Apr 2022. URL: https://doi.org/10.1007/s11661-022-06681-7, doi:10.1007/s11661-022-06681-7. This article has 7 citations.
