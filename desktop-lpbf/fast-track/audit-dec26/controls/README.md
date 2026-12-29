# FT-1 audit Dec 26, 7 of 8: controls and software, end to end

Issue 666, run on 2026-12-28 and, after the first run's seat ran out of credits at 01:20 UTC, finished by a retry on
2026-12-29. Report only: nothing outside this folder was changed, and nothing was ordered or sent.

**Is this part of FT-1 ready for the Jan 4 orders and machining? Ready after named changes.** The Jan 4 list needs
the rows in "What to add to the Jan 4 list" below. Machining is not affected, except the cable entry in the scan
controller's hood (C-16). Two pins have to move before the Pi's input board is built (C-14). The machine cannot run
a build yet for software reasons that do not touch the orders (C-03, C-04). One software gap has to be closed
before anyone works at the box with the stages under the program's control (C-38).

## The five findings that matter most

1. **The Jan 4 list was last built on Dec 19, and none of the controls parts found since are on it.** Without them
   the laser's gate can never open and the Pi cannot read its 24 V inputs. The list needs a Pico and a powered USB
   hub for the host beat, the Pi's input board, and three shunt resistors (C-02, C-15, C-18). The program also stops
   in its first second without the exhaust's percent O₂ transmitter and four monitoring thermocouples, which the
   budget put off. Buy them, or change the software (C-01). Settle three more things with the same order:
   - The transmitter picked for the exhaust is a room oxygen monitor, and its manual does not show that it reads
     near zero, which the purge needs (C-37).
   - The scan controller board is still not ordered. Ordered on Jan 4, it lands about Jan 13 to 18. That is after
     the plan's scanner checks, and a few days before the used scan head's return window closes (C-23).
   - The ±15 V supplies on the list are rated at 12 times the ripple SCANLAB asks for (C-19).

   A PERMIT RESET button costs little and belongs on the same order (C-05).
2. **Two things at the bench can hurt a person or the used laser.**
   - Before the laser is armed, the program ignores an open lid and a pressed E-stop, and nothing in hardware stops
     the stages. With either one during the start-up home, both stages finished their moves, and the program
     noticed 10 minutes later. With the lid opened in the heat-up, the plate went on heating. The operating
     procedure says `ftctl` stops the stages (C-38, new, checked two independent ways).
   - A bench page on PR 556 still tells a person to burn a calibration grid with a cross on the lens axis. The
     project's own back-reflection rule forbids that, and the controller accepts the grid (C-26).
3. **Two of the Pi's inputs are wired to the analog HAT's own reset and interrupt pins.** `LASER_EMISSION` is on
   GPIO 16 and `LIMIT_OK` on GPIO 20. The reset is active high, and both `ftctl` and PR 506's input board pull the
   pin up whenever the laser is not emitting. The likely result is no oxygen readings for most of a run. Move the
   two inputs, and their pull-ups, before the input board is built (C-14, new).
4. **The software that would run the machine does not exist as one program, and what exists does not yet fit what
   was bought.**
   - Three open branches each change the supervisor (PR 510, PR 556, PR 562). No command runs the real machine,
     writes the board's limits block, jogs or vents (C-04, C-07).
   - None of the four committed scan programs is accepted by the scan controller. PR 556's own sky-writing option
     leaves 8 coupon layers refused, each for a zero-length mark, but what it does to the melt is untested. The
     two first-light rungs ask for more power than the board's ceiling (C-03).
   - The piston's sketch reads the over-travel switch on the order the wrong way round, so the piston cannot home
     (C-35).
   - On the used recoater stage, a blade held by a curled part goes unseen for up to five scanned layers (C-41,
     new).
5. **During a build nothing notices a trace oxygen reading that has stopped moving.** In simulation, an 80-layer
   build with a 3 L/min air leak and a frozen analyzer ran to the end with the box at 2.1 % O₂. The first powder is
   AlSi10Mg, and the cell is a used one. The percent sensor of finding 1 is the cross-check (C-06, new).

## What to add to the Jan 4 list

| Add | Why | Finding |
|---|---|---|
| One Macurco OX-6 for the exhaust (G6, row B0493), once it is known to read near zero (C-37), or the decision to run without it | `ftctl` cannot start without it on PR 556 or PR 510; it is also the only check on the trace cell, and the only check that the box has really been vented before the lid opens | C-01, C-06, C-37 |
| The monitoring thermocouples (MON6: the probe B0491 and the two patches B0492, with their connectors and fitting B0444, B0445, B0448) and a part for the "stage" channel, or a software switch | `ftctl` stops at its first reading with any of the four open | C-01 |
| PR 556's row B0579 (Pico 2 H, three, for the firmware bench) plus one, a USB lead, and two cores to J4 pins 4 and 5 | the host beat for the board's permit; the spares serve the bring-up kit's beat and C-23's fallback | C-02 |
| A mains-powered USB hub, seven ports | six USB serial devices, four ports on the Pi | C-02 |
| A momentary button for the station, and an optocoupler or small relay for J9 inside the controller's box | PERMIT RESET cannot be pressed with the lid on | C-05 |
| PR 506's Pi input board (W28: three LTV-847, resistors, diodes, header, terminals), and the rest of PR 506's "now" rows after a row-by-row check | nothing bought or listed lets the Pi read its ten 24 V inputs | C-15, C-16 |
| Three 250 ohm 0.1 % resistors (four with a spare) | the 4-20 mA inputs of the MCC 128 | C-18 |
| An M20 EMC gland (7 to 13 mm) for the controller's status cable and a 20 mm hole in its hood, or a shielded six-core cable of 9 mm or less | the picked cable is 11.4 mm and the gland clamps 4.5 to 9 mm; the same reel feeds five runs, so the gland is the smaller change | C-16 |
| An LC filter for each 15 V rail (or a low-ripple pair in place of the HDR-150-15) | SCANLAB asks for 10 mV peak to peak; the HDR is rated 120 mV | C-19 |
| Two AM26C31 and two AM26C32 in DIP (PR 556's rows X05, X06, dropped Dec 17) | a bare Pico can then move the head's mirrors and read its status if the board is late | C-23 |
| The Teensy's USB lead, PR 510's rows R490-01 to R490-03, the Pi's USB-C power pigtail, and for the screw piston a 74AHCT125 buffer, a small board with headers and terminals, two 22 kΩ and two 3.3 kΩ resistors | on no list | C-18 |
| PR 510's 8-input Modbus module (its row R490-06), or the decision to run without it (`--no-di`) | the joined program reads `WATER_OK`, `LID_CLOSED` and six more inputs through it | C-15 |

Prices are left out on purpose; every part is small except the OX-6 (about $550 at list).

## How it was checked

- **The audit's own rig** (`harness/`, with a `README.md` and `setup.sh` to rerun it). It runs the repository's code
  unchanged, joined as on the machine: the supervisor, the host driver through its own serial link, the beat feeder,
  the spare Pico's program, and the firmware's C core compiled for the host. Around them is a model of the board's
  gate chain that I wrote from `scan-controller/design/spec.md` §3 and §3a, stepped in 0.5 µs cells, and `ftctl`'s
  own simulated plant. It is not the repository's test rig.
- **Runs:** full builds from power-up to shutdown; every layer of the four committed scan programs through the
  driver's rules, the firmware's C check, and a third count from the files' own arrays; 56 fault cases on PR 556,
  the same 56 on PR 510 joined with PR 556, and the same 56 on that join set up as FT-1 was bought (PR 510's
  `now_set()`: the screw piston's driver, the used recoater stage, no camera); 8 of them also at the board's timer
  corners; 15 crash, hold and restart cases, 13 of them again on the as-bought set.
- **The Pi I/O node's own code** (`harness/pinode_check.py`, 15 checks): the real server and client classes on mock
  pins, with stand-ins for the two HATs and the two SOLO controllers.
- **Five helpers, two at a time, each working alone and without opening the earlier reviews:** every signal against
  the parts lists and the Pi's ports (`parts-ports/`), 98 claims against the makers' own documents (`datasheets/`),
  the bring-up kit against round 6 (`bring-up/`), the commissioning lists and the procedures' commands
  (`commissioning/`), and the piston's stepper firmware against its driver (`piston/`). I re-checked each of their
  must-fix and should-fix items myself, on the files, by a run of my own, or in the maker's document.
- **Cold first.** `FINDINGS-cold.md` was pushed (559af7c1, b67b395d) before I opened the earlier reviews. The labels
  below were added afterwards.
- **The retry's re-check** (`recheck/`). Two more helpers, each alone and told not to use the rig or its outputs,
  re-read every must-fix and should-fix row against the files at the named commits. I checked each correction they
  proposed. I gave C-38 a second check of my own on the repository's own simulator and its own `lid_open` and
  `estop` faults, and read MCC's library for C-14. I simulated a recoater blade held by a curled part on the
  as-bought set with PR 510's own model of the used stage (C-41), since none of the rig's cases holds a stage. Rerun
  from the committed copy, the rig's new-board case and the I/O node check gave their committed results.
- **Nothing was measured on hardware.** Every "simulated" below means the rig above.

Branch heads used, none moved since the hand-off (checked again on Dec 29 at 02:07 UTC): PR 294 499a3a4, PR 556 6b4855a, PR 510 bda5bdc, PR 653 43c39a4
(none was listed), PR 649 24ce205, PR 506 2837a3a, PR 505 59cf1d8, PR 508 c7437d4, PR 562 85ab455, PR 517 4395741,
PR 500 7fdcf98. Earlier reviews read afterwards: `shop/rubber-duck-dec18.md` (499a3a4), `assumptions-audit/`
(PR 561, 7df1093), `ablation/` (PR 564, 1edb650), `study-rev-a1/review/system/` (PR 653, 43c39a4). Paths below are
under `desktop-lpbf/fast-track/`.

## Findings

Ratings are the hand-off's. **Must-fix:** could hurt someone, damage the laser or scan head, or the machine cannot
work. **Should-fix:** would cost a week or about $500. **Later:** everything else. Labels: **new**, **known, open**
(an earlier review or a design document has it and it is still open at these heads), **known, fixed**, or
**earlier conclusion wrong**. Each must-fix and should-fix names two independent ways it is known.

### Must-fix

| # | Finding | Label | Place | How I know, two ways | Smallest fix | Who, by when |
|---|---|---|---|---|---|---|
| C-01 | `ftctl` stops in its first second without the exhaust's percent O₂ transmitter (G6) or with any of the four monitoring thermocouples open. G6 and three thermocouples are on the "later" list; "stage" has no part on any list. | Oxygen half: known, open (PR 505 README §4 item 20; system review S8). Thermocouple half: new. | `budget-35k/decisions.csv:16`, `bom-full/bom-full.csv` B0493, B0491, B0492 (499a3a4); `control/ftctl/supervisor.py:291-299` (6b4855a), `:349-357` (bda5bdc) | Simulated on PR 556: `O2_HIGH` and `TC_OPEN` at 0.26 s (`harness/out/faults-pr556.md`, `no_pct_sensor`, `no_monitor_tcs`). Run by a helper on PR 510's own simulator, and by me on PR 562's: its `--no-pct` mode runs, and still stops on the thermocouples. | Buy both (above). Or bring PR 562's `--no-pct` into the joined supervisor and add a switch for the thermocouples. Buying keeps the cross-check of C-06 and the check that the vent happened: in PR 562's own simulator, `--no-pct` with the vent valve stuck shut ends in `SAFE_TO_OPEN` with the box at 0.24 % O₂, where the version with the sensor faults after 3 h (`harness/out/no-pct-vent.json`). | Sterling decides, by Jan 4 |
| C-02 | The host beat that the board's permit needs has no parts and no wire: no Pico for it on any purchase list, no hub on any list, and PR 506's wire 851 to IN4 starts at "open" with no return. (Retry: PR 556's `bom-full.csv` B0579 and `xy2-100/bom.csv` X01 do list three Pico 2 H, "for firmware bring-up before the JLC boards arrive"; none of the three is bought or on the Jan 4 list, and PR 649's bring-up kit needs a second Pico of its own for its bench beat.) | Known, open (system review S1, S10; its rows W1, P1, P4). Nothing has reached a list since. | `control/scan-controller/design/spec.md` §3a (43c39a4); `control/xy2-100/host-beat/README.md:99-108`, `xy2-100/README.md:514` (6b4855a); `wiring/out/wire-list.csv:184` (2837a3a); `shop/out/jan4.csv` (499a3a4) | Measured on the files: my search and a helper's separate search of every list. Simulated: with no beat the run stops at 3.3 s with a clear message, nothing purged (`no_beat_at_all`). | The parts above. The cheapest way: B0579 onto the Jan 4 list with one more board (Pico 2 H, about $6 each), which also covers the bring-up kit's beat and C-23's fallback. Give wire 851 its source (the Pico's GP15) and a return to J4 pin 5 | Sterling (list), the wiring thread (PR 506), by Jan 4 |
| C-03 | None of the four committed scan programs is accepted. Coupons: 298 of 500 layers refused (216 with the hatch as committed). T3: 366 of 366. Rungs 1 and 2: whole, for lines at 400 W, 355 W and 305 W against the 300 W ceiling. | Coupons and T3: known, open (PR 556 `xy2-100/README.md` §5.3; system review S12, F13, with the same 298). The two rungs: new. | `process/out/*.npz` (the same four files on every branch); `control/xy2-100/firmware/core/xy2_core.c` `xy2_check_list`, `control/ftctl/hw/xy2.py` `check_list`, `default_limits` (6b4855a) | Measured three ways that agree: the driver's rules, the firmware's C check (`harness/out/scan-programs.md`), and a count from the files' own arrays with plain geometry (`harness/out/scan-programs-by-hand.md`). A full build on the rig stops at the recipe check, before the purge. | Regenerate the programs for this controller: no marks under about 27 µm, rungs within the ceiling (or set the ceiling from IPG's answer on back reflection), T3 contours under the JP2 limit. Add the firmware's check to the generator. (Retry, from a helper's count, checked on the files: the 27 µm floor is the driver's `RUN_SLOW` rule, because the gate window includes the 250 µs laser-off delay. Regenerating is not enough alone: `ftctl`'s own `backref.make_inward` (`backref.py:155-181`) splits each hatch vector at the foot of the perpendicular from the lens axis, and those pieces alone refuse 82 of the 298 coupon layers. So it must not leave pieces under the floor either. A cheaper first step is PR 556's own sky-writing option, which leaves 8 coupon layers refused, each for a zero-length mark (`xy2-100/README.md` §5.3). "366 of 366" for T3 holds for the default limits block, with JP2 open. With JP2 fitted and the block written from the measured time, it is 84 layers as committed, or 242 turned.) | The process thread with PR 556, before first light. Not a Jan 4 item |
| C-04 | No command runs the real machine, and the software as it would run is on three branches. PR 510 (hold, resume, the stepper piston), PR 556 (the scan controller) and PR 562 (`--no-pct`, build modules) all change `supervisor.py`, `hw/sim.py`, `hw/interfaces.py` and `faults.py` from the same base. Nothing writes the board's limits block either (`write_limits` has no caller outside the tests), and a board without one refuses to arm. Nothing opens the real stages: `open_piston` and `open_chain` have no caller. Thirteen steps of the procedures call for an `ftctl` command that does not exist: start a build, stop, jog, vent, the guide laser, each commissioning routine. | Known, open (PR 510 README §14; PR 556 `host-beat/README.md:109`; system review S13 and its spare-board list). New: PR 562 is a third copy, with 14 more conflicts; no tool for the limits block. | `control/ftctl/__main__.py` on every branch (`simulate`, `resume`, `envelope`, ...; `Machine(` only in `hw/sim.py`); `control/tests/pr510_join.py` (6b4855a) | Measured on the files, by me and separately by three helpers (`commissioning/lists-and-commands.md` §C lists the steps; `bring-up/kit-vs-round6.md` S3 the limits block). The PR 510 + PR 556 join (5 conflicts in 3 files) runs on my rig. `git merge-file` of PR 562 onto that join: 14 conflicts in 5 files. | Merge the three; then one `run` command that builds the machine from a ports file, with a dry run against the fakes, and one command each for the limits block, a jog, a stop and each commissioning routine | The control software thread, before `ftctl` drives its first device |
| C-14 | `LASER_EMISSION` (GPIO 16) and `LIMIT_OK` (GPIO 20) are on the MCC 128's reset and interrupt pins. The file's header says the HATs use only GPIO 8-13 and 26. A field input pulled high on GPIO 16 can hold the HAT in reset, and the HAT drives GPIO 20 against the opto's transistor. | New (in none of the four earlier reviews) | `control/ftctl/hw/pinode.py:9,33` (499a3a4, 6b4855a), `:44` (bda5bdc); `control/io-list.csv` rows P-01, P-04; `wiring/out/wire-list.csv:144,148` (2837a3a) | MCC's library, read by me: `lib/mcc128.c` `#define RESET_GPIO 16`, `IRQ_GPIO 20`. MCC's electrical specification, p. 3, found by two helpers separately. The effect is suspected, not bench-tested; the clash is certain. Retry: MCC's library pulses the reset high, so it is active high. `pinode.py:92` opens both pins with `pull_up=True`, and PR 506 adds a 10 kΩ pull-up on every input (`wiring/README.md:157`, 2837a3a). So GPIO 16 is held high whenever the laser is not emitting, and the HAT is likely held in reset then, unless its own pull-down is under about 3 kΩ. MCC does not publish that value. | No pin is spare: every GPIO from 2 to 27 is claimed on every branch. GPIO 5 and 6 are claimed by two options at quantity 0 (the lit door sign's `SIGN_LIT` and the gas loop's `BLOWER`): move the two inputs there in `IN_PINS`, the io-list and PR 506's two wires (and their 10 kΩ pull-ups on X5) if both options stay out. If the Laser Safety Officer asks for the lit sign, put one input on a spare MCC 128 channel through a divider, as the loop's two switches are. Then try it with the HAT on. Retry: take `BLOWER` out of the I/O node's watchdog list (`pinode.py:121` on 6b4855a, `:231` on bda5bdc) and out of `connect()` with it. Left in, the watchdog's first trip drops `HEAT_EN` and then ends its thread on the missing name, so after the next supervisor crash `HEAT_EN` stays on (`recheck/blower_watchdog.py`, on mock pins, PR 556 and PR 510) | The control software and wiring threads, before the Pi's input board is built |
| C-26 | PR 556's bench page tells a person to burn a calibration grid that has a cross centered on the lens axis, and the scan controller accepts it. Of its 113 crosses at 40 W, 12 reach inside the 15 mm back-reflection keep-out, and the L mark is 2.1 mm from the axis. The keep-out is checked only in the supervisor, per layer and over the whole recipe (`check_program`, `:975-983`); the driver's own `load_layer`, which the page uses, has no such check, and neither has the firmware. | Known, open: PR 505 says "Not PR 556's grid" and uses PR 508's 73 crosses (`procedures/06d-alignment.md:156,269-270`). The page, the generator and the driver are unchanged, and the system review does not have it. | `control/xy2-100/calibration.md:50-58`, `control/ftctl/fieldcal.py:28-55`, `control/ftctl/hw/xy2.py:1360-1373`, `control/ftctl/supervisor.py:794` (6b4855a) | Run by a helper (`commissioning/lists-and-commands.md` K-01). By me, another way: distances from the axis by plain geometry (one node at 0.00 mm; 11 nodes and 25 of 228 vectors inside 15 mm), the repository's own `backref.check_layer` (it reports the 25), and the list through the driver's rules and the firmware's C check on the `s2cal` bed (both accept it). What 40 W returns from an anodized plate is not known; the repository's model for a polished plate on the axis is 69 to 78 % back into the fiber. | Drop the nodes within 15.6 mm of the axis in `fieldcal.grid_points` and move the L; run the keep-out check inside `Xy2Scan.load_layer` so that no caller can skip it; strike the snippet in `calibration.md` until then | The PR 556 thread, before any powered beam in S2 |
| C-38 | Before the laser is armed, the program ignores an open lid and a pressed E-stop: the stages keep moving and the plate keeps heating. `SAFETY_OK` is checked only while armed, and nothing reads `LID_CLOSED`. The operating procedure says of the E-stop that "`ftctl` then safe-stops the stages", and the control README gives the reason the safe stop halts them: "a person may be at the lid". That holds in a build (0.1 s; the recoater ran on 2 mm). It does not hold while the stages home at start-up, in a resume's home, or in any commissioning move: with the E-stop pressed or the lid opened during the home, both stages finished their moves (the recoater 53 mm, the piston 7.75 mm) and the program said nothing for 10 minutes. With the lid opened in the heat-up at 124 °C, the plate went on to 202 °C and the stages then homed with the lid open. The stages' 48 V supply plugs in beside the cabinet and nothing drawn lets the E-stop or the lid switch it, so only software can stop them; the Zaber stages push 25 N (recoater) and 100 N (piston) continuously, and the as-bought screw piston about 700 N at stall. This is not a laser hazard: the chain still opens the laser's interlock in hardware, and the E-stop's third contact still drops the heaters. | New | `control/ftctl/supervisor.py:313-316` (`if self.armed:`), `:556-558` (the first place the chain is asked about, with a 600 s wait), `:328-331` (oxygen is a fault only while scanning); `LID_CLOSED` appears only in `hw/interfaces.py:10`, `hw/pinode.py:34` and `hw/sim.py:520`; `control/README.md:149`, `:456` ("The E-stop does not cut mains"); `control/io-list.csv:53-54` (the stages' supply), all 6b4855a. `procedures/06a-operating-sop.md:236`, `procedures/07b-spill-response.md:20` (59cf1d8). `install/safety-pl.md:80-84` (what each safety function switches) and `install/power.md:259` ("The PC and the Zaber supply plug in beside the cabinet, not through Q1"), 7fdcf98 | Run on the rig, six cases each on PR 556, on the join and on FT-1 as bought (`harness/unarmed_stops.py`, `harness/out/unarmed-stops-*.json`): the same result on all three. The retry checked it again without the rig, using the repository's own `lid_open` and `estop` faults through `ftctl simulate`'s path. With either one during the home, both stages finished their moves (piston 15.5 mm, recoater 28.7 mm), and the program reacted only when the SAFETY RESET prompt timed out at 600 s (`recheck/README.md`). Read by me in the supervisor, the README, the I/O list, the power page and the two procedures. The simulator lets no air in when the lid opens; on the machine the oxygen would rise, and the read shows the program would not act on it either before it scans. The Zaber forces are the maker's (`datasheets/claims.csv:77-78`); the screw piston's is calculated in `piston/` | In every state: `LID_CLOSED` low stops both stages and the heaters and says why; a heater contactor that is off while heat is commanded (`K1_ON`, already wired) or PR 510's `ESTOP_OK` does the same. Until then, change the sentence in the two procedures. For the hardware side, see "For the other audits" | The control software thread (PR 556, PR 510) and the procedures thread (PR 505), before a stage is moved from `ftctl` with a person at the box |

### Should-fix

| # | Finding | Label | Place | How I know, two ways | Smallest fix | Who, by when |
|---|---|---|---|---|---|---|
| C-06 | A trace O₂ reading that has frozen, a dead cell, or a sample valve stuck shut is not seen during a build. Only `o2_ppm` is judged while scanning. | New. The system review's fix for a failed cell (the analyzer's status relay in series, W3) would not catch it: see "Earlier conclusions". | `control/ftctl/supervisor.py:330,482,585-597,909` (6b4855a) | Simulated: 80 layers, 3 L/min leak, analyzer frozen: every layer scanned, true O₂ 2.1 %; the same leak with a live analyzer ended the build after 4 layers (`analyzer_frozen_leak_big`, `leak_big_only`). Measured on the files: no line compares `o2_pct` with a limit while scanning. | While scanning, fault when `o2_pct` is above a floor (0.5 %, say), when the trace reading is under the box's known floor, and when it has not changed for some minutes | The control software thread, before the first build with powder |
| C-07 | Started again after a crash, PR 556 alone begins at layer 0 and raises the piston to the build start, so the part stands proud of the blade. PR 510's resume does the right thing in every case I ran, and is not merged. | New as a measured result; it follows from C-04 | `control/ftctl/supervisor.py:545,762` (6b4855a) | Simulated: `harness/out/restart.json`, `pr556_kill_mid_rerun` (0.06 mm proud after 3 layers; 9 mm from layer 300) against `joined_kill_mid_resume`. Measured on the files: `run()` has no resume argument. | The merge of C-04. A smaller fix (a helper's read, checked by me): PR 556's `run()` already computes each layer's height from its absolute index (`:762`) and parks the blade left before the piston rises (`:544`), so the crash comes from starting at layer 0, as the command line does (`__main__.py:95`), with nothing that records the last layer done. Go straight to layer k's height after the home, as PR 510 does (`supervisor.py:785`, bda5bdc), and add a first-layer option | With C-04 |
| C-15 | Nothing bought or on the Jan 4 list lets the Pi read its ten 24 V inputs. The board that was bought is a 16-input Modbus module, and `ftctl` on PR 294's head and PR 556 reads each input on its own pin; PR 506 designed the replacement and that row is on PR 506 only. The branches also disagree on where two of the inputs sit: PR 510 reads `WATER_OK`, `LID_CLOSED` and six more over Modbus from another module (its row R490-06, on no list) and gives GPIO 2 and 3 to a room sensor, while PR 506 wires those two inputs to GPIO 2 and 3. Joined, the program needs that module or its `--no-di` switch. | New | `control/io-list.csv:72` (499a3a4); `wiring/README.md` §2.2, `wiring/out/bom-rows.csv:29` (2837a3a); `shop/out/jan4.csv:13` | Measured on the files by a helper (`parts-ports/FINDINGS.md` F3) and again by me. | PR 506's W28 on the Jan 4 list. Possibly cheaper, not checked: the bought 24DIA16 is itself a Modbus input board, so it might stand in for R490-06 on PR 510's Modbus path, though PR 506 §2.2 argues that safety-related inputs should not hang on a polled bus | Sterling, the wiring thread, by Jan 4 |
| C-16 | Four wiring points: (a) the status cable is 11.4 mm and the controller's EMC gland clamps 4.5 to 9 mm; (b) 22 or 23 of PR 506's 31 "now" rows are not on the Jan 4 list, depending on whether W18 (a G9SE-201 under another vendor's number) and a third D4DS-K1 key count; five of them have no part number, and several swap a part the list does carry (FB3W-512Z for -413Z, three D4NS-4CF for two D4NS-2CF, SJOOW 16/3 for 14/3); (c) the laser's status pins and the J3 lead wait on the unboxing, and J3 must stay unplugged until the modulation input is measured; (d) the dump's flow switch is to go to "a spare input of C3's 16-input board", which no code reads. | (a), (b): new. (c): known, open (system review S6, A1). (d): earlier conclusion wrong (the Dec 19 shop review's change). | (a) `wiring/out/field-cables.csv:27` (2837a3a), `control/scan-controller/enclosure/out/enclosure_bom.csv:4`; (b) `wiring/out/bom-rows.csv`; (c) `control/io-list.csv:5-6,11-13`; (d) `shop/out/jan4.csv:210`, `control/ftctl/hw/interfaces.py:10` | Each measured on the files by a helper (`parts-ports/FINDINGS.md` F5, F6, F8, F9) and again by me | (a) an M20 EMC gland (7 to 13 mm) in a 20 mm hole, which keeps the one cable reel that feeds five runs, or a thinner cable, before the hood is cut; (b) reconcile the lists; (c) as the files say; (d) a spare MCC 128 channel through a divider, as the loop's two switches are, checked only in S2. The code reads channels 0 to 5 on every branch, but PR 517's io-list gives 6 to the box pressure and 7 to `PERMIT_OK`, and PR 562's gives 6 to the module ID, so the wiring thread has to pick one. In series with `WATER_OK`, as first written here, the dump's water would have to run in every build, because `WATER_OK` is checked whenever the laser is armed (`supervisor.py:319`; a helper's point, checked by me) | Sterling and the wiring thread, by Jan 4; (a) before the hood is made |
| C-19 | The two HDR-150-15 supplies for the scan head are rated 120 mV peak to peak; SCANLAB's manual for the same head family asks for 10 mV and a soft start. The Jan 4 list orders them if the Dec 18 order did not go through, and it did not (Sterling's facts in the hand-off; the files say only "pending ... no order email through Dec 22"). | Known, open (system review S9, P3) | `parts.csv` row L6; `shop/out/jan4.csv:11` (499a3a4) | Makers' documents, read by a helper and again by me: Mean Well's HDR-150 specification; SCANLAB hurrySCAN 10 manual Rev. 2.6 e, p. 23 (the 2003 hurrySCAN 25's own manual was not found). Re-read by the retry from the manual's page 23: "The residual ripple of the power source should not exceed 10 mV" peak to peak, "Only use a power supply with soft start", and a "balanced source of ±(15+1.5) V with a maximum current of 3 A per pole". | Order the pair with an LC filter for each rail, or a low-ripple pair; scope both rails at the head's plug before the head is connected, and set them with the head unplugged (the trimmer reaches 18 V, the head's limit is 16.5 V) | Sterling, by Jan 4; with the power audit |
| C-23 | The controller board is not ordered. The plan has its bench check and the scanner checks on Jan 11-12; ordered on Jan 4 at "7-10 working days" it lands about Jan 13 to 18. The used head's return window closes Jan 21-25, and nothing else here can drive the head. | New (the dates) | `budget-35k/bought.csv:8` (row A30: need-by Jan 12), `shop/out/jan4.csv:11` (the head's window), `control/xy2-100/bom.csv` rows X05, X06 "dropped" (6b4855a); the hand-off: round 6 is not ordered | Measured on the files, and calculated from their dates | Order round 6 as soon as it is released, and put the two RS-422 chips back on the Jan 4 list as a fallback for the head's first test | Sterling, by Jan 4; with the ordering audit |
| C-27 | "Measure the laser's modulation input before J3 is plugged in" is not in the bench gate a builder follows for a round 6 board, nor in the bring-up kit, whose last line is "ALL STEPS PASSED". The board puts about 11 to 13.6 V on that input. By the letter this is a way to damage the laser (a helper's point). It stays should-fix because IPG's general guide and io-list L-04 give the input as CMOS to 24 V, so damage needs this unit to differ from its family; if the unboxing shows a lower limit, it becomes must-fix. | The measurement: known, open (system review S6). That it sits only in round 4's list: new. | `study-rev-a1/ROUNDS.md:153` (round 4's list) against `:258-290` (round 6's gate, steps 0 to 8) (43c39a4); `scan-controller/bring-up/bringup.py:474`, `bring-up/README.md:60-61` (24ce205) | Measured on the files by a helper (`bring-up/kit-vs-round6.md` S2) and again by me: I read the gate's steps and searched three branches for the phrase. IPG's general guide gives the input as 5 to 24 V; no document for this 2015 unit was found, which is why the step exists. | One line in round 6's gate and one in the kit: measure the laser's gate input before J3 is plugged in; passing the kit is not the go-ahead for a laser | The scan controller threads (PR 653, PR 649), before a board meets the laser |
| C-28 | The lists for the first emission into the dump and for the power ladder are refused whole: 14 of 14 for a gate held 1.07 to 6.47 s against the 67.77 ms limit, and the ladder's 320, 360 and 400 W steps for the 300 W ceiling. So the laser's own acceptance mark, 360 W or more at 100 %, cannot be measured through the board as the code stands. | The gate time: known, open (system review item 5, C1 to C4; PR 505 `06d-alignment.md:152-153`). The ceiling against the 360 W mark: new. | `control/ftctl/commission.py:540-549,679,204` (c7437d4); `control/ftctl/hw/xy2.py:547` (6b4855a) | Run by a helper through the driver's rules and the firmware's C check, which agree in all 512 cases (`commissioning/lists-results.md`). The same ceiling refuses rungs 1 and 2 in my own count from the files (C-03). | One loop of the circle per gate (the helper's what-if list is accepted: 159 gates of 33 to 41 ms). Decide how the 360 W mark is measured: a second limits block for the dump steps, or a ceiling per bed | The commissioning thread (PR 508) with PR 556, before the laser's first emission |
| C-29 | The power ladder would read 5.5 to 28 % high. It divides the measured heat by a laser-on time that leaves out the polygon delays, and the controller keeps the gate on through them. A laser giving 280 to 341 W would pass the 360 W mark, and builds would then run that much under their recipe. | New | `control/ftctl/scanprog.py:179-188` (`layer_time`: `t` gets the polygon delay, `seq` does not); `control/ftctl/commission.py:607-611,685-687` (c7437d4); `control/ftctl/hw/xy2.py:667` (6b4855a) | Run by a helper: the gate-on time of the built list against the planned one, 5.323 s against 5.037 s with the default timing and 6.468 s with the committed programs' (`commissioning/lists-and-commands.md` §B). Read by me in `layer_time`, and checked by hand: 36 corners a loop at 50 or 250 µs on a 31.7 ms loop is 5.7 % or 28 %. | Take the on-time from the driver's own run (`scan.last_run`) or the controller's report; or a polygon delay of 0 for the dump lists | The commissioning thread (PR 508), before the ladder is used to accept the laser |
| C-35 | The screw piston cannot home with the over-travel switch that is on the order, and its sketch does not read that switch during a home. (a) The Jan 4 list changes the switch to the normally closed DW-AS-624-M8-001, so that a cut cable reads as tripped. The sketch takes "pin high" as "at over-travel" and has no polarity setting. A normally closed switch is high everywhere except at the top, so the home's back-off, its first upward move, stops with error 2, and every later move is refused. (b) The switch is read only when the sketch believes it is moving up. Both search passes of a home are "down", so if the motor turns the wrong way (the sketch's sign, the driver's SW5 or the coil order) the platen is driven up past the switch into the top stop until the driver alarms, while the supervisor homes the recoater at the same time. | New. The Dec 18 shop review asked for the normally closed switch; the sketch was not changed with it. | `control/firmware/steppiston/steppiston.ino:68` (`otActive()`), `:85` (`dir > 0 && otActive()`), PR 510 `control/io-list.csv` M-25 ("PNP NO"), all bda5bdc; `shop/out/jan4.csv:382` (row A12, 499a3a4); `control/ftctl/supervisor.py:790-797` (both stages homed together, bda5bdc) | Run by a helper: the sketch itself, built for the host and driven by PR 510's own `StepDirAxis` (`piston/piston-firmware-vs-driver.md` M1, S1): with the normally closed switch the home ends with error 2 and the next move gets `ER alarm latched`; with the motor reversed the screw passed the switch and pushed on the stop until the alarm. Read by me in the sketch and the order row. The force is calculated: 52 N·cm on a 4 mm ball screw is about 700 N at stall. Where the top stop sits against the deck was not checked. | An `OT_ACTIVE_HIGH` setting beside `HOME_ACTIVE_HIGH` (0 for the normally closed part), and stop on the switch in either direction while a home is running. Correct M-25. Keep the order as it is | The piston's firmware thread (PR 510), before the piston's first home with the motor on the screw. (a) alone would show at the first home and is one line; (b) is the reason for the rating: bent blade, arm or platen parts would be remade outside |
| C-37 | Nothing shows that the exhaust's percent O₂ transmitter (G6, a Macurco OX-6) reads near zero, and the program cannot purge unless it does. The OX-6 is a room oxygen-deficiency monitor. Its manual tests it at 17 % and 20.9 %, lists the trouble codes "t01 Sensor missing" and "t100 Under range" without saying when they occur, gives no accuracy, and asks for 10 to 90 % humidity, where the exhaust is dry argon. In a trouble condition its loop goes to 24 mA, which `ftctl` reads as 25.8 %. The trace cell's valve opens only when G6 reads under 1.5 %, so a unit that faults near zero means no build: each try runs the purge for an hour and 1,600 L of argon, then `O2_TIMEOUT` (the simulator's 20 L/min on the diffuser, then 27 L/min on the nozzle; 1,200 L at 20 L/min for the whole hour). | New | `control/ftctl/config.py:37` (`trace_open_below_pct = 1.5`), `control/ftctl/supervisor.py:482-483` (the trace valve) and `:508-512` (the purge's timeout), `control/ftctl/hw/pinode.py:47-52` (6b4855a); `bom-full/order-rows.md:392` (G6 is an OX-6, row B0493); `shop/out/jan4.csv:308` (the room unit, on the Jan 4 list) | The maker's manual (Macurco OX-6 User Instructions, Rev 02.13.2015, pp. 4, 5, 13, 14, 16 to 20): the trouble signal, the error codes, the 17.0 % test gas, the clean-air calibration, the humidity range. Run on the rig: with the transmitter at its trouble signal from the start, PR 556 ended with `O2_TIMEOUT` at 3,600 s with the box truly at 152 ppm and the trace cell never opened (`harness/out/pct-trouble-pr556.json`). Whether a real OX-6 faults near zero is not known: suspected, to be settled with the unit. | Before a second OX-6 is bought for the exhaust: ask the maker what the unit does at 0 % oxygen, or flush the room unit with argon the day it lands and watch its loop (about 4 mA is a pass, 24 mA is a fail). If it fails, G6 needs a transmitter specified down to 0 %, or the run without it (PR 562's `--no-pct`, with C-01's caveat) | Sterling (a question to the maker; this run contacts no vendor), before G6 is ordered; the gas thread for the choice |
| C-41 | On FT-1 as bought, a recoater blade held by a curled part goes unseen for up to five layers, and the laser scans each of them with the blade at the part. The used X-LSM150A has no encoder, so the per-stroke load check reads nothing (`following_error_um()` returns None and `move()` skips the sample). `now_set()` turns the camera's spread check off. The stage's controller keeps counting steps to the park and reports the move done on time, so no move overruns. The only check left is the drift check at the home sensor, which runs every 5 layers (`Rehome.every_layers = 5`, marked "estimate"), at the start of a layer, so it comes after the held spread's scan. The capped run current (0.6) makes the blade stop at the curl rather than push through. Both parks are set so that the hopper, which rides on the carriage, is clear of the beam (`config.py:149-152`); held at the curl, the carriage and the hopper sit over the plate while the layer is scanned. What the beam then does to them is not modeled; at the least the part is scrapped and the blade marked. | New (the retry) | PR 510 (bda5bdc): `control/ftctl/config.py:537-553` (`Rehome`), `:595-605` (`now_set`, `camera=False`), `control/ftctl/supervisor.py:527-568` (the drift check), `:1114-1140` (`_layer`: the drift check after the return, then the plate step, the spread and the scan), `control/ftctl/hw/zaber.py:86-96` (no encoder, no reading), `control/ftctl/stroke.py` (the load check is built on the encoder) | Read in the code, as listed. Simulated on PR 510's own model of the stage (`SimNoEncoderAxis.slip_next_um`, `hw/sim.py:527-582`) on the PR 510 + PR 556 join, as bought, with the blade held at the curl on every spread from layer K0 (`recheck/stuck_blade.py`). K0 = 5: five lists (layers 5 to 9) started with the blade at the curl, then `STROKE_LOAD` at layer 10. K0 = 6: four lists. With `every_layers = 1`: one list (layer 6), then `STROKE_LOAD` at layer 7. That costs 1.1 s a layer (12.5 s to 13.6 s on the synthetic program, `recheck/layer_time.py`). | Set `Rehome.every_layers = 1` in `now_set()` for the first builds: one line, and it bounds the damage to one layer. To catch the blade before any scan: a sensor at the right park read before each list (no GPIO is left, C-14, but an MCC 128 channel through a divider would do), or park the blade on its home side for the scan | The control software thread (PR 510), before the first build with powder |

### Later

| # | Finding | Label |
|---|---|---|
| C-05 | No PERMIT RESET button at the station. With the controller's lid on nothing can set the latch, and the program asks for the press at every start and after every permit drop (header J9, `study-rev-a1/ROUNDS.md:133,325`, 43c39a4; `control/ftctl/scanctl.py:226-230`, 6b4855a; no such button on any list on any branch). **Re-rated from should-fix by the retry:** the way round it, pressing the board's SW2 with the controller's lid off, costs neither a week nor $500, so by the hand-off's rules it is later. The button costs about $20 to $50 and is still on "What to add to the Jan 4 list". The system review's W2 says how to wire it so that a stuck contact cannot set the latch. | Known, open (PR 505 finding 22; system review S4, W2, P5) |
| C-08 | When the control program dies, the laser stays with emission enabled (the board blocks the gate within 219 ms), the argon keeps flowing at the build flow, and nothing tells a person. The heaters stop only if the Pi's I/O node is a separate process (its 5 s watchdog). Simulated, `kill_mid_hold`. Two everyday ways to get there: a terminal that closes or a `kill` (the program handles Ctrl-C and nothing else, so SIGHUP and SIGTERM end it with no stop), and a second Ctrl-C. One Ctrl-C is a clean safe stop at every moment tried. A second one that lands in the first steps of that stop ends the program part-way: in 3 of 14 timings the laser was left with emission enabled and both heater zones on at 200 °C (`harness/operator_stop.py`; the gate was already closed in every case). Fix: ignore Ctrl-C once the safe stop has begun, and send SIGTERM and SIGHUP to the same stop. | New. For the gas audit |
| C-09 | One 50 ms opening of the analyzer's relay, a 3 s dropout of the beat Pico's USB, or one supervisor call longer than about 2.4 s ends the build on PR 556 alone. With PR 510's hold enabled (off by default) the same cases held and resumed, with a RESET press each time. | Known, open (system review F21) |
| C-10 | The scan head's status and the laser's control mode are first required at arming, after the purge and heat-up (17 minutes and about 450 L of argon in the plant model). Both can be read before the purge. | New |
| C-11 | A frozen plate thermocouple is noticed only by the 4 h cool-down timeout. The CN708 limit still trips on a real over-temperature (58 s, simulated). | New |
| C-12 | A vent valve stuck shut, or an argon valve stuck open, at the end of a build is reported after 3 h; the stuck-open case used about 5,500 L of argon by then. | New. For the gas audit |
| C-13 | Loss of argon flow during a build is not detected unless the O₂ rises. | New. For the gas audit |
| C-17 | After the scan board's USB device goes away and comes back, the running program cannot use it again: the driver opens its port once. A hold cannot be resumed; starting the program again resumes from the state file. The scan board and the Teensy also share the default port name `/dev/ttyACM0`. | New. Port names by serial number: known, open (system review F10) |
| C-18 | Small parts and settings on no list or page: the 250 ohm shunts, the Pi's power pigtail, a clock battery, the Teensy's lead, the screw piston's 74AHCT125 buffer with the board it sits on and its four divider resistors, PR 510's rows R490-01 to 03, the Pi's boot settings, the IN4 terminal's "3.3-5 V only" label (`parts-ports/FINDINGS.md` F10 to F17; `piston/piston-firmware-vs-driver.md` L8). PR 506's wire list has no row for either stage: the 48 V feed, the piston's switches, its alarm line and its scale. The Pi's software install is not written as steps either: the control README has `pip install -r requirements.txt`, which Raspberry Pi OS refuses outside a virtual environment (its documentation: "From Raspberry Pi OS Bookworm onwards, you cannot install libraries directly into the system version of Python"), and PR 510's `control/recovery.md` §7.0 starts the node with `/usr/bin/python3`, which would not see packages installed in one. Which OS release, which Python, and how `daqhats` is installed are not stated. | New, except the label (the Dec 23 machine-fit check) |
| C-20 | The trace analyzer's settings are not written as bench steps. A three-range unit changes range by itself and its 4-20 mA is full scale on the range in use, while `pinode.py:37` reads one fixed 0 to 10,000 ppm scale. The relays' fail-safe switches are OFF from the factory. | Ranging: new. Fail-safe: known, open (system review W3, A5) |
| C-21 | The default field scale uses 0.35 rad; SCANLAB's data sheet gives the hurrySCAN 25 0.26 and 0.40 rad. PR 556's bench steps measure the scale before any powered beam. | New |
| C-22 | The laser fault mask includes status bit 6, "reserved" in IPG's April 2015 guide. If the 2015 unit sets it, every poll raises `LASER_FAULT`. Read `STA` on arrival. | New |
| C-24 | With the heaters' RS-485 link dead, the safe stop leaves the heat enable on. `heaters(False)` writes to the two SOLO controllers first and raises there, so `HEAT_EN` is never dropped. The heat goes off only when the program has exited and the I/O node's own watchdog runs out, 5.2 s later (measured on its class). Simulated (`heater_link_lost_mid`) and run on the real server and client classes (`harness/pinode_check.py`). Fix: drop `HEAT_EN` first, each zone in its own try (`control/ftctl/supervisor.py:445-450`, 6b4855a). | New |
| C-25 | The MCC 134's over-range and common-mode readings (-8888 and -7777 in MCC's `mcc134.h`) pass as temperatures. `pinode.py:141` turns only -9999 into "no reading" (found by the data-sheet helper, `datasheets/CLAIMS.md` §7.2, and by my run of the real class), so a channel with a common-mode error reads as very cold: the window, beam-tube and box-air limits cannot trip and `TC_OPEN` is not raised. MCC says the error "occurs when thermocouples attached to the board are at different voltages". Fix: treat anything at or under -7000 as no reading, and buy insulated-junction thermocouples (they are not on a list yet, C-01). The 4-20 mA inputs have the same gap at the top: a current over 20.5 mA is capped and scaled, so the OX-6's trouble signal of 24 mA reads as 25.8 % oxygen (`datasheets/CLAIMS.md` §8.1; `harness/pinode_check.py`). At the vent that passes for air: with the transmitter in trouble the program showed "safe to open" one second into the vent, with the box at 0.18 % O₂ (`harness/pct_trouble.py`). Fix: no reading above about 21 mA. | New |
| C-30 | The I/O node's watchdog drops the heat enable after 5 s without a request, and nothing puts it back: the supervisor logs `K1_ON` and never compares it with what it commanded. Simulated with the watchdog added to the rig: an 8 s pause in heat-up runs on to the 45-minute heat-up timeout (`HEAT_TIMEOUT`, about 1,290 L of argon used); with PR 510's hold on, a 30 s pause mid-build holds and then cannot resume (the same timeout), where the same case without the watchdog resumed. Fix: when `HEAT_EN` is commanded and `K1_ON` reads off, set it again and log it, or fault at once with that text. | New |
| C-31 | The bring-up kit's text is rev A's. A good round 6 board reads 0 Ω where step B expects "about 1 kΩ or more" (U20 pins 5 and 6 are both `GND_L` now), and the list then says to set the board aside. Three more lines name removed or changed parts. The corrections are four lines in `study-rev-a1/ROUNDS.md:232` on another branch (`bring-up/kit-vs-round6.md` S1, with twelve smaller items; checked by me on both files). Fix them in the kit before the boards arrive. | Known, open (PR 653's own notes); the kit on PR 649 is unchanged |
| C-32 | When a device's link is lost mid-build the stop is clean but the message is not: a lost laser, stage or heater link ends as `INTERNAL_ERROR: unexpected: OSError(...)`. With the laser's link lost the stop cannot send EMOFF, so the laser stays with emission enabled behind a blocked gate, and nothing says so (`laser_link_lost_mid`). | New |
| C-33 | Smaller commissioning items from `commissioning/lists-and-commands.md` (K-06 to K-11): two functions the commissioning README names do not exist; five alignment steps have no list maker; fitting JP2 lengthens only the T3 bed's gate; the commissioning routines bypass `scanctl`, so they get no end-of-list check and no RESET prompt. | New, except the missing list makers (PR 505's own gap list) |
| C-34 | The stage driver asks Zaber's web service about each device at every start: `detect_devices()` identifies devices from the online device database by default, and the driver then matches on the model name. Neither branch sets a local database file or switches on the library's store, so a control Pi with no internet cannot open its stage. Also, PR 556 alone looks for an X-VSR20A and an X-LSM150B; only PR 510 knows the stage that was bought (`DEVICES_NOW`, X-LSM150A). Read in `control/ftctl/hw/zaber.py:19,75-90` (6b4855a) and in zaber-motion 10.5.0's own documentation strings; every call the driver makes exists there with the same argument names. The retry adds: fix it with a local database file, not by turning identification off. PR 510 caps the used recoater's run current at 60 % of the factory default it reads from the database, and with no default it takes 60 % of what the stage holds now. That setting survives a power cycle, so the current would drop again at every start (`control/ftctl/hw/zaber.py:73-84`, `supervisor.py:699-703`, bda5bdc). | New |
| C-36 | The screw piston's bench settings and smaller sketch items (`piston/piston-firmware-vs-driver.md` L1 to L10, S2). As written, `ALM_ACTIVE_LOW 1` latches an alarm as soon as the driver is enabled, if the unit's alarm output is as the maker's 2019 data sheet describes (low impedance when healthy). The driver ships at 1600 pulses a turn and the config assumes 4000, so every move would be 2.5 times too long until the DIP switches are set. The piston and the scan controller both default to `/dev/ttyACM0`, and the piston's driver asks for no identity. One bad frame from the scale at the moment of a status request ends the build (`STAGE_FAULT` is not a fault that holds). The count stays "homed" after the motor has been freed. The home switch is normally open, so a broken wire lets the home run into the bottom stop. The driver is fed at 48 V, the maximum in its data sheet. | New. The sketch's header lists the ALM and switch levels as bench checks; it has not been run on hardware |
| C-39 | The scan driver's retries cannot save a list. It waits 0.25 s for a reply before it sends again and holds the link's lock while it waits, so the 20 Hz status thread waits behind it; the board's host watchdog is 250 ms. One lost or late reply while a list runs therefore ends the layer with `HOST_TIMEOUT` (calculated from `hw/xy2.py:938`, `:990-1002` and `xy2_core.c:868`, 6b4855a; not run, because the rig's driver waits on the wall clock). USB itself resends damaged packets, so this needs a stalled program or a dropped reply to happen. A reply wait of about 60 ms would let two retries fit. | New, suspected |

Later, added by the retry on Dec 29:

| # | Finding | Label |
|---|---|---|
| C-40 | Requests on any connection hold off the I/O node's 5 s heater watchdog. The node keeps one `last_request` time, and `_Handler.handle` calls `node.touch()` for every request on every connection (`control/ftctl/hw/pinode.py:118-127`, `:159`, 6b4855a). So a second client that polls the node, such as a status page or a second `ftctl` session left open, keeps `HEAT_EN` on after the supervisor has died. The first run's own check measured it and noted it without reporting it: `HEAT_EN` was still high 6.5 s after the supervisor's connection went quiet, while a second connection sent a request every 0.5 s (`harness/out/pinode.json`). I reran that check (the same 15 results) and read the code. Fix: let the watchdog follow the connection that last switched `HEAT_EN` on, or count only `set` requests. The node listens on 127.0.0.1 by default (`:277`), which is right: its commands have no authentication, so it should stay there, or on a direct link | New |

## Controls checks for the units that arrived Dec 28

The laser, the scan head, the trace analyzer and the used Zaber stage were due Dec 28. These are bench steps from
the findings above, gathered so that they can be done while each unit is inside its return window. None of them
needs `ftctl` to drive anything.

| Unit | Check, before it is joined to anything else | Finding |
|---|---|---|
| Laser (YLR-400-SM-EOS, 2015) | Find its RS-232 baud and port: the io-list itself says "EOS baud and port to check" (`control/io-list.csv` L-07). Read `STA` with no emission and look at bit 6, which IPG's 2015 guide calls reserved and `ftctl` treats as a fault. Measure the modulation input's level and load before J3 is ever plugged in. Note which pins carry Error/Ready, PS Active and emission | C-22, C-27, C-16c |
| Scan head (hurrySCAN 25, 2003) | Do not plug it in until both ±15 V rails have been set with the head unplugged and scoped at its plug (the HDR's trimmer reaches 18 V; the head's limit is 16.5 V). Measure the field scale before any powered beam. Switch on in SCANLAB's order: the controller, then the head's supplies, then the laser; off in reverse (hurrySCAN 10 manual §5.5, p. 28). PR 556's README and protocol do not give it yet (`datasheets/CLAIMS.md` §4.3) | C-19, C-21 |
| Trace analyzer (Series 3000, used) | Read the range code, a letter in the model number on its label (manual §1.2), and set a fixed range on the front panel (§5.2.6.1); set `ftctl`'s scale to it. Remove any jumper across terminals 12 and 13: the manual says to short the 4-20 mA output when it is not used, so a used unit may arrive with it shorted, which `ftctl` reads as a lost signal (manual §2.2.4, p. 9). Set the alarm relays' fail-safe switches, which are off from the factory. Keep the cell out of room air | C-20 |
| Used Zaber X-LSM150A | Connect it through the X-USBDC and read its firmware version. `ftctl`'s driver speaks Zaber's ASCII protocol at 115,200 baud, so if it does not answer, its last owner may have left it in Binary or at another baud; Zaber Launcher can switch it back (suspected; not seen on the unit). Run `detect_devices()` once with the Pi offline, or set a local device database | C-34 |

## Found fine

Simulated on the rig unless it says otherwise.

- **A build of layers the controller accepts runs from power-up to shutdown**, on PR 556 and on PR 510 joined with
  it: purge, heat, home, SAFETY RESET, LASER START, the board's RESET, the layers, cool-down, vent. All the gate
  time asked for came out, and the longest single gate was 50.24 ms against the board's shortest limit of 75.3 ms.
- **A build over the coupon program's whole height runs to the end** when only the accepted layers are asked for:
  202 layers from layer 0 to layer 499, 15 mm of piston travel, 611 s of gate asked for and all of it passed, no
  recoater move over a proud part (`harness/out/full-accepted-pr556.json`). The same build on FT-1 as bought also
  runs to the end: its layers take 15.5 s where the Zaber pair's take 9.5 s, so the 202 layers need 52 minutes in
  place of 32 and 2,094 L of argon in place of 1,541 L (`harness/out/full-accepted-joined-now.json`).
- **A new board with no limits block is refused in the first second**, with a message that names the bench step.
- **The board blocked the gate every time one of its own inputs or the program failed.** Time from the cause to the
  gate output going low for the last time, at the board's fast, nominal and slow timer corners:

  | Cause | Fast | Nominal | Slow | Path |
  |---|---|---|---|---|
  | Lid opened or E-stop (IN3 falls) | 0.5 ms | 0.5 ms | 0.5 ms | firmware's 1 ms poll |
  | Analyzer relay opens (IN1) | 0.5 ms | 0.5 ms | 0.5 ms | the latch, in hardware |
  | Board's frame generator stops | 0.5 ms | 0.5 ms | 0.5 ms | SYNC one-shot |
  | Board's other core stops | 2.8 ms | 3.2 ms | 5.6 ms | heartbeat one-shot; the chip restarts at 100 ms |
  | Scan board's USB pulled, or the program killed | 219 ms | 219 ms | 219 ms | firmware's 250 ms host watchdog |
  | Beat Pico's USB pulled | 150 ms | 238 ms | 322 ms | permit P2's window |
  | Supervisor's loop hung | 2.32 s | 2.41 s | 2.49 s | beat withheld after 2 s |

  These are the board's times only, and none of them is the safety function: the interlock chain to the laser does
  not pass through the board. With the board's IN3 shorted closed and the lid opened, the gate ran on for 272 ms
  until the supervisor's own input stopped the list; the laser's interlock loops had already opened.
- **Known, fixed on PR 556, and confirmed here:** a dead or unpowered scan head is refused and stops a build in
  1.5 ms (system review S2); a laser left out of modulation mode or on its stored set point is refused before
  emission and within 0.3 s while armed (S3; three cases, though the refusal comes after the purge, C-10); a build started after a faulted one runs (S5); a layer
  the controller cut short is not counted as done (S11); the refusal of a bad scan program comes before the purge
  (S12's first half).
- **PR 510 joined with PR 556 holds and resumes.** A kill in a layer, a kill between layers, the Pi losing power,
  the lid opened, the relay chattering, the beat lost and the loop hung each ended with the remaining layers done,
  the interrupted layer redone at its own height, and no recoater move over a proud part. Of the 56 fault cases, 55 end
  the same way on the join as on PR 556 alone. The one that differs is a loss of cooling-water flow: PR 510's
  default set has a chilled-water loop whose relay K6 sits in the safety chain, so the interlock stops it in 0.5 ms,
  where PR 556 stops it in software in 0.27 s.
- **FT-1 as bought behaves the same.** On the join set up with the screw piston and the used recoater stage, 55 of
  the 56 fault cases end with the same result and fault as on PR 556 alone, with the same gate times, and the 13
  restart and hold cases end as on the default join. The one that differs is the argon valve stuck shut: the
  slower layers give the oxygen time to reach its limit, and the build stops at layer 60 with `O2_TIMEOUT` where the
  faster build ran its 80 layers to the end (C-13). The time-based cases stop after fewer layers for the same reason.
- **The analyzer losing power, the scan head losing its supplies, the board losing its laser-side supply, the
  percent sensor frozen, and the analyzer's relay welded closed with a leak were all caught.**
- **The Pi's own interlock inputs stop a build within 0.27 s:** cooling-water flow lost, the room O₂ monitor's
  alarm (the argon is shut as well), the laser's supply dropping, and the laser's back-reflection bit. That 0.27 s
  is the supervisor's polling time while a list runs; none of these is the safety function.
- **PR 510 writes its build state through a temporary file, an fsync and a rename** (`ftctl/runlock.py:85-97`,
  read), and every restart case here resumed from it.
- **The Pi I/O node's own classes do what the supervisor assumes** (`harness/pinode_check.py`, run on mock pins):
  every input, temperature and analog name is served; each output switches its own pin; a 24 V input reads true;
  the 4-20 mA scaling is right and an open loop reads "no reading"; a SOLO sensor-error code reads "no reading";
  after 5.2 s without a request the node drops HEAT_EN, VIBRATOR, LEDS and BLOWER and leaves the gas valves; a node
  that stops answering costs one request 2.0 s and then raises a link fault, not an old value. The exceptions are
  C-14, C-24, C-25 and C-30.
- **A lost link to the laser, the recoater stage, the I/O node or the heaters mid-build ends in a stop** with the
  gate blocked within 272 ms, on PR 556 and on the join (four cases; the gaps are C-24 and C-32).
- **Loading a layer does not starve the host beat.** The driver's own work for the largest committed list (T3,
  15,750 of 16,384 records, 190 packets) took 0.15 s on this runner against the beat's 2 s allowance. The Pi and
  the real USB link were not timed.
- **The bring-up kit and round 6 agree on every pin** (`bring-up/kit-vs-round6-tables.md`): all Pico nets,
  connectors, jumpers, the 24 test points and the kit's timer pass numbers. No kit step has a laser or a head
  connected.
- **The other commissioning lists are accepted and stay out of the keep-out** (`commissioning/lists-results.md`):
  the focus ladder, PR 508's two burned grids and its pads, PR 510's 100 W and 200 W rasters. The driver's rules
  and the firmware's C check agree in all 512 cases.
- **One Ctrl-C is a clean stop** at four moments (heat-up, in a list, in a recoat, cool-down), on PR 556 and on
  the as-bought join: the gate closes within 0.5 ms in a list, emission and both heater zones go off, and the argon
  is left on (`harness/out/operator-stop-*.json`). The exception is a second press (C-08).
- **The XY2-100 frame the firmware sends matches SCANLAB's description** (read in `xy2_core.c:337-355` and
  `xy2_100.pio`, 6b4855a, against the hurrySCAN 10 manual p. 7, "Every 10 µs, three 20-bit words (3 control bits,
  16 data bits, 1 parity bit)"): 15 PIO cycles a bit at 30 MHz is 2 MHz; the word is 0, 0, 1, 16 data bits and a
  parity bit; SYNC is low in the last bit; data change on the clock's rising edge. Whether the parity covers the
  control bits is a setting (`parity_data_only`). The default status mask asks for PowerOK and TempOK and not for
  the position bits, so a jump does not fault; SCANLAB asks for the laser off when PowerOK falls (p. 9).
- **The control software runs on the Python a Pi ships with.** This runner has Python 3.14; Raspberry Pi OS has 3.11
  (Bookworm) or 3.13 (Trixie). Every Python file of `ftctl`, its tests, the XY2-100 tools and the bring-up kit on
  PR 556, PR 510, PR 562 and PR 508 compiles under both. The repo's own tests pass under both: PR 556's 615 (1
  skipped) and PR 510's 301. That shows only that nothing in the code needs a newer Python; it is the repo's
  tests agreeing with the repo. The audit's I/O node check gives the same 15 results under both. The install
  steps on a Pi are a gap (C-18).
- **No timer or counter fails when it wraps** (read). The firmware's millisecond clock (49.7 days) and its frame
  counters (11.9 hours at 100,000 frames a second) are compared by unsigned subtraction (`xy2_core.c:868`,
  `pico/main.c:80`, `:223-235`), the driver masks the counters' differences (`scanctl.py:248-250`), and the
  piston's sketch compares `micros()` and `millis()` the same way (`steppiston.ino:253`, `:260`). A board left on
  overnight before a build is safe from this.
- **Every timeout uses the monotonic clock** (read: `clock.py`, `hw/xy2.py`, `hw/pinode.py`, `hw/stepdir.py`,
  `hw/ylr_ac.py`), so a clock step when the Pi first reaches a time server cannot trip one.
- **The screw piston's sketch and its host driver agree** (`piston/`, a helper's run of the sketch itself, built
  for the host, against PR 510's own driver over a pseudo-terminal): every command and reply; 1 µm a pulse, and
  500 layers of 30 pulses with the count, the screw and the target equal at every layer; pulses 10 µs high and at
  least 10 µs low against the driver's 2.5 µs; a killed host never leaves the screw running (a move stops 2.0 s
  after the last line); no pulses at power-up, and no move before a home. The exceptions are C-35 and C-36.
- **From the makers' documents** (`datasheets/claims.csv`, 63 of 98 claims agree): the safety relay's timing and
  terminals, IPG's interlock, gate, analog and serial figures in its general guide, SCANLAB's status bits and
  pin-outs, the Zaber stage's figures, the HATs' ranges, the OX-6's scaling, the SOLO's registers.
- **From the parts check** (`parts-ports/`): every Pi input fails to the "not OK" side; the board's plugs for J1,
  J3 and J4 and the XY2-100 cable match round 6; the Pi's 5 V supply is ample.

## Earlier conclusions I think are wrong or incomplete

1. **The ablation study (PR 564, `ablation/README.md`, "What can go") keeps the exhaust percent O₂ transmitter off
   the plan "because no supervisor decision would use" it.** On PR 556 and PR 510 the supervisor uses it to decide
   when the trace cell may sample, when the vent is done, and whether to run at all (C-01). The system review said
   the same on Dec 25. It is right only for PR 562's `--no-pct` mode, which is not joined with the scan controller.
2. **The same study says of the recoater stage's thermocouple that `ftctl` "logs it but never acts on it".** It
   faults with `TC_OPEN` at its first reading if that channel is open, on every branch, and no list has a part for
   it (run on PR 562, PR 510 and PR 556).
3. **The Dec 19 shop review moved the dump's flow switch "to a spare input of C3's 16-input board that ftctl's S2
   mode requires"** (now `shop/out/jan4.csv:210`). No code reads that board, PR 506 calls the board "the error",
   and `ftctl` has no input for the switch (C-16d).
4. **The system review's fix for a failed oxygen cell (its row W3) is the analyzer's instrument-status relay in
   series with the alarm relay.** The maker's manual says that relay acts when a calibration needs more gain than a
   factory limit. It describes no alarm for a cell that dies in service, and says a sensor with no oxygen reads
   zero. The series contact is worth wiring, but it does not cover C-06.
5. **`pinode.py`'s header says the HATs use GPIO 8-11, 12, 13 and 26 "(MCC electrical specs)".** The MCC 128's
   specification adds GPIO 16 and 20 (C-14).

The Laser Safety Officer's sheet is a known open item, not a new one (system review S7, D1; the assumptions audit's
EHS-10). For the record from this side: `day0/lso-numbers.md:23-25` gives 1 ms, 20 ms and 100 ms. The short
figures can only describe the gate path through the board, which is not rated. The rated path is the safety relay
plus the laser's own interlock response, up to 515 ms (PR 500 `install/safety-pl.md:280`): at 400 W that is 206 J
on a stationary spot, not 8 J.

## What could not be checked

- Anything on hardware: the board, the Pi and its HATs, real USB, the analyzer, the laser and the scan head. In
  particular the effect of C-14, the analyzer's stored settings and range code, the laser's modulation input, and
  the 2003 head's status frame.
- No maker's document was found for the YLR-400-SM-EOS or the 2003 hurrySCAN 25. What is said about them comes
  from IPG's general guides and the hurrySCAN 10's manual.
- The plant in every run is `ftctl`'s own simulator. A wrong leak rate, heat flow or stage model there is wrong
  here too.
- How long the real calls take on the Pi (C-09), and how well the piston's home switch repeats, which decides the
  thickness of a layer redone after a resume.
- The commissioning routines end to end: no command calls them (C-04), so none was run. The retry read what an
  exception inside one leaves on (`recheck/README.md`): the two that fire the laser leave the stop to their caller,
  and the heater test cleans up after itself. No commissioning list was run on the timed board model, only through
  the two checks.
- The screw piston on hardware. Its sketch was built for the host, not with Teensyduino, and the driver's V4.1
  manual could not be fetched (the maker's 2019 data sheet for the same driver was read). Confirm the alarm
  output's default and the DIP table on the unit.
- What a real OX-6 does near 0 % oxygen and in dry gas (C-37), and when the head's status bits change against
  the clock: the firmware samples them 100 ns after each rising edge, and no page read gives the head's timing.
- What the 2003 head does with one of its two rails up and the other not yet: the two HDR supplies each start in
  their own time, and the manual does not say (the system review, `study-rev-a1/review/system/1-interfaces.md:140-142`,
  43c39a4). The order itself is settled. SCANLAB's manual for the same family says to turn on the controller, then
  the scan head's supply, then the laser, and to turn them off "exactly in reverse order" (hurrySCAN 10, Rev. 2.6 e,
  §5.5, p. 28; the data-sheet helper had it in `datasheets/CLAIMS.md` §4.3, and the retry read the page). So a
  board that sends frames before the head's supplies are on follows SCANLAB's order. The first run's line here,
  that the manual gives no switch-on order, was wrong.
- MicroPython's flash layout against the firmware's limits sector (`bring-up/kit-vs-round6.md` L9, suspected).
- PR 506's 22 or 23 rows against base-list equivalents, row by row (the retry's helper found the swaps listed in
  C-16, and did not finish the comparison).

## For the other audits

- **Power and safety:** C-38's hardware side: neither the lid nor the E-stop removes the stages' 48 V, so stopping
  the stages rests on software, which is not a safety function. Decide whether the E-stop should drop that supply
  (the as-bought piston pushes about 700 N). Also: the safety relay and the room O₂ monitor ask for a Class 2 supply and a protective device
  and sit unfused on the 10 A rail (`datasheets/CLAIMS.md` §2.1, §8.2). The head supply's 0 V is not bonded to PE
  in PR 506's wiring (§4.3). The stop times above. The laser cannot be fired before its eyewear, cooling and cord
  arrive; check that against its return window.
- **Gas:** C-08, C-12, C-13. The Pi I/O node leaves the argon as it is when the program dies, by design, so a dead
  program vents argon until someone shuts the cylinder. The system review's row A10 is still open: the shop
  review has the analyzer read on room air the day it lands, and the control plan says its cell should not sit
  in air.
- **Wiring:** C-16; no wire row exists for either stage, and the stages' supply sits outside the cabinet (C-38); PR 506's budget rows A40 and A41 name different parts from the base's A40 and A41; PR 506 still
  draws the RTC4's stop line and a PC link; the parts check also reports MCC 128 channel 6 claimed by both PR 517
  and PR 562 (`parts-ports/FINDINGS.md` F16, not re-checked by me).
- **Ordering and schedule:** C-23, and that `shop/out/jan4.csv` was last built on Dec 19 (a308c8c4).
- **Mechanical and fabrication:** the new Wiegmann box's door needs the lid switch's bracket and key (SF1, the
  D4NS-2CF on a D4DS-K1) placed again; the control software itself is unaffected by the box change (`recheck/`).
  The files name three stage sets. The bought list has the used X-LSM150A and no
  piston; the Jan 4 list buys the screw piston's parts and still buys MK-15a, MK-15b and screws named for the
  X-VSR20A; `ftctl`'s default on PR 510 is still the Zaber pair (`piston/piston-firmware-vs-driver.md` L9).
- **Optics:** C-21. This audit did not check the head's mirror coating against the laser's wavelength.

## Files

| Path | What it is |
|---|---|
| `FINDINGS-cold.md` | the findings as first written, before the earlier reviews were opened |
| `harness/` | the rig, its scripts and results; `harness/README.md` says how to rerun |
| `parts-ports/` | every signal against the parts lists and the Pi 5's ports (a helper's work) |
| `datasheets/` | 98 claims against the makers' documents (a helper's work) |
| `bring-up/` | PR 649's bring-up kit against round 6 (a helper's work) |
| `commissioning/` | the commissioning lists through the firmware's check, and the procedures' commands (a helper's work) |
| `piston/` | the piston's stepper firmware against its host driver (a helper's work) |
| `recheck/` | the retry's re-check of the must-fix and should-fix rows, C-38's second check (`c38_cli.py`), C-41's simulation (`stuck_blade.py`, `layer_time.py`) and their results |
