Question: We are a university lab building a small desktop laser powder bed fusion (LPBF) research machine, and we want to know how often commercial metal LPBF machines are out of service and for how long, so that we can design ours to be down less often.

Please find quantitative figures, with citations, for the availability (uptime), mean time between failures (MTBF), mean time to repair (MTTR), overall equipment effectiveness (OEE) and utilization of metal LPBF machines (EOS, SLM Solutions / Nikon SLM, Renishaw, 3D Systems DMP, Trumpf, GE / Colibrium Additive Concept Laser, Velo3D, Farsoon, Xact Metal, One Click Metal, Additive Industries, AddUp, Aconity and others). Useful sources include peer-reviewed papers and theses on LPBF reliability, maintenance, FMEA, fault-tree analysis, and prognostics and health management; industry reports and user surveys (Wohlers, AMUG, America Makes, The MTC, Fraunhofer ILT and IAPT, AMPOWER, NIST, ASTM); cost models that state an assumed availability; OEM service-contract terms and uptime guarantees; and insurer or fleet-operator data.

Keep two things apart and report each separately:
1. Machine downtime: the machine cannot run because of a hardware or software failure, scheduled or unscheduled maintenance, or waiting for a vendor service engineer or a spare part.
2. Failed builds: the machine works but a build fails or is scrapped because of the part design, supports, distortion, powder or parameters. Report build failure or success rates on their own.

For each number give the value, the machine, fleet or sample it applies to, how it was measured, the year, and the source. Also report scheduled maintenance time (filter changes, window cleaning, calibration, preventive maintenance visits) as hours per year or per build, and any reported times to repair that include waiting for a service engineer or for parts (lasers, scanners, chillers, recoaters). Say where numbers are vendor claims rather than independent measurements, and where no good data exist.

# Availability, Downtime, and Build Failure Rates of Commercial Metal LPBF Machines: A Literature Review

## Overview and Key Finding

After an extensive search of peer-reviewed papers, theses, cost models, FMEA studies, industry reports, and standards roadmaps, the most important finding for a university lab designing a desktop LPBF research machine is that **publicly available, independently measured data on metal LPBF machine availability, MTBF, MTTR, and OEE are extremely scarce**. No OEM (EOS, SLM Solutions/Nikon SLM, Renishaw, 3D Systems, Trumpf, GE/Concept Laser, Velo3D, Farsoon, Xact Metal, One Click Metal, Additive Industries, AddUp, or Aconity) publishes fleet-level uptime figures, hardware MTBF, or MTTR data in the open literature. The numbers that do exist come primarily from cost-model assumptions (not measurements), a small number of academic build experiments, and qualitative industry descriptions. These are reported below, clearly separated into (1) machine downtime and (2) build failures.

---

## Part 1: Machine Downtime — Availability, Utilization, and Maintenance

### 1.1 Machine Availability and Utilization Assumptions in Cost Models

The most commonly cited availability figures for powder bed fusion machines are **assumptions used in economic cost models**, not independent measurements of commercial fleet uptime. The table below summarizes the published values.

| Source | Year | Machine/process | Assumed availability/utilization | Equivalent hours/year | Type | Notes |
|---|---:|---|---:|---:|---|---|
| Hopkinson & Dickens | 2003 | LS/SLS, SLA, FDM | 90% uptime | ≈7,884 h/year | Cost-model assumption | Assumes continuous annual production at maximum build-volume use; later reviews regard 90% as likely too high. Not metal-LPBF-specific. (costabile2017costmodelsof pages 6-8, thomas2014costsandcost pages 36-41) |
| Ruffo, Tuck & Hague | 2006 | Laser sintering (SLS) | 57% utilization | 5,000 h/year (100 h/week × 50 weeks) | Cost-model assumption informed by industrial-partner discussions | Considered more realistic than 90%, but the cited model did not deduct machine-failure and maintenance time; not metal-LPBF-specific. (costabile2017costmodelsof pages 6-8, thomas2014costsandcost pages 36-41, abattouy2022towardslmcost pages 3-4) |
| Crean | 2017 | EOS M290 DMLS | 8 h unavailable per build | Variable machine-hours/year; no annual value reported | Cost-model assumption | Eight hours cover setup, chamber heating, cooling, and part removal; model also assumes 10 s recoating time per layer. This is per-build non-printing time, not hardware-failure downtime. (crean2017benchmarkingdoduse pages 28-34) |
| Abattouy et al. | 2022 | SLM, stainless-steel case | 90% uptime | ≈7,884 h/year | Cost-model assumption | Explicit assumption; not a measurement of an operating machine or fleet. (abattouy2022towardslmcost pages 4-7) |
| Gee, Kim, Quinlan & Hart | 2022 | LPBF, parametric model | Parametric uptime variable; value not specified | Not specified | Cost-model assumption | Uptime denotes machine-utilization time resulting in successful prints and therefore folds yield/build-failure losses into availability; model separately includes scanning, recoating, warm-up, cool-down, and build exchange. (gee2022aphysicsbasedmodeling pages 10-12, gee2022aphysicsbasedmodeling pages 7-10) |
| Basak et al. | 2022 | Polymer LS; EOS Formiga P100 | OEE 16–35%, depending on operating policy | N/A | Simulation using empirical process-time inputs | OEE—not uptime alone—combines availability, performance, and quality. Best case was 35% for identical-batch make-to-stock; capacity-maximizing and lead-time-minimizing make-to-order cases were 24% and 16%. Not metal LPBF. (basak2022reducingproductionlosses pages 5-6, basak2022reducingproductionlosses pages 6-7, basak2022reducingproductionlosses pages 7-8) |
| Parenti et al. | 2023 | Single-laser and quad-laser LPBF, compared with metal FFF | 5,400 h/year, equivalent to ≈61.6% of calendar time | 5,400 h/year | Cost-model assumption | Dedicated-machine scenario with saturated builds; not measured uptime. (parenti2024atechnoeconomicapproach pages 9-10) |
| Zinzombe, Sacks & Van Schalkwyk | 2025 | Metal AM cost-model review | Reviews and criticizes the 90% assumption | N/A | Review, not a measurement | Concludes that assumed 90% machine uptime is likely overestimated; supplies no replacement fleet-measured value. (zinzombe2025criticalanalysesof pages 6-8) |


*Table: Published cost models use assumed annual utilization from about 57% to 90%, while the directly LPBF-relevant dedicated-machine model uses 5,400 h/year (about 62%). These are mostly economic assumptions—not independently measured commercial-machine uptime—and OEE must not be equated with availability.*

The original Hopkinson and Dickens (2003) cost model assumed 90% machine uptime, which corresponds to approximately 7,884 hours per year of a full calendar year (costabile2017costmodelsof pages 6-8, thomas2014costsandcost pages 36-41). This figure has been adopted by some subsequent models, including an SLM cost model for stainless steel (abattouy2022towardslmcost pages 4-7). However, multiple reviewers have criticized this 90% assumption as likely overestimated for real-world operations (costabile2017costmodelsof pages 6-8, zinzombe2025criticalanalysesof pages 6-8). Ruffo, Tuck, and Hague (2006), based on discussions with industrial partners, used a more conservative 57% utilization rate, equivalent to approximately 5,000 operating hours per year (100 hours per week for 50 weeks), though they did not explicitly deduct machine failure and maintenance time from this figure (costabile2017costmodelsof pages 6-8, thomas2014costsandcost pages 36-41). A metal LPBF-specific cost model by Parenti et al. (2023) assumed 5,400 hours per year (approximately 62% of calendar time) for a dedicated-machine scenario (parenti2024atechnoeconomicapproach pages 9-10). A recent critical review of metal AM cost models by Zinzombe et al. (2025) explicitly states that the assumed 90% machine uptime is likely overestimated (zinzombe2025criticalanalysesof pages 6-8).

### 1.2 Overall Equipment Effectiveness (OEE)

The only published OEE measurement for a powder bed fusion system is from Basak et al. (2022), who simulated three operating policies on a polymer laser sintering machine (EOS Formiga P100). They found OEE values of **35% for identical-batch make-to-stock, 24% for capacity-maximizing make-to-order, and 16% for lead-time-minimizing make-to-order** production (basak2022reducingproductionlosses pages 6-7, basak2022reducingproductionlosses pages 7-8). These are low compared to conventional manufacturing benchmarks (typically 85% for world-class OEE). However, it is critical to note that OEE combines availability, performance, and quality losses; in this simulation, **performance losses (primarily warm-up and cool-down idle time) were the dominant factor**, not hardware failures or maintenance downtime (basak2022reducingproductionlosses pages 7-8, basak2022reducingproductionlosses pages 8-9). Quality losses were approximately 2.5%, and availability losses from build failures varied from 1% to 35% depending on the operations approach and whether outright build failures occurred (basak2022reducingproductionlosses pages 6-7, basak2022reducingproductionlosses pages 7-8). This study was conducted on polymer LS, not metal LPBF, and the authors themselves called for future research to generalize their OEE framework to metal powder bed fusion (basak2022reducingproductionlosses pages 9-10).

### 1.3 Per-Build Non-Productive Time

A substantial portion of LPBF machine "downtime" is actually inherent non-productive process time between builds, not hardware failure. The following table summarizes reported per-build overheads.

| Activity | Reported time | Machine/process | Source | Year | Notes |
|---|---:|---|---|---:|---|
| Machine warm-up (heating/inerting) | 3.51 h/build | EOS Formiga P100; polymer laser sintering | Basak et al. | 2022 | Fixed empirical input from prior build experiments; non-productive process time, not maintenance or failure downtime. (basak2022reducingproductionlosses pages 6-7) |
| Machine cool-down | 12 h/build | EOS Formiga P100; polymer laser sintering | Basak et al. | 2022 | Fixed empirical input; non-productive process time, not maintenance or failure downtime. (basak2022reducingproductionlosses pages 6-7) |
| Pre-process setup | 0.25 h/build | EOS Formiga P100; polymer laser sintering | Basak et al. | 2022 | Fixed empirical setup time. (basak2022reducingproductionlosses pages 6-7) |
| Post-process work | 0.23 h/build | EOS Formiga P100; polymer laser sintering | Basak et al. | 2022 | Fixed empirical post-process time associated with completing a build; not a hardware repair. (basak2022reducingproductionlosses pages 6-7) |
| Combined setup, chamber heating, cooling, and part removal | 8 h/build | EOS M290 DMLS; metal LPBF | Crean | 2017 | DoD cost-model assumption. This is the clearest metal-LPBF per-build non-printing allowance found, but it combines several activities and is not a measured maintenance total. (crean2017benchmarkingdoduse pages 28-34) |
| Recoating | 10 s/layer | EOS M290 DMLS; metal LPBF | Crean | 2017 | Cost-model cycle-time assumption; productive process overhead rather than scheduled maintenance. (crean2017benchmarkingdoduse pages 28-34) |
| Annual service contract | $10,000–$50,000/year | Metal AM machines generally | Caroli | 2025 | General estimate dependent on machine type and contract scope; cost does not reveal annual downtime or service-response time. (caroli2025evaluatingthesustainability pages 41-43) |
| Preventive maintenance: mechanical, optical, and environmental | No hours or intervals reported | Metal AM generally | Caroli | 2025 | Tasks include lubrication and alignment; laser, mirror, and lens cleaning/calibration; and filter replacement and sensor calibration. No quantitative annual time, task frequency, or OEM-specific schedule was published. (caroli2025evaluatingthesustainability pages 41-43) |
| Build-duration prediction error | MAPE 26.7% | EOS M290 production data from GKN Additive | Stittgen & Schleifenbaum | 2020 | Based on historical service-provider production data. This measures planned-versus-actual build-duration error—not downtime, MTTR, or maintenance time—but is relevant to scheduling and utilization estimates. (stittgen2020towardsoperatingcurves pages 3-4) |


*Table: Published per-build time allowances are available, but most represent setup and thermal-cycle overhead rather than maintenance downtime. Public sources do not provide OEM-specific annual preventive-maintenance hours or repair-response times.*

For metal LPBF on an EOS M290, Crean (2017) assumed 8 hours of machine unavailability per build for setup, chamber heating, chamber cooling, and part removal, plus 10 seconds of recoating time per layer (crean2017benchmarkingdoduse pages 28-34). For polymer LS, Basak et al. (2022) used empirically measured values of 3.51 hours for warm-up, 12 hours for cool-down, 0.25 hours for pre-process setup, and 0.23 hours for post-process work (basak2022reducingproductionlosses pages 6-7). These per-build overheads are a major driver of low OEE and low effective utilization.

### 1.4 Scheduled Maintenance and Service

Caroli (2025) describes three categories of preventive maintenance for metal AM machines: mechanical (lubrication, alignment checks), optical (laser, mirror, and lens cleaning and calibration), and environmental (filter replacement, sensor calibration) (caroli2025evaluatingthesustainability pages 41-43). Annual service contracts for metal AM machines are reported to cost between $10,000 and $50,000 depending on contract scope and machine type (caroli2025evaluatingthesustainability pages 41-43). However, no published source was found that specifies the annual hours consumed by these preventive maintenance tasks, the intervals for filter changes or laser window cleaning, the expected lifetime of fiber lasers or galvanometer scanners, recoater blade replacement frequency, or the typical time to repair including waiting for a vendor service engineer or spare parts.

Stittgen and Schleifenbaum (2020) analyzed production data from an EOS M290 at GKN Additive (a global AM service provider) and found a Mean Absolute Percentage Error (MAPE) of 26.7% between planned and actual build durations, indicating substantial variability in real production scheduling (stittgen2020towardsoperatingcurves pages 3-4). Their study noted that the PBF-specific maximum possible output rate is diminished only by planned maintenance and unplanned breakdowns and is not constrained by operator availability, since builds exceed typical shift durations (stittgen2020towardsoperatingcurves pages 3-4).

### 1.5 MTBF and MTTR for Machine Hardware

**No published MTBF or MTTR values for metal LPBF machine hardware (lasers, scanners, chillers, recoaters, control electronics) were found in the open literature.** FMEA studies for LPBF exist but focus on process failure modes (porosity, lack of fusion, cracking, dimensional deviation) rather than machine hardware reliability (wilsnacka2023evaluationoffailure pages 3-5). The America Makes standardization roadmap identifies the need for reliability and prognosis standards for AM equipment but provides no data. OEMs do not publicly disclose these figures; they may be available under NDA through service contracts.

---

## Part 2: Build Failures — Success Rates, Scrap, and First-Time-Right

Build failures are distinct from machine downtime: the machine works but the build fails or parts are scrapped due to process parameters, part design, support strategy, distortion, powder quality, or similar causes. The following table summarizes the available data.

| Source | Year | Machine/process | Failure metric | Value | Sample/context | Type | Notes |
|---|---:|---|---|---:|---|---|---|
| Baumers & Holweg | 2019 | Polymer laser sintering (LS) | Outright build-failure probability per deposited layer | 0.016% per layer | 20,346 deposited layers; 4 outright build-failure events | Measured build experiments; probability estimated from observations | Layer-level hazard, not the percentage of builds failing and not machine hardware MTBF. (baumers2019ontheeconomics pages 13-16) |
| Baumers & Holweg | 2019 | Polymer LS | Non-correctable part-rejection rate | 2.5% | 3 permanently rejected parts | Measured build experiments | Part-level scrap, not entire-build failure or machine downtime. (baumers2019ontheeconomics pages 13-16) |
| Baumers & Holweg | 2019 | Polymer LS | Correctable part-rejection rate | 0.833% | 1 repairable rejected part | Measured build experiments | Part-level rework, not final scrap or machine downtime. (baumers2019ontheeconomics pages 13-16) |
| Basak et al. | 2022 | Polymer LS; EOS Formiga P100 reference machine | Mean layers between outright build failures | 6,244 layers | Input to an OEE simulation, taken from prior empirical build data | Empirical-derived simulation input | This is process/build-failure MTBF measured in layers—not hardware MTBF in operating hours. (basak2022reducingproductionlosses pages 5-6, basak2022reducingproductionlosses pages 6-7) |
| Basak et al. | 2022 | Polymer LS | Mean units between non-correctable part rejections | 40 units | Input to the same OEE simulation from prior empirical data | Empirical-derived simulation input | Equivalent to the model’s 2.5% part-defect frequency; not machine failure. (basak2022reducingproductionlosses pages 6-7, basak2022reducingproductionlosses pages 8-9) |
| Basak et al. | 2022 | Polymer LS; EOS Formiga P100 reference machine | Quality loss / defect rate | 2.5% | Simulated operating-policy comparison | Simulation result | Quality losses were smaller than availability and performance losses; not directly transferable to metal LPBF. (basak2022reducingproductionlosses pages 7-8, basak2022reducingproductionlosses pages 8-9) |
| Montazeri | 2019 | Commercial metal LPBF machine; model not stated in the cited passage | Builds/parts with visible failures and judged unfit for use | 5 of 7 failed ≈71.4%; 2 of 7 succeeded ≈28.6% | Seven nominally identical metal parts built under nominally identical conditions but at different orientations | Measured single experiment | Illustrative, very small sample; not a representative fleet or industry failure rate. (montazeri2019smartadditivemanufacturing pages 15-21, montazeri2019smartadditivemanufacturing pages 21-26) |
| Caroli | 2025 | Metal LPBF generally | Build-failure rate in early production or R&D | 10–20% | General industry/literature observation rather than a disclosed machine fleet | Literature-based estimate | Described as common in early-stage production or R&D; machine, denominator, and measurement protocol are not specified. (caroli2025evaluatingthesustainability pages 41-43) |


*Table: Reported build and part failure figures, kept separate from machine downtime. Most controlled quantitative evidence is polymer laser sintering; the metal-LPBF figures are a small experiment or a general estimate and should not be treated as fleet benchmarks.*

### 2.1 Layer-Level and Part-Level Failure Probabilities

Baumers and Holweg (2019) conducted systematic build experiments and estimated a constant outright build failure probability of **0.016% per deposited layer** based on 20,346 layers and 4 outright failure events (baumers2019ontheeconomics pages 13-16). They also observed a **2.5% non-correctable part rejection rate** (3 permanently rejected parts) and a **0.833% correctable part rejection rate** (1 repairable part) (baumers2019ontheeconomics pages 13-16). These experiments were on polymer laser sintering, not metal LPBF.

### 2.2 Build-Level Failure MTBF

Basak et al. (2022) used a process-level MTBF of **6,244 layers between outright build failures** and **40 units between non-correctable part rejections** as inputs to their OEE simulation, derived from prior empirical data (basak2022reducingproductionlosses pages 6-7). In their simulation, quality losses contributed approximately 2.5% of total losses, which was much smaller than the availability and performance losses (basak2022reducingproductionlosses pages 8-9).

### 2.3 Metal LPBF Build Failure Observations

Montazeri (2019) reported an illustrative example where **5 out of 7 nominally identical metal parts** built on a commercial LPBF machine under identical conditions but at different orientations exhibited visible defects and were judged unfit for use, corresponding to approximately 71% failure in that specific experiment (montazeri2019smartadditivemanufacturing pages 15-21, montazeri2019smartadditivemanufacturing pages 21-26). This is not representative of fleet-level performance but illustrates the sensitivity of metal LPBF to orientation and geometry.

Caroli (2025) describes build failure rates of **10–20% as common in early-stage production or R&D** for metal LPBF, based on a general literature observation rather than a disclosed dataset (caroli2025evaluatingthesustainability pages 41-43). The machine, denominator, and measurement protocol behind this estimate are not specified.

### 2.4 Process Failure Modes

Wilsnack et al. (2023) systematically categorize LPBF failure modes into material-related (pores, cracks, contamination, grain coarsening), surface-related (roughness, porosity, waviness), geometrical (warping, deformation), and dimensional (incorrect thickness, width, height) issues (wilsnacka2023evaluationoffailure pages 3-5). The main contributing factors include laser parameters, powder characteristics, part geometry, build orientation, and machine-specific capabilities. No quantitative failure rates were attached to these categories in the reviewed FMEA study.

---

## Summary and Design Implications for a Desktop LPBF Research Machine

1. **No reliable, independently measured uptime or availability data exist in the public domain for any commercial metal LPBF machine.** The most commonly cited figures are cost-model assumptions ranging from **57% to 90%**, with the LPBF-specific estimate of 5,400 h/year (≈62%) being the most relevant metal AM figure (costabile2017costmodelsof pages 6-8, parenti2024atechnoeconomicapproach pages 9-10, zinzombe2025criticalanalysesof pages 6-8).

2. **OEE for powder bed fusion has been measured at only 16–35%** in a simulation study, with performance losses (warm-up, cool-down, idle time between builds) dominating rather than hardware failures (basak2022reducingproductionlosses pages 6-7, basak2022reducingproductionlosses pages 7-8).

3. **Per-build non-productive time is substantial**: 8 hours for a metal LPBF build (EOS M290) and up to 16 hours for polymer LS, primarily due to thermal cycling (crean2017benchmarkingdoduse pages 28-34, basak2022reducingproductionlosses pages 6-7). Minimizing warm-up and cool-down times in a desktop machine design could substantially improve effective utilization.

4. **Build failure rates for metal LPBF in R&D settings are estimated at 10–20%**, with the caveat that this comes from a general estimate rather than systematic fleet data (caroli2025evaluatingthesustainability pages 41-43). Process-level build failure probability scales with the number of deposited layers (baumers2019ontheeconomics pages 13-16).

5. **Service contracts cost $10,000–$50,000/year**, but no published data quantify the annual hours for filter changes, laser window cleaning, calibration, or how long users wait for vendor service engineers or spare parts (caroli2025evaluatingthesustainability pages 41-43).

6. **The data gap itself is an important design consideration.** For a university lab building a custom desktop LPBF machine, the absence of published reliability data from OEMs means that designing for serviceability, modularity, and self-maintainability is especially important, since you cannot benchmark against published commercial figures. Tracking your own availability, MTBF, MTTR, and build failure rates from the outset would be a valuable contribution to the field.

References

1. (costabile2017costmodelsof pages 6-8): G. Costabile, M. Fera, F. Fruggiero, A. Lambiase, and D. Pham. Cost models of additive manufacturing: a literature review. International Journal of Industrial Engineering Computations, 8:263-283, Jan 2017. URL: https://doi.org/10.5267/j.ijiec.2016.9.001, doi:10.5267/j.ijiec.2016.9.001. This article has 323 citations.

2. (thomas2014costsandcost pages 36-41): Douglas S. Thomas and Stanley W. Gilbert. Costs and cost effectiveness of additive manufacturing. ArXiv, Dec 2014. URL: https://doi.org/10.6028/nist.sp.1176, doi:10.6028/nist.sp.1176. This article has 923 citations.

3. (abattouy2022towardslmcost pages 3-4): M Abattouy, M Ouardouz, and H Azzouzi. Toward slm cost model estimation: stainless steels case study. Unknown journal, 2022.

4. (crean2017benchmarkingdoduse pages 28-34): RC Crean. Benchmarking dod use of additive manufacturing and quantifying costs. Unknown journal, 2017.

5. (abattouy2022towardslmcost pages 4-7): M Abattouy, M Ouardouz, and H Azzouzi. Toward slm cost model estimation: stainless steels case study. Unknown journal, 2022.

6. (gee2022aphysicsbasedmodeling pages 10-12): Kaitlyn Gee, Suh In Kim, Haden Quinlan, and A. John Hart. A physics-based modeling framework to assess the cost scaling of additive manufacturing, with application to laser powder bed fusion. Rapid Prototyping Journal, Dec 2022. URL: https://doi.org/10.1108/rpj-02-2022-0065, doi:10.1108/rpj-02-2022-0065. This article has 10 citations and is from a peer-reviewed journal.

7. (gee2022aphysicsbasedmodeling pages 7-10): Kaitlyn Gee, Suh In Kim, Haden Quinlan, and A. John Hart. A physics-based modeling framework to assess the cost scaling of additive manufacturing, with application to laser powder bed fusion. Rapid Prototyping Journal, Dec 2022. URL: https://doi.org/10.1108/rpj-02-2022-0065, doi:10.1108/rpj-02-2022-0065. This article has 10 citations and is from a peer-reviewed journal.

8. (basak2022reducingproductionlosses pages 5-6): Shreeja Basak, Martin Baumers, Matthias Holweg, Richard Hague, and Chris Tuck. Reducing production losses in additive manufacturing using overall equipment effectiveness. Additive Manufacturing, 56:102904, Aug 2022. URL: https://doi.org/10.1016/j.addma.2022.102904, doi:10.1016/j.addma.2022.102904. This article has 67 citations and is from a highest quality peer-reviewed journal.

9. (basak2022reducingproductionlosses pages 6-7): Shreeja Basak, Martin Baumers, Matthias Holweg, Richard Hague, and Chris Tuck. Reducing production losses in additive manufacturing using overall equipment effectiveness. Additive Manufacturing, 56:102904, Aug 2022. URL: https://doi.org/10.1016/j.addma.2022.102904, doi:10.1016/j.addma.2022.102904. This article has 67 citations and is from a highest quality peer-reviewed journal.

10. (basak2022reducingproductionlosses pages 7-8): Shreeja Basak, Martin Baumers, Matthias Holweg, Richard Hague, and Chris Tuck. Reducing production losses in additive manufacturing using overall equipment effectiveness. Additive Manufacturing, 56:102904, Aug 2022. URL: https://doi.org/10.1016/j.addma.2022.102904, doi:10.1016/j.addma.2022.102904. This article has 67 citations and is from a highest quality peer-reviewed journal.

11. (parenti2024atechnoeconomicapproach pages 9-10): Paolo Parenti, Dario Puccio, Quirico Semeraro, and Bianca Maria Colosimo. A techno-economic approach for decision-making in metal additive manufacturing: metal extrusion versus single and multiple laser powder bed fusion. Progress in Additive Manufacturing, 9:185-210, Apr 2023. URL: https://doi.org/10.1007/s40964-023-00442-7, doi:10.1007/s40964-023-00442-7. This article has 50 citations and is from a peer-reviewed journal.

12. (zinzombe2025criticalanalysesof pages 6-8): T. Zinzombe, N. Sacks, and T. Van Schalkwyk. Critical analyses of cost models used in metal additive manufacturing. South African Journal of Industrial Engineering, 2025. URL: https://doi.org/10.7166/36-3-3320, doi:10.7166/36-3-3320. This article has 2 citations and is from a peer-reviewed journal.

13. (basak2022reducingproductionlosses pages 8-9): Shreeja Basak, Martin Baumers, Matthias Holweg, Richard Hague, and Chris Tuck. Reducing production losses in additive manufacturing using overall equipment effectiveness. Additive Manufacturing, 56:102904, Aug 2022. URL: https://doi.org/10.1016/j.addma.2022.102904, doi:10.1016/j.addma.2022.102904. This article has 67 citations and is from a highest quality peer-reviewed journal.

14. (basak2022reducingproductionlosses pages 9-10): Shreeja Basak, Martin Baumers, Matthias Holweg, Richard Hague, and Chris Tuck. Reducing production losses in additive manufacturing using overall equipment effectiveness. Additive Manufacturing, 56:102904, Aug 2022. URL: https://doi.org/10.1016/j.addma.2022.102904, doi:10.1016/j.addma.2022.102904. This article has 67 citations and is from a highest quality peer-reviewed journal.

15. (caroli2025evaluatingthesustainability pages 41-43): N Caroli. Evaluating the sustainability and economic integration of additive manufacturing in modern production lines: a holistic approach. Unknown journal, 2025.

16. (stittgen2020towardsoperatingcurves pages 3-4): Tobias Stittgen and Johannes Henrich Schleifenbaum. Towards operating curves of additive manufacturing equipment: production logistics and its contribution to increased productivity and reduced throughput time. Procedia CIRP, 93:14-19, Jan 2020. URL: https://doi.org/10.1016/j.procir.2020.06.006, doi:10.1016/j.procir.2020.06.006. This article has 16 citations and is from a peer-reviewed journal.

17. (wilsnacka2023evaluationoffailure pages 3-5): C Wilsnacka, AK Leopolda, L Stepiena, and E Lopeza. Evaluation of failure modes on am-processes. Unknown journal, 2023.

18. (baumers2019ontheeconomics pages 13-16): Martin Baumers and Matthias Holweg. On the economics of additive manufacturing: experimental findings. Journal of Operations Management, 65:794-809, Dec 2019. URL: https://doi.org/10.1002/joom.1053, doi:10.1002/joom.1053. This article has 181 citations and is from a highest quality peer-reviewed journal.

19. (montazeri2019smartadditivemanufacturing pages 15-21): M Montazeri. Smart additive manufacturing: in-process sensing and data analytics for online defect detection in metal additive manufacturing processes. Unknown journal, 2019.

20. (montazeri2019smartadditivemanufacturing pages 21-26): M Montazeri. Smart additive manufacturing: in-process sensing and data analytics for online defect detection in metal additive manufacturing processes. Unknown journal, 2019.
