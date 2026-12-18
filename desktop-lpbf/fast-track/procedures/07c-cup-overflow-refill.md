# P-07c The calibration cup, the overflow, and refilling during a build

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gaps at 2:43:44 (beat 7.0020: "not written: how the cup is emptied, in air or under
> argon") and 2:56:56 (beat 7.0071: "Not written: refilling the T3's hopper and emptying its overflow during a
> build"), and the two "not written" rows at 2:41:55 (beat 7.0013: refill mid-build, empty the overflow).
> Reviewers: EHS (open powder at the machine during calibration); the hopper run and `ftctl`'s owners (§4, §5).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. Where the cups are, as modeled

Read from [`../cad/ft_model.py`](../cad/ft_model.py) on 2026-12-17 (*model*); check both on the real cassette.

- **The Ø40's cup (MK-16)** stands on the box's floor in a pocket in the deck, under the well block's overflow slot
  (x = 22-29 mm), with 1 mm between its top and the block's underside. The deck's pocket runs from x = 20 to 62 mm,
  and the 80 mm block ends at x = 40 mm, so **the cup slides out along +x from under the block, then lifts out**.
  Move the hopper to its left park first, so nothing is over the pocket.
- **The Ø40's slot holds powder too.** Once the cup (7.1 cm³) is full, the slot through the block above it
  (7 × 44 × 40 mm, 12.3 cm³) fills, and PR 511 (open) counts both as the overflow: about 25 g, less the slot's top
  5 mm (*model*: PR 511's `process/out/powder_budget.md`). Powder standing in the slot rests on the cup's: sliding the
  cup out shears it off into the deck's pocket, a spill inside the box. So the slot is emptied before the cup moves
  (§3 step 3).
- **The T3's cup (MK-30, 7.4 × 58 mm inside, *source* fab README)** stands under the T3 block's slot at x = 58-63 mm,
  with 1 mm of headroom, in a deck pocket only 11 × 62 mm: **it can't slide, so it can't come out without lifting
  the T3 block.** Emptying it during a build is not possible as drawn. The CAD's bed swap does lift the block out,
  with the cover-slide holder off the lid, the hopper off its carriage, the feed tube and exhaust lines undone and the
  block's leads unplugged at the wall (*model*: `cad/ft_checks.py` `bed_swap()`, `cad/README.md`), so emptying the cup
  would be a bed swap after every build. Two things it doesn't draw: the cup lifting out of its pocket once the block
  is off, and the powder in the slot, which falls out of the slot's open bottom as the block rises (*gap*). This is for
  the hopper run and the CAD's owners (it is listed in [`README.md`](README.md) §4).
- **What the T3's cup and slot hold, against a T3 build:** the cup 9.1 cm³ and the slot (5 × 57 × 40 mm) 11.4 cm³,
  20.5 cm³ in all, about 29 g at 1.40 g/cm³; the cup alone about 13 g (*model*: `analysis/powder/deposit/budget.py`,
  from the CAD). A T3 build takes 164-174 g (*source*: `budget-35k/t3.md`). The overflow depends on the dose. The three
  104 × 13 mm blanks cover 71 % of the plate and keep twice a loose layer's powder there, so a 30 µm layer keeps about
  0.39 g. Over 367 layers the overflow then takes about 7 g at the 1.8 × a bare layer the 164 g assumes, about 24 g at
  `ftctl`'s 2.0 × (84 % of the cup and slot), and about 41 g at 10 % more, more than they hold (*model*: this draft's
  mass balance, done as PR 511 does the Ø40's). At the T3 hopper's modeled dose, about 0.60 g a stroke, it would be
  about 76 g (*model*: the dose from `analysis/out/configurations/configurations_long.csv`, the overflow this draft's
  arithmetic; beat 7.0071 says the overflow "wants emptying twice mid-build"). No T3 dose has been calibrated (*gap*).
- **So a T3 build isn't started** until a way to empty its cup exists (a cup that comes out without lifting the
  block, or the block lift written as steps and tried with powder) and the T3's calibrated dose leaves its overflow
  inside the cup and slot (*estimate*).

## 2. Weighing the doses: the calibration cup (Ø40)

`commission.dose_calibration` runs 6 pulse lengths × 3 strokes, and `dose_spread_test` 20 dose-and-spread cycles; each
needs the cup's gain after every stroke (*source*: [`../control/ftctl/commission.py`](../control/ftctl/commission.py)
and beats 7.0019-7.0022). Nothing inside the box can weigh, so this draft settles the gap this way:

**In air, cold, with the lid open, and weighing the whole cup, not the powder.**

- **In air and cold:** the lid has to open for every weighing, so the box can't stay under argon. Opening a hot box
  breaks the cool-and-vent rule (the lid opens only after the plate is under 60 °C and the box has vented slowly,
  *source* beats 7.0057-7.0059). So the calibration runs with the heaters off. Whether the dose hot differs from the
  dose cold is not known (*gap*, for the commissioning run); the overflow weighed after each real build (§3 step 5)
  is the hot check.
- **The whole cup:** the cup goes back between strokes without being emptied, and each stroke's dose is the
  difference of two readings. Nothing is poured, so less powder is handled in the open. The Ø40's cup itself holds
  about 7.1 cm³ inside (7 × 47 × 21.7 mm; the 12 cm³ of beat 7.0013 is the slot above it), and a new lot's calibration
  puts about 3.4 g, roughly 2.4 cm³, into it: 1.4 g for the 18 strokes and 2.0 g for the 20 cycles (*model*: PR 511's
  `process/out/powder_budget.md`, open). So one cup takes the whole calibration.
- **The balance** reads 0.001 g (a 0.050 g layer and a 0.100 g dose, *model* beat 7.0019, need milligrams; GAPS.md
  6.0074 asks for the same). It isn't in parts.csv or the `now` set: borrow one
  ([`tools-and-supplies.csv`](tools-and-supplies.csv); [README](README.md) §4 finding 15). If PR 517 (open) merges as
  written, it is the lab's own balance, at $0 (its `budget-35k/decisions.csv`, P4), if that reads 0.01 g with 200 g
  on it, a dose being weighed ten strokes at a time. These steps weigh after every stroke, as `commission.py` asks; at
  0.01 g one stroke reads to only 10-20 % (*estimate*: 0.01 g of a 0.05-0.10 g dose), so ten strokes a reading needs
  the calibration changed first (*gap*, for the commissioning run).

**Needs from `ftctl`:** as written, the routines run "from READY" (`Supervisor.spread`'s docstring), which comes after
the purge and the heat. A cold, lid-open calibration needs them to run from IDLE, pausing after each stroke for the
reading. That is for `ftctl`'s owners (the supervisor-features run); until then, the steps below are a manual stroke
from `ftctl`'s console.

**Steps** (the hopper filled by [P-07a](07a-hopper-fill.md), the plate level with the well top, the laser key out).
Hands go into the box only with the stages stopped, no motion command queued or running and the key out; a stroke is
commanded only with hands out of the box ([P-07a](07a-hopper-fill.md) §5 step 2):

1. PPE on, respirator included ([P-07a](07a-hopper-fill.md) §2). The lid is open; the beam tube's shells are out.
2. Put the balance on the bench beside the machine, level it, and check it with a reference mass.
3. Slide the empty cup out (§1), weigh it, log the reading, and slide it back.
4. **Hands out of the box.** Run one stroke at the pulse under test.
5. When the stages have stopped, look down the slot (x = 22-29 mm): powder clinging to its walls is pushed down into
   the cup first, with §3 step 3's narrow spoon. Then slide the cup out, weigh it, log the reading, and slide it back.
   The dose is this reading less the last one. The calibration's 3.4 g fills about a third of the cup (above), so
   nothing should stand in the slot.
6. Repeat 4-5 for every stroke. If the cup gets above two-thirds full, tip it into the recovered can
   ([P-07f](07f-powder-reuse.md)), and weigh it empty again.
7. At the end, tip the cup into the recovered can, close it, and log the lot and the mass. All the calibration's powder
   is sieved like any recovered powder (*source*: beat 7.0022).

Time: 40-60 min for the calibration (*estimate*, beat 7.0019), plus the 20 cycles' test.

## 3. Emptying the overflow after a build

At safe-to-open, in the unloading sequence of [P-07e](07e-depowder.md):

1. PPE on, respirator included. The plate is under 60 °C; the heat-resistant gloves (S24) are at hand. `ftctl` shows
   SAFE TO OPEN (or IDLE), with no motion command queued or running, and the key is out.
2. Move the hopper to its left park, before hands go in.
3. **Ø40, the slot first.** Look down the slot (x = 22-29 mm). If powder stands in it, the cup is full: lift the slot's
   powder out from the top into the recovered can (a bonded steel can, bonded to the frame with S17), with a narrow
   non-sparking spoon (*gap*: none narrower than the 7 mm slot is in the kit; S18's scoop is 3 in. wide), down to
   about 5 mm below the block's underside (*estimate*), so nothing in the slot rests on the cup. Weigh what came out.
4. Ø40: slide the cup out along +x and lift it. Anything that drops into the deck's pocket is brushed out into the
   dustpan, weighed and logged: a pinch goes to the recovered can, more is a spill inside the box and goes to waste
   ([P-07b](07b-spill-response.md) §3). T3: see §1; no T3 build runs until its cup has a way out.
5. **Weigh the cup with what's in it, then tip it into the recovered can.** Log the overflow's mass: the slot's powder
   (step 3) plus the cup's net, and anything from the pocket. The strokes' doses less the layers' powder should match
   it, which is the build's own check on the cold calibration (*estimate*: a mass balance, §2).
6. Brush the cup clean over the can with the horsehair brush, and refit it.

## 4. Refilling the hopper or emptying the overflow during a build: not allowed yet

**Rule (draft): until all three of these exist, nobody opens FT-1 during a build to refill the hopper or empty the
overflow. A build that needs either is not started; it is shortened or split.** On PR 511's 60 mm hopper (open), a
15 mm Ø40 build runs on one fill and sends about 18 g to the overflow, 72 % of the slot and cup (*model*: PR 511's
`process/out/powder_budget.md`), so it needs neither. This section and §5 are for builds that would: taller Ø40
builds, the hopper as drawn on this branch (35 mm walls, a 15 mm build doesn't fit one fill), a bed packing looser than
about 0.3 (PR 511), and the T3 (§1).

1. **Hold and resume in `ftctl`, with a cool-down and vent inside the hold.** Today every stop ends the build (beat
   8.0032). PR 510 (the supervisor-features run, still open) adds a HELD state and a resume that purges, heats,
   re-homes hot and asks for the arming by hand, off by default until the LSO's and EHS's review. Its hold keeps the
   argon on and the heaters on while the box is under 1 % O₂ (*source*: PR 510's `config.py`, `Hold`), so the plate
   stays hot: a lid-open refill still needs the hold to cool and vent first (§5's table), which PR 510 doesn't do.
2. **The hopper run's decision** on the Ø40's capacity. PR 511 (open) takes the bigger hopper: 60 mm walls, about
   59 g a fill, against about 27.5 g usable as drawn; its slot and cup take about 25 g against the 15 mm build's 18 g
   (*model*: PR 511's `process/out/powder_budget.md`; beat 7.0013's 42 g and 12 cm³ were the hopper's outside and the
   slot alone). A build that needs more than one fill still waits for a written mid-build refill (§5).
3. **For the T3, a way to get the cup out** (§1).

Why not open it hot: the lid opens only after the plate is under 60 °C and the box has vented slowly, which
passivates the fresh condensate gently (*source*: beats 7.0057-7.0058). Air let in onto a 200 °C plate and fresh
condensate is the hazard that rule exists to prevent. In the `now` set the vent is a timed air purge: the exhaust's
percent-range O₂ reading (G6) that ended it at 19.5 % is `later` (`budget-35k/README.md`, the G6 cut). (*Gap*: `ftctl`
still waits for G6's reading before SAFE TO OPEN, and has no timed vent yet, [README](README.md) §4 finding 10.)
Neither the vent's O₂ fault nor G6's lost signal scraps the powder by itself ([P-07f](07f-powder-reuse.md) §1).

## 5. Draft for when §4's three things exist: a planned stop

Written now so the hopper run and `ftctl`'s owners can see what a mid-build stop costs. Each stop runs FT-1's own end
of build and start of build again:

| Step | Who | Time |
|---|---|---|
| `ftctl` holds at a layer boundary, after the scan, with the hopper at its left park; it marks the layer | ftctl | - |
| Cool under argon to under 60 °C | ftctl | 47 min (*model*: 46.6 min, beat 7.0057) |
| Vent slowly: the timed air purge, until `ftctl` shows SAFE TO OPEN (G6's 19.5 % reading is `later`; *gap*: no timed vent in `ftctl` yet, §4) | ftctl | 19 min to 19.5 % (*model*, beat 7.0058) |
| PPE, lid open; refill the hopper ([P-07a](07a-hopper-fill.md) §5) and/or empty the overflow (§3); lid closed | person | 10-20 min (*estimate*) |
| Pressure-decay check and purge to under 1000 ppm | ftctl | 15 min (*model*: 14.6 min, beat 7.0032) |
| Heat to 200 °C and hold, and home hot | ftctl | 9 min (*model*: 8.8 min, beat 7.0034) |
| Resume at the marked layer. The layer camera (MON1) is `later` and the box has no viewing window, so nothing shows a short layer before the resume (*gap*: whether to recoat once first, for `ftctl`'s owners with the hold and resume) | ftctl | - |
| **About 1.7 h a stop** | | *model* sum, plus the person's time |

PR 509 (still open) puts the purge through the low diffuser at about 3 min (*model*: the purge CFD), which would make a
stop about 1.5 h.

And: the build has been cooled to room temperature mid-way, so **mark it as held**, record the layer and the pause,
and keep it out of fatigue tests unless the mark is machined away (*source*: maintenance plan, "If the build is held").
Whether a full cool-down mid-build harms AlSi10Mg is not known: whether the pauses in the studies the plan cites
(NASA MSFC 2020; Moser et al. 2024) let the plate cool wasn't checked (*gap*).

**A cheaper route** for the hopper run to weigh: a powder top-up port that doesn't open the box (a sealed funnel or
cartridge through the lid, purged with argon). It would need no cool-down. It is a design change, not a procedure.
