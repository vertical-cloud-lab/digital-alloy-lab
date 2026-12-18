# R15 result: motion precision for the powder bed

Independent recompute from the Zaber manual and the brief's design facts; numbers are in `recompute.py`.

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| Piston step size needed, 30 um layer | 3 um (10%) | 1-3 um | 6 um (20%) |
| Piston step size needed, 20 um layer | 2 um | 1-2 um | 4 um |
| Piston per-layer repeatability needed (1 sigma-ish, local step) | +-1.5 um (5%) | +-3 um (30 um), +-2 um (20 um) | +-6 um |
| Absolute accuracy needed over a build | not needed (use per-layer increments) | +-10-25 um over 60 mm | 65 um (spec) is tolerable |
| Recoater blade-to-plate gap, constant across bed | +-2 um | +-5 um | +-10 um |
| Parallelism blade to plate over 112 mm | 18 urad (2 um) | 45 urad (5 um) | 90 urad (10 um) |
| Recoater vertical flatness over 120-150 mm travel | 5 um | 10 um | 20 um (needs a compliant blade) |
| Recoat speed, Al 20-63 um, blade | 20 mm/s | 50 mm/s | 150 mm/s |
| X-LSM150B meets step/repeat for 30 um? | Marginal (6 um is 20%) | Yes in steps (0.19 um) and likely in practice | no on backlash if reversing |
| Weight vs stage backdrive (2 kg) | 19.6 N vs 16.8 N: sags | 19.6 vs 24 N | holds at 31 N |

Bottom line: the Zaber X-LSM150B resolves the step easily (0.1905 um microstep, 157 per 30 um layer) and its 6 um repeatability is
at the edge of a 10% budget for 30 um layers (20% worst case, 30% at 20 um). Keep it, but add a counterbalance (or a brake) because
the 24 N +-30% backdrive force does not reliably hold 2 kg, and plan to measure it on day 0. The recoater, not the piston, is the harder
tolerance: a second X-LSM-class stage has 20 um flatness of travel (67% of a layer), so a bare stage-mounted rigid blade will not do.

## Assumptions and sources

### Zaber X-LSM150B (fetched, https://www.zaber.com/manuals/X-LSM, spec table, X-LSM150B column; same on https://www.zaber.com/products/linear-stages/X-LSM/specs)
- Accuracy 65 um unidirectional; repeatability < 6 um; backlash < 16 um; microstep 0.1905 um (1/64 step, lead 2.4384 mm/rev, 200 steps/rev).
- Peak and continuous thrust 25 N; max centered load 250 N; max speed 104 mm/s; back-driving force 24 N +-30% (the 150A is self-locking, the B is not).
- Straightness and flatness of travel < 20 um; pitch/roll 0.035 deg (0.611 mrad), yaw 0.045 deg; stiffness 150 N m/deg.
- Holding when unpowered and vertical mounting: not specified on the page. An older datasheet quotes 100 N centered load; I use the current 250 N, which does not matter here (2 kg is 8% of it).
- Not pinned down: hold current, periodic leadscrew error on a 30 um scale, and the stage's vertical-use thrust derating. I bound local step error by the repeatability (6 um) and treat 2-3 um as expected; this is the main uncertainty, which only a measurement settles.

### Layer tolerance (not fetched; from memory, verify before citing)
- Commercial machines list layer thickness (typically 20-100 um on EOS M 290, Renishaw AM 250/500 and SLM 280-class machines) but rarely publish Z-axis accuracy; I could not find a datasheet value. I therefore use a design rule: step <= 1/10 layer, local error <= 10% (5% low case).
- Literature (for example Spierings and Levy, Rapid Prototyping J. / Solid Freeform Fabrication 2009, powder grade vs layer; Meier et al. 2017, Haferkamp group; Mindt et al. 2016 and Haeri et al. 2017 on spreading DEM) reports that layers thinner than about 2x D90 drag and jam coarse particles, that thicker-than-nominal local layers cause lack of fusion (shallow melt pool in Al with high reflectivity and conductivity), and that thinner ones give recoater streaks and excess re-melting. Here D90 of 20-63 um powder is roughly 55-63 um, about 2x a 30 um layer and 3x a 20 um layer, so the nominal layer is already below the coarse tail. I could not find a quantified tolerance in the literature; the 10% figure is my engineering bound (3 um at 30, 2 um at 20).
- Powder layer packing is about 50%, so a dosed layer is not the melted layer; the first layers on a bare plate also take up plate non-flatness and tilt, so the first layer is usually run thicker (50-100 um) and the plate is leveled by feeler gauge. Steady state is a per-layer increment problem; the first layers are an absolute gap and tilt problem.

### Piston: tilt from the stage and the load
- Pitch/roll error 0.611 mrad is its maximum over 150 mm. Pro-rated over a 30-60 mm build height, tilt of the platen changes by 120-240 urad, giving 14-27 um across 112 mm (6-12 um across 51 mm): comparable to the layer. This is the largest quantified Zaber-related risk to layer uniformity and is why a tilt adjustment (three-point leveling on the platen) is needed. It is a worst case; real stages usually show a fraction of it.
- Cantilever moment from a 2 kg platen 30-80 mm off the carriage center: 0.6-1.6 N m, tilt 68-182 urad using the stiffness figure, 8-20 um across 112 mm. This is nearly constant (changes only as powder mass changes), so it is leveled out; keep the rod on the carriage center line.
- Backlash 16 um (53% of 30 um): approach every target from one direction. With a vertical load the weight keeps one flank engaged, but any reversal (raising the bed to recover powder) re-takes 16 um. Run layers as down moves only, or drop 100+ um then rise.
- Accuracy 65 um over 150 mm is a scale error of about 430 ppm: 0.013 um per 30 um layer, 26 um over 60 mm. Irrelevant per layer; only affects absolute height.

### Vertical load (computed, recompute.py)
- 1.5 kg = 14.7 N, 2.0 kg = 19.6 N, 2.5 kg (full bed plus powder, my bound) = 24.5 N.
- Unpowered, the stage holds only if the weight is under the backdrive force: 16.8-31.2 N range. At 2 kg and the low end, it can creep down. At 2.5 kg and nominal 24 N it does not hold. Powered, the thrust margin is 25 N minus weight: 41% at 1.5 kg, 22% at 2 kg, 2% at 2.5 kg, with 2.7 m/s^2 available at 2 kg: fine for 30 um moves, poor for a fast upward homing or a compaction load.
- So: a counterbalance of about 80% of the weight (a constant-force spring, a gas spring or a counterweight) leaves about 4 N net, cutting motor load to nearly nothing, keeping a net downward preload against backlash, and holding unpowered (4 N is below 16.8 N). A brake alone would not fix the thrust margin; a power-off brake or a mechanical stop is still sensible so a power loss does not drop the platen onto the optics or powder. A heater platen adds thermal load, not weight.

### Recoater
- Gap and parallelism: same 10% rule gives +-3 um at 30 um layers; the slope over 112 mm is 27 urad (0.027 um/mm). In practice, +-5 um is achievable with a ground reference and shimming, and +-10 um is the high bound before streaks and lack of fusion appear (my judgment, not a published threshold).
- Flatness: a second X-LSM-class stage has 20 um straightness and flatness of travel and 0.611 mrad pitch, which with a blade 50 mm above the carriage means 31 um of tip motion over 150 mm. That is 67-100% of a 30 um layer. Fix by one of: the blade skids on the plate and the build plate rails (referenced to the same flat plate), a compliant blade (silicone or carbon brush for the first pass), a ground linear guide on a granite or ground-aluminum plate, or measuring and shimming. A rigid steel blade on a bare X-LSM is the thing to avoid.
- Speed: published spreading studies of 15-63 um metal powder run roughly 20-200 mm/s; the lower end gives denser, more uniform layers for blade spreading, while higher speeds give streaks and porosity (DEM and experiments, for example Haeri et al. 2017, Powder Technology; Meier et al. 2019, Additive Manufacturing). I use 50 mm/s expected, 20-150 range. A 150 mm pass at 50 mm/s takes 3 s, well within the 104 mm/s stage limit.

## Decision thresholds
- Keep the Zaber X-LSM150B if the day-0 test shows 3 sigma of the 30 um step under 9 um (about 3 um sd) and the platen tilt across the bed under 10 um over the used build height, with a counterbalance fitted. If sd per step is 6 um (spec limit), 20 um layers are out and 30 um layers are marginal; then a cheaper screw would not do better: a ground-ball-screw stage or a stage with a linear encoder (microns repeatable, self-locking) would be needed.
- A cheaper stage or screw only works if it gives <= 3 um local step error, <= 5 um backlash or unidirectional approach, and holds 20 N unpowered. A trapezoidal screw with a 1.5 mm lead and 1/16 microstepping on a typical stepper reaches about 0.5 um steps but typically 10-20 um backlash and poor repeatability; a counterbalance and one-direction approach would be needed for it too.
- Recoater: if the stage flatness is over 10 um after the day-0 scan, use a plate-referenced or compliant blade instead of a stage-referenced rigid one.

## Day-0/1 test (cheap)
1. Dial indicator (1 um, or 0.5 um digital) on the platen near the center, then at four corners of the 112 x 51 plate. Command ten 30 um down moves and read each; repeat 20 times; compute the mean and sd of the step error. Pass: sd <= 3 um, no step off by more than 6 um. Repeat with 20 um steps and with an up then down reversal to read the backlash (expect up to 16 um).
2. Tilt: read the four corners at three heights (bottom, middle, top of the used travel); the change in corner difference is the tilt drift (pass: < 10 um across 112 mm). Adjust with leveling screws.
3. Vertical hold: power off with the actual 2 kg load; indicator reading over 10 minutes (pass: < 5 um). Then with the heater on at temperature, since heating changes the thermal growth of the rod (aluminum 23 ppm/K: a 100 mm rod rises 2.3 um/K).
4. Recoater: indicator on the blade carrier (or the blade tip) moved over the plate at four points along the 120-150 mm travel, to get flatness; pass: < 10 um. Parallelism: a feeler gauge (25 and 50 um leaves) between blade and plate at both ends and the middle at gap set to 30 um; the leaf should drag with the same feel at all three.
5. First layer: coat a test plate and read it with a feeler gauge and the indicator before any powder run.
