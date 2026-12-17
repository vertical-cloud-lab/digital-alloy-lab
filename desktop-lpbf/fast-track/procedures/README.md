# FT-1's written procedures (DRAFTS for review with EHS and the laser safety officer)

**Status: every procedure in this folder is a DRAFT for review with BYU's EHS office and the laser safety officer (LSO)
before FT-1's first aluminum build. None of them is approved. Nobody runs FT-1 on powder, or fires its laser above the
guide laser, on the strength of these drafts alone.**

These are the procedures the every-step video ([`../video/every-step/`](../video/every-step/README.md),
https://youtu.be/fHOmK-BAYaE) shows as missing, in red GAP banners ([`GAPS.md`](../video/every-step/GAPS.md)). Issue
491 asked for them; issue 476's follow-up 9 ([`FOLLOWUPS.md`](../video/every-step/FOLLOWUPS.md)) first listed them.
Version 0.1 of each, 2026-12-17.

**How they are labeled.** Every number says where it comes from: *source* (a file or page, named), *model* (a
calculation in the repo), *estimate* (a judgment, to be checked) or *gap* (not settled anywhere yet). The questions only
EHS or the LSO can answer are not answered here: they are in [`questions-ehs-lso.md`](questions-ehs-lso.md), and each
draft says what it assumes until the answer comes.

## 1. The procedures

| ID | Procedure | Closes (beat, time in the video) | Waits on |
|---|---|---|---|
| [P-01](01-receiving.md) | Receiving and inspection: every box, the used laser chain, measuring on arrival, cylinders and powder | 1.0101 (0:19:53) | EHS for hazardous receipts (EHS-R1 to R3); the ordering run for the receiving address and storage plan (1.0119) |
| [P-06a](06a-operating-sop.md) | **Operating SOP**, with the posted emergency section | 6.0011 (2:14:14), the SOP; settles 8.0008 as a daily proof test | the LSO and EHS (LSO-O1 to O5, EHS-O1 to O3); BYU's SOP template |
| [P-06b](06b-service.md) | **Service procedure**: box open, guide laser only; lockout by task; checks after service | 6.0011, the service procedure | the LSO (LSO-V1 to V3), EHS (EHS-V1, V2); IPG's manual for the discharge time |
| [P-06c](06c-training-records.md) | **Training and training records**: levels A to D, checklists, refreshers | 6.0011, the training records; 8.0063 | the LSO's laser course and list format (LSO-O3, LSO-T1); EHS (EHS-T1 to T3) |
| [P-07a](07a-hopper-fill.md) | Drying, weighing out and **filling the hopper** (in the box, by default; the glovebox route and what it needs) | 7.0016 (2:42:40); 7.0011 and 7.0014 in part | EHS on PPE (EHS-P1 to P4); the hopper run for the capacity and drying setting |
| [P-07b](07b-spill-response.md) | **Spill response**, built on PR 266's fire steps | 7.0017 (2:42:56) | EHS on spill size and waste (EHS-S1 to S3) |
| [P-07c](07c-cup-overflow-refill.md) | **The calibration cup and the overflow**; refilling and emptying during a build | 7.0020 (2:43:44), 7.0071 (2:56:56), 7.0013's "not written" rows | `ftctl`: calibration from IDLE, and hold and resume; the CAD: the T3 cup (§4 below) |
| [P-07d](07d-substrate-disc.md) | **The disc**: fitting order, torque, flatness check, reconditioning, **reuse limit** | 7.0025 (2:45:06), 7.0069 (2:56:30) | the fasteners run for the torque; the shop for blasting and skimming |
| [P-07e](07e-depowder.md) | **Unloading and depowdering**, and where it happens | 7.0064 (2:55:24); 7.0060–7.0066 | EHS on the vacuum (EHS-P5) |
| [P-07f](07f-powder-reuse.md) | **Sieving and the powder reuse limit**; the powder inventory | 7.0065 (2:55:37); 7.0073 | EHS on the room's powder limit (EHS-P6) |
| [P-07g](07g-coupon-removal.md) | **Taking the coupons off the disc**: saw or wire EDM, and who | 7.0067 (2:56:03) | the commissioning run for the coupons' acceptance test (7.0068) |
| [P-07h](07h-fines-waste.md) | **Passivation and disposal of fines** and other powder waste | 7.0074 (2:57:39) | EHS and its waste contractor (EHS-W1 to W4) |
| [P-07i](07i-attendance.md) | **Attendance** for long and overnight builds | 7.0052 (2:52:14) | EHS and the LSO (EHS-A1 to A3, LSO-A1) |
| [P-08a](08a-hepa-change.md) | **HEPA filter change**: closed under argon, opened in the glovebox, into mineral oil | 8.0026 (3:05:21), 8.0062 (3:12:52) | the gas and filtration run for the element, its change point and the gauge; EHS (EHS-H1 to H4) |
| [P-08b](08b-dust-hazard-analysis.md) | **Dust hazard analysis**: the lab's input for EHS's DHA | 8.0064 (3:13:14), with P-08c; the analysis 6.0009 gates powder on | EHS (EHS-D1 to D6) |
| [P-08c](08c-incident-plan.md) | **Incident plan**, and the written emergency plan NFPA 660 asks for at 5 lb | 8.0064 (3:13:14), with P-08b | EHS (EHS-I1 to I4), the LSO (LSO-I1) |

**What gets posted** in the wall holder by the strip doors (parts.csv S11): P-06a with its emergency section, P-06b,
the authorized-user list from P-06c, and a one-page copy of P-07b §1 and §2.

## 2. The forms

Blank templates, one row of example each. Filled logs are the lab's records; **filled training records stay off this
public repo** (P-06c §4).

| Form | Used by |
|---|---|
| [`forms/receiving-log.csv`](forms/receiving-log.csv) | P-01 |
| [`forms/powder-log.csv`](forms/powder-log.csv) | P-01, P-07a, P-07b, P-07e, P-07f, P-07h, P-08a: every movement of powder, and the room's running total |
| [`forms/disc-log.csv`](forms/disc-log.csv) | P-07d |
| [`forms/attendance-log.csv`](forms/attendance-log.csv) | P-06a, P-07i |
| [`forms/service-log.csv`](forms/service-log.csv) | P-06b, P-08a, P-08b §8 |
| [`forms/training-record.csv`](forms/training-record.csv) | P-06c |

The machine's own logs stay where they are: `ftctl`'s build log, and the downtime log
(`desktop-lpbf/reliability/downtime-log.csv`).

## 3. Parts the procedures need

PR 473 (the fastener-level BOM, `bom-full/`) is still open, so its files aren't edited here. The tools and consumables
the drafts need that neither parts.csv nor PR 473's lines have are rows in PR 473's line format, for it to take in:
[`bom-rows-for-pr473.csv`](bom-rows-for-pr473.csv). Each row's `area` column says which `lines/` file it belongs in.
There are 17 rows. They come to about $1,500 for FT-1, at prices read on the vendors' own pages on 2026-12-17 (all
17; *source*: each row's `price_source`). Two rows are at zero quantity: the glove bag and a vacuum oven, in case
neither the lab's nor the shop's can be used.
The remaining-gaps run (issue 495, PR 517, in progress) plans its own picks for the balance, the sieve and the vacuum
oven: where both exist, its part numbers win, and these rows only say what the procedures need from them.

## 4. Findings for other threads

Found while drafting; not changed here, because each belongs to another run.

1. **The T3 bed's calibration cup can't come out** (CAD, `cad/ft_model.py`, read 2026-12-17). The Ø40 cup (MK-16) sits
   under the 80 mm block's overflow slot with 1 mm of headroom, and its deck pocket runs from x = 20 to 62 mm, so it
   slides out past the block's edge and lifts. The T3 cup (MK-30, 7.4 × 58 mm inside) sits under the T3 block's slot
   (x = 58–63 mm, block to x = 68) with 1 mm of headroom in a pocket only 11 × 62 mm: it can't come out without lifting
   the T3 block. For the hopper thread (issue 492, PR 511) and the CAD ([P-07c](07c-cup-overflow-refill.md) §1).
2. **`ftctl` can't cool and vent after a safe stop.** Its safe stop ends in STOPPED with the argon flowing and the heaters
   off; COOLDOWN and VENT run only at the end of a good build (its state table allows SAFE_STOP to COOLDOWN, but no code
   takes it, on the base branch or on PR 510's). P-06a §7 vents by hand until a command exists. For the supervisor
   thread (issue 490, PR 510), as are items 3 to 5.
3. **`ftctl`'s dose calibration runs from READY** (after the purge and the heat). P-07c calibrates cold, in air, with the
   lid open, so it needs the routines to run from IDLE, pausing for each reading.
4. **Hold and resume** (beats 8.0032, 8.0033) are what P-07c's mid-build refill and P-07i's longer builds wait on.
   PR 510 adds them (HELD, off by default), but its hold keeps the plate hot under argon. A refill with the lid open
   needs a cool-down and vent inside the hold, then PR 510's resume ([P-07c](07c-cup-overflow-refill.md) §4).
   PR 510 also lists INTERLOCK_OPEN among the faults that hold a build instead of ending it; whether the LSO accepts
   that is question LSO-O5.
5. **The build start is one number** (`Motion.piston_build_start_mm`, 15.5 mm, an estimate). A reconditioned disc is
   thinner, so P-07d asks for a per-disc setting.
6. **The HEPA housing needs isolation valves** to be changed safely after an aluminum build: two 1/2 in. stainless ball
   valves with unions, where the housing now hangs on a hex nipple under the check valve (G3b, G4). For the gas and
   filtration thread (issue 495, PR 517), with the element, its change point and the pressure-drop gauge (8.0020, 8.0061)
   ([P-08a](08a-hepa-change.md) §3). PR 517's gauge taps would go between the housing and these valves, so the gauge
   reads the housing alone.
7. **Nothing reaches a person outside CB 154** when a build stops, and nothing detects smoke over the machine. P-07i
   keeps every build attended until both exist; whether the room's own detection covers it is EHS's (EHS-A2).
8. **The chain's proof test: daily.** `control/ftctl/commission.py` says daily, the maintenance plan monthly (beat
   8.0008). The SOP takes daily, as PR 509 (issue 493, still open) settles it.
9. **The operator's screen and commands aren't written.** The SOP names `ftctl`'s states and prompts, not buttons.

## 5. What these drafts don't settle

Left to other runs, as issue 491 set out. Each PR was still open on 2026-12-17; the last column is what its branch
said at 05:00 UTC, and the drafts quote it as that run's (*model* or *source*, as the run labels it). Check each
against the PR when it merges.

| What | Whose | Where | On its branch, 2026-12-17 |
|---|---|---|---|
| The HEPA element, its change point and the pressure-drop gauge | the remaining-gaps run (gas, filtration, ordering) | issue 495, PR 517 | keep McMaster 9179K14 in the 5169K72 housing, with two spares; a Dwyer MSX-W12-IN-LCD gauge across the housing (G4b, to the Pi as G-17); change the Ø40's element at a 7.5 mbar rise over its new reading at the build flow, recomputed at commissioning. [P-08a](08a-hepa-change.md) §2 uses these |
| The receiving address and the storage plan | the same run | issue 495, PR 517 | not there yet |
| The coupons' acceptance limit | the commissioning run | issue 489, PR 508 | Archimedes (ASTM B311) at least 98.5 % of 2.67 g/cm³ on cubes A, d and e; a section at most 1.5 % porous; no cracks. [P-07g](07g-coupon-removal.md) §4 points to it |
| The hopper's capacity, the powder per build and the drying time | the hopper run | issue 492, PR 511 | the drawn Ø40 hopper holds about 27.5 g usable, so a 15 mm build is not one fill; no drying time yet. P-07a and P-07c quote it |
| The disc's screw torque and its tool | the fasteners run | issue 485, PR 498 | 0.15 N·m for the Ø40 disc's M2 flat heads (Wera 7430), 0.45 N·m for the T3 substrate's M3 socket heads (Wera 7440). [P-07d](07d-substrate-disc.md) uses them |
| Hold and resume, and the other `ftctl` requests in §4 | the supervisor run | issue 490, PR 510 | HELD and resume, off by default until the LSO's and EHS's review; the plate stays hot in a hold; a UPS read over NUT. §4 items 2-5 stand (see [P-07c](07c-cup-overflow-refill.md) §4) |

## 6. Sources read for these drafts

Besides the repo's own files (each draft names them):
- NIH Division of Safety, *Standard Operating Procedure (SOP) for 3D Printers with Metal Powders* (template,
  [docx](https://ors.od.nih.gov/sr/dohs/Documents/3d-printing-sop-for-metal-powders.docx), read 2026-12-17): attendance,
  remote monitoring, respirator approval, waste and a training sheet.
- Oregon State University ATAMI, *MAML (Metals Additive Manufacturing Lab) SOP*, rev 2
  ([pdf](https://atami.oregonstate.edu/sites/atami.oregonstate.edu/files/maml_lab_sop_rev2.pdf), read 2026-12-17):
  training and sign-off, respirator certification, interlocks, guests.
- Secondary summaries of NFPA 652's dust hazard analysis rules (read 2026-12-17), and PR 266's
  [`powder-spec.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/powder-spec.md)
  §6 for NFPA 660's text. The NFPA standards themselves need an account and weren't read.
- BYU's Risk Management and Safety policy, as `desktop-lpbf/notes/2026-11-20-safety-sources.md` quotes it (incident
  reporting).

Edison was not used: its task API returned "402 Payment Required" on 2026-12-17.
