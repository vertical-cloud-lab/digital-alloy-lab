# Chapter 6, v2 to v2.1

Chapter 6 (testing and commissioning) brought up to date with the Dec 18 purchases (`budget-35k/bought.csv`), the
Jan 4 list (`shop/out/jan4.csv`) and the Dec 19 review (`shop/rubber-duck-dec18.md`, "the review"), all read at
`es.BASE21` (PR 294's branch, `ef2f4339`). Every edit is in `build_storyboard.py`, which also redraws
`assets/calendar.png`, `assets/tilt-sign.png` and the new `assets/s2-setup.png`.

v2: 94 beats, about 32.1 min. v2.1: 96 beats, about 35.6 min. No beat removed, v2's order kept. Two beats are new and
27 are changed; each carries `"v21"`.

The dates now come from the review's middle case (§1, a model: Sterling approves the Jan 4 list Mon Jan 4 and the
office places it Tue Jan 5): S1 checks Jan 21, S2 full power Jan 25, FT-0 first tracks Jan 28, FT-1 first coupons
Feb 8. The return windows come from §7-9, and the bench gate (Jan 12) and the head's lash-up (by Fri Jan 15) from §1
and §8.

## Beats

| v2 | v2.1 | What changed | Why (source) |
|---|---|---|---|
| 6.0003 | 6.0003 | Since v1: scan path "no RTC4 bought (fallback)", cooling "loop R: laser chiller; dump on tap water", and a v2.1 fact | `bought.csv`; review §5 |
| 6.0005 | 6.0005 | Calendar redrawn: head lands and ±15 V check, board bench and gate, head driven from the board, O₂ analyzer room air then argon, used Zaber accepted by Jan 8, laser lands to S2 full power, S1, FT-0, FT-1. The vertical and flat bar rows are dropped (not re-dated); narration to match | review §1, §7-9; PR 556 |
| 6.0008 | 6.0008 | EHS: first argon Jan 19, when G1b (the regulator and rotameter) lands (was PR 563's Jan 7); room O₂ monitor on the Jan 4 list, $554 (was "bought now") | review §1 ("the gas panel waits until Jan 19"); `jan4.csv`; `order-now-cap.csv` at BASE21 |
| 6.0011 | 6.0011 | People gates: purchasing is "Dec 18 buys done; the Jan 4 list, Jan 4-5"; the LSO's gate closes at S2's full power (Jan 25), EHS's argon gate Jan 19 | review §1; `bought.csv` |
| 6.0012 | 6.0012 | Scan path: no RTC4 or PC bought; they come only if the gate fails (replaces "Windows PC") | `bought.csv`; review §1 |
| 6.0016 | 6.0016 | Bring-up: "Status bits" (PowerOK, TempOK, PosAck) replaces "Matching the RTC4" | PR 556 `control/xy2-100/PROTOCOL.md` §6 |
| 6.0019 | 6.0019 | Was "The RTC4, tested once in a borrowed PC"; now "The used head, tested in its window": lands Dec 22-26, a lash-up (DIN rail, 2 × HDR-150-15, Q2, a 5-15P cord), driven from the board by Fri Jan 15, window Jan 21-25 | review §8, §9; `bought.csv` |
| 6.0020 | 6.0020 | The Jan 12 bench gate: PR 556's checks less the RTC4 copy (sigrok's XY2-100 decoder, ±1000 → about 2.7 mm, status bits, the guide-beam grid, three watchdog tests). On a miss: a used RTC4, about $340-400 and a week, with CAEDM's PC or the $414.99 OptiPlex | PR 556 README "The gate, Jan 12" and PROTOCOL.md §6 at `efac29e`; the review gives no number (coordinator's wording) |
| 6.0022 | 6.0022 | Laser arrives: lands Dec 28-30, or Jan 4; OCO's window Jan 27-30, or about Feb 3 if it lands Jan 4 | review §9 |
| 6.0025 | 6.0025 | The 2003 head on the bench: narration says it lands Dec 22-26 | review §9 |
| 6.0029 | 6.0029 | Protective earth: bonding kit on the Jan 4 list, $222 (was "bought now") | `jan4.csv` |
| 6.0034 | 6.0034 | Safe states: room O₂ monitor on the Jan 4 list, $554, in hand Jan 11 (middle) or Jan 12 (high) | `jan4.csv` |
| 6.0038 | 6.0038 | Was "S2: into the water-cooled dump"; now "S2: into the Kentek dump", with ch3's `dump-stack.png`: the ABD-2CNP (bought Dec 18), its 150 W/cm² limit, the lens if the beam is parked, 26.6 mm spot at 400 W | `bought.csv` L9; review §6 |
| | 6.0039 (new) | "S2's power steps: parked or circling" (`assets/s2-setup.png`): the two S2 setups and what both need | review §6 (What to do 5, settled Wed Dec 30); PR 505, PR 508 |
| 6.0039 | 6.0040 | First emission: a 5-10 W burn check on thermal paper before 50 W; S2 full power about Jan 25 (middle case) | review §6, §1 |
| 6.0040 | 6.0041 | Calorimetry: tap water at 2.84 L/min or more above 200 W, about 2.0 K at 400 W; "Reads low" fact (9-12 % with the slide in) | review §5, §6; PR 508 |
| 6.0043 | 6.0044 | Was "Cooling: the chiller"; now "Cooling: loop R, commissioned before S2" (about Jan 13-15): a 9-row commissioning list; the chiller isn't bought (the CW-6000DN was ruled out Dec 18); log a CW-5200 at S2 | review §5; `budget-35k/README.md` at BASE21; PR 510 |
| 6.0045 | 6.0046 | Why back reflection: "Until tilted: lines ≥ 30 mm from the axis, ≤ 0.9 W" | review §2 |
| 6.0050 | 6.0051 | Was "Only if fitted: the head tilt's sign"; now "The head tilt's sign, before it is used": planned 1.5°, right way +1.31 mm at a 50 mm card, fitted by FT-0 in the box (about Jan 26); `tilt-sign.png` redrawn | review §2 |
| 6.0051 | 6.0052 | Back-reflection test: "Blasted plate: may not exist" | review §3 |
| 6.0055 | 6.0056 | Trace analyzer: "bought Dec 18, used, $660" (was "bought now, $650") | `bought.csv` G5 |
| 6.0059 | 6.0060 | Once-through argon: regulator and rotameter (G1b) on the Jan 4 list, $362 (was "bought now") | `jan4.csv`; review §1 |
| 6.0066 | 6.0067 | Rung 1: until the tilt, lines above 50 W go on the back half (y ≥ 0) | review §2; `process/README.md` §2.2 |
| 6.0070 | 6.0071 | Rung 2: same | same |
| 6.0085 | 6.0086 | Rung 4: date Feb 8 (middle case) | review §1 |
| 6.0089 | 6.0090 | Judging the coupons: date Feb 8 | review §1 |
| 6.0090 | 6.0091 | Vertical bars: "after Feb 8's coupons: not re-dated" | PR 562's bar dates predate the review |
| 6.0091 | 6.0092 | Flat bars: "after the vertical bars: not re-dated" | same |
| | 6.0095 (new) | "Gaps v2.1 added": 9 rows | brief |

## Gap banners

Added (8): the ±15 V bench supply, not recorded (6.0019); no RTC4 capture to compare (6.0020); S2's setup not settled
until Wed Dec 30 (6.0039); the IPG back-reflection questions, not sent (6.0040, moved from 6.0038); PR 508's 2 L/min
calorimetry (6.0041); no blast cabinet (6.0046); rungs 1 and 2 not re-laid for y ≥ 0 (6.0067, 6.0071).

Replaced (4):

- 6.0038: the IPG question (moved to 6.0040) makes way for "ftctl's S2 field, still set by the EKSMA's Ø66.3 mouth"
  (review §6).
- 6.0044: the dew point sensor's banner gives way to "Not bought: the chiller". The dew point stays as a fact ("2 K;
  sensor later").
- 6.0051: "Proposed, not built: the 1° head tilt" becomes "Not drawn: the 1.5° tilt's mount" (review §2).
- 6.0052: the ramp's steps banner now adds that the blasted plate may not exist (review §3).

Removed: none.

## New and changed assets

- `assets/s2-setup.png`: new.
- `assets/calendar.png`: new rows, dates and footer.
- `assets/tilt-sign.png`: "right way: d + 1.31 mm at 1.5°".
- 6.0038 shows `../ch3/assets/dump-stack.png` by its repo path.

## Left as is, or open

- **The bench gate's mark.** The review gives no number for it. The stand-in is PR 556's own gate, less the RTC4
  copy (the coordinator's wording), tagged source.
- **First argon.** PR 563 (`shop/returns.csv`, G5) still says "argon Jan 7". The review has G1b in Jan 19, and the
  room monitor (S4) is on the Jan 4 list, in hand Jan 11-12. The chapter uses Jan 19, which is 3-10 days inside the
  analyzer's Jan 22-29 window.
- **Rung programs.** They aren't re-laid for y ≥ 0 (`process/README.md` §2.2).
- **Bar dates.** PR 562's vertical and flat bar dates predate the review and aren't re-dated.
- **Calorimetry.** The chart and marks are still PR 508's, at 2 L/min.
- **The wrong-sign return at 1°.** It is 10.3 W in review §2 and 12 W in README §3.2, so the chapter shows
  "10-12 W".
- **The ruled-out chiller.** The CW-6000DN is TEYU's model. The budget README at BASE21 calls it "Cloudray's", after
  the dealer, and the narration follows that.

## After the merge (cross-chapter QA)

- The narration of the beats v2.1 changed spells months out (Kokoro read "Jan 12" as a name); v2's own beats keep theirs.
- 6.0039: Kentek's limit is said as 150 watts per square centimeter, and "06d" as "rule zero-six-D" (es.py read it as "06 day").
- 6.0040: "comes, in the middle case, about January 25", so "25 in" isn't read as inches.
