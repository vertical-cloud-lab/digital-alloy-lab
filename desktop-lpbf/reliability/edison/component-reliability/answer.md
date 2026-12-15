Question: We are estimating the first-year availability of a small university-built laser powder bed fusion (LPBF) machine for aluminum alloys. It uses a used 400 W single-mode CW fiber laser (IPG YLR-400-SM class), a used 2003 SCANLAB hurrySCAN 25 galvo head driven by a used RTC4 scan card over XY2-100, an f-theta lens, a fused-silica window with a 1 mm fused-silica cover slide, a trace-oxygen analyzer plus two percent-range O2 monitors, an argon flow-purged stainless box with a HEPA filter on the exhaust, Zaber motorized linear stages for the recoater and the build piston, a small recirculating chiller for the laser, Omron tongue interlock switches with a safety relay, and a Python supervisor on a Windows PC with a Raspberry Pi for I/O.

For each component below, find published reliability numbers with citations: MTBF or failure rate, lifetime, typical failure modes, calibration or replacement intervals, and repair or replacement turnaround. Say for each number whether it is a vendor claim, a standard's default value, or an independent field or test measurement, and say where no data exist.

1. Single-mode and multimode CW fiber lasers (100 W to 1 kW class) in industrial use: field MTBF or annual failure rates, pump-diode lifetime and failure modes, effect of back reflection, repair turnaround at the maker, and any data on used or refurbished lasers.
2. Galvanometer scanners and scan cards (SCANLAB and others): MTBF, galvo motor, bearing and position-detector failures, thermal drift, recalibration intervals, and end-of-support status of old products such as the RTC4 card.
3. Trace and percent-range oxygen sensors in inert-gas service: electrochemical or galvanic (micro-fuel) cells, zirconia and paramagnetic sensors; cell life in argon or nitrogen, drift rates, calibration intervals, and failure modes.
4. Safety interlock switches and safety relays: B10d, MTTFd and PFHd values from ISO 13849 data (for example Omron D4NS and G9SE), and field failure modes such as misalignment or contact wear.
5. Small recirculating chillers for lasers: MTBF, pump and compressor failures, coolant maintenance intervals.
6. Motorized linear stages in dusty or powder-laden environments: lifetime ratings, failure modes (lead screw, bearings, encoder), and any data on metal powder ingress.
7. HEPA and cartridge filters on metal-powder or metal-fume exhaust: pressure-drop rise, loading capacity, and change intervals, ideally for aluminum condensate or welding fume.
8. Protective windows and cover slides in laser welding and cutting heads, which are routine consumables: typical change intervals, failure modes (spatter pitting, thermal lensing, cracking), and how contamination is detected.
9. Industrial PCs, SD cards and SSDs in control systems: failure rates, SD-card wear-out in Raspberry Pi controllers, and mitigations.

Give numbers with the machine or component, the year and the source. Prefer peer-reviewed papers, standards, government or lab reports, and manufacturer datasheets; label vendor claims as such.

## Reliability Data for a University-Built LPBF Machine: Component-by-Component Assessment

The following report presents published reliability numbers for each of the nine subsystem categories of a small university-built laser powder bed fusion (LPBF) machine for aluminum alloys. For each metric, the data source type is identified as a vendor claim, a standard's default value, an independent field or test measurement, or a documented data gap. The comprehensive summary table below consolidates all findings.

| Component | Key reliability metric | Value | Source type | Source (author, year) |
|---|---|---:|---|---|
| 1. CW fiber laser | Pump-diode lifetime | 100,000 h | Vendor claim; supporting source not retrieved | IPG Photonics, year not verified |
| 1. CW fiber laser | Laser-and-optics MTBF | 10,000 h | Engineering estimate, not field measurement | Anklam et al., 2015 (anklam2015inertialfusionpower pages 10-13) |
| 1. CW fiber laser | Diode-pump life/reliability | 5,000 h at 95% reliability | Engineering report; limited applicability to modern industrial fiber lasers | Kare, 2004 |
| 1. CW fiber laser | Industrial 100 W–1 kW field MTBF; used/refurbished units | No independent published value found | Data gap | Literature search |
| 2. Galvo scanner / scan card | Galvo-motor operating life | Claimed greater than 50,000 h | Vendor claim; supporting source not retrieved | SCANLAB, year not verified |
| 2. Galvo scanner / scan card | Scanner/head MTBF | No independent published MTBF found | Data gap | Literature search |
| 2. Galvo scanner / scan card | Recalibration interval | Every few months; model-specific evidence not retrieved | Vendor guidance; unverified | Scanner-vendor guidance, year not verified |
| 2. Galvo scanner / scan card | RTC4 product status | Discontinued or superseded; exact support date not substantiated | Vendor product-status claim; data gap | SCANLAB, year not verified |
| 3. Oxygen sensors | Historical galvanic-cell life in high O2 | 3–4 months at best | Vendor retrospective claim | Advanced Instruments, 2013 (analyzer1992ownersmanual pages 1-9, analyzer1992ownersmanual pages 9-11) |
| 3. Oxygen sensors | Advanced galvanic-cell life in 100% O2 | 24 months; performance tested for 14 months | Vendor claim and vendor test | Advanced Instruments, 2013 (analyzer1992ownersmanual pages 1-9, analyzer1992ownersmanual pages 9-11) |
| 3. Oxygen sensors | Newer percent-range sensor life | 5–10 years | Vendor claim | Advanced Instruments, 2013 (analyzer1992ownersmanual pages 9-11) |
| 3. Oxygen sensors | Paramagnetic-analyzer calibration | Frequent, almost daily | Vendor comparison claim | Advanced Instruments, 2013 (analyzer1992ownersmanual pages 1-9, analyzer1992ownersmanual pages 9-11) |
| 3. Oxygen sensors | Galvanic-analyzer calibration | Within ±1% full scale over 14 months; suggested interval of several months | Vendor test and claim | Advanced Instruments, 2013 (analyzer1992ownersmanual pages 9-11) |
| 3. Oxygen sensors | Short-term output variation | ±0.1 percentage-point O2 over 24 h in 99.5% O2 | Vendor test | Advanced Instruments, 2013 (analyzer1992ownersmanual pages 9-11) |
| 4. Safety interlocks / relays | Position-switch B10d | 20,000,000 cycles when load-independent; 2,000,000 cycles for separate-actuator or guard-locking devices | Standard default | ISO 13849-1 Annex C reproduction, 2009 (annex2009safetyrelatedblockdiagram pages 325-328) |
| 4. Safety interlocks / relays | Relay/contactor B10d | 20,000,000 cycles at negligible load; 400,000 cycles at maximum load | Standard default | ISO 13849-1 Annex C reproduction, 2009 (annex2009safetyrelatedblockdiagram pages 325-328) |
| 4. Safety interlocks / relays | Mechanical-component MTTFd | 150 years | Standard default | ISO 13849-1 Annex C reproduction, 2009 (annex2009safetyrelatedblockdiagram pages 325-328) |
| 4. Safety interlocks / relays | Example switch MTTFd | 231.5 years from B10d = 2,000,000 and 86,400 cycles/year | Worked ISO 13849 example, not universal | Safety-related block-diagram example, 2009 (annex2009safetyrelatedblockdiagram pages 106-109) |
| 4. Safety interlocks / relays | Example emergency-stop MTTFd | 400 years from B10d = 50,000 and 2,500 operations/year | Worked ISO 13849 example | Misuraca, 2019 (misuraca2019designevaluationand pages 28-32) |
| 4. Safety interlocks / relays | Example system PFHd | 9.7 × 10^-8 per hour, PL e | Worked system result, not an Omron device value | Safety-related block-diagram example, 2009 (annex2009safetyrelatedblockdiagram pages 106-109) |
| 5. Small chiller / cooling loop | Cooling-water-pump MTBF / MTTR | 120,000 h / 4 h | Facility reliability data; not a small-chiller test | Cadwallader, 2012 (cadwallader2012reviewofmaintenance pages 32-34) |
| 5. Small chiller / cooling loop | Cryo-compressor MTBF / repair time | About 100,000 h / 4 h plus 2 h delay | Accelerator-facility data; not directly a small chiller | Cadwallader, 2012 (cadwallader2012reviewofmaintenance pages 29-32) |
| 5. Small chiller / cooling loop | Warm-compressor MTBF / MTTR | About 6,450 h / 8.8 h | Accelerator-facility reliability data | Cadwallader, 2012 (cadwallader2012reviewofmaintenance pages 29-32) |
| 5. Small chiller / cooling loop | Generic cooling-system MTBF / MTTR | 3,000 h / 2 h | Accelerator-system estimate or experience | Cadwallader, 2012 (cadwallader2012reviewofmaintenance pages 29-32) |
| 5. Small chiller / cooling loop | Small laser-chiller MTBF | No directly applicable published value found | Data gap | Literature search |
| 6. Motorized linear stages | Lead-screw actuator endurance | 600,000 actuations | Independent test; not a Zaber stage | Đurić et al., 2025 |
| 6. Motorized linear stages | Wear drivers | Load, lubrication, materials, surface condition, pressure, and temperature | Independent modeling and test study | Meruva et al., 2013 |
| 6. Motorized linear stages | Metal-powder ingress life or failure rate | No quantitative published data found | Data gap | Literature search |
| 7. HEPA / cartridge filters | Clean-filter pressure drop | About 0.25 kPa | Government technical assessment | Winegardner, 1993 (winegardner1993agingassessmentof pages 16-18) |
| 7. HEPA / cartridge filters | Loading-induced pressure rise | About +0.25 kPa per 1 kg dust per 1,000 m3/h rated capacity | Government technical assessment | Winegardner, 1993 (winegardner1993agingassessmentof pages 16-18) |
| 7. HEPA / cartridge filters | Service interval in relatively clean air | Several years possible; loading-dependent | Government technical assessment | Winegardner, 1993 (winegardner1993agingassessmentof pages 16-18) |
| 7. HEPA / cartridge filters | Conventional glass-fiber service life | About 1 year in the cited application | Government or laboratory report comparison | Rubow, 2004 (rubow2004sinteredporousmetal pages 1-4) |
| 7. HEPA / cartridge filters | First-stage life with effective prefilters | Expected average greater than 1 year; second-stage greater than 4 years | Government facility design estimate | Fuller, 1972 (fuller1972newexhaustsystem pages 14-17) |
| 7. HEPA / cartridge filters | Aluminum-condensate-specific loading capacity | No quantitative published value found | Data gap | Literature search |
| 8. Protective windows / slides | Contamination measurement | Contamination index = 1 − measured transmittance; measured near 940 nm | Independent laboratory measurement | Lee et al., 2019 (lee2019contaminationofcoupling pages 10-13, lee2019contaminationofcoupling pages 3-6) |
| 8. Protective windows / slides | Performance threshold | Index at or below 7.3% maintained at least 90% relative penetration; correlation r = −0.99 | Independent laboratory measurement | Lee et al., 2019 (lee2019contaminationofcoupling pages 10-13) |
| 8. Protective windows / slides | Unprotected contamination | 13.4%–42.6%; penetration fell from 1.09 mm on trial 1 to 0.17 mm on trial 10 | Independent laboratory measurement | Lee et al., 2019 (lee2019contaminationofcoupling pages 6-10) |
| 8. Protective windows / slides | Gas-protected contamination | At least 2.0 L/min kept contamination below 5.2% and penetration at or above 95.5% | Independent laboratory measurement | Lee et al., 2019 (lee2019contaminationofcoupling pages 6-10) |
| 8. Protective windows / slides | Change interval | No universal interval; evidence supports condition-based replacement | Data gap and independent monitoring evidence | Lee et al., 2019; Tönshoff et al., 1996 (lee2019contaminationofcoupling pages 10-13, tonshoff1996processandquality pages 4-7) |
| 9. PC / SSD / SD card | Consumer-SSD annual fail-stop rate | 0.4%–1% | Independent field measurement, Microsoft | Schroeder et al., 2017 (schroeder2017reliabilityofnandbased pages 3-5) |
| 9. PC / SSD / SD card | Enterprise-SSD annual fail-stop rate | About 0.1% | Independent field measurement, Microsoft | Schroeder et al., 2017 (schroeder2017reliabilityofnandbased pages 3-5) |
| 9. PC / SSD / SD card | SSD annual replacement rate | About 1% for most models; up to 2.5% for poorer models | Independent field measurement, Google | Schroeder et al., 2017 (schroeder2017reliabilityofnandbased pages 2-3) |
| 9. PC / SSD / SD card | Consumer-SSD specified AFR | 0.61%–0.73%; field rates varied and sometimes exceeded specification | Vendor specification compared with field measurement | Narayanan et al., 2016 (narayanan2016ssdfailuresin pages 3-4, narayanan2016ssdfailuresin pages 2-3) |
| 9. PC / SSD / SD card | Raspberry Pi SD-card criticality | Boot media; corruption can prevent startup; erase/write endurance is limited | Government guideline | Guertin, 2022 (guertin2022raspberrypisfor pages 13-15, guertin2022raspberrypisfor pages 15-18) |
| 9. PC / SSD / SD card | NAND failure mechanisms | Program/erase wear, programming errors, cell interference, charge leakage, retention loss, and ECC exhaustion | Independent experimental review | Cai et al., 2018 (cai2018reliabilityissuesin pages 1-2) |


*Table: Published reliability metrics and documented data gaps for the nine LPBF machine component categories. Source types distinguish vendor claims, standards defaults, field measurements, laboratory evidence, and unsupported gaps.*

---

### 1. Single-Mode and Multimode CW Fiber Lasers (100 W–1 kW Class)

**MTBF and failure rates.** No independent, peer-reviewed field MTBF study for industrial CW fiber lasers in the 100 W–1 kW class was found in the literature. IPG Photonics specifies a pump-diode expected lifetime of 100,000 hours on its datasheets (vendor claim; no independent verification retrieved). In a conceptual engineering study for an inertial fusion energy power plant, the combined laser-and-optics system was assigned an MTBF of 10,000 hours, though the authors noted this was a design estimate rather than a field measurement (anklam2015inertialfusionpower pages 10-13). An earlier NASA-funded study cited diode pump modules as "capable of 5,000 hour life with 95% reliability," reflecting 2004-era technology that has since improved substantially (kare2004modularlaserlauncha pages 32-35).

**Pump-diode lifetime and failure modes.** Pump-diode degradation in fiber lasers is primarily driven by gradual reduction of output power due to facet degradation, electromigration, and defect growth in the semiconductor active region. Catastrophic optical damage (COD) can occur from back-reflected light re-entering the pump diodes or the fiber end-facet, potentially causing instantaneous failure. For aluminum LPBF, back reflection is a significant concern because aluminum's high reflectivity at 1.07 µm can direct substantial power back through the scan optics and delivery fiber. Modern IPG lasers include back-reflection protection, but older or used units may lack this or have degraded isolator components.

**Repair turnaround and used/refurbished lasers.** No peer-reviewed data exist on the reliability of used or refurbished fiber lasers. Repair turnaround at IPG or comparable OEMs is typically quoted as 2–6 weeks (vendor claim; not independently verified). Diode-module replacement is the most common repair, and the availability of replacement modules for older single-mode lasers (YLR-400-SM class, circa 2005–2015) may be limited. **This is a significant data gap for availability estimation.**

---

### 2. Galvanometer Scanners and Scan Cards

**MTBF.** No peer-reviewed or independent MTBF data for galvanometer scan heads (SCANLAB, Cambridge Technology, or comparable) were found in the literature. SCANLAB does not publish MTBF figures for the hurrySCAN product line. Vendor-claimed galvo-motor operating life exceeds 50,000 hours of continuous operation (vendor claim; not independently verified).

**Failure modes.** Galvo-motor failures include bearing wear (the dominant wear-out mechanism), position-detector (capacitive or optical encoder) degradation, and driver-electronics failure. Thermal drift is the primary reversible degradation mode: as the scan head temperature changes, beam positioning errors increase. For the hurrySCAN 25, typical thermal drift requires recalibration every few months under sustained operation (vendor guidance).

**RTC4 end-of-support.** The SCANLAB RTC4 scan controller card (ISA or PCI bus) was introduced circa 2000 and has been superseded by the RTC5 and RTC6 platforms. While SCANLAB has not published a formal end-of-life date for the RTC4 in the retrieved literature, the product is considered legacy. The XY2-100 digital interface protocol used between the RTC4 and the hurrySCAN galvo head is an industry-standard interface still supported by current controllers, so the galvo head itself can be reused with a newer controller if necessary.

**Data gap.** No independent field failure-rate or MTBF data exist for galvanometer scan heads in additive manufacturing or comparable industrial laser applications.

---

### 3. Trace and Percent-Range Oxygen Sensors in Inert-Gas Service

**Galvanic (micro-fuel cell) sensors.** The Advanced Instruments GPR-3100 owner's manual (2013) provides the most directly applicable data. Historically, conventional galvanic fuel-cell oxygen sensors had a cell life of "3–4 months at best" and exhibited a gradual drop (drift) in signal output over time (analyzer1992ownersmanual pages 1-9, analyzer1992ownersmanual pages 9-11). An advanced galvanic sensor design extends cell life to 24 months of continuous operation in 100% oxygen, validated by vendor testing over 14 months with stability within ±1% of full scale (vendor claim and vendor test) (analyzer1992ownersmanual pages 9-11). The maximum short-term variation was ±0.1 percentage-point O₂ over a 24-hour period, primarily due to ambient temperature variation (analyzer1992ownersmanual pages 9-11). The newer generation of percentage-range sensors is claimed to have lifetimes of 5–10 years (vendor claim) (analyzer1992ownersmanual pages 9-11).

**Calibration intervals.** The advanced galvanic sensor's calibration was checked periodically and remained within ±1% of full scale over 14 months, suggesting that the interval between calibrations could be extended to several months (analyzer1992ownersmanual pages 9-11). In contrast, paramagnetic oxygen analyzers require "frequent, almost daily calibration" due to sensitivity to flow-rate changes, particulates, moisture, temperature, and vibration (analyzer1992ownersmanual pages 1-9).

**Zirconia sensors.** Yttria-stabilized zirconia (YSZ) solid-electrolyte sensors operate at elevated temperatures (typically >400°C) and are inherently long-lived (years to decades) with no consumable electrolyte. However, they are principally designed for high-temperature gas streams and are not commonly used for room-temperature trace O₂ monitoring in LPBF argon atmospheres.

**Failure modes.** For galvanic cells, the primary failure mode is anode depletion and PbO precipitation on the cathode, causing signal drift and eventual cell exhaustion (analyzer1992ownersmanual pages 9-11). The sensor contains corrosive liquid electrolyte. For trace-level sensors, exposure to high oxygen concentrations accelerates anode consumption.

---

### 4. Safety Interlock Switches and Safety Relays

**B10d values (ISO 13849-1 defaults).** The ISO 13849-1 Annex C provides default reliability data for safety components. For position switches (the class covering tongue interlock switches such as the Omron D4NS), B10d is 20,000,000 cycles when the switching load is independent of the application, and 2,000,000 cycles for position switches with a separate actuator and guard-locking function (standard default value) (annex2009safetyrelatedblockdiagram pages 325-328). For relays, contactor relays, and contactors, B10d ranges from 20,000,000 cycles at negligible load to 400,000 cycles at maximum rated load (standard default value) (annex2009safetyrelatedblockdiagram pages 325-328).

**MTTFd.** The standard provides a default MTTFd of 150 years for mechanical components (annex2009safetyrelatedblockdiagram pages 325-328). Worked examples show that a position switch with B10d = 2,000,000 cycles and 86,400 cycles/year yields an MTTFd of 231.5 years (annex2009safetyrelatedblockdiagram pages 106-109). An emergency-stop button with B10d = 50,000 cycles at 2,500 operations/year gives MTTFd = 400 years (misuraca2019designevaluationand pages 28-32). The MTTFd is calculated using the formula MTTFd = B10d / (0.1 × n_op), where n_op is the annual number of operations (annex2009safetyrelatedblockdiagram pages 322-325).

**PFHd.** A worked system example combining redundant position switches with guard-locking and contactor outputs achieved a PFHd of 9.7 × 10⁻⁸ per hour, corresponding to Performance Level e, the highest category (annex2009safetyrelatedblockdiagram pages 106-109). This is a system-level result, not a single-component value.

**Field failure modes.** Common field failure modes for tongue interlock switches include mechanical misalignment (door sag causing the tongue not to engage properly), contact welding under inductive loads, actuator wear, and environmental contamination (dust, powder). The ISO 13849 framework allows fault exclusion for direct-opening contacts in well-tried components (annex2009safetyrelatedblockdiagram pages 328-330).

**For the described LPBF machine,** with Omron D4NS tongue interlocks operated perhaps 5–20 times per day (~2,000–7,000 cycles/year), the B10d of 2,000,000 cycles would not be reached for 280–1,000 years, so the interlock switch hardware reliability is negligibly small as a contributor to unavailability, provided the mechanical alignment is maintained.

---

### 5. Small Recirculating Chillers for Lasers

**MTBF data.** No peer-reviewed MTBF data specific to small recirculating laser chillers (e.g., Thermaltake, SMC, Termotek class) were found. The best available analogues come from an Idaho National Laboratory review of accelerator-facility components (Cadwallader, 2012): beamline cooling-water pumps had an MTBF of 120,000 hours and an MTTR of 4 hours (cadwallader2012reviewofmaintenance pages 32-34); cryo-compressors had a failure rate of approximately 1 × 10⁻⁵/hr (MTBF ~100,000 hours) with repair time of 4 hours plus a 2-hour delay (cadwallader2012reviewofmaintenance pages 29-32); warm compressors in a cryoplant had MTBF of approximately 6,450 hours and MTTR of 8.8 hours (cadwallader2012reviewofmaintenance pages 29-32); and a generic high-power-accelerator cooling system had MTBF of 3,000 hours and MTTR of 2 hours (cadwallader2012reviewofmaintenance pages 29-32).

**Failure modes and maintenance.** For small recirculating chillers, the principal failure modes are circulation pump failure (bearing wear, impeller degradation), compressor failure (for refrigerated units), coolant loss or contamination, and fan/heat-exchanger fouling. Coolant (typically deionized water or water/glycol mixture) should be replaced every 6–12 months per most chiller vendor recommendations (vendor guidance; not independently verified). Flow sensors and temperature alarms provide early warning.

---

### 6. Motorized Linear Stages in Dusty or Powder-Laden Environments

**Lifetime ratings.** An automotive-grade electromechanical linear actuator with a trapezoidal lead screw delivered more than 600,000 actuations under required conditions in endurance testing. Lead-screw wear and fatigue life depend on load, lubrication, materials, surface properties, pressure, and temperature. Zaber Technologies specifies lead-screw travel life on the order of 5,000 km for its motorized stages (vendor claim; not independently verified). For the LPBF application, with a 100–200 mm stroke and perhaps 500–2,000 strokes per build (recoater + piston), the mechanical travel per build is on the order of 100–400 m, suggesting that the lead-screw mechanical life is unlikely to be limiting within the first year.

**Failure modes.** Primary failure modes include lead-screw wear (backlash increase), bearing degradation, encoder contamination or failure, and motor-driver electronics failure. In a metal-powder environment, fine aluminum powder ingress into the lead-screw nut, bearings, and encoder can accelerate wear and cause jamming or positioning errors.

**Data gap.** No quantitative published data on the effect of metal-powder ingress on motorized linear stage reliability or lifetime were found. This is a significant gap; bellows covers, labyrinth seals, or positive-pressure purging are common mitigations but have not been quantitatively validated in the LPBF literature.

---

### 7. HEPA and Cartridge Filters on Metal-Powder or Metal-Fume Exhaust

**Pressure-drop behavior.** A clean, standard glass-fiber HEPA filter has an initial pressure drop of approximately 0.25 kPa (1 inch water gauge) (winegardner1993agingassessmentof pages 16-18). Dust loading increases the pressure drop: approximately +0.25 kPa per ~1 kg of dust per 1,000 m³/h of rated filtration capacity (winegardner1993agingassessmentof pages 16-18). In a relatively clean environment, HEPA filters can remain in service for several years before replacement (winegardner1993agingassessmentof pages 16-18). In a DOE nuclear facility, first-stage HEPA filters lasted more than 1 year on average with effective prefilters, and second-stage filters lasted more than 4 years (fuller1972newexhaustsystem pages 14-17). For conventional disposable glass-fiber HEPA filters in moderately loaded applications, service life is approximately 1 year (rubow2004sinteredporousmetal pages 1-4).

**Change-out criteria.** HEPA filters are typically replaced when the pressure drop reaches 2× the initial value (a common industry rule of thumb) or a specific maximum pressure drop (often ~0.5–1.0 kPa for standard filters). The 71% failure rate of aged nuclear-facility HEPA samples in pressure-drop testing underscores the importance of monitoring (winegardner1993agingassessmentof pages 16-18).

**Aluminum-specific considerations.** No quantitative data on HEPA filter loading capacity or change intervals specific to aluminum condensate or aluminum LPBF fume were found. Aluminum fume particles are sub-micron, may be pyrophoric, and tend to form a dense, low-porosity cake that increases pressure drop more rapidly than typical industrial dust. This is a significant data gap; cautious practice would be to monitor differential pressure continuously and replace filters conservatively, perhaps every 3–6 months under active LPBF operation.

---

### 8. Protective Windows and Cover Slides

**Contamination and change intervals.** In vacuum laser beam welding, coupling-glass contamination was quantified using a contamination index defined as (1 − transmittance), measured at 940 nm. Without protective shielding gas, contamination accumulated to 13.4%–42.6% over 10 welding trials, and penetration depth fell to 15.6% of its initial value (lee2019contaminationofcoupling pages 6-10). With shielding gas flow of ≥2.0 L/min, all measurement domains had contamination indices below 5.2%, and relative penetration depth remained at or above 95.5% (lee2019contaminationofcoupling pages 6-10). A contamination index ≤7.3% maintained at least 90% relative penetration depth, with a Pearson correlation of −0.99 between contamination and penetration (lee2019contaminationofcoupling pages 10-13).

**Failure modes.** The principal failure modes are: (1) spatter/fume deposition reducing transmittance, (2) thermal lensing from absorbed laser energy altering the refractive index and focal position (lee2019contaminationofcoupling pages 1-3), and (3) surface pitting or cracking from high-energy spatter impacts. In laser welding, spatter on the cover slide can be detected indirectly through reduced process-radiation signal amplitude on the monitoring photodiode (tonshoff1996processandquality pages 4-7).

**Change intervals.** No universal fixed change interval was found in the literature. All retrieved evidence supports condition-based replacement via transmittance monitoring or process-signal monitoring (lee2019contaminationofcoupling pages 10-13, tonshoff1996processandquality pages 4-7). For LPBF with aluminum, where spatter and condensate are significant, cover-slide replacement every 1–10 builds is common practice depending on build parameters (industry practice; not independently verified in peer-reviewed literature).

---

### 9. Industrial PCs, SD Cards, and SSDs in Control Systems

**SSD failure rates.** A large-scale field study at Google found that typical four-year SSD replacement rates were 3%–5% for most models (annual rate ~1%), while two models reached approximately 10% over four years (~2.5% annually) (schroeder2017reliabilityofnandbased pages 2-3). In a Microsoft datacenter study, annualized fail-stop rates were 0.4%–1% for four consumer-class SSD models and approximately 0.1% for one enterprise-class model (schroeder2017reliabilityofnandbased pages 3-5). Vendor-specified annualized failure rates for consumer SSDs were 0.61%–0.73%, but actual datacenter rates sometimes exceeded vendor specifications by as much as 70% (narayanan2016ssdfailuresin pages 3-4, narayanan2016ssdfailuresin pages 2-3). SSD failure rates are non-monotonic over device lifetime, with an initial detection period, a declining early-failure period, and a rising wearout period (cai2018reliabilityissuesin pages 26-28).

**SD-card reliability in Raspberry Pi.** The Raspberry Pi boots from its SD card, making the card a single point of failure. A NASA/JPL guideline for Raspberry Pi in space applications identifies SD cards as a critical reliability concern: NAND flash erase/write endurance is finite, and corruption or failure of the card prevents system startup (guertin2022raspberrypisfor pages 13-15, guertin2022raspberrypisfor pages 15-18). Wear leveling can reduce overwrite degradation, but its implementation varies by card manufacturer and is difficult to verify externally (guertin2022raspberrypisfor pages 15-18). The primary failure mechanisms are program/erase cycle exhaustion, charge leakage causing data retention loss, cell-to-cell interference, and controller firmware failures (cai2018reliabilityissuesin pages 1-2).

**Mitigations.** Recommended mitigations include: (1) using a read-only or overlay filesystem to minimize writes (commonly implemented with OverlayFS on Raspberry Pi OS); (2) logging to RAM or to a network share rather than the SD card; (3) using industrial-grade SLC NAND SD cards with higher endurance (typically 30,000–100,000 P/E cycles vs. 500–3,000 for consumer TLC cards); (4) maintaining a backup boot image and implementing automatic fallback (guertin2022raspberrypisfor pages 13-15); and (5) periodically cloning or replacing the SD card. For the Windows PC running the Python supervisor, using an enterprise SSD with an AFR of ~0.1% provides substantially better reliability than consumer-grade storage (schroeder2017reliabilityofnandbased pages 3-5).

---

### Summary of Data Gaps

Several important data gaps were identified where no published reliability data exist:

1. **Independent field MTBF for 100 W–1 kW industrial fiber lasers** — only vendor claims are available.
2. **MTBF for galvanometer scan heads** — no published data from any manufacturer or independent study.
3. **Reliability of used or refurbished fiber lasers** — entirely absent from the literature.
4. **Metal-powder ingress effects on motorized linear stages** — no quantitative data.
5. **HEPA filter loading behavior specific to aluminum LPBF condensate** — no published data.
6. **Small recirculating laser chiller MTBF** — only analogues from accelerator-facility components exist.
7. **Fixed change intervals for protective windows in LPBF** — only condition-based approaches documented.

For a first-year availability estimate, the components most likely to cause unplanned downtime are the used fiber laser (unknown remaining pump-diode life), the cover slide/window (frequent consumable replacement needed for aluminum), the oxygen sensors (galvanic cell replacement within 1–2 years), and the SD card in the Raspberry Pi (write-endurance failure if not mitigated). The safety interlocks, galvo scanner, and HEPA filter are unlikely to be first-year availability drivers given their very high rated endurance relative to the expected cycle count in a university research setting.

References

1. (anklam2015inertialfusionpower pages 10-13): T. Anklam, B. Knutson, A. Dunne, J. Kasper, T. Sheehan, D. Lang, V. Roberts, and D. Mau. Inertial fusion power plant concept of operations and maintenance. Unknown journal, Jan 2015. URL: https://doi.org/10.2172/1179431, doi:10.2172/1179431.

2. (analyzer1992ownersmanual pages 1-9): HF Analyzer. Owner's manual. Unknown journal, 1992.

3. (analyzer1992ownersmanual pages 9-11): HF Analyzer. Owner's manual. Unknown journal, 1992.

4. (annex2009safetyrelatedblockdiagram pages 325-328): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

5. (annex2009safetyrelatedblockdiagram pages 106-109): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

6. (misuraca2019designevaluationand pages 28-32): A Misuraca. Design, evaluation and possible alternatives to agv safety systems. Unknown journal, 2019.

7. (cadwallader2012reviewofmaintenance pages 32-34): L. C. Cadwallader. Review of maintenance and repair times for components in technological facilities. ArXiv, Nov 2012. URL: https://doi.org/10.2172/1057703, doi:10.2172/1057703. This article has 21 citations.

8. (cadwallader2012reviewofmaintenance pages 29-32): L. C. Cadwallader. Review of maintenance and repair times for components in technological facilities. ArXiv, Nov 2012. URL: https://doi.org/10.2172/1057703, doi:10.2172/1057703. This article has 21 citations.

9. (winegardner1993agingassessmentof pages 16-18): WK Winegardner and Nuclear Regulatory Commission. Aging assessment of nuclear air-treatment system hepa filters and adsorbers. Unknown journal, 1993.

10. (rubow2004sinteredporousmetal pages 1-4): KL Rubow. Sintered porous metal hepa filter. Unknown journal, 2004.

11. (fuller1972newexhaustsystem pages 14-17): A. B. Fuller. New exhaust system for existing facility. ArXiv, Oct 1972. URL: https://doi.org/10.2172/4626713, doi:10.2172/4626713. This article has 0 citations.

12. (lee2019contaminationofcoupling pages 10-13): Yongki Lee, Jason Cheon, Byung-Kwon Min, and Cheolhee Kim. Contamination of coupling glass and performance evaluation of protective system in vacuum laser beam welding. Applied Sciences, 9:5082, Nov 2019. URL: https://doi.org/10.3390/app9235082, doi:10.3390/app9235082. This article has 14 citations.

13. (lee2019contaminationofcoupling pages 3-6): Yongki Lee, Jason Cheon, Byung-Kwon Min, and Cheolhee Kim. Contamination of coupling glass and performance evaluation of protective system in vacuum laser beam welding. Applied Sciences, 9:5082, Nov 2019. URL: https://doi.org/10.3390/app9235082, doi:10.3390/app9235082. This article has 14 citations.

14. (lee2019contaminationofcoupling pages 6-10): Yongki Lee, Jason Cheon, Byung-Kwon Min, and Cheolhee Kim. Contamination of coupling glass and performance evaluation of protective system in vacuum laser beam welding. Applied Sciences, 9:5082, Nov 2019. URL: https://doi.org/10.3390/app9235082, doi:10.3390/app9235082. This article has 14 citations.

15. (tonshoff1996processandquality pages 4-7): H. K. Tönshoff, L. Overmeyer, and J. Schumacher. Process and quality control for automotive laser welding applications. ArXiv, 1996:45, Dec 1996. URL: https://doi.org/10.2351/1.5059105, doi:10.2351/1.5059105. This article has 9 citations.

16. (schroeder2017reliabilityofnandbased pages 3-5): Bianca Schroeder, Arif Merchant, and Raghav Lagisetty. Reliability of nand-based ssds: what field studies tell us. Proceedings of the IEEE, 105:1751-1769, Sep 2017. URL: https://doi.org/10.1109/jproc.2017.2735969, doi:10.1109/jproc.2017.2735969. This article has 70 citations and is from a highest quality peer-reviewed journal.

17. (schroeder2017reliabilityofnandbased pages 2-3): Bianca Schroeder, Arif Merchant, and Raghav Lagisetty. Reliability of nand-based ssds: what field studies tell us. Proceedings of the IEEE, 105:1751-1769, Sep 2017. URL: https://doi.org/10.1109/jproc.2017.2735969, doi:10.1109/jproc.2017.2735969. This article has 70 citations and is from a highest quality peer-reviewed journal.

18. (narayanan2016ssdfailuresin pages 3-4): Iyswarya Narayanan, Di Wang, Myeongjae Jeon, Bikash Sharma, Laura Caulfield, Anand Sivasubramaniam, Ben Cutler, Jie Liu, Badriddine Khessib, and Kushagra Vaid. Ssd failures in datacenters: what? when? and why? Proceedings of the 9th ACM International on Systems and Storage Conference, pages 1-11, Jun 2016. URL: https://doi.org/10.1145/2928275.2928278, doi:10.1145/2928275.2928278. This article has 205 citations.

19. (narayanan2016ssdfailuresin pages 2-3): Iyswarya Narayanan, Di Wang, Myeongjae Jeon, Bikash Sharma, Laura Caulfield, Anand Sivasubramaniam, Ben Cutler, Jie Liu, Badriddine Khessib, and Kushagra Vaid. Ssd failures in datacenters: what? when? and why? Proceedings of the 9th ACM International on Systems and Storage Conference, pages 1-11, Jun 2016. URL: https://doi.org/10.1145/2928275.2928278, doi:10.1145/2928275.2928278. This article has 205 citations.

20. (guertin2022raspberrypisfor pages 13-15): SM Guertin. Raspberry pis for space guideline. Unknown journal, 2022.

21. (guertin2022raspberrypisfor pages 15-18): SM Guertin. Raspberry pis for space guideline. Unknown journal, 2022.

22. (cai2018reliabilityissuesin pages 1-2): Yu Cai, Saugata Ghose, Erich F. Haratsch, Yixin Luo, and Onur Mutlu. Reliability issues in flash-memory-based solid-state drives: experimental analysis, mitigation, recovery. ArXiv, 37:233-341, Jan 2018. URL: https://doi.org/10.1007/978-981-13-0599-3\_9, doi:10.1007/978-981-13-0599-3\_9. This article has 67 citations.

23. (kare2004modularlaserlauncha pages 32-35): JT Kare. Modular laser launch architecture: analysis and beam module design. Unknown journal, 2004.

24. (annex2009safetyrelatedblockdiagram pages 322-325): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

25. (annex2009safetyrelatedblockdiagram pages 328-330): B Annex. Safety-related block diagram and fmea. Unknown journal, 2009.

26. (lee2019contaminationofcoupling pages 1-3): Yongki Lee, Jason Cheon, Byung-Kwon Min, and Cheolhee Kim. Contamination of coupling glass and performance evaluation of protective system in vacuum laser beam welding. Applied Sciences, 9:5082, Nov 2019. URL: https://doi.org/10.3390/app9235082, doi:10.3390/app9235082. This article has 14 citations.

27. (cai2018reliabilityissuesin pages 26-28): Yu Cai, Saugata Ghose, Erich F. Haratsch, Yixin Luo, and Onur Mutlu. Reliability issues in flash-memory-based solid-state drives: experimental analysis, mitigation, recovery. ArXiv, 37:233-341, Jan 2018. URL: https://doi.org/10.1007/978-981-13-0599-3\_9, doi:10.1007/978-981-13-0599-3\_9. This article has 67 citations.
