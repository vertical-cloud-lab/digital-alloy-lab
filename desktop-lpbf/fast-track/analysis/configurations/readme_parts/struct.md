## 4. Structure: gantry and head mount

Scripts: `struct_cfg.py`, `struct_report.py`. Data and the full write-up: [`struct/README.md`](struct/README.md).
Status: `simulated` (CalculiX), with each laser's fiber pull and added mass as `estimate`.

**What was computed.** The gantry frame with the scan head and lens (7.14 kg) on its mount, in CalculiX: the first
three natural frequencies, the lens's drop and the spot's shift at the bed under gravity, and the spot's shift for a
pull on the fiber. The cases cover the head mount machined and flat-stacked, with and without PR 364's gusset fix,
the range of bolted-joint stiffness, a stiffer frame, and the mass and fiber pull each laser adds at the head.

**What it shows.**

- **The flat-stacked head mount is as stiff as the machined one:** 48.6 Hz against 48.7 Hz for the first natural
  frequency on the frame as drawn, and 61.9 Hz against 62.0 Hz on the stiffer frame.
- **PR 364's gusset fix costs nothing measurable:** cutting two gussets back to clear the input stack changes the
  first natural frequency by +0.1 to +0.2 Hz against three full gussets.
- **The frame, not the mount, is the soft part, and as drawn it is under the 60 Hz minimum.** With bolted joints
  the first natural frequency is 43.7 to 54.7 Hz, depending on how stiff the joints turn out, and 48.7 Hz in the
  middle. Only rigid joints (64.5 Hz) or two more diagonals with stiff feet (62.0 Hz) clear 60 Hz.
- **With everything the mount really carries, the stiffer frame also needs rigidly held feet to reach 60 Hz.** The
  cases above carry the scan head and lens, 7.14 kg, as the repo's earlier analysis did. With all of the head's
  parts (10.37 kg) the first natural frequency is 43.1 Hz on the frame as drawn and 55.4 Hz on the stiffer frame
  (43.0 and 55.3 Hz with the flat-stacked mount). The one bolted frame over 60 Hz with the full head is the stiffer
  frame with its feet held as if fixed to a rigid bench: 61.5 Hz. With every joint at the stiff end of the bolted
  range instead, it is just under the line (59.96 Hz). Rigid joints would give 74.7 Hz, and 57.7 Hz on the frame as drawn.
- **The slot-and-nut joints inside the flat-stacked mount do not matter for the first mode.** With the mount's
  pieces meshed apart and joined at each slot by springs, going from rigid to loose slots changes the first natural
  frequency by 0.003 Hz and the lens's drop by 0.08 µm.
- **Gravity** drops the lens 10.5 µm and moves the spot 9.1 µm at the bed. Both are fixed offsets that focusing and
  the scan calibration remove.
- **The fiber's pull is what moves the spot during a build:** 0.71 µm for each newton in the worst direction. With
  the pull assumed for each kind of fiber end, that is 1.4 µm for a laser with an affixed collimator (2 N), 3.6 µm
  for a medium one (5 N) and 7.1 µm for a QBH collimator on an armored cable (10 N), against a 76 µm spot.
- **A heavier collimator lowers the frequency a little:** 47.5 Hz with 0.64 kg added, 46.9 Hz with 1 kg and 45.2 Hz
  with 2 kg, from 48.7 Hz. On the stiffer frame the same masses give 60.6, 59.9 and 57.9 Hz, so only a laser with a
  light fiber end keeps it over 60 Hz.

![First natural frequency over the joint stiffness range](plots/struct-f1-joint-range.png)

**How the numbers are made.** The frame and mount from the CAD as second-order tetrahedra at 12 mm, the head and
lens as one rigid body with its rotary inertia, the bolted joints as springs (3 kN m/rad and 20 kN/mm for the middle
case, with a soft and a stiff end), and the feet fixed. The results match the repo's earlier ones, from before PR
364, within 0.4 Hz.

**Limits.**

- The joint stiffness is the largest unknown. It is a range from handbook values for single brackets, not a
  measurement, and it moves the answer by 11 Hz.
- The fiber pull and added mass for each laser are estimates by kind of fiber end (`laser_head_load`), not maker's
  figures.
- Every FT-1 machine has the same gantry, so the machine rows repeat these numbers. `FT-1V`'s cube and `PR266`'s
  frame were not modeled.
- The first natural frequency carries about 1 Hz from how the model ties the mount to the cross-beams. The joint
  model puts one set of springs at the center of each pair of touching parts. The split flat-stacked mount touches
  the beams through more pairs than the same mount fused into one piece, and reads 49.6 Hz against 48.6 Hz for that
  reason alone. The machined-against-flat comparison uses fused mounts on both sides.
- The 9 mm mesh finds one more touching pair of parts than the 12 mm mesh (a knee brace against a side plate), which
  alone moves the first natural frequency by 1.9 %. With that pair left out on every mesh, the frame as drawn gives
  48.63, 48.74, 48.74 and 48.56 Hz at 16, 12, 9 and 7 mm, and the stiffer frame 62.31, 62.01 and 61.87 Hz at 16, 12
  and 9 mm (section 8). Whether those two parts touch is worth a check in the CAD.
- The flat mount's 0.1 Hz deficit is the same on every mesh (0.096, 0.098 and 0.103 Hz at 16, 12 and 9 mm). The
  full-head frame that clears 60 Hz gives 61.43, 61.49 and 61.47 Hz at 16, 12 and 9 mm, so it stays about 1.4 Hz
  over the line. Every other case in the table has at least a 16 against 12 mm check, with the first natural
  frequency within 0.5 %. The static results move more: up to 5 % for the spot shift under gravity.
- The fully bonded frame did not mesh, so the rigid-joint case stands in as the upper bound.
