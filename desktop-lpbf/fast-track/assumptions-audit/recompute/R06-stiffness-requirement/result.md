# R06 result: the stiffness the scan-head mount needs

All numbers come from `recompute.py` (run it; it prints every figure below). Peak values at the spot unless noted.

## Short answer

| Quantity | Low | Expected | High |
|---|---|---|---|
| Acceptable spot-to-plate motion, peak, for 5 to 1000 Hz | 5 um | 10 um | 20 um |
| Fan unbalance force (G6.3): NF-F12 at 33.3 Hz / 4414F at 48.3 Hz | 0.04 / 0.08 N (G2.5) | 0.09 / 0.19 N (G6.3) | same |
| Spot motion from fans, head-mounted, G6.3, mode on a fan line (r about 1) | 1 um (G2.5, on bench, c 0.2) | 5 um (34 Hz mode, zeta 0.02) | 17.5 um (both fans resonant, zeta 0.02) |
| Spot motion from floor, 3-sigma, 60 Hz mode (VC-C / VC-A / ISO office) | 1.4 um | 5.6 to 8.9 um (zeta 0.05 / 0.02) | 45 to 71 um |
| Spot motion from galvo reaction torque | 0.01 um | 0.15 um | 2.4 to 4.2 um (worst-case inertia, arm, vector length) |
| Pump via slab (floor velocity at bench) | 0.2 um/s | 2.6 um/s | 34 um/s (VC-A is 50) |
| Pump on the bench, c 0.3, 34 Hz mode | 0.65 um (60 Hz mode) | 1.4 um (46 Hz) | 5.5 um (34 Hz) |

Verdicts:

- **60 Hz is a reasonable, not a sharp, requirement.** It is about right for a VC-A floor and fans kept off the mode. It is too loose if the floor is worse than VC-A, and too strict if the floor is VC-C or better and the fan lines are far from the mode. At 34 Hz the expected total (floor 12 um 3-sigma plus fans 4 um) exceeds the 10 um expected limit. At 60 Hz it is about 7 um plus 0.7 um, inside it. At 46 Hz it is about 9 um plus 3 um, marginal.
- **The floor, not the machinery, sets the frequency requirement, and it falls only slowly with fn** (VC-A 3-sigma: 12 um at 34 Hz, 8.7 at 46, 6.7 at 60, 4.1 at 100). Doubling fn from 46 to 100 Hz only halves it. Damping (zeta 0.05 rather than 0.02) is worth about as much as 1.5x in fn.
- **Where the forcing lines sit matters more than the number.** DAF exceeds 2 for r = 0.71 to 1.22 at any zeta of 0.02 to 0.05. The lines are: NF-F12 33.3 Hz at full speed (on the 34 Hz bench mode, r = 0.98), 4414F 48.3 Hz (on the 46 Hz rigid-base mode, r = 1.05), pump 28.75 Hz, mains 60 Hz and 120 Hz. A 60 Hz mode lands on the mains line, so an electromagnetic hopper vibrator at 60 Hz is the worst case there (12 um for an assumed 5 N, 4.9 um at zeta 0.05).
- Both fans are speed-controllable (the NF-F12 is a 24 V industrial fan); any speed that sweeps through the mode resonates. Run them where the mode is not in their range, or fix their speed.
- Decision: **build the T-slot frame as drawn only if fans and pump stay off the frame and bench and the floor is VC-A or better; otherwise weld.** Putting the NF-F12 on the head at full speed with the 34 Hz mode gives about 5 um at zeta 0.02, half the expected limit from one fan alone. Pump and fans belong on the floor or a separate stand, not the bench. A 60 Hz target is worth buying only if the tap test shows the mode truly at 34 Hz and the floor is above VC-C.

## Assumptions and sources

1. **Acceptable motion.** Spot 75 um (1/e2), hatch 100 um. Melt width is not given; I assumed 100 / 120 / 150 um (1.3 to 2x the spot, which is typical for LPBF of Ti and steel at tens to hundreds of watts; not pinned to one source). Overlap w minus h is then 0 / 20 / 50 um, and a track-placement error must stay below about half that to keep fusion between neighbors, which gives about 10 um; 10 percent of hatch is 10 um and 10 percent of the spot is 7.5 um. I took 5 / 10 / 20 um peak. Frequency range: motion slower than a vector (below about 1/(vector time), 30 to 500 Hz depending on vector length 2 to 30 mm at 1 m/s) shifts whole tracks coherently, so it adds to track-to-track error; faster motion is waviness within one track (wavelength v/f, for example 16.7 mm at 60 Hz and 1 m/s; 75 um only at 13 kHz). Both matter from about 5 Hz to a few hundred Hz; above about 1 kHz, amplitudes from the sources here are negligible. I could not pin down a published vibration limit for commercial LPBF machines, only isolated-foundation practice and the geometry above; treat the 5 to 20 um band as a bound, not a citation. SCANLAB's hurrySCAN datasheet (scanlab.com) lists microradian-level noise, which at 254 mm is below 1 um, so galvo noise is not the limit.
2. **Fans.** Unbalance force F = m_rotor x G x omega (ISO 21940-11, G in mm/s; G6.3 is the usual grade for fans, G2.5 for better-balanced rotors). NF-F12 industrialPPC-24V-2000: 2000 rpm per Noctua's datasheet. ebm-papst 4414 F: 24 V, 2900 rpm, 119 x 119 x 25 mm per the ebm-papst datasheet (https://img.ebmpapst.com/products/datasheets/DC-axial-fan-4414F-ENU.pdf). Rotor masses (0.07 and 0.10 kg) are my estimates (about half the fan mass). Fan mounting is unknown, so I bounded it with a coupling c from 1 (on the head frame) to 0.2 (on the bench).
3. **Mount model.** One degree of freedom, modal mass 11 / 12.5 / 14 kg (head 10.37 kg plus a share of frame), zeta 0.02 to 0.05 (bolted aluminum T-slot is toward the low end, so zeta 0.02 is plausible and 0.05 is generous). Spot motion = head translation times G, where G = 1 + (0.3 m lever) x (1.5 / 0.6 m cantilever tip rotation per unit tip translation) = 1.75 (range 1 to 3). The FEM's modal shape is not available to me, so G is the weakest number here.
4. **Pump.** Procon motor at 1725 rpm = 28.75 Hz, 1.5 kg rotor (assumed) at G6.3 gives 1.7 N. Slab point mobility 1e-6 to 2e-5 m/s per N and attenuation of 0.1 to 1 to the bench are textbook-range assumptions, not measured values. Hydraulic vane pulsation and the 120 Hz electrical line are noted but not quantified.
5. **Hopper vibrator.** Unknown type; modeled as an eccentric motor (2 g at 1 mm, 100 to 200 Hz, below 0.05 um) or an electromagnetic unit (5 N at 60 / 120 Hz, c 0.1). The electromagnetic case is a guess and drives the 60 Hz result.
6. **Floor.** VC curves (Gordon, "Vibration criteria for microelectronics and other sensitive equipment", SPIE 1999; also Ungar and Gordon): VC-A 50 um/s, VC-B 25, VC-C 12.5 rms in one-third-octave bands 8 to 80 Hz; ISO office about 400 um/s. A university lab slab is likely VC-A to ISO-office near a corridor or machinery. I extended the flat velocity to 400 Hz and took 3-sigma as the peak. Bench amplification (1 to 3x, not modeled) multiplies those figures; floor velocity is the largest uncertainty and is the thing the test below measures.
7. **Galvo.** Mirror inertia J = 1e-6 to 4e-6 kg m2 (a guess for a 25 mm aperture), head rotational inertia 0.2 to 0.3 kg m2, mirror rate = v / (2 x 254 mm), alternating reversal impulses 2 J omega every L/v + 0.3 ms. The result is small (at most 4 um in the worst combination, which also needs the vector rate to land on the mode); the 10 mm vector at 1 m/s forcing fundamental is 49 Hz, close to the 46 Hz mode, so scan strategy (avoid vector lengths that beat with the mode) is a free fix.

## Thresholds that would change the decision

- If measured floor velocity at the bench is under about 12 um/s (VC-C), the 34 Hz frame passes with about 4 um (3-sigma) from the floor, and 60 Hz is too strict.
- If it is above 50 um/s (VC-A), even 60 Hz fails the 10 um limit, and isolating the bench or base mass matters more than a stiffer frame.
- If fans run at fixed speeds at least 25 percent off the mode (r below 0.71 or above 1.22), their contribution is under 1 um at any fn above 34 Hz.
- If the mode sits within 20 percent of 60 Hz and a 60 Hz electromagnetic vibrator is in use, the frame is worse than the 34 Hz case.
- If the true acceptable motion is 5 um, nothing here passes without isolating the bench from the floor, whatever the frame.

## Day 0 or 1 test

1. Tap test with a phone accelerometer app (or a cheap MEMS accelerometer) on the head, tapping the frame with a rubber mallet: read the first mode, and the damping from the ring-down. Do it on the bench and again with the frame sitting on the rigid slab.
2. Record the accelerometer on the head with everything off (floor), then with each fan alone at each speed, the pump on its cart, and the hopper vibrator. Integrate to displacement above 5 Hz. Compare against 10 um peak (about 3.5 um rms).
3. The decisive comparison is the peak spectral line against the tapped modes, and whether any line falls within 20 to 25 percent of a mode. Do this before choosing steel.
