# FT-1's written procedures (DRAFTS for review with EHS and the laser safety officer)

**Status: every procedure in this folder is a DRAFT for review with BYU's EHS office and the laser safety officer (LSO)
before FT-1's first aluminum build. None of them is approved. Nobody runs FT-1 on powder, or fires its laser above the
guide laser, on the strength of these drafts alone.**

These are the procedures the every-step video ([`../video/every-step/`](../video/every-step/README.md),
https://youtu.be/fHOmK-BAYaE) shows as missing, in red GAP banners ([`GAPS.md`](../video/every-step/GAPS.md)). Issue
491 asked for them; issue 476's follow-up 9 ([`FOLLOWUPS.md`](../video/every-step/FOLLOWUPS.md)) first listed them.
Version 0.1 of each, 2026-12-17; version 0.2 of each, 2026-12-18, after four independent reviews (§6).

**How they are labeled.** Every number says where it comes from: *source* (a file or page, named), *model* (a
calculation in the repo), *estimate* (a judgment, to be checked) or *gap* (not settled anywhere yet). The questions only
EHS or the LSO can answer are not answered here: they are in [`questions-ehs-lso.md`](questions-ehs-lso.md), and each
draft says what it assumes until the answer comes.

## 1. The procedures

| ID | Procedure | Closes (beat, time in the video) | Waits on |
|---|---|---|---|
| [P-01](01-receiving.md) | Receiving and inspection: every box, the used laser chain, measuring on arrival, cylinders and powder | 1.0101 (0:19:53) | EHS for hazardous receipts, the cylinder and the powder (EHS-R1 to R4); the LSO before the laser is powered (LSO-R1); the ordering run for the receiving address and storage plan (1.0119) |
| [P-06a](06a-operating-sop.md) | **Operating SOP**, with the posted emergency section | 6.0011 (2:14:14), the SOP; settles 8.0008 as a daily proof test | the LSO and EHS (LSO-O1 to O8, EHS-O1 to O8); BYU's SOP template |
| [P-06b](06b-service.md) | **Service procedure**: box open, guide laser only; lockout by task; checks after service | 6.0011, the service procedure | the LSO (LSO-V1 to V3), EHS (EHS-V1, V2, A1, O8); IPG's manual for the discharge time |
| [P-06c](06c-training-records.md) | **Training and training records**: levels A to D and L (alignment), checklists, refreshers | 6.0011, the training records; 8.0063; the LSO's e-mail (alignment training and its records) | the LSO's laser course and list format, and the first alignment team (LSO-O3, LSO-T1, LSO-L1, LSO-L7); EHS (EHS-T1 to T3) |
| [P-06d](06d-alignment.md) | **Alignment**: the beam path, the scan field, the focus and the power; the guide laser only with the box open; tasks A1 to A16 with their pass marks; the alignment log | the LSO's e-mail of 2026-12-16 (written alignment procedures) | the LSO (LSO-L1 to L7; **L4, L5 and L7 before S2's first emission**: the board's beam permit has no permitted path before the gas and G6 exist); IPG's manual (the guide laser); PR 508's pass marks |
| [P-06e](06e-emission-light-signs.md) | **The emission light, the laser signs and the labels**: what lights when, the daily check, every sign and label with its wording and place | the LSO's e-mail (an emission light and signage) | the LSO (LSO-S1 to S5, LSO-L5); the station's LASER START and PERMIT RESET (PR 506); EHS for the room's door (EHS-I4) |
| [P-06f](06f-lockout-tagout.md) | **Lockout/tagout**: FT-1's energies (E1 to E12), the lockout points by task, the steps, the meter test, group and shift lockout, the yearly inspection | the LSO's e-mail (lockout where maintenance has a shock hazard); replaces P-06b §4's table | EHS (EHS-V1, V2, EHS-L1 to L4, EHS-O8: the room O₂ monitor goes dark with the cabinet's lockout) and the LSO (LSO-V3) |
| [P-07a](07a-hopper-fill.md) | Drying, weighing out (in the glove bag) and **filling the hopper** (in the box, by default; filling it off the machine and what that needs) | 7.0016 (2:42:40); 7.0011 and 7.0014 in part | EHS on PPE (EHS-P1 to P4); the hopper run for the capacity and drying setting |
| [P-07b](07b-spill-response.md) | **Spill response**, built on PR 266's fire steps | 7.0017 (2:42:56) | EHS on spill size and waste (EHS-S1 to S3) |
| [P-07c](07c-cup-overflow-refill.md) | **The calibration cup and the overflow**; refilling and emptying during a build | 7.0020 (2:43:44), 7.0071 (2:56:56), 7.0013's "not written" rows | `ftctl`: calibration from IDLE, and hold and resume; the CAD: the T3 cup (§4 below) |
| [P-07d](07d-substrate-disc.md) | **The disc**: fitting order, torque, flatness check, reconditioning, **reuse limit** | 7.0025 (2:45:06), 7.0069 (2:56:30) | the fasteners run for the torque; the shop for blasting and skimming |
| [P-07e](07e-depowder.md) | **Unloading and depowdering**, and where it happens | 7.0064 (2:55:24); 7.0060–7.0066 | EHS on the vacuum (EHS-P5) |
| [P-07f](07f-powder-reuse.md) | **Sieving and the powder reuse limit**; the powder inventory | 7.0065 (2:55:37); 7.0073 | EHS on the room's powder limit (EHS-P6) |
| [P-07g](07g-coupon-removal.md) | **Taking the coupons off the disc**: saw or wire EDM, and who | 7.0067 (2:56:03) | the commissioning run for the coupons' acceptance test (7.0068) |
| [P-07h](07h-fines-waste.md) | **Passivation and disposal of fines** and other powder waste | 7.0074 (2:57:39) | EHS and its waste contractor (EHS-W1 to W4) |
| [P-07i](07i-attendance.md) | **Attendance** for long and overnight builds | 7.0052 (2:52:14) | EHS and the LSO (EHS-A1 to A3, LSO-A1) |
| [P-08a](08a-hepa-change.md) | **HEPA filter change**: the housing closed on its isolation valves (its gas unknown), opened in the argon-flushed glove bag with an O₂ reading, the element dropped into mineral oil | 8.0026 (3:05:21), 8.0062 (3:12:52) | the gas and filtration run for the element, its change point and the gauge (PR 517; the box gauge until G4b); EHS (EHS-H1 to H5, EHS-O8): **no change after an aluminum build until EHS-H1, H2, H3 and H5 are answered** |
| [P-08b](08b-dust-hazard-analysis.md) | **Dust hazard analysis**: the lab's input for EHS's DHA, with scenarios and recommendations | 8.0064 (3:13:14), with P-08c; the analysis 6.0009 gates powder on | EHS (EHS-D1 to D6) |
| [P-08c](08c-incident-plan.md) | **Incident plan**, and the written emergency plan NFPA 660 asks for (its fire department notice starts at 5 lb; the plan itself has no threshold, by the committee draft) | 8.0064 (3:13:14), with P-08b | EHS (EHS-I1 to I4, EHS-O7, EHS-O8), the LSO (LSO-I1) |

**What gets posted** in the wall holder by the strip doors (parts.csv S11): P-06a with its emergency section, P-06b,
P-06d, P-06f's energy table (§3) on one page, the authorized-user list from P-06c, and a one-page copy of P-07b §1 and
§2 ([P-06e](06e-emission-light-signs.md) §4 #11).

**The LSO's e-mail of 2026-12-16** asked for four things, and each has a draft: written alignment procedures (P-06d),
alignment training and its records (P-06c's level L, `forms/alignment-log.csv`), an emission light and signage
(P-06e), and lockout wherever maintenance has a shock hazard (P-06f). P-06b, the service procedure, is the written
maintenance procedure the LSO's office also asked for (`budget-35k/README.md`, "Kept"). After the independent review
of these four (§6), three of the LSO's answers come before S2's first emission: how the scan controller board's beam
permit is made before the gas exists (LSO-L4), a PERMIT RESET outside the board's box (LSO-L5), and who may align
before anyone holds level L (LSO-L7). Two gaps in the machine hold the first build as well: the board's PERMIT RESET
has no panel button yet, and `ftctl` can't purge without the exhaust's O₂ transmitter (G6), which the $35k plan defers
(§4 findings 20 and 22).

## 2. The forms

Blank templates, one row of example each. Filled logs are the lab's records; **filled training records stay off this
public repo** (P-06c §4).

| Form | Used by |
|---|---|
| [`forms/receiving-log.csv`](forms/receiving-log.csv) | P-01 |
| [`forms/powder-log.csv`](forms/powder-log.csv) | P-01, P-07a, P-07b, P-07e, P-07f, P-07h, P-08a: every movement of powder, and the room's running total |
| [`forms/disc-log.csv`](forms/disc-log.csv) | P-07d |
| [`forms/attendance-log.csv`](forms/attendance-log.csv) | P-06a, P-07i |
| [`forms/service-log.csv`](forms/service-log.csv) | P-06b, P-06e §4 (labels), P-06f (lockouts, the yearly inspection), P-08a, P-08b §8 |
| [`forms/training-record.csv`](forms/training-record.csv) | P-06c (levels A to D and L) |
| [`forms/alignment-log.csv`](forms/alignment-log.csv) | P-06d: every alignment task done, with its result |

The machine's own logs stay where they are: `ftctl`'s build log, and the downtime log
(`desktop-lpbf/reliability/downtime-log.csv`).

## 3. Parts the procedures need

The tools and supplies the drafts need that neither parts.csv nor `bom-full/` has are rows in
[`tools-and-supplies.csv`](tools-and-supplies.csv): 20 of them, in `bom-full/lines/`'s format (each row's `area` says
which `lines/` file it would go in), with the $35,000 plan's phase columns. Their prices were read on the vendors' own
pages on 2026-12-17 and 2026-12-18 (*source*: each row's `price_source`).

**None of them adds to the `now` total,** so `bom-full/check.py --cap` still passes at $34,971, $29 under the cap
(*source*: the check, run 2026-12-18, after the scan controller board and its enclosure came into `now`, issue 551).
The one change the procedures made in `bom-full/` itself is a third plug lockout for the chiller's plug (S26, B0522,
+$20; [P-06f](06f-lockout-tagout.md) §8).

- **Borrowed or the lab's** (`lab`, 11 rows): the 0.001 g balance; the feeler set, straightedge, micrometer and
  engraver, from BYU's shops; a small funnel and small closed cans, from the atomizer lab; a touch-free thermometer and
  a 0.1 g top-loading balance for the HEPA change ([P-08a](08a-hepa-change.md) §4); a vacuum oven at zero quantity; and
  a pint of mineral oil for the oil-damp wipes, needed from the first powder build, of which none is on record (*gap*;
  EHS-W5). Bought, they would come to about $1,000, the 0.001 g balance $410 of it. Neither the balance nor the funnel
  and the cans ($89.45 before tax) fit the $29 left (finding 15): they are borrowed until a matching cut is found, which
  the budget thread (issue 544) chooses.
- **`later`** (9 rows, about $610 and the close nipples, not priced): the 63 µm sieve with its pan and lid (until then
  recovered powder isn't reused, [P-07f](07f-powder-reuse.md) §1, unless PR 517's "the lab's sieve" holds, see below);
  goggles, only if EHS wants half masks (EHS-P1); the gallons of mineral oil for passivation, only if EHS accepts oil
  (EHS-W1); and the HEPA housing's two isolation valves, four unions, four plugs and four close nipples, before
  its first change after an aluminum build ([P-08a](08a-hepa-change.md) §3).
- The glove bag the drafts use is the plan's own (`budget-35k/adds.csv` A01).

**Why they aren't lines in `bom-full/` yet.** PR 473 merged on 2026-12-17, but `bom_full.py` numbers its rows
(B0001, B0002 ...) after sorting them, so a new row renumbers every row sorted after it, and `budget-35k/decisions.csv`
keys some of its decisions by those numbers (B0501, B0207 and others). Adding rows without moving those keys is for the
budget thread's tooling; these rows are ready for it to take in.

The remaining-gaps run (issue 495, PR 517, open) plans its own balance, sieve and vacuum oven: where both exist, its
part numbers win, and these rows only say what the procedures need from them. On its branch (read 02:07 UTC,
2026-12-18) the balance (P4, an Ohaus Scout STX223) and the same Gilson sieve stack (P5) are rows at $0 under the
cap, "already in the lab": the lab's own balance if it reads 0.01 g with 200 g on it, and the atomizer lab's 63 µm
sieve if it is stainless and can be kept for AlSi10Mg (*source*: its `budget-35k/decisions.csv`). The build powder
(P2, 10 kg, $830) and its hazmat freight (about $100) are `now`, paid for by moving the second cylinder's header
set (G2b) to `later`; the vacuum oven (P3) and the HEPA gauge (G4b) are `later`; and its headroom is $43. With this
branch's +$20 plug lockout, the two together would leave about $23 (*model*: the two branches' totals). If it merges
that way, the balance and the sieve here are the lab's, P-07f's sieve check is of the lab's sieve, and the borrowed
balance in finding 15 is settled.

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
   reads the housing alone. As drawn there is no room for them: each port's stack of nipple, union and valve needs
   about 110 mm (*estimate*), but the inlet hangs only 30 mm under the CB75 and the outlet is about 40 mm from G6's
   face; the keep-out comment in `cad/ft_electrical.py` (line 78) doesn't match where `gv_model.py` draws the housing.
   The CAD also puts the check valve before the HEPA and draws no duct to the building exhaust, where
   `../README.md` §3.4 has the HEPA first, then the check valve, then the building exhaust.
7. **Nothing reaches a person outside CB 154** when a build stops, and nothing detects smoke over the machine. P-07i
   keeps every build attended until both exist; whether the room's own detection covers it is EHS's (EHS-A2).
8. **The chain's proof test: daily.** `control/ftctl/commission.py` says daily, the maintenance plan monthly (beat
   8.0008). The SOP takes daily, as PR 509 (issue 493, still open) settles it.
9. **The operator's screen and commands aren't written.** The SOP names `ftctl`'s states and prompts, not buttons.
10. **`ftctl` needs the exhaust's percent-O₂ reading that the $35,000 plan defers** (G6, `budget-35k/README.md`, the
    G6 cut: "the lid opens after a timed air purge"). `ftctl` reads it (`o2_pct`) in three places: the vent waits for
    19.5 % before SAFE TO OPEN (`supervisor.py`), a lost signal faults (O2_HIGH), and the trace cell (G5) is opened to
    the exhaust only once the percent sensor reads under 1.5 %, so the cell never sees air. Without G6, `ftctl` needs
    a timed vent and another way to keep the trace cell out of air. The scan controller board needs it too: its beam
    permit P1 waits for the sample valve, which opens only below 1.5 %, so without G6 the board never permits the
    beam (finding 20). For the supervisor thread (issue 490, PR 510) and the budget thread (issue 544). P-06b §3
    marks it as a gap.
11. **The stack light's green tier has two names:** READY in `cad/ft_electrical.py`, SAFE TO OPEN in
    `control/io-list.csv` and `ftctl` (BEACON at SAFE_TO_OPEN). [P-06e](06e-emission-light-signs.md) uses SAFE TO
    OPEN. In the `now` set it never lights, since SAFE TO OPEN waits for G6 (finding 10), so P-06e and P-06c say
    never to open on green alone. For the CAD and wiring thread.
12. **`ftctl` doesn't check the emission indicator's own signal.** `arm()` waits for the laser's status bit after EMON,
    not for LASER_EMISSION, the opto input on the output that lights the red lamp. The two are parallel branches of
    one output, so waiting for both would catch a dead output or its feed before the first layer, not a dead lamp
    ([P-06e](06e-emission-light-signs.md) §7). For the supervisor thread.
13. **`ftctl` expects the thermocouples the $35,000 plan defers** (MON6 and C7, `budget-35k/README.md`, the extra
    thermocouples' cut, after the first coupons). `supervisor.py` faults TC_OPEN when the window ring's, the beam
    tube's, the box air's or the stage body's thermocouple reads open (the MCC 134's channels 0 to 3,
    `control/io-list.csv` P-02), so as written it won't run without them. The stage body's (channel 3) has no
    `bom-full/` row at all, `now` or `later` (*gap*). Three watches go with them: the window ring's warning at 55 °C and
    stop at 65 °C (a fouled cover slide), the beam tube's STRAY_BEAM at 60 °C, and the box air's hold at 45 °C and stop
    at 50 °C, which keep the Zaber stages inside their 50 °C rating (`config.py`). The 75 °C bimetal switches on the
    tube and the ring (S6) stay in the chain as the backstop (io-list S-12). Either `ftctl` gets a setting for the
    missing channels and the stages' temperature is watched another way, or the two patches with their plugs, sockets
    and cable (B0492, B0444, B0445, B0498: $168.64) come back into `now` with a matching cut: they fitted the $234 left
    on 2026-12-17, but not the $29 left since the scan controller board came in (2026-12-18). The box-air probe and its
    union (B0491, B0448) add $120 more. The patches' maker quotes 14 weeks (Digi-Key, read 2026-12-17), so `later` means
    months. For the budget thread (issue 544) and the supervisor thread (issue 490, PR 510).
    [P-06a](06a-operating-sop.md) §5 marks it as a gap.
14. **What closes the camera and light ports' places until their blocks come?** The $35,000 plan defers the port
    blocks, windows and seals (MK-19, MK-20, MK-21: "the port places stay clear"; `lean/README.md` "Keep the ports'
    places clear"). If the box's door and walls are made with the ports' bores, each needs a metal blank with a seal
    until then: an open bore is a hole in the Class 1 enclosure and in the argon. If they are made without, fitting the
    ports later means machining a box that has seen powder, which the lean plan set out to avoid. For the CAD and
    fabrication thread; [P-06e](06e-emission-light-signs.md) §4 #3 labels the blanks, if fitted, in the port
    windows' place.
15. **No 0.001 g balance in the `now` set.** P-07a weighs each build's powder, and P-07c's dose calibration weighs a
    0.050 g layer and a 0.100 g dose (*model*, beat 7.0019), so both need milligrams (GAPS.md 6.0074 asks for the
    same). parts.csv's `now` rows and `bom-full/` have no balance. The procedures' pick, an A&D EJ-123, is $410
    (*source*: Scales Plus, read 2026-12-17), which doesn't fit the $29 left under the cap, so the drafts borrow a
    balance ([`tools-and-supplies.csv`](tools-and-supplies.csv)). PR 517 (read 2026-12-18) now counts the lab's own
    balance at $0 if it reads 0.01 g with 200 g on it (§3); P-07a's and P-07c's 0.001 g readings need a check of that
    balance's readability too: at 0.01 g one stroke's dose reads only to 10-20 %, and `commission.py` needs a reading
    after every stroke, where PR 517 weighs ten strokes at a time ([P-07c](07c-cup-overflow-refill.md) §2). For the
    budget thread (issue 544), the remaining-gaps thread (issue 495, PR 517) and the commissioning thread (PR 508).
16. **No argon for the glove bag during a HEPA change.** [P-06f](06f-lockout-tagout.md)'s lockout for the HEPA task
    closes FT-1's one cylinder (E8), and no hose from a cylinder to the bag is drawn ([P-07a](07a-hopper-fill.md) §1).
    So [P-08a](08a-hepa-change.md) §4 step 8 has no argon for the bag, and the element isn't changed after an aluminum
    build until that is settled (question EHS-H5). For the gas and filtration thread (issue 495, PR 517) and EHS.
17. **The glove bag may not last.** The plan buys one AtmosBag (`budget-35k/adds.csv` A01) and calls it "single use"
    (`budget-35k/README.md`, the glovebox's cut), but the drafts use it every session: weighing out before each build
    (P-07a), depowdering after it (P-07e), sieving (P-07f), passivating (P-07h) and the HEPA change (P-08a). If one
    bag lasts one session, the bags cost about $130 a session (*estimate*: A01's price), outside the `now` total. How
    many sessions a bag lasts is a *gap*; it is looked over before each use (P-07a §7). For the budget thread (issue
    544).
18. **The chiller's loss-of-water time isn't modeled.** Beat 8.0068's 1.6 to 2.9 min before the laser stops is for the
    building's chilled-water loop (L10w), which is `later`; the `now` set has the TEYU CW-6000DN chiller in its place
    (`budget-35k/adds.csv` A06) ([P-07i](07i-attendance.md) §2.C). For the cooling thread.
19. **The room O₂ monitor runs on FT-1's cabinet supply.** S4 (a Macurco OX-6) is on the cabinet's 24 V
    (`control/power-budget.csv`, "2 x OX-6"; io-list G-07), and it is the only O₂ monitor in CB 154 that the repo knows
    of (S4's note), so locking out or unplugging the cabinet, or a power cut (PR 500's `install/ups.md`), leaves the
    room with none, the atomizer's argon included. [P-06f](06f-lockout-tagout.md) §3 E6 bleeds the argon before the
    cabinet is locked and uses no argon while the monitor is dark (EHS-O8). For the wiring thread (PR 506): a supply no
    FT-1 lockout touches.
20. **The scan controller board can't permit the beam at S2, and `ftctl` can't purge without G6.** The board's permit
    P1 needs the trace O₂ analyzer's relay and the sample valve's coil (`control/scan-controller/design/spec.md`, P1).
    At S2 neither exists (`cad/README.md`: the gas comes at FT-0). From FT-0 on, `ftctl` opens the sample valve only
    once the exhaust's percent O₂ transmitter (G6) reads under 1.5 %, and faults O2_HIGH when G6's signal is missing
    (a 4-20 mA loop under 3.6 mA). G6 is `later` (`budget-35k/README.md`, item 19), so as written
    (`control/ftctl/supervisor.py`, on this branch and on PR 510's, read 02:50 UTC 2026-12-18) no build can purge, and
    P1 is never made. `ftctl` needs a way to run without G6 (the sample valve opened after a timed purge, say) before
    the first build, or G6 goes back to `now`. [P-06d](06d-alignment.md) allows only an LSO-approved, labeled test
    plug on the permit's inputs (LSO-L4), never a function generator or a jumper on the laser's modulation input, as
    PR 556's plan for the laser's 30-day check drafts. For issue 551, the supervisor thread (PR 510), the budget
    thread (issue 544) and PR 556.
21. **The power ladder holds the gate past the board's dwell limit, and PR 556's grid crosses the keep-out.** PR 508's
    `power_ladder` circles the dump in 5 s lists with the gate on, and the board ends any single gate-on after about
    100 ms (430 ms with JP2), latching the permit off. Its `dump_circle_layer` holds the gate too: it chains about 32
    loops of the Ø10 mm circle into one gate of about 1 s. The lists need breaking into short gates (one 31 ms loop a
    gate), with the duty in the calorimetric power (PR 508's burned grid already leaves out the crosses near the lens
    axis). PR 556's correXion grid (`control/ftctl/fieldcal.py` on its branch: a 5 mm pitch over Ø60 about the plate's
    center, 113 crosses) puts 12 crosses within 15 mm of the lens axis at (0, −30), one of them on it, where
    [P-06d](06d-alignment.md) §2 rule 9 allows no vector. PR 508 also re-checks 300 W after any cover-slide change,
    which is every build while the slides are changed every build; [P-06d](06d-alignment.md) A8 measures each used
    slide instead. For the commissioning thread (PR 508) and the scan controller's software thread (PR 556).
22. **The operator station is short of buttons.** The `now` box (B0426) has four holes: the E-stop, the key, SAFETY
    RESET and the EMISSION ON lamp. There is no LASER START (io-list S-14), the key bought (B0435) is 1 NO + 1 NC
    where io-list S-11 needs 3 NO, and the board's J9 PERMIT RESET is on no station, while its own SW2 is inside a box
    opened only under lockout, so nothing can fire until the button is wired ([P-06d](06d-alignment.md) rule 14;
    [P-06e](06e-emission-light-signs.md) §7 finding 3; LSO-L5). PR 506 (open, read 02:20 UTC 2026-12-18) adds START, a
    five-hole station and a 3-NO key in `now`; the PERMIT RESET button is left. For the wiring thread (PR 506) and
    issue 551, inside the cap or as a named cut.
23. **`ftctl` can't open one argon valve by hand.** A lockout of the cabinet needs the argon line bled first, while
    the 24 V valves can still open ([P-06f](06f-lockout-tagout.md) §5 step 3), and the vent after a safe stop is by
    hand (finding 2). For the supervisor thread (PR 510).
24. **PR 506 cuts a plug lockout that P-06f needs.** Its branch drops B0522 from two to one, since "the laser is
    locked out at Facilities' lockable disconnect" (W32). The laser's disconnect never used one; P-06f needs one for
    each of the three 120 V plugs: the cabinet's, the stages' supply's and the chiller's (this branch has three,
    +$20). Without them, each plug stays in the authorized person's sight and reach under the cord-and-plug exception
    ([P-06f](06f-lockout-tagout.md) §8; EHS-V1). On its branch the cap's headroom is now $4 (read 02:56 UTC
    2026-12-18, after a $46 needle valve), so the two lockouts between its one and P-06f's three (about $40, *source*:
    B0522 at $20) need a cut the budget thread picks. For the wiring thread (PR 506) and the budget thread (issue
    544).
25. **The laser's circuit is now 208 V on 20 A** (PR 500, open: Facilities' walkthrough of Dec 17), with a lockable
    two-pole disconnect requested and an L6-20 plug booked. On 208 V both supply terminals are live, so the laser is
    isolated at the two-pole disconnect, never at its own switch ([P-06f](06f-lockout-tagout.md) §3 E1).
    `control/README.md` §3 on this branch still says 15 A. For the install thread (PR 500).
26. **Two notes on the fast-track branch plan steps P-06d rules out.** `process/README.md` §6 burns the telecentricity
    crosses at r = 10 mm from the lens axis, inside the 15 mm keep-out, and leaves r = 50 mm for the T3 plate, though
    along +y it lands at (0, +20), inside S2's Ø62.1 field ([P-06d](06d-alignment.md) A12 uses r = 20, 30 and 50 mm).
    `control/README.md` §5 tests the laser's gate input with a function generator, the beam on (P-06d §2 rule 12: only
    the board gates the beam). For the process and control threads.

## 5. What these drafts don't settle

Left to other runs, as issue 491 set out. Each PR was still open on 2026-12-18; the last column is what its branch
said at 05:00 UTC on 2026-12-17, or at about 02:20 UTC on 2026-12-18 where marked, and the drafts quote it as that
run's (*model* or *source*, as the run labels it). Check each against the PR when it merges.

| What | Whose | Where | On its branch |
|---|---|---|---|
| The HEPA element, its change point and the pressure-drop gauge | the remaining-gaps run (gas, filtration, ordering) | issue 495, PR 517 | keep McMaster 9179K14 in the 5169K72 housing, with two spares; change the Ø40's element at a 7.5 mbar rise over its new reading at the build flow, recomputed at commissioning. **Dec 18:** the housing's gauge (G4b) is `later`; until it comes, the rise is read on PR 506's box gauge (a Magnehelic 2010, `now`) at the build's set flow: warn at p₀ + 5.5 mbar, change at p₀ + 7.5 mbar (16.0 mbar on the Ø40 at 27 L/min, *model*), never past the relief's set point less 2 mbar while lasing (`gas-monitoring/README.md` §3.3). [P-08a](08a-hepa-change.md) §2 uses these |
| The receiving address and the storage plan | the same run | issue 495, PR 517 | **Dec 18:** `supply/README.md` §8 (parcels to 350 EB; the argon cylinders delivered to CB 154; the powder only once EHS says where) and §9 (storage). [P-01](01-receiving.md) §3 and §6 use them |
| The coupons' acceptance limit | the commissioning run | issue 489, PR 508 | Archimedes (ASTM B311) at least 98.5 % of 2.67 g/cm³ on cubes A, d and e; a section at most 1.5 % porous; no cracks. [P-07g](07g-coupon-removal.md) §4 points to it |
| The hopper's capacity, the powder per build and the drying time | the hopper run | issue 492, PR 511 | **Dec 18:** the taller Ø40 hopper holds about 46 cm³ inside its 60 mm walls, about 59 g, so one fill doses a 15 mm build (as drawn before, about 27.5 g); no drying time yet. P-07a and P-07c quote it |
| The disc's screw torque and its tool | the fasteners run | issue 485, PR 498 | 0.15 N·m for the Ø40 disc's M2 flat heads (Wera 7430), 0.45 N·m for the T3 substrate's M3 socket heads (Wera 7440). [P-07d](07d-substrate-disc.md) uses them |
| Hold and resume, and the other `ftctl` requests in §4 | the supervisor run | issue 490, PR 510 | HELD and resume, off by default until the LSO's and EHS's review; the plate stays hot in a hold; a UPS read over NUT. §4 items 2-5 stand (see [P-07c](07c-cup-overflow-refill.md) §4) |

## 6. The independent reviews (2026-12-18)

Version 0.1 was reviewed by four reviewers who hadn't written it, each reading the drafts against the repo and the
sibling PRs: the receiving, the SOP, the service procedure, the questions and the forms (30 findings); chapter 7
(21); chapter 8, the tools list and this index (28); and the LSO's four, P-06c to P-06f, with their forms (30, six of
them must-fix). Version 0.2 of each draft is the result. The findings that change how FT-1 is run, rather than how a
draft reads, are §4's items 19 to 23 and 26, the questions they raised (EHS-O8, EHS-R4, EHS-W5, LSO-L4 to LSO-L7, LSO-S5
and others), and these:
- the hopper is filled in the box, not in the glove bag; powder is weighed out in the glove bag
  ([P-06a](06a-operating-sop.md), [P-07a](07a-hopper-fill.md));
- the room O₂ alarm closes only FT-1's two argon valves: the cylinder and the line up to them stay pressurized
  (P-06a §9.2, EHS-O6);
- the powder is ordered as 10 kg, shipped hazmat, so the room's 5 lb notice comes before the order
  ([P-01](01-receiving.md) §6.2, EHS-R4); no cylinder is accepted before its wall bracket is anchored (EHS-R1);
- first light is at 10, 25 and 50 % first, never straight to full power (P-01 §5.1);
- the labels say "Invisible laser radiation" ([P-06e](06e-emission-light-signs.md) §4);
- wipes for aluminum dust are oil-damp, never water-damp, since wet aluminum fines in a closed can make hydrogen
  (EHS-W5).

## 7. Sources read for these drafts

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
- 29 CFR 1910.147 and 1910.333, and 21 CFR 1040.10, on Cornell's LII (read 2026-12-17 and 2026-12-18): the lockout
  procedure's elements in full, the backfeed test, and the "invisible" label wording ((g)(8)).

Edison was not used: its task API returned "402 Payment Required" on 2026-12-17.
