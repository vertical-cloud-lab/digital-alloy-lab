# Second check of the correction 23 rewrites (817f7f07 to 2bd8d460)

**Where this file comes from.** Written by a helper agent in the retry session (about 03:43 to 03:48 UTC on Dec
29), started cold on only the rewrites of correction 23 (commit 2bd8d460) and on the matching passages of the draft
final comment, with an 11-minute limit. It is the helper's text, unedited except for this note. I checked its
evidence against the files (P-06a §9.2, P-06b §5 step 2, P-06f §5 and §6 at 59cf1d8; `GAS.md` at 2837a3a) and
applied all six rows, mostly in its own wording (the README's correction 24, and the final comment). Nobody has
checked those last edits.

**Verdict.** Two rewrites still need fixing before anyone follows them. The relief survey no longer says to wear eyewear, and the vacuum-box fallback gives a person a task to do while the room's oxygen is low. The F1 test-switch steps fall short of P-06b §5. The numbers hold.

| # | Where | Problem | Evidence | Exact replacement wording | Rating |
|---|---|---|---|---|---|
| 1 | Enclosure item 1 (README about line 1244): "Until the survey at a power has passed, treat every powder scan at that power or above as Class 4" | The rewrite dropped correction 22's "Eyewear stays on for the whole survey". The eyewear rule now covers only *powder* scans. The relief survey is a scan on a bare plate with the pallet propped open, so once the dump's check has passed, nothing tells people to wear eyewear for it. The comment's item 3 still says "the eyewear on". | README item 2: "An open port bore is not Class 1 ... 8 times the limit". `day0/safety-equipment.md` §1 drops the eyewear once the check passes (lines 57-59, 499a3a4). 06d §2 rule 4 (59cf1d8). | "Until the survey at a power has passed, treat every powder scan at that power or above, and every scan with the relief's pallet propped open at any power, as Class 4: everyone in the powder enclosure wears the eyewear ..." | **unsafe** (by omission), and inconsistent with the comment |
| 2 | F5: "If argon can't be used (the room's oxygen is low), open the vent only once the plate is under 60 °C, and keep hands off the lid" | Low room oxygen means leave the room. This sentence instead gives a person a job at the machine. | P-06a §9.2 step 1 (59cf1d8): "Leave the room. Don't go back in to shut anything." P-08c row 4: "leave ... Don't: go back in to shut a valve". | "If argon can't be used (the cylinder is empty, or closed for a lockout), open the vent only once the plate is under 60 °C, and keep hands off the lid while it equalizes. If the room's oxygen is low, leave the room (P-06a §9.2): the sealed box can wait." | **unsafe** |
| 3 | F1 fix 2, the one-loop timing | (a) After the switch comes out, the text asks only for the proof test. P-06b §5 step 2 asks, after work on the chain, for the drop to be timed again with both loops and for the emission light check. (b) The timing needs E1 on, so it can't be done under lockout. The text doesn't say to release the lockout between fitting the switch and timing. (c) It doesn't say what to do if the switch was wired across the loop (which is a jumper). | P-06b §5 step 2. P-06f §6: "the laser's disconnect (E1) stays locked through every test". P-06f §5 step 3: argon closed and bled before E2 is locked. | "... fitted under P-06f's lockout for work on the chain (E1 and E2, the argon closed and bled first, the LSO told), and the lockout released (§5 step 9) before the timing. If PS Active doesn't drop when the test switch opens, stop: the switch isn't in series. Lock out and remove it. After removal: the proof test, the drop timed with both loops, and the emission light's check (P-06b §5 step 2)." | inconsistent |
| 4 | F11: "Or size it at the regulator's setting and add a relief after the regulator, as the argon line has" | With a relief fitted, the orifice caps the flow at the relief's set pressure, not at the regulator's. Also, "a fraction of a bar" (100 to 250 mbar) is still more than the box should see. | `GAS.md` line 18 (2837a3a): the argon line's cap of 119 std L/min is figured at the 40 psig relief. At 30 psig the flow is 96.7 (fault row 32). | "Or add a relief after the regulator, as the argon line has, and size the orifice at the relief's set pressure." Add: "Either way, and with the pump too, the pallet is the only pressure limit." | wrong fact |
| 5 | F6: "a switch on the ±15 V outside the cabinet"; "firmware that ... freezes one axis" | A switch that breaks only one rail would test a different fault, and that fault may harm the head. I have not read SCANLAB's manual on this. A frozen position is a valid command, not a fault. | `make_wiring.py`: both HDR-150-15 supplies are on Q2. | "a two-pole switch outside the cabinet that drops both rails at once"; "firmware that stops the clock or one axis's data while the head runs" | small |
| 6 | Comment item 11 | Says "Nine cautions" but lists eight. The README counts the survey and the shim separately. The comment's F6 and F11 otherwise match the README. Item 3's eyewear wording is covered in row 1. | Correction 22's list (README lines 183-192). | "the light survey and its shim (item 3)" | small |

Nothing found for these:
- **"The key out of the chain's key switch."** It agrees with P-06a line 41, 06d §2 rule 5 and P-06f §6.
- **No hand bulb.** Check 6, the third bullet, correction 20 and the comment agree.
- **The numbers.** 23.5 L × 103/857 = 2.8 L. The dwell is 2 L/min (`GAS.md` line 55), which is 2.4 to 2.5 L/min at the box, so the box refills in 66 to 71 s ("about a minute" is right). 0.4 mm passes 8.5 to 9.2 std L/min of air at 100 psig in Provo (Cd 0.8), so 10 L/min needs about 0.43 mm; 0.4 mm errs low, which is the safe side. 775.2/189.1 = 4.1, and the flow is choked at both pressures (0.45 < 0.53).
- **Survey at each power.** It agrees with day 0 §1 and 06d rule 4, apart from row 1.
- **Series switch.** It defeats nothing, provided it really is in series (row 3c).

## Not reached
- Whether `ftctl` can open the dwell valve G-02 outside a build, which the argon refill needs.
- IPG's manual: whether opening a single loop latches a fault, and whether the guide laser lights with the loops open.
- SCANLAB's manual on losing a single rail.
- Whether the bought key switch releases its key only in OFF.
- The compressor's own relief setting. The line could exceed 100 psi if its pressure switch fails.
- Whether P-08b §9's management of change covers a temporary test switch.
