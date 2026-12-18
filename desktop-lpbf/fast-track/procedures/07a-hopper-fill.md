# P-07a Powder into the hopper: drying, weighing out and filling

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gap at 2:42:40 (beat 7.0016): "Not written: how the hopper is filled, in the box or
> off its carriage in the glovebox". Touches 7.0006 (drying), 7.0011 (PPE) and 7.0014 (the glovebox).
> Reviewers: EHS (the PPE, the open transfer at the machine, questions EHS-P1 to EHS-P4; the glove bag, EHS-H2).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. What this procedure assumes, and what it doesn't settle

- **The powder per build and the hopper's capacity are the hopper run's** (issue 476's follow-up 10; issue 492, PR 511,
  open on 2026-12-18). PR 511 runs the Ø40 hopper's (MK-08's) walls up from 35 to 60 mm: filled to 5 mm under the rim
  it holds about 59 g, and a 15 mm build (500 layers) needs about 53 g with the heel left in its V (50 g dosed), so it
  runs on one fill (*model*: PR 511's `process/out/powder_budget.md`; `cad/ft_model.py`, `hopper_rim` = 60 on its
  branch). The hopper as drawn on this branch (35 mm walls) holds about 27.5 g usable: one fill for a 5 mm build, not
  for a 15 mm one (*model*, the same file). Weigh out what the build needs, plus the heel. If that is more than the
  hopper as fitted holds, **don't start the build** ([P-07c](07c-cup-overflow-refill.md) §4).
  The T3's hopper (30 × 57 × 95 mm, about 125 cm³) holds its smallest build load of 164 g without a refill
  (*source*: README §3.3).
- **Drying: no oven yet, so no lot is dried yet.** The setting in the repo is Edison's: under vacuum, about 200 °C,
  2 h, in a cycle started the evening before (*source*: beat 7.0006; PR 511's `process/README.md` R3.5, open). No
  vacuum oven is in the `now` set: [`tools-and-supplies.csv`](tools-and-supplies.csv) lists one at quantity 0, to ask
  the atomizer's lab or the ME Project Support Center (CB 121) first; none is in the lab's inventory
  (`pareto/byu-built/inventory.csv`); and PR 517 (open, `supply/README.md` §2) prices its own (P3) and keeps it
  `later`, "before reused powder is loaded or if the first coupons show hydrogen porosity". Whether a general-purpose
  vacuum oven may dry aluminum powder at all is question EHS-P7. **Until an oven is found and EHS-P7 is answered, no
  lot is dried.** For the first builds the lab chooses: build on powder straight from its sealed can and accept the
  risk of hydrogen porosity, or wait for the oven. Record the choice in the powder log's `drying` column ("not dried",
  who decided, the date).
- **No glovebox: a glove bag.** P1's glovebox is `later` ("next budget (if EHS or the first loads call for a
  glovebox)", parts.csv), and none was found in the lab (*source*: `pareto/byu-built/inventory.csv`). The `now` set
  has a two-hand glove bag flushed with argon: Sigma-Aldrich AtmosBag Z530212, zipper-lock, 39 × 48 × 15 in., 280 L,
  polyethylene, about $130 (*source*: `budget-35k/adds.csv` A01). It is slower than a glovebox (`budget-35k/README.md`,
  the glovebox cut, P1). What the bag changes:
  - **Purge by count.** Load the bag, zip it, fill it with argon and flatten it, three times (*estimate*). Nothing
    reads the O₂ inside: the trace analyzer (G5) samples the machine's exhaust, and its cell must never see air, so
    its line doesn't move to the bag (*gap*: how low three purges bring the O₂).
  - **Bond everything inside.** The film isn't static-dissipative, so the cans and tools in it are bonded with S17's
    cables (*gap*: how a cable leaves the bag through the zipper without a leak). Whether EHS accepts the bag is
    question EHS-H2.
  - **Its argon:** no hose from a cylinder to the bag is in the plan (*gap*). If it comes from FT-1's one cylinder
    (G2), a purge is three fills, up to 0.84 m³ (*model*: 3 × 280 L), under a tenth of the cylinder's 9.5 std m³
    (*source*: parts.csv G2b's note), and counted on top of the build's own argon. The `now` set has one cylinder and
    no changeover (*source*: parts.csv G2; PR 517's changeover G2c is open), so check what is left before the build.
  - **How many uses a bag takes** isn't known (*gap*: the budget plan calls it "single use", the glovebox cut, and
    buys one, A01). Look it over before each use (§7).

## 2. People, PPE and kit

- **Who:** a trained powder user ([P-06c](06c-training-records.md), level A or above), with a second person in the
  room while the powder is open at the machine ([P-07i](07i-attendance.md) §2.D, *estimate*; whether EHS requires it
  is question EHS-P4).
- **PPE for any open powder** (parts.csv S13-S16; what EHS requires is open, questions EHS-P1 to EHS-P3):
  flame-resistant lab coat (S15), nitrile gloves (S16), and one of the lab's two full-face respirators, in place of
  S13 and S14 (parts.csv's half masks and P100 filters; `budget-35k/README.md`, the respirator cut), with NIOSH P100
  filters. The lab's inventory lists its filters as P3, the European class: the label must show NIOSH P100 approval
  (*source*: `pareto/byu-built/inventory.csv`). Only for someone who has had BYU's medical clearance, training and fit
  test on that mask that year (*source*: parts.csv S13's note). The two masks are the atomizer's; anyone not
  fit-tested on them waits until S13 and S14 are bought for them (the respirator cut's "bought later"). With the full
  facepiece on, separate goggles aren't needed.
- **In the glove bag,** the same PPE: its film tears more easily than a glovebox's wall, and the powder meets the room
  when the bag is unzipped (*estimate*).
- **Kit:** the glove bag (§1); the lot's sealed can (PR 517, open: the first lot comes as two sealed 5 kg
  containers, the second kept sealed until the first is used; its `supply/README.md` §1 and §9.1); a closed transfer can
  (small, metal, lidded: the 1/2 pint cans in [`tools-and-supplies.csv`](tools-and-supplies.csv)); for §3, a lidded
  metal drying vessel (*gap*: not chosen); the bronze scoop and spatula (S18); the bonding cable with its clamps
  (S17); the balance ([P-07c](07c-cup-overflow-refill.md) §1: a borrowed 0.001 g one, or the lab's own if PR 517
  merges); a metal funnel with a spout under 15 mm
  (*estimate*, to reach the 20 × 46 mm hopper through the lid's gap); a horsehair brush and the bronze dustpan from the
  spill kit (S19); the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)).

## 3. The day before: dry the lot (only once an oven is found and EHS-P7 is answered, §1)

1. Take the lot's can, sealed, from the atomizer's powder storage in CB 154 (`budget-35k/README.md`, the powder
   cabinet cut, S21) to the glove bag.
2. In the glove bag, loaded, zipped and purged (§1), put the build's powder, plus about 10 g (*estimate*), into a
   clean, dry, lidded metal vessel bonded with S17's cables. Close the vessel, then the lot's can, before the bag is
   unzipped. The vessel must fit the oven and let the vacuum reach the powder under a loose lid (*gap*: not chosen).
3. **Carry the vessel closed to the oven.** Respirator on (§2): set it in the oven, loosen its lid inside the chamber
   (*estimate*), close the door and pump down. Nothing is opened outside the oven.
4. Dry it at the setting the hopper run fixes (today: about 200 °C, 2 h, *source* beat 7.0006). Let it cool under
   vacuum, then back-fill the oven with argon before the door opens, so the powder never meets air hot (*estimate*:
   PR 517's `supply/README.md` §2, open; *gap*: no argon line to the oven is drawn).
5. Respirator on: open the door, seat the vessel's lid at once, and carry it closed back into the glove bag (§4).
6. Log the lot id, the mass, the drying setting, the oven and the times in the powder log.

## 4. On the day: weigh it out (glove bag)

1. **The lot's can opens only in the glove bag** (*source*: beat 7.0014 says the glovebox; the `now` set has the bag
   in its place, §1). Put in the lot's can, the transfer can, the balance, the bronze scoop and S17's clamps; zip the
   bag and purge it (§1).
2. Bond the lot's can and the transfer can to each other and to ground with S17's cables (NFPA 660: bond containers
   when pouring, *source*: PR 266's `powder-spec.md` §6). The bag isn't static-dissipative, so the bonds are its only
   static control. (*Gap*: a plastic container can't be bonded; whether the supplier's is metal is known when it
   arrives.)
3. Tare the transfer can on the balance. Scoop the build's powder in with the bronze scoop, and weigh it.
4. Close the transfer can, then the lot's can, before the bag is unzipped (*source*: beat 7.0014).
5. Log: lot, mass, time, and the drying (or "not dried", §1). Put the lot's can back in the atomizer's powder storage
   (*source*: beat 7.0018 says the cabinet; `budget-35k/README.md`, the powder cabinet cut, S21).

## 5. At the machine: fill the hopper in the box (method A, the default)

**Why in the box, not off the carriage:** the hopper carries the blade. FT-1's silicone cord sits in its clamp on the
hopper (parts.csv M3, *source*), so taking the hopper off its carriage (2 × M3, *source* beat 7.0016) and back would
move the blade, and the blade's height over the plate sets the layer. A full hopper also feeds through a 1.5 mm slit
in its bottom (*source*: README §3.3), which would leak while it was carried. Filling it where it sits keeps any spill
inside the box, on the deck. Method B (§6) is for the case EHS doesn't accept an open transfer at the machine. The
glove bag is for weighing out only (§4).

**The hopper is filled last.** The plate isn't prepared under a full hopper, so these come first
([P-06a](06a-operating-sop.md) §4.2): the disc fitted and leveled ([P-07d](07d-substrate-disc.md) §3), a clean cover
slide, the cord looked over, the gap round the plate brushed out, and the overflow's slot and cup emptied
([P-07c](07c-cup-overflow-refill.md) §3).

**Preconditions:** the plate preparation above is done; the machine is IDLE in `ftctl`, with no motion command queued
or running; the laser is off and the key is out, in the operator's pocket; the heaters are off and the plate and block
are under 60 °C (*estimate*: `ftctl`'s open-plate limit, `config.py` `open_plate_C`; beat 7.0057); the box is in air,
its lid closed, or open from the plate preparation; the vibrator is off.

1. **PPE on,** respirator included (§2).
2. **Move the hopper to its fill position** with `ftctl`, hands out of the box (the left park, x = −31.1 mm, *source*
   beat 7.0036, unless commissioning finds a better reach through the lid), and wait until it has stopped. From here,
   hands go into the box only with `ftctl` in IDLE, no motion command queued or running and the key out; nothing is
   moved while a hand is in the box (*gap*: `ftctl` has no lock for this; the operator's screen isn't written).
   Anything beyond these routine steps (a jammed stage, the cord's clamp) is [P-06f](06f-lockout-tagout.md)'s
   lockout of the stages (E4).
3. **Open the lid,** if it is closed (beat 7.0015): slide the beam tube's two half-shells out sideways (this opens the
   beam-tube switch), undo the two quarter-turn latches, and raise the lid. It swings free to 25°, its front edge
   about 12 cm up (*model*, beat 7.0015).
4. **Bond the transfer can to the frame** with the S17 clamp.
5. **Note the time:** the powder's time in air starts when the transfer can opens (*source*: beat 7.0017).
6. **Pour through the funnel,** the spout inside the hopper's mouth, slowly, from no more than about 2 cm above it
   (*estimate*). Don't tap the hopper: it rides on the vibration motor's saddle. Stop 5 mm under the rim (PR 511's
   freeboard, *estimate*), so the carriage's moves don't spill it. With PR 511's 60 mm walls the mouth sits 25 mm
   higher, about 80 mm under the box's rim instead of about 105 (*model*: the rim at z 139 mm, `cad/README.md`), so
   the funnel reaches it more easily; the 2 cm rule and the lid's opening don't change. Whether the taller walls clear
   the beam, the layer camera's view and the lid over the carriage's travel is PR 511's own CAD check
   (`process/hopper_rim_checks.py`), with no committed output on its branch on 2026-12-18 (*gap*, for the hopper run).
7. **Close the transfer can.** Brush any powder on the hopper's rim into the hopper. Brush any powder on the deck
   into the bronze dustpan with the horsehair brush, and tip it into the "recovered" can ([P-07f](07f-powder-reuse.md)).
   Never use compressed air. No vacuum until the lab's Nilfisk CFM 118EXP (S20) passes both its checks: a nameplate
   showing Class II Div 1 Group E, and Nilfisk's acceptance of AlSi10Mg in writing (`budget-35k/README.md`, the vacuum
   cut, S20; question EHS-P5).
8. **Close up.** If the lot is new, its dose calibration runs now, lid open ([P-07c](07c-cup-overflow-refill.md) §2),
   and ends with the cup emptied. Then wipe any powder off the lid's gasket and close the lid, the latches and the beam
   tube (*source*: beat 7.0028).
9. **Start the purge as soon as the lid is closed.** The time in air ends when the purge starts.
10. **Log:** lot, mass loaded, time in air (from §5.5 to §5.9), who, and anything spilled.

On the T3 bed the steps are the same; its hopper takes its load in two or three transfers (*estimate*). A T3 build
isn't started until its overflow cup can be emptied ([P-07c](07c-cup-overflow-refill.md) §1).

## 6. Method B: fill the hopper off the machine (only if EHS asks)

Off the carriage, in the glove bag now, or in a glovebox once one is bought (P1, `later`). Not usable as FT-1 is
drawn. It would need: a cap for the hopper's slit; a hopper located by dowels, so the blade
comes back at the same height; a way to unplug the vibration motor's cable; and a check of the blade's height after
each refit. These are design changes for the hopper run. Until they exist, if EHS doesn't accept method A, FT-1 can't
be filled.

## 7. What goes wrong

| If | Then |
|---|---|
| Powder spills outside the box, or more than a pinch inside it | [P-07b](07b-spill-response.md) |
| The transfer can was left open, or the powder got damp | The powder is no longer "dried": dry it again (§3) or send it to the recovered can |
| The hopper overflows onto the deck | Stop pouring; brush the deck clean (§5.7) before the plate goes in |
| The respirator's seal is doubted (smell, fit) | Stop, close the cans, leave the area, and refit it |
| The glove bag tears, or a glove leaks | Close the cans inside. Respirator on, unzip the bag and take everything out; powder outside the bag is a spill ([P-07b](07b-spill-response.md)). The next use needs a new bag (*estimate*; one is bought, `budget-35k/adds.csv` A01) |
