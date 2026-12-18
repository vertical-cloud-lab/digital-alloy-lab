# P-07e Unloading and depowdering

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gap at 2:55:24 (beat 7.0064): "Not written: FT-1's depowdering steps and where they
> happen". Covers beats 7.0060-7.0066 (opening, loose powder, lifting the disc, depowdering, the wipe-down).
> Reviewers: EHS (the glove bag or the machine, the vacuum, questions EHS-P1 to EHS-P5 and EHS-H2).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Where depowdering happens

**In the argon-flushed glove bag (the default).** There is no glovebox in the `now` set: P1 is `later` ("next budget
(if EHS or the first loads call for a glovebox)", parts.csv), and none was found in the lab (*source*:
`pareto/byu-built/inventory.csv`). In its place is a two-hand glove bag, Sigma-Aldrich AtmosBag Z530212, zipper-lock,
39 × 48 × 15 in., 280 L (*source*: `budget-35k/adds.csv` A01). The disc with the coupons on it goes into the bag in a
closed tray, and the coupons are brushed off there over a can. Reasons:

- the coupons carry powder in every corner (*source*: beat 7.0064), and brushing them raises dust; in the purged bag
  that dust stays in argon and off the room until the bag is opened (§4 step 6);
- the brushed powder is recovered for reuse ([P-07f](07f-powder-reuse.md)), and sees less air;
- PR 266's design and the fast-track README put open powder in a glovebox ("powder loaded in a glovebox", README §3.7,
  *source*); the $35,000 plan puts the glove bag in its place (`budget-35k/README.md`, the glovebox cut, P1).

What the bag changes (as in [P-07a](07a-hopper-fill.md) §1):

- **No antechamber and no O₂ reading.** Everything goes in and comes out through the zipper. The bag is purged by
  filling it with argon and flattening it, three times (*estimate*); nothing reads the O₂ inside (*gap*: how low three
  purges bring it).
- **Its film isn't static-dissipative.** The Pareto safety screen marks a polyethylene glove bag "insulating film, so
  not for routine sieving" (*source*: `pareto/safety/options.csv`, SAF-GLOVEBAG), and brushing raises a dust as sieving
  does. So the tray, the disc and the can are bonded (§4 step 2). Whether EHS accepts the bag is question EHS-H2.
- **Room for one disc, but the film tears** (*estimate*): the Ø40 disc's tray and a 1 gal can use a small part of a
  39 × 48 in. bag, and the T3 plate (112 × 51 mm, about 110 mm from its face to the rod's end, *model*: §3's T3
  steps) fits as well. The coupons' edges and the disc's rim can cut the film, so the tray goes in closed and opens
  only on the bag's floor. The bag's gloves are slower than a glovebox's (`budget-35k/README.md`, the glovebox cut).
- **Its argon:** a purge is three fills of the 280 L bag, up to 0.84 m³ (*model*: 3 × 280 L), from FT-1's one
  cylinder, counted on top of the build's own argon ([P-07a](07a-hopper-fill.md) §1).
- **One bag is bought,** and the plan calls it single use (*gap*: `budget-35k/README.md`, the glovebox cut, `adds.csv`
  A01; see [P-07a](07a-hopper-fill.md) §1). Look it over before each use; a torn bag is handled as in P-07a §7.

**At the machine, in FT-1's open box, with the full-face respirator on (the fallback),** when the bag can't be used (it
is torn, or EHS doesn't accept it). The box catches what falls, and it is bonded to ground.

**Never** on an open bench, in the shop, or anywhere powder can fall where it can't be recovered.

## 2. Before the lid opens

1. `ftctl` shows **SAFE TO OPEN**: the plate has cooled under argon to under 60 °C (*estimate*, `ftctl`'s
   `open_plate_C`) and the box has vented slowly (*source*: NIST AMMT's rule, beat 7.0058). In the `now` set the vent
   is a timed air purge: the exhaust's percent-range O₂ reading (G6) that ended it at 19.5 % is `later`
   (`budget-35k/README.md`, the G6 cut). (*Gap*: `ftctl` still waits for G6's reading before SAFE TO OPEN, and has no
   timed vent yet, [README](README.md) §4 finding 10.) Neither the vent's O₂ fault nor G6's lost signal scraps the
   powder by itself ([P-07f](07f-powder-reuse.md) §1). Opening the lid opens the interlock chain, so the laser can't
   emit (*source*: beat 7.0059).
2. **PPE before the lid opens** (*source*: README §3.7: a respirator whenever the lid opens after a build, beat
   7.0060): FR coat, nitrile gloves and one of the lab's two full-face respirators (in place of S13 and S14) with NIOSH
   P100 filters, the label showing NIOSH approval, worn only by those fit-tested on it ([P-07a](07a-hopper-fill.md) §2).
   No separate goggles under a full facepiece. The heat-resistant gloves (S24) too: the plate may still be warm.
3. Have ready: the recovered can (1 gal steel, S21's cans) bonded to the frame with S17; the bronze scoop and spatula
   (S18); the horsehair brushes and the bronze dustpan (S19); a closed steel tray for the disc (for the T3, one long
   enough for the plate and rod: *gap*, not in the kit); the glove bag (§1); the balance
   ([P-07c](07c-cup-overflow-refill.md) §1) and a 1/2 pint can to weigh in; lint-free wipes and mineral oil to damp
   them (§5); an oil can for the used wipes and a labeled steel can for sweepings
   ([P-07h](07h-fines-waste.md)); a camera.

## 3. At the machine: open, look, recover the loose powder

Hands go into the box only with `ftctl` at SAFE TO OPEN (or IDLE), no motion command queued or running and the key
out; the hopper and the piston move only with hands out of the box ([P-07a](07a-hopper-fill.md) §5 step 2). Anything
beyond these steps is [P-06f](06f-lockout-tagout.md)'s lockout of the stages (E4).

1. **Open:** slide the beam tube's half-shells out, undo the two latches, raise the lid (*source*: beat 7.0061).
2. **Look before touching anything** and photograph for the build log: the coupons, soot on the cover slide, how full
   the overflow is, and powder on the gasket (*source*: beat 7.0061).
3. **The overflow:** hopper to its left park (hands out), then empty the slot and the cup by
   [P-07c](07c-cup-overflow-refill.md) §3: the slot's powder first, so none drops into the deck's pocket when the cup
   slides out. Weigh both.
4. **The hopper's remainder:** scoop it out with the bronze spatula into the recovered can. It has been through a hot
   build, so it is recovered powder, not part of the lot ([P-07f](07f-powder-reuse.md)).
5. **Hands out of the box, raise the piston to the top of its travel** with `ftctl`, and wait until it has stopped:
   the Ø40 bed's 20 mm stroke leaves room to lift the plate (*source*: beat 7.0063). The bed's loose powder rises with
   it; brush it off the well top into the dustpan and into the recovered can. The `now` set's piston is the BYU-built
   screw piston (issue 435; the Zaber X-VSR20A, M2, is `later`), and `ftctl` has no backend for it yet (*gap*,
   [P-07d](07d-substrate-disc.md) §3).
6. **Brush the three M2 screw heads clean,** undo the screws, and lift the disc with the coupons on it into the closed
   steel tray (*source*: beat 7.0063). Close the tray.
7. **The deck:** brush the rest into the dustpan with the horsehair brushes (*source*: beat 7.0062). Then the piston
   gap: brushing only, until the lab's Nilfisk CFM 118EXP (S20) passes both its checks: a nameplate showing Class II
   Div 1 Group E, and Nilfisk's acceptance of AlSi10Mg in writing (`budget-35k/README.md`, the vacuum cut, S20;
   question EHS-P5). After that, the Nilfisk may take what the brush leaves. **Never compressed air** (*source*: beat
   7.0062).
8. **Log the overflow's mass** (step 3). The recovered can is weighed in the glove bag (§4 step 5): an empty 1 gal can
   alone is about 0.3 kg (*estimate*), over the balance's 120-220 g (P-07c §1).

**The T3 bed** (a draft: no T3 build is started until its cup can be emptied, [P-07c](07c-cup-overflow-refill.md)
§1). Steps 1, 2, 4, 7 and 8 are the same; its hopper is the T3's (MK-28). In place of 3, 5 and 6 (*model*: the CAD's
bed swap, `cad/ft_checks.py` `bed_swap()`, and README §3.3, unless marked):

- **3, the overflow:** the T3's cup and slot, by P-07c §1's way out once one exists.
- **5, the bed:** hands out, raise the piston to the top of its stroke (the plate 5 mm over the block,
  `cad/ft_model.py` `pz_top`), and brush the bed's loose powder off the block's top into the dustpan: about 24 g
  (*model*: the three blanks leave 29 % of the plate under 11 mm of powder at 0.5 packing).
- **6, the plate and its bars:** the substrate's screws are under the heater plate, so the bars come out on the plate
  and the rod. Unplug the plate's pigtail at the rod-end block under the box and loosen the rod's clamp (*gap*: hands
  under the box beside the piston's drive; whether that needs P-06f's lockout of the stages, E4, which lowers the
  piston first, is for P-06f's owners). Lift the plate and rod straight up, about 104 mm, until the rod's end clears
  the block, the pigtail's wires following up through the gland (clear with the cover-slide holder on). Lay it in the
  T3 tray (§2.3) and close the tray.
- **With the rod out, the gland in the box floor is an open hole** to the piston below: cover it before anything is
  brushed near the bore (*gap*: no cap for it is drawn).
- The bars are depowdered on the substrate (§4); the substrate comes off the heater plate afterwards, on the bench
  ([P-07d](07d-substrate-disc.md) §5), and the plate and rod go back in the same way.

## 4. In the glove bag: depowder the coupons

1. Put the closed tray, the recovered can, a soft natural-bristle brush, a clean tray with its lid, the balance, the
   1/2 pint can and S17's clamps in the bag. Zip it and purge it ([P-07a](07a-hopper-fill.md) §1: three argon fills,
   *estimate*).
2. Bond the tray, the disc and the can to each other and to ground with S17's cables, led out of the bag (*gap*: how a
   cable leaves the bag without a leak, P-07a §1). The film isn't static-dissipative, so the bonds are the only static
   control.
3. Open the tray on the bag's floor. Over the can, brush each coupon from the top down, then its sides and the corners
   between it and the disc. Turn the disc over the can to let loose powder fall out of gaps. Keep the disc's edges and
   the coupons off the film.
4. **No compressed gas, even argon, and no vacuum on fresh surfaces** (*source*: beat 7.0064: "Don't vacuum fresh
   condensate, and don't blow it off").
5. Weigh what is in the recovered can (net) in portions in the tared 1/2 pint can, as [P-07f](07f-powder-reuse.md)
   §2 step 2 does, and log it. Close the can; put the disc with its coupons in the clean tray, close it, and label it
   with the build id and the lot.
6. **Both are closed before the bag is unzipped.** Unzip it with the respirator on: what is left inside the bag meets
   the room then (*estimate*, as P-07a §2). The recovered can goes to sieving ([P-07f](07f-powder-reuse.md)). The
   sieve is `later` ([`tools-and-supplies.csv`](tools-and-supplies.csv); the lab's own, once checked, if PR 517
   merges: P-07f §1): until one is in hand, the can waits, closed and labeled as recovered, and the powder isn't
   reused.

**The fallback, at the machine:** the same steps over the open well, the full-face respirator on, with the recovered
can on the deck, bonded; the powder that falls into the well comes out when the piston is next raised.

## 5. Wipe the box down

1. Wipe the inside of the box, the deck, the block's top and the lid's gasket with lint-free wipes **damp with mineral
   oil, not water** (*estimate*, as [P-08a](08a-hepa-change.md) does inside the HEPA housing; oil or water is EHS's
   choice, question EHS-W5). The walls carry fresh condensate, and water on aluminum fines gives off hydrogen (*source*:
   beat 7.0066 asks for damp, not wet). Then wipe whatever heats (the block's top, the plate) and the gasket with
   isopropanol, so no oil is left to smoke at 200 °C or under the seal (*estimate*).
2. The cover slide: take it out, clean it or scrap it (the maintenance plan's "before each build" step does this).
3. The oily wipes go under the oil in an oil can ([P-07h](07h-fines-waste.md) §3); anything swept that isn't going
   back into a lot goes in the labeled steel can for sweepings, which P-07h passivates in oil too. **Never a
   water-damp wipe in a closed can** (P-07h §3 step 6).
4. Close the lid if nothing else is to be done, so the box stays clean and dry.

## 6. Log

In the build log and the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)): the overflow's mass, the
recovered mass, the waste (an estimate is fine), the time from lid open to the recovered can closed (the powder's time
in air), the photos, where depowdering happened (`location`), and the bag's state after use (`bag_state`). The disc
and its coupons go to [P-07g](07g-coupon-removal.md).

Time: unloading 51-85 min in all (*estimate*, beat 7.0070), of which recovery and sieving 20-40 min (*estimate*, beat
7.0062) and the wipe-down 15 min (*estimate*, beat 7.0066). Loading and purging the bag adds time nobody has measured
(*gap*; the plan calls the bag slower than a glovebox, `budget-35k/README.md`, the glovebox cut).
