# P-07b Powder spill response

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 2:42:56 (beat 7.0017): "Not written: FT-1's spill response (PR 266's fire
> steps: E-stop, leave, call 911)". It builds on those steps, PR 266's [`safety.md`](../../safety.md) §12 item 9.
> Reviewers: EHS (the size limit for a spill a user cleans up, the waste, questions EHS-S1 to EHS-S3).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

**Post a one-page copy of §1 and §2 by the machine** (in the S11 holder with the SOP).

## 1. First: is anything burning?

Signs: smoke, glow, sparks, a hot spot, a crackling sound, or heat from a pile of powder or a filter.

**If yes, it is a metal fire. Follow PR 266's fire steps** (`safety.md` §12 item 9, *source*):

1. **Press the E-stop** (it cuts the laser in hardware; the heaters drop with the safe stop).
2. **Leave,** and get everyone out of CB 154. Close the door behind you.
3. **Call 911.** Tell the dispatcher: aluminum powder, argon cylinders and a Class 4 laser (inside a closed machine)
   are in the room.
4. **Never use water, CO₂ or compressed air on a metal fire.** Water on hot aluminum gives off hydrogen; CO₂ and air
   jets scatter the powder.
5. A small fire may be fought **only by a person trained on the Class D extinguisher** (S3: the room's own Amerex
   B570, in CB 154 since February 2026, issue 126), or smothered with the Class D agent or dry sand from the spill kit
   (S19), poured gently from close by so it doesn't scatter the powder. If it doesn't go out at once, leave.
   The B570 covers the bench if it hangs within 75 ft of travel (NFPA 10; *source*: `budget-35k/README.md` cut 8).
   *Gap*: no record says it is wall-mounted yet (`pareto/byu-built/inventory.csv`).
6. **Report any extinguisher use** to BYU Risk Management (*source*: `safety.md` §12 item 9), and follow
   [P-08c](08c-incident-plan.md) (the incident plan). FT-1 stays locked out until EHS clears it.

## 2. No fire: how big is the spill?

| Kind | What it is | Who cleans it |
|---|---|---|
| **Small** | Up to about 200 g (*estimate*: about a T3 hopper load, 164 g, *source* README §3.3), on a hard, dry surface you can reach, and you are trained and comfortable doing it | the person who spilled it, with a second person told (§3) |
| **Large** | More than about 200 g, a dropped and opened lot can, powder in a gap, a cable tray, under a bench or in a floor drain, or any spill you're unsure of | nobody alone: close the cans, keep people out, call EHS (§4) |
| **Fines** | Anything from the HEPA, the exhaust line, the box's walls before the slow vent, or a sieve pan: dark, very fine dust | treat as large; never sweep it dry in air (§5) |
| **On a person** | On skin, clothes or in the eyes | §6 |

## 3. Small spill: steps

1. **Stop.** Don't walk through it. Keep others back. Close any open powder can.
2. **No air movement:** no compressed air, no fans pointed at it, don't shake out cloths.
3. **Remove ignition sources nearby:** no hot work; switch off the laser key if the spill is at the machine; keep the
   hot plate covered and switched off if it is near.
4. **Put on the powder PPE** ([P-07a](07a-hopper-fill.md) §2): FR coat, nitrile gloves and the full-face respirator
   (no separate goggles under a full facepiece).
5. **Sweep gently** with the horsehair brush into the bronze dustpan (S19), slowly, keeping the brush low so no
   cloud forms. Tip it into a 1 gal steel can (S21) and close the lid.
6. **What's left:** damp wipes only (step 7) until the lab's Nilfisk CFM 118EXP (S20) passes both its checks: a
   nameplate showing Class II Div 1 Group E, and Nilfisk's acceptance of AlSi10Mg in writing (`budget-35k/README.md`
   cut 3; question EHS-P5). After that, the Nilfisk may take what the brush leaves.
7. **Wipe the surface with damp wipes, not wet ones** (*source*: beat 7.0066): water on aluminum fines gives off
   hydrogen, 1.25 L per gram of aluminum (*source*: `safety.md` §7.2). Wipes go in the same can.
8. **Label the can:** "Aluminum powder spill: alloy, lot, date, about how many grams; not passivated". Swept-up
   powder is **waste**, never returned to a lot. It goes to [P-07h](07h-fines-waste.md).
9. **Log it** in the build log and the powder log (mass out of the lot), with the area covered and how thick the layer
   was, by eye (PR 266's SOP outline: "spills: layer thickness recorded", *source* `safety.md` §12 item 5).

Inside FT-1's box, with the lid open, a pinch of powder on the deck is not a spill: brush it into the recovered can
([P-07a](07a-hopper-fill.md) §5.7). Anything more is a small spill, and the swept powder is waste.

## 4. Large spill: steps

1. Close every open can. Switch the laser key off. Don't sweep.
2. Keep everyone out of the area; put a sign on CB 154's door.
3. **Call EHS** (the number posted with the SOP) and wait for them. They decide the clean-up.
4. If powder is near a heat source that you can't switch off safely, or anything starts to smoke, go to §1.

## 5. Fines and condensate

Fines are the most dangerous material in the lab: filter dust ignites below 3 mJ, and LPBF condensate below 1 mJ
(*source*: PR 266's `powder-spec.md` §6 and `safety.md` §7.1). So:

1. **Don't sweep or brush them dry in air,** and don't vacuum fresh condensate (*source*: `safety.md` §7.2).
2. **Cover them** gently with the Class D agent or dry sand from the spill kit, enough to bury them, which keeps air
   and sparks off them (*estimate*; the sand-and-oil practice is Sintavia's, *source* `safety.md` §7.2).
3. **Call EHS** before anything else is done.
4. With EHS: scoop the mixture with the bronze scoop into a steel can and passivate it ([P-07h](07h-fines-waste.md)).

## 6. Powder on a person

| Where | Do |
|---|---|
| Skin | Brush off gently, then wash with soap and water |
| Clothes | Take the coat off in the room, fold it inward, and put it in a closed bag to be cleaned. Don't shake it or blow it off |
| Eyes | The nearest plumbed eyewash for 15 minutes, holding the eye open; then get it seen. S28's station at the bench is `later`, bought if EHS asks (*gap*: where the nearest plumbed eyewash is, and that it works, isn't confirmed: `pareto/byu-built/inventory.csv`) |
| Breathed in | Fresh air. If you cough, feel short of breath or unwell, get medical help |

Report each to the supervising faculty member, and through BYU's incident reporting ([P-08c](08c-incident-plan.md) §4).

## 7. Restock

After any spill, refill the spill kit (S19: Class D agent, sand, brushes, dustpan) and log the restock.
