# Worked example: a desktop LPBF machine, checked before anything was built

**Contents:** [The machine](#the-machine) · [Checks in the order they ran](#checks-in-the-order-they-ran) · [Wrong numbers the checks caught](#wrong-numbers-the-checks-caught) · [How the visuals were made](#how-the-visuals-were-made) · [Results by reference file](#results-by-reference-file)

**Nothing was built.** No part of this design was bought or made, no shop quoted it, no laser safety officer or
electrician reviewed it, and no model was checked against hardware. Every number here is a design estimate.

## The machine

A desktop laser powder bed fusion (LPBF) machine for alloy research: a 400-500 W, 1070 nm fiber laser steered by a
galvo scanner through an f-theta lens, a heated build plate in three sizes (the largest 75 mm), swappable hoppers,
argon flowing across the plate, and AlSi10Mg as the first powder. The final layout was 564 mm tall and 263 kg: three
modules side by side on the tray of a vertical lift module, so that a UR12e arm on a MiR250 mobile base could swap the
build module, empty the overflow jar and open the door. A simpler fast-track variant, aimed at a few weeks' lead time,
used a hard-wired safety relay. Claude Code did the design and all the checks on CPU-only cloud machines.

Record: [issue 260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), [PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (main design), [PR 281](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281) (monitoring, melt pool), [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) (fast track), [code at PR 266's head](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf).

## Checks in the order they ran

1. **Arithmetic.** A gantry moving the beam was 10-30 times too slow (50-83 mm/s against 0.7-2.3 m/s scan speeds), so
   a galvo steers it. A survey and a bill of materials; no CAD yet.
2. **A parametric CadQuery model** (120 parts), then a lower layout, checked at once by the exact interference sweep,
   MuJoCo mechanism checks and CalculiX structural and modal FEA.
3. **New requirements** (heated plate, three plate sizes, swappable hoppers, robot-friendliness): thermal FEA and a
   sweep per plate size. Nine plate materials were compared; the plate stays aluminum for Al powders.
4. **Real catalog parts** for every fastener, insert and pin, checked by volume against the vendors' CAD. Zero-point
   clamps and a drawbar for whatever a robot swaps often; screws only for rarely opened sealing joints.
5. **A follow-up round:** OpenFOAM gas flow, LIGGGHTS powder spreading, a first robot-tending study, a machining review.
   Two findings changed what to buy: the air-cooled laser would dump 1.2-2.7 kW into the enclosure, and the build
   module could not shed the laser's heat (54 CalculiX runs).
6. **A machinist's review**, pasted in whole: the chamber went from a solid block, 78 % of which would have become
   chips, to a frame and a bolted floor plate that need no long or special tools. The robot cell was rebuilt with a
   planner and a per-frame audit, and every check was re-run.
7. **The beam path** (spot size, focus shift through the window) and **the electrical design** with the exhaustive
   interlock check; then **the robot module swap**, redesigned until it passed on all three plate sizes.
8. **The melt pool** against published single tracks, and **the fast-track variant**: vendor STEP files, CFD, FEA, the
   relay-chain check, laser-hazard numbers, and two buy-list errors (a flat aluminum plate at focus would send about
   342 W back into the fiber core; the planned scan card could not drive the older scan head).
9. **The videos:** a build animation (first cut early, final version last) and a two-robot build video. The robot
   video was audited frame by frame for clipping, and both were checked for camera motion on the rendered file.

## Wrong numbers the checks caught

Most were caught by a second route: a re-run, a less flattering idealization, a measurement, or an audit of the frames.

| Check | What was wrong | Caught by |
|---|---|---|
| Interference | about 20 clashes in the first low layout, one a door hinge angle with the wrong sign; later, the f-theta lens's nose 161 mm³ inside the galvo riser | exact sweep; the sweep re-run after the window was drawn as the bought part |
| Structural FEA | committed results older than the model: lid safety factor 18 (now 5.8), blade sag 3.4 µm (now 5.1, over its 5 µm limit) | full re-run on the current model |
| Structural FEA | latch patches held fixed hid the latches prying the door off its seal: 23-25 % squeeze shown, 9-15 % real | force-controlled latches, cord springs, land contact |
| Modal FEA | optics bridge at 79 Hz against a 100 Hz rule of thumb; fast-track gantry 62 Hz with bonded joints, 44-54 Hz with bolted joints as springs | first FEA; joint-compliance model |
| Thermal FEA | 1-2 × 40 W heaters never reach 200 °C; a 0.10 mm cold clearance closes to −36 µm hot | first thermal run |
| CFD | 1.5 m/s mean over the plate, none of it at the 2.5 m/s target; later, the case writer still drew the outlet at its old end | first CFD; setting up a re-run |
| DEM | the FEA's 10 N blade load was about 1000 times the DEM's spreading load and 35-240 times a measured one, so it became a jam load; a gap zeroed cold would strike once the plate grows 112 µm at 200 °C | DEM, a theory script and a published measurement |
| Robot | static torques at 228 % of a wrist limit instead of 21-31 % (every link's mass put on the flange) | not recorded; the fix matches a second torque routine |
| Robot | the module dragged 3.6 mm sideways in its drop, hidden by a floor plate treated as soft | locating pins reading 12 mm into their clamps |
| Optics | the planned collimator gives a 48 µm spot, not 75 µm; the window and cover slide put the focus 3.4 mm below the powder | Gaussian beam-path script |
| Melt pool | a fit claimed (0 to +8 %) before two cases had finished, −9 to +10 % once they had; keyhole judged by a threshold (Gan's Ke > 6) that does not fit Al powder tracks | the finished runs; measured tracks |
| Interlock | with one servo contactor welded, nothing safety-rated stopped the motors; a welded limit relay went unnoticed; two coded lid switches in series hid each other's stuck contacts | single-fault run; reachable-state search with single faults |
| Build video | 73 parts drawn inside others (held parts placed at the gripper's tool point, 4-160 mm off); the camera jumped 84-103 times a minute; the cutter followed made-up paths | frame audit at 1.5 mm; pixel check of the MP4; the real CAM programs |

## How the visuals were made

- **Stills, FEA contours, robot GIFs and build frames:** pyvista off screen under Xvfb with software OpenGL; FEA
  renders ran in a child process so VTK's memory never added to a solve.
- **CFD sections, DEM side views, thermal maps:** matplotlib (Agg); CFD fields read with pyvista's OpenFOAM reader,
  no ParaView. The DEM GIF: 40 frames, a 64-color Pillow palette, 120 ms a frame.
- **Build animation** ([version 4](https://youtu.be/X_4BOucR8GU)): parts fly in from their explode offsets through 13
  assembly steps, machining removes each operation's solid, and scale references appear in every chapter. Versions
  1-3: 880×540 at 9 fps, CRF 24. Version 4: 3840×2160 at 18 fps, CRF 14, 3,132 frames, four render processes, about
  an hour.
- **Two-robot build video** ([video](https://youtu.be/s2SrsYvCxkE)): two UR12e arms on MiR250 bases build the machine
  in 123 steps, 1280×720 at 12 fps with PIL panels, about 40 minutes. Three rounds of frame audits left no real clipping.
- Each upload said that nothing had been built, quoted by a shop or reviewed by the laser safety officer. Major
  versions went up public, partial ones unlisted.

## Results by reference file

What each recipe found on this machine, beyond the table above. None of it was checked on hardware.

- **CAD model** (`cad-model.md`): grew from about 120 to 276 parts, with no clashes in any state or sweep for the three
  plate sizes after the fixes; a sweep took 0.5-6 min for 118-276 parts. Three audit rounds took the build video's
  busiest chapter from 209 clashing pairs, some over 100 mm deep, to no real clipping.
- **FEA** (`fea-calculix.md`): the first layout failed twice and was fixed: a recoater blade sagged 17 µm against a
  5 µm limit, and the optics bridge's first mode was 79 Hz against 100 Hz.
- **CFD** (`cfd-openfoam.md`): at 115 L/min of argon one slow vortex filled the chamber above about 20 mm. More flow
  alone would have lifted the powder (bed shear grows about as Q^1.8, an estimate), so the fix was screened slots, a
  larger outlet and 200 + 40 L/min, giving 2.6-3.3 m/s at 3 mm. Two meshes agreed within 1.3 % on pressure drop and
  24 % at the jet's edge, and the conclusion held on both.
- **DEM** (`dem-liggghts.md`): AlSi10Mg-type powder, D50 36 µm (size distribution assumed). A 60 µm gap covered about
  half the plate, with holes; 100 µm covered 70-77 %. Cohesion mattered more than speed (Γ 0.2 to 1.0 halved the
  packing), and the layer came out finer than the feed.
- **Robot** (`robot-mujoco.md`): a UR12e with a Robotiq 2F-85 gripper and a RealSense D405 on a MiR250 base passed all
  14 tending jobs on one plate size, and the module swap passed on all three sizes (closest approach 0.5 mm, 52-55 % of
  a wrist joint's torque limit, 26 s). Getting there added a grip block and fins, cranked plate fingers, latch
  cylinders, handles and a door actuator (the self-closing door free-fell to 1.7 m/s). Still open: the swap needs
  106 N out and 158 N in, over the arm's 100 N force mode.
- **Optics** (`optics-spot.md`): with the glass as bought the focus moved 3.58 mm, so the lens went up on shims tied to
  the computed shift by an assert. The scanner riser had no hole for the beam, the raised lens's nose hit its new bore,
  and a field stop clipped the field's edge on the larger plates. A 2.5 mm beam (96 µm spot) was chosen: a 1 mm focus
  error grows it 1 %, the 48 µm spot 19 %.
- **Melt pool** (`melt-pool.md`): a 3D conduction solve with A 0.35 matched six published widths within −9 to +10 %,
  but A had been fitted on those widths; Rosenthal and Eagar-Tsai with A from a formula came out 14-44 % narrow.
  Eagar-Tsai fitted on 15 tracks from three papers gave A 0.20 (rms log error 0.17). Widths matched while Gan's keyhole
  depth was 1.8-3.2 times the measured one.
- **Interlocks** (`interlock-check.md`): 24 inputs (16,777,216 cases) and 49 single faults. The fixes were a second
  servo contactor in series, both read back; the PLC's own reading as a diverse input, cross-checked against the
  over-temperature limit relay; and, in the fast-track relay chain, one direct-opening lid switch with a daily proof test.
