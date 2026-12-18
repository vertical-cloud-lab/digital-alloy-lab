# P-06c Training and training records

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18 (issue 491),
> revised after an independent review.
> Closes the training part of the every-step video's gap at 2:14:14 (beat 6.0011): "Not written yet: the SOP, the
> service procedure and the training records". The authorized-user list posted in the wall holder (parts.csv S11) is
> made from these records. Level L (alignment) and its records answer the LSO's request of 2026-12-16 (by e-mail) for
> alignment training and its records. Reviewers: the LSO (the laser training, level L, the list's format; questions
> LSO-O3, LSO-T1, LSO-L1 to LSO-L3 and LSO-L7) and
> EHS (the respirator program, the Class D extinguisher, refreshers; questions EHS-T1 to EHS-T3) in
> [`questions-ehs-lso.md`](questions-ehs-lso.md).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What others do

- **BYU:** "All BYU employees must complete all requisite safety training" (*source*: the College of Engineering's
  safety page, as `notes/2026-11-20-safety-sources.md` quotes it). Respirator users need medical clearance, training and
  a fit test before use, and every year after; RMS does the fit test (*source*: parts.csv S13's note, after RMS's
  respiratory protection page). The `now` machine uses the lab's two full-face respirators with P3 filters, so an
  operator is one of the people fit-tested on them, or gets a fit test first (`budget-35k/README.md`; question
  EHS-P1). BYU's laser program, with its training, is behind a BYU sign-in and hasn't been read
  (*source*: `day0/README.md` §1).
- **Oregon State's metal AM lab** (*source*: ATAMI MAML lab SOP rev 2, read 2026-12-17): safety courses first, then a lab
  tour, then hands-on training signed off on a checklist for each tool; respirator (PAPR) users need a medical
  questionnaire, a fit test and EHS's certification, renewed each year; guests are accompanied.
- **NIH's SOP template for 3D printers with metal powders** ends with a training documentation sheet that each user
  signs (*source*: NIH Division of Safety, `3d-printing-sop-for-metal-powders.docx`, read 2026-12-17).

## 2. Levels

| Level | May do | Prerequisites (BYU's) | FT-1 training | Signed off by |
|---|---|---|---|---|
| **A: powder user** | the powder steps, under a level B user: filling the hopper ([P-07a](07a-hopper-fill.md)), the cup and overflow ([P-07c](07c-cup-overflow-refill.md)), depowdering ([P-07e](07e-depowder.md)), sieving ([P-07f](07f-powder-reuse.md)), passivating fines ([P-07h](07h-fines-waste.md)), a small spill ([P-07b](07b-spill-response.md)) | BYU's lab safety training; the respirator program (medical clearance, training, fit test) if EHS requires a respirator or the user chooses one (question EHS-P1); the Class D extinguisher (question EHS-T1) | read the procedures; one session in the glovebox and at the machine with a trainer; each listed step done twice under watch (*estimate*) | a level B trainer |
| **B: operator** | everything in level A, and runs builds ([P-06a](06a-operating-sop.md)): the daily checks, the chain's proof test, the start, the attendance ([P-07i](07i-attendance.md)), the response to faults and emergencies | level A's; BYU's laser safety training as the LSO directs (question LSO-O3) | read the SOP and P-08c; a walk-through of the machine, the chain, the E-stop, the gas panel and the room O₂ monitor; three builds run under a trainer's watch, one with a staged fault (*estimate*) | a level B trainer and the person in charge of the machine; the LSO adds the person to the authorized-user list |
| **C: service** | the service tasks in [P-06b](06b-service.md), one task at a time, with their lockout ([P-06f](06f-lockout-tagout.md) §4) | level B's; BYU's lockout training (question EHS-V1) | P-06f read and initialed; each isolation point locked out and verified once with a trainer; each task done once with a trainer, then signed off for that task only (*estimate*) | the person in charge of the machine |
| **L: alignment** | the alignment tasks in [P-06d](06d-alignment.md) §4 (A1 to A16), each once signed off | level B's; BYU's laser safety course as the LSO directs (question LSO-O3); level C for the tasks done with the box open | P-06d read and initialed; the beam path walked through with the box open and the laser off; the guide-laser tasks (A3 to A6) done twice with a trainer; each closed-box task (A7 to A9 and A11 to A14) once with a trainer before doing it alone; A10 (the back-reflection test) and A15 (the Class 1 check) only by a trainer, with the LSO there (question LSO-L7); what to do after a suspected exposure ([P-06a](06a-operating-sop.md) §9.3) (*estimate*) | a level L trainer; the LSO adds the person to the authorized-user list for alignment (question LSO-L1) |
| **D: HEPA change** | the HEPA change ([P-08a](08a-hepa-change.md)), always as one of two people | level A's, the respirator program in any case (*estimate*: EHS may require it for this task even if not for others) | one dry run with a clean element; the first real change with a trainer (*estimate*) | the person in charge of the machine, and EHS if it asks to (question EHS-T2) |

**Trainers:** at first, the people who commission FT-1 (with the LSO for the laser part). Later, any level B user the
person in charge of the machine names as a trainer; for level L, a level L user the LSO agrees to (question LSO-L1).

**The first alignment team.** Nobody can reach level L the normal way before S2: level L needs level B, and level B's
three supervised builds need an aligned machine. So **before S2, the LSO authorizes the named commissioning team**
for A1 to A16, in writing (question LSO-L7). Each member's record shows that authorization in place of level B's
builds until they have run them, and the team does each task for the first time together, as
[P-06d](06d-alignment.md) §3 says. Whether the LSO wants a baseline eye exam for them is part of LSO-L7.

**Visitors** may watch a build from outside the strip doors, or inside with a trained user beside them; they don't
handle powder or open the box (*estimate*, after Oregon State's "guests are accompanied").

## 3. The checklists

Each level's sign-off is a checklist of the procedure steps above, one line per step, with the date, the trainee's and
the trainer's initials. The checklists are the procedures' own numbered steps, so they change when a procedure changes
(§5).

**Level B also covers** (each a line on the checklist):
1. Where the E-stop, the key, the laser's disconnect, the argon cylinder's valve, the room's Class D extinguisher (the
   Amerex B570), the spill kit, the nearest plumbed eyewash, the building's first-aid kit and the fire alarm are.
   Changing the argon cylinder between builds, and checking it holds the build ([P-06a](06a-operating-sop.md) §4.1
   step 4).
2. What the room O₂ monitor's alarm sounds like, and what to do ([P-06a](06a-operating-sop.md) §9.2).
3. The chain's proof test, with the laser off.
4. What each `ftctl` fault means and what to do ([P-06a](06a-operating-sop.md) §7).
5. Venting the box by hand after a safe stop ([P-06a](06a-operating-sop.md) §7 step 3).
6. The emergency section ([P-06a](06a-operating-sop.md) §9) and the incident plan ([P-08c](08c-incident-plan.md)),
   walked through at the machine.
7. The emission light: what the red, amber and green tiers and the EMISSION ON lamp mean, and the daily check
   ([P-06e](06e-emission-light-signs.md) §2 and §3). In the `now` set the green tier never lights (it waits for G6,
   which is cut), so the box is never opened on green alone: the timed vent and the portable O₂ meter decide
   ([P-06a](06a-operating-sop.md) §7 step 3). The scan controller board's yellow LED is "board ARM", not the amber tier.
8. The scan controller board's beam permit: it starts latched off at power-up and after any permit drop; PERMIT RESET
   is pressed only when the next emission is about to run, and after a drop only once the cause is found and logged
   ([P-06a](06a-operating-sop.md) §4.2 step 9).

**Level L also covers** (each a line on the checklist, *estimate*; the LSO may add to it, question LSO-L1):
1. The beam path from the fiber to the plate, and what can and can't be aligned ([P-06d](06d-alignment.md) §1).
2. The rules ([P-06d](06d-alignment.md) §2): the guide laser only with the box open, never a jumper on the loops,
   nothing above the guide laser outside the closed box, the key in the aligner's pocket and in the switch only during
   a closed-box emission (rule 5), eyewear and the NOTICE sign until the Class 1 check, nothing shiny in the path, no
   vector within 15 mm of the lens axis and marks on the back half of the plate (rule 9), only the board's gate with
   its permits made and the P1 test plug's rules (rule 12), gates of 50 ms or less (rule 13), and PERMIT RESET only
   once the cause of a drop is known (rule 14).
3. Finding a faint guide spot with a camera, never with the main laser (A5).
4. Fitting and removing the targets (MK-18, MK-18b) and the dump (L9) with the box open.
5. Running each closed-box task from `ftctl` and reading its result against the pass mark (P-06d §4).
6. Filling in the alignment log ([`forms/alignment-log.csv`](forms/alignment-log.csv)).
7. What to do when a check fails, and when the LSO is told ([P-06d](06d-alignment.md) §5 step 9, §3).

## 4. Records

- **What is kept per person:** level, date, trainer, each checklist line with the trainee's and the trainer's
  initials, who signed it off and in what role (the LSO for level L's authorization), the procedure's version, each
  prerequisite with its date (the laser course, lab safety, lockout), and whether the respirator clearance and fit test
  are current with their dates. The columns are in [`forms/training-record.csv`](forms/training-record.csv); level
  L's lines are rows like any other level's.
- **What is kept per alignment:** each alignment done, by whom, with its result, in the alignment log
  ([`forms/alignment-log.csv`](forms/alignment-log.csv), [P-06d](06d-alignment.md) §7). A trainee's supervised tasks are
  rows there too, with the trainer as the second person, so the log and the training record agree.
- **The yearly lockout inspection** ([P-06f](06f-lockout-tagout.md) §7) is certified in the service log and noted on
  each level C person's record.
- **Where:** the lab keeps the filled records and the signed sheets. **They don't go in this public repo** (names with
  medical clearance status are personal; CLAUDE.md "This repository is public"). The repo keeps only the blank form.
  Where BYU wants them kept, and for how long, is question EHS-T3.
- **The authorized-user list** posted in S11: names, level, and the date each person's training next falls due. The
  format is the LSO's to set (*source*: `day0/safety-equipment.md` §5, LSO question 7; question LSO-T1).
- **RMS keeps** the respirator fit-test and medical records (*source*: parts.csv S13's note: RMS does the fit test).

## 5. Refreshers, and when training lapses

| Event | What happens |
|---|---|
| Each year | a refresher: the SOP's changes, the emergency section, a walk-through; the respirator fit test (BYU's yearly rule, *source*: S13's note) (*estimate* for the rest) |
| A procedure changes | everyone at that level reads the change and initials it before using it |
| An incident or a near miss | everyone at levels B to D goes through what happened and what changed ([P-08c](08c-incident-plan.md)) |
| Six months without running a build | a supervised build before running alone (*estimate*) |
| The respirator fit test lapses | no open powder work until it is renewed |
| A year without doing an alignment task (level L) | that task again with a trainer before doing it alone (*estimate*) |

## 6. What it costs

The reliability study's fix for "no trained operator free" is to train three operators, at 20–40 person-hours
(*estimate*: beat 8.0063; it takes the days lost a year from 7.2 to 2.8, *model*). Split by level (*estimate*): about
2 h each for level A, 6–8 h plus three supervised builds for level B, and 2 h plus one supervised change for level D for
two of them, with the trainers' time on top. Level C is about 1 h per task plus the lockout course, and level L about
4–6 h on the machine plus the LSO's course, for the one or two people who align (*estimate*). The supervised builds are
real builds, so they cost machine time but no extra argon or powder.
