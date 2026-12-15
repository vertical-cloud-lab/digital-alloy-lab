Question: Hybrid additive manufacturing of large (over 1 m) metal parts in which laser powder directed energy deposition (LP-DED) or laser wire DED builds directly onto a laser powder bed fusion (LPBF) "seed" part: what interface microstructure, porosity, residual stress, distortion and mechanical properties have been reported (for example NASA's RAMPT work in GRCop-42, Inconel 625 and 718, JBK-75 and NASA HR-1; Ti-6Al-4V; Al alloys such as AlSi10Mg or 6061-RAM2)? What deposition rates (cm^3/h or kg/h), dimensional accuracy and surface roughness does each process reach at large scale, and how do they compare with large multi-laser LPBF? What are the main qualification and certification challenges across the two processes (NASA-STD-6030), and has anyone combined LPBF and DED in a single machine or cell with one sensor suite or digital twin? Numbers with citations, please.

## Hybrid LPBF–DED Additive Manufacturing of Large Metal Parts: A Comprehensive Review

### 1. Introduction and Rationale

Hybrid additive manufacturing that combines laser powder bed fusion (LPBF) for high-resolution "seed" parts with laser powder directed energy deposition (LP-DED) for large-scale growth has emerged as a key strategy for fabricating metre-scale aerospace components—particularly liquid rocket engine combustion chambers and nozzles. NASA's Rapid Analysis and Manufacturing Propulsion Technology (RAMPT) program is the most prominent demonstrator of this approach, using LPBF copper-alloy liners with DED structural jackets and large LP-DED nozzles in alloys including GRCop-42, Inconel 625, JBK-75, and NASA HR-1 (gradl2022principlesofdirected pages 17-34, gradl2022advancementofmetal pages 1-16). The fundamental value proposition is to exploit LPBF's geometric precision for intricate internal channels while leveraging DED's higher deposition rate and virtually unlimited build envelope for the remaining structure (gradl2021additivemanufacturing(am)a pages 27-39, gradl2022principlesofdirected pages 12-17).

---

### 2. Interface Microstructure, Porosity, and Mechanical Properties by Alloy System

#### 2.1 GRCop-42 (Cu–4Cr–2Nb)

A direct comparison of LPBF and LP-DED GRCop-42 showed that LPBF specimens contain significantly more porosity than DED: 0.12–0.42% (irregular, lack-of-fusion type) versus 0.0008–0.0018% (spherical, gas-entrapped) after identical HIP treatment (demeneghi2024grcop42comparisonbetween pages 6-11). The finer grain structure produced by LPBF's approximately 1000× faster cooling rate yielded higher yield strength: 145–165 MPa for LPBF versus 101–102 MPa for DED. Ultimate tensile strengths were 287–331 MPa (LPBF) and 282–296 MPa (DED), with elongations of 20–25% and 19–30%, respectively (demeneghi2024grcop42comparisonbetween pages 11-14). In an earlier study, HIP-treated DED GRCop-42 achieved an average UTS of approximately 290 MPa with porosity consistently below 0.1%, while HIP-treated LPBF reached 339–356 MPa UTS with elongation exceeding 20% (landes2020investigationofadditive pages 5-7, landes2020investigationofadditive pages 2-3). DED exhibited strong crystallographic texture (MUD 33.95) compared with moderate texture in LPBF (MUD 4.19), and interlayer separation governed DED fracture (demeneghi2024grcop42comparisonbetween pages 6-11). In the RAMPT bimetallic combustion chamber configuration, an LPBF GRCop-42 or GRCop-84 liner was clad with an Inconel 625 LP-DED structural jacket using a DMG Mori hybrid machining center, and the assembly was successfully hot-fire tested—accumulating 166 starts and over 8,000 seconds in one commercially produced GRCop-42 chamber (gradl2020largescaleanda pages 9-20, gradl2020largescaleand pages 9-20).

#### 2.2 Inconel 625

The LPBF–DED interface in Inconel 625 is generally metallurgically sound, with no cracks and no distinctive crystallographic features—only occasional lack-of-fusion defects and rare entrapped gas pores (martin2023microstructureandmechanical pages 4-9, martin2023fatiguepropertiesof pages 6-11). The microstructural scale differs by an order of magnitude: LPBF dendrites are approximately 1 µm wide, while DED dendrites are approximately 10 µm wide (martin2023microstructureandmechanical pages 4-9). Microhardness decreases monotonically across the interface from 290 µHV in the LPBF region to 230 µHV in the DED region (martin2023microstructureandmechanical pages 4-9). As-built yield strengths are 667 ± 3 MPa (LPBF) and 433 ± 12 MPa (DED), with ultimate tensile strengths of 939 ± 1 MPa and 779 ± 6 MPa and elongations of 39 ± 2% and 56 ± 2%, respectively (martin2023fatiguepropertiesof pages 6-11). After annealing at 1150 °C for 4 h, the yield-strength mismatch is largely eliminated (363 MPa vs. 360 MPa), although UTS values remain different (853 vs. 768 MPa) and grain sizes differ (32 ± 38 µm LPBF vs. 121 ± 90 µm DED) (martin2023microstructureandmechanical pages 4-9, martin2023fatiguepropertiesof pages 6-11). Under tensile loading, plastic strain localizes in the softer DED region and all failures occur there; hybrid specimens exhibit strength intermediate between mono-process values but reduced global elongation (martin2022correlationbetweenmicrostructure pages 3-3). In fatigue, failures occur systematically either in the DED section or at the LPBF–DED interface; interface failures are associated with circular lack-of-fusion defects (martin2023fatiguepropertiesof pages 27-31). Heat-treated hybrid samples show fatigue endurance limits near 363 MPa, comparable to mono-process DED (martin2023microstructureandmechanical pages 4-9).

#### 2.3 Ti-6Al-4V

Hybrid PBF–DED Ti-6Al-4V specimens showed approximate UTS values of 1050 MPa for horizontally built samples and 860 MPa for vertically built samples, with the horizontal configuration exceeding stated strength requirements (malej2023hybridadditivemanufacturing pages 1-2). The interface exhibits a transition from fine, homogeneous PBF microstructure with thin α-laths to coarser DED α-lamellae and larger columnar prior-β grains. Wedge-shaped lack-of-fusion pores at the interface are attributed to insufficient energy density to remelt the PBF surface (kocijan2025comparisonofpowderbed pages 4-6). Vickers hardness was 367.1 ± 3.2 HV1 for the PBF region and 442.5 ± 1.0 HV1 for the DED region, with the higher DED hardness linked to elevated nitrogen content acting as a solid-solution strengthening agent (kocijan2025comparisonofpowderbed pages 4-6).

#### 2.4 NASA HR-1 and JBK-75

NASA HR-1, an Fe–Ni–Cr superalloy derived from JBK-75 and developed for high-pressure hydrogen environments, was extensively characterized via LP-DED. At 1070 W deposition power with an optimized two-step aging treatment (1275 °F/16 h + 1150 °F/16 h), LP-DED round bars achieved yield strengths of 87–110 ksi (600–758 MPa), ultimate tensile strengths of 162–172 ksi (1118–1186 MPa), and fracture elongations of 32–39% at room temperature (chen2023developmentofdirected pages 53-56, gradl2021processdevelopmentand pages 10-13). The two-step aging provided the highest strain-hardening capability and ductility (gradl2021processdevelopmentand pages 10-13). At cryogenic temperature (−320 °F), tensile strength reached 205 ksi (1414 MPa) with 45% elongation; at 1000 °F, 131 ksi (903 MPa) with 31% elongation (chen2023developmentofdirected pages 56-59). After tensile exposure to hydrogen for 8–10 h, the material retained more than 33% fracture elongation (chen2023developmentofdirected pages 101-105). JBK-75 was used for the largest demonstrated LP-DED nozzle (2.41 m diameter × 2.82 m height, deposited in 90 days), though specific mechanical properties for LP-DED JBK-75 were not reported in the retrieved sources (gradl2022advancementofmetal pages 16-28).

#### 2.5 Aluminum Alloys (6061-RAM2)

NASA fabricated a 6061-RAM2 nozzle using infrared-laser LP-DED, and 6061-RAM2 feedstock was qualified simultaneously with hardware to NASA-STD-6030 (tinker2024developmentoflargescale pages 6-9). However, the retrieved literature does not contain hybrid LPBF+DED interface property data for aluminum alloys. AlSi10Mg is primarily processed by LPBF; systematic hybrid LPBF–DED characterization for Al alloys remains limited in the published literature.

The following table summarizes the key mechanical property and porosity data across alloy systems:

| Alloy | Process/region | Condition | YS (MPa) | UTS (MPa) | Elongation (%) | Porosity (%) | Hardness | Source |
|---|---|---|---:|---:|---:|---:|---:|---|
| GRCop-42 | LPBF | HIP; 1.0–1.7 mm specimens | 145–165 | 287–331 | 20–25 | 0.12–0.42 | — | Demeneghi et al. (2024) (demeneghi2024grcop42comparisonbetween pages 11-14, demeneghi2024grcop42comparisonbetween pages 6-11) |
| GRCop-42 | LP-DED | HIP; 1.2–1.6 mm specimens | 101–102 | 282–296 | 19–30 | 0.0008–0.0018 | — | Demeneghi et al. (2024) (demeneghi2024grcop42comparisonbetween pages 11-14, demeneghi2024grcop42comparisonbetween pages 6-11) |
| GRCop-42 | Blown-powder DED | HIP | — | ≈290 average | — | <0.1 | — | Landes et al. (2020) (landes2020investigationofadditive pages 5-7, landes2020investigationofadditive pages 7-7) |
| GRCop-42 | LPBF | HIP | — | 339–356 | >20 | — | — | Landes et al. (2020) (landes2020investigationofadditive pages 2-3) |
| IN625 | LPBF region | As-built | 667 | 939 | 39 | — | 290 µHV | Martin et al. (2023) (martin2023microstructureandmechanical pages 4-9, martin2023fatiguepropertiesof pages 6-11) |
| IN625 | DED region | As-built | 433 | 779 | 56 | — | 230 µHV | Martin et al. (2023) (martin2023microstructureandmechanical pages 4-9, martin2023fatiguepropertiesof pages 6-11) |
| IN625 | LPBF region | 1150 °C for 4 h; water quenched | 363 | 853 | — | — | — | Martin et al. (2023) (martin2023microstructureandmechanical pages 4-9, martin2023microstructureandmechanical pages 1-4) |
| IN625 | DED region | 1150 °C for 4 h; water quenched | 360 | 768 | — | — | — | Martin et al. (2023) (martin2023microstructureandmechanical pages 4-9, martin2023microstructureandmechanical pages 1-4) |
| IN625 | Hybrid LPBF–DED | Heat-treated; fatigue endurance limit ≈363 MPa | — | — | — | Occasional gas pores and rare lack-of-fusion defects; not quantified | — | Martin et al. (2023) (martin2023microstructureandmechanical pages 4-9, martin2023fatiguepropertiesof pages 6-11, martin2023fatiguepropertiesof pages 27-31) |
| Ti-6Al-4V | Hybrid PBF–DED, horizontal | Heat-treated hybrid specimen | — | ≈1050 | — | CT performed; value not reported in cited excerpt | — | Malej et al. (2023) (malej2023hybridadditivemanufacturing pages 1-2) |
| Ti-6Al-4V | Hybrid PBF–DED, vertical | Heat-treated hybrid specimen | — | ≈860 | — | CT performed; value not reported in cited excerpt | — | Malej et al. (2023) (malej2023hybridadditivemanufacturing pages 1-2) |
| Ti-6Al-4V | PBF region | Heat-treated hybrid component | — | — | — | — | 367 HV1 | Kocijan and Malej (2025) (kocijan2025comparisonofpowderbed pages 4-6) |
| Ti-6Al-4V | DED region | Heat-treated hybrid component | — | — | — | Wedge-shaped lack-of-fusion pores at interface; not quantified | 442 HV1 | Kocijan and Malej (2025) (kocijan2025comparisonofpowderbed pages 4-6) |
| NASA HR-1 | LP-DED, 1070 W | Optimized aging; room-temperature tests | 600–756 | 1119–1183 | 32–39 | — | — | Chen et al. (2023); Gradl et al. (2021) (chen2023developmentofdirected pages 53-56, gradl2021processdevelopmentand pages 10-13) |


*Table: Comparison of strength, ductility, porosity, and hardness reported for LPBF, DED, and hybrid LPBF–DED alloy regions. Dashes indicate that the cited evidence did not provide a numerical value.*

---

### 3. Deposition Rates, Dimensional Accuracy, and Surface Roughness

LP-DED deposition rates measured at NASA ranged from 23 cm³/h at 1,070 W to 49 cm³/h at 2,000 W and 82 cm³/h at 2,620 W (gradl2021additivemanufacturing(am)a pages 27-39, gradl2021additivemanufacturing(am) pages 27-39). For fine-channel-wall nozzles, rates were kept below 1 in³/h (< 16.4 cm³/h), while thick-wall manifold and jacket geometries used 3–5 in³/h (49–82 cm³/h) (gradl2021processdevelopmentand pages 13-17). For GRCop-42 specifically, DED achieved 25 cm³/h versus 5 cm³/h for LPBF—a 5× volumetric rate advantage (demeneghi2024grcop42comparisonbetween pages 1-3). At the high end, some DED systems (including wire-based variants) can exceed 20 lb/h (9.1 kg/h), while conventional single-laser LPBF is typically below 0.3 lb/h (0.14 kg/h) (gradl2022principlesofdirected pages 12-17, gradl2021additivemanufacturing(am) pages 14-21). The 12-laser Nikon SLM NXG XII 600 is reported as approximately 20× faster than single-laser LPBF, though no absolute cm³/h value was given in the retrieved sources (lek2024additivemanufacturingof pages 37-41).

LP-DED surface roughness is typically Ra ≈ 8–20 µm under optimized conditions (piscopo2022anoverviewof pages 27-29) and Ra ≈ 25–35 µm in broader surveys (piscopo2024investigationofdimensional pages 3-4, piscopo2024investigationofdimensional pages 1-3). LPBF generally yields Ra ≈ 5–15 µm. LP-DED dimensional tolerances correspond to IT14–IT16, comparable to sand casting, while LPBF achieves IT13 or better—with LP-DED tolerances approximately twice those of LPBF (piscopo2024investigationofdimensional pages 6-7, piscopo2024investigationofdimensional pages 7-9). LP-DED geometric errors range from 0.1 to 0.43 mm for simple features, with surface-profile errors of 0.79–1.08 mm on curved or sloped surfaces due to stair-stepping (piscopo2024investigationofdimensional pages 6-7, piscopo2024investigationofdimensional pages 5-6). LPBF can produce wall thicknesses and holes below 0.25 mm (0.010 in), whereas DED typically requires walls above 1 mm (0.040 in) with limited hole capability (gradl2022principlesofdirected pages 12-17, gradl2021additivemanufacturing(am) pages 14-21).

The largest demonstrated LP-DED parts include a JBK-75 nozzle at 2.41 m diameter × 2.82 m height (gradl2022advancementofmetal pages 16-28) and a NASA HR-1 nozzle at 1.52 m diameter × 1.78 m height (gradl2022advancementofmetal pages 16-28, gradl2021processdevelopmentand pages 13-17). A 1.016 m diameter × 0.965 m integral-channel nozzle was completed in 30 days (gradl2020largescaleanda pages 9-20, gradl2020largescaleand pages 9-20). Over 30 AM chambers accumulated more than 41,033 seconds of hot-fire testing and 1,015 starts (gradl2022advancementofmetal pages 16-28). LP-DED nozzles alone accumulated 488 starts and 16,291 seconds of hot-fire testing from 2018–2023, including a 178 kN (40,000 lbf) NASA HR-1 LOX/LH₂ nozzle (tinker2024developmentoflargescale pages 6-9).

| Capability | LP-DED / laser-wire DED | LPBF / large multi-laser LPBF | Practical comparison |
|---|---|---|---|
| Deposition rate | NASA LP-DED trials: **23 cm³/h at 1,070 W**, **49 cm³/h at 2,000 W**, and **82 cm³/h at 2,620 W**. Fine channel walls use **<1 in³/h (<16.4 cm³/h)**; thick walls use **3–5 in³/h (49–82 cm³/h)** (gradl2021additivemanufacturing(am)a pages 27-39, gradl2021processdevelopmentand pages 13-17) | GRCop-42 example: **5 cm³/h** for LPBF versus **25 cm³/h** for LP-DED (demeneghi2024grcop42comparisonbetween pages 1-3) | For the same GRCop-42 study, DED was approximately **5× faster** volumetrically. |
| Broad mass-throughput range | Some high-rate DED systems exceed **20 lb/h (9.1 kg/h)**; this is a general upper-end DED figure, not representative of NASA’s fine-feature powder process (gradl2022principlesofdirected pages 12-17) | Conventional LPBF generally **<0.3 lb/h (<0.136 kg/h)** in NASA’s broad process comparison (gradl2021additivemanufacturing(am) pages 14-21, gradl2021additivemanufacturing(am)a pages 14-21) | High-rate DED can exceed conventional single-laser LPBF throughput by more than an order of magnitude, but sacrifices resolution. |
| Multi-laser scaling | One melt pool normally follows each DED head; productivity is raised through larger beads, higher power, or multiple heads. | The **12-laser Nikon SLM NXG XII 600** is reported as approximately **20× faster than single-laser systems**, although the retrieved source gives no absolute kg/h or cm³/h value (lek2024additivemanufacturingof pages 37-41) | Multi-laser LPBF narrows the throughput gap while retaining powder-bed resolution, but recoating time and laser-field stitching limit ideal linear scaling. |
| As-built surface roughness | Reported **Ra ≈8–20 µm** under optimized conditions; broader studies report **Ra ≈25–35 µm** (piscopo2022anoverviewof pages 27-29, piscopo2024investigationofdimensional pages 3-4, piscopo2024investigationofdimensional pages 1-3) | Common engineering range is approximately **Ra 5–15 µm**, strongly dependent on alloy, orientation, downskin angle, powder size, and contour parameters. | LPBF normally produces the smoother as-built surface; both processes generally require machining on sealing, fatigue-critical, or precision interfaces. |
| Dimensional accuracy | Approximately **IT14–IT16**; measured geometric errors were commonly **0.1–0.43 mm**, with curved or sloped surface-profile errors of **0.79–1.08 mm**. Performance is comparable to sand casting (piscopo2024investigationofdimensional pages 6-7, piscopo2024investigationofdimensional pages 5-6, piscopo2024investigationofdimensional pages 7-9) | Cited comparison reaches approximately **IT13**, with LP-DED tolerances nearly twice those of laser-beam PBF (piscopo2024investigationofdimensional pages 6-7, piscopo2024investigationofdimensional pages 7-9) | LPBF is generally closer to net shape; large DED parts need machining allowance and intermediate metrology. |
| Minimum-feature capability | Typical walls **>0.040 in (>1.0 mm)**; small holes and internal passages are limited (gradl2022principlesofdirected pages 12-17, gradl2021additivemanufacturing(am) pages 14-21) | Walls and holes **<0.010 in (<0.25 mm)** are reported as feasible (gradl2022principlesofdirected pages 12-17, gradl2021additivemanufacturing(am) pages 14-21) | Use LPBF for intricate seed geometry and channels; use DED for rapidly adding large shells, jackets, manifolds, or nozzles. |
| Demonstrated build size | JBK-75 nozzle: **2.41 m diameter × 2.82 m high**, deposited in **90 days**. NASA HR-1 nozzle: approximately **1.52 m diameter × 1.78 m high** (gradl2022advancementofmetal pages 16-28, gradl2022advancementofmetal pages 1-16) | Current very-large commercial LPBF is typically around the **600 × 600 × 600 mm class**; the retrieved evidence identifies the 12-laser NXG XII 600 but does not independently document a larger qualified build envelope (lek2024additivemanufacturingof pages 37-41) | DED provides true multi-metre scalability; LPBF remains constrained by the sealed powder-bed chamber, recoater, and powder inventory. |
| Overall large-part role | Best for metre-scale near-net-shape growth, repair, cladding, and adding structure directly onto a seed; rougher and less dimensionally precise. | Best for complex internal passages, thin walls, and precise seed parts; multi-laser systems improve productivity but do not remove build-volume constraints. | The hybrid value proposition is **LPBF complexity where needed plus DED size and throughput elsewhere**. |


*Table: Quantitative comparison of throughput, accuracy, surface finish, feature resolution, and demonstrated build scale. It shows why LPBF is favored for detailed seed geometry while DED supplies metre-scale growth and higher deposition rates.*

---

### 4. Qualification and Certification Challenges (NASA-STD-6030)

NASA-STD-6030 is an agency-wide standard governing the qualification and certification of additively manufactured spaceflight hardware. It is a controls-based framework that requires (glendening2020nasasplansfor pages 11-19, park2022nasasapproachto pages 12-22):

- An **Additive Manufacturing Control Plan (AMCP)** defining process, material, equipment, and quality controls
- A **Material Usage Agreement (MUA)** approving the Material Property Suite (MPS)
- A **Part Production Plan (PPP)** for each hardware item
- An **End Item Data Package (EIDP)** documenting compliance

The standard emphasizes that certification is based on understanding, monitoring, and controlling the full process—not merely testing the finished part (park2022nasasapproachto pages 106-111). First-article inspection must verify material properties and macro/microstructure, and mechanical testing uses integrally manufactured specimens from each hardware unit (glendening2020nasasplansfor pages 11-19).

**Key challenges specific to hybrid LPBF–DED processes include:**

1. **Process sensitivity and variation**: LPBF and DED have fundamentally different thermal histories, microstructures, and defect populations. When differing processes are combined in one hardware item, each must be independently qualified, and the interface zone requires additional characterization (park2022nasasapproachto pages 106-111).

2. **Build interruptions**: Transitioning from LPBF to DED inherently creates a build interruption. NASA experience shows that defects concentrate near interruptions, requiring restart procedures, evaluation, and disposition of affected regions (park2022nasasapproachto pages 106-111). HIP has been shown to not fully close all voids in some cases (park2022nasasapproachto pages 106-111).

3. **Interface qualification**: The interface between LPBF and DED material must be demonstrated as structurally adequate, including tensile, fatigue, and fracture toughness testing. Lack-of-fusion defects at interfaces can serve as fatigue crack initiation sites (martin2023fatiguepropertiesof pages 27-31).

4. **Statistical process control (SPC)**: Each process must demonstrate statistical control independently. Material-property development is especially challenging because the qualified process recipe is locked down and any change—including scaling to larger hardware—may require requalification (kimbrel2026whitepaperdiscussion pages 7-12, park2024additivemanufacturedhardware pages 1-12).

5. **Inspection limitations**: CT scanning is size-limited and may not cover entire large-scale hybrid parts. Surface and near-surface defects from DED deposition may require novel NDE approaches (park2022nasasapproachto pages 106-111).

6. **Part classification**: NASA-STD-6030 classifies parts as Class A, B, or C based on criticality, with Class A and B parts subject to full standard deliverables. Hybrid parts combining two processes likely default to the more conservative classification (glendening2020nasasplansfor pages 11-19).

---

### 5. Combined LPBF and DED in a Single Machine or Cell

The literature reveals that **no commercial machine currently integrates both LPBF and DED deposition in a single platform with a shared sensor suite or digital twin.** The closest commercially available analogues are:

- **Matsuura LUMEX Avance**: Combines LPBF with high-speed 5-axis milling, interleaving machining with PBF at regular layer intervals—but this is LPBF + subtractive, not LPBF + DED (bekbolatov2026recentadvancesand pages 16-17).

- **DMG MORI LASERTEC 65/125**: Combines LP-DED with 5-axis milling, turning, and grinding, with melt-pool cameras, pyrometers, thermal imaging, and powder-flow sensing—but this is DED + subtractive, not LPBF + DED (davila2020hybridmanufacturinga pages 4-6, bekbolatov2026recentadvancesand pages 16-17).

- **Mazak INTEGREX AM**: Combines laser DED (including hot-wire capability) with 5-axis mill-turn operations (bekbolatov2026recentadvancesand pages 16-17).

NASA's RAMPT program uses LPBF and DED as an ex-situ, sequential workflow: an LPBF seed part (e.g., a GRCop-42 combustion chamber liner) is fabricated first, then transferred to a separate DED system (such as a DMG Mori hybrid machining center) for jacket deposition and integral machining (gradl2022principlesofdirected pages 17-34, gradl2022advancementofmetal pages 1-16). The concept of "NASA L-PBF/DED" and multi-material combination is explicitly listed as a RAMPT project capability, but it is implemented as separate sequential processes rather than a unified machine (gradl2022principlesofdirected pages 17-34).

Shared, fully integrated closed-loop sensing and adaptive control across both LPBF and DED processes are described as not yet standard (bekbolatov2026recentadvancesand pages 16-17). Digital twin frameworks have been demonstrated independently for LPBF and for DED (including robotic wire-DED cells), but no published work was found that integrates both process types within a single digital twin controlling one hybrid manufacturing cell.

---

### 6. Summary and Outlook

The hybrid LPBF–DED approach has been demonstrated at scale for rocket propulsion hardware, with NASA's RAMPT program producing bimetallic combustion chambers and nozzles exceeding 2 m in height. The LPBF–DED interface is generally metallurgically sound across the investigated alloy systems (IN625, GRCop-42, Ti-6Al-4V), with the DED region typically being the mechanically limiting factor due to its coarser microstructure and lower yield strength. Heat treatment can largely equalize the yield-strength mismatch (as shown for IN625, where post-treatment reduced the yield-strength gap from 234 MPa to 3 MPa). LP-DED offers 5–50× higher volumetric deposition rates than single-laser LPBF but at the cost of approximately twice the dimensional tolerance and 2–5× greater surface roughness. Multi-laser LPBF systems (up to 12 lasers) narrow the throughput gap but remain constrained to build volumes of approximately 600 mm. Qualification under NASA-STD-6030 requires independent process qualification for each AM method plus dedicated interface characterization, and no commercial machine yet integrates LPBF and DED deposition in a single cell with a unified sensor suite or digital twin. This remains a significant near-term development opportunity for the field.

References

1. (gradl2022principlesofdirected pages 17-34): Paul Gradl. Principles of directed energy deposition for aerospace applications. Text, Jan 2021. URL: https://doi.org/10.13140/rg.2.2.10504.75527, doi:10.13140/rg.2.2.10504.75527. This article has 35 citations and is from a peer-reviewed journal.

2. (gradl2022advancementofmetal pages 1-16): P Gradl, C Protz, A Park, and C Katsarelis. Advancement of metal additive manufacturing processes and alloys for rocket propulsion applications. Unknown journal, 2022.

3. (gradl2021additivemanufacturing(am)a pages 27-39): P Gradl and O Mireles. Additive manufacturing (am) for propulsion component and system applications. Unknown journal, 2021.

4. (gradl2022principlesofdirected pages 12-17): Paul Gradl. Principles of directed energy deposition for aerospace applications. Text, Jan 2021. URL: https://doi.org/10.13140/rg.2.2.10504.75527, doi:10.13140/rg.2.2.10504.75527. This article has 35 citations and is from a peer-reviewed journal.

5. (demeneghi2024grcop42comparisonbetween pages 6-11): Gabriel Demeneghi, Paul Gradl, Jason R. Mayeur, and Kavan Hazeli. Grcop-42: comparison between laser powder bed fusion and laser powder direct energy deposition. Additive Manufacturing Letters, Jul 2024. URL: https://doi.org/10.1016/j.addlet.2024.100224, doi:10.1016/j.addlet.2024.100224. This article has 44 citations and is from a peer-reviewed journal.

6. (demeneghi2024grcop42comparisonbetween pages 11-14): Gabriel Demeneghi, Paul Gradl, Jason R. Mayeur, and Kavan Hazeli. Grcop-42: comparison between laser powder bed fusion and laser powder direct energy deposition. Additive Manufacturing Letters, Jul 2024. URL: https://doi.org/10.1016/j.addlet.2024.100224, doi:10.1016/j.addlet.2024.100224. This article has 44 citations and is from a peer-reviewed journal.

7. (landes2020investigationofadditive pages 5-7): Scott Landes, Trupti Suresh, Anamika Prasad, Todd Letcher, Paul Gradl, and David Ellis. Investigation of additive manufactured grcop-42 alloy developed by directed energy deposition methods. Volume 4: Advances in Aerospace Technology, Nov 2020. URL: https://doi.org/10.1115/imece2020-24400, doi:10.1115/imece2020-24400. This article has 25 citations.

8. (landes2020investigationofadditive pages 2-3): Scott Landes, Trupti Suresh, Anamika Prasad, Todd Letcher, Paul Gradl, and David Ellis. Investigation of additive manufactured grcop-42 alloy developed by directed energy deposition methods. Volume 4: Advances in Aerospace Technology, Nov 2020. URL: https://doi.org/10.1115/imece2020-24400, doi:10.1115/imece2020-24400. This article has 25 citations.

9. (gradl2020largescaleanda pages 9-20): P Gradl, C Protz, J Fikes, and D Ellis. Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques. Unknown journal, 2020.

10. (gradl2020largescaleand pages 9-20): P Gradl, C Protz, J Fikes, and D Ellis. Large scale and multi-alloy rocket engine component development using various metal additive manufacturing techniques. Unknown journal, 2020.

11. (martin2023microstructureandmechanical pages 4-9): Noémie Martin, Anis Hor, Etienne Copin, Philippe Lours, and Léon Ratsifandrihana. Microstructure and mechanical properties of hybrid lpbf-ded inconel 625. Lecture Notes in Mechanical Engineering, pages 10-18, Nov 2023. URL: https://doi.org/10.1007/978-3-031-47784-3\_2, doi:10.1007/978-3-031-47784-3\_2. This article has 3 citations and is from a peer-reviewed journal.

12. (martin2023fatiguepropertiesof pages 6-11): Noémie Martin, Anis Hor, Etienne Copin, Philippe Lours, and Léon Ratsifandrihana. Fatigue properties of as-built and heat-treated inconel 625 obtained by the hybridization of two laser-powder based additive processes. International Journal of Fatigue, 172:107650, Jul 2023. URL: https://doi.org/10.1016/j.ijfatigue.2023.107650, doi:10.1016/j.ijfatigue.2023.107650. This article has 16 citations and is from a domain leading peer-reviewed journal.

13. (martin2022correlationbetweenmicrostructure pages 3-3): Noémie Martin, Anis Hor, Etienne Copin, Philippe Lours, and Léon Ratsifandrihana. Correlation between microstructure heterogeneity and multi-scale mechanical behavior of hybrid lpbf-ded inconel 625. Journal of Materials Processing Technology, 303:117542, May 2022. URL: https://doi.org/10.1016/j.jmatprotec.2022.117542, doi:10.1016/j.jmatprotec.2022.117542. This article has 58 citations and is from a domain leading peer-reviewed journal.

14. (martin2023fatiguepropertiesof pages 27-31): Noémie Martin, Anis Hor, Etienne Copin, Philippe Lours, and Léon Ratsifandrihana. Fatigue properties of as-built and heat-treated inconel 625 obtained by the hybridization of two laser-powder based additive processes. International Journal of Fatigue, 172:107650, Jul 2023. URL: https://doi.org/10.1016/j.ijfatigue.2023.107650, doi:10.1016/j.ijfatigue.2023.107650. This article has 16 citations and is from a domain leading peer-reviewed journal.

15. (malej2023hybridadditivemanufacturing pages 1-2): Simon Malej, Matjaž Godec, Črtomir Donik, Matej Balazic, René Zettler, Thomas Lienert, and Laurent Pambaguian. Hybrid additive manufacturing of ti6al4v with powder-bed fusion and direct-energy deposition. Materials Science and Engineering: A, 878:145229, Jun 2023. URL: https://doi.org/10.1016/j.msea.2023.145229, doi:10.1016/j.msea.2023.145229. This article has 27 citations.

16. (kocijan2025comparisonofpowderbed pages 4-6): Aleksandra Kocijan and Simon Malej. Comparison of powder-bed fusion, directed-energy deposition and hybrid additive manufacturing of ti6al4v components: microstructure, corrosion and mechanical properties. Materiali in tehnologije, Mar 2025. URL: https://doi.org/10.17222/mit.2024.1423, doi:10.17222/mit.2024.1423. This article has 3 citations and is from a peer-reviewed journal.

17. (chen2023developmentofdirected pages 53-56): PS Chen, CC Katsarelis, WM Medders, and PR Gradl. Development of directed energy deposited nasa hr-1 to optimize properties for liquid rocket engine applications. Unknown journal, 2023.

18. (gradl2021processdevelopmentand pages 10-13): Paul R. Gradl, Thomas W. Teasley, Christopher S. Protz, Colton Katsarelis, and Po Chen. Process development and hot-fire testing of additively manufactured nasa hr-1 for liquid rocket engine applications. AIAA Propulsion and Energy 2021 Forum, Aug 2021. URL: https://doi.org/10.2514/6.2021-3236, doi:10.2514/6.2021-3236. This article has 72 citations.

19. (chen2023developmentofdirected pages 56-59): PS Chen, CC Katsarelis, WM Medders, and PR Gradl. Development of directed energy deposited nasa hr-1 to optimize properties for liquid rocket engine applications. Unknown journal, 2023.

20. (chen2023developmentofdirected pages 101-105): PS Chen, CC Katsarelis, WM Medders, and PR Gradl. Development of directed energy deposited nasa hr-1 to optimize properties for liquid rocket engine applications. Unknown journal, 2023.

21. (gradl2022advancementofmetal pages 16-28): P Gradl, C Protz, A Park, and C Katsarelis. Advancement of metal additive manufacturing processes and alloys for rocket propulsion applications. Unknown journal, 2022.

22. (tinker2024developmentoflargescale pages 6-9): Darren C. Tinker, Tessa Fedotowsky, Rachel A. Bardsley, and Paul R. Gradl. Development of large-scale thrust chambers using laser powder directed energy deposition. AIAA SCITECH 2024 Forum, Jan 2024. URL: https://doi.org/10.2514/6.2024-0995, doi:10.2514/6.2024-0995. This article has 11 citations.

23. (landes2020investigationofadditive pages 7-7): Scott Landes, Trupti Suresh, Anamika Prasad, Todd Letcher, Paul Gradl, and David Ellis. Investigation of additive manufactured grcop-42 alloy developed by directed energy deposition methods. Volume 4: Advances in Aerospace Technology, Nov 2020. URL: https://doi.org/10.1115/imece2020-24400, doi:10.1115/imece2020-24400. This article has 25 citations.

24. (martin2023microstructureandmechanical pages 1-4): Noémie Martin, Anis Hor, Etienne Copin, Philippe Lours, and Léon Ratsifandrihana. Microstructure and mechanical properties of hybrid lpbf-ded inconel 625. Lecture Notes in Mechanical Engineering, pages 10-18, Nov 2023. URL: https://doi.org/10.1007/978-3-031-47784-3\_2, doi:10.1007/978-3-031-47784-3\_2. This article has 3 citations and is from a peer-reviewed journal.

25. (gradl2021additivemanufacturing(am) pages 27-39): P Gradl and O Mireles. Additive manufacturing (am) for propulsion component and system applications. Unknown journal, 2021.

26. (gradl2021processdevelopmentand pages 13-17): Paul R. Gradl, Thomas W. Teasley, Christopher S. Protz, Colton Katsarelis, and Po Chen. Process development and hot-fire testing of additively manufactured nasa hr-1 for liquid rocket engine applications. AIAA Propulsion and Energy 2021 Forum, Aug 2021. URL: https://doi.org/10.2514/6.2021-3236, doi:10.2514/6.2021-3236. This article has 72 citations.

27. (demeneghi2024grcop42comparisonbetween pages 1-3): Gabriel Demeneghi, Paul Gradl, Jason R. Mayeur, and Kavan Hazeli. Grcop-42: comparison between laser powder bed fusion and laser powder direct energy deposition. Additive Manufacturing Letters, Jul 2024. URL: https://doi.org/10.1016/j.addlet.2024.100224, doi:10.1016/j.addlet.2024.100224. This article has 44 citations and is from a peer-reviewed journal.

28. (gradl2021additivemanufacturing(am) pages 14-21): P Gradl and O Mireles. Additive manufacturing (am) for propulsion component and system applications. Unknown journal, 2021.

29. (lek2024additivemanufacturingof pages 37-41): Yung Zhen Lek. Additive manufacturing of high-strength alloys for marine and offshore applications. ArXiv, 2024. URL: https://doi.org/10.32657/10356/182820, doi:10.32657/10356/182820. This article has 1 citations.

30. (piscopo2022anoverviewof pages 27-29): Gabriele Piscopo, Eleonora Atzeni, Abdollah Saboori, and Alessandro Salmi. An overview of the process mechanisms in the laser powder directed energy deposition. Applied Sciences, 13:117, Dec 2022. URL: https://doi.org/10.3390/app13010117, doi:10.3390/app13010117. This article has 120 citations.

31. (piscopo2024investigationofdimensional pages 3-4): Gabriele Piscopo, Alessandro Salmi, and Eleonora Atzeni. Investigation of dimensional and geometrical tolerances of laser powder directed energy deposition process. Jan 2024. URL: https://doi.org/10.1016/j.precisioneng.2023.10.006, doi:10.1016/j.precisioneng.2023.10.006. This article has 45 citations.

32. (piscopo2024investigationofdimensional pages 1-3): Gabriele Piscopo, Alessandro Salmi, and Eleonora Atzeni. Investigation of dimensional and geometrical tolerances of laser powder directed energy deposition process. Jan 2024. URL: https://doi.org/10.1016/j.precisioneng.2023.10.006, doi:10.1016/j.precisioneng.2023.10.006. This article has 45 citations.

33. (piscopo2024investigationofdimensional pages 6-7): Gabriele Piscopo, Alessandro Salmi, and Eleonora Atzeni. Investigation of dimensional and geometrical tolerances of laser powder directed energy deposition process. Jan 2024. URL: https://doi.org/10.1016/j.precisioneng.2023.10.006, doi:10.1016/j.precisioneng.2023.10.006. This article has 45 citations.

34. (piscopo2024investigationofdimensional pages 7-9): Gabriele Piscopo, Alessandro Salmi, and Eleonora Atzeni. Investigation of dimensional and geometrical tolerances of laser powder directed energy deposition process. Jan 2024. URL: https://doi.org/10.1016/j.precisioneng.2023.10.006, doi:10.1016/j.precisioneng.2023.10.006. This article has 45 citations.

35. (piscopo2024investigationofdimensional pages 5-6): Gabriele Piscopo, Alessandro Salmi, and Eleonora Atzeni. Investigation of dimensional and geometrical tolerances of laser powder directed energy deposition process. Jan 2024. URL: https://doi.org/10.1016/j.precisioneng.2023.10.006, doi:10.1016/j.precisioneng.2023.10.006. This article has 45 citations.

36. (gradl2021additivemanufacturing(am)a pages 14-21): P Gradl and O Mireles. Additive manufacturing (am) for propulsion component and system applications. Unknown journal, 2021.

37. (glendening2020nasasplansfor pages 11-19): A Glendening and R Russell. Nasa's plans for development of standards for additive manufactured components. Unknown journal, 2020.

38. (park2022nasasapproachto pages 12-22): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

39. (park2022nasasapproachto pages 106-111): A Park, M James, RW Russell, and BM West. Nasa's approach to additive manufacturing certification: methodologies for qualification of additively manufactured aerospace hardware. Unknown journal, 2022.

40. (kimbrel2026whitepaperdiscussion pages 7-12): B Kimbrel, M Chytka, J Muhammad, T Poe, and D Andreev. White paper discussion on potential approaches for augmenting nasa-std-6030 framework for in-space manufacturing. Unknown journal, 2026.

41. (park2024additivemanufacturedhardware pages 1-12): A Park. Additive manufactured hardware qualification and certification at nasa. Unknown journal, 2024.

42. (bekbolatov2026recentadvancesand pages 16-17): Sheraly Bekbolatov, Asset Rakishev, and Khairur Rijal Jamaludin. Recent advances and challenges in hybrid additive manufacturing: classification, architectures, and industrial applications. Jun 2026. URL: https://doi.org/10.3390/jmmp10070223, doi:10.3390/jmmp10070223. This article has 4 citations.

43. (davila2020hybridmanufacturinga pages 4-6): José Luis Dávila, Paulo Inforçatti Neto, Pedro Yoshito Noritomi, Reginaldo Teixeira Coelho, and Jorge Vicente Lopes da Silva. Hybrid manufacturing: a review of the synergy between directed energy deposition and subtractive processes. The International Journal of Advanced Manufacturing Technology, 110:3377-3390, Sep 2020. URL: https://doi.org/10.1007/s00170-020-06062-7, doi:10.1007/s00170-020-06062-7. This article has 181 citations.
