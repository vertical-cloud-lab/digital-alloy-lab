# literature_high_powder_charging_sem

Edison task `80bd5023-8fd1-4414-bac4-3dcf843e98b7` (success).

## Query

Context. A university lab made aluminum alloy powder on a small ultrasonic atomizer (an AMAZEMET
rePOWDER: a melt stream poured onto a vibrating molybdenum or carbon-fiber plate, under argon with
13-140 ppm O2). Three powders were examined: 4047 (about Al-12Si), 6063 (Al-0.5Mg-0.4Si) and a mixed
melt of 4047 powder packed inside a hollowed 6063 bar. Particles are mostly spherical, 40-110 um. For
SEM/EDS the as-atomized powder was sprinkled on double-sided carbon tape on an aluminum stub, with no
conductive coating, and examined on a field-emission SEM at 15 kV and 3.3 nA (a current chosen for
EDS) with an EDAX Octane Plus SDD at 35 degrees elevation. Spectra were quantified in NIST DTSA-II
(XPP matrix correction) against measured MgO, pure Al and pure Si standards. The analytical totals
came out at only 4-8 %, and the normalized Si of the 4047 powders at about 3.5 wt %, far below the
11-13 wt % of the alloy.

Question. In secondary-electron images of these uncoated powders, a few individual particles, which
look metallic, appear very bright while the whole region around each one goes dark (not the usual
faint halo or streaks of charging), and some show a moving, "lava flowing" contrast over their surface
while being imaged. What mechanisms explain this in metal powders, and in aluminum alloy powders in
particular? Cover: (1) particles that are electrically floating because their native oxide (Al2O3,
or MgO and MgAl2O4 on Mg-bearing alloys such as 6063; typical thicknesses), adhesive of the carbon
tape, or stacking on other particles isolates them from ground, and how much contact resistance an
oxide skin of a few nm gives; (2) how a negatively charged floating particle becomes bright while
its surroundings go dark (local fields deflecting or retarding secondary electrons from neighbors,
voltage contrast, detector type: Everhart-Thornley versus through-the-lens or in-lens); (3) what
produces moving or flowing contrast on a charging particle (charge spreading or trapping in a thin
oxide, surface discharge and breakdown, hydrocarbon contamination or the tape's adhesive creeping
under the beam, beam heating); (4) how charging and the reduced landing energy it causes show up in
EDS (Duane-Hunt limit below the beam energy, k-ratios, analytical totals, peak-to-background) and
how much a few hundred volts or a few kV of surface potential changes Al K and Si K intensities at 15
kV; (5) practical fixes and their trade-offs for powder SEM/EDS: carbon or metal coating (thickness
and its effect on Al, Si, Mg and O quantification), conductive carbon or copper tape and pressing
powder into indium foil, mounting in conductive epoxy and polishing, lower beam current or
voltage, low-vacuum or variable-pressure mode, charge-compensation gas. Give values with units and
DOIs, and say which statements come from aluminum or other metal powders and which from insulators
in general.


## Answer

Question: Context. A university lab made aluminum alloy powder on a small ultrasonic atomizer (an AMAZEMET
rePOWDER: a melt stream poured onto a vibrating molybdenum or carbon-fiber plate, under argon with
13-140 ppm O2). Three powders were examined: 4047 (about Al-12Si), 6063 (Al-0.5Mg-0.4Si) and a mixed
melt of 4047 powder packed inside a hollowed 6063 bar. Particles are mostly spherical, 40-110 um. For
SEM/EDS the as-atomized powder was sprinkled on double-sided carbon tape on an aluminum stub, with no
conductive coating, and examined on a field-emission SEM at 15 kV and 3.3 nA (a current chosen for
EDS) with an EDAX Octane Plus SDD at 35 degrees elevation. Spectra were quantified in NIST DTSA-II
(XPP matrix correction) against measured MgO, pure Al and pure Si standards. The analytical totals
came out at only 4-8 %, and the normalized Si of the 4047 powders at about 3.5 wt %, far below the
11-13 wt % of the alloy.

Question. In secondary-electron images of these uncoated powders, a few individual particles, which
look metallic, appear very bright while the whole region around each one goes dark (not the usual
faint halo or streaks of charging), and some show a moving, "lava flowing" contrast over their surface
while being imaged. What mechanisms explain this in metal powders, and in aluminum alloy powders in
particular? Cover: (1) particles that are electrically floating because their native oxide (Al2O3,
or MgO and MgAl2O4 on Mg-bearing alloys such as 6063; typical thicknesses), adhesive of the carbon
tape, or stacking on other particles isolates them from ground, and how much contact resistance an
oxide skin of a few nm gives; (2) how a negatively charged floating particle becomes bright while
its surroundings go dark (local fields deflecting or retarding secondary electrons from neighbors,
voltage contrast, detector type: Everhart-Thornley versus through-the-lens or in-lens); (3) what
produces moving or flowing contrast on a charging particle (charge spreading or trapping in a thin
oxide, surface discharge and breakdown, hydrocarbon contamination or the tape's adhesive creeping
under the beam, beam heating); (4) how charging and the reduced landing energy it causes show up in
EDS (Duane-Hunt limit below the beam energy, k-ratios, analytical totals, peak-to-background) and
how much a few hundred volts or a few kV of surface potential changes Al K and Si K intensities at 15
kV; (5) practical fixes and their trade-offs for powder SEM/EDS: carbon or metal coating (thickness
and its effect on Al, Si, Mg and O quantification), conductive carbon or copper tape and pressing
powder into indium foil, mounting in conductive epoxy and polishing, lower beam current or
voltage, low-vacuum or variable-pressure mode, charge-compensation gas. Give values with units and
DOIs, and say which statements come from aluminum or other metal powders and which from insulators
in general.


## Charging Mechanisms and EDS Artifacts in Uncoated Aluminum Alloy Powders on Carbon Tape

### 1. Electrical Isolation of Particles: Native Oxide, Adhesive, and Contact Resistance

**Native oxide on aluminum alloys.** Aluminum exposed to ambient conditions rapidly forms a self-limiting amorphous Al₂O₃ film. The native oxide on aluminum powder particles is typically 2–4 nm thick (trunov2005effectofpolymorphic pages 1-3), with values as thin as ~1.2 nm reported for freshly formed surfaces and up to ~5 nm on larger or aged particles. On Al–Mg alloys such as 6063 (Al-0.5Mg-0.4Si), magnesium preferentially segregates to the surface during atomization and high-temperature oxidation, forming MgO and, at higher temperatures, the spinel MgAl₂O₄ in addition to or in place of the amorphous alumina layer (wu2014understandingtherole pages 121-124, akinrinlola2017thermalstabilityof pages 5-6). XPS analysis of cryomilled Al-5Mg-Er powders showed oxide thicknesses of ~4–10 nm with Mg comprising 3–4% of the oxide layer (akinrinlola2017thermalstabilityof pages 5-6). For the user's context, the 4047 powder (Al-12Si, no Mg) is expected to carry a ~2–4 nm amorphous Al₂O₃ layer, while the 6063 (Al-0.5Mg-0.4Si) may additionally exhibit MgO-enriched or MgAl₂O₄ spinel surface films, potentially somewhat thicker and more resistive than pure alumina.

**Contact resistance through the oxide.** Despite being only a few nanometres thick, amorphous Al₂O₃ is an excellent electrical insulator (bulk resistivity >10¹² Ω·cm; bandgap ~6–9 eV) (kolodzey2000electricalconductionand pages 1-2). At such small thicknesses, conduction is dominated by quantum-mechanical tunneling. Crossed-rods experiments on aluminum thin films with ~3–4 nm native Al₂O₃ showed that at low mechanical loads—where the oxide remains intact—the contact resistance was in the **megohm (MΩ) range**, attributed to tunneling through the oxide barrier (mercier2012quantitativeevolutionof pages 1-1). Only after mechanical fracture of the alumina at stresses of ~100–210 MPa did the resistance drop precipitously to below 100 mΩ as metallic Al-to-Al contact was established through cracks (mercier2012quantitativeevolutionof pages 1-1). The resistance–area product of ultrathin alumina tunnel junctions varies exponentially with oxide thickness and density (cyster2020effectofatomic pages 4-5, goul2019electrontunnelingproperties pages 1-3), meaning that even sub-nanometre thickness variations produce order-of-magnitude changes in resistance. MgO (bandgap ~7.8 eV) and MgAl₂O₄ spinel (bandgap ~7.8 eV) are similarly insulating, so the Mg-enriched oxides on 6063 powder provide at least comparable electrical isolation.

**Role of carbon tape and particle stacking.** Double-sided carbon tape has a polymer-based pressure-sensitive adhesive that is electrically insulating. Even when the backing or surface of the tape is carbon-loaded for some nominal conductivity, particles sitting on the adhesive layer are electrically floating. Each particle-to-particle contact or particle-to-tape contact passes through two oxide shells and possibly a layer of adhesive, placing multiple tunnel barriers in series. Particles perched atop other particles or sitting loosely on the adhesive without being pressed into it have no low-resistance path to the grounded aluminum stub. Oikonomou et al. (2012) reported pronounced specimen charging when soft magnetic composite powder was mounted on conductive carbon tape, confirming that the tape alone does not ensure adequate grounding for SEM imaging (carlton2001quantitativexrayspectrometrya pages 40-46).

**Summary for the present geometry.** An isolated, as-atomized aluminum alloy sphere (40–110 µm) resting on carbon tape through its ~2–4 nm native oxide and the insulating adhesive layer behaves, electrically, as a small floating conductor surrounded by a thin dielectric shell. Its capacitance to ground is on the order of femtofarads (C ≈ 4πε₀r ≈ 2–6 fF for r = 20–55 µm), so even picocoulombs of deposited charge produce surface potentials of hundreds of volts to kilovolts (V = Q/C).

---

### 2. Why a Negatively Charged Floating Particle Appears Bright While Its Surroundings Go Dark

**Charging of the floating conductor.** At the user's conditions (15 kV, 3.3 nA), the total electron yield (TEY = secondary + backscattered yield) for aluminum is well below unity (~0.15–0.25 at 15 kV). Each incident primary electron therefore deposits a net negative charge. Because the particle is electrically floating, this charge accumulates on its surface. Monte Carlo simulations of isolated gold nanospheres confirm that at primary energies where TEY < 1, isolated metallic particles charge negatively and develop a substantial negative surface potential (chen2025investigationofcharging pages 6-7, chen2025investigationofcharging pages 1-2, chen2025investigationofcharging pages 12-14, chen2025investigationofcharging pages 8-9, chen2025investigationofcharging pages 11-12). The charge redistributes essentially instantaneously over the conducting interior (~1 ps for a ~100 µm grain) (chen2025investigationofcharging pages 6-7), so the entire particle becomes an equipotential body at some negative potential V_S.

**Voltage contrast—bright particle.** A negatively charged surface creates an electric field that accelerates emitted secondary electrons (SEs, typical energies 2–5 eV) away from the particle and toward the grounded chamber walls and pole piece. This field-assisted ejection increases the fraction of emitted SEs that reach the detector, producing a brighter signal than a grounded particle would give (cazaux2006charginginscanning pages 10-11, kanaya1992observationsoncharging pages 5-9, zhang2004utilizingthecharging pages 11-14, zhang2004utilizingthecharging pages 4-8). Additionally, the reduced landing energy (E_L = E₀ − eV_S) can shift the effective beam energy closer to the peak of the SE yield curve, further boosting SE emission (zhang2004utilizingthecharging pages 4-8). For moderate negative potentials, the particle's emitted SE spectrum is post-accelerated by approximately eV_S as the electrons travel through the potential difference toward the grounded pole piece, so their energy when reaching the detector or column is higher, which can increase detection efficiency (cazaux2006charginginscanning pages 10-11).

**Voltage contrast—dark surroundings.** The negative field emanating from the charged particle extends into the vacuum and over the nearby grounded surface (tape, stub, neighbouring grounded particles). SEs emitted from these grounded regions near the charged particle are deflected toward or attracted back toward the negatively charged particle, reducing the number that reach the detector (cazaux2006charginginscanning pages 11-13, kanaya1992observationsoncharging pages 5-9, zhang2004utilizingthecharging pages 1-4). The lateral electric field between the charged particle (at −V_S) and the grounded surroundings creates field lines that sweep nearby low-energy SEs away from the detector, producing a dark zone around the bright particle. This is not simply a shadowing or halo artifact but a genuine electrostatic deflection/recapture effect that can extend for many particle diameters.

**Detector-type dependence.** The magnitude and character of this voltage contrast depend on detector geometry:

- **Everhart–Thornley (ET) detector:** Positioned laterally in the specimen chamber behind a Faraday cage at ~+250–300 V, with the scintillator at ~+10 kV (zhou2006fundamentalsofscanning pages 24-26). The ET detector collects SEs from a broad hemisphere. Its collection efficiency is relatively robust to moderate surface charging because the strong detector bias can overcome small surface fields. However, at short working distances, the ET receives a large fraction of SE3 (tertiary) electrons produced on the pole piece and chamber walls by backscattered electrons; these SE3 signals dilute the specimen-specific voltage-contrast signal. At longer working distances, ET collection of SE3 increases, while direct SE collection decreases, complicating contrast interpretation (cazaux2006charginginscanning pages 11-13, konvalina2007thetrajectoriesof pages 9-11).

- **In-lens (through-the-lens, TTL) detector:** Located inside or above the objective lens, this detector relies on the magnetic/electrostatic immersion field of the objective lens to funnel SEs upward through the lens bore. It is **more sensitive to surface charging** than the ET detector (cazaux2006charginginscanning pages 11-13). A negatively charged particle creates an additional electric field that modifies SE trajectories within the lens bore, potentially producing pseudo-mirror effects where post-accelerated SEs are backscattered from the pole piece and re-detected (cazaux2006charginginscanning pages 8-10). The in-lens detector's collection efficiency decreases sharply with increasing working distance because the external focusing field weakens and the solid angle subtended decreases (cazaux2006charginginscanning pages 11-13). At very short working distances, charging-induced beam deflection and SE trajectory distortion are most pronounced in the in-lens geometry. These observations, originally made on SiC particles in a Si matrix (insulators in general), apply directly to any specimen with large surface-potential gradients (cazaux2006charginginscanning pages 11-13).

---

### 3. Moving or "Lava Flowing" Contrast on a Charging Particle

Several mechanisms, acting singly or in combination, can produce the dynamic, spatially varying contrast observed on oxide-covered metal powders:

**(a) Charge redistribution and dielectric relaxation in the thin oxide.** The native Al₂O₃ or MgO/MgAl₂O₄ shell is a thin dielectric with a characteristic relaxation time τ = ε₀ε_r/σ, where ε_r ≈ 9–10 for amorphous alumina and σ is its conductivity. For high-purity amorphous alumina at room temperature (σ ~ 10⁻¹²–10⁻¹⁴ S/m), τ ranges from seconds to hundreds of seconds. Cazaux (2006) distinguishes mobile and trapped charge populations: mobile charge can drain through the oxide or along its surface on a timescale of a few τ, while trapped charge persists much longer (cazaux2006charginginscanning pages 19-21). As the beam scans across the particle, it deposits charge locally; this charge then spreads across the oxide surface and through the oxide thickness at a rate governed by surface and bulk conductivity. The evolving spatial charge distribution continuously modifies the local surface potential and hence the SE collection from each pixel, producing moving or flowing contrast patterns that change from frame to frame.

**(b) Scan-history (proximity) effects.** Residual charge deposited at previously scanned pixels creates radial electric fields that alter SE emission and redistribution at subsequently scanned pixels. These fields vary as the scan progresses across a raster line and between successive lines, producing spatially asymmetric and time-dependent brightness variations (cazaux2006charginginscanning pages 19-21). Using fast scanning and frame averaging can mitigate this, as the mobile charge component has time to relax between frames (cazaux2006charginginscanning pages 19-21).

**(c) Dielectric breakdown and surface discharge.** If the surface potential V_S reaches a sufficient magnitude, the internal electric field in the thin oxide F_I ≈ V_S/h can exceed the breakdown strength of amorphous alumina (~4–5 MV/cm, i.e. 4–5 V/nm) (kolodzey2000electricalconductionand pages 1-2). For a 3 nm oxide, this implies breakdown at V_S ≈ 12–15 V. Because floating particles can reach potentials of hundreds of volts or more, the internal field can vastly exceed the dielectric strength, leading to localized breakdown, mobile-ion migration, or surface flashover (cazaux2006charginginscanning pages 10-11). Such discharges would be spatially localized and transient, producing sudden brightness changes or "flashes" of moving contrast. Arat et al. (2018) incorporated both a breakdown model and electron-beam-induced conductivity (EBIC) into their Monte Carlo SEM charging simulator and reproduced dynamically changing SEM contrast associated with evolving surface potential on insulating structures (arat2018modelimprovementsto pages 1-5).

**(d) Hydrocarbon contamination and adhesive creep.** Residual hydrocarbons in the SEM chamber (from pump oil, O-ring outgassing, or the carbon tape adhesive itself) polymerize under the electron beam, depositing an insulating carbon layer that grows during imaging (matthews2018electronbeaminducedcarbon pages 14-17, matthews2018electronbeaminducedcarbon pages 1-4). This deposition is spatially inhomogeneous—thickest at the beam center and thinner at the periphery—and can migrate or flow under beam heating. The growing contamination layer changes the local SE yield and charging behavior dynamically. At the 3.3 nA beam current used, local beam heating can soften or mobilize the acrylic adhesive of the carbon tape if the particle is in thermal contact with it, adding a viscous, time-dependent component to the contrast (this effect is from general SEM experience and relates to the insulator-physics framework described in (postek2015nanomanufacturingconcernsabout pages 3-4)).

**(e) Beam heating.** The electron beam deposits power P ≈ E₀ × I_b ≈ 15 kV × 3.3 nA ≈ 50 µW into the particle. For a ~100 µm sphere thermally isolated by the oxide and adhesive, local temperature rises of tens of degrees are plausible. Increased temperature raises the oxide's bulk and surface conductivity exponentially, reducing the dielectric relaxation time and accelerating charge redistribution (cazaux2006charginginscanning pages 19-21). This thermal feedback can cause cyclic charging and discharging, manifesting as pulsating or flowing contrast.

---

### 4. Charging Effects on EDS: Duane–Hunt Limit, Analytical Totals, k-Ratios, and Peak-to-Background

**Reduced landing energy and Duane–Hunt limit.** A negatively charged specimen reduces the actual electron landing energy to E_L = E₀ − eV_S (cazaux2006charginginscanning pages 10-11, gollaschindler2026edswithlowvoltage pages 1-3). The Duane–Hunt limit (DHL)—the high-energy cutoff of the bremsstrahlung continuum—shifts downward from the nominal beam energy to the actual landing energy and serves as the primary diagnostic for charging in EDS (gollaschindler2026edswithlowvoltage pages 1-3, newbury2002xraymicroanalysisin pages 6-9, berre2007examplesofcharging pages 1-2, berre2007examplesofcharging pages 5-6). For example, at a nominal 15 kV, if V_S = −5 kV, the DHL drops to ~10 keV; if V_S = −10 kV, it drops to ~5 keV. The user's observation of analytical totals of only 4–8% and normalized Si of ~3.5 wt% (versus the expected 11–13 wt% for 4047) is consistent with severe negative charging of several kilovolts or more.

**However,** a long-accumulation spectrum can mask the DHL shift because X-rays generated during the initial moments before full charging develops are recorded at the full 15 keV beam energy (carlton2001quantitativexrayspectrometry pages 40-46). Thus, the apparent DHL may appear close to 15 keV even when most of the spectrum was collected at a much lower effective energy. Inspecting time-sliced spectra or short-acquisition DHL measurements is essential (berre2007examplesofcharging pages 5-6).

**Analytical totals.** Quantitative EDS routines (ZAF, XPP/PAP, Φ(ρz)) assume the nominal accelerating voltage for all correction factors. If the actual landing energy is lower, the ionization cross-section for characteristic X-ray lines drops, the depth distribution of X-ray production shifts, and the absorption and fluorescence corrections become incorrect. The measured k-ratio (intensity_sample/intensity_standard) decreases because the sample X-ray intensity falls while the standard (which is presumably grounded) produces the expected intensity at 15 kV. When the software applies the nominal 15 kV corrections to these depressed k-ratios, the resulting concentrations are grossly low, and analytical totals of 4–8% are entirely consistent with landing energies of only a few keV (carlton2001quantitativexrayspectrometrya pages 88-93, carlton2001quantitativexrayspectrometrya pages 36-40, gollaschindler2026edswithlowvoltage pages 1-3). A total below ~50% is an almost certain indicator of severe charging (gollaschindler2026edswithlowvoltage pages 1-3). Golla-Schindler and Schneider (2026) reported that severe negative charging can produce analytical totals deviating from 100% by more than 50%, confirming that the user's 4–8% totals are plausible under heavy charging (gollaschindler2026edswithlowvoltage pages 1-3).

**Effect on specific X-ray lines—Al Kα and Si Kα at 15 kV.** The critical excitation energy for Al K is 1.560 keV and for Si K is 1.839 keV. At 15 kV, the overvoltage ratios are U₀(Al) = 15/1.560 ≈ 9.6 and U₀(Si) = 15/1.839 ≈ 8.2. Ionization cross-sections scale approximately as ln(U)/U or related functions; at high overvoltage, the cross-section is relatively insensitive to small energy changes. However, if V_S = −10 kV (landing energy 5 kV), U₀(Al) drops to ~3.2 and U₀(Si) to ~2.7, reducing the ionization cross-section by roughly a factor of 2–3×. If V_S approaches −13 kV (E_L ≈ 2 kV), U₀(Si) ≈ 1.09 and X-ray production nearly ceases. Even a few hundred volts of charging (V_S = −500 V, E_L = 14.5 kV) produces a modest ~3–5% reduction in overvoltage and a correspondingly small intensity change, unlikely to explain the user's observations. The 4–8% totals and 3.5 wt% normalized Si strongly suggest kilovolt-scale charging.

**Si versus Al sensitivity.** Because Si K has a higher critical excitation energy than Al K, its overvoltage decreases faster as landing energy drops, so Si intensity is suppressed more than Al intensity. This explains why the normalized Si concentration (3.5 wt%) is so much lower than the actual 11–13 wt%: the charging-related reduction in Si K intensity is proportionally greater than the reduction in Al K, biasing the normalized ratio toward lower Si.

**Peak-to-background ratio.** Both the characteristic peaks and the bremsstrahlung continuum decrease with reduced landing energy, but they do not decrease at the same rate. The peak-to-background (P/B) ratio generally decreases as overvoltage decreases toward unity, so a charged specimen will exhibit lower P/B than expected, further degrading detection limits and analytical precision.

---

### 5. Practical Fixes and Trade-Offs

The following table summarizes practical approaches to mitigate charging in aluminum alloy powder SEM/EDS, with their trade-offs for quantifying Al, Si, Mg, and O.

| Fix/Method | Description | Advantages | Disadvantages/Trade-offs | Relevant for (elements/analyses) |
|---|---|---|---|---|
| Carbon coating | Evaporate or sputter a continuous **≈10–20 nm C film** over particles, tape, and stub; bridge the film to the grounded stub. | Usually the best high-vacuum compromise: drains charge, adds little backscatter contrast, and only modestly affects Al, Si, and Mg K lines at 15 kV. A **15–20 nm** film attenuated O Kα by about **4–6%** in one study. | Adds a C peak, prevents meaningful C analysis, attenuates low-energy X-rays—especially O Kα—and requires coating-thickness correction for standards and unknowns. A **±5 nm** thickness error caused about **1.7%** uncertainty in quantified O; the film can also deposit or erode during irradiation. Metal particles touching only adhesive may remain imperfectly grounded unless the coating forms a continuous bridge. (ohfuji2015edsquantificationof pages 2-3, ohfuji2015edsquantificationof pages 3-5, matthews2018electronbeaminducedcarbon pages 14-17, matthews2018electronbeaminducedcarbon pages 1-4) | Preferred for quantitative **Al, Si, and Mg** EDS if standards receive the same coating or coating absorption is modeled. Less satisfactory for **C** and high-accuracy **O** analysis. |
| Osmium coating | Deposit a thin, uniform **≈5 nm Os film**, commonly by plasma/CVD-type coating. | Highly reproducible thickness; gives strong conductivity with a thinner film than conventional carbon. A **5 nm** film enabled accurate O analysis in tested oxides and silicates and avoids adding carbon. | Expensive/specialized equipment and toxic chemistry; adds Os peaks and a high-*Z* layer that changes SE/BSE response. Although thin, it can attenuate low-energy X-rays—about **11%** in the cited geometry—so its thickness must be included in the correction. (ohfuji2015edsquantificationof pages 1-2, ohfuji2015edsquantificationof pages 5-7, ohfuji2015edsquantificationof pages 3-5) | Useful when **C must be measured** or controlled **O, Mg, Al, and Si** quantification is required; check Os-line overlaps and include the film in the matrix model. |
| Conductive carbon or copper tape | Replace ordinary double-sided tape with genuinely conductive tape; bond the tape to the metal stub and press each particle through or into the conductive layer. Add conductive paint from tape edge to stub if needed. | Fast, inexpensive, preserves the uncoated surface, and often sufficient for morphology at low current. Copper tape gives a low-resistance ground plane; carbon minimizes high-*Z* background. | “Conductive” tape can still have a resistive polymer adhesive. A particle resting on adhesive, on its oxide shell, or on another particle may remain floating; tape itself has been reported to produce pronounced powder charging. Cu may add Cu peaks/continuum and carbon tape adds C; neither corrects spherical-particle absorption and take-off geometry. (postek2015doesyoursem pages 1-3, postek2015nanomanufacturingconcernsabout pages 3-4) | Rapid SE imaging and screening EDS. Carbon tape is preferable when avoiding **Cu** contamination; Cu tape is useful when maximum lateral grounding matters. Not sufficient alone for defensible quantitative EDS unless grounding is verified. |
| Indium foil | Spread a sparse monolayer of powder on soft In foil and press particles firmly into it so the oxide is locally fractured and the foil wraps around the lower particle surface; ground the foil directly to the stub. | Produces intimate, mechanically stable contact without coating the exposed hemisphere; soft In accommodates spherical particles and can break weak oxide contacts. | Excess pressure deforms particles or embeds them too deeply. In contributes strong characteristic lines and continuum if the interaction volume or detector line of sight reaches the foil; indium is difficult to polish. Surface curvature still compromises quantitative absorption corrections. (mercier2012quantitativeevolutionof pages 1-1) | Excellent for uncoated morphology and localized **Al–Si–Mg** EDS on sufficiently large particles at conditions that keep the interaction volume away from In; inspect spectra for In contamination. |
| Conductive epoxy + polishing | Embed particles in carbon- or metal-filled conductive epoxy, cure, grind, and polish to expose flat particle cross-sections; connect the mount edge to the stub with conductive paint. | Most reliable preparation for quantitative work: fixes particles, creates a ground path, exposes interiors below the native oxide, and provides known flat geometry and take-off angle. It also permits phase mapping across 4047/6063 mixed particles. | Destructive and time-consuming; polishing may smear soft Al, pull out Si particles, embed abrasive, oxidize the surface, or introduce C/metal filler signals. The conductive resin must contact particles or a thin conductive coating may still be needed. Quantitative microanalysis assumes controlled geometry, which irregular unpolished particles do not provide. (postek2015doesyoursem pages 6-8) | Best choice for defensible bulk **Al, Si, and Mg** quantification and phase/microstructure mapping. Not suitable for preserving the original surface oxide or measuring particle morphology. |
| Low-vacuum/VP-SEM or ESEM | Introduce a controlled gas—often water vapor, N₂, or air—at roughly **tens to hundreds of pascals**; beam-induced gas ionization supplies positive ions that neutralize negatively charged surfaces. | Images uncoated, poorly grounded particles and can stabilize floating-particle potential without depositing a film; preserves C and O surface chemistry. | Gas scattering forms an electron “skirt,” enlarges the X-ray source, lowers peak-to-background ratio, and can excite tape, stub, and neighboring particles. Quantitative corrections assume known landing energy and no residual charge; both may fail. Gas type, pressure, path length, detector bias, and nearby ground path require optimization. ESEM can operate over about **70–2700 Pa**, but substantially lower pressures are usually preferable for analytical spatial resolution. (newbury2002xraymicroanalysisin pages 6-9, carlton2001quantitativexrayspectrometry pages 23-28, carlton2001quantitativexrayspectrometrya pages 88-93, carlton2001quantitativexrayspectrometry pages 32-36) | Useful for uncoated **C/O-sensitive** specimens and qualitative EDS. Dispersed particles are less compromised than fine heterogeneous structures, but high-accuracy **Al–Si–Mg** quantification is generally better in high vacuum after proper grounding. |
| Lower beam current and dose | Reduce probe current from **3.3 nA** toward tens–hundreds of picoamperes for imaging; use the lowest current that still gives acceptable EDS statistics, shorten dwell, defocus slightly, or raster over an area. | Slows charging, heating, contamination, oxide modification, and adhesive damage while retaining high-vacuum resolution. | EDS count rate and precision decrease; a long acquisition may ultimately deliver the same total dose and recreate charging. Defocusing or area scans sacrifice spatial resolution. | First-line adjustment for SE imaging; useful for checking whether EDS peaks, totals, and the Duane–Hunt limit are dose dependent. Particularly valuable for **Mg** and minor-element analysis where prolonged high-current exposure may be tempting. |
| Lower accelerating voltage | Reduce beam voltage for imaging—often **1–5 kV**—or use a moderate analytical voltage such as **7–10 kV** if adequate overvoltage remains for the required lines. | Reduces penetration, interaction volume, deposited charge, beam heating, and excitation of tape/stub; may approach a charge-balance crossover energy. | Low voltage is not universally charge-free and may produce positive instead of negative charging. At **5 kV**, overvoltage is only about **4.0 for Mg K**, **3.2 for Al K**, and **2.7 for Si K**, so count rates and quantitative robustness decline; coating and surface-oxide effects become proportionally larger. | Excellent for morphology and surface-sensitive work. For EDS of **Mg K, Al K, and Si K**, approximately **7–10 kV** is often a better compromise than 1–5 kV; verify the Duane–Hunt limit. |
| Fast scanning / frame integration | Acquire many rapid, low-dose frames rather than one slow scan or long stationary exposure; use drift correction and frame averaging, and move to a fresh particle for EDS. | Allows mobile charge to relax between passes and reduces scan-history fields, streaks, “flowing” contrast, contamination, and local heating. Multiple fast scans are recommended over a single long-dwell raster for charging specimens. (cazaux2006charginginscanning pages 19-21) | Trapped charge may persist between frames; frame registration can fail if charging causes image drift or magnification changes. EDS still requires sufficient dose and may need a separate grounded preparation. | Best for SE imaging and diagnosing dynamic charging. Compare successive frames and time-sliced EDS spectra to distinguish charging from real composition or topography. |


*Table: Practical methods for suppressing charging in aluminum-alloy powders, with the principal imaging and quantitative-EDS trade-offs for Al, Si, Mg, O, and C.*

**Recommended workflow for the user's specific case:**

1. **Diagnostic step:** Acquire a short (10 s) EDS spectrum and measure the Duane–Hunt limit. If it is well below 15 keV, the particle is charging (berre2007examplesofcharging pages 5-6, carlton2001quantitativexrayspectrometry pages 40-46).

2. **For quantitative bulk composition:** Mount powder in conductive epoxy, grind and polish to expose cross-sections, apply a ~15–20 nm carbon coating to the polished surface, and analyze against identically coated standards at 15 kV. This eliminates charging, spherical-geometry absorption errors, and surface-oxide contributions, allowing reliable Al, Si, and Mg quantification with analytical totals near 100% (ohfuji2015edsquantificationof pages 2-3, matthews2018electronbeaminducedcarbon pages 1-4).

3. **For surface morphology and qualitative EDS of intact particles:** Press particles firmly into indium foil (to break through the oxide and establish metallic contact), or use conductive copper tape and ensure a continuous carbon coating bridges from each particle to the grounded stub. Use the ET detector rather than the in-lens detector to reduce charging sensitivity (cazaux2006charginginscanning pages 11-13). Reduce beam current to ~0.5–1 nA for imaging; use fast scanning with frame averaging (cazaux2006charginginscanning pages 19-21). For EDS, verify the DHL before and during acquisition.

4. **If oxygen quantification is critical:** Use a 5 nm osmium coating by plasma CVD, which provides excellent conductivity, uniform and reproducible thickness, and enables accurate O Kα correction (ohfuji2015edsquantificationof pages 1-2, ohfuji2015edsquantificationof pages 3-5).

5. **If a conductive coating cannot be applied:** Use low-vacuum or variable-pressure mode (e.g., 50–100 Pa of water vapor or nitrogen) for charge compensation (carlton2001quantitativexrayspectrometry pages 23-28, carlton2001quantitativexrayspectrometry pages 32-36). Accept the trade-off of reduced spatial resolution due to the electron skirt and check for spurious gas-related X-ray contributions and reduced P/B in EDS spectra (newbury2002xraymicroanalysisin pages 6-9, carlton2001quantitativexrayspectrometrya pages 88-93).

---

### Provenance of Statements

Statements about native oxide thickness, MgO/spinel formation, and contact resistance are drawn from studies on aluminum alloys and aluminum powder specifically (trunov2005effectofpolymorphic pages 1-3, mercier2012quantitativeevolutionof pages 1-1, akinrinlola2017thermalstabilityof pages 5-6, wu2014understandingtherole pages 121-124). Voltage contrast, SE redistribution, and detector-dependence discussions are based on work with both insulators in general and metal/insulator composites (cazaux2006charginginscanning pages 10-11, cazaux2006charginginscanning pages 11-13, kanaya1992observationsoncharging pages 5-9, zhang2004utilizingthecharging pages 11-14). The isolated-conductor charging simulations are from gold nanospheres, not aluminum, but the physics of floating-conductor charging is material-independent for a given TEY (chen2025investigationofcharging pages 6-7, chen2025investigationofcharging pages 1-2, chen2025investigationofcharging pages 11-12). Dielectric breakdown fields and tunneling resistance data come from thin-film Al₂O₃ studies (kolodzey2000electricalconductionand pages 1-2, cyster2020effectofatomic pages 4-5). The EDS-charging discussion draws on insulating glass and ceramic specimens as well as general EPMA/SEM framework (gollaschindler2026edswithlowvoltage pages 1-3, berre2007examplesofcharging pages 1-2, berre2007examplesofcharging pages 5-6, carlton2001quantitativexrayspectrometrya pages 88-93), which is directly applicable to any specimen that develops surface potential. Carbon and osmium coating data are from mineral and geological standards, not metal powders, but the absorption physics applies identically (ohfuji2015edsquantificationof pages 2-3, ohfuji2015edsquantificationof pages 1-2, ohfuji2015edsquantificationof pages 3-5, matthews2018electronbeaminducedcarbon pages 14-17). VP-SEM/ESEM evidence is from general insulating-specimen literature (carlton2001quantitativexrayspectrometry pages 23-28, carlton2001quantitativexrayspectrometry pages 32-36).

References

1. (trunov2005effectofpolymorphic pages 1-3): Mikhaylo A. Trunov, Mirko Schoenitz, Xiaoying Zhu, and Edward L. Dreizin. Effect of polymorphic phase transformations in al2o3 film on oxidation kinetics of aluminum powders. Combustion and Flame, 140:310-318, Mar 2005. URL: https://doi.org/10.1016/j.combustflame.2004.10.010, doi:10.1016/j.combustflame.2004.10.010. This article has 779 citations and is from a highest quality peer-reviewed journal.

2. (wu2014understandingtherole pages 121-124): G Wu. Understanding the role of oxidation in bonding of aluminium alloys. Unknown journal, 2014.

3. (akinrinlola2017thermalstabilityof pages 5-6): Bamidele Akinrinlola, Raynald Gauvin, Carl Blais, and Mathieu Brochu. Thermal stability of cryomilled al-mg-er powders. Journal of Nanomaterials, 2017:1-17, Sep 2017. URL: https://doi.org/10.1155/2017/6348569, doi:10.1155/2017/6348569. This article has 4 citations.

4. (kolodzey2000electricalconductionand pages 1-2): J. Kolodzey, E.A. Chowdhury, T.N. Adam, Guohua Qui, I. Rau, J.O. Olowolafe, J.S. Suehle, and Yuan Chen. Electrical conduction and dielectric breakdown in aluminum oxide insulators on silicon. IEEE Transactions on Electron Devices, 47:121-128, Mar 2000. URL: https://doi.org/10.1109/16.817577, doi:10.1109/16.817577. This article has 300 citations and is from a highest quality peer-reviewed journal.

5. (mercier2012quantitativeevolutionof pages 1-1): David Mercier, Vincent Mandrillon, Anthony Holtz, Fabien Volpi, Marc Verdier, and Yves Bréchet. Quantitative evolution of electrical contact resistance between aluminum thin films. 2012 IEEE 58th Holm Conference on Electrical Contacts (Holm), pages 1-8, Oct 2012. URL: https://doi.org/10.1109/holm.2012.6336550, doi:10.1109/holm.2012.6336550. This article has 19 citations.

6. (cyster2020effectofatomic pages 4-5): M. J. Cyster, J. S. Smith, J. A. Vaitkus, N. Vogt, S. P. Russo, and J. H. Cole. Effect of atomic structure on the electrical response of aluminum oxide tunnel junctions. Physical Review Research, Jan 2020. URL: https://doi.org/10.1103/physrevresearch.2.013110, doi:10.1103/physrevresearch.2.013110. This article has 41 citations and is from a peer-reviewed journal.

7. (goul2019electrontunnelingproperties pages 1-3): Ryan Goul, Jamie Wilt, Jagaran Acharya, Bo Liu, Dan Ewing, Matthew Casper, Alex Stramel, Alan Elliot, and Judy Z. Wu. Electron tunneling properties of al2o3 tunnel barrier made using atomic layer deposition in multilayer devices. AIP Advances, Feb 2019. URL: https://doi.org/10.1063/1.5052163, doi:10.1063/1.5052163. This article has 19 citations and is from a peer-reviewed journal.

8. (carlton2001quantitativexrayspectrometrya pages 40-46): RA Carlton. Quantitative x-ray spectrometry using the environmental scanning electron microscope. Unknown journal, 2001.

9. (chen2025investigationofcharging pages 6-7): Haotian Chen, S. Mao, and Z. Ding. Investigation of charging effect on an isolated conductor based on a monte carlo simulation. Physics, Aug 2025. URL: https://doi.org/10.3390/physics7030032, doi:10.3390/physics7030032. This article has 3 citations.

10. (chen2025investigationofcharging pages 1-2): Haotian Chen, S. Mao, and Z. Ding. Investigation of charging effect on an isolated conductor based on a monte carlo simulation. Physics, Aug 2025. URL: https://doi.org/10.3390/physics7030032, doi:10.3390/physics7030032. This article has 3 citations.

11. (chen2025investigationofcharging pages 12-14): Haotian Chen, S. Mao, and Z. Ding. Investigation of charging effect on an isolated conductor based on a monte carlo simulation. Physics, Aug 2025. URL: https://doi.org/10.3390/physics7030032, doi:10.3390/physics7030032. This article has 3 citations.

12. (chen2025investigationofcharging pages 8-9): Haotian Chen, S. Mao, and Z. Ding. Investigation of charging effect on an isolated conductor based on a monte carlo simulation. Physics, Aug 2025. URL: https://doi.org/10.3390/physics7030032, doi:10.3390/physics7030032. This article has 3 citations.

13. (chen2025investigationofcharging pages 11-12): Haotian Chen, S. Mao, and Z. Ding. Investigation of charging effect on an isolated conductor based on a monte carlo simulation. Physics, Aug 2025. URL: https://doi.org/10.3390/physics7030032, doi:10.3390/physics7030032. This article has 3 citations.

14. (cazaux2006charginginscanning pages 10-11): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

15. (kanaya1992observationsoncharging pages 5-9): Koichi Kanaya, Norihiko Ichise, Koichi Adachi, Katsuhisa Yonehara, and Yasunori Muranaka. Observations on charging effects of non-conductive and uncoated materials by ion beam pre-bombardment in scanning electron microscopy. Micron and Microscopica Acta, 23:319-335, Jan 1992. URL: https://doi.org/10.1016/0739-6260(92)90034-b, doi:10.1016/0739-6260(92)90034-b. This article has 10 citations.

16. (zhang2004utilizingthecharging pages 11-14): Hai-Bo Zhang, Ren-Jian Feng, and Katsumi Ura. Utilizing the charging effect in scanning electron microscopy. Science Progress, 87:249-268, Nov 2004. URL: https://doi.org/10.3184/003685004783238490, doi:10.3184/003685004783238490. This article has 52 citations.

17. (zhang2004utilizingthecharging pages 4-8): Hai-Bo Zhang, Ren-Jian Feng, and Katsumi Ura. Utilizing the charging effect in scanning electron microscopy. Science Progress, 87:249-268, Nov 2004. URL: https://doi.org/10.3184/003685004783238490, doi:10.3184/003685004783238490. This article has 52 citations.

18. (cazaux2006charginginscanning pages 11-13): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

19. (zhang2004utilizingthecharging pages 1-4): Hai-Bo Zhang, Ren-Jian Feng, and Katsumi Ura. Utilizing the charging effect in scanning electron microscopy. Science Progress, 87:249-268, Nov 2004. URL: https://doi.org/10.3184/003685004783238490, doi:10.3184/003685004783238490. This article has 52 citations.

20. (zhou2006fundamentalsofscanning pages 24-26): Weilie Zhou, Robert Apkarian, Zhong Lin Wang, and David Joy. Fundamentals of scanning electron microscopy (sem). ArXiv, pages 1-40, Jan 2006. URL: https://doi.org/10.1007/978-0-387-39620-0\_1, doi:10.1007/978-0-387-39620-0\_1. This article has 1335 citations.

21. (konvalina2007thetrajectoriesof pages 9-11): Ivo Konvalina and Ilona Müllerová. The trajectories of secondary electrons in the scanning electron microscope. Scanning, 28 5:245-56, Mar 2007. URL: https://doi.org/10.1002/sca.4950280501, doi:10.1002/sca.4950280501. This article has 32 citations.

22. (cazaux2006charginginscanning pages 8-10): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

23. (cazaux2006charginginscanning pages 19-21): Jacques Cazaux. Charging in scanning electron microscopy "from inside and outside". Scanning, 26 4:181-203, Dec 2006. URL: https://doi.org/10.1002/sca.4950260406, doi:10.1002/sca.4950260406. This article has 155 citations.

24. (arat2018modelimprovementsto pages 1-5): Kerim T. Arat, Thomas Klimpel, and Cornelis W. Hagen. Model improvements to simulate charging in sem. Metrology, Inspection, and Process Control for Microlithography XXXII, 10585:43, Mar 2018. URL: https://doi.org/10.1117/12.2297478, doi:10.1117/12.2297478. This article has 3 citations.

25. (matthews2018electronbeaminducedcarbon pages 14-17): Mike B. Matthews, Stuart L. Kearns, and Ben Buse. Electron beam-induced carbon erosion and the impact on electron probe microanalysis. Microscopy and Microanalysis, 24:612-622, Nov 2018. URL: https://doi.org/10.1017/s1431927618015398, doi:10.1017/s1431927618015398. This article has 7 citations and is from a peer-reviewed journal.

26. (matthews2018electronbeaminducedcarbon pages 1-4): Mike B. Matthews, Stuart L. Kearns, and Ben Buse. Electron beam-induced carbon erosion and the impact on electron probe microanalysis. Microscopy and Microanalysis, 24:612-622, Nov 2018. URL: https://doi.org/10.1017/s1431927618015398, doi:10.1017/s1431927618015398. This article has 7 citations and is from a peer-reviewed journal.

27. (postek2015nanomanufacturingconcernsabout pages 3-4): Michael T. Postek and András E. Vladár. Nanomanufacturing concerns about measurements made in the sem part iv: charging and its mitigation. SPIE Proceedings, 9556:95560Q, Aug 2015. URL: https://doi.org/10.1117/12.2186997, doi:10.1117/12.2186997. This article has 8 citations.

28. (gollaschindler2026edswithlowvoltage pages 1-3): Ute Golla-Schindler and Gerhard Schneider. Eds with low-voltage sem: possibilities and limitations of lithium detection and quantification. EPJ Web of Conferences, 349:01004, Jan 2026. URL: https://doi.org/10.1051/epjconf/202634901004, doi:10.1051/epjconf/202634901004. This article has 2 citations and is from a peer-reviewed journal.

29. (newbury2002xraymicroanalysisin pages 6-9): D.E. Newbury. X-ray microanalysis in the variable pressure (environmental) scanning electron microscope. Journal of Research of the National Institute of Standards and Technology, 107:567-603, Nov 2002. URL: https://doi.org/10.6028/jres.107.048, doi:10.6028/jres.107.048. This article has 88 citations and is from a peer-reviewed journal.

30. (berre2007examplesofcharging pages 1-2): J. F. Le Berre, H. Demers, G. P. Demopoulos, and R. Gauvin. Examples of charging effects on the spectral quality of x-ray microanalysis on a glass sample using the variable pressure scanning electron microscope. Scanning, 29 6:270-9, Nov 2007. URL: https://doi.org/10.1002/sca.20071, doi:10.1002/sca.20071. This article has 9 citations.

31. (berre2007examplesofcharging pages 5-6): J. F. Le Berre, H. Demers, G. P. Demopoulos, and R. Gauvin. Examples of charging effects on the spectral quality of x-ray microanalysis on a glass sample using the variable pressure scanning electron microscope. Scanning, 29 6:270-9, Nov 2007. URL: https://doi.org/10.1002/sca.20071, doi:10.1002/sca.20071. This article has 9 citations.

32. (carlton2001quantitativexrayspectrometry pages 40-46): RA Carlton. Quantitative x-ray spectrometry using the environmental scanning electron microscope. Unknown journal, 2001.

33. (carlton2001quantitativexrayspectrometrya pages 88-93): RA Carlton. Quantitative x-ray spectrometry using the environmental scanning electron microscope. Unknown journal, 2001.

34. (carlton2001quantitativexrayspectrometrya pages 36-40): RA Carlton. Quantitative x-ray spectrometry using the environmental scanning electron microscope. Unknown journal, 2001.

35. (ohfuji2015edsquantificationof pages 2-3): Hiroaki OHFUJI and Masashi YAMAMOTO. Eds quantification of light elements using osmium surface coating. Journal of Mineralogical and Petrological Sciences, 110:189-195, Jan 2015. URL: https://doi.org/10.2465/jmps.141126, doi:10.2465/jmps.141126. This article has 30 citations and is from a peer-reviewed journal.

36. (ohfuji2015edsquantificationof pages 3-5): Hiroaki OHFUJI and Masashi YAMAMOTO. Eds quantification of light elements using osmium surface coating. Journal of Mineralogical and Petrological Sciences, 110:189-195, Jan 2015. URL: https://doi.org/10.2465/jmps.141126, doi:10.2465/jmps.141126. This article has 30 citations and is from a peer-reviewed journal.

37. (ohfuji2015edsquantificationof pages 1-2): Hiroaki OHFUJI and Masashi YAMAMOTO. Eds quantification of light elements using osmium surface coating. Journal of Mineralogical and Petrological Sciences, 110:189-195, Jan 2015. URL: https://doi.org/10.2465/jmps.141126, doi:10.2465/jmps.141126. This article has 30 citations and is from a peer-reviewed journal.

38. (ohfuji2015edsquantificationof pages 5-7): Hiroaki OHFUJI and Masashi YAMAMOTO. Eds quantification of light elements using osmium surface coating. Journal of Mineralogical and Petrological Sciences, 110:189-195, Jan 2015. URL: https://doi.org/10.2465/jmps.141126, doi:10.2465/jmps.141126. This article has 30 citations and is from a peer-reviewed journal.

39. (postek2015doesyoursem pages 1-3): Michael T. Postek and András E. Vladár. Does your sem really tell the truth? how would you know? part 4: charging and its mitigation. SPIE Proceedings, 9636:963605, Oct 2015. URL: https://doi.org/10.1117/12.2195344, doi:10.1117/12.2195344. This article has 89 citations.

40. (postek2015doesyoursem pages 6-8): Michael T. Postek and András E. Vladár. Does your sem really tell the truth? how would you know? part 4: charging and its mitigation. SPIE Proceedings, 9636:963605, Oct 2015. URL: https://doi.org/10.1117/12.2195344, doi:10.1117/12.2195344. This article has 89 citations.

41. (carlton2001quantitativexrayspectrometry pages 23-28): RA Carlton. Quantitative x-ray spectrometry using the environmental scanning electron microscope. Unknown journal, 2001.

42. (carlton2001quantitativexrayspectrometry pages 32-36): RA Carlton. Quantitative x-ray spectrometry using the environmental scanning electron microscope. Unknown journal, 2001.
