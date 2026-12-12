# Pareto study: chamber and frame from ready-made parts (issue #387)

What can hold the beam, the argon and the powder without a custom-machined enclosure? This folder costs 18
architectures all-in, from FT-1's Saginaw box to stock vacuum chambers, gloveboxes, an 80/20 panel box and outsourced
sheet metal. It runs each one through the safety run's gate and simulates the four things that separate them: the
lid's seal, the purge, the head mount's first mode and the fit in FT-1's CAD model. One row per architecture is in
[`options.csv`](options.csv) (`area = chamber`). [`out/options_table.md`](out/options_table.md) has all of them side
by side.

## Answer

**For the T3 bed, and so for sub-size E8 bars, the best ready-made combination found is CH-16.** It keeps FT-1's
layout but makes two swaps:
- FT-1's Saginaw becomes a Hubbell-Wiegmann SSN4161208. That box is the same size with a continuous hinge and 4
  clamps, and it is in stock: $674, "11 Available" at
  [AutomationDirect](https://www.automationdirect.com/pn/SSN4161208), read 2026-12-12 07:06 UTC.
- FT-1's 80/20 gantry becomes a bolted portal of five laser-cut plates, closed at the front. Its side walls, back
  wall and front frame are 3/8 in. 6061, under a 1/2 in. 6061 head plate. They are joined by three angles an edge
  and bolted to the bench through five foot angles a wall. The five plates price at $1,687 without their screw holes
  (SendCutSend's instant price, read 2026-12-12 09:00–09:04 UTC, "Arrives as soon as: Tue, Dec 15").

CH-16 costs about $6,300 all-in for this area ($5,100–8,800), reaches BYU in about 9 days and takes about 15 hours
of BYU work ([`options.csv`](options.csv); the screw holes, the angles and the hours are estimates). Its key numbers:

| Metric | CH-16 | Source |
|---|---|---|
| Door seal limit | about 345 mbar (30 mbar needed) | simulation, [`out/lid_fea.md`](out/lid_fea.md), capped at an assumed clamp rating |
| Purge to 1000 ppm at 20 L/min | 3.1 min | the repo's CFD for this box size, [`out/purge0d.md`](out/purge0d.md) |
| Head mount, first mode, full 10.37 kg head | **85.3 Hz** at middle joints (71–105 Hz soft to stiff); 60.5 Hz at middle joints if both legs of every angle count as joints | simulation, [`out/frame_fea.md`](out/frame_fea.md) (`portal_ft1_front5_al10_e3j` and `_e3`) |
| Fit in FT-1's CAD model | no clash with rigid parts; beam clear of every plate; lid opens to 24° | simulation, [`out/fit_checks.md`](out/fit_checks.md) |

Its weak points:
- The plates were priced without their screw holes; the holes, taps and angles are estimates.
- Every bolted mount rests on its joints and its bench, neither of which has been measured. For the portal, how
  soft one angle is decides whether it clears 60 Hz by 25 Hz or by 0.5 Hz.

**CH-18 is the same portal with 1/4 in. mild steel walls,** primed and painted. Its plates price at $1,016, and it
costs about $5,700 all-in: $677 less than CH-16, and $189 more than FT-1's braced box (CH-02). With one spring set
an angle it matches CH-16, at 86.3 Hz at middle joints. It has less margin in the other two joint models: 58.4 Hz,
under the line, if both legs of every angle count as joints, and 67.9 Hz with one joint an edge.

The details:

- **Safety.** Every option passes the safety run's gate (`gate.py` 1.7) except the acrylic glovebox, because
  acrylic transmits 1070 nm (LAS-01) ([`out/safety_check.md`](out/safety_check.md)).
  - **Beam catch.** These options pass with the 1/4 in. 6061 beam catch (SAF-BEAMCATCH) the safety area already
    lists, because their own walls would not hold a stalled 300 W beam:
    - the 1.9 mm stock boxes;
    - the stainless vacuum chambers whose walls were taken as 4.8 mm (not read from the makers).
  - **Own walls.** These stop a stalled beam with their own walls:
    - the aluminum cube;
    - the Lesker chamber (walls taken as 6 mm, not read);
    - the 80/20 panel box.
  - **Stainless glovebox.** It passes only with a switched steel cover over its viewing window and switched caps
    on its glove ports.
- **The enclosure is the easy part.**
  - **Seal.** Every stock metal box with at least two clamps holds well past the 30 mbar this study asks for, which
    is 1.5 × the +20 mbar relief ([`out/lid_fea.md`](out/lid_fea.md)):
    - FT-1's Saginaw with its two latches: about 85 mbar, capped by an assumed latch rating;
    - the Wiegmann 16x12x8: about 345 mbar;
    - the Wiegmann 20x16 boxes: 176 mbar.
  - **Purge.** At 20 L/min ([`out/purge0d.md`](out/purge0d.md)):
    - 2.1 min for the cube and 3.1 min for a 16x12x8 box (the repo's CFD);
    - 3–6 min for the other boxes;
    - 8–13 min for the gloveboxes and the big vacuum chambers.
  - **Fit.** The maker's STEP of the Wiegmann 16x12x8, put in the Saginaw's place in FT-1's CAD model, fits FT-1's
    internals ([`out/fit_checks.md`](out/fit_checks.md)). It needs three small changes:
    - cut two of its four floor studs flush under the deck, as FT-1 does with the Saginaw's;
    - leave off its wall-mount feet;
    - expect the window stack to sit about 0.5 mm lower.

    The deck goes in tilted past the 337 × 235 mm opening, as it does into the Saginaw, and the beam clears the door.
- **The head mount decides it.** First mode with the full 10.37 kg head, against the repo's 60 Hz minimum. Sources:
  [`out/frame_fea.md`](out/frame_fea.md) for this study's runs and the repo's
  [`configurations/README.md`](../../fast-track/analysis/out/configurations/README.md) §4 for FT-1's gantries.

  | Head mount | Soft / middle / stiff joints (Hz) | Basis |
  |---|---|---|
  | FT-1's 80/20 gantry as drawn (g3) | 43.1 at middle | repo |
  | Braced 80/20 gantry (g4b) | 55.4; 61.5 with the feet held rigid | repo |
  | 80/20 panel box with a bolted bridge | 17.1 / 29.3 / 52.5 | this study |
  | Plate portal, 1/2 in. aluminum walls, open front, one joint an edge | 22.5 / 31.9 / 48.7 | this study |
  | The same closed with a front frame | 43.7 / 64.5 / 100.3 | this study |
  | **3/8 in. aluminum walls, 3 angles an edge, one joint an angle (CH-16)** | **70.9 / 85.3 / 105.3** | this study |
  | The same, both legs of every angle a joint | 43.7 / 60.5 / 83.1 | this study |
  | 1/4 in. steel walls, 3 angles an edge, one joint an angle (CH-18) | 69.8 / 86.3 / 108.6 | this study |
  | The same, both legs of every angle a joint | 40.8 / 58.4 / 83.7 | this study |
  | Stock 20x16x10 box standing upright, head on a riser on its top (CH-17) | 46–55 / 53–67 / 58–80 | this study; the two numbers bracket its 1.9 mm walls |
  | Closed riser on the 12 in. aluminum cube (CH-07) | 77.2 / 108.8 / 167.2 | this study |
  | g4b gantry welded (CH-03) | 74.7 with rigid joints, the weld's upper bound | repo |

- **How the portal got there.**
  - **The front frame.** In the open portal's first mode, the head plate's front edge swings sideways and pivots
    about the back wall. The side walls bend out of plane and barely resist it. A front plate with a 313 × 434 mm
    opening for the lid and the operator's hands closes the four walls into a ring, which doubles the frequency.
  - **The feet.** With the walls' feet held rigid, the closed portal reaches 152 Hz with the full head, even with
    soft joints, so the feet and the bench set the frequency. Five foot angles a wall instead of three raise the
    middle case from 64.5 to 74.0 Hz (1/2 in. walls, one joint an edge), for about $50 of angles.
  - **Every angle modeled.** In the final model the plates stand 1 mm apart and meet only through their angles,
    each its own member: 24 at the edges (three an edge) and 20 at the feet (five a wall). The repo's gantry model
    gives each 80/20 bracket one spring set, and so does the expected case here. If each leg of an angle is instead
    as soft as a whole bracket joint, the two legs act in series. Two angles an edge would then fall under the line
    (57.6 Hz at middle joints, against 80.0 with one spring set an angle); three clear it (60.5 Hz).
  - **The walls.** 3/8 in. aluminum walls cost $560 less than 1/2 in. ones and, being lighter, gave a slightly
    higher mode (75.5 Hz against 74.0, one joint an edge). 1/4 in. steel walls (CH-18) match aluminum with every
    angle modeled and trail it in the other two models. The joint springs don't depend on the plate's thickness, and
    a thinner plate's bolted joint is softer, so the study goes no thinner than these.
  - **Fit in FT-1's model.** The portal clashes with no rigid part, once FT-1's base rails stay, shortened to fit
    between the walls. The bench items behind the box (the trace O2 analyzer and its valve, the OX-6 stand, the G-06
    transmitter) move beside it. One exhaust line needs a hole in the back wall. The beam cone clears every plate,
    and the lid still opens to 24°, against 25° under FT-1's gantry. The check drew 1/2 in. walls and no angles;
    thinner walls keep the same inner faces.
- **The joint and bench values are the open question for every bolted mount.**
  - **What was measured elsewhere.** An Edison literature search
    ([`edison/joint-stiffness/answer.md`](edison/joint-stiffness/answer.md)) found M10 bolt-in-channel joints
    measured at 20–32 kN/mm, which is in the middle-to-stiff range. It found no measured values for 80/20 brackets,
    for plate joints or for lab benches.
  - **Tap test first.** A tap test on the real bench, with the head's mass on the mount, should come before the
    60 Hz line is trusted for any option, FT-1 included.
- **Other ways to clear 60 Hz, and what they cost:**
  - **A welded gantry** over FT-1's box (CH-03): about $6,600 and 18 days, both unquoted estimates. Its 74.7 Hz
    is the rigid-joint bound, feet included; bolted to the bench it would come in lower, by an amount not
    simulated here.
  - **The 12 in. aluminum cube with a closed riser** (CH-07): 109 Hz and an 1130 mbar door, for about $12,700. Only
    the Ø40 bed fits, so no E8 bars.
  - **Stock vacuum chambers that take the T3 bed:** the Ideal Vacuum 12×12×16 in. (CH-08) and the Lesker BX1616S
    (CH-09). They cost $11,300–13,000 all-in and take 6–7 weeks expected, at or past the 6-week threshold. Ideal
    quotes 6–8 weeks of fabrication; Lesker's page shows no lead time, so CH-09's is an estimate.
- **Cheapest:** the upright 20x16x10 box (CH-17), at about $4,100. It has full-door access, no beam tube to split
  and no gantry, but its head mount is marginal, at 53–67 Hz at middle joints. Its thin walls' own panel modes,
  near 72 Hz, cap it unless the box is stiffened. The cheapest option that clears 60 Hz at middle joints is CH-18,
  at about $5,700, and CH-16 is the cheapest that clears it in every joint model tried.

### What to do first

1. **Tap-test the head mount on its real bench,** with the head's mass in place, before trusting any first mode
   here. Every model in this folder holds the bench rigid. With the feet held, the closed portal runs 151–215 Hz,
   so in it the bench and the foot angles are the weak link. A phone accelerometer and a rubber mallet give the
   first peak. On the portal, the same test says which joint model holds: about 85 Hz with one spring set an
   angle, about 60 Hz with a spring set on each leg.
2. **Draw the angles' screw holes into the portal's DXFs** in [`cad/out/`](cad/out/) and re-price them. Without
   holes, SendCutSend priced CH-16's five plates at $1,687 and CH-18's at $1,016 (no login, no cart), arriving as
   soon as December 15. OSH Cut was not priced, because it prices only through a cart.
3. **Keep FT-1's Saginaw or swap it.** FT-1's Saginaw passes the 30 mbar line, at about 85 mbar. The Wiegmann
   SSN4161208 gives about four times the margin for about the same price, if the box hasn't been bought.

## The options at a glance

All-in cost includes shipping and Provo's 7.45 % sales tax. Lead is calendar days to BYU. Frame is the head mount's
first mode with the full 10.37 kg head, against the repo's 60 Hz minimum. Purge is the expected time to 1000 ppm O2
at 20 L/min. Low and high costs, leads, hours and every source are in [`options.csv`](options.csv).

| Option | Architecture | Cost, expected | Lead, days | Seal, mbar | Frame, Hz | Purge, min | T3 bed | Safety |
|---|---|---:|---:|---:|---:|---:|---|---|
| CH-01 | FT-1 as drawn: Saginaw 16x12x8 (2 latches), 80/20 gantry g3 | $5,168 | 9 | 85 | 43 | 3.1 | yes | yes |
| CH-02 | FT-1's box, braced 80/20 gantry g4b | $5,479 | 9 | 85 | 55 | 3.1 | yes | yes |
| CH-03 | FT-1's box, g4b gantry as a steel weldment | $6,629 | 18 | 85 | ≤ 75 (rigid joints) | 3.1 | yes | yes |
| CH-04 | Wiegmann 16x12x8 (4 clamps) in FT-1's place, g4b gantry | $5,414 | 9 | 345 | 55 | 3.1 | yes | yes |
| CH-05 | Wiegmann 20x16x8 (4 clamps), welded wide gantry | $7,057 | 18 | 176 | est. 65 | 5.2 | yes | yes |
| CH-06 | Saginaw 16x14x8 (2 clamps), g4b gantry | $5,355 | 9 | 153 | 55 | 3.4 | yes | yes |
| CH-07 | Ideal 12 in. aluminum cube, head on a closed riser (FT-1V) | $12,684 | 12 | 1130 | 109 | 2.1 | no | yes |
| CH-08 | Ideal 12x12x16 in. welded chamber, head on a riser | $11,310 | 50 | 100 | est. > 77 | 4.5 | yes | yes |
| CH-09 | Lesker BX1616S box chamber, head on a riser | $13,034 | 42 | 100 | est. > 77 | 8.3 | yes | yes |
| CH-10 | LACO 18x20 in. pot, welded gantry | $11,030 | 35 | 30 | est. 65 | 10.1 | yes | yes |
| CH-11 | acrylic glovebox, g4b gantry | $6,066 | 14 | 5 | 55 | 7.6 | yes | no |
| CH-12 | stainless vacuum glovebox, welded gantry | $11,769 | 21 | 50 | est. 65 | 12.9 | yes | yes |
| CH-13 | 80/20 panel box, bolted bridge | $4,443 | 10 | 271 | 29 | 4.6 | yes | yes |
| CH-14 | outsourced sheet-metal tub, flat lid, g4b gantry | $5,539 | 10 | 372 | 55 | 3.0 | yes | yes |
| CH-15 | outsourced welded box, head on a riser | $5,851 | 21 | 372 | est. > 77 | 3.0 | yes | yes |
| CH-16 | Wiegmann 16x12x8, bolted plate portal, 3/8 in. aluminum walls | $6,346 | 9 | 345 | 85 | 3.1 | yes | yes |
| CH-17 | Wiegmann 20x16x10 standing upright, head on a riser on its top | $4,087 | 10 | 176 | 60 | 6.2 | yes | yes |
| CH-18 | Wiegmann 16x12x8, bolted plate portal, 1/4 in. steel walls | $5,668 | 9 | 345 | 86 | 3.1 | yes | yes |

## For the optimizer: the changes as levels

The front's design space treats the head mount as a `frame` level and the chamber as a `box` or a `cube`. The rows
of [`options.csv`](options.csv) below map onto those levels as differences from FT-1's braced box (CH-02) or from
the box swap (CH-04). Each difference is all-in, in the same low / expected / high form, and comes from the same CSV.

| Change | Rows | Cost difference, USD | Lead, days (low / exp / high) | BYU hours | First mode, full head |
|---|---|---|---|---|---|
| Swap the Saginaw for the Wiegmann 16x12x8 with 4 clamps | CH-04 − CH-02 | −30 / −65 / +28 | 4 / 9 / 21, the same | −0.5 | unchanged; the seal goes from 85 to 345 mbar |
| Replace the gantry with the plate portal, 3/8 in. aluminum walls (frame level `portal`) | CH-16 − CH-04 | +996 / +931 / +1,263 | 4 / 9 / 21, the same (the plates arrive in 3 days at the earliest) | +3.5 | 55.4 → 85.3 Hz at middle joints; 60.5 if both legs of every angle are joints |
| The same with 1/4 in. steel walls (frame level `portal_steel`) | CH-18 − CH-04 | +302 / +254 / +546 | 4 / 9 / 21 | +4.0 | 55.4 → 86.3 Hz; 58.4 if both legs are joints |
| Box swap and aluminum portal together | CH-16 − CH-02 | +966 / +866 / +1,291 | 4 / 9 / 21 | +3.0 | 55.4 → 85.3 Hz |
| Box swap and steel portal together | CH-18 − CH-02 | +272 / +189 / +574 | 4 / 9 / 21 | +3.5 | 55.4 → 86.3 Hz |
| Weld the g4b gantry (frame level `welded`, as the front already has it) | CH-03 − CH-02 | +451 / +1,150 / +2,385 | 10 / 18 / 30 (weld shop, an estimate) | −4.0 | 55.4 → 74.7 Hz, an upper bound |

The portal also needs the bench items behind the box moved beside it, and one hole in its back wall for exhaust line
2 ([`out/fit_checks.md`](out/fit_checks.md)). Its first mode is a simulation with the repo's joint model. The
welded gantry's is the same model with rigid joints.

## How the numbers were made

Every number in [`options.csv`](options.csv) comes from one of the sources below. Each row's `status` column says what
kind of source its metrics rest on.

| Metric | Script and output | Method | Status |
|---|---|---|---|
| Safety | [`sim/safety_check.py`](sim/safety_check.py) → [`out/safety_check.md`](out/safety_check.md) | The safety run's [`gate.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-safety-20261212/desktop-lpbf/pareto/safety/gate.py) (branch `claude/pareto-safety-20261212`, version 1.7, read at run time). Each option is the gate's passing baseline with this area's changes: enclosure type, walls, panels and their switches, windows and gas volume. | gate 1.7 |
| Seal limit (mbar) | [`sim/lid_fea.py`](sim/lid_fea.py), [`sim/lid_cases.json`](sim/lid_cases.json) → [`out/lid_fea.md`](out/lid_fea.md) | CalculiX 2.21. The lid or door is modeled as S4 shells, including its return flanges and window ring. The gasket is a line of springs; clamps and hinges are held patches. A closing case (the clamps pull the door down by the gasket's squeeze) and a 10 mbar case are superposed. The limit is the pressure at which some point of the gasket line reaches zero compression. That limit is then capped where the most loaded clamp reaches its allowable load ([`sim/options.py`](sim/options.py), `CLAMP_ALLOW_N`). The criterion is 1.5 × the +20 mbar relief setting, so 30 mbar. | simulation; clamp ratings are estimates except the DESTACO 207-U's |
| Purge time and argon | [`sim/purge0d.py`](sim/purge0d.py), [`sim/purge_inputs.json`](sim/purge_inputs.json) → [`out/purge0d.md`](out/purge0d.md) | t = k·V/Q·ln(209,500/x) at 20 L/min. k comes from the repo's buoyant purge CFD ([`cfd.json`](../../fast-track/analysis/out/cfd/cfd.json)): 0.483 for the Saginaw box and 0.356 for the cube. For the high end k is 1 (perfect mixing), or 2 for a cluttered glovebox. The leak floor is scaled by seal length from [`o2_budget.py`](../../fast-track/analysis/cfd/o2_budget.py). | simulation for the Saginaw box and the cube (the CFD's own geometry); estimate for the rest |
| Head-mount first mode (Hz) | [`sim/frame_fea.py`](sim/frame_fea.py) → [`out/frame_fea.md`](out/frame_fea.md). FT-1's gantries come from the repo's [`configurations/README.md`](../../fast-track/analysis/out/configurations/README.md) §4. | The repo's own bolted-joint model, [`ft_joints.py`](../../fast-track/analysis/fea/ft_joints.py), imported unchanged. Each member is meshed on its own (gmsh, C3D10). Each contact zone becomes a pair of rigid patches joined by three translational and three rotational springs. For the portal, each angle can be its own member (`geo_plate_portal`'s `brackets`, `edges` and `one_leg`). The head (5.8 kg) and lens (1.34 kg) are one rigid body with inertia. "Full head" adds the other 3.23 kg the mount carries, for 10.37 kg. The joint cases are the repo's (soft, middle and stiff: 1, 3 and 10 kN·m/rad with 10, 20 and 50 kN/mm), plus "plate edge" (30 kN·m/rad and 100 kN/mm, an estimate) and rigid. The bench is held. | simulation |
| Fit, beam clearance and lid swing | [`sim/fit_checks.py`](sim/fit_checks.py) → [`out/fit_checks.md`](out/fit_checks.md) | FT-1's own CAD model (`ft_model.build('FT-1')`, which draws the Saginaw from Saginaw's STEP), with parts swapped for the option's. Then the three checks of [`ft_checks.py`](../../fast-track/cad/ft_checks.py): an OCC common volume over 0.5 mm³ counts as a clash, the beam cone is `ft_model.beam_cone`, and the lid's swing is an FCL sweep. The Wiegmann boxes come from the maker's STEP files (AutomationDirect's public download). Those files stay in `/tmp` and are not committed. | simulation (CAD) |
| Cost and lead | [`sim/options.py`](sim/options.py) | Each cost item names its source: a vendor page or instant price with the UTC time it was read, a row of the fast track's [`parts.csv`](../../fast-track/parts.csv) or [`quotes.csv`](../../fast-track/quotes/quotes.csv), or an estimate. Totals add shipping (an estimate unless the listing shows it) and Provo's 7.45 % sales tax (from [`lean/README.md`](../../fast-track/lean/README.md)). Leads are calendar days to BYU, from the stock or lead-time text read. | quote where read; estimate otherwise |
| Joint and bench stiffness in the literature | [`edison/joint-stiffness/`](edison/joint-stiffness/) ([`answer.md`](edison/joint-stiffness/answer.md), [`references.txt`](edison/joint-stiffness/references.txt)) | One Edison literature query, used as a check on the joint cases. The whole trajectory is committed. | literature |

## Limits

- **The bench is held rigid in every head-mount model,** as it is in the repo's gantry model. A lab bench has modes
  of its own, and Edison's search found no measured values for one: the published numbers are for optical tables
  (2–4 Hz on their isolators, about 200 Hz for the top's bending). Every option here, the baseline included, needs a
  tap test on its real bench before the 60 Hz criterion can be trusted.
- **The joint stiffnesses set the answer for every bolted mount, and none is measured for these parts.** The repo's
  soft, middle and stiff cases are estimates for single 80/20 brackets, from Huth's fastener formula
  ([`struct.md`](../../fast-track/analysis/out/fea/struct.md)). Published tests point both ways:
  - Small T-slot joints measured softer. A 20 mm profile on hidden corner brackets gave about 0.15–0.64 kN·m/rad
    (Kopets et al. 2022, [doi:10.3390/app12094514](https://doi.org/10.3390/app12094514)).
  - Tap-tested profile frames came in 0–16 % under bonded models (Güler and Karagülle 2016,
    [doi:10.1590/1679-78252755](https://doi.org/10.1590/1679-78252755)).
  - M10 bolts in an aluminum channel measured 20–32 kN/mm (Macillo 2013,
    [doi:10.6092/unina/fedoa/9444](https://doi.org/10.6092/unina/fedoa/9444), found by Edison), in the middle to
    stiff range.

  The "plate edge" case for plates bolted face to face with M6–M8 screws is an estimate.
- **The joint model joins each pair of touching members at one point.** A single spring set at the centroid of the
  contact zone stands for the whole contact. A long bolted edge therefore resists rocking in its own plane through
  that one rotational spring, which understates it.
  - **At the portal's feet,** one joint per wall gave 5–24 Hz. Three or five foot angles per wall, each a member
    of its own, gave the values reported here; CH-16 and CH-18 have five. Holding the feet bounds them from above:
    152 Hz at soft joints with the full head, for the closed portal with 1/2 in. walls.
  - **The portal's angles are each modeled, but not how soft one is.** One spring set an angle, the convention of
    the repo's gantry model, gives CH-16 85.3 Hz at middle joints. A spring set on each leg, the two in series,
    gives 60.5 Hz. One spring set an edge, at its centroid, gives 75.5 Hz. None is measured for a 2 × 2 × 1/4 in.
    angle on M6–M8 screws in 3/8 in. aluminum.
  - **The springs don't depend on the plates' thickness.** CH-16's 3/8 in. aluminum walls and CH-18's 1/4 in. steel
    walls get the same springs as 1/2 in. walls, though a thinner plate's bolted joint is softer. Their small lead
    over the 1/2 in. walls in the model is within that error.
- **One portal run returned a 0 Hz mode** (open portal, soft joints, full head). It sat at a wall corner with 17 % of
  the head's motion, and the same model with the lighter head didn't show it, so it was taken as a solver artifact
  and dropped. The next mode, 22.5 Hz, matches the lighter head's 24.2 Hz.
- **The fit checks cover FT-1's layout only.**
  - The portal check removed FT-1's whole gantry, base rails included. CH-16 keeps the rails, shortened to 450 mm
    between the walls. That is costed but not drawn, and neither are the portal's foot and edge angles.
  - The upright box (CH-17) and the vacuum chambers have no CAD check. Their bed fit comes from the makers' drawings
    and STEP sizes.
- **The seal model is conservative.**
  - Checked against the repo's `ft_struct` 4a on the same door, it reads about 25 % low on well-clamped doors, and
    much lower on the one-latch door.
  - The return depth and gauge of the Wiegmann and Hammond doors are assumed (15 mm, 14 ga), not read from the
    makers' drawings.
  - Clamp and latch ratings are estimates, except the DESTACO 207-U's.
- **The upright box's 1.9 mm walls are modeled as 3.8 mm solids,** because second-order tetrahedra through a 1.9 mm
  wall need a mesh too fine to run here. Two runs bracket the real wall. One keeps the membrane stiffness and
  overstates bending 4×. The other keeps the bending and understates the membrane 4×.
- **Purge times other than the Saginaw box's and the cube's come from a 0-D model.** Its mixing constant was
  calibrated on those two CFD runs and carried over to other shapes. The ports matter more than the shape: the same
  box's CFD with the inlet nozzle aimed into the collector took 33 min, not 3. Gloveboxes, with gloves and clutter inside, get a
  wider high end (k = 2).
- **Only the portal plates have a live sheet-metal price.** SendCutSend's instant pricing (no login, no cart) gave,
  on 2026-12-12 and without screw holes, $1,687 for CH-16's five plates, $1,016 for CH-18's and $2,248 for the
  first, all-1/2 in. set. The holes, the taps and the angles are estimates. OSH Cut prices only through a cart, and this run's rules exclude adding to carts. Xometry's instant
  quote needs a CAD upload in a browser session, which this run did not do. The other laser-cut parts (the tub,
  the riser, the flat lids) are scaled from the repo's OSH Cut quotes of 2026-12-11. The weldment prices and the
  weld shop's lead are estimates.
- **Vacuum chambers:**
  - Ideal Vacuum's port add-on prices load by script and could not be read.
  - Lesker's port drawings need a login, and this run did not sign in.
  - Lesker and LACO show no lead time.
- **The safety gate checks that a relief exists, not that the door holds it.** This study adds that check: the seal
  limit must be at least 1.5 × the +20 mbar relief setting (`seal_ok` in `function_metrics`).

## Files

| File | What it is |
|---|---|
| [`options.csv`](options.csv) | one row per architecture, in the shared Pareto format (`area = chamber`) |
| [`out/options_table.md`](out/options_table.md) | the same rows side by side |
| [`sim/options.py`](sim/options.py) | builds both; every cost item carries its source or an `estimate` label |
| [`sim/safety_check.py`](sim/safety_check.py), [`out/safety_check.md`](out/safety_check.md) | each option through the safety run's `gate.py` |
| [`sim/lid_fea.py`](sim/lid_fea.py), [`sim/lid_cases.json`](sim/lid_cases.json), [`out/lid_fea.md`](out/lid_fea.md) | the lid or door's seal limit (CalculiX shells on gasket springs, checked against the repo's `ft_struct` 4a) |
| [`sim/purge0d.py`](sim/purge0d.py), [`sim/purge_inputs.json`](sim/purge_inputs.json), [`out/purge0d.md`](out/purge0d.md) | purge time and argon (0-D, calibrated on the repo's purge CFD) |
| [`sim/frame_fea.py`](sim/frame_fea.py), [`out/frame_fea.md`](out/frame_fea.md), [`out/frame_fea.json`](out/frame_fea.json) | the head mount's first modes (CalculiX, with `ft_joints.py`'s bolted-joint springs) |
| [`sim/fit_checks.py`](sim/fit_checks.py), [`out/fit_checks.md`](out/fit_checks.md) | interference, beam cone and lid swing in FT-1's CAD model |
| [`cad/portal_plates.py`](cad/portal_plates.py), [`cad/out/`](cad/out/) | the portal's plates as flat DXFs (the files SendCutSend priced: the walls' outlines serve every wall thickness, and each thickness has its own head plate) and a STEP of the 1/2 in. portal in FT-1's frame; screw holes for the angles and the head's tapped holes are not drawn |
| [`edison/`](edison/) | the Edison literature query on joint and bench stiffness, every artifact |

To rerun (CadQuery, gmsh and CalculiX 2.21 in a venv, as the fast track's analysis uses):

```bash
python desktop-lpbf/pareto/chamber/sim/lid_fea.py            # out/lid_fea.*
python desktop-lpbf/pareto/chamber/sim/purge0d.py            # out/purge0d.*
python desktop-lpbf/pareto/chamber/sim/frame_fea.py portal_ft1_front5_al10_e3j 12 soft,middle,stiff   # one geometry a run
python -I desktop-lpbf/pareto/chamber/sim/fit_checks.py portal
python -I desktop-lpbf/pareto/chamber/sim/fit_checks.py wiegmann /tmp/.../SSN4161208.STEP
python desktop-lpbf/pareto/chamber/sim/safety_check.py       # needs origin/claude/pareto-safety-20261212
python desktop-lpbf/pareto/chamber/sim/options.py            # options.csv and out/options_table.md
python desktop-lpbf/pareto/chamber/cad/portal_plates.py       # cad/out/portal_*.dxf and portal_ft1.step
```
