# Dec 30 re-check: the Jan 4 list against audits 5 (safety) and 6 (electrical and cooling)

Checked on Dec 30 from the audit reports and the list itself, not from this PR's summaries. Sources:

- Audit 5: `origin/claude/audit-ft1-dec26-safety`, `desktop-lpbf/fast-track/audit-dec26/safety/` (`safety/README.md:N` below).
- Audit 6: `origin/claude/audit-ft1-dec26-electrical-cooling`, same path, `electrical-cooling/` (README, `actions.csv`,
  `electrical-cold.md`, `scan-io-cold.md`, `cooling-cold.md`, `checks/out/elec_orders_vs_design.txt`).
- The list: `shop/out/jan4-final.csv` as committed at 0a7d1805. "[n]" is the line in that file.
- PR 506 at 2837a3a: `budget-35k/adds.csv`, `wiring/out/field-cables.csv`, `wiring/out/holes-cabinet-body.csv`.

The proposed changes are in [`ops-audits-5-6.csv`](ops-audits-5-6.csv) (27 rows, ops.csv's header). Run in a copy of
the folder with `shop/jan4_final.py` they build cleanly: BUY goes up $127, PICK $45, ONLY IF $705 (most of it the
bump-test kit).

Severity: **money** (costs money), **delay** (delays first print), **cosmetic**.

## Audit 5 (safety): the orders table, the machining table and the arrival list

| Audit | ID | What the audit asks | Report file:line | List line(s) | Verdict | Fix |
|---|---|---|---|---|---|---|
| 5 | F7 | Eyewear: pick the pair after reading the laser's wavelength | safety/README.md:1130 | L212 [437] HOLD | OK | - |
| 5 | F9 | The key switch's two positively opening NC blocks | safety/README.md:1131 | S-NC-BLOCKS [167] BUY, ZBE102 x 2; L252 [165] | OK | Cosmetic: if decision 12 takes the NC blocks, L252's two ZBE101 ($24) go unused |
| 5 | F9 | The reset button's second contact block, only if PR 500's second safety relay is bought | safety/README.md:1131 | none | OK | The relay is not bought |
| 5 | F4 | A Class 2 plug-in supply for the room monitor, 12-24 VAC or 12-32 VDC, 3 W | safety/README.md:1132 | S-O2-SUPPLY [468] PICK $25, "12 to 24 V" | PARTLY | Item spec (cosmetic) |
| 5 | F11, F4 | A handheld O2 meter unless EHS lends one | safety/README.md:1133 | S-O2-METER [377] ONLY IF | OK | Decision 5 leans on it for the first purges |
| 5 | F11 | An air mover and a flow indicator for the vent; prefer a pump; a shop-air feed needs an orifice sized at the line's full 100 psi | safety/README.md:1134, 1034-1044 | G-VENT [469] PICK $150 | PARTLY | Item spec carries the pump and orifice rule (delay if bought wrong) |
| 5 | F3 | Metal blanks for any port bore cut early | safety/README.md:1135 | M-BLANKS [513] STOCK x 3 | OK | - |
| 5 | F1 | The half-shells: tool screws, a slow knob, or a guard-locking switch each | safety/README.md:1136 | S5-SHELL-SW [392] HOLD x 2; S5-GUARDLOCK [374] ONLY IF x 2; L105 [407] HOLD; L248 [162] keys x 3 | OK | Waits on decision 4 (Jan 4) |
| 5 | F4 | A normally closed 24 V valve at the cylinder, after the line relief, held by K4 (about $150) | safety/README.md:1137, 867-870 | G-NC-VALVE [411] HOLD on EHS | PARTLY | The row leaves out what it brings: about 5 m of valve cable (the SJOOW reel A8-A42 [19] has 0.7 m spare), a DIN plug, a K4 contact. Note (money, small) |
| 5 | F4 | The 40 psig line relief: a stated flow and a threaded outlet | safety/README.md:1138, 803-820 | A8-A51-PR-506 [450] PICK $40 | PARTLY | Item spec: at least 950 std L/min (34 SCFM) at its overpressure (delay: must be named before the first argon) |
| 5 | F4 | A horn and light at the door, only if EHS asks | safety/README.md:1139 | S-HORN [376] ONLY IF | OK | - |
| 5 | F5 | A second box relief, only if the lid is tight at 60 mbar | safety/README.md:1140 | F5-RELIEF2 [370] ONLY IF | OK | - |
| 5 | F5 | Aquarium pump and 2 m of 10 mm tube, local, before the first fitting | safety/README.md:1141 | S-LEAK [267] BUY | OK | - |
| 5 | F5 | The box-pressure transmitter G6b; "I would buy it on Jan 4" | safety/README.md:1142, 1360-1366 | G6B-PRESSURE [371] ONLY IF on decision 1 | PARTLY | Sterling's call. Note: if bought it needs a fourth 250 ohm shunt (C18-SHUNTS [456] buys three and a spare) and an MCC 128 channel |
| 5 | arrival | Before the first argon, see the alarm and K4 drop on test gas: EHS's, or the bump-test kit S23 | safety/README.md:1237-1243 | none. Measuring-sheet row A1 says "trip its alarm" with no gas | MISSING | S23-BUMP, ONLY IF EHS can't lend gas: Macurco OX-FTK, $670 (parts.csv S23) (delay: the first argon) |
| 5 | F12 | A stay that holds the lid open, drilled while the door is on the mill | safety/README.md:1099-1102, 1153 | none | MISSING | M13-LIDSTOP PICK $25 (cosmetic in cost; free only before the door is drilled) |
| 5 | F2 | The deck's top face bead-blasted | safety/README.md:1148 | L119 and decision 9 | not an order row | - |
| 5 | F5 | The pallet relief's hole on the real Wiegmann door | safety/README.md:1150 | A8-A64-PR-506 [2] BUY; L288 [494] DROP | OK | - |
| 5 | F4 | The orifice at the regulator's outlet | safety/README.md:864-866 | A8-A50-PR-506 [271], "right after the regulator" | OK | - |

## Audit 6 (electrical and cooling): `actions.csv` Jan 4 rows, E9's 29 parts, and the rest

| Audit | ID | What the audit asks | Report file:line | List line(s) | Verdict | Fix |
|---|---|---|---|---|---|---|
| 6 | E9 | Merge the 29 "now" rows of PR 500 and PR 506; drop what they replace | electrical-cooling/README.md:118; checks/out/elec_orders_vs_design.txt | 28 of 29 on the list right (A8-A40 to A8-A66, A8-A494-3/-4, L183, L184, L185, L155, L126); drops done (L258, L120-L122, L013, L288, L005) | PARTLY | W17, the station box, is wrong (below) |
| 6 | E9 (A41) | PR 506 buys 30 ft of A3092012-1 for four runs | PR 506 adds.csv A41; field-cables.csv | L025 [22] qty 20 | WRONG | qty 40. Audit 8 (and audit 6's own script) matched A41 by part number and dropped its quantity. Needs: 11.0 m (36.1 ft) for the five runs (delay: cabinet wiring) |
| 6 | E9 (A44) | One more pack of M16 glands, 13 holes | PR 506 adds.csv A44 | L195 [36] qty 2 (10 glands) | WRONG | qty 3; 15 holes once MON6-TC is bought (delay) |
| 6 | E9 (A56) | The 5-hole station box FB3W-512Z, not the 4-hole | electrical-cold.md:450 | L246 [419] HOLD, FB3W-413Z | WRONG | Part FB3W-512Z: one hole short under every option of decision 11 (money: a box bought twice) |
| 6 | E9, E1, E4 | F1 (FAZ-B20-1-NA-L-SP) and 10 AWG red, black and green/yellow | electrical-cooling/README.md:119 | A8-A494-3 [21] BUY; A8-A494-4 [263] BUY, no seller; E1-PE [457] PICK $45 | PARTLY | E1-PE spec: about 40 ft for five bonds plus the heater bond, lugs, serrated T-nuts; $60 |
| 6 | E9 | A second plate thermocouple, type K, ungrounded | electrical-cooling/README.md:120; electrical-cold.md:452-461 | L290 [182] x 1 (plate); L303 [183] x 2, KMTSS-062U-6 (ungrounded) | OK in count | L303's text still says "well block" (cosmetic) |
| 6 | E4, E5 | Nine fuse terminals (3046032) with ceramic fuses: 5 A heaters, 1-2 A scan lead | electrical-cooling/README.md:121; actions.csv:11; electrical-cold.md:270-274 | E4-FUSE [144] x 8, R6-FUSE [136] x 1; E4-FUSE-LINK [145] 0216005.MXP (ceramic); R6-FUSE-LINK [138] 0217002.MXP (glass) | PARTLY | R6-FUSE-LINK to 0216002.MXP (ceramic); E4-FUSE and -LINK order_by Jan 4 (were Jan 11; the audit says Jan 4); R6-FUSE-END x 2 (cosmetic) |
| 6 | E6 | Both molded laser cords on Jan 4, once the inlet is read | electrical-cooling/README.md:122; electrical-cold.md:333-341 | L022 [404] HOLD; E6-CORD-L615 [408] HOLD, no seller | PARTLY | Status stays with decision 14 and row L6. Note where an L6-15P cord can be had (delay: the laser's 30 days) |
| 6 | E3 | The two HDR-150-15 from stock, with two reverse diodes | electrical-cooling/README.md:123 | L011 [240] BUY Mouser; L024 [131] BUY 15SQ045 Digi-Key | OK | - |
| 6 | S2 | Four suppressor plugs or four 1N4007 | electrical-cooling/README.md:124; scan-io-cold.md:105-107 | S2-SUPPRESS [160] BUY 1N4007 x 10 | OK | - |
| 6 | E12 | Two WEG plug-in suppressors for K1, K2 | electrical-cooling/README.md:124; electrical-cold.md:532-538 | E12-SUPPRESS [466] PICK, no part | PARTLY | WEG DIB-C33, BUY. AutomationDirect's cut sheet (read 2026-12-30T19:15Z) says diode, 12-600 VDC, for CWB(S)9 to CWB(S)110, so it fits L317's CWBS18 [51]. A diode slows opening sixfold, which WEG accepts for heaters, and K1 (HEAT_EN) and K2 (limit controller) switch only heaters (electrical-cold.md:524-526, 532-535). The varistor VRBE49 is faster, but its cut sheet returned 404 |
| 6 | S3 | Two Picos, two USB leads, a powered hub | electrical-cooling/README.md:125 | A8-A30-bench [120] Pico 2 H x 4; R6-USB [141] x 3; A8-C2-new [127] hub | OK | - |
| 6 | S4 | The reset button, with an optocoupler and a cable if it goes at the station | electrical-cooling/README.md:126; actions.csv:17; scan-io-cold.md:143-146 | R6-RESET [140] button only | PARTLY | R6-RESET-STN, ONLY IF decision 11 picks the station, $30 est. (delay) |
| 6 | C1, C2, C9 | A second relief at about 42 psi, a ball valve, a push button, a check valve, a compound gauge | electrical-cooling/README.md:127; cooling-cold.md:123-128, 177-185 | C1-RELIEF2 [206] BUY Aquatrol 55B-50; C1-EXTRAS [454] PICK $120 | OK | - |
| 6 | E3 | Four 2,200 uF low-ESR capacitors and a small box at the head's end | electrical-cooling/README.md:128; actions.csv:19 | C15-CAPS [142] BUY UHE1E222MHD x 4 | PARTLY | Box MISSING: E3-CAPBOX PICK $25. C15-CAPS' note says "fitted only if the scope shows the need"; audit 6's retry run made them part of the fix (electrical-cold.md:209-213): note corrected (delay) |
| 6 | inrush | Optional: two FAZ-D6 | electrical-cooling/README.md:129 | E-D6 [351] ONLY IF | OK | - |
| 6 | C4 | Loop R's fittings by part number; A41 is $200 to $250 short | electrical-cooling/README.md:130; cooling-cold.md:252-282 | L126 [461] PICK $375 | PARTLY | Names wait on decision 6 (the chiller) |
| 6 | C4 | Three wire runs in no cable list: the chiller's alarm lead, the relay's control and its 0 V | cooling-cold.md:236-241 | L256 [44] qty 1 at $37.80 (the 20 ft minimum) for the interlock and flow switch only | MISSING | L256 to 30 ft at $1.89; also fixes "qty 1", which a cart reads as one foot (delay) |
| 6 | C4, C12 | Measure the head's push-ins before the 6 mm tube | electrical-cooling/README.md:108 | L209 [386] HOLD | OK | - |
| 6 | C4 | Read the laser's water ports (A41b) | electrical-cooling/README.md:107 | L154 [409] HOLD | OK | - |
| 6 | C3 | A pressure-test set for the laser's water circuit | actions.csv:4 | C3-PTEST [451] PICK $20 | OK | - |
| 6 | E5, E16, E17 | Fuses: 0.5 A LED trigger, room monitor feed, 1 A stack light | actions.csv:28, 30, 31 | E5-FUSES [441] PICK x 3 | OK | The monitor's fuse is moot on its own Class 2 supply: note |
| 6 | E8 | A bond bolt and hinge braid on the Wiegmann box | actions.csv:36 | E8-BOND [270] BUY | OK | - |
| 6 | E8 | The scan box's PE strap | electrical-cooling/README.md:137 | R6-EARTH [463] PICK | OK | - |
| 6 | E9 | The two SOLO controllers on Jan 4 | electrical-cooling/README.md:462-464 | L316 [23] order_by Jan 4 | OK | - |
| 6 | E9 | Q1 at 15 A, Q2 and Q3 at C6, 12/3 cord | elec_orders_vs_design.txt | L183 [26] FAZ-C15-2-NA (the 480Y/277 V frame, swapped for stock); L184 [27]; L185 [28] | OK | L184 and L185 item texts name the wrong part and gauge (cosmetic) |
| 6 | E7 | A cooler for the bare Pi 5 (later) | electrical-cold.md:378-384 | none | MISSING | E7-COOLER, ONLY IF it clears the MCC 128, $5 |
| 6 | L2 | The J3 harness: one cable of two shielded pairs, a crimp BNC, the DA-15 | scan-io-cold.md:182-186 | L263 [391] HOLD, with a made-up Pomona BNC lead | WRONG (held) | Note for when it is released (cosmetic now) |
| 6 | L4 | The head's POWER IN plug must be a socket | scan-io-cold.md:194-199 | L206 [152] 209FE-ND x 2; L207 [153] hood | OK | - |
| 6 | L1, L8 | A status cable of 9 mm or less; the Pico's USB lead | scan-io-cold.md:173-180, 224-228 | R6-STATUS-CABLE [443] PICK; R6-USB [141] | OK | A 9 mm cable at the cabinet's M20 hole needs a 6-12 mm gland (L193 [34] has spares) |
| 6 | E17 | The stack light's gray lead on spare core 4 | electrical-cold.md:702-704 | L260 [47], swapped to the buzzer model | OK | Core 4 stays spare only if the buzzer lead is left off |
| 6 | E18 | Gold-contact relays for three logic-level contacts (later) | electrical-cold.md:720-724 | L163 PLC-RSC-24DC/21 x 10 | open | Not proposed: rated later, part not checked |
| 6 | this week | Inlet, DE-9 gender, water ports, push-ins, BNC input, battery pack | electrical-cooling/README.md:107-112 | measuring sheet L2, L5, L6, L7, H6, O1 | OK | Not order rows |

**Ratings, gauges and connectors, checked against the parts on the list:** F1 is a 20 A B curve; Eaton's 48 VDC
rating for the -NA-L is on the seller's sheet only, so read it off the label (E18). The heater fuse terminal
(3046032) takes up to 6.3 A, so the 5 A ceramic fuse fits. K1 and K2 (L317, CWBS18-33-30C03) have the 24 VDC coil
the wiring expects. The 1N4007 (1 A, 1,000 V) covers a 0.42 A valve coil. The 25 V capacitors sit at 15.9 V, and
the 15SQ045 diodes (45 V, 15 A) cover each 15 V rail. The connectors are the right genders. The A3092012-1 cable
(11.4 mm) fits PR 506's M20 10-14 mm glands.

## The earlier attempt's rows that touch audits 5 and 6

| Row | Right or wrong |
|---|---|
| L025, qty 20 to 40 | **Right.** Small wording slip: PR 506's need column already includes slack and ends, so its 36 ft is not "before ends" |
| L195, qty 2 to 3 | **Right.** A44's "13 M16 holes" checked against `holes-cabinet-body.csv`; 15 with MON6-TC |
| M13-LIDSTOP | **Right**, and audit 5 F12 asks for it too. It had no price; my row (same id) adds $25 and audit 5's citation. Keep one |
| C07-EXHAUST | Touches audit 5 F5's 18.5 mbar relief window, but it comes from audits 1 and 4; not checked here |
| M12-GLAND | Consistent: the cabinet's M16 glands (L195) are all spoken for |
| The other 19 rows | No bearing on audits 5 or 6 |

## Still open

- Decisions 4, 11, 12 and 14 set the half-shell switches, the station box and the reset button's parts, the key
  switch's blocks and the laser's cords. All four are due Jan 4.
- The live prices and stock for FB3W-512Z (RS), DIB-C33, 0216002.MXP, OX-FTK and SC1148 are not read here.
- Not order rows, but audit 6 calls them must-fix before wiring: PR 506's wire list (E1, E2, E14, E15 and the
  rest) and the cabinet panel (E11). See fixes.md section 4.
