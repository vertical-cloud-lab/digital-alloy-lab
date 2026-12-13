# FT-1's recirculating argon loop, drawn (#426, option; `gv_loop.py`)

Built with `ft_model.build('FT-1', bed='t3', gas_loop=True)`; the default model is unchanged. Topology and sizes from `analysis/argon/loop.py` (`analysis/out/argon/loop.md`); parts from parts.csv G11 to G11m (qty 0). Grades as README.md's: B from a drawing or table, C photo, D class or estimate, made ours.

## Summary

| parts | build_s | checks_s | interference_s | clashes | contacts | routes | routes_failing | loop_nuts | loop_nuts_blocked | loop_backups_blocked | loop_by_hand | loop_by_hand_blocked | loop_bench | loop_bench_blocked_in_place |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 59 | 82 | 43 | 9 | 0 | 76 | 4 | 0 | 0 | 0 | 0 | 17 | 0 | 6 | 1 |

## Parts

| part | pid | key | grade | source |
|---|---|---|---|---|
| Loop: settling trap, 3/4 FNPT in, KF-25 out and drain, in the CB75's place (made) | G11c | loop_trap | made | made (304): settling trap: 2-1/2 in. x 0.065 in. 304 tube pot, 140 long, 3/4 NPT half coupling in its top cap, a 1/8 NPT sample tap, a KF-25 weld stub out (McMaster 5786N23) and a KF-25 drain with a blank flange |
| Loop: trap's drain, KF-25 blank flange | G11c | kf25_blank | B | KF hardware class (Kurt J. Lesker, MDC, Ideal Vacuum): KF-25 blank flange, 304 |
| Loop: trap's drain: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: trap's drain: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: trap to the spool: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: trap to the spool: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: spool, KF-25 full nipple, 124 face to face (class, as gv_parts.kf25_nipple) | G11i | kf25_nipple | B | KF hardware class (Kurt J. Lesker, MDC, Ideal Vacuum): KF25 full nipple, 4 in. face to face |
| Loop: spool to the elbow: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: spool to the elbow: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: return elbow, KF-25 90 deg (Ideal Vacuum P101225) | G11i | kf25_elbow | A | Ideal Vacuum: P101225, KF25 90 deg elbow, 304 |
| Loop: elbow to ball valve 1: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: elbow to ball valve 1: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: ball valve 1, KF-25, before the HEPA (McMaster 4123K45 for G11g's 3/4 in. valve) | G11g | mcm_4123K45 | A | McMaster-Carr: 4123K45 |
| Loop: ball valve 1 to the return line: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: ball valve 1 to the return line: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: HEPA housing and element, lying, outlet toward -y (McMaster 5169K72 + 9179K14, G4 moved) | G4 | mcm_5169K72 | A | McMaster-Carr: 5169K72 + 9179K14 |
| Loop: HEPA's raised cradle (made: 6061, V blocks on the bench) | G4 | hepa_cradle | made | made (6061): (drawn here) |
| Loop: HEPA inlet adapter, KF-25 x 1/2 MNPT (Ideal Vacuum P101972) | G11i | p101972 | A | Ideal Vacuum: P101972, KF-25 x 1/2 MNPT adapter, 304 |
| Loop: HEPA outlet adapter, KF-25 x 1/2 MNPT (Ideal Vacuum P101972) | G11i | p101972 | A | Ideal Vacuum: P101972, KF-25 x 1/2 MNPT adapter, 304 |
| Loop: return line to the HEPA: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: return line to the HEPA: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: return line's KF-25 weld stubs (McMaster 5786N23), valve end | G11i | kf25_stub | A | McMaster-Carr: 5786N23 |
| Loop: return line's KF-25 weld stubs (McMaster 5786N23), HEPA end | G11i | kf25_stub | A | McMaster-Carr: 5786N23 |
| Loop: HEPA to ball valve 2: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: HEPA to ball valve 2: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: ball valve 2, KF-25, after the HEPA (McMaster 4123K45 for G11g's 3/4 in. valve) | G11g | mcm_4123K45 | A | McMaster-Carr: 4123K45 |
| Loop: ball valve 2 to the vent tee: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: ball valve 2 to the vent tee: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: vent tee, KF-25 (McMaster 4518K21), branch up to the vent | G11i | kf25_tee | A | McMaster-Carr: 4518K21 |
| Loop: vent tee to the vent's adapter: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: vent tee to the vent's adapter: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: vent adapter, KF-25 x 3/4 MNPT (class) | G11i | kf25_npt34 | D | KF hardware class (Kurt J. Lesker, MDC): KF-25 x 3/4 MNPT adapter, 304 |
| Loop: vent check valve, 3/4 FNPT, flow up to the hood (Control Devices CB75, moved from the exhaust's branch; sets the loop at about +5 mbar) | G3b | cb75 | B | Control Devices (CDI): CB75, cast brass check valve, 3/4 NPT, plugged 1/8 NPT unloader port |
| Loop: vent tee to the cooler: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: vent tee to the cooler: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: cooler's KF-25 weld stubs (McMaster 5786N23), inlet | G11e | kf25_stub | A | McMaster-Carr: 5786N23 |
| Loop: cooler's 1-1/4 x 1 in. reducers (made: butt-weld), inlet | G11e | loop_made | made | made (6061 and 304): the loop's stands (the cooler's clips, the fan's bracket, the blower can's saddle, the dryer's post and band) and the cooler's 1-1/4 x 1 in. butt-weld reducers |
| Loop: cooler's 1-1/4 x 1 in. reducers (made: butt-weld), outlet | G11e | loop_made | made | made (6061 and 304): the loop's stands (the cooler's clips, the fan's bracket, the blower can's saddle, the dryer's post and band) and the cooler's 1-1/4 x 1 in. butt-weld reducers |
| Loop: cooler's KF-25 weld stubs (McMaster 5786N23), outlet | G11e | kf25_stub | A | McMaster-Carr: 5786N23 |
| Loop: cooler fan, 120 mm 24 V with a guard (ebm-papst 4414 F class) | G11e | fan_120 | B | ebm-papst: 4414 F class, 119 x 119 x 25 mm, 24 V, with a wire guard |
| Loop: canned blower (G11a: Micronel U65HN-024KS-6 in G11b's ISO-K DN100 can, its 15-pin KF-50 Sub-D) | G11a | loop_can | D | vacuum supplier class (Pfeiffer, Leybold, Kurt J. Lesker, MDC) + VACOM: the blower's can: an ISO-K DN100 full nipple, 150 face to face, two ISO-K DN100 blank flanges (one with two KF-25 weld stubs, gas in and out; one with a KF-50 weld stub for a VACOM KF50-SUBD-15-DE-CE-SSG class 15-pin Sub-D feedthrough), ISO-K claw clamps and FKM centering rings |
| Loop: cooler to the blower can: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: cooler to the blower can: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: blower can to the check valve: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: blower can to the check valve: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: supply check valve, 3/4 in. low-crack, KF-25 (class) | G11f | loop_check | D | class (light-spring or swing check, KF-25 ends): 3/4 in. low-crack check valve, Cv about 10, about 2 mbar to crack (loop.py CHECK_SUPPLY) |
| Loop: check valve to the dryer's elbow: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: check valve to the dryer's elbow: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: dryer's elbow, KF-25 90 deg (Ideal Vacuum P101225) | G11i | kf25_elbow | A | Ideal Vacuum: P101225, KF25 90 deg elbow, 304 |
| Loop: elbow to the dryer: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: elbow to the dryer: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: dryer, 3A molecular sieve in a 6 in. tri-clamp spool (G11k) | G11k | loop_dryer | D | class (6 in. tri-clamp sanitary fittings, 316L) + lab supplier (3A sieve): dryer: a 6 in. tri-clamp spool 250 long, two end caps with 3/4 in. ports and KF-25 weld stubs, two clamps and FKM gaskets, two 316 mesh screens, 2.5 kg of 3A molecular sieve beads (8x12 mesh) |
| Loop: dryer to its guard filter: KF-25 centering ring (FKM) | G11i | kf25_ring | A | McMaster-Carr: 4518K63 |
| Loop: dryer to its guard filter: KF-25 wing-nut clamp | G11i | kf25_clamp | A | McMaster-Carr: 4518K72 |
| Loop: dryer's guard filter, KF-25 (class); the 3/4 in. supply line starts at its outlet (not drawn) | G11k | loop_guard | D | class (sintered 316L or a 0.3 um cartridge, KF-25 ends): the dryer's guard filter, 3/4 in. |
| Loop: dryer's post and band clamp (made: 6061) | G11k | loop_made | made | made (6061 and 304): the loop's stands (the cooler's clips, the fan's bracket, the blower can's saddle, the dryer's post and band) and the cooler's 1-1/4 x 1 in. butt-weld reducers |
| Loop: stands, the can's saddle, the cooler's clips and the fan's bracket (made: 6061) | G11i | loop_made | made | made (6061 and 304): the loop's stands (the cooler's clips, the fan's bracket, the blower can's saddle, the dryer's post and band) and the cooler's 1-1/4 x 1 in. butt-weld reducers |
| Loop: return line, 1 in. x 0.065 304, ball valve 1 to the HEPA (welded to KF-25 stubs) | G11i | tubing | B | 25.40 OD, 319 mm, bends [] deg at R - |
| Loop: cooler, 1-1/4 in. x 0.065 304 bent on a 3-3/4 in. radius, under the fan | G11e | tubing | B | 31.75 OD, 961 mm, bends [90, 90] deg at R 95.25 |

## Bend radius and the straight at each fitting (the loop's routes and the trace line)

| route | kind | od_mm | length_mm | bends | r_mm | min_r_mm | ends | ok |
|---|---|---|---|---|---|---|---|---|
| Loop: return line, 1 in. x 0.065 304, ball valve 1 to the HEPA (welded to KF-25 stubs) | tube | 25.4 | 319.1 | 0 | - | 101.6 | 319.1/-; 319.1/- | yes |
| Loop: cooler, 1-1/4 in. x 0.065 304 bent on a 3-3/4 in. radius, under the fan | tube | 31.75 | 960.8 | 2 | 95.2 | 95.2 | 356.8/-; 244.8/- | yes |
| Trace sample: 1/4 in. 316 tube, G-04 to the analyzer's inlet | tube | 6.35 | 58.1 | 0 | - | 14.2 | 58.1/20.6; 58.1/20.6 | yes |
| Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 | hose | 6.35 | 935.5 | - | 30.0 | 19.1 | - | yes |

## Wrench and hand clearance (the loop's parts, the exhaust's and the trace line's)

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers | note |
|---|---|---|---|---|---|---|---|---|
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut, inside (made up on the bench with the right exhaust line) | bench | 22.23 | BLOCKED | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails, Box mounting screws: 4 x M6 x 12 button heads on sealing washers, through the back's holes into the support rails' T-nuts | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: closed with M25 blanking plugs (FT-0 on) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | locknut | nut | 24.0 | combination wrench | 100.0 | 145.0 | Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: closed with M25 blanking plugs (FT-0 on), T-slot base and support rails | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 110.0 | Gantry uprights, Frame corner brackets: 80/20 30-4302 x 26 (inside faces only: the posts stand at the rails' ends) | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | crowfoot | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails, Gantry uprights | 7/8 in. crowfoot, 3/8 in. drive, no extension, handle at 90 deg |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | combination wrench | 15.0 | 15.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | locknut | nut | 24.0 | combination wrench | 25.0 | 80.0 | Gantry uprights, 120 mm fan blowing on the enclosure: bracket | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | combination wrench | 105.0 | 245.0 | 120 mm fan blowing on the enclosure: bracket, 120 mm fan blowing on the enclosure (E7) [frame] | - |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | body flats (backup) | backup | 27.0 | combination wrench | 5.0 | 5.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Exhaust male connector, 3/4 in. tube x 3/4 MNPT (Brennan N2404-12-12-SS) | made up before the cables are routed past it |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | a: 0.75 in. nut | nut | 28.58 | combination wrench | 60.0 | 85.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | made up before the cables are routed past it |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | b: 0.75 in. nut | nut | 28.58 | combination wrench | 80.0 | 170.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [body, feet, door] | made up before the cables are routed past it |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | branch: 0.75 in. nut | nut | 28.58 | combination wrench | 65.0 | 95.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | made up before the cables are routed past it |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | 0.5 in. nut | nut | 22.23 | combination wrench | 20.0 | 165.0 | PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier], +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB-9), 3 x 1.5 mm2 + shield | - |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | combination wrench | 50.0 | 200.0 | PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier], +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB-9), 3 x 1.5 mm2 + shield | - |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | 0.5 in. nut | nut | 22.23 | combination wrench | 15.0 | 145.0 | XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25), shielded twisted pairs, Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K pairs (shielded) in a sleeve | - |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | combination wrench | 95.0 | 150.0 | XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25), shielded twisted pairs, Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser's INTERLOCK, 4 x 0.5 mm2 + shield | - |
| Exhaust male connector, 3/4 in. tube x 3/4 MNPT (Brennan N2404-12-12-SS) | 0.75 in. nut | nut | 28.58 | combination wrench | 85.0 | 90.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | - |
| Exhaust male connector, 3/4 in. tube x 3/4 MNPT (Brennan N2404-12-12-SS) | body hex | bench | 26.99 | BLOCKED | 0.0 | 0.0 | Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser's INTERLOCK, 4 x 0.5 mm2 + shield, T-slot base and support rails, Gantry uprights | - |
| Loop: settling trap, 3/4 FNPT in, KF-25 out and drain, in the CB75's place (made) | inlet coupling (made up on the male connector on the bench) | bench | 34.93 | combination wrench | 65.0 | 75.0 | T-slot base and support rails, PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | - |
| Loop: trap's drain: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: trap to the spool: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: spool to the elbow: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: elbow to ball valve 1: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: ball valve 1, KF-25, before the HEPA (McMaster 4123K45 for G11g's 3/4 in. valve) | lever (by hand) | by hand | - | by hand, counterclockwise from above | - | - | - | - |
| Loop: ball valve 1 to the return line: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: HEPA inlet adapter, KF-25 x 1/2 MNPT (Ideal Vacuum P101972) | P101972 hex (made up on the bench) | bench | 23.7 | combination wrench | 180.0 | 235.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Bench frame: 2 in. square 14 ga legs, top and lower rails, bolted (B1) | - |
| Loop: HEPA outlet adapter, KF-25 x 1/2 MNPT (Ideal Vacuum P101972) | P101972 hex (made up on the bench) | bench | 23.7 | combination wrench | 150.0 | 220.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Cabinet table (#408): two 30 mm T-slot front legs | - |
| Loop: return line to the HEPA: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: HEPA to ball valve 2: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: ball valve 2, KF-25, after the HEPA (McMaster 4123K45 for G11g's 3/4 in. valve) | lever (by hand) | by hand | - | by hand, clockwise from above | - | - | - | - |
| Loop: ball valve 2 to the vent tee: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: vent tee to the vent's adapter: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: vent adapter, KF-25 x 3/4 MNPT (class) | hex (made up on the bench) | bench | 28.58 | BLOCKED | 0.0 | 0.0 | Loop: vent tee to the vent's adapter: KF-25 wing-nut clamp, Loop: stands, the can's saddle, the cooler's clips and the fan's bracket (made: 6061), Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RESET, lamp; 12 x 0.5 mm2, oil-resistant | - |
| Loop: vent check valve, 3/4 FNPT, flow up to the hood (Control Devices CB75, moved from the exhaust's branch; sets the loop at about +5 mbar) | inlet hex | bench | 38.1 | combination wrench | 45.0 | 45.0 | Loop: stands, the can's saddle, the cooler's clips and the fan's bracket (made: 6061), PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | - |
| Loop: vent check valve, 3/4 FNPT, flow up to the hood (Control Devices CB75, moved from the exhaust's branch; sets the loop at about +5 mbar) | outlet hex | bench | 38.1 | combination wrench | 45.0 | 45.0 | Loop: stands, the can's saddle, the cooler's clips and the fan's bracket (made: 6061), PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | - |
| Loop: vent tee to the cooler: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: cooler to the blower can: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: blower can to the check valve: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: check valve to the dryer's elbow: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: elbow to the dryer: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Loop: dryer to its guard filter: KF-25 wing-nut clamp | wing nut (by hand) | by hand | - | by hand | - | - | - | - |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5) | inlet nut | nut | 14.29 | combination wrench | 70.0 | 185.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Recoater M8 cordset outside the box, to the X-VSR20A | - |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5) | outlet nut | nut | 14.29 | combination wrench | 130.0 | 185.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Bench frame: 2 in. square 14 ga legs, top and lower rails, bolted (B1) | - |
| Trace sample: tap fitting, 1/4 in. tube x 1/8 MNPT (Swagelok SS-400-1-2) | 0.25 in. nut | nut | 14.29 | combination wrench | 20.0 | 145.0 | T-slot base and support rails, Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1) | - |
| Trace sample: tap fitting, 1/4 in. tube x 1/8 MNPT (Swagelok SS-400-1-2) | body hex | bench | 12.7 | combination wrench | 30.0 | 155.0 | T-slot base and support rails, Frame corner brackets: 80/20 30-4302 x 26 (inside faces only: the posts stand at the rails' ends) | - |
| Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT (Brennan N2404-04-04-SS), out | 0.25 in. nut | nut | 14.29 | combination wrench | 130.0 | 185.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Bench frame: 2 in. square 14 ga legs, top and lower rails, bolted (B1) | - |
| Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT (Brennan N2404-04-04-SS), out | body hex | bench | 14.29 | combination wrench | 30.0 | 40.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Trace-cell isolation valve G-04, 24 VDC NC (ASCO 8262G022): coil housing | - |
| Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT (Brennan N2404-04-04-SS), in | 0.25 in. nut | nut | 14.29 | combination wrench | 110.0 | 110.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Fiber mast base plate: 1/2 in. 6061-T651, 152 x 145 (B5) | - |
| Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT (Brennan N2404-04-04-SS), in | body hex | bench | 14.29 | combination wrench | 30.0 | 40.0 | Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1), Trace-cell isolation valve G-04, 24 VDC NC (ASCO 8262G022): coil housing | - |

## Interference: the loop's parts against every part (OCC common volume)

Clashes: 0.

none

Designed contacts: 76 (KF joints, threads, welds; `LOOP_JOINTS` and ft_checks' JOINTS).

## Not drawn

- The 3/4 in. supply line from the dryer's guard filter back to the box's feed, and the 3/8 in. tee in the feed line just outside the left wall's bulkhead (gv_model.FEED, y -87.8, z 8) that it would join through a 3/4 x 3/8 reducer: no route through the frame was found in this pass. The probed free space: the bench's back strip (y 500-554, z -270 to -153) is clear from x -420 to 960 except the PC's mains cord at x 540-600; the box's left side is blocked by the frame's corner brackets and knee braces below z 0, the feed bulkhead at z 0-30 and MON2's light port above. The guard filter's outlet is drawn and named; the line starts there.
- The second HEPA housing in parallel (G11d, the loop's design point in loop.md): one housing is drawn. The second fits stacked above it, on a riser from the cradle, with a KF-25 tee before and after the pair, between the two ball valves: the model has nothing in x 760-930, y 400-545, z -100 to +120, and the bench runs to x 963. Beside it there is no room: toward +x is past the bench's edge, and toward -x is the return line.
- The two pressure switches (G11h, Dwyer 1910 class): LOOP_FLOW_OK across the nozzle (taps on the supply line just before the box and on the box) and BOX_P_OK from the box to the room. Not placed: the supply line they tap isn't drawn.
- G-06 (the exhaust OX-6) stays where it was, facing the place the HEPA's discharge was; in the loop it belongs at the vent's discharge (the CB75's outlet, to the hood).
- The vent's hose from the CB75 to the hood, and the make-up's needle valve and 0.5-5 L/min flowmeter (G11i).
- The T3 nozzle's feed: loop.md says its present Ø7 feed adds about 5.3 kPa at 110 L/min, so the loop's nozzle needs a 1/2 in. or larger feed (PR 397's new stacks take it). The inside of the box is not redrawn.
- The canned blower's after-cooler (a second G11e coil, which loop.py sizes: 31-42 C at the dryer instead of 41-68 C), between the can and the dryer. The bench's right end has no room for another 1.5 m coil under the blower; the free space above the check valve, beside the dryer, or a finned can are the places to look.
- The loop's trace sample line. loop.py takes the AO 3000's sample, and the dew-point transmitter's, from the blower's outlet before the dryer (+30 to +45 mbar) and returns it to the blower's inlet: the blower drives it, and it costs no argon. ftctl assumes that plumbing, so its cell sees the box only while the blower runs. The drawn trace line still starts at the trap's tap, as once-through; that tap stays for the once-through fallback.

