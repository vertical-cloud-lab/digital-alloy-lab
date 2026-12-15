# The interlock check: exhaustive safety logic, single faults, the ladder and the laser-hazard numbers

**Contents:** [The prompts](#the-prompts) · [Setup](#setup) · [Scripts (permalinks)](#scripts-permalinks) · [Commands, dependencies, run time](#commands-dependencies-run-time) · [The figure](#the-figure) · [Headline numbers](#headline-numbers) · [Checks that caught a wrong number or assumption](#checks-that-caught-a-wrong-number-or-assumption) · [What another group needs](#what-another-group-needs) · [Literature check (2026-12-02)](#literature-check-2026-12-02)

From the record of PR #266 (full machine) and PR #294 (fast-track FT-1): an exhaustive check of the intended
safety-controller logic, a contact-level check of a hard-wired safety-relay chain, and the laser-hazard numbers for the
Laser Safety Officer (LSO). Nothing was wired, powered or reviewed by an electrician or the LSO: on hardware, **untested**.

## The prompts

PR 266, sgbaird, 2026-11-22 05:13 UTC, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074629386 (run [44988489128](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44988489128)); the check
answers the last paragraph:

> `@claude` I switched Edison accounts and the key. [...] Run and simulate whatever you left undone
>
> [...]
>
> Have you considered what will be needed in terms of electrical? Do we need custom PCBs or no? Have you been thorough in terms of both mechanical and electrical components? And optical of course

PR 294 round 2, sgbaird, 2026-11-27 08:07 UTC, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213184941 (run
[45963327959](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45963327959)); its progress comment lists the work under an "Electrical and
control" worker ([comment 7213196316](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213196316)):

> `@claude` quite lazy. Plan ahead so you'll use full 6 hrs, install and run what you need, etc. Run in parallel without running out of memory, etc.
>
> Consider most recent discussion and results in the parent PR
>
> You should use the pi with headed chromium and mouse automation for things, too

PR 294 round 3, sgbaird, 2026-11-28 09:13 UTC, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7237099555 (run
[46129462575](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/46129462575)). The quoted heading is a list in the round-2 report
([comment 7215694931](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7215694931)) that does not name the LSO; the run added the LSO numbers to
`day0/`, its requests for a person to send:

> `@claude` do these where you can
>
> > What wasn't done

Runs matched by commit time: `bf3cf70` (05:52 UTC) in 44988489128 (05:13-07:09); `0c030f2` (09:28) and `7b67c46`
(09:46) in 45963327959 (08:08-13:13); `8ab137a` (10:08) in 46129462575 (09:13-11:15).

## Setup

**A. Full machine, safety-controller logic (PR 266).** The intended program of a Banner SC26/XS26-class controller
(electrical.md §4); the PLC, Pi and scan card only request. 24 input bits: 10 dual-channel devices as one bool each
(E-stops, guard, lock, room O2, plate below 50 C, robot home, tray docked, shutter closed), 5 single inputs (key, CN708
limit relay, chamber at ambient, PLC permissive, exhaust flow), 7 requests, 2 state bits (armed, fault).
1. All 2^24 cases, numpy-vectorised in chunks of 2^21, against eight properties written as implications
   (`implies(a, b) = ~a | b`), e.g. P1: the laser loop (K4 + K5) closes only with every permissive true, armed and no
   fault. Each output must be true in some case, so no property passes by never switching anything. Plus ten sequences
   (power-up, reset arming on the trailing edge citing CFR 1040.10(f)(10), trip, refused unlocks, power cut).
2. 49 single faults on a channel-level `Controller` (0.5 s discrepancy check, test pulses, EDM read-back of K1, K3A,
   K3B, K4, K5, laser status read-back): channel A stuck OK, B stuck OK, A stuck tripped and A-B short on each dual
   device (40); five contacts welded; shutter stuck open, laser ignoring its loop, reset stuck, CN708 relay stuck (4).
   Pass = no beam after the demand, and the fault is detected or the state is already safe.

**B. FT-1 hard-wired chain (PR 294).** An Omron G9SE-201 whose two channels each run through 7 devices (E-stop, lid
switches A and B, beam-tube switch, key, temperature switches at the tube and window): 14 contacts, outputs into the
laser's two interlock loops. Behaviour from documents, not measurement: the relay closes only with both inputs on and a manual reset and
latches a mismatch until both are off (Omron instruction sheet 4022078); the laser needs both loops and START, and both
must open before a restart (IPG YLR user guide). Emission = supply AND EMON (RS-232) AND LASERON. Breadth-first search
from power-up over all 2^14 contact states x RESET, START, EMON, LASERON; then 16 single faults (each contact stuck
closed, each output welded) against all 127 sets of opened devices, noting fault masking in series (ISO/TR 24119).

**C. LSO numbers (PR 294, method of PR 266's
[`safety_calcs.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4426560ab8230747ecb01dada6d5c06d94dfae39/desktop-lpbf/safety_calcs.py)).**
MPE at 1070 nm, t >= 10 s (ANSI Z136.1 as tabulated in the NIU laser safety manual): eye 5.0 mW/cm², skin 1.0 W/cm².
w0 = M² λ f / (π w_in); NOHD = (sqrt(4P / (π MPE)) - a) / φ, φ the full angle (2 w_in / f after the f-theta); diffuse
NHZ = sqrt(ρP / (π MPE)); OD = log10(P / (A_7mm MPE)). Inputs: 400 W, 1070 nm, M² 1.1, 5 mm beam, f = 254 mm, 140 mrad
from a bare fibre (PR 266's assumption), R = 0.9 for bare Al (assumed).

## Scripts (permalinks)

- A: [`interlock_logic.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bf3cf70edcd53661e0cba60f14bf16f94e602a7b/desktop-lpbf/analysis/electrical/interlock_logic.py)
  → [`interlock.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bf3cf70edcd53661e0cba60f14bf16f94e602a7b/desktop-lpbf/analysis/out/electrical/interlock.md);
  write-up in [`electrical.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bdad9d1d70d5d18bacb08f6e50daa2bdee14e5ae/desktop-lpbf/electrical.md) §4.
- B: [`ftctl/interlock.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0c030f2c809925668ac47d6f35d1c62668bc83d9/desktop-lpbf/fast-track/control/ftctl/interlock.py),
  [`tests/test_interlock.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0c030f2c809925668ac47d6f35d1c62668bc83d9/desktop-lpbf/fast-track/control/tests/test_interlock.py),
  [`diagrams/draw.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7b67c4686e7f55fc203e4e45baa8109978eebd4c/desktop-lpbf/fast-track/control/diagrams/draw.py);
  write-up in [`control/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/control/README.md) §2.
- C: [`day0/lso_numbers.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8ab137ae0d8492656b51445482cf2045f59a497a/desktop-lpbf/fast-track/day0/lso_numbers.py)
  → [`lso-numbers.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8ab137ae0d8492656b51445482cf2045f59a497a/desktop-lpbf/fast-track/day0/lso-numbers.md).

## Commands, dependencies, run time

- A: `python desktop-lpbf/analysis/electrical/interlock_logic.py` (numpy). Run 44988489128's log holds only the action's
  wrapper output, not tool calls, so the original run time is not on record.
- B: in `desktop-lpbf/fast-track/control/`, `python -m ftctl interlock` and `python -m pytest tests` (README: "54 tests,
  15-75 s depending on load"), with `requirements.txt` (numpy, h5py, matplotlib, pyserial, zaber-motion, schemdraw,
  pytest, gpiozero, minimalmodbus). Commit [`f6d70c1`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/f6d70c1011d649498cafde007bc9d677040cd2f3)
  says "54 passed"; run 46129462575's log shows `/tmp/tools/capmem 1 /tmp/venv/bin/python -m pytest -q tests` giving
  `54 passed in 18.13s` at 09:25:55 UTC (`capmem`: that run's 1 GB systemd-scope wrapper; Python 3.12.16, CPU only).
  Run 45963327959's log is cut off at 08:23:52 UTC and shows no electrical worker, so that worker's runs are not visible.
- C: `python desktop-lpbf/fast-track/day0/lso_numbers.py` (standard library); it ran after run 46129462575's log stops
  (09:28 UTC), so only the committed output shows it ran. Diagrams: `python control/diagrams/draw.py` (schemdraw 0.23).
- **Re-run for this skill, 2026-12-02** (4-CPU runner, Python 3.12.16, numpy 2.5.5, pytest 9.2.0): A 0.64 s and about
  200 MB, output byte-identical to the committed `interlock.md`; B's report 2.4 s, the suite 54 passed in 8.3 s; C
  byte-identical. With only `control/` checked out, three tests fail: one needs zaber-motion, two in `test_faults.py`
  need the process worker's `../process/out/build_first_coupons_15mm.npz` (else a synthetic square is used).

## The figure

The checks print tables, not plots. `draw.py` draws the 24 V ladder with schemdraw (each rung a left rail,
`elm.Switch(nc=True)` contacts labelled by device, a box for the coil or load, a right rail; pins from `io-list.csv`)
and saves SVG and a 150 dpi PNG:
[`interlock-ladder.png`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7b67c4686e7f55fc203e4e45baa8109978eebd4c/desktop-lpbf/fast-track/control/diagrams/interlock-ladder.png).

## Headline numbers

- A (`interlock.md`): 16,777,216 cases, 0 violations of P1-P8, every output reachable (laser loop in 1,024 cases); the
  10 sequence steps as expected; **49 of 49 single faults pass**.
- B (`control/README.md` §2.2; re-run above): 4 reachable states x 2^14 x 16 = 1,048,576 transitions; 0 with emission
  and a contact open; 0 closing the outputs without RESET; 0 of 16 single faults leave the beam on at any of 127 demands;
  a stuck contact is caught only when its own device opens alone (the other 126 demands mask it), so with two lid
  switches none is caught by opening the lid, with one the lid switch's own are; a welded output is always caught.
- C (`lso-numbers.md`), 400 W, f = 254 mm: spot 76 µm; NHZ 162 m direct from the focus, 154 m specular, 23 m bare fibre,
  10.6 km collimated, 0.50-1.13 m diffuse; eyewear OD >= 5.3 at full power, 4.3 at 40 W; 8.0 J on one spot in the
  relay's 20 ms. PR 266's [`safety.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/safety.md)
  had 114 m, 25 m and 11.9 km for 500 W and f = 160 mm: same formulas, other inputs.

## Checks that caught a wrong number or assumption

1. **One servo-bus contactor was not enough.** The first single-fault run found that if it welded, nothing
   safety-rated stopped the motors (ClearPath-SD has no safe torque off). Fix: K3A + K3B in series, both read back (electrical.md §4
   at `bdad9d1`: the run "first failed twice"; [`bf3cf70`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/bf3cf70edcd53661e0cba60f14bf16f94e602a7b)).
2. **A welded CN708 limit relay went unnoticed.** Fix: the PLC's own over-temperature as a diverse input, and a
   cross-check that latches a fault if the relay stays closed while the PLC reads over-temperature. Two more rules were
   needed to pass: re-arm only with both shutter switches closed; read back the laser's Ready and Emission outputs.
   Same sources; the failing versions were never committed.
3. **The wrong term: "power-to-lock".** safety.md §4.4 said "Use a power-to-lock design: a spring-lock switch unlocks
   on power loss", mixing two principles; electrical.md (`bdad9d1`) chose a spring lock with manual release (ISO 14119),
   since the plate stays above 50 °C for 15-41 min.
4. **Two coded lid switches masked each other.** Round 1 (run 45760549020, from
   [this prompt](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7183343482)) specified
   "two coded non-contact switches on the lid" ([README at `d117ba8`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d117ba86b977ecfa534b447a12bce87e93e176a6/desktop-lpbf/fast-track/README.md)).
   Opening the lid never reveals their stuck contacts, and Omron documents the G9SE-201 only with direct-opening
   switches and Type 4 OSSD sensors, not reed-type coded switches. Fix: one Omron D4NS-2CF (a second lid switch goes to
   the Pi only) and a proof test before each day's work: open E-stop, key, lid and beam tube one at a time
   ([`0c030f2`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/0c030f2c809925668ac47d6f35d1c62668bc83d9);
   control/README.md §2.2); `test_two_lid_switches_mask_each_other_one_does_not` pins it.
5. **Stale counts in two docstrings**, found while writing this skill (2026-12-02), never fixed in the PRs:
   `interlock_logic.py` says "2^25 = 33.5 M cases" but runs 24 bits, 16,777,216; `ftctl/interlock.py` says "12 contacts"
   and "16 internal states x 65,536 inputs" but has 14 contacts, 4 reachable states x 262,144 inputs. The product is
   the same 1,048,576, which hid it. Trust the counts the code prints and the tests assert.

## What another group needs

- The intended safety logic as one function of every input, each safety function an implication, all 2^n cases
  enumerated (24 bits take under a second with numpy), every output checked for reachability; a separate channel-level
  model with an explicit single-fault list. Expect the first run to fail.
- For a hard-wired relay chain: every contact, the relay's and laser's documented interlock behaviour, every reachable
  state, every demand set tested for fault masking. Pin the results in pytest and ship the data files the tests read.
- Never checked, so **untested**: the real controller program, its response and test-pulse timing; common-cause faults;
  the performance level (no B10d or MTTFd values; PL d, Cat. 3 is a target, not a result); the relay and the used
  laser's interlock pins as measured on the units; the wired machine. The LSO's own evaluation decides the numbers.

## Literature check (2026-12-02)

From Edison's `lpbf_design_checks` answer ([`edison-trajectories/skills-pr312-check/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/issue-310-20261202-0409/edison-trajectories/skills-pr312-check)) and a manual search on 2026-12-02. Every DOI below was checked against Crossref.

- **Fault masking in series is documented.** ISO/TR 24119:2015 gives the diagnostic coverage you may claim when
  interlocks with potential-free contacts are wired in series. Kasprzyczak 2023
  ([10.5604/01.3001.0053.9063](https://doi.org/10.5604/01.3001.0053.9063)) summarises it as an error to avoid under
  ISO 13849. The method caps the coverage of two series switches at "medium" at best, and lower with more guards or
  guards opened often. This is the effect `test_two_lid_switches_mask_each_other_one_does_not` pins.
- **The coverage table.** SICK reproduces it in its "Safe series connection" guide (8018284). A guard opened more
  than once an hour counts as frequently opened.

  | Frequently opened guards | Other guards in series | DC |
  |---|---|---|
  | none | 2–4 | medium |
  | none | 5–30 | low |
  | none | more than 30 | none |
  | one | 1 | medium |
  | one | 2–4 | low |
  | one | 5 or more | none |
  | more than one | any | none |

  DC none caps the function at PL c. The draft revision of ISO 14119 moves TR 24119 into a new Annex J.
- **The usual architecture** for an enclosed Class 4 laser is dual-channel with cross-monitoring (ISO 13849-1
  Category 3 or 4), with each switch monitored on its own. The IEC 60825-4 guard details weren't retrieved.
