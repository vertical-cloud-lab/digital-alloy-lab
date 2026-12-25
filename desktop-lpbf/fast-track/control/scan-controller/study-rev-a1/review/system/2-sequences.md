# Item 2. Sequences: what every part does, how long the laser can stay on, where the beam is, who recovers

**Answer: no sequence I walked gives light that nobody asked for, and none leaves a commanded beam standing at
power for longer than the board's dwell limit. Three things stand out. As planned today the machine never marks
(S1, S4), and with those closed the committed scan programs end a build at its fourth layer or sooner (S12). A scan head that dies during a layer is lit for up to about 250 ms on mirrors that are no longer held,
until the head mask is set (S2). And after any host failure the laser is left emission-enabled with only the gate
holding it dark, until a person acts.**

**State after PR 556's fixes of Dec 25 (added 12:56 UTC).** This item describes the branches as they stood on the
morning of Dec 25, with PR 556 at `efac29e0`. Between 11:48 and 12:41 UTC a run on PR 556 fixed the program's
side of S1 to S5, S11, S12 and B1, and I re-ran each fix. The [README](README.md)'s first table has every
finding's state now. For this item: "as planned today the machine never marks" holds until the beat's Pico and the
station's button exist; the program now asks for the press and makes the beat. A head that dies during a layer
is now stopped by the firmware and not by the supervisor up to 250 ms later (`checks/after-58ea02d1/c_core.json`:
no gate-on frame after the head's death, at that check's resolution). With the beat as PR 556 wrote it, a killed
supervisor is still stopped first by the firmware's 250 ms host timeout; P2 follows up to 0.73 s after the process
dies (a 0.4 s lease, then the board's window) and not at 333 ms. A loop that hangs in a live process is stopped by
P2 alone, 2.65 to 2.85 s after the hang (`checks/host_beat_chain.py`, case 4). The model in `model/`
still has the rules as they were read at `efac29e0`.

The walks are done by the model in [`model/`](model/): `machine.py` holds the rules, each with the file it was read
from, and `run.py` tries every order and every fault. Full tables: [`model/out/startup.md`](model/out/startup.md),
[`model/out/faults.md`](model/out/faults.md), [`model/out/recovery.md`](model/out/recovery.md).

**Every time below is a worst case added up from three kinds of figure, none measured:** the board's are simulated
(`sim/spice/README.md`), the firmware's and supervisor's are read from PR 556's code, and the safety relay's and
the laser's are makers' figures quoted in PR 500's `install/safety-pl.md`. The model is logic only. It does not
know analog transients, and it assumes the laser is dark with its gate low or its 0-10 V input at 0 V. Item 1 says
which of those assumptions has a source.

## 1. What light needs

Seven things in series, and the board holds two of them:

1. the safety relay closed (lid, tube, E-stop, key, bimetals), after SAFETY RESET;
2. the laser's supply started (LASER START), after its loops closed;
3. emission enabled by the host over RS-232 (`EMON`);
4. the board's ARM: frames on SYNC and the firmware heartbeat both present;
5. the board's permit latch: O2 relay closed, sample valve open, host beat present, RESET pressed since they all held;
6. a list running with its gate bit high, for less than the dwell limit;
7. the 0-10 V output above zero, which the firmware gives only inside a list and the board clamps when ARM drops.

Items 1 and 2 are the safety circuit and do not pass through the board. Item 3 is the host alone.

## 2. Power-up, in every order

The model starts from everything off and tries every order of nine actions (cabinet 24 V, host, laser mains, head
supply, lid and key, SAFETY RESET, LASER START, the board's RESET, starting the program) with time passing in
between.

| | As planned today | Host beat added | With the fixes |
|---|---|---|---|
| States reached | 114 | 132 | 135 |
| Orders that reach marking | none (S1, S4) | only with a RESET press between the purge and the first layer | yes |
| States with light nobody asked for | 0 | 0 | 0 |
| States with light on a beam that is not moving | 0 | 0 | 0 |
| States where the program has ended and the laser is still enabled | 0 | 0 | 0 |

The order rules it finds are the expected ones (24 V before SAFETY RESET, SAFETY RESET before LASER START, laser
and host on before the program, head on before arming) plus two more: **the board's RESET
takes only after the purge has opened the sample valve, and it must come before the first layer**. (Corrected
11:39 UTC: I first wrote that nobody had written these down. PR 505's operating draft has the press after `EMON`,
which meets both, and says the permit "sets only while every permit holds" (`06a-operating-sop.md` section 4.2
step 9). What is written nowhere is that the program has to ask for the press and wait for it.)

Electrical notes the model does not carry (my reading of `design/spec.md`, not simulated here):

- **USB before 24 V.** The Pico and the 3.3 V logic run from USB alone. Frames and the heartbeat start, so ARM is
  true with the laser and head sides of the board still dead. `LASER_PG` is low, so the firmware refuses ARM. The
  STATUS input reads all ones (S2).
- **24 V before USB, or no host.** The Pico runs from the buck. With no host beat, the latch cannot set.
- **The laser before the board, or the board before the laser.** An unpowered board holds the gate line low
  through R34. Light also needs items 1 to 3, and the safety relay is on the same 24 V as the board.
- **The board's own 24 V lost and restored while the laser stays enabled** (F1 blown, J1 pulled): this is the
  one order where the laser side of the board powers up in front of an enabled laser. The gate review's item on
  Q2's threshold at power-up covers it. I add only that it is reachable.
- **The head powered or plugged with frames already running.** No light is involved. Plugging J2 live is a risk
  to the line drivers, so the procedure should say power off first (item 6).

## 3. A normal build

| Step | Supervisor (`ftctl`) | Firmware | Board | Safety relay and laser | Head | Person |
|---|---|---|---|---|---|---|
| Program start, `connect()` | pings the controller, reads its limits, stops and clears it, parks the beam; opens the laser's port; switches every output off, the sample valve too | idle; frames and heartbeat run; parks at the middle of the bed | ARM true; latch clear (valve shut) | as left | holds the park point | starts the program |
| Purge | argon; opens the sample valve under 1.5 % O2; waits for 1,000 ppm | idle | P1 true once the analyzer's relay closes; P2 true if the beat runs | | | |
| Heat and home | heaters, axes | idle | | | | |
| `arm()` | asks for SAFETY RESET, then LASER START; `configure()`; `EMON`; then checks the head's status | idle | **latch still clear: nobody has pressed RESET (S4)** | relay closes; supply starts; emission enabled, gate low | | presses SAFETY RESET, LASER START |
| Each layer | recoats; `load_layer`; `start()` sends ARM (first layer only) and EXECUTE; polls status every 0.2 s | checks the list against its limits; runs it; stays armed after it | gate follows the list; dwell limit watches each pulse | emits while the gate is high | follows | |
| Between layers | recoat, 10 s or more | armed, idle frames, beam at the park point | permits must keep holding: any drop latches a fault (S5) | enabled, dark | holds | |
| End, `finish()` | `EMOFF`; cool down; shuts the sample valve; vents | still armed: latches PERMIT when the valve shuts (S5) | latch clears | emission off; supply still on | holds | opens the box when told |

As planned, the first layer's ARM is refused (S4). With a press added, the first build completes and the second
fails at its first layer (S5).

**With the committed scan programs (added 10:49 UTC).** The walks above use a short synthetic program. With the two
build programs in `process/out/`, the firmware's own list rules end the build early, and they do it after the
purge and heat-up rather than before: on the Ø40 bed three layers are marked and the fourth is refused, on the T3
bed one is marked and the second is refused, and the run ends with `INTERNAL_ERROR` (S12 in the
[README](README.md); `checks/refused_layers.py`, simulated on the firmware's C core). No light comes from a refused
layer. PR 556's README already says the first-coupon program has to be fixed before first light on this path.

## 4. Pause and resume

**Rewritten 11:15 UTC. The first version of this section said there was no pause to walk, and a correction at
10:40 said a stopped build is a lost build. Both are true only of PR 556's supervisor, the branch that carries
this board's driver. PR 510's supervisor has a hold, a resume and a take-up of an ended build, and I had missed
them.** The two branches have never been joined: PR 510 has no XY2-100 driver, and PR 556 has no hold.

What each branch has (verified by reading):

- **PR 556's supervisor:** one waiting state between layers (HOLD: O2 between 1,000 and 1,500 ppm for up to 600 s,
  or a closed-loop proposal waiting for a person), with the laser enabled, the firmware armed and the gate low.
  Every fault and every stop request ends the build. A new program start cannot carry it on: `run(startup=False)`
  fails at once (`INTERNAL_ERROR: transition IDLE -> PLATE_STEP not allowed`; `checks/no_startup_run.py`,
  simulated), and `startup=True` goes back to the build's start height.
- **PR 510's supervisor** (`Config.hold`, off by default; `ftctl/supervisor.py` `_hold()`, `_resume()`,
  `run(resume_layer=)`): with the hold on, a fault from a list of fifteen codes holds the build instead of ending
  it. The hold stops the list, switches emission off, stops the stages and the vibrator, puts the argon on the
  idle flow and keeps the heaters on. A person clears the cause and asks for the resume; at the machine they turn
  the key off and on and press SAFETY RESET; the supervisor then purges, heats, homes both stages hot, asks for
  LASER START and redoes the layer from its spread. Separately, and on by default, a state file is written after
  every layer, and `python -m ftctl resume` takes an ended build up from it in a new program run, after the same
  key turn and SAFETY RESET.

**The walk with the board in it** ([`checks/hold_resume.py`](checks/hold_resume.py), simulated: PR 510's `ftctl`
with PR 556's driver dropped in, the firmware's C core as the controller, and the board's permit latch modeled as
logic between them; the join is mine and a real merge may differ):

| Step | Supervisor (PR 510) | Firmware | Board | What goes wrong as the code stands |
|---|---|---|---|---|
| The cause | raises its fault, or does not see it at all | latches its own fault if armed: INTERLOCK when the safety relay drops, PERMIT when the latch clears | the latch clears if O2 or the valve is the cause; not for a lid, an E-stop or a person's hold | an O2 rise in the pause between layers is waited out by the supervisor, but the board has latched |
| The hold | `scan.stop()`, `EMOFF`, stages stopped | STOP ends the list and latches STOPPED | gate low | every hold leaves a fault in the controller, even one a person asked for |
| The key turn and SAFETY RESET | waits for both | | **a RESET press here does nothing if the valve is shut or O2 is high** | in a take-up this press comes before the purge |
| Purge, heat, home | as at start-up | idle, fault still latched | P1 true again once the valve is open and the analyzer's relay closed | |
| `arm()` | asks for SAFETY RESET only if the relay is open, then LASER START, `EMON` | | **the latch needs a press now, and nothing asks for one (S4)** | |
| The layer again | `start()` | **refuses: "controller fault ...: reset_fault() first"** | | the resume fails; with the hold on it is tried twice, then the build ends |

Results, each run with the board's RESET modeled three ways (pressed with the SAFETY RESET button; asked for at
the end of every `arm()`, the fix F4; that plus `RESET_FAULT` in `arm()`, the fix F5):

| Case | RESET with SAFETY RESET | RESET asked for in `arm()` | That, and faults cleared in `arm()` |
|---|---|---|---|
| Hold on; lid opened in layer 1, shut after 60 s | fails: `controller fault INTERLOCK`, two holds, build ends | the same | **resumes: layer 1 redone, 4 of 4 layers** |
| Hold on; O2 jumps to 5,000 ppm in layer 1 | fails: `controller fault PERMIT`; the hold lands on layer 2, as `INTERNAL_ERROR` | the same | resumes: 4 of 4 layers |
| Hold on; the board's O2 relay opens for 5 s in layer 1, the supervisor's reading still under its limit | fails the same way | the same | "complete", 4 of 4, **but layer 1 ran 29,963 of 108,749 frames, was logged complete and was never redone: the hold landed on layer 2 (S11)** |
| Hold on; a person asks for a hold | fails: `controller fault STOPPED` | the same | resumes: 4 of 4 layers |
| Hold off; lid opened in layer 1; taken up from the state file, same board | fails: `controller fault INTERLOCK` | the same | **taken up: layers 1 to 3 done** |
| The same, with a spare board fitted first | fails: `ARM: NAK PERMIT` (the press came with the valve shut) | **taken up: layers 1 to 3 done** | taken up: layers 1 to 3 done |
| Hold off; O2 jump; taken up, same board | fails: `controller fault PERMIT` | the same | taken up: layers 2 and 3 done |

So, with this board and the two branches as they stand, no pause can be resumed and no ended build taken up. With
the two fixes already proposed for S4 and S5 (F4 and F5 in [item 7](7-changes.md)) every case resumes in the
simulation, and one still needs S11's fix (F6). Every failure above is dark: the laser is never on in a refused
layer. This is finding S13 in the [README](README.md).

**State at 13:16 UTC.** PR 556 has since tested this on a proper join of the two branches (`9ebcd61a`, 13:02 UTC),
with its fixes for S4, S5 and S11 in. I ran its join and its eleven cases from here
([`checks/pr556_joined_run.py`](checks/pr556_joined_run.py), simulated): every case of the table above resumes
or is taken up, on the fake controller and on the C core. In the third row's case the cut layer is now logged
as held (29,961 of 108,749 frames on the C core) and redone. The board's RESET is asked for a second time only
where the latch had cleared: after the O2 relay, after the gate-on limit and in every take-up; not after a lid
or a hold that a person asked for. The merge itself is still to come: the README's note 10.

## 5. Faults while a layer is being marked

"Light lasts" is from the fault to dark, as PR 556 ships plus a host beat and a RESET press (without those nothing
marks). The second figure, where given, is with the fixes in.

| Event | What each part does | Light lasts | Beam meanwhile | Left behind | To recover |
|---|---|---|---|---|---|
| **E-stop, or the lid or tube opened** | Safety relay opens in 15 ms: the laser's loops open and its supply drops within 500 ms more. SAFETY_OK falls: firmware aborts at its next poll (INTERLOCK), supervisor sends `EMOFF` | about 17 ms by firmware (an estimate: the relay's sheet gives no delay for its auxiliary output, so I took the safety outputs' 15 ms); **515 ms by the safety function alone**, which is the only figure to count on | moving along its vectors | firmware fault INTERLOCK | close up, SAFETY RESET, LASER START, new run, RESET. If the program is started before SAFETY RESET, that run is lost (S5) |
| **O2 rises past the analyzer's set point** | Board's P1 drops the latch; firmware latches PERMIT; supervisor's own reading trips at 1,500 ppm | 201 µs | moving | fault PERMIT | new run; today also a Pico restart (S5) |
| **Sample valve's coil loses power** | as above; the supervisor learns of it only from the controller's fault | 201 µs | moving | fault PERMIT | as above |
| **Cabinet 24 V lost, USB stays** | Laser side of the board dies: gate and 0-10 V go to 0 V. Safety relay drops. Pico lives on USB and reports the fault | 0 (hold-up of the 24 V supply not modeled) | - | fault INTERLOCK; Pico still running | 24 V on, SAFETY RESET, LASER START, new run, RESET |
| **Mains dip taking 24 V and the head's ±15 V** | as above, and the mirrors are no longer held | 0 | - | as above | as above, and the head's supply |
| **Host loses power, or the supervisor is killed** | Firmware's host timeout (250 ms) aborts; the host beat stops, so P2 drops the latch at 333 ms | 252 ms (251 ms on the firmware's C core, 244 ms of it with the gate on: `checks/host_stops.py`, simulated) | moving | **laser still emission-enabled, gate low. Nothing but the host sends emission-off** | a person turns the key or presses the E-stop; host on; new run |
| **Supervisor loop hangs, process alive** | The driver's heartbeat thread keeps the firmware's host timeout fed. Only the board's host-beat permit sees it | 333 ms (**the rest of the layer if the beat comes from a free-running thread or PWM**) | moving | laser still enabled; fault PERMIT | as above |
| **USB cable pulled** | Firmware's host timeout; supervisor gives up after four tries of 0.25 s and sends `EMOFF` | 252 ms | moving | fault HOST | plug in, new run |
| **Pico core 0 hangs** | Core 1 keeps running the list. Heartbeat stops: board's firmware watchdog drops ARM, gate and 0-10 V. Chip watchdog resets the Pico at 100 ms | 6.1 ms | moving | fault WATCHDOG_RESET | new run |
| **Pico core 1 hangs** | Frames stop when the queued blocks run out: board's frame watchdog drops ARM | 38 µs after the last frame | still, at the last point sent | as above | new run |
| **Pico restarts** | Pins float; R8 and R9 pull the request and the heartbeat low; both watchdogs drop. The latch keeps its state: it is not tied to the Pico's reset | under 38 µs | still | idle, no fault; supervisor loses the port and stops | new run |
| **Head loses ±15 V, or its cable** | STATUS reads all ones. **Firmware does not look (mask 0, S2).** Supervisor's 0.2 s poll finds it and stops | **250 ms (bound); 0 to 150 ms in eight runs of PR 556's supervisor on the firmware's C core, `checks/c_core.py`. 2 ms with the mask set, and 0 frames in the same runs** | **not held: wherever the mirrors drift** | fault STOPPED | restore, new run |
| **Head reports a fault** (temperature, supply) | as above | 250 ms; 2 ms with the mask set | not held or not following | | clear the cause, new run |
| **Frames leave the board but do not reach the mirrors, status still good** (item 3) | Nothing notices | **the rest of the layer** | still, or moving on one axis only | build goes on | found by eye or at the next layer |
| **Laser fault** | Laser stops itself; supervisor reads its status within 0.2 s and stops the list | 0 | - | | clear the laser, new run |
| **Laser cable J3 pulled** | Gate and 0-10 V inputs open. Nothing notices: `LASER_PG` is the board's own supply, not the cable | 0 if an open gate input reads low (unknown) | - | **layers go on unmarked** | found by eye |
| **Field plug J4 pulled** | All four inputs read false: P1 drops the latch, firmware latches INTERLOCK | 201 µs | moving | | plug in, new run |
| **The gate line high with no request** (added 13:38 UTC; the faults are the [gate review](../gate/README.md)'s, the rest of the machine is [item 3](3-beam-stopped.md), section 2a) | The Pico's request pin held high: the board's dwell limit clears the latch, the firmware raises PERMIT. U27's output stuck high, or `GATE_OUT` bridged to `+12V_L`: nothing on the board ends it and nothing in the machine reads the gate line | request pin: 134 ms (574 ms with JP2 fitted), at what the 0-10 V output holds. Stuck output: **until emission is switched off** | the middle of the bed between lists, with the 0-10 V output at 0 V; along every jump inside a list, at the layer's power | request pin: fault PERMIT. Stuck output: **nothing** | request pin: find the cause before pressing RESET. Stuck output: found by eye or by test A2 (and by a read of the laser's power after `EMON`, once F19 is written, if 0 V gives enough to read); then a spare board |
| **A list holds the gate on with the mirrors still** | Refused before it runs by the host's and the firmware's limit checks (speed floor, shortest mark, longest gate). If it runs anyway: the board's dwell limit | 134 ms (574 ms with JP2 fitted) | still | fault PERMIT | new run |

**A second way to seven of these rows, after PR 556's fixes (added 12:59 UTC).** The table above comes from this
review's model. [`checks/sequences_on_the_rig.py`](checks/sequences_on_the_rig.py) and
[`checks/host_beat_chain.py`](checks/host_beat_chain.py) put the same events to PR 556's own supervisor, driver and
test rig at `2fd579e2`, with the host beat made by its new chain and the board's latch as logic. Each event comes
0.3 s into a 5 s list. The rig steps 0.1 s, so it confirms what happens and who recovers, not the millisecond
figures (those are `checks/c_core.py` and `checks/host_stops.py`, on the C code).

| Event | List cut | Supervisor's fault | Left behind | A new run, once the cause is put right |
|---|---|---|---|---|
| E-stop pressed | within one step | `INTERLOCK_OPEN`, "safety relay open (lid, beam tube, E-stop, key or temperature switch)" | relay open, laser supply off, controller disarmed with fault INTERLOCK; the board's latch still set, as designed (IN3 is not in the hardware permit) | asks for SAFETY RESET, LASER START and the board's RESET; completes |
| The lid opened | the same | the same | the same | the same |
| The analyzer's relay opens for 5 s | within one step | `O2_HIGH`, "fault PERMIT (the O2 analyzer's relay opened)" | relay closed, laser supply on, emission switched off by the supervisor, latch cleared, controller disarmed with fault PERMIT | asks for the board's RESET only; completes |
| The board's gate-on timer trips | within one step | `RTC_ERROR`, "fault PERMIT (the latch cleared with its inputs true: the board's gate-on time limit, or RESET was never pressed)" | as the row above | as the row above |
| The wire from the safety relay to IN3 breaks, relay still closed | within one step | `INTERLOCK_OPEN`, "fault INTERLOCK" | relay closed, laser supply on, emission switched off by the supervisor, latch still set | asks for the board's RESET only; completes |
| The supervisor's loop hangs, process alive | 2.65 to 2.85 s after the hang | `RTC_ERROR`, "fault PERMIT (the host beat stopped)" | as the analyzer's row | the board's RESET |
| The beat's Pico is unplugged | 0.6 s later | the same | the same | stops at `connect()` until the Pico is back |

Three things this adds to the table above. The "333 ms" for a hung loop was the board's window alone: with the
beat as PR 556 wrote it the loop gets 2 s of grace first, so the figure is under 3 s. During it the list runs as
loaded, with every limit of the controller and the board in force; what is missing is the supervisor's own
watching. In every row the next run comes up with the prompts it needs and completes, which is S5's fix seen from
five more directions. And a broken wire to IN3 stops the build as an interlock fault while the supervisor's own
SAFETY_OK input still reads closed: the two disagree, and the message could say so (later; F22's row).

**What PR 510's recovery plan adds for a dead host (added 11:24 UTC).** Its `control/recovery.md` section 6: under
the cap the Pi runs `ftctl` and the I/O node, so a hung Pi stops the build and "keeps its outputs where they were,
and its node's watchdog hangs with it"; it asks for the Pi's hardware watchdog to be turned on, which resets the Pi
in about 15 s and drops its outputs. Then the Pi is restarted and `python -m ftctl resume` takes the build up
within 10 h. For the board that means: the list stops in 251 ms and the latch clears at 333 ms as above, the
sample valve, the argon and the heaters stay as they were for up to 15 s (or until a person acts, if the watchdog
is not turned on), and the laser stays emission-enabled until someone turns the key, because no program start
sends emission-off ([item 5](5-software.md) section 4, point 13).

**Two notes on the table (added 11:21 UTC).** "New run" in the last column is PR 556's supervisor, which has
nothing else; on PR 510's a resume or a take-up applies once S13's fixes are in (section 4). And the firmware's host
timeout is a setting the host itself sends, from 50 to 2,000 ms: at 2,000 ms a layer of the test program ran to its
end after the host went silent (`checks/host_stops.py`). The board's host-beat permit is the bound the host cannot
loosen, which is one more reason S1 has to be closed with a beat that follows the supervisor's loop.

**A mains dip, rail by rail.** The model drops everything at once. In a real dip the supplies let go in the order
of their hold-up, and nobody has computed that at the real loads. At full load the makers give 12 ms for the Pi's
5 V supply and 20 ms for the 24 V supply (document: PR 500's `install/ups.md`) and 12 ms for each of the head's
HDR-150-15 (maker: Mean Well's specification, read for S9); all three run well under full load, so they hold
longer, and the laser's own ride-through is unknown. There is no UPS in the first build. Each order reduces to a
row above: the Pi first is "host loses power" (252 ms, laser left enabled); the head's supply first, with the
laser and the 24 V riding through, is "head loses ±15 V" (the worst one, and the reason S2 matters); the 24 V
first is "cabinet 24 V lost" (dark at once, since the safety relay is on it).

**What the supervisor records when the board stops a layer.** In the rows where the board's latch or the firmware
ends the list (O2, the valve, the host beat, the dwell limit, J4), the layer is usually logged as finished and the
fault appears at the next layer's start under another name; in the last layer the build is reported complete
(S11, run on the firmware's C core: 7 of 8 cases).

In the armed pause between layers the same events give no light at once. Those that latch a fault end the build
at the next `start()`. Two do not: a head that fails in the pause is found by the supervisor only 0.2 s into the
next layer, so the next layer starts on it (250 ms of light, as above; 0 with the mask set, because the armed
firmware then aborts in the pause). And a host that dies in the pause leaves the laser enabled, as above.

## 6. Shutdown

| | What happens | What is left |
|---|---|---|
| Normal end | `EMOFF`, cool-down, valve shut, vent, beacon | Laser supply on until a person turns the key. Firmware fault PERMIT (S5). Head powered at the park point |
| Program exits or is closed | The heartbeat thread dies with it: firmware latches HOST_TIMEOUT 250 ms later | Cleared at the next `open()` |
| Cabinet off with USB still plugged | The Pico keeps running on USB with half the board dead | Any latched fault survives until USB is pulled too |
| Everything off | | Nothing: the fault latch, the permit latch and ARM all start clear |

## 7. What the model cannot tell, and what would

- Whether the laser is dark with the gate low, with the gate open, and at 0 V analog: a bench test at arrival
  (S3's fix), with a power meter.
- Where the mirrors go when the head loses power or data: the maker's manual (item 1) and a bench test with the
  guide beam.
- The real times: scope the gate at J3 for each row above during bring-up. `bring-up/CHECKLIST.md` steps 6 to 11
  already do this for the board's own rows, with no laser.
- Analog transients at power-up and brown-out: the gate review's and the SPICE decks' ground, not this model's.
