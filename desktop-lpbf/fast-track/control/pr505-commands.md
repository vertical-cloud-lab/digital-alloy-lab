# A command for each of PR 505's steps

Audit 7 (`claude/audit-ft1-dec26-controls`, `audit-dec26/controls/commissioning/commands-results.json`) found 16
steps in PR 505's procedures that ask `ftctl` for a command it didn't have. The joined control program (PR 683,
`ftctl/machine.py`) has one for each. Every command takes `--ports` (where the devices are: `ports.example.toml`) and
the machine's flags. FT-1 as bought is `--now`. The two open decisions are `--no-pct` (decision 5, the percent O₂
sensor) and `--no-di` (decision 22, the RS-485 input module); `--now` already leaves the module out.
`tests/test_machine.py` checks that every command line in this table parses.

Start each session with `python -m ftctl run --ports ports.toml --now --no-pct --dry-run`. It opens every device
read-only, checks it as the start would, names the first one that doesn't answer, and switches nothing on.

| PR 505 step | What it asks for | Command | Notes |
|---|---|---|---|
| `06a:89` (daily) | the interlock chain's proof test | `python -m ftctl commission chain-proof --ports ports.toml --now` | asks at the console for each device to be opened and closed alone. The E-stop drops K8, so the stages must be homed again afterwards (`jog --home`) |
| `06b:90` (after service) | the proof test after service | `python -m ftctl commission chain-proof --ports ports.toml --now` | as above |
| `06a:121` | start a build on the machine | `python -m ftctl run --ports ports.toml --now --no-pct --program part.npz` | the start asks at the machine for STAGES ON (K8), SAFETY RESET and LASER START |
| `06a:200` | the cool-down and vent after a safe stop (the procedure did it by hand) | `python -m ftctl vent --ports ports.toml --now --no-pct` | refused with the lid open: the box is in air already |
| `06a:291` | resume a build from its state file after a power cut | `python -m ftctl run --ports ports.toml --now --no-pct --resume --name build` | PR 510's resume. A held build that is still running is asked to resume instead |
| `06d:149` (A4) | the guide-beam squares and the calibration grid | `python -m ftctl lists square --ports ports.toml --now --show`, `python -m ftctl lists grid --ports ports.toml --now --show` | GOTO to each corner or node with the guide beam on. The laser's emission is off and the controller is not armed. Without `--show`, the figure is only checked as a list |
| `06d:193` (A7-A16) | run a commissioning routine from `ftctl` | `python -m ftctl commission focus-ladder --ports ports.toml --now` | also `hot-piston`, `laser-power`, `dose-calibration`, `dose-spread`, `interlocks`, `room-o2-bump`, `leak`, `thermocouples` |
| `06d:211` | guide laser on and off (the procedure used a serial terminal) | `python -m ftctl guide on\|off --ports ports.toml --now` | sends EMOFF first; the guide stays as set |
| `06e:89` | stop a build before its first layer | `python -m ftctl stop --name build` | before the first layer it stops at once. After that it stops after the layer under way, or at once with `--abort` |
| `06f:123` (lockout) | lower the piston, park the recoater | `python -m ftctl jog piston --ports ports.toml --now --to bottom`, `python -m ftctl jog recoater --ports ports.toml --now --to left` | the lid closed (C-38) |
| `07a:124` | move the hopper to its fill position | `python -m ftctl jog recoater --ports ports.toml --now --to left --lid-open` | the left park (x = −31.1 mm on the Ø40). `--lid-open`: see below |
| `07c:76` | a manual dosing stroke | `python -m ftctl jog recoater --ports ports.toml --now --dose --lid-open` | the build's own stroke (`Supervisor.spread`): the vibrator pulsed and braked at the left park |
| `07d:56` | raise the piston | `python -m ftctl jog piston --ports ports.toml --now --to top --lid-open` | |
| `07d:85` | bring the disc level with the well top | `python -m ftctl jog piston --ports ports.toml --now --to level --lid-open`, `python -m ftctl jog piston --ports ports.toml --now --by -0.05 --lid-open` | `level` is `Motion.piston_build_start_mm` (15.5 mm, an estimate set at commissioning) |
| `07e:83` | raise the piston to the top of its travel | `python -m ftctl jog piston --ports ports.toml --now --to top --lid-open` | |
| `08a:145` | open the argon valves by hand to bleed the line | `python -m ftctl valve ARGON VENT --ports ports.toml --now --for 60` | shut after the time (600 s at most), on Ctrl-C, or on any fault. The room O₂ is watched all the while |

## `--lid-open`: a question for Sterling

PR 505's 07a, 07c, 07d and 07e move the stages with the lid open and hands out of the box. C-38 (the Dec 26
controls audit) says the program stops the stages whenever the lid is open. `jog` follows C-38 unless it is given
`--lid-open`. With that flag, the lid alone doesn't stop the move, but only if all of these hold:
- the supervisor is IDLE;
- nothing is armed or heating;
- the laser's EMISSION output is low;
- the plate and the block are under 60 °C;
- a person answers yes to "hands out of the box?" at the console.

The speed is then capped at 2 mm/s (an estimate). The E-stop still drops K8, and the jog stops if it is pressed.
This is an exception to C-38, written so the procedures can be followed as they are. Keep it, or delete the flag and
change the four procedures to close the lid for each move.

Not done here: the commissioning functions PR 508 adds (`thermostat_proof_test`, `power_ladder`, `burned_grid_layer`,
`heater_cutout_test`, `pad_layer`) are on PR 508's branch, not this one. `commission` can run them once PR 508 joins.
