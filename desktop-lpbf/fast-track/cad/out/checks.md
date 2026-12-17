# Checks on the fast-track model (`ft_checks.py`)

Generated from `ft_model.py` with the gantry `P['gantry'] = "four_post_braced_front_g3"` (the g3 frame: the head's far face held from both cross-beams, the default since round 3, 2026-11-28).
The stages are drawn from Zaber's and Thorlabs' STEP files, the head and lens from their makers' drawings
(`ft_vendor.py`, `out/vendor-verify.json`); the laser, fiber, collimator, the head's connectors and input stack,
the lens and the dump from drawings, datasheets and the sellers' photos (`vendor/laser-optics/lo_parts.py`, #348);
the box, the cube, the T-slot frame and the interlocks from their makers' STEP files and drawings
(`vendor/enclosure-frame/`, #350); each subsystem's grades are in its `FIDELITY.md`; other bought parts are
envelopes (sizes marked in `ft_model.P`). A clash with an envelope means 'check the maker's drawing'.

## 1. Interference and the beam, by state

| State | Parts | Clashes | Designed contacts | Beam envelope hits | Nearest parts to the beam (mm) |
|---|---:|---:|---:|---:|---|
| S1 | 197 | 0 | 49 | 0 | - |
| S2 | 287 | 0 | 77 | 0 | Beam-tube lens collar, clamped on the lens 16.64, Beam tube centre section, split, long 20.91, Cover-slide holder, Ø92 opening 21.77, Dump banjos, Parker 34982-8-4 on 3 mm spacers and M8 x 1.25 x 20 banjo bolts 23.2 |
| FT-0 | 507 | 0 | 134 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, FT-0 spreader bar, 48 mm, ground edge, parked 5.9, Heater plate Ø39.8 x 24 6.0 |
| FT-1 | 599 | 0 | 167 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.58 |
| FT-1V | 621 | 0 | 195 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.44, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (Thorlabs piston) | 593 | 0 | 162 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.58 |
| FT-1 (bed d40) | 592 | 0 | 164 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.44, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (bed d25) | 594 | 0 | 163 | 0 | Well block, Ø40.00 bore 0.0, Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 0.0, Substrate disc Ø24.8 x 6 0.0, Cord clamp 3.44 |

Designed contacts (FT-1):

| a | b | volume_mm3 | why |
|---|---|---|---|
| Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1) | Foot-plate through-bolts: 8 x M8 x 80 hex, class 8.8 (B2) | 17874.4 | M8 through the bench top |
| Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1) | Base-frame hold-down: 6 x M6 x 60 SHCS up through the bench top, fender washers (B3) | 7540.8 | M6 up through the bench top |
| Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1) | Laser chock screws: 8 x 1/4-20 x 3/4 and 4 x #10-24 x 5/8 button heads into E-Z Lok inserts (B4, B8) | 4401.0 | into E-Z Lok inserts in the top |
| Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1) | Mast base plate through-bolts: 4 x M8 x 80 hex, class 8.8 (B5) | 8937.2 | M8 through the bench top |
| Bench top: 72 x 36 x 1-3/4 in. maple butcher block (B1) | Cabinet stand base plate through-bolts: 12 x M8 x 80 hex, class 8.8 (B9) | 26811.6 | M8 through the bench top |
| Bench frame: 2 in. square 14 ga legs, top and lower rails, bolted (B1) | Bench anchor clip bolts: 3/8-16 x 4 in. through the legs, spacers, nylon-insert nuts (4) (B7) | 1084.8 | 3/8-16 through both walls of each leg |
| Bench foot plates, 2-1/2 in. square, with anchor holes (B1) | Bench leveling feet, 1/2-13 (B1) | 3217.6 | each glide's 1/2-13 stud in its foot plate's nut |
| T-slot base and support rails | Base-frame hold-down: 6 x M6 x 60 SHCS up through the bench top, fender washers (B3) | 393.0 | M6 into the base rail's bottom slot |
| Gantry uprights | Front-post foot screws: M12 x 35 flat heads (2), bracket M6 button heads (8) (B2) | 1031.6 | M12 into the post's end tap |
| Gantry braces: a diagonal per side, two knee braces at the back | Brace pivot screws: M8 x 25 SHCS into the braces' end taps (8), M6 SHCS into the faces' T-nuts (8) | 1104.1 | M8 into the braces' end taps (80/20 30-7059) |
| Brace pivot screws: M8 x 25 SHCS into the braces' end taps (8), M6 SHCS into the faces' T-nuts (8) | Brace pivot T-nuts: 13129 in the 45 posts (6), 13117 in the back beam (2) | 1187.5 | screws threaded into the T-nuts |
| Front knee brace screws: M8 x 16 SHCS and 8.51 mm washers (4) | Front knee brace T-nuts: 13049 in the posts (2), 13025 in the beam (2) | 1321.1 | screws threaded into the T-nuts |
| Front-post foot plates: 5/8 in. 6061-T651, 150 x 130 (2) (B2) | Front-post foot screws: M12 x 35 flat heads (2), bracket M6 button heads (8) (B2) | 276.5 | flat heads countersunk in the plate; bracket screws in its M6 taps |
| Front-post foot plates: 5/8 in. 6061-T651, 150 x 130 (2) (B2) | Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC boot (C5) | 4538.5 | the cord laid over the foot plate (drawn flat) |
| Foot-plate through-bolts: 8 x M8 x 80 hex, class 8.8 (B2) | Foot-plate bolts under the bench top: fender washers and nylon-insert nuts (B2) | 4021.2 | washers and nuts on the bolts |
| Foot-plate through-bolts: 8 x M8 x 80 hex, class 8.8 (B2) | Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC boot (C5) | 252.0 | the cord laid over the plate's bolt heads (drawn flat) |
| Front-post foot screws: M12 x 35 flat heads (2), bracket M6 button heads (8) (B2) | Front-post bracket T-nuts: 80/20 13129 (4) (B2) | 678.6 | bracket screws into the T-nuts |
| Base-frame hold-down: 6 x M6 x 60 SHCS up through the bench top, fender washers (B3) | Base-frame hold-down T-nuts: 80/20 13117 in the base rails' bottom slots (6) (B3) | 1017.9 | M6 into the T-nuts |
| Base-frame knee brace screws: M8 x 16 SHCS and 8.51 mm washers (16) (B10) | Base-frame knee brace T-nuts: 80/20 13025 (16) (B10) | 4818.6 | M8 into the T-nuts |
| Bracket screws, M6 button heads: x 12 (42), x 16 into the 45 posts (10) | Drop-in T-nuts, 80/20 13117 (42) and 13129 in the 45 posts (10) | 8370.3 | screws threaded into the T-nuts |
| SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos) | LINOS F-Theta-Ronar f = 254 mm (datasheet drawing) | 5913.7 | lens nose screwed into the head (M85 x 1) |
| Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | XY2-100 plug at the head (DB-25) [plug] | 34703.1 | the plug on DIGITAL_IN, in the head's keep-out for it |
| Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | XY2-100 plug at the head (DB-25) [jackscrews] | 1218.4 | the plug on DIGITAL_IN, in the head's keep-out for it |
| Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | +-15 V plug at the head (DB-9) [plug] | 17875.3 | the plug on POWER IN, in the head's keep-out for it |
| Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | +-15 V plug at the head (DB-9) [jackscrews] | 1094.6 | the plug on POWER IN, in the head's keep-out for it |
| Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | Head cooling water in hose, Ø6 PU (L7) | 1131.0 | the hose on its push-in, in the head's keep-out for it |
| Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | Head cooling water out hose, Ø6 PU (L7) | 1131.0 | the hose on its push-in, in the head's keep-out for it |
| LINOS label | Beam-tube lens collar, clamped on the lens (MK-10) | 21.7 | #348: the lens's printed label is under the collar: note its serial before fitting MK-10 |
| Scan-head flange plate (MK-09) | Head-plate top flange on both cross-beams (MK-09) | 38908.8 | top flange welded to the flange plate |
| IPG YLR-400-SM-EOS, 6U 19 in. water-cooled chassis (listing photos, IPG cabinet table) | Fiber bend restrictor (Lapp SKINTOP BS-M 16 gland, on the chassis' rear strip) | 1608.5 | restrictor on the laser's rear connector strip |
| IPG YLR-400-SM-EOS, 6U 19 in. water-cooled chassis (listing photos, IPG cabinet table) | Keep-out: the laser's mating plugs and water hose ends | 7087.0 | plugs on the strip's sockets, hoses on the water fittings |
| Laser chocks: 6061 angle, 80 long, 2 mm off the chassis: 4 x 2 x 2 x 1/4 in., 2 x 1 x 1 x 1/8 in. (B4) | Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC boot (C5) | 1570.8 | the cord laid over the chock's 1/4 in. leg (drawn flat) |
| Fiber supports: 80/20 30-3030 mast, boom, drop and the drop's tie (L12) | Fiber mast: two more 80/20 30-4302 brackets on the plate, its M8 x 25 flat head (B5) | 102.6 | flat head in the mast's end bore; bracket screws in its slots |
| Fiber supports: M6 button heads (14), the disc's four among them (L12) | Fiber supports: 13117 T-nuts (10) (L12) | 1906.8 | screws threaded into the T-nuts |
| Fiber supports: M6 button heads (14), the disc's four among them (L12) | Fiber supports: the spare's reel, 12 in. PVC ring on a 1/4 in. 5052 disc (L12) | 718.2 | the disc's screws through it |
| Fiber mast base plate: 1/2 in. 6061-T651, 152 x 145 (B5) | Fiber mast: two more 80/20 30-4302 brackets on the plate, its M8 x 25 flat head (B5) | 452.4 | its flat head countersunk; bracket screws in its M6 taps |
| Mast base plate through-bolts: 4 x M8 x 80 hex, class 8.8 (B5) | Mast base plate bolts under the bench top: fender washers and nylon-insert nuts (B5) | 2010.6 | washers and nuts on the bolts |
| Fiber mast: two more 80/20 30-4302 brackets on the plate, its M8 x 25 flat head (B5) | Fiber mast bracket T-nuts: 80/20 13117 (2) (B5) | 317.8 | bracket screws into the T-nuts |
| Boom wall tie: Unistrut P1000 channel, 300 long, on the wall (B5; the wall assumed at y 700) | Boom wall tie: channel to the wall, 3/8 in. anchors (2) (B5) | 378.7 | anchors through the channel |
| Boom wall tie: 2 x 2 x 1/4 in. steel angle, 60 wide, onto the boom's top (B5) | Boom wall tie: 1/2-13 bolts into P1010 spring nuts (2), M6 into the boom's slot (2) (B5) | 1608.8 | bolts through the angle |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Poured-in-place door gasket | 4704.6 | the bead pressed on the collar's rolled edge, as Saginaw's STEP has it |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Quarter-turn latches SCE-DLSBB (2, moved to the door's corners): bezel, insert, nut, spring | 15.4 | latch cam behind the rim's lip |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Concealed hinges SCE-3918SS (2) | 553.9 | hinge on the body |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Concealed hinges' screws (4) | 394.6 | hinge on the body |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | IP68 cable glands M16, back wall (spare) | 373.5 | gland in the back wall |
| Poured-in-place door gasket | Quarter-turn latches SCE-DLSBB (2, moved to the door's corners): bezel, insert, nut, spring | 939.7 | latch inside the gasket line |
| Box door (the lid): window bore, camera port | Concealed hinges SCE-3918SS (2) | 2979.2 | hinge on the door |
| Quarter-turn latches SCE-DLSBB (2, moved to the door's corners): bezel, insert, nut, spring | Quarter-turn latch cams (2, under the flange) | 2747.8 | the cam on the latch's shaft |
| Concealed hinges SCE-3918SS (2) | Concealed hinges' L-pins (2) | 989.5 | L-pins and screws in the hinges |
| Concealed hinges SCE-3918SS (2) | Concealed hinges' screws (4) | 1537.8 | L-pins and screws in the hinges |
| Panel studs: 3/8-16 collar studs, the front 2 (the back 2 cut off flush: under the stage's ends) | Stud nuts, 3/8-16 (2) | 1.3 | nut on the stud |
| Window retaining flange (MK-02) | Window-stack screws, M3 x 12 flat head, flush (8) | 205.6 | screws |
| Well-block heaters, 4 x Ø6 x 20, 50 W, from both ends (T3) | Well-block heaters: leads (KT-CP0013, 215 mm: Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), to their splices | 0.7 | leads leave the cartridges |
| Heater plate 112 x 51 x 24 (MK-25) | Dowel pins Ø4 x 8, heater plate to substrate (2) | 3.0 | pins pressed in the heater plate |
| Heater plate 112 x 51 x 24 (MK-25) | Substrate screws, M3 x 25 socket head from below (4) | 93.9 | screw heads in their counterbores |
| Heater plate 112 x 51 x 24 (MK-25) | Plate heaters: leads (KT-CP0013: 2 each, Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), along the grooves and down the rod to the potted plug | 1.8 | heaters in their holes |
| Plate heaters, 4 x Ø6 x 20, 50 W (T3) | Plate heaters: leads (KT-CP0013: 2 each, Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), along the grooves and down the rod to the potted plug | 9.4 | leads leave the cartridges |
| Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) | Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c | 2.2 | 3/8 in. stub bonded in the collector's end port |
| Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) | Exhaust collector's left port stub, 3/8 in. x 0.035 304, bonded in MK-27c | 2.2 | 3/8 in. stub bonded in the collector's end port |
| Well-block heater and TC leads: 8 x M16878/4 18 AWG extensions on BS18-C splices, laced, to the back-wall gland | Well-block heaters: leads (KT-CP0013, 215 mm: Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), to their splices | 63.3 | leads from the heaters |
| Well-block heater and TC leads: 8 x M16878/4 18 AWG extensions on BS18-C splices, laced, to the back-wall gland | IP68 cable glands M20, back wall (well-block leads) | 137.2 | leads through the gland |
| Potted lead plug, vacuum epoxy (MK-06) | Plate heaters: leads (KT-CP0013: 2 each, Ø3.08 sleeve over the first 41 mm, Ø1.86 braid), along the grooves and down the rod to the potted plug | 5.1 | leads into the potted plug |
| Zaber X-LSM150B-E03 recoater stage | X-LSM carriage | 25.7 | the stage's own carriage |
| Zaber X-LSM150B-E03 recoater stage | Zaber X-LSM150B-E03 knob, M8 receptacles, terminal block, LED | 681.5 | knob and connectors in the controller housing |
| X-LSM carriage | Bracket screws to the carriage, 4 x M3 x 6 (MK-28) | 20.0 | M3 in the carriage's taps (hole positions: mp_checks) |
| Carriage bracket and arm (MK-28) | Arm screws: 2 x M3 x 6 button (hopper), M3 x 10 (bracket) (MK-28) | 23.3 | M3 in the arm's and bracket's taps (hole positions: mp_checks) |
| Cord clamp (MK-28) | Cord-clamp screws, 2 x M2 x 3 button head (MK-28) | 3.6 | M2 in the clamp's taps (hole positions: mp_checks) |
| Vibration motor, QFF-130DHVZ-12290 (12 V, 11000 rpm) | Vibration motor weight, swept disc Ø18 x 7.2 (clearance) | 942.0 | the weight's own sweep |
| AE sensor on the rod-end block: MISTRAS R15I-AST (MON5) | AE cable to the decoupler, RG58C/U (MON5) | 28.1 | cable on the sensor |
| X-VSR20A M8 cable: X-USBDC to the PC | Zaber X-VSR20A knob, M8 receptacles, terminal block, LED | 163.8 | plug on the stage's connector |
| Lid interlock: Omron D4NS-2CF safety switch (S5), top-entry key, on the box's latch-side wall | Lid interlock key: Omron D4DS-K1 on its L-bracket on the door (S5) | 162.5 | the key in its switch's head |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): front body | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float tube | 8573.3 | bodies of one part |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): front body | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float | 2120.5 | bodies of one part |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): front body | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): scale | 16092.4 | bodies of one part |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float tube | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float | 21.7 | bodies of one part |
| Gas panel: RMC-104 inlet bushing, 1/2 MNPT x 3/8 FNPT (McMaster 50785K66) | Gas panel: RMC-104 inlet adapter, 3/8 MNPT x 9/16-18 B-size male, CGA 022 (McMaster 79215A713) | 208.2 | 3/8 NPT made up in the bushing |
| Gas panel: argon main valve G-01, 24 VDC NC, DIN plug (McMaster 8077K237): valve body | Gas panel: G-01 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in | 352.6 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: argon main valve G-01, 24 VDC NC, DIN plug (McMaster 8077K237): valve body | Gas panel: G-01 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out | 352.6 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): body | Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): bonnet | 17.0 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): body | Gas panel: needle valve fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in | 397.0 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): body | Gas panel: needle valve fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out | 397.0 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): bonnet | Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): knob | 1.5 | the valve's bodies and its 1/4 NPT fittings |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): housing | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): window | 35.2 | bodies of one part |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): housing | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): display | 3.8 | bodies of one part |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): housing | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): grille | 1.0 | bodies of one part |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): window | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): display | 234.0 | bodies of one part |
| Argon supply: cylinder stand, 2 cylinders, panel on top, 11 ga. steel (Justrite 35306): uprights | Argon supply: cylinder stand, 2 cylinders, panel on top, 11 ga. steel (Justrite 35306): base | 33953.6 | bodies of one part |
| Argon supply: size 300 cylinder 1, UHP argon, CGA 580 valve (Sherwood GSV58061 class): valve | Argon supply: pigtail 1 ends, CGA 580, check valve at the cylinder (Harris 9103361): a | 272.6 | CGA 580 nut on the valve's outlet |
| Argon supply: size 300 cylinder 2, UHP argon, CGA 580 valve (Sherwood GSV58061 class): valve | Argon supply: pigtail 2 ends, CGA 580, check valve at the cylinder (Harris 9103361): a | 272.6 | CGA 580 nut on the valve's outlet |
| Argon supply: Harris two-cylinder header, left, 1/2 in. brass (9103310), on the stand's panel (9103308): header | Argon supply: Harris two-cylinder header, left, 1/2 in. brass (9103310), on the stand's panel (9103308): valves | 29931.5 | bodies of one part |
| Argon supply: Harris two-cylinder header, left, 1/2 in. brass (9103310), on the stand's panel (9103308): header | Argon supply: Harris two-cylinder header, left, 1/2 in. brass (9103310), on the stand's panel (9103308): u bolt | 957.5 | bodies of one part |
| Argon supply: Harris two-cylinder header, left, 1/2 in. brass (9103310), on the stand's panel (9103308): valves | Argon supply: pigtail 1 ends, CGA 580, check valve at the cylinder (Harris 9103361): b | 452.4 | CGA 580 nut on the header's inlet |
| Argon supply: Harris two-cylinder header, left, 1/2 in. brass (9103310), on the stand's panel (9103308): valves | Argon supply: pigtail 2 ends, CGA 580, check valve at the cylinder (Harris 9103361): b | 452.4 | CGA 580 nut on the header's inlet |
| Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): body | Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): gauges | 779.1 | bodies of one part |
| Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): body | Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): inlet | 242.0 | bodies of one part |
| Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): body | Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): outlet | 2457.8 | bodies of one part |
| Exhaust hex reducing nipple, 3/4 x 1/2 MNPT, brass (Parker 216P-12-8) | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | 37.5 | 1/2 NPT in the housing's inlet |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): lid | 28.4 | bodies of one part |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): bail clips | 119.8 | bodies of one part |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | Exhaust HEPA cradle (made: 6061, a V on the bench) | 1403.5 | housing resting in its V blocks (line contact) |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): lid | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): bail clips | 11.8 | bodies of one part |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): lid | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): hepa element | 15733.3 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): housing | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): window | 35.2 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): housing | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): display | 3.8 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): housing | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): grille | 1.0 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): window | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): display | 234.0 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): lid hinges | 548.0 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): display | 32.6 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): overlay | 219.2 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): display | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): overlay | 1987.1 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): sensor housing | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): valves fittings | 282.4 | bodies of one part |
| Well-block heater and TC leads: block TC KMTXL-062U-6, sheath (bent), transition, spring, TT-K-24 lead to the back-wall gland | IP68 cable glands M20, back wall (well-block leads) | 8.7 | leads through the gland |
| Zaber X-LSM150B-E03 knob, M8 receptacles, terminal block, LED | Recoater M8 cordset plug, right-angle female (Murrelektronik 7000-08101) | 267.2 | plug on the stage's connector |
| Zaber X-VSR20A knob, M8 receptacles, terminal block, LED | X-VSR20A chain plug: field-wireable M8 male (Murrelektronik 7000-08611) on the recoater cordset | 324.0 | plug on the stage's 'next' receptacle |
| Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [body, feet, door] | Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [studs, hinges, clamps] | 2079.8 | one bought part's own bodies (#352) |
| Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [body, feet, door] | Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [gasket, latches] | 10368.8 | one bought part's own bodies (#352) |
| Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [studs, hinges, clamps] | Control cabinet, 24 x 24 x 8 in wall-mount steel enclosure, back panel [gasket, latches] | 1877.1 | one bought part's own bodies (#352) |
| SOLO SL4848-VR-D, zone 1 (plate) (door) [bezel] | SOLO SL4848-VR-D, zone 1 (plate) (door) [display] | 320.0 | one bought part's own bodies (#352) |
| SOLO SL4848-VR-D, zone 1 (plate) (door) [case] | SOLO SL4848-VR-D, zone 1 (plate) (door) [terminals] | 494.7 | one bought part's own bodies (#352) |
| SOLO SL4848-VR-D, zone 2 (block) (door) [bezel] | SOLO SL4848-VR-D, zone 2 (block) (door) [display] | 320.0 | one bought part's own bodies (#352) |
| SOLO SL4848-VR-D, zone 2 (block) (door) [case] | SOLO SL4848-VR-D, zone 2 (block) (door) [terminals] | 494.7 | one bought part's own bodies (#352) |
| CN708 limit controller (K2, latching) (door) [bezel] | CN708 limit controller (K2, latching) (door) [display] | 428.8 | one bought part's own bodies (#352) |
| CN708 limit controller (K2, latching) (door) [case] | CN708 limit controller (K2, latching) (door) [terminals] | 197.9 | one bought part's own bodies (#352) |
| SDR-240-24, 24 V control supply [case] | SDR-240-24, 24 V control supply [screws] | 30.2 | one bought part's own bodies (#352) |
| SDR-240-24, 24 V control supply [case] | SDR-240-24, 24 V control supply [label] | 636.9 | one bought part's own bodies (#352) |
| SDR-240-24, 24 V control supply [case] | SDR-240-24, 24 V control supply [led] | 33.7 | one bought part's own bodies (#352) |
| Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) [housings] | Pi output interface: 8 x Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) [screws] | 821.3 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [Pi 5 GPIO header base, MCC 128 40-way header, MCC 128 address header, SSQ-120-03-T-D under the MCC 128 body, MCC 134 40-way header, MCC 134 address header, MCC 134 address shunts, SSQ-120-03-T-D under the MCC 134 body] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [Pi 5 GPIO header pins, MCC 128 40-way leads, MCC 128 address pins, SSQ-120-03-T-D under the MCC 128 tails, MCC 134 40-way leads, MCC 134 address pins, SSQ-120-03-T-D under the MCC 134 tails] | 259.5 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [Pi 5 GPIO header base, MCC 128 40-way header, MCC 128 address header, SSQ-120-03-T-D under the MCC 128 body, MCC 134 40-way header, MCC 134 address header, MCC 134 address shunts, SSQ-120-03-T-D under the MCC 134 body] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 board, MCC 134 board] | 2.2 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [Pi 5 GPIO header pins, MCC 128 40-way leads, MCC 128 address pins, SSQ-120-03-T-D under the MCC 128 tails, MCC 134 40-way leads, MCC 134 address pins, SSQ-120-03-T-D under the MCC 134 tails] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 board, MCC 134 board] | 9.0 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 board, MCC 134 board] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 terminal screws, standoffs under the MCC 128, MCC 134 terminal screws, standoffs under the MCC 134, clip, connectors] | 106.7 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 board, MCC 134 board] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 134 posts] | 21.7 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 terminal blocks, MCC 134 terminal blocks] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 terminal screws, standoffs under the MCC 128, MCC 134 terminal screws, standoffs under the MCC 134, clip, connectors] | 55.8 | one bought part's own bodies (#352) |
| Pi node: Raspberry Pi 5, MCC 134, MCC 128 [MCC 128 terminal screws, standoffs under the MCC 128, MCC 134 terminal screws, standoffs under the MCC 134, clip, connectors] | Pi node: Raspberry Pi 5, MCC 134, MCC 128 [boards] | 25.5 | one bought part's own bodies (#352) |
| K1 heater contactor (E-stop, HEAT_EN) [body] | K1 heater contactor (E-stop, HEAT_EN) [aux block] | 13.3 | one bought part's own bodies (#352) |
| K1 heater contactor (E-stop, HEAT_EN) [body] | K1 heater contactor (E-stop, HEAT_EN) [screws, aux block screws] | 221.9 | one bought part's own bodies (#352) |
| K1 heater contactor (E-stop, HEAT_EN) [aux block] | K1 heater contactor (E-stop, HEAT_EN) [screws, aux block screws] | 148.0 | one bought part's own bodies (#352) |
| K2 heater contactor (CN708 limit) [body] | K2 heater contactor (CN708 limit) [aux block] | 13.3 | one bought part's own bodies (#352) |
| K2 heater contactor (CN708 limit) [body] | K2 heater contactor (CN708 limit) [screws, aux block screws] | 221.9 | one bought part's own bodies (#352) |
| K2 heater contactor (CN708 limit) [aux block] | K2 heater contactor (CN708 limit) [screws, aux block screws] | 148.0 | one bought part's own bodies (#352) |
| SSR zone 1: Crydom D1D20 on heat sink [cover] | SSR zone 1: Crydom D1D20 on heat sink [screws] | 68.3 | one bought part's own bodies (#352) |
| SSR zone 2: Crydom D1D20 on heat sink [cover] | SSR zone 2: Crydom D1D20 on heat sink [screws] | 68.3 | one bought part's own bodies (#352) |
| DDR-30G-12, 12 V for the hopper's vibration motor (M3) [body] | DDR-30G-12, 12 V for the hopper's vibration motor (M3) [screws] | 40.4 | one bought part's own bodies (#352) |
| DDR-30G-12, 12 V for the hopper's vibration motor (M3) [body] | DDR-30G-12, 12 V for the hopper's vibration motor (M3) [led] | 3.5 | one bought part's own bodies (#352) |
| HRP-600-24 heater supply (24 V 27 A) [case] | HRP-600-24 heater supply (24 V 27 A) [terminals, fan] | 1178.1 | one bought part's own bodies (#352) |
| HRP-600-24 heater supply (24 V 27 A) [terminals, fan] | HRP-600-24 heater supply (24 V 27 A) [screws] | 570.2 | one bought part's own bodies (#352) |
| Cabinet stand: two 30 mm T-slot uprights | Cabinet stand screws: M8 x 25 flat heads (4), bracket M6 button heads (30) (B9) | 191.7 | M8 flat heads in the uprights' end bores; bracket screws in their slots |
| Cabinet table (#408): two 30 mm T-slot front legs | Cabinet stand screws: M8 x 25 flat heads (4), bracket M6 button heads (30) (B9) | 191.7 | M8 flat heads in the legs' end bores; bracket screws in their slots |
| Cabinet stand base plates: 1/2 in. 6061-T651, 129 x 90 (4: under the uprights and the table's legs) (B9) | Cabinet stand screws: M8 x 25 flat heads (4), bracket M6 button heads (30) (B9) | 3392.9 | flat heads countersunk; bracket screws in its M6 taps |
| Cabinet stand base plate through-bolts: 12 x M8 x 80 hex, class 8.8 (B9) | Cabinet stand bolts under the bench top: fender washers and nylon-insert nuts (B9) | 6031.9 | washers and nuts on the bolts |
| Cabinet stand screws: M8 x 25 flat heads (4), bracket M6 button heads (30) (B9) | Cabinet stand bracket T-nuts: 80/20 13117 (15) (B9) | 2383.5 | bracket screws into the T-nuts |
| Safety relay box: interlock station, IDEC FB3W-413Z [cover] | Safety relay box: interlock station, IDEC FB3W-413Z [screws] | 51.0 | one bought part's own bodies (#352) |
| RESET push button (blue), IDEC HW1B-M1F10-S [button, blocks] | RESET push button (blue), IDEC HW1B-M1F10-S [adapter] | 6254.9 | one bought part's own bodies (#352) |
| RESET push button (blue), IDEC HW1B-M1F10-S [button, blocks] | RESET push button (blue), IDEC HW1B-M1F10-S [screws] | 79.3 | one bought part's own bodies (#352) |
| Key switch, 2 position, IDEC HW1K-2PB11 [bezel] | Key switch, 2 position, IDEC HW1K-2PB11 [cylinder, screws] | 2555.9 | one bought part's own bodies (#352) |
| Key switch, 2 position, IDEC HW1K-2PB11 [cylinder, screws] | Key switch, 2 position, IDEC HW1K-2PB11 [key] | 3.2 | one bought part's own bodies (#352) |
| Key switch, 2 position, IDEC HW1K-2PB11 [cylinder, screws] | Key switch, 2 position, IDEC HW1K-2PB11 [blocks] | 158.5 | one bought part's own bodies (#352) |
| Key switch, 2 position, IDEC HW1K-2PB11 [adapter] | Key switch, 2 position, IDEC HW1K-2PB11 [blocks] | 12509.7 | one bought part's own bodies (#352) |
| E-stop, 40 mm mushroom (3 NC), IDEC XW1E-BV403M-R [housing] | E-stop, 40 mm mushroom (3 NC), IDEC XW1E-BV403M-R [screws] | 95.0 | one bought part's own bodies (#352) |
| 120 mm fan blowing on the enclosure (E7) [frame] | 120 mm fan blowing on the enclosure (E7) [rotor] | 1.3 | one bought part's own bodies (#352) |
| 120 mm fan blowing on the enclosure (E7) [frame] | 120 mm fan blowing on the enclosure (E7) [leads] | 28.8 | one bought part's own bodies (#352) |
| XY2-100 plug at the RTC4 (DB-25) [plug] | XY2-100 plug at the RTC4 (DB-25) [jackscrews] | 1216.5 | one bought part's own bodies (#352) |
| XY2-100 plug at the head (DB-25) [plug] | XY2-100 plug at the head (DB-25) [jackscrews] | 1216.5 | one bought part's own bodies (#352) |
| +-15 V plug at the head (DB-9) [plug] | +-15 V plug at the head (DB-9) [jackscrews] | 1094.5 | one bought part's own bodies (#352) |
| Laser control plug at the RTC4 (DE-9, slim hood) [plug] | Laser control plug at the RTC4 (DE-9, slim hood) [jackscrews] | 1093.0 | one bought part's own bodies (#352) |
| Laser control plug at the laser (DB-25, socket position est.) [plug] | Laser control plug at the laser (DB-25, socket position est.) [jackscrews] | 1216.5 | one bought part's own bodies (#352) |
| Laser INTERLOCK plug (DB-9 est.; the EOS unit's connector is to be mapped on arrival) [plug] | Laser INTERLOCK plug (DB-9 est.; the EOS unit's connector is to be mapped on arrival) [jackscrews] | 1094.5 | one bought part's own bodies (#352) |

**Apertures round the scanned beam** (lens axis at (0, -30); envelope = chief rays from the mirrors, est. 394.3 mm above the bed, to the field, plus the beam's own half-width; the field is the T3 plate's three blanks (104 x 45 mm at (0, 8.5)) in the box states and the Ø40 in the cube and for the Ø40 swapped into FT-1; the last column takes the worst of the CAD's pivot and the process worker's 296-439 mm):

| state | element | height_above_bed_mm | opening_r_mm | need_r_mm | margin_mm | margin_over_pivot_range_mm |
|---|---|---|---|---|---|---|
| S2 | door bore (Ø94) | 163.8 | 47.0 | 20.97 | 26.03 | 24.65 |
| S2 | inner clamp ring (Ø90) | 157.8 | 45.0 | 20.7 | 24.3 | 22.97 |
| S2 | window ring ledge (Ø90) | 167.7 | 45.0 | 21.15 | 23.85 | 22.44 |
| S2 | window clear aperture (Ø90) | 172.7 | 45.0 | 21.38 | 23.62 | 22.17 |
| S2 | window flange, lower face (Ø88 about the tube) | 173.2 | 44.0 | 17.9 | 26.1 | 24.64 |
| S2 | window flange, upper face (Ø88 about the tube) | 179.2 | 44.0 | 18.17 | 25.83 | 24.32 |
| S2 | cover slide holder (Ø92) | 125.5 | 46.0 | 22.75 | 23.25 | 22.19 |
| S2 | cover slide holder top (Ø92) | 157.8 | 46.0 | 24.2 | 21.8 | 20.47 |
| S2 | beam tube lower spigot (Ø88) | 182.2 | 44.0 | 18.3 | 25.7 | 24.16 |
| S2 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 22.93 | 17.07 | 14.67 |
| S2 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 23.07 | 16.93 | 14.5 |
| S2 | dump aperture (Ø66.3, EKSMA 990-0820) | 115.3 | 33.15 | 25.29 | 7.86 | 6.89 |
| S2 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 52.0 | 18.16 | 33.84 | 29.99 |
| S2 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 35.0 | 10.75 | 24.25 | 19.5 |
| FT-1 | door bore (Ø94) | 163.8 | 47.0 | 36.87 | 10.13 | 7.86 |
| FT-1 | inner clamp ring (Ø90) | 157.8 | 45.0 | 37.37 | 7.63 | 4.99 |
| FT-1 | window ring ledge (Ø90) | 167.7 | 45.0 | 36.55 | 8.45 | 6.43 |
| FT-1 | window clear aperture (Ø90) | 172.7 | 45.0 | 36.27 | 8.73 | 6.93 |
| FT-1 | window flange, lower face (Ø88 about the tube) | 173.2 | 44.0 | 36.25 | 7.75 | 4.47 |
| FT-1 | window flange, upper face (Ø88 about the tube) | 179.2 | 44.0 | 35.25 | 8.75 | 5.37 |
| FT-1 | cover slide holder (Ø92) | 125.5 | 46.0 | 41.5 | 4.5 | 2.77 |
| FT-1 | cover slide holder top (Ø92) | 157.8 | 46.0 | 38.94 | 7.06 | 5.49 |
| FT-1 | beam tube lower spigot (Ø88) | 182.2 | 44.0 | 34.75 | 9.25 | 5.82 |
| FT-1 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 26.99 | 13.01 | 10.98 |
| FT-1 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 26.87 | 13.13 | 11.13 |
| FT-1 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 52.0 | 25.86 | 26.14 | 20.01 |
| FT-1 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 35.0 | 13.17 | 21.83 | 14.27 |
| FT-1 (bed d40) | door bore (Ø94) | 163.8 | 47.0 | 20.97 | 26.03 | 24.65 |
| FT-1 (bed d40) | inner clamp ring (Ø90) | 157.8 | 45.0 | 20.7 | 24.3 | 22.97 |
| FT-1 (bed d40) | window ring ledge (Ø90) | 167.7 | 45.0 | 21.15 | 23.85 | 22.44 |
| FT-1 (bed d40) | window clear aperture (Ø90) | 172.7 | 45.0 | 21.38 | 23.62 | 22.17 |
| FT-1 (bed d40) | window flange, lower face (Ø88 about the tube) | 173.2 | 44.0 | 17.9 | 26.1 | 24.64 |
| FT-1 (bed d40) | window flange, upper face (Ø88 about the tube) | 179.2 | 44.0 | 18.17 | 25.83 | 24.32 |
| FT-1 (bed d40) | cover slide holder (Ø92) | 125.5 | 46.0 | 22.75 | 23.25 | 22.19 |
| FT-1 (bed d40) | cover slide holder top (Ø92) | 157.8 | 46.0 | 24.2 | 21.8 | 20.47 |
| FT-1 (bed d40) | beam tube lower spigot (Ø88) | 182.2 | 44.0 | 18.3 | 25.7 | 24.16 |
| FT-1 (bed d40) | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 22.93 | 17.07 | 14.67 |
| FT-1 (bed d40) | lens collar floor ring (Ø80) | 288.1 | 40.0 | 23.07 | 16.93 | 14.5 |
| FT-1 (bed d40) | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 52.0 | 18.16 | 33.84 | 29.99 |
| FT-1 (bed d40) | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 35.0 | 10.75 | 24.25 | 19.5 |
| FT-1V | window ring ledge / flange (Ø44) | 244.1 | 22.0 | 14.94 | 7.06 | 3.9 |
| FT-1V | window top | 253.6 | 22.0 | 13.92 | 8.08 | 4.8 |
| FT-1V | cover slide holder (Ø44) | 130.0 | 22.0 | 17.17 | 4.83 | 3.15 |
| FT-1V | beam tube lower spigot (Ø50) | 258.1 | 25.0 | 16.44 | 8.56 | 5.22 |
| FT-1V | beam tube upper spigot (Ø50) | 286.5 | 25.0 | 13.4 | 11.6 | 7.9 |
| FT-1V | LINOS exit: ring round the protective glass (Ø104) | 299.5 | 52.0 | 18.01 | 33.99 | 30.13 |
| FT-1V | LINOS entrance: clear aperture (Ø70, datasheet) | 368.6 | 35.0 | 10.6 | 24.4 | 19.64 |


**The scan field each aperture passes** (#348): the largest round field, centered on the bed's field, whose scanned beam clears each opening, at the CAD's pivot and over the 296-439 mm range (pivots below an opening skipped). The smallest in each state is the field to set as the scan card's limit: S2 Ø62.1; FT-1 Ø120.3; FT-1 (bed d40) Ø106; FT-1V Ø49. Where the bed's own field is wider than that (FT-1's three blanks: corners at Ø113.3 round their center), it still passes as the rectangle it is (the aperture table above), so its limit there is that rectangle, not a circle. The LINOS lens's own field is 157 x 157 mm, so a command to its full field would put the beam on the window stack and the tube.

| state | element | height_above_bed_mm | opening_d_mm | field_d_max_mm | field_d_max_over_pivot_range_mm | bed_field_d_mm |
|---|---|---|---|---|---|---|
| S2 | door bore (Ø94) | 163.8 | 94.0 | 129.0 | 124.3 | 40.0 |
| S2 | inner clamp ring (Ø90) | 157.8 | 90.0 | 121.0 | 117.1 | 40.0 |
| S2 | window ring ledge (Ø90) | 167.7 | 90.0 | 122.9 | 118.5 | 40.0 |
| S2 | window clear aperture (Ø90) | 172.7 | 90.0 | 123.7 | 119.1 | 40.0 |
| S2 | window flange, lower face (Ø88 about the tube) | 173.2 | 88.0 | 132.6 | 127.4 | 40.0 |
| S2 | window flange, upper face (Ø88 about the tube) | 179.2 | 88.0 | 134.2 | 128.5 | 40.0 |
| S2 | cover slide holder (Ø92) | 125.5 | 92.0 | 108.2 | 106.0 | 40.0 |
| S2 | cover slide holder top (Ø92) | 157.8 | 92.0 | 112.6 | 109.3 | 40.0 |
| S2 | beam tube lower spigot (Ø88) | 182.2 | 88.0 | 135.0 | 129.1 | 40.0 |
| S2 | beam tube upper spigot (Ø80) | 285.1 | 80.0 | 161.8 | 140.8 | 40.0 |
| S2 | lens collar floor ring (Ø80) | 288.1 | 80.0 | 164.2 | 142.0 | 40.0 |
| S2 | dump aperture (Ø66.3, EKSMA 990-0820) | 115.3 | 66.3 | 62.2 | 62.1 | 40.0 |
| S2 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 104.0 | 310.5 | 223.4 | 40.0 |
| S2 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 70.0 | 694.6 | 270.4 | 40.0 |
| FT-1 | door bore (Ø94) | 163.8 | 94.0 | 146.0 | 137.1 | 113.3 |
| FT-1 | inner clamp ring (Ø90) | 157.8 | 90.0 | 138.0 | 126.7 | 113.3 |
| FT-1 | window ring ledge (Ø90) | 167.7 | 90.0 | 139.9 | 133.5 | 113.3 |
| FT-1 | window clear aperture (Ø90) | 172.7 | 90.0 | 140.7 | 136.0 | 113.3 |
| FT-1 | window flange, lower face (Ø88 about the tube) | 173.2 | 88.0 | 137.1 | 121.6 | 113.3 |
| FT-1 | window flange, upper face (Ø88 about the tube) | 179.2 | 88.0 | 142.6 | 125.7 | 113.3 |
| FT-1 | cover slide holder (Ø92) | 125.5 | 92.0 | 125.2 | 120.3 | 113.3 |
| FT-1 | cover slide holder top (Ø92) | 157.8 | 92.0 | 129.6 | 126.3 | 113.3 |
| FT-1 | beam tube lower spigot (Ø88) | 182.2 | 88.0 | 145.5 | 127.9 | 113.3 |
| FT-1 | beam tube upper spigot (Ø80) | 285.1 | 80.0 | 178.8 | 157.8 | 113.3 |
| FT-1 | lens collar floor ring (Ø80) | 288.1 | 80.0 | 181.2 | 159.0 | 113.3 |
| FT-1 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 104.0 | 293.5 | 206.4 | 113.3 |
| FT-1 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 70.0 | 677.6 | 253.4 | 113.3 |
| FT-1 (bed d40) | door bore (Ø94) | 163.8 | 94.0 | 129.0 | 124.3 | 40.0 |
| FT-1 (bed d40) | inner clamp ring (Ø90) | 157.8 | 90.0 | 121.0 | 117.1 | 40.0 |
| FT-1 (bed d40) | window ring ledge (Ø90) | 167.7 | 90.0 | 122.9 | 118.5 | 40.0 |
| FT-1 (bed d40) | window clear aperture (Ø90) | 172.7 | 90.0 | 123.7 | 119.1 | 40.0 |
| FT-1 (bed d40) | window flange, lower face (Ø88 about the tube) | 173.2 | 88.0 | 132.6 | 127.4 | 40.0 |
| FT-1 (bed d40) | window flange, upper face (Ø88 about the tube) | 179.2 | 88.0 | 134.2 | 128.5 | 40.0 |
| FT-1 (bed d40) | cover slide holder (Ø92) | 125.5 | 92.0 | 108.2 | 106.0 | 40.0 |
| FT-1 (bed d40) | cover slide holder top (Ø92) | 157.8 | 92.0 | 112.6 | 109.3 | 40.0 |
| FT-1 (bed d40) | beam tube lower spigot (Ø88) | 182.2 | 88.0 | 135.0 | 129.1 | 40.0 |
| FT-1 (bed d40) | beam tube upper spigot (Ø80) | 285.1 | 80.0 | 161.8 | 140.8 | 40.0 |
| FT-1 (bed d40) | lens collar floor ring (Ø80) | 288.1 | 80.0 | 164.2 | 142.0 | 40.0 |
| FT-1 (bed d40) | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 104.0 | 310.5 | 223.4 | 40.0 |
| FT-1 (bed d40) | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 70.0 | 694.6 | 270.4 | 40.0 |
| FT-1V | window ring ledge / flange (Ø44) | 244.1 | 44.0 | 76.8 | 57.4 | 40.0 |
| FT-1V | window top | 253.6 | 44.0 | 82.3 | 60.9 | 40.0 |
| FT-1V | cover slide holder (Ø44) | 130.0 | 44.0 | 54.4 | 49.0 | 40.0 |
| FT-1V | beam tube lower spigot (Ø50) | 258.1 | 50.0 | 86.4 | 63.4 | 40.0 |
| FT-1V | beam tube upper spigot (Ø50) | 286.5 | 50.0 | 119.9 | 82.8 | 40.0 |
| FT-1V | LINOS exit: ring round the protective glass (Ø104) | 299.5 | 104.0 | 310.5 | 223.4 | 40.0 |
| FT-1V | LINOS entrance: clear aperture (Ø70, datasheet) | 368.6 | 70.0 | 694.7 | 270.4 | 40.0 |


**Process fiber** (#348): routed from the laser's rear strip to the collimator; IPG's minimum bend radius is 100 mm laid without tension and 200 mm under tension (user guide P21-010078 p. 92):

| state | length_mm | bends | min_R_mm | unstressed_ok | stressed_ok | spare_at_5m_mm | high_run_above_bench_mm |
|---|---|---|---|---|---|---|---|
| S1 | 1869.3 | R145/90° R145/90° R145/90° | 145.0 | True | False | 3130.7 | 1139.7 |
| S2 | 1869.3 | R145/90° R145/90° R145/90° | 145.0 | True | False | 3130.7 | 1139.7 |
| FT-0 | 1869.3 | R145/90° R145/90° R145/90° | 145.0 | True | False | 3130.7 | 1139.7 |
| FT-1 | 1869.3 | R145/90° R145/90° R145/90° | 145.0 | True | False | 3130.7 | 1139.7 |
| FT-1V | 1884.1 | R145/90° R145/90° R145/90° | 145.0 | True | False | 3115.9 | 1154.4 |


The fiber's supports are drawn (#363 integration, parts.csv L12; `lo_parts.fiber_supports`): an 80/20 30-3030 mast on the bench top right of the laser, a boom along the high run and a drop beside the riser, with cushioned loop clamps on the riser (3) and the run (2). The spare is wound slack on a reel on the mast (inside R 162). See `vendor/laser-optics/out/keepouts.md` for the room behind the bench.

## 2. Recoater and piston travel

Hopper parks and the travel it needs (cassette frame, mm):

| case | stage | bed | beam_r_at_hopper_top_mm | left_park | right_park | travel_needed_mm | stage_travel_mm | travel_range | spare_left_mm | spare_right_mm |
|---|---|---|---|---|---|---|---|---|---|---|
| FT-1 | X-LSM150B-E03 | t3 | None | -64.0 | 76.5 | 140.5 | 152.4 | [-70.0, 82.5] | 6.0 | 6.0 |
| FT-1 (bed d40) | X-LSM150B-E03 | d40 | 18.61 | -31.6 | 35.6 | 67.2 | 152.4 | [-70.0, 82.5] | 38.3 | 46.8 |
| FT-1V | X-LSM100B-E03 | d40 | 18.61 | -31.6 | 35.6 | 67.2 | 101.6 | [-45.8, 55.8] | 14.2 | 20.2 |

**FT-1**: the X-LSM150B-E03's hopper swept over its 152.4 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Stage shield (MK-12) | 0.19 | -57.2 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Recoater M8 data and power cable, Ø4.5 PUR (Murrelektronik 7000-08101) | 1.05 | -70.0 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Recoater M8 cordset outside the box, to the X-VSR20A | 1.05 | -70.0 |
| Carriage bracket and arm (MK-28) | Stage shield (MK-12) | 1.35 | -70.0 |
| Cord clamp (MK-28) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 1.5 | -44.5 |
| Cord clamp (MK-28) | Substrate 112 x 51 x 6 (MK-26) | 1.5 | -31.9 |

**FT-1 (bed d40)**: the X-LSM150B-E03's hopper swept over its 152.4 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Stage shield (MK-12) | 0.19 | -70.0 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Recoater M8 data and power cable, Ø4.5 PUR (Murrelektronik 7000-08101) | 1.05 | -70.0 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Recoater M8 cordset outside the box, to the X-VSR20A | 1.05 | -70.0 |
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 1.35 | -70.0 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 1.5 | -19.1 |
| Cord clamp (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 1.5 | -6.5 |

**FT-1 (bed d25)**: the X-LSM150B-E03's hopper swept over its 152.4 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Silicone-cord blade, 3 mm, 46 long | Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29) | 0.0 | -6.5 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Stage shield (MK-12) | 0.19 | -70.0 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Recoater M8 data and power cable, Ø4.5 PUR (Murrelektronik 7000-08101) | 1.05 | -70.0 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Recoater M8 cordset outside the box, to the X-VSR20A | 1.05 | -70.0 |
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 1.35 | -70.0 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 1.5 | -19.1 |

**FT-1V**: the X-LSM100B-E03's hopper swept over its 101.6 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | FT-1V electrical feedthrough 1, 9-pin on KF25 (Accu-Glass 9C-K25): vacuum plug | 0.0 | -45.8 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Stage shield (MK-12) | 0.19 | -45.8 |
| Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0.14 mm2, rolling loop (M3) | Well-block heater and TC leads: 8 x M16878/4 18 AWG extensions on BS18-C splices, laced, to the cube's feedthrough 2 | 1.2 | -45.8 |
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 1.35 | -45.8 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 1.5 | -28.9 |
| Cord clamp (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 1.5 | -3.5 |

Piston (FT-1): rod 84.6 mm; stroke 20.0 of 20.0 mm; 1 atm on the rod = 12.8 N.

| position | clashes | plate_bottom_above_deck_mm | block_top_below_gland_mm | rope_inside_bore |
|---|---|---|---|---|
| pz=-15 | 0 | 7.7 | 23.0 | True |
| pz=+5 | 0 | 27.7 | 3.0 | True |

Piston (FT-1V): rod 97.9 mm; stroke 20.0 of 20.0 mm; 1 atm on the rod = 12.8 N.

| position | clashes | plate_bottom_above_deck_mm | block_top_below_gland_mm | rope_inside_bore |
|---|---|---|---|---|
| pz=-15 | 0 | 7.7 | 23.0 | True |
| pz=+5 | 0 | 27.7 | 3.0 | True |

Piston, Thorlabs MTS50/M-Z8 on end (FT-1):

| position | clashes | plate_bottom_above_deck_mm | block_top_below_gland_mm | rope_inside_bore |
|---|---|---|---|---|
| pz=-15 | 0 | 7.7 | 23.0 | True |
| pz=+5 | 0 | 27.7 | 3.0 | True |

## 3. Mesh sweep with python-fcl

Each moving group tessellated once (0.4 mm) and moved in fine steps against every static part's BVH mesh;
designed contacts and the cord on the block top are left out.

**FT-1, recoater**: 61 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Hopper, 30 x 57: bent 0.79 mm 304, walls A and B (MK-28a/b) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 1.0 | -73.7 |
| Hopper, 30 x 57: bent 0.79 mm 304, walls A and B (MK-28a/b) | Substrate 112 x 51 x 6 (MK-26) | 1.23 | -63.7 |
| Carriage bracket and arm (MK-28) | Stage shield (MK-12) | 1.34 | -56.2 |
| Cord clamp (MK-28) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 1.5 | -58.7 |
| Cord clamp (MK-28) | Substrate 112 x 51 x 6 (MK-26) | 1.5 | -46.2 |
| Bracket screws to the carriage, 4 x M3 x 6 (MK-28) | Zaber X-LSM150B-E03 recoater stage | 1.86 | -76.2 |

**FT-1, piston**: 21 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Heater plate 112 x 51 x 24 (MK-25) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 0.09 | -10.0 |
| Substrate 112 x 51 x 6 (MK-26) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 0.1 | -10.0 |
| Piston rod (MK-06) | Rod gland plate, 2 O-rings (MK-07) | 0.11 | -15.0 |
| Heater plate 112 x 51 x 24 (MK-25) | Overflow cup, T3 (MK-30) | 0.8 | -15.0 |
| Substrate 112 x 51 x 6 (MK-26) | Cord clamp (MK-28) | 1.5 | 2.0 |
| Substrate 112 x 51 x 6 (MK-26) | Silicone-cord blade, 3 mm, 57 long | 2.0 | 2.0 |

**FT-1V, recoater**: 41 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 1.34 | -15.8 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 1.5 | -33.3 |
| Cord clamp (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 1.5 | -13.3 |
| Bracket screws to the carriage, 4 x M3 x 6 (MK-08) | Zaber X-LSM100B-E03 recoater stage | 1.86 | -50.8 |
| Hopper, 20 x 46: bent 0.79 mm 304, walls A and B (MK-08a/b) | Well block, Ø40.00 bore (MK-03) | 2.0 | -45.8 |
| Hopper, 20 x 46: bent 0.79 mm 304, walls A and B (MK-08a/b) | Substrate disc Ø39.8 x 6 (MK-05) | 2.04 | -25.8 |

**FT-1V, piston**: 21 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Heater plate Ø39.8 x 24 (MK-04) | Well block, Ø40.00 bore (MK-03) | 0.05 | -14.0 |
| Substrate disc Ø39.8 x 6 (MK-05) | Well block, Ø40.00 bore (MK-03) | 0.1 | -2.0 |
| Piston rod, long, for the cube (MK-06) | Rod gland plate, 2 O-rings (MK-07) | 0.11 | -15.0 |
| Heater plate Ø39.8 x 24 (MK-04) | Overflow cup (MK-16) | 0.35 | -15.0 |
| Rod-end block: clamp, lead pocket, AE face (MK-15) | Rod gland plate, 2 O-rings (MK-07) | 3.0 | 5.0 |
| Rod-end block: clamp, lead pocket, AE face (MK-15) | Gland screws M5 x 25 with bonded seals (4) | 3.0 | 5.0 |

**Box door (FT-1) opened about its hinges, with the layer camera on its post** (the concealed hinges' L-pins, from Saginaw's STEP: y 188.0, z 154.6; the beam tube's centre section off): free to **25.0 deg**, the front edge then 124.8 mm up.

First contact at 26.0 deg:

| pose | mover | part |
|---|---|---|
| 26.0 | Box door (the lid): window bore, camera port | Beam-tube lens collar, clamped on the lens (MK-10) |

**Box door (FT-1) opened about its hinges, with the camera unclipped** (the concealed hinges' L-pins, from Saginaw's STEP: y 188.0, z 154.6; the beam tube's centre section off): free to **25.0 deg**, the front edge then 124.8 mm up.

First contact at 26.0 deg:

| pose | mover | part |
|---|---|---|
| 26.0 | Box door (the lid): window bore, camera port | Beam-tube lens collar, clamped on the lens (MK-10) |

**Beam tube's centre section, the two half-shells slid straight out sideways with no lift** (python-fcl, 2 mm steps over 60 mm against every fixed part; both locating spigots are inside the bore, and the window-stack screws are countersunk flush). A half-shell is free to come away once it has slid its own width plus 5 mm (off the bore and the lens collar): `free_mm` is how far it slides before its first contact, `clear` says whether that is enough:

| state | half_shell | contacts | free_mm | half_width_mm | clear | first_contact | section_length_mm | nearest |
|---|---|---|---|---|---|---|---|---|
| FT-1 | -x half-shell | 3 | 54.0 | 47.6 | True | Camera port ring: MK-19b block bored 33.9 deg off vertical | 108.9 | Camera port ring: MK-19b block bored 33.9 deg off vertical 0.0, Window retaining flange 0.2, Window-stack screws, M3 x 12 flat head, flush 0.2 |
| FT-1 | +x half-shell | 0 | 60.0 | 47.7 | True |  | 108.9 | Window retaining flange 0.2, Window-stack screws, M3 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1V | -y half-shell | 0 | 60.0 | 30.1 | True |  | 31.4 | Window retaining flange 0.2, Window-stack screws, M4 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1V | +y half-shell | 0 | 60.0 | 30.1 | True |  | 31.4 | Window retaining flange 0.2, Window-stack screws, M4 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |

**Taking the box off the frame (FT-1 -> FT-1V)**, numbers from the model (plate at the top of its stroke):

| check | value |
|---|---|
| gland_bottom_below_rail_tops_mm | 12.0 |
| rod_in_rod_end_block_mm | 22.0 |
| rod_length_box_mm | 84.6 |
| rod_length_cube_mm | 97.9 |
| rod_bottom_below_block_top_at_pz_top_mm | 101.6 |
| lift_to_free_rod_from_bore_mm | 103.6 |
| block_top_below_gland_at_pz_top_mm | 3.0 |
| block_top_below_gland_at_pz_bot_mm | 23.0 |

**FT-1's bed swapped by hand (T3, Ø40, Ø25)** (python-fcl, 2 mm steps, door open to 21 deg and the tube's center section off). Each bed comes out in this order; putting one in is the same path backward. (1) The plate-and-rod assembly at the top of its stroke, pigtail unplugged at the rod-end block and the clamp loose, lifted straight up until the rod's end is 2 mm over the block top. (2) The hopper set off its carriage (it swaps with the bed), the feed tube and exhaust lines undone at the nozzle and collector, the block's leads unplugged at the wall; the block with its nozzle, collector, heaters and TC lifted 60 mm, moved forward to 5 mm behind the rim's lip, then lifted until its underside is 5 mm over the rim. The Ø25 sleeve is screwed under the Ø40 block and comes out with it.

| bed | step | path | contacts | first_contact | nearest |
|---|---|---|---|---|---|
| t3 | plate and rod | z +104 | 0 | none | Heater plate 112 x 51 x 24 (MK-25) / Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24): 0.09 mm |
| t3 | block, holder on | z +60, y -10, z +124 | 33 | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) / Cover-slide holder, Ø92 opening (MK-02) at 172 mm | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) / Cover-slide holder, Ø92 opening (MK-02): 0.0 mm |
| t3 | block, cover-slide holder off | z +60, y -10, z +124 | 0 | none | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) / Overflow cup, T3 (MK-30): 1.0 mm |
| d40 | plate and rod | z +104 | 0 | none | Heater plate Ø39.8 x 24 (MK-04) / Well block, Ø40.00 bore (MK-03): 0.04 mm |
| d40 | block, holder on | z +60, y -18, z +124 | 2 | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1 mm (Ø4 in.) at 200 mm | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1 mm (Ø4 in.): 0.0 mm |
| d40 | block, cover-slide holder off | z +60, y -18, z +124 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |
| d25 | plate and rod | z +104 | 0 | none | Heater plate Ø24.8 x 24 (MK-29) / Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29): 0.07 mm |
| d25 | block, holder on | z +60, y -18, z +128 | 5 | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1 mm (Ø4 in.) at 200 mm | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1 mm (Ø4 in.): 0.0 mm |
| d25 | block, cover-slide holder off | z +60, y -18, z +128 | 0 | none | Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29) / Overflow cup (MK-16): 0.5 mm |

## 4. Sight lines and the layer camera

Rays from points on the plate (the Ø40: 133 points on Ø38; the T3 plate: 189 on the blanks' 104 x 45 mm outline) to the camera's lens front and to each light's port; a ray is blocked if it meets any part (windows, the camera and the lights themselves excluded).

| state | hopper | camera_sees_pct | MON2_lights_pct | MON3_lights_pct |
|---|---|---|---|---|
| FT-0 | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-0 | hopper at the left park (hx -33.6) | 100.0 | 100.0 | 90.8 |
| FT-1 | hopper at the right park (hx 76.5) | 99.5 | 100.0 | 66.7 |
| FT-1 (bed d40) | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-1 (bed d40) | hopper at the left park (hx -33.6) | 67.9 | 0.0 | 90.8 |
| FT-1V | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-1V | hopper at the left park (hx -33.6) | 82.6 | 0.0 | 90.8 |

Camera (IMX477, 1.55 um pixels; f/2.8; circle of confusion two pixels):

| state | lens_f_mm | port_xy | tilt_deg | distance_mm | um_per_px_across | um_per_px_along | field_mm | scheimpflug_deg | dof_mm_f2_8 | plate_depth_range_mm | rayleigh_um_f2_8 | video_2028x1520_40fps_um_px |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FT-0 | 16.0 | [-95.0, -50.0] | 32.9 | 222.5 | 20.0 | 23.8 | [81.1, 60.8] | 2.87 | 3.11 | 21.7 | 24.2 | 40.0 |
| FT-1 | 8.0 | [-95.0, -50.0] | 33.9 | 224.8 | 42.0 | 50.6 | [170.4, 127.7] | 1.42 | 13.22 | 62.6 | 50.9 | 84.0 |
| FT-1V | 25.0 | [-100.0, -50.0] | 24.8 | 291.7 | 16.5 | 18.2 | [67.1, 50.3] | 2.48 | 2.16 | 16.8 | 20.0 | 33.1 |

## 5. Fit

| check | value |
|---|---|
| deck_box_mm | [306.0, 245.0] |
| deck_cube_mm | [245.0, 245.0] |
| box_inside_mm | [402.6, 301.0, 210.8] |
| box_door_opening_mm | [342.9, 241.3] |
| box_door_opening_old_est_mm | [358.6, 257.0] |
| box_deck_to_walls_mm | [48.3, 48.3, 28.0] |
| x_lsm150b_inside_box_deck_mm | [8.0, 8.0] |
| cube_inside_mm | 289.6 |
| cube_face_opening_mm_est | 256.54 |
| deck_through_opening_margin_mm | 11.5 |
| cube_opening_needed_mm | 247.0 |
| lesker_bx1212s_inside_mm | 304.8 |
| deck_in_lesker_margin_mm | 29.9 |
| box_deck_flat_through_door | False |
| box_deck_over_door_width_mm | 3.7 |
| box_deck_tilt_to_pass_deg | 15 |
| X-LSM150B-E03 (FT-1)_length_mm | 290.0 |
| X-LSM150B-E03 (FT-1)_fits_cube_deck | False |
| X-LSM150B-E03 (FT-1)_fits_cube_inside | False |
| X-LSM100B-E03 (FT-1V)_length_mm | 239.2 |
| X-LSM100B-E03 (FT-1V)_fits_cube_deck | True |
| X-LSM100B-E03 (FT-1V)_fits_cube_inside | True |
| X-LSQ075B-E01 (rejected)_length_mm | 285.85 |
| X-LSQ075B-E01 (rejected)_fits_cube_deck | False |
| X-LSQ075B-E01 (rejected)_fits_cube_inside | False |
| X-LSQ150B-E01 (rejected)_length_mm | 360.9 |
| X-LSQ150B-E01 (rejected)_fits_cube_deck | False |
| X-LSQ150B-E01 (rejected)_fits_cube_inside | False |
| window_box | Window, Ø100 x 5 fused silica, broadband NIR II (Edmund #29-606) |
| window_above_bed_box_mm | 167.7 |
| beam_at_window_box_mm | 3.3 |
| window_irradiance_box_kW_cm2_at_400W | 4.7 |
| cover_slide_above_bed_box_mm | 130.0 |
| window_cube | Window, Ø50.8 x 9.53 fused silica, 1064 V-coat |
| window_above_bed_cube_mm | 244.1 |
| beam_at_window_cube_mm | 4.8 |
| window_irradiance_cube_kW_cm2_at_400W | 2.2 |
| cover_slide_above_bed_cube_mm | 130.0 |
| cassette_height_above_floor_mm | 118.4 |
| cube_inside_height_mm | 289.6 |
| box_inside_height_mm | 226.5 |
| head_top_above_bed_box_mm | 531.3 |
| head_top_above_bed_cube_mm | 532.7 |
| substrate_M3_head_outer_r_mm | 21.0 |
| substrate_M3_fits | False |
| substrate_M2.5_head_outer_r_mm | 20.0 |
| substrate_M2.5_fits | False |
| substrate_M2_head_outer_r_mm | 19.0 |
| substrate_M2_fits | True |
| plate_heater_holes_mm | 2 x Ø6.1 x 21.0 deep in a 24.0 mm plate |

## 6. Gas volume from the model, and purging

| state | inside_L | vendor_L | parts_inside_L | gas_L |
|---|---|---|---|---|
| FT-0 | 26.87 | None | 1.31 | 25.56 |
| FT-1 | 26.87 | None | 1.81 | 25.06 |
| FT-1V | 23.55 | 22.6 | 1.2 | 22.35 |

| state | method | target_ppm | minutes | argon_L |
|---|---|---|---|---|
| FT-0 | flow purge at 20 L/min | 1000 | 3.3 expected (purge CFD), 6.8 well mixed | 66-137 |
| FT-0 | flow purge at 20 L/min | 100 | 5.3 expected (purge CFD), 9.8 well mixed | 105-195 |
| FT-1 | flow purge at 20 L/min | 1000 | 3.2 expected (purge CFD), 6.7 well mixed | 65-134 |
| FT-1 | flow purge at 20 L/min | 100 | 5.2 expected (purge CFD), 9.6 well mixed | 103-192 |
| FT-1V | pump to 1 mbar, backfill argon | 100 | 2 cycles x (2.6 min pump + ~1 min fill) = 7 | 45 |
| FT-1V | pump to 1 mbar, backfill argon | 10 | 2 cycles x (2.6 min pump + ~1 min fill) = 7 | 45 |
| FT-1V | pump to 5 mbar, backfill argon | 100 | 2 cycles x (2.0 min pump + ~1 min fill) = 6 | 45 |
| FT-1V | pump to 5 mbar, backfill argon | 10 | 2 cycles x (2.0 min pump + ~1 min fill) = 6 | 45 |

The flow purge's expected time is the purge CFD's (R3.3, through G9's low diffuser with the nozzle off; model) scaled to each volume, and well mixed is the slow end (issue 493). Pump speed (1 L/s effective) and base pressures are estimates; the floor is set by leaks, outgassing and the argon's own O2, which the analyzer measures.

## 7. Enclosure air temperature (same load as `fast_track.py`)

| enclosure | area_m2 | cooling | rise_K | air_C | stage_limit_C |
|---|---|---|---|---|---|
| box (FT-0, FT-1) | 0.537 | still air | 32-46 | 71 | 50.0 |
| box (FT-0, FT-1) | 0.537 | fan | 10-14 | 39 | 50.0 |
| cube (FT-1V) | 0.615 | still air | 28-40 | 65 | 50.0 |
| cube (FT-1V) | 0.615 | fan | 8-12 | 37 | 50.0 |

## 9. Gas and vacuum lines: bend radius and wrench clearance (`gv_checks.py`, #351)

Tubes bent at the bender's centerline radius (1/4, 3/8, 1/2, 3/4 in.: 14.2, 23.9, 38.1, 55.9 mm), hoses at or above the maker's minimum; at each compression fitting the tube runs straight for Swagelok's L from its end (20.6, 23.8, 30.2, 31.8 mm) before a bend. Every hex is tried with an open-end wrench of its size (combination 12 af + 20 mm, stubby 6 af + 40 mm, a fist on the handle) through a 30-degree swing in 72 directions, with the box's lid or the cube's door open; wing nuts and the valve lever with a hand. Roles: a *nut* is turned in place (tube nuts, locknuts, the cylinder connections); a *backup* holds a body while its nut turns; *bench* hexes (NPT body hexes, breathers, the CB75, the needle valve's packing nut, and bulkhead union 1's inside nut) are made up before their part is mounted. A nut neither wrench swings on is tried with a crowfoot of its size on a 3/8 in. drive and a ratchet (60 degrees, 3 extensions). The exhaust tee is made up before the electrical cables are routed past it. Method in `vendor/gas-vacuum/gv_checks.py`.

| State | Routes | Failing | Fitting ends | Nuts | Combination | Stubby only | Crowfoot | Blocked | Backups blocked | Bench, blocked in place | By hand blocked |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FT-0 | 18 | 0 | 30 | 46 | 43 | 3 | 0 | 0 | 0 of 11 | 4 of 18 | 0 of 0 |
| FT-1 | 22 | 0 | 33 | 50 | 47 | 2 | 1 | 0 | 0 of 11 | 7 of 20 | 0 of 0 |
| FT-1V | 17 | 0 | 26 | 41 | 37 | 4 | 0 | 0 | 0 of 9 | 3 of 19 | 0 of 11 |
| FT-1 (bed d40) | 20 | 0 | 30 | 51 | 48 | 2 | 1 | 0 | 0 of 11 | 7 of 20 | 0 of 0 |
| FT-1 (bed d25) | 20 | 0 | 30 | 51 | 48 | 2 | 1 | 0 | 0 of 11 | 7 of 20 | 0 of 0 |

**FT-0: nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers | note |
|---|---|---|---|---|---|---|---|---|
| Exhaust line: SS-810-6-6 reducing union, 3/8 x 1/2 in. | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 150.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Deck plate, 306 x 245 (MK-01) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: closed with M25 blanking plugs (FT-0 on) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 110.0 | Gantry uprights, Frame corner brackets: 80/20 30-4302 x 26 (inside faces only: the posts stand at the rails' ends) | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 15.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails | - |

**FT-0: made up before the cables are routed past them** (status with the cables left out):

| part | hex | role | status | combination_free_deg |
|---|---|---|---|---|
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | body flats (backup) | backup | combination wrench | 5.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | a: 0.75 in. nut | nut | combination wrench | 115.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | b: 0.75 in. nut | nut | combination wrench | 80.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | branch: 0.75 in. nut | nut | combination wrench | 65.0 |

**FT-1: nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers | note |
|---|---|---|---|---|---|---|---|---|
| Exhaust line, right: SS-810-6-6 reducing union, 3/8 x 1/2 in. | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 50.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Deck plate, 306 x 245 (MK-01) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: closed with M25 blanking plugs (FT-0 on) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 110.0 | Gantry uprights, Frame corner brackets: 80/20 30-4302 x 26 (inside faces only: the posts stand at the rails' ends) | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | crowfoot | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails, Gantry uprights | 7/8 in. crowfoot, 3/8 in. drive, no extension, handle at 90 deg |

**FT-1: made up before the cables are routed past them** (status with the cables left out):

| part | hex | role | status | combination_free_deg |
|---|---|---|---|---|
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | body flats (backup) | backup | combination wrench | 5.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | a: 0.75 in. nut | nut | combination wrench | 60.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | b: 0.75 in. nut | nut | combination wrench | 80.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | branch: 0.75 in. nut | nut | combination wrench | 65.0 |

**FT-1V: nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers | note |
|---|---|---|---|---|---|---|---|---|
| FT-1V exhaust union inside the cube, 3/8 in. (Swagelok SS-600-6) | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 150.0 | Deck plate for the cube, 245 x 245 (MK-01), Cube bottom plate P108171, bored for the rod gland (MK-14) | - |
| FT-1V exhaust union inside the cube, 3/8 in. (Swagelok SS-600-6) | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 90.0 | Ideal Vacuum 12 in. Cube frame P107540, Cube O-rings P108428 (6, Viton) | - |
| FT-1V exhaust: reducing union on the feedthrough, 3/8 x 1/2 in. (Swagelok SS-810-6-6) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 45.0 | Gantry uprights, Gantry braces: a diagonal per side, two knee braces at the back | - |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 205.0 | Cube back plate P108171 (KF-25 bulkhead ports), PC with the RTC4: tower (Dell Pro Tower QCT1250) [case, inlet, rear mouths, bezel grooves, front panel carrier] | - |

**FT-1V: made up before the cables are routed past them** (status with the cables left out):

| part | hex | role | status | combination_free_deg |
|---|---|---|---|---|
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | body flats (backup) | backup | combination wrench | 5.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | a: 0.75 in. nut | nut | combination wrench | 45.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | b: 0.75 in. nut | nut | combination wrench | 75.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | branch: 0.75 in. nut | nut | combination wrench | 55.0 |

**FT-1 (bed d40): nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers | note |
|---|---|---|---|---|---|---|---|---|
| Exhaust line: SS-810-6-6 reducing union, 3/8 x 1/2 in. | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 150.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Deck plate, 306 x 245 (MK-01) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: closed with M25 blanking plugs (FT-0 on) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 110.0 | Gantry uprights, Frame corner brackets: 80/20 30-4302 x 26 (inside faces only: the posts stand at the rails' ends) | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | crowfoot | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails, Gantry uprights | 7/8 in. crowfoot, 3/8 in. drive, no extension, handle at 90 deg |

**FT-1 (bed d40): made up before the cables are routed past them** (status with the cables left out):

| part | hex | role | status | combination_free_deg |
|---|---|---|---|---|
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | body flats (backup) | backup | combination wrench | 5.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | a: 0.75 in. nut | nut | combination wrench | 60.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | b: 0.75 in. nut | nut | combination wrench | 80.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | branch: 0.75 in. nut | nut | combination wrench | 65.0 |

**FT-1 (bed d25): nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers | note |
|---|---|---|---|---|---|---|---|---|
| Exhaust line: SS-810-6-6 reducing union, 3/8 x 1/2 in. | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 150.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Deck plate, 306 x 245 (MK-01) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: closed with M25 blanking plugs (FT-0 on) | - |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 110.0 | Gantry uprights, Frame corner brackets: 80/20 30-4302 x 26 (inside faces only: the posts stand at the rails' ends) | - |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | crowfoot | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails, Gantry uprights | 7/8 in. crowfoot, 3/8 in. drive, no extension, handle at 90 deg |

**FT-1 (bed d25): made up before the cables are routed past them** (status with the cables left out):

| part | hex | role | status | combination_free_deg |
|---|---|---|---|---|
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | body flats (backup) | backup | combination wrench | 5.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | a: 0.75 in. nut | nut | combination wrench | 60.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | b: 0.75 in. nut | nut | combination wrench | 80.0 |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | branch: 0.75 in. nut | nut | combination wrench | 65.0 |

Every route in FT-1 (radius in mm; straight at each end against the fitting's L):

| route | kind | od_mm | length_mm | bends | r_mm | min_r_mm | ends | ok |
|---|---|---|---|---|---|---|---|---|
| Argon feed tube to the nozzle, 3/8 in. x 0.035 304, bonded in MK-27a's socket | tube | 9.53 | 244.4 | 1 | 23.9 | 23.9 | 9.9/-; 197.0/23.8 | yes |
| Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c | tube | 9.53 | 24.8 | 0 | - | 23.9 | 24.8/-; 24.8/23.8 | yes |
| Exhaust line, right: 1/2 in. x 0.035 304 to bulkhead 1 | tube | 12.7 | 66.9 | 0 | - | 38.1 | 66.9/30.2; 66.9/30.2 | yes |
| Exhaust collector's left port stub, 3/8 in. x 0.035 304, bonded in MK-27c | tube | 9.53 | 24.8 | 0 | - | 23.9 | 24.8/-; 24.8/23.8 | yes |
| Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhead 2 | tube | 12.7 | 188.5 | 1 | 38.1 | 38.1 | 31.7/30.2; 96.9/30.2 | yes |
| Gas panel: 3/8 in. 304 tube, flowmeter to tee 1 | tube | 9.53 | 112.5 | 1 | 23.9 | 23.9 | 41.6/23.8; 33.4/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 1 to G-01 | tube | 9.53 | 44.6 | 0 | - | 23.9 | 44.6/23.8; 44.6/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, G-01 to tee 2 | tube | 9.53 | 44.6 | 0 | - | 23.9 | 44.6/23.8; 44.6/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 1 to the needle valve | tube | 9.53 | 49.5 | 0 | - | 23.9 | 49.5/23.8; 49.5/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, needle valve to G-02 | tube | 9.53 | 101.1 | 1 | 23.9 | 23.9 | 26.3/23.8; 37.3/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, G-02 to tee 2 | tube | 9.53 | 222.2 | 1 | 23.9 | 23.9 | 37.3/23.8; 147.4/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 2 to tee 3 | tube | 9.53 | 49.6 | 0 | - | 23.9 | 49.6/23.8; 49.6/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 3 to G-03 | tube | 9.53 | 88.5 | 0 | - | 23.9 | 88.5/23.8; 88.5/23.8 | yes |
| Argon supply: pigtail 1, 24 in. stainless-braided PTFE (Harris 9103361) | hose | 12.0 | 489.6 | - | 76.0 | 76.0 | - | yes |
| Argon supply: pigtail 2, 24 in. stainless-braided PTFE (Harris 9103361) | hose | 12.0 | 489.6 | - | 76.0 | 76.0 | - | yes |
| Argon supply: hose to the gas panel, 1/4 in. ID, 9/16-18 female ends, 12-1/2 ft (McMaster 7915A3) | hose | 14.28 | 3732.8 | - | 55.0 | 55.0 | - | yes |
| Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall | tube | 9.53 | 330.1 | 3 | 23.9 | 23.9 | 28.4/23.8; 56.8/23.8 | yes |
| Exhaust line 1 outside: 1/2 in. x 0.035 304, bulkhead 1 to the tee | tube | 12.7 | 237.6 | 1 | 38.1 | 38.1 | 44.5/30.2; 133.3/30.2 | yes |
| Exhaust line 2 outside: 1/2 in. x 0.035 304, bulkhead 2 round the back to the tee | tube | 12.7 | 649.3 | 2 | 38.1 | 38.1 | 132.3/30.2; 28.5/30.2 | yes |
| Exhaust tee's 3/4 in. x 0.065 304 stub to the male connector | tube | 19.05 | 57.2 | 0 | - | 55.9 | 57.2/31.8; 57.2/31.8 | yes |
| Trace sample: 1/4 in. 316 tube, G-04 to the analyzer's inlet | tube | 6.35 | 58.1 | 0 | - | 14.2 | 58.1/20.6; 58.1/20.6 | yes |
| Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 | hose | 6.35 | 935.5 | - | 30.0 | 19.1 | - | yes |

Run time 8411 s.
