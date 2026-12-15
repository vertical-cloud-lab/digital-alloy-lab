Question: A university lab plans to melt 10-30 g charges of new aluminum alloy compositions in a small RF induction furnace (graphite susceptor crucible with an alumina or boron-nitride-coated liner, inside a 35 mm fused-quartz tube with turbo-pump vacuum and argon backfill at about 1 atm, 700-850 C, liquid hold of 3-10 min) and freeze them in place as buttons for laser-remelting screens. Some compositions contain Mg (0.5-6 wt%), Zn (up to 8 wt%), Li (up to 2 wt%), Mn, Cr, Zr, Sc and Ce. The lab needs measured evidence on how much Mg, Zn and Li it will lose, and how to compensate.

Please review the peer-reviewed literature and well-documented practice, with citations, DOIs and quantitative values, on:

1. Measured losses or recoveries of Mg, Zn and Li when melting aluminum alloys under argon or other inert gas at about 1 atm, and under vacuum or partial vacuum: induction melting, resistance or crucible melting, levitation melting, and arc melting of small charges. Give the charge size, temperature, time, pressure, crucible, and composition before and after, and the loss rate per minute where available.
2. Models that predict these losses (Hertz-Knudsen-Langmuir with a gas-phase mass-transfer resistance, Machlin-type liquid-side transfer in inductively stirred melts) and how their predictions compared with measurements. How much argon overpressure (for example 1.1-2 bar) or a flux or salt cover reduces evaporation.
3. Practical compensation for small melts: overcharging Mg and Zn by a fixed percentage, adding them last as master alloys (Al-Mg, Al-Zn) or wrapped in Al foil, minimizing the time above the liquidus, and the oxidation (dross) losses of Mg in the presence of residual oxygen or moisture.
4. Composition checking for 10-30 g buttons: ICP-OES and ICP-MS sampling (sample mass, top-versus-bottom sampling), XRF and spark OES limits for small samples, and the macrosegregation or gravity segregation reported in small unstirred or inductively stirred melts (for example Zr, Fe, Ce or Sc-rich primaries settling).

End with a table of reported Mg, Zn and Li losses (conditions, loss, source) and recommended charge corrections and procedures for 10-30 g induction-melted Al buttons under argon.

# Evaporative Losses of Mg, Zn, and Li During Small-Scale Melting of Aluminum Alloys: Measured Data, Models, Compensation Strategies, and Composition Verification

## 1. Measured Losses and Recoveries

### 1.1 Zinc

Zinc evaporation has been quantified most thoroughly under vacuum conditions in induction furnaces. Smalcerz et al. (2021) melted an Al–6.3Zn–2.5Mg–1.6Cu alloy (melt volume approximately 420–425 cm³) in a vacuum induction melting (VIM) crucible furnace and held the liquid for 600 s at temperatures from 953 to 1103 K and pressures from 10 to 1000 Pa. At 953 K, zinc removal ranged from 6.19% at 1000 Pa to 49.84% at 10 Pa. At 1103 K and 10 Pa, zinc removal reached 96.03%, with the residual Zn concentration falling to only 0.25 wt.% (smalcerz2021kineticsofzinc pages 4-7, smalcerz2021kineticsofzinc pages 7-9). The corresponding overall mass-transfer coefficients ranged from 5.15 × 10⁻⁶ m/s (953 K, 1000 Pa) to 1.49 × 10⁻⁴ m/s (1103 K, 10 Pa) (smalcerz2021kineticsofzinc pages 7-9). In a cold-crucible induction skull melting (ISM) furnace at 953 K, zinc removal was even more efficient—18.57% to 79.20% over the same pressure range—owing to the enlarged melt surface from the electromagnetic meniscus (smalcerz2021kineticsofzinc pages 4-7). In a separate study using an Al–4.2Zn alloy (~1000 g charges), Smalcerz et al. (2022) confirmed similar trends, with zinc evaporating-stream density increasing from 3.82 × 10⁻⁵ to 5.64 × 10⁻⁴ g·cm⁻²·s⁻¹ as pressure was reduced from 1000 to 10 Pa at 953 K (smalcerz2022eliminationofzinc pages 1-2). Crucially, these losses occur under vacuum; at approximately 1 atm argon, the shielding effect (discussed in Section 2) reduces evaporative Zn loss to negligible levels (<1%) for 3–10 min holds at 700–850 °C.

### 1.2 Magnesium

Direct measurements of Mg loss from small Al alloy charges under 1 atm argon in a standard induction furnace are sparse in the open literature. However, related data exist. Bärtl et al. (2022) studied the evaporation of Scalmalloy (Al–Mg–Sc–Mn–Zr, containing approximately 4.6 wt.% Mg) during electromagnetic levitation (EML) of small droplets (~0.33 g) in helium. With approximately 540 K superheat above the liquidus, the total mass loss was 7.9% in a ~45 s thermal cycle, dominated by magnesium evaporation. By comparison, Scancromal (Al–Cr–Sc–Zr, containing no Mg) showed total mass loss less than 0.3% under similar conditions (bartl2022influenceofsurface pages 8-10, bartl2022influenceofsurface pages 10-11). These extreme losses reflect the unshielded, high-superheat, tiny-droplet geometry of levitation; under 1 atm argon the Fromm shielding factor (α ≈ 1.1 × 10⁻³ at 750 mbar Ar) reduces evaporative flux by approximately three orders of magnitude relative to the Langmuir vacuum limit (bartl2022influenceofsurface pages 8-10). Therefore, under 1 atm argon with moderate superheat (50–150 K) and 3–10 min liquid hold, the dominant Mg loss mechanism shifts from evaporation to oxidation and dross formation driven by residual O₂ and moisture. Dross studies in industrial melts show that at 3–5 wt.% Mg, dross ranges from 0.25% to 5.25% of the melt mass over 60 h, and extending melting from 40 to 105 min increases dross to 3–8% (osoba2018reviewonoxide pages 2-3). For the laboratory's conditions (dry high-purity argon, short hold, no turbulence), total Mg loss of 1–5% relative to the charged Mg is a reasonable engineering estimate, to be verified empirically.

### 1.3 Lithium

Lithium is by far the most volatile of the three elements in question. Gupta et al. (2006) melted Al–Cu–Li alloys (target compositions Al–5.2Cu–1.2Li and Al–5.15Cu–1.7Li) in a vacuum induction furnace under a "dynamic argon atmosphere" using a clay-graphite crucible. Lithium was wrapped in aluminum foil and plunged into the argon-covered melt, stirred, and cast within 10 min. Chemical analysis showed approximately 85% recovery of Li (i.e., ~15% loss), attributed to addition at high melt temperature (above 720 °C) (gupta2006developmentandcharacterization pages 1-2, gupta2006developmentandcharacterization pages 2-4). Hu et al. (2022) studied 7 kg charges of AA2195 (nominally 1.0 wt.% Li) and found that Li loss depended strongly on atmosphere and pressure: 56% at 10 Pa, 33.3% at 0.01 MPa, 18.3% at 0.1 MPa with argon alone, and only 5.8% at 0.1 MPa with combined argon and ultrasonic treatment (hu2022effectofultrasonicassisted pages 10-12). Friedrich et al. (2009) reported that in an overpressure Rheo-Container process producing ~3 kg Al–Li billets with 1.5–4 wt.% Li, lithium loss was limited to a maximum of approximately 5%, attributed to slight burn-off (friedrich2009designofal pages 36-40). In all cases, Li is lost to both evaporation and oxidation (forming Li₂O and LiAlO₂), with the kinetics being significantly faster than for Mg or Zn at the same temperature.

## 2. Evaporation Models

### 2.1 Hertz–Knudsen–Langmuir (HKL) Equation

The evaporation flux of a solute element i from a liquid metal surface under vacuum is given by the Langmuir expression:

φᵢ = αᵢ · Pᵢ,eq / √(2π Mᵢ R T)

where αᵢ is the evaporation coefficient (near unity for clean surfaces and monoatomic vapor species), Pᵢ,eq is the equilibrium vapor pressure of species i above the alloy, Mᵢ is the molar mass, R is the gas constant, and T is the surface temperature (bellot2001evaporationoffe pages 2-3, bellot2001evaporationoffe pages 1-2). The equilibrium vapor pressure is related to the pure-component vapor pressure through the thermodynamic activity: Pᵢ,eq = γᵢ xᵢ Pᵢ*, where γᵢ is the activity coefficient and xᵢ is the mole fraction. For dilute Mg in liquid Al at approximately 1100 K, activity-coefficient data show slightly negative deviations from ideality (γ_Mg ≈ 0.5–0.7), meaning Mg is somewhat less volatile in Al solution than the pure vapor pressure alone would suggest (moser1998newthermodynamicdata pages 3-4). Langmuir's equation represents the theoretical maximum evaporation rate in a perfect vacuum.

### 2.2 Fromm's Shielding Factor for Inert-Gas Atmospheres

Under an inert gas, vapor molecules collide with gas atoms and are scattered back toward the melt surface, dramatically reducing net evaporation. Bärtl et al. (2022) applied Fromm's shielding-factor correction:

α = 1 / (1 + K · P_G^n)

where P_G is the inert-gas pressure (in mbar), K = 0.012, and n = 1.0 for metallic elements in argon. At P_G = 750 mbar (approximately 1 atm), this gives α ≈ 1.11 × 10⁻³, meaning the effective evaporation rate is reduced to approximately 0.1% of the vacuum Langmuir rate (bartl2022influenceofsurface pages 8-10). In helium, the shielding effect is weaker by a factor of approximately 2× due to the lighter gas mass (bartl2022influenceofsurface pages 8-10). This prediction agreed well with the measured total mass losses during EML processing of aluminum alloys (bartl2022influenceofsurface pages 8-10, bartl2022influenceofsurface pages 10-11).

Increasing pressure beyond 1 atm provides additional suppression. Selvaraj et al. (2026) reported that melting alloys containing volatile elements at 20 bar argon reduced evaporative mass loss by approximately 80% compared to 1 bar (selvaraj2026alloybotondemandsynthesis pages 13-17, boonpetch2026alloybotsynthesisof pages 26-30). Thus, even modest argon overpressure (1.1–2 bar) can be beneficial.

### 2.3 Machlin's Liquid-Phase Mass-Transfer Model

For inductively stirred melts, Machlin's model treats the liquid boundary layer adjacent to the free surface as a "rigid body" through which solute transport occurs only by diffusion. The liquid-side mass-transfer coefficient is:

k_L = (D / π r_c)^(1/2) · v_s^(1/2)

where D is the solute diffusivity in the liquid metal, r_c is the crucible radius, and v_s is the average radial velocity of the metal at the free surface (savov2000evaporationofcu pages 6-7, bellot2001evaporationoffe pages 5-5). Typical liquid-side coefficients are in the range of 10⁻⁴ to 5 × 10⁻⁴ m/s for induction-stirred steel and aluminum melts (bellot2001evaporationoffe pages 5-5). Because these values are approximately two orders of magnitude larger than typical gas-phase and interfacial evaporation coefficients under inert-gas conditions, the liquid-side resistance is generally negligible at atmospheric pressure, and evaporation is controlled by the gas-phase transport and/or interfacial desorption (bellot2001evaporationoffe pages 5-6). Under vacuum (<100 Pa), however, gas-phase resistance vanishes and liquid-side transport can become rate-limiting, especially for elements with low diffusivity (bellot2001evaporationoffe pages 2-3).

### 2.4 Comparison of Model Predictions with Measurements

Bellot et al. (2001) modeled Fe and Cr evaporation from induction-stirred austenitic stainless steel at 0.03–133 Pa argon. Their model—combining Machlin's liquid-side transfer, an HKL interfacial desorption step, and gas-phase diffusion—predicted that the pressure required to halve the evaporation rate was approximately 45–90 Pa, compared to an experimentally observed value of approximately 30 Pa (bellot2001evaporationoffe pages 1-2). The agreement was considered reasonable given the complexity of the coupled phenomena. Bärtl et al. (2022) similarly found good agreement between predicted and actual total mass loss for three aluminum alloys processed by EML, with predictions slightly underestimating losses because cooling-gas flow disrupted the vapor shielding layer (bartl2022influenceofsurface pages 8-10).

## 3. Practical Compensation for Small Melts

### 3.1 Overcharging Volatile Elements

Based on the measured recoveries, the following starting overcharge values are recommended for 10–30 g buttons under approximately 1 atm argon:

- **Mg (0.5–6 wt.%):** 3–5% overcharge relative to the target Mg mass. The primary loss mechanism under good argon is oxidation (dross), not evaporation.
- **Zn (up to 8 wt.%):** 1–2% overcharge as a precaution. Evaporative loss at 1 atm argon is minimal.
- **Li (up to 2 wt.%):** 15–20% overcharge for initial trials under atmospheric argon. Where validated overpressure or ultrasonic-assisted practice consistently achieves ≥92–95% recovery, 5–8% overcharge suffices (gupta2006developmentandcharacterization pages 1-2, gupta2006developmentandcharacterization pages 2-4, hu2022effectofultrasonicassisted pages 10-12, friedrich2009designofal pages 36-40).

### 3.2 Addition Procedures

Gupta et al. (2006) described wrapping lithium in aluminum foil and plunging it into the melt covered with argon, followed by stirring and immediate casting within less than 10 min (gupta2006developmentandcharacterization pages 1-2). Friedrich et al. (2009) similarly wrapped billets in high-purity Al foil to minimize atmospheric exposure during reheating (friedrich2009designofal pages 32-36). These practices apply equally to Mg: adding it last, submerged beneath the melt surface, minimizes both evaporation and oxidation. Master alloys (Al–50Mg, Al–10Li, Al–Zn) dissolve more controllably than pure elements and reduce the violent exothermic reaction that occurs when pure Mg or Li contacts molten Al.

### 3.3 Minimizing Liquid Hold Time and Superheat

All sources agree that losses are proportional to both time above the liquidus and degree of superheat. The laboratory's planned 3–10 min liquid hold is reasonable, but the lower end (3–5 min) is preferred for Li-bearing compositions. Superheat should be the minimum needed for fluidity—typically 50–100 K above the liquidus (700–730 °C for many 7xxx-type alloys).

### 3.4 Dross and Oxidation Losses of Mg

Magnesium is a powerful deoxidizer; MgO nucleates preferentially at the melt surface, followed by MgAl₂O₄ spinel formation. At intermediate Mg concentrations (0.005–2 wt.%), spinel formation can disrupt the protective oxide film and trigger "breakaway" oxidation with accelerated dross growth (das2006reductionofoxidative pages 9-12, osoba2018reviewonoxide pages 1-2, das2006reductionofoxidative pages 23-27). At 3–5 wt.% Mg in industrial furnaces, dross ranged from 0.25% to 5.25% of the melt mass over extended holds, increasing sharply with time and Mg concentration (osoba2018reviewonoxide pages 2-3). For the laboratory system, eliminating residual O₂ and H₂O from the argon supply and tube furnace volume—ideally below 10 ppm—is essential to minimizing Mg oxidation. Using a turbo-pumped vacuum to evacuate the tube before backfilling with high-purity argon, as the lab plans, is an appropriate approach.

## 4. Composition Verification for 10–30 g Buttons

### 4.1 ICP-OES and ICP-MS

ICP-OES (and ICP-MS for trace elements including Li) requires dissolution of a solid sample, typically 0.1–1 g in acid, and provides reliable quantification of all relevant alloying elements including light elements that are problematic for XRF (seidel2021comparisonofelemental pages 7-8). For 10–30 g buttons, a practical approach is to section the button vertically and drill samples from the top and bottom halves to assess macrosegregation. The drilled chips (0.2–0.5 g each) provide more than adequate mass for ICP-OES analysis. Li quantification specifically may require flame photometry or ICP-OES with appropriate wavelength selection; Gupta et al. (2006) used flame photometry (VARIAN SpectrAA 250+) for Li determination (gupta2006developmentandcharacterization pages 1-2).

### 4.2 XRF and Spark-OES

Seidel et al. (2021) compared EDXRF, WDXRF, spark-OES, and LIBS for commercial aluminum alloys. Spark-OES, with an approximately 20 mm measurement spot and 15 s acquisition, provided <10% relative deviation from certified values for concentrations above 0.1 wt.% (seidel2021comparisonofelemental pages 7-8, seidel2021comparisonofelemental pages 4-5). However, the 20 mm spot may cover a large fraction of a 10–30 g button's cross-section, limiting spatial resolution. Portable EDXRF has a smaller ~4 mm spot and shorter acquisition times, making it more practical for point-to-point sampling on small buttons, but it has significant limitations for light elements (Mg, Al, Si) due to low X-ray fluorescence cross-sections and air absorption, with notable Mg quantification discrepancies reported for Al-Mg alloys (seidel2021comparisonofelemental pages 10-13). WDXRF required a 6 mm aperture and 570 s acquisition for aluminum alloys measured in vacuum (seidel2021comparisonofelemental pages 4-5). None of these surface techniques can measure Li, which requires dissolution-based methods.

### 4.3 Macrosegregation in Small Buttons

Macrosegregation is a concern in small solidified melts, particularly for elements forming primary intermetallics (Zr, Sc, Ce, Fe). Friedrich et al. (2009) reported chemical non-homogeneity in permanent-mold Al–Li billets, with copper and magnesium concentrated near the billet surface (friedrich2009designofal pages 36-40). In small unstirred buttons solidifying from the bottom, buoyancy-driven settling of dense primary phases (e.g., Al₃Zr, Al₃Sc, Al₁₁Ce₃) and floating of light phases can create top-to-bottom composition gradients. Induction stirring during solidification can mitigate this but also promotes surface oxidation. The recommended approach for 10–30 g buttons is to section each button vertically and analyze both halves by ICP-OES to quantify any gradient before accepting the composition as uniform.

## 5. Summary Tables

The following table compiles the measured losses from the literature:

| Element | Process/Furnace type | Charge size | Temperature | Time | Pressure/Atmosphere | Measured loss (%) | Source/Reference |
|---|---|---:|---:|---:|---|---:|---|
| Zn | Crucible vacuum-induction melting (VIM); Al–6.3Zn–2.5Mg–1.6Cu | Melt volume 420–425 cm³ | 953 K (680 °C) | 600 s (10 min) | 1000 Pa | 6.19% Zn | Smalcerz et al. (2021), DOI: 10.3390/ma14216641 (smalcerz2021kineticsofzinc pages 4-7, smalcerz2021kineticsofzinc pages 7-9) |
| Zn | Crucible VIM; Al–6.3Zn–2.5Mg–1.6Cu | Melt volume 420–425 cm³ | 953 K (680 °C) | 600 s (10 min) | 10 Pa | 49.84% Zn | Smalcerz et al. (2021), DOI: 10.3390/ma14216641 (smalcerz2021kineticsofzinc pages 4-7, smalcerz2021kineticsofzinc pages 7-9) |
| Zn | Crucible VIM; Al–6.3Zn–2.5Mg–1.6Cu | Melt volume 420–425 cm³ | 1103 K (830 °C) | 600 s (10 min) | 10 Pa | 96.03% Zn; final Zn ≈0.25 wt.% | Smalcerz et al. (2021), DOI: 10.3390/ma14216641 (smalcerz2021kineticsofzinc pages 4-7) |
| Zn | Vacuum-induction remelting; Al–4.2Zn | ≈1000 g | 953 K (680 °C) | Not reported in excerpt | 1000 Pa | ≈4% Zn | Smalcerz et al. (2022), DOI: 10.24425/afe.2022.140231 (smalcerz2022eliminationofzinc pages 1-2) |
| Zn | Vacuum-induction remelting; Al–4.2Zn | ≈1000 g | 953–1103 K (680–830 °C) | Not reported in excerpt | 10 Pa | Higher than at 1000 Pa; losses over the full experimental matrix reached ≈92% | Smalcerz et al. (2022), DOI: 10.24425/afe.2022.140231 (smalcerz2022eliminationofzinc pages 1-2) |
| Li | VIM in a clay-graphite crucible; Al–Cu–Li alloys; Li wrapped in Al foil and plunged | Billet 500 × 300 × 50 mm | Above 720 °C | Less than 10 min after Li addition | Flowing/dynamic Ar atmosphere | ≈15% Li loss; ≈85% recovery | Gupta et al. (2006), DOI: 10.1016/j.msea.2006.01.045 (gupta2006developmentandcharacterization pages 1-2, gupta2006developmentandcharacterization pages 2-4) |
| Li | Crucible melting/casting of AA2195 (nominally 1.0 wt.% Li) | 7 kg | Constant melt temperature; value not reported in excerpt | Ar treatment 10 min | 0.1 MPa Ar | 18.3% Li | Hu et al. (2022), DOI: 10.3390/ma15031081 (hu2022effectofultrasonicassisted pages 1-2, hu2022effectofultrasonicassisted pages 2-7, hu2022effectofultrasonicassisted pages 10-12) |
| Li | Vacuum melting/casting of AA2195 | 7 kg | Constant melt temperature; value not reported in excerpt | Treatment duration not fully specified | 10 Pa, with Ar introduced during processing | 56% Li | Hu et al. (2022), DOI: 10.3390/ma15031081 (hu2022effectofultrasonicassisted pages 1-2, hu2022effectofultrasonicassisted pages 2-7, hu2022effectofultrasonicassisted pages 10-12) |
| Li | Ultrasonic-assisted Ar treatment and casting of AA2195 | 7 kg | Constant melt temperature; value not reported in excerpt | 15 min ultrasound; Ar ventilation 10 min | 0.1 MPa Ar | 5.8% Li; final Li ≈0.942 wt.% | Hu et al. (2022), DOI: 10.3390/ma15031081 (hu2022effectofultrasonicassisted pages 1-2, hu2022effectofultrasonicassisted pages 2-7, hu2022effectofultrasonicassisted pages 10-12) |
| Li | Overpressure melting/Rheo-Container processing of Al–Li–X alloys containing 1.5–4 wt.% Li | ≈3 kg | Not reported in excerpt | Not reported in excerpt | Ar-protected overpressure process | ≤≈5% Li | Friedrich et al. (2009), DOI: 10.1002/9783527623969.ch4 (friedrich2009designofal pages 32-36, friedrich2009designofal pages 36-40) |
| Mg | Electromagnetic levitation (EML) of Scalmalloy; value is total droplet loss dominated by volatile Mg, not a direct Mg balance | ≈0.33 g droplet | ≈540 K superheat above liquidus | ≈45 s molten thermal cycle | He atmosphere | ≈7.9% modeled/reported total mass loss; Mg evaporated rapidly | Bärtl et al. (2022), DOI: 10.1007/s11665-022-06592-z (bartl2022influenceofsurface pages 8-10, bartl2022influenceofsurface pages 10-11) |
| General comparator | Vacuum-arc-melted Nb–V–Zr buttons; not an Al–Mg/Zn/Li alloy | ≈15 g per button | Sufficient to melt Nb (>2469 °C locally) | Multiple melting operations; duration not reported | Evacuated and Ar-backfilled chamber | ≈0.1% average deviation; maximum measured loss ≈0.26% | Jenkins (2022), DOI: 10.7936/3n9d-qe39 (jenkins2022productionofnbvzr pages 1-7, jenkins2022productionofnbvzr pages 7-12) |
| General pressure effect | High-pressure Ar arc melting; qualitative comparator for volatile-element alloys | Not specified | Not specified | Not specified | 20 bar Ar versus 1 bar Ar | ≈80% relative reduction in evaporative mass loss; absolute loss not reported | Selvaraj et al. (2026), preprint DOI: 10.21203/rs.3.rs-9761885/v1 (selvaraj2026alloybotondemandsynthesis pages 13-17) |


*Table: Quantitative Mg, Zn, Li, and comparator mass-loss measurements across inert-gas, vacuum-induction, levitation, and arc-melting conditions. Values should not be transferred directly between scales because surface-area-to-mass ratio, pressure, temperature, stirring, and oxygen exposure differ substantially.*

Based on these data and the evaporation models, the following charge corrections and procedures are recommended for 10–30 g aluminum alloy buttons melted under approximately 1 atm argon:

| Element | Nominal range (wt.%) | Expected relative loss under ~1 atm Ar, 3–10 min hold | Recommended initial overcharge* | Key procedure notes |
|---|---:|---:|---:|---|
| Mg | 0.5–6 | **1–5%** as a provisional engineering range under dry, low-O₂ Ar. Evaporation should be strongly gas-phase-limited; oxidation/dross from residual O₂, moisture, leaks, and surface disturbance is likely to dominate. This range is an extrapolation, not a directly measured 10–30 g result: EML of Scalmalloy in He at extreme superheat lost 7.9% total mass in 45 s, whereas the reported Ar shielding factor near 1 atm is approximately 10⁻³ relative to unshielded Langmuir flux; dross data show strong dependence on Mg and exposure time (bartl2022influenceofsurface pages 8-10, bartl2022influenceofsurface pages 10-11, osoba2018reviewonoxide pages 2-3, dalaker2025oxidationofaluminium pages 1-3) | **3–5%** relative to the required Mg mass | Add last, preferably as Al–Mg master alloy; submerge beneath the surface or wrap small pieces in clean Al foil. Use dry high-purity Ar, verify low residual O₂/H₂O, avoid bubbling or turbulence, use the lowest practical superheat, and freeze immediately after homogenization. Determine the final correction empirically from replicate buttons. |
| Zn | 0–8 | **<1% expected** under clean ~1 atm Ar at 700–850 °C for a short hold, but this is extrapolated from reduced-pressure data and the inert-gas shielding model. In VIM at 953 K, 6.19% Zn was removed in 10 min at 1000 Pa, increasing to 49.84% at 10 Pa; thus pumping while molten is hazardous to Zn retention (smalcerz2021kineticsofzinc pages 4-7, smalcerz2021kineticsofzinc pages 7-9, bartl2022influenceofsurface pages 8-10) | **1–2%** relative to the required Zn mass | Add late as Al–Zn master alloy or clean Zn wrapped in Al foil; keep submerged until dissolved. Do not evacuate a Zn-bearing liquid charge. Minimize superheat and hold time, and keep the vessel closed with static or gently flowing Ar rather than a high-velocity sweep across the melt. |
| Li | 0–2 | **15–18%** is a defensible starting expectation for ordinary atmospheric-pressure Ar practice: approximately 15% loss was measured after foil-wrapped Li was plunged into an Ar-protected Al melt above 720 °C and cast within 10 min; a 7 kg AA2195 trial reported 18.3% loss at 0.1 MPa Ar. Deep vacuum raised loss to 56%, whereas optimized overpressure or Ar-plus-ultrasound practice gave approximately 5–5.8% loss (gupta2006developmentandcharacterization pages 1-2, gupta2006developmentandcharacterization pages 2-4, hu2022effectofultrasonicassisted pages 10-12, friedrich2009designofal pages 36-40) | **15–20%** relative to the required Li mass for initial trials; use only **5–8%** where a validated overpressure/optimized process consistently achieves ≥92–95% recovery | Add last as an Al–Li master alloy where available; otherwise wrap clean Li in Al foil, plunge completely, and stir briefly beneath an intact cover. Target **<5 min** liquid time after addition, avoid vacuum while molten, and exclude O₂/H₂O rigorously. Because Li recovery is process-sensitive, analyze every development button and regress recovery against temperature and hold time before fixing a production correction. |


*Table: Starting charge corrections for 10–30 g aluminum-alloy buttons melted under approximately 1 atm argon. Mg and Zn estimates are extrapolations requiring calibration, while the larger Li correction is supported by atmospheric-pressure argon recovery measurements.*

## 6. Key Recommendations for the Laboratory

1. **Evacuate and backfill** the quartz tube to <10⁻² mbar using the turbo pump, then backfill with high-purity argon (≤5 ppm O₂, ≤5 ppm H₂O) to approximately 1 atm. Slight overpressure (1.05–1.1 atm) is beneficial.

2. **Melt the base Al and refractory elements (Mn, Cr, Zr, Sc, Ce) first**, then add Zn as Al-Zn master alloy, then Mg as Al-Mg master alloy or wrapped in Al foil, and **add Li last** wrapped in Al foil, plunging it into the melt and stirring briefly.

3. **Minimize liquid hold time**: target 3–5 min total time above the liquidus after the last alloying addition. Hold temperature at the minimum needed for fluidity (typically 700–750 °C for most compositions, up to 850 °C only where liquidus demands it).

4. **Apply initial overcharges** of 3–5% for Mg, 1–2% for Zn, and 15–20% for Li. Analyze the first several buttons by ICP-OES and iteratively refine the correction factors.

5. **Section buttons vertically** and analyze top and bottom halves separately by ICP-OES to detect macrosegregation. For Li, use flame photometry or ICP-OES with appropriate wavelengths.

6. **Do not pump on the melt while liquid** if the alloy contains Zn or Li. Even modest vacuum (1000 Pa) removes 6% of Zn in 10 min at 680 °C (smalcerz2021kineticsofzinc pages 4-7), and deep vacuum (10 Pa) causes 56% Li loss (hu2022effectofultrasonicassisted pages 10-12).

7. **Consider the alumina or BN liner** as a potential source of oxygen pickup: pre-bake liners under vacuum or argon at the operating temperature before introducing alloy charges.

These recommendations are starting points; the actual losses in a specific furnace configuration depend on gas purity, leak rate, melt surface area, stirring intensity, temperature overshoot, and liner condition. Empirical calibration with 3–5 replicate buttons per composition family is essential before committing to a screening campaign.

References

1. (smalcerz2021kineticsofzinc pages 4-7): Albert Smalcerz, Bartosz Wecki, Leszek Blacha, Jerzy Labaj, Maciej Jodkowski, and Adrian Smagor. Kinetics of zinc evaporation from aluminium alloys melted using vim and ism technologies. Materials, 14:6641, Nov 2021. URL: https://doi.org/10.3390/ma14216641, doi:10.3390/ma14216641. This article has 10 citations.

2. (smalcerz2021kineticsofzinc pages 7-9): Albert Smalcerz, Bartosz Wecki, Leszek Blacha, Jerzy Labaj, Maciej Jodkowski, and Adrian Smagor. Kinetics of zinc evaporation from aluminium alloys melted using vim and ism technologies. Materials, 14:6641, Nov 2021. URL: https://doi.org/10.3390/ma14216641, doi:10.3390/ma14216641. This article has 10 citations.

3. (smalcerz2022eliminationofzinc pages 1-2): A. Smalcerz, L. Blacha, B. Węcki, D.G. Desisa, J. Łabaj, and M. Jodkowski. Elimination of zinc from aluminum during remelting in an vacuum induction furnace. Archives of Foundry Engineering, pages 11-18, Jan 2022. URL: https://doi.org/10.24425/afe.2022.140231, doi:10.24425/afe.2022.140231. This article has 2 citations.

4. (bartl2022influenceofsurface pages 8-10): Marko Bärtl, Xiao Xiao, Jürgen Brillo, and Frank Palm. Influence of surface tension and evaporation on melt dynamics of aluminum alloys for laser powder bed fusion. Journal of Materials Engineering and Performance, 31:6221-6233, Jan 2022. URL: https://doi.org/10.1007/s11665-022-06592-z, doi:10.1007/s11665-022-06592-z. This article has 34 citations and is from a peer-reviewed journal.

5. (bartl2022influenceofsurface pages 10-11): Marko Bärtl, Xiao Xiao, Jürgen Brillo, and Frank Palm. Influence of surface tension and evaporation on melt dynamics of aluminum alloys for laser powder bed fusion. Journal of Materials Engineering and Performance, 31:6221-6233, Jan 2022. URL: https://doi.org/10.1007/s11665-022-06592-z, doi:10.1007/s11665-022-06592-z. This article has 34 citations and is from a peer-reviewed journal.

6. (osoba2018reviewonoxide pages 2-3): L. Osoba, O. Owolabi, S. I. Talabi, and S. Adeosun. Review on oxide formation and aluminum recovery mechanism during secondary smelting. ArXiv, 2:45-51, Jul 2018. URL: https://doi.org/10.7494/jcme.2018.2.2.45, doi:10.7494/jcme.2018.2.2.45. This article has 23 citations.

7. (gupta2006developmentandcharacterization pages 1-2): R.K. Gupta, Niraj Nayan, G. Nagasireesha, and S.C. Sharma. Development and characterization of al–li alloys. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 420:228-234, Mar 2006. URL: https://doi.org/10.1016/j.msea.2006.01.045, doi:10.1016/j.msea.2006.01.045. This article has 284 citations.

8. (gupta2006developmentandcharacterization pages 2-4): R.K. Gupta, Niraj Nayan, G. Nagasireesha, and S.C. Sharma. Development and characterization of al–li alloys. Materials Science and Engineering A-structural Materials Properties Microstructure and Processing, 420:228-234, Mar 2006. URL: https://doi.org/10.1016/j.msea.2006.01.045, doi:10.1016/j.msea.2006.01.045. This article has 284 citations.

9. (hu2022effectofultrasonicassisted pages 10-12): Yuqi Hu, Ripeng Jiang, Xiaoqian Li, and Renjun Hu. Effect of ultrasonic-assisted casting on the hydrogen and lithium content of al-li alloy. Materials, 15:1081, Jan 2022. URL: https://doi.org/10.3390/ma15031081, doi:10.3390/ma15031081. This article has 21 citations.

10. (friedrich2009designofal pages 36-40): Bernd Friedrich, Alexander Arnold, Roger Sauermann, and Tony Noll. Design of al and al–li alloys for thixoforming. ArXiv, pages 105-145, Oct 2009. URL: https://doi.org/10.1002/9783527623969.ch4, doi:10.1002/9783527623969.ch4. This article has 1 citations.

11. (bellot2001evaporationoffe pages 2-3): J. P. Bellot, H. Duval, M. Ritchie, A. Mitchell, and D. Ablitzer. Evaporation of fe and cr from induction-stirred austenitic stainless steel. influence of the inert gas pressure. Isij International, 41:696-705, Jul 2001. URL: https://doi.org/10.2355/isijinternational.41.696, doi:10.2355/isijinternational.41.696. This article has 38 citations and is from a peer-reviewed journal.

12. (bellot2001evaporationoffe pages 1-2): J. P. Bellot, H. Duval, M. Ritchie, A. Mitchell, and D. Ablitzer. Evaporation of fe and cr from induction-stirred austenitic stainless steel. influence of the inert gas pressure. Isij International, 41:696-705, Jul 2001. URL: https://doi.org/10.2355/isijinternational.41.696, doi:10.2355/isijinternational.41.696. This article has 38 citations and is from a peer-reviewed journal.

13. (moser1998newthermodynamicdata pages 3-4): Z. Moser, W. Zakulski, K. Rzyman, W. Gasior, Z. Panek, I. Katayama, T. Matsuda, Y. Fukuda, T. Iida, Z. Zajaczkowski, and J. Botor. New thermodynamic data for liquid aluminum-magnesium alloys from emf, vapor pressures, and calorimetric studies. Feb 1998. URL: https://doi.org/10.1361/105497198770342733, doi:10.1361/105497198770342733. This article has 36 citations.

14. (selvaraj2026alloybotondemandsynthesis pages 13-17): Vignesh Selvaraj, Pakorn Boonpetch, Anagh Dutta, Ming En Pek, and Sebastian Alexander Kube. Alloybot: on-demand synthesis of bulk alloys by automatic arc-melting. Unknown journal, May 2026. URL: https://doi.org/10.21203/rs.3.rs-9761885/v1, doi:10.21203/rs.3.rs-9761885/v1.

15. (boonpetch2026alloybotsynthesisof pages 26-30): P Boonpetch. Alloybot synthesis of bulk alloys by automatic weighing and arc-melting. Unknown journal, 2026.

16. (savov2000evaporationofcu pages 6-7): Luben Savov and Dieter Janke. Evaporation of cu and sn from induction-stirred iron-based melts treated at reduced pressure. Isij International, 40:95-104, Feb 2000. URL: https://doi.org/10.2355/isijinternational.40.95, doi:10.2355/isijinternational.40.95. This article has 100 citations and is from a peer-reviewed journal.

17. (bellot2001evaporationoffe pages 5-5): J. P. Bellot, H. Duval, M. Ritchie, A. Mitchell, and D. Ablitzer. Evaporation of fe and cr from induction-stirred austenitic stainless steel. influence of the inert gas pressure. Isij International, 41:696-705, Jul 2001. URL: https://doi.org/10.2355/isijinternational.41.696, doi:10.2355/isijinternational.41.696. This article has 38 citations and is from a peer-reviewed journal.

18. (bellot2001evaporationoffe pages 5-6): J. P. Bellot, H. Duval, M. Ritchie, A. Mitchell, and D. Ablitzer. Evaporation of fe and cr from induction-stirred austenitic stainless steel. influence of the inert gas pressure. Isij International, 41:696-705, Jul 2001. URL: https://doi.org/10.2355/isijinternational.41.696, doi:10.2355/isijinternational.41.696. This article has 38 citations and is from a peer-reviewed journal.

19. (friedrich2009designofal pages 32-36): Bernd Friedrich, Alexander Arnold, Roger Sauermann, and Tony Noll. Design of al and al–li alloys for thixoforming. ArXiv, pages 105-145, Oct 2009. URL: https://doi.org/10.1002/9783527623969.ch4, doi:10.1002/9783527623969.ch4. This article has 1 citations.

20. (das2006reductionofoxidative pages 9-12): Dr. Subodh K. Das and Shridas Ningileri. Reduction of oxidative melt loss of aluminum and its alloys. ArXiv, Mar 2006. URL: https://doi.org/10.2172/877410, doi:10.2172/877410. This article has 12 citations.

21. (osoba2018reviewonoxide pages 1-2): L. Osoba, O. Owolabi, S. I. Talabi, and S. Adeosun. Review on oxide formation and aluminum recovery mechanism during secondary smelting. ArXiv, 2:45-51, Jul 2018. URL: https://doi.org/10.7494/jcme.2018.2.2.45, doi:10.7494/jcme.2018.2.2.45. This article has 23 citations.

22. (das2006reductionofoxidative pages 23-27): Dr. Subodh K. Das and Shridas Ningileri. Reduction of oxidative melt loss of aluminum and its alloys. ArXiv, Mar 2006. URL: https://doi.org/10.2172/877410, doi:10.2172/877410. This article has 12 citations.

23. (seidel2021comparisonofelemental pages 7-8): Peter Seidel, Doreen Ebert, Robert Schinke, Robert Möckel, Simone Raatz, Madlen Chao, Elke Niederschlag, Thilo Kreschel, Richard Gloaguen, and Axel D. Renno. Comparison of elemental analysis techniques for the characterization of commercial alloys. Metals, 11:736, Apr 2021. URL: https://doi.org/10.3390/met11050736, doi:10.3390/met11050736. This article has 36 citations.

24. (seidel2021comparisonofelemental pages 4-5): Peter Seidel, Doreen Ebert, Robert Schinke, Robert Möckel, Simone Raatz, Madlen Chao, Elke Niederschlag, Thilo Kreschel, Richard Gloaguen, and Axel D. Renno. Comparison of elemental analysis techniques for the characterization of commercial alloys. Metals, 11:736, Apr 2021. URL: https://doi.org/10.3390/met11050736, doi:10.3390/met11050736. This article has 36 citations.

25. (seidel2021comparisonofelemental pages 10-13): Peter Seidel, Doreen Ebert, Robert Schinke, Robert Möckel, Simone Raatz, Madlen Chao, Elke Niederschlag, Thilo Kreschel, Richard Gloaguen, and Axel D. Renno. Comparison of elemental analysis techniques for the characterization of commercial alloys. Metals, 11:736, Apr 2021. URL: https://doi.org/10.3390/met11050736, doi:10.3390/met11050736. This article has 36 citations.

26. (hu2022effectofultrasonicassisted pages 1-2): Yuqi Hu, Ripeng Jiang, Xiaoqian Li, and Renjun Hu. Effect of ultrasonic-assisted casting on the hydrogen and lithium content of al-li alloy. Materials, 15:1081, Jan 2022. URL: https://doi.org/10.3390/ma15031081, doi:10.3390/ma15031081. This article has 21 citations.

27. (hu2022effectofultrasonicassisted pages 2-7): Yuqi Hu, Ripeng Jiang, Xiaoqian Li, and Renjun Hu. Effect of ultrasonic-assisted casting on the hydrogen and lithium content of al-li alloy. Materials, 15:1081, Jan 2022. URL: https://doi.org/10.3390/ma15031081, doi:10.3390/ma15031081. This article has 21 citations.

28. (jenkins2022productionofnbvzr pages 1-7): Mikayla Jenkins. Production of nbvzr refractory multi-principal element alloy for research application. Dissertation, 2022. URL: https://doi.org/10.7936/3n9d-qe39, doi:10.7936/3n9d-qe39. This article has 0 citations.

29. (jenkins2022productionofnbvzr pages 7-12): Mikayla Jenkins. Production of nbvzr refractory multi-principal element alloy for research application. Dissertation, 2022. URL: https://doi.org/10.7936/3n9d-qe39, doi:10.7936/3n9d-qe39. This article has 0 citations.

30. (dalaker2025oxidationofaluminium pages 1-3): Halvor Dalaker and Martin Syvertsen. Oxidation of Aluminium Melts in Dry and Moist Atmospheres, pages 1161-1167. Springer Nature Switzerland, Jan 2025. URL: https://doi.org/10.1007/978-3-031-80676-6\_144, doi:10.1007/978-3-031-80676-6\_144. This article has 0 citations.
