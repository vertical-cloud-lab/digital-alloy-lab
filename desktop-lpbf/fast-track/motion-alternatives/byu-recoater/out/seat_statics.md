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
- **The crash limit (20 N) holds with room to spare.** The risk runs the other way: the seat must hold while spreading, with 1.9 N of margin against 0.4 N of drag, and against the vibration motor.
- **Tipping forward** takes 3.3 N pulled down at the blade (onset), and lifting it 5.4 N pushed up. The powder pushes up 0.2-0.8 N along the cord (bed-recoater FE note).
- **A larger seat** (14 mm radius, the foot grown to keep the balls on it) gives 3.4-5.3 N at 46 N of pull and 5.3-8.9 N at 108 N. The magnets' position matters less: moving them forward unloads the back ball.
- T1b measures the release along x, the tip, the hold under vibration and the re-seat, and sets the shims.
