Question: In multi-laser and large-format laser powder bed fusion (LPBF / SLM), how accurately can the scan fields of several galvanometer scanners be registered to each other and to the build plate, and how well does that registration hold during a long build? Report, with numbers and citations:
(1) Residual registration errors (in µm, stating whether 1 sigma, RMS or maximum) after calibration of multi-laser LPBF machines with camera-based or in-situ methods: fiducial or reference marks, burned, etched or printed calibration patterns measured by a coaxial (through-the-scan-lens) or off-axis camera, NIST's in-situ multi-laser calibration, and machine makers' or scanner makers' calibration systems (for example Nikon SLM Solutions, EOS, Renishaw, TRUMPF, Colibrium/Concept Laser, SCANLAB, RAYLASE). Give the camera's pixel size, the mark type and how the residual was measured.
(2) Measured drift of scan-field position, scale and rotation during long builds (thermal drift of galvanometer scanners and f-theta optics, chamber and optics warm-up, laser-power-dependent focal shift), in µm over hours, and how often makers recalibrate or correct during a build.
(3) Closed-loop, in-build correction of inter-laser offsets from imaging melt tracks, marks or fiducials, and the residuals achieved.
(4) How accurately a camera can locate a mark through a hot, flowing inert-gas atmosphere over about 0.5 m (refractive-index gradients, heat shimmer), with numbers from LPBF or from comparable machine-vision or metrology settings.
(5) For on-the-fly systems where galvanometer scanners move on a stage or gantry (laser marking, micromachining, display processing, or LPBF), the registration methods used and the stitching residuals reported.
Finish with a table: method, camera or pixel size, achieved residual (µm, with statistic), conditions, and source. Say clearly where no published number exists.


## Scan-Field Registration Accuracy in Multi-Laser and Large-Format LPBF

### (1) Residual Registration Errors After Calibration

Multi-laser LPBF machines are calibrated by burning or marking patterns onto a substrate and measuring their positions with a camera or coordinate-measurement system. The achievable registration residuals depend strongly on the measurement instrument and calibration methodology.

**NIST camera-based calibration.** Yeung and Grantham at NIST developed an in-situ method in which a Basler daA2500-14um CMOS camera (2.2 µm sensor pixel pitch, 2592 × 1944 pixels) directly images an attenuated laser beam at 100 commanded grid nodes. After applying a linear scaling correction to the galvanometer coordinates, the mean position error was reduced from 133.1 µm to **7.9 µm (mean)** (yeung2022lasercalibrationfor pages 4-8). The conventional "mark and measure" method—burning a pattern onto a metal plate and evaluating it with a CMM—was stated to have an accuracy "on the order of 20 µm" (yeung2022lasercalibrationfor pages 1-4).

**Dual-laser alignment with high-precision optical metrology.** Searle et al. (2024) calibrated a dual-laser LPBF system by marking concentric circles on paper at the focal plane and measuring them with a Mitutoyo Quick Vision Apex optical CMM (rated precision 0.01 µm, measurement repeatability ±3 µm). The post-optimization average inter-laser deviation across a 150 mm baseplate was **17 ± 9 µm** (searle2024parameterpredictionand pages 5-6). When the same circles were instead measured with a Ricoh IMc4500 flat-bed scanner at 600 dpi (42.3 µm pixel), the method could not consistently achieve average misalignment below 100 µm, and the measurement repeatability was only ±60 µm, indicating that the sensor resolution was the limiting factor (searle2024parameterpredictionand pages 4-5).

**Vision-based in-situ galvo calibration.** Le and Quinsat (2020) used a VIEWORKS VC-71MC camera (10,000 × 7,096 pixels, 3.1 µm pixel pitch) to image laser spots directly and build a correction table for a prototype LPBF galvanometric scanner. The post-calibration residual was **30 µm average**, with 80% of positions below 40 µm and a maximum below 75 µm (le2020insitucalibration pages 26-29, le2020insitucalibration pages 21-26). The authors noted that an unnamed industrial LPBF machine achieved 95% of positions below 20 µm and a maximum below 25 µm (le2020insitucalibration pages 21-26).

**3D-scanner-based galvo calibration.** Mikkelstrup et al. (2023) used a 3D laser-line scanner (100 µm resolution) to locate laser-marked fiducials in situ. After applying a radial-basis-function correction, 80% of Euclidean deviations were below **80 µm**, with a maximum of 135 µm on a 150 × 150 mm² field (mikkelstrup2023threedimensionalscanningapplied pages 16-17). The measurement resolution limited the achievable accuracy.

**Machine-maker patents.** Nikon SLM Solutions (Roesgen, US 12,128,478 B2) disclosed a method in which a 3D test sample is printed in situ using the production process and its measured geometry is compared with nominal values. Temperature-rate thresholds on the scanner, enclosure, and substrate must be satisfied before calibration layers are formed, to avoid thermally induced beam shifts (US12128478B2 pages 1-4, US12128478B2 pages 14-16). No numerical residual is published. GE Additive (Gold, US 12,309,327 B2) disclosed an automated calibration loop in which a camera images single-layer beads produced by multiple lasers, and software iteratively adjusts beam-steering transfer functions until a predetermined tolerance is met (US12309327B2 pages 13-16, US12309327B2 pages 10-13). Again, no numerical residual is stated. No published calibration-accuracy numbers were found for EOS, Renishaw, TRUMPF, or RAYLASE multi-laser LPBF systems specifically.

---

### (2) Drift of Scan-Field Position During Long Builds

**Galvanometer scanner thermal drift.** SCANLAB technical literature states that an uncorrected scan system can drift by up to **60 µm over eight hours** (approximately 7.5 µm/h), driven primarily by thermal effects in the electronics and motor unit. With active water cooling, drift compensation, and periodic recalibration using a high-precision position detector, long-term accuracy can be maintained at "a few micrometres" (agUnknownyearnewdevelopmentsand pages 4-6).

**Multi-laser inter-field drift during LPBF builds.** Searle et al. (2024) monitored scan-field alignment during a dual-laser build by periodically printing fiducial puck towers and measuring cross-hair marks. The measured inter-scanner offset grew to an **average maximum of 53 µm** by the end of the build, while a thermal-expansion model predicted 32 µm based on the aluminum optical-box structure temperature. The discrepancy was attributed to higher internal optical-system temperatures than the externally measured value (searle2024parameterpredictionand pages 5-6). Their required lateral alignment uncertainty for synergistic leading/trailing scanning was ≤20 µm (searle2024parameterpredictionand pages 4-5).

**Nikon SLM Solutions temperature-controlled calibration.** The Nikon SLM Solutions patent addresses thermal expansion of the substrate by tabulating coefficients of thermal expansion (e.g. aluminum 23.8 × 10⁻⁶ K⁻¹ at 0–100 °C) and by requiring that calibration layers be built only when the temperature variation rate of the optical elements, enclosure, and substrate is below specified thresholds (US12128478B2 pages 22-25, US12128478B2 pages 18-20). No specific recalibration interval during a production build is published.

**Recalibration frequency.** No machine maker has openly published the recalibration interval used during production builds. The GE Additive patent describes iterative build–measure–correct cycles that can be executed automatically between layers or at scheduled intervals, but neither the interval nor the tolerance is specified (US12309327B2 pages 16-18).

---

### (3) Closed-Loop, In-Build Correction of Inter-Laser Offsets

GE Additive's patent (Gold, US 12,309,327 B2) is the most explicit description of a closed-loop inter-laser correction system. Each laser produces a calibration bead; a camera images the resulting tracks; software extracts endpoint or overlap positions, compares them with a standard, and adjusts galvanometer transfer-function parameters. The cycle repeats until tolerances are met. An alternative path uses photodiode, PMT, or microphone melt-pool emission signatures to detect bead overlap conditions and drive correction (US12309327B2 pages 13-16, US12309327B2 pages 16-18). **No numerical residual after closed-loop correction has been published** in any peer-reviewed or patent source found.

Searle et al. (2024) demonstrated in-build monitoring of drift using printed puck towers and concentric-circle marks measured by an optical CMM, observing 53 µm of thermal drift. They proposed but did not implement closed-loop in-process alignment correction using high-resolution powder-bed cameras (searle2024parameterpredictionand pages 5-6, searle2024parameterpredictionand pages 6-7).

---

### (4) Camera Accuracy Through Hot, Flowing Inert-Gas Atmospheres

No study was found that directly measures camera mark-location accuracy through a hot, flowing inert-gas atmosphere inside an LPBF chamber. However, the digital image correlation (DIC) literature provides directly analogous quantitative data for imaging through thermal convection over comparable path lengths.

Jones and Reu (2018) modeled heat-haze-induced apparent displacement as approximately **90 µm** for a temperature gradient from 25 °C to 150 °C across a 0.1 m field of view, through a 0.2 m heated-air path at 0.3 m camera distance (image scale ~117 µm/pixel) (jones2017distortionofdigital pages 12-14, jones2017distortionofdigital pages 14-17). In outdoor experiments over a 6 m path with hot lighting, the displacement error was approximately **100 µm**; indoors under controlled conditions but still through heated air, the error was approximately **15 µm** (jones2017distortionofdigital pages 7-12).

Dastidar et al. (2023) predicted a heat-haze displacement bias of **58–69 µm** (about 11–13 pixels at 5.5 µm pixel pitch) for a temperature difference of 80–95 °C through a 0.22 m affected optical path (dastidar2023experimentalquantificationof pages 9-11).

Gao et al. (2024) measured thermal-airflow-induced spatial standard deviations in topography measurement of 9.8 µm at 140 °C and 12.3 µm at 160 °C, reduced to 5.9 µm and 6.4 µm respectively after deep-learning-based image correction.

For an LPBF chamber with ~0.5 m path through gas at 50–200 °C with flowing argon or nitrogen, the expected imaging-position error from refractive-index gradients is on the order of **10–100 µm** depending on the temperature gradient, flow velocity, gas species, and temporal averaging. This represents a potentially significant contribution to mark-location uncertainty for off-axis bed cameras, which must image through the full chamber atmosphere.

---

### (5) On-the-Fly Galvanometer-on-Gantry/Stage Systems

**Solar cell on-the-fly processing.** Hoppe et al. (2025) demonstrated an on-the-fly solar cell processing system in which wafers move on a conveyor belt while an FPGA-based optical tracking sensor array measures speed fluctuations and feeds position corrections to a SCANLAB intelliSCAN galvanometer scanner. The residual laser-marking deviation was **13.2 µm (1σ)**, reduced from 82.2 µm (1σ) without compensation—a sixfold improvement. The remaining error was attributed to a 10.2 ms sensor-to-galvo delay (hoppe2025oscillationcompensationin pages 10-11, hoppe2025oscillationcompensationin pages 1-2). The intrinsic absolute positioning accuracy of the galvanometer scanner at 330 mm focal length was stated as approximately **13–20 µm** (hoppe2025oscillationcompensationin pages 3-4).

**Large-area galvo-field stitching.** Delgado (2016) used a vision system (IDS UI-6140SE-M-GL CCD camera) coaxially coupled to a Raylase Miniscan-7 galvanometer scanner with a 160.1 mm f-theta lens. Without correction, the Y-direction mean stitching error was 46.4 µm (RMS ≈55 µm). With per-structure individual correction using imaged endpoints of micromachined features, the X-axis RMS residual was reduced to **8.1 µm** and the Y-axis mean residual to **−11.5 µm** (delgado2016minimizingstitchingerrors pages 5-6).

**General scan-head specifications.** SCANLAB technical literature states that conventionally calibrated scan systems achieve "a few tens of micrometres" static precision, while specially optimized micromachining scan systems reach tracking accuracy within "a few micrometres" (agUnknownyearnewdevelopmentsand pages 4-6, agUnknownyearnewdevelopmentsand pages 2-4).

---

### Summary Table

The following table consolidates the quantitative findings across all five topics:

| Method / application | Camera or sensor (pixel size) | Mark type / measurement | Achieved residual (µm, statistic) | Conditions | Source |
|---|---|---|---|---|---|
| NIST camera-based laser-position calibration | Basler daA2500-14um CMOS, 2592 × 1944; **2.2 µm sensor pixels** | Attenuated laser spot imaged directly through neutral-density filters; spot centroid compared with 100 commanded grid positions | **7.9 µm mean position error** after linear correction; 133.1 µm before correction | Single-scanner PBF calibration; correction scales X by 0.9334 and Y by 0.9199; not an inter-laser statistic | Yeung & Grantham (2022) (yeung2022lasercalibrationfor pages 1-4, yeung2022lasercalibrationfor pages 4-8) |
| NIST conventional “mark-and-measure” calibration | CMM; camera/pixel size not applicable | Pattern burned into a metal plate and measured by CMM | **≈20 µm stated method accuracy**; statistic and post-calibration residual not specified | Conventional PBF scan-field calibration; not explicitly multi-laser | Yeung & Grantham (2022) (yeung2022lasercalibrationfor pages 1-4) |
| Dual-laser LPBF alignment using optical coordinate metrology | Mitutoyo Quick Vision Apex; rated precision 0.01 µm, **±3 µm measurement repeatability**; camera pixel size not published | Concentric-circle patterns laser-marked on paper; circle centers fitted and Procrustes transforms optimized | **17 ± 9 µm average deviation**; “±” reported by source, but not explicitly identified as 1σ | Two scan fields registered across a 150 mm baseplate | Searle et al. (2024) (searle2024parameterpredictionand pages 5-6) |
| Dual-laser LPBF alignment using flat-bed imaging | Ricoh IMc4500, 600 dpi; **42.3 µm/pixel** | Laser-burned circle columns on paper; thresholding and center-of-mass localization | Could **not consistently achieve <100 µm average misalignment**; repeated-image measurement repeatability **±60 µm** | Preliminary dual-laser calibration; measurement resolution was limiting | Searle et al. (2024) (searle2024parameterpredictionand pages 4-5) |
| Vision-based in-situ LPBF galvo calibration | VIEWORKS VC-71MC CMOS, 10,000 × 7,096; **3.1 µm sensor pixels** | Direct laser-spot imaging; corrected camera lens/perspective distortion; measured positions used to identify scanner correction model | **30 µm average**; **<75 µm maximum**; **80% <40 µm** | Prototype LPBF machine; before calibration ≈380–390 µm average and ≈1,000 µm maximum | Le & Quinsat (2020) (le2020insitucalibration pages 4-8, le2020insitucalibration pages 26-29, le2020insitucalibration pages 21-26) |
| Industrial LPBF scanner calibration cited by Le & Quinsat | Not specified | Position checks across scan field; mark/camera method not specified in retrieved text | **95% <20 µm; maximum <25 µm** | Comparator industrial LPBF result cited by Le & Quinsat, not their prototype | Le & Quinsat (2020) (le2020insitucalibration pages 21-26) |
| In-situ galvo calibration using 3D scanning | 3D laser-line scanner; **100 µm X–Y resolution** rather than sensor pixel pitch | Laser-marked fiducials captured as a point cloud; radial-basis-function correction | **80% <80 µm** Euclidean deviation; **135 µm maximum** on 150 × 150 mm field | General galvanometric scanner calibration under in-process conditions; not a multi-laser LPBF registration test | Mikkelstrup et al. (2023) (mikkelstrup2023threedimensionalscanningapplied pages 16-17, mikkelstrup2023threedimensionalscanningapplied pages 12-14) |
| Scan-head long-term thermal drift | Internal position detector/inspection sensor; pixel size not applicable | Scan-position drift caused mainly by electronics and motor heating | **Up to 60 µm maximum over 8 h uncorrected** (≈7.5 µm/h average rate if treated linearly) | Generic scan head; water cooling, self-calibration and periodic recalibration can reduce long-term error to a few micrometres | SCANLAB technical literature (agUnknownyearnewdevelopmentsand pages 4-6) |
| Multi-laser scan-field drift during an LPBF build | Optical metrology of marks plus thermocouple; camera pixel size not published | Cross-hairs/concentric circles scanned onto printed puck towers; circles least-squares fitted at subpixel resolution | **53 µm maximum average inter-field offset by build end**; **32 µm predicted** from aluminum-structure thermal expansion | Long dual-laser build; initial static alignment was 17 ± 9 µm | Searle et al. (2024) (searle2024parameterpredictionand pages 5-6) |
| GE Additive automated beam-scan calibration and correction | Calibrated camera or down-beam camera; optional photodiode/PMT/acoustic melt-pool sensors; pixel size not published | Single-layer beads, endpoints and overlap artifacts made by separate lasers; image or emission comparison drives transfer-function/beam-steering correction | **No published numerical residual or tolerance** | Patent describes iterative build–measure–correct cycles and possible in-process monitoring | Gold, US12309327B2 (2025) (US12309327B2 pages 13-16, US12309327B2 pages 10-13, US12309327B2 pages 16-18) |
| Nikon SLM Solutions in-situ calibration | Optical imaging or CMM; pixel size not published; temperature sensors monitor scanner, enclosure and substrate | Three-dimensional calibration sample printed using the production layer process; measured geometry compared with nominal geometry | **No published numerical residual, positional tolerance or thermal-stability threshold** | Calibration layers formed only after scanner/enclosure/substrate temperature-rate criteria are met | Roesgen, US12128478B2 (2024) (US12128478B2 pages 1-4, US12128478B2 pages 14-16, US12128478B2 pages 18-20) |
| On-the-fly solar-cell laser processing | FPGA optical tracking-sensor array; pixel size not reported | Tracks moving wafer surface and feeds position correction to a galvanometer scanner; laser-mark deviations measured | **13.2 µm (1σ)** after compensation, versus **82.2 µm (1σ)** uncorrected; estimated sensor-delay contribution 5.8 µm (1σ) | Conveyor-belt processing; remaining error dominated by ≈10.2 ms sensor/control delay | Hoppe et al. (2025) (hoppe2025oscillationcompensationin pages 10-11, hoppe2025oscillationcompensationin pages 1-2, hoppe2025oscillationcompensationin pages 7-8) |
| Large-area galvo-field stitching | IDS UI-6140SE-M-GL monochrome CCD; pixel size not reported | Endpoints of micromachined structures imaged at adjacent sub-field boundaries; individual error vectors correct each structure | X: **8.1 µm RMS** after individual correction (15.8 µm RMS uncorrected); Y: **−11.5 µm mean** residual, indicating overlap (46.4 µm mean uncorrected) | Raylase Miniscan-7, 160.1 mm f-theta lens; step-and-stitch large-area processing | Delgado (2016) (delgado2016minimizingstitchingerrors pages 5-6, delgado2016minimizingstitchingerrors pages 3-5) |
| Galvanometer absolute positioning on a flat workpiece | SCANLAB intelliSCAN-class galvo; pixel size not applicable | Scanner position relative to commanded coordinates | **≈13–20 µm absolute positioning accuracy**; statistic not stated | 330 mm focal length; flat workpiece; conveyor alignment and velocity errors must each remain below ≈10 µm | Hoppe et al. (2025) (hoppe2025oscillationcompensationin pages 3-4) |
| Heat-haze error in DIC imaging | Object scale **≈117 µm/pixel** | Apparent displacement of a static target caused by refractive-index gradients | **≈90 µm modeled displacement**; controlled indoor long-path example ≈15 µm | Model: 25–150 °C across 0.1 m, 0.2 m heated-air path and 0.3 m distance to camera; indoor example used a different ≈6 m setup | Jones & Reu (2018) (jones2017distortionofdigital pages 12-14, jones2017distortionofdigital pages 14-17, jones2017distortionofdigital pages 7-12) |
| Heat-haze error in stereo-DIC | **5.5 µm sensor pixels** | Apparent static-target displacement through naturally convecting hot air | **58.4–69.4 µm predicted bias** (≈10.6–12.6 pixels); statistic not stated | Temperature difference 80–95 °C across a 0.04 m field; heat-affected path/geometry ≈0.22–0.23 m | Dastidar et al. (2023) (dastidar2023experimentalquantificationof pages 9-11) |
| Thermal-airflow distortion in warpage metrology | Speckle-based 3D-DIC; pixel size not given | Static step-block/topography measurements through heated airflow; transformer-based image correction | Spatial SD **9.829 → 5.943 µm at 140 °C** and **12.318 → 6.418 µm at 160 °C** after correction | Microelectronic-package thermal-reliability metrology; comparable hot-air optical disturbance, not LPBF | Gao et al. (2024), as retrieved in the literature search; quantitative values summarized in source abstract |


*Table: Quantitative calibration, drift, hot-gas imaging and on-the-fly stitching benchmarks relevant to multi-laser and large-format LPBF. Statistics are preserved as reported, and rows explicitly identify cases where vendors publish a method but no residual.*

### Key Findings and Gaps

The best-demonstrated multi-laser LPBF registration residual in the open literature is **17 ± 9 µm average** (Searle et al., 2024), achieved with a high-precision optical CMM rather than an in-process camera. NIST's camera-based single-scanner calibration achieved 7.9 µm mean (Yeung & Grantham, 2022), and an unnamed industrial LPBF machine achieved 95% < 20 µm (cited by Le & Quinsat, 2020). Thermal drift during builds adds 30–60 µm of uncompensated inter-laser offset over hours. Machine makers (Nikon SLM Solutions, GE Additive) have patented closed-loop in-build correction systems, but **no published numerical residual for a closed-loop in-process correction exists** in the accessible literature. Atmospheric heat shimmer through ~0.2–0.5 m hot-gas paths introduces apparent position errors of 10–100 µm, which represents a significant uncharacterized error source for off-axis bed cameras in LPBF chambers. On-the-fly galvo-on-gantry systems achieve 8–13 µm residuals with active tracking or vision-based correction.

**Where no published number exists:**
- Closed-loop in-build inter-laser correction residual (all LPBF machine makers)
- EOS, Renishaw, TRUMPF, Colibrium/Concept Laser multi-laser calibration residuals
- Camera mark-location accuracy specifically measured through an LPBF inert-gas atmosphere
- Focal-shift magnitude as a function of laser power in LPBF galvo optics (qualitative mentions only)
- SCANLAB or RAYLASE published calibration accuracy specifications for multi-scanner LPBF configurations

References

1. (yeung2022lasercalibrationfor pages 4-8): Ho Yeung and Steven Grantham. Laser calibration for powder bed fusion additive manufacturing process. Jan 2022. URL: https://doi.org/10.26153/tsw/44220, doi:10.26153/tsw/44220. This article has 12 citations.

2. (yeung2022lasercalibrationfor pages 1-4): Ho Yeung and Steven Grantham. Laser calibration for powder bed fusion additive manufacturing process. Jan 2022. URL: https://doi.org/10.26153/tsw/44220, doi:10.26153/tsw/44220. This article has 12 citations.

3. (searle2024parameterpredictionand pages 5-6): S. Searle, M. Vanini, L. Vanmunster, and B. Vrancken. Parameter prediction and laser alignment for synergistic multi-laser powder bed fusion. Procedia CIRP, 124:82-88, Jan 2024. URL: https://doi.org/10.1016/j.procir.2024.08.076, doi:10.1016/j.procir.2024.08.076. This article has 8 citations and is from a peer-reviewed journal.

4. (searle2024parameterpredictionand pages 4-5): S. Searle, M. Vanini, L. Vanmunster, and B. Vrancken. Parameter prediction and laser alignment for synergistic multi-laser powder bed fusion. Procedia CIRP, 124:82-88, Jan 2024. URL: https://doi.org/10.1016/j.procir.2024.08.076, doi:10.1016/j.procir.2024.08.076. This article has 8 citations and is from a peer-reviewed journal.

5. (le2020insitucalibration pages 26-29): Van Thao Le and Yann Quinsat. In situ calibration of galvanometric scanning head for laser powder bed fusion machines based on a vision system. The International Journal of Advanced Manufacturing Technology, 111:1767-1783, Oct 2020. URL: https://doi.org/10.1007/s00170-020-06189-7, doi:10.1007/s00170-020-06189-7. This article has 19 citations.

6. (le2020insitucalibration pages 21-26): Van Thao Le and Yann Quinsat. In situ calibration of galvanometric scanning head for laser powder bed fusion machines based on a vision system. The International Journal of Advanced Manufacturing Technology, 111:1767-1783, Oct 2020. URL: https://doi.org/10.1007/s00170-020-06189-7, doi:10.1007/s00170-020-06189-7. This article has 19 citations.

7. (mikkelstrup2023threedimensionalscanningapplied pages 16-17): Anders Faarbæk Mikkelstrup, Georgi Nikolaev Nikolov, and Morten Kristiansen. Three-dimensional scanning applied for flexible and in situ calibration of galvanometric scanner systems. Sensors, 23:2142, Feb 2023. URL: https://doi.org/10.3390/s23042142, doi:10.3390/s23042142. This article has 9 citations and is from a peer-reviewed journal.

8. (US12128478B2 pages 1-4): Lukas Roesgen. Method and apparatus for calibrating optical elements. Patent (WO,EP,US,CN,JP), 2024.

9. (US12128478B2 pages 14-16): Lukas Roesgen. Method and apparatus for calibrating optical elements. Patent (WO,EP,US,CN,JP), 2024.

10. (US12309327B2 pages 13-16): Scott Alan Gold. Automated beam scan calibration, alignment, and adjustment. Patent (US,DE), 2025.

11. (US12309327B2 pages 10-13): Scott Alan Gold. Automated beam scan calibration, alignment, and adjustment. Patent (US,DE), 2025.

12. (agUnknownyearnewdevelopmentsand pages 4-6): S AG. New developments and applications in scan head technology. Unknown journal, Unknown year.

13. (US12128478B2 pages 22-25): Lukas Roesgen. Method and apparatus for calibrating optical elements. Patent (WO,EP,US,CN,JP), 2024.

14. (US12128478B2 pages 18-20): Lukas Roesgen. Method and apparatus for calibrating optical elements. Patent (WO,EP,US,CN,JP), 2024.

15. (US12309327B2 pages 16-18): Scott Alan Gold. Automated beam scan calibration, alignment, and adjustment. Patent (US,DE), 2025.

16. (searle2024parameterpredictionand pages 6-7): S. Searle, M. Vanini, L. Vanmunster, and B. Vrancken. Parameter prediction and laser alignment for synergistic multi-laser powder bed fusion. Procedia CIRP, 124:82-88, Jan 2024. URL: https://doi.org/10.1016/j.procir.2024.08.076, doi:10.1016/j.procir.2024.08.076. This article has 8 citations and is from a peer-reviewed journal.

17. (jones2017distortionofdigital pages 12-14): E.M.C. Jones and P.L. Reu. Distortion of digital image correlation (dic) displacements and strains from heat waves. Experimental Mechanics, 58:1133-1156, Nov 2017. URL: https://doi.org/10.1007/s11340-017-0354-3, doi:10.1007/s11340-017-0354-3. This article has 107 citations and is from a peer-reviewed journal.

18. (jones2017distortionofdigital pages 14-17): E.M.C. Jones and P.L. Reu. Distortion of digital image correlation (dic) displacements and strains from heat waves. Experimental Mechanics, 58:1133-1156, Nov 2017. URL: https://doi.org/10.1007/s11340-017-0354-3, doi:10.1007/s11340-017-0354-3. This article has 107 citations and is from a peer-reviewed journal.

19. (jones2017distortionofdigital pages 7-12): E.M.C. Jones and P.L. Reu. Distortion of digital image correlation (dic) displacements and strains from heat waves. Experimental Mechanics, 58:1133-1156, Nov 2017. URL: https://doi.org/10.1007/s11340-017-0354-3, doi:10.1007/s11340-017-0354-3. This article has 107 citations and is from a peer-reviewed journal.

20. (dastidar2023experimentalquantificationof pages 9-11): Aniket Ghosh Dastidar, Abderrahmane Ayadi, and Marie-France Lacrampe. Experimental quantification of heat haze errors in stereo-dic displacements: application to thermoplastics thermoforming temperature range. Mechanics &amp; Industry, 24:39, Jan 2023. URL: https://doi.org/10.1051/meca/2023034, doi:10.1051/meca/2023034. This article has 3 citations and is from a peer-reviewed journal.

21. (hoppe2025oscillationcompensationin pages 10-11): Georg Hoppe, Jale Schneider, Jan Frederik Nekarda, Ralf Preu, Fabian Meyer, and Moritz Diehl. Oscillation compensation in on-the-fly laser processing via optical tracking sensors. IEEE Transactions on Automation Science and Engineering, 22:19254-19265, Jan 2025. URL: https://doi.org/10.1109/tase.2025.3589129, doi:10.1109/tase.2025.3589129. This article has 1 citations and is from a domain leading peer-reviewed journal.

22. (hoppe2025oscillationcompensationin pages 1-2): Georg Hoppe, Jale Schneider, Jan Frederik Nekarda, Ralf Preu, Fabian Meyer, and Moritz Diehl. Oscillation compensation in on-the-fly laser processing via optical tracking sensors. IEEE Transactions on Automation Science and Engineering, 22:19254-19265, Jan 2025. URL: https://doi.org/10.1109/tase.2025.3589129, doi:10.1109/tase.2025.3589129. This article has 1 citations and is from a domain leading peer-reviewed journal.

23. (hoppe2025oscillationcompensationin pages 3-4): Georg Hoppe, Jale Schneider, Jan Frederik Nekarda, Ralf Preu, Fabian Meyer, and Moritz Diehl. Oscillation compensation in on-the-fly laser processing via optical tracking sensors. IEEE Transactions on Automation Science and Engineering, 22:19254-19265, Jan 2025. URL: https://doi.org/10.1109/tase.2025.3589129, doi:10.1109/tase.2025.3589129. This article has 1 citations and is from a domain leading peer-reviewed journal.

24. (delgado2016minimizingstitchingerrors pages 5-6): Moises Alberto Ortega Delgado. Minimizing stitching errors for large area laser surface processing. Journal of Laser Micro Nanoengineering, 11:192-198, Jul 2016. URL: https://doi.org/10.2961/jlmn.2016.02.0008, doi:10.2961/jlmn.2016.02.0008. This article has 3 citations and is from a peer-reviewed journal.

25. (agUnknownyearnewdevelopmentsand pages 2-4): S AG. New developments and applications in scan head technology. Unknown journal, Unknown year.

26. (le2020insitucalibration pages 4-8): Van Thao Le and Yann Quinsat. In situ calibration of galvanometric scanning head for laser powder bed fusion machines based on a vision system. The International Journal of Advanced Manufacturing Technology, 111:1767-1783, Oct 2020. URL: https://doi.org/10.1007/s00170-020-06189-7, doi:10.1007/s00170-020-06189-7. This article has 19 citations.

27. (mikkelstrup2023threedimensionalscanningapplied pages 12-14): Anders Faarbæk Mikkelstrup, Georgi Nikolaev Nikolov, and Morten Kristiansen. Three-dimensional scanning applied for flexible and in situ calibration of galvanometric scanner systems. Sensors, 23:2142, Feb 2023. URL: https://doi.org/10.3390/s23042142, doi:10.3390/s23042142. This article has 9 citations and is from a peer-reviewed journal.

28. (hoppe2025oscillationcompensationin pages 7-8): Georg Hoppe, Jale Schneider, Jan Frederik Nekarda, Ralf Preu, Fabian Meyer, and Moritz Diehl. Oscillation compensation in on-the-fly laser processing via optical tracking sensors. IEEE Transactions on Automation Science and Engineering, 22:19254-19265, Jan 2025. URL: https://doi.org/10.1109/tase.2025.3589129, doi:10.1109/tase.2025.3589129. This article has 1 citations and is from a domain leading peer-reviewed journal.

29. (delgado2016minimizingstitchingerrors pages 3-5): Moises Alberto Ortega Delgado. Minimizing stitching errors for large area laser surface processing. Journal of Laser Micro Nanoengineering, 11:192-198, Jul 2016. URL: https://doi.org/10.2961/jlmn.2016.02.0008, doi:10.2961/jlmn.2016.02.0008. This article has 3 citations and is from a peer-reviewed journal.
