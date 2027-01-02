# GAS (gas and O2): notes behind `GAS.csv` (31 rows)

## Inconsistencies

- **Argon per T3 build** (GAS-18, GAS-19): `fast_track.py` (`argon_t3()`), `README.md:324` and `parts.csv` G2b give about 15 std m³ (14.9-15.3) with the flow dropping to 2 L/min whenever the laser is off. `ftctl`'s default does not do that (`control/ftctl/config.py:367`, `argon_low_between_scans False`), and `analysis/argon/options.md` row A' gives 18.4-18.8. Current for the machine as `ftctl` runs it: 18.4-18.8. A size-300 cylinder is 9.5 std m³, about 8.7 usable to a 200 psig changeover, so two cylinders (about 17.4) cover 15 but not 18.4-18.8.
- **110 L/min recipe** (GAS-13): `README.md:325` and `:442` say 20-24 std m³; `out/summary.md` and `options.md` row B say 18.8-19.3 (instant switching), row H 20.4-20.8 with real switching times and 23.3-23.8 without low flow between scans. `fast_track.py`, `ftctl`, the regulator, the meter and the relief are all sized for 86 L/min.
- **Purge CFD time to 1000 ppm**: 3.1 min on CAD v2 (`fast_track.py:45`, `config.py:22`, `control/README.md:54`) against 2.6 min on CAD v1 still in `README.md:538` and `parts.csv` G9 (line 84). Current: 3.1. Perfect mixing is quoted as 6.4 / 9.1 (CFD file, `config.py` comment), 6.3 / 9.0 (`fast_track.py`, `out/purge.csv`) and 6.2 / 8.9 (`README.md:538`): the box volume differs (23.88 vs 23.47 vs about 23.2 L).
- **Box gas volume** (GAS-01): 23.6 (`README.md:459`, `config.py:76`, T3), 23.5 (`config.py:16`), 23.47 (`fast_track.py` GAS_L), 23.88 (`o2_budget.py`), 24.04 (`ft_checks`), 24.1 (FT-0, `README.md:459`). Spread 2 %; harmless.
- **Purge flow** (GAS-04): 20 L/min in `fast_track.py:47` and `config.py:17`; PR 535 reports `ftctl`'s once-through mode purging at 27 L/min; `control/io-list.csv:56` (G-01) still says "purge and build flow set on the flowmeter (~27 L/min)", the Ø40 value, stale for T3's 86.
- **O2 leak floor** (GAS-08): `config.py:27` floor 150 ppm against `o2_budget.py` and `analysis/out/cfd/results.md` 2-50 ppm; `README.md:181` says "a few ppm". `ftctl`'s sim can never reach 100 ppm (PR 535).
- **Analyzer T90** (GAS-25): `config.py:35` says "not in the Series 3000 sheet" and uses 30 s; the Series 3000 manual gives < 10 s typical. Stale comment.
- **G2 vs G2b in `parts.csv`** (lines 75-76): "about 3-4 builds per cylinder" (G2, Ø40 at 27 L/min) against "about 1.6 cylinders a build" (G2b, T3). G2 is stale for T3.
- **Room alarm and volume** are consistent across files (19.5 %; 206 m³ room, 36.8 m³ enclosure), but the machine's location (room or enclosure) is not stated anywhere: it flips GAS-02 (19.1 % against 12.5 %).

## Open PRs

- **PR 535** (full-fidelity reruns, issue 503): will redo the purge (box and T3, to 1000, 500 and 100 ppm, Courant <= 0.9, 10 min) and the cross-flow. Its audit says the diffuser and vent are not in the CAD, that `ftctl` is a well-mixed model slowed by 3 and purges at 27 L/min, and that the 100 ppm time was extrapolated. Not merged; no numbers to take yet.
- **PR 506** (gas panel, issue 488): flow cap becomes an O'Keefe No. 81 orifice (96.7 std L/min at 30 psig at Provo, 114.6 L/min in the box) with a locked 30 psig regulator and a 40 psig line relief (119 std, 142 in the box); relief E6 is a dead-weight pallet at +18.5 mbar; main valve moves ahead of the flowmeter; decay-test pass mark 83 s from +5.0 to +3.0 in. w.c. (about 0.1 L/min). Replaces `CAP_SLPM = 100` (`fast_track.py:516`). Current: PR 506's, once merged.
- **PR 510** (`ftctl`, issue 490): leak test with pass mark decay <= 5 mbar in 10 min (about 0.014 L/min, 7x tighter than PR 506's), an `OPERATOR_HOLD` for cylinder changes, monthly room-O2 bump test. The two pass marks disagree.
- **PR 517** (gas monitoring, issue 495): adds a Harris SG 900 semi-automatic switchover (G2c, about $1,974), cylinder rental rows at $200 (B0247), a spare 3SEN cell ($572) and a certified 500 ppm span gas and regulator ($121 and $410). Does not change a number here.

## Sources re-read

- **Alpha Omega Series 3000 manual** (rev 3.0517, process-insights.com): ranges single 0-10,000 ... 0-50 ppm or three-range sets (0-100/1,000/10,000); accuracy +-1 % FS (+-5 % FS on 0-1 ppm); linearity +-1 %; T90 < 10 s typical, ranges <= 50 ppm depend on the sample line; sample 0.5-1.0 L/min at 0.1-1.5 psig; operating 5-40 C; air exposure must be avoided. Conditions mostly match; accuracy on 0-10,000 is the issue (GAS-24); the 0.1 psig minimum straddles the box's +5-10 mbar (GAS-26).
- **Macurco OX-6 datasheet and user instructions** (gasdetectorsusa.com): 0-25 % v/v, electrochemical sensor 2+ years, 4-20 mA (17.4 mA at 20.9 %), alarm relay 0.5 A / 120 V default 19.5 % (18.5-20.5 settable), fan relay default 20.2 %, 0-125 F, mount at about 5 ft. No accuracy or T90 published. Argon pooling is not addressed.
- **Reijonen et al. 2020** (VTT portal abstract, doi:10.1016/j.addma.2019.101030): lower gas speed loses penetration (plume blocks the beam) and raises lack-of-fusion porosity. The abstract has no speeds or alloy: the 2.5-4.0 / 2.0 m/s numbers are the Edison review's, not re-read.
- **Baroutaji et al. 2023** (MDPI, doi:10.3390/ma16010430): AlSi10Mg on an EOS M 290 at 100 and 1000 ppm O2; strain to failure 0.052 to 0.055, yield 244 to 238 MPa, UTS 356 to 353 MPa; no threshold stated, no porosity comparison.
- **Airgas AR 300**: "approximately 336 Cubic Foot" (search snippet). **Dwyer RMC-104**: 40-400 SCFH air, +-2 % FS, 100 psi (reseller listings, not Dwyer's own datasheet).
- Re-computed: std factor 0.8436, perfect-mixing purge times, 15 vs 18.6 std m³ cylinder counts, room releases (19.06 % in 206 m³, 12.5 % in 36.8 m³), PR 506 leak (0.099 L/min) and PR 510 leak (0.014 L/min) equivalents.

## Blocked

- **eBay listing 327057111430** (the Series 3000 in G5): 403 to the runner. Check which range the unit has (single 0-10,000, or three-range 0-100/1,000/10,000), the sensor's date (cells last about 1 year, warranty), and whether the CO2-resistant option is fitted.
- **Dwyer's own RMC-104 datasheet**, Victor SR450D and Harris 25GX capacity pages (not tried; may need the Pi rig): confirm +-2 % FS and a Cv for the regulator.
- **Full text of Reijonen 2020 and Weaver 2021 (NIST AMS 100-43)**: publisher PDF, to confirm the 2.0 / 2.5 m/s numbers and the EOS M290 mid-plate speed.

## Most consequential

1. **Argon per build against two cylinders (GAS-18, GAS-19, GAS-20).** Decision: one manifold with two size-300 cylinders (G2b). Flips when a build uses more than about 17 std m³ (ftctl's default is 18.4-18.8, 110 L/min is 19-24): a third cylinder, a changeover (PR 517) or a hold at cylinder change.
2. **Cross-flow 2.5 m/s at 86 L/min and its upper limit (GAS-11, GAS-12, GAS-14).** Decision: the nozzle, regulator, meter, cap and relief. Flips below about 70 L/min (mean under 2.4 m/s) or above about 100 L/min (shear over the pick-up band); the 0.118 Pa threshold is for 63 µm dry grains.
3. **Analyzer range and accuracy (GAS-24, GAS-26).** +-100 ppm on a 0-10,000 ppm range is 10 % of the 1000 ppm gate and as large as the loop's 100 ppm boost point; sample pressure 0.1 psig minimum against a +5-10 mbar box may need the $791 pump. Flips if the eBay unit is not a three-range one and a purge below 500 ppm is wanted.
4. **Room release (GAS-28, GAS-29, GAS-30, GAS-31).** 19.1 % in the whole room, 12.5 % in the enclosure for two connected cylinders; sensor height 5 ft against argon at the floor. Flips the placement of cylinders and the S4 mounting: if the machine is in the 37 m³ enclosure, GAS-02's 16 % limit fails.
5. **Flow cap and relief window (GAS-23).** The passive relief must stay shut with a loaded HEPA and still pass the cap under +20 mbar; the HEPA's drop at 86 L/min is estimated at 1-2 mbar but the one published capsule curve gives about 35 mbar. Measure before the first build.
6. **O2 floor and the 1000 ppm gate (GAS-06, GAS-08).** 150 ppm (ftctl) vs a few ppm (0-D); a floor over 1000 ppm stops every layer start. The 1000 ppm "EOS M 290 threshold" is not stated in the cited paper.

## Cheap measurements

- **Leak rate:** close the exhaust, raise the box to +10 mbar with a handheld manometer, time the decay (15 minutes, $0 with a borrowed manometer or the PR 506 gauge). Sets GAS-08, GAS-09 and the choice between PR 506's and PR 510's pass marks.
- **First purge log:** purge at 20 L/min from air with the analyzer (and a handheld 0-25 % O2 meter at about $100-200 as a cross-check), logging O2 against time to 1000 and 100 ppm: replaces the CFD (GAS-02, GAS-03, GAS-04) and gives the real floor.
- **Flow check of the cap and the meter:** a bucket-and-stopwatch or a $30 hot-wire anemometer at the slot, against the RMC-104's reading at 86 L/min (GAS-12, GAS-22), and the box pressure at 86 L/min with the real HEPA (GAS-23).
- **Cylinder run-down:** record the regulator's high-side gauge at the start and end of the first build to measure argon used (GAS-18) and the usable fraction (GAS-20).
- **Analyzer sample:** measure the box's pressure at the sample port and the sample flow with the box at +5 mbar (GAS-26).
- **Room sensor height:** smoke-or-bump test with 17 % O2 at 1.5 m and at 0.3 m (the S23 kit) while releasing argon at a small rate (GAS-29).

## Design facts

- **Box:** 16 x 12 x 8 in. 304 NEMA 4X (Saginaw, dished door), 25.17 L outside, gas volume 23.6 L with T3 parts, 24.1 L in FT-0. Silicone sponge lid gasket (8 mm land, 1.28 m seam), FKM O-rings.
- **Purge path:** G9 sintered 316 diffuser low on one wall; 3/8 in. tube ball valve (Cv about 1.5) as the vent through the door's top; purge at 20 L/min from air, nozzle off; analyzer samples the vent line.
- **Cross-flow (T3):** 86 L/min in the box (72.5 std at Provo), 120 x 4 mm slot 3 mm above the bed, 30 x Ø1.5 distributor holes, Ø10 plenum, three 100 mesh screens (MK-27e), Ø4 pin (MK-27f), two-port collector (125 x 6 opening, baffle with 25 x Ø3 holes, two 1/2 in. branches, 3/4 in. main to the HEPA 5169K72 + 9179K14, then a 3/4 in. check valve). Ø40 bed: 45 x 4 mm at 2.5 m/s, about 27 L/min. 110 L/min recipe (PR 397): 128 x 5 mm slot.
- **Supply:** Harris 25GX regulator (CGA 580, 0-145 psig) at 30 psig, McMaster 8077K237 main solenoid (Cv 0.58, 55 psi max), Dwyer RMC-104 (40-400 SCFH air, 1/2 NPT), 3/8 in. 304 feed (Ø7 bore, 2.3 m), G7 low-flow solenoid and needle valve for the 2 L/min dwell, idle 5 L/min on cool-down (0.8 h). Size-300 cylinders on a two-cylinder header (Harris 9103310) on a Justrite 35306 stand; FT-0 and FT-1V use the 78595A5 flowmeter-regulator (70 SCFH).
- **Build:** 4.1 h, laser on 80 %; purge to 100 ppm, cool-down 0.8 h.
- **Set points in `ftctl`:** start 1000 ppm, trip 1500, hold timeout 600 s, purge timeout 3600 s, heaters below 10,000 ppm, lid open at 195,000 ppm, room alarm 19.5 %, analyzer range 10,000 ppm with T90 30 s, percent transmitter T90 15 s, mixing factor 3.0 (purge 0.48), floor 150 ppm, UHP argon 2 ppm, vent flow 10 L/min, loop options (110 L/min, 2 L/min bleed, boost 100/70 ppm).
- **O2 instruments:** Alpha Omega Series 3000 trace analyzer (used, eBay), Macurco OX-6 on the exhaust (percent range, second unit, "later") and Macurco OX-6 for the room (S4) with a 17.0 % bump kit (OX-FTK), relay on K4 which closes both argon valves.
- **Room:** CB 154 25.8 x 31.4 ft, 9 ft ceiling assumed (206 m³); containment enclosure about 1,300 ft³ (36.8 m³) with 337-391 CFM dehumidifier air (15-18.5 ACH, recirculating); room fresh-air rate unconfirmed (taken as 0).
