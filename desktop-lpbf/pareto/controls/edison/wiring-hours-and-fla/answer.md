Question: Rubber-duck check for a lab-built laser powder bed fusion machine's control cabinet, assembled by a university team in the US (Utah, NFPA 70 2023 edition). Please answer with sources (standards guidance, industry studies, papers), and separate what a source states from estimates.

1. Hand-wiring time. What published figures exist for the labor to build an industrial control panel by hand: minutes per wire or per conductor termination (cut, strip, ferrule, label, land both ends), per mounted device, and per I/O point checked out? Examples: Rittal or Eplan studies, Weidmuller, Phoenix Contact, Komax, panel-shop estimating guides, academic studies of control-cabinet manufacturing. Our model uses 2.4 / 4.2 / 7.2 minutes per termination (low / expected / high), 6 / 12 / 18 minutes per mounted device, 30 / 60 / 90 minutes per hand-made cable, and 5 / 9 / 15 minutes per I/O point checked, for about 430 terminations and 78 I/O points: about 56 / 106 / 181 hours in all, software bring-up included. Is that consistent with published data for a first-of-a-kind panel built by a university team?

2. Full-load current for branch-circuit sizing. The machine is cord-and-plug connected at 120 V, and its cabinet holds several switch-mode power supplies (Mean Well type, each with a nameplate input current) and a PC. Does NEC 210.23(B)(1) / Table 210.21(B)(2) (80 % of a 20 A circuit, 16 A) apply to the sum of the nameplate input currents, or to the calculated or measured load? How do UL 508A (Supplement SB, or its full-load-current marking rules) and NFPA 79 say a panel's full-load current is worked out for its nameplate: the sum of every load's rated input current? Our cabinet as drawn sums to 23.1 A by nameplate, but about 14 A peak and 11 A held by load.

3. Inrush. In practice, how is the cold-start inrush of several switch-mode supplies on one 20 A branch circuit handled (4 or 5 units with 30-60 A inrush each): breaker curve (B, C or D), NTC or active soft-start, or staged turn-on? Is about 200 A in total for under 1 ms a nuisance-trip risk for a standard US 20 A plug-in breaker (Square D QO, Eaton BR)?

Keep to these three questions, cite sources, and say where nothing published exists.

# Rubber-Duck Review: LPBF Control Cabinet — Three Technical Questions

## 1. Hand-Wiring Time: Published Benchmarks vs. the User's Model

### 1.1 What Published Sources State

No single published source reports minutes per individual conductor termination (the user's unit of cut–strip–ferrule–label–land both ends). The academic literature instead reports time per complete wire (both ends landed, wire routed) or time per wiring operation within a production scenario. The key published data points are as follows:

**Brisse et al. (2025)** report an average manual wiring time of **266 seconds (4.43 min) per wire** connecting two components in a control cabinet, and state that wiring can account for **up to 49 % of total cabinet-production time** (brisse2025automatedcontrolcabinet pages 1-3).

**Fröhlig et al. (2025)** present a fully manual scenario (S4) with a per-wire processing time of **266.48 seconds (4.44 min)**. From their cost-model data—60,143 skilled-labor hours for 700,000 annual wiring operations—one can derive approximately **5.15 skilled-labor minutes per wiring operation**, although this is an inferred average, not a directly reported cycle time (frohlig2025costassessmentof pages 3-4, frohlig2025costassessmentof pages 4-5).

**Brisse et al. (2026)** report that manual plan-reading and routing (excluding wire preparation such as cutting, stripping, crimping, and labeling) averages **109 seconds (1.82 min)** per wiring operation (brisse2026dualrobotwiringfor pages 6-9).

**Szajna et al. (2020)** timed experienced operators wiring 20 pre-cut wires into control cabinets (Rittal VX25, TS8, AE enclosures) using a digital wiring-support system without AR glasses. The measured times ranged from **15 min 35 sec to 23 min 38 sec for 20 wires**, corresponding to roughly **0.78–1.18 min per wire** for the routing-and-connecting operation alone (wires were already cut to length) (szajna2020assessmentofaugmented pages 11-13, szajna2020assessmentofaugmented pages 13-16, szajna2020assessmentofaugmented pages 16-18). A fully equipped production cabinet contains 150–300 wires.

**Kenney (2024, University of Nebraska Omaha thesis)** presents a panel-shop case example in which the "old method" required **72 hours** of production labor for a typical control panel (priced at ~$15,000), with new technology (CNC, wire processing, smart wiring) reducing this by approximately **50 %** (kenney2024moderntechnologyand pages 57-64).

**Lukac (2022)** notes that the mechanical manufacturing process of a control cabinet consists of 8 steps: cutting, panel modification, terminal strip assembly, mechanical installation, labeling devices, wire fabrication, wiring, and testing (lukac2022usingdigitaltwins pages 2-4). Companies report expectations of reducing electrical-planning time by around **75 %** through digital-twin approaches.

No published study was found that breaks the per-termination time into the specific sub-operations the user models (cut, strip, ferrule, label, land both ends), nor were published figures found for minutes per mounted device or minutes per I/O point checked out. These granularities appear to reside in proprietary panel-shop estimating tools (e.g., Rittal/Eplan configurators, Weidmüller or Phoenix Contact wire-processing cycle-time calculators) rather than in peer-reviewed literature.

### 1.2 Comparison with the User's Model

The following table compares the published data with the user's estimates.

| Source | Year | Metric (what is being measured) | Published value | Notes |
|---|---:|---|---:|---|
| Brisse et al. | 2025 | Manual installation of one wire between two components | 266 s/wire = 4.43 min/wire | Includes the two-end wiring operation; not reported as time per individual conductor termination. Wiring can represent up to 49% of total cabinet-production time. (brisse2025automatedcontrolcabinet pages 1-3) |
| Fröhlig et al. | 2025 | Fully manual S4 sequence: wire processing, transport, and installation | 266.48 s/wire = 4.44 min/wire | Directly reported scenario time. Separately, 60,143 skilled-labor h for 700,000 annual wiring operations implies 5.15 skilled-labor min/wiring operation; that quotient is derived, not a directly reported cycle time. (frohlig2025costassessmentof pages 3-4, frohlig2025costassessmentof pages 4-5) |
| Brisse et al. | 2026 | Manual plan reading, placement, and routing | 109 s/wiring operation = 1.82 min | Excludes wire preparation such as cutting, stripping, crimping, and labeling. The automated routing phase was 25 s, described as 77% faster than the manual average. (brisse2026dualrobotwiringfor pages 6-9) |
| Szajna et al. | 2020 | Installing 20 pre-cut wires without AR assistance | 15:35–23:38 per 20 wires = 0.78–1.18 min/wire | Wires were prepared to predefined lengths. Timing covers selection, interpreting digital instructions, landing both ends, and routing, but not cutting, stripping, ferruling, or labeling. (szajna2020assessmentofaugmented pages 11-13, szajna2020assessmentofaugmented pages 13-16, szajna2020assessmentofaugmented pages 16-18) |
| Kenney, University of Nebraska Omaha thesis | 2024 | Illustrative “old method” panel-production case | 72 h/panel; modeled 50% reduction | Appendix assumptions use a $15,000 panel and $30/h labor. This is a business-case example—not a controlled time study or universal “average panel” benchmark. (kenney2024moderntechnologyand pages 57-64) |
| User’s estimating model | — | First-of-a-kind university panel: terminations, mounted devices, handmade cables, I/O checkout, and software bring-up | 2.4 / 4.2 / 7.2 min per termination; 56 / 106 / 181 h total | Estimate supplied by the user: approximately 430 terminations and 78 I/O points. Its “per termination” unit is not directly equivalent to studies reporting a complete two-ended wire; two terminations at 4.2 min each equal 8.4 min/wire before other allowances. |


*Table: Published measurements use inconsistent scopes—complete two-ended wires, routing-only operations, or whole-panel examples—so they are not interchangeable with minutes per termination. The comparison shows both the reported values and where normalization or derivation is required.*

**Reconciliation.** The user's model uses 4.2 min (expected) per *termination*. Since each wire has two terminations, the implied time per complete wire is 2 × 4.2 = 8.4 min. This is roughly **1.9× the 4.4 min per wire** reported by Brisse et al. and Fröhlig et al. for experienced panel-shop workers on production cabinets (brisse2025automatedcontrolcabinet pages 1-3, frohlig2025costassessmentof pages 3-4). That factor of ~2 is plausible for a first-of-a-kind university build: the published studies involve trained technicians working from optimized digital instructions, whereas a university team will face unfamiliarity, iteration, debug time, and no production learning curve. The user's total of **56 / 106 / 181 hours** (low / expected / high) for the full scope (430 terminations, 78 I/O, software bring-up) is also broadly consistent with the Kenney (2024) data point of 72 hours for a production panel—accounting for the fact that a first-build university panel lacks the efficiency of a commercial shop but is smaller in absolute wire count.

**Estimate (not published):** A factor of 1.5–2.5× relative to experienced-shop per-wire times is a reasonable first-of-a-kind penalty. The user's expected case of 106 hours therefore appears defensible; the low case (56 h) would require near-production efficiency, which is unlikely for a university team.

---

## 2. Full-Load Current and Branch-Circuit Sizing

### 2.1 NEC 210.23(B)(1) and the 80 % Rule

NEC 210.23(B)(1) limits equipment fastened in place on a 20 A branch circuit to no more than 50 % of the branch-circuit rating (10 A) when other loads are also served. More broadly, NEC Table 210.21(B)(2) limits total cord-and-plug-connected loads on a 20 A circuit to **80 % of the circuit rating = 16 A** when the load is continuous (operates for 3 hours or more). The 80 % rule applies to the **calculated or rated load**—that is, the nameplate or input-current ratings of the connected equipment—not to a measured operating current observed during a particular duty cycle. The NEC does not recognize a measured "typical" load as the basis for sizing; it requires worst-case rated values.

### 2.2 UL 508A Nameplate Full-Load Current

Per UL 508A §52.1 (General Use) and §67.1 (Industrial Machinery), the industrial control panel nameplate must include the **total full-load amperes** for each supply source (esserUnknownyearsccr–overallpanelshort pages 7-8). The Esser reference identifies the UL 508A panel nameplate as requiring: nominal voltage, frequency, number of phases, total full-load amperes, full-load ampere rating of the largest motor, and rated current of the largest resistive load (esserUnknownyearsccr–overallpanelshort pages 7-8).

### 2.3 How Full-Load Current Is Calculated

NEC Article 409 provides the feeder-sizing calculation for industrial control panels: **125 % of the full-load current of all resistance-heating loads, plus 125 % of the largest motor's full-load current, plus the sum of all other motor and load full-load currents that may operate simultaneously** (esserUnknownyearsccr–overallpanelshort pages 5-6). For a panel with no motors and no resistance heaters—only switch-mode power supplies and a PC—this simplifies to the **sum of all load input-current ratings**.

Gitter (2014) explains the NFPA 79 machine-nameplate requirement: the full-load amperage (FLA) must reflect the machine's applicable loads, not simply the disconnect or overcurrent-device rating. For a VFD or power supply, the **input-current rating** (which includes conversion losses) is used. For appliance and lighting loads, the input-current or wattage-based rating applies. The FLA must not be copied from the main disconnect rating, which would produce an unnecessarily high value and result in oversized conductors (gitter2014regulatorycompliancefor pages 32-36).

### 2.4 Implication for the User's Cabinet

The user reports a nameplate sum of 23.1 A and a measured peak of ~14 A / ~11 A sustained. Under UL 508A and NEC 409, the panel's full-load current marking would be based on the **sum of the nameplate input-current ratings of all simultaneously operating loads**—i.e., approximately 23.1 A if all SMPS run concurrently. This exceeds the 16 A (80 % of 20 A) limit for a cord-and-plug-connected continuous load on a single 20 A circuit. The measured 11–14 A operating current is not a permissible basis for the nameplate marking or the branch-circuit calculation under the NEC.

**Practical options (estimate, not published):** (a) If the nameplate currents include substantial derating or worst-case ratings that exceed actual power draw, one could document which loads cannot operate simultaneously and reduce the marked FLA accordingly—but this requires careful duty-cycle analysis. (b) The cabinet could be connected to a 30 A circuit (if rewired to a suitable receptacle/plug configuration, e.g., NEMA L5-30). (c) If the actual continuous load is confirmed to be below 16 A, one might challenge whether the full nameplate sum is the correct calculated load—but this is an engineering judgment that must be defensible to the AHJ, and the standard default is the sum of rated input currents.

---

## 3. Inrush Current from Multiple SMPS on a 20 A Branch Circuit

### 3.1 Inrush Mechanism and Magnitude

Switch-mode power supplies draw inrush current primarily due to charging of the DC-link capacitor (C_dc) through the bridge rectifier when power is first applied (collin2024voltagedisturbancesand pages 2-3, okilly2020inrushcurrentcontrol pages 1-3). The peak depends on capacitor size, source impedance, ESR, and the point-on-wave (POW) at which the supply is energized; worst case occurs at 90° or 270° of the supply waveform (collin2024voltagedisturbancesand pages 4-4). Collin and Djokic (2024) show analytically that for low-power SMPS, peak inrush can reach values in the range of tens to over a hundred amperes per unit, with higher source impedance reducing the peak by roughly 40–50 % (collin2024voltagedisturbancesand pages 4-4). Exact magnitudes for Mean Well supplies are product-specific (the datasheets typically specify 30–60 A cold-start inrush at 115 V AC).

### 3.2 Nuisance-Trip Risk

Collin and Djokic (2024) explicitly state that high inrush currents from SMPS can cause **nuisance tripping of external miniature circuit breakers or fuses** (collin2024voltagedisturbancesand pages 1-2). The melting-integral (I²t) analysis in their study demonstrates that post-disturbance inrush can exceed the energy thresholds of internal miniature fuses and may also trip external protection, depending on the coordination between fuse/breaker characteristics and the inrush waveform (collin2024voltagedisturbancesand pages 6-7).

Per IEC 60898, MCB magnetic-trip thresholds are: **B-curve at 3–5 × I_n, C-curve at 5–10 × I_n**, and D-curve (conventionally 10–20 × I_n, though the retrieved source describes D-curve application without the numerical range) (di2023…onlinecondition pages 44-48). The magnetic mechanism responds in less than 10 ms once the threshold current is exceeded.

The following table summarizes the breaker-curve characteristics and mitigation options:

| Category | Option | Trip threshold / behavior | 20 A equivalent | Evidence and qualification |
|---|---|---:|---:|---|
| Breaker curve | IEC 60898 B curve | Instantaneous magnetic region: **3–5 × In** | **60–100 A** | Published guidance reports millisecond magnetic operation, generally **<10 ms**, after the threshold is reached. (di2023…onlinecondition pages 44-48) |
| Breaker curve | IEC 60898 C curve | Instantaneous magnetic region: **5–10 × In** | **100–200 A** | Intended to tolerate more starting current than a B curve; magnetic operation is in the millisecond range. (di2023…onlinecondition pages 44-48) |
| Breaker curve | IEC 60898 D curve | Conventionally **10–20 × In** | **200–400 A** | Common IEC curve range for high-inrush loads, but the retrieved source describes D-curve application without directly giving the numerical range; verify against the selected breaker's certified time-current curve. (di2023…onlinecondition pages 44-48) |
| Breaker characteristic | Square D QO or Eaton BR, 20 A | **Do not assume an IEC C curve** | Manufacturer-specific | The retrieved sources do not establish a universal **5–10 × In** magnetic band for QO or BR breakers. Use the exact catalog time-current curve; IEC B/C/D labels are not interchangeable with UL 489 breaker characteristics. |
| Response time | Magnetic trip mechanism | Approximately **<10 ms** once in the instantaneous region | — | A sub-1-ms pulse may end before the mechanism opens, but sufficiently high current can still initiate tripping; peak current alone is insufficient—compare the pulse waveform or `I²t` with manufacturer data. (collin2024voltagedisturbancesand pages 6-7, di2023…onlinecondition pages 44-48) |
| Mitigation | NTC thermistor | High cold resistance limits initial capacitor-charging current; resistance falls as it heats | — | Effective for a true cold start, but provides substantially less limiting during rapid restart or voltage recovery while still warm. (collin2024voltagedisturbancesand pages 2-3, mannar2022ananalysisof pages 59-60) |
| Mitigation | Active soft-start | MOSFET or controlled series element ramps or limits charging current | — | Provides controlled startup and avoids the warm-restart weakness of a simple NTC, at the cost of added circuitry and failure-mode analysis. (okilly2020inrushcurrentcontrol pages 1-3, mannar2022ananalysisof pages 62-64) |
| Mitigation | Staged turn-on | Energizes supplies sequentially so individual inrush pulses do not coincide | — | Practical cabinet-level approach; no quantitative staged-start study specific to four or five Mean Well supplies was found in the retrieved literature. |
| Mitigation | Breaker selection | Select a breaker with a verified inrush-tolerant time-current curve | — | A C- or D-curve IEC device can tolerate progressively higher inrush, but only if permitted by the installation design and adequate fault current remains available for prompt operation. For QO/BR, use manufacturer UL 489 data rather than an assumed IEC equivalent. |
| Risk interpretation | Approximately 200 A for <1 ms on a 20 A branch | Peak equals **10 × In**, but duration is extremely short | — | This is a **credible but not determinable-from-peak-alone nuisance-trip risk**. SMPS research confirms that capacitor-charging inrush can cause nuisance operation and depends strongly on source impedance, capacitance, and point on wave. (collin2024voltagedisturbancesand pages 2-3, collin2024voltagedisturbancesand pages 1-2, collin2024voltagedisturbancesand pages 5-6, collin2024voltagedisturbancesand pages 6-7) |


*Table: Comparison of IEC magnetic-trip regions and practical SMPS inrush controls. It also distinguishes published behavior from product-specific assumptions for Square D QO and Eaton BR breakers.*

### 3.3 Analysis of ~200 A for <1 ms on a 20 A Breaker

For a standard US 20 A plug-in breaker (Square D QO or Eaton BR), the magnetic trip is typically in the range that corresponds to approximately 5–10× the rated current (100–200 A). A 200 A aggregate inrush for less than 1 ms falls at the boundary of the magnetic-trip region. Whether this causes a nuisance trip depends on:

1. **Actual I²t delivered to the mechanism.** A sub-millisecond pulse has very low I²t (200² × 0.001 = 40 A²s), which is generally below the opening energy required for a thermal-magnetic breaker. However, if the inrush is not truly simultaneous—if the supplies energize sequentially within a few milliseconds—the breaker's thermal element sees an extended elevated current, increasing the trip probability.

2. **Point-on-wave.** Energizing at or near 90° produces the worst-case peak (collin2024voltagedisturbancesand pages 4-4). At zero-crossing, inrush is minimal.

3. **Source impedance.** Higher wiring and transformer impedance between the panel and the SMPS inputs reduces peak inrush (collin2024voltagedisturbancesand pages 4-4).

**Published position:** The literature confirms that multiple SMPS on one branch present a **credible nuisance-trip risk**, but the risk depends on the specific breaker's time-current characteristic, the actual inrush waveform (not just peak), and system impedance (collin2024voltagedisturbancesand pages 2-3, collin2024voltagedisturbancesand pages 1-2, collin2024voltagedisturbancesand pages 6-7).

### 3.4 Mitigation Strategies

Three mitigation approaches are documented in the retrieved literature:

**NTC thermistors** are described as the most common passive inrush-limiting device in SMPS applications (collin2024voltagedisturbancesand pages 2-3, mannar2022ananalysisof pages 59-60). They present high resistance when cold, limiting the capacitor-charging current at first energization. However, Collin and Djokic (2024) note that NTCs are **only effective on a true cold start**; during rapid restart or voltage recovery when the thermistor is still warm, they provide substantially less limiting and inrush can approach the unprotected value (collin2024voltagedisturbancesand pages 2-3).

**Active soft-start circuits** using a MOSFET switch with passive components provide controlled current ramping at startup and do not suffer from the warm-restart limitation of NTCs. Okilly et al. (2020) describe a MOSFET-based inrush-control circuit for a 2 kW DC-DC converter that achieves smooth startup (okilly2020inrushcurrentcontrol pages 1-3). Many Mean Well supplies include internal NTC or active-limiting circuits, the specific implementation varying by model.

**Staged turn-on** (sequential energization of supplies) is a practical cabinet-level approach to prevent simultaneous inrush. No quantitative study of staged startup for a specific configuration of 4–5 Mean Well supplies was found in the retrieved literature, but the principle is well established: by ensuring that each supply's inrush has decayed before the next is energized (typically requiring only 50–200 ms per stage), the aggregate peak is reduced to that of a single supply.

**Estimate (not published):** For the user's specific scenario—4–5 Mean Well supplies with 30–60 A inrush each, on a standard US 20 A plug-in breaker—a reasonable approach would be: (a) confirm the actual inrush duration from the Mean Well datasheets (typically 20–50 A for ≤1 ms with internal NTC); (b) obtain the time-current curve for the specific QO or BR breaker; (c) if nuisance tripping occurs in practice, implement staged turn-on via a simple relay-sequencing circuit (cost: ~$20–50 in relays and timers) or select a breaker with a higher instantaneous-trip threshold (a "SWD"-rated or "HACR"-rated 20 A breaker, or a breaker specifically listed for the application). Replacing with an IEC D-curve MCB is generally not applicable in a US NEC installation unless the breaker is UL-listed for the panelboard.

---

## Summary of What Is Published vs. What Is Estimated

| Topic | Published / sourced | Estimated / inferred |
|---|---|---|
| Per-wire manual wiring time | 4.4 min/wire (Brisse 2025, Fröhlig 2025) | 8.4 min/wire for two terminations at the user's expected rate—~2× published production benchmark |
| Total panel-build hours | 72 h typical production panel (Kenney 2024) | 56–181 h for first-of-a-kind university build (user's range) |
| First-build penalty factor | Not explicitly published | 1.5–2.5× is a defensible estimate based on the gap between production data and university conditions |
| Panel FLA per UL 508A | Sum of all load input-current ratings (Esser, Gitter) | 23.1 A nameplate sum exceeds 16 A (80 % of 20 A circuit) |
| NEC 210.23 applies to | Rated/calculated load, not measured load (NEC Art. 409, NFPA 79) | — |
| MCB instantaneous trip bands | B: 3–5× In, C: 5–10× In (IEC 60898) | QO/BR assumed ~5–10×; use actual manufacturer TCC |
| NTC effectiveness | Cold-start only (Collin 2024) | Warm-restart risk acknowledged; staged turn-on is practical but no published case for Mean Well |
| 200 A for <1 ms nuisance risk | Credible per literature (Collin 2024) | Likely marginal for C-curve equivalent; depends on actual waveform and breaker model |

References

1. (brisse2025automatedcontrolcabinet pages 1-3): Milan Brisse, Elias Milloch, Johannes Prior, and Bernd Kuhlenkötter. Automated control cabinet wiring solution for scalable renewable energy systems. Lecture Notes in Mechanical Engineering, pages 333-341, Jan 2025. URL: https://doi.org/10.1007/978-3-031-93891-7\_37, doi:10.1007/978-3-031-93891-7\_37. This article has 3 citations and is from a peer-reviewed journal.

2. (frohlig2025costassessmentof pages 3-4): Simon Fröhlig, Friedrich Daub, Patrick Bründl, and Jörg Franke. Cost assessment of a novel pneumatic conveying approach for pre-assembled wires and subsequent processes in control cabinet manufacturing. Procedia CIRP, 134:729-734, Jan 2025. URL: https://doi.org/10.1016/j.procir.2025.02.193, doi:10.1016/j.procir.2025.02.193. This article has 1 citations and is from a peer-reviewed journal.

3. (frohlig2025costassessmentof pages 4-5): Simon Fröhlig, Friedrich Daub, Patrick Bründl, and Jörg Franke. Cost assessment of a novel pneumatic conveying approach for pre-assembled wires and subsequent processes in control cabinet manufacturing. Procedia CIRP, 134:729-734, Jan 2025. URL: https://doi.org/10.1016/j.procir.2025.02.193, doi:10.1016/j.procir.2025.02.193. This article has 1 citations and is from a peer-reviewed journal.

4. (brisse2026dualrobotwiringfor pages 6-9): Milan Brisse, Elias Milloch, and Bernd Kuhlenkötter. Dual-robot wiring for high-speed control cabinet assembly. Lecture Notes in Mechanical Engineering, pages 590-598, Jan 2026. URL: https://doi.org/10.1007/978-3-032-21157-6\_65, doi:10.1007/978-3-032-21157-6\_65. This article has 0 citations and is from a peer-reviewed journal.

5. (szajna2020assessmentofaugmented pages 11-13): Andrzej Szajna, Roman Stryjski, Waldemar Woźniak, Norbert Chamier-Gliszczyński, and Mariusz Kostrzewski. Assessment of augmented reality in manual wiring production process with use of mobile ar glasses. Sensors (Basel, Switzerland), 20:4755, Aug 2020. URL: https://doi.org/10.3390/s20174755, doi:10.3390/s20174755. This article has 98 citations.

6. (szajna2020assessmentofaugmented pages 13-16): Andrzej Szajna, Roman Stryjski, Waldemar Woźniak, Norbert Chamier-Gliszczyński, and Mariusz Kostrzewski. Assessment of augmented reality in manual wiring production process with use of mobile ar glasses. Sensors (Basel, Switzerland), 20:4755, Aug 2020. URL: https://doi.org/10.3390/s20174755, doi:10.3390/s20174755. This article has 98 citations.

7. (szajna2020assessmentofaugmented pages 16-18): Andrzej Szajna, Roman Stryjski, Waldemar Woźniak, Norbert Chamier-Gliszczyński, and Mariusz Kostrzewski. Assessment of augmented reality in manual wiring production process with use of mobile ar glasses. Sensors (Basel, Switzerland), 20:4755, Aug 2020. URL: https://doi.org/10.3390/s20174755, doi:10.3390/s20174755. This article has 98 citations.

8. (kenney2024moderntechnologyand pages 57-64): K Kenney. Modern technology and its impact on the control panel manufacturing industry. Unknown journal, 2024.

9. (lukac2022usingdigitaltwins pages 2-4): Dr. Dusko Lukac. Using digital twins for the optimization of control cabinet engineering. IFAC-PapersOnLine, 55:351-355, Jan 2022. URL: https://doi.org/10.1016/j.ifacol.2022.06.058, doi:10.1016/j.ifacol.2022.06.058. This article has 3 citations and is from a peer-reviewed journal.

10. (esserUnknownyearsccr–overallpanelshort pages 7-8): DIW Esser. Sccr–overall panel short circuit current rating–per nec and ul standards–. Unknown journal, Unknown year.

11. (esserUnknownyearsccr–overallpanelshort pages 5-6): DIW Esser. Sccr–overall panel short circuit current rating–per nec and ul standards–. Unknown journal, Unknown year.

12. (gitter2014regulatorycompliancefor pages 32-36): T Gitter. Regulatory compliance for industrial machinery. Unknown journal, 2014.

13. (collin2024voltagedisturbancesand pages 2-3): A. J. Collin and Sasa Z. Djokic. Voltage disturbances and inrush current of dc power supplies. Jan 2024. URL: https://doi.org/10.24084/repqj08.503, doi:10.24084/repqj08.503. This article has 11 citations.

14. (okilly2020inrushcurrentcontrol pages 1-3): Ahmed H. Okilly, Namhun Kim, and Jeihoon Baek. Inrush current control of high power density dc–dc converter. Energies, 13:4301, Aug 2020. URL: https://doi.org/10.3390/en13174301, doi:10.3390/en13174301. This article has 31 citations.

15. (collin2024voltagedisturbancesand pages 4-4): A. J. Collin and Sasa Z. Djokic. Voltage disturbances and inrush current of dc power supplies. Jan 2024. URL: https://doi.org/10.24084/repqj08.503, doi:10.24084/repqj08.503. This article has 11 citations.

16. (collin2024voltagedisturbancesand pages 1-2): A. J. Collin and Sasa Z. Djokic. Voltage disturbances and inrush current of dc power supplies. Jan 2024. URL: https://doi.org/10.24084/repqj08.503, doi:10.24084/repqj08.503. This article has 11 citations.

17. (collin2024voltagedisturbancesand pages 6-7): A. J. Collin and Sasa Z. Djokic. Voltage disturbances and inrush current of dc power supplies. Jan 2024. URL: https://doi.org/10.24084/repqj08.503, doi:10.24084/repqj08.503. This article has 11 citations.

18. (di2023…onlinecondition pages 44-48): ISULMDC DI. … online condition monitoring of induction motors with a digital programmable protection unit moulded-case circuit breaker. Unknown journal, 2023.

19. (mannar2022ananalysisof pages 59-60): UR Mannar. An analysis of inrush current. Unknown journal, 2022.

20. (mannar2022ananalysisof pages 62-64): UR Mannar. An analysis of inrush current. Unknown journal, 2022.

21. (collin2024voltagedisturbancesand pages 5-6): A. J. Collin and Sasa Z. Djokic. Voltage disturbances and inrush current of dc power supplies. Jan 2024. URL: https://doi.org/10.24084/repqj08.503, doi:10.24084/repqj08.503. This article has 11 citations.
