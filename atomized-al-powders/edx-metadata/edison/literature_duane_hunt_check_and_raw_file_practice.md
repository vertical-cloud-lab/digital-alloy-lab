# literature_duane_hunt_check_and_raw_file_practice

Edison task `c4b4c72c-ae48-4b78-aa15-1a46aefc89f9` (success).

## Query

Context. A university lab measured EDS spectra on uncoated, loose aluminum-alloy powders (40-110 um
spheres on carbon tape) in a field-emission SEM with an EDAX Octane Plus silicon drift detector. The
spectra were acquired in, and exported as EMSA/MAS (.msa, ISO 22029) files from, EDAX TEAM EDS v4.5
(a 2017 build). All eight exported spectra (four sample stubs, acquired within about one hour) carry
the header values BEAMKV 15.0 kV; PROBECUR 3.32 nA, which is the value the operator measured with a
Faraday cup before acquiring; REALTIME 0.0 s; ELEVANGLE 35.0 degrees next to a vendor field "TakeOff
Angle 38.7"; and an automatically identified element list that includes Tm and Br. The operator is
confident the column was set to 5 kV, the setting used to image these powders in earlier sessions.
The Duane-Hunt limit (the high-energy end of the bremsstrahlung continuum) fitted on every spectrum
is 5.04-5.09 keV (+/- 0.02 keV), the same within 60 eV on all four stubs, with only 17-43 of about
1.1 million counts above 5.5 keV. Pure Al, pure Si and MgO standards had been measured at 15 kV the
day before. Quantified in NIST DTSA-II as 15 keV spectra against those standards, the analytical
totals came out at 4-8 %.

Question. (1) How is the Duane-Hunt limit used to check the incident beam energy recorded with an EDS
spectrum? How accurately can it be fitted from a silicon drift detector spectrum (in eV); how do
pulse pile-up, incomplete charge collection, low count rates in the high-energy tail, and specimen
charging shift it; and what do NIST's guidance (Newbury and Ritchie; DTSA-II) and ISO standards for
EDS (for example ISO 22309 and ISO 15632) say about checking it routinely? (2) When the header of a
spectrum file records the wrong beam energy, what is recommended practice for the raw files and the
analysis? Should the operator edit the raw file, or keep it unchanged and record the correction
separately (data-integrity and FAIR guidance for instrument data, such as ALCOA+ and the EMSA/MAS
keyword set)? Can such spectra still be quantified correctly, for example against standards measured
at the true beam energy, or by standardless or peak-to-background methods, and with what accuracy
at 5 keV for Al K, Si K and Mg K? (3) How do EDS acquisition programs (EDAX TEAM or APEX, Oxford
AZtec, Bruker ESPRIT, Thermo Fisher Pathfinder) obtain the beam energy, probe current and geometry
they write into a spectrum: from a microscope interface, or from values the user enters, and is a
stale or default value a documented failure? Give numbers with units, and DOIs.


## Answer

Question: Context. A university lab measured EDS spectra on uncoated, loose aluminum-alloy powders (40-110 um
spheres on carbon tape) in a field-emission SEM with an EDAX Octane Plus silicon drift detector. The
spectra were acquired in, and exported as EMSA/MAS (.msa, ISO 22029) files from, EDAX TEAM EDS v4.5
(a 2017 build). All eight exported spectra (four sample stubs, acquired within about one hour) carry
the header values BEAMKV 15.0 kV; PROBECUR 3.32 nA, which is the value the operator measured with a
Faraday cup before acquiring; REALTIME 0.0 s; ELEVANGLE 35.0 degrees next to a vendor field "TakeOff
Angle 38.7"; and an automatically identified element list that includes Tm and Br. The operator is
confident the column was set to 5 kV, the setting used to image these powders in earlier sessions.
The Duane-Hunt limit (the high-energy end of the bremsstrahlung continuum) fitted on every spectrum
is 5.04-5.09 keV (+/- 0.02 keV), the same within 60 eV on all four stubs, with only 17-43 of about
1.1 million counts above 5.5 keV. Pure Al, pure Si and MgO standards had been measured at 15 kV the
day before. Quantified in NIST DTSA-II as 15 keV spectra against those standards, the analytical
totals came out at 4-8 %.

Question. (1) How is the Duane-Hunt limit used to check the incident beam energy recorded with an EDS
spectrum? How accurately can it be fitted from a silicon drift detector spectrum (in eV); how do
pulse pile-up, incomplete charge collection, low count rates in the high-energy tail, and specimen
charging shift it; and what do NIST's guidance (Newbury and Ritchie; DTSA-II) and ISO standards for
EDS (for example ISO 22309 and ISO 15632) say about checking it routinely? (2) When the header of a
spectrum file records the wrong beam energy, what is recommended practice for the raw files and the
analysis? Should the operator edit the raw file, or keep it unchanged and record the correction
separately (data-integrity and FAIR guidance for instrument data, such as ALCOA+ and the EMSA/MAS
keyword set)? Can such spectra still be quantified correctly, for example against standards measured
at the true beam energy, or by standardless or peak-to-background methods, and with what accuracy
at 5 keV for Al K, Si K and Mg K? (3) How do EDS acquisition programs (EDAX TEAM or APEX, Oxford
AZtec, Bruker ESPRIT, Thermo Fisher Pathfinder) obtain the beam energy, probe current and geometry
they write into a spectrum: from a microscope interface, or from values the user enters, and is a
stale or default value a documented failure? Give numbers with units, and DOIs.


# Assessment of the eight SEM–EDS spectra

**The spectra strongly support an electron landing energy near 5 keV, not the exported `BEAMKV 15.0 kV`.** All eight fitted continuum endpoints are 5.04–5.09 keV, whereas only 17–43 of approximately 1.1 million counts per spectrum lie above 5.5 keV. The latter are compatible with sparse artifacts; they do not constitute the substantial continuum expected from 15-keV excitation. The agreement across four stubs also argues against independently varying specimen charging. The fitted endpoints do **not**, however, establish that the column setting was exactly 5.04–5.09 kV: fitting bias, energy calibration and any specimen potential must be evaluated separately. The 4–8% analytical totals obtained using 15-keV standards are not valid compositions. (donovan2024considerationsfordetermining pages 1-1, donovan2024considerationsfordetermining pages 1-2, newbury2015performingelementalmicroanalysis pages 2-4)

## 1. What the Duane–Hunt limit checks

The Duane–Hunt limit is the maximum *generated* bremsstrahlung photon energy. Conservation of energy makes it equal, in keV, to the incident electron **landing energy**, in keV, at the X-ray-generating material. It therefore provides an independent check on the accelerating energy entered in EDS software, rather than a reading of an `.msa` header. An analyst fits the falling, peak-free high-energy continuum, preferably with a continuum-production model **convolved with the calibrated detector response**, and compares the resulting endpoint with the recorded beam energy. Donovan and colleagues caution that material-dependent continuum shape and microscope voltage calibration complicate a simple straight-line extrapolation. DOI: **10.1093/mam/ozae044.097**. (donovan2024considerationsfordetermining pages 1-1, donovan2024considerationsfordetermining pages 1-2)

**Precision is not detector resolution.** Donovan and colleagues give an illustrative SDD full width at half maximum of approximately **121 eV at 5 keV** for a detector specified at 130 eV FWHM at Mn Kα. A well-populated, correctly modeled continuum can locate an endpoint more finely than one FWHM; a fitted **±20 eV** is plausible as a *conditional statistical fit uncertainty*, but the retrieved literature establishes **no universal ±20-eV accuracy guarantee** for SDD endpoint measurements. Check energy-scale calibration, tail counts, continuum model, response function and between-fit variation before treating ±20 eV as absolute accuracy. Their suggestion to subtract roughly one FWHM from a naïve apparent intercept is explicitly a **crude approximation**, not a correction to apply automatically to these fits. (donovan2024considerationsfordetermining pages 1-1, donovan2024considerationsfordetermining pages 1-2)

The principal effects have different directions:

* **Pulse pile-up/coincidence** combines photons into an event at approximately their *summed* energy, creating counts or sum peaks **above** the true endpoint and potentially biasing a naïve fit **upward**. Newbury and Ritchie recommend operating near **10% detector dead time** on strongly excited standards; coincidence becomes progressively more consequential above approximately **15%**. Their published spectra show its growth from **1% to 48% dead time**. DOI: **10.1007/s10853-014-8685-2**. (newbury2015performingelementalmicroanalysis pages 11-13, newbury2014performingelementalmicroanalysis media 907882a1)
* **Finite SDD resolution** spreads correctly generated photon signals across measured channels, including channels above the endpoint; this does not mean that higher-energy photons were generated. **Incomplete charge collection** instead records some photons at *less* than their true energy, creating a low-energy tail and potentially biasing an inadequately modeled cutoff **downward**. Neither effect can turn a substantial 15-keV continuum into the consistently observed 5-keV cutoff. (donovan2024considerationsfordetermining pages 2-3, donovan2024considerationsfordetermining pages 1-1)
* **Sparse counts close to the endpoint** make its extrapolation statistically and model-sensitive; the total of 1.1 million counts does not specify how many informative counts occupy the final continuum channels. The 17–43 events **above 5.5 keV** should not be used as an endpoint fit: their location and shapes need separate pile-up/background assessment. (donovan2024considerationsfordetermining pages 1-1)
* **Negative specimen charging** reduces electron landing energy and moves the generated endpoint **downward**, by approximately **1 keV per kilovolt** of retarding specimen potential; varying charge can smear it. Positive potential would shift landing energy in the opposite direction. Explaining a 15-kV column setting by a roughly 5-keV landing energy would require approximately **10 kV of negative retarding potential**—not a reasonable assumption for all four stubs of nominally metallic spheres without independent evidence of severe electrical isolation. Charging is worth checking, but a shared stale beam-energy entry is the more economical explanation. DOI for an experimental study of charging and landing-energy effects: **10.1017/S1431927604040644**. (jbara2004chargeimplantationmeasurement pages 2-4, donovan2024considerationsfordetermining pages 1-1)

**Routine practice and ISO.** Newbury and Ritchie require matching, reproducible beam energy, electron dose and detector geometry for quantitative unknown–standard comparisons; an independent endpoint check is especially useful after changing voltage, when a file conflicts with the microscope, and when low-energy quantification makes overvoltage important. The cited literature does **not** supply a prescribed frequency such as “fit every spectrum.” The available National Physical Laboratory account identifies **ISO 22309:2011** as guidance for quantitative EDS and energy-scale checks and **ISO 15632:2021** as addressing selected EDS detector performance parameters, including resolution and efficiency. It reports an ISO 22309 quantitative-analysis overvoltage recommendation of at least **1.8**. Neither the retrieved account nor the primary research establishes that these standards **mandate routine Duane–Hunt fitting**, and the ISO normative text was not available here to verify a more specific clause. DOI for the NPL account: **10.47120/npl.MAT135**. (newbury2015performingelementalmicroanalysis pages 11-13, tong2026measurementuncertaintiesof pages 8-11, tong2026measurementuncertaintiesof pages 1-8, tong2026measurementuncertaintiesof pages 15-18)

## 2. Preserve the files; correct the analysis

**Do not silently replace `BEAMKV` in the original exported `.msa` files.** Keep the original TEAM project, eight original ISO/EMSA exports, associated SEM images and instrument logs unmodified; record checksums. Create a dated, attributable correction record linked to each spectrum: original header **15.0 kV**, inferred landing energy **approximately 5.0 keV**, individual fitted endpoints **5.04–5.09 keV**, fit method and uncertainty, independent SEM-setting evidence, the once-measured Faraday-cup current **3.32 nA**, operator, and reason for correction. Enter **5 keV in the analysis configuration** or generate clearly labeled *derived* `.msa` copies if software requires amended metadata; preserve a machine-readable link and change log back to the originals. This implements ALCOA+’s “original” and traceable-correction principle and FAIR’s emphasis on reusable provenance; ISO 22029:2012 describes the exchange format, **not** a license to rewrite source observations. A research-data workflow explicitly recommends versioning corrections rather than overwriting records. DOI: **10.48550/arXiv.2610.15236**. NIST documents exchanging vendor spectra through ISO 22029 into DTSA-II. (shen2026frameworkforan pages 20-21, newbury2024testingtheaccuracy pages 16-18)

Treat metadata fields **independently**. `PROBECUR 3.32 nA` can faithfully record the *one* preceding Faraday-cup measurement without proving the current was measured again for each spectrum. `REALTIME 0.0 s` is not a credible measured duration for a million-count spectrum: recover acquisition/live time and dead time from the native project or log; without them, absolute-dose-dependent unnormalised quantification needs particular caution. `ELEVANGLE 35.0°` and vendor “TakeOff Angle 38.7°” need not refer to the same coordinate convention or local surface; verify detector elevation, working distance, stage tilt and the surface facing the detector rather than arbitrarily replacing either. In particular, a sphere has **no single specimen-relative take-off angle** across its surface. (newbury2015performingelementalmicroanalysis pages 2-4, newbury2015performingelementalmicroanalysis pages 11-13)

The spectrum’s *counts* remain usable after a wrong header is diagnosed. For rigorous **standards-based k-ratio** analysis, acquire Al, Si and MgO standards at the verified **approximately 5-keV landing energy**, with comparable detector conditions, geometry and beam dose; validate current stability and independently identify genuine elements before reprocessing. The previous day’s **15-keV** standards cannot simply be paired with 5-keV unknowns as *measured* k-ratios: excitation, absorption and continuum conditions differ. A validated model might transform reference intensities across voltages, but this is an additional, uncertainty-bearing calculation—not equivalent to matched standards. Newbury and Ritchie allow archived standards when quality assurance confirms that current conditions match those under which the standards were collected. (newbury2015performingelementalmicroanalysis pages 2-4, newbury2015performingelementalmicroanalysis pages 11-13, newbury2024testingtheaccuracy pages 16-18)

**What accuracy is achievable?** At **5 keV**, Al Kα is approximately **1.49 keV**, Si Kα approximately **1.74 keV**, and Mg Kα approximately **1.25 keV**: each is excitable and their principal peaks are substantially separated. NIST’s matched-standard, DTSA-II study reported **263 concentrations, 39 elements and 113 carefully selected materials**; **more than 98%** of results lay within **±5% relative deviation**, and **82%** within **±2%**. DOI: **10.1007/s10853-024-10285-4**. **Those are not uncertainty bounds for these uncoated, loose 40–110-µm spheres.** Surface oxide, carbon tape, particle curvature, local take-off angle and electrical contact can dominate, particularly for the less energetic **Mg K** photons; measure accessible sphere tops and assess surface oxygen, or embed, polish and validate representative particles when defensible bulk compositions are required. NIST’s particle work shows why lowering energy reduces—but does not universally eliminate—shape and absorption artifacts. DOI: **10.6028/jres.107.047**. (newbury2024testingtheaccuracy pages 1-3, newbury2024testingtheaccuracy pages 16-18, small2002theanalysisof pages 2-6, small2002theanalysisof pages 6-7)

A **5-keV standardless** analysis using the correct energy and appropriate detector model can yield *semiquantitative* Al/Mg/Si estimates, but cannot recover the lost standards-based accuracy merely by forcing concentrations to sum to **100 wt%**. Newbury and Ritchie found that one commercial standardless implementation needed roughly **±30% relative** to encompass **95%** of tested results; this is an illustrative cross-material result, **not** a demonstrated element-specific error bar for these spheres. A calibrated **peak-to-background** approach may reduce dependence on absolute probe current or missing timing, but still requires the correct landing energy, suitable continuum/detector modeling and validation against comparable reference specimens; it does not undo particle geometry or surface oxide. Nor should spurious automatically proposed **Tm** or **Br** be accepted without physically accessible, independently supported lines: automatic peak identification is known to fail at low beam energy. DOI: **10.1002/sca.20009**. (newbury2015performingelementalmicroanalysis pages 4-5, newbury2019electronexcitedxraymicroanalysis pages 18-20, newbury2007mistakesencounteredduring pages 1-2)

## 3. Where did the header values come from?

EDS packages can use a **microscope communications interface** for supported SEM settings, **operator-entered acquisition values** when integration is unavailable, and **configured detector/stage geometry** for take-off calculations. A Faraday-cup probe-current measurement must, in particular, be transferred into the EDS record by an interface or an operator; the SDD does not measure incident electron current from its X-ray spectrum. The shared **15.0-kV** entry across eight approximately 5-keV spectra is consistent with an unrefreshed setting, manual field or export mapping—**not proof of which mechanism occurred**. The shared **3.32-nA** value is consistent with the operator’s one session-level measurement and does not independently implicate the energy metadata. Standard-based practice explicitly requires measured or monitored current, beam energy and geometry rather than assuming a plausible header is correct. (newbury2015performingelementalmicroanalysis pages 2-4, newbury2015performingelementalmicroanalysis pages 11-13, newbury2024testingtheaccuracy pages 16-18)

**Vendor-specific evidence limit:** The accessible research and documentation did **not** establish, for **EDAX TEAM v4.5 (2017)** or APEX, **Oxford AZtec, Bruker ESPRIT, or Thermo Fisher Pathfinder**, the exact priority of microscope telemetry versus manual entry for each exported field; nor did they document a specific **TEAM v4.5 stale-value defect**. It would be unsound to assign this error to a named vendor or assert that all five packages fail identically. The discriminating audit is to compare the native TEAM acquisition record, SEM image metadata and microscope session log against the exports, then acquire a conductive reference spectrum after deliberately changing the SEM from **5 to 15 kV** and observe what TEAM displays, stores and exports. Confirm both energy settings by their continuum endpoints and report the result with the instrument/interface configuration. This separates a software-field problem from an actual column-setting or sample-potential problem. (donovan2024considerationsfordetermining pages 1-2, newbury2015performingelementalmicroanalysis pages 2-4)

**Bottom line:** Archive the originals as evidence of a **metadata conflict**, document a separately justified approximately **5-keV** correction, and discard the **4–8%** 15-keV-standard analytical results. Correct-energy reanalysis is scientifically possible; credible **±5% relative** composition claims for these particular loose spheres require matched standards **and** demonstrated control of particle surface and geometry, not the endpoint fit alone. (newbury2024testingtheaccuracy pages 1-3, newbury2015performingelementalmicroanalysis pages 2-4, small2002theanalysisof pages 2-6)

References

1. (donovan2024considerationsfordetermining pages 1-1): John Donovan, Petras Jokubauskas, Nicholas Ritchie, John Fournelle, and Andrew Ducharme. Considerations for determining duane-hunt limits on electron beam instruments. Microscopy and Microanalysis, Jul 2024. URL: https://doi.org/10.1093/mam/ozae044.097, doi:10.1093/mam/ozae044.097. This article has 0 citations and is from a peer-reviewed journal.

2. (donovan2024considerationsfordetermining pages 1-2): John Donovan, Petras Jokubauskas, Nicholas Ritchie, John Fournelle, and Andrew Ducharme. Considerations for determining duane-hunt limits on electron beam instruments. Microscopy and Microanalysis, Jul 2024. URL: https://doi.org/10.1093/mam/ozae044.097, doi:10.1093/mam/ozae044.097. This article has 0 citations and is from a peer-reviewed journal.

3. (newbury2015performingelementalmicroanalysis pages 2-4): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

4. (newbury2015performingelementalmicroanalysis pages 11-13): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

5. (newbury2014performingelementalmicroanalysis media 907882a1): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

6. (donovan2024considerationsfordetermining pages 2-3): John Donovan, Petras Jokubauskas, Nicholas Ritchie, John Fournelle, and Andrew Ducharme. Considerations for determining duane-hunt limits on electron beam instruments. Microscopy and Microanalysis, Jul 2024. URL: https://doi.org/10.1093/mam/ozae044.097, doi:10.1093/mam/ozae044.097. This article has 0 citations and is from a peer-reviewed journal.

7. (jbara2004chargeimplantationmeasurement pages 2-4): Omar Jbara, Slim Fakhfakh, Mohamed Belhaj, and Sebastien Rondot. Charge implantation measurement on electron-irradiated insulating materials by means of a sem technique. Microscopy and Microanalysis, 10:697-710, Dec 2004. URL: https://doi.org/10.1017/s1431927604040644, doi:10.1017/s1431927604040644. This article has 43 citations and is from a peer-reviewed journal.

8. (tong2026measurementuncertaintiesof pages 8-11): V. Tong and K. Mingard. Measurement uncertainties of energy dispersive X-ray spectroscopy in the scanning electron microscope (SEM-EDX/EDS). National Physical Laboratory, Mar 2026. URL: https://doi.org/10.47120/npl.mat135, doi:10.47120/npl.mat135.

9. (tong2026measurementuncertaintiesof pages 1-8): V. Tong and K. Mingard. Measurement uncertainties of energy dispersive X-ray spectroscopy in the scanning electron microscope (SEM-EDX/EDS). National Physical Laboratory, Mar 2026. URL: https://doi.org/10.47120/npl.mat135, doi:10.47120/npl.mat135.

10. (tong2026measurementuncertaintiesof pages 15-18): V. Tong and K. Mingard. Measurement uncertainties of energy dispersive X-ray spectroscopy in the scanning electron microscope (SEM-EDX/EDS). National Physical Laboratory, Mar 2026. URL: https://doi.org/10.47120/npl.mat135, doi:10.47120/npl.mat135.

11. (shen2026frameworkforan pages 20-21): Zhi-Xun Shen, Jin-Ge-Ne Wong, Karen Lei, León Garcia, F. Baumberger, S. Borisenko, A. Bostwick, Ting Cao, Tanny Chavez, Yu-Lin Chen, Monika Choudhary, A. Damascelli, D. Dessau, T. Devereaux, S. Ekahana, Alexei Fedorov, A. Fujimori, Yu-Cheng Guo, M Zahid Hasan, M. Hashimoto, Yu He, P. Hofmann, Z. Hussain, Harold Y. Hwang, Zhu-Run Ji, Chun-Jing Jia, Timur K. Kim, P. King, T. Kondo, A. Lanzara, Chun Lin, Dong-Hui Lu, M. Michiardi, Sung-Kwan Mo, B. Moritz, Laurenz Rettig, E. Rotenberg, Takafumi Sato, Kyle M. Shen, J. Sobota, I. Vishik, Shuo-Long Yang, Ming Yi, and Timothy Zaklama. Framework for an ai-ready arpes community database. ArXiv, Oct 2026. URL: https://doi.org/10.48550/arxiv.2610.15236, doi:10.48550/arxiv.2610.15236. This article has 0 citations.

12. (newbury2024testingtheaccuracy pages 16-18): Dale E. Newbury and Nicholas W. M. Ritchie. Testing the accuracy of low-beam-energy electron-excited x-ray microanalysis with energy-dispersive spectrometry. Journal of Materials Science, 59:19088-19111, Oct 2024. URL: https://doi.org/10.1007/s10853-024-10285-4, doi:10.1007/s10853-024-10285-4. This article has 29 citations and is from a peer-reviewed journal.

13. (newbury2024testingtheaccuracy pages 1-3): Dale E. Newbury and Nicholas W. M. Ritchie. Testing the accuracy of low-beam-energy electron-excited x-ray microanalysis with energy-dispersive spectrometry. Journal of Materials Science, 59:19088-19111, Oct 2024. URL: https://doi.org/10.1007/s10853-024-10285-4, doi:10.1007/s10853-024-10285-4. This article has 29 citations and is from a peer-reviewed journal.

14. (small2002theanalysisof pages 2-6): J.A. Small. The analysis of particles at low accelerating voltages (&lt;= 10 kv) with energy dispersive x-ray spectroscopy (eds). Journal of Research of the National Institute of Standards and Technology, 107:555, Nov 2002. URL: https://doi.org/10.6028/jres.107.047, doi:10.6028/jres.107.047. This article has 71 citations and is from a peer-reviewed journal.

15. (small2002theanalysisof pages 6-7): J.A. Small. The analysis of particles at low accelerating voltages (&lt;= 10 kv) with energy dispersive x-ray spectroscopy (eds). Journal of Research of the National Institute of Standards and Technology, 107:555, Nov 2002. URL: https://doi.org/10.6028/jres.107.047, doi:10.6028/jres.107.047. This article has 71 citations and is from a peer-reviewed journal.

16. (newbury2015performingelementalmicroanalysis pages 4-5): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

17. (newbury2019electronexcitedxraymicroanalysis pages 18-20): Dale E. Newbury and Nicholas W.M. Ritchie. Electron-excited x-ray microanalysis by energy dispersive spectrometry at 50: analytical accuracy, precision, trace sensitivity, and quantitative compositional mapping. Microscopy and Microanalysis, 25:1075-1105, Oct 2019. URL: https://doi.org/10.1017/s143192761901482x, doi:10.1017/s143192761901482x. This article has 96 citations and is from a peer-reviewed journal.

18. (newbury2007mistakesencounteredduring pages 1-2): Dale E. Newbury. Mistakes encountered during automatic peak identification in low beam energy x-ray microanalysis. Scanning, 29 4:137-51, Jul 2007. URL: https://doi.org/10.1002/sca.20009, doi:10.1002/sca.20009. This article has 61 citations.
