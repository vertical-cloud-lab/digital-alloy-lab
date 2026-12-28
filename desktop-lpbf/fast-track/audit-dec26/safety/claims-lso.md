# FT-1 LSO documents: claim-by-claim check against the design files

> **Where this file comes from.** A helper agent wrote it for the FT-1 safety audit of Dec 26 (issue 664). It was given
> the four documents and the design files, and was not told the audit's findings. The auditor re-read the evidence for
> items 1 to 9 of section 1 (see the audit's README, F3); the rest is as the helper left it. Paths are in this
> repository at commit 499a3a4 unless a PR is named (PR 500 at 7fdcf98, PR 506 at 2837a3a, PR 505 at 59cf1d8,
> PR 517 at 4395741, PR 556 at 6b4855a, PR 510 at bda5bdc, PR 562 at 85ab455, PR 653 at 43c39a4).


Independent check, local files only. Not opened: any `rubber-duck*`, `duck/`, `assumptions-audit/`, `ablation/` or
`study-rev-a1/review/` file, nor the audit's own findings.

Path shorthand:
- **FT** = `desktop-lpbf/fast-track` (commit 499a3a4); **PS** = `desktop-lpbf/pareto/safety` (same commit)
- **PR n** = `desktop-lpbf/fast-track` on PR n's branch (PR 500 = 7fdcf98, PR 506 = 2837a3a, PR 505 = 59cf1d8, PR 517 = 4395741,
  PR 556 = 6b4855a, PR 510 = bda5bdc, PR 562 = 85ab455, PR 653 = scan controller board)
- Documents: **A** = `FT/day0/lso-numbers.md` (+ `lso_numbers.py`), **B** = `FT/day0/safety-equipment.md`,
  **C** = `FT/day0/README.md`, **D** = `PS/day0/requests.md`

Recomputation inputs (mine, not a rerun of `lso_numbers.py`): P = 400 W, 1070 nm, M² 1.1, 5 mm collimated (1/e²),
f = 254 mm, MPE 5 mW/cm², 7 mm pupil (0.3848 cm²), half-angle after the lens 2.5/254 = 9.84 mrad (1/e²).

## 1. Problem items, most serious for people first

1. **Stop time and energy are understated, by up to 25x (A19, A20, B12).** A:24 gives "safety relay into the laser's
   interlock loop, 20 ms, 8.0 J" and A:25 "a slow path, 100 ms, 40.0 J". CONTRADICTED:
   `FT/control/README.md:379` "Outputs drop within 15 ms; the laser removes diode power within 500 ms (IPG guide)";
   `FT/control/io-list.csv:3` (L-02) "< 500 ms (<= 1000 ms with one channel failed)";
   `PR 500/install/safety-pl.md:280` "The safety path takes up to 515 ms ... With one loop failed it can take up to
   1,015 ms"; `PS/out/nhz-300w.md:25` has the 500 ms row (150 J at 300 W) that A lacks. Recomputed at 400 W:
   0.515 s = 206 J, 1.015 s = 406 J. There is no guard locking, and the lid's opening time is not measured
   (`safety-pl.md:282-286`), so B:50 "The machine can't emit with a guard open" does not hold for up to about 0.5 s
   through the certified path.
2. **The box has four optical ports, not two, and the baffled OD 7+ camera window is not in FT-1's design (B6, B11,
   B54, D6).** B:48-49 "The only windows are the laser's entry window (L8b) and the camera port's window, behind its
   baffle (SAF-WIN-CAM)". CONTRADICTED: `FT/cad/README.md:660-662` puts a camera port block (MK-19b) on the box door
   and two raking-light port blocks (MK-21a) on the left and front walls, each with a window seat and a Thorlabs
   FESH1000 short-pass; `FT/shop/out/routes.csv:54-55`. NOT FOUND: no `SAF-WIN-CAM`, `YAGW125` or NoIR row in
   `FT/parts.csv`, `FT/bom-full/`, `FT/cad/`, `FT/fab/` (grep); it exists only as a Pareto option,
   `PS/options.csv:14`. No camera baffle is drawn (the only "baffle" hits in `FT/cad`, `FT/fab` are the gas collector
   and a light strip on the beam tube's seams, `FT/fab/parts.py:1889`). The port windows are "UV fused silica,
   uncoated" (`FT/budget-35k/out/cuts.csv:11`) and are deferred until after the first coupons, with nothing yet
   closing the bores: `PR 505/procedures/README.md:181-187` "an open bore is a hole in the Class 1 enclosure".
3. **The guard functions are not PL d (D9, D15).** D:66 "We estimate the guard function at PL d (ISO 13849-1, S2-F1-P2)".
   CONTRADICTED: `PR 500/install/safety-pl.md:19` "As drawn, the lid, beam-tube and E-stop functions reach PL c, not
   PL d. The key reaches PL b"; `:55` "PLr may be e, not d"; `:72` bimetals PL b; `:226` a second lid switch (D:84's
   route to PL e) "masks like the first"; `:59` PL e out of reach while the laser's loops are PL d.
4. **The hazard distances sent to the LSO are known to be √2 short (A8-A12 vs D3).** D:59 says of `lso_numbers.py`
   "it puts 1/e² beam angles into Z136.1's formula, which takes 1/e angles, so its NHZs are √2 short";
   `PS/out/nhz-300w.md:15-16` says the same. A:12-15 still print the short values. Recomputed at 400 W with the 1/e
   angle: direct from the focus 229 m (A: 162 m), specular 218 m (A: 154 m), collimated 15.0 km (A: 10.6 km), bare
   fiber 32 m (A: 23 m). Diffuse: A:16-17 stop at rho 0.5 (1.13 m) while D:59 and `nhz-300w.md:19` use rho 1
   (1.38 m at 300 W; 1.60 m at 400 W).
5. **The beam-catch strip is in no FT-1 parts list, drawing, fab piece or shop program (B9, B33, D12).** B:34, B:85,
   C:55, D:69. NOT FOUND: grep for `beam-catch|BEAMCATCH|catch strip|catch plate` over `FT/` hits only the two day0
   documents; over the open PRs only PR 500's `install/safety-pl.md:72-73`, `pl_calc.py` and `out/pl.json` (which assume it exists). It is a Pareto option only:
   `PS/options.csv:13`.
6. **Guard switch count and type (B8, B38, C10, D8).** B:111, C:72 "one ... on the lid, one on the beam tube";
   D:65 "two direct-opening tongue switches". CONTRADICTED by the wiring: `PR 506/wiring/README.md:362-364` "three
   D4NS-4CF ... parts.csv S5's counts still say two switches. The budget buys three"; `PR 506/wiring/cores.py:134-141`
   (one per half-shell); `PR 500/install/safety-pl.md:16-17`. The two tube switches open together on every build and
   mask each other (`safety-pl.md:20-25`).
7. **Key switch and station as bought cannot make the chain as described (B37, C10).** B:110, C:72.
   CONTRADICTED: `FT/control/io-list.csv:38` (S-11) needs 3 NO; the part in `FT/parts.csv:104` is IDEC HW1K-2PB11,
   "1 NO and 1 NC" (`PR 500/install/safety-pl.md:27-28`); the four-hole station has no LASER START
   (`PR 505/procedures/README.md:237-243`; `io-list.csv:41`).
8. **The hardware list stop is not on the machine being built (C13).** C:74 "A relay on its auxiliary output pulls
   the scan card's /STOP input, so the list stops in hardware". CONTRADICTED:
   `FT/control/scan-controller/design/spec.md:203` "IN3 | SAFETY_OK ... | firmware only", `:98-99` "nothing from the
   G9SE chain or the interlocks passes through it"; `PR 506/wiring/README.md:290` K3 to /STOP is "needed only if the
   scan controller falls back to the RTC4" (W36, later). Unchanged in PR 653's `spec.md:203`.
9. **Document D describes a 300 W YLR-300-AC; the laser bought is 400 W (D1, D22, C19, and every number in D).** D:19, D:55.
   CONTRADICTED: `FT/parts.csv:2` "IPG YLR-400-SM-EOS ... bought Dec 18"; C:61. At 400 W: OD 5.3 not 5.2, direct NHZ
   229 m not 199 m, camera window 9,100 W/cm² not 6,800, diffuse-only window OD 1.9 not 1.8, hardwall from 1.34 m not
   1.16 m. D:120-121 (120 V, 8.8 A) also conflicts with C:146-147 and the label, 200-240 VAC 10 A (`FT/control/io-list.csv:2`).
10. **The burn test in B #16 cannot be run as written (B33, B34).** B:85 "full, parked on the strip ... watched on the
    camera". CONTRADICTED: the board ends any gate after about 100 ms, 430 ms with JP2 (`spec.md:105`); `ftctl` refuses
    marks under 100 mm/s (`FT/control/ftctl/config.py:281`); `PR 505/procedures/06d-alignment.md:80` "Never park the
    beam, on a plate or in the dump" (so B:85's "Nothing else in the plan parks the beam outside the dump" is also wrong: the
    dump is not parked on either); the camera is deferred (`FT/budget-35k/out/cuts.csv:13`); the strip is item 5.
11. **S2's scan field is sized for a dump that was not bought (B27).** B:76 "S2's scan field is the dump's mouth
    (Ø62.1 mm)". INTERNALLY INCONSISTENT with the same row's Kentek ABD-2CNP, a 2 in. (50.8 mm) target
    (`FT/parts.csv:23`): `FT/control/ftctl/config.py:330` says 62.1 is "the dump's aperture, Ø66.3 (EKSMA 990-0820)";
    `FT/budget-35k/out/cuts.csv:50` "S2's scan field shrinks to fit the target". Still 62.1 in PR 510 `config.py:330`
    and PR 562 `config.py:380`. A Ø62.1 field is wider than the target.
12. **Thermostat timing has no procedure (B24).** B:75 "The chain's other devices (E-stop, key, thermostats) are
    timed with the beam in the dump". NOT FOUND for the thermostats: `FT/control/ftctl/commission.py:174` proof-tests
    only estop, key, lid, beam_tube; `PR 500/install/safety-pl.md:72` "They never open in use, so a stuck contact is
    never found".
13. **Telecentricity crosses at r = 10 mm (B30).** B:78. CONTRADICTED: `PR 505/procedures/06d-alignment.md:72` "No
    vector within 15 mm of (0, −30)" (a polished plate on the axis returns 276 W into the fiber), `:157` "r = 10 mm
    lies inside the keep-out"; `PR 505/procedures/README.md:259`.
14. **Horn and strobe for the room O₂ alarm (D18).** D:43, D:110. NOT FOUND in `FT/parts.csv`, `FT/control/io-list.csv`,
    `FT/bom-full/bom-full.csv`, `PR 517/gas-monitoring/README.md` (grep `horn|strobe`). The room monitor also runs on
    FT-1's cabinet supply, so a cabinet lockout turns it off (`PR 505/procedures/README.md:210-215`).
15. **Class D extinguisher "Unknown ... no record seen" (B47).** B:175. CONTRADICTED:
    `FT/budget-35k/out/cuts.csv:8` "Amerex B570 (Grainger 8C249) bought Jan 2026 and in CB 154".
16. **Respirator type (B49, D20).** B:155 3M 6502QL half masks; D:107 3M 6800 full-facepiece;
    `FT/budget-35k/out/cuts.csv:31` uses the lab's two full-face P3 respirators and buys neither. INTERNALLY INCONSISTENT.
17. **Argon supply (C18, D21).** C:113-114, C:126 two size-300 cylinders on a manifold or a 180 L liquid cylinder;
    D:19-20, D:115 one cylinder at a time and no dewar (10.4 % O₂ if released). INTERNALLY INCONSISTENT.
18. **Laser gate time (A18).** A:23 "laser gate (12 µs)". CONTRADICTED: 20 µs in `FT/control/io-list.csv:5` (L-04),
    `FT/control/README.md:496`, `spec.md:172`. "12 µs" appears nowhere else. No effect on the 1 ms row.
19. **D:141 "0.3 m past our lens" (D17)** is the calculation's 0.3 m past the focus (`PS/README.md:668`); the lens's working
    distance is itself about 0.3 m. INTERNALLY INCONSISTENT with D:75 ("past the focus").
20. **Status (C1).** C:10, C:25 "nothing here has been sent ... Nobody has been contacted". CONTRADICTED by newer work:
    `PR 505/procedures/06d-alignment.md:6` "Written for the LSO's request of 2026-12-16 (by e-mail)".
21. **Minor, superseded by newer work (B19, B20):** B:70 "the head and the RTC4 talk" (PR 505 `procedures/06d-alignment.md:4-5`, `:149`);
    B:72 MON4's dichroic "replaces the head's input mirror" at S1, but MON4 is deferred (`FT/budget-35k/out/later.csv:3`).

Unverified input behind every number in A: the collimator's beam diameter. `FT/README.md:718-720` "whether the fibre
ends in a collimator, and its beam diameter ... IPG's standard beams are 5 mm (76 µm spot at f = 254 mm) and 7.5 mm
(51 µm)". With 7.5 mm the spot, irradiance, divergence and every NHZ change.

## 2. Full table of claims

Verdict words: SUPPORTED, CONTRADICTED, NOT FOUND IN THE DESIGN, INTERNALLY INCONSISTENT, CANNOT BE CHECKED FROM FILES.

### A. `lso-numbers.md`

| ID | Line | Claim | Verdict | Evidence and recomputation |
|---|---|---|---|---|
| A1 | A:3 | "400 W CW at 1070 nm, M² 1.1 ... f = 254 mm" | SUPPORTED | `FT/parts.csv:2` (400 W single-mode CW, 1070 nm); PR 505 `06d-alignment.md:22` (EFL 254.4 mm). M² is the maker's figure |
| A2 | A:3 | "5 mm collimated beam" | CANNOT BE CHECKED FROM FILES | `FT/README.md:718-720`: diameter to be read from the collimator's label; 5 or 7.5 mm |
| A3 | A:7 | "MPE, eye, t >= 10 s: 5.0 mW/cm²" | SUPPORTED | `desktop-lpbf/safety_calcs.py:33-35` (5.0e-3 x CC, CC = 1). Matches |
| A4 | A:8 | "MPE, skin: 1.0 W/cm²" | SUPPORTED | `safety_calcs.py:37` (0.2 x CA, CA = 5). Matches |
| A5 | A:9 | "Class 1 accessible emission (MPE x 7 mm pupil) 1.92 mW" | SUPPORTED | 5e-3 x 0.3848 = 1.924 mW. Matches |
| A6 | A:10 | "Focused spot 76 µm, Rayleigh range 3.9 mm" | SUPPORTED | 76.1 µm, 3.87 mm (given A2's 5 mm) |
| A7 | A:11 | "Peak irradiance at focus 1.8e+07 W/cm²" | SUPPORTED | 2P/(pi w0²) = 1.76e7. Matches (peak) |
| A8 | A:12 | "NHZ, collimated 5 mm beam: 10.6 km" | INTERNALLY INCONSISTENT | Formula reproduces 10.63 km, but D:59 and `PS/out/nhz-300w.md:15` call this angle convention √2 short: 15.0 km |
| A9 | A:13 | "NHZ, direct beam through the f-theta, from the focus: 162 m" | INTERNALLY INCONSISTENT | 162.1 m by A's formula; 229 m with the 1/e angle (D:59; `nhz-300w.md:16`) |
| A10 | A:14 | "NHZ, specular off a bare Al plate (R 0.9): 154 m" | INTERNALLY INCONSISTENT | 153.8 m by A's formula; 218 m with the 1/e angle |
| A11 | A:15 | "NHZ, bare fibre end (collimator off): 23 m" | INTERNALLY INCONSISTENT | 22.8 m by A's formula; 32 m with the 1/e angle. 140 mrad is from a 500 W QBH quote (`safety_calcs.py:30`), not this unit |
| A12 | A:16-17 | "NHZ, diffuse off powder (rho 0.1) 0.50 m; (rho 0.5) 1.13 m" | INTERNALLY INCONSISTENT | Arithmetic matches (0.505, 1.128 m). D:59 and `nhz-300w.md:19` use rho 1: 1.60 m at 400 W |
| A13 | A:18 | "Eyewear OD, direct 400 W: >= 5.3" | SUPPORTED | log10(400 / 1.924e-3) = 5.32 |
| A14 | A:19 | "Eyewear OD, specular 0.9 x 400 W: >= 5.3" | SUPPORTED | 5.27 |
| A15 | A:20 | "40 W (ftctl's 10 % floor; no step runs it with the box open): >= 4.3" | SUPPORTED | 4.32; `FT/control/ftctl/config.py:222`; PR 505 `06d-alignment.md:44-58` |
| A16 | A:21 | "Eyewear OD, 4 W (1 %): >= 3.3" | SUPPORTED | 3.32. The laser cannot run at 1 %: floor 10 % (`io-list.csv:6`, L-05) |
| A17 | A:22 | "Window or viewing-panel OD for Class 1 behind it, full 400 W: >= 5.3" | SUPPORTED | 5.32. No FT-1 port window has a stated OD (item 2) |
| A18 | A:23 | "laser gate (12 µs) and wiring, 1 ms: 0.4 J" | CONTRADICTED | 400 x 0.001 = 0.4 J matches; gate is 20 µs (`io-list.csv:5`; `control/README.md:496`) |
| A19 | A:24 | "safety relay into the laser's interlock loop, 20 ms: 8.0 J" | CONTRADICTED | Arithmetic matches; time does not: `control/README.md:379`, `io-list.csv:3`, PR 500 `safety-pl.md:280`: 515 ms = 206 J |
| A20 | A:25 | "a slow path, 100 ms: 40.0 J" | CONTRADICTED | Slowest designed path is 515 ms, 1,015 ms with one loop failed (PR 500 `safety-pl.md:280`): 206 J, 406 J |

### B. `safety-equipment.md`

| ID | Line | Claim | Verdict | Evidence and recomputation |
|---|---|---|---|---|
| B1 | B:9 | "Service barrier: none. Two fallbacks ... at zero quantity (S9a, S9b)" | SUPPORTED | `FT/parts.csv:112-114` (qty 0,0,0) |
| B2 | B:10 | "Eyewear (S2): three pairs" | SUPPORTED | `FT/parts.csv:105` (3,3,3) |
| B3 | B:11 | "Lit door sign (S7, S8) and eyewear dispenser (S12): options, at zero quantity" | SUPPORTED | `FT/parts.csv:110,111,117` |
| B4 | B:14-19 | "none runs open": three steps moved to S2, open-path alignment dropped, drop timing with EMOFF | SUPPORTED | `FT/README.md:1113-1120`; `FT/execution-plan.md:97`; `FT/control/README.md:512-517`; PR 505 `06d-alignment.md:44-58` |
| B5 | B:30 | "the beam enclosed from the fiber to the plate" | SUPPORTED | `FT/README.md:632-633`; `FT/fab/README.md:218-220` (MK-10a, MK-10c). Subject to item 2 |
| B6 | B:31 | "the baffled camera-port window (SAF-WIN-CAM, a fix the safety gate asks for)" | NOT FOUND IN THE DESIGN | Item 2. Only `PS/options.csv:14` |
| B7 | B:32, B:47 | "the stainless box"; "304 stainless box (parts.csv E1)" | SUPPORTED | `FT/parts.csv:57` |
| B8 | B:33 | "G9SE-201 chain, with D4NS-2CF tongue switches on the lid and the beam tube and the 67L075 thermostats" | CONTRADICTED | Base agrees (`io-list.csv:36-39`); PR 506 wires three D4NS-4CF (item 6) |
| B9 | B:34 | "the beam-catch strip" (stays as it was) | NOT FOUND IN THE DESIGN | Item 5 |
| B10 | B:39 | "`../cad/ft_safety.py` draws the trimmed kit in the room" | SUPPORTED | `FT/cad/ft_safety.py:16-24` (NOTICE sign outside the strip doors, three pairs on a wall shelf, no barrier drawn) |
| B11 | B:48-49 | "The only windows are the laser's entry window (L8b) and the camera port's window, behind its baffle" | CONTRADICTED | Item 2: `FT/cad/README.md:660-662`; `FT/shop/out/routes.csv:54-55` |
| B12 | B:50-51 | "The machine can't emit with a guard open. The chain's two outputs open the laser's hardware interlock loops" | CONTRADICTED | Logic supported (`io-list.csv:32-33`); up to 515 ms of emission after a guard opens, no guard lock (PR 500 `safety-pl.md:280-286`). The EOS unit's interlock pins are unmapped (`control/README.md:490-491`) |
| B13 | B:51-52 | "A contact-level model of the chain never emits with a contact open, over 1,048,576 transitions" | SUPPORTED | `FT/control/README.md:406-407`; 4 x 2^14 x 2^4 = 1,048,576. Model has lid_a, lid_b and one beam_tube (`ftctl/interlock.py:30`), not the wired chain; no timing |
| B14 | B:52 | "`ftctl` has no service, bypass or override mode" | SUPPORTED | grep of `ftctl/` at base and PRs 510, 556, 562. Related: board SERVICE jumper (PR 556 `ftctl/hw/xy2.py:1126`), "P1 BYPASS" plug on the board's O₂ permit (PR 505 `06d-alignment.md:95`), hold on INTERLOCK_OPEN, off by default (PR 510 `ftctl/config.py:442-443`) |
| B15 | B:52-53 | "With the box open or the beam tube off, the only light is the guide laser" | CANNOT BE CHECKED FROM FILES | Whether this unit's guide laser lights with the loops open is an arrival check (B:70; PR 505 `06d-alignment.md:48-50`) |
| B16 | B:55-56 | "`ftctl`'s setpoint floor is 10 %, which is 40 W" | SUPPORTED | `FT/control/ftctl/config.py:222`; 0.10 x 400 = 40 |
| B17 | B:57-60 | "until the LSO has measured every seam and window ... people in the powder enclosure wear the eyewear, and the NOTICE sign (S10) is posted" | SUPPORTED | PR 505 `06d-alignment.md:59-61`, `:160`; `06a-operating-sop.md:31,120` |
| B18 | B:70 | "at S1 the laser's interlock loops stay open, with no jumpers, and the main laser can't emit" | SUPPORTED | PR 505 `06d-alignment.md:44-50` |
| B19 | B:70 | "the head and the RTC4 talk" | CONTRADICTED | PR 505 `06d-alignment.md:4-5`, `:149`: the scan controller board replaces the RTC4 |
| B20 | B:72 | "MON4's dichroic ... replaces the head's input mirror there" (at S1) | CONTRADICTED | MON4 deferred until after the first coupons: `FT/budget-35k/out/later.csv:3` |
| B21 | B:73 | "the fiber ends in a collimator bolted to the head, so there is no free-space path to align at power" | SUPPORTED | `FT/README.md:666-668`; PR 505 `06d-alignment.md:25-27` |
| B22 | B:74 | Emission check "Becomes S2's first step, into L9 in the closed box" | SUPPORTED | PR 505 `06d-alignment.md:152` (A7, 40 W, closed); `FT/execution-plan.md:97` |
| B23 | B:75 | "Time the lid and the beam tube with the laser's supply started ... and emission off (EMOFF)"; "< 500 ms" | SUPPORTED | `FT/control/README.md:512-517` |
| B24 | B:75 | "The chain's other devices (E-stop, key, thermostats) are timed with the beam in the dump" | NOT FOUND IN THE DESIGN | Item 12: `FT/control/ftctl/commission.py:174`; PR 500 `safety-pl.md:72` |
| B25 | B:75 | "The room O₂ monitor's relay isn't in the chain: it closes the argon through K4 ... SAFE_STOP on ROOM_O2_LOW" | SUPPORTED | `FT/control/io-list.csv:62-63`; `FT/control/README.md:161` |
| B26 | B:76 | "Kentek's ABD-2CNP ... diverging lens ... at least 19 mm, 26 mm at 1/e², on its 150 W/cm² target" | SUPPORTED | `FT/parts.csv:23`. Peak 150 W/cm² at 400 W needs 26.1 mm (1/e²), 18.4 mm (1/e). The lens is not specified |
| B27 | B:76 | "S2's scan field is the dump's mouth (Ø62.1 mm, `config.py`)" | INTERNALLY INCONSISTENT | Item 11 |
| B28 | B:76 | "first light (`commission.focus_ladder`, 50 W, 5 mm lines)"; "the anodized target plate (MK-18b, 6061)" | SUPPORTED | `FT/control/README.md:520-521`; `FT/fab/README.md:1072`; PR 505 `06d-alignment.md:154` |
| B29 | B:77 | "L9b photodiode fixture (DET10A2 aimed at the dump's mouth)" | SUPPORTED | `FT/parts.csv:24`, an option at qty 0 |
| B30 | B:78 | "the telecentricity crosses go at r = 10 and 30 mm" | CONTRADICTED | Item 13 |
| B31 | B:79 | "The Class 1 check with the LSO: every seam and window measured at full power ... closed" | SUPPORTED | PR 505 `06d-alignment.md:160` (A15) |
| B32 | B:82 | "From FT-0 on, the dump's ports are blanked" | SUPPORTED | `FT/cad/README.md:208` |
| B33 | B:85 | "A burn test of the beam-catch strip ... full, parked on the strip ... watched on the camera" | CONTRADICTED | Item 10 |
| B34 | B:85 | "Nothing else in the plan parks the beam outside the dump" | CONTRADICTED | PR 505 `06d-alignment.md:80`: never parked, "on a plate or in the dump" |
| B35 | B:92 | "the daily chain proof test, 'with the laser off'" | SUPPORTED | `FT/control/ftctl/commission.py:174-178`; `FT/control/README.md:421` |
| B36 | B:100-102 | "1,910 W/cm² equivalent ... (1,432 at 30 W ... scaled to 40 W)" | SUPPORTED | `FT/day0/safety-kit-numbers.md:73`. 305.6 W/cm² peak x 3.54^1.2233 = 1,432; x 40/30 = 1,909 |
| B37 | B:110 | "Omron G9SE-201 safety relay and an IDEC station (E-stop, key switch, RESET, emission lamp)" | CONTRADICTED | `FT/parts.csv:104` lists them; key contacts and missing LASER START: item 7 |
| B38 | B:111 | "Omron D4NS-2CF tongue switches (2NC/1NO), one on the lid and one on the beam tube" | CONTRADICTED | Item 6 |
| B39 | B:112 | "67L075 NC thermostats on the beam tube and the window ring (4)" | SUPPORTED | `FT/parts.csv:109`; `io-list.csv:39`; PR 506 `wiring/cores.py:142-144`. PL b only (PR 500 `safety-pl.md:72`) |
| B40 | B:113 | "Thorlabs LG1, OD 7+ and EN 207 D LB6 + IRM LB7 at >950–1080 nm, 59 % visible transmission" | CANNOT BE CHECKED FROM FILES | Maker's data. `FT/parts.csv:105` repeats OD 7+, D LB6, 59 %, not "IRM LB7" |
| B41 | B:115-117 | "SAF-WIN-CAM and ... SAF-BEAMCATCH are the safety gate's own fixes, costed ... by the Pareto, not in this group" | SUPPORTED | `PS/options.csv:13-14`. So neither is in any FT-1 list (items 2, 5) |
| B42 | B:125 | "5.3 is needed for the full 400 W beam, and 5.2 at 300 W" | SUPPORTED | 5.32, 5.19 |
| B43 | B:126-128 | "D LB6 holds the collimated beam only up to 98 W ... 300 W only from 0.44 m ... 400 W ... 0.51 m" | SUPPORTED | Peak vs 1,000 W/cm²: 98.2 W, 0.444 m, 0.513 m; `safety-kit-numbers.md:29`. The cited `shop/duck/safety_400.py` was not opened |
| B44 | B:137 | "ANSI Z535 NOTICE (Thorlabs LSS10N)" at the strip doors | SUPPORTED | `FT/parts.csv:115`. Printed face unconfirmed (PR 505 `06e-emission-light-signs.md:103`) |
| B45 | B:138 | "a two-pocket wall holder: the SOP ... service procedure ... authorized-user list" | SUPPORTED | `FT/parts.csv:116`; PR 505 `06e-emission-light-signs.md:113` |
| B46 | B:139 | "a Class 4 DANGER label, and 'when open' labels on the lid and the beam tube" | SUPPORTED | `FT/parts.csv:130` (part not chosen). PR 505 `06e:105` adds labels for tool-removable parts with no switch |
| B47 | B:159, B:175 | "S3 Class D extinguisher: Unknown. Not in R4939's summary, and no record seen" | CONTRADICTED | Item 15 |
| B48 | B:158, B:174 | "The room has an explosion-proof air-powered vacuum"; Group E listing unknown | SUPPORTED | `FT/budget-35k/out/cuts.csv:4` (Nilfisk CFM 118EXP, owned; nameplate check open) |
| B49 | B:155 | "3M 6502QL half masks (2) and 3M 2091 P100 filters" | INTERNALLY INCONSISTENT | Item 16 |
| B50 | B:160 | "Macurco OX-6 class, with its relay closing the argon (K4)" | SUPPORTED | `FT/parts.csv:107`; `io-list.csv:62-63` |
| B51 | B:222-223 | Curtain and PLSP-02 ratings (2,150, 2,250, 2,500, 575 W/cm²) | CANNOT BE CHECKED FROM FILES | Makers' data. Comparisons with 1,910 are arithmetically right |
| B52 | B:224 | "switched by K5 on the G9SE's X1; its contact goes to the Pi's SIGN_LIT input ... DOOR_SIGN_DARK" | SUPPORTED | `io-list.csv:43-44`; `FT/control/README.md:385-398`; `ftctl/supervisor.py:319,543` |
| B53 | B:262 | "Kentek TRAP-IT ABD-2CNP: water-cooled, 2 in. target, 1 kW, under 150 W/cm²" | SUPPORTED | `FT/parts.csv:23` |
| B54 | B:284 | "the enclosure, the two windows and the chain as drawn" | CONTRADICTED | Item 2 |
| B55 | B:20-25 | Notes that fired "on arrival" now "say S2, in the closed box" | SUPPORTED | `FT/README.md:1113-1118`; `FT/process/README.md:761`. Pareto notes not opened |

### C. `day0/README.md` (claims that differ from A and B, or add to them)

| ID | Line | Claim | Verdict | Evidence and recomputation |
|---|---|---|---|---|
| C1 | C:10, C:25 | "nothing here has been sent"; "Nobody has been contacted" | CONTRADICTED | Item 20 |
| C2 | C:61 | "used IPG YLR-400-SM-EOS ... 1070 nm, 400 W ... made Feb 2015" | SUPPORTED | `FT/parts.csv:2` (label: manufactured Feb 2015) |
| C3 | C:63 | "IPG's red guide laser (for alignment)" | CANNOT BE CHECKED FROM FILES | Generic guide only (`io-list.csv:16`); `FT/README.md:714-715` says to find it on this EOS unit |
| C4 | C:64 | "fibre to a 5 mm collimator" | CANNOT BE CHECKED FROM FILES | As A2 |
| C5 | C:64 | "an interlocked tube runs to a window in the enclosure's lid, then a cover slide" | SUPPORTED | `FT/README.md:632-637`; `io-list.csv:37` |
| C6 | C:65 | "Spot, peak irradiance: 76 µm, 1.8 × 10⁷ W/cm²" | SUPPORTED | As A6, A7 |
| C7 | C:66 | "Saginaw SCE-16EL1208SSLP, 304 stainless (1.9 mm)" | SUPPORTED | `FT/parts.csv:57` (0.075 in. = 1.9 mm) |
| C8 | C:66 | "no viewing window: a camera looks through its own window in the lid" | SUPPORTED | `FT/README.md:1034`; `FT/cad/README.md:660` (port block MK-19b on the box door). No baffle or OD 7 window on it, two light ports also exist (`:661-662`), and all are deferred (item 2) |
| C9 | C:67 | "through a Ø100 mm window ... The lens axis is offset 30 mm from the plate's centre" | SUPPORTED | `FT/README.md:634-636`; PR 505 `06d-alignment.md:72` |
| C10 | C:72 | "one Omron D4NS-2CF ... on the lid, one on the beam tube, an E-stop and a key switch" | CONTRADICTED | Items 6, 7. E-stop: `io-list.csv:35` |
| C11 | C:73 | "four normally closed 75 °C bimetal switches (Sensata 67L075), on the beam tube and the window ring" | SUPPORTED | As B39 |
| C12 | C:74 | "Its two outputs open the laser's two hardware interlock loops" | SUPPORTED | `io-list.csv:32-33`. Pin-out of the EOS unit unmeasured (`control/README.md:490-491`) |
| C13 | C:74 | "A relay on its auxiliary output pulls the scan card's /STOP input, so the list stops in hardware" | CONTRADICTED | Item 8 |
| C14 | C:77 | "Emission lamp: on the frame" | SUPPORTED | `io-list.csv:13`, `:42`. `ftctl` does not check LASER_EMISSION (PR 505 `procedures/README.md:163`) |
| C15 | C:84-86 | "≥ 5.2 for the direct beam" (300 W); "≥ 5.3" (400 W) | SUPPORTED | 5.19, 5.32 |
| C16 | C:87 | "LG1's D LB6 holds the collimated beam only up to 98 W" | SUPPORTED | 98.2 W |
| C17 | C:89-92 | Lit sign "lit exactly while emission is possible ... won't arm, or stops a build, with the sign dark" | SUPPORTED | `FT/control/README.md:391-398` |
| C18 | C:113-114, C:126 | "two size-300 cylinders on a manifold, or a 180 L liquid cylinder" | INTERNALLY INCONSISTENT | Item 17 |
| C19 | C:146-147 | "208/240 V, 15 A two-pole circuit ... label reads 1/N/PE 200–240 VAC, 10 A" | INTERNALLY INCONSISTENT | With D:120-121 (120 V, 8.8 A). Label: `io-list.csv:2`. PR 500 now asks 208 V, 20 A (PR 505 `procedures/README.md:255`) |

### D. `pareto/safety/day0/requests.md` (section B and the claims that differ)

| ID | Line | Claim | Verdict | Evidence and recomputation |
|---|---|---|---|---|
| D1 | D:19, D:55 | "The laser is an IPG YLR-300-AC: 300 W CW ... with an affixed 5 mm collimator" | CONTRADICTED | Item 9: `FT/parts.csv:2` |
| D2 | D:59 | "NHZ: 199 m for the direct beam from the focus, 1.4 m for diffuse light" | SUPPORTED | 198.6 m and 1.38 m at 300 W (`nhz-300w.md:16,19`). At 400 W: 229 m, 1.60 m |
| D3 | D:59 | "lso_numbers.py gives 140 m ... its NHZs are √2 short" | INTERNALLY INCONSISTENT | 140.4 m at 300 W reproduces. A:12-15 uncorrected (item 4) |
| D4 | D:60 | "Eyewear: OD ≥ 5.2 ... Thorlabs LG1 ... three pairs" | SUPPORTED | 5.19 at 300 W; `FT/parts.csv:105` |
| D5 | D:63 | "a camera port seeing only diffuse light needs OD ≥ 1.8" | SUPPORTED | 1.82 at 0.17 m, rho 1, 300 W (`nhz-300w.md:63`). 1.95 at 400 W |
| D6 | D:63-64 | "We plan OD 7+ (NoIR YAGW125, rated 300 W/cm² for 100 s at 1070 nm) behind a baffle" | NOT FOUND IN THE DESIGN | Item 2 |
| D7 | D:64 | "the direct beam would put 6,800 W/cm² on it at 0.17 m" | SUPPORTED | 6,822 W/cm² peak at 300 W (`nhz-300w.md:67`). 9,096 at 400 W |
| D8 | D:65 | "two direct-opening tongue switches into an Omron G9SE-201" | CONTRADICTED | Item 6 |
| D9 | D:66 | "We estimate the guard function at PL d (ISO 13849-1, S2-F1-P2)" | CONTRADICTED | Item 3 |
| D10 | D:66-67 | "Bimetal switches watch the beam tube and the window ring" | SUPPORTED | As B39 |
| D11 | D:68-69 | "it can reach 96–105 mm in front of the lens axis ... onto the argon feed tube and the 1.9 mm floor" | SUPPORTED | `nhz-300w.md:32,34` (not recomputed: ray geometry) |
| D12 | D:69 | "so a 1/4 in. 6061 beam-catch strip goes there" | NOT FOUND IN THE DESIGN | Item 5 |
| D13 | D:70-72 | "about 2.2 kW as 6061, and about 1.3 kW ... 3 mm 304 stainless holds only to about 140 W" | SUPPORTED | `nhz-300w.md:48,51` (1,278 W; 141 W). Thermal model, not recomputed |
| D14 | D:75 | "a 4,000 W/cm² hardwall sheet holds a stalled 300 W beam only from 1.16 m past the focus" | SUPPORTED | `PS/README.md:671-674`. Reproduces only with the gate's cap of d at 15 mm (`PS/gate.py:414`), which D:74 omits; uncapped 1.31 m |
| D15 | D:84 | "or do you want PL e (a second lid switch on a separate actuator)" | CONTRADICTED | PR 500 `safety-pl.md:226`, `:59` |
| D16 | D:85-86 | "LG1 ... holds the collimated 300 W beam only up to 98 W" | SUPPORTED | 98.2 W |
| D17 | D:141-143 | "0.3 m past our lens is 4.2 mm wide at 1/e (about 6 mm at 1/e²) and peaks at 2,190 W/cm² ... 12,586 ... 2.6 mm" | INTERNALLY INCONSISTENT | Numbers reproduce (4.18 mm, 5.91 mm, 2,190, 12,586; 2.55 mm) for 0.3 m past the focus, not the lens (item 19) |
| D18 | D:42-44, D:110 | "a horn and strobe inside the room at the entry" | NOT FOUND IN THE DESIGN | Item 14. Alarm at 19.5 % and argon relay: `io-list.csv:62-63` |
| D19 | D:47 | "a 30 lb sodium chloride Class D extinguisher" | SUPPORTED | `FT/budget-35k/out/cuts.csv:8` |
| D20 | D:107 | "3M 6800 full-facepiece respirators and P100 filters" | INTERNALLY INCONSISTENT | Item 16 |
| D21 | D:115 | "one size-300 cylinder connected at a time, and no liquid-argon dewar" | INTERNALLY INCONSISTENT | Item 17 |
| D22 | D:120-121 | "Is 1PA-12 free for the laser (8.8 A at 120 V)?" | CONTRADICTED | `io-list.csv:2`: 200-240 VAC, 10 A. Follows from D1 |

## 3. Could not check

- **The cited duck file.** B:128 cites `../shop/duck/safety_400.py` for the 0.51 m figure; excluded by instruction. I
  recomputed 0.513 m independently.
- **Not opened for lack of time:** `FT/process/README.md` §1.4, §2.2 and §R3.1 (B rows #12, #14, #15: rung powers,
  "never park the beam at full power", reference crosses); `FT/README.md` §6.1 ("5 min at full power on Al": my grep
  for that phrase found nothing); `FT/process/out/ft1t3-optics.md`; `FT/cooling/README.md` (B #11);
  `FT/cad/out/progression.md`; the Pareto's arrival notes (`pareto/controls/`, `pareto/process/`);
  `FT/control/diagrams/`; PR 506's ladder drawings; PR 505's `06a`, `06b`, `06c`, `06f` and `questions-ehs-lso.md`
  beyond the lines cited; PR 517, PR 562, PR 504 (shop programs: only grepped for the beam-catch strip, with `.nc`
  files excluded) and PR 653 beyond `spec.md:203`.
- **Thermal and ray models** behind D11, D13 and the "specular return misses the fibre" in C:67: outputs matched
  to `nhz-300w.md`, not recomputed.
- **Makers' data:** LG1's ratings, the curtain and barrier ratings, the FESH1000's OD at 1070 nm, IPG's 500 ms on
  this 2015 EOS unit, the G9SE's 15 ms.
- **The room:** strip doors, CB 154's monitor, eyewash, racks, ceiling height, the 1,300 ft³ enclosure and the O₂
  percentages in D:49-51 and D:115-116.
- **Costs, stock, lead times and schedule figures** in B §3.5, §4 and §4.1, and all of C §3-§6 and D sections A, C, D,
  E beyond the rows above: out of scope or not reached.
- **Gas numbers** in C:112-116 (24 L, 86 L/min, 15 std m³): not checked.
