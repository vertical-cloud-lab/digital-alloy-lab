# BYU-built recoater: build, tests and the Zaber decision (draft, Dec 19, 2026)

A draft for the people named to confirm, built on the base branch's shop plan
([`shop/break-plan.md`](../../shop/break-plan.md), scenario C, expected hours). Nothing here is booked or ordered.
The machine hours are this plan's estimates (expected; low about 0.6 times, high about 1.5 times).

**These dates are route C, the January bake-off** ([README](README.md#recommendation)). It runs only if about $930 of
the cap is cleared by Mon Dec 21 ([`out/cost.md`](out/cost.md)). On route B, the default, only the Zaber's own T0 and
T1 stay in December and January. The BYU build follows the same sequence after first coupons (about Jan 28 on), with
the parts ordered through ME Orders.

## The dates

| Date | What | Who |
|---|---|---|
| Sat Dec 19 - Mon Dec 21 | Choose the route (the [README](README.md#recommendation)). Route C: order `bom.csv`'s `now` lines and the lean `tool` lines on the card. Route B: only the indicator (the iGaging 35-A67-25), for the Zaber's T1 | Sterling |
| Mon Dec 21 - Tue Dec 22 | Add the recoater's channel to the piston and hopper board before its JLC order (about Dec 22): STEP, DIR, ENA (a second SN74ACT126, or its spare channel plus two), ALM, and the two switch inputs. Otherwise the recoater runs from a bare Pico 2, as in the bench tests | the board's owner |
| Tue Dec 22 - Wed Dec 30 | Parts arrive (in-stock US orders, if 350 EB takes in packages; Mon Jan 4 if not) | Audrey (receiving) |
| Wed Dec 23 | If the SFU1610 kit hasn't shipped, buy the SFU1204 kit (`bom.csv` F01, the drawn fallback) | Sterling |
| Dec 28 - Jan 5 | Measure the screw's journals; set `SCREW_EXTRA` (and the option) in `cad/byu_recoater.py`, then run `python byu_recoater.py`, `python fit_check.py` and `python drawings.py`. CAM for the made parts (about 6 h) | Audrey (CAM), Brandon reviews |
| Tue Dec 29 - Wed Dec 30 | The Zaber lands: photos, serial number, box kept; T0 and its T1 at 26/26 mm/s if the indicator, the 48 V supply (C5) and the X-USBDC are in; otherwise the day the X-USBDC lands (Zaber's holiday notice may hold it to about Jan 8-13, estimate); its acceptance by Wed Jan 13 at the latest | Josh, Audrey |
| Mon Jan 4 | The deck MK-01 goes to OSH Cut with the base plan's order: add this module's ten M5 holes to its DXF first, whichever route, so they come cut and tapped (the base branch's `shop/rubber-duck-dec18.md` asks for it; added later, about 1.5-2.5 h back on the VF-4, its estimate) | whoever sends the Jan 4 order |
| Wed Jan 6 - Mon Jan 11 | Made parts in 117 EB, in the hours the shop plan leaves free (below) | one of Jacob, Carl or Gage (the plan's open slot); Ronnie on Fri Jan 8 |
| Fri Jan 8 | T1b's early seat check, once MK-43 is made (about 1 h): the carriage on the bench, the Ø40 arm and a hopper with its vibration motor; 20 doses read at the blade, 3,000 more unattended, then 20 read again. If the seat doesn't come back within T1's marks, or moves more than 5 µm, Sterling stops the BYU route that day and the Zaber stays | Ronnie |
| Tue Jan 12 | Bench (rails cut, covers bent, wipers and lips cut), the seal check on a pot, assembly | Ronnie and the helper |
| Wed Jan 13 | Alignment and PFPE; T0 again; T1 on the BYU stage, `byu-40` and `byu-26`; T1b with its dosing run (1 h) | Ronnie and the helper |
| Thu Jan 14 - Fri Jan 15 | T2, 3,000 strokes in two sessions (AlSi10Mg if EHS has cleared it, else the surrogate); T1 after T2 on Friday | Ronnie and the helper |
| Mon Jan 18 | MLK Day, a BYU holiday (to confirm) | - |
| Tue Jan 19 | T3: the module goes into FT-1's box as its recoater (the two left-wall holes drilled), and its purge is logged against FT-0's of Jan 13 (run A) | Chris, Josh |
| Wed Jan 20 | Decision sheet filled in from `tests/report/report.md`; the eBay return opened if the BYU stage passed every test | Sterling, Brandon reviews |
| Fri Jan 22 | The last day to open any return on the Zaber (the base branch's `shop/rubber-duck-dec18.md`, section 7) | Sterling |
| about Fri Jan 29 | The return window closes (30 days from delivery: read the date off the order) | - |

If the helper can't come, Ronnie alone takes about four more working days (the machines are free; the hours are the
limit). The decision then lands about Tue Jan 26, still inside the window but with less margin for a rerun. With a
second helper the parts are done by Fri Jan 8 and the tests gain a day of slack.

## Shop hours in January

The shop plan books the three Haas machines on Jan 6-8 (ST-25Y 3.7 + 4.1 h, DM-1 2.6 + 2.4 + 1.1 h, VF-4 7.0 + 4.5 h)
and caps each at 7 h a day (5.5 h on Tuesdays). The recoater uses only what is left:

| Part | Machine | Stock | Expected (h) | When |
|---|---|---|---:|---|
| MK-44 nut block | DM-1 | 6061 block | 1.0 | Wed Jan 6 (DM-1 has 4.4 h free) |
| MK-44b sensor holder bar (M8 taps, slit clamps) | DM-1 | 304, 8 x 10 mm | 1.0 | Wed Jan 6 |
| MK-47 Ø40 arm (with its three ball seats) | DM-1 | 6061, 8 mm | 1.0 | Wed Jan 6 |
| MK-48 wall seal housing (bearing and seal bores, M36 x 1.5, the O-ring groove) | ST-25Y | 303, Ø3 in. | 2.5 | Thu Jan 7 (ST-25Y has 2.9 h free) |
| MK-48n backing nut, the four standoffs | ST-25Y | 303 offcut, 6061 rod | 1.0 | Fri Jan 8 |
| MK-41 rail plate (416: faces, the rails' shoulders, 16 M3 and 5 M4 taps, slots) | VF-4 | 416 sheet, 1/2 in. | 3.0 | Fri Jan 8 (VF-4 free all day) |
| Four magnet strikers, 16 x 16 x 3 mm, sawn from MK-41's offcut and faced | DM-1 | 416 offcut | 0.5 | Fri Jan 8 |
| MK-43 carriage (two setups, reamed pin holes, magnet taps) | DM-1 | 6061 block | 2.0 | Fri Jan 8 (DM-1 has 5.9 h free) |
| MK-48m motor plate | DM-1 | 6061, 1/4 in. | 1.0 | Fri Jan 8 |
| MK-40 base plate (counterbores, x-slots) | VF-4 | 6061, 1/4 in. | 1.5 | Thu Jan 7 (VF-4 has 2.5 h free) |
| MK-42a/b end plates (and MK-42d if `SCREW_EXTRA` > 0) | VF-4 | 6061, 1/2 in., faced to 10 mm | 1.5 | Fri Jan 8 |
| MK-46 T3 arm (foot, riser, arm, gusset, ball seats) | VF-4 | 6061 block | 2.5 | Mon Jan 11 |
| **Machines** | | | **18.5** | low 11, high 27 |
| Covers MK-49a/b and the blank flange (shear, Titan 25T brake), wiper retainers, flags; the seal shaft cut to 93 mm with an abrasive wheel (it is hardened) | bench | 304 and 430 sheet, 420 shaft | 2.3 | Mon Jan 11 (the helper), Tue Jan 12 |
| Rails cut to 214.5 mm (abrasive saw), deburr, check every tap | bench | | 1.0 | Tue Jan 12 |
| FKM wipers and bumpers, PTFE lips: cut with a knife, not the laser (FKM and PTFE give off HF and other toxic fumes when lasered) | bench | | 0.5 | Tue Jan 12 |
| Seal check on a pot | bench | | 1.0 | Tue Jan 12 |
| Assembly, alignment (rails against their shoulders, the screw parallel to them within 0.05 mm), flush and PFPE, sensors and their flags | bench | | 4.0 | Tue Jan 12 - Wed Jan 13 |
| Two holes in the box's left wall (Ø40 and Ø12), the purge branch | bench | | 1.5 | Tue Jan 19, with T3 |
| **Bench** | | | **10.3** | |
| CAM (before the shop opens) | remote | | 6.0 | Dec 28 - Jan 5 |

That is about 35 h of people's time before the tests and about 22.5 h of tests (T0 1 h, T1 5 h, T1b 2 h, T2 6 h at
the bench's 104 mm/s return, about 8 h at 40 mm/s; T1 again 2.5 h, T3 4 h, seal check 1 h, decision 1 h). The base
plan's assembly days are untouched: the recoater's machine hours sit in the gaps, and its people are the plan's open
slot and Ronnie's free days (Jan 8, Jan 12-15).

**To take hours off January:** SendCutSend could cut MK-40, MK-42a/b, MK-47 and MK-48m from the DXFs
(`cad/drawings/`), ordered Dec 21 and in hand about Jan 4, which saves about 4 h of machine time. It also adds cost
under the cap, so it isn't in `bom.csv`.

## What it moves

- **First tracks (about Thu Jan 14): nothing.** FT-0 doesn't use the recoater, and the recoater's machine hours and
  people sit outside FT-0's.
- **First coupons (about Tue Jan 26 - Wed Jan 27 with the used Zaber, PR 484 section 2): 0-1 working day.**
  - If the BYU stage passes, it is already in FT-1's box after T3 on Jan 19. It needs about half a day to commission
    as ftctl's second step/direction axis (the piston's backend), so first coupons slip by 0-1 day.
  - If it fails, the Zaber goes into its drawn place on Jan 20, in the slot the plan already gives it.
  - If T3 can't have FT-1's box on Jan 19 because FT-1's own assembly needs it, T3 waits a day.
- **The Zaber stays clean and returnable throughout:** no powder near it and nothing changed on it
  ([`tests/README.md`](tests/README.md#rules-for-every-test)).
