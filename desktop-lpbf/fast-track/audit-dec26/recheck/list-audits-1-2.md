# Dec 30 re-check: the Jan 4 list against audits 1 (consistency) and 2 (mechanical)

Checked on Dec 30 (about 19:20 UTC) from the audit reports, the BOM and the list itself, not from this PR's own
summaries (`fixes/fixes.md`, `decisions.md` and `coverage-check.md` were read as claims). Sources:

- Audit 1: `origin/claude/audit-ft1-dec26-consistency` at 1dc96dfa, `desktop-lpbf/fast-track/audit-dec26/consistency/`
  (`consistency/README.md:N` below; `ledger/README.md`).
- Audit 2: `origin/claude/audit-ft1-dec26-mechanical` at 3eba851b, same path, `mechanical/` (`mechanical/README.md:N`;
  `fasteners/findings.md`).
- The list: `shop/out/jan4-final.csv` as committed at 0a7d1805, with `shop/out/jan4.csv` (line id = L + line number),
  `shop/jan4-final/ops.csv` and `bom-full/bom-full.csv` for what each row was counted for.
- PR 506 (`budget-35k/adds.csv`, `wiring/out/field-cables.csv`), PR 562's lines as audit 8 copied them
  (`shop/jan4-final/in/audit8-open-pr-lines.csv`).

The changes are in [`ops-audits-1-2.csv`](ops-audits-1-2.csv) (24 rows, ops.csv's header). Appended to `ops.csv` in a
copy of the folder, `shop/jan4_final.py` builds cleanly, alone and after the 3-4 and 5-6 files (no target is in two
files). Alone they move BUY by -$49, HOLD +$327, PICK +$58 and ONLY IF +$160. New prices marked "estimate" were not read.

Where another re-check file already has the same change, I did not repeat it (a second PICK line would buy the part
twice). Those rows are named in the Fix column.

Severity: **money** (costs money), **delay** (delays first print), **cosmetic**.

## Audit 1 (consistency)

| Audit | ID | What the audit asks | Report file:line | List line(s) | Verdict | Fix |
|---|---|---|---|---|---|---|
| 1 | C-01, L05 | Drop the Saginaw box, the fallback box and the second latch | consistency/README.md:596, :104 | L018, L017, L255 DROP | OK | |
| 1 | C-01b, C-12 | Hold MK-01 until its stud holes are the model's and PR 562's port is drawn (can wait to Jan 7) | :875, :883, :104 | L119 HOLD | PARTLY | Waits text says "the stud pattern was the Saginaw's: measure the Wiegmann first". The holes are the wrong size for both boxes (Ø5.5 against 3/8-16 collar studs), and it leaves out the T3 cup's cut-out and the bead-blast note. Rewritten (ops `L119`). **delay** |
| 1 | C-01c, C-45 | Decide how the Wiegmann sits; send 80/20 per-piece lengths | :104, :901 | L079, L082 HOLD (decision 8), `shop/out/frame-cut-list.md` | OK | |
| 1 | C-02, L01 | Chiller "DH or DI, not DN" | :560-585 | L156, L014, L157 ONLY IF (decision 6) | OK | |
| 1 | C-07 | Put the larger-bore exhaust parts back, or re-derive the relief (box at 18.7-20.2 mbar against 18.5 at 86 L/min) | :604-627 | L359 (3/4 x 0.065 main), L301 (1/2 NPSC housing), L286 (reducer); no 1 in. line | MISSING | Already in `ops-audits-3-4.csv` as `G4-T3-EXHAUST` (HOLD, $150, cites C-07). Its item should also name C-07's other parts (3/4 x 0.049 main in place of L359, the 1 in. outlet, `parts.csv` G3b) and the other route (re-derive the relief). Not needed on the Ø40 bed (8.5-8.8 mbar). **money**, later **delay** for T3 |
| 1 | C-13, C-04, C-06 | Choose the drive layout; then set screw, rails, bench, frame; draw what seals the rod | :525-558 | L374, L375, L372, L102, L091, L240 HOLD | OK (status) | Status right. Item texts behind: see C-05 and L07 |
| 1 | C-05, L20 | Screw 250 mm, rails 200 mm for PR 562 | :879 | L374 (item says 200 mm, price is the 250 mm kit); L375 (item says 150 mm) | PARTLY | L374 item to 250 mm (**cosmetic**). L375: see audit 2 M-07 |
| 1 | C-04 (MK-07 not made) | Nothing on order seals the rod; MK-07 replaced by port plate S | :537-541 | L108 PICK (part 92290A252 = M5 x 25), L092 BUY (M5 bonded seals, B0197 "MK-07"), L097 BUY (AS568-031, B0200 "MK-07") | WRONG | All three HOLD on port plate S (L091). A8-A42-PR-562 already buys the port plates' M5 screws and face O-rings. $46.66 (ops `L108`, `L092`, `L097`). **money** |
| 1 | C-23 | Decide the cover slide's coating | :717-730 | L228 HOLD (decision 17) | OK | |
| 1 | C-28 | A PERMIT RESET button at the station (sixth hole or small second box) and a 2-core lead to J9 | :797-822 | R6-RESET BUY (19 mm button); R6-JUMPER | PARTLY | The box, the isolated input and the cores are `R6-RESET-STN` in `ops-audits-5-6.csv` (ONLY IF, decision 11). Agree |
| 1 | L08, C-28 | Five-hole station (PR 506): START, key switch XB5AG21, 3 x D4NS-4CF | :599 | L246 HOLD, still FB3W-413Z "4 holes"; L252, L249, A8-A47-PR-506 BUY; S5-SHELL-SW HOLD 2 | PARTLY | L246 to FB3W-512Z is in `ops-audits-5-6.csv` (target `L246`). Agree: the 4-hole box is short whatever decision 11 says. **delay** (S2) |
| 1 | C-29 | Heartbeat Pico, USB lead, hub | :887 | A8-A30-bench, R6-USB, A8-C2-new BUY | OK | |
| 1 | C-32 | Choose Kentek's stand or a made one; drop MK-31 and its screw B0330 | :824-852 | L065 DROP; no stand line | PARTLY | Not on the decisions page (16 is the lens only). New `C32-DUMP-STAND`, ONLY IF, $100 placeholder. **delay** (S2 full power, Jan 25) |
| 1 | C-42 | Replace B0429's file; add the back-right post's M12 tap to the cut list | :898 | L213 HOLD (waits on both) | PARTLY | `frame-cut-list.md` taps only "2 x M12 x 1.75", the front posts' bottoms. Ops `L082` puts the tap in the 80/20 line's waits text; the fix itself is a row in `shop/frame_cut_list.py` (not my file). **delay** (stack light) |
| 1 | L02 | Round 6 board, not rev A | :593 | A8-A30-round-6 BUY; no rev A line | OK | |
| 1 | L03 | 15 V supplies bought, not conditional | :594 | L011 BUY x 2 | OK | |
| 1 | L04 | One laser cord, by the inlet | :595 | L022, E6-CORD-L615 HOLD (decision 14) | OK | |
| 1 | L07 | PR 506 A41: 30 ft more A3092012-1 | :598 | L025 BUY 20 ft | WRONG | 40 ft is in `ops-audits-5-6.csv` (`L025`). Agree: the five runs are 11.0 m (36.1 ft), `field-cables.csv`. **delay** (wiring) |
| 1 | L07 | PR 506 A44: one more pack of M16 glands | :598 | L195 BUY 2 packs | WRONG | 3 packs in `ops-audits-5-6.csv` (`L195`). Agree. **delay** |
| 1 | L07 | PR 562 A43, build-module stock ($109.27) | :598 | none (audit 8 matched it to 18 generic lines) | MISSING | New `A8-A43-PR-562`, HOLD on decision 3 and port plate S |
| 1 | L07 | Drop the old piston's brackets MK-15a, MK-15b | :598 | L389, L344 DROP; their screws and T-nuts L059, L107, L109, L110 still BUY | WRONG | DROP the four (bom-full B0184, B0194, B0196, B0204 are MK-15 only). $40.68. **money** |
| 1 | L07 (PR 517) | 2 in. and 2-1/2 in. bar | :598 | L038 DROP; L039 3 in. | OK | L039's 3 in. is MK-29a's (`shop/route.py`: "Ø2-1/2 in. bar slug") |
| 1 | C-10 | Hopper walls at 60 mm (PR 511) | :881 | L348, L349 HOLD | OK | |
| 1 | L09 (PR 500) | Q2, Q3 breakers FAZ-C6-1-NA-L-SP | ledger/README.md | L184 part right, item text old | PARTLY | Item text fix in `ops-audits-5-6.csv` (`L184`). **cosmetic** |
| 1 | C-43 | A gland for the UPS's second cord | :899 | none | open | Later. Three M16 packs give 15 for PR 506's 13 holes; the 5-6 re-check counts 15 with MON6-TC, so no spare |

## Audit 2 (mechanical)

| Audit | ID | What the audit asks | Report file:line | List line(s) | Verdict | Fix |
|---|---|---|---|---|---|---|
| 2 | M-05, M-17, M-18, O-6 | Hold MK-09a, c, d, e, f, g and MK-02e | mechanical/README.md:76, :386 | L114, L067, L115, L068, L116, L066, L118 HOLD | OK | |
| 2 | M-03, M-20, M-18 | Redraw MK-01: stud slots about 18 mm open to the ends, no counterbores, cut-out edge x 66 to 82, PR 562's port; flat or machined | :206-237, :677-698, :610-655 | L119 HOLD | PARTLY | As C-01b above (ops `L119`). The two loose cups (about 18.4 mm tall) are made pieces; their nuts (L058) are held. **delay** |
| 2 | M-08 | Drop E1 (B0093), E1 alt, B0088, B0151, B0152, B0154, B0186, B0187 | :76, :373-386 | L018, L017, L255, L389, L344, L345, L365, L060 DROP | OK | |
| 2 | M-08 | Drop E6 (B0087), the toggle clamps | :379 | L282 ONLY IF (leak test, row B6) | OK | Audits 1 and 8 hold them; nothing is bought before the test |
| 2 | F-03a | B0037 to M6 x 12 (machined flange) or M6 x 20 flat heads (laser-cut) | :835 | L052 HOLD (MK-09d's make) | OK | |
| 2 | F-03b | B0183 to M3 x 25 | :836 | L280 PICK, item M3 x 25, part 22476 | WRONG | 22476 is Bolt Depot's M3 x 35 (bom-full/reads.csv). Clear it (ops `L280`); 22474 (316) or 6384 (18-8) inferred, not read (Cloudflare, 2026-12-30T19:11Z). **money** (wrong screw if ordered from the number) |
| 2 | F-03c, M-07 | Drop the X-VSR20A's screws; take MK-15c off the queue | :837, :77 | L365, L060 DROP; L059 (MK-15c's clamp screw), L107, L109, L110 BUY | WRONG | DROP the four (as L07 above) |
| 2 | M-01, M-08 | Box hold-down: M6 x 14, or M6 x 16 over one more washer, through new holes | :156-180, :381 | none; L131 (22 x M6 x 16) and L101 (25 washers) are counted for other joints | MISSING | L131 to 26, L101 to 29: $1.04 (Bolt Depot has no 18-8 M6 x 14 button head, bom-full B0038). Sealing washers L160 stay held for a re-pick |
| 2 | F-13 | Eight low-head M3 x 8 for the stage's base slots | :842 | L404 PICK: the whole line made "low-head ... carriage", part 92290A113 (a standard head) | WRONG | L404 back to BUY as the standard screw for its other 6 (shield foot, sleeve flange; B0486); new `F13-LOWHEAD`, PICK, $12 estimate. **delay** (stage mount) |
| 2 | M-07 | A classed rail pair for A08 (HIWIN class H) | :358-368 | L375 HOLD: Amazon B0D54KNM78, unclassed, item "150 mm", $28.79 | WRONG | Class H, 200 mm, from a rail maker; part cleared; $100 a rail estimate (ops `L375`). **money** (+$171 to the hold total) |
| 2 | M-07, decision 3 | Rod about 160 mm for PR 562's layout | :341-356 | L044 BUY 11 in. (three 88.6 mm rods) | WRONG | 24 in. (+$7.93). A rod can't be lengthened once potted. **delay** |
| 2 | M-09 | MK-07 replaced by port plate S | :388-393 | L240, L091 HOLD; L108, L092, L097 | WRONG | As C-04 above |
| 2 | M-10 | Shim leaves 0.02-0.10 mm to level the plate | :395-421, :900 | none | MISSING | New `M10-SHIMS`, PICK, $20 estimate |
| 2 | M-12 | M16 gland with a two-hole insert at the recoater's hole (x -125.4, z 40) | :446, :898 | none (L195 is the cabinet's) | MISSING | New `M12-GLAND`, PICK, $15 estimate. The well-block hole to Ø20.5 is a program change |
| 2 | M-04, M-12 | PR 506's sealed M4 rivet nuts for the lid switch; redraw the key bracket | :239-268, :450 | L214 HOLD (bracket); no rivet nuts | PARTLY | New `M04-RIVETNUTS`, PICK, $20 estimate (not in PR 506's adds.csv either) |
| 2 | M-13 | A lid stop at about 20° | :456-477, :896 | none | MISSING | `M13-LIDSTOP` in `ops-audits-5-6.csv` (PICK, $25). Agree |
| 2 | M-14, decision 18 | Diagonals: about 1.2 m of 30-3030 and four 30-4302 on the 80/20 cart | :479-516 | none; L079, L080, L077 fully assigned; `frame_cut_list.py` has `PORTAL_DIAGONALS_MM = ()` | MISSING | New `M14-DIAGONALS`, ONLY IF decision 18, $60 from 80/20's Dec 10 list. **delay** if added after the 80/20 order |
| 2 | M-15 | Per-piece cut list; gantry posts 25 mm long | :518-545 | L079, L082 (ops 183, 184) | OK | |
| 2 | M-18 | Plan the chiller on the floor | :76 | (no line) | OK | Nothing to buy |
| 2 | M-21, decision 10 | Three opaque blanks with gaskets for the port bores | :700-724, :903 | M-BLANKS STOCK 3; L094 FKM sheet | OK | |
| 2 | P-06 | Port blocks need 2-1/4 and 2-3/4 in. bar, not 2 and 2-1/2 | :818 | L038 DROP; L039 for MK-29a only, notes carry the sizes | OK | |
| 2 | F-05 | Two switches and two keys for the beam tube | :838 | S5-SHELL-SW HOLD 2 (decision 4), L248 3 keys | OK | |
| 2 | O-7 | Kentek's stand, a lens plate, two BSPP elbows | :858, :886, :1263 | none | MISSING | Elbows: `F5-ELBOWS` in `ops-audits-3-4.csv` (PICK, 2 x $8). Agree; the ports are G 1/4 BSPP. Stand: `C32-DUMP-STAND` (above) |
| 2 | Needed, not drawn | Something to hold the deck on the rails in S1 | :902 | none | MISSING | New `S1-DECK-CLAMPS`, PICK, $20 estimate. Low priority |

## Seen in passing (outside these two audits)

- L254: part XW1E-BV404M-R (4 NC, audit 8's in-stock pick) but the item still says XW1E-BV403M-R, 3 NC.
  **cosmetic**; for the safety re-check.
- L035 (1 x 3 in. bar, 8 in.) and L040 (1-3/4 in. square, 13 in.) still count MK-15b and MK-15c (bom-full B0551,
  B0558): about 3 in. extra each. Left as is: a few dollars, and the stock can go to the new drive's plates.

## The earlier attempt's rows (`ops-proposed.csv` on `claude/first-attempt-wip-52810484836`)

The file has 23 rows (24 lines with the header). Rows 11, 12, 13, 17 and 22 are audit 3 only. Two defects run
through the rest: none of its new lines has a price, so each would count $0; and two rows put prose in the
part-number cell instead of "-".

| Row | Target | Right or wrong |
|---|---|---|
| 1 | L025 40 ft | Right (now in the 5-6 file) |
| 2 | L195 3 packs | Right (now in the 5-6 file) |
| 3 | L404 back to the standard screw | Right |
| 4 | F13-LOWHEAD | Right; no price |
| 5 | L280 clear 22476 | Right in intent; writes "(to name: ...)" as the part number |
| 6 | L108 clear 92290A252 | Partly: same prose, and leaves it PICK, so the cart still buys a screw for MK-07, which is not made. HOLD it |
| 7 | L375 class H 200 mm | Wrong in effect: it sets HOLD with a blank waits cell, and `jan4_final.py` then clears the waits text ("Decision: the piston drive's layout"); price left at $28.79 |
| 8 | L374 item 250 mm | Right |
| 9 | C07-EXHAUST | Right; no price. Superseded by `G4-T3-EXHAUST` (3-4 file) |
| 10 | O7-ELBOWS | Right; no price. Superseded by `F5-ELBOWS` (3-4 file) |
| 14 | M14-DIAGONALS | Right; no price |
| 15 | M13-LIDSTOP | Right; no price. Superseded by the 5-6 file's row |
| 16 | M10-SHIMS | Right; no price |
| 18 | M12-GLAND | Right; no price |
| 19 | M01-SCREWS | Right need; names an M6 x 14 18-8 button head Bolt Depot doesn't sell, no price. Raising L131 and L101 does it for $1 |
| 20 | L160 waits text | Harmless; the line's text already says re-pick after the holes are measured |
| 21 | S1-DECK-CLAMPS | Right; no price |
| 23 | A8-A43-PR-562 HOLD | Right |

It missed: the four MK-15 fasteners still bought, L092 and L097 (MK-07's), L044's length, L246's part, the L119
waits text, C-42's tap and C-32's stand.
