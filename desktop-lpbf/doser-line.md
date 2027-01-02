# A powder doser laying a line for the blade, instead of the hopper

For [issue #347](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/347), written 2026-12-10 on PR #294's
branch. The question: could one of the lab's [powder-doser](https://github.com/vertical-cloud-lab/powder-doser)
augers, carried over the plate, lay one metered line of powder ahead of the blade, more evenly than FT-1T3's moving
hopper, and what would that take on FT-1 and on the full machine? Nothing here has been built. The scripts, inputs and
results are in [`analysis/doser-line/`](analysis/doser-line/). The sibling run, [issue #346](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/346),
simulates the hopper the same day; §5 compares the two.

## Short answer

- **A doser can lay an even line, but the rig's tube lays a lumpy one.** The rig's tube gives one ~200 mg surge a
  turn, and its line has a CV of 31 % at 5 mm (DEM, L1). The cord's heap levels even that, so the layer doesn't show
  the lumps, but feeding the plate then takes a dose of ~1.45 instead of 1.3 (H7, §2.5). A smaller **line tube** (Ø10
  bore, two starts, Ø2.5 exit) at 120 rpm lays 13–14 mg/mm at 20 mm/s, a surge every 5 mm. Once it runs, its line is
  even to the DEM's counting noise at 1 to 10 mm (L2–L4). It is the metering end of a stepped tube that holds ~100–150
  g, about half to three-quarters of a build.
- **It rides a fixed y bridge, not the carriage.** On FT-1T3's carriage, a tilted tube would hit the box's wall at the
  lasing park. Hung from a 1 kg load cell on a bridge over the plate's −x end, it lays a 52 mm line on the well
  block's margin, 19 mm ahead of the parked cord, in 2.6 s. It is weighed before and after each line (~1 % per layer)
  and trimmed for the next.
- **Only the ends are uneven.** From a primed tube, the flow takes about a turn to come up: a 7 mm start-up on the
  bridge's orientation (L4), and an 11 mm run-out from the afterflow. The bridge follows the start-up, and the tube
  stops 0.2 s early.
- **The cord's heap levels the line but barely mixes it.** The heap ahead of the cord evens out a lump in about its
  own length of travel per e-fold (12–24 mm lumps), yet its parcels wander only ~1.7 mm sideways in 120 mm, and 16 %
  of the line spills round the cord's ends (heap push, H0). At a dose of 1.3 the line as laid feeds 99.2 % of FT-1T3's
  blanks; with the start-up followed it feeds all of them. At ten times the contact stiffness the heap levels and
  mixes the same (H0b, H4).
- **The layer is the cord's.** One pass at an 80 µm gap gives packing 0.23, 68 % coverage and < 1 % holes for a
  free-flowing lot (Γ 0.2), but 0.13, 41 % and 18 % for a cohesive one (Γ 1). That is what the HSS blade gives at
  the same gap. The pile in front of the cord moves it by a few percent, the gap by more: 55 % coverage at 60 µm,
  82 % at 100 µm (real-size strips S1–S8).
- **Against the hopper.** #346 found FT-1T3's hopper lays ~25× a layer while its vibrator runs, and proposes pulsing
  and braking the vibrator, which lays 1.2–1.8× the steady need for $0–10. That closes most of the dose gap. Only the
  doser line weighs every layer, and only it can lay several powders across the plate: three alloys a build on FT-1T3,
  with coupons from each blank's middle ~8 mm.
- **Recommendation.** For FT-1, the doser line on its bridge (~$1,000), once a bench day has proved the line tube.
  MK-28's hopper, pulsed and braked, is the fallback and feeds the first builds. For the full machine, a doser line
  with smaller tubes in place of the fluted roller (§4.5).

Nothing here has been built or weighed. The DEM is coarse-grained ×11, dry in the tube and the heap (cohesive in the
real-size strip), and over-predicts the rig tube's measured rate by a quarter. Its heap push loses a third of the
heap's parcels under the cord's foot, so its mixing and spill numbers are for the parcels that stay; with a 0.3 mm
gap it loses none and mixes the same (H5, §2.4).

## 1. The concept

### 1.1 Which doser

powder-doser's doser is one printed tube that is both the reservoir and the screw: a flight inside a tube that turns
about its own tilted axis, with a solid core ending in a cone at a small exit. On the rig, AlSi10Mg came out at
231 mg per revolution at 22.5° and 60 rpm, in one surge of about 200 mg per turn, and the mass per turn falls as
rpm^−0.35 (the project page's Table 1 and Fig. 6; PR #166). Its LIGGGHTS twin (PR #180) gave 105 mg/rev of salt
against 105 ± 11 measured.

A line is a different job from a dose into a cup. The cup only cares about the total; the line cares about how the
mass is spread along it. One surge per turn becomes one lump on the line every v/f millimeters, and the spacing is set
by the line's mass per mm and the mass per turn, not by the speed: λ = (mg/rev) / (mg/mm × starts). FT-1T3 needs about
13 mg/mm (§1.4), so the rig's tube would put a lump every ~18 mm at 60 rpm (14 mm at 120 rpm), a third of a 52 mm
line apart. The heap in front of the cord does even that out (§2.4), but at a cost in powder: ~1.45 of the steady
need instead of 1.3 for the same plate (§2.5).

So the line needs a smaller tube that gives less per turn, with two starts so each turn gives two smaller surges: the
**line tube**, a Ø10 bore with a Ø4 core, a 5 mm pitch, two 1.2 mm flights, and a Ø2.5 exit at the tip of a 6 mm
funnel (Ø8.6 at its top). Its DEM (§2.1) gives 133 mg/rev at 120 rpm once the funnel has filled (from empty it takes
four to five turns to get there), so 13.1 mg/mm comes out at 20 mm/s with a surge every 5 mm, and a 52 mm line takes
2.6 s. The Ø2.5 exit is ~70 D50 of the real powder across, against ~30 D50 for the rig's 1.07 mm annulus, which runs
AlSi10Mg today.

A Ø10 tube holds too little for a build (one FT-1T3 build at 40 µm is 187 g), so it is the metering end of a
**stepped tube**: 56 mm of Ø10 bore (2-start flight) from the exit, a 12 mm cone, then a Ø32 × 100 mm reservoir
section with a single flight that feeds the metering section, the whole tube turning on two bearings, driven by a
NEMA 11 through powder-doser's 44/20 gear. At the bulk packing (0.55) the reservoir section holds ~95 g at 100 mm
long and 142 g at 150 mm, and the metering section another ~5 g.

<img src="analysis/doser-line/out/cad_line_tube.png" alt="The line tube's metering section, half section" width="300">

*The line tube's metering section as a solid ([`cad/line_tube_cad.py`](analysis/doser-line/cad/line_tube_cad.py),
STEP and STL in [`cad/out/`](analysis/doser-line/cad/out/)), drawn from the geometry every line-tube DEM case ran: half
section, exit at the bottom, 64 mm tall with an 8 mm plain collar at the top. Its wall is 1.5 mm (Ø13) for a printed
bench part; on the machine it is a Ø11 × 0.5 stainless sleeve with the flights and core printed as an insert. Whether
the flights print cleanly inside the Ø10 bore is untested.*

### 1.2 Where it rides: a y-axis bridge, not the carriage

The issue suggested a gantry or the recoater's own carriage. The carriage looked simplest, and it is how the first
CAD was drawn, but it does not fit FT-1T3's box:

- the tube has to rise from its exit (22.5° is where the rig and the DEM are calibrated), and on the carriage it goes
  wherever the cord goes. At the lasing park the carriage's center is at x +76.5, so the stepped tube's far end would
  be at x ≈ 252, against the box's inner wall at x ≈ 173 (`ft_model.py`: `deck_c`, `box_in`);
- even a stroke that ends at the overflow puts it at ~240. Only a bare Ø10 tube ≤ 107 mm long fits on the carriage,
  which holds ~9 g (13 layers at 40 µm), so it would need a refill station and to lase with the carriage at −64;
- while the cord spreads, a doser on the carriage rides 19 mm ahead of it, its funnel 3 mm above the heap it laid.

So the doser hangs from a fixed **y-axis bridge** over the plate's −x end: a lead-screw slide on a post at the box's
front wall, cantilevered 146 mm to y +34, at z 64–74 above the plate. The doser hangs under its carriage from a 1 kg
single-point load cell. The carriage arm then carries only the cord: the doser line **replaces the hopper (MK-28)**,
and the cord gets its own clamp bracket where MK-28c holds it today, 17 mm behind the carriage's center.

![Concept CAD, laying the line](analysis/doser-line/out/cad_doser_line_iso.png)

*Concept CAD ([`cad/doser_line_cad.py`](analysis/doser-line/cad/doser_line_cad.py), STEP in
[`cad/out/`](analysis/doser-line/cad/out/)): the stepped tube on the bridge, laying the line on the well block's
margin while the carriage is parked to dose. FT-1T3's plate, well block, MK-27 gas nozzle and collector are drawn from
`ft_model.py`'s numbers; the arm is simplified.*

![Parked](analysis/doser-line/out/cad_doser_line_parked.png)

*Between lines the doser parks at y −82, in front of the gas nozzle, out of the scanned beam (yellow, the pyramid
from the plate to the scan head, cut at the cover slide) and the carriage's sweep.*

The sequence per layer becomes: scan; return the cord over the scanned layer to the dosing park (x −64 for the
carriage's center, so the cord is at −81); lower the plate; weigh the doser; run the bridge to y −26, lay the line to
y +26 while turning the tube; stop the tube and run back to y −82; weigh again; spread forward to +76.5 (the cord
1.5 mm into the overflow slot). The bridge's moves add ~2 s and the line 2.6 s, both inside the 54–108 s layer
FT-1T3's thermal model asks for at +10 K (README §3).

The CAD checks the clearances at both ends of the line and parked
([`out/cad_clearances.json`](analysis/doser-line/out/cad_clearances.json)):

| between | gap (mm) |
|---|---|
| the tube and MK-27's nozzle face (y −26) and collector face (y +26) | 1.0 |
| the tube and the well block's top | 2.2 |
| the hanger and the carriage arm's face | 2.0 |
| the doser and the cord clamp / cord | 14.2 / 17.5 |
| the parked doser and the carriage's whole sweep (arm, clamp, cord, −64 to +76.5) | 4.0 |
| the parked doser and the scanned beam | 9.4 |
| the parked doser and the box's front wall | 8.0 |
| the bridge's slide and the scanned beam | 5.9 |
| the doser's far end and the box's +x wall | 62 |

The 1 mm at the gas bodies is what sets the line at 52 mm: MK-27's nozzle and collector faces are 65 mm apart, so a
Ø11 tube (a 0.5 mm wall round the Ø10 bore) can reach y ±26 with 1 mm to spare. The plate is 51 mm wide and the
blanks span |y| ≤ 22.5, so 52 mm covers them with 3.5 mm a side.

Two things the bridge gets in the way of, for the build to settle: the parked doser and its cradle sit in the path of
the raking light MON3 (from −y at 30°, over the nozzle), and the bridge's slide crosses the layer camera's (MON1, at
x −95 in the roof) view of a strip of the plate's −x end. MON3 could move (beside MON2 on the −x wall, or higher on
the front wall), or the bridge could get a short x-axis to park the doser at the front-left corner, clear of both
lights and the camera.

### 1.3 How far ahead of the blade

The line goes on the well block's margin at x −62, 6 mm before the plate and 19 mm ahead of the parked cord, so the
ridge (~7.5 mm wide on the bridge, §2.2) sits wholly on the block and the cord is moving at speed before it reaches it
(the X-LSM150B reaches 40 mm/s in 0.8 mm at 1,000 mm/s²). The lead only has to clear the cord's clamp (14 mm, above)
and keep the heap off the plate; 9 mm, as first drawn, would put the heap over the blanks' first 4 mm.

### 1.4 Line rate and the overdose margin

[`line_budget.py`](analysis/doser-line/line_budget.py) ([`out/budget.md`](analysis/doser-line/out/budget.md)) works
the dose per layer two ways: the repo's `budgets.py` convention (plate area × t × ρ × 0.5, then × 1.8), and the steady
state, in which the gap over a part settles at t/φ so a part takes its full density each layer and the loose powder
around it 0.5 of it. FT-1T3's three blanks cover 71 % of the plate, so its steady need is 1.7× the repo's per-layer
figure, and the repo's 1.8 dose is only 1.05× the steady need: no margin at all once the blanks are a few layers
tall.

| bed | line (mm) | t (µm) | need, steady (g) | line at D 1.3 (g) | mg/mm at D 1.2 / 1.3 / 1.5 |
|---|---|---|---|---|---|
| FT-1T3 | 52 | 30 | 0.393 | 0.510 | 9.1 / 9.8 / 11.3 |
| FT-1T3 | 52 | 40 | 0.524 | 0.681 | 12.1 / 13.1 / 15.1 |
| FT-1T3 | 52 | 50 | 0.654 | 0.851 | 15.1 / 16.4 / 18.9 |
| FT-1 Ø40 | 44 | 40 | 0.086 | 0.112 | 2.4 / 2.5 / 2.9 |
| S25 | 45 | 40 | 0.035 | 0.045 | 0.9 / 1.0 / 1.2 |
| M50 | 70 | 40 | 0.140 | 0.181 | 2.4 / 2.6 / 3.0 |
| L75 | 95 | 40 | 0.314 | 0.409 | 4.0 / 4.3 / 5.0 |

The dose factor D has to cover what the line's unevenness takes away: the heap's weakest stretch, after the cord has
mixed it sideways, still has to feed its strip of the layer to the end of the stroke, and some powder is lost past the
cord's ends. With 10 % lost and the weakest stretch at mean − z·CV, D = 1.1 / (1 − z·CV):

| line CV at the heap's mixing length | D (z = 2) | D (z = 3) |
|---|---|---|
| 0.02 | 1.15 | 1.17 |
| 0.05 | 1.22 | 1.29 |
| 0.10 | 1.38 | 1.57 |
| 0.15 | 1.57 | 2.00 |
| 0.20 | 1.83 | 2.75 |

So a line even to 5 % lets FT-1T3 dose at 1.3, and every 5 % of CV costs about 0.15–0.3 of dose. The DEM (§2) gives
the line's CV and the mixing; the plate map (§2.5) checks D 1.3 against the whole plate. It holds: the heap push
spills 16 % round the cord's ends rather than 10 %, but a line laid at 1.3 still feeds 99.2 % of the blanks as
laid, and all of them once the bridge follows the start-up. The rule above ignores the heap's leveling, so it
overstates what a lumpy line costs: the rig tube's line (CV 31 % at 5 mm) needs ~1.45, not 2–3 (§2.5).

### 1.5 Auger speed against traverse speed

The tube's rpm sets the mass per second and the bridge's speed turns it into mass per mm: v = (mg/rev × rpm/60) /
(mg/mm). For FT-1T3 at 13.1 mg/mm:

| tube | rpm | mg/rev | bridge (mm/s) | surge every (mm) | 52 mm line (s) |
|---|---|---|---|---|---|
| rig tube, 1 start | 60 | 231 | 17.6 | 17.6 | 2.9 |
| rig tube, 1 start | 120 | 181 | 27.7 | 13.8 | 1.9 |
| line tube, 2 starts | 30 | 216 | 8.3 | 8.3 | 6.3 |
| line tube, 2 starts | 60 | 170 | 13.0 | 6.5 | 4.0 |
| line tube, 2 starts | 90 | 147 | 16.9 | 5.6 | 3.1 |
| line tube, 2 starts | 120 | 133 | 20.3 | 5.1 | 2.6 |

Faster turning shortens the line but barely changes the surge spacing (mg/rev only falls as rpm^−0.35). Avoid 50–70
rpm on the bridge: the 44-tooth gear's mesh frequency (44 Hz at 60 rpm) sits on the doser's 38 Hz mode on the load
cell (§2.6). The bridge's acceleration hardly matters. From a primed tube the flow takes about one turn (0.5 s) to
come up, so the bridge holds until the flow starts and then follows it, and the tube stops ~0.2 s before the line's
end so that the afterflow lays the run-out (§2.2). The line's ends, y ±26, are outside the blanks (|y| ≤ 22.5).

### 1.6 Closing the loop on mass

A 1 kg single-point load cell between the bridge's carriage and the doser weighs the whole doser (0.55 kg with
~140 g of powder) before and after each line, with the bridge stopped. With a NAU7802 at 10 samples/s (15 mg RMS per
reading, typical for a 1 kg cell), and the 0.55–0.67 s the MuJoCo model takes to settle to 5 mg after a move:

| readings averaged each side | time (s) | σ of the dose (mg) | σ / dose (681 mg) |
|---|---|---|---|
| 5 | 2.4 | 9.5 | 1.4 % |
| 10 | 3.4 | 6.7 | 1.0 % |
| 20 | 5.4 | 4.7 | 0.7 % |

So each layer's dose is known to about 1 %, and the next line's rpm or speed is trimmed from it (loss in weight, one
step per layer). Zero drift (~10 mg/K) cancels in a pair taken ~10 s apart. That is a closed loop the hopper can't
have: the full machine's 3 kg cell under its reservoir dock "cannot resolve one 0.04–0.33 g dose" (`modules.md` §3),
and FT-1T3's hopper isn't weighed at all. Weighing *during* the line is not useful: the tube's own turning shakes the
cell by ±1.7–3.7 g peak to peak (gear mesh and step ripple), far more than the 266 mg/s flow.

How well the per-layer trim holds a build is in [`closed_loop.py`](analysis/doser-line/closed_loop.py)
([`out/closed_loop.png`](analysis/doser-line/out/closed_loop.png)): 275 layers of FT-1T3 at 40 µm, 681 mg a line,
with assumed (not yet measured) faults: mg/rev falling 10 % as the reservoir empties and recovering at a refill,
±4 % slow wander, 10 % scatter per turn (so 4.4 % per 5.1-turn line, pessimistic against the DEM's 2–3 %) and a bench
calibration 5 % off. Run open loop on that calibration, the lines are 8.8 % RMS off target and the worst of 200 builds
falls to 0.93 of the layer's steady need: a short-fed layer. Updating mg/rev from each line's weighing (gain 0.3)
holds them to 4.7 % RMS, with the worst line still 1.03× the need at D 1.3. Paying back each line's shortfall in the
next does worse (7.1 %), because it feeds the per-line scatter back in.

![Closed loop](analysis/doser-line/out/closed_loop.png)

### 1.7 Size, heat, refill and argon

- **Size and mass:** the stepped tube is ~180 mm along its axis, Ø32 at its widest (Ø48 at the gear); doser, motor,
  cradle and powder ~0.55 kg. The bridge's slide carries it 146 mm from its post.
- **Heat:** the doser is over the 200 °C plate only while it lays the line and crosses back, ~5 s of each layer.
  Radiation from the plate to the tube's underside is 0.26 W for a bare metal tube (ε 0.1) and 1.4 W for a polymer one
  (ε 0.9), so its mean temperature rises 0.2–0.9 K over the box air (39 °C with the fan) and 0.02–0.2 K per pass. The
  doser can be printed in a high-temperature polymer (PA-CF or PC) like powder-doser's, with a stainless liner in the
  Ø10 bore for wear; the box air, not the plate, sets its temperature. The motor and load cell see the box air, inside
  the 0–50 °C the Zaber stages in the box are rated for; a load cell's compensated range is typically −10 to 40 °C,
  and its zero drift is what the before-and-after pair takes out.
- **Argon:** nothing changes: the doser has no seal to the outside, and the fill cap closes the tube. The bridge's
  post goes through the deck, not the wall.
- **Refill:** ~100 g (Ø32 × 100) to ~147 g (× 150) is 145–215 layers at 40 µm and D 1.3 on FT-1T3 (0.68 g a layer),
  against 275 layers (187 g) for an 11 mm build. So one refill in the middle of a long build, by hand through the door
  (with the box's purge after it), or a longer reservoir section (Ø32 × 200 holds ~190 g, just more than a build).
  The load cell reads the fill at every layer, so a low-powder stop costs nothing.

### 1.8 Changing alloy

The tube is the cartridge. A change of alloy is a change of tube: undo the fill cap's end and two bearing clips, lift
the tube out with its powder, drop in the next one, which was filled and weighed outside the box. Each tube is
calibrated (mg/rev at the line's rpm) once per powder, and the load cell's per-layer trim takes out what's left. Nothing
the old powder touched stays in the machine except the cord and the overflow, which are cleaned as they are today.
With the hopper, a change means emptying and cleaning a 125 cm³ sheet-metal box on the carriage.

### 1.9 The full machine

The full machine doses with a fixed metering base on the lid: a fluted roller along y under S / M / L wedge reservoirs
(38 / 97 / 233 cm³) for 45 / 70 / 95 mm dose lines (`modules.md` §3). A doser line takes the metering base's place: a
100 mm y-axis on the lid over the dose end, a tube per reservoir size, and the load cell under the doser instead of
under the dock. The mg/mm (1.0 / 2.6 / 4.3 for S25 / M50 / L75 at 40 µm and D 1.3) is 3–13× less than FT-1T3's, so
the line tube's 133 mg/rev would put a surge every 66 / 26 / 15 mm. They need a tube with less per turn: mg/rev
scales with the flight's pocket, (bore² − core²) × pitch, so a Ø6 bore, Ø2 core and 3 mm pitch gives ~30 mg/rev (a
surge every 15 / 5.8 / 3.5 mm with two starts), and a Ø5 bore, Ø2 core and 2.5 mm pitch with three starts ~16 mg/rev
(5.5 / 2.1 / 1.3 mm). Its exit would be ~Ø1.5, ~40 D50 of the real powder, more than the rig's 30 D50 annulus that
runs AlSi10Mg today. The reservoirs' NFC tags move to the tubes.

## 2. DEM of the line, from the auger to the layer

Four models, each answering what the one before can't hold:

| model | what it is | answers |
|---|---|---|
| the auger twin ([`dem/doser_dem.py`](analysis/doser-line/dem/doser_dem.py)) | powder-doser's LIGGGHTS twin (PR #180: its geometry generator vendored, its contact model) with AlSi10Mg parcels ×11, the tube spinning; in `line` mode a deck moving under the exit at the bridge's speed | mg/rev and its pulses (§2.1); mass per mm along the line, CV, start-up and run-out (§2.2) |
| the heap push ([`dem/heap_push.py`](analysis/doser-line/dem/heap_push.py)) | the line the twin laid, as it landed, or a synthetic one with a sine, pushed at 40 mm/s by the 57 mm Ø3 cord at gap 0 (H0, H0b, H1, H4, H6), or with a 0.3 mm gap so it lays a layer (H3, H5, H7) | how far the cord mixes the heap sideways (D_y), how much spills past its ends, and how far two powders laid side by side blur (§2.4) |
| the cord strip ([`dem/spread_cord.py`](analysis/doser-line/dem/spread_cord.py)) | the repo's real-size spreading strip (`analysis/powder/dem_spread.py`: 20–63 µm in six bins, 0.4 mm wide, periodic) with its blade swapped for the Ø3 silicone cord | packing, coverage and holes in the layer under the cord, and what a short-fed stretch does (§2.3) |
| the plate map ([`plate_map.py`](analysis/doser-line/plate_map.py)) | the heap along the cord, consumed row by row as the layer is laid (part at full density, loose powder at 0.5), mixing sideways with the DEM's D_y, lost past the cord's ends | thickness and feed map over the whole plate, and the dose factor that feeds it (§2.5) |

### 2.1 Powder model and the auger's outflow

The contact model is the twin's: Hertz–Mindlin with tangential history, EPSD2 rolling resistance (μ_r 0.1) and the
softened modulus (0.2 MPa), with AlSi10Mg's density (2,680 kg/m³), e 0.6, μ 0.5 powder on powder, 0.4 on the tube
and 0.5 on the deck. The powder is the repo's AlSi10Mg (`powder-spreading.md`): log-normal, D50 36 µm, σ_ln 0.36,
cut to 20–63 µm, in three mass bins (26.2 / 36.9 / 51.8 µm, mass fractions 0.29 / 0.43 / 0.28), each parcel 11×
the real particle (0.29 / 0.41 / 0.57 mm). Coarse-graining by 11 is what lets a 21 mm tube with 18,000 parcels run
on one core: ~1.8 simulated seconds in 22 minutes. The runs here are dry (no cohesion); the rig's measured flow, which
the calibration matches, includes whatever cohesion the real powder has.

Coarse-graining has one trap here, at the exit. The rig's exit is an annulus 1.07 mm wide between the Ø3 hole and
the core's conical tip: ~30 real D50 across, but only 1.9–3.7 parcels, so parcels arch where the real powder doesn't.
Over its first 1.25 turns the twin as drawn (A1) gives 192 ± 42 mg/rev; with the tip cut 1 mm short (A2), which
opens the annulus to ~6 parcels, 236 ± 53. That first looked like a match for the 231 measured at 22.5° and 60 rpm,
but both runs are mostly start-up. Run longer, laying a line (L1, 3.5 turns), the A2 tube gives 187 mg in its first
turn and then **289 mg/rev** in turns 2 and 3: 25 % over the rig. So the twin, coarse-grained and dry, over-predicts
a running tube's rate by about a quarter. That matters little here, because every tube is calibrated by weighing
(§1.6), and what the line needs from the twin is the shape of the flow (the surges, the start-up, where the powder
lands), not its absolute rate. The line tube's exit is drawn ≥ 6 parcels across (Ø2.5 = 6 D50-parcels, ~70 real
D50), so it doesn't arch.

The line tube takes four to five turns from empty to fill its funnel; after that it runs at **133 mg/rev** at 120 rpm
(L2, turns 7–15; ~106 if the twin's quarter applies to it too), in two surges per turn.

Is that rate set by the parcel size? With parcels 8× the particle instead of 11× (M2: 2.7× as many parcels, 8.5 across
the exit) the tube fills a little faster, 38 mg in its first turn against 31, and then converges. Against the same run
at CG 11 (M3: no deck, 8 turns), M2 is 8 % higher in turn 4 (127 against 118 mg), 3 % in turn 5 and 2 % in turn 6 (133
against 131). So the rate converges in parcel size, and the start-up's shape, the part the line depends on, is the
same at both.

| case | tube | rpm | turns | first turn (mg) | running (mg/rev) | parcels across the exit |
|---|---|---|---|---|---|---|
| A1 | rig, as drawn (Ø21, tip in the Ø3 exit) | 60 | 1.25 | — | (192 ± 42 over the run) | 1.9–3.7 |
| A2 | rig, tip 1 mm short | 60 | 1.25 | 187 | (236 ± 53 over the run) | ~6 |
| L1 | A2, laying a line | 60 | 3.5 | 187 | **289** (rig: 231) | ~6 |
| M1 | line tube (Ø10, 2 starts, Ø2.5 exit), from empty | 120 | 2 | 30 | (50 ± 7: start-up only) | 6.2 |
| L2 | line tube, laying a line | 120 | 15.5 | 30 | **133** (turns 7–15) | 6.2 |
| M3 | line tube, no deck | 120 | 8 | 31 | 126–134 in turns 5–8 | 6.2 |
| M2 | line tube at CG 8 (refinement) | 120 | 6 | 38 | 127, 132, 133 in turns 4–6 (M3 at CG 11: 118, 128, 131) | 8.5 |

![Calibration](analysis/doser-line/out/dem_calibration.png)

*Mass out of the exit against revolutions, and the rate in 5 ms windows: the rig's one surge per turn (as the rig
shows), and the line tube's steadier, smaller flow filling its funnel over four to five turns, at CG 11 (M3) and CG 8
(M2).*

### 2.2 The line on the moving deck

In `line` mode the tube spins, fixed, over a horizontal deck that moves at the bridge's speed 5 mm under the exit (8 mm
for the rig tube); what lands on the deck is the line. In L1–L3 the deck runs across the tube's tilt; on the bridge
the tube tilts along the line (its raised end leads), which L4 reproduces.

| case | tube | rpm | deck (mm/s) | tube at the start | deck runs | line (mg/mm) | surge every (mm) | exit's pulse at the surge frequency | CV at 1 / 2 / 5 / 10 mm (counting noise out) | lowest 1 mm / mean | start-up / run-out (mm) | ridge width × height (mm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | rig (A2) | 60 | 17.6 | full | across the tilt | 14.9 | 17.6 | 81 % | 34 / 33 / 31 / 19 % | 0.54 | 4 / 10 | 9 × 1.5 |
| L2 | line tube | 120 | 8 | empty | across the tilt | 32.2 | 2.0 | 6.7 % | 0 / 2 / 2 / 0 % | 0.89 | 14 / 7 | 9 × 2.4 |
| L3 | line tube | 120 | 20 | primed | across the tilt | 14.2 | 5.0 | 5.4 % | 0 / 0 / 0 / 0 % (all within the noise) | 0.91 | 11 / 12 | 7 × 1.3 |
| L4 | line tube | 120 | 20 | primed | **along the tilt (the bridge)** | 14.2 | 5.0 | 7.2 % | 0 / 0 / 0 / 1 % (all within the noise) | 0.84 | 7 / 11 | 7.5 × 1.3 |

*Ridge width: the 5th to 95th percentile of the landed powder across the line. Counting noise: each 1 mm of the
twin's line holds 200–460 parcels (4.7–7 %); the real powder has 1,331× as many particles, so its own counting noise is
nil. The CV with it taken out is the twin's estimate of the real line's.*

![L1 and L2](analysis/doser-line/out/dem_line_L1_rig_line_L2_micro_line.png)

*The rig tube's line (L1, top) and the line tube's from empty (L2, bottom): mass per mm along the line, its spectrum
over the steady stretch (shaded), and the ridge's cross-section.*

The rig tube lays exactly what its flow is: one surge a turn, 81 % amplitude at the exit, 45 % of it still there in
the line after the powder has landed and slumped. That is an effective blur of σ ≈ 3 mm along the line
([`dem/cv_lambda.py`](analysis/doser-line/dem/cv_lambda.py)), too little against a 17.6 mm spacing: troughs at half
the peaks, CV 31 % at 5 mm and 19 % at 10 mm. §1.4's rule would ask a dose factor of 2–3 for that; the heap's
leveling brings it down to ~1.45 (§2.4, §2.5).

The line tube's flow hardly pulses. Two starts, a small funnel and a Ø2.5 exit make a steady trickle, 6.7 % amplitude
at its surge frequency once the funnel has filled, and its line (L2) is even to the twin's counting noise: what is
left once the noise is taken out is 2 % at 2–5 mm and nothing at 10 mm. What it does have is a slow start from empty:
the funnel fills over four to five turns, 14 mm of line at 8 mm/s before it reaches 80 % of the mean. That is why
every line after a build's first starts from a primed tube (L3, L4: six turns, a 1 s stop, then the line). When the
tube stops, ~46 mg more falls over the next 0.5 s (7 % of a line), so the tube is stopped ~0.2 s before the line's end
and the bridge carries on.

The primed restart (L3) answers how a real line starts. After six turns, a 1 s stop and a restart, the tube gives 99
mg in its first turn and then 136–146 mg/rev, 143 on average against 130–137 in L2's later turns. That is not L2's 2.4
mm ridge, laid at 8 mm/s, crowding the exit 5 mm above it: with no deck at all, M3 gives the same 126–134 by turns
5–8. A primed tube, its powder settled during the stop, probably just runs 5–10 % fuller. Even from a primed tube, the
flow takes about a turn to come up: the funnel drains ~46 mg while the tube is stopped, and the flights have to refill
it. On the line that is an 11 mm start-up, plus a 12 mm run-out at the far end from the afterflow; in between the line
is even to the twin's counting noise at every bin width, its lowest millimeter 0.91 of the mean.

![L1 to L4](analysis/doser-line/out/dem_line_L1_rig_line_L2_micro_line_L3_micro_primed_L4_micro_primed_along.png)

*The primed restarts (L3, and L4 with the tube tilted along the line as on the bridge, bottom): the lump at −20 mm is
the afterflow from the priming turns, carried on by the deck during the 1 s stop (in the machine it lands at the end
of the previous line); the line proper starts at 0.*

Two things follow. The start-up is the same every time from a primed tube, so the bridge can follow it: hold until
the flow starts, then match its speed to the flow over the first turn, and the line is as dense at its start as in
its middle. Without that, the start-up costs a short-fed corner at the far end of the stroke (§2.5). And the
afterflow is used rather than fought: the tube stops ~0.2 s before the line's end and the bridge carries on, so the
afterflow lays the run-out.

**Where each parcel lands** (E2). Matching every parcel that crossed the exit to where it ended up, against where the
deck's motion alone would put it, gives the line's own blur: the powder lands 2.0 mm behind the exit's track on
average, with a spread of 2.9 mm, the same all along the line. That is what sets how sharply the line can switch from
one powder to another: if the tube's powder changed from A to B at one instant, B's share of the line would be 41 %
1 mm into A's side, 21 % at 2 mm and 1 % at 4 mm, and A's share 26 / 19 / 12 % into B's (a tail of late-landing A);
10 % to 90 % takes 7.5 mm. In practice a switch is two tubes, one stopping and one starting, so each side also has its
own start-up and run-out; §2.4 adds the cord's mixing.

**On the bridge's own orientation (L4)** the line is a little better than across the tilt. With the tube tilted along
the line, its raised end leading, the parcels land 2.4 mm (s.d.) about the exit's track against 2.9 mm, and the ridge
sits centered under the exit (−3.9 to +3.6 mm) instead of 3 mm to one side. The start-up shortens from 11 to 7 mm,
and the run-out is 11 mm. The flow is the same as L3's (100 mg in the first turn, then 134–148 mg/rev, 48 mg of
afterflow), and between start-up and run-out the line is again even to the twin's counting noise at every bin width.
A powder switch blurs over 6.0 mm (10–90 %) instead of 7.5: the new powder's share 1, 2 and 4 mm into the old
powder's side is 31 %, 9 % and 0, and the old powder's share into the new side is 21 %, 14 % and 5 %. L4 is the case
the rest of the design reads from.

![Laying L4's line](analysis/doser-line/out/anim_lay_L4_micro_primed_along.gif)

*L4's line being laid (E4), replayed from each parcel's exit time and where it came to rest: the start-up over the
first turn, the steady line, and the afterflow's run-out after the tube stops at 80 mm.*

### 2.3 Under the cord: the real-size strip

The heap push says how much powder reaches each strip of the plate; the strip says what the cord makes of it.
[`dem/spread_cord.py`](analysis/doser-line/dem/spread_cord.py) is the repo's real-size strip
(`analysis/powder/dem_spread.py`, issue #260) with its blade swapped for the Ø3 cord:

- AlSi10Mg at 20–63 µm in six bins, cohesive (SJKR, Γ 0.2 or 1.0 mJ/m²), with the contacts softened to 0.5 MPa;
- a 0.4 mm wide strip, periodic across the cord, over a rough last layer;
- the cord moving 4.5 mm at 40 mm/s, with rubber's friction (0.8) against the powder.

The gap is 80 µm, where the gap over a part settles for 40 µm layers at 0.5 packing (t/φ, §1.4), with 60 and 100 µm
to bracket it. The pile in front of the cord is set against the layer: 1.8× it, as in the repo's blade runs; 0.7× for
a stretch the heap has short-fed; or 4× for a big pile like the as-drawn hopper's.

| case | gap (µm) | Γ (mJ/m²) | pile / layer | packing in the gap | solid laid (µm) | coverage | holes ≥ D50 | Sa (µm) |
|---|---|---|---|---|---|---|---|---|
| cord, S1 | 80 | 0.2 | 1.8 | 0.23 | 18.5 | 68 % | 0.7 % | 21 |
| cord, S3: short-fed | 80 | 0.2 | 0.7 | 0.22 | 17.6 | 65 % | 1.9 % | 22 |
| cord, S2: a big pile | 80 | 0.2 | 4.0 | 0.25 | 19.8 | 72 % | 0.4 % | 22 |
| cord, S5 | 60 | 0.2 | 1.8 | 0.22 | 13.9 | 55 % | 3.6 % | 20 |
| cord, S6 | 100 | 0.2 | 1.8 | 0.27 | 26.4 | 82 % | 0.1 % | 25 |
| cord, S4: cohesive | 80 | 1.0 | 1.8 | 0.13 | 11.5 | 41 % | 18 % | 24 |
| cord, S8: cohesive | 60 | 1.0 | 1.8 | 0.14 | 8.9 | 36 % | 19 % | 17 |
| cord, S7: cohesive | 100 | 1.0 | 1.8 | 0.14 | 15.2 | 49 % | 13 % | 33 |
| HSS blade (#260), for comparison | 60 / 100 | 0.2 | 1.8 | 0.20 / 0.24 | 12.1 / 23.6 | 51 / 77 % | 3.9 / 0.3 % | 18 / 25 |
| HSS blade (#260), cohesive | 60 / 100 | 1.0 | 1.8 | 0.12 / 0.11 | 7.7 / 11.2 | 31 / 38 % | 25 / 24 % | 17 / 26 |
| still cord (#346) | 40 | 1.0 | – | 0.22 | 12.1 | 44 % | 11 % | 21 |

The cord lays as well as the HSS blade at the same gap, or a little better: 55 against 51 % covered at 60 µm and 82
against 77 % at 100 µm, with its 80 µm between the blade's 60 and 100 in every measure, at either cohesion. Its 1.5 mm
radius, twice the blade's nose, makes no difference that the strip can see. One pass at 80 µm leaves a loose layer,
0.23 of the gap's volume, with a third of the plate bare between particles but almost no holes wider than D50. That is
the same for any feeder, since the layer is the cord's. A short-fed stretch at 0.7 is hardly worse, because one pass
takes only ~0.46 of a 0.5-packing layer's powder: what runs short first is the heap's supply over the stroke (§2.5),
not the pile at any one point. A pile 4× the layer, like the as-drawn hopper's, presses a little more into the gap
(packing 0.25, 72 % covered, S2). From 0.7× to 4×, the pile's size moves the layer by a few percent. What does matter
is cohesion. At Γ 1 mJ/m², the cohesive end of the repo's calibration and #346's base case, the same pass leaves
packing 0.13, 41 % coverage and 18 % of the plate in holes wider than D50 (S4), close to #346's still cord at 40 µm
(44 % and 11 %). A wider gap doesn't rescue a cohesive lot: at 60 and 100 µm it covers 36 and 49 %, with 19 and 13 %
in holes (S8, S7), against 55 and 82 % for the free-flowing lot. That is still a little more than the blade's 31 and
38 %. The cohesive powder goes down in clumps with bare plate between them. Which of the two the lab's lot is decides
the layer far more than the feeder does. #346's bench check 6 (Hall and Carney flow, a heap, tapped density) places
it.

![The cord's layer](analysis/doser-line/out/spread/cord_topview.png)

*Thickness maps of the layer behind the cord (gray: bare substrate), with gaps of 60, 80 and 100 µm at Γ 0.2 (S5,
S1, S6, top three) and at Γ 1 (S8, S4, S7, bottom three).*

![Side view](analysis/doser-line/out/spread/cord_sideview.png)

*The cord at the end of its 4.5 mm, with the pile ahead of it and the layer behind, for the same six cases.*

### 2.4 The heap push: sideways mixing, spill and two powders

[`dem/heap_push.py`](analysis/doser-line/dem/heap_push.py) takes a line as it landed and pushes it with the cord: a 57
mm Ø3 cylinder, meshed in 1 mm lengths. The cord starts 2 mm behind the line and pushes it 120 mm at 40 mm/s. Its gap
is 0 (except in H3, H5 and H7), so the heap keeps its mass: no layer is laid, and the run measures only what the push
does to the heap.
The lines:

- **H0, synthetic:** 13.1 mg/mm with a 50 % sine of 12 mm wavelength along y, its parcels on a lattice so none
  overlap. It measures how fast the heap levels a lump. H0b repeats it at 2 MPa, and H6 at a 24 mm wavelength.
- **H1 and H7:** the line the rig's tube laid (L1), with its surges 17.6 mm apart, at gap 0 and with a 0.3 mm gap.
- **H4 and H5:** the line that L4 laid, at gap 0 and with a 0.3 mm gap; H3 is L3's line with the gap.

What H0 shows:

- **The heap levels lumps fast.** The sine's amplitude falls from 0.5 as laid to 0.19 after the settle and the first
  4 mm, and to 0.04–0.07 after 15–20 mm of travel. That is an e-fold every ~10 mm at λ 12 mm (a leveling D of
  0.39 mm²/mm if read as diffusion), after which it stays at 3–6 %, the twin's floor. The line tube's own surges
  (λ 5 mm, nil in the line already) don't matter. The rig tube's real line levels the same way (H1: L1's line, its
  surges 17.6 mm apart at 45 %). Its lumps are 26 % where the blanks start (14 mm of travel) and 9 % 20 mm later,
  then stay at a 6–8 % floor: D 0.49 over the decay. A 24 mm sine (H6) falls from 0.38 to 0.10 over 40 mm of travel: D
  0.59. So the leveling is not quite diffusion: the fitted D rises with the wavelength (0.39, 0.49 and 0.59 mm²/mm at
  λ 12, 17.6 and 24 mm), and the e-fold length (9.5, 16 and 25 mm) grows as λ^1.4, close to one wavelength of travel
  per e-fold. The plate map's D 0.39 (§2.5) is the low end for lumps 12 mm and longer. Even the rig's lumpy line would
  even out on the plate, but its first ~20 mm of blanks would be fed from a heap still 10–25 % uneven.
- **Its parcels hardly mix.** Each parcel's own sideways wander grows as D ≈ 0.013 mm²/mm (σ ≈ 1.7 mm over the
  stroke). Split the line at y = 0 between two powders: 1 mm into the other side its share is 20–27 %, 2 mm in it is
  4–7 %, and 4 mm in there is none. That is set in the first 20 mm, as the cord gathers the line into a heap, and
  hardly grows after. With the splits in the 3 mm gaps between FT-1T3's blanks, the push puts ≤ 1.1 % of a neighbor's
  powder over a blank. The landing blur (§2.2) comes first and is larger.
- **The line's ends spill.** The line reaches y ±26 and the cord ±28.5. The heap's ends spread outward (the outer
  4 mm of the line drift 3–6 mm out over the stroke), and 110 mg, 16 % of the line, goes round the cord's ends, most
  of it in the first 40 mm. The heap ahead of the cord tapers over its outer ~10 mm. §1.4's dose factor assumed 10 %
  lost; the plate map (§2.5) takes the measured spread instead.
- **The twin's own fault.** At the softened modulus (0.2 MPa), the heap's weight wedges the smallest parcels between
  the cord and the floor and squeezes them through the floor. Over the stroke 44 % of the mass leaves the box this
  way (79 % of the smallest parcels, 1 % of the largest), most of it in the first 40 mm. The real powder can't go
  through the plate, though its fines do pass under a 40 µm gap into the layer. The numbers above are for the parcels
  that stay. With a 0.3 mm gap (H5, below) none are lost.

H4 pushes L4's own line 60 mm, at 2 MPa: ten times H0's contact stiffness. It loses as much (33 % by 60 mm, against
35 % in H0), so the loss is not the soft contact. At gap 0 the cord overruns parcels jammed at its foot and crushes them
through the floor, where the real cord would ride up over them or pass them into the layer. The parcels' sideways
wander is the same at both moduli (D 0.0136 against 0.0131 mm²/mm), so the mixing doesn't hinge on the modulus either.
L4's line, which the cord gathers without the lattice's rearranging, mixes even less than H0's. Split at y = 0 by
where its parcels landed, the other powder's share 1 mm in grows from nil to 11 % over 60 mm of travel, and 2 mm in
there is none. No blank carries more than 0.6 % of a neighbor's powder. The push adds far less blur than the landing
(6 mm, 10–90 %, §2.2). H0b repeats H0's sine at 2 MPa over 40 mm. It levels the same (D 0.37 against 0.39 mm²/mm,
down to a 3–4 % floor), its parcels wander the same over those 40 mm (D 0.0075 against H0's 0.0059 mm²/mm, from 10
to 40 mm of travel), and it splits two powders the same (23 % of the other powder 1 mm in, 4 % 2 mm in, none 4 mm
in). So the leveling, the mixing and the loss are all independent of the contact's stiffness.

**H5 gives the cord a gap** of 0.3 mm, about one parcel, on L4's line at 0.2 MPa, so the heap lays a layer instead of
jamming ([`dem/layer_map.py`](analysis/doser-line/dem/layer_map.py)). Nothing is lost through the floor, which
confirms that the third lost at gap 0 is the overrun, not the powder. At this coarse grain the gap passes ~0.2 mg/mm²,
two to four times what a real 40 µm layer takes, so the heap is used up by 60 mm of travel: read where the mass goes,
not how far it lasts. Across the plate the layer is even to the twin's counting noise (CV 9 % in 2 mm bins over the
blanks, against ~7.5 % noise), and thinner only past the blanks, where the line's ends taper and the heap runs out
first. 6 % of the mass goes past the cord's ends (16 % in H0, whose heap had the whole stroke to spread). Two powders
split at y = 0 by where they landed share the layer as they shared the heap: 10 % of the other powder 1 mm in, 3 % 2
mm in, none 4 mm in. The parcels in the layer sit 1.5 mm (s.d.) to the side of where they landed.

**H7 and H3 repeat H5** on the rig tube's line (L1) and on L3's. Neither loses anything. The rig line's surges, 45 %
of the mean in the line as laid, don't reach the layer: their amplitude in each 10–15 mm of the layer is 2–5 %, under
the twin's counting noise (5 %), from the first 10 mm on. A heap lays the gap's worth of powder wherever it has any,
so a lump in the heap matters only where the heap runs out, which the plate map follows (§2.5). The rig line's taller
heap spills more past the cord's ends (9 % of its mass, against 5–6 % for L3's and L4's lines) and mixes two powders
more (28 % of the other powder 1 mm in, 7 % 2 mm in, none 4 mm in). L3's layer thins at the end where its 11 mm
start-up was (CV 12 % across the plate in 2 mm bins, against 9 % for L4's), as its plate map has it.

![H0: a sine on the line, pushed](analysis/doser-line/out/anim_H0_sine.gif)

*H0 (E4): parcels colored by where they were laid along the line, the cord in red. The colors stay in their bands
while the heap's profile below flattens; the trails at y ±29 are the powder that went round the cord's ends.*

![E6](analysis/doser-line/out/dem_cv_lambda.png)

*Left: the line's pulsing at the surge spacing, at the exit and in the line, for each tube, with the line tube's model
(exit modulation × landing blur × the heap's leveling) after 0, 60 and 120 mm of push. Right: H0's sine as the cord
pushes it, at 0.2 MPa (H0) and at 2 MPa (H0b), the rig tube's surges in L1's line (H1), and a 24 mm sine (H6); the
dashed curves are the leveling fits, the dotted ones what the parcels' own diffusion alone would do.*

![H5: the layer behind the cord](analysis/doser-line/out/dem_layer_H5_gap.png)

*H5, L4's line pushed with a 0.3 mm gap: where each parcel came to rest, colored by the side of y = 0 it landed on
(left), and the layer's mass along the travel over the blanks (middle) and across the plate over the first 50 mm
(right, the blanks shaded). Gray lines: the blanks' edges; dashed: the cord's ends.*

### 2.5 The whole plate

[`plate_map.py`](analysis/doser-line/plate_map.py) runs the heap over the plate. The line at x −62 becomes the heap
along the cord, and each 1 mm of travel lays the layer from it: 0.5 packing on bare plate, full density over the blanks
once they are built, at 40 µm. The heap levels sideways with D, and what passes y ±28.5 is lost. A point is fed if
the heap still had the whole layer for it.

| line | D (mm²/mm) | dose | blanks fed | short (mm²) | spilled (mg) | left at the end (mg) |
|---|---|---|---|---|---|---|
| L3 as laid (its 11 mm start-up at one end) | 0.39 (leveling) | 1.3 | 98.1 % | 170 | 108 | 113 |
| L3 as laid | 0.013 (parcels) | 1.3 | 97.4 % | 180 | 19 | 204 |
| L3 as laid | 0.39 | 1.05 | 93.6 % | 449 | 80 | 23 |
| L3 as laid | 0.013 | 1.05 | 93.0 % | 423 | 16 | 90 |
| **L4 as laid (the bridge; 7 mm start-up)** | 0.39 | 1.3 | **99.2 %** | 88 | 118 | 103 |
| L4 as laid | 0.39 | 1.05 | 94.5 % | 402 | 88 | 16 |
| uniform: the bridge follows the flow | 0.39 | 1.3 | 100 % | 3.5 | 92 | 70 |
| L1 as laid (the rig tube; surges 17.6 mm apart) | 0.49 (its leveling, H1) | 1.3 | 97.7 % | 189 | 112 | 100 |
| L1 as laid | 0.49 | 1.4 | 98.9 % | 117 | 124 | 137 |
| L1 as laid | 0.49 | 1.5 | 99.6 % | 61 | 136 | 176 |

With the leveling D, the map spills 108 mg past the cord's ends, close to H0's 110, so that row is the one to read. At
a dose of 1.3, L3's line as laid feeds 98 % of the blanks, and L4's, with its shorter start-up, 99.2 %. What each
misses is a corner at the stroke's far end, on the side where the line started: the start-up's short millimeters,
which leveling can't fill from a heap that is itself running out. With the bridge following the flow, the line is
uniform and feeds all of it, with 70 mg to spare at the overflow. At 1.05, which is what the repo's 1.8 comes to
against the steady need, 5–7 % of the blanks go short whatever the line. So the line is laid at 1.3, with the start-up
followed.

The rig tube's lumpy line (L1), with the leveling H1 measured on it, feeds 97.7 % of the blanks at 1.3, 98.9 % at 1.4
and 99.6 % at 1.5. So its lumps cost ~0.15 of dose to match L4's line at 1.3, far less than §1.4's rule asks, because
the heap levels them long before it runs out. The line tube's case is then about 10 % less powder a layer, a load
cell that rings less (§2.6), and cleaner two-powder splits (H5 against H7), not a layer the rig's tube couldn't feed.

![Plate map, L4 at D 1.3](analysis/doser-line/out/plate_map_L4_micro_primed_along_D0.39_dose1.3_t40.png)

*L4's line as laid (left), and the plate it feeds (right) at a dose of 1.3 with the heap's leveling: the start-up
leaves a small short corner at the far end of the stroke.*

### 2.6 The bridge and the load cell in MuJoCo

[`gantry_mujoco.py`](analysis/doser-line/gantry_mujoco.py) models the bridge's slide, the doser hanging from the load
cell (a 1 kg single-point cell, ~33 N/mm, with 0.55 kg on it and 3 % damping), and the tube turning in its bearings
with the NEMA 11's step ripple and the 44-tooth gear's mesh as torque ripple. It asks two things: does the motion
shake the flow, and how soon after a move can the cell be read?

| case | outlet acceleration, RMS / peak (g) | load cell during the line, peak to peak (g) | settles to 5 mg after the stop (s) |
|---|---|---|---|
| rig tube, 60 rpm, bridge at 17.6 mm/s | 0.027 / 0.058 | 3.7 | 0.55 |
| line tube, 120 rpm, bridge at 20 mm/s | 0.008 / 0.015 | 1.7 | 0.67 |

![MuJoCo](analysis/doser-line/out/gantry.png)

The doser rings on the cell at 38 Hz (38.8 Hz by hand). At 60 rpm the gear meshes at 44 Hz, close to it, which is why
that case shakes three times harder; at 120 rpm the mesh (88 Hz) is well clear. Either way the outlet moves at under
0.06 g against the 1 g that drives the flow, and the bridge's starts and stops (0.5 m/s²) are 0.05 g. The motion doesn't
shape the flow, so the DEM's deck at constant speed under a still tube is a fair model of the bridge, and a coupled
DEM–multibody run isn't needed. The motion matters only to the load cell: read it after the 0.7 s ring-down, never
during the line.

### 2.7 Bigger runs on ORC's GPUs

The runner's DEM is coarse-grained ×11 in the tube and on the deck, and real size only in strips
0.4 mm wide over 4.5 mm of travel.
[`orc/`](analysis/doser-line/orc/README.md) has three DEM-Engine cases for BYU's ORC L40S nodes that close those gaps,
on byu-vcl's `hpc/byu_rc/` pattern (`orc_doser.sh setup`, `smoke`, `submit`, `status`, `pack`):

| case | what it answers | size |
|---|---|---|
| `strip` | real size, 4 mm wide, over the whole 112 mm stroke at 40 mm/s: does the heap still feed the layer at the far end? | ~0.9 M particles |
| `push4` | the heap push at CG 4 on L3's line: is D_y independent of parcel size? | ~0.25 M |
| `doser4` | the line tube at CG 4 over a deck at 20 mm/s: the line's CV with parcels 2.75× finer | ~0.2–0.4 M |

**The first ORC runs (12 December 2026): all three cases now run, but no result is in yet.**

- **At first every case heated up and aborted,** with particles at 7–24 m/s, then a non-finite force or the 50 m/s
  limit. Ten variants (twelve runs) didn't cure it, #346's contact model among them.
- **A bisection of `push4`'s settle found the cause:** the cord's mesh was wound inside out. `write_obj_cylinder_y`
  pointed every face's normal into the cord. DEME takes the normal for the outside, so every sphere that touched the
  cord gained energy.
- **With the faces wound outward:**
  - the real-size `strip` smoke run completes, with DEME's Hertz model and with #346's JKR model;
  - `push4` completes with #346's JKR model (zero adhesion, the rolling spring capped at 0.15 of its explicit limit).
- **`doser4`'s tube mesh had the same kind of fault.** The bore, the funnel and the flights' inner edges had their
  normals out of the powder, and both faces of each flight pointed up. LIGGGHTS treats mesh walls as two-sided, which
  is why the runner never noticed. `orc/make_inputs.py` now winds every face toward the powder (in the patch below),
  and the smoke run completes: 0.5 s at 120 rpm, with 8,500 of 148,000 parcels out of the exit. A few parcels (up to
  9) still reach 1–4 m/s near the first flight's lower end, where it sits on the funnel's shelf.
- **Running on ORC past this session:** the full `strip` (real size, 4 mm wide, the whole 112 mm stroke, ~20 h),
  `push4` (~1.3 h) and `doser4` (62 mm of gantry travel, ~1.4 h). The first full `doser4` failed at 0.93 s of its
  3.1 s, when one parcel spun up, so it was resubmitted with the rolling spring capped tighter.

[`out/doser-line/orc/`](analysis/out/doser-line/orc/README.md) has the runs, the fixes (as a patch to `orc/`), the job
IDs and how to fetch them. Until those runs are back, the coarse-grained results above are unchecked at real size and
at CG 4.


## 3. What a line makes possible that a hopper can't

A hopper lays one powder across the whole plate. A doser line decides, millimeter by millimeter along y, how much
of which powder goes down, and it can change that every layer. That opens three things, in order of how much they
need:

1. **A different powder for each blank.** FT-1T3's three blanks sit at y −16, 0 and +16 with 3 mm between them. Two or
   three tubes (or one tube swapped between lines) lay powder A over |y| for blank 1, B for blank 2, C for blank 3,
   and the cord pushes them side by side. Three alloys per build instead of one, with the same laser time. How clean
   each blank stays is set mostly by where the parcels land, not by the push. Two things blur a switch. First, the
   landing (§2.2): on the bridge (L4) 10 % to 90 % takes 6 mm. Second, the cord's push (§2.4) adds ~1 mm (on L4's
   line, 11 % of the other powder 1 mm in after 60 mm of travel, none 2 mm in). With the switch in the middle of the 3
   mm gap, a blank's edge on that side starts 1.5 mm from the switch. There it carries ~15–25 % of the neighbor's
   powder, falling to nil 2.5 mm in where the neighbor was laid after it, and to ~5 % where it was laid before (a tail
   of late-landing powder). Past that, the blank is its own powder. So coupons come from each blank's middle ~8 mm. A
   cleaner split would leave a short gap in the line at each switch, which the heap's leveling fills from both sides;
   neither the twin nor the bench has tried that.
2. **Graded across the plate.** Two tubes laying at once, their rpm ramped in opposite directions along y, give a
   line whose A:B ratio runs from 100:0 to 0:100 across the plate; a blank laid across the gradient becomes a
   composition library. The cord's sideways mixing sets the finest gradient a layer can hold.
3. **Graded through the height.** Change the A:B ratio layer by layer for a z gradient (a functionally graded bar),
   which a hopper can do only by being emptied and refilled.

What it takes:
- **More tubes on the bridge.** powder-doser is already designing multi-powder dosers: the three-auger "tri-star"
  (three augers on one base over one beaker, $861 a station without the balance, CAD only, PR #204) and the
  13-auger chain carousel (v10, $2,352 BOM, CAD only, PR #185). For a line, two or three line tubes side by side in
  x on the bridge's carriage, each with its own NEMA 11, each exit 8 mm apart in x. They share the load cell, which
  then weighs the sum; each tube's share comes from its own calibration and a weighing after each tube's pass.
- **Blending in the line, or in the layer.** A powder is only mixed where the laser melts it. Side-by-side lines
  (A next to B in x) are mixed by the heap over the stroke; lines laid on top of each other give a two-layer stack
  in the heap. Either way the melt pool (~100 µm deep at 40 µm layers) mixes on the scale of the hatch, not the
  particle, so a graded layer is best made from pre-alloyed powders at a few compositions, or elemental blends whose
  mixing in the melt is checked by EDS on the first coupons.
- **The calibration that matters is per powder.** Each alloy flows differently (powder-doser's 13 powders spanned
  ±5 % to "won't flow"), so each tube is calibrated with its powder before a build.
- **For alloy search:** the project's metrics plan on 3–4 compositions per build: ≥125 atomized powder batches against
  ≥50 LPBF builds
  ([`../edison-trajectories/project-metrics-v3-final.md`](../edison-trajectories/project-metrics-v3-final.md)). A
  hopper gives one composition per build; three tubes on the bridge give FT-1T3 three, one per blank, for the same
  laser time and the same purge. They also let a build carry a reference alloy (AlSi10Mg) next to two new ones under
  the same gas and heat, and a graded blank gives a composition axis along a single hardness map. The atomizer's small
  batches suit it: a blank at 40 µm takes ~60 g of its own powder for an 11 mm build at D 1.3.

## 4. Against the hopper

FT-1T3's recoater as designed is a moving hopper (MK-28: a 30 × 57 × 95 mm bent-304 V, ~125 cm³) on the X-LSM150B's
carriage with the cord under it, fed by gravity through a slot and shaken by a small vibration motor, after
Heriot-Watt's rig. It doses as it travels, and nothing weighs it. FT-1's own risk list has two hopper rows: fine Al
may not feed from it (fallback: a supply piston on a second vertical stage), and its dose may be uneven (Edison round
2's risk 4, passed at CV < 15 % over 20 weighed dose-and-spread cycles).

### 4.1 Evenness

**Along the plate, both can be even once they run; only the doser line is metered.** The line tube's line is even to
the DEM's resolution (≤ 2 % at 5 mm, its lowest 5 mm 0.96 of the mean on the bridge, §2.2), with a one-turn start-up
the bridge can follow and a run-out the afterflow lays. The rig's own tube lays a lumpy line (one surge a turn, a 31 %
CV at 5 mm); the heap levels it, at the price of a dose of ~1.45 instead of 1.3 (§2.5). The hopper, in #346's DEM,
also lays an even sheet while its vibrator runs (CV 4 % per 4 mm), but its output is set by the slit's lip gap and how
long the motor runs, not by the layer: as drawn it lays ~25× a layer's powder over a stroke and nothing at all when
the motor stops (the slit arches). The doser line's dose is the tube's turns, weighed every layer to ~1 % (§1.6).

**#346's fix for the overdose, pulsing the vibrator and braking it, makes the two lay about the same amount.**
Braked 0.3 s after switching on, its slit lays 17 mg per mm of slit over the first 18 mm of travel and then arches
shut: 0.95 g a stroke. Braked at ~0.15 s it would lay ~0.65 g (its §8, branch commit `708fba99`). #346 counts that
against a 0.31 g layer at 0.5 packing (3.1× and ~2×). Against FT-1T3's steady need once the blanks are built up
(0.524 g at 40 µm, §1.4) it is 1.8× and 1.24×, which brackets the doser line's 0.68 g (1.3×). So the two now differ
less in how much they lay than in how well that amount is known:

- **The pulsed dose is timed and not weighed.** A third to a half of it is laid while the arm rings down after the
  brake, and that depends on the arm's damping, the motor's brake and the lot's arching. Whether it holds to the 15 %
  that ftctl's dose test allows over 20 strokes is #346's bench check 3.
- **The doser line's dose is weighed every layer to ~1 % and trimmed (§1.6).**

The scatter sets the margin. With §1.4's rule (stay above the need at z = 2), a pulsed dose that scatters by 15 % from
stroke to stroke has to average 1.57× the need (0.82 g). At 5 % it needs only 1.22×, and the two machines then use
the same powder.

**Across the plate (along y) their evenness has different causes.** Both end as a heap the cord pushes over the
plate. The pulsed hopper's heap is a sheet 18 mm deep along the whole 55 mm slit. Its thickness along y follows the
gap under the slit's back lip: #346's sheet is as thick as that gap, and a 0.5 mm gap lays 16 against 39 mg/mm/s at
1.0 mm. So a 0.1 mm bow along a bent-sheet lip would make a streak of 10 % or more down the plate. #346's bench check
2 measures the gap with feeler gauges for this reason. The doser line's ridge along y follows the tube's flow and the
bridge's speed, both even to the DEM's resolution once running (§2.2). Its one uneven stretch, the start, is the same
from layer to layer, so the bridge follows it (§1.5).

### 4.2 Layer quality

**The layer is the cord's, whichever machine feeds it.** Both put a heap in front of the same cord. One pass of that
cord over a rough last layer at an 80 µm gap leaves 0.22–0.23 packing, about two-thirds coverage and < 2 % holes wider
than D50 at Γ 0.2, the same as the HSS blade at that gap (§2.3). #346's still cord at a 40 µm gap and Γ 1 leaves 0.22,
44 % and 11 %, and at Γ 1 the cord at 80 µm leaves 0.13, 41 % and 18 %. Cohesion sets the layer far more than the
feeder does. So the feeders differ only in what reaches the cord:

- **How much, and where along the cord.** The doser line's heap at a dose of 1.3 feeds 99.2 % of FT-1T3's blanks as
  laid, and all of them when the bridge follows the start-up (§2.5). The hopper's sheet as drawn feeds everything 25
  times over. Pulsed, it feeds what the timing gives, along a slit whose lip sets the sheet (§4.1).
- **A still cord.** While the hopper's vibrator runs it moves the cord −52 to +150 µm about a 40 µm layer (#346's
  MuJoCo), enough to gouge and skip. Pulsed and braked, it stops before the cord reaches the plate. Nothing on the
  doser line's carriage shakes the cord.

So for the layer alone, a pulsed hopper and the doser line should lay the same one. The doser line's case is dose
control and several powders (§4.1, §3), not a better layer.

### 4.3 Cost

| | doser line on a bridge | FT-1T3's hopper (MK-28) |
|---|---|---|
| what is bought or made | a printed stepped tube with a stainless liner, two bearings and its gear (~$100); a NEMA 11 and driver (~$60); a 150 mm lead-screw slide with its own NEMA 11 (~$200), or a second X-LSM150B ($3,004 list, `fast-track/README.md`); a 1 kg single-point cell and a NAU7802 (~$50); the post, cradle, hangers and the cord's own clamp bracket, milled (~$100 of stock); a spare tube per extra alloy (~$100) | two bent 304 walls (SendCutSend), three milled parts (clamp, arm, carriage bracket), a vibration motor and its relay; the brake for #346's pulse, $0–10 |
| **total, to the nearest $500** | **$1,000** with a hobby slide and three tubes; **$4,000** with a Zaber slide | **$500** or less, and already in the fab plan |
| shop time | ~10–15 h: post, cradle, clamp bracket (the tube is printed) | 17.1 h expected (MK-28a–e, `fast-track/fab/README.md`); the doser line still needs MK-28c–e's clamp, arm and bracket for the cord |
| per alloy change | swap the tube, filled and weighed outside the box | empty and clean the hopper |

The doser line is also cheaper than the hopper's own fallback for a powder that won't feed, a supply piston on a
second vertical stage (one more Zaber X-VSR20A).

### 4.4 Complexity and risk

| | doser line | hopper |
|---|---|---|
| parts that move | the bridge's slide and the tube, two NEMA 11s, plus a load cell on I²C | a vibration motor on a relay |
| control | a per-layer sequence (weigh, lay, return, weigh, trim) in `ftctl`; ~2 s more a layer for the moves and 2 × 0.7 s of settling | as drawn, the relay on for the stroke (25× a layer, #346); pulsed, a timed, braked pulse at the stroke's start |
| fine Al won't flow | the line tube's Ø2.5 exit is ~70 D50 across; the rig's 1.07 mm annulus (~30 D50) already runs AlSi10Mg. A bench day settles it | FT-1's open risk |
| uneven along the plate | measured here (§2) and set by the dose factor (§1.4) | Edison's risk 4 (CV < 15 % to pass) |
| uneven layer to layer | weighed to ~1 % and trimmed: 4.7 % RMS, never under 1.03× the need (§1.6) | not weighed. #346's DEM: the dose barely drifts with fill (+5 % a quarter full); the pulsed dose rests on the ring-down and the lot's arching, untested |
| shakes the cord | nothing on the carriage but the cord | the vibrator rides the arm with the cord: −52 to +150 µm at 12 V over a 40 µm layer while it runs; pulsed and braked, it is still before the cord reaches the plate (#346) |
| fit | 1 mm from MK-27's nozzle and collector faces at the line's ends; blocks part of MON3's raking light and MON1's view (§1.2) | drawn and checked in FT-1T3's CAD |
| changing alloy | swap the tube | empty and clean |
| several alloys per build | yes, a tube per blank (§3) | no |

### 4.5 Recommendation

**For FT-1: the doser line on a y bridge, once a bench day has proved the line tube. The hopper (MK-28), pulsed and
braked as #346 proposes, is the fallback and feeds the first builds.**

Why the doser line:

- **It can lay three alloys in a build**, one per blank (§3). The hopper can't, and alloy search needs it more than
  anything else on this list.
- **It weighs every layer** to ~1 % and trims the next, so the dose holds at 1.3× the steady need (§1.6). The pulsed
  hopper's dose is timed, not weighed, and only a bench test can tell its scatter.
- **Its line is even along the cord** to the DEM's resolution once it runs, and that doesn't hang on a bent lip's
  flatness. Nothing on the carriage shakes the cord.

What it costs:

- $1,000 with a hobby slide, or $4,000 with a Zaber, against ≤ $500 for the hopper, which is already in the fab plan.
- A second axis, a load cell and a per-layer sequence in ftctl. That adds ~5–7 s a layer, inside a 54–108 s layer.
- **The line tube is a new part, never printed or run.** Everything in §2 about it is the twin's.

The order:

1. **Bench the line tube.** Print it (Ø10, 2 starts, Ø2.5 exit, §1.1) and run it on powder-doser's rig at 120 rpm,
   laying 20 lines on a plate moved under it at 20 mm/s (a spare stage, or a rail timed by video). Weigh each line
   in 5 mm slices. It passes with mg/rev steady to ±5 % from turn to turn, a CV ≤ 5 % per 5 mm once running, a
   start-up of ≤ 11 mm, and no arching over 100 lines.
2. **Meanwhile, build MK-28 as in the fab plan.** Its clamp, arm and bracket carry the cord either way. Wire its relay
   to brake the motor (#346's remedy 1), and run FT-1's first builds on the pulsed hopper.
3. **If the tube passes,** make the bridge (post, cradle, slide and load cell, §1.2) and add the weigh–lay–weigh
   sequence to ftctl. The hopper's walls (MK-28a–b) come off the arm and stay on the shelf as the fallback.
4. **If it fails,** keep the pulsed hopper. The next tube to try has three starts or a finer pitch (§1.9).

**For the full machine: the doser line in place of the fluted roller.** It goes on a 100 mm y-axis over the dose end,
with a tube per reservoir size (§1.9) and the load cell under the doser. There the stronger reason is the weighing:
the full machine's 3 kg dock cell can't resolve a 0.04–0.33 g dose, and a 1 kg cell under the doser alone can. Its
lines are 3–13× lighter per mm than FT-1T3's, so they need §1.9's smaller tubes, which nobody has simulated or
printed. That DEM (`doser_dem.py` with §1.9's geometry) should run before the full machine's lid is drawn. The
fallback is the fluted roller and wedge reservoirs as drawn (`modules.md` §3).

## 5. Against the hopper's own DEM (#346)

[#346](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/346) worked the same question from the
hopper's side on the same day, with its own models ([`powder-deposit.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/708fba99db938d374daf4fd1d16e111612b2efd0/desktop-lpbf/powder-deposit.md) on its branch, read at
commit `708fba99`, 17:11 UTC). It uses LAMMPS with JKR cohesion (Γ 1 mJ/m², calibrated against published Al-Si data)
and runs the hopper as a 1 mm slice of the slit, periodic along it, at coarse grain l = 6 (checked at l = 4). The slit's
walls and the cord move the way its MuJoCo model of the stage, arm and vibration motor says.

| | doser line (#347) | FT-1T3's hopper (#346) |
|---|---|---|
| what lays the heap | a line tube on a y bridge, 13.1 mg/mm along y at x −62, in 2.6 s | the slit, as the stage moves: a sheet about as thick as the 1.0 mm lip gap (0.8–0.9 mm) |
| powder a layer | 0.68 g (1.3× the steady need at 40 µm), weighed to ~1 % | as drawn 7.7 g a stroke; pulsed and braked, 0.95 g at 0.3 s or ~0.65 g at 0.15 s, timed |
| how it stops | the tube stops ~0.2 s early; ~46 mg of afterflow lays the run-out | with the motor off, the slit arches within ~18 mm of travel |
| evenness along y (the cord's length) | ≤ 2 % at 5 mm once running; a 7 mm start-up the bridge follows | not modeled (the slice is periodic along the slit); follows the lip gap |
| evenness along the travel | not needed: the cord gathers the line into one heap | CV 4 % per 4 mm with the motor on |
| the cord while it spreads | nothing shakes it | −52 to +150 µm at 12 V while the motor runs; still once braked |
| the layer under the cord, one pass | the cord at an 80 µm gap (E 0.5 MPa): packing 0.23, coverage 68 %, 0.7 % in holes wider than D50 at Γ 0.2; 0.13, 41 % and 18 % at Γ 1 | the still cord at a 40 µm gap (Γ 1, E 1 MPa): packing 0.22, coverage 44 %, 11 % in holes wider than D50 |
| powders a build | one per blank (three on FT-1T3), or graded (§3) | one |
| cost (§4.3) | $1,000 with a hobby slide, $4,000 with a Zaber | ≤ $500, already in the fab plan, plus $0–10 for the brake |
| the bench check that decides | the line tube on the rig: 20 lines on a moving plate, weighed in 5 mm slices (CV ≤ 5 %, start-up ≤ 11 mm) | 20 pulsed strokes, the slab weighed before the cord reaches it (CV ≤ 15 %; #346's check 3) |

**Where the two agree.** Neither is short of powder. The hopper's trouble is stopping, and the doser line's is
starting. Both turn the dose into one heap that the cord pushes across the plate, so the layer is the cord's: what the
heap gives the cord, and what the cord makes of it, is the same physics in both machines. Both find a single pass of
the cord leaves a thin, holed layer from cohesive powder at small gaps: 41–44 % coverage at Γ 1 in both, whether the
gap is 40 or 80 µm.

**Where they differ.** The doser line's twin runs dry powder in the tube and in the heap push, and cohesive powder
only in the real-size strip. #346 runs cohesive powder throughout but has not modeled the slit's ends or the sheet
along the slit. Each has the other's gap: cohesion would slow the line tube's start-up and change how far the heap
spreads sideways, and a bowed lip would streak the hopper's sheet. Neither has been checked on hardware.

**The combined reading.** If FT-1 builds one alloy at a time, the pulsed hopper lays about the same powder as the doser
line for nothing extra, and its open questions are a bench afternoon. If FT-1 is to build several alloys at a time,
which is what alloy search wants (§3), only the doser line can. It also weighs every layer, the closed loop the hopper
has no room for. #346 reaches the same split from its side: "the case for the gantry rests on the bench".

## 6. Reproducing it

On the runner (Ubuntu 24.04): LIGGGHTS-PUBLIC 3.8 from apt (`liggghts`), and a venv at `/tmp/venv` with numpy,
scipy, matplotlib, mujoco, cadquery and pyvista. From `desktop-lpbf/analysis/doser-line/`:

```bash
/tmp/venv/bin/python line_budget.py                    # out/budget.md, .json, budget_speed_margin.png
/tmp/venv/bin/python gantry_mujoco.py                  # out/gantry.json, gantry.png
/tmp/venv/bin/python closed_loop.py                    # out/closed_loop.json, closed_loop.png
xvfb-run -a -s "-screen 0 1600x1200x24" /tmp/venv/bin/python cad/doser_line_cad.py   # STEP/STL, renders, clearances
xvfb-run -a -s "-screen 0 1600x1200x24" /tmp/venv/bin/python cad/line_tube_cad.py     # the line tube as a solid
cd dem
/tmp/venv/bin/python doser_dem.py run cases/A2_rig_tip1_cg11.json     # one case (writes /tmp/doserline/<case>/)
/tmp/venv/bin/python queue.py plan_runner.json                       # the rest, two heavy jobs at a time
/tmp/venv/bin/python line_figures.py calib A1_rig_cg11 A2_rig_tip1_cg11 M3_micro2s_long
/tmp/venv/bin/python line_figures.py line L1_rig_line L2_micro_line L3_micro_primed L4_micro_primed_along
/tmp/venv/bin/python lay_anim.py L4_micro_primed_along                # the laying animation (E4)
# heap pushes, ~20-35 min each on 2 cores (the gap is 0 unless given)
/tmp/venv/bin/python heap_push.py run --synthetic 13.1,0.5,12 --name H0_sine --np 2
/tmp/venv/bin/python heap_push.py run --synthetic 13.1,0.5,12 --name H0b_sine_E2 --np 2 --stroke 40 --E 2e6
/tmp/venv/bin/python heap_push.py run --synthetic 13.1,0.5,24 --name H6_sine24 --np 2 --stroke 120
/tmp/venv/bin/python heap_push.py run --line L1_rig_line --name H1_rig --np 2 --stroke 120
/tmp/venv/bin/python heap_push.py run --line L4_micro_primed_along --name H4_along --np 2 --stroke 60 --E 2e6
/tmp/venv/bin/python heap_push.py run --line L4_micro_primed_along --name H5_gap --gap 0.3 --np 2 --stroke 120
/tmp/venv/bin/python heap_push.py run --line L1_rig_line --name H7_rig_gap --gap 0.3 --np 2 --stroke 120
/tmp/venv/bin/python heap_push.py run --line L3_micro_primed --name H3_primed_gap --gap 0.3 --np 2 --stroke 120
/tmp/venv/bin/python layer_map.py H5_gap 5 && /tmp/venv/bin/python layer_map.py H7_rig_gap 17.6   # the layers they laid
/tmp/venv/bin/python heap_push.py post H0_sine && /tmp/venv/bin/python animate.py H0_sine
/tmp/venv/bin/python cv_lambda.py L1_rig_line L2_micro_line L3_micro_primed L4_micro_primed_along \
    --heap H0_sine H0b_sine_E2 H1_rig H4_along H6_sine24
# real-size strips (S1-S6), then their table and figures
/tmp/venv/bin/python spread_cord.py run --gap 80 --speed 40 --coh low --dose 1.8     # S1; S2 --dose 4.0, S3 --dose 0.7
/tmp/venv/bin/python spread_cord.py run --gap 80 --speed 40 --coh high --dose 1.8    # S4; S8 --gap 60, S7 --gap 100
# (S5 and S6 are S1 with --gap 60 and --gap 100)
/tmp/venv/bin/python spread_cord.py table
/tmp/venv/bin/python spread_figs.py cord_g{60,80,100}_v40_low_D1.8 cord_g{60,80,100}_v40_high_D1.8
cd .. && /tmp/venv/bin/python plate_map.py --profile out/dem/L4_micro_primed_along_profile.npz --D 0.39 --dose 1.3
/tmp/venv/bin/python plate_map.py --profile out/dem/L1_rig_line_profile.npz --D 0.49 --dose 1.5      # the rig tube's line
```

`queue.py` runs the cases in `plan_runner.json`, two at a time, and then each one's post. A heap push whose post
failed is re-posted with `heap_push.py post <name>`.

The GPU cases for ORC are in [`analysis/doser-line/orc/`](analysis/doser-line/orc/README.md).

## 7. Not done, and how to resume it

From `desktop-lpbf/analysis/doser-line/` unless noted.

- **The bench.** Nothing here has been printed, run or weighed. First, print the line tube's metering section
  (`cad/out/line_tube.stl`, from `cad/line_tube_cad.py`) and check that its flights come out clean inside the Ø10
  bore. It still needs a coupling to the rig's drive at its collar, which depends on the rig. Then run it on
  powder-doser's rig (§4.5, step 1): 20 lines at 120 rpm over a plate moving at 20 mm/s, each weighed in 5 mm slices.
  Then #346's bench check 3 for the pulsed hopper.
- **The GPU runs' results.** [`orc/`](analysis/doser-line/orc/README.md) has the real-size strip over the whole stroke,
  the heap push at CG 4 and the line tube at CG 4.
  - The strip (job 16313676), the push (job 16313638) and the line tube (job 16314775) were running on ORC at the end
    of 12 December 2026. Fetch them and compare them with §2.2–2.4 (the line tube against L4), as
    [`out/doser-line/orc/`](analysis/out/doser-line/orc/README.md) describes.
  - Check the line tube's frames for the few fast parcels its smoke run had near the first flight's lower end.
  - The fixes are in [`out/doser-line/orc/orc_fixes.patch`](analysis/out/doser-line/orc/orc_fixes.patch). To smoke-test,
    run `SBATCH_PARTITION=m9g SBATCH_GPUS=1 EXTRA_ARGS="--E 1e6 --jkr" DEME_ROLL_CAP=0.15 bash orc/orc_doser.sh smoke`
    on an ORC login node.
- **Cohesion in the tube and the heap.** The twin runs dry. A cohesive lot (Γ 1) would slow the start-up and change
  the heap's leveling. Add `"gamma_real": 1.0` to a copy of `dem/cases/L4_micro_primed_along.json`, then
  `cd dem && /tmp/venv/bin/python doser_dem.py run cases/<copy>.json --np 2`.
- **A switch between two tubes.** §3's blur is one tube changing powder at an instant. Two tubes, one stopping and one
  starting, with or without a gap in the line, haven't been simulated. It needs a second exit in `doser_dem.py`'s line
  mode.
- **The full machine's smaller tubes** (§1.9: Ø6 bore, Ø2 core, 3 mm pitch; or Ø5, Ø2, 2.5 mm, three starts). Copy
  `dem/cases/M3_micro2s_long.json` with that geometry and run it as above.
- **Several layers in a row,** each spread over the last: not started. `spread_cord.py` spreads one layer over fixed
  bumps. To resume, add a pass loop to the deck `setup()` writes (`in.spread`): after each pass, freeze the laid
  parcels as the next floor, lower the plate one layer, put a fresh pile in front of the cord, and pass again. Then
  compare packing and coverage layer by layer over five passes.
- **A push of L2's line** (H2, from empty at 8 mm/s; H3, H4 and H5 cover the primed lines):
  `cd dem && /tmp/venv/bin/python heap_push.py run --line L2_micro_line --name H2_gap --gap 0.3 --np 2 --stroke 120`,
  then `/tmp/venv/bin/python layer_map.py H2_gap 2`.

