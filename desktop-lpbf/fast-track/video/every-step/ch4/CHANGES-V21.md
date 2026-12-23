# Chapter 4, Wiring and gas: v2 to v2.1 (2026-12-22)

These changes cover items 7, 8, 9 and 13 of the brief ([`../V21.md`](../V21.md)). The sources are files on PR 294's
branch at `es.BASE21` (`ef2f4339`): `shop/rubber-duck-dec18.md` (the Dec 19 review, cited below as "review §N"),
`shop/out/jan4.csv`, `bought.csv` and `budget-35k/README.md`. Two come from PR 556 at `efac29e0`: `PROTOCOL.md` §6 and
the README's §7. `build_storyboard.py` reads every v2.1 number from those files through a regex or an assert, so the
build fails if a file stops saying it.

- **Beats:** 107, up from 103. 21 carry the badge (17 "changed in v2.1", 4 "new in v2.1"), and none were removed.
  v2's order is kept and the four new beats are inserted. Later ids therefore shift: by +1 after v2 4.0026, +2 after v2
  4.0062 and +4 after v2 4.0075.
- **Pictures:** 70 of 107 beats (65 %), up from 66 of 103 (64 %). There are three new diagrams in `assets/`, drawn
  by `make_assets.py v21` (a plain `make_assets.py` run draws them too).
- **Gap banners:** 37, up from 29. Eight were added, one was replaced, one was reworded and none were removed (list
  below).

## Beat by beat

| v2 | v2.1 | | What changed, and why |
|---|---|---|---|
| 4.0002 | 4.0002 | changed | "Where this stands" is dated 2026-12-22. It has a bought row (Dec 18: five scan controller boards, the HRP-600-24, the CN708, the AO3000) and a pending row (two HDR-150-15, C3's input board), both from `bought.csv`, plus a fact saying the boards arrive Jan 4-7. Item 13. |
| 4.0003 | 4.0003 | changed | The "Now (v2.1)" column says no RTC4 or PC was bought, and the laser's row says 15 A, or 20 A only if the electrician approves a C13 cord. Items 7, 8. |
| 4.0012 | 4.0012 | changed | Adds C3, the 24DIA16 RS-485 board and its USB-RS485 adapter (about $25, ordered Dec 18, pending in `bought.csv`), and a gap banner, because PR 506 builds U10 instead. Item 13. |
| 4.0017 | 4.0017 | changed | The 12/3 SJOOW now feeds only the cabinet: the laser takes a molded C13 cord (Jan 4 list). "The PC" is gone from the narration. The clip changes from v4 ch3 408.1-433.7 s to 86.8-94.4 s (the mains gland and cord, captioned as v1 parts). The old segment showed the RTC4's plugs and a DB-25 laser cable, not the cord. Items 7, 8. |
| 4.0019 | 4.0019 | changed | The `water` cable's flow switch moves from the head's return to the laser's line, on the same X3:17 (review §5). Item 9. |
| 4.0023 | 4.0023 | changed | Now "Five boards from JLCPCB, bought Dec 18". About $580: $390 for the boards plus $190 DDP (`bought.csv`). They are due Jan 4-7, and a custom build can't be returned. Item 13. |
| 4.0024 | 4.0024 | changed | The XY2-100 cable is male to male, because A30's J2 and the head's DIGITAL IN are both female. Pairs 1/14, 2/15, 3/16, 4/17 and 6/19 (review §8). Item 9. |
| (new) | 4.0027 | new | "The head's two cables, as the review fixed them", picture `v21-head-cables.png`. The XY2-100 cable as specified, and a 12 × 20 AWG shielded power cable instead of 3 × 16 AWG. Also two reversed Schottky diodes, both rails from Q2, the POWER IN pinout, and A30's mating plugs, which were missing from every list (review §8). Item 9. |
| 4.0038 | 4.0039 | changed | Was "The RTC4: returnable insurance", now "The RTC4: a fallback, not bought". If the board misses its Jan 12 gate, a used RTC4 is bought then: about $340-400 and about a week to find and ship. That range covers PR 556's Dec 17 listing ($340) and the budget README's Dec 11 listing ($400 + $8.80). It would go in CAEDM's PC at $0 or a refurbished OptiPlex at $414.99 (`budget-35k/README.md` row 15). PR 556's option b (about $740 from Shenzhen plus a PC, about 2 weeks) is shown beside it. Item 7. |
| 4.0039 | 4.0040 | changed | Was "The Jan 12 bench gate", now "..., with no RTC4 to compare". The review gives no numeric mark, so the pass mark is PR 556's own gate (README §7, PROTOCOL §6) less the RTC4 copy. That is the wording every chapter uses, tagged source, with a fact saying "PR 556's checks, less the RTC4 copy". The frames decode cleanly with sigrok's XY2-100 decoder on a logic analyzer. A command of ±1000 moves the spot about 2.7 mm. The board reads the head's status bits (PowerOK, TempOK, PosAck), traces the calibration grid with the guide beam, and drops the gate on all three watchdog tests (pull USB, pull power, stall the firmware). PR 556's step 1 (the RTC4's frames bit for bit) is shown as dropped. Also the head on a bench lash-up by Fri Jan 15 and its eBay window, Jan 21-25 (review §8, What to do 5). If the board misses: a used RTC4, $340-400, about a week. The builder asserts every check against PR 556's files. Item 7. |
| 4.0061 | 4.0062 | changed | The laser's RS-232 needs a USB-RS232 set ($30-45, estimate), and PR 506's US232R-10 showed 0 in stock with a 34-week lead. The table's first column header is now "#", because "Core" ran into "Cabinet end". Item 9. |
| 4.0062 | 4.0063 | changed | INTERLOCK and RESET are M12-type receptacles whose coding and pin count are unknown. The two mates ($15-30 each) are bought after the rear-panel photos. Item 9. |
| (new) | 4.0064 | new | "The laser's rear panel: what plugs in", picture `v21-laser-panel.png`: the C14 inlet and its C13 cord, RS-232 and the USB set, DA-15 + BNC to A30's J3 (instead of the RTC4-era DB-25), the M12 mates and the BSPP water adapters, all read Dec 29 - Jan 5 (review §8). Items 8, 9. |
| 4.0069 | 4.0071 | changed | The narration notes that PR 500's one-line still shows 20 A while the laser's cord now asks for 15 A. A caption says the diagram predates the review: the chiller now draws 10.2 A or less, not 17.4 A (review §5). Adds a gap banner. Item 8. |
| 4.0070 | 4.0072 | changed | Was "The laser's cord and its plug", now "The laser's cord: a C13, rated 15 A". C14 inlet, so the L-com PPA00017-6FT ($31.79, 15 A 250 V, 14 AWG). PR 500's 12/3 cord with an L6-20P can't be made up with a C13, so the $24 plug may go unused. Either a 15 A two-pole breaker with an L6-15R, or the electrician's written OK for a 15 A cord set on 20 A. The cord goes on the card the day Facilities names the receptacle. The 208 V facts stay: the second leg lands on N, both are live, label it 1/N/PE, and read IPG's manual first (review §8). Item 8. |
| 4.0071 | 4.0073 | changed | The "Sensors" card now includes the cooling string. Item 9. |
| 4.0072 | 4.0074 | changed | The AO3000 was bought Dec 18 (about $660, due Dec 23-30), and the OX-6 is on the Jan 4 list at $553.50. The tag column is merged into the instrument column, because the narrow tag column overlapped it. Item 13. |
| (new) | 4.0078 | new | "The cooling string: WATER_OK, on the laser's line", picture `v21-cooling-string.png`. The chiller's alarm contact (NO + NC, < 5 A, < 300 V) is in series with the Gems FS-380 0.5 gpm switch, now in the laser's line after the head's tee. The booster's Digital Loggers relay is fed from that loop, so a low tank stops the booster (review §5). Neither chiller is bought: order by Wed Jan 6 (chapter 5 has the pick). Item 9. |
| (new) | 4.0079 | new | "The dump's flow switch: on the tap line", same picture. L11 (about 3 L/min) goes on the dump's tap line, wired to a spare input of C3's 16-input board for ftctl's S2 mode. Until ftctl reads it, read the dump's flow at each power step. The laser's rotameter reads ≥ 3.5 L/min at start (review §5, §6 row 6). Item 9. |
| 4.0100 | 4.0104 | changed | New first row: the base after the Dec 18 buys (Dec 19), $34,213 now and $787 under the cap (`budget-35k/README.md`). Item 13. |
| 4.0101 | 4.0105 | changed | The open list is rewritten (nine rows): the laser's rear panel, Facilities' breaker, the bench gate with no RTC4, the midpoint earth bond and C3 or U10, and the chiller's alarm on power loss. Item 13. |
| 4.0103 | 4.0107 | (kept) | The closing card names the chiller only as chapter 5's topic, not as a pick, so it is unchanged. |

## Gap banners

- **Added (8):**
  - 4.0012: "Base and PR 506 disagree: C3's RS-485 input board was ordered Dec 18; PR 506 builds U10 instead"
  - 4.0027: "Not stated: the ±15 V midpoint's earth bond (decide in PR 506 before the head's cable is made)"
  - 4.0039: "Only the board can drive the head: no RTC4 or PC was bought (review §8; budget-35k row 15)"
  - 4.0063: "Open on arrival: the INTERLOCK and RESET M12 receptacles' coding and pin count (review §8)"
  - 4.0064: "Open on arrival: the laser's RS-232 gender and the M12 receptacles' coding"
  - 4.0071: "Open with Facilities: the 208 V circuit's date, and a 15 A or 20 A breaker (the C13 cord)"
  - 4.0078: "Not bought: the chiller (order by Wed Jan 6; chapter 5): does its alarm contact open on power loss?"
  - 4.0079: "Not written: ftctl reading the dump's flow switch (until then, read the flow at each power step)"
- **Replaced (1):** 4.0072, v2's 4.0070. The old banner was "Base and PR 500 disagree: a 15 A or 20 A two-pole
  breaker (the newer PR 500 says 20 A)". The new one is "Open with Facilities: a 15 A two-pole + L6-15R, or the
  electrician's OK for a 15 A cord on 20 A". The review settles that disagreement: the C13 cord limits the circuit to
  15 A unless the electrician approves 20 A.
- **Reworded (1):** 4.0040, v2's 4.0039. It is now "Unverified until Jan 12: the board's bench gate, now with no RTC4
  to compare (PR 561, CTL-35)".
- **Removed:** none.

## Checks

- `es.py check 4`: no problems or warnings.
- `qa_v2.py 4`: 0 problems. No narration price over $1,000 is off the $500 grid. The four "Windows PC" beats (4.0003, 4.0021, 4.0022, 4.0039) each say it was replaced or is an unbought fallback. The recirculation beat (4.0081) says it waits.
- **Loop R, checked against chapters 1 and 8.** The cooling beats (4.0019, 4.0078, 4.0079) and the picture say the same thing. The laser is on the chiller's line behind the Procon booster. The FS-380 is on the laser's line in series with the chiller's alarm contact on WATER_OK. The booster's motor is on the Digital Loggers relay, which runs only while that contact is closed. The head is on its own branch. The dump runs on tap water (20 psi regulator, vacuum breaker, 2.84 L/min or more above 200 W). No chiller is bought. PR 500's one-line (4.0071) still draws the CW-6000DN's 17.4 A, so its caption now flags that.

## Where the sources disagree, and what was not changed

- **The RTC4 fallback's lead time.** `budget-35k/README.md` row 15 says about a week to find and ship a used card.
  PR 556's option b says about $740 from Shenzhen plus a PC, about 2 weeks. Beat 4.0039 shows both.
- **C3 or U10.** The base ordered the 24DIA16 RS-485 board on Dec 18, while PR 506 builds U10, its own opto board.
  This is a gap banner on 4.0012 and a row in 4.0105.
- **EKSMA-era dump wiring.** None is left in this chapter's builder. ftctl's `config.py`, which is still EKSMA
  (review §6 row 10), belongs to ftctl, not to this chapter's wiring.
- **Table columns.** `es.py` sizes table columns by text length, so a narrow first column ("Core", "Tag") runs into
  the next one. The two changed beats were worked around in the builder. Two unchanged tables still show it: the
  station cable table (4.0052, v2's 4.0051) and the pressure transmitters (4.0077, v2's 4.0075). Fixing that belongs
  in `es.py`, not here.
