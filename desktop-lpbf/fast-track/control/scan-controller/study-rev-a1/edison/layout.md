Question: Question: for a 4-layer mixed-signal board assembled by a low-cost board house, what does published evidence say about solder joint defects from open via-in-pad (wicking, voiding, insufficient solder) in relation to via diameter, pad size and plugging; the smallest safe distance from via to pad; copper balance and thermal relief effects on tombstoning of 0402-0805 parts; and the value of design-for-manufacture checks and pre-production review in reducing first-build failures? Give numbers with sources.

## Solder Joint Defects, Via-in-Pad Design, Tombstoning, and DFM for Low-Cost 4-Layer Mixed-Signal PCBs

This review synthesizes published evidence on four interrelated design-for-manufacture concerns relevant to 4-layer mixed-signal boards assembled by low-cost board houses: via-in-pad solder defects, via-to-pad spacing, tombstoning of small passive components, and the quantitative value of DFM checks.

---

### 1. Open Via-in-Pad: Wicking, Voiding, and Insufficient Solder

Open (unfilled, conformal) via-in-pad (VIP) construction is a well-documented source of solder joint voiding and solder loss. When a via is placed directly under a solder pad without filling or plugging, molten solder can wick into the plated through-hole during reflow, reducing standoff height and diverting solder away from the joint (ghaffarian2014bodyofknowledgea pages 18-22, ghaffarian2014bodyofknowledge pages 18-22). Trapped gas in the via barrel can also migrate upward into the solder joint, producing voids (gutierrez2010pcbdesignguidelines pages 17-20, gutierrez2010pcbdesignguidelines pages 14-17).

**Quantitative voiding data.** Smetana et al. (2011) conducted accelerated thermal cycling on BGA and QFN packages assembled with 6-mil laser-drilled conformal (unfilled) microvias in pad versus fan-out footprints without vias in the pads. The results showed substantial increases in solder-joint voiding with VIP across all packages tested:

| Package | Ball size | Avg. void diameter with VIP | Avg. void diameter without VIP | Avg. void area with VIP | Avg. void area without VIP | Max. void area with VIP |
|---|---:|---:|---:|---:|---:|---:|
| CBGA483 | 0.89 mm | 30.10% | 18.66% | 9.03% | 3.39% | 50.20% (smetana2011theeffectsof pages 10-21, smetana2011theeffectsof pages 21-26) |
| BGA192 *(voiding occurred in 97% of VIP components versus 25% without VIP)* | 0.46 mm | 20.44% | 5.02% | 5.08% | 1.24% | 14.32% (smetana2011theeffectsof pages 10-21, smetana2011theeffectsof pages 4-10, smetana2011theeffectsof pages 21-26) |
| BGA84 | 0.30 mm | 14.96% | 3.29% | 3.34% | 0.49% | 7.71% (smetana2011theeffectsof pages 10-21, smetana2011theeffectsof pages 21-26) |


*Table: Smetana et al. (2011) measured substantially more solder-joint voiding with unfilled via-in-pad construction than without VIP across three BGA packages. The table compares average and maximum void measurements and identifies the package ball sizes.*

For the BGA192, voiding was present in 97% of VIP components versus only 25% of non-VIP components (smetana2011theeffectsof pages 4-10). Of 21 boards failing IPC-7095A Class 2 BGA voiding requirements (void >45% of ball diameter or >20% of ball area), 15 rejects were at VIP locations versus 6 at non-VIP locations (smetana2011theeffectsof pages 4-10). Notably, void size did not correlate with thermal-cycle failure life, but the VIP group showed degraded fatigue life, particularly for smaller-ball BGAs (0.46 mm balls), suggesting void location in the fatigue crack path matters more than void percentage alone (smetana2011theeffectsof pages 10-21, smetana2011theeffectsof pages 21-26).

**Via diameter and pad size effects.** For 0.5–0.8 mm pitch BGA pads using blind vias, the recommended drilled via diameter is ≤4 mil (0.102 mm) with an aspect ratio ≤0.75:1; at these dimensions, the vias reportedly do not significantly increase void formation compared with pads without vias (gutierrez2010pcbdesignguidelines pages 17-20, gutierrez2010pcbdesignguidelines pages 14-17). For via-in-pad on a 10-mil solder pad, a 4-mil laser-drilled microvia is recommended (gutierrez2010pcbdesignguidelines pages 14-17). Standard ≈300 µm vias can wick solder and cause weak or open joints and should be properly filled (jacksonUnknownyearmicrocspwaferlevel pages 4-5).

**Plugging and filling.** IPC-based guidance differentiates required paste coverage by via condition: at least 50% solder-paste coverage for plugged vias and 75% for encroached/open vias, with a recommended 50 µm solder-joint thickness (ghaffarian2014bodyofknowledgea pages 18-22, ghaffarian2014bodyofknowledge pages 18-22). Plated through-hole vias must be filled with conductive or non-conductive material and plated over to eliminate solder wicking and prevent trapped air from migrating into the solder joint (gutierrez2010pcbdesignguidelines pages 17-20). Filled and capped VIP (the "ultimate via") provides a planar SMD-compatible surface and eliminates microvia-associated voids, but increases PCB cost (smetana2011theeffectsof pages 21-26, gutierrez2010pcbdesignguidelines pages 17-20). Holes larger than 15 mil (0.381 mm) cannot reliably be tented because solder mask falls into the hole (gutierrez2010pcbdesignguidelines pages 14-17). A single-pass liquid photo-imageable mask cannot guarantee 100% coverage of tented vias (gutierrez2010pcbdesignguidelines pages 17-20).

---

### 2. Minimum Safe Distance from Via to Pad

The Texas Instruments PCB design guidelines for 0.5 mm pitch PoP packages provide specific dimensional recommendations. For an adjacent dog-bone via, the trace length "L" connecting the via pad to the solder pad should be at least **0.005 in (127 µm, 5 mil)**; this distance eliminates solder flow from the pad into the via and allows for a solder-mask dam to be placed across the trace (gutierrez2010pcbdesignguidelines pages 17-20). If the connecting trace is less than **0.003 in (76 µm, 3 mil)**, the vias cannot be covered with solder mask because of the high probability of getting solder mask on the solder pad (gutierrez2010pcbdesignguidelines pages 17-20).

For the offset VIP geometry at 0.5 mm pitch, the specified minimum pad-to-via clearance is **72 µm (2.83 mil)**, with the via connected by an 82 µm (3.2 mil) trace and a center-to-center distance of 354 µm, with the via completely covered by solder mask (gutierrez2010pcbdesignguidelines pages 11-14, gutierrez2010pcbdesignguidelinesa pages 11-14). The solder-mask web (the mask between adjacent openings) is specified as 150 µm (gutierrez2010pcbdesignguidelines pages 7-11). Via-to-via minimum wall-to-wall spacing of **10 mil (254 µm)** is recommended even when vias connect to the same electrical node (conversionUnknownyearassemblingegan®fets pages 2-3). For all via types, tenting or filling from the component side is recommended to prevent solder wicking during reflow (conversionUnknownyearassemblingegan®fets pages 3-4).

---

### 3. Copper Balance, Thermal Relief, and Tombstoning of 0402–0805 Parts

Tombstoning occurs when solder paste at one end of a two-terminal chip component reaches liquidus before the other, generating asymmetric surface-tension forces that create a torque sufficient to lift the component about its still-attached end (hui1996analysisofsurface pages 73-77, illes2020introductiontosurfacemount pages 64-69, hui1996analysisofsurfacea pages 73-77). The key principle is thermal symmetry: both pads must absorb heat equally and reach solder melting temperature simultaneously. Any asymmetry in copper mass, copper plane connections, thermal relief patterns, or pad geometry connected to the two pads increases the probability of tombstoning (hui1996analysisofsurface pages 73-77, hui1996analysisofsurfacea pages 194-197, hui1996analysisofsurface pages 194-197).

**Quantitative tombstoning results.** Hui (1996) tested multiple component sizes under deliberately asymmetric soldering conditions (one pad with solder paste, the other unprinted, with varying pad extension lengths). CC 0805 had the highest measured tombstone/lift probability at **0.0208 (2.08%)**, ranking above RC 1206, CC 1812, and RC 1210 among the tested packages (hui1996analysisofsurface pages 92-97). Longer pad extensions (from 100% to 250% of nominal) progressively increased the probability of tombstoning because the extended pad metallization increases the solder contact angle and the resultant lifting moment (hui1996analysisofsurface pages 92-97, hui1996analysisofsurface pages 105-113). Larger components such as C 6032 and D 7243 produced zero tombstoning events, attributed to both their greater weight and their metal contact configuration that limits solder wetting height (hui1996analysisofsurface pages 92-97).

**Pad design asymmetry.** In a DFM smartphone test-vehicle study, Chow et al. (2011) placed 195,000 01005 components and observed only 6 total solder defects (31 PPM), including 4 tombstones. All 4 tombstoned components occurred at locations where one pad was solder-mask-defined (SMD) and the other was non-solder-mask-defined (NSMD)—a mixed pad definition creating inherent thermal and wetting asymmetry (chow2011dfmrulesfor pages 6-9). The study noted that this combination is unlikely in a real design but quantitatively confirmed that pad-definition asymmetry is a direct tombstoning driver.

**Practical implications for copper balance.** The literature consistently emphasizes that equal heat absorption at both component ends is the principal prevention strategy (hui1996analysisofsurface pages 73-77, hui1996analysisofsurfacea pages 194-197). Extended PCB metallization (such as a large copper pour or ground plane connected to one pad without a matched thermal relief on the other) increases the contact angle and opportunity for tombstoning (hui1996analysisofsurfacea pages 194-197, hui1996analysisofsurface pages 105-113). Components should be oriented perpendicular to the direction of travel through the reflow oven to minimize shadowing effects, and both pads should have symmetrically matched copper connections, thermal relief patterns, and pad geometries (hui1996analysisofsurface pages 73-77, hui1996analysisofsurface pages 194-197). Vapour-phase reflow gives components a higher chance of tombstoning compared with infrared reflow (hui1996analysisofsurfacea pages 68-73, hui1996analysisofsurface pages 68-73).

---

### 4. Value of DFM Checks and Pre-Production Review

**Design determines manufacturing cost.** Alexander, Srihari, and Emerson (1994) reported that approximately 60–80% of a product's manufacturing cost is determined during design, with assembly accounting for more than 40% of manufacturing cost (alexander1994costbasedsurface pages 1-2). This establishes the economic rationale for early DFM review: catching design issues before fabrication avoids costly rework and redesign.

**Yield data from DFM-guided assembly.** The Chow et al. (2011) DFM smartphone test-vehicle study demonstrated what well-characterized, DFM-compliant assembly can achieve: **31 PPM** defect rate for 01005 components (6 defects out of 195,000 placements) and **408 PPM** for 0201 components (142 defects out of 348,000 placements) (chow2011dfmrulesfor pages 4-6, chow2011dfmrulesfor pages 6-9). The study systematically varied pad designs and component spacing to establish minimum clearances, finding that all spacings above a critical threshold ("Spacing B" and larger for 0201s) produced zero bridging defects. This demonstrates that DFM-guided pad and spacing design directly controls defect rates.

**Predictive quality modeling.** Miedema, Kortman, and Emmanouilidis (2024) developed a machine-learning predictive quality model using historical AOI data from an electronics manufacturing service (EMS) company. Using component physical characteristics (size, lead count, pitch, package type, material) the XGBoost model achieved mean absolute errors of approximately **5–21 DPMO** for termination defects and **27–131 DPMO** for placement defects across five validated production orders (miedema2024predictingdefectrates pages 5-6). Predicted total yields ranged from 97.91% to 100% versus actual values, and performance remained stable even with up to 20% previously unseen components (miedema2024predictingdefectrates pages 6-7). The common defect types captured included tombstone, insufficient solder, excess solder, bridge, and lifted lead (miedema2024predictingdefectrates pages 4-5). Such pre-production prediction enables manufacturers to identify high-risk components and adjust designs before first build.

**Process optimization.** Havas (2026) demonstrated that DoE-based optimization of multilayer PCB lamination parameters reduced delamination defects by **67%** and improved layer-to-layer registration from **±75 µm to ±35 µm**, while copper plating time was reduced by 28% while maintaining target thickness specifications (havas2026enhancingyieldand pages 7-9). Patel (2025) reported that optimized photo-imaging settings increased PCB fabrication yield from approximately 80% to over 95% (havas2026enhancingyieldand pages 7-9). While these concern fabrication rather than SMT assembly specifically, they illustrate how systematic DFM-oriented process review can produce order-of-magnitude quality improvements in PCB production.

**Board complexity and yield.** Multiple studies confirm that increasing board complexity (component count, package diversity, component density) reduces first-pass yield because the probability of at least one fault rises with the number of assembly opportunities (helo1999decisionsupportsystema pages 22-27, helo1999decisionsupportsystem pages 22-27, alexander1994costbasedsurface pages 7-8). The first-pass yield model FPY = (1 − FR)^n, where FR is the fault rate and n is the number of components, illustrates that even modest per-component fault rates compound rapidly on dense boards (alexander1994costbasedsurface pages 7-8). Pre-production DFM review that identifies and mitigates specific risk factors can directly reduce FR and thus improve FPY.

---

### Summary of Key Numbers

The following table consolidates the principal quantitative findings and design guidelines across all four topics:

| Topic | Design parameter | Recommended value / published finding | Source |
|---|---|---|---|
| Via-in-pad | Blind-via diameter for 0.5–0.8 mm-pitch BGA | Laser-drilled diameter **≤4 mil (0.102 mm)** and aspect ratio **≤0.75:1**; reported not to increase voiding significantly versus pads without vias | Gutierrez & Coates, 2010 (gutierrez2010pcbdesignguidelines pages 17-20) |
| Via-in-pad | Paste coverage by via treatment | At least **50%** coverage for plugged vias and **75%** for encroached/open-via arrangements; target joint thickness about **50 µm** | Ghaffarian, 2014 (ghaffarian2014bodyofknowledgea pages 18-22, ghaffarian2014bodyofknowledge pages 18-22) |
| Via-in-pad | Maximum hole suitable for tenting | Holes **>15 mil (0.381 mm)** cannot reliably be tented because mask falls into the hole | Gutierrez & Coates, 2010 (gutierrez2010pcbdesignguidelines pages 14-17) |
| Via-in-pad | Void-area increase from unfilled VIP | Mean void area rose **2.7×** for CBGA483 (9.03% vs 3.39%), **4.1×** for BGA192 (5.08% vs 1.24%), and **6.8×** for BGA84 (3.34% vs 0.49%) | Smetana et al., 2011 (smetana2011theeffectsof pages 10-21) |
| Via-to-pad distance | Preferred dog-bone connecting length | Use **≥5 mil (127 µm)** from via pad to solder pad so solder does not flow into the via and a solder-mask dam can cross the trace | Gutierrez & Coates, 2010 (gutierrez2010pcbdesignguidelines pages 17-20) |
| Via-to-pad distance | Mask-coverability threshold | At **<3 mil (76 µm)** connecting length, the via cannot reliably be mask-covered without risking mask on the solder pad; this is a process threshold, not the preferred safe spacing | Gutierrez & Coates, 2010 (gutierrez2010pcbdesignguidelines pages 17-20) |
| Via-to-pad distance | Minimum pad-to-via clearance in cited 0.5 mm-pitch layout | **72 µm (2.83 mil)**, with an **82 µm (3.2 mil)** trace and a fully mask-covered offset via | Gutierrez & Coates, 2010 (gutierrez2010pcbdesignguidelines pages 11-14, gutierrez2010pcbdesignguidelinesa pages 11-14) |
| Tombstoning | CC0805 result under deliberately asymmetric soldering | Tombstone/lift probability **0.0208 (2.08%)**, highest among the tested packages; increasing one land from **100% toward 250%** of nominal increased lifting moment and risk | Hui, 1996 (hui1996analysisofsurface pages 90-92, hui1996analysisofsurface pages 92-97) |
| Tombstoning | Asymmetric land definition | All **4** tombstones among **195,000** 01005 placements occurred where one land was SMD and the other NSMD—**100% of observed tombstones**, although only four events and a smaller package than 0402–0805 | Chow et al., 2011 (chow2011dfmrulesfor pages 6-9) |
| DFM review | Manufacturing cost committed during design | Approximately **60–80%** of manufacturing cost is determined in design; this supports early review economically but is not itself a measured failure-reduction percentage | Alexander, Srihari & Emerson, 1994 (alexander1994costbasedsurface pages 1-2) |
| DFM review | Test-vehicle assembly defect rates after systematic DFM study | **31 PPM** for 01005 parts (6/195,000) and **408 PPM** for 0201 parts (142/348,000); the study compared pad and spacing variants rather than measuring a before/after review reduction | Chow et al., 2011 (chow2011dfmrulesfor pages 4-6, chow2011dfmrulesfor pages 6-9) |
| DFM/process review | Fabrication-process optimization | Optimized multilayer-board lamination reduced delamination defects by **67%** and improved registration from **±75 µm to ±35 µm**; this concerns fabrication, not assembled-board first-build yield | Havas, 2026 (havas2026enhancingyieldand pages 7-9) |
| Pre-production prediction | Accuracy on five new-order examples | Mean absolute termination-DPMO errors were about **4.9–21.0 DPMO**; predicted total yields were **97.91–100%** versus actual and remained similar with up to **20%** previously unseen components | Miedema, Kortman & Emmanouilidis, 2024 (miedema2024predictingdefectrates pages 5-6, miedema2024predictingdefectrates pages 6-7) |


*Table: Published dimensions and quantitative findings for via-in-pad defects, via spacing, tombstoning, and pre-production DFM. Qualifications distinguish tested results from general design limits and predictive-model accuracy.*

In summary, published evidence strongly supports that for a 4-layer mixed-signal board assembled at a low-cost facility: (1) unfilled via-in-pad can increase solder-joint void area by 2.7–6.8× and should be avoided or mitigated through filling, plugging, or via-offset designs with ≥5 mil trace length to the pad; (2) tombstoning risk is highest for the smallest components (0805 and below) and is directly driven by thermal and pad-geometry asymmetry between component terminals; and (3) systematic DFM review before first build is economically justified given that 60–80% of manufacturing cost is set at design, and DFM-guided assembly can achieve defect rates as low as 31–408 PPM for miniature passives.

References

1. (ghaffarian2014bodyofknowledgea pages 18-22): R Ghaffarian. Body of knowledge (bok) for leadless quad flat no-lead/bottom termination components (qfn/btc) package trends and reliability. Unknown journal, 2014.

2. (ghaffarian2014bodyofknowledge pages 18-22): R Ghaffarian. Body of knowledge (bok) for leadless quad flat no-lead/bottom termination components (qfn/btc) package trends and reliability. Unknown journal, 2014.

3. (gutierrez2010pcbdesignguidelines pages 17-20): K Gutierrez and K Coates. Pcb design guidelines for 0.5 mm package-on-package applications processor, part i. Unknown journal, 2010.

4. (gutierrez2010pcbdesignguidelines pages 14-17): K Gutierrez and K Coates. Pcb design guidelines for 0.5 mm package-on-package applications processor, part i. Unknown journal, 2010.

5. (smetana2011theeffectsof pages 10-21): J Smetana, T Sack, D Love, and C Katzko. The effects of non-filled microvia in pad on pbfree solder joint reliability of bga and qfn packages in accelerated thermal cycling. Unknown journal, 2011.

6. (smetana2011theeffectsof pages 21-26): J Smetana, T Sack, D Love, and C Katzko. The effects of non-filled microvia in pad on pbfree solder joint reliability of bga and qfn packages in accelerated thermal cycling. Unknown journal, 2011.

7. (smetana2011theeffectsof pages 4-10): J Smetana, T Sack, D Love, and C Katzko. The effects of non-filled microvia in pad on pbfree solder joint reliability of bga and qfn packages in accelerated thermal cycling. Unknown journal, 2011.

8. (jacksonUnknownyearmicrocspwaferlevel pages 4-5): J Jackson and A O'Donnell. Microcsp wafer level chip scale package. Unknown journal, Unknown year.

9. (gutierrez2010pcbdesignguidelines pages 11-14): K Gutierrez and K Coates. Pcb design guidelines for 0.5 mm package-on-package applications processor, part i. Unknown journal, 2010.

10. (gutierrez2010pcbdesignguidelinesa pages 11-14): K Gutierrez and K Coates. Pcb design guidelines for 0.5 mm package-on-package applications processor, part i. Unknown journal, 2010.

11. (gutierrez2010pcbdesignguidelines pages 7-11): K Gutierrez and K Coates. Pcb design guidelines for 0.5 mm package-on-package applications processor, part i. Unknown journal, 2010.

12. (conversionUnknownyearassemblingegan®fets pages 2-3): EP CONVERSION. Assembling egan® fets and integrated circuits. Unknown journal, Unknown year.

13. (conversionUnknownyearassemblingegan®fets pages 3-4): EP CONVERSION. Assembling egan® fets and integrated circuits. Unknown journal, Unknown year.

14. (hui1996analysisofsurface pages 73-77): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

15. (illes2020introductiontosurfacemount pages 64-69): Balázs Illés, Olivér Krammer, and Attila Géczy. Introduction to surface-mount technology. ArXiv, pages 1-62, Jan 2020. URL: https://doi.org/10.1016/b978-0-12-818505-6.00001-7, doi:10.1016/b978-0-12-818505-6.00001-7. This article has 16 citations.

16. (hui1996analysisofsurfacea pages 73-77): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

17. (hui1996analysisofsurfacea pages 194-197): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

18. (hui1996analysisofsurface pages 194-197): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

19. (hui1996analysisofsurface pages 92-97): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

20. (hui1996analysisofsurface pages 105-113): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

21. (chow2011dfmrulesfor pages 6-9): J Chow, H McCormick, C Hamilton, and M Berry. Dfm rules for smartphones: an analysis of yield on extremely dense assemblies. Unknown journal, 2011.

22. (hui1996analysisofsurfacea pages 68-73): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

23. (hui1996analysisofsurface pages 68-73): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.

24. (alexander1994costbasedsurface pages 1-2): Mathew Alexander, K. Srihari, and C. Emerson. Cost based surface mount pcb design evaluation. Journal of Electronic Testing, 5:229-238, May 1994. URL: https://doi.org/10.1007/bf00972082, doi:10.1007/bf00972082. This article has 14 citations.

25. (chow2011dfmrulesfor pages 4-6): J Chow, H McCormick, C Hamilton, and M Berry. Dfm rules for smartphones: an analysis of yield on extremely dense assemblies. Unknown journal, 2011.

26. (miedema2024predictingdefectrates pages 5-6): E. Miedema, H. Kortman, and C. Emmanouilidis. Predicting defect rates of printed circuit board assemblies: towards zero defect manufacturing and zero-maintenance strategies. IFAC-PapersOnLine, 58:91-96, Jan 2024. URL: https://doi.org/10.1016/j.ifacol.2024.08.056, doi:10.1016/j.ifacol.2024.08.056. This article has 5 citations and is from a peer-reviewed journal.

27. (miedema2024predictingdefectrates pages 6-7): E. Miedema, H. Kortman, and C. Emmanouilidis. Predicting defect rates of printed circuit board assemblies: towards zero defect manufacturing and zero-maintenance strategies. IFAC-PapersOnLine, 58:91-96, Jan 2024. URL: https://doi.org/10.1016/j.ifacol.2024.08.056, doi:10.1016/j.ifacol.2024.08.056. This article has 5 citations and is from a peer-reviewed journal.

28. (miedema2024predictingdefectrates pages 4-5): E. Miedema, H. Kortman, and C. Emmanouilidis. Predicting defect rates of printed circuit board assemblies: towards zero defect manufacturing and zero-maintenance strategies. IFAC-PapersOnLine, 58:91-96, Jan 2024. URL: https://doi.org/10.1016/j.ifacol.2024.08.056, doi:10.1016/j.ifacol.2024.08.056. This article has 5 citations and is from a peer-reviewed journal.

29. (havas2026enhancingyieldand pages 7-9): Clemens Havas. Enhancing yield and quality in multilayer pcb manufacturing through doe-based process optimization. Unknown journal, Mar 2026. URL: https://doi.org/10.21203/rs.3.rs-9084744/v1, doi:10.21203/rs.3.rs-9084744/v1.

30. (helo1999decisionsupportsystema pages 22-27): F Helo. Decision support system to predict the manufacturing yield of printed circuit board assembly lines. Unknown journal, 1999.

31. (helo1999decisionsupportsystem pages 22-27): F Helo. Decision support system to predict the manufacturing yield of printed circuit board assembly lines. Unknown journal, 1999.

32. (alexander1994costbasedsurface pages 7-8): Mathew Alexander, K. Srihari, and C. Emerson. Cost based surface mount pcb design evaluation. Journal of Electronic Testing, 5:229-238, May 1994. URL: https://doi.org/10.1007/bf00972082, doi:10.1007/bf00972082. This article has 14 citations.

33. (hui1996analysisofsurface pages 90-92): IK Hui. Analysis of surface mount technology solder joints. Unknown journal, 1996.
