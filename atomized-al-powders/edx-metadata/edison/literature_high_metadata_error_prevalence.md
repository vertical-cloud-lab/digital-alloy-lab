# literature_high_metadata_error_prevalence

Edison task `b11185f2-c680-4236-94a7-a8ba0d4c0831` (success).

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

Question. How common is it for SEM images and EDS spectra to carry wrong acquisition metadata, and
what quantitative evidence is there? Metadata here means the beam energy (accelerating voltage or
landing energy), probe current, live and real time, take-off angle and working distance,
magnification or pixel size, and detector energy calibration. Look for: (1) audits or surveys of
microscope and microanalysis metadata (in instrument files, in shared or published data sets and
repositories, and in papers), with error or omission rates; (2) interlaboratory comparisons and
round robins in SEM/EDS and EPMA where wrong or inconsistent parameters, entered by the operator or
supplied by the software, explained outlying results; (3) the measured accuracy of the nominal
accelerating voltage, magnification or scale, and probe current against calibration standards (for
example Duane-Hunt checks of the high voltage, or magnification calibration against reference
materials), with typical and worst-case errors; (4) published cases where the beam energy recorded
by an EDS system disagreed with the actual landing energy, and why: EDS software that is not
interfaced with the SEM, so that kV, current and geometry are typed in by hand or carried over from
an earlier session; beam deceleration or stage bias; specimen charging; high-voltage
miscalibration; (5) how often automatic peak identification lists wrong elements. Say which of these
are documented with numbers and which only as warnings or anecdotes. Give numbers with units, and
DOIs.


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

Question. How common is it for SEM images and EDS spectra to carry wrong acquisition metadata, and
what quantitative evidence is there? Metadata here means the beam energy (accelerating voltage or
landing energy), probe current, live and real time, take-off angle and working distance,
magnification or pixel size, and detector energy calibration. Look for: (1) audits or surveys of
microscope and microanalysis metadata (in instrument files, in shared or published data sets and
repositories, and in papers), with error or omission rates; (2) interlaboratory comparisons and
round robins in SEM/EDS and EPMA where wrong or inconsistent parameters, entered by the operator or
supplied by the software, explained outlying results; (3) the measured accuracy of the nominal
accelerating voltage, magnification or scale, and probe current against calibration standards (for
example Duane-Hunt checks of the high voltage, or magnification calibration against reference
materials), with typical and worst-case errors; (4) published cases where the beam energy recorded
by an EDS system disagreed with the actual landing energy, and why: EDS software that is not
interfaced with the SEM, so that kV, current and geometry are typed in by hand or carried over from
an earlier session; beam deceleration or stage bias; specimen charging; high-voltage
miscalibration; (5) how often automatic peak identification lists wrong elements. Say which of these
are documented with numbers and which only as warnings or anecdotes. Give numbers with units, and
DOIs.


## Prevalence of Wrong Acquisition Metadata in SEM Images and EDS Spectra

### 1. Audits and Surveys of Microscope Metadata in Published Literature

The largest systematic audit of SEM metadata accuracy in the peer-reviewed literature was conducted by Richardson et al. (2025), who examined 1,067,108 materials science and engineering articles from 50 journals published since 2010. Among 11,314 articles where the SEM manufacturer and model could be identified from metadata banners embedded in published figures, 21.2% (2,400 articles) contained metadata that did not match the SEM manufacturer or model stated in the manuscript text, while an additional 24.7% (2,799 articles) failed to disclose at least some instruments used (richardson2025widespreadmisidentificationof pages 1-2, richardson2025widespreadmisidentificationof pages 6-8). Manual review of 150 flagged articles yielded a false-classification rate of only 0.67% (richardson2025widespreadmisidentificationof pages 6-8). The authors' detection pipeline had a high false-negative rate—a comparison with PubPeer observations suggested the true prevalence may be more than twice the detected rate (richardson2025widespreadmisidentificationof pages 8-10). Articles with SEM misidentification were 1.8 times more likely to have PubPeer concerns, and recurring patterns suggested possible paper-mill involvement (richardson2025widespreadmisidentificationof pages 11-13, richardson2025widespreadmisidentificationof pages 10-11). These findings are documented with numbers but concern instrument identity (make/model), not the specific numerical acquisition fields (kV, current, time, angles) that the question asks about.

No published audit was found that systematically checks the accuracy of EDS file-header fields such as BEAMKV, PROBECUR, REALTIME, LIVETIME, ELEVANGLE, or working distance across a repository or dataset of EMSA/MAS (.msa) files or vendor-format spectra. This gap means the prevalence of stale or incorrect numerical metadata in EDS spectrum files remains unquantified by the literature.

### 2. Interlaboratory Comparisons and Round Robins

Two major round robins provide quantitative data on how inconsistent operating conditions affect SEM/EDS and EPMA results:

**Llovet et al. (2012)** (DOI: 10.1088/1757-899X/32/1/012014) reported an interlaboratory comparison of low-voltage (5–6 kV) EPMA analysis of alloy steels involving seven participant groups. EDS results showed extremely large scatter, with relative deviations from reference values ranging from −16% to +54% for Cr, −0.4% to +66% for Fe, and +13% to +90% for Ni. WDS results were tighter but still showed systematic underestimation of Cr (−0.7% to −17%) and overestimation of Ni (+14% to +42%) (llovet2012aninterlaboratorycomparison pages 1-4). The scatter was attributed to L-line overlaps, mass-absorption-coefficient uncertainties, contamination, and varying participant methodologies, rather than a single identified wrong operating parameter.

**Jonnard et al. (2015)** (DOI: 10.48550/arXiv.1509.00261) organized an interlaboratory comparison involving 56 laboratories, 69 electron columns, and 75 spectrometers analyzing a nickel-based metallic glass. EDS results were more dispersed than WDS. At 5 kV, accuracy deteriorated substantially, with anomalously high Co and Ni concentrations attributed to uncertain mass-absorption coefficients for L lines. Beam-current stability and inaccurate sample Z-positioning relative to WDS geometry were identified as contributing to poorer precision, particularly in SEM-based measurements (jonnard2015interlaboratorycomparisonof pages 4-8, jonnard2015interlaboratorycomparisonof pages 11-13, jonnard2015interlaboratorycomparisonof pages 8-11, jonnard2015interlaboratorycomparisonof pages 1-4). One extreme result reported calcium as the major element despite no Ca peak, attributed to poor spectrum quality and inadequate background control (jonnard2015interlaboratorycomparisonof pages 4-8). No round robin explicitly documented a case where a provably wrong accelerating voltage or take-off angle in the instrument metadata explained an outlier—the evidence is that inconsistent and unstandardized conditions collectively produce the scatter.

### 3. Measured Accuracy of Accelerating Voltage, Magnification, Probe Current, and EDS Energy Calibration

#### 3.1 Accelerating Voltage (Duane–Hunt Limit)

The Duane–Hunt limit (DHL)—the high-energy endpoint of bremsstrahlung—is the standard diagnostic for verifying the actual electron landing energy. Le Berre et al. (2007) (DOI: 10.1002/sca.20071) measured DHL values on grounded copper at a nominal 15.0 kV, obtaining values of approximately 15.03–15.32 keV depending on gas pressure, acquisition time, and fitting method. This corresponds to deviations of roughly +0.03 to +0.32 keV (+0.2% to +2.1%). With a poor fitting range, values as high as 15.4 keV (+0.4 keV, +2.7%) or even 16.1 keV were obtained (berre2007examplesofcharging pages 6-8, berre2007examplesofcharging pages 4-5, berre2007examplesofcharging pages 5-6). With a short 10 s acquisition, the apparent DHL was only 14.33 keV (−0.67 keV), demonstrating that measurement statistics can bias the result. The authors note that some of these deviations may reflect genuine high-voltage miscalibration rather than purely DHL fitting error.

Donovan et al. (2024) (DOI: 10.1093/mam/ozae044.097) emphasized that the nominal voltage should not be assumed to be correctly calibrated, and that changes in Wehnelt bias can alter the effective accelerating voltage. They recommended measuring the true beam energy independently through characteristic K-line intensity ratios across controlled overvoltages before comparing with DHL measurements (donovan2024considerationsfordetermining pages 1-2, donovan2024considerationsfordetermining pages 1-1).

**Summary**: On a conductive, non-charging sample, typical DHL deviations from nominal voltage are 0.1–0.3 keV; worst cases with poor fitting or insufficient counts can exceed 0.5 keV. These are documented with numbers.

#### 3.2 Specimen Charging Effects on Landing Energy

Specimen charging can produce far larger discrepancies between nominal and actual landing energy. Cazaux (1996) (DOI: 10.1002/(SICI)1097-4539(199611)25:6<265::AID-XRS172>3.0.CO;2-3) reported a DHL of only 5.9 keV on Y₂O₃ at a nominal 10 keV, corresponding to a 4.1 keV reduction in effective landing energy due to negative surface charging (cazaux1996electronprobemicroanalysis pages 10-12). Jbara et al. (2004) (DOI: 10.1017/S1431927604040644) measured surface potentials of approximately −11 kV on electron-irradiated alumina, implying an 11 keV reduction in landing energy (jbara2004chargeimplantationmeasurement pages 4-6). Cazaux (2006) (DOI: 10.1002/sca.4950260406) explained that 1 kV of surface potential corresponds to approximately 1 keV of electron-energy change, and that the charging magnitude depends on dose rate, dielectric properties, and grounding conditions (cazaux2006charginginscanning pages 8-10, cazaux2006charginginscanning pages 1-2, cazaux2006charginginscanning pages 6-7). Newbury (2000) (DOI: 10.1002/sca.4950220602) demonstrated that the DHL decreases progressively as charge accumulates on insulating films, and that proper grounding of a conductive coating restores the correct limit (newbury2000measuresforspectral pages 2-3, newbury2000measuresforspectral pages 1-2). These are all documented with measured numbers.

#### 3.3 Magnification / Scale Calibration

Postek et al. (1993) (DOI: 10.6028/jres.098.033) conducted an interlaboratory study of SEM magnification calibration using lithographically produced standards, involving data from 49 instruments across 35 laboratories. The overall mean magnification error was 1.77%, with a standard deviation of ±12.03 percentage points. The maximum reported error was 63.08% (postek1993interlaboratorystudyon pages 13-15, postek1993interlaboratorystudyon pages 16-17). An uncalibrated, newly delivered SEM showed an average +9% offset through 30,000×, while a comparable calibrated instrument was within approximately ±1% (postek1993interlaboratorystudyon pages 12-13). Micrometer-bar measurement errors averaged 2.23% with a standard deviation of ±13.01% (postek1993interlaboratorystudyon pages 10-12). Commercial-instrument results were tighter, with mean errors of 2.64–5.02% and maximum errors of 9.76–10.90% (postek1993interlaboratorystudyon pages 16-17). Two instruments from the same laboratory differed by nearly 10% in magnification (postek1993interlaboratorystudyon pages 13-15). These are all documented with numbers.

#### 3.4 Probe Current Stability

Lee et al. (2025) (DOI: 10.1088/1681-7575/ae10c1) systematically quantified SEM probe-current stability. For a thermal field-emission (TFE) source, the mean current was approximately 28.76 pA over 200 minutes with a stability of 0.064% and drift of 0.49 fA min⁻¹ (lee2025quantifyingthestability pages 6-7, lee2025quantifyingthestability pages 7-8). For a cold field-emission (CFE) source, the mean current was approximately 31.10 pA with 4.26% variability and drift of 0.58 fA min⁻¹ (lee2025quantifyingthestability pages 8-9, lee2025quantifyingthestability pages 9-12). House et al. (2018) (DOI: 10.1017/S1431927618001125) reported that for a cold FEG in TEM mode, the mean maximum-to-minimum spread in probe current across a single image was approximately 6% (house2018realtimeacquisition pages 1-2). These values document that the probe current measured once with a Faraday cup before an acquisition session may not represent the actual current during the session, particularly with cold field emitters. The accuracy of the value recorded in the EDS header is therefore limited by source stability, independent of whether the software reads the current correctly.

#### 3.5 EDS Detector Energy Calibration

Goldstein et al. (2018) (DOI: 10.1007/978-1-4939-6676-9_18) state that a well-calibrated EDS should produce measured characteristic X-ray photon energies within ±2.5 eV of ideal values. They recommend calibration checks using peaks spanning the energy range (e.g., Al Kα at 1.487 keV and Cu Kα at 8.040 keV), and note that nonlinearity may be encountered below approximately 1 keV, as demonstrated by shifted C K peaks in CaCO₃ (goldstein2018qualitativeelementalanalysis pages 1-3). This is a performance criterion rather than a survey of fielded instruments.

### 4. EDS Beam Energy Disagreeing with Actual Landing Energy: Causes

The scenario described in the question—BEAMKV 15.0 kV in the header with a measured DHL of 5.04–5.09 keV—is diagnostic of EDS software that did not read the current SEM accelerating voltage, instead carrying over a value from the previous session (when 15 kV standards were acquired). This is a recognized failure mode, discussed as a warning by Newbury and Ritchie (2014) (DOI: 10.1007/s10853-014-8685-2), who emphasize that spectra from unknowns and standards must be collected under known, reproducible conditions, and that archived standards are only usable when quality assurance confirms matching beam energy, dose, and EDS settings (newbury2015performingelementalmicroanalysis pages 11-13, newbury2015performingelementalmicroanalysis pages 4-5). However, no published study was found that quantifies how often this specific error occurs.

The known causes for discrepancy between recorded and actual beam energy include: (a) EDS software not electronically interfaced with the SEM column, so that kV, current, and geometry are typed in by hand or retained from an earlier session; (b) specimen charging, which can reduce the effective landing energy by several keV on insulators without changing the recorded nominal voltage (jbara2004chargeimplantationmeasurement pages 4-6, cazaux1996electronprobemicroanalysis pages 10-12, newbury2000measuresforspectral pages 2-3); (c) beam deceleration or stage bias, used in some instruments to reduce landing energy while maintaining column voltage; (d) high-voltage miscalibration of the SEM column itself, typically 0.1–0.3 keV on conductive samples (berre2007examplesofcharging pages 6-8, berre2007examplesofcharging pages 4-5). Of these, (a) and (b) are documented as practitioner warnings with examples, while (c) is an instrument design feature and (d) is documented with measured numbers.

The REALTIME 0.0 s recorded in the headers further supports a software communication failure. A properly interfaced system would record a nonzero real time. The PROBECUR 3.32 nA value matching the Faraday-cup measurement before acquisition could reflect a correctly entered or transferred value, but its accuracy over the entire session is limited by source stability (lee2025quantifyingthestability pages 8-9, lee2025quantifyingthestability pages 6-7).

### 5. Automatic Peak Identification Errors

Automatic EDS peak identification produces documented and quantified errors. Newbury (2007) (DOI: 10.1002/sca.20009) and Newbury (2009) (DOI: 10.1002/sca.20151) reported that commercial automatic peak-identification systems misidentified approximately 3–5% of tested major-element cases, even under favorable conditions with strong, isolated peaks and high peak-to-background ratios (newbury2007mistakesencounteredduring pages 1-2, newbury2009mistakesencounteredduring pages 2-3). The error rate was generally independent of accumulated count statistics, indicating that simply collecting more counts does not eliminate software identification mistakes (newbury2009mistakesencounteredduring pages 2-3). For minor and trace constituents, the error frequency can reach 10% or more (goldstein2018qualitativeelementalanalysis pages 10-11).

Specific documented confusions directly relevant to the user's scenario include: Br Lα being misidentified as Al Kα near 1.48 keV, and Br L being assigned to Yb Mα (newbury2007mistakesencounteredduring pages 1-2, newbury2009mistakesencounteredduring pages 2-3, newbury2015performingelementalmicroanalysis pages 7-9). Goldstein et al. (2018) provide a comprehensive table of vulnerable spectral regions, including: Al K vs. Br L vs. Yb M near 1.45–1.55 keV; Mg K vs. As L vs. Tb M near 1.20–1.30 keV; Si K vs. Ta L or W M near 1.70–1.80 keV (goldstein2018qualitativeelementalanalysis pages 11-13). The appearance of Tm and Br in the user's automatically identified element list is consistent with these known misidentification patterns. At 5 kV, the problem is exacerbated because only L- and M-shell lines are available, and closely spaced Lα–Lβ and Mα–Mβ lines can be convolved into a single measured peak whose apparent energy is shifted by 20 eV or more from the database value (newbury2007mistakesencounteredduring pages 1-2).

Additional sources of false peaks include coincidence (sum) peaks from pulse pileup, particularly above approximately 10–15% detector dead time (goldstein2018qualitativeelementalanalysis pages 10-11, newbury2007mistakesencounteredduring pages 5-7); silicon escape peaks from Si(Li) or SDD detectors, which can mimic trace elements (e.g., Ca Kα escape peak identified as Y Lα, producing an apparent Y mass fraction of 0.0090 from a CaF₂ specimen) (newbury2009mistakesencounteredduring pages 3-5); and failure to recognize all minor members of a correctly identified element's peak family, with the orphaned peaks then assigned to a different element (e.g., Au Mζ misidentified as Rb Lα; Pb Mζ as W M; Pt Mζ as Lu Lα) (newbury2006misidentificationofxray pages 1-2, newbury2015performingelementalmicroanalysis pages 7-9, newbury2009mistakesencounteredduring pages 3-5).

### 6. Summary of Evidence Types

The following table summarizes the quantitative evidence available for each category of metadata error:

| Parameter / issue | Quantitative finding | Evidence status | Reference |
|---|---:|---|---|
| SEM instrument identity in publications | Of **11,314** articles with readable image metadata, **21.2%** named a nonmatching SEM manufacturer/model and **24.7%** did not disclose at least some identifiable instruments. Manual review found a **0.67%** false-classification rate. | **Quantitative audit**, but of instrument identity rather than numerical acquisition fields; limited to figures with readable metadata banners. | Richardson et al. (2025), DOI: [10.1371/journal.pone.0326754](https://doi.org/10.1371/journal.pone.0326754) (richardson2025widespreadmisidentificationof pages 1-2, richardson2025widespreadmisidentificationof pages 6-8) |
| Accelerating-voltage check by Duane–Hunt limit (DHL) | On grounded Cu at nominal **15.0 kV**, endpoints were commonly about **15.03–15.32 keV**; fitting choices produced about **15.4 keV**. A short **10 s** acquisition gave **14.33 keV**, an apparent **−0.67 keV** error. | **Measured case study**. The approximately **0.1–0.3 keV** offsets combine possible high-voltage error with endpoint-fitting and detector-response uncertainty. | Le Berre et al. (2007), DOI: [10.1002/sca.20071](https://doi.org/10.1002/sca.20071) (berre2007examplesofcharging pages 6-8, berre2007examplesofcharging pages 4-5, berre2007examplesofcharging pages 5-6) |
| Charging-induced difference between nominal and landing energy | A Y₂O₃ example had a DHL of **5.9 keV** at nominal **10 kV**, a **4.1 keV** reduction. Electron-irradiated alumina reached about **−11 kV** surface potential, implying an approximately **11 keV** reduction. | **Published case measurements** on insulators; magnitude depends on specimen, dose, grounding, pressure, and time. | Cazaux (1996), DOI: [10.1002/(SICI)1097-4539(199611)25:6%3C265::AID-XRS172%3E3.0.CO;2-3](https://doi.org/10.1002/%28SICI%291097-4539%28199611%2925%3A6%3C265%3A%3AAID-XRS172%3E3.0.CO%3B2-3); Jbara et al. (2004), DOI: [10.1017/S1431927604040644](https://doi.org/10.1017/S1431927604040644) (jbara2004chargeimplantationmeasurement pages 4-6, cazaux1996electronprobemicroanalysis pages 10-12) |
| SEM magnification / dimensional-scale calibration | Interlaboratory mean error **1.77%**, standard deviation **12.03 percentage points**, and maximum reported error **63.08%**. An uncalibrated SEM was about **+9%**, whereas a calibrated comparable instrument was within about **±1%**. | **Quantitative interlaboratory calibration study** involving dozens of instruments. | Postek et al. (1993), DOI: [10.6028/jres.098.033](https://doi.org/10.6028/jres.098.033) (postek1993interlaboratorystudyon pages 13-15, postek1993interlaboratorystudyon pages 16-17, postek1993interlaboratorystudyon pages 12-13) |
| Probe-current stability—thermal field emission | Mean current approximately **28.76 pA** over **200 min**; reported stability **0.064%** and drift about **0.49 fA min⁻¹**. | **Quantitative stability measurement**, not an audit of exported current metadata or absolute Faraday-cup accuracy. | Lee et al. (2025), DOI: [10.1088/1681-7575/ae10c1](https://doi.org/10.1088/1681-7575/ae10c1) (lee2025quantifyingthestability pages 6-7, lee2025quantifyingthestability pages 7-8) |
| Probe-current stability—cold field emission | Mean current approximately **31.10 pA** over **200 min** with **4.26%** variability; short-term stability was **3.71%**, with drift about **0.58 fA min⁻¹**. | **Quantitative stability measurement**, not absolute accuracy. It shows that a pre-acquisition value may not represent the entire session. | Lee et al. (2025), DOI: [10.1088/1681-7575/ae10c1](https://doi.org/10.1088/1681-7575/ae10c1) (lee2025quantifyingthestability pages 8-9, lee2025quantifyingthestability pages 9-12) |
| EDS detector energy calibration | A properly calibrated EDS should place characteristic peaks within **±2.5 eV** of accepted energies. Nonlinearity can be worse below approximately **1 keV**. | **Performance criterion and calibration guidance**, not a survey of fielded instruments. | Goldstein et al. (2018), DOI: [10.1007/978-1-4939-6676-9_18](https://doi.org/10.1007/978-1-4939-6676-9_18) (goldstein2018qualitativeelementalanalysis pages 1-3) |
| Automatic EDS peak identification—major constituents | Commercial systems misidentified approximately **3–5%** of tested major-element cases even with strong, isolated peaks. Recurrent confusions include **Br L → Al K** and Br L → Yb M. | **Quantitative software testing with documented examples**; not a survey of every vendor/version. | Newbury (2007), DOI: [10.1002/sca.20009](https://doi.org/10.1002/sca.20009); Newbury (2009), DOI: [10.1002/sca.20151](https://doi.org/10.1002/sca.20151) (newbury2007mistakesencounteredduring pages 1-2, newbury2009mistakesencounteredduring pages 2-3) |
| Automatic EDS peak identification—minor and trace constituents | Error frequency can reach **10% or more**, including false positives and false negatives; overlaps, weak family members, escape peaks, pileup, and low peak-to-background ratios increase risk. | **Quantitative synthesis and systematic case studies**; the rate is spectrum-, element-, threshold-, and software-dependent. | Goldstein et al. (2018), DOI: [10.1007/978-1-4939-6676-9_18](https://doi.org/10.1007/978-1-4939-6676-9_18); Newbury (2009), DOI: [10.1002/sca.20151](https://doi.org/10.1002/sca.20151) (goldstein2018qualitativeelementalanalysis pages 10-11, newbury2009mistakesencounteredduring pages 3-5) |
| Standardless EDS quantitative accuracy | About **95%** of tested results fell within approximately **±25–30% relative error**. Some binary compounds had errors exceeding **20%**; normalization to 100 wt% can conceal missing elements and geometry problems. | **Quantitative validation evidence**, but software- and material-dependent; this concerns quantification rather than metadata accuracy. | Newbury and Ritchie (2014), DOI: [10.1007/s10853-014-8685-2](https://doi.org/10.1007/s10853-014-8685-2); Newbury and Ritchie (2019), DOI: [10.1017/S143192761901482X](https://doi.org/10.1017/S143192761901482X) (newbury2015performingelementalmicroanalysis pages 4-5, newbury2019electronexcitedxraymicroanalysis pages 18-20) |
| Low-voltage EPMA/EDS interlaboratory scatter | At **5–6 kV**, seven-group EDS deviations ranged from **−16% to +54%** for Cr, **−0.4% to +66%** for Fe, and **+13% to +90%** for Ni. Another comparison involved **56 laboratories, 69 columns, and 75 spectrometers**. | **Quantitative round robins**. Scatter was linked mainly to low-voltage overlaps, L-line parameters, processing, current stability, and positioning—not a proven wrong metadata field. | Llovet et al. (2012), DOI: [10.1088/1757-899X/32/1/012014](https://doi.org/10.1088/1757-899X/32/1/012014); Jonnard et al. (2015), DOI: [10.48550/arXiv.1509.00261](https://doi.org/10.48550/arXiv.1509.00261) (llovet2012aninterlaboratorycomparison pages 1-4, jonnard2015interlaboratorycomparisonof pages 8-11, jonnard2015interlaboratorycomparisonof pages 1-4) |
| EDS software not interfaced with SEM; manually entered or stale parameters | The located literature gives **no measured incidence rate** for stale or manually carried-over beam energy, current, time, or geometry fields. A repeated 15 kV header with a DHL near 5.05 keV is consistent with stale EDS-side metadata. | **Documented warning and practitioner failure mode, not a quantified audit**. | Newbury and Ritchie (2014), DOI: [10.1007/s10853-014-8685-2](https://doi.org/10.1007/s10853-014-8685-2) (newbury2015performingelementalmicroanalysis pages 11-13, newbury2015performingelementalmicroanalysis pages 4-5) |


*Table: Quantitative studies show substantial error rates for instrument reporting, magnification calibration, low-voltage analysis, and automatic peak identification. Direct audits of numerical EDS file-header fields remain notably absent, so stale software metadata is documented mainly as a known failure mode rather than by prevalence statistics.*

### 7. Standardless Analysis and Analytical Totals

The user's observation of 4–8% analytical totals when quantifying 5 kV spectra as though they were acquired at 15 kV is fully consistent with the wrong beam-energy metadata. Standards-based quantification with NIST DTSA-II would apply 15 kV matrix corrections and compare against 15 kV standards, massively overestimating the electron range and thus underestimating element concentrations. Newbury and Ritchie (2014) note that standards-based analysis should produce raw analytical totals near 0.98–1.02 when conditions are correct, and that departures from this range are diagnostic of measurement problems (newbury2015performingelementalmicroanalysis pages 4-5, newbury2019electronexcitedxraymicroanalysis pages 3-4). Standardless analysis, which normalizes to 100 wt%, would conceal this problem entirely (newbury2015performingelementalmicroanalysis pages 4-5, newbury2019electronexcitedxraymicroanalysis pages 18-20, newbury2015performingelementalmicroanalysis pages 5-6). Standardless EDS is estimated to account for approximately 95% or more of quantitative EDS results in practice, meaning most users would never notice the metadata error (newbury2019electronexcitedxraymicroanalysis pages 18-20).

### 8. Conclusions

Wrong acquisition metadata in SEM/EDS files is a significant and under-documented problem. Where quantitative audits exist, they reveal substantial error rates: 21.2% for SEM instrument identity in published figures (richardson2025widespreadmisidentificationof pages 1-2), 3–5% for automatic EDS peak identification of major elements (newbury2007mistakesencounteredduring pages 1-2, newbury2009mistakesencounteredduring pages 2-3), and magnification errors averaging 1.77% with worst cases exceeding 60% (postek1993interlaboratorystudyon pages 13-15). However, no published audit systematically examines the accuracy of numerical EDS header fields (beam energy, probe current, live/real time, take-off angle, working distance) across datasets or repositories. The specific failure mode of EDS software retaining stale operating parameters from a previous session—as evidenced by the user's scenario—is recognized as a practitioner hazard and discussed in the leading SEM/EDS textbook (newbury2015performingelementalmicroanalysis pages 11-13), but its prevalence has not been quantified. The Duane–Hunt limit check, which revealed the user's error, is the standard recommended diagnostic, and its measurement accuracy on conductive samples is typically 0.1–0.3 keV (berre2007examplesofcharging pages 6-8, berre2007examplesofcharging pages 4-5).

References

1. (richardson2025widespreadmisidentificationof pages 1-2): Reese A. K. Richardson, Jeonghyun Moon, Spencer S. Hong, and Luís A. Nunes Amaral. Widespread misidentification of scanning electron microscope instruments in the peer-reviewed materials science and engineering literature. PLOS One, 20:e0326754, Jul 2025. URL: https://doi.org/10.1371/journal.pone.0326754, doi:10.1371/journal.pone.0326754. This article has 11 citations and is from a peer-reviewed journal.

2. (richardson2025widespreadmisidentificationof pages 6-8): Reese A. K. Richardson, Jeonghyun Moon, Spencer S. Hong, and Luís A. Nunes Amaral. Widespread misidentification of scanning electron microscope instruments in the peer-reviewed materials science and engineering literature. PLOS One, 20:e0326754, Jul 2025. URL: https://doi.org/10.1371/journal.pone.0326754, doi:10.1371/journal.pone.0326754. This article has 11 citations and is from a peer-reviewed journal.

3. (richardson2025widespreadmisidentificationof pages 8-10): Reese A. K. Richardson, Jeonghyun Moon, Spencer S. Hong, and Luís A. Nunes Amaral. Widespread misidentification of scanning electron microscope instruments in the peer-reviewed materials science and engineering literature. PLOS One, 20:e0326754, Jul 2025. URL: https://doi.org/10.1371/journal.pone.0326754, doi:10.1371/journal.pone.0326754. This article has 11 citations and is from a peer-reviewed journal.

4. (richardson2025widespreadmisidentificationof pages 11-13): Reese A. K. Richardson, Jeonghyun Moon, Spencer S. Hong, and Luís A. Nunes Amaral. Widespread misidentification of scanning electron microscope instruments in the peer-reviewed materials science and engineering literature. PLOS One, 20:e0326754, Jul 2025. URL: https://doi.org/10.1371/journal.pone.0326754, doi:10.1371/journal.pone.0326754. This article has 11 citations and is from a peer-reviewed journal.

5. (richardson2025widespreadmisidentificationof pages 10-11): Reese A. K. Richardson, Jeonghyun Moon, Spencer S. Hong, and Luís A. Nunes Amaral. Widespread misidentification of scanning electron microscope instruments in the peer-reviewed materials science and engineering literature. PLOS One, 20:e0326754, Jul 2025. URL: https://doi.org/10.1371/journal.pone.0326754, doi:10.1371/journal.pone.0326754. This article has 11 citations and is from a peer-reviewed journal.

6. (llovet2012aninterlaboratorycomparison pages 1-4): X Llovet, E Heikinheimo, A Núñez Galindo, C Merlet, J F Almagro Bello, S Richter, J Fournelle, and C J G van Hoek. An inter-laboratory comparison of epma analysis of alloy steel at low voltage. IOP Conference Series: Materials Science and Engineering, 32:012014, Mar 2012. URL: https://doi.org/10.1088/1757-899x/32/1/012014, doi:10.1088/1757-899x/32/1/012014. This article has 34 citations.

7. (jonnard2015interlaboratorycomparisonof pages 4-8): Philippe Jonnard, François Brisset, Florence Robaut, Guillaume Wille, and Jacky Ruste. Inter-laboratory comparison of a wds–eds quantitative x-ray microanalysis of a metallic glass. X-Ray Spectrometry, 44:24-29, Sep 2015. URL: https://doi.org/10.48550/arxiv.1509.00261, doi:10.48550/arxiv.1509.00261. This article has 10 citations and is from a peer-reviewed journal.

8. (jonnard2015interlaboratorycomparisonof pages 11-13): Philippe Jonnard, François Brisset, Florence Robaut, Guillaume Wille, and Jacky Ruste. Inter-laboratory comparison of a wds–eds quantitative x-ray microanalysis of a metallic glass. X-Ray Spectrometry, 44:24-29, Sep 2015. URL: https://doi.org/10.48550/arxiv.1509.00261, doi:10.48550/arxiv.1509.00261. This article has 10 citations and is from a peer-reviewed journal.

9. (jonnard2015interlaboratorycomparisonof pages 8-11): Philippe Jonnard, François Brisset, Florence Robaut, Guillaume Wille, and Jacky Ruste. Inter-laboratory comparison of a wds–eds quantitative x-ray microanalysis of a metallic glass. X-Ray Spectrometry, 44:24-29, Sep 2015. URL: https://doi.org/10.48550/arxiv.1509.00261, doi:10.48550/arxiv.1509.00261. This article has 10 citations and is from a peer-reviewed journal.

10. (jonnard2015interlaboratorycomparisonof pages 1-4): Philippe Jonnard, François Brisset, Florence Robaut, Guillaume Wille, and Jacky Ruste. Inter-laboratory comparison of a wds–eds quantitative x-ray microanalysis of a metallic glass. X-Ray Spectrometry, 44:24-29, Sep 2015. URL: https://doi.org/10.48550/arxiv.1509.00261, doi:10.48550/arxiv.1509.00261. This article has 10 citations and is from a peer-reviewed journal.

11. (berre2007examplesofcharging pages 6-8): J. F. Le Berre, H. Demers, G. P. Demopoulos, and R. Gauvin. Examples of charging effects on the spectral quality of x-ray microanalysis on a glass sample using the variable pressure scanning electron microscope. Scanning, 29 6:270-9, Nov 2007. URL: https://doi.org/10.1002/sca.20071, doi:10.1002/sca.20071. This article has 9 citations.

12. (berre2007examplesofcharging pages 4-5): J. F. Le Berre, H. Demers, G. P. Demopoulos, and R. Gauvin. Examples of charging effects on the spectral quality of x-ray microanalysis on a glass sample using the variable pressure scanning electron microscope. Scanning, 29 6:270-9, Nov 2007. URL: https://doi.org/10.1002/sca.20071, doi:10.1002/sca.20071. This article has 9 citations.

13. (berre2007examplesofcharging pages 5-6): J. F. Le Berre, H. Demers, G. P. Demopoulos, and R. Gauvin. Examples of charging effects on the spectral quality of x-ray microanalysis on a glass sample using the variable pressure scanning electron microscope. Scanning, 29 6:270-9, Nov 2007. URL: https://doi.org/10.1002/sca.20071, doi:10.1002/sca.20071. This article has 9 citations.

14. (donovan2024considerationsfordetermining pages 1-2): John Donovan, Petras Jokubauskas, Nicholas Ritchie, John Fournelle, and Andrew Ducharme. Considerations for determining duane-hunt limits on electron beam instruments. Microscopy and Microanalysis, Jul 2024. URL: https://doi.org/10.1093/mam/ozae044.097, doi:10.1093/mam/ozae044.097. This article has 0 citations and is from a peer-reviewed journal.

15. (donovan2024considerationsfordetermining pages 1-1): John Donovan, Petras Jokubauskas, Nicholas Ritchie, John Fournelle, and Andrew Ducharme. Considerations for determining duane-hunt limits on electron beam instruments. Microscopy and Microanalysis, Jul 2024. URL: https://doi.org/10.1093/mam/ozae044.097, doi:10.1093/mam/ozae044.097. This article has 0 citations and is from a peer-reviewed journal.

16. (cazaux1996electronprobemicroanalysis pages 10-12): J. Cazaux. Electron probe microanalysis of insulating materials: quantification problems and some possible solutions. X-Ray Spectrometry, 25:265-280, Nov 1996. URL: https://doi.org/10.1002/(sici)1097-4539(199611)25:6<265::aid-xrs172>3.0.co;2-3, doi:10.1002/(sici)1097-4539(199611)25:6<265::aid-xrs172>3.0.co;2-3. This article has 109 citations and is from a peer-reviewed journal.

17. (jbara2004chargeimplantationmeasurement pages 4-6): Omar Jbara, Slim Fakhfakh, Mohamed Belhaj, and Sebastien Rondot. Charge implantation measurement on electron-irradiated insulating materials by means of a sem technique. Microscopy and Microanalysis, 10:697-710, Dec 2004. URL: https://doi.org/10.1017/s1431927604040644, doi:10.1017/s1431927604040644. This article has 43 citations and is from a peer-reviewed journal.

18. (cazaux2006charginginscanning pages 8-10): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

19. (cazaux2006charginginscanning pages 1-2): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

20. (cazaux2006charginginscanning pages 6-7): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

21. (newbury2000measuresforspectral pages 2-3): Dale E. Newbury. Measures for spectral quality in low-voltage x-ray microanalysis. Scanning, 22 6:345-51, Nov 2000. URL: https://doi.org/10.1002/sca.4950220602, doi:10.1002/sca.4950220602. This article has 18 citations.

22. (newbury2000measuresforspectral pages 1-2): Dale E. Newbury. Measures for spectral quality in low-voltage x-ray microanalysis. Scanning, 22 6:345-51, Nov 2000. URL: https://doi.org/10.1002/sca.4950220602, doi:10.1002/sca.4950220602. This article has 18 citations.

23. (postek1993interlaboratorystudyon pages 13-15): M.T. Postek, A.E. Vladar, S.N. Jones, and W.J. Keery. Interlaboratory study on the lithographically produced scanning electron microscope magnification standard prototype. Journal of Research of the National Institute of Standards and Technology, 98:447-467, Jul 1993. URL: https://doi.org/10.6028/jres.098.033, doi:10.6028/jres.098.033. This article has 52 citations and is from a peer-reviewed journal.

24. (postek1993interlaboratorystudyon pages 16-17): M.T. Postek, A.E. Vladar, S.N. Jones, and W.J. Keery. Interlaboratory study on the lithographically produced scanning electron microscope magnification standard prototype. Journal of Research of the National Institute of Standards and Technology, 98:447-467, Jul 1993. URL: https://doi.org/10.6028/jres.098.033, doi:10.6028/jres.098.033. This article has 52 citations and is from a peer-reviewed journal.

25. (postek1993interlaboratorystudyon pages 12-13): M.T. Postek, A.E. Vladar, S.N. Jones, and W.J. Keery. Interlaboratory study on the lithographically produced scanning electron microscope magnification standard prototype. Journal of Research of the National Institute of Standards and Technology, 98:447-467, Jul 1993. URL: https://doi.org/10.6028/jres.098.033, doi:10.6028/jres.098.033. This article has 52 citations and is from a peer-reviewed journal.

26. (postek1993interlaboratorystudyon pages 10-12): M.T. Postek, A.E. Vladar, S.N. Jones, and W.J. Keery. Interlaboratory study on the lithographically produced scanning electron microscope magnification standard prototype. Journal of Research of the National Institute of Standards and Technology, 98:447-467, Jul 1993. URL: https://doi.org/10.6028/jres.098.033, doi:10.6028/jres.098.033. This article has 52 citations and is from a peer-reviewed journal.

27. (lee2025quantifyingthestability pages 6-7): Ha Rim Lee, Youngkwon Haam, Takashi Ogawa, Junhyeok Hwang, Jeong-Woong Lee, Haewon Jung, Hoon Kang, Dal-Jae Yun, and In-Yong Park. Quantifying the stability of the probe current of scanning electron microscopes. Metrologia, Oct 2025. URL: https://doi.org/10.1088/1681-7575/ae10c1, doi:10.1088/1681-7575/ae10c1. This article has 3 citations and is from a domain leading peer-reviewed journal.

28. (lee2025quantifyingthestability pages 7-8): Ha Rim Lee, Youngkwon Haam, Takashi Ogawa, Junhyeok Hwang, Jeong-Woong Lee, Haewon Jung, Hoon Kang, Dal-Jae Yun, and In-Yong Park. Quantifying the stability of the probe current of scanning electron microscopes. Metrologia, Oct 2025. URL: https://doi.org/10.1088/1681-7575/ae10c1, doi:10.1088/1681-7575/ae10c1. This article has 3 citations and is from a domain leading peer-reviewed journal.

29. (lee2025quantifyingthestability pages 8-9): Ha Rim Lee, Youngkwon Haam, Takashi Ogawa, Junhyeok Hwang, Jeong-Woong Lee, Haewon Jung, Hoon Kang, Dal-Jae Yun, and In-Yong Park. Quantifying the stability of the probe current of scanning electron microscopes. Metrologia, Oct 2025. URL: https://doi.org/10.1088/1681-7575/ae10c1, doi:10.1088/1681-7575/ae10c1. This article has 3 citations and is from a domain leading peer-reviewed journal.

30. (lee2025quantifyingthestability pages 9-12): Ha Rim Lee, Youngkwon Haam, Takashi Ogawa, Junhyeok Hwang, Jeong-Woong Lee, Haewon Jung, Hoon Kang, Dal-Jae Yun, and In-Yong Park. Quantifying the stability of the probe current of scanning electron microscopes. Metrologia, Oct 2025. URL: https://doi.org/10.1088/1681-7575/ae10c1, doi:10.1088/1681-7575/ae10c1. This article has 3 citations and is from a domain leading peer-reviewed journal.

31. (house2018realtimeacquisition pages 1-2): Stephen D. House, C. Tom Schamp, and Judith C. Yang. Real time acquisition and calibration of s/tem probe current measurement simultaneously with any imaging or spectroscopic signal. Microscopy and Microanalysis, 24:126-127, Aug 2018. URL: https://doi.org/10.1017/s1431927618001125, doi:10.1017/s1431927618001125. This article has 2 citations and is from a peer-reviewed journal.

32. (goldstein2018qualitativeelementalanalysis pages 1-3): Joseph I. Goldstein, Dale E. Newbury, Joseph R. Michael, Nicholas W. M. Ritchie, John Henry J. Scott, and David C. Joy. Qualitative elemental analysis by energy dispersive x-ray spectrometry. ArXiv, pages 265-287, Nov 2018. URL: https://doi.org/10.1007/978-1-4939-6676-9\_18, doi:10.1007/978-1-4939-6676-9\_18. This article has 14 citations.

33. (newbury2015performingelementalmicroanalysis pages 11-13): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

34. (newbury2015performingelementalmicroanalysis pages 4-5): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

35. (newbury2007mistakesencounteredduring pages 1-2): Dale E. Newbury. Mistakes encountered during automatic peak identification in low beam energy x-ray microanalysis. Scanning, 29 4:137-51, Jul 2007. URL: https://doi.org/10.1002/sca.20009, doi:10.1002/sca.20009. This article has 61 citations.

36. (newbury2009mistakesencounteredduring pages 2-3): Dale E. Newbury. Mistakes encountered during automatic peak identification of minor and trace constituents in electron-excited energy dispersive x-ray microanalysis. Scanning, 31 3:91-101, May 2009. URL: https://doi.org/10.1002/sca.20151, doi:10.1002/sca.20151. This article has 171 citations.

37. (goldstein2018qualitativeelementalanalysis pages 10-11): Joseph I. Goldstein, Dale E. Newbury, Joseph R. Michael, Nicholas W. M. Ritchie, John Henry J. Scott, and David C. Joy. Qualitative elemental analysis by energy dispersive x-ray spectrometry. ArXiv, pages 265-287, Nov 2018. URL: https://doi.org/10.1007/978-1-4939-6676-9\_18, doi:10.1007/978-1-4939-6676-9\_18. This article has 14 citations.

38. (newbury2015performingelementalmicroanalysis pages 7-9): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.

39. (goldstein2018qualitativeelementalanalysis pages 11-13): Joseph I. Goldstein, Dale E. Newbury, Joseph R. Michael, Nicholas W. M. Ritchie, John Henry J. Scott, and David C. Joy. Qualitative elemental analysis by energy dispersive x-ray spectrometry. ArXiv, pages 265-287, Nov 2018. URL: https://doi.org/10.1007/978-1-4939-6676-9\_18, doi:10.1007/978-1-4939-6676-9\_18. This article has 14 citations.

40. (newbury2007mistakesencounteredduring pages 5-7): Dale E. Newbury. Mistakes encountered during automatic peak identification in low beam energy x-ray microanalysis. Scanning, 29 4:137-51, Jul 2007. URL: https://doi.org/10.1002/sca.20009, doi:10.1002/sca.20009. This article has 61 citations.

41. (newbury2009mistakesencounteredduring pages 3-5): Dale E. Newbury. Mistakes encountered during automatic peak identification of minor and trace constituents in electron-excited energy dispersive x-ray microanalysis. Scanning, 31 3:91-101, May 2009. URL: https://doi.org/10.1002/sca.20151, doi:10.1002/sca.20151. This article has 171 citations.

42. (newbury2006misidentificationofxray pages 1-2): D. Newbury. Misidentification of x-ray peaks by automatic peak identification procedures: exploring the situation for minor and trace elemental constituents. Microscopy and Microanalysis, 12:838-839, Jul 2006. URL: https://doi.org/10.1017/s1431927606061654, doi:10.1017/s1431927606061654. This article has 2 citations and is from a peer-reviewed journal.

43. (newbury2019electronexcitedxraymicroanalysis pages 18-20): Dale E. Newbury and Nicholas W.M. Ritchie. Electron-excited x-ray microanalysis by energy dispersive spectrometry at 50: analytical accuracy, precision, trace sensitivity, and quantitative compositional mapping. Microscopy and Microanalysis, 25:1075-1105, Oct 2019. URL: https://doi.org/10.1017/s143192761901482x, doi:10.1017/s143192761901482x. This article has 96 citations and is from a peer-reviewed journal.

44. (newbury2019electronexcitedxraymicroanalysis pages 3-4): Dale E. Newbury and Nicholas W.M. Ritchie. Electron-excited x-ray microanalysis by energy dispersive spectrometry at 50: analytical accuracy, precision, trace sensitivity, and quantitative compositional mapping. Microscopy and Microanalysis, 25:1075-1105, Oct 2019. URL: https://doi.org/10.1017/s143192761901482x, doi:10.1017/s143192761901482x. This article has 96 citations and is from a peer-reviewed journal.

45. (newbury2015performingelementalmicroanalysis pages 5-6): Dale E. Newbury and Nicholas W. M. Ritchie. Performing elemental microanalysis with high accuracy and high precision by scanning electron microscopy/silicon drift detector energy-dispersive x-ray spectrometry (sem/sdd-eds). Journal of Materials Science, 50:493-518, Nov 2014. URL: https://doi.org/10.1007/s10853-014-8685-2, doi:10.1007/s10853-014-8685-2. This article has 709 citations and is from a peer-reviewed journal.
