# Checking interlock and safety logic exhaustively

**Contents:** [The logic as a function](#the-logic-as-a-function) · [Single faults](#single-faults) · [Relay chains and fault masking](#relay-chains-and-fault-masking) · [Terms and architecture](#terms-and-architecture) · [Laser hazard numbers](#laser-hazard-numbers) · [Tests, pictures, limits](#tests-pictures-limits) · [In the worked example](#in-the-worked-example)

Safety logic is small enough to check completely. Write the intended logic as a function of every input, enumerate
every combination, inject every single fault, and pin the results in tests. Expect the first run to fail: finding
that on paper is the point. The result is evidence for a design review, not a safety rating. A performance level
(PL) or category stays a target until a qualified person, usually the institution's safety officer, confirms it on
the real parts and wiring.

## The logic as a function

- Model the controller's intended program (safety controller, PLC or relay logic) as one function. At this level a
  dual-channel device is one bool; add the single inputs, operator requests and state bits (armed, fault).
- Write each safety function as an implication, `implies(a, b) = ~a | b`. For example: the hazard output (the laser's
  interlock loop) is closed only if every permissive is true, the system is armed and there is no fault.
- Enumerate all 2^n input combinations with numpy, in chunks of 2^21 rows. 24 inputs took under a second and about
  200 MB.
- Check that every output is true in at least one case. A property about an output that never switches passes
  vacuously.
- Add the sequences a single evaluation misses: power-up, arming on the trailing edge of reset (for lasers, cited to
  21 CFR 1040.10(f)(10)), a trip, refused unlock requests, a power cut.

## Single faults

- Build a second model at channel level: two channels per device, a discrepancy time (0.5 s in the example), test
  pulses, and read-back (EDM) of every contactor and of the hazard source's status outputs.
- Write the fault list out. For each dual-channel device: channel A stuck OK, B stuck OK, A stuck tripped, and an A-B
  short. Then each contactor welded, and the machine's own faults: a shutter stuck open, a laser ignoring its
  interlock loop, a reset button stuck, a limit relay stuck.
- Pass: after a demand the hazard is removed, and the fault is either detected or the state is already safe.

## Relay chains and fault masking

- For a hard-wired chain, model every contact. For example, two channels each running through 7 devices (E-stop, guard
  switches, key, temperature switches) make 14 contacts into a safety relay whose outputs feed the hazard source's two
  interlock loops.
- Take the relay's and the hazard source's behavior from their documents, and mark it as documented, not measured: the
  relay closes only with both inputs on plus a manual reset, and latches a channel mismatch until both open; the laser
  needs both loops closed plus START, and both must open before a restart.
- Search breadth-first from power-up over all contact states and control inputs (reset, start, emission enable, laser
  on). Assert that nothing emits with any contact open and no output closes without reset.
- Inject single faults (each contact stuck closed, each output welded) and test each against every set of opened
  devices (2^7 − 1 = 127 for 7 devices).
- Look for fault masking. With potential-free contacts in series, a stuck contact shows only when its own device opens
  alone; opening any other device in the chain hides it. Two switches on one guard always open together, so neither
  ever reveals the other's fault. ISO/TR 24119 limits the diagnostic coverage (DC) you may claim; the table below is
  as reproduced in SICK's guide "Safe series connection" (8018284), and
  [Kasprzyczak 2023](https://doi.org/10.5604/01.3001.0053.9063) summarizes the method:

  | Frequently opened guards | Other guards in series | DC |
  |---|---|---|
  | none | 2–4 | medium |
  | none | 5–30 | low |
  | none | more than 30 | none |
  | one | 1 | medium |
  | one | 2–4 | low |
  | one | 5 or more | none |
  | more than one | any | none |

  A guard opened more than once an hour counts as frequently opened. DC none caps the function at PL c. The draft
  revision of ISO 14119 moves TR 24119 into a new Annex J.
- Fixes for masking: one direct-opening switch per guard into the relay (any extra switch reports only to the
  monitoring computer), and a proof test before each day's work that opens each device alone. Check that the relay's
  maker documents the sensor types you plan to use with it.

## Terms and architecture

- Name the guard-locking principle correctly. A spring-applied lock stays locked when power is lost; a power-to-lock
  one opens. A spec reading "power-to-lock: a spring lock that unlocks on power loss" mixes the two. Where the hazard
  outlasts the power (a plate that stays hot for many minutes), use a spring-applied lock with a manual release
  (ISO 14119).
- The usual architecture for an enclosed Class 4 laser is dual-channel with cross-monitoring (ISO 13849-1 Category 3
  or 4), with each switch monitored on its own. IEC 60825-4's guard details were not checked.

## Laser hazard numbers

For a laser machine the safety officer will also want hazard distances and eyewear ratings. The formulas used, with
the MPE at 1070 nm for exposures of 10 s or more from ANSI Z136.1 as tabulated in the NIU laser safety manual (eye
5.0 mW/cm², skin 1.0 W/cm²):

- focused waist: w0 = M² λ f / (π w_in), with w_in the beam radius at the lens;
- NOHD = (sqrt(4P / (π MPE)) − a) / φ, with a the beam diameter where it leaves the optics and φ the full divergence
  angle (2 w_in / f after an f-theta lens);
- diffuse NHZ = sqrt(ρ P / (π MPE)), with ρ the reflectance (0.9 was assumed for bare aluminum);
- eyewear OD = log10(P / (A_7mm MPE)), with A_7mm the area of a 7 mm aperture;
- the energy on one spot while the safety relay drops out: P times its response time.

These are inputs to the safety officer's evaluation, not a substitute for it.

## Tests, pictures, limits

- Pin the results in pytest, including any masking result (a test that two switches on one guard mask each other and
  one does not), and commit the data files the tests read.
- Trust the counts the code prints and the tests assert, not docstrings: two docstrings had stale counts whose
  products happened to equal the real one.
- The picture for this check is the ladder diagram, drawn with schemdraw: each rung a left rail, `elm.Switch(nc=True)`
  contacts labeled by device, a box for the coil or load, and a right rail, with pins read from the I/O list (a CSV).
  Save SVG and a 150 dpi PNG.
- Say what was not checked: the real controller program and its response and test-pulse timing; common-cause faults;
  the PL itself (without B10d or MTTFd values, "PL d, Category 3" is a target, not a result); the relay's and the
  hazard source's interlock pins as measured on the units; the wired machine.

## In the worked example

The controller model had 24 inputs (16,777,216 cases) and 49 single faults. The first single-fault run failed twice:
with its one servo contactor welded, nothing safety-rated stopped the motors, whose drives had no safe torque off
(fix: a second contactor in series, both read back); a welded over-temperature limit relay went unnoticed (fix: the
PLC's own reading as a diverse input, cross-checked). The fast-track relay chain showed two coded lid switches
masking each other; it moved to one direct-opening switch and a daily proof test. Nothing was wired, powered or
reviewed by the safety officer.

Source scripts: [controller logic](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/bf3cf70edcd53661e0cba60f14bf16f94e602a7b/desktop-lpbf/analysis/electrical/interlock_logic.py), [relay chain](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0c030f2c809925668ac47d6f35d1c62668bc83d9/desktop-lpbf/fast-track/control/ftctl/interlock.py) and [its tests](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0c030f2c809925668ac47d6f35d1c62668bc83d9/desktop-lpbf/fast-track/control/tests/test_interlock.py), [ladder](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/7b67c4686e7f55fc203e4e45baa8109978eebd4c/desktop-lpbf/fast-track/control/diagrams/draw.py), [laser numbers](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8ab137ae0d8492656b51445482cf2045f59a497a/desktop-lpbf/fast-track/day0/lso_numbers.py)
