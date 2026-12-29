<!-- Saved by the reviewer from a helper's final message, unedited below the line except that the checkout's
absolute path is shortened to `study-rev-a1`. The helper read round 6's own account and round 4's (after the cold
list was pushed) and compared them with the cold list; it changed nothing in the repository. -->

# Earlier material (round 6's own account, round 4) against the fresh board review

**Result:** nothing in my half that bears on the order decision conflicts with a fresh number. Of your 14 findings and two cross-notes, 7 were known, 2 partly known, and 7 are new to my half. The conflicts I found are slips of wording or size, and four statements in the cold list itself need correcting.

Path aliases, all absolute:
- `S` = `study-rev-a1`
- `R6` = `S/round6`, `R4` = `S/round4`, `FR` = `S/round6-review/board`

I changed no repo file, ran none of the repo's check scripts and used no network. Numbers marked "my check" come from four scratch scripts in `/tmp/h1cmp/scripts/` (`via_conv.py`, `silk_strokes.py`, `via9.py`, `u30.py`), run with pcbnew on copies of the two board files in `/tmp/h1cmp/board/`.

I ran past the 25 minutes. A, C and D are complete for what I read. B is complete for the claims listed, but I did not test every sentence of the earlier material.

## Your three questions

### 1. The override note against U1's four vias

The note is loose wording, and the facts agree with yours.

- **The note:** `R6/order-overrides.json:2` says "Rev A's override for vias in pads is gone: rounds 4 and 6 have none." "None" is true of overrides and of gate hits, and false of vias.
- **Where the exception lives:** in the rule itself, so no override is needed.
  - `R6/scan-controller.kicad_dru:5`: `!(A.Locked && B.memberOfFootprint('U1'))`
  - `R6/assembly_checks.py:474`: `keep = [p for p in inpads if not (v["locked"] and p["ref"] == "U1")]`
- **The gate's result:** `R6/order/jlc/ORDER-CHECKS.md:8`, "0 of 355 vias have their hole in an SMD pad or within 0.20 mm of one … 4 locked U1 thermal vias excepted".
- **The same four elsewhere:** `R6/checks/TABLE.md:129` ("U1's thermal vias apart … 0"), `:130` ("4 (4 U1)"), and `R6/order/ORDER-FORM.md:34` ("4 vias in U1's heat pad, 4 vias in a surface-mount pad in all").
- **Rev A's override** was for 291 vias (`R6/checks/TABLE.md:50`).
- **Your numbers:** `FR/out/order_form_check.txt:9` and `FR/out/mask_over_vias.txt:2` find the same four.
- **History:** round 4's passes caught the same kind of slip twice elsewhere (`R4/adversarial/pass7.md:28`, `R4/adversarial/pass6.md:19`). Nobody caught this note.

### 2. How the 280 was counted

The 280 is measured from the outer edge of each via's 0.6 mm copper ring to the nearest front-side pad opening. Your 250 is from the hole's edge. Both reproduce.

- **Chain:** `R6/order/ORDER-FORM.md:32` is written by `R6/order_form.py:244-251` from `checks/round6/summary.json` (key `jlc_vias_within_0_35_of_pad_opening`). That is the row at `R6/checks/TABLE.md:141`, built by `R6/checks/make_table.py:289` and `R6/checks/tools/summarize.py:457`.
- **Counting code:** `S/review/layout/scripts/jlc_table.py:125` builds each via as `Point(*v["pos"]).buffer(v["dia"] / 2, 32)`. Lines `:263-266` test it against front-side openings only, with `dwithin` 0.35.
- **Reproduced earlier:** `R6/adversarial/pass1/board/via_pad.py:19-21` also measures from the ring. `R6/adversarial/pass1/board/results/via_pad.txt:22` gives 280 for round 6 and `:1` gives 284 for round 4.
- **My check:**

| Board | Vias | From the ring edge | From the hole edge (< / ≤ 0.35) |
|---|---|---|---|
| Round 6 | 355 | 280 | 249 / 250 |
| Round 4 | 354 | 284 | 256 / 257 |

- **Which one JLCPCB means:** the repo's quote of the rule is "Plugged vias should have 0.35 mm or more clearance from other solder mask openings" (`S/review/layout/scripts/jlc_table.py:267`). It does not say hole or pad, and I did not read JLCPCB's page.
- **A gap now closed:** `R4/adversarial/pass7.md:141` listed an independent count of the 284 as not done.

### 3. Where J1's 1.16 mm comes from

It is the outer edge of the outline drawn in JLCPCB's library record. Your 1.03 is the center line of the same rectangle. Neither is the part.

- **A fixed string:** `R6/order_form.py:232-234` types "1.16 mm past by JLCPCB's body outline (adversarial pass 3)". Only the fab and courtyard figures in that row are computed (`R4/adversarial/pass3.md:19`).
- **Origin:** `R4/adversarial/pass3.md:46`, "J1 is 1.16 mm past by JLC's body, not 0.63 mm", with the method at `:51` (layer-99 bodies placed at the placement rows).
- **Arithmetic:** in `R6/jlc_bodies.json`, `parts.C441204.body` (source "layer99") runs from y −1.300 to +11.155 mm from the pin row. The placement row puts the pin row at y = 90.000 (`R6/out/jlc_footprint_check/SUMMARY.md:18`). So the outline ends at 101.155.
- **Cross-check:** `SUMMARY.md:74` gives 12.03 mm² off the board; divided by the 10.414 mm width that is 1.155.
- **Why you read 1.03:** `FR/scripts/jlc_body_direction.py:53-55` takes only TRACK center-line points, which end at 11.027 (`FR/out/jlc_body_direction.txt:1`). In the cached library record the layer-99 region is that rectangle grown by half its 0.254 mm line.
- **The part itself:** 0.90 by the maker's drawing (`FR/footprints-critical/REPORT.md:50-51`). The 0.63 in `R4/adversarial/pass2.md:65` is from a 3D model of another part.
- **Same convention in the fab figures:** the form's J2 7.26 and J1 0.05 (`R6/order/ORDER-FORM.md:42`) include the 0.05 mm half line width (`R4/adversarial/pass4.md:57`). Your 7.21 and 0.00 are center lines.
- **J2 is different:** the form's 4.62 is the layer-99 shape (`R4/adversarial/pass3.md:44`), your 4.70 is the silkscreen line, and the maker's drawing gives 4.74.

## A. Your findings against my half

| No. | Known? | Where (quote) | What it concluded, rating | Numbers, or search terms |
|---|---|---|---|---|
| BR-1 | Partly | `R4/adversarial/pass3.md:19`: "J2 stands 4.62 mm past the bottom edge by JLCPCB's own body outline and 7.26 mm by its fab outline". `R6/order/ORDER-FORM.md:42`: "KiCad's outline is drawn for another D-sub" | C1, should-fix (conditional), fixed: rails on the 100 mm sides. Only the rail consequence was drawn. The 2.2 mm seating offset and its meaning for a panel are not in my half | Shell past the edge: earlier 4.62 / "about 4.7" (maker) / 7.26; yours 4.70 / 4.74 / 7.21. Agree |
| BR-2 | Not found as a finding | `R6/gen_sch.py:344`: "PS1 (B0505S-1WR3): 5 V to isolated 5 V, 1 W, 1 kVDC" | The source text disagrees with itself: `R6/design.py:234` and `R6/gen_sch.py:833` say 1.5 kVDC. No review raises it | Yours 1000 VDC matches `gen_sch.py:344`. Searched `1.5 kV`, `1500 V`, `1 kV`, `kVDC`, `B0505`, `C512048`, `EVISUN`, `RLT` |
| BR-3 | Known | `R4/adversarial/pass2.md:28`: "0.94 mm between domains at PS1's and PS2's own pins, 3.00 mm at U32" | A3, later, "Left. By design and unchanged since rev A". Same fix offered at `:61` | 0.94 = 0.94; 1.24 = 1.24. Earlier adds U32 3.0, 2.827 without pads and a track at 3.36 (`R6/checks/TABLE.md:72-74`) |
| BR-4 | Known | `R4/adversarial/pass3.md:24`: "U1's four thermal vias sit inside its exposed pad's paste windows: wicking or voids" | C3, later, left; again at `R4/adversarial/pass4.md:24` and `pass5.md:72`; carried into round 6 (`S/ROUNDS.md:305`). JLCDFM flagged the four on round 4 (`S/ROUNDS.md:89`) | Windows and solder agree (0.07 mm³ per window, `pass3.md:71`, against your 0.25 to 0.29 for four). Barrels differ: 0.15 mm³ each for "0.4 mm vias" against your 0.31 to 0.45 for four at 0.3 mm |
| BR-5 | Not found | none | Nearest checks: no JLC bodies closer than 0.25 mm (`R6/out/jlc_footprint_check/SUMMARY.md:66-72`). The gate leaves out tall parts and the spacing table (`R6/out/assembly_checks/SUMMARY.md:48-49`) | No earlier number. Searched `PS1`, `PS2` near `R68`, `D7`, `C18`, `C19`, `C33`; `tall`; `rework`; `near miss` |
| BR-6 | Not found | none | The silkscreen rows (`R6/checks/TABLE.md:163-180`) cover size, overlaps and names, not LED legends | Searched `LED` near `label`, `legend`, `name`, `meaning`, `silk` |
| BR-7 | Known | `R6/adversarial/pass1/board/REPORT.md:55`: "Round 4 and round 6 carry the same marking" | L5, later. Fix at `:59`: add "r6", "or accept it if only one round is ordered". Left (`S/ROUNDS.md:253`) | No number. Agree |
| BR-8 | Not found | none | Nearest: taking the rails off at the USB corner (`R6/order/ORDER-FORM.md:84-86`) | Searched `flex`, `unsupported`, `standoff`, `mount`, `MH1` to `MH4` |
| BR-9 | Known as a number | `R6/checks/TABLE.md:141`: "Vias within 0.35 mm of a pad opening (rules out "Plugged")" | A table row and a form sentence, never a finding | 280 (ring) against 250 (hole). See question 2 |
| BR-10 | Known | `R6/checks/round6/raw/placement_gate.md:25`: "C27 (100nF) to U34.8: 6.3 mm apart, 10.8 mm of copper, loop 20.1 mm" | FAIL, level later, at `:25-30`; one of 47 later misses that never fail the gate (`R6/checks/TABLE.md:61`) | Earlier 6.3 mm gap, 9.7 to 10.8 mm of copper. Your 7.8 is center to center (`FR/out/layout_checks.txt:81-83`) |
| BR-11 | Known | `R4/adversarial/pass2.md:29`: "29 texts are 0.7 to 0.8 mm high" | A5, later, left. Round 6 pass 2 adds C81's 0.8 mm reference (`R6/adversarial/pass2/board/REPORT.md:22`), left "for a next export" (`S/ROUNDS.md:255`) | 29 = 29 (`R6/checks/TABLE.md:164`; my check: 4 at 0.7, 25 at 0.8) |
| BR-12 | Not found | none | Only that the two map files are outside the plot comparison (`R6/checks/TABLE.md:52`) and match a fresh plot (`R6/adversarial/pass2/board/results/zip_and_drc.txt:14,16`) | Searched `drl_map`, `drill map`, `legend` |
| BR-13 | Partly | `R6/checks/TABLE.md:25`: "22 (11 silk_edge_clearance, 8 silk_over_copper, 2 copper_sliver, 1 track_dangling)" | Edge crossings are known as warnings (J1 5, J2 2, J3 2, J4 2 in `R6/checks/round6/raw/drc.json`), never rated. The 0.12 outline width is not found; `TABLE.md:165` covers texts only | 11 DRC items against your 17 strokes. My check: 765 footprint shapes, all 0.12 wide |
| BR-14 | Known | `R6/order/ORDER-FORM.md:43`: "13 rows share 6 part numbers with another row" | Not rated; the form says tick all 85 rows | 13 rows and 6 numbers, same as `FR/out/order_form_check.txt:10` |
| J2's ground pins | Not found | `R6/gen_sch.py:356`: "its shell is on CHASSIS" | Nothing on pins 11, 23, 24 | Searched `J2` near `pin`, `ground`, `GND`; `pin 11`; `pin 23`; `pin 24` |
| U30's ceramic output capacitor | Not found | `R6/checks/round6/raw/placement_gate.md:153`: "C20 (22uF) to U30.2: 1.2 mm apart, 2.5 mm of copper" | Distance rules only; capacitor type or ESR never discussed | Searched `AMS1117`, `U30`, `tantalum`, `ESR`, `C20` |

## B. Earlier conclusions to test, or that look wrong

### Conflicts

| # | Earlier claim | Where | Against the fresh review | My reading |
|---|---|---|---|---|
| 1 | "The four 0.4 mm vias are at (±0.6, ±0.85) mm" | `R4/adversarial/pass3.md:69`, `:72` | Conflicts: 0.3 mm holes, `FR/out/paste_mask_edge.txt:6` | Wrong on size, right on position. Corrected at `R4/adversarial/pass7.md:27`, but pass 3's text was left, and its fix "or use 0.3 mm vias" (`:75`) is void |
| 2 | "Our vias are tented, not plugged; via_in_smd_pad covers the case that matters." | `R6/out/assembly_checks/SUMMARY.md:50` | Conflicts: 250 of 355, `FR/out/order_form_check.txt:8`, on a form that orders Plugged | Stale premise. The gate does not test the 0.35 mm rule; only the remark carries it (`R6/order/ORDER-FORM.md:34`) |
| 3 | "every stroke is at least 0.15 mm" | `R4/adversarial/pass2.md:75` | Conflicts: 886 outline strokes at 0.12, `FR/COLD-FINDINGS.md:110` | True for texts only |
| 4 | "No mask opening at any via on either side." | `R4/adversarial/pass3.md:120` | Conflicts: 4 of 355 open on top, `FR/out/mask_over_vias.txt:2` | Wording; `R4/adversarial/pass2.md:96` has it right |
| 5 | "The 4 mounting holes and 30 test points are left out of both" | `R4/adversarial/pass4.md:82` | Conflicts: 24 test points, `FR/COLD-FINDINGS.md:82` | Slip. The Pico's footprint has six more test lands |
| 6 | "A1, the Pico's pads: 1.57 mm from the edge." | `R4/adversarial/pass4.md:47` | Conflicts: 1.75, `FR/out/assembly_geometry.json` | The gate's own `R6/out/assembly_checks/assembly_checks.json` also says 1.75. Probably swapped digits |
| 7 | "5 V -> 5 V isolated, 1 W, 1.5 kVDC" | `R6/design.py:234`, `R6/gen_sch.py:833` | Conflicts: 1000 VDC, `FR/footprints-critical/REPORT.md:29-30` | See BR-2 |
| 8 | "J1's terminal block stands 1.16 mm past by JLCPCB's body outline" | `R6/order/ORDER-FORM.md:42` | Conflicts in number only: 1.03, `FR/out/jlc_body_direction.txt:1` | Line-width convention; see question 3 |
| 9 | "rounds 4 and 6 have none" | `R6/order-overrides.json:2` | Agrees in substance: 4 vias, all in U1's pad, `FR/out/order_form_check.txt:9` | Wording; see question 1 |
| 10 | "That is within JLCPCB's 0.09 mm capability." (a 0.1265 mm same-net gap on In2) | `R4/adversarial/pass2.md:78` | Not tested: `FR/order-files/REPORT.md:89` lists same-net slivers as unchecked and cites 0.25 mm | The one conclusion I would test. If 0.25 mm applies, it is wrong, though the gap is inside one GND pour |

Two smaller inconsistencies inside the earlier material:
- `R6/out/assembly_checks/SUMMARY.md:38` gives the via rule's minimum as 0.10 mm; `:22` and the rule file say 0.20 mm. The result is 0 hits either way.
- `R4/README.md:62` says JLCDFM "was run once"; `R4/adversarial/pass5.md:21` and `R4/order/ORDER-FORM.md:71-73` say twice.

One apparent conflict that is not one: `R6/checks/round6/raw/via_under_paste.json` lists 9 via holes within 0.20 mm of paste. Its script uses bounding boxes and calls the count an upper bound (`S/review/layout/scripts/via_under_paste.py:10-11`). My check puts those nine holes 0.255 to 0.277 mm from their pads.

### Statements in the cold list that the earlier material corrects

1. **"everywhere else it is 3.50"** (`FR/COLD-FINDINGS.md:37`, `:66`).
   - `R6/checks/TABLE.md:73` lists U32 at 3.0, and `:74` a +5V track on In2.Cu 3.36 mm from the other domain.
   - Your own `FR/out/isolation_detail_round6.txt:36` has U32 at 3.000.
2. **"7.8 of 0.4 track"** (`FR/COLD-FINDINGS.md:44`).
   - It is a center-to-center distance. The routed copper is 9.7 to 10.8 mm with a 19 to 20 mm loop (`R6/checks/round6/raw/placement_gate.md:25-30`).
   - My check: U34 pin 8 to C27 is 6.31 mm edge to edge and 7.80 mm between centers.
3. **U30 pin 2 to C20, 9.08 mm** (`FR/out/layout_checks.txt:80`).
   - That is the tab pad. From the small pin 2 it is 1.20 mm edge to edge, 2.79 mm between centers (my check), which matches the gate's 1.2 mm.
4. **The round 4 to round 6 row** (`FR/COLD-FINDINGS.md:77`) omits D5's reference text.
   - It moved to (99.15, 40.06) and grew to 1.0 mm (`R6/adversarial/pass1/board/REPORT.md:48`, finding L4).
   - Your own `FR/out/round4_vs_round6.json` has the move.

Three differences of judgment or evidence:
- **Bulk capacitors.** `FR/COLD-FINDINGS.md:69` says the distances suit them. The placement gate fails four of them at level later (`placement_gate.md:21`, `:42`, `:53`, `:56`), on the same distances.
- **BR-5's "JLCPCB's spacing check may list them".** Round 4 has these parts in the same places, and the red results of its JLCDFM run (`S/ROUNDS.md:89`) name none of them. That is one data point; the yellow results are not itemized in my half.
- **BR-12's suspected effect.** Round 4's zip holds the same two drill-map files (I listed both zips), and JLCDFM ran on it. The live form read 166 x 110 mm with rails, so 166 x 100 without (`R6/order/ORDER-FORM.md:42`). My half does not say which zip that read used.

### Agreements

| Earlier claim | Where | Fresh number |
|---|---|---|
| Rule check 0 / 0 / 0, 22 warnings | `R6/adversarial/pass1/board/REPORT.md:132-133` | Same, `FR/COLD-FINDINGS.md:57` |
| Netlist from the zip: 0 shorts, 0 opens; 162 nets, 688 pins | `R6/checks/TABLE.md:31-38` | Same, `FR/COLD-FINDINGS.md:55` |
| All 16 zip members match a fresh plot | `R6/adversarial/pass2/board/REPORT.md:28` | Same, `FR/COLD-FINDINGS.md:56` |
| Board equals `design.py`, 229 parts | `R6/adversarial/pass2/board/REPORT.md:40` | 0 differences, `FR/COLD-FINDINGS.md:58` |
| 85 rows, 192 parts, 78 numbers; unfitted list | `R6/adversarial/pass1/board/REPORT.md:146-151` | `FR/out/order_form_check.txt:10-15` |
| 355 vias (351 and 4) | `R6/order/ORDER-FORM.md:33` | `FR/out/order_form_check.txt:4` |
| Only U1's four vias in or near a pad | `R4/adversarial/pass4.md:84` | `FR/out/order_form_check.txt:8-9` |
| Only TP2 and TP3 bare; U1 and the Pico pasted through paste-only openings | `R6/order/jlc/ORDER-CHECKS.md:12`; `R6/adversarial/pass2/board/REPORT.md:45` | `FR/out/paste_mask_edge.txt:2-4` |
| Copper 0.65 mm from the edge | `R4/adversarial/pass5.md:75` | Same, `FR/COLD-FINDINGS.md:72` |
| U20 pads 1.8 x 0.6, rows 8.85 apart, toe 0.35, heel 0.2 | `R6/adversarial/pass1/board/REPORT.md:95-98` | `FR/footprints-critical/REPORT.md:58-59` |
| U20's row (101.900, −50.000, 180), residual 0.125 | `R6/adversarial/pass1/board/REPORT.md:105-107` | All 192 land, `FR/COLD-FINDINGS.md:61` |
| C1's positive pad lands on +24V | `R4/adversarial/pass6.md:69` | `FR/footprints-critical/REPORT.md:207-209` |
| D5, D6, D9 numbered anode-first, cathodes on ground | `R4/adversarial/pass6.md:70` | `FR/COLD-FINDINGS.md:61` |
| 35 tracks and 7 vias out, 51 and 8 in | `R6/adversarial/pass1/board/REPORT.md:84` | Same, `FR/COLD-FINDINGS.md:77` |
| R66 0.99 and C8 1.38 mm from the edge | `R6/order/ORDER-FORM.md:87` | Same, `FR/out/assembly_geometry.json` |
| 5 V feed to PS1: 174 mΩ | `R6/checks/round6/raw/placement_gate.md:33` | 155 mΩ, `FR/out/under_parts_and_drops.txt:12` (within 12 %) |
| U20 stock 130 at 06:58 UTC | `R6/order/ORDER-FORM.md:60` | 130 at 09:04 UTC, `FR/footprints-critical/REPORT.md:44-46` |

### Not tested by the fresh review

- **"Tented" is off on the live form** (read 17:09 UTC, Dec 25): `R6/order/ORDER-FORM.md:32`.
- **The form's own rail setting** puts rails on the 166 mm sides: `R6/order/ORDER-FORM.md:42`.
- **JLCPCB confirms by itself** after 48 h and 72 h: `R6/order/ORDER-FORM.md:45`.
- **J1's leads "0.56 mm too short" is a false alarm** (4.10 mm pins): `R6/order/ORDER-FORM.md:81-83`.
- **No other library part fits U20's footprint and pinout:** `R6/part-checks/REPORT.md:169-170`. Round 6's pass 2 did not check it either (`R6/adversarial/pass2/board/REPORT.md:76`).
- **Job file says 1 oz inner copper, form says 0.5 oz:** `R4/adversarial/pass3.md:25`. Your helper saw the generic stackup but gave no number (`FR/order-files/REPORT.md:72`).
- **`NARM` via 0.154 mm from TP40's pad:** `R6/adversarial/pass1/board/REPORT.md:61-69`.
- **`GATE_L` pad 0.26 mm from a `+5V_L` track:** `R6/adversarial/pass1/board/REPORT.md:25-30`.
- **Text boxes overlapping, 96 against round 4's 94:** `R6/checks/TABLE.md:167`.
- **39 silkscreen items within 0.15 mm of a pad opening:** `R6/order/jlc/ORDER-CHECKS.md:17`.

## C. Still open for round 6, board and order files

Nothing rated must-fix or should-fix is open in my half. Every should-fix on the order files was fixed in round 4.

### Round 6, adversarial pass 1 (board): 0 must-fix, 0 should-fix, 7 later

Source: `R6/adversarial/pass1/board/REPORT.md:3`. Outcomes: `S/ROUNDS.md:253`.

| Id | Finding | How it ended |
|---|---|---|
| L1 | U20 pins 1-2 and 7-8 are 0.67 mm apart; a bridge on 1-2 holds U20's side on (`:13-23`) | Open as a look under magnification (`S/ROUNDS.md:287`) |
| L2 | `GATE_L` pad 0.26 mm from a `+5V_L` track (`:25-30`) | Left |
| L3 | Copper under U20 against TI's guideline; the band is 3.5 mm (`:32-45`) | Left |
| L4 | D5's reference 0.351 mm from R15; C82 and PS2 text boxes overlap (`:47-53`) | Left |
| L5 | Same marking on both rounds (`:55-59`) | Left |
| L6 | `NARM` via 0.154 mm from TP40 (`:61-69`) | Bench note added (`S/ROUNDS.md:274`) |
| L7 | The form did not name U20 in the placement preview (`:71-73`) | Fixed (`R6/order/ORDER-FORM.md:49`) |

### Round 6, adversarial pass 2 (board): no must-fix, no should-fix, 7 later

Source: `R6/adversarial/pass2/board/REPORT.md:7`, `:16-22`. Outcomes: `S/ROUNDS.md:255`.

- **B2-L1 to L4, L6, L7(a) and (b):** wording or a missing evidence file. All fixed.
- **B2-L5 (later, medium):** the U20 fallback text skipped JLCPCB's pre-order and global sourcing. The text is fixed (`S/ROUNDS.md:226`), but the stock risk stays open to order day (`:299`). The report calls it "the one later item that touches the order decision".
- **B2-L7(c):** C81's reference is 0.8 mm high. Left for a next export.

From the circuit passes, touching the board:
- **GND to `GND_L` open check:** added as bench step 0 (`S/ROUNDS.md:273`).
- **U20 pins 5 and 6 both open:** still open, later (`S/ROUNDS.md:303`).
- **Q1 pins 1 and 3 bridged:** `S/ROUNDS.md:304`.

### Carried from round 4 (the copper there is unchanged)

| Finding | Rating | State | Where |
|---|---|---|---|
| A3: 0.94 mm at PS1 and PS2, 3.00 mm at U32 | later | Left | `R4/adversarial/pass2.md:28` |
| A5: 29 small texts | later | Left | `R4/adversarial/pass2.md:29` |
| A6, A7: 0.127 mm same-net gap on In2, two sliver warnings, 0.10 mm `+3V3` stub | later | Left | `R4/adversarial/pass2.md:30` |
| C3, E-L4: U1's paste over its vias | later | Left, "Still open" | `R4/adversarial/pass3.md:24`; `S/ROUNDS.md:305` |
| C4: job file copper and finish; quantity | later | Left; a mark row was added since (`R6/order/ORDER-FORM.md:46`) | `R4/adversarial/pass3.md:25`; `R4/adversarial/pass7.md:32` |
| E-L2, H-S1, H-L1: taking the rails off | later and should-fix | Text fixed; the action is at the bench | `R6/order/ORDER-FORM.md:84-89` |
| J3's "2" beside TP43 | later | Left | `R4/adversarial/pass1.md:17`; `R6/checks/TABLE.md:180` |

### Deferred to order day

- **JLCDFM** board and assembly checks on round 6's three files: `R6/order/ORDER-FORM.md:76-78`.
- **Placement preview:** D3, C5, C1's polarity and U20's pin 1; decline turning D5, D6 or D9 (`R6/order/ORDER-FORM.md:49`). The gate cannot verify C1 (`R6/order/jlc/ORDER-CHECKS.md:10`).
- **Rail sides** in the production file, with both confirm options on: `R6/order/ORDER-FORM.md:42`, `:45`.
- **Tick all 85 BOM rows:** `R6/order/ORDER-FORM.md:43`.
- **Read stock again:** `R6/order/ORDER-FORM.md:67-68`.
- **A person's look at the silkscreen:** `R6/order/ORDER-FORM.md:90-92`.
- **The paste override** still awaits the task owner's confirmation: `R6/order/jlc/ORDER-CHECKS.md:21`.

### Standing in the checks table

- **47 placement misses rated later:** `R6/checks/TABLE.md:61`, listed at `R6/checks/round6/raw/placement_gate.md:11-57`. They cover bypass distances, TVS stubs (D11's is 11.0 mm, `:18`), the buck's feedback parts and the two 5 V feeds.
- **Three rows worse than round 4:** `R6/checks/TABLE.md:194-200`. Two are crosstalk rows from a default drive; the third is the text boxes.
- **Via ring under JLCPCB's recommended value:** `R6/checks/TABLE.md:139`.

## D. What round 6's checks did not cover

### Not covered or flagged unverified

- **JLCDFM has never seen round 6's files:** `R6/README.md:61-62`; `S/ROUNDS.md:300`.
- **Neither adversarial pass fetched JLCPCB's footprint for U20 again:** `R6/adversarial/pass1/board/REPORT.md:168`; `R6/adversarial/pass2/board/REPORT.md:76`. Your library check closes this.
- **The live form** was not opened after Dec 25. Unchecked: the remark's length limit and whether rails are V-cut or tabs (`R4/adversarial/pass4.md:92-93`).
- **Reel orientation** shows only in the placement preview: `R4/part-checks/REPORT.md:398-399`.
- **The two copper slivers have no position:** `R6/adversarial/pass2/board/REPORT.md:79`.
- **The order gate was not exported again** for the checks table; it reuses the record if the hashes match: `R6/checks/README.md:44-52`.
- **The gate leaves out** tall parts, the component spacing table, silkscreen polarity marks and the plugged-via rule: `R6/out/assembly_checks/SUMMARY.md:47-50`.
- **Models use rev A's circuit values**, and the thermal list enters U20 as an optocoupler: `R6/checks/README.md:110-118`; `R6/README.md:63-65`.
- **`order_form.py`'s via count** has "three weaknesses … that this board does not trigger; no pass has looked at them since": `R4/adversarial/pass8.md:12-13`. The J1 and J2 figures are fixed strings.
- **Firmware and bring-up kit are written for rev A:** `R6/README.md:66-67`.
- **Nothing was measured on a board:** `R6/README.md:56-58`.

Zone fills are current: no pour changes area on refill, and 3 of 16 differ in vertices only (`R6/checks/TABLE.md:145-146`).

### Earlier "could not check" items that your review now answers

- **J2's flange against the board surface** (`R4/adversarial/pass3.md:130`): answered at `FR/footprints-critical/REPORT.md:186-187`.
- **SW2's contact pairs** (`R4/adversarial/pass3.md:133`): `FR/COLD-FINDINGS.md:63`.
- **J2's overhang from the maker's drawing** (`R4/adversarial/pass6.md:77`): 4.74.
- **Rotations of D3, C5, C1, D5, D6, D9 against the library** (`R4/adversarial/pass7.md:140`): `FR/COLD-FINDINGS.md:61`.

### Before choosing a verdict

- **Round 6's copper is round 4's except around U20** (`R6/adversarial/pass1/board/REPORT.md:77-90`). Every "left" item above applies to both boards, so none of them separates round 6 from round 4.
- **What is new on round 6's board side:**
  - U20's footprint, checked three ways on paper and never by JLCDFM.
  - U20's stock of 130, with no drop-in part.
  - Pass 1's L1, L2 and L4, and C81's small text.
- **Round 4 as the fallback** reopens the circuit finding B1 (`S/ROUNDS.md:299`). Its final zip was never through JLCDFM either.
- **Both loops ended** with no must-fix and no should-fix on the board side (`R6/adversarial/pass2/board/REPORT.md:7`; `R4/adversarial/pass8.md:11`).
- **Any named change means another export.** That gives a new zip hash and repeats the checks made on this zip (`S/ROUNDS.md:253`).
- **JLCPCB paused the rev A order** to ask about vias in pads (`R6/order/ORDER-FORM.md:34`). A question at order time is plausible, and the remark is there to answer it.

### Round 4's JLCDFM runs

- **Assembly check, 15:05 UTC, Dec 25** (`S/ROUNDS.md:89`):
  - All 85 BOM lines matched.
  - It "gives round 2's counts, with one fewer silkscreen warning".
  - Red results: "Lead to hole distance" at U1's four vias, connectors at the board edge, the Pico's edge pads, and J1's leads read 0.56 mm too short (called a false alarm).
- **Board check, 13:09 UTC**, on the export before the last silkscreen change (`S/ROUNDS.md:89`). It "matches round 2 except for two sharp-corner warnings and fewer silkscreen ones".
- **Neither run saw the final zip.** After the 15:05 run only the paste layer changed (`S/ROUNDS.md:91`; `R4/order/ORDER-FORM.md:71-77`; `R4/adversarial/pass5.md:21`).
- **Round 2's counts** are in the other helper's half; I did not read them.

## What I did not read or could not find

- **Skipped as instructed:** `R6/circuit-checks/`, `S/review/` and `S/round5/`. In `S/review/` I opened only two scripts that produce numbers in my half (`jlc_table.py`, `via_under_paste.py`).
- **`S/ROUNDS.md`:** only the lines cited, to resolve references.
- **Not opened:** `R4/circuit-checks/`, `R4/checks/README.md`, `R4/checks/TABLE.md`, `R4/layout/build_log.json`, and `R4/part-checks/REPORT.md` apart from sections 8 and 10.
- **Raw files:** most of `R6/checks/round6/raw/` beyond those cited, and pass 1's result files other than `via_pad.txt`.
- **Not verified:** JLCPCB's wording of the 0.35 mm rule and its same-net spacing figure.
- **Round 5's finding C-1,** which the form cites for J2's 4.7 mm, is in the other helper's half.
