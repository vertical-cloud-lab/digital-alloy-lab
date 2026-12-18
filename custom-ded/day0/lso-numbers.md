# CuDED-1 laser-hazard numbers for the LSO (`lso_numbers.py`)

Inputs: 1000 W (and 1500 W, decision 3) CW at 1080 nm, 50 µm core, collimator f = 100 mm, focus f = 200-300 mm, run 1-2 mm out of focus. Formulas and MPE values: `custom-ded/safety/laser_hazard.py` (ICNIRP 2013, and ANSI Z136.1-2000 as the NIU manual reproduces it), imported. At 1,080 nm the MPE factors are those at 1,070 nm (C_A = 5, C_C = 1 below 1,150 nm). Screening estimates for the request; the LSO's evaluation decides.

**The wavelength is 1,080 ± 5 nm** (the Raycus RFL-C1000's user guide, Table 5). The MPEs and the numbers below don't change across 1,075-1,085 nm, but filter ratings do: Thorlabs' LG1 eyewear is rated OD 7+ (D LB6) to 1,080 nm and only OD 5+ (DIRM LB5) from 1,080 to 1,090 nm (spec sheet 6352-S01 Rev K), below the OD 5.7 needed for the full beam; Laservision's P5P21 window is OD 7+ at 1,075-1,081 nm and OD 6+ at 1,081-1,090 nm, more than the window OD below, but neither page gives a damage rating. So eyewear and windows should be rated through at least 1,090 nm, or the unit's spectrum measured.

| Quantity | 1 kW | 1.5 kW | Basis |
|---|---|---|---|
| MPE, eye, 10 s (unintentional viewing; no aversion response in the IR) | 5.06 mW/cm² | same | ICNIRP 2013 Table 5; ANSI Z136.1-2000 Table A as the NIU manual reproduces it; `safety/laser_hazard.py` |
| MPE, eye, 30,000 s (a working day; the basis for a Class 1 window) | 5.00 mW/cm² | same | same |
| MPE, skin, 10 s | 0.98 W/cm² | same | ICNIRP 2013 Table 7; Z136.1-2000 Table B via NIU (C_A = 5 above 1,050 nm) |
| Class 1 accessible emission limit (from 10 s on; 100 s is the Class 1 time base here) | 1.95 mW | same | IEC 60825-1's 3.9e-4 C4 C7 W, with C4 = 5 and C7 = 1; use it to classify. `safety/laser_hazard.py`'s MPE(30,000 s) x 7 mm pupil (0.385 cm²), 1.92 mW, is a little lower |
| Collimated beam inside the head (if a head cover came off) | Ø 12-20 mm, 0.5 mrad | same | 2 x f_col x NA, NA 0.06-0.1 (estimate); core / f_col |
| NHZ, the collimated beam | 14 km | 17 km | full power in a beam this narrow reaches the horizon: the head must never be opened with the laser able to emit |
| Focus (geometric image of the core) and working spot | 100-150 µm; 1-2 mm by defocus | same | f_foc / f_col x core; architecture.md section 3 |
| Irradiance at the working spot | 32-127 kW/cm² | 48-191 kW/cm² | P / spot area |
| NHZ, direct beam past the focus | 71-177 m | 87-217 m | cone 0.04-0.10 rad full (D / f_foc) |
| NHZ, mirror return off flat polished copper | 70-175 m | 86-214 m | R = 0.973 (Johnson and Christy) |
| NHZ, glints off the convex melt pool | 0.7-5.6 m | 0.9-6.8 m | 5-15 % of the beam into a 10-45° cone (estimate) |
| NHZ, diffuse off powder and oxide | 2.1 m | 2.6 m | Lambertian, rho 0.7 (estimate) |
| NHZ, a broken fiber or an open QBH outside the chamber | 16-59 m | 20-72 m | full angle 0.12-0.44 rad (estimate): from the beam's own NA (a clean break) to the fiber's (a shattered end); the fiber runs outside the chamber |
| Direct beam above 10 W/cm² (ignites paper, cloth, plastics) | 1.6-4.0 m | 2.0-4.9 m | LSO rule of thumb (estimate) |
| Skin NHZ, direct beam (10 s) | 5.1-12.8 m | 6.2-15.6 m | anywhere in the 0.85 m chamber: no hands inside while it can emit |
| Eyewear OD, the full beam in the pupil | ≥ 5.7 | ≥ 5.9 | OD = log10(H0 / MPE), 7 mm pupil |
| Eyewear OD, the mirror return off copper at 1 m | ≥ 4.5 | ≥ 4.7 | narrowest cone (0.04 rad), the worst case |
| EN 207 damage scale, the collimated beam (head opened) | D LB6 | D LB7 | LBn holds 10^(n-3) W/cm² for 5 s (CW, EN 207:2017) |
| EN 207 damage scale, the mirror return at 1 m | D LB6 | D LB6 | narrowest cone; the eyewear is for stray light in service, not a guard |
| Window OD for Class 1 behind it, 0.3 m from the pool: diffuse / pool glints / flat mirror | 1.7 / 2.5 / 5.5 | 1.9 / 2.7 / 5.7 | 30,000 s basis; the flat-mirror case only if the return can reach the window |
| Window OD for Class 1 behind it, 0.5 m from the pool: diffuse / pool glints / flat mirror | 1.3 / 2.1 / 5.1 | 1.4 / 2.3 / 5.3 | 30,000 s basis; the flat-mirror case only if the return can reach the window |
| Irradiance on a window 0.3 m away that the mirror return reaches (narrowest cone) | 1,720 W/cm² | 2,580 W/cm² | no plastic filter holds this: keep the window out of every specular path, or use a camera |
| The mirror return's spot 0.2-0.3 m from the pool (1/e² diameter, narrowest cone) | 8-12 mm | same | 0.04 rad x 0.2-0.3 m (the roof by its opening, the nearest wall): what a sensor on the skin has to see |
| Irradiance on a steel skin 0.3-0.5 m away (walls, door) that the mirror return reaches (narrowest cone) | 619-1,720 W/cm² | 929-2,580 W/cm² | the roof's Ø250 mm opening around the head is closed by a fabric bellows (silicone-coated glass fabric, BOM E06), not steel, and a return off a slightly tilted part goes up toward it |
| Peak irradiance on the roof just outside its opening, 0.2 m from the pool late in a 200 mm build | 3,871 W/cm² | 5,806 W/cm² | the same cone, without the 7 mm pupil cap the eye rows use; the fabric bellows in the opening is as close or closer |
| Time for that return to melt through a 2-3 mm steel wall or door 0.3 m away, if no heat is conducted away | 1.4-5.7 s | 1.0-3.8 s | absorptance 0.3-0.8, oxidized or coated steel the fast end; 9.8 kJ/cm³ to heat and melt steel (estimates). Conduction and radiation lengthen it, and a clean 3 mm wall may hold, so only a guard test settles it. IEC 60825-4 4.3.1 asks an unattended machine's guard to hold for at least 8 h |
| How far heat spreads along that wall in its melt-through time, sqrt(4αt) | 5-17 mm | 4-14 mm | α = 4 (stainless) to 13 mm²/s (mild steel), handbook values (estimate). A thermal switch farther than this from the spot barely warms before the wall is through, so switches would need a pitch of a few cm over every surface the return can reach |
| The same for the 6 mm roof plate just outside its opening, 0.2 m away late in a 200 mm build | 1.9-5.1 s | 1.3-3.4 s | as above; the fabric bellows in the opening would go much faster |
| Energy on a stationary spot before the beam stops: the laser's modulation input and wiring, 1 ms (estimate) | 1 J | 1.5 J | P x t |
| Energy on a stationary spot before the beam stops: the safety relay alone (Omron G9SE-201, 15 ms maximum by its datasheet) | 15 J | 22.5 J | P x t |
| Energy on a stationary spot before the beam stops: the chain as it has to be built: the safety relay, then force-guided relays (EN 50205) with low-level contacts into the laser's interlock, a passive 5 V 20 mA loop (user guide Table 8) whose 5 V is below the G9SE's 24 VDC minimum contact load, then the laser's own interlock-to-off time, which the guide doesn't give: 25-35 ms, taking about 10 ms for the relays to release and up to 10 ms for the laser (estimates until measured) | 25-35 J | 37.5-52.5 J | P x t |
| Energy on a stationary spot before the beam stops: a slow path, 100 ms (estimate) | 100 J | 150 J | P x t |
