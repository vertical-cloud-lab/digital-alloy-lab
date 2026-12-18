# The tall Ø40 module, its port and the BYU drive in FT-1: CAD fit check (issue 544)

**The module and the port fit FT-1. The drive does not fit as planned.**

- **The tall module fits.** That is the well top, the Ø52 tube, the gland cap and port plate T. Nothing clashes at
  either end of the stroke, except the shallow Ø40's overflow cup.
- **The Ø75 hole and the 60 mm risers are not enough for the drive.** The README checked only the rod clamp, which
  ends 29 mm under the bench top. The drive goes much further:
  - the carriage arm reaches 22 mm under the bench top, for 72 mm sideways to the screw;
  - the BF10 is 49 mm under the bench top;
  - the closed-loop motor and coupler hang under the BF10, and the motor reaches **157 mm** under the bench top.

What must change in the plan:

1. **The bench.** Pick one of these:
   - Cut a rectangular opening in the bench top. It must be at least 141 × 117 mm (x −112 to +29, y ±59 about the
     well's axis), not Ø75. Through it, the motor hangs 113 mm under the bench top's underside and stays 244 mm clear
     of the bench frame.
   - Fold the motor beside the screw on a 1:1 belt and keep the six 60 mm risers. The screw and its supports then
     end at the BF10's underside (z −322), 10.6 mm above the lowered bench top. That leaves almost no room for a
     pulley, and the BK10 has only 7.4 mm under the box, so this option is marginal.
   - Raise the machine 162 mm with the coaxial motor.
2. **Where the motor goes.** The BK10 can't be "near the box's underside" with the motor above it, because there is
   no room. Pick one:
   - the motor and coupler under the BF10, as drawn. This needs the screw's motor journal machined at the BF10 end,
     which is not the kit's standard;
   - flip the screw: the BK10 and the motor at the bottom, the BF10 at the top. This doesn't change the depth.
3. **The overflow.** Both problems come from the Ø57 port and the tall module's Ø52 tube:
   - MK-03's overflow slot (x 22–29) lands on the tube's wall for 4 of its 7 mm.
   - The shallow Ø40's cup, MK-16, has its inner wall inside the tube. That is a 1,079 mm³ clash at both ends of the
     stroke.
   - The port removes 47 % of the floor under MK-16 (205 of 384 mm² left), so the shallow Ø40 is affected too.

   Move the tall module's slot and cup out past r 28.5, and either carry MK-16 on port plate S or move it.
4. **The gland cap's purge port.** As drawn, the cap has a radial 1/8 NPT fitting that reaches out to r 44. When the
   module is lifted out upward, that fitting hits the box floor and the deck at 90 mm of lift. With the fitting gone,
   nothing touches up to 140 mm (the module needs 129). So either:
   - put the port on the cap's underside, or
   - unscrew the fitting from below before the swap.

## Numbers (mm; z = 0 is the powder plane, from [`out/fit.json`](out/fit.json))

**Clearances.** Both stroke ends give the same number unless two are shown (top / bottom).

| between | clearance |
|---|---:|
| tube (Ø52) and the Ø57 port in the deck and box floor | 2.5 |
| plate Ø39.6 and the Ø40.00 bore, cold | 0.2 radial |
| rod and the gland cap's bore | 0.1 |
| gland cap and the collar, top of stroke (README: 3) | 3.0 |
| heater plate and the gland cap, bottom of stroke (README: 2) | 2.0 |
| three E8 blanks and the bore, end of build | 3.7 |
| BK10's lock nut and the box underside | 7.4 |
| nut and the BK10 (top), nut bracket and the BF10 (bottom): over-travel | 22.0 / 7.3 |
| BK10 and port plate T (Ø100) | 5.0 |
| gantry posts (from the hanger plate) | 102.6 |
| front-post foot plates | 119.7 |
| base-frame knee braces | 72.4 |
| base-frame hold-down screws | 44.2 / 37.2 |
| box mounting screws | 43.3 |
| cover-slide holder above the well | 122.7 / 125.5 |
| XY2-100 cable, head water and purge hoses (the only cables still drawn under the box) | 280-338 |
| bench frame, through the fitted opening | 244 |

These are designed contacts, not clashes:

- the hanger plate on both support rails;
- port plate T on the box's underside;
- the well top on the Macor standoffs;
- MK-11's nozzle and collector on the well top.

**Under the bench top** (z −272.6), at the bottom of the stroke:

| part | how far below the bench top |
|---|---:|
| collar, rod end and potted plug (README: 29) | 29.4 |
| carriage arm and carriages | 22.1 |
| nut | 9.4 |
| rails and rail bases (200 mm, z −307 to −107) | 34.4 |
| BF10 | 49.4 |
| screw's motor journal | 66.4 |
| coupler | 81.4 |
| tower plate and motor bracket | 89.4 |
| motor (closed-loop NEMA 17, with encoder) | 157.4 |

How each bench option does:

- **Ø75 hole under the rod:** clears the collar, the rod and the plug. The arm, nut, carriages, rails, screw, BF10
  and tower plate still clash.
- **60 mm risers:** clear every moving part, the BF10 and the rails. The tower plate, the screw's journal (by
  6.4 mm), the motor bracket, the coupler and the motor still clash.
- **The 141 × 117 mm opening:** no clash with the bench top or the bench frame.

**The plan's stack-up against the CAD.**

| item | README / `modules.py` | CAD |
|---|---:|---:|
| tube bottom; gland cap bottom | −147; −159 | −147; −159 |
| "94 mm of tube hang under the box" | 94.4 | 94.4 is the tube plus the 12 mm gland cap; the tube alone is 82.4 |
| clamp top at the top of the stroke; clamp bottom at the bottom | −162; −302 | −162; −302 |
| deepest part under the bench top | 29 (the clamp) | **157 (the motor)**; 29.4 for the moving parts |
| rod free under the plate (the buckling check) | 159 | **137**, from the plate's underside to the collar's top; the rod runs through the 20 mm collar, so 157 under the plate and 165 in all. Fixed-free buckling at 137 is 14.7 kN against the README's 10.9 kN, so the README's number is on the safe side |
| drive travel | about 150 | 149.3 between the hard stops, with 22 over the top of the stroke and 7.3 under the bottom |
| dead leg under the plate at the top | 0.14 L | 0.138 L round the rod, **plus 0.013 L inside the rod**. The rod's bore is open at its top through the plate's lead grooves and closed at the potted plug, a blind pocket the purge does not sweep: 0.151 L in all |
| plate gap, cold; blanks' edge margin | 200 µm; 3.45 | 200 µm; 3.45 |

**The swap through the Ø57 port** (README, "The swap", step 3):

- **Tall module, out upward.** The tube and the gland cap (Ø52) pass the port with 2.5 mm a side. The module is
  187 mm long and must rise 129 mm to clear the deck. With the door open and the shallow Ø40's own parts off the deck,
  only the purge fitting touches (item 4 above). Port plate T (Ø100) can't pass the port: it comes off downward after
  the module is out. Tilting the module out past the opened door was not swept.
- **Shallow module, out downward** (arithmetic, not swept):
  - The Ø39.8 plate passes the port with 8.6 mm a side.
  - The carriage arm sits under the rod's axis, so drive it to the bottom first. That leaves 217 mm from the box's
    underside to the arm's top, against the 187 mm of plate stack and rod.
  - The module then comes out sideways toward +x, away from the drive.

## What is drawn, and the choices made here

[`tall_module.py`](tall_module.py) builds `ft_model.build("FT-1", bed="d40")` and takes out the 32 parts the tall
module and the BYU drive replace:

- MK-03 and the Ø40 plate stack;
- the rod;
- MK-07;
- the X-VSR20A, its bracket and cables;
- the rod-end block (MK-15) and the AE sensor on it (MON5);
- the rod-end heater harness.

It then cuts the Ø57 port into copies of the deck and the box body. The new parts are listed in the script's
docstring. The plan doesn't fix these, so the script chooses them:

- **Port plate T:** Ø100 × 20 6061. Its four M5 screws are at r 42 (60°, 120°, 240° and 300°) and its two Ø6
  dowels are at (0, ±42). Those places stay clear of MK-16's pocket in the deck and of the standoffs.
- **The drive:**
  - the screw's axis is 72 mm on the −x side of the well;
  - the tower plate is 1/2 in. 6061, hung from both support rails by a hanger plate;
  - the rails sit on 31 mm rail bases;
  - the carriage arm is one piece: carriage plate, nut bracket and arm;
  - the nut's flange is on the bracket's top;
  - the split collar (Ø32 × 20) is at the arm's end, with its top level with the arm's.
- **Not placed:** MON5's AE sensor, which sat on the old rod-end block, still needs a seat, on the arm or the collar.

Sizes come from the makers' tables: SFU1204, BK10 and BF10, MGN12 and MGN12H, and the NEMA 17. There are no threads,
fillets or bolts. The lift-out is a straight-up sweep in 10 mm steps with exact booleans. The other checks are exact
booleans and distances (OpenCascade), with `ft_checks.py`'s 0.5 mm³ volume tolerance.

![Section y = 0 at both ends of the stroke](out/section-y0.png)

![FT-1 from below, bottom of the stroke](out/iso-below.png)

## Files and run

- [`tall_module.py`](tall_module.py): the model and the checks. Run it as `python3 tall_module.py` from this folder,
  which takes about 4 min. `--quick` skips the lift-out and the renders. It needs CadQuery, numpy, matplotlib and
  shapely (for `ft_model`'s motion-powder parts), plus VTK for the isometric view, which runs under `xvfb-run` when
  there is no display.
- [`out/fit.json`](out/fit.json): every clash, clearance and number above.
- [`out/tall-module.step`](out/tall-module.step): the new parts only, with the moving ones at both ends of the
  stroke (1 MB).
- [`out/section-y0.png`](out/section-y0.png), [`out/iso-below.png`](out/iso-below.png): the renders.
