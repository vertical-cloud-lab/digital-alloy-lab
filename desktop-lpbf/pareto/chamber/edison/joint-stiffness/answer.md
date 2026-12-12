Question: I am modeling the first natural frequency of a scan-head mount for a small laser powder-bed fusion machine (a 10 kg galvo scan head and lens about 0.6 m above a lab bench; requirement: first mode at least 60 Hz). The mount options are (a) an aluminum T-slot extrusion gantry (80/20 30- and 45-series, bolted corner brackets), and (b) a "portal" of 12.7 mm (1/2 in.) 6061-T6 aluminum plates: two side walls and a back wall about 600 mm tall standing on the bench, and a head plate on top, joined plate to plate with angle brackets or tapped edge screws (M6-M8), and the walls' feet bolted to the bench or a base plate. In a finite-element model each bolted joint is a pair of rigid patches joined by translational springs (N/mm) and rotational springs (N m/rad); we currently use 1-10 kN m/rad and 10-50 kN/mm per joint for T-slot brackets, and 30 kN m/rad and 100 kN/mm per joint for plates bolted face to face (an estimate).

Questions:
1. What measured values exist for the translational and rotational stiffness of bolted joints in (i) aluminum T-slot extrusion frames and (ii) bolted aluminum or steel plates and angle-bracket connections (per bolt or per joint, M6-M10, preloaded)? Give numbers with units and the source for each.
2. How much do bolted joints lower the first natural frequency of frames compared with welded or monolithic frames (measured), and how is the in-plane rocking stiffness of a long bolted edge (a wall foot with several bolts) usually modeled?
3. What first-natural-frequency or stiffness values are reported for lab benches or tables that such machines stand on (bench modes), since the bench is part of the load path?
Please give specific numbers, units and citations (DOIs where possible).

# Bolted-joint and bench stiffness evidence for a 60 Hz scan-head mount

**Bottom line.** I found measured stiffness for aluminum *bolt-in-channel* connections and experimentally identified stiffness for single-bolt aluminum and steel beam joints, but **no directly transferable measured translational-and-rotational spring set** for an 80/20 30- or 45-series corner bracket or for the proposed 12.7 mm plate-to-plate joints. The loading direction, bolt-group geometry, plate bending, preload and support must therefore remain explicit in the model; the present spring estimates should not be treated as literature-validated values. (macillo2013specialjointsystems pages 110-116, macillo2013specialjointsystems pages 116-123, tol2012dynamicmodelingof pages 116-123, tol2012dynamicmodelingof pages 165-171)

## 1. Joint-stiffness measurements

The following table separates **static load–displacement slopes** from **equivalent dynamic springs identified by fitting measured frequency-response functions (FRFs)**. A channel test in one loading direction is not a six-degree-of-freedom characterization of a corner bracket. (macillo2013specialjointsystems pages 110-116, macillo2013specialjointsystems pages 116-123, tol2012dynamicmodelingof pages 116-123, tol2012dynamicmodelingof pages 165-171)

| Source and specimen | Explicit joint configuration | Bolt / tightening torque | Translational stiffness, N/mm | Rotational stiffness, N·m/rad | Identification basis and transferability |
|---|---|---:|---:|---:|---|
| Tol (2012), Al 6061 beams | One M8×16 A2-70 bolt joining two 25 × 6 mm aluminum beams; equivalent transverse joint | M8; torque not reported in summarized table | 504 | 1,220 | Equivalent linear parameters identified from measured FRFs and model updating—not direct static slopes or per-bolt material constants. Not an 80/20 corner bracket or 12.7 mm plate joint. No verified DOI. (tol2012dynamicmodelingof pages 132-145, tol2012dynamicmodelingof pages 116-123, tol2012dynamicmodelingof pages 165-171) |
| Tol (2012), Al 6061 beams | One M10×16 A2-70 bolt joining two 25 × 6 mm aluminum beams; equivalent transverse joint | M10; 30 N·m | 573 | 1,290 | Equivalent linear parameters identified from measured FRFs and model updating—not direct static slopes or per-bolt material constants. Not an 80/20 corner bracket or 12.7 mm plate joint. No verified DOI. (tol2012dynamicmodelingof pages 116-123, tol2012dynamicmodelingof pages 165-171) |
| Tol (2012), steel beams | One M6×30 bolt joining two 15 × 10 mm steel beams; equivalent transverse joint | M6; 8–12 N·m in bolt-grade/torque study | 2,270 | 3,700 | Equivalent linear parameters identified from measured FRFs and model updating. Not an angle-bracket or face-to-face plate-joint measurement. No verified DOI. (tol2012dynamicmodelingof pages 155-165, tol2012dynamicmodelingof pages 165-171) |
| Tol (2012), steel beams | One M8×35 bolt joining two 15 × 10 mm steel beams; equivalent transverse joint | M8; 10–25 N·m study range | 2,140 | 3,200 | Equivalent linear parameters identified from measured FRFs and model updating. Not an angle-bracket or face-to-face plate-joint measurement. No verified DOI. (tol2012dynamicmodelingof pages 145-155, tol2012dynamicmodelingof pages 165-171) |
| Tol (2012), steel beams | One M10×35 A2-70 bolt joining two 15 × 10 mm steel beams; equivalent transverse joint | M10; 30 N·m | 2,020 | 2,800 | Equivalent linear parameters identified from measured FRFs and model updating. Not an angle-bracket or face-to-face plate-joint measurement. No verified DOI. (tol2012dynamicmodelingof pages 132-145, tol2012dynamicmodelingof pages 145-155, tol2012dynamicmodelingof pages 165-171) |
| Macillo (2013), AW-6005A-T6 channel—slip | M10 bolt threaded into a steel plate nut captured in an extruded aluminum channel; load parallel to channel | M10; 40 N·m | 31,900 | Not measured | Static slope of the first significant linear part of the load–displacement curve. This slip result is a separate specimen/loading case—not one axis of a universal 6-DOF joint. Not an 80/20 bracket. DOI: [10.6092/unina/fedoa/9444](https://doi.org/10.6092/unina/fedoa/9444). (macillo2013specialjointsystems pages 110-116) |
| Macillo (2013), AW-6005A-T6 channel—transverse shear | M10 bolt and captured steel plate nut; load transverse to channel | M10; 40 N·m | 20,400 | Not measured | Static initial load–displacement slope for a distinct shear-test setup and failure mechanism; not directly combinable with the slip and pull-out values as independent springs of one universal joint. Not an 80/20 bracket. DOI: [10.6092/unina/fedoa/9444](https://doi.org/10.6092/unina/fedoa/9444). (macillo2013specialjointsystems pages 116-123) |
| Macillo (2013), AW-6005A-T6 channel—pull-out | M10 threaded bar/plate nut pulled perpendicular to the channel | M10; no tightening torque specified | 21,100 | Not measured | Static slope of the first significant linear part of a separate pull-out test; not a measured rotational stiffness or a face-to-face 12.7 mm plate-joint value. DOI: [10.6092/unina/fedoa/9444](https://doi.org/10.6092/unina/fedoa/9444). (macillo2013specialjointsystems pages 123-130) |


*Table: Source-accurate stiffness values for experimentally identified single-bolt beam joints and static aluminum bolt-channel tests. The configurations and methods show why these values cannot be transferred directly to 80/20 corner brackets or 12.7 mm plate joints.*

For Macillo’s larger AW-6005A-T6 channels, the additional **M18** results were **37.3 kN/mm** in channel-parallel slip at **93 N·m**, **34.5 kN/mm** at **60 N·m**, **8.32 kN/mm** in transverse shear at **100 N·m**, and **25.5 kN/mm** in perpendicular pull-out, for which no tightening torque was specified. These are separate tests and directions, not measurements on 80/20 profiles (Macillo, 2013, DOI **10.6092/unina/fedoa/9444**). (macillo2013specialjointsystems pages 110-116, macillo2013specialjointsystems pages 116-123, macillo2013specialjointsystems pages 123-130)

Tol’s beam results are especially pertinent to the *units* of an FE spring: the tabulated translational coefficient is in **N/m**, not N/mm, and the model also contains a translation–rotation **cross-coupling** term. For example, the aluminum M10 value of 5.73 × 10⁵ N/m is **573 N/mm**, alongside **1,290 N·m/rad** rotational stiffness. The fitted springs describe transverse vibration of the particular single-bolt beams; Tol cautions against transferring them to different clamped-part thicknesses and cross-sections. A DOI for this thesis was not verified. (tol2012dynamicmodelingof pages 132-145, tol2012dynamicmodelingof pages 116-123, tol2012dynamicmodelingof pages 165-171)

For **angle-bracket/plate rotational stiffness**, a compilation of experimental cold-formed-steel *frame-joint* tests reports **15.38 kN·m/rad** for an eight-M16-bolt joint on a 150 × 64 × 1.6 mm member, **26.10 kN·m/rad** for a four-M12-bolt joint on a 200 × 75 × 2.5 mm member, and **87.5 kN·m/rad** for an 18-M16-bolt joint on a 336 × 88 × 3.0 mm member. These are **whole, large beam–column connections**, not per-bolt M6–M10 plate joints or small extrusion brackets; the source is Wrzesień’s 2016 thesis, DOI **10.48730/ewp2-sd43**. (wrzesien2016effectofstressed pages 47-51)

**Interpretation of the proposed inputs.** The **1–10 kN·m/rad** T-slot rotational range overlaps the order of magnitude of Tol’s identified *single-bolt beam* results, but that is not validation for a corner-bracket joint. Macillo’s **20.4–31.9 kN/mm** M10 channel shear/slip slopes fall within or near the proposed **10–50 kN/mm** bracket range, but measure a different channel and different load paths. The proposed plate-joint **30 kN·m/rad** and **100 kN/mm** likewise cannot be affirmed from these tests: the accessible small single-bolt beam specimens have much lower equivalent values, whereas a wide, multi-bolt plate edge can derive substantial additional rotational stiffness from its bolt spacing and compression contact. A face-to-face joint, tapped-edge joint and angle-bracket joint should not share one calibrated spring by assumption. (macillo2013specialjointsystems pages 110-116, macillo2013specialjointsystems pages 116-123, tol2012dynamicmodelingof pages 165-171, wrzesien2016effectofstressed pages 47-51, wrzesien2016effectofstressed pages 188-193)

## 2. Modal-frequency effect and wall-foot rocking

A controlled **measured bolted-versus-monolithic** comparison is Nakalswamy’s impact-tested steel cantilever: its first frequency was **61 Hz** without a joint and **53.4 Hz** with a bolted lap joint, a **7.6 Hz, or 12.5%, decrease**. This is a cantilever comparison, **not** a measured welded-versus-bolted portal-frame percentage; it should not be applied as a universal derating factor. Nakalswamy, *Experimental and numerical analysis of structures with bolted joints subjected to impact load* (2010), DOI **10.34917/1445308**. (nakalswamy2010experimentalandnumerical pages 56-63)

There is no general rule that every bolted assembly has a lower measured first frequency than a welded alternative: the result depends on the assembled geometry and boundary conditions. For example, Ding *et al.* report **modeled**, rather than an unambiguously separately tabulated *measured*, first constrained-mode values of **9.4655 Hz bolted versus 6.3257 Hz welded** for their plate structures. Those numbers must not be presented as a measured frequency penalty or transferred to this portal (DOI **10.3390/agriculture14060816**). (ding2024vibrationresponseof pages 14-16, ding2024vibrationresponseof pages 11-14)

For a **long bolted wall foot**, model the bolt locations and the bearing edge, rather than assigning an isolated “per-bolt rotational stiffness” and multiplying by bolt count. In a *linear, fully engaged* idealization, axial springs of stiffness \(k_i\) [N/mm] at positions \(x_i\) [mm] give, after allowing a common vertical translation, approximately

\[
K_{\theta}=\sum_i k_i(x_i-\bar x_k)^2,\qquad
\bar x_k=\frac{\sum_i k_i x_i}{\sum_i k_i},
\]

where the resulting **N·mm/rad equals 0.001 N·m/rad**. This is a mechanics derivation for an idealized bolt group—not a reported measured constant. For an actual foot, include **preloaded bolt tension, plate/bench bending and compression-only contact along the bearing edge**; recalculate the active contact and tensile-bolt set if the foot lifts. In-plane rocking about an axis *parallel* to a long edge depends primarily on the **bolt-to-compression-edge lever arm perpendicular to that axis**, not simply on edge length or number of bolts. Tests and base-plate studies support bolt-force redistribution and a variable compression region, and base-plate simulations show stiffness changes with anchor spacing and count (Wrzesień, DOI **10.48730/ewp2-sd43**; Nawar *et al.*, DOI **10.3390/buildings11080368**). (wrzesien2016effectofstressed pages 188-193, wald2001experimentswithend pages 5-10, nawar2021assessmentofrotational pages 7-9, nawar2021assessmentofrotational pages 1-2)

## 3. Bench/table modes in the load path

| Measured assembly and mode | Reported frequency | Meaning for this model |
|---|---:|---|
| Pneumatically supported optical table, unloaded; then carrying 100, 250 and 500 kg | **2.9, 2.7, 2.4 and 2.1 Hz**, respectively | Support/isolation resonances, **not** tabletop bending. Jurevičius *et al.* (2015), DOI **10.17531/ein.2015.2.13**. (jurevicius2015effectofexternal pages 3-5) |
| Microscope isolation bench and nearby floor during walking | Approximately **4 Hz** pneumatic-spring response and **7.25 Hz** floor response | Observed support/floor response; neither measures an ordinary rigidly supported bench’s stiffness. Amick and Stead. (amick2002vibrationsensitivityof pages 4-5) |
| Honeycomb optical plate, impact/compliance test | Resonant peaks at **199 and 220 Hz** | Structural tabletop resonances, not the isolator’s rigid-body mode. Volkovas *et al.* (2008). (volkovas2008evaluationofquality pages 1-2) |
| Another optical-table upper structure, experimental modal test | First four modes **504.4, 535.8, 1012.8 and 1172.0 Hz** | Higher-frequency upper-table structural modes, distinct from its **approximately 2–4 Hz** isolation behavior. Jurevičius *et al.* (2015), DOI **10.17531/ein.2015.2.13**. (jurevicius2015effectofexternal pages 5-6, jurevicius2015effectofexternal pages 3-5) |

These are **not a stiffness specification for an unspecified laboratory bench**: its legs, feet, top and floor can introduce modes absent from a fixed-base mount FE model. I did not locate a defensible measured, transferable bench translational or rotational stiffness in N/mm or N·m/rad. If the entire bench-supported assembly must have a first mode ≥60 Hz, a bench or isolation-support mode below 60 Hz defeats that criterion even when the scan-head mount’s *bench-relative* mode passes. (jurevicius2015effectofexternal pages 3-5, amick2002vibrationsensitivityof pages 4-5, jurevicius2015effectofexternal pages 5-6)

**Design implication.** For a one-degree-of-freedom, **10 kg head alone**, 60 Hz requires an effective lateral stiffness \(m(2\pi f)^2\) of at least **1.42 × 10⁶ N/m = 1,421 N/mm**. If all lateral compliance instead came from rocking at a **0.6 m** lever arm, the corresponding *whole-load-path* stiffness would be approximately **5.12 × 10⁵ N·m/rad**. These are calculated screening thresholds, **not measured joint stiffnesses or sufficient conditions**: mount modal mass, wall bending, joint slip, bench flexibility and mode shape change the actual requirement. A defensible comparison of the extrusion gantry and plate portal is therefore a preloaded-joint sensitivity analysis followed by an impact-hammer/accelerometer FRF test of each assembled candidate **on its intended bench**, measuring both head-to-bench-relative and head-to-floor motion. (nakalswamy2010experimentalandnumerical pages 56-63, wrzesien2016effectofstressed pages 188-193, amick2002vibrationsensitivityof pages 4-5, tol2012dynamicmodelingof pages 165-171)

References

1. (macillo2013specialjointsystems pages 110-116): Special joint systems for aluminium structures: experimental tests and numerical models This article has 6 citations.

2. (macillo2013specialjointsystems pages 116-123): Special joint systems for aluminium structures: experimental tests and numerical models This article has 6 citations.

3. (tol2012dynamicmodelingof pages 116-123): Ş Tol. Dynamic modeling of structural joints. Unknown journal, 2012.

4. (tol2012dynamicmodelingof pages 165-171): Ş Tol. Dynamic modeling of structural joints. Unknown journal, 2012.

5. (tol2012dynamicmodelingof pages 132-145): Ş Tol. Dynamic modeling of structural joints. Unknown journal, 2012.

6. (tol2012dynamicmodelingof pages 155-165): Ş Tol. Dynamic modeling of structural joints. Unknown journal, 2012.

7. (tol2012dynamicmodelingof pages 145-155): Ş Tol. Dynamic modeling of structural joints. Unknown journal, 2012.

8. (macillo2013specialjointsystems pages 123-130): Special joint systems for aluminium structures: experimental tests and numerical models This article has 6 citations.

9. (wrzesien2016effectofstressed pages 47-51): Effect of stressed skin action on the behaviour of cold-formed steel portal frames with non-linear flexible joints and top-hat purlins This article has 8 citations.

10. (wrzesien2016effectofstressed pages 188-193): Effect of stressed skin action on the behaviour of cold-formed steel portal frames with non-linear flexible joints and top-hat purlins This article has 8 citations.

11. (nakalswamy2010experimentalandnumerical pages 56-63): Kumarswamy K. Nakalswamy. Experimental and numerical analysis of structures with bolted joints subjected to impact load. Text, 2010. URL: https://doi.org/10.34917/1445308, doi:10.34917/1445308. This article has 36 citations and is from a peer-reviewed journal.

12. (ding2024vibrationresponseof pages 14-16): Zhexuan Ding, Zhong Tang, Ben Zhang, and Zhao Ding. Vibration response of metal plate and shell structure under multi-source excitation with welding and bolt connection. Agriculture, 14:816, May 2024. URL: https://doi.org/10.3390/agriculture14060816, doi:10.3390/agriculture14060816. This article has 50 citations.

13. (ding2024vibrationresponseof pages 11-14): Zhexuan Ding, Zhong Tang, Ben Zhang, and Zhao Ding. Vibration response of metal plate and shell structure under multi-source excitation with welding and bolt connection. Agriculture, 14:816, May 2024. URL: https://doi.org/10.3390/agriculture14060816, doi:10.3390/agriculture14060816. This article has 50 citations.

14. (wald2001experimentswithend pages 5-10): F Wald and M Švarc. Experiments with end plate joints subject to moment and normal force. Unknown journal, 2001.

15. (nawar2021assessmentofrotational pages 7-9): Mahmoud T. Nawar, Ehab B. Matar, Hassan M. Maaly, Ahmed G. Alaaser, and Ayman El-Zohairy. Assessment of rotational stiffness for metallic hinged base plates under axial loads and moments. Buildings, 11:368, Aug 2021. URL: https://doi.org/10.3390/buildings11080368, doi:10.3390/buildings11080368. This article has 14 citations.

16. (nawar2021assessmentofrotational pages 1-2): Mahmoud T. Nawar, Ehab B. Matar, Hassan M. Maaly, Ahmed G. Alaaser, and Ayman El-Zohairy. Assessment of rotational stiffness for metallic hinged base plates under axial loads and moments. Buildings, 11:368, Aug 2021. URL: https://doi.org/10.3390/buildings11080368, doi:10.3390/buildings11080368. This article has 14 citations.

17. (jurevicius2015effectofexternal pages 3-5): Mindaugas JUREVICIUS, Vytautas TURLA, Gintautas BUREIKA, and Arturas KILIKEVICIUS. Effect of external excitation on dynamic characteristics of vibration isolating table. Eksploatacja i Niezawodnosc - Maintenance and Reliability, 17:260-265, Mar 2015. URL: https://doi.org/10.17531/ein.2015.2.13, doi:10.17531/ein.2015.2.13. This article has 11 citations.

18. (amick2002vibrationsensitivityof pages 4-5): Hal Amick and Matthew Stead. Vibration sensitivity of laboratory bench microscopes. Sound and Vibration, 41:10-17, Oct 2002. URL: https://doi.org/10.1121/1.4779119, doi:10.1121/1.4779119. This article has 12 citations and is from a peer-reviewed journal.

19. (volkovas2008evaluationofquality pages 1-2): V Volkovas, R Gulbinas, and ES Slavickas. Evaluation of quality of heterogeneous mechanical systems using impedance method. Unknown journal, 2008.

20. (jurevicius2015effectofexternal pages 5-6): Mindaugas JUREVICIUS, Vytautas TURLA, Gintautas BUREIKA, and Arturas KILIKEVICIUS. Effect of external excitation on dynamic characteristics of vibration isolating table. Eksploatacja i Niezawodnosc - Maintenance and Reliability, 17:260-265, Mar 2015. URL: https://doi.org/10.17531/ein.2015.2.13, doi:10.17531/ein.2015.2.13. This article has 11 citations.
