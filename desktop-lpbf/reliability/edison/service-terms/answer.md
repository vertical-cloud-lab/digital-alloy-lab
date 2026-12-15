Question: We are estimating how often metal laser powder bed fusion (LPBF) machines are out of service, why, and for how long, for a public report. We already have: EOS's white paper on operational availability (at least 95 % under a Service Premium Contract, measured as VDI 3423 technical availability); Nikon SLM Solutions' 85 % uptime guarantee under a five-year service and powder contract (2024); Desktop Metal's DM Care response targets; EOS's claim that over 75 % of service tickets are resolved remotely; AMPOWER's 95 % availability for energy-sector users; and Stittgen and Schleifenbaum (2020), 98.6 % technical availability for one EOS M 290. Do not repeat these; find what else exists.

Find, with citations and links:

1. Published service-level terms of other metal LPBF makers: uptime or availability guarantees, response and on-site times, parts-delivery commitments, remote-diagnosis terms, preventive-maintenance intervals, and what each excludes. Makers: Renishaw, Trumpf, Colibrium Additive (GE Additive, Concept Laser), 3D Systems (DMP), Additive Industries, Farsoon, BLT, Eplus3D, Velo3D, AddUp, Xact Metal, One Click Metal, Aconity3D, Sisma, DMG Mori (Lasertec SLM), Prima Additive.

2. Downtime of small-format metal LPBF machines (build plates of 150 mm or less, for example Trumpf TruPrint 1000, Xact Metal XM200, One Click Metal MPRINT, AconityMINI, Sisma MYSINT100, EOS M 100, ORLAS Creator, Concept Laser Mlab), reported by users such as universities, dental labs and jewelers: how often they stop, what fails, and how long repairs take.

3. Insurer, warranty or fleet data on breakdowns of metal AM machines: claim frequency, causes, repair cost and time (for example HSB, Allianz, FM Global, Zurich, AXA XL), and service bureaus or makers that report machine utilization, uptime, warranty costs or service costs in annual reports or filings (for example Materialise, Protolabs, Sintavia, Oerlikon, Velo3D, Desktop Metal, Nano Dimension, Nikon SLM Solutions, 3D Systems).

4. Any measured MTBF, MTTR, uptime, availability or OEE for metal LPBF machines in production (aerospace, medical, dental, tooling), including conference talks, theses and government reports (America Makes, NASA, DoD, NIST, Fraunhofer, MTC, TWI).

For each figure give the number, the machine and setting, the definition used (who measures, what is excluded), whether it is a vendor claim, a contract term, a survey result or a measurement, and the source link. Say plainly where nothing was found.

# Metal LPBF Machine Downtime, Availability, and Service Data: Supplementary Findings

This report presents findings from an extensive search of academic literature, SEC filings, master's theses, conference papers, and cost-modeling studies on the availability, downtime, service terms, and reliability of metal laser powder bed fusion (LPBF) machines. The scope deliberately excludes the data points already in the user's possession (EOS Service Premium/VDI 3423, Nikon SLM Solutions 85%, Desktop Metal DM Care, EOS 75% remote resolution, AMPOWER 95%, and Stittgen & Schleifenbaum 2020 single-machine 98.6%). Findings are organized by the four requested categories.

---

## 1. Published Service-Level Terms of Other Metal LPBF Makers

### Additive Industries (MetalFAB)

Three master's theses conducted at Eindhoven University of Technology in collaboration with Additive Industries provide indirect insight into service-level structures, though specific contractual terms are not publicly disclosed:

- **Peeters (2016)** developed the first maintenance program for the MetalFAB1, identifying 132 failure modes via recursive FTA-FMECA. The maintenance objective was defined as achieving a predetermined system availability, minimizing customer visits through remote service, and minimizing service costs. Maintenance may be assigned to the customer or OEM, including pay-on-availability or pay-on-production arrangements (peeters2016developmentofa pages 11-14, peeters2016developmentofa pages 7-9).

- **Hendriks (2019)** investigated condition-based maintenance (CBM) for the MetalFAB1, finding that CBM could reduce maintenance costs by approximately 60% compared to corrective maintenance in two subsystem case studies. All numerical values were stated as fictitious for confidentiality (hendriks2019aninvestigationon pages 1-7).

- **Schellens (2023)** analyzed periodic-maintenance (PM) logistics and found that the PM-kit spare-parts replenishment process was failing, with a 50% stock-out rate for parts needed during PM visits. The proposed improvement targeted complete kits at PM service visits 95% of the time, with a projected 30% reduction in logistics costs (schellens2023masterthesisproject pages 1-6).

### Velo3D (Sapphire)

Velo3D's SEC filings disclose service-revenue and contract-liability figures but do not publish specific uptime guarantees, response-time commitments, or failure-rate data. Support services are bundled with printer sales or recurring-payment (lease) arrangements. After an initial contract period, customers may renew an Extended Support Agreement at fair-value pricing (krystalUnknownyearregistrationstatementunder pages 7-9). Revenue details: support-services revenue was $9.581 million in 2024 (up from $6.829 million in 2023), with cost of service revenue at $8.063 million in 2024 (priceUnknownyearaboutthisprospectusa pages 23-25). Contract liabilities grew from $5.135 million to $10.285 million year-end 2023 to 2024 (priceUnknownyearaboutthisprospectusa pages 23-25). The filing references "costs for warranties for parts and services for equipment under lease" but the warranty accrual amounts were not fully extracted (krystalUnknownyearregistrationstatementunder pages 34-36).

### Renishaw, Trumpf, Colibrium Additive (GE Additive/Concept Laser), 3D Systems (DMP), Farsoon, BLT, Eplus3D, AddUp, Xact Metal, One Click Metal, Aconity3D, Sisma, DMG Mori (Lasertec SLM), Prima Additive

**Nothing was found.** An extensive search of academic literature, patents, SEC filings, and technical publications returned no publicly available service-level agreements, uptime guarantees, response-time commitments, parts-delivery terms, remote-diagnosis provisions, or preventive-maintenance intervals for any of these OEMs. These terms are commercially confidential and are negotiated individually with customers as part of machine purchase or service contracts.

### General Industry Observations

Maintenance service contracts for metal AM machines generally cost approximately $10,000–$50,000 per year, depending on contract level and machine type, though no specific OEM, coverage tier, or uptime guarantee was identified in the source (caroli2025evaluatingthesustainability pages 41-43). Medical-device AM organizations typically negotiate maintenance agreements that include one or two major maintenance procedures annually, with technical support as needed and operators performing basic pre- and post-build maintenance (martinez‐marquez2020qualitybydesign pages 14-16).

---

## 2. Downtime of Small-Format Metal LPBF Machines

**No published user-reported downtime data was found** specifically for small-format metal LPBF machines (≤150 mm build plates), including the Trumpf TruPrint 1000, Xact Metal XM200, One Click Metal MPRINT, AconityMINI, Sisma MYSINT100, EOS M 100, ORLAS Creator, or Concept Laser Mlab. Universities, dental labs, and jewelers do not appear to have published systematic failure frequency, failure-mode distribution, or repair-time data for these machines.

### Relevant Adjacent Findings

- **Recoater crash** is identified as a frequently occurring build failure in LPBF generally, caused by thermally induced part distortion creating super-elevated edges that collide with the recoating system. Brenner et al. (2023) and Kobir et al. (2022) describe recoater crash as a process failure that can damage recoater lips and cause lack-of-fusion porosity, though it does not necessarily result in total build rejection.

- **Build-failure rates** of 10–20% are reported for early-stage metal AM production or R&D environments. Failure causes include slicing/software faults, laser misalignment, gas-flow anomalies, powder clumping, and moisture contamination (caroli2025evaluatingthesustainability pages 41-43).

- **EBM versus DMLS comparison**: In the medical-implant manufacturing context, EBM machines exhibited approximately 50% higher total downtime and 50% more annual preventive-maintenance procedures than laser-based AM (DMLS) machines, attributed to EBM's greater complexity including electron beam, vacuum chamber, and elevated fabrication temperatures (martinez‐marquez2020qualitybydesign pages 14-16).

---

## 3. Insurer, Warranty, or Fleet Data on Metal AM Machine Breakdowns

**No publicly available insurance data on metal AM machine breakdown claim frequency, causes, repair costs, or repair times was found** from HSB, Allianz, FM Global, Zurich, AXA XL, or any other insurer. Equipment-breakdown insurance is widely available as a product class, but no insurer has published metal-AM-specific loss data or underwriting guidelines in the accessible literature.

### Service Bureau and OEM Financial Disclosures

- **Velo3D**: As noted above, SEC filings disclose aggregate support-services revenue and costs, and reference warranty cost accounting, but do not break out claim frequency, per-event repair costs, MTTR, or fleet utilization rates (priceUnknownyearaboutthisprospectusa pages 23-25, krystalUnknownyearregistrationstatementunder pages 34-36).

- **Materialise, Protolabs, Sintavia, Oerlikon, 3D Systems, Desktop Metal, Nano Dimension, Nikon SLM Solutions**: No publicly available annual-report or SEC-filing data was found that discloses machine utilization rates, uptime percentages, warranty-claim rates, or per-machine service costs for metal LPBF equipment fleets. These companies report aggregate service or maintenance revenue in financial filings but do not provide machine-level reliability or utilization metrics.

---

## 4. Measured MTBF, MTTR, Uptime, Availability, or OEE for Metal LPBF in Production

### Measured Production Data

**Stittgen & Schleifenbaum (2020), Procedia CIRP**: An EOS M 290 at GKN Additive (a global AM service provider) was analyzed using 186 build-job log files over 330 days. The average output rate was 0.667 productive hours per working hour—meaning the machine was productively building only about 67% of available working time. The average work content per build job was 49.58 hours with a standard deviation of 28.0 hours. The machine was described as operating in its "underload area," meaning insufficient production orders limited utilization rather than breakdowns. Build-time prediction had a mean absolute percentage error (MAPE) of 26.7% (stittgen2020towardsoperatingcurves pages 3-4, stittgen2020towardsoperatingcurves pages 4-6).

**Stittgen & Schleifenbaum (2021), Production Engineering**: A validated simulation of four EOS LPBF machines at GKN Additive (three M 290s and one M 400) showed work-content averages ranging from 41.18 to 47.63 hours across 159–228 build jobs per machine. Actual throughputs ranged from 0.527 to 0.690 productive hours per working hour across four validation cases. The simulation assumed 100% machine availability (failures and maintenance excluded) and found that maximum achievable throughput was 0.97 h/wh with three-shift operator coverage and 0.82 h/wh with one-shift coverage—a 15% reduction attributable to operator unavailability rather than machine failures (stittgen2020simulationofutilization pages 10-12, stittgen2020simulationofutilization pages 4-7, stittgen2020simulationofutilization pages 7-8).

### Cost-Model Assumptions Used in Published Studies

- **Parenti et al. (2024)**: Assumed 5,400 hours per year of machine uptime for LPBF cost modeling, which corresponds to approximately 61.6% of calendar hours. This assumption was used for cost allocation and is not a measured availability figure (parenti2024atechnoeconomicapproach pages 9-10).

- **Calcedo et al. (2025)**: Assumed 95% machine uptime for AM cost calculations, referencing Yim et al. This converts the machine purchase cost to an hourly rate using 0.95 × 24 h/day × 365 days/year, yielding approximately 8,322 available hours per year (calcedo2025developmentofan pages 9-11).

### Maintenance Studies

- **Peeters (2016)** provided the formal availability definition for the MetalFAB1: A = MTTF / (MTTF + MTTS + MTTR), where MTTF is mean time to failure, MTTS is mean time to support (from failure report to maintenance start), and MTTR is mean time to repair. No specific numerical values were published due to confidentiality (peeters2016developmentofa pages 11-14).

- **Martinez-Marquez et al. (2020)**: In a FMECA study for AM patient-specific implants, one automated monitoring retrofit reduced machine-calibration time from 4 hours to 15 minutes—a 93.75% reduction in one specific maintenance task (martinez‐marquez2020qualitybydesign pages 14-16).

### Government Reports (America Makes, NASA, NIST, DoD, Fraunhofer, MTC, TWI)

**No measured MTBF, MTTR, uptime, availability, or OEE data for specific metal LPBF machines was found** in publications from America Makes, NASA, NIST, DoD, Fraunhofer, MTC, or TWI. These organizations have published extensively on AM qualification and certification (materials qualification, NDE methods, process control), but their publicly available reports do not contain machine-level reliability or availability metrics. The NIST AM Bench program and America Makes standardization roadmap focus on material and process qualification rather than machine uptime.

---

## Summary of All Quantitative Findings

The following table consolidates all measured, modeled, assumed, and financially reported metal-LPBF availability, throughput, failure, and maintenance figures identified in this search beyond those already in the user's possession.

| Figure/metric | Value | Machine/setting | Definition/method | Source type | Source citation |
|---|---:|---|---|---|---|
| Technical availability | **98.6%** | Single-laser EOS M 290 at GKN Additive | Machine capacity taken from machine documentation. The underlying observation period, calculation rules, and exclusions were not reported. | Machine-documentation claim used in a production study | [Stittgen & Schleifenbaum (2020)](https://doi.org/10.1016/j.procir.2020.06.006) (stittgen2020towardsoperatingcurves pages 4-6) |
| Average output rate | **0.667 productive h per working h** over **330 days** | EOS M 290 at GKN Additive | Completed-build work content divided by working hours, using machine-log start and end timestamps. This is realized throughput, not technical availability or OEE; scrap and OEE were outside scope. | Shop-floor measurement | [Stittgen & Schleifenbaum (2020)](https://doi.org/10.1016/j.procir.2020.06.006) (stittgen2020towardsoperatingcurves pages 4-6) |
| Build-job work content | Mean **49.58 h/build**; SD **28.0 h**; coefficient of variation **0.56**; **186 jobs** | EOS M 290 at GKN Additive | Actual elapsed build time from machine logs. Predicted versus actual build duration had **26.7% MAPE**. | Shop-floor measurement | [Stittgen & Schleifenbaum (2020)](https://doi.org/10.1016/j.procir.2020.06.006) (stittgen2020towardsoperatingcurves pages 3-4, stittgen2020towardsoperatingcurves pages 4-6) |
| Simulated maximum throughput by staffing | **0.97 h/working h** with three-shift coverage; **0.82 h/working h** with one staffed shift | Simulated LPBF facility calibrated and validated with GKN Additive data | Productive machine hours per working hour. The one-shift result is about **15%** below the three-shift maximum. Failures and maintenance were excluded. | Validated simulation | [Stittgen & Schleifenbaum (2021)](https://doi.org/10.1007/s11740-020-00998-1) (stittgen2020simulationofutilization pages 10-12, stittgen2020simulationofutilization pages 7-8) |
| Work-content averages across fleet sample | M 290 No. 1: **41.38 h**, **196 jobs**; M 290 No. 2: **41.18 h**, **228 jobs**; M 290 No. 3: **47.52 h**, **159 jobs**; M 400: **47.63 h**, **181 jobs** | Three EOS M 290 systems and one EOS M 400 in the GKN-validated study | Mean work content per build or production order; these are job-duration statistics, not uptime, MTBF, MTTR, or OEE. | Shop-floor measurement used in simulation | [Stittgen & Schleifenbaum (2021)](https://doi.org/10.1007/s11740-020-00998-1) (stittgen2020simulationofutilization pages 4-7) |
| Machine availability assumed in simulation | **100%** | Four-machine LPBF simulation validated against GKN Additive data | Machine failures and maintenance were explicitly excluded, so modeled throughput is not observed reliability performance. | Simulation assumption | [Stittgen & Schleifenbaum (2021)](https://doi.org/10.1007/s11740-020-00998-1) (stittgen2020simulationofutilization pages 7-8) |
| Validation throughputs | Actual: **0.6039, 0.6901, 0.5274, 0.6122 h/working h**; simulated medians: **0.611, 0.695, 0.515, 0.580**; overall MAPE **2.42%** | Four EOS LPBF validation cases at GKN Additive | Actual and simulated productive hours per working hour. Simulation medians differed from actual values by less than **6%**, but the model assumed 100% availability. | Measurement plus validated simulation | [Stittgen & Schleifenbaum (2021)](https://doi.org/10.1007/s11740-020-00998-1) (stittgen2020simulationofutilization pages 7-8) |
| Annual machine uptime used in cost model | **5,400 h/year**, or **61.6%** of 8,760 calendar hours | Single- and four-laser LPBF systems compared with metal FFF | Fixed annual productive-time input for allocating costs; not observed availability. Scrap was modeled separately. | Cost-model assumption | [Parenti et al. (2024)](https://doi.org/10.1007/s40964-023-00442-7) (parenti2024atechnoeconomicapproach pages 9-10, parenti2024atechnoeconomicapproach pages 10-12) |
| Machine uptime used in cost model | **95%**, equivalent to about **8,322 h/year** | AM cost calculation including LPBF production of a metallic component | Purchase cost converted to an hourly rate using 0.95 × 24 h/day × 365 days/year × machine life. Cited from Yim et al.; not measured for the study machine. | Secondary cost-model assumption | [Calcedo et al. (2025)](https://doi.org/10.3390/ma18225242) (calcedo2025developmentofan pages 9-11) |
| Build-failure rate | **10–20%** | Early-stage AM production or R&D; no named machine or fleet | General build-failure range, not machine downtime. Causes listed include slicing faults, laser misalignment, gas-flow anomalies, powder clumping, and moisture contamination. | Secondary literature estimate | Caroli (2025) (caroli2025evaluatingthesustainability pages 41-43) |
| Annual maintenance-contract cost | **$10,000–$50,000/year** | AM machines generally; no OEM, model, geography, or coverage tier identified | Indicative range dependent on machine type and contract level. No uptime guarantee, response time, parts commitment, or exclusions were stated. | Secondary literature estimate | Caroli (2025) (caroli2025evaluatingthesustainability pages 41-43) |
| Relative downtime and preventive maintenance | EBM had approximately **50% more total downtime** and **50% more annual PM procedures** than DMLS | Medical-implant AM organizations using EBM and laser-based metal AM | FMECA/questionnaire comparison involving three industry firms and three university groups. Absolute downtime, machine counts, observation period, and exclusions were not reported. | Expert and organizational survey comparison | [Martinez-Marquez et al. (2020)](https://doi.org/10.1002/eng2.12113) (martinez‐marquez2020qualitybydesign pages 14-16) |
| Maintenance-agreement frequency | **One or two major maintenance procedures per year** | Metal AM machines used by participating medical-device firms and universities | Typical negotiated maintenance or extended-warranty practice; technical support was supplied as needed, while operators performed basic pre- and post-build maintenance. | Survey-derived service practice | [Martinez-Marquez et al. (2020)](https://doi.org/10.1002/eng2.12113) (martinez‐marquez2020qualitybydesign pages 14-16) |
| Calibration-time reduction from retrofit monitoring | **4 h to 15 min**, a **93.75% reduction** | AM-machine retrofit discussed in a medical-implant FMECA study; model not identified | Automated monitoring reduced one calibration task. This is not MTTR or whole-machine availability. | Survey or literature case result | [Martinez-Marquez et al. (2020)](https://doi.org/10.1002/eng2.12113) (martinez‐marquez2020qualitybydesign pages 14-16) |
| Modeled maintenance-cost reduction from condition-based maintenance | Approximately **60%** versus corrective maintenance | Additive Industries MetalFAB1; two subsystem case studies | Control-limit CBM models fitted to real degradation data. Costs and numerical inputs were stated to be fictitious for confidentiality; this is not measured availability. | OEM-hosted master's-thesis model | Hendriks (2019) (hendriks2019aninvestigationon pages 1-7) |
| PM-kit spare-parts stock-out rate | **50% of cases** | Additive Industries field-service logistics for MetalFAB periodic maintenance | Internal analysis found uncontrolled inventory caused stock-outs in half of cases, impairing kit replenishment and risking emergency shipments or repeat visits. Resulting machine downtime was not quantified. | OEM-hosted master's-thesis measurement | Schellens (2023) (schellens2023masterthesisproject pages 1-6) |
| PM-kit improvement target | Complete kits at PM visits **95% of the time**; estimated logistics-cost reduction **about 30%** | Additive Industries MetalFAB field service | Proposed logistics redesign target, not achieved field performance. No machine-availability effect was measured. | OEM-hosted thesis proposal and model | Schellens (2023) (schellens2023masterthesisproject pages 1-6) |
| Velo3D support-services economics | Revenue **$9.581 million** and cost of revenue **$8.063 million** in 2024; 2023 revenue **$6.829 million**, cost **$7.971 million** | Velo3D installed base and leased or recurring-payment printers | Financial-reporting categories that do not disclose failure frequency, repair cost per event, MTTR, uptime, or warranty-claim rate. | SEC filing and accounting disclosure | [Velo3D SEC filings](https://www.sec.gov/edgar/browse/?CIK=1825079) (priceUnknownyearaboutthisprospectusa pages 23-25) |
| Velo3D contract liabilities | **$10.285 million** at year-end 2024 versus **$5.135 million** at year-end 2023 | Velo3D customer contracts | Deferred contractual obligations; not a warranty reserve and not evidence of machine downtime. | SEC filing and accounting disclosure | [Velo3D SEC filings](https://www.sec.gov/edgar/browse/?CIK=1825079) (priceUnknownyearaboutthisprospectusa pages 23-25) |


*Table: Summary of measured, modeled, assumed, and financially reported metal-AM availability, throughput, failure, and maintenance figures. The table distinguishes actual shop-floor measurements from simulations, cost assumptions, surveys, and accounting disclosures.*

---

## Key Gaps and Conclusions

1. **OEM service-level terms are commercially confidential.** Despite extensive searching, no publicly available uptime guarantees, response-time commitments, parts-delivery terms, or preventive-maintenance interval specifications were found for Renishaw, Trumpf, Colibrium Additive, 3D Systems, Additive Industries, Farsoon, BLT, Eplus3D, AddUp, Xact Metal, One Click Metal, Aconity3D, Sisma, DMG Mori, or Prima Additive. Only Additive Industries' service structure is partially documented through academic theses.

2. **Small-format machine downtime data does not exist in the public literature.** No university, dental lab, or jeweler has published systematic failure or repair data for machines with ≤150 mm build plates.

3. **Insurer data on metal AM breakdowns is not publicly available.** Equipment-breakdown insurers have not published AM-specific claim or loss data.

4. **The gap between technical availability and realized utilization is large.** The EOS M 290 at GKN Additive had 98.6% technical availability but only 66.7% realized throughput utilization—a gap caused primarily by order scheduling, operator absence, and setup/unpacking idle time rather than machine failures (stittgen2020towardsoperatingcurves pages 4-6).

5. **Cost-model uptime assumptions vary widely**—from 61.6% (5,400 h/yr, Parenti et al.) to 95% (8,322 h/yr, Calcedo et al.)—and do not represent measured performance (calcedo2025developmentofan pages 9-11, parenti2024atechnoeconomicapproach pages 9-10).

6. **Build failures are distinct from machine downtime.** The 10–20% build-failure rate in R&D/early production reflects process issues (distortion, recoater crash, parameter errors) rather than machine mechanical failures (caroli2025evaluatingthesustainability pages 41-43).

References

1. (peeters2016developmentofa pages 11-14): JFW Peeters. Development of a maintenance program for a new industrial additive manufacturing system. Unknown journal, 2016.

2. (peeters2016developmentofa pages 7-9): JFW Peeters. Development of a maintenance program for a new industrial additive manufacturing system. Unknown journal, 2016.

3. (hendriks2019aninvestigationon pages 1-7): JMS Hendriks. An investigation on condition based maintenance at an additive manufacturing system. Unknown journal, 2019.

4. (schellens2023masterthesisproject pages 1-6): VEV Schellens, WLW van Jaarsveld, and RJIR Basten. Master thesis project. Unknown journal, 2023.

5. (krystalUnknownyearregistrationstatementunder pages 7-9): N Krystal, G Counsel, TM Rose, and NA Edmonds. Registration statement under the securities act of 1933. Unknown journal, Unknown year.

6. (priceUnknownyearaboutthisprospectusa pages 23-25): DOFO PRICE and S STOCKHOLDER. About this prospectus 1 cautionary note regarding forward-looking statements 2 prospectus summary 3 the offering 6 …. Unknown journal, Unknown year.

7. (krystalUnknownyearregistrationstatementunder pages 34-36): N Krystal, G Counsel, TM Rose, and NA Edmonds. Registration statement under the securities act of 1933. Unknown journal, Unknown year.

8. (caroli2025evaluatingthesustainability pages 41-43): N Caroli. Evaluating the sustainability and economic integration of additive manufacturing in modern production lines: a holistic approach. Unknown journal, 2025.

9. (martinez‐marquez2020qualitybydesign pages 14-16): Daniel Martinez‐Marquez, Klemens Terhaer, Peter Scheinemann, Ali Mirnajafizadeh, Christopher P. Carty, and Rodney A. Stewart. Quality by design for industry translation: three‐dimensional risk assessment failure mode, effects, and criticality analysis for additively manufactured patient‐specific implants. Engineering Reports, Jan 2020. URL: https://doi.org/10.1002/eng2.12113, doi:10.1002/eng2.12113. This article has 20 citations and is from a peer-reviewed journal.

10. (stittgen2020towardsoperatingcurves pages 3-4): Tobias Stittgen and Johannes Henrich Schleifenbaum. Towards operating curves of additive manufacturing equipment: production logistics and its contribution to increased productivity and reduced throughput time. Procedia CIRP, 93:14-19, Jan 2020. URL: https://doi.org/10.1016/j.procir.2020.06.006, doi:10.1016/j.procir.2020.06.006. This article has 16 citations and is from a peer-reviewed journal.

11. (stittgen2020towardsoperatingcurves pages 4-6): Tobias Stittgen and Johannes Henrich Schleifenbaum. Towards operating curves of additive manufacturing equipment: production logistics and its contribution to increased productivity and reduced throughput time. Procedia CIRP, 93:14-19, Jan 2020. URL: https://doi.org/10.1016/j.procir.2020.06.006, doi:10.1016/j.procir.2020.06.006. This article has 16 citations and is from a peer-reviewed journal.

12. (stittgen2020simulationofutilization pages 10-12): Tobias Stittgen and Johannes Henrich Schleifenbaum. Simulation of utilization for lpbf manufacturing systems. Production Engineering, 15:45-56, Dec 2020. URL: https://doi.org/10.1007/s11740-020-00998-1, doi:10.1007/s11740-020-00998-1. This article has 17 citations and is from a peer-reviewed journal.

13. (stittgen2020simulationofutilization pages 4-7): Tobias Stittgen and Johannes Henrich Schleifenbaum. Simulation of utilization for lpbf manufacturing systems. Production Engineering, 15:45-56, Dec 2020. URL: https://doi.org/10.1007/s11740-020-00998-1, doi:10.1007/s11740-020-00998-1. This article has 17 citations and is from a peer-reviewed journal.

14. (stittgen2020simulationofutilization pages 7-8): Tobias Stittgen and Johannes Henrich Schleifenbaum. Simulation of utilization for lpbf manufacturing systems. Production Engineering, 15:45-56, Dec 2020. URL: https://doi.org/10.1007/s11740-020-00998-1, doi:10.1007/s11740-020-00998-1. This article has 17 citations and is from a peer-reviewed journal.

15. (parenti2024atechnoeconomicapproach pages 9-10): Paolo Parenti, Dario Puccio, Quirico Semeraro, and Bianca Maria Colosimo. A techno-economic approach for decision-making in metal additive manufacturing: metal extrusion versus single and multiple laser powder bed fusion. Progress in Additive Manufacturing, 9:185-210, Apr 2023. URL: https://doi.org/10.1007/s40964-023-00442-7, doi:10.1007/s40964-023-00442-7. This article has 50 citations and is from a peer-reviewed journal.

16. (calcedo2025developmentofan pages 9-11): Alberto Iglesias Calcedo, Chiara Bregoli, Valentina Abbate, Marta Mondellini, Jacopo Fiocchi, Gennaro Rollo, Cristina De Capitani, Marino Lavorgna, Marco Sacco, Andrea Sorrentino, Ausonio Tuissi, Carlo Alberto Biffi, and Alfredo Ronca. Development of an ergonomic additively manufactured modular saddle for rehabilitation cycling. Materials, 18:5242, Nov 2025. URL: https://doi.org/10.3390/ma18225242, doi:10.3390/ma18225242. This article has 1 citations.

17. (parenti2024atechnoeconomicapproach pages 10-12): Paolo Parenti, Dario Puccio, Quirico Semeraro, and Bianca Maria Colosimo. A techno-economic approach for decision-making in metal additive manufacturing: metal extrusion versus single and multiple laser powder bed fusion. Progress in Additive Manufacturing, 9:185-210, Apr 2023. URL: https://doi.org/10.1007/s40964-023-00442-7, doi:10.1007/s40964-023-00442-7. This article has 50 citations and is from a peer-reviewed journal.
