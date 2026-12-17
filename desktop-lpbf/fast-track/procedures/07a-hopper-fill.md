# P-07a Powder into the hopper: drying, weighing out and filling

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 2:42:40 (beat 7.0016): "Not written: how the hopper is filled, in the box or
> off its carriage in the glovebox". Touches 7.0006 (drying), 7.0011 (PPE) and 7.0014 (the glovebox).
> Reviewers: EHS (the PPE, the open transfer at the machine, questions EHS-P1 to EHS-P4; the glove bag, EHS-H2).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. What this procedure assumes, and what it doesn't settle

- **The powder per build and the hopper's capacity are the hopper run's** (issue 476's follow-up 10; issue 492, PR 511,
  in progress on 2026-12-17). The numbers below are the every-step video's: the Ø40 hopper holds about 30 cm³, about 42 g
  (*model*, beat 7.0013), and a
  15 mm build takes 45-50 g (*model*, beat 7.0012). If a build needs more than one hopper load, **don't start it**
  until the hopper run settles the method (a bigger hopper, a shorter build, or a planned stop, [P-07c](07c-cup-overflow-refill.md) §4).
  PR 511's first model (in progress) puts the drawn hopper lower still, about 27.5 g usable, so a 5 mm build is one
  fill and a 15 mm build (50 g dosed) is not (*model*, PR 511's `process/out/powder_budget.md`).
  The T3's hopper (30 × 57 × 95 mm, about 125 cm³) holds its smallest build load of 164 g without a refill
  (*source*: README §3.3).
- **The drying time is the hopper run's too** (2 h or overnight). The setting in the repo is Edison's: under vacuum,
  about 200 °C, 2 h (*source*: beat 7.0006). There is no vacuum oven in parts.csv (GAPS.md 7.0006); ask the lab
  whether the atomizer's or the ME Project Support Center's (CB 121 has vacuum furnaces, *source*:
  `pareto/byu-built/research/shops_notes.md`) can be used.
- **No glovebox: a glove bag.** P1's glovebox is `later` ("next budget (if EHS or the first loads call for a
  glovebox)", parts.csv), and none was found in the lab (*source*: `pareto/byu-built/inventory.csv`). The `now` set
  has a two-hand glove bag flushed with argon: Sigma-Aldrich AtmosBag Z530212, zipper-lock, 39 × 48 × 15 in., 280 L,
  polyethylene, about $130 (*source*: `budget-35k/adds.csv` A01). It is slower than a glovebox (`budget-35k/README.md`
  cut 5). What the bag changes:
  - **Purge by count.** Load the bag, zip it, fill it with argon and flatten it, three times (*estimate*). Nothing
    reads the O₂ inside: the trace analyzer (G5) samples the machine's exhaust, and its cell must never see air, so
    its line doesn't move to the bag (*gap*: how low three purges bring the O₂).
  - **Bond everything inside.** The film isn't static-dissipative, so the cans and tools in it are bonded with S17's
    cables (*gap*: how a cable leaves the bag through the zipper without a leak). Whether EHS accepts the bag is
    question EHS-H2.
  - **Its argon:** no hose from a cylinder to the bag is in the plan (*gap*). If it comes from FT-1's one cylinder
    (G2), three fills are up to 0.84 m³ (*model*: 3 × 280 L), under a tenth of the cylinder's 9.5 std m³ (*source*:
    parts.csv G2b's note). There is no switch-over mid-build, so check the cylinder before the build.
  - **How many uses a bag takes** isn't known (*gap*: the budget plan calls it "single use", cut 5, and buys one,
    A01). Look it over before each use (§7).

## 2. People, PPE and kit

- **Who:** a trained powder user ([P-06c](06c-training-records.md), level A or above), with a second person in the
  room while the powder is open at the machine ([P-07i](07i-attendance.md) §2.D, *estimate*; whether EHS requires it
  is question EHS-P4).
- **PPE for any open powder** (parts.csv S13-S16; what EHS requires is open, questions EHS-P1 to EHS-P3):
  flame-resistant lab coat (S15), nitrile gloves (S16), and the lab's full-face respirator with P3 filters (S13, S14:
  "already in the lab", `budget-35k/README.md` cut 22) for anyone who has had BYU's medical clearance, training and fit
  test on it that year (*source*: parts.csv S13's note). Its label must show NIOSH P100 approval (*source*:
  `pareto/byu-built/inventory.csv`). The lab has two, shared with the atomizer; anyone not fit-tested on them waits
  until a respirator is bought for them (cut 22). With the full facepiece on, separate goggles aren't needed.
- **In the glove bag,** the same PPE: its film tears more easily than a glovebox's wall, and the powder meets the room
  when the bag is unzipped (*estimate*).
- **Kit:** the glove bag (§1); the lot's sealed can; a closed transfer can (small, metal, screw lid); the bronze scoop and spatula (S18);
  the bonding cable with its clamps (S17); a 0.001 g balance (not in parts.csv or the `now` set: borrowed, [`tools-and-supplies.csv`](tools-and-supplies.csv));
  a metal funnel with a spout under 15 mm (*estimate*, to reach the 20 × 46 mm hopper through the lid's gap); a
  horsehair brush and the bronze dustpan from the spill kit (S19); the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)).

## 3. The day before: dry the lot

1. Take the lot's can, sealed, from the atomizer's powder storage in CB 154 (`budget-35k/README.md` cut 17) to the
   glove bag.
2. In the glove bag, loaded, zipped and purged (§1), put the build's powder, plus about 10 g (*estimate*), into a
   clean, dry metal dish, and close the lot's can before the bag is unzipped.
3. Dry it under vacuum at the setting the hopper run fixes (today: about 200 °C, 2 h, *source* beat 7.0006). Let it
   cool under vacuum, back-fill with argon, and close it in a transfer can before it meets air.
4. Log the lot id, the mass, the drying setting and the times in the powder log.

## 4. On the day: weigh it out (glove bag)

1. **The lot's can opens only in the glove bag** (*source*: beat 7.0014 says the glovebox; the `now` set has the bag
   in its place, §1). Put in the lot's can, the transfer can, the balance, the bronze scoop and S17's clamps; zip the
   bag and purge it (§1).
2. Bond the lot's can and the transfer can to each other and to ground with S17's cables (NFPA 660: bond containers
   when pouring, *source*: PR 266's `powder-spec.md` §6). The bag isn't static-dissipative, so the bonds are its only
   static control.
3. Tare the transfer can on the balance. Scoop the build's powder in with the bronze scoop, and weigh it.
4. Close the transfer can, then the lot's can, before the bag is unzipped (*source*: beat 7.0014).
5. Log: lot, mass, time. Put the lot's can back in the atomizer's powder storage (*source*: beat 7.0018 says the
   cabinet; `budget-35k/README.md` cut 17).

## 5. At the machine: fill the hopper in the box (method A, the default)

**Why in the box, not off the carriage:** the hopper carries the blade. FT-1's silicone cord sits in its clamp on the
hopper (parts.csv M3, *source*), so taking the hopper off its carriage (2 × M3, *source* beat 7.0016) and back would
move the blade, and the blade's height over the plate sets the layer. A full hopper also feeds through a 1.5 mm slit
in its bottom (*source*: README §3.3), which would leak while it was carried. Filling it where it sits keeps any spill
inside the box, on the deck. Method B (§6) is for the case EHS doesn't accept an open transfer at the machine.

**Preconditions:** the machine is IDLE in `ftctl`; the laser is off and the key is out, in the operator's pocket; the
heaters are off and the plate and block are under 60 °C (*estimate*: `ftctl`'s open-plate limit, beat 7.0057); the box
is in air, its lid closed; the vibrator is off.

1. **PPE on,** respirator included (§2).
2. **Move the hopper to its fill position** with `ftctl` (the left park, x = −31.1 mm, *source* beat 7.0036, unless
   commissioning finds a better reach through the lid), then let the stages rest. Hands go into the box only with the
   stages idle.
3. **Open the lid** (beat 7.0015): slide the beam tube's two half-shells out sideways (this opens the beam-tube
   switch), undo the two quarter-turn latches, and raise the lid. It opens 21°, about 10 cm at the front
   (*model*, beat 7.0015).
4. **Bond the transfer can to the frame** with the S17 clamp.
5. **Note the time:** the powder's time in air starts when the transfer can opens (*source*: beat 7.0017).
6. **Pour through the funnel,** the spout inside the hopper's mouth, slowly, from no more than about 2 cm above it
   (*estimate*). Don't tap the hopper: it rides on the vibration motor's saddle. Stop with a few millimeters of rim
   left (*estimate*), so the carriage's moves don't spill it.
7. **Close the transfer can.** Brush any powder on the hopper's rim into the hopper. Brush any powder on the deck
   into the bronze dustpan with the horsehair brush, and tip it into the "recovered" can ([P-07f](07f-powder-reuse.md)).
   Never use compressed air. No vacuum until the lab's Nilfisk CFM 118EXP (S20) passes both its checks: a nameplate
   showing Class II Div 1 Group E, and Nilfisk's acceptance of AlSi10Mg in writing (`budget-35k/README.md` cut 3;
   question EHS-P5).
8. **Do the rest of the plate preparation now** ([P-07d](07d-substrate-disc.md) and the maintenance plan's "before"
   list: cover slide, cord, piston gap), then wipe any powder off the lid's gasket and close the lid, the latches and
   the beam tube (*source*: beat 7.0028).
9. **Start the purge as soon as the lid is closed.** The time in air ends when the purge starts.
10. **Log:** lot, mass loaded, time in air (from §5.5 to §5.9), who, and anything spilled.

On the T3 bed the steps are the same; its hopper takes its load in two or three transfers (*estimate*).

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
