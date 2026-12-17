# P-07e Unloading and depowdering

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 2:55:24 (beat 7.0064): "Not written: FT-1's depowdering steps and where they
> happen". Covers beats 7.0060-7.0066 (opening, loose powder, lifting the disc, depowdering, the wipe-down).
> Reviewers: EHS (the glovebox or the machine, the vacuum, questions EHS-P1 to EHS-P5).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. Where depowdering happens

**In the glovebox, under argon (the default).** The disc with the coupons on it goes into the glovebox in a closed
tray, and the coupons are brushed off there over a can. Reasons:

- the coupons carry powder in every corner (*source*: beat 7.0064), and brushing them raises dust; in the glovebox
  that dust stays in argon and off the room;
- the brushed powder is recovered for reuse ([P-07f](07f-powder-reuse.md)), and sees less air;
- PR 266's design and the fast-track README already put open powder in the glovebox ("powder loaded in a glovebox",
  README §3.7, *source*).

**At the machine, in FT-1's open box, with the respirator on (the fallback),** only when no glovebox is free (parts.csv
P1's low end assumes the lab's; *gap* 7.0014). The box catches what falls, and it is bonded to ground.

**Never** on an open bench, in the shop, or anywhere powder can fall where it can't be recovered.

## 2. Before the lid opens

1. `ftctl` shows **SAFE TO OPEN**: the plate has cooled under argon to under 60 °C (*estimate*, `ftctl`'s
   `open_plate_C`) and the box has vented slowly until the percent-range O₂ sensor reads at least 19.5 % (*source*:
   NIST AMMT's rule, beat 7.0058). Opening the lid opens the interlock chain, so the laser can't emit (*source*: beat
   7.0059).
2. **PPE before the lid opens:** FR coat, nitrile gloves, goggles and the respirator (*source*: README §3.7: a
   respirator whenever the lid opens after a build, beat 7.0060). The heat-resistant gloves (S24) too: the plate may
   still be warm.
3. Have ready: the recovered can (1 gal steel, S21) bonded to the frame with S17; the bronze scoop and spatula (S18);
   the horsehair brushes and the bronze dustpan (S19); a closed steel tray for the disc; the 0.001 g balance; damp
   lint-free wipes; the labeled waste can ([P-07h](07h-fines-waste.md)); a camera.

## 3. At the machine: open, look, recover the loose powder

1. **Open:** slide the beam tube's half-shells out, undo the two latches, raise the lid (*source*: beat 7.0061).
2. **Look before touching anything** and photograph for the build log: the coupons, soot on the cover slide, how full
   the overflow is, and powder on the gasket (*source*: beat 7.0061).
3. **The overflow:** hopper to its left park, then empty the overflow cup by [P-07c](07c-cup-overflow-refill.md) §3,
   weighing it first.
4. **The hopper's remainder:** scoop it out with the bronze spatula into the recovered can. It has been through a hot
   build, so it is recovered powder, not part of the lot ([P-07f](07f-powder-reuse.md)).
5. **Raise the piston to the top of its travel** with `ftctl`: the 20 mm stroke leaves room to lift the plate
   (*source*: beat 7.0063). The bed's loose powder rises with it; brush it off the well top into the dustpan and
   into the recovered can.
6. **Brush the three M2 screw heads clean,** undo the screws, and lift the disc with the coupons on it into the closed
   steel tray (*source*: beat 7.0063). Close the tray.
7. **The deck:** brush the rest into the dustpan with the horsehair brushes (*source*: beat 7.0062). Then the piston
   gap: only the vacuum listed for Class II Group E (S20), if the room's is listed (question EHS-P5); otherwise
   brushing only. **Never compressed air** (*source*: beat 7.0062).
8. **Weigh the recovered can** (net) and log it, with the overflow's mass.

## 4. In the glovebox: depowder the coupons

1. Pass the closed tray, the recovered can and a brush through the antechamber, by the glovebox's own procedure.
2. Bond the tray and the can to the glovebox's frame.
3. Over the can, brush each coupon from the top down, then its sides and the corners between it and the disc, with a
   soft natural-bristle brush. Turn the disc over the can to let loose powder fall out of gaps.
4. **No compressed gas, even argon, and no vacuum on fresh surfaces** (*source*: beat 7.0064: "Don't vacuum fresh
   condensate, and don't blow it off").
5. Close the can; put the disc with its coupons in a clean, closed tray, labeled with the build id and the lot.
6. Take both out through the antechamber. The recovered can goes to sieving ([P-07f](07f-powder-reuse.md)).

**The fallback, at the machine:** the same steps over the open well, the respirator on, with the recovered can on the
deck, bonded; the powder that falls into the well comes out when the piston is next raised.

## 5. Wipe the box down

1. Wipe the inside of the box, the deck, the block's top and the lid's gasket with **damp, not wet,** lint-free wipes
   (*source*: beat 7.0066: water on aluminum fines gives off hydrogen).
2. The cover slide: take it out, clean it or scrap it (the maintenance plan's "before each build" step does this).
3. The wipes and anything swept that isn't going back into a lot go in the labeled, closed metal waste can (*source*:
   beat 7.0066; [P-07h](07h-fines-waste.md)).
4. Close the lid if nothing else is to be done, so the box stays clean and dry.

## 6. Log

In the build log and the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)): the overflow's mass, the
recovered mass, the waste (an estimate is fine), the time from lid open to the recovered can closed (the powder's time
in air), the photos, and where depowdering happened. The disc and its coupons go to [P-07g](07g-coupon-removal.md).

Time: unloading 51-85 min in all (*estimate*, beat 7.0070), of which recovery and sieving 20-40 min (*estimate*, beat
7.0062) and the wipe-down 15 min (*estimate*, beat 7.0066).
