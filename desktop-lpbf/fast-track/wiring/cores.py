"""Core-by-core maps of FT-1's multicore cables and of the three small junction boxes outside the cabinet (issue 488).

make_wiring.py writes these to out/core-maps.csv and out/tables.md. Each row: (core, cabinet end, far end, signal,
note). "Core" is the cable's printed core number; G/Y is its green/yellow core. Cabinet-end references are the wire
list's (X3/X4 terminals, device terminals); far-end references are the device's own terminal names where its maker
prints them (Omron D4NS: 11-12, 21-22, 33-34; IDEC HW contact blocks: 1-2 NC or 3-4 NO, by the block's position;
Schneider ZBE101 (the XB5AG21 key switch's blocks): 13-14 NO;
Macurco OX-6: its terminal labels; Alpha Omega Series 3000: 12/13 and 29/30, io-list G-05).

The laser's end of every laser cable is OPEN until the 2015 YLR-400-SM-EOS arrives: the pin numbers given are the
standard 24-pin YLR generation's (io-list L-02 to L-12), for the reader's orientation only. Map the EOS unit's own
connectors from its manual before soldering anything at that end.

Sources and labels: the terminal names are from the makers' documents cited in io-list.csv (source); the core
allocations are this design (model of the wiring, no estimate involved) unless a row says "estimate".
"""

STATION = ("IDEC FB3W-512Z station (5 x Ø22: E-stop, key (Schneider XB5AG21 + 2 ZBE101: NO1-NO3), RESET, START, "
           "EMISSION lamp)")

CORES = {
    # ---------------------------------------------------------------------------------------------------------------
    "station": dict(
        cable="Interlock-station cable, 18 cores x 0.5 mm2 (17 numbered + G/Y), oil resistant (AutomationDirect "
              "L602018-1, Lapp OLFLEX 190)",
        ends=("cabinet X4 (rail B), M20 gland 'station'", STATION + ", M20 gland in its knockout"),
        rows=[
            ("1", "X4:1 (A1 T11 -> chain 1 out)", "E-stop NC1 (1)", "safety chain 1, out",
             "inside the station, link E-stop NC1 (2) -> key NO1 (13) with 0.5 mm2 wire"),
            ("2", "X4:2 (-> lid core 1)", "key NO1 (14)", "safety chain 1, back", ""),
            ("3", "X4:5 (A1 T21 -> chain 2 out)", "E-stop NC2 (1)", "safety chain 2, out",
             "link E-stop NC2 (2) -> key NO2 (13)"),
            ("4", "X4:6 (-> lid core 3)", "key NO2 (14)", "safety chain 2, back", ""),
            ("5", "X4:9 (+24 V)", "E-stop NC3 (1)", "+24 V to the E-stop's third contact", ""),
            ("6", "X4:10 (-> KA6 COM, K1 coil; -> F7, K8 coil)", "E-stop NC3 (2)", "K1 coil circuit (io-list S-08: "
             "NC3 in K1's coil circuit) and K8's, the stages' power (decision 15)", "NC3 carries both coils: 2 x 5.8 W "
             "= 0.48 A at 24 VDC, each with a diode; IDEC XW: 1 A DC-13 at 30 V"),
            ("7", "X4:13 (-> laser status core 5)", "key NO3 (13)", "laser remote key, a", "io-list L-08"),
            ("8", "X4:14 (-> laser status core 6)", "key NO3 (14)", "laser remote key, b", ""),
            ("9", "X4:11 (A1 T31)", "RESET NO (3)", "G9SE manual reset, out", "io-list S-04"),
            ("10", "X4:12 (-> A1 T32)", "RESET NO (4)", "G9SE manual reset, back", ""),
            ("11", "X4:15 (-> laser status core 7)", "START NO (3)", "laser remote START, a", "io-list L-09, S-14"),
            ("12", "X4:16 (-> laser status core 8)", "START NO (4)", "laser remote START, b", ""),
            ("13", "X4:19 (laser Emission ON)", "EMISSION lamp +", "red EMISSION lamp, driven by the laser's "
             "Emission ON output", "io-list S-15"),
            ("14", "X4:20 (laser common)", "EMISSION lamp -", "lamp return to the laser's common",
             "also the PERMIT RESET box's 0 V (link 2 in 'permit_reset')"),
            ("15", "X4:22 (+24 V monitor common)", "E-stop NC4 (1) and key NO4 (13), linked", "+24 V to the two "
             "monitor contacts", "the supervisor run's per-contact inputs (PR 510: S-18, S-21); also the PERMIT "
             "RESET box's +24 V (link 1 in 'permit_reset')"),
            ("16", "X4:25 (reserved -> ESTOP_OK)", "E-stop NC4 (2)", "E-stop monitor (reserved)",
             "a fourth clip-on NC block on the E-stop (PR 510 S-18)"),
            ("17", "X4:26 (reserved -> KEY_ON)", "key NO4 (14)", "key monitor (reserved)",
             "PR 510 S-21. OPEN: the XB5AG21 takes three blocks (NO1-NO3 used); a fourth contact needs a double "
             "block in one slot (Schneider ZBE205 class, to check) or a second operator"),
            ("G/Y", "PE (X1:12 group)", "cut back and insulated", "not used: the station is polycarbonate and "
             "every circuit is 24 V", "G/Y is never used for a signal"),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "laser_status": dict(
        cable="Laser status and remote cable, 12 cores x 20 AWG (0.5 mm2), overall shield (AutomationDirect "
              "A3092012-1; if core 12 is a G/Y, it is the spare)",
        ends=("cabinet X4, M20 gland 'laser_status' (shield to the shield bar)", "the laser's control socket: "
              "connector and pins OPEN until the 2015 laser arrives"),
        rows=[
            ("1", "X4:17 (-> U10.4 LASER_READY)", "Error/Ready output (24-pin gen.: 19)", "laser ready (low = "
             "error)", "io-list L-10"),
            ("2", "X4:18 (-> U10.2, stack amber)", "Power supply active (24-pin gen.: 23)", "LASER ARMED",
             "io-list L-11"),
            ("3", "X4:19 (-> U10.3, stack red, station lamp)", "Emission ON (24-pin gen.: 24)", "EMISSION",
             "io-list L-12; three loads on one 100 mA output: about 25 mA in all (estimate)"),
            ("4", "X4:20 (-> 0 V)", "outputs' common (24-pin gen.: 20)", "the laser's status common", ""),
            ("5", "X4:13", "remote key (24-pin gen.: 8)", "remote key, a", "io-list L-08"),
            ("6", "X4:14", "remote key (24-pin gen.: 9)", "remote key, b", ""),
            ("7", "X4:15", "remote START (24-pin gen.: 10)", "remote START, a", "io-list L-09"),
            ("8", "X4:16", "remote START (24-pin gen.: 11)", "remote START, b", ""),
            ("9", "spare: full length, insulated, coiled in the duct", "OPEN", "spare (guide laser, emission enable, error reset or power on, io-list "
             "L-15: not wired)", ""),
            ("10", "spare, as core 9", "OPEN", "spare", ""),
            ("11", "spare, as core 9", "OPEN", "spare (the laser's front E-stop out, io-list L-14, if it is wired "
             "in series with the machine's)", ""),
            ("12", "spare, as core 9", "OPEN", "spare", ""),
            ("shield", "shield bar (cabinet), via the gland", "not connected (cut back)", "one end only",
             "desktop-lpbf/electrical.md section 7"),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "interlock": dict(
        cable="Laser interlock cable (drawn): 4 x 0.5 mm2 + shield",
        ends=("cabinet: the G9SE's 13-14, 23-24 directly, M16 gland 'interlock'", "the laser's INTERLOCK connector: "
              "OPEN until the 2015 laser arrives"),
        rows=[
            ("1", "A1:13", "interlock channel 1, a (24-pin gen.: 1)", "safety output 1", "io-list L-02, S-05"),
            ("2", "A1:14", "interlock channel 1, b (24-pin gen.: 4)", "safety output 1, return", ""),
            ("3", "A1:23", "interlock channel 2, a (24-pin gen.: 2)", "safety output 2", "io-list L-03, S-06"),
            ("4", "A1:24", "interlock channel 2, b (24-pin gen.: 3)", "safety output 2, return", ""),
            ("shield", "shield bar", "not connected", "one end only", ""),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "lid": dict(
        cable="Lid switch cable, 18 cores x 0.5 mm2 (17 numbered + G/Y), from the station's reel (L602018-1)",
        ends=("cabinet X4, M20 gland 'lid'", "Omron D4NS-4CF on the box's latch-side wall, its M20 entry with a "
              "Bimed BMSPX-23-W gland (10-14 mm)"),
        rows=[
            ("1", "X4:2 (from station core 2)", "NC 11", "safety chain 1, in", ""),
            ("2", "X4:3 (-> J1 trunk core 1)", "NC 12", "safety chain 1, out", ""),
            ("3", "X4:6 (from station core 4)", "NC 21", "safety chain 2, in", ""),
            ("4", "X4:7 (-> J1 trunk core 3)", "NC 22", "safety chain 2, out", ""),
            ("5", "X4:22 (+24 V monitor common)", "NO 33", "+24 V to the lid's NO", ""),
            ("6", "X4:23 (-> LID_CLOSED)", "NO 34", "on (24 V) when the lid is OPEN", "io-list S-09: GPIO 3 through "
             "U10.8; PR 510 moves it to the input module's in 2. The D4NS's NO is closed with the key OUT (its NC "
             "pair, the direct-opening contacts, is closed with the key in): so the signal named LID_CLOSED is true "
             "when the lid is open; ftctl reads it inverted, or the name changes (BENCH-TESTS.md 1.1 confirms)"),
            ("7-17", "cut back, insulated", "cut back", "spare", ""),
            ("G/Y", "PE (X1:12 group)", "the switch's housing is resin: cut back", "not used", ""),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "j1_trunk": dict(
        cable="Gantry safety trunk, 18 cores x 0.5 mm2 (17 numbered + G/Y), from the station's reel (L602018-1)",
        ends=("cabinet X4, M20 gland 'j1_trunk'", "J1: a small junction box on the gantry beside the beam-tube "
              "switch (8 x 2-level terminals on a mini rail)"),
        rows=[
            ("1", "X4:3 (from lid core 2)", "J1:1", "safety chain 1, in", ""),
            ("2", "X4:4 (-> A1 T12)", "J1:4", "safety chain 1, back", ""),
            ("3", "X4:7 (from lid core 4)", "J1:5", "safety chain 2, in", ""),
            ("4", "X4:8 (-> A1 T22)", "J1:8", "safety chain 2, back", ""),
            ("5", "X4:22 (+24 V monitor common)", "J1:9", "+24 V to the beam-tube switch's NO", ""),
            ("6", "X4:24 (reserved -> TUBE_CLOSED)", "J1:10", "beam-tube monitor (reserved)", "PR 510 S-20"),
            ("7", "spare: full length, insulated, coiled", "J1:11", "spare", ""),
            ("8", "spare, as core 7", "J1:12", "spare", ""),
            ("9", "-", "-", "spare, cut back both ends", ""),
            ("10", "-", "-", "spare", ""),
            ("11-17", "-", "-", "spare", ""),
            ("G/Y", "PE", "J1's PE terminal -> the gantry's frame", "bond", "the gantry is bonded anyway; this is "
             "a second path"),
        ]),
    "J1": dict(
        cable="J1 inside: the two beam-tube switches (one per half-shell) and the four 75 C switches, per channel in "
              "series",
        ends=("J1 terminals", "the devices"),
        rows=[
            ("J1:1-2", "chain 1 in", "beam-tube switch 1 (+x half) NC 11 -> 12, then switch 2 (-x half) NC 11 -> 12",
             "", "each switch: a 6-core PTFE lead, 0.25 mm2, through an M16 gland in J1; the D4NS-4CF's M20 entry "
             "takes a BMSPX-23-W over the lead built up with heat-shrink to 10 mm (estimate); both switches sit on the fixed bracket under the lens collar "
             "(drawings/tube-switch-bracket), so only their keys leave with the half-shells"),
            ("J1:2-3", "", "TS-T1 (67L075 on the beam tube), its two leads", "", "the tube's two 67L075 plug in "
             "through a 4-pin M8 connector at J1, so the tube's center section comes off whole"),
            ("J1:3-4", "", "TS-W1 (67L075 on the window ring)", "chain 1 back to the cabinet", ""),
            ("J1:5-6", "chain 2 in", "switch 1 NC 21 -> 22, then switch 2 NC 21 -> 22", "", "only 11-12 and 21-22 "
             "have direct opening on the 2NC/1NO type (Omron D4NS datasheet)"),
            ("J1:6-7", "", "TS-T2 (beam tube)", "", ""),
            ("J1:7-8", "", "TS-W2 (window ring)", "chain 2 back", ""),
            ("J1:9-10", "+24 V monitor", "switch 1 NO 33-34 in parallel with switch 2 NO 33-34",
             "on (24 V) when either half is off: TUBE_CLOSED (reserved) is its inverse", "each NO is closed with its "
             "key out, so in parallel they say 'a half is off'"),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "stack": dict(
        cable="Stack-light cable (drawn): 5 x 0.5 mm2",
        ends=("cabinet X4, X3:34 and F6, M16 gland 'stack'", "PATLITE LR4-302WJNW-RYG's own leads, in a small IP65 box on the "
              "stack-light plate (estimate: the tower's lead is short)"),
        rows=[
            ("1", "X4:19 (Emission ON)", "red", "EMISSION", "io-list S-15"),
            ("2", "X4:18 (PS active)", "amber", "LASER ARMED", ""),
            ("3", "X4:21 (KA8 BEACON)", "green", "SAFE TO OPEN", ""),
            ("4", "X3:34 (+24 V, field side)", "gray", "+24 V: the tower's second power lead", "audit 6 E17: with "
             "the gray open, PATLITE's LR catalog (p. 10) gives 0.7 A of inrush through the signal lines, two of "
             "which are the laser's 100 mA outputs; no buzzer (the N in LR4-302WJNW)"),
            ("5", "F6 (1 A slow) -> G1 -V (0 V)", "yellow", "0 V through a 1 A fuse", "audit 6 E17; was X4:20 (the "
             "laser's common); 40 mA per tier; the tower's 1300 mm, 24 AWG pigtail ends in the small box on the "
             "plate"),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "valve_g01": dict(
        cable="Valve cable G-01, SJOOW 16/3 (AutomationDirect H11131603-1; core 1 black, 2 white, G/Y green)",
        ends=("cabinet X3, M16 gland 'valve_g01'", "G-01's DIN 43650-A plug (8077K237)"),
        rows=[
            ("1", "X3:19 (V1+, from KA1 via K4)", "DIN plug 1", "coil +", "io-list G-01"),
            ("2", "X3:25 (0 V)", "DIN plug 2", "coil -", "a flyback diode or an LED-suppressor plug at the valve "
             "(estimate: the DIN plug's type is the order's choice)"),
            ("G/Y", "X1 PE", "DIN plug earth", "the valve body", ""),
        ]),
    "valve_g02": dict(
        cable="Valve cable G-02, SJOOW 16/3 (core 1 black, 2 white, G/Y green), to J2",
        ends=("cabinet X3, M16 gland 'valve_g02'", "J2 on the gas panel's back"),
        rows=[
            ("1", "X3:20 (V2+, from KA2 via K4)", "J2:1 -> ASCO 8262G022 coil lead 1", "coil +", "io-list G-02"),
            ("2", "X3:26 (0 V)", "J2:2 -> coil lead 2", "coil -", ""),
            ("G/Y", "X1 PE", "J2 PE -> the valve's green lead", "the valve body", ""),
        ]),
    "valve_g03": dict(
        cable="Valve cable G-03, SJOOW 16/3 (core 1 black, 2 white, G/Y green), to J2",
        ends=("cabinet X3, M16 gland 'valve_g03'", "J2 on the gas panel's back"),
        rows=[
            ("1", "X3:21 (V3+, from KA3)", "J2:3 -> coil lead 1", "coil +", "io-list G-03"),
            ("2", "X3:27 (0 V)", "J2:4 -> coil lead 2", "coil -", ""),
            ("G/Y", "X1 PE", "J2 PE", "", ""),
        ]),
    "J2": dict(
        cable="J2: a 4 x 4 x 2 in. junction box on the gas panel's back, three conduit entries",
        ends=("J2 terminals", "the valves"),
        rows=[
            ("J2:1-2", "valve_g02 cores 1, 2", "G-02's coil leads (18 in., in 1/2 in. liquid-tight conduit from "
             "its hub)", "", "two-level terminals on a 35 mm rail stub (estimate)"),
            ("J2:3-4", "valve_g03 cores 1, 2", "G-03's coil leads, the same way", "", ""),
            ("J2:PE", "both cables' G/Y", "both valves' green leads and the gas panel plate (a ring lug)", "", ""),
        ]),
    "valve_g04": dict(
        cable="Valve cable G-04, SJOOW 16/3 (core 1 black, 2 white, G/Y green), to J3",
        ends=("cabinet X3, M16 gland 'valve_g04'", "J3: a 1/2 in. conduit body on G-04's hub, with a gland"),
        rows=[
            ("1", "X3:22 (V4+, from KA4)", "coil lead 1 (Wago 221 lever splice in J3)", "coil +", "io-list G-04"),
            ("2", "X3:28 (0 V)", "coil lead 2", "coil -", ""),
            ("G/Y", "X1 PE", "the valve's green lead", "", ""),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "o2_room": dict(
        cable="Room O2 monitor G-07 (Macurco OX-6), 12 x 20 AWG (0.5 mm2), overall shield (A3092012-1)",
        ends=("cabinet X3, M20 gland 'o2_room'", "the OX-6's terminals, in its 4 x 4 box on the gas panel's face"),
        rows=[
            ("1", "F5 (0.5 A slow, fed from the +24 V group)", "OX-6 power +", "supply", "io-list G-07: 12-32 VDC, 3 W; "
             "audit 6 E16's fuse (the Jan 4 list's E5-FUSES), or S-O2-SUPPLY's own Class 2 supply: open"),
            ("2", "X3:39 (0V-AI; twin ferrule with core 6)", "OX-6 power -", "supply return", ""),
            ("3", "X3:42 (AI-O2R -> MCC 128 CH2)", "OX-6 4-20 mA out +", "room O2, 4-20 mA = 0-25 %", ""),
            ("4", "X3:37 (+24 V)", "ALARM A", "+24 V into the alarm contact", "audit 6 E15: the OX-6's alarm relay "
             "has only ALARM A and B; COM, NO and NC are its fan relay's (Macurco's instructions pp. 6, 7, 10, 11)"),
            ("5", "X3:45 (-> K4 coil)", "ALARM B", "argon permit: closed while O2 is OK", "Arc = nC (the alarm "
             "relay's menu: nO by default), alarm at 19.5 %; the contact's state without power is not in the manual: "
             "check on measuring-sheet row A1 (pull the monitor's plug, see K4 drop) before the first argon"),
            ("6", "X3:39 (0V-AI; twin ferrule with core 2)", "OX-6 4-20 mA out -", "the loop's own minus",
             "audit 6 E16: the maker draws four conductors; on the bench, switch the output on in its menu and see "
             "about 17.4 mA in room air"),
            ("7-11", "-", "-", "spare", ""),
            ("G/Y", "PE", "the OX-6 box's ground screw", "", ""),
            ("shield", "shield bar", "not connected", "", ""),
        ]),
    "J4": dict(
        cable="J4: a small box at the flow switch, for the water string (audit 6 C4); its leads come off the reels' "
              "spare lengths (H62023-1, A3092004-1): lengths to measure",
        ends=("J4 terminals", "the chiller, the booster's power relay, the flow switch"),
        rows=[
            ("J4:1", "water core 1 (+24 V)", "chiller lead a -> the chiller's alarm contact", "+24 V", "C4 run 1; "
             "C2's push button across J4:1-J4:2 (the contact) for start-up"),
            ("J4:2", "chiller lead b (back from the contact)", "power relay lead +, and the flow switch C", "+24 V "
             "while the chiller is healthy", "C4 run 2: the booster runs only while the chiller is healthy"),
            ("J4:3", "water core 3 (0 V)", "power relay lead -", "0 V", "C4 run 3"),
        ]),
    "pm15": dict(
        cable="+-15 V to the scan head: AutomationDirect A3092012-1 (LUTZE Silflex, 12 x 20 AWG, overall shield; "
              "the Jan 4 list's cable, audit 6 E3)",
        ends=("cabinet X2:10, 12, 14, gland 'pm15'", "the head's POWER IN (DE-9), through the capacitor box "
              "(E3-CAPBOX) at the head's end"),
        rows=[
            ("1", "X2:10 (+15 V; cores 1-3 in one 1.5 mm2 ferrule)", "POWER IN pin 4", "+15 V", "three cores a rail"),
            ("2", "X2:10", "POWER IN pin 5", "+15 V", ""),
            ("3", "X2:10", "POWER IN pin 9", "+15 V", ""),
            ("4", "X2:12 (0 V head; cores 4-6 in one ferrule)", "POWER IN pin 3", "0 V (the midpoint, bonded to PE "
             "at the star point)", ""),
            ("5", "X2:12", "POWER IN pin 7", "0 V", ""),
            ("6", "X2:12", "POWER IN pin 8", "0 V", ""),
            ("7", "X2:14 (-15 V; cores 7-9 in one ferrule)", "POWER IN pin 1", "-15 V", ""),
            ("8", "X2:14", "POWER IN pin 2", "-15 V", ""),
            ("9", "X2:14", "POWER IN pin 6", "-15 V", ""),
            ("10-12", "-", "-", "spare", ""),
            ("shield", "shield bar", "not connected", "", ""),
            ("(box)", "-", "E3-CAPBOX (Hammond 1591CSBK, 6-position barrier strip, two M20 glands): C15-CAPS, two "
             "Nichicon UHE1E222MHD a rail, rail to 0 V", "", "label: '-15 V rail: + lead to GND'"),
        ]),
    "thermocouples": dict(
        cable="Type K thermocouples: both legs and their colors (audit 6 E18). The harness and the block cable use "
              "the US code (ASTM E230: + yellow, - red); the Labfacility extensions use IEC 60584-3 (+ green, - white)",
        ends=("the instrument's input", "the probe or its extension"),
        rows=[
            ("TC-P +", "A3:4 (SOLO plate)", "harness pair 1, yellow", "plate TC (PID), + (chromel)", "check the "
             "SOLO's input terminals on its drawing"),
            ("TC-P -", "A3:5", "harness pair 1, red", "plate TC (PID), - (alumel)", "red is minus in the US code"),
            ("TC-L +", "A5:1 (CN708)", "harness pair 2, yellow", "plate TC (limit), +", "check on the CN708's "
             "drawing"),
            ("TC-L -", "A5:2", "harness pair 2, red", "plate TC (limit), -", ""),
            ("TC-B +", "A4:4 (SOLO block)", "block cable pair, yellow", "block TC, +", ""),
            ("TC-B -", "A4:5", "block cable pair, red", "block TC, -", ""),
            ("TC0 +", "MCC 134 CH0H", "window-ring extension, green", "window ring, +", "IEC: green is plus"),
            ("TC0 -", "MCC 134 CH0L", "window-ring extension, white", "window ring, -", ""),
            ("TC1 +", "MCC 134 CH1H", "beam-tube extension, green", "beam tube, +", ""),
            ("TC1 -", "MCC 134 CH1L", "beam-tube extension, white", "beam tube, -", ""),
            ("TC2 +", "MCC 134 CH2H", "box-air extension, green", "box air (MON6), +", ""),
            ("TC2 -", "MCC 134 CH2L", "box-air extension, white", "box air (MON6), -", ""),
            ("TC3 +", "MCC 134 CH3H", "stage-body extension, green", "stage body, +", ""),
            ("TC3 -", "MCC 134 CH3L", "stage-body extension, white", "stage body, -", "warm each probe by hand "
             "before the heaters are connected and see its own reading rise (BENCH-TESTS.md)"),
        ]),
    "o2_exh": dict(
        cable="Exhaust O2 transmitter G-06 (Macurco OX-6), 4 x 0.5 mm2, overall shield",
        ends=("cabinet X3, M16 gland 'o2_exh'", "the OX-6 on its stand by the HEPA"),
        rows=[
            ("1", "X3:35 (+24 V)", "OX-6 power +", "supply", "io-list G-06"),
            ("2", "X3:40 (0V-AI)", "OX-6 power -", "supply return", ""),
            ("3", "X3:43 (AI-O2E -> MCC 128 CH1)", "OX-6 4-20 mA out", "exhaust O2, 4-20 mA = 0-25 %", ""),
            ("G/Y", "PE", "the OX-6 box's ground screw", "", ""),
            ("shield", "shield bar", "not connected", "", ""),
        ]),
    "ao3000": dict(
        cable="Trace O2 analyzer G-05 (Alpha Omega Series 3000), 12 x 20 AWG (0.5 mm2), overall shield (A3092012-1)",
        ends=("cabinet X3 and X4, M20 gland 'ao3000'", "the analyzer's rear terminals, through its own cord grip"),
        rows=[
            ("1", "X3:36 (+24 V)", "terminal 29 (+)", "supply, 18-32 VDC", "io-list G-05"),
            ("2", "X3:41 (0V-AI)", "terminal 30 (-)", "supply return", ""),
            ("3", "X3:44 (AI-AO -> MCC 128 CH0)", "terminal 12 (mA +)", "box O2, 4-20 mA = 0-10,000 ppm", ""),
            ("4", "X3:41 (0V-AI)", "terminal 13 (mA -)", "loop return to the shunt's reference", ""),
            ("5", "X3:36 (+24 V; twin ferrule with core 1)", "alarm relay COM", "+24 V into the alarm contact",
             "issue 551: the scan controller's IN1"),
            ("6", "X4:27 (SC_O2 -> scan status core 1)", "alarm relay contact, closed while O2 is OK", "O2_OK",
             "set the alarm (fail-safe, NO or NC) from the analyzer's manual on arrival: OPEN"),
            ("7-11", "-", "-", "spare", ""),
            ("G/Y", "PE", "the analyzer's ground terminal", "", ""),
            ("shield", "shield bar", "not connected", "", ""),
        ]),
    # ---------------------------------------------------------------------------------------------------------------
    "water": dict(
        cable="Head cooling-water flow switch (H-03), 4 x 20 AWG + shield (A3092004-1, B0423's reel with the "
              "laser interlock cable)",
        ends=("cabinet X3, M16 gland 'water'", "the flow switch in the head's return hose (switch not chosen)"),
        rows=[
            ("1", "X3:38 (+24 V)", "J4:1 -> the chiller's alarm contact (closed while healthy)", "+24 V into the "
             "water string", "io-list H-03; audit 6 C4 (cooling-cold.md)"),
            ("2", "X3:17 (-> U10.7 WATER_OK)", "J4 -> the flow switch's NO (closed at flow)", "water flow OK and the "
             "chiller healthy", "PR 510 puts this switch in K6's coil string instead (cooling)"),
            ("3", "X3:30 (0 V, field side)", "J4:3 -> the booster pump's power relay: control -", "the relay's control "
             "return", "audit 6 C4, run 3"),
            ("G/Y", "PE", "the switch's body, if metal", "", ""),
            ("shield", "shield bar", "not connected", "", ""),
        ]),
    "led_trig": dict(
        cable="LED drivers' trigger, 2 x 0.75 mm2, overall shield",
        ends=("cabinet X3, M16 gland 'led_trig'", "a BNC tee at the two Thorlabs LEDD1B drivers"),
        rows=[
            ("1", "X3:24 (LED+, +5 V from KA7)", "BNC center", "trigger (TTL high = on)", "io-list P-06"),
            ("2", "X3:32 (LED-, Pi GND)", "BNC shell", "trigger return", ""),
            ("shield", "shield bar", "not connected", "", ""),
        ]),
    "k3_stop": dict(
        cable="K3 to the scan card's /STOP, Belden 8723 (2 shielded pairs, 22 AWG)",
        ends=("cabinet: K3's contacts, M16 gland 'k3_stop'", "A6: the RTC breakout box behind the PC"),
        rows=[
            ("pair 1 black", "K3:11 (COM)", "A6 -> RTC4 LASER pin 9 (/STOP)", "/STOP", "io-list R-04, S-13; "
             "hw/rtc4.py"),
            ("pair 1 white", "K3:12 (NC)", "A6 -> RTC4 LASER pin 5 (GND)", "closed when the chain is open", ""),
            ("pair 2", "-", "-", "spare", ""),
            ("drain", "shield bar", "not connected", "", ""),
        ]),
    "door_sign": dict(
        cable="Door-sign cable (option #412), 5 x 0.5 mm2 (4 + G/Y)",
        ends=("cabinet X3, M16 gland 'door_sign'", "the door-sign box by the strip doors"),
        rows=[
            ("1", "X3:46 (K5+, from A1 X1)", "K5 coil A1", "door sign on while the chain is closed", "io-list S-16"),
            ("2", "X3:47 (K5-, 0 V)", "K5 coil A2", "", ""),
            ("3", "X3:18 (+24 V)", "the sign's interlock contact, common (tip of its 2.5 mm jack)", "+24 V", ""),
            ("4", "X3:48 (SIGN -> MCC 128 CH6, 33k/10k divider)", "the sign's interlock NO (ring)", "SIGN_LIT",
             "io-list S-17: no GPIO (audit 6 E2, PR 669)"),
            ("G/Y", "PE", "the door-sign box's PE", "", "the box also carries the sign's 120 V through K5 and F2"),
        ]),
    "k8": dict(
        cable="K8 coil cable (decision 15), 4 x 20 AWG (3 + G/Y), Lapp OLFLEX 190, 7.4 mm (AutomationDirect "
              "L602004-1, the Jan 4 list's D15-K8-CABLE)",
        ends=("cabinet F7 and X3 (rail C), M16 gland 'k8'", "the stages box beside the Zaber PS14S"),
        rows=[
            ("1", "F7:2, lower clamp (the E-stop's NC3 through F7, 0.5 A slow)", "box T7", "+24 V while the E-stop "
             "is out: K8's coil feed (through STAGES ON or K8's own seal-in) and STAGES_ON's source",
             "decision 15 (Sterling, Dec 31). Dead while the E-stop is pressed, so STAGES ON can't pick K8 up then"),
            ("2", "X3:29 (0 V; twin ferrule with the fan's -)", "box T8 (K8 coil A2)", "control 0 V", ""),
            ("3", "not landed", "not landed", "spare", "STAGES_ON goes to the Teensy board on the piston cable "
             "instead (box T9): every Pi GPIO and U12's eight inputs are taken"),
            ("G/Y", "cut back and insulated", "cut back and insulated", "not used: the box carries only 24 V and 48 V "
             "and is plastic (ABS body, polycarbonate cover)", ""),
        ]),
    "box48": dict(
        cable="The stages box (decision 15): K8, WEG CWB9-11-30C03 (45 mm, 24 VDC coil 5.8 W), with a WEG DIB-C33 "
              "diode on its coil; G6, a Mean Well DDR-60L-24 DC-DC (48 V in, 24 V 2.5 A out, isolated, 52.5 mm) "
              "for the piston driver; F8, a UT 4-HESI with a 2 A slow 5 x 20 fuse; feed-through terminals T1-T9 "
              "(DN-T12-A, 5.0 mm) on about 250 mm of DIN rail (192 mm loaded), in a Bud PTR-28486-C (ABS body, "
              "clear polycarbonate cover, IP66/67, 308.5 x 200 x 130 mm) on its PTX-18486-P panel beside the PS14S; "
              "STAGES ON (IDEC HW1B-M1F10-S, blue, momentary 1 NO) in the cover over the terminals (K8 stands 99 mm "
              "off the panel). 18 AWG inside",
        ends=("terminal or contact", "what lands on it"),
        rows=[
            ("T1", "the PS14S's DC lead + (its own gland)", "K8 1 (L1); G6 +Vin (twin ferrule)", "+48 V in",
             "the PS14S arrives Jan 4: check its 2-pin 5 mm plug. If it unscrews, its wires land here and the plug "
             "goes on the lead out; if it is molded, fit a matching 2-pin 5.0 mm plug to the lead out"),
            ("T2", "K8 2 (T1)", "the recoater's 48 V lead + (to the X-LSM150A, through JB1)", "+48 V, switched",
             "0.35 A at most (io-list M-02). The lead out to JB1 is the PS14S's own DC lead cut in two if it is long "
             "enough, else two cores of the piston cable's 20 ft cut (about 3 m left over); check JB1's gland"),
            ("T3", "the PS14S's DC lead -", "T4 (bridged); G6 -Vin (twin ferrule)", "0 V 48", "not switched"),
            ("T4", "T3", "the recoater's 48 V lead -", "0 V 48", ""),
            ("G6 +V", "G6 (DDR-60L-24) +Vout", "F8 upper clamp", "+24 V piston", "G6 runs whenever the PS14S does; "
             "set its trimmer to 24.0 V (the CL42T takes 18-50 V; StepperOnline's V4.1 manual recommends 24-48 V and "
             "lower voltage at low speed)"),
            ("F8", "G6 +Vout (upper clamp)", "K8 3 (L2) (lower clamp)", "+24 V piston, fused: 2 A slow",
             "above the driver's estimated 0.6-1.7 A. G6 limits its own output at 2.6-3.4 A (constant current, Mean "
             "Well), which protects the 18 AWG cable by itself; at 1.3-1.7 times its rating F8 may take long to open "
             "(IEC 60127-2 makes it open within 2 min only at 2.1 times), so it is a backup for a driver that fails "
             "short"),
            ("T5", "K8 4 (T2)", "piston cable core 1 -> the CL42T's +VDC (P4)", "+24 V piston, switched",
             "K8 pole 2: the E-stop takes the piston's power off"),
            ("T6", "G6 -Vout", "piston cable core 2 -> the CL42T's GND (P4)", "0 V piston", "isolated by G6 from "
             "0 V 48 and the control 0 V; not bonded (the CL42T's optos isolate its signals)"),
            ("T7", "k8 core 1 (F7:2)", "STAGES ON (3); K8 5 (L3); K8 13 (links in the box)", "+24 V while the "
             "E-stop is out", ""),
            ("STAGES ON 3-4", "T7", "K8 A1 (with K8 6)", "momentary NO: picks K8 up",
             "turning the E-stop out no longer powers the stages: someone presses this, after the E-stop is out"),
            ("K8 5-6", "T7", "K8 A1 (with STAGES ON 4)", "pole 3: K8's seal-in", "carries the coil's 0.24 A; it "
             "never breaks it (NC3, F7 or a lost 24 V does, and K8 then stays off until STAGES ON)"),
            ("K8 A1", "STAGES ON 4 and K8 6", "the DIB-C33 diode (+)", "coil +", ""),
            ("T8", "k8 core 2 (X3:29, 0 V)", "K8 A2", "coil 0 V", ""),
            ("K8 13-14", "T7", "T9", "aux NO: STAGES_ON", "closed while K8 is on"),
            ("T9", "K8 14", "piston cable core 3 -> the Teensy board's STAGES_ON divider (5.1 kohm / 620 ohm, "
             "1 %, 4.2 mA through the contact) and 10 kohm in series -> Teensy pin 8, a digital input: high = K8 in "
             "(PR 683's PIN_STAGES)",
             "STAGES_ON: 24 V while K8 is on", "control 0 V reference: the Teensy's ground (USB to the Pi, X3:39 to "
             "X2:7), as HOME and OT. The program stops the piston's pulses, drops any move and clears homed when it "
             "falls (PR 683)"),
            ("K8 21-22", "-", "-", "aux NC: spare", "WEG's note against the DIB with N.C. add-on blocks (BLB, BFB) "
             "doesn't apply to this built-in NC"),
        ]),
    "piston24": dict(
        cable="Piston cable (decision 15): the stages box to the CL42T and the Teensy board, 4 x 18 AWG "
              "(3 + G/Y), Lapp OLFLEX 190, 7.9 mm (AutomationDirect L601804-1, the Jan 4 list's "
              "D15-K8-PISTON-CABLE)",
        ends=("the stages box", "the CL42T's P4 and the Teensy board"),
        rows=[
            ("1", "T5 (K8 pole 2's load side)", "CL42T P4 +VDC", "+24 V piston, switched", "F8 (2 A slow) protects it"),
            ("2", "T6 (G6 -Vout)", "CL42T P4 GND", "0 V piston", ""),
            ("3", "T9 (K8 14)", "the Teensy board: STAGES_ON terminal -> 5.1 kohm -> the divider's tap, 620 ohm from the "
             "tap to GND, 10 kohm from the tap to pin 8",
             "STAGES_ON", "2.6 V at pin 8 from 24.0 V, 3.12 V at most with G1 at 28 V, high = K8 in (the Teensy's "
             "inputs take 3.3 V at most; PR 689)"),
            ("G/Y", "cut back and insulated", "cut back and insulated", "not used", ""),
        ]),
    "permit_reset": dict(
        cable="PERMIT RESET (decision 11, Sterling, Dec 30): a 22 mm illuminated momentary button, 1 NO, 24 V lamp, "
              "in a one-hole box beside the station (C05-STATION-RESET); R6-RESET-CABLE (2 x 22 AWG, shielded) to "
              "R6-RESET-OPTO in the scan controller's box",
        ends=("station or scan controller's box", "the PERMIT RESET box"),
        rows=[
            ("link 1", "station: E-stop NC4 (1) / key NO4 (13), +24 V (station core 15, X4:22)", "button NO (3)",
             "+24 V", "0.5 mm2 wire through the two boxes' facing knockouts (an M16 nipple or two glands). Not a tap "
             "on the chain: core 15 is the monitor contacts' common"),
            ("link 2", "station: EMISSION lamp - (station core 14, X4:20, 0 V)", "the lamp's X2", "0 V", ""),
            ("-", "-", "button NO (4) -> the lamp's X1", "pressed", "the lamp is on the switched side: it lights "
             "while the contact is closed, so a stuck contact or a wire on 24 V shows"),
            ("1", "R6-RESET-OPTO: LED + through its 24 V series resistor", "button NO (4) (twin ferrule with the "
             "lamp's X1)", "PERMIT RESET pressed", "a resistor across the LED, so leakage can't press it"),
            ("2", "R6-RESET-OPTO: LED - (a reverse diode across the LED)", "the lamp's X2 (0 V, link 2)", "return", ""),
            ("shield", "the scan controller's box ground only", "cut back", "", "one end only"),
            ("out", "R6-RESET-OPTO's transistor: collector to J9 BTN_RC, emitter to J9 GND", "-", "PERMIT RESET at J9",
             "round 6 leaves J9 a bare 3.3 V header"),
        ]),
    "scan_status": dict(
        cable="Scan controller STATUS IN (issue 551's J4), 12 x 20 AWG, overall shield (A3092012-1)",
        ends=("cabinet X4:27-30, 32, M20 gland 'scan_status'", "the scan controller's J4 (Hammond 1590D at P3)"),
        rows=[
            ("1", "X4:27 (SC_O2, from ao3000 core 6)", "J4 IN1", "O2_OK: the AO3000's alarm contact", "issue 551"),
            ("2", "X4:28 (SC_TS, from X3:22)", "J4 IN2", "TRACE_SAMPLE: G-04's coil voltage", ""),
            ("3", "X4:29 (SC_SOK, from A1 X1)", "J4 IN3", "SAFETY_OK", ""),
            ("4", "X4:30 (SC_HB)", "J4 IN4", "the host's heartbeat, >= 20 Hz", "the USB GPIO adapter is issue 549's "
             "pick: OPEN"),
            ("5", "X4:32 (0 V; twin ferrule with scan 24 V core 2)", "J4 0V_F", "the inputs' return", ""),
            ("6-11", "-", "-", "spare", ""),
            ("shield", "shield bar", "not connected", "one end only", ""),
        ]),
    "scan_24v": dict(
        cable="Scan controller 24 V (issue 551's J1), 5 x 20 AWG (H62023-1, the stack light's reel)",
        ends=("cabinet X4:31-32, M16 gland 'scan_24v'", "the scan controller's J1"),
        rows=[
            ("1", "X4:31 (+24 V through F3, 2 A)", "J1 +24 V", "supply", "F3: audit 6 E5 (the Jan 4 list's "
             "R6-FUSE); the board's own input protection besides"),
            ("2", "X4:32 (0 V)", "J1 0 V", "return", ""),
            ("3-5", "-", "-", "spare", ""),
        ]),
    "vibrator": dict(
        cable="Vibration motor (M3) cable: the drawn Kabeltronik 2 x 0.14 mm2 rolling-loop cable, one length from "
              "the motor to the cabinet",
        ends=("cabinet X3, M16 gland 'vibrator'", "the hopper's motor, through the box's back-wall spare M16 gland"),
        rows=[
            ("1", "X3:23 (VIB+, KA5 COM)", "motor +", "12 V on", "io-list G-09"),
            ("2", "X3:31 (VIB-, 12 V return)", "motor -", "return; KA5's NC shorts the motor when off (brake)", ""),
        ]),
}

# With PR 510 (the supervisor run's per-contact inputs, not merged when this was written): which cores land where
PR510_DELTA = [
    ("lid core 6", "X4:23 -> U10.8 (GPIO 3)", "X4:23 -> U12 in 2 (LID_CLOSED)", "GPIO 3 becomes I2C SCL (SHT45)"),
    ("water core 2", "X3:17 -> U10.7 (GPIO 2)", "the flow switch moves into K6's coil string (cooling README "
     "section 2.5); K6 NO3 -> U12 in 5 (WATER_OK)", "GPIO 2 becomes I2C SDA"),
    ("station core 16", "X4:25 (reserved)", "X4:25 -> U12 in 1 (ESTOP_OK)", ""),
    ("j1_trunk core 6", "X4:24 (reserved)", "X4:24 -> U12 in 3 (TUBE_CLOSED)", ""),
    ("station core 17", "X4:26 (reserved)", "X4:26 -> U12 in 4 (KEY_ON)", ""),
    ("(cabinet)", "-", "K6 NC -> U12 in 6 (K6_RELEASED); K7 aux NO2 -> U12 in 7 (PUMP_ON); the UPS relay card -> "
     "U12 in 8 (ON_BATTERY)", "the cooling run's and the UPS's wires"),
    ("(cabinet)", "U10.7, U10.8 fitted", "U10.7 and U10.8 not fitted (or kept as spares)", ""),
    ("(cabinet)", "-", "U12 (Waveshare Modbus RTU IO 8CH) on a 150 mm DIN rail on the door's inside, under the "
     "controllers: no rail on the back panel has room (rail A 3.5 mm free, B 0.8, C 2.2 with F7, D none; model); 24 V "
     "from X2:4 and its eight inputs cross the hinge in the door loop (a 12 x 0.5 mm2 flexible lead, estimate)",
     "on the door it sits on the SOLOs' RS-485 bus: U11 -> A3 -> A4 -> U12, the 120 ohm moved to U12 (address 3)"),
]
