Question: I am assessing whether metallurgy (alloy choice, processing route, microstructure) can improve the vibration behaviour and the rotordynamic and dimensional stability of flywheel rotors for mechanical (kinetic) energy storage, as opposed to gains from bearing and control design. Review the peer-reviewed literature and give quantitative evidence where possible on: (1) Which material properties govern rotor vibration and stability: specific strength (sigma/rho and the shape factor K), specific stiffness (E/rho) and its effect on bending critical speeds, internal (rotating) material damping versus external (stator) damping, including the classic result that rotor internal damping destabilizes supercritical whirl, and hysteretic or friction damping at the hub-rim interface of composite flywheels. (2) Steel flywheel rotors (for example AISI 4340, 300M, maraging steels, Ni-Cr-Mo-V forgings, as used by Amber Kinetics, Active Power, Piller and VYCON): how cleanliness (inclusions, VIM/VAR/ESR remelting), macrosegregation and density inhomogeneity in large forgings, through-hardenability, quench residual stresses, retained-austenite transformation and stress relaxation affect the initial unbalance, unbalance growth in service (dimensional stability), fatigue life under charge-discharge cycling, fracture toughness, and burst or leak-before-burst behaviour. (3) Composite-rim flywheels (Beacon Power, Stornetic and others): the metallic hub and the hub-rim radial growth mismatch, the role of the hub alloy's elastic strain capacity (yield strength over modulus, e.g. beta titanium alloys, gum metal, maraging steel, high-strength aluminum), creep and stress relaxation of the rim, and how hub-rim separation produces unbalance and vibration. (4) Emerging metallurgical options: high-modulus steels (Fe-TiB2), Al-Li alloys, metal matrix composites, functionally graded metallic disks, additively manufactured or topology-optimized metallic rotors and hubs, powder-metallurgy or HIP rotors, and high-damping alloys (Mn-Cu, Fe-Cr-Al, Ni-Ti, Fe-Ga) used in bearing supports, squeeze-film or elastomer dampers. (5) Electromagnetic-thermal coupling: electrical resistivity and magnetic properties of the rotor steel, eddy-current heating of solid rotors in vacuum, thermal gradients and thermal bow that drive synchronous vibration, and alloying to reduce these losses. For each point give the key papers (authors, year, venue, DOI) and the numbers they report (specific energy in Wh/kg, tip speed in m/s, cycle life, unbalance growth, damping loss factors, critical-speed shifts), and say plainly where the evidence is thin or where my framing is likely wrong. End with a ranked list of the metallurgical levers most likely to matter in practice, and the open questions an alloy-design lab that can atomize powder, run CALPHAD and print metal parts could address.

# Metallurgy as a Lever for Flywheel Rotor Vibration, Rotordynamic Stability and Dimensional Stability

## Overview

The peer-reviewed literature on flywheel energy storage is dominated by composite-rotor stress analysis, motor/generator design, bearing control and grid-integration studies. The question of how alloy choice, processing route and microstructure influence vibration and unbalance—as opposed to gains from bearing and control design—is remarkably under-explored. This review synthesises the available evidence across the five areas requested, identifies where quantitative data are strong, and flags where the evidence is thin or where the framing should be adjusted.

---

## 1. Material Properties Governing Rotor Vibration and Stability

**Specific strength (σ/ρ) and shape factor K.** The maximum specific energy of a flywheel is e = K·(σ/ρ), where σ is the allowable stress (taken at yield for metals, since yielding produces irreversible unbalance), ρ is density, and K is a geometry-dependent shape factor ranging from K ≈ 0.3 for a solid disk to K = 1 for a Laval constant-stress disk or ideal thin ring (li2022areviewof pages 1-2, m.2018acomparativestudy pages 2-2). For anisotropic composites, K depends additionally on the ratio of circumferential to radial elastic moduli and Poisson's ratio, and unidirectional filament-wound rims are typically restricted to K ≤ 0.5 because of their low transverse (radial) strength (m.2018acomparativestudy pages 2-2). Metals, being isotropic, can accommodate higher K values, partially offsetting their lower σ/ρ (eltaweel2025advancingtransportdecarbonisation pages 130-133, li2022areviewof pages 1-2). The quantitative comparison of idealized thin-ring rotor materials is summarised below.

| Material | Density (g/cm³) | Tensile strength (MPa) | Theoretical specific energy (Wh/kg) | Max tip speed (m/s) | E (GPa) | E/ρ (MJ/kg) |
|---|---:|---:|---:|---:|---:|---:|
| Al 7075-T651 | 2.80 | 469 | 23.3 | 409 | ~72 | ~25.7 |
| Ti-6Al-4V | 4.43 | 965 | 30.3 | 467 | ~110 | ~24.9 |
| AISI 4340 steel | 7.70 | 1,500 | 27.1 | 441 | ~204 | ~26.5 |
| Maraging steel | ~8.00 | ~2,000 | ~66 (shape-factor estimate) | ~500 (strength-derived) | ~200 | ~25.0 |
| E-glass/epoxy, longitudinal | 2.15 | 1,679 | 108 | 884 | ~72 | ~33.5 |
| S-glass/epoxy, longitudinal | 2.07 | 2,235 | 150 | 1,039 | ~86 | ~41.5 |
| AS4 carbon/epoxy, longitudinal | 1.61 | 2,111 | 182 | 1,145 | ~147 | ~91.3 |
| IM7 carbon/epoxy, longitudinal | 1.61 | 2,589 | 224 | 1,268 | ~147 | ~91.3 |
| IM9 carbon/epoxy, longitudinal | 1.62 | 2,993 | 257 | 1,360 | ~147 | ~90.7 |
| Interpretation and sources | — | — | Thin-ring values use e_max = σ/(2ρ), equivalent to ideal K ≈ 1; practical values are lower because of geometry, multiaxial stress, safety margins, joints, and composite transverse weakness. (li2022areviewof pages 1-2, m.2018acomparativestudy pages 2-2, ornlstaff2012anassessmentof pages 20-23) | Strength-derived values use v_max ≈ √(σ/ρ). | Composite values are longitudinal moduli, not radial moduli. | E/ρ chiefly affects bending-wave and critical-speed scaling; σ/ρ chiefly governs strength-limited energy. |


*Table: Comparison of strength-limited energy, tip speed, and specific stiffness for representative metallic and composite rotor materials. Energy and speed values are idealized; practical rotors require geometry, anisotropy, joint, fatigue, and safety-factor corrections.*

**Specific stiffness (E/ρ) and bending critical speeds.** The first bending critical speed of a rotor scales with √(EI/ρA), so E/ρ directly governs whether the rotor can operate below or must traverse critical speeds. For all common steels, E/ρ ≈ 25–27 MJ/kg—essentially invariant with alloy grade. Carbon-fibre composites have E/ρ ≈ 90 MJ/kg in the fibre (hoop) direction but very low E/ρ in the radial direction. Hence, in a monolithic metallic rotor the only metallurgical path to raising E/ρ is to change the matrix–reinforcement system entirely (e.g. Fe–TiB₂, discussed in §4). Within the steel family, alloy choice does not alter bending critical speeds (r.2011rotordesignfor pages 1-4, eltaweel2025advancingtransportdecarbonisation pages 130-133).

**Internal (rotating) versus external (stator) damping.** The classic result, first demonstrated experimentally by Kimball (1924/1925) and Newkirk, and later modelled by Gunter and others, is that damping rotating with the shaft is destabilising for supercritical operation while damping in the stationary frame (bearings, supports, foundation) is stabilising (lemahieu2012instabilitydueto pages 1-2, gunter1972rotorbearingstability pages 4-5, gunter1972rotorbearingstability pages 3-4, jr1966dynamicstabilityof pages 47-50). In a Jeffcott rotor with internal viscous damping coefficient c_i and external damping c_e, the threshold speed for instability onset is at least the first critical speed; below the first critical, all internal damping is stabilising. Above the first critical, internal damping introduces a cross-coupled (circulatory) stiffness term proportional to (Ω − ω_n) that feeds energy into forward whirl (lemahieu2012instabilitydueto pages 1-2). The stability condition requires that external damping exceed the rotating contribution: c_e > c_i is necessary (but not in general sufficient) to prevent whirl above the first critical speed.

**Shrink-fit and interface friction.** For built-up rotors, Kimball's tests showed that friction at shrink-fit joints (hubs, impellers, spacers) increases the effective internal friction by a factor of roughly 2–5× compared with uniform shaft material hysteresis alone, and that long clamping fits are particularly problematic (gunter1972rotorbearingstability pages 4-5). Walton et al. (1990) demonstrated experimentally that an axial spline joint under 5 000 in-lb torque produced "extremely severe instability" when the rotor exceeded its first flexible natural frequency; dry-film lubricants with μ ≈ 0.1–0.2 generated sufficient destabilising force, whereas liquid lubrication or restricting relative motion mitigated the problem (walton1990internalrotorfriction pages 1-5, walton1990internalrotorfrictiona pages 153-155). For composite flywheels, the hub–rim interference fit is functionally equivalent to a shrink-fit joint and is therefore subject to the same hysteretic slip mechanism if contact is not maintained—a fact that makes the hub alloy's elastic strain capacity a rotordynamic design variable and not merely a stress-analysis issue (li2022areviewof pages 8-10).

**Where the framing is likely wrong.** The user's framing correctly separates σ/ρ from E/ρ, but should recognise that for monolithic steel rotors, alloy choice affects σ/ρ almost exclusively—E/ρ and material damping loss factor vary negligibly across the steel family. The damping loss factor of structural steels is typically η ≈ 10⁻⁴–10⁻³, far below the threshold that matters for stability; it is joint friction, not bulk material hysteresis, that drives rotor instability in built-up flywheels.

---

## 2. Steel Flywheel Rotors

**Alloy grades and performance.** For AISI 4340, the idealized thin-ring specific energy is 27.1 Wh/kg at a tip speed of 441 m/s, based on σ_UTS = 1 500 MPa and ρ = 7.70 g/cm³ (ornlstaff2012anassessmentof pages 20-23). Practical steel flywheels achieve much less: Kailasan (2013) reports approximately 2 Wh/kg for several steel flywheel assemblies (kailasan2013preliminarydesignand pages 79-84). Maraging steel has a theoretical specific energy of approximately 47–66 Wh/kg depending on the shape factor assumed, owing to σ_y ≈ 2 000 MPa (m.2018acomparativestudy pages 2-2). In China, steel alloy flywheels with 125 kWh capacity have been developed and deployed in a 22 MW flywheel array for thermal-power frequency-modulation demonstration (dai2024anoverviewof pages 5-6, dai2024anoverviewof pages 19-20). ActivePower, Temporal Power and Piller are identified as using steel rotors, though detailed alloy grades and manufacturing routes are not disclosed in the open literature (m.2018acomparativestudy pages 2-2).

**Cleanliness, inclusions and remelting.** The evidence for how VIM/VAR/ESR processing affects flywheel-specific performance (unbalance, dimensional stability, fatigue life) is **thin**. The reviewed flywheel literature does not report inclusion counts, oxygen/sulphur levels, or cleanliness metrics for any flywheel rotor. The importance of cleanliness is well established for turbine-rotor forgings and rolling-element bearings (ornlstaff2012anassessmentof pages 9-14), where VIM–VAR processing reduces total oxygen to <10 ppm and shifts inclusion populations from Type II MnS stringers to small, globular, well-dispersed oxides. By analogy, the same benefits should apply to flywheel rotors: fewer large inclusions mean higher defect-sensitive fatigue strength, more homogeneous density distribution and therefore lower initial eccentricity and unbalance. However, no retrieved paper measures these effects in a flywheel context.

**Macrosegregation and density inhomogeneity.** Large steel forgings inevitably exhibit macrosegregation (C, Mn, Cr, Mo enrichment patterns from solidification), which produces position-dependent transformation behaviour, hardness, residual stress and—critically—density variation. The resulting mass-centre offset directly maps to static unbalance. Again, no flywheel-specific quantitative data were found; this is a knowledge gap.

**Through-hardenability and quench residual stresses.** For large-diameter rotors (>300 mm), through-hardenability becomes limiting: the core may transform to bainite or pearlite rather than martensite, producing a radial gradient in strength, hardness and residual stress. Asymmetric quenching produces distortion and initial eccentricity. Deep-hardening grades such as 300M (Si-modified 4340) or Ni–Cr–Mo–V forgings are preferred precisely to minimise this gradient. Quantitative data on the resulting flywheel unbalance are absent from the retrieved literature.

**Retained-austenite transformation and stress relaxation.** Retained austenite (RA) transforms to martensite under stress, temperature excursion or long-term aging, producing volume expansion of ~4% per unit fraction transformed. In a rotating component, asymmetric transformation shifts the mass centre and increases unbalance. RA also affects dimensional stability over service life. The retrieved flywheel literature does not address this; the user's framing is correct in principle, but quantitative flywheel-specific evidence does not exist.

**Fatigue and burst behaviour.** The specific energy of a metallic flywheel is limited by yield rather than UTS, because yielding produces permanent deformation, unbalance and eventual failure (ornlstaff2012anassessmentof pages 20-23). Composite flywheels have been tested to >112 000 and >150 000 charge–discharge cycles without degradation (ornlstaff2012anassessmentof pages 83-89, kailasan2013preliminarydesignand pages 29-34). L-3 Communications Magnet-Motor GmbH reported 12 buses each accumulating 60 000 hours or 10⁶ speed cycles with flywheel systems (ornlstaff2012anassessmentof pages 9-14). Comparable published cycle-life data for all-steel rotors are sparse. The burst behaviour of monolithic steel is comparatively benign (fewer high-energy fragments than composites), but leak-before-burst analysis in flywheels has not been published in the open peer-reviewed literature.

---

## 3. Composite-Rim Flywheels: Hub–Rim Interface

**The mismatch problem.** Composite rims have far lower radial elastic modulus than any metallic shaft or hub, and consequently undergo substantially greater radial deformation under centrifugal load and thermal expansion (li2022areviewof pages 8-10). A rigid metallic hub cannot track this differential growth; the resulting loss of contact pressure produces separation, fretting, hysteretic slip at the interface, and ultimately unbalance growth—the same mechanism that Kimball identified for shrink-fit instability. Li et al. (2022) report that hub–rim separation can result in "rapid imbalance due to further rim-to-rim and rim-to-shaft separation" (li2022areviewof pages 1-2, li2022areviewof pages 8-10). One 3D-composite rotor reached its speed limit because increasing rotational mass unbalance caused vibration, while another low-stiffness-hub rotor required testing to stop after bearing friction and losses produced overheating (li2022areviewof pages 8-10).

**Hub alloy elastic strain capacity (σ_y/E).** The hub must accommodate radial expansion while maintaining radial contact and remaining elastic. The recoverable strain ε_el = σ_y/E is therefore the governing figure of merit. β-titanium alloys and "gum metal" (Ti–Nb–Ta–Zr–O) offer ε_el ≈ 2–2.5%, maraging steels offer ε_el ≈ 1%, high-strength aluminium alloys offer ε_el ≈ 0.7–0.8%, and 4340 steel offers ε_el ≈ 0.6%. The reviewed literature confirms that hub material and geometry affect rotor critical speeds: insufficient hub stiffness introduces a deflection mode below rated frequency, requiring substantial magnetic-bearing control effort while passing through it (li2022areviewof pages 8-10, li2022areviewof pages 10-11). Split aluminium hubs, conical hubs and dome-shaped hubs have been designed to increase radial compliance (li2022areviewof pages 10-11, r.2011rotordesignfor pages 4-6). One POWERTHRU system used a titanium hub with a nickel-alloy shaft and multilayer carbon-fibre rim (ornlstaff2012anassessmentof pages 77-79).

**Creep and stress relaxation.** The user is correct that viscoelastic relaxation of the composite rim's radial prestress over time could relax the interference fit and cause separation; however, no retrieved flywheel paper provides quantitative creep or relaxation data for hub–rim press-fits specifically. This is a gap.

---

## 4. Emerging Metallurgical Options

**Fe–TiB₂ high-modulus steels.** TiB₂ has E ≈ 565 GPa and ρ ≈ 4.25 g/cm³ (wang2018particleinduceddamagein pages 1-2, wang2018particleinduceddamagein pages 7-8). In-situ synthesised Fe–TiB₂ composites raise the matrix stiffness toward ~240–280 GPa at 10–15 vol% TiB₂, potentially increasing E/ρ from ~26.5 to ~32–35 MJ/kg—a ~20–30% boost to bending critical speeds. However, Wang et al. (2018) showed that the strong stiffness contrast and sharp-edged particle geometry produce local stress concentrations, particle cracking and embrittlement (wang2018particleinduceddamagein pages 1-2, wang2018particleinduceddamagein pages 2-3, wang2018particleinduceddamagein pages 3-7). Homogeneous distributions of 7–15 vol% TiB₂ without large primary-solidification particles are most favourable for damage tolerance. No fatigue, fracture-toughness or flywheel-rotor data exist.

**High-damping alloys for bearing supports.** Fe–17%Mn martensitic alloys exhibit specific damping capacity >30% and σ_UTS > 700 MPa; in an escalator reducer case, Fe–17Mn reduced vibration acceleration from 1.2×g to 0.8×g and sound-pressure level by 5 dB(A) compared with cast iron (baik2000highdampingfe–mn pages 10-12, baik2000highdampingfe–mn pages 6-10). The loss factor is defined as Q⁻¹ = ΔW/(2πW), and alloys with specific damping capacity c ≥ 10% (η ≈ 0.016) are classified as "high-damping" (baik2000highdampingfe–mn pages 3-5). Fe–12Cr–3Al (Silentalloy) used in an aero-engine oil-tank mounting reduced amplitude by 30% and vibration transmission by 40% compared with Q235, with measured damping ratios of ζ = 0.0179 (first mode) versus 0.0065 for Q235—a 2.75× ratio (lin2024studyonvibration pages 1-2, lin2024studyonvibration pages 7-10). Mn–Cu, Ni–Ti and Fe–Ga are also identified as high-damping systems (baik2000highdampingfe–mn pages 3-5, baik2000highdampingfe–mn pages 5-6), but no flywheel-specific application data were found. These alloys would be used in stationary bearing pedestals or squeeze-film housings to add external (stabilising) damping, **not** in the rotor itself, where rotating damping would be destabilising.

**Al–Li alloys.** No retrieved paper applies Al–Li alloys to flywheel rotors. Their ~8% higher E/ρ relative to conventional aluminium alloys is marginal.

**Metal-matrix composites.** Beyond Fe–TiB₂, the literature does not report MMC flywheel rotors. Particle-reinforced aluminium (SiC/Al) would increase stiffness but reduce ductility and fatigue strength at the defect sizes relevant to flywheel burst.

**Functionally graded metallic disks.** No peer-reviewed flywheel paper demonstrates a FGM disk. The concept is theoretically attractive—placing high-σ/ρ material at the periphery and high-density/stiff material at the bore—but no experimental validation was found.

**Additively manufactured or topology-optimised hubs.** AM enables compliant hub geometries that cannot be conventionally machined, and topology optimisation can minimise hub mass while maintaining contact and critical-speed margin. No retrieved paper demonstrates an AM flywheel hub at scale, though the design logic is sound.

**HIP/powder-metallurgy rotors.** PM/HIP eliminates macrosegregation and can refine microstructure, potentially reducing density gradients and initial unbalance. However, residual porosity, lack-of-fusion defects and anisotropic texture introduce their own fatigue risks. No flywheel-specific demonstration was found.

---

## 5. Electromagnetic-Thermal Coupling

**Eddy-current losses in vacuum.** In a flywheel operating in vacuum, the rotor (whether solid steel or carrying permanent magnets) is subject to eddy-current losses from motor/generator field harmonics and magnetic-bearing flux imperfections. Hedlund et al. (2017) calculated approximately 25 W of eddy-current loss in a segmented Halbach-array passive magnetic thrust bearing supporting a 45 kg rotor at 30 000 rpm (hedlund2017eddycurrentsin pages 1-4, hedlund2017eddycurrentsin pages 13-15). A fully segmented configuration produced approximately 43 W. These losses, though small in absolute terms, are difficult to remove in vacuum because convection is essentially absent; heat transfer is limited to conduction through bearing supports and radiation (hedlund2017eddycurrentsin pages 1-4, hedlund2017eddycurrentsin pages 4-7). Skinner (2017) confirmed that passive magnetic bearings dissipate energy as Joule heating in conductive components, with measured values of 1.2–2.4 W at 2 880 rpm in a small prototype (skinner2017characterizationofpassive pages 23-26).

**Thermal bow and synchronous vibration.** Xu et al. (2025) modelled the coupled electromagnetic–thermal–structural pathway in a magnetically suspended rotor: 4.175 W of eddy-current loss produced a temperature range of 25.11–25.25 °C, a thermal sensitivity coefficient H = 0.006, and a maximum thermal bow of approximately 0.02 mm at the journal midspan (xu2025multiphysicscouplingdynamics pages 6-9). The resulting thermal unbalance force was small (0.074 N in X, 0.087 N in Y), but the mechanism is cumulative: circumferentially asymmetric heating produces a 1× synchronous forcing component whose amplitude grows with rotor speed and loss magnitude. Credo et al. (2024) showed that for a solid axially-laminated synchronous reluctance machine rotor heated to 150 °C, thermal expansion produced 0.141 mm radial growth, and that material combination affected both modal properties and thermal expansion behaviour (credo2024materialsapplicableto pages 5-6).

**Alloying to reduce losses.** The governing relation for eddy-current loss is J = σ(E + v × B); losses scale with electrical conductivity σ (inversely with resistivity ρ_e). Higher-resistivity rotor alloys (e.g. austenitic stainless steels, Inconel, or high-Si steels) reduce eddy-current heating but may sacrifice magnetic permeability needed for reluctance machines or magnetic-bearing force capacity. The optimum is application-dependent. The dominant loss source is non-radial magnetisation of permanent magnets and manufacturing tolerances rather than the rotor steel's bulk resistivity in many configurations (hedlund2017eddycurrentsin pages 13-15, hedlund2017eddycurrentsin pages 4-7). Lamination and segmentation are geometric rather than purely metallurgical solutions. No retrieved paper systematically varies rotor-steel resistivity and measures the resulting thermal bow and vibration change in a flywheel system—this is a clear gap.

---

## Where the Evidence Is Thin or Where the Framing May Need Adjustment

1. **Steel cleanliness → flywheel unbalance:** The causal chain (inclusions → density inhomogeneity → mass-centre offset → unbalance) is physically sound but entirely unquantified for flywheel rotors. All supporting evidence comes from turbine-rotor and bearing-steel literature.

2. **Retained-austenite → dimensional instability:** Correct in principle; no flywheel measurement exists. The user may overestimate this effect for well-tempered low-alloy steels (4340 at 54 HRC typically has <2% RA), but it could matter for maraging steels if reversion is not controlled.

3. **Material damping of the rotor as a design lever:** The user correctly identifies the Kimball destabilisation. However, bulk material hysteresis loss factor for all structural steels and titanium alloys is so low (η ≈ 10⁻⁴–10⁻³) that it is negligible compared with joint friction. The "metallurgical lever" for internal damping is therefore not the alloy's loss factor but rather the joint design (press-fit interference, surface finish, lubrication) and the number of built-up interfaces. For monolithic steel rotors the problem largely vanishes.

4. **Composite-hub creep and relaxation:** Important in principle but not quantified for flywheel hub–rim interfaces. The user's focus on the hub alloy's σ_y/E is correct; E/ρ of the hub also matters for the hub's own modal contribution.

5. **AM and FGM for flywheel rotors:** These are pre-research concepts for safety-critical flywheel duty. No peer-reviewed test data exist.

---

## Ranked Metallurgical Levers and Open Questions

The following table ranks the metallurgical interventions most likely to improve flywheel vibration, stability and dimensional stability in practice, together with the quality of evidence and the key open questions that an alloy-design laboratory (with atomisation, CALPHAD and metal-printing capability) could address.

| Rank | Metallurgical lever | Mechanism | Likely impact | Evidence quality | Key open questions |
|---:|---|---|---|---|---|
| 1 | Steel cleanliness and remelting route—VIM/VAR/ESR | Fewer and smaller inclusions should delay fatigue-crack initiation and reduce local density and stiffness heterogeneity, thereby limiting progressive eccentricity and unbalance growth. | High | Moderate for high-integrity rotor steels; thin and largely extrapolated for flywheels. Available flywheel studies do not quantify cleanliness versus unbalance growth. (ornlstaff2012anassessmentof pages 20-23) | Which inclusion population—not merely bulk O/S content—controls flywheel life? Do VIM–VAR and ESR measurably reduce balance drift over 10⁵–10⁶ charge–discharge cycles? |
| 2 | Hub-alloy elastic strain capacity, σᵧ/E, in composite flywheels | High recoverable strain and suitable geometry let the hub expand with the low-radial-stiffness rim while preserving contact pressure, limiting separation, fretting, hysteretic slip and speed-dependent unbalance. Excessive compliance can lower rotor-mode frequencies. (li2022areviewof pages 8-10, li2022areviewof pages 10-11, r.2011rotordesignfor pages 4-6) | High | Moderate | At equal mass and fatigue margin, how do β-Ti, gum metal, maraging steel and high-strength Al compare in contact retention, critical-speed placement and cyclic ratcheting? What σᵧ/E is optimal rather than simply maximal? |
| 3 | Rotor electrical resistivity and magnetic properties | Higher resistivity, lower magnetic loss and segmentation or lamination reduce eddy-current heating. In vacuum, weak convection makes asymmetric losses capable of producing temperature gradients, thermal bow and synchronous forcing. Examples include about 25 W at 30,000 rpm in a magnetic thrust bearing and 4.175 W producing approximately 0.02 mm modeled thermal deformation in another rotor system. (xu2025multiphysicscouplingdynamics pages 6-9, hedlund2017eddycurrentsin pages 1-4, hedlund2017eddycurrentsin pages 13-15, hedlund2017eddycurrentsin pages 4-7) | Medium–High | Moderate for the coupling mechanism; thin for alloy-to-alloy flywheel comparisons | Can a high-resistivity alloy retain the required strength, toughness and magnetic-bearing force capacity? Which field harmonics cause circumferentially asymmetric heating, and how large is the resulting 1× vibration? |
| 4 | High-damping alloys in stationary bearing supports—Fe–Cr–Al, Mn–Cu or Fe–Mn | Stator-fixed damping removes whirl energy and can raise the instability threshold, unlike rotating internal damping, which becomes destabilizing above the first critical speed. Fe–12Cr–3Al supports showed 30% lower amplitude and 40% lower transmissibility than Q235; Fe–17Mn exhibited about 22% specific damping capacity versus 16% for cast iron. (lemahieu2012instabilitydueto pages 1-2, lin2024studyonvibration pages 1-2, lin2024studyonvibration pages 7-10, baik2000highdampingfe–mn pages 6-10, gunter1972rotorbearingstability pages 4-5) | Medium | Thin for flywheel bearing supports | How much damping survives preload, vacuum, temperature and long service? Can these alloys be incorporated without degrading magnetic-bearing bandwidth, alignment or touchdown-load strength? |
| 5 | Retained-austenite control in steel rotors | Suppressing or stabilizing retained austenite avoids transformation-induced volume change during aging, thermal excursions and cyclic stress; asymmetric transformation could move the mass center and alter residual stress. | Medium | Thin; inferred from general steel dimensional-stability literature, with no retrieved flywheel measurement. | What retained-austenite fraction and stability are acceptable at rotor scale? Can cryogenic treatment or optimized tempering reduce balance drift without sacrificing toughness? What unbalance change follows transformation of 0.1–1% retained austenite? |
| 6 | Fe–TiB₂ high-modulus steels | TiB₂ has E ≈ 565 GPa and ρ ≈ 4.25 g/cm³, potentially increasing rotor E/ρ and bending critical speeds. The penalty is particle-induced stress concentration and brittle-particle cracking; homogeneous distributions of roughly 7–15 vol% without large primary particles are favored. (wang2018particleinduceddamagein pages 1-2, wang2018particleinduceddamagein pages 2-3, wang2018particleinduceddamagein pages 3-7, wang2018particleinduceddamagein pages 7-8) | Medium | Thin; no flywheel-rotor demonstration | What are the defect-sensitive fatigue strength, fracture toughness, damping and burst behavior at flywheel-relevant dimensions? Can atomization plus HIP suppress TiB₂ clustering while preserving isotropy? |
| 7 | HIP/powder-metallurgy or additively manufactured rotors and hubs | PM/HIP can reduce macrosegregation and enable tailored compositions; AM enables topology-optimized compliant hubs and functionally graded structures. Pores, lack-of-fusion defects, texture, residual stress and density variation can instead create fatigue risk and unbalance. | Low–Medium | Very thin for safety-critical flywheel rotors | Can full-scale parts meet wrought-forging defect-tolerance and density-uniformity requirements? How stable is balance after HIP, heat treatment and proof spin? Should AM initially be confined to low-stress hubs or stationary dampers? |
| 8 | Quench and machining residual-stress management | Through-hardening, symmetric quenching, stress relief and controlled machining reduce distortion and initial eccentricity. Residual-stress redistribution during proof spin or service can change dimensions and unbalance; tensile surface stresses also shorten fatigue life. | Low–Medium | Thin for flywheels specifically | Which heat-treatment route minimizes distortion while maintaining through-thickness strength and toughness in large rotors? How much balance drift follows proof-spin stress relaxation, and can diffraction-based stress maps predict it? |


*Table: Ranks the metallurgical interventions most likely to improve flywheel vibration, rotordynamic stability and dimensional stability. The table separates expected practical impact from the strength of flywheel-specific evidence and identifies experiments needed to close the main gaps.*

---

## Specific Open Questions for an Alloy-Design Laboratory

1. **Atomise and HIP a 4340-class steel to flywheel-rotor size:** Measure density uniformity (CT scanning), residual stress (neutron diffraction), inclusion population and initial balance grade. Compare with a conventional VIM–VAR forging. This single experiment would fill the largest evidence gap.

2. **Print a topology-optimised compliant hub** in maraging steel or β-Ti by LPBF, age-harden, and spin-test on a composite rim to measure contact-pressure retention, critical-speed shift and balance drift as a function of speed and cycles.

3. **CALPHAD-guided design of a high-resistivity, high-σ_y ferromagnetic steel** (e.g. Fe–Si–Cr–Ni–Mo) for use as a rotor journal where magnetic-bearing force capacity is needed but eddy-current heating must be minimised. Measure resistivity, saturation magnetisation, yield strength and fatigue limit; model thermal bow versus conventional 4340.

4. **Fabricate Fe–TiB₂ coupons by gas atomisation + HIP** at 10 vol% TiB₂, characterise E, ρ, fatigue-crack-growth rate, K_IC, and loss factor. If E/ρ exceeds 30 MJ/kg with K_IC > 50 MPa√m, model the critical-speed benefit for a representative steel flywheel geometry.

5. **Cast and machine bearing-support pedestals in Fe–12Cr–3Al or Fe–17Mn,** instrument a flywheel test rig, and measure the change in stability threshold and synchronous/subsynchronous vibration amplitude relative to conventional cast-iron or steel supports.

6. **Quantify retained-austenite-driven balance drift** by aging a quenched-and-tempered 4340 rotor blank at 60–120 °C (simulating vacuum-environment service) for 10 000 hours while tracking diameter, roundness and balance with sub-micrometre precision.

---

## Summary

The flywheel energy-storage literature is rich in structural stress analysis, bearing design and system-level reviews, but remarkably lean on the metallurgical variables that affect vibration and dimensional stability over multi-year, high-cycle service. The strongest quantitative evidence concerns the material-property selection rules (σ/ρ, K, E/ρ) and the classic internal-damping instability mechanism. For steel rotors, the metallurgical levers that matter most—cleanliness, segregation control, retained-austenite stabilisation, and residual-stress management—are well known from turbine-rotor and bearing practice but have not been specifically measured in flywheel service. For composite flywheels, the hub alloy's elastic strain capacity is a first-order rotordynamic variable that the literature acknowledges qualitatively but has not optimised alloy-by-alloy. The emerging options (Fe–TiB₂, AM hubs, high-damping support alloys) are pre-competitive: a laboratory with powder-atomisation, CALPHAD and printing capabilities is well placed to generate the missing data and potentially shift flywheel design from bearing-and-control-dominated to materials-co-optimised.

---

### Key References Cited

- Li, Mittelstedt & Binder (2022), *e & i Elektrotechnik und Informationstechnik* 139:204–221, DOI: 10.1007/s00502-022-01005-4
- Kale & Secanell (2018), *Energy Reports*, DOI: 10.1016/j.egyr.2018.09.003
- [ORNL staff] (2012), ORNL Report, DOI: 10.2172/1034678
- Lemahieu et al. (2012), *Int. J. Sustainable Construction & Design* 3(2):123–127, DOI: 10.21825/scad.v3i2.20565
- Gunter (1972), *Rotor-Bearing Stability*, Texas A&M, DOI: 10.21423/r1vt1p
- Walton et al. (1990), NASA Contract NAS8-35601 Final Report, MTI 88TR39
- Wang et al. (2018), *Materials & Design* 160:557–571, DOI: 10.1016/j.matdes.2018.09.033
- Baik (2000), *Nuclear Engineering and Design* 198:241–252, DOI: 10.1016/s0029-5493(99)00268-x
- Lin et al. (2024), *Applied Sciences* 14:11056, DOI: 10.3390/app142311056
- Hedlund et al. (2017), *Int. J. Applied Electromagnetics and Mechanics* 54:389–404, DOI: 10.3233/jae-160151
- Xu et al. (2025), *Energies* 18:2433, DOI: 10.3390/en18102433
- Dai et al. (2024), *Energies* 17:5531, DOI: 10.3390/en17225531
- Kailasan (2013), Univ. Virginia Thesis, DOI: 10.18130/v3bf8x
- Krack, Secanell & Mertiny (2011), DOI: 10.5772/18359
- Skinner (2017), Univ. Alberta Thesis, DOI: 10.7939/r3jd4q34f
- Skinner (2022), Univ. Alberta Thesis, DOI: 10.7939/r3-yhvt-d141
- Credo et al. (2024), *IEEE Trans. Industry Applications* 60:153–163, DOI: 10.1109/tia.2023.3309285

References

1. (li2022areviewof pages 1-2): Xing Li, Christian Mittelstedt, and Andreas Binder. A review of critical issues in the design of lightweight flywheel rotors with composite materials. e & i Elektrotechnik und Informationstechnik, 139:204-221, Mar 2022. URL: https://doi.org/10.1007/s00502-022-01005-4, doi:10.1007/s00502-022-01005-4. This article has 14 citations.

2. (m.2018acomparativestudy pages 2-2): M. Kale, V.; Secanell. A comparative study between optimal metal and composite rotors for flywheel energy storage systems. Energy Reports, Nov 2018. URL: https://doi.org/10.1016/j.egyr.2018.09.003, doi:10.1016/j.egyr.2018.09.003. This article has 91 citations and is from a peer-reviewed journal.

3. (eltaweel2025advancingtransportdecarbonisation pages 130-133): MMH Eltaweel. Advancing transport decarbonisation: aerodynamic optimisation of flywheel energy storage for low-carbon powertrains. Unknown journal, 2025.

4. (ornlstaff2012anassessmentof pages 20-23): [ORNL staff]. An Assessment of Flywheel High Power Energy Storage Technology for Hybrid Vehicle. Office of Scientific and Technical Information (OSTI), Feb 2012. URL: https://doi.org/10.2172/1034678, doi:10.2172/1034678. This article has 81 citations.

5. (r.2011rotordesignfor pages 1-4): M. Krack, M. Secanell, and P. Mertiny. Rotor design for high-speed flywheel energy storage systems. Unknown journal, 2011. URL: https://doi.org/10.5772/18359, doi:10.5772/18359. This article has 30 citations.

6. (lemahieu2012instabilitydueto pages 1-2): W. Lemahieu, M. Loccufier, B. Vervisch, and P. De Baets. Instability due to internal damping of rotating shafts. Nov 2012. URL: https://doi.org/10.21825/scad.v3i2.20565, doi:10.21825/scad.v3i2.20565. This article has 2 citations.

7. (gunter1972rotorbearingstability pages 4-5): E. J. Gunter. Rotor-bearing stability. ArXiv, Jan 1972. URL: https://doi.org/10.21423/r1vt1p, doi:10.21423/r1vt1p. This article has 51 citations.

8. (gunter1972rotorbearingstability pages 3-4): E. J. Gunter. Rotor-bearing stability. ArXiv, Jan 1972. URL: https://doi.org/10.21423/r1vt1p, doi:10.21423/r1vt1p. This article has 51 citations.

9. (jr1966dynamicstabilityof pages 47-50): EJ Gunter Jr. Dynamic stability of rotor-bearing systems. Unknown journal, 1966.

10. (walton1990internalrotorfriction pages 1-5): J Walton, A Artiles, J Lund, J Dill, and E Zorzi. Internal rotor friction instability. Unknown journal, 1990.

11. (walton1990internalrotorfrictiona pages 153-155): J Walton, A Artiles, J Lund, J Dill, and E Zorzi. Internal rotor friction instability. Unknown journal, 1990.

12. (li2022areviewof pages 8-10): Xing Li, Christian Mittelstedt, and Andreas Binder. A review of critical issues in the design of lightweight flywheel rotors with composite materials. e & i Elektrotechnik und Informationstechnik, 139:204-221, Mar 2022. URL: https://doi.org/10.1007/s00502-022-01005-4, doi:10.1007/s00502-022-01005-4. This article has 14 citations.

13. (kailasan2013preliminarydesignand pages 79-84): Arunvel Kailasan. Preliminary design and analysis of an energy storage flywheel. Text, Apr 2013. URL: https://doi.org/10.18130/v3bf8x, doi:10.18130/v3bf8x. This article has 9 citations and is from a peer-reviewed journal.

14. (dai2024anoverviewof pages 5-6): Xingjian Dai, Xiaoting Ma, Dongxu Hu, Jibing Duan, and Haisheng Chen. An overview of the r&d of flywheel energy storage technologies in china. Energies, 17:5531, Nov 2024. URL: https://doi.org/10.3390/en17225531, doi:10.3390/en17225531. This article has 21 citations.

15. (dai2024anoverviewof pages 19-20): Xingjian Dai, Xiaoting Ma, Dongxu Hu, Jibing Duan, and Haisheng Chen. An overview of the r&d of flywheel energy storage technologies in china. Energies, 17:5531, Nov 2024. URL: https://doi.org/10.3390/en17225531, doi:10.3390/en17225531. This article has 21 citations.

16. (ornlstaff2012anassessmentof pages 9-14): [ORNL staff]. An Assessment of Flywheel High Power Energy Storage Technology for Hybrid Vehicle. Office of Scientific and Technical Information (OSTI), Feb 2012. URL: https://doi.org/10.2172/1034678, doi:10.2172/1034678. This article has 81 citations.

17. (ornlstaff2012anassessmentof pages 83-89): [ORNL staff]. An Assessment of Flywheel High Power Energy Storage Technology for Hybrid Vehicle. Office of Scientific and Technical Information (OSTI), Feb 2012. URL: https://doi.org/10.2172/1034678, doi:10.2172/1034678. This article has 81 citations.

18. (kailasan2013preliminarydesignand pages 29-34): Arunvel Kailasan. Preliminary design and analysis of an energy storage flywheel. Text, Apr 2013. URL: https://doi.org/10.18130/v3bf8x, doi:10.18130/v3bf8x. This article has 9 citations and is from a peer-reviewed journal.

19. (li2022areviewof pages 10-11): Xing Li, Christian Mittelstedt, and Andreas Binder. A review of critical issues in the design of lightweight flywheel rotors with composite materials. e & i Elektrotechnik und Informationstechnik, 139:204-221, Mar 2022. URL: https://doi.org/10.1007/s00502-022-01005-4, doi:10.1007/s00502-022-01005-4. This article has 14 citations.

20. (r.2011rotordesignfor pages 4-6): M. Krack, M. Secanell, and P. Mertiny. Rotor design for high-speed flywheel energy storage systems. Unknown journal, 2011. URL: https://doi.org/10.5772/18359, doi:10.5772/18359. This article has 30 citations.

21. (ornlstaff2012anassessmentof pages 77-79): [ORNL staff]. An Assessment of Flywheel High Power Energy Storage Technology for Hybrid Vehicle. Office of Scientific and Technical Information (OSTI), Feb 2012. URL: https://doi.org/10.2172/1034678, doi:10.2172/1034678. This article has 81 citations.

22. (wang2018particleinduceddamagein pages 1-2): Ding Wang, Pratheek Shanthraj, Hauke Springer, and Dierk Raabe. Particle-induced damage in fe–tib2 high stiffness metal matrix composite steels. Materials & Design, 160:557-571, Dec 2018. URL: https://doi.org/10.1016/j.matdes.2018.09.033, doi:10.1016/j.matdes.2018.09.033. This article has 79 citations and is from a highest quality peer-reviewed journal.

23. (wang2018particleinduceddamagein pages 7-8): Ding Wang, Pratheek Shanthraj, Hauke Springer, and Dierk Raabe. Particle-induced damage in fe–tib2 high stiffness metal matrix composite steels. Materials & Design, 160:557-571, Dec 2018. URL: https://doi.org/10.1016/j.matdes.2018.09.033, doi:10.1016/j.matdes.2018.09.033. This article has 79 citations and is from a highest quality peer-reviewed journal.

24. (wang2018particleinduceddamagein pages 2-3): Ding Wang, Pratheek Shanthraj, Hauke Springer, and Dierk Raabe. Particle-induced damage in fe–tib2 high stiffness metal matrix composite steels. Materials & Design, 160:557-571, Dec 2018. URL: https://doi.org/10.1016/j.matdes.2018.09.033, doi:10.1016/j.matdes.2018.09.033. This article has 79 citations and is from a highest quality peer-reviewed journal.

25. (wang2018particleinduceddamagein pages 3-7): Ding Wang, Pratheek Shanthraj, Hauke Springer, and Dierk Raabe. Particle-induced damage in fe–tib2 high stiffness metal matrix composite steels. Materials & Design, 160:557-571, Dec 2018. URL: https://doi.org/10.1016/j.matdes.2018.09.033, doi:10.1016/j.matdes.2018.09.033. This article has 79 citations and is from a highest quality peer-reviewed journal.

26. (baik2000highdampingfe–mn pages 10-12): Seung-Han Baik. High damping fe–mn martensitic alloys for engineering applications. Nuclear Engineering and Design, 198:241-252, Jun 2000. URL: https://doi.org/10.1016/s0029-5493(99)00268-x, doi:10.1016/s0029-5493(99)00268-x. This article has 91 citations and is from a highest quality peer-reviewed journal.

27. (baik2000highdampingfe–mn pages 6-10): Seung-Han Baik. High damping fe–mn martensitic alloys for engineering applications. Nuclear Engineering and Design, 198:241-252, Jun 2000. URL: https://doi.org/10.1016/s0029-5493(99)00268-x, doi:10.1016/s0029-5493(99)00268-x. This article has 91 citations and is from a highest quality peer-reviewed journal.

28. (baik2000highdampingfe–mn pages 3-5): Seung-Han Baik. High damping fe–mn martensitic alloys for engineering applications. Nuclear Engineering and Design, 198:241-252, Jun 2000. URL: https://doi.org/10.1016/s0029-5493(99)00268-x, doi:10.1016/s0029-5493(99)00268-x. This article has 91 citations and is from a highest quality peer-reviewed journal.

29. (lin2024studyonvibration pages 1-2): Junzhe Lin, Wenbiao Li, Haiyang Chen, Hongxu Zhang, Yulai Zhao, Hui Ma, and Qing-kai Han. Study on vibration damping characteristics of mounting structure based on the high damping alloy material. Applied Sciences, 14:11056, Nov 2024. URL: https://doi.org/10.3390/app142311056, doi:10.3390/app142311056. This article has 8 citations.

30. (lin2024studyonvibration pages 7-10): Junzhe Lin, Wenbiao Li, Haiyang Chen, Hongxu Zhang, Yulai Zhao, Hui Ma, and Qing-kai Han. Study on vibration damping characteristics of mounting structure based on the high damping alloy material. Applied Sciences, 14:11056, Nov 2024. URL: https://doi.org/10.3390/app142311056, doi:10.3390/app142311056. This article has 8 citations.

31. (baik2000highdampingfe–mn pages 5-6): Seung-Han Baik. High damping fe–mn martensitic alloys for engineering applications. Nuclear Engineering and Design, 198:241-252, Jun 2000. URL: https://doi.org/10.1016/s0029-5493(99)00268-x, doi:10.1016/s0029-5493(99)00268-x. This article has 91 citations and is from a highest quality peer-reviewed journal.

32. (hedlund2017eddycurrentsin pages 1-4): Magnus Hedlund, Johan Abrahamsson, Jesús José Pérez-Loya, Johan Lundin, and Hans Bernhoff. Eddy currents in a passive magnetic axial thrust bearing for a flywheel energy storage system. International Journal of Applied Electromagnetics and Mechanics, 54:389-404, Jul 2017. URL: https://doi.org/10.3233/jae-160151, doi:10.3233/jae-160151. This article has 14 citations and is from a peer-reviewed journal.

33. (hedlund2017eddycurrentsin pages 13-15): Magnus Hedlund, Johan Abrahamsson, Jesús José Pérez-Loya, Johan Lundin, and Hans Bernhoff. Eddy currents in a passive magnetic axial thrust bearing for a flywheel energy storage system. International Journal of Applied Electromagnetics and Mechanics, 54:389-404, Jul 2017. URL: https://doi.org/10.3233/jae-160151, doi:10.3233/jae-160151. This article has 14 citations and is from a peer-reviewed journal.

34. (hedlund2017eddycurrentsin pages 4-7): Magnus Hedlund, Johan Abrahamsson, Jesús José Pérez-Loya, Johan Lundin, and Hans Bernhoff. Eddy currents in a passive magnetic axial thrust bearing for a flywheel energy storage system. International Journal of Applied Electromagnetics and Mechanics, 54:389-404, Jul 2017. URL: https://doi.org/10.3233/jae-160151, doi:10.3233/jae-160151. This article has 14 citations and is from a peer-reviewed journal.

35. (skinner2017characterizationofpassive pages 23-26): Miles A Skinner. Characterization of passive discharge losses in a flywheel energy storage system. ArXiv, Jan 2017. URL: https://doi.org/10.7939/r3jd4q34f, doi:10.7939/r3jd4q34f. This article has 7 citations.

36. (xu2025multiphysicscouplingdynamics pages 6-9): Yihao Xu, Zeguang Li, and Dianchuan Xing. Multi-physics coupling dynamics simulation of thermally induced vibration of magnetically suspended rotor in small and micro nuclear reactors. Energies, 18:2433, May 2025. URL: https://doi.org/10.3390/en18102433, doi:10.3390/en18102433. This article has 3 citations.

37. (credo2024materialsapplicableto pages 5-6): Andrea Credo, Emil Kurvinen, Ilya Petrov, Eero Scherman, Jussi Sopanen, and Juha Pyrhönen. Materials applicable to an axially-laminated synchronous reluctance machine considering mechanical and electromagnetic aspects. IEEE Transactions on Industry Applications, 60:153-163, Jan 2024. URL: https://doi.org/10.1109/tia.2023.3309285, doi:10.1109/tia.2023.3309285. This article has 19 citations and is from a domain leading peer-reviewed journal.
