# The breakaway seat's statics (model)

Written by [`../fe/seat_statics.py`](../fe/seat_statics.py). The T3 arm on the seat as drawn: three Ø6 balls on a 11 mm radius, each on two Ø4 pins 5 mm apart (contact normals 30° from vertical), two pot magnets at x ±16.5, y 108. The blade line's middle is 91.5 mm in front of the seat's center. Loads at the blade, in N. **Onset** is frictionless: the first contact unloads (a lower bound). **Friction** is the most that contact forces inside friction cones of mu 0.10 or 0.15 can hold (an upper bound).

| magnets' pull (N) | preload per contact at rest (N) | along x, middle: onset / mu 0.10 / mu 0.15 | along x, worst end: onset / mu 0.15 | down at the blade: onset / mu 0.15 | up at the blade: onset |
|---:|---|---|---|---|---|
| 30 | 2.4-8.9 | 1.2 / 2.3 / 2.5 | 0.8 / 2.0 | 0.8 / 1.0 | 5.0 |
| 46 (drawn gap, estimate) | 9.8-10.0 | 2.5 / 3.6 / 4.2 | 2.1 / 3.3 | 3.3 / 3.6 | 5.4 |
| 80 | 11.5-26.1 | 3.0 / 4.6 / 5.1 | 2.5 / 4.0 | 8.7 / 9.2 | 6.4 |
| 108 (K&J's rating, at contact) | 13.0-39.3 | 3.4 / 5.2 / 5.8 | 2.8 / 4.6 | 13.1 / 13.8 | 7.3 |

**While spreading** (46 N of pull; the arm's inertia at 1 m/s² at its center of mass, both ways): the x force the blade can still take before the first contact unloads, against the powder's 0.4 N of drag (DEM):

- 1.9 N, so 5 times the drag, frictionless. The hopper's vibration motor is the other load: T1b's vibration check measures it.

## What it means

- **The arm lets go along x at about 2.5-4.2 N at the blade**, not the 8-10 N first estimated: 2.5 N at the onset and at most 4.2 N with friction (mu 0.15), at 46 N of pull. The twist about z sets it, so more pull barely helps: 3.4-5.8 N even at the magnets' full rating.
- **The crash limit (20 N) holds, with the return at 40 mm/s** (a hard hit peaks at 8-15 N, `out/requirements.md` §3, model). The risk runs the other way: the seat must hold while spreading, with 1.9 N of margin against 0.4 N of drag, and against the vibration motor.
- **Tipping forward** takes 3.3 N pulled down at the blade (onset), and lifting it 5.4 N pushed up. The powder pushes up 0.2-0.8 N along the cord (bed-recoater FE note).
- **A larger seat** (14 mm radius, the foot grown to keep the balls on it) gives 3.4-5.3 N at 46 N of pull and 5.3-8.9 N at 108 N. The magnets' position matters less: moving them forward unloads the back ball.
- T1b measures the release along x, the tip, the hold under vibration and the re-seat, and sets the shims.

## The hopper's vibration motor (model)

The QFF-130 on the T3 arm's top face turns 27.5 g·mm of unbalance (7.2 g at 3.82 mm: the base's `analysis/powder/deposit/motor_mujoco.py`, from LJ Device's datasheet) about an axis along y, 48 mm in front of the seat's center and 73 mm above its balls. Its force turns in the x-z plane: 19.3 N at 8,000 rpm (rated load), 27.9 N at 9,625 rpm (the base's MuJoCo model, full hopper) and 36.5 N at 11,000 rpm (no load), 133-183 Hz.

**Statics: the force the seat holds at the motor, in the worst direction the force turns through** (N):

| magnets' pull (N) | onset | mu 0.15 | the motor's force over the mu 0.15 hold | motor turned 90° (force in y-z): onset / mu 0.15 |
|---:|---:|---:|---|---|
| 46 (drawn) | 2.4 | 3.6 | 5-10 times | 3.4 / 3.7 |
| 108 (K&J's rating) | 3.2 | 5.7 | 3-6 times | 6.1 / 7.8 |
| 300 (beyond two MM-C-16s) | 5.6 | 11.2 | 2-3 times | 10.9 / 13.8 |

**Dynamics:** the arm and hopper as one rigid body (0.46 kg, center of mass at y 34, z 52) on the six contacts' Hertz stiffness (11 N/µm each at the drawn preload, `out/arm_fe_t3.json`). Lowest modes, contacts sliding: 130, 149, 377 Hz; contacts stuck: 168, 231, 452 Hz. Each contact's force swing over its 10 N preload at 8,000, 9,625, 11,000 rpm: 69, 29, 18 (sliding) and 7, 33, 25 (stuck), with 0.03 damping. A linear model stops applying once a contact opens; it shows only that nothing between the motor and the seat isolates it.

**The pins:** each contact carries 9.8-10.0 N at the drawn pull, a peak Hertz pressure of 1.9 GPa (2.9 GPa at 108 N). Contact yield starts near 1.6 times the softer part's yield strength (Johnson, *Contact Mechanics*, 1985, ch. 6):
- 416, Rockwell C36 (first drawn): yield about 0.9-1.0 GPa (estimate), so first yield at 1.4-1.6 GPa.
- 52100, Rockwell C52 min: yield about 1.7-2.0 GPa (estimate), so first yield at 2.7-3.2 GPa.

## What the vibration means

- **The seat will open during every dose** (model). Statically it holds 2.4-3.6 N at the motor and the motor turns 19-36 N. The rigid body's lowest modes, 130 Hz and up, sit in the motor's 133-183 Hz, so the arm passes the force on, and near resonance raises it. The arm's own bending, about 3 times the seat's compliance at the blade (`out/arm_fe.md`), lowers the real modes, perhaps to 60-100 Hz (estimate). With one mode there, about 4-25 N still reaches the seat. To cut it below the onset the arm and hopper would need every mode under about 44 Hz: an arm 10-30 times softer than the blade's height needs.
- **More pull or a bigger seat doesn't fix it.** 300 N, nearly three times the two magnets' rating, holds 5.6-11.2 N. The 14 mm seat holds 3.1-4.7 N at 46 N of pull and 4.9-8.2 N at 108 N. Turning the motor 90° helps less than a factor of 2. The twist about z through the seat's small radius sets it, as for the crash release.
- **It matters only through the re-seat.** The vibrator runs at the left park and is braked before the cord reaches the plate (config.py), so the seat has the move out to settle. Each stroke then carries the re-seat's scatter, and every dose hammers the contacts. T1b's dosing run (T1 at point C with a dose before each stroke) and its early bench check measure the first; the bench check repeated after 3,000 doses measures the second (T2 can't: with AlSi10Mg in air the brushed vibrator stays off).
- **The 416 pins are at their limit before any chatter:** 1.9 GPa against first yield at about 1.4-1.6 GPa, so the balls dent them, and the dents grow under chatter. Hardened 52100 pins (same size) stay elastic up to about 3 times the drawn preload.
- **If T1b's dosing run fails:** run the vibrator slower (its force falls with the speed squared, if the hopper still doses), or bolt the arm to the carriage and give up the breakaway. A hard hit then peaks at 39-71 N at 40 mm/s on the T3 and Ø40 arms, against the X-LSM150A's 28-101 N at 26 mm/s (`out/requirements.md` §3, upper bounds), and the motor pushes on, up to about 200 N at stall, until the CL42T's position-error alarm trips: that limit would have to be set tight and tested.
