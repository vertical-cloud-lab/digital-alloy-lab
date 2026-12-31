---
name: machine-design-visuals
description: Plans and runs the design checks on a machine or apparatus before parts are bought or made (a furnace, gas manifold, press, vacuum chamber, motion stage, robot-tended module), and makes the plots and renders that show each check. Keeps one parameter source that every analysis reads, chooses which analyses the design needs and orders them cheapest and most likely to fail first, writes pass criteria before computing, gets a second route for any number a decision rests on, re-runs every check after a change, and labels what is only an estimate. Use when asked to check, size, simulate or review a design before ordering, or to re-check one after it changed. Not for equipment already built and measured, a room or facility layout, or a render with no design question.
---

# Checking a machine design before buying parts

A design on paper goes wrong in a few predictable ways: a number computed from an older version of the design,
a pass mark chosen after the result was in, a single calculation nobody cross-checked, a modeling shortcut that
hid the failure, and an estimate reported as if it were measured. Each step below guards against one of these.
Most of it was learned on one machine ([example-lpbf.md](example-lpbf.md)), so treat it as a checklist to
adapt, not settled practice.

**Not for:** troubleshooting equipment that exists (work from its measurements and logs), planning a room or
work cell, or rendering finished CAD with no question attached.

## Workflow

Copy this into your notes and tick it off:

```
- [ ] 1. Requirements and worst cases written down, each input with its source
- [ ] 2. One parameter source; diff it against the last checked version
- [ ] 3. Failure modes listed; analyses chosen and ordered
- [ ] 4. Pass criteria written before computing
- [ ] 5. Cheapest checks first; a second route for every number a decision rests on
- [ ] 6. Every check re-run on the current parameters
- [ ] 7. Report: verdict per check, estimates labeled, what wasn't checked, what to measure at first use
```

### 1. Requirements and worst cases

- Write the operating envelope and the **worst credible case**, not only nominal: the highest supply pressure
  (relief setting or a failed-open regulator), the actual outlet voltage and circuit rating, the hottest
  ambient, a stuck switch, a full-speed collision. Most failures in service are worst cases nobody wrote down.
- Give every input its source next to the number: datasheet, standard, measurement, vendor quote, or estimate.
  Use the parts you would actually buy, with their real ratings and dimensions, not stand-ins.
- Check early whether the requirements can all be met together (force against die strength, power against
  heat loss, size against the bench). If not, say so with the numbers and the options. Changing a requirement
  is the owner's decision; don't quietly bend one.

### 2. One parameter source

- Keep every dimension, material and setting in one file or parametric model. Every analysis, table and
  picture reads it; none keeps its own copy of a number. Typed-in copies go stale silently: in the example,
  a flow model kept drawing an outlet at its old end after a redesign.
- Stamp each result with the version or hash of the parameters it used. A result with no stamp, or an older
  one, is stale until re-run.
- When the design changes, diff the parameter files, not only the changelog. Changelogs leave things out.

### 3. Choose the analyses and their order

List the ways this machine could fail (break, leak, burst, overheat, fall short on power or flow, collide,
resonate, hurt someone), then pick the check that would catch each one. Typical pairs:

| If the machine... | check |
|---|---|
| holds pressure or vacuum | each part's rating against the worst-case pressure; relief set point and flow capacity; backflow; leak test plan |
| gets hot | heat balance and power margin at the supply you actually have; surface and seal temperatures; thermal shock and ramp limits; over-temperature protection that doesn't depend on the controller |
| moves | interference over the whole motion and every state; motor torque and speed margins; first modes against the excitation frequencies |
| carries load | stresses and deflections against limits, including joints, bolts and the less flattering support condition |
| uses gas or fluid | flow capacity at the regulated pressure; oxygen depletion or exposure for a release into the room |
| can hurt someone | every input combination of the safety logic and every single fault (see [interlock-check.md](interlock-check.md)) |

Order: arithmetic that could change the requirements first (minutes), then geometry and interference
(cheap, and it catches the most), then power, heat and flow balances, then detailed simulation **only where a
hand estimate lands within about a factor of two of its limit** or the geometry defeats hand methods. Make
pictures last, from checks that already pass.

### 4. Pass criteria first

- Before computing, write each check's criterion with a number and a source (datasheet limit, code, rule of
  thumb, stated as such). Put it in the results table next to the result. A criterion picked after seeing the
  result tends to move to meet it.
- Keep the criteria in the parameter source and let the script compute each verdict from result and
  criterion. A typed-in PASS goes stale after a change, just like a typed-in number.
- Turn vague requirements into checks with thresholds: "nothing collides" becomes "no two bodies closer than
  1.5 mm at any frame of any motion"; "safe to touch" becomes "outer skin at or below 60 C at steady state".
- A criterion borrowed from the literature must fit your material and regime. In the example, a published
  keyhole threshold did not hold for the alloy in use.

### 5. Cheapest first, and a second route for what matters

- For every number a decision rests on (a pass near its limit, a part you are about to buy), get it a second
  way: a hand formula against a simulation, two independent correlations, coarse and fine meshes, a vendor
  curve, or a pair of idealizations that bound the truth. Report both and whether they agree; if they don't,
  find out why before deciding. In the example most wrong numbers were caught this way.
- Modeling shortcuts err in a known direction. Rigid or bonded joints raise natural frequencies; fixed
  displacements hide parts lifting off their seals; soft contacts hide sliding. Near a limit, run the less
  flattering version too.
- Loads need sources as much as geometry does. In the example, a guessed blade load turned out to be tens to
  hundreds of times the measured one, so it became a jam load instead of a sizing load.
- Report a result only after every case behind it has finished; label partial results as partial.

### 6. Re-run everything after a change

Keep one script that runs every check in order from the parameter source, and run it after each change. A
change in one place moves numbers elsewhere; in the example, a full re-run found a safety factor that had
dropped from 18 to 5.8 and a deflection that had crossed its limit, both reported as passing. Write every
result to a machine-readable file (JSON) so a re-run can be diffed number by number, and when you change an
analysis script, re-run it on the previous design first and confirm the old numbers come back.

### 7. Report

For each check give the criterion, the result and margin, how it was computed (and the second route), and
pass, fail or marginal. Then:

- the uncertain inputs and how far each could move the answer (a range or a quick sensitivity sweep);
- which numbers are estimates; nothing is "built", "measured", "quoted" or "approved" unless it was;
- a go/no-go and the changes in priority order;
- what was not checked, and what to measure at first use (first heat, first pressurization, first motion)
  before trusting the model.

Write it for someone who hasn't seen these instructions: don't cite this skill or its reference files.

## Pictures that show a check

- Draw the check, not decoration: a section through the critical spot, a contour with the limit marked, a
  clearance plot, a margin table. Generate pictures from the same parameter source.
- For anything that moves, audit what is drawn, every frame and every pair of bodies at a fixed threshold, not
  only the planned motions. Drive animations from real data (tool paths, logged motion) when it exists.
- Label what is estimated or illustrative on the picture or in its caption.

## Environment

Several heavy solvers at once can exhaust memory and kill the machine. Cap memory, run them one after another,
and save results somewhere that outlives the machine. Limits and fixes for running on a CI runner are in
[environment.md](environment.md).

## Reference files (optional)

| File | Use it for |
|---|---|
| [example-lpbf.md](example-lpbf.md) | The worked example: a desktop laser powder bed fusion machine, the checks in order, and the wrong numbers each caught |
| [cad-model.md](cad-model.md) | A parametric CadQuery model that analyses import; interference sweeps; build animations and frame audits |
| [fea-calculix.md](fea-calculix.md) | Structural, modal and thermal FEA with gmsh and CalculiX |
| [cfd-openfoam.md](cfd-openfoam.md) | Gas flow with OpenFOAM, built from the model's parameters |
| [dem-liggghts.md](dem-liggghts.md) | Granular flow with LIGGGHTS DEM |
| [robot-mujoco.md](robot-mujoco.md) | Robot reach, collision and handling checks with MuJoCo and FCL |
| [optics-spot.md](optics-spot.md) | Laser beam path: spot size, focus shift through windows, apertures |
| [melt-pool.md](melt-pool.md) | Checking a laser melt-pool model against published tracks |
| [interlock-check.md](interlock-check.md) | Exhaustive safety-logic and single-fault checks; laser-hazard numbers for the safety officer |
| [environment.md](environment.md) | Memory caps, time budgets and lost files on CI runners |
