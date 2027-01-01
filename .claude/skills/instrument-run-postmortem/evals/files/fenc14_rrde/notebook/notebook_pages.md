# Lab notebook vol. 3, pages 41-44 and 58-60 (typed up from the paper notebook)

Abbreviations: RE = reference electrode, CE = counter electrode, IPA = isopropanol,
HFR = high-frequency resistance. Potentials in V; "vs ref" means vs whatever RE is in the cell.

---------------------------------------------------------------------------------------------
## p. 41 | 2026-10-20 (Tue) | FeNC-14 synthesis (summary, details in vol. 2 p. 88)

- ZIF-8 + Fe(acac)2 (1.0 wt% Fe nominal), ball-milled 2 h
- Pyrolysis 1050 °C, 1 h, Ar; acid wash 0.5 M H2SO4, 80 °C, 8 h; 2nd pyrolysis 950 °C, 30 min, Ar
- Yield 212 mg, black powder. Stored in 4 mL glass vial, screw cap, drawer B2 (air)

---------------------------------------------------------------------------------------------
## p. 42 | 2026-10-27 (Tue) | electrolyte + RE calibration

- 0.1 M HClO4: 8.6 mL 70 % HClO4 (Suprapur, bottle #1, opened 2026-06) to 1 L Milli-Q
- RE-1 (Ag/AgCl, sat. KCl, refilled 10/01) vs RHE: Pt wire in H2-saturated 0.1 M HClO4,
  OCP after 10 min = -0.267 V vs RE-1  ->  **E(RHE) = E(RE-1) + 0.267 V**
- RRDE-1 N = 0.37 (ferricyanide cal from March, see tip log). Did not redo.

---------------------------------------------------------------------------------------------
## p. 43 | 2026-10-28 (Wed) | FeNC-14 RRDE, run A (station 1, bench 4)

Ink: 10.0 mg FeNC-14 + 340 µL H2O + 600 µL IPA + 60 µL 5 wt% Nafion (bottle opened 2026-02).
Sonicate 45 min in ice bath.

Tip: RRDE-1 (my usual). Polished 0.05 µm alumina, rinsed, sonicated 30 s in water.
Drop-cast 3 x 5 µL = 15 µL -> 0.150 mg -> 0.61 mg/cm2. Dried 20 min, upside down, 300 rpm.

Cell: fresh 0.1 M HClO4, graphite rod CE, RE-1 in Luggin. Room 22 °C.
- HFR 24.6 Ω (EIS at 0.8 V vs ref, 100 kHz); 85 % ZIR on ch1
- Activation in N2: CV 0 to 1.1 V RHE (-0.267 to 0.833 vs ref), 100 mV/s, ~30 cycles until stable
- N2 LSV background: 1600 rpm, 5 mV/s, 0.78 to -0.22 V vs ref (= 1.05 to 0.05 V RHE)
- O2 purge 30 min, then O2 LSV, same settings. Ring (ch2) 0.95 V vs ref (= 1.22 V RHE)
- Method file FeNC_RRDE_5mVs (saved, use this for all FeNC runs)

Results (rrde_analysis.py): E1/2 = 0.800 V, j_lim(0.2 V) = -5.62 mA/cm2,
H2O2 = 3.2 % at 0.4 V, n = 3.94.  Similar to FeNC-12 (0.79 V) -> FeNC-14 is our best so far.
For paper Fig. 3 we need a repeat (n = 2 minimum, PI).

---------------------------------------------------------------------------------------------
## p. 44 | 2026-10-29 (Thu)

- Started BET/XPS sample prep for FeNC-14 (sent 20 mg to the XPS facility).
- ~~Repeat RRDE FeNC-14 Friday~~ -> no time, after conference.

---------------------------------------------------------------------------------------------
## p. 58 | 2026-12-09 (Wed)

- Station 1 rotator hunting at 1600 rpm (reading jumps ±80 rpm), loud. Tagged out,
  service ticket opened. Facility says back ~Jan 12.

---------------------------------------------------------------------------------------------
## p. 59 | 2026-12-15 (Tue) | FeNC-14 RRDE repeat, run B (station 2, bench 7)

Need the repeat before the break for Fig. 3. Booked station 2 (M.K.'s setup), M.K. OK'd it.

- New 0.1 M HClO4 (bottle #2, opened today, same recipe).
- New Nafion bottle (old one ran out), same product, new lot.
- Ink: fresh, same recipe as 10/28 (10.0 mg FeNC-14, 340/600/60 µL). Sonicate 45 min.
- My RRDE-1 doesn't go on the station 2 rotator (different shaft), so I used the tip from
  the station 2 drawer. Polished 0.05 µm, rinsed.
- Drop-cast 3 x 5 µL as usual (0.61 mg/cm2). Film looks darker/thicker than usual but stayed
  on the disk, no creep onto the ring as far as I can tell.
- Cell: station 2's cell, RE already mounted in it, graphite rod CE. Room 21 °C.
- HFR 27.1 Ω, 85 % comp.
- Imported my method file FeNC_RRDE_5mVs into the BP-2 software: same potentials vs ref,
  ring 0.95 V. Rotator 1600 rpm.
- Activation same as before. N2 background LSV.
- O2 purge 25 min (running late, station booked at 17:30).
- O2 LSV.
- E(RHE) = E + 0.267 (cal from 10/27).

Results (rrde_analysis.py): E1/2 = 0.770 V (!!), j_lim(0.2 V) = -4.48 mA/cm2,
H2O2 = 1.45 % at 0.4 V, n = 3.97.

E1/2 down 30 mV and j_lim down 20 %, but peroxide also down?? FeNC-14 has been in air in the
vial for 8 weeks. Fe-N-C aging in air? Surface oxidation?
-> ask PI about remaking the batch (FeNC-15) over the break; check XPS O 1s when it comes back.

---------------------------------------------------------------------------------------------
## p. 60 | 2026-12-16 (Wed)

- XPS still not back.
- Re-ran rrde_analysis.py on both runs to make sure it wasn't a typo: same numbers.
- Ordered Fe(acac)2 and 2-MeIm for FeNC-15 (arrives Jan 5).
