# R11 result: laser safety at 1070 nm, 400 W CW, M2 1.1

All numbers come from `recompute.py` (run, output checked). Standards were worked from memory of the formulas, not from
the paywalled texts; where two standards give the same number, that is noted.

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| Eye MPE, 10 s (use this; see below) | 2.5 mW/cm2 (half, margin) | 5.06 mW/cm2 (50.6 W/m2) | 10 mW/cm2 |
| Eye MPE 0.25 s (not applicable, reference only) | | 12.7 mW/cm2 | |
| Eye MPE 8 h (30 000 s) | | 5.0 mW/cm2 (1.9 mW through a 7 mm pupil) | |
| Skin MPE 0.25 s / 10 s / 8 h | | 15.6 W/cm2 / 0.98 W/cm2 / 1.0 W/cm2 | |
| NOHD (a) collimated 5 mm beam | 10.6 km | 15 km | 21 km |
| NOHD (b) from focus (19.7 mrad full angle) | 161 m | 228 m | 322 m |
| NOHD (c) diffuse, rho 0.1 / 0.5 / 1.0, point source | 0.5 m | 1.1 m | 1.6 m |
| Eyewear OD (a) collimated | 5.3 | 5.9 | 5.9 |
| Eyewear OD (b) at focus | 7.3 (50 mm out) | 9.5 | 9.5 |
| Eyewear OD (c) diffuse at 0.3 to 0.5 m | 0.5 | 1.0 | 1.5 |
| LG1 hold time, direct hit | ~0.05 s (adiabatic bound) | rated 10 s only if beam <= 1e8 W/m2 | |
| Burn-through, 1.9 mm 304 at focus | 0.2 ms | 5 ms | 110 ms |

(Skin MPE: no low/high spread; the formula is fixed.)

Bottom line: the beam inside the enclosure is far beyond any eyewear (OD 9.5 at focus; no LB rating covers it). The
decision to treat FT-1 as Class 1 therefore rests entirely on the housing and interlock, not on eyewear. LG1 is
adequate for the collimated beam (OD 5.9 needed) and for diffuse light, but not for a focused hit.

## 1. MPE (ANSI Z136.1 Tables 5a and 7; IEC 60825-1 Tables 6, 8, 9)

- Retinal thermal, 1050 to 1400 nm: H = 1.8 CA t^0.75 mJ/cm2 (1e-5 to 10 s) with CA = 5 (IEC: 18 t^0.75 C4 C7 J/m2,
  C4 = 5, C7 = 1 at 1070 nm). For t > 10 s the irradiance is flat at 5 mW/cm2 (IEC 10 C4 C7 W/m2). The two standards
  give the same numbers, and IEC Class 1 AEL = 3.9e-4 C4 C7 W = 1.95 mW, matching 5.06 mW/cm2 through a 7 mm pupil.
- Exposure time: 1070 nm is invisible, so no aversion response. Use 10 s for the eye (ANSI incidental viewing for
  near-IR; IEC classification uses 100 s for >400 nm). Because the MPE is flat beyond 10 s, 10 s, 100 s and 8 h differ
  by under 1.5 %, so the choice barely matters. The 0.25 s value (12.7 mW/cm2) must not be used.
- Skin (ANSI Table 7; IEC Table 8): 1.1 CA t^0.25 J/cm2 up to 10 s; 0.2 CA W/cm2 beyond, so 1 W/cm2 for long times.
- Unpinned: the exact 3e4 s vs 28 800 s cap (immaterial), and extended-source (CE) credit, not applied except in 2(c).

## 2. NOHD (400 W; beam radius w(z) = sqrt(w0^2 + (theta z)^2); peak irradiance 2P/(pi w^2) = MPE at 10 s)

- (a) Collimated: w0 = 2.5 mm, divergence M2 lambda/(pi w0) = 0.15 mrad half angle (0.30 full). NOHD about 15 km
  (7 mm-aperture form gives the same, 14.95 km). This beam exists only inside the frame; the f-theta lens focuses it.
- (b) From focus: waist radius 38 um (spot 76 um, agrees with the 75 um given), half angle w_in/f = 9.84 mrad. NOHD 228 m
  measured from the focus.
- (c) Diffuse (Lambertian, on-axis view): r = sqrt(rho P/(pi MPE)). rho is not pinned down: bare steel is mostly
  specular, powder is diffuse at about 0.3 to 0.6, a melt pool or keyhole is lower. Bounded 0.1 to 1.0 (1.0 is a
  deliberately pessimistic bound). With extended-source credit for a 10 mm patch it shrinks to 0.2 to 0.4 m. Specular
  glints from the plate are not diffuse and behave like (b).

## 3. Eyewear

- OD = log10(E/MPE), E the irradiance in the beam. (a) peak 4.07e7 W/m2 gives OD 5.9 (aperture-averaged over 7 mm: 5.3).
  (b) 1.76e11 W/m2 gives OD 9.5; at 300 mm past focus OD 5.8, at 1 m OD 4.7. (c) rho 0.5 at 0.3 m: OD 1.2.
- LG1 identity: Thorlabs LG1 (spec sheet "LG1-SpecSheet", Rev K 2018, and Thorlabs laser glasses selection guide,
  thorlabs.com/catalogPages/v20/1235.pdf; I only saw search-result summaries, the PDF tables were jumbled). Reported:
  950 to 1070 nm OD 7+ and 1064 nm OD 7+; EN 207 table >950 to 1080 nm: D LB6, IRM LB7. Not confirmed: whether the
  band edge at 1070 nm leaves the 1070 nm line fully covered (the selection guide's edge is 1070); check the lens
  engraving and ask Thorlabs for the transmission at 1070 nm.
- Rating check: EN 207 D scale, LBn = 10^(n+2) W/m2 for 10 s, 1 mm test beam (from memory): LB6 = 1e8 W/m2 (about 79 W
  on a 1 mm beam). Collimated peak 4.1e7 W/m2 is 2.5x below, so LG1 meets (a) on paper. But a 400 W, 5 mm beam
  carries 5x the power the test beam did and has less lateral heat sinking. My adiabatic bound for heating 2 mm of
  absorbing filter by 500 K is 0.05 s, so the real hold time lies between 0.05 s and the rated 10 s. Treat the glasses as
  protection for an accidental glance, not for staring into the beam.
- At the focus (1760x over LB6) the filter fails in microseconds (surface layer bound 0.3 us). No eyewear covers (b).

## 4. Class 1

- IEC 60825-1 (ed. 3, 2014) clause 4.3 and 5.1: classification is on accessible emission, measured at the 7 mm aperture,
  with reasonably foreseeable single faults. 21 CFR 1040.10(a), (c) and (d): same; a Class 1 product must not let
  accessible emission exceed the Class 1 AEL (1.95 mW here, so the housing must stop 400 W by a factor of about 2e5).
- Needed: a protective housing (1040.10(f)(1); IEC 6.2) that keeps radiation in during operation, maintenance and
  service; safety interlocks on every panel that is removed in normal operation or service (1040.10(f)(2); IEC 6.4)
  that cannot be defeated without a tool (or, if defeatable for service, with warnings), and must fail safe, which
  is why two direct-opening switches into a safety relay is the right architecture; labels (1040.10(g); IEC clause 7):
  a Class 1 label (and in the US a certification and identification label), plus warning labels and aperture labels
  on any service access that exposes the embedded Class 4 laser. If the user can reach the laser while the cover is
  off, interlock logic must drop the laser enable at the laser itself.
- Fused-silica window: acceptable. Class 1 is judged on what leaves the product. The beam enters the box through the
  window and is absorbed inside, so the window is not a leakage path, as long as no specular path inside the box can
  reflect the beam back out through it. The closed tube from the lens to the window is part of the housing and needs
  its own joint tightness. Note: the window is not a rated filter; 5 mm of fused silica passes a 400 W reflected beam.
- Box walls: IEC 60825-4 asks that a guard resist the maximum foreseeable exposure until the monitoring or interlock
  responds, and for an enclosed process a no-monitoring guard is held to a much longer time (30 000 s); I could not
  confirm the clause numbers. Here: at focus, 1.9 mm 304 melts through in about 0.2 to 100 ms (expected about 5 ms); a
  beam defocused by 100 mm or more takes 0.6 s or more. Past a defocus of about 140 mm (1/e2 radius about 1.4 mm) a
  lumped model says 400 W never melts through, because conduction carries it away. The wall at the plate edge is at
  nearly focus. So the stainless wall is not a beam stop by itself; it relies on the bimetal switches and the enable
  drop. Whether a bimetal switch (seconds) is fast enough is the key open question. A sacrificial beam dump or a
  thicker (3 to 6 mm) plate in the scan field of view would make the answer far safer.
- A Class 1 machine lets the lab skip: a laser controlled area, a barrier or curtain, a lit door sign, and eyewear
  during normal operation (IEC 60825-1 Class 1; ANSI Z136.1 treats an enclosed Class 4 as Class 1 in operation).
  Service with covers open or interlocks bypassed is a Class 4 job: controlled area and eyewear again.

## Thresholds that change the decision

- Treating FT-1 as Class 1: holds if the enable drops faster than the burn-through time (about 5 ms at focus, 0.1 to
  0.6 s for a 50 to 100 mm defocus) or if there is a beam stop where the scan can reach a wall. If the switches
  take seconds, do not claim Class 1.
- Three pairs of LG1: fine for service work around diffuse light (OD about 1.5 needed) and for the collimated beam
  (OD 5.9, LB6 margin 2.5x); do not use them as the safety case for the focused beam (needs OD 9.5).
- Ask the LSO: the exposure time for classification (10 s vs 100 s, immaterial here), whether a thermal fuse or
  switch response time satisfies the single-fault requirement, whether IEC 60825-4 guard-resistance tests apply, whether
  a service barrier is wanted for open-cover work, and who may defeat an interlock.
