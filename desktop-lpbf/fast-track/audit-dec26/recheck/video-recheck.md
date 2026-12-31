# Spot-check of the v2.2 change list for the every-step video

Wed Dec 30, 2026. A check of
[`video/every-step/v2.2-changes.md`](../../video/every-step/v2.2-changes.md) (drafted Dec 29, commit `cfe89da8`,
torques updated in `0bd091e0`) against the source files, so the v2.2 render doesn't show something wrong. The list's
own summaries were not used as evidence. Nothing was rendered, uploaded or posted.

**Sources read.** v2.1's nine `storyboard.json` files at `05e4f50d` (PR 620's branch). On this branch at `0a7d1805`:
`shop/mk-22b/README.md`, `audit-dec26/fixes/decisions.md`, `fixes.md`, `measuring-sheet.md`, `messages.md`,
`shop/out/jan4-final.csv`, `jan4-cap.md`, `frame-cut-list.md`, `shop/cut-order.md`, `day0/lso-numbers.md`,
`control/ftctl/supervisor.py`, patch 0001's test changes and `checks/pr556-grid-before-after.json`, and
`fab/out/pieces.json` for one hole count. Other branches through `git show`: PR 294's `budget-35k/bought.csv` at
`499a3a40`, audit 2's `audit-dec26/mechanical/README.md`, and round 6's `ROUNDS.md` and `round6/order/ORDER-FORM.md`
at `a7b9f3b`.

## The count

The list's count was right for the list as drafted. A parser that expands every step cell (ranges such as
1.0049-1.0067 in storyboard order) found 288 distinct beats of 894 (185 wrong, 101 check, 2 missing), no beat counted
twice, and 6 inserted beats. v2.1 has 894 beats (17, 120, 103, 195, 107, 62, 96, 105 and 89 by chapter).

After this check: **320 of 894** (199 wrong, 119 check, 2 missing). 32 beats the list had passed are now marked (table
below), and the summary and the top of the list say so.

## Entries checked: 104 table entries, plus the summary, new sections 2, 4, 6, 8, 9 and 10, and the MK-22b model row

Right as written (78): 0.0006, 0.0007, 0.0010, 0.0016, 0.0017 (rests on the Dec 29 brief, as it says); 1.0007,
1.0029, 1.0033, 1.0035, 1.0040, 1.0041, 1.0042, 1.0043, 1.0044, 1.0083, 1.0093, 1.0102, 1.0104, 1.0105-6, 1.0112,
1.0113; 2.0002, 2.0012, 2.0019, 2.0020, 2.0022, 2.0030, 2.0036, **2.0037, 2.0038, 2.0039** (MK-22b: Ø35 sleeve,
84 x 84 x 36 mm, 169 g, bore L8 + 0.03 (+0.02/0), Climax GM2C-35-B 35/57/15 mm with two M6 x 16, `MK22B-COLLAR` at
Motion $23.51, `L042` 4 in. of bar or an offcut, setups A and B), 2.0041, 2.0045-6, 2.0047, 2.0048, 2.0077, 2.0078,
2.0085, 2.0093, 2.0094; 3.0018, new after 3.0041, 3.0047, **3.0061** (collar torque 0.75-1.00 N·m set, never over
1.00-1.50, as corrected Dec 30), 3.0062-8, 3.0069, 3.0070, 3.0097, 3.0102, 3.0103, 3.0104, 3.0111, 3.0145; 4.0012,
new after 4.0012 (GPIO 5 and 6), 4.0023, 4.0028, 4.0030, 4.0058, 4.0060, new after 4.0061, 4.0074, 4.0096; 5.0003,
5.0005-6, 5.0033, 5.0040-1, 5.0055, 5.0056; 6.0019, **6.0047** (focus ladder ±8 mm, -8 to +4 reachable, `fit_focus`
within 1 mm), **6.0048** (101 of 113 crosses, 25 of 29 at 10 mm), 6.0055; 7.0014, 7.0028; 8.0024, 8.0036, 8.0041;
sections 4, 6, 9 and 10 (515 ms / 206 J, 1,015 ms / 406 J; 229 m, 218 m, 15.0 km, 32 m); the MK-22b model row.

The "CW-5200 by default" entries (1.0040, 5.0002, 5.0032, 8.0014, 8.0034, 8.0072) are fair: the carts carry
`L014` as "take this unless" and cite decision 6. The C-38 entries match `supervisor.py` and fixes.md (178 to 188
tests).

### Changed (26 entries, plus the summary and sections 2 and 8)

| Entry | What was wrong | Now |
|---|---|---|
| 1.0008 | Jan 4 list counts were stale: "26 conditional, 30 with no part named" | 29 and 35 (513 lines; eight added Dec 30, none to buy now); totals still round the same |
| 1.0039 etc. | "80/20 13, about $1,000 (held for decision 8)": those 13 lines are BUY; only the profiles `L079`, `L082` are held | Said so |
| 2.0096-7, 4.0031 | Decision 11 shown as settled ("not on this box") and its options described wrongly: the options are the station (a sixth hole or a small box beside it, recommended) or the controller's box | Both options given, marked not decided |
| 2.0075 | "Strike 'tap the housing'": it was struck at the source Dec 30 (`fab/parts.py`); the drawing keeps the old words until the next fab-pack run | Said so |
| Section 8, summary | "19 decisions": decision 20 (a lid opened mid-layer once PR 510 joins) was added Dec 29, 23:56 UTC | 20 |
| Section 2 | "33 rows": row A1 (argon shut-off) was added Dec 30 | 34 rows |
| 1.0037 | Decision 3's recommendation shown as what follows the hold (and the held lines still name a 200 mm screw and 150 mm rails) | "Recommends", not decided |
| 2.0050, 3.0083, 3.0084, 3.0099, 3.0100 | Decision 8 option a (saw the feet's tabs, four holes through pad and floor) shown as the plan | Marked as the recommended option, not decided, with option b named |
| 2.0072, 3.0112 | Decision 9's redraw shown as the plan | Marked recommended, not decided |
| 3.0107, 6.0038, 6.0039, 6.0040-2 | Decision 16 shown as decided ("Decision 16: hold both lenses...") | "Recommends, not decided"; 6.0040 adds that the firmware's 300 W limits block refuses any step above 300 W whoever approves it |
| 3.0109 | "Decision 4: a slow-release knob" read as settled | Recommended, not decided; the LSO may ask for guard-locking switches |
| 4.0027 | Decision 13's recommendation shown as the decision | The carts carry it; decision 13 not decided; the other two options named |
| 4.0072 | "Decision 14: buy both cords" | Both held; decision 14 recommends buying both |
| 6.0033 | The stop time "decides" how the half-shells lock | An input to decision 4 |
| 2.0040 | Missing the README's Dec 30 step: measure the bore again across and along the cut | Added |
| 3.0113 | Missing `G10-CROSSING` (Dec 30: as drawn the box fails its decay test at the well block's leads) | Added |
| 4.0097 | "The pallet is the only relief": a second relief (`F5-RELIEF2`) was added Dec 30, conditional on row B6 | Added |
| 6.0034 | Overclaimed the E-stop: without PR 510's ESTOP_OK input, an E-stop pressed with the heaters off and the laser unarmed is not seen (`_check_lid_estop` docstring); no decision 20 | Both added |
| 7.0056 | v2.1's "with holds on, a lid switch would hold instead" is exactly decision 20 | Added |

## v2.1 beats the list had passed: 86 sampled

Fine as they are (54): 0.0003, 1.0001, 1.0018, 1.0021, 1.0022, 1.0023, 1.0024, 1.0074, 1.0081, 1.0087, 1.0088,
1.0117, 2.0011, 2.0014, 2.0015, 2.0016, 2.0034, 2.0053, 2.0065, 2.0076, 2.0079, 2.0080, 2.0081, 2.0082, 2.0083, 2.0084,
3.0015, 3.0045, 3.0092, 3.0110, 3.0121, 4.0009, 4.0017, 4.0019, 4.0021, 4.0022, 4.0033, 4.0035, 4.0050, 4.0078,
5.0030, 5.0038, 5.0042, 5.0050, 6.0002, 6.0026, 6.0058, 6.0063, 6.0096, 7.0052, 7.0090, 8.0053, 8.0057, 8.0080.

Now marked (32):

| Beat | Mark | Why |
|---|---|---|
| 1.0072 | wrong | Shows "Headroom $787"; the plan is $5,000 to $6,500 over |
| 1.0109 | wrong | "SendCutSend's machined frame pieces land Dec 22-23": none was bought (bought.csv); its brackets are held |
| 2.0013 | wrong | Jacob posts the collimator adapter's bore on PR 504's programs; they are reference only, and MK-22b is programmed in Mastercam from the new drawing |
| 2.0018 | wrong | Xometry's five on hold since Dec 20; SendCutSend's brackets held |
| 2.0024, 2.0026, 2.0027, 2.0031, 2.0062 | wrong | "In hand about Wed Jan 6" for the Xometry pieces on hold (bought.csv: earliest ship Dec 30, "now later"); the list had marked only 1.0048 and 2.0023 for this |
| 2.0059 | wrong | MK-01 "OSH Cut, Jan 4 list": held (`L119`) |
| 2.0070 | wrong | Flat pieces "on the Jan 4 list": the head plates, MK-01, MK-02d and e are held; MK-15a, b, d dropped |
| 2.0088 | wrong | MK-17b finished Dec 18: it is reprinted for port plate S (cut order) |
| 2.0091 | wrong | "Gates the laser through an optocoupler": round 6's U20 is a TI UCC5304DWVR isolated gate driver; figures are rev A's |
| 4.0064 | wrong | Laser rear panel "read on arrival, Dec 29 - Jan 5": the laser is here; rows L3 to L6 (the list marked 4.0062 and 4.0063 but not this one) |
| 3.0093 | check | v2.1's own mismatch: narration "eight M3", panel "7 x M3"; MK-02b has eight holes |
| 1.0027, 5.0015, 2.0061 | check | The bench and its opening depend on decisions 1 and 3 |
| 2.0092, 2.0100, 4.0045 | check | Rev A render; the piston board's order and the piston kit are not recorded or are held |
| 4.0067 | check | PR 506's wire list puts the heater bus on the wrong SSR terminal (audit 6 E14); F1 doesn't fit rail C (E11) |
| 6.0008 | check | Row A1 before the first argon |
| 6.0030, 8.0044 | check | "Laser off < 500 ms" / "within 500 ms": 500 ms is IPG's typical figure; up to 515 ms, or 1,015 ms with one channel failed |
| 7.0008 | check | Chiller: decision 6 |
| 7.0029, 7.0045 | check | Audit 7 C-03 (must-fix): the scan controller refuses 298 of 500 coupon layers as committed |
| 7.0031 | check | "Transmitter not in the design": the Magnehelic reads by eye; `G6B-PRESSURE` conditional; `G10-CROSSING` |
| 7.0041, 8.0029 | check | Decision 3 recommends class H rails |
| 8.0052 | check | `MON6-TC` is now on the list as needed, and decision 5 recommends buying it either way |

## Conflicts between sources, not changed in the list

- **Motor depth.** decisions.md row 3 says the motor hangs "113 mm below" the bench top. Audit 2's README (lines
  335 and 883) and v2.1 (2.0061, 7.0090) say 157 mm. The list follows 157 mm. Decisions.md may need a look.
- **"Decision 16 settles..."** fixes.md section 4 says decision 16 "settles the lens and who approves steps above
  300 W", while decisions.md says nothing on it is decided. The list now follows decisions.md.
- **Round 6's order date.** `A8-A30-round-6` has order-by Jan 4, and its note says "on a card this week, not on
  Jan 4". The list says "on the Jan 4 list"; decision 7 says "now".
- **Hammond 1590D price.** v2.1's 4.0035 shows $27.07, and the carts have `R6-BOX` at $23.98 (Mouser). It's small and
  I left it alone.

## Not checked

The arrivals of the five parts (the brief only; no delivery dates in the repo); the Wiegmann's exact dimensions beyond a
search of audit 2's README; the MK-22b drawing PDF itself (I read the README, `checks.json` was not opened); patch
0002's tests (not run); chapters 5, 7 and 8 beat by beat (sampled by search, as the list's author did); the window's
coatings (fixes.md: audit 8's retry recommends #29-608, which no entry mentions).
