# FT-1's interlock chain: the ISO 13849-1 performance level (#494)

This is the calculation that beat 4.0040 says is missing. It covers the chain in [`../control/README.md`](../control/README.md)
§2.1: the lid (the box's door), beam-tube, E-stop and key contacts and the bimetals feed an Omron G9SE-201, whose two
outputs open the IPG laser's two interlock loops. The numbers come from [`pl_calc.py`](pl_calc.py), which writes
[`out/pl.json`](out/pl.json). Every input is labeled as one of:

- **source:** read from a datasheet;
- **standard:** ISO 13849-1 as secondary sources quote it. The standard is paywalled, so these need checking against a
  licensed copy;
- **estimate:** our own.

## Short answer

An independent check of this note (Dec 17) reproduced its arithmetic, but not three of its assumptions. A later pass
(Dec 17, 10:30 UTC) checked the result against the wiring run's cable map (PR 506, `wiring/cores.py`), which puts
**two** D4NS switches on the beam tube, one on each half-shell. The result:

- **As drawn, the lid, beam-tube and E-stop functions reach PL c, not PL d. The key reaches PL b.** All four are
  under their PLr.
  - **The lid and the tube's two halves are open together on every build.** The lid can't open until the tube's
    half-shells slide off, which opens both tube switches (the every-step video, beat 7.0015). Service does the same.
    ISO/TR 24119 gives DC "none" whenever guards in one series string are foreseeably open together, in normal use
    or in service, whatever its table says, and the simplified method gives no credit for a proof test (the repo's
    reading, [`../../pareto/controls/edison/series-fault-masking/answer.md`](../../pareto/controls/edison/series-fault-masking/answer.md)).
    Category 3 needs DCavg low or better, so the inputs fall to Category 1: PL c with direct-opening switches.
  - **The key has no direct-opening contacts in the chain.** The I/O list (S-11) gives it 3 NO; bom-full's part
    (B0435, IDEC HW1K-2PB11) has 1 NO and 1 NC. Nothing excludes a jammed operator, which would defeat both
    channels at once. That gives Category B: PL b against its PLr c.
- **One relay for the tube, this note's first fix, isn't enough with two tube switches.** On a relay of their own,
  the two halves still come off together on every build and still mask each other, so the tube's function stays
  at PL c ([`pl_calc.py`](pl_calc.py)'s scenarios). The lid, E-stop and key functions do reach PL d with it.
- **Three ways to bring every function to PL d**, each with the separate cables and the key's NC contacts below:

  | Route | Extra hardware | Cost now | What else changes |
  |---|---|---:|---|
  | **One tube switch, on a relay of its own** | one Dold LG5925-48-61-24 | $143 | the tube's half-shells are captured so one can't come off before the other, and one D4NS sees the first: PR 506's switch bracket and the tube's CAD. The second D4NS isn't bought |
  | **A relay for each tube switch** | two Dold LG5925-48-61-24 | $286 | none to the mechanics; J1's two switches go to two relays (the trunk's spare cores cover it) |
  | **A safety controller with an input pair per device** | a Banner SC10-2roe in place of the G9SE-201 | about $340 more | every device on its own pair: no masking anywhere, Category 4 inputs (part of any route to PL e), and it names the open contact (beat 8.0072). The wiring and `ftctl`'s chain model change most |

  The Dold is $143.00 and in stock at AutomationDirect (read 2026-12-17 10:08 UTC). It is PL e, with three
  positively guided NO outputs and an NC monitor, and the safety run's cheaper pick (`pareto/controls` option
  CTL-SAFE-LG5925). Its outputs go in series with the G9SE's in the laser's two loops. Set it to manual restart, and
  give the reset button a second NO contact block (IDEC HW-C10 type, about $12, estimate), so one press resets both
  relays. An automatic restart would close the laser's loops again as soon as the tube went back on. The Banner's
  figure is the safety run's record (`pareto/controls/options.csv` CTL-SAFE-SC10 against CTL-SAFE-G9SE), not a
  fresh read: Digi-Key's API refused this run (HTTP 401).
- **The separate cables:** run channel 1 and channel 2 from each device in their own cable, or with the cores
  sheathed apart. As drawn, the common-cause score is exactly the 65 needed, and only with two soft items (an FMEA
  and the designers' training). With separate cables the solid items alone make 70. PR 506's cable map carries both
  channels in one cable to the lid and one trunk to J1.
- **The key:** specify two NC contact blocks that open positively when the key turns to OFF (IEC 60947-5-1 Annex K),
  for the chain, and one NO for the laser's remote key (pins 8–9). That's a choice of contact blocks on the same
  switch, not a new part (estimate).
- **PLr may be e, not d.** The risk graph's F1 needs short exposure as well as seldom access: an accumulated
  exposure of at most 1/20 of the operating time (2015 A.2.2). The every-step video has the lid open through much
  of each build's 55–84 min of preparation and 51–85 min of unloading, in a day of about 8 h. That puts the lid open
  for 6–19 % of the day (estimate), which is F2. S2 F2 P2 gives **PLr e** for the guard functions.
- **PL e is out of reach while the laser's loops are PL d** (IPG's guide), whichever route is taken. It would take
  a second, independent way to stop emission, rated for PL e: for example, two contactors with mirror contacts in the
  laser's 208 V supply on a third safety output (the safety run's LG5925 option in
  [`../../pareto/controls/README.md`](../../pareto/controls/README.md)). It would also take Category 4 inputs, with
  an input pair per device so that nothing masks. ISO 11553-1, the type-C standard for laser processing machines, may
  set the level directly. We haven't read it (it is paywalled). That is the LSO's and EHS's decision.
- **None of this is in the now list.** The cap has $71 left. The one offset the budget lists that covers the $143
  route is the control cabinet's enclosure, built at BYU ($172–292 saved now, 6–10 h; `../budget-35k/byu-built.csv`).
  That is PR 506's cabinet, so it isn't taken here: the route and the offset are Sterling's call, and the LSO's.
- **Until then,** the daily proof test (`commission.chain_proof_test` opens each device on its own) is the
  compensating measure that finds a masked fault within a day. ISO's simplified method doesn't credit it, so
  accepting it is the LSO's call. Run it after any service, and before each day's first build. With two tube
  switches it must open each half-shell on its own.
- **The bimetals (SF5) reach only PL b.** They never open in use, so a stuck contact is never found. They back up the
  enclosure, the beam catch and ftctl's 60–65 °C thermocouple trips. Whether they count as a safety function is for the
  LSO to decide. A heat test on each in the monthly checks (beat 8.0023) would at least find a dead one.

## 1. The safety functions

| Function | Input device (two contacts, one per channel) | Logic | Output | Reaction |
|---|---|---|---|---|
| SF1 lid (the box's door) opened | Omron D4NS-2CF on a D4DS-K1 key (direct opening) | G9SE-201, manual reset | the laser's two interlock loops (24-pin 1-4 and 2-3) | relay ≤ 15 ms, then diode power off within 500 ms (≤ 1,000 ms with one loop failed) (source: §2.1, io-list L-02) |
| SF2 beam tube opened | two D4NS-2CF, one on each half-shell, in series (PR 506's J1) | as SF1 | as SF1 | as SF1 |
| SF3 E-stop pressed | IDEC XW1E-BV403M-R, NC1 and NC2 | as SF1 | as SF1 | as SF1. NC3 also drops the heater contactor K1, which is a separate function and not assessed here |
| SF4 key turned off | key switch: NO1 and NO2 in io-list S-11; bom-full B0435 (HW1K-2PB11) has 1 NO + 1 NC. Specify two NC blocks that open positively in OFF | as SF1 | as SF1 | as SF1 |
| SF5 stray beam heats the tube or window ring | 67L075 bimetals, one of each per channel | as SF1 | as SF1 | as SF1 |

Not safety functions (standard control, outside this calculation):

- **The /STOP path.** The X1 output drops K3, which pulls the RTC's /STOP low and stops the scan list in hardware.
  In practice that stops emission well before the 500 ms. It is not certified, so it is not counted.
- **The door sign.** It is lit from X1 and is a warning, not a guard.

As drawn, the box has one panel that opens without tools: the lid, also called the door. The beam tube's half-shells
slide off before the lid can open, every build (beat 7.0015), and for service. PR 506 gives each half-shell its own
D4NS, both on a fixed bracket under the lens collar, so only their keys leave with the halves. Any other panel that opens without
tools would need its own switch (rule LAS-05), and in the same string it would mask and be masked as the tube is
(§4).

## 2. The required levels (PLr)

The repo's risk-graph estimate for the guard functions is **S2, F1, P2 → PLr d**
(`../../pareto/safety/README.md`, LAS-07):

- **S2:** a 400 W, 1070 nm beam does serious, irreversible harm to the eye and skin.
- **F1:** the lid is opened a few times a build day, so access is seldom.
- **P2:** the beam is invisible and acts in milliseconds, so it can hardly be avoided.

**F1 needs a second test, which that estimate skipped.** ISO 13849-1:2015 A.2.2 selects F1 only if access is no more
often than once in 15 minutes *and* the accumulated exposure is at most 1/20 of the operating time (the 2023
edition's A.3.2 keeps the test, per a secondary source). Exposure here is the time the lid is open:

| | Value | Basis |
|---|---|---|
| Preparation, a build | 55–84 min | estimate: the every-step video, chapter 7 |
| Unloading, a build | 51–85 min | estimate: the same |
| The lid open in those | 30–90 min | estimate: from powder into the hopper (7.0015) to lid down (7.0028), and from lid open (7.0060) through the wipe-down |
| A build day | about 8 h | estimate: chapter 7 |
| **The lid open, share of the day** | **6–19 %** | against 5 % (1/20): **F2** |

The review's bound gives the same answer: four openings of over 6 minutes each in an 8 h day are F2. With S2 F2 P2,
**the lid and tube functions' PLr is e** ([`pl_calc.py`](pl_calc.py)'s `EXPOSURE`). PLr is the LSO's and EHS's to
assign, so the table in §6 shows both.

We take **PLr d** for the E-stop as well (estimate). ISO 13850 leaves the level to the risk assessment.

The key gets **PLr c** (estimate):

- the access guards are the lid and the tube switches, so the key adds to them;
- it is required as key control by 21 CFR 1040.10(f)(4).

The first pass gave it S2 F1 P1, which doesn't sit with the P2 above: the beam is no more avoidable when the key
fails. Treat the key's PLr as the LSO's call. With direct-opening NC contacts the key reaches PL d, which meets PLr c
or d.

## 3. The input devices

| Device | Part | B10d | Operations a year (nop) | MTTFd, years | Counted | T10d, years |
|---|---|---:|---:|---:|---|---:|
| lid | Omron D4NS-2CF + D4DS-K1 (2 NC direct opening, 1 NO) | 2,000,000 | 1,250 | 16,000 | 100 (high) | 1,600 |
| beam tube (each of the two) | Omron D4NS-2CF + D4DS-K1 | 2,000,000 | 1,262 | 15,848 | 100 (high) | 1,585 |
| E-stop | IDEC XW1E-BV403M-R (3 NC direct opening) | 100,000 | 300 | 3,333 | 100 (high) | 333 |
| key | io-list S-11: 3 NO; bom-full B0435: IDEC HW1K-2PB11, 1 NO + 1 NC | 100,000 (not supported for NO contacts) | 750 | 1,333 | 100 (high) | 133 |

How the table's numbers were set:

- **B10d values:**
  - D4NS: the Table C.1 value for a position switch with a separate actuator (standard). Without a separate actuator
    the table gives 20,000,000. We did not find Omron's own figure for the D4NS.
  - E-stop: the Table C.1 value for an emergency stop device (standard). We did not find IDEC's own figure.
  - Key switch: Table C.1 has no row for key switches, so we took the E-stop's value (estimate). That value rests on
    direct opening, which NO contacts don't have: a reason, besides §4's, to specify NC blocks that open positively.
- **nop:**
  - 250 build days a year (estimate);
  - the lid: four openings a build day plus the proof test;
  - each tube half: off whenever the lid opens (four a build day), plus the proof test and 12 services a year;
  - the E-stop: the proof test plus 50 real stops a year;
  - the key: on and off once a day plus the proof test.
- **MTTFd = B10d / (0.1 nop)**, capped at 100 years for a Category 3 channel.
- **T10d.** Every device's T10d is well past the 20-year mission time, so none needs replacing on a schedule.

The result is robust to these assumptions. For the lid to fall from "high" MTTFd (30 years or more), it would have to
be opened about 2,700 times a build day. A smaller B10d would also do it: under 3,750 at our nop.

- **The G9SE-201** is certified to EN ISO 13849-1:2015 PL e, Category 4, and to IEC/EN 62061 SIL 3 (source: Omron's
  instruction sheet). The sheet gives no PFHd. Omron's SISTEMA library has it.
- **The laser's loops** are Category 3, PL d (source: IPG's YLR guide, pp. 43–44, as recorded in
  `../control/io-list.csv` L-02). Page 43 on ManualsLib reads "designed for emergency shutdown according to ISO
  13849-1 Cat 3 PL d", with a B10d of about 10⁷ (its digits are garbled in the extract) at 50 cycles a minute
  ([ManualsLib](https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html?page=43)). At about 2,560 openings a
  year that is an MTTFd near 39,000 years (estimate). The guide is generic to the series and gives no PFHd, and the
  unit is a 2015 EOS OEM laser, so whether the rating covers it stays the open question CTL-OUT-IPG. Its interlock
  pins are checked on arrival (beat 4.0034). (`../../pareto/controls/README.md` and `pl_estimate.py` still say no IPG
  document rates the loops; that is out of date.)

## 4. Diagnostic coverage and fault masking

The G9SE compares its two channels at every operation and latches on a mismatch. A contact that sticks closed is
therefore found the next time its own device opens. The exception is when another device in the same series string
is open at the same moment: then both channels are open anyway and the fault is masked. This is ISO/TR 24119's case.

The repo's reading of the TR's simplified table ([Kasprzyczak 2023](https://doi.org/10.5604/01.3001.0053.9063)'s
reproduction, read through [Edison](../../pareto/controls/edison/series-fault-masking/answer.md); the TR itself is
paywalled) counts **guards**, not every contact. "Frequently used" means more than once an hour.

| Guards used more than once an hour | Other guards in the string | DC at most |
|---|---|---|
| 0 | 2–4 guards in all | medium (90 %) |
| 0 | 5–30 | low (60 %) |
| 0 | over 30 | none |
| 1 | 1 | medium |
| 1 | 2–4 | low |
| 1 | 5 or more | none |
| 2 or more | any | none |

**Its footnote overrides every row:** when guards are foreseeably open together in normal use or service, DC is
none. The simplified method gives no credit for a proof test.

FT-1's case:

- **Three guards in the string,** the lid and the beam tube's two half-shells (PR 506's J1), with the E-stop, the
  key and two bimetals (seven devices a channel). The E-stop, key and bimetals aren't guards. The repo's reading leaves the masking they add
  "separately unquantified".
- **None used more than once an hour.** The lid is opened about four times a build day. The table alone would give
  medium.
- **But the three guards are open together on every build.** The tube's half-shells slide off before the lid can
  open (beat 7.0015), and service takes the tube off with the lid open. So the footnote applies: **DC none**, and
  Category 3, which needs DCavg low or better, isn't met. With direct-opening switches and MTTFd high, the inputs are
  Category 1: **PL c**.

The first pass of this note read the table by contacts (six in series: low), and relied on the proof test to keep DC
from falling to none. The independent check found that the TR credits neither.

**What fixes it:**

- **The tube's switches off the G9SE, onto relays of their own** (the cheapest fix that removes the masking). Their
  outputs go in series with the G9SE's in the laser's two loops. One guard is then left in the lid's string, so the
  guard table no longer applies. We claim DC low there, not medium, because the E-stop, key and bimetals still share
  that string. Inputs: Category 3, PL d. **But a relay can take only one of the tube's switches:** the two halves
  come off together, so on one relay they mask each other as before. Either each switch gets its own relay, or the
  halves are captured so that one switch guards both (the table in the short answer).
- **A safety controller with an input pair per device** (the Banner SC10-2roe, `../../pareto/controls/` option
  CTL-SAFE-SC10) removes masking altogether, and DC can reach 99 %. Category 4 inputs, part of any route to PL e
  (§6), need that. It also names the open contact, which beat 8.0072 asks for.
- **The daily proof test** (`commission.chain_proof_test`) bounds how long a masked fault can sit unfound to one day.
  Keep it whatever is chosen, after any service and before each day's first build. Logging it and making it a
  precondition of `arm` is the supervisor run's work (PR 510).
- **Not a fix: a second lid switch.** In the same string it masks like the first. Wired to the Pi only, it is a
  diagnostic, not a channel, and the Pi has no free input.

## 5. Common-cause failure (Annex F)

| Measure | Points | Claimed | Why |
|---|---:|---|---|
| 1 Separation of the channels' signal paths | 15 | no | not claimed as drawn: both channels share the devices' cables. Claimable if each channel runs in its own cable, or the cores are sheathed apart, from each device to the G9SE |
| 2 Diversity (different technologies in the two channels) | 20 | no | no: the two channels are alike |
| 3.1 Protection against overvoltage, overcurrent, overtemperature | 15 | yes | the 24 V control supply is fused (Q3) and PELV; contacts run far below rating (24 V, 5 mA) |
| 3.2 Well-tried components | 5 | yes | direct-opening switches (IEC 60947-5-1 Annex K), a certified safety relay. Not for SF4 while the key has NO contacts (60 points) |
| 4 FMEA or similar to avoid common-cause failures in design | 5 | yes | control/README.md §2.2: the contact-level check of every single fault, and this note |
| 5 Designers trained in common-cause failures | 5 | yes | claimable only if whoever signs the chain off has had that training (ask EHS who validates it) |
| 6.1 Contamination and EMC per the relevant standards | 25 | yes | passive switches, the G9SE tested to its EMC standards, wiring in metal cabinets and conduit |
| 6.2 Other environment: temperature, shock, vibration, humidity | 10 | yes | IP67 switches indoors, within their ratings |
| **Total** | | **65** | 65 needed. **80** with the channels in separate cables; **70** with them and without items 4 and 5 |

**Requirement (cost: one more 2-core cable per device, a few dollars):** run channel 1 and channel 2 in separate
cables from each switch to the cabinet. As drawn, the score is exactly 65, and items 4 and 5 are the soft ones: item 4
is a single-fault contact check, not an FMEA of common causes, and item 5 depends on who signs off. Losing either
leaves 60. With separate cables the solid items alone make 70. They also strengthen the case for excluding a short
circuit between the channels (ISO 13849-2, Annex D). The G9SE's instruction sheet doesn't say whether it detects such
a short in this wiring. This is for the wiring run (PR 506).

## 6. The result

| Safety function | PLr | As drawn (PR 506's wiring) | One relay for the tube | A relay per tube switch, or one captured tube switch on its relay | First pass (the TR's table by contacts, no footnote) |
|---|---|---|---|---|---|
| SF1 lid (the box's door) opened | d if F1; **e if F2 (likely)** | **c** (Cat 1, DCavg none) | d | **d** | d |
| SF2 beam tube opened | as SF1 | **c** (Cat 1, DCavg none) | **c** (the two halves mask each other) | **d** | d |
| SF3 E-stop pressed | d (estimate) | **c** (Cat 1, DCavg none) | d | **d** | d |
| SF4 key turned off | c (estimate; the LSO's) | **b** (Cat B: no direct-opening contacts) | d | **d** | d |
| SF5 bimetal opens (stray beam heats the tube or the window ring) | not assigned | b (Cat B, DCavg none) | b | b | b |

Every row combines the inputs with the G9SE-201 (PL e), or for the tube in the last three columns a Dold LG5925
(PL e), and the laser's loops (PL d) ([`out/pl.json`](out/pl.json), every scenario). The last three columns also
take the separate cables and the key's NC contacts.

- **Meets PLr:** as drawn, no function does. With a relay per tube switch, or one captured switch on its relay, all
  do if the guards' PLr is d. If it is e (F2), the lid and tube functions don't, and can't while the laser's loops
  stop at PL d.
- **Input devices:** Table 7 gives PL d for Category 3, DCavg low and MTTFd high. Category 1 (well-tried devices,
  MTTFd high, no diagnostics) is PL c. Category B counts MTTFd at most medium: PL b.
- **Combining:** Table 11 combines subsystems in series without PFHd values. It takes the lowest PL and lowers it one
  step if more than three subsystems share it (for PL d or e) or more than two (for PL b or c). Here the lowest is
  carried by one or two subsystems, so it stands. (The first pass wrote "more than three" for every level.)
- **With PFHd values,** IPG's and Omron's PFHd plus the inputs' would be summed, and the sum must stay under
  1 × 10⁻⁶ per hour for PL d. That is why IPG's figure matters. With IPG's B10d of about 10⁷, the loops alone are far
  from the limit, but without a PFHd for the laser the sum isn't proven.
- **SF5:** two channels but no diagnostics, so Category B, which counts MTTFd at most medium: PL b. If the 67L075
  counted as well-tried, Category 1 and PL c are the most it could reach.

## 7. Reaction time and the lid

The safety path takes up to 515 ms: 15 ms for the relay and 500 ms for the laser to remove diode power. With one loop
failed it can take up to 1,015 ms.

The D4NS opens its contacts within the first few millimeters of the key's travel. With no guard lock, the beam has to
stop before anyone can look through the gap. Two things to check:

- **Measure how fast the lid can be opened.** Time the lid from closed to a 10 mm gap, at the arrival checks.
- **Is the margin enough?** Ask the LSO whether the K3 path's millisecond stop counts as the practical margin.

ISO 14119 asks for guard locking when the overall stopping time is longer than the time to reach the hazard, and
the uncertified K3 path can't count toward the stopping time. So if the gap opens in under about 1 s, there are two
fixes:

- a guard-locking switch that holds the lid until X1 has been low for 1 s. Omron's D4NL and D4SL-N are of this kind;
  neither is chosen or priced;
- a lid latch that takes longer than that to release.

## 8. Assumptions and what is open

| Item | Status | Who closes it |
|---|---|---|
| IPG: Category 3, PL d, and PFHd of the loops on the 2015 unit (CTL-OUT-IPG) | stated in the guide (generic; B10d about 10⁷); PFHd not given | IPG, on the arrival questions |
| The guards masking each other (DC none) | as drawn; a relay for each tube switch ($286), or one captured tube switch on one relay ($143), fixes it; not in the now list ($71 headroom) | Sterling (the budget, and whether the cabinet enclosure is built at BYU to pay for it), the LSO |
| PLr d or e: the lid's open time against 1/20 of the day | 6–19 % on the video's estimates (F2); not measured | the LSO and EHS; time it at the first builds |
| PL e, if the PLr is e | not reachable as designed: needs an independent, PL e-rated stop besides the laser's loops, and Category 4 inputs | the safety run (pareto/controls) and the LSO |
| ISO 11553-1, the type-C standard for laser processing machines | not read (paywalled); it may set the level directly | whoever validates the chain |
| The key switch's contacts | io-list S-11 says 3 NO, bom-full B0435 (HW1K-2PB11) has 1 NO + 1 NC; the chain needs two NC that open positively in OFF, plus a NO for the laser's remote key | the wiring run (PR 506), with IDEC's contact blocks |
| Omron: the G9SE-201's PFHd; B10d of the D4NS | not found in the instruction sheet or the catalog | Omron's SISTEMA library (the PDFs returned "Access Denied" to this runner) |
| IDEC: the XW1E's B10d; the key switch's part and B10d | not found; Table C.1 values used | IDEC's data, when the key switch is chosen |
| ISO 13849-1:2015 Table C.1, Table 7, Table 11 and Annex F values; ISO/TR 24119's table; ISO 14119's PL d cap with one actuator | secondary sources (paywalled standards) | a licensed copy, at validation (ISO 13849-2) |
| The ISO 13849-1:2023 edition | this note uses the 2015 numbering; check that the 2023 edition's simplified method gives the same | whoever validates the chain |
| The proof test before each day's first build and after service, logged | in `commission.py`; logging and an `arm` precondition not yet written; with two tube switches it must open each half-shell alone | the supervisor run |
| The beam tube's switches: one per half-shell (PR 506's J1) or one switch with the halves captured | two as wired; two need two relays | PR 506 and the next CAD pass |
| The channels in separate cables (CCF) | required here: 70 points without the soft items | the wiring run (PR 506) |
| The lid's opening time against 515 ms | not measured | arrival checks; the LSO |
| PLr values | the repo's estimate (S2 F1 P2 → d) fails the exposure test (§2); ours for the E-stop and key | the LSO and EHS |
| Validation of the chain (ISO 13849-2: fault list, tests, records) | not done | at commissioning, with EHS |
