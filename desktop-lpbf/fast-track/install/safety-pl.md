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

- **The door/lid function reaches PL d, which meets its PLr d.** The same holds for the beam tube and the E-stop.
  The key reaches PL d against a PLr c. Under the simplified method each path is:
  - the input devices: Category 3, DCavg low, MTTFd high, so PL d;
  - the G9SE-201: PL e (certified);
  - the laser's loops: PL d (IPG's guide).

  Table 11 combines these to PL d: the lowest PL is d, and two subsystems carry it.
- **PL e can't be claimed, whatever the switches.** Two things in the chain stop at PL d:
  - **The laser's loops are PL d.** IPG's guide states Category 3, PL d for them.
  - **The lid switch has one actuator.** It is a single D4NS on one operation key, with a fault exclusion for that key.
    ISO 14119 caps that at PL d.

  This answers question 3 in `../../pareto/safety/day0/requests.md`. A second lid switch on its own actuator would
  not lift the function to PL e while the laser's loops stay at PL d.
- **The PL d depends on three things we must do:**
  1. **The daily proof test.** `commission.chain_proof_test` opens each device on its own before the day's first
     build. In a series chain that is the only way a stuck contact shows up. It is what holds DCavg at "low" under
     ISO/TR 24119's fault-masking limits.
  2. **The proof test again after service.** Run it after any service that opened the lid and the beam tube together.
  3. **IPG's PL d for our 2015 unit.** Confirm it, and get its PFHd. This is the open question CTL-OUT-IPG.
- **The common-cause score is exactly the 65 points needed.** That count includes the "designers trained in CCF"
  item. Running the two channels in separate cables adds 15 points, so it is cheap margin. We recommend it.
- **The bimetals (SF5) reach only PL b.** They never open in use, so a stuck contact is never found. They back up the
  enclosure, the beam catch and ftctl's 60–65 °C thermocouple trips. Whether they count as a safety function is for the
  LSO to decide. A heat test on each in the monthly checks (beat 8.0023) would at least find a dead one.

## 1. The safety functions

| Function | Input device (two contacts, one per channel) | Logic | Output | Reaction |
|---|---|---|---|---|
| SF1 lid (the box's door) opened | Omron D4NS-2CF on a D4DS-K1 key (direct opening) | G9SE-201, manual reset | the laser's two interlock loops (24-pin 1-4 and 2-3) | relay ≤ 15 ms, then diode power off within 500 ms (≤ 1,000 ms with one loop failed) (source: §2.1, io-list L-02) |
| SF2 beam tube opened | D4NS-2CF on the tube flange | as SF1 | as SF1 | as SF1 |
| SF3 E-stop pressed | IDEC XW1E-BV403M-R, NC1 and NC2 | as SF1 | as SF1 | as SF1. NC3 also drops the heater contactor K1, which is a separate function and not assessed here |
| SF4 key turned off | key switch, NO1 and NO2 (io-list S-11, part to choose) | as SF1 | as SF1 | as SF1 |
| SF5 stray beam heats the tube or window ring | 67L075 bimetals, one of each per channel | as SF1 | as SF1 | as SF1 |

Not safety functions (standard control, outside this calculation):

- **The /STOP path.** The X1 output drops K3, which pulls the RTC's /STOP low and stops the scan list in hardware.
  In practice that stops emission well before the 500 ms. It is not certified, so it is not counted.
- **The door sign.** It is lit from X1 and is a warning, not a guard.

As drawn, the box has one panel that opens without tools: the lid, also called the door. The beam tube comes off
only for service. Any other panel that opens without tools would need its own switch (rule LAS-05). That switch
would be a seventh device in series, which leaves DCavg where §3 puts it.

## 2. The required levels (PLr)

The repo's risk-graph estimate for the guard functions is **S2, F1, P2 → PLr d**
(`../../pareto/safety/README.md`, LAS-07):

- **S2:** a 400 W, 1070 nm beam does serious, irreversible harm to the eye and skin.
- **F1:** the lid is opened a few times a build day, so access is seldom.
- **P2:** the beam is invisible and acts in milliseconds, so it can hardly be avoided.

If the lid were opened more often than about every 15 minutes, F2 would apply, and S2 F2 P2 gives PLr e.

We take **PLr d** for the E-stop as well (estimate). ISO 13850 leaves the level to the risk assessment.

The key gets **PLr c** (estimate):

- the access guards are the lid and the tube switches, so the key adds to them;
- its risk graph is S2 F1 P1;
- it is required as key control by 21 CFR 1040.10(f)(4).

## 3. The input devices

| Device | Part | B10d | Operations a year (nop) | MTTFd, years | Counted | T10d, years |
|---|---|---:|---:|---:|---|---:|
| lid | Omron D4NS-2CF + D4DS-K1 (2 NC direct opening, 1 NO) | 2,000,000 | 1,250 | 16,000 | 100 (high) | 1,600 |
| beam tube | Omron D4NS-2CF + D4DS-K1 | 2,000,000 | 262 | 76,336 | 100 (high) | 7,634 |
| E-stop | IDEC XW1E-BV403M-R (3 NC direct opening) | 100,000 | 300 | 3,333 | 100 (high) | 333 |
| key | key switch, 3 NO (io-list S-11; part to choose) | 100,000 | 750 | 1,333 | 100 (high) | 133 |

How the table's numbers were set:

- **B10d values:**
  - D4NS: the Table C.1 value for a position switch with a separate actuator (standard). Without a separate actuator
    the table gives 20,000,000. We did not find Omron's own figure for the D4NS.
  - E-stop: the Table C.1 value for an emergency stop device (standard). We did not find IDEC's own figure.
  - Key switch: Table C.1 has no row for key switches, so we took the E-stop's value (estimate).
- **nop:**
  - 250 build days a year (estimate);
  - the lid: four openings a build day plus the proof test;
  - the tube: the proof test plus 12 services a year;
  - the E-stop: the proof test plus 50 real stops a year;
  - the key: on and off once a day plus the proof test.
- **MTTFd = B10d / (0.1 nop)**, capped at 100 years for a Category 3 channel.
- **T10d.** Every device's T10d is well past the 20-year mission time, so none needs replacing on a schedule.

The result is robust to these assumptions. For the lid to fall from "high" MTTFd (30 years or more), it would have to
be opened about 2,700 times a build day. A smaller B10d would also do it: under 3,750 at our nop.

- **The G9SE-201** is certified to EN ISO 13849-1:2015 PL e, Category 4, and to IEC/EN 62061 SIL 3 (source: Omron's
  instruction sheet). The sheet gives no PFHd. Omron's SISTEMA library has it.
- **The laser's loops** are Category 3, PL d (source: IPG's YLR guide, pp. 43–44, as recorded in
  `../control/io-list.csv` L-02). Their PFHd is not in the repo. The unit is a 2015 laser, and its interlock pins are
  checked on arrival (beat 4.0034).

## 4. Diagnostic coverage and fault masking

The G9SE compares its two channels at every operation and latches on a mismatch. A contact that sticks closed is
therefore found the next time its own device opens. The exception is when another device in the same series string
is open at the same moment: then both channels are open anyway and the fault is masked. This is ISO/TR 24119's case.

Secondary sources quote the TR's simplified table this way (Leuze; [Fortress Safety](https://fortress-safety.com/?p=26222);
the TR itself is paywalled). "Frequently used" means more than once an hour.

| Devices used more than once an hour | Devices in series: 2–4 | 5–30 | over 30 |
|---|---|---|---|
| 0 | medium (90 %) | **low (60 %)** | none |
| 1 or more | low at best | none | none |

The same sources say DC falls to "none" when masking is foreseeable in normal use, such as several guards open at
once. Each extra operator also counts as one more frequently used device.

FT-1's case:

- **Six devices in series per channel:** E-stop, lid, tube, key and two bimetals (io-list S-02).
- **None used more than once an hour.** The lid is opened about four times a build day.
- **So the table gives DC low (60 %)**, and that is what we claim.

Masking is foreseeable during service, when the lid is open and the tube is off together. Two things keep it from
dropping DC to "none":

- the safety plan of 2026-12-13 runs nothing but the guide laser while a guard is open;
- **the proof test is run before the next build after any such service, and before the day's first build.**

That bounds how long a masked fault can sit unfound to one day. The proof test is already in `commission.py`. Logging
it and making it a precondition of `arm` is the supervisor run's work.

Two ways to push DC up, neither of which raises the PL:

- **A safety controller with an input pair per device.** An example is the Banner SC10-2roe (`../../pareto/controls/`
  option CTL-SAFE-SC10). Masking goes away and DC can reach 99 %. The functions stay at PL d, for the two reasons in
  the short answer. What it buys is diagnosis: the open contact gets named, which beat 8.0072 asks for.
- **A second lid switch.** It adds nothing while it shares the series string (§2.2's contact check). Wired to the Pi
  only, it is a diagnostic, not a channel.

## 5. Common-cause failure (Annex F)

| Measure | Points | Claimed | Why |
|---|---:|---|---|
| 1 Separation of the channels' signal paths | 15 | no | not claimed as drawn: both channels share the devices' cables. Claimable if each channel runs in its own cable, or the cores are sheathed apart, from each device to the G9SE |
| 2 Diversity (different technologies in the two channels) | 20 | no | no: the two channels are alike |
| 3.1 Protection against overvoltage, overcurrent, overtemperature | 15 | yes | the 24 V control supply is fused (Q3) and PELV; contacts run far below rating (24 V, 5 mA) |
| 3.2 Well-tried components | 5 | yes | direct-opening switches (IEC 60947-5-1 Annex K), a certified safety relay |
| 4 FMEA or similar to avoid common-cause failures in design | 5 | yes | control/README.md §2.2: the contact-level check of every single fault, and this note |
| 5 Designers trained in common-cause failures | 5 | yes | claimable only if whoever signs the chain off has had that training (ask EHS who validates it) |
| 6.1 Contamination and EMC per the relevant standards | 25 | yes | passive switches, the G9SE tested to its EMC standards, wiring in metal cabinets and conduit |
| 6.2 Other environment: temperature, shock, vibration, humidity | 10 | yes | IP67 switches indoors, within their ratings |
| **Total** | | **65** | 65 needed. **80** with the channels in separate cables |

**Recommendation (cost: one more 2-core cable per device, a few dollars):** run channel 1 and channel 2 in separate
cables from each switch to the cabinet. That makes the separation item claimable and gives 15 points of margin, so
the score no longer rests on the training item. It also strengthens the case for excluding a short circuit between
the channels (ISO 13849-2, Annex D). The G9SE's instruction sheet doesn't say whether it detects such a short in this
wiring.

## 6. The result

| Safety function | PLr | Input devices (Cat 3) | Safety relay | Laser's loops | PL | Meets PLr |
|---|---|---|---|---|---|---|
| SF1 lid (the box's door) opened | d | d (DCavg low, MTTFd high) | e | d | **d** | yes |
| SF2 beam tube opened | d | d (DCavg low, MTTFd high) | e | d | **d** | yes |
| SF3 E-stop pressed | d | d (DCavg low, MTTFd high) | e | d | **d** | yes |
| SF4 key turned off | c | d (DCavg low, MTTFd high) | e | d | **d** | yes |
| SF5 bimetal opens (stray beam heats the tube or the window ring) | not assigned | b (DCavg none, MTTFd high (estimate)) | e | d | **b** | - |

How the table was built:

- **Input devices:** Table 7 gives PL d for Category 3, DCavg low and MTTFd high.
- **Combining:** Table 11 combines subsystems in series without PFHd values. It takes the lowest PL and lowers it one
  step only if more than three subsystems share it. Here PL d is the lowest, carried by two subsystems, so PL d.
- **With PFHd values,** IPG's and Omron's PFHd plus the inputs' would be summed, and the sum must stay under
  1 × 10⁻⁶ per hour for PL d. That is why IPG's figure matters. A PL d subsystem near the top of its band, plus the
  inputs, could cross the line. Table 11 rules this out only as a simplification.
- **SF5:** two channels but no diagnostics, so it counts as Category B with high MTTFd: PL b. If the 67L075 counted as
  well-tried, Category 1 and PL c are the most it could reach.

## 7. Reaction time and the lid

The safety path takes up to 515 ms: 15 ms for the relay and 500 ms for the laser to remove diode power. With one loop
failed it can take up to 1,015 ms.

The D4NS opens its contacts within the first few millimeters of the key's travel. With no guard lock, the beam has to
stop before anyone can look through the gap. Two things to check:

- **Measure how fast the lid can be opened.** Time the lid from closed to a 10 mm gap, at the arrival checks.
- **Is the margin enough?** Ask the LSO whether the K3 path's millisecond stop counts as the practical margin.

If the gap opens in under about 1 s and the LSO wants the margin from the safety path itself, there are two fixes:

- a guard-locking switch that holds the lid until X1 has been low for 1 s. Omron's D4NL and D4SL-N are of this kind;
  neither is chosen or priced;
- a lid latch that takes longer than that to release.

## 8. Assumptions and what is open

| Item | Status | Who closes it |
|---|---|---|
| IPG: Category 3, PL d, and PFHd of the loops on the 2015 unit (CTL-OUT-IPG) | stated in the guide; PFHd not in the repo | IPG, on the arrival questions |
| Omron: the G9SE-201's PFHd; B10d of the D4NS | not found in the instruction sheet or the catalog | Omron's SISTEMA library (the PDFs returned "Access Denied" to this runner) |
| IDEC: the XW1E's B10d; the key switch's part and B10d | not found; Table C.1 values used | IDEC's data, when the key switch is chosen |
| ISO 13849-1:2015 Table C.1, Table 7, Table 11 and Annex F values; ISO/TR 24119's table; ISO 14119's PL d cap with one actuator | secondary sources (paywalled standards) | a licensed copy, at validation (ISO 13849-2) |
| The ISO 13849-1:2023 edition | this note uses the 2015 numbering; check that the 2023 edition's simplified method gives the same | whoever validates the chain |
| The proof test before each day's first build and after service, logged | in `commission.py`; logging and an `arm` precondition not yet written | the supervisor run |
| The channels in separate cables (CCF margin) | recommended here | the wiring run |
| The lid's opening time against 515 ms | not measured | arrival checks; the LSO |
| PLr values | the repo's estimate (S2 F1 P2 → d), ours for the E-stop and key | the LSO and EHS |
| Validation of the chain (ISO 13849-2: fault list, tests, records) | not done | at commissioning, with EHS |
