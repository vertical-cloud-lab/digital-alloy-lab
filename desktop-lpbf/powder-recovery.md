# Powder recovery by brush, and the overflow it sweeps into

2026-12-06, on [PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266). This note answers a review comment on the
LPBF videos in byu-vcl (PR 488, 2026-12-03): "There's probably a better way to collect the leftover powder that reduces
cross-contamination. In particular, using a brush of some kind. That might warrant a modification of the LPBF system itself."
It decides [`decisions.md`](decisions.md) items 9 and 10 (how the overflow drains, and its clamp) with it.

**Nothing in this note is measured.** The carry-over figures are estimates whose method and assumptions are written out below,
the loads and torques are hand calculations on the model's numbers, and the reach results come from the model's checkers.
Section 8 lists the bench check that replaces each estimate.

## 1. What was chosen

| | Until `6e97f5f` | Now |
|---|---|---|
| Collecting what the blade leaves on the floor | a vacuum wand held by the robot, three lanes | **a brush cartridge on the recoater**, one per alloy, in the arm's blade pocket; the vacuum only for what a brush on that axis cannot reach (section 5) |
| Overflow slot in the floor | 20 × 104 mm | 20 × 144 mm, the brush's length (y −66 to 78) |
| Under the slot | a funnel block bolted under the floor, a KF-40 port, a 104 cm³ jar | **a bin the length of the slot** (260 cm³), sealed straight to the floor's underside by a face O-ring in its own flange |
| Its clamp | a KF-40 toggle clamp the robot could not open | two cam shafts under the bin's rails, **a crank on each**: half a turn of each releases the bin, which then slides out to the front |
| Decisions | items 9 and 10 open | decided 2026-12-06; item 17 (atomizer cup to reservoir) is defined in [`modules.md` §3.1](modules.md) |

Model: `cad/lpbf_low.py` (`BIN`, `BRUSH`; the brush cartridge is drawn with `LPBF_BRUSH=1` or `build(brush=True)`),
`cad/automation.py` (the bin's grip block), `cad/joints.py` (its screws). Calculations:
[`analysis/out/powder/recovery.md`](analysis/out/powder/recovery.md) and
[`analysis/out/mech/overflow_bin.md`](analysis/out/mech/overflow_bin.md).

![The overflow bin clamped under the chamber floor](cad/img/recovery/bin-clamped.png)

![The bin released and part-way out](cad/img/recovery/bin-out.png)

![The brush cartridge in the recoater arm](cad/img/recovery/brush-cartridge.png)

Stills from [`cad/render_recovery.py`](cad/render_recovery.py) on the model of `20705c9`. The bin views leave out the legs, the
optics bridge's posts and the guard, which stand in front of the bin from any view low enough to see under the floor.

## 2. Four ways to collect the leftover powder

### What is on the floor after the last layer

The blade pushes its excess into the slot on every stroke, so most of the overflow is already in the container. What is left on the
floor of a 15 mm AlSi10Mg build is an estimated 1.8 to 4.9 g on M50 (2.6 to 7.4 g on L75), in five places:

| Zone | Where (floor frame, mm) | M50 | Why it is there |
|---|---|---|---|
| The blade's lane | x −97 to 90, the blade's 104 mm | 0.81–1.54 g | the film under the blade's 50 µm gap |
| The ridges beside the lane | both sides of the lane | 0.74–2.23 g | 1–3 % of each dose spills round the blade's ends |
| Under the dose chute | x −96 to −84 | 0.1–0.3 g | the dose lands in front of the parked blade |
| Behind the parked blade | x < −97 | 0.12–0.56 g | what gets round the holder |
| Past the slot | x > 110 | 0.06–0.22 g | pushed over the slot |

### The candidates

- **V, the baseline: the vacuum wand** (`robot-ops.md`, `vacuum_clean`): the robot holds a crevice nozzle through the open door and
  runs three lanes. It cannot reach the strip under the dose chute (the parked recoater is over it) and its hose, cyclone and
  filter are shared between alloys.
- **A: a brush cartridge on the recoater.** BOM line M5 already lists a brush blade. Here it is a cartridge of its own: the blade
  holder's blank (same dowels, ball plungers and grip fin, so the robot's cartridge job takes it) with a strip brush screwed to each
  long face, 144 mm long where the blade is 104. The front strip's bristles start where the blade is (x −97); the back strip's are
  at x −119.5 to −115.5, behind the holder, so one stroke also sweeps the dose strip and most of the pocket the holder parks in. The recoater's
  own axis does the sweeping, at its own speed and height, with the door shut.
- **B: byu-vcl's pad** (`lpbf-videos/lpbfvid/brush.py` on byu-vcl PR 488's branch): a blank of the M50 build plate with a 12 mm
  carbon-fiber bristle pad bonded under it, one per alloy, held by the plate fingers the arm already wears, sweeping into a slot
  widened to the floor's full 180 mm. It needs the plate out first and the door open, and it cannot reach the last 8 to 15 mm
  beside the parked blade, so the dose strip stays.
- **C: a separate wiper**: a silicone-edged blade on a handle with a grip fin, in a cradle on the cart, drawn across the floor by
  the robot under force control, door open.

### Comparison

Carry-over is the estimated mass of the old alloy that ends up in the next alloy's powder (bed or overflow) from the chamber floor.
Ranges run from every assumption at its favorable end to every assumption at its unfavorable end.

| | V: vacuum, three lanes | A: brush cartridge | B: byu-vcl's pad | C: robot-held wiper |
|---|---|---|---|---|
| Floor area reached (M50) | 37 % | 59 % | 60 % | 69 % |
| Of the powder on the floor, reached | 57–61 % | 90–92 % | 71–78 % | 83–89 % |
| Lane / ridges / dose strip / park pocket reached | 65 / 81 / 0 / 0 % | 100 / 100 / 100 / 79 % | 90 / 90 / 4 / 0 % | 100 / 100 / 100 / 14 % |
| **Powder left on the floor, M50** | 0.72–2.18 g | **0.16–0.71 g** | 0.43–1.74 g | 0.22–1.08 g |
| Powder left on the floor, L75 | 0.86–2.69 g | 0.17–0.79 g | 0.54–2.27 g | 0.23–1.22 g |
| **Carry-over from the floor, M50** | 196–840 mg | **2.7–106 mg** | 85–477 mg | 3.9–150 mg |
| Carry-over from the floor, L75 | 179–833 mg | 2.7–110 mg | 86–525 mg | 3.8–159 mg |
| What the tool itself carries if it served two alloys | 5–274 mg, and it cannot be one per alloy (hose, cyclone, filter) | 75–376 mg; 0 with a cartridge per alloy | 195–976 mg; 0 with a pad per alloy | 20–100 mg; 0 with an edge per alloy |
| What the robot does | door open; wand from its cradle; three lanes at 3 mm height; wand back | the cartridge job it already has, twice (blade out, brush in; after the passes, brush out, blade in); the recoater sweeps | plate out first; pad plate from the cart; sweep by hand-like strokes of the arm toward the slot; pad plate back | a new tool: grip, cradle, force-controlled strokes over the floor and round the piston bore |
| Door during the sweep | open | shut | open | open |
| What has to be machined | nothing new | one more holder blank per alloy with four M3 holes; the slot 40 mm longer (one more pass in a floor plate that is not made yet). The strip brushes are bought | a plate blank per alloy; the slot lengthened to 180 mm and the funnel widened under it | the wiper's body, its fin and its cradle |
| What it cannot do | the dose strip, the park pocket, anything it is not driven over | the band along the front wall, the band along the back wall, the pocket behind the parked recoater, right of the slot | the dose strip and the park pocket; the piston bore's rim is where the pad's own plate would sit | corners; it pushes powder into the piston's gap unless the plate is in |

Adding the vacuum's front band after the brush (section 5) changes the brush's figures little: 2.5–98 mg (M50).

### How the carry-over was estimated

`analysis/powder/recovery_compare.py`, in five steps:

1. **Load on the floor by zone**, from the dose model (`requirements_budgets.py`: 30 µm layers, dose factor 1.8, 50 % packing): the
   film under the blade's 50 µm gap at a packing of 0.3 to 0.5, 1 to 3 % of each dose spilled into the ridges, and fixed amounts
   for the dose strip, the park pocket, past the slot and fallout.
2. **Reach**: rectangles from the model and from each tool's geometry. Inside its reach a tool removes a share of the loose powder
   (vacuum 98–99.5 %, brush 97–99.5 %, pad 90–98 %, wiper 95–99 %) and leaves a film of 1 to 10 % of a monolayer of 20 µm
   particles; outside its reach everything stays.
3. **What reaches the next powder**: the loose powder left in the next build's blade lane, all of it; of a stuck film in the lane,
   10 to 50 % (picked up over some 500 strokes); of powder left outside the lane, 1 to 10 % (gas flow, vibration, the door).
4. **What the tool brings back** if it is shared: the film inside a wand, 1 to 5 % of a bristle pack's free volume, a wiper's edge.
5. **What the fixed powder path holds**: the slot's walls, and with the funnel block its pocket (section 3).

Every one of these numbers is an assumption with a stated range, listed with its bench check at the end of
[`recovery.md`](analysis/out/powder/recovery.md). The one experiment that replaces most of them is a tracer run: print 17-4 PH,
recover, then run AlSi10Mg and pull the carried-over steel out of the first 20 layers' powder and out of the overflow with a
magnet; about 1 mg resolves on a 0.1 mg balance.

### Why the brush cartridge

It reaches the most powder, it is the only one that sweeps the strip under the dose chute (the vacuum misses it, `robot-ops.md`),
it works with the door shut, it asks nothing new of the robot, and with a cartridge per alloy the tool carries nothing over. Its
carry-over estimate overlaps the wiper's; the wiper costs a new tool and a force-controlled job to get there.

What it leaves is in section 5. What it adds to the risk list:

- **Bristles shed.** A lost bristle in the bed is a defect. The model's strips are static-dissipative; the choice between natural
  fiber (NFPA 484's cleanup provisions for aluminum powder call for conductive, non-sparking scoops and soft natural-fiber
  brushes) and conductive carbon fiber (byu-vcl's pad) is open, and so is the shedding test (section 8). The brush never runs
  over a bed that will be printed: it runs after the last layer, over the finished bed, which leaves with the plate or the
  module.
- **A brush throws powder as well as pushing it.** The strips are trimmed 1 mm longer than their height above the floor and the
  recoater runs at its spreading speed or slower; the stroke count is a bench result.
- **Powder in the bristles is that alloy's**, which is why the cartridge is one per alloy and travels with the alloy's reservoir
  and bin.

### The recoater servo's removal (M8.1 to M8.3, still open)

A recoater brush neither helps nor hinders it. The cartridge sits in the same pocket as the blade's, comes out the same way, and is
out before M8 starts in either case; nothing was added to the arm, the screw or the servo. One thing was considered and dropped
because it would have made M8.2 harder: a longer stroke, so the back strip could start from behind the parked holder. It would
have moved the servo's end of the screw further into the corner M8.2 has to reach.

## 3. The overflow: a bin the length of the slot

[`hot-swap.md`](hot-swap.md) left this open: the funnel could not drain the slot's back end by gravity, and the options were a
vibrator, an argon pulse, or a slot-length bin, "before the funnel block is machined".

### What the funnel held back

The funnel's pocket floor sloped 13° to an outlet at the slot's front end. Powder under the repose line never reached the jar:
12.6 cm³ (17 g of AlSi10Mg) in the pocket at a 40° angle of repose, 10.5 to 13.4 cm³ over 30 to 45°. That is one alloy's powder in
a part bolted to the machine.

| | Funnel block, port and jar | Vibrator on the funnel | Argon pulse into the funnel | Slot-length bin |
|---|---|---|---|---|
| Powder that never reaches the container | 17 g | a film, if the vibration reaches the whole 13° floor | a film, plus what the pulse blows back up the slot | 0 |
| Old alloy mixed into the next alloy's overflow | 53–535 mg from the wedge's surface | up to all 17 g, if it only comes loose on the next alloy's run | the same | 0 from a pocket; 2–98 mg from the slot's walls (3–158 mg with the funnel's walls) |
| Fixed surface the powder passes | 105 cm² | 105 cm² | 105 cm² | 65.6 cm² (the slot through the floor) |
| Added to the machine | – | a pneumatic or electric vibrator on a chamber that carries a galvo and a camera, and its control | a valve, a line, a nozzle; a gas pulse into a powder container that is open to the chamber | two shafts, four lobes, four brackets, a plate |
| Container volume | 104 cm³ | 104 cm³ | 104 cm³ | 260 cm³ (221 cm³ usable) |

The bin has no fixed surface below the floor plate: everything under the slot leaves with the bin. It is 27 × 148 mm inside, 52 mm
deep over the right-hand zero-point module (which stays where it is) and 85 mm deep in front of it. A 15 mm build sends 24 cm³
(M50) or 55 cm³ (L75) to it; one L reservoir fills it to 47 %. The jar filled at 64 mm of M50 build or 29 mm of L75 build.
(`hot-swap.md`'s "~30 cm³" and "~70 cm³ per 15 mm" are the bed's volume, not the overflow's.)

The depth has a price. Full, the bin is the deepest powder bed in the chamber's vacuum, 85 mm at its front end, so the
soft-pump start that keeps a pump-down from lifting powder goes from V/S ≥ 16 s back to 24 s, and three purge cycles take about
12 minutes instead of 11 (section 7; [`seals.md`](seals.md) §6).

### The seal

A 2-047 FKM ring (1.78 mm) in a groove in the bin's own flange, face-sealed on the floor's underside, 367 mm long. The flange is
shimmed 0.05 to 0.15 mm short of the floor, so the ring is squeezed 17 to 23 % and takes 332 to 889 N (539 N nominal: Lindley's
load, as `analysis/seals/seals.py`). Pumped down, the atmosphere pushes the bin up with 502 N, about what the ring takes, so the
lobes are then nearly unloaded; 20 mbar of overpressure adds 10 N. The O-ring leaves with the bin, so each alloy's bin brings its
own ring and the sealing land on the floor is wiped at each swap.

### The clamp

A Nitronic 60 rail on each long wall of the bin stands on two eccentric lobes (Ø10, 1.5 mm off center) on a Ø5 17-4 PH shaft that
runs along y under the rail. Half a turn of a shaft drops its lobes 3 mm: the bin comes off its ring, its rails lie on the lobes'
low sides and it slides out to the front. Each shaft ends in a **crank**: a 15 mm arm, a pin, and an acetal grip that turns on the
pin. Arm pointing in = clamped, half a turn through the bottom to pointing out = released.

| | Lowest | Nominal | Highest |
|---|---|---|---|
| Seal load | 332 N | 539 N | 889 N |
| Peak torque per shaft | 0.15 N·m | 0.44 N·m | 1.05 N·m |
| Force at the crank's grip | 10 N | 29 N | 70 N |
| Holds itself at the top within | ±30° | ±90° | ±90° |
| Lobe on rail (Hertz, line contact) | 270 MPa | 342 MPa | 437 MPa |
| Right shaft's front end: stress, deflection at the grip | 38 MPa, 0.05 mm | 109 MPa, 0.13 mm | 259 MPa, 0.32 mm |
| Left shaft's front end: stress, deflection at the grip | 56 MPa, 0.16 mm | 159 MPa, 0.44 mm | 378 MPa, 1.06 mm |

Lowest: softest ring, least squeeze, friction 0.1. Highest: hardest ring, most squeeze, friction 0.3. The ring is only touched over
the last part of the turn, where the cam's lever arm is short, so the peak is within 11° of the top. Annealed 316L rails would
dent under the lobes (first yield at about 284 MPa of contact pressure), hence Nitronic 60 (576 MPa). The shafts are 17-4 PH H1025
(1,000 MPa): the smallest safety factor is 2.6, on the left shaft's 65 mm overhang in the highest case.

### What the robot and hand checks changed

The first drawing (`9bfcfad`) had an L-handle on each shaft, turned with the gripper's wrist on the shaft's axis as the cover-slide
drawer's wing heads are. The checkers changed that drawing ten times before it passed:

| Found by | What | Change |
|---|---|---|
| First look at the drawing | a wing head on a shaft stands in the rail's way when the bin slides out | no wing heads |
| First look at the drawing | a grip block out in front (y −156 to −126, where the module's is) stands in the path of the module's right-hand zero-point pin | the block is under the chamber's front edge (y −104 to −74) |
| Robot, planning | the right shaft cannot be turned on its axis: the fingers reach 66 mm either side of the tool's axis, and the guard's opening edge and the front-right optics post are 58 mm from the shaft | a crank with a revolving grip, carried round a half circle with the wrist's orientation fixed |
| Robot, audit, and hand check | with the right crank pointing in, its grip is where a fingertip has to be at the left shaft | the right crank is released first and clamped last |
| Robot, audit | the left L-handle: no posture of the arm is clear | a crank on the left shaft too, 39.5 mm behind the right one, so the fingertips round one grip never meet the other crank |
| Hand check (U4) | the fully open chamber door lies over the cranks | the door is shut for the bin's steps (the robot shuts it with `chamber_door_powered` if it was left open) |
| Hand check (A2) | the shafts cannot be dropped into the brackets (the bores wrap past the shaft's center, which is what holds the shaft down); a third bracket's screws under the floor are 6 mm from the front-right leg | the shafts go in from the front along their axes; the right shaft's front support is a 6 mm plate on the leg's front face, two M4 from the front |
| Drawing check | a Ø8 lobe leaves no wall round a Ø5 shaft set 1.5 mm off center; collars would not pass the brackets' bores | Ø10 lobes (1 mm wall), each with a set screw; E-clips as the bin's stop |
| Robot, audit | on the grip block the fingertip, 31 mm thick behind its pad, touches the front-right leg; the arm's last wrist joint is on the guard sill; from the right of the opening the forearm's wrist end is where the open guard door's handle is | a narrower web, further left and 4 mm higher; the cart stands left of the opening for this job |
| Interference, the module's sweep | moved 12 mm left with 46 mm flanges, the block met the build module's flange, which passes at x 64 on the module's way out (97 mm³) | a 24 mm web between 30 mm flanges (the module's block is 40 between 56) at x 73 to 103: 9 mm from the module's flange, and the fingertip 4 mm inside the leg |

Considered and not drawn: linking the two shafts (gears, a belt or parallel cranks) so one handle turns both. The bin hangs
between the shafts and the back-right chamber leg stands 1.5 mm from the right one, so a link has nowhere to run. A bin that tilts
about a fixed rod on one side with one cam shaft on the other needs a tilt-then-slide path; it would halve the cranks and is the
alternative to look at if two cranks prove a nuisance.

## 4. What the robot does now

`analysis/robot/ops.py`, job `overflow_bin` (was `overflow_jar`): with the chamber door shut and the guard door open, from a cart
position left of the opening, the arm takes the right crank's grip between the tips of its pads (pads one above the other),
carries it half a turn, does the same at the left crank, takes the bin's grip block level from the front, slides the bin 234 mm
straight out over the shafts, lifts it 60 mm and carries it out over the guard sill. A clean bin goes in the same way back; the
left crank is turned first and the right one last.

Job `brush_cartridge` is the blade cartridge's job with the brush cartridge in the pocket: the same grip fin, a 27 mm pull.

The alloy change, in order (the hand steps are `operations.md` U4, M2 and M2b):

1. After the last layer and the cool-down, with the bed still flush with the floor: blade cartridge out, the alloy's brush
   cartridge in.
2. Chamber door shut, gas loop on; the recoater makes its passes (six in `operations.md`; the count is a bench result).
   Everything it reaches goes down the slot.
3. Plate out through the door, or the module out through the floor (`requirements-later.md` §4, routes 1 and 2; unchanged here).
   Where the bed's own loose powder goes is open (section 6).
4. Vacuum: the front band only (section 5).
5. Brush cartridge out, to the alloy's kit. Chamber door shut; bin out, to the alloy's kit; the sealing land wiped.
6. The next alloy's bin, reservoir and blade cartridge in.

## 5. What the vacuum is still for

The brush reaches x −119.5 to 113.5 over y −66 to 78: 59 % of the floor and an estimated 90 to 92 % of the powder on it on M50
(57 % and 93 to 94 % on L75). The strip under the dose
chute (x −96 to −84), which the vacuum's wand cannot reach under the parked recoater, is inside that: **the gap `robot-ops.md`
recorded is closed by the brush, not by the vacuum.**

What is left for the vacuum, at an alloy change:

- **The band along the front wall** (y −95 to −66), which is in the door's opening and is where a carried plate drips. It is the
  vacuum job's first lane (y −80, x −85 to 85); the other three lanes stay in the job for a run without a brush cartridge.
- **The spill at plate exchange**, the door sill and the door's seal land.
- **Spills outside the chamber** and the glovebox.

And by hand with the vacuum at service (M3.9, or M3.11 with the monitoring hardware), because nothing on an axis reaches them: the
band along the back wall (y > 78), the pocket behind the parked recoater (x < −119.5), the strip right of the slot (x > 113.5)
and the port's rim. The catalog's note for that step names the front band, the side strips, the pocket and the rim; the band
along the back wall is missing from its text.

What the vacuum is no longer for: the blade's lane and its ridges, which is where the next build's powder is spread.

## 6. Mass balance

Per 15 mm AlSi10Mg build (dose factor 1.8, 30 µm layers, 50 % packing):

| | M50 | L75 |
|---|---|---|
| Dosed | 73 g | 165 g |
| In the bed (parts and unfused powder); how it leaves is open (below) | 41 g (30 cm³) | 92 g (68 cm³) |
| Over the slot into the bin during the build | 33 g less what stays on the floor | 73 g less what stays on the floor |
| On the floor after the last layer | 1.8–4.9 g | 2.6–7.4 g |
| Of that, swept into the bin by the brush | 1.7–4.1 g | 2.5–6.6 g |
| Left on the floor after the brush | 0.16–0.71 g | 0.17–0.79 g |
| Reaches the next alloy's powder | 3–106 mg | 3–110 mg |
| Held back under the floor | 0 (the funnel held 17 g) | 0 |

The bed's unfused powder is some ten times the floor's leftover, and nothing here is designed for it. `modules.md` §4 takes the
plate out through the door (route 1 of `requirements-later.md` §4) and does not say where the bed's loose powder goes when the
piston raises it. There are two ways, and neither is drawn or checked:

- **The bed leaves in its cylinder, with the module** (route 2), and is broken out in the glovebox. This is what this note
  recommends between alloys, because nothing of the old alloy is then spread over the floor. The swap is in air (an inert swap is
  not supported, `modules.md` §2), and the robot's module swap is checked with the plate out and the piston at the top, not with
  a bed in the cylinder.
- **The piston raises the bed in steps and the brush sweeps each step into the bin.** The bin has the room for it (bed and
  overflow of a 15 mm build together are at most 54 cm³ on M50 and 123 cm³ on L75, against 221 cm³ usable; the jar's 104 cm³
  would not have held L75's), but the bristles would have to pass over the parts standing on the plate, which is a bench question.

The reservoir's scale, the bin's weight after the build and the plate's weight close the balance: dosed = bed + bin + floor. With
the brush the floor term is under 1 g, which a 0.1 g balance on the bin resolves; with the funnel's 17 g wedge it was not closed
at all.

## 7. Checks

All on the model of `20705c9` (292 parts on M50, 291 on S25, 292 on L75; 365, 361 and 365 with the monitoring hardware; one more
with the brush cartridge), with the checkers as they stand at the end of the run. Outputs are under `analysis/out/`. Three checks were run again later on 2026-12-06, on `608ffbc`'s model: the eight interference runs, `bin_states.py` and MuJoCo. That model has the left crank as a valid solid (`813dbb8`; until then its mesh was open and inside out) and the bin's groove cut 2.6 mm wide (`e4f2088`). Their rows say what changed.

| Check | On | Result |
|---|---|---|
| Exact interference, `analysis/interference.py`: six states and twelve 25-step sweeps, OpenCascade booleans above 0.5 mm³. Four sweeps are new: the cam lobes, each crank's half turn, the bin's way out | M50, S25, L75; the same three with the monitoring hardware; M50 with the brush cartridge, with and without it | **0 overlaps in all eight runs** (`interference.md`, `interference-brush.md`, `variants/`, `monitoring/mech/`). Run again on `608ffbc`'s model: **0 overlaps in all eight again**, with the same tightest gaps. Two things changed. The left crank against its grip is no longer met as a designed contact; the broken mesh made it, and the right side never showed it. The bin O-ring's gaps are 0.3 mm smaller, because its groove, and the ring drawn in it, is 0.3 mm wider |
| Overlaps in combined states, `analysis/mech/bin_states.py`: a crank part-way round with the chamber door open, the left crank with the right one released, the released bin with the door at eight angles, the module along its way out | M50 (292 parts, 140 states) | **0 overlaps that are not designed contacts** in 2,476 pairs intersected exactly; the six designed contacts met are the cranks and the lobes on their shafts, the E-clips in their grooves and the fin's stub on the bin (`mech/bin_states-M50.md`). Run again on `608ffbc`'s model: the same, contact for contact |
| Robot, `analysis/robot/ops.py` (UR12e and 2F-85 on the MiR250; every frame checked for collision against the model) | the whole job list on M50, with the plate, module and bin jobs on S25 and L75, with and without the monitoring hardware; the brush cartridge's and the vacuum's jobs with the brush fitted | **All pass.** The 22 jobs (M50's 14; the plate, module and bin jobs on S25 and L75) with and without the monitoring hardware; every job that existed before gives the figures it gave at `6e97f5f`. The bin: 626 frames, 34.9 s, 1.0 mm, elbow 50.5 %, 70 N at each grip. The brush cartridge: 393 frames, 22.9 s, 2.0 mm, with and without the monitoring hardware. The vacuum with its front band: 686 frames, 39.3 s, 3.0 mm, with the blade or the brush cartridge fitted (`robot/ops_recovery*.md`) |
| By hand, `analysis/ops/run_ops.py` (a hand, a forearm and the tool; reach and removal path) | M50's whole catalog, with and without the monitoring hardware; S25 and L75 over the ten operations the bin, the brush or the door touch; M50 with the brush cartridge fitted | M50: 105 pass / 1 warn / 22 fail (99 / 1 / 23 on `6e97f5f`), and 107 / 1 / 22 with the monitoring hardware (101 / 1 / 23). No step that existed before changed its result; the bin's new steps pass (A2.12–A2.20, U4.7–U4.12); the fail that went is the funnel's four screws; M10.4, the bin sensor's nuts, fails as the jar sensor's did. S25 and L75: 75 / 1 / 13 each, step for step the same as M50 over those ten operations; with the monitoring hardware 15 / 0 / 3 each over U4, M3 and M8 (13 / 0 / 3), the three being M8.1–M8.3. With the brush cartridge: 14 / 0 / 0 over M2b, U4 and M3, after M2b's first run failed and its reach and path were corrected (`ops/results-*-recovery*.md`; [`operations.md`](operations.md)) |
| The chamber at vacuum, CalculiX (`analysis/fea/fea.py` cases 1, 1b and 1f), with the bin's load in place of the funnel's: 502 N inside its 2-047 ring (49.5 cm²) on its flange's land round the 144 mm slot, and the outlet plenum's land ending at x 80 | the frame and floor plate, open top (137,463 nodes) and with the lid (273,951) | **Pass.** Open top: 54.1 MPa at the door opening's corner (54.4 with the funnel), yield safety factor 5.1, 2.0 against a welded HAZ, Goodman 2.7. With the lid: 30.3 MPa (27.6), now at the back wall's foot (x 60, y 95, z 8), where the bin's land comes within 9 mm of the wall; yield safety factor 9.1 (10.0), Goodman 4.9; +20 mbar 0.6 MPa. The floor joint stays closed: σz −13.4 to +0.27 MPa open-top and −8.6 to +0.16 MPa with the lid, against 8.3 MPa of screw preload on the land (case 1f, unchanged: separation factor 4.1 or more) ([`fea.md`](analysis/out/fea/fea.md)) |
| Joint sweeps and effort, MuJoCo (`analysis/mujoco_check.py`): the lobes on a slide joint and the cranks on hinges about their shafts, swept with the other seven axes | M50 on `e4f2088`'s model (133 bodies, 6,625 convex pieces; 36 min with an empty decomposition cache) | **No contact that is not designed:** the lobes and both cranks touch only their own shafts (the lobe is modeled solid round its shaft, the cranks are welded to theirs), and the other axes meet what they met in `928eea4`'s run. Effort on the seven driven axes is unchanged (the door: 1.42 N·m peak, 1.08 N·m holding); let go anywhere from 0 to 95°, the door still moves 0.09° at most. The tray-transit cases moved with the process module's mass (94.4 kg, was 95.1): at the assumed 6 m/s² sideways it slides 0.88 mm (0.45), and at the combined 2, 2 and −3 m/s² all four of its feet leave the tray for a moment (one stayed down before; the rack and the gas module keep one down). Those accelerations are assumed: no Kardex or Modula figure was found ([`mujoco.md`](analysis/out/mujoco.md)). Run again on `608ffbc`'s model (7.2 min with the cache warm): the same contacts, efforts and tray-transit figures. The left crank now meets its shaft 2.5 mm deep, as the right one does (the broken mesh gave 2.62), and the model has 6,607 convex pieces (6,625): twelve parts were decomposed again, both cranks and ten sets of screws, inserts and dowels, and CoACD's piece counts vary from run to run |
| Gas-flow CFD input, `analysis/cfd/make_case.py` on `6e97f5f`'s model and on this one | coarse and fine meshes | **byte for byte the same (14 files each):** the plenum's right end was cut back outside its cavity, and the overflow slot is not in the CFD's domain (a wall there, as before), so the committed solutions stand and were not re-solved |
| Hand calculation, `analysis/mech/overflow_bin.py` | the funnel's hold-back, the bin's volume, the ring's load, the cam, the cranks' side load on the shafts, sliding out | section 3 (`mech/overflow_bin.md`); nothing measured |
| Carry-over, `analysis/powder/recovery_compare.py` | four tools, M50 and L75, each with a low and a high case | section 2 (`powder/recovery.md`); estimates |
| Seals, `analysis/seals/seals.py` | the bin's gland among the model's glands | the 2-047's gland: 26 % squeeze with the flange on the floor (19–31 % over the tolerances), 0.3 % stretch; its fill at the worst tolerance, warm, was 96 % in a 2.3 mm groove (the funnel's gland: 94 %), above the 90 % margin like the model's fifteen other 1.78 mm face glands; with the groove cut 2.6 mm wide (`e4f2088`, section 8) it is 84 % (72 % nominal), and the gland passes. Permeation through all 27 glands: 2.21 ppm O₂/h (2.18); 2.17 once `seals.py` stopped counting the overflow's two KF-40 centering rings, later the same day. **A full bin is now the deepest powder bed in the vacuum**, 85 mm at its front end: an unthrottled pump-down would push on it with 0.90 × its weight, so the soft-pump start has to hold V/S ≥ 24 s (it was 16 s, set by the L reservoir, while the jar was 47 mm): 1.4 min to 1 mbar instead of 1.1, three purge cycles in about 12 min instead of 11 (`seals/seals.md`, `seals/vacuum_purge.md`; [`seals.md`](seals.md) §6) |
| Mass on the tray, `analysis/mass_budget.py` | the bin, its shafts and brackets in place of the funnel block, port, jar and clamp | 290.4 kg on the tray (291.1 with the funnel block, port, jar and clamp); the process module 94.4 kg (95.1), tipping at 0.68 g (0.69) (`mass.md`) |
| The robot's features, `analysis/robot/automation_check.py` | the bin's grip block and the cartridge's fin among the model's features | 0 overlaps for the 13 automation parts in five states and the sweeps of the bin, the door, the drawer, the guard door and the recoater, M50 (`robot/automation_interference.md`) |
| BOM, `analysis/audit/completeness.py` and `bom_reconcile.py` | every drawn part against a BOM line; every quoted total against `bom.csv` | every part of the bin maps to a line (M4, A1, FX); the audit's 2 missing and 9 inconsistent parts are the same as on 2026-12-05; all 39 checks of `bom_reconcile.py` agree on $88,256 – $177,860 in 67 lines ([`completeness-audit.md`](completeness-audit.md), `audit/bom-reconcile.md`) |

**Tightest gaps, the same on every variant:**

- **The build module on its way out:** 2.69 mm from the bin's cam brackets (86 mm along its path), 9.0 mm from the bin's grip
  block (121 mm), 13.5 mm from the bin.
- **The bin on its way out:** 1.0 mm from its brackets and from the right shaft's front support plate, 2.0 mm from the outlet
  plenum.
- **The lobes, turned down:** 1.0 mm from the brackets, 1.5 mm from the E-clips.
- **The cranks:** the left one passes 4.0 mm from the bin's grip fin; the right one's grip ends 39 mm from the front-right
  optics post.
- **The chamber door:** as it turns, the door balance's right shaft is 14.3 mm from the front support plate.
- **The brush:** the bristles are drawn 0.05 mm over the floor and the module's top (in use they bear on both), 1.55 mm from
  the plate rim wiper; the holder is 3.0 mm from the dose chute.

**The spreading checks were not re-run, because nothing in them changed.** The spreading model and the DEM
(`analysis/powder/powder_theory.py`, `dem_spread.py`; `powder-spreading.md`) work on the blade, the layer and the dose and do not
read the model; the slot, the bin and the brush are in none of them, and the blade cartridge is as it was (104 mm, y −52 to 52). What the longer slot changes for spreading is
only where the blade's surplus falls: the slot now reaches 14 mm past the blade's front end and 26 mm past its back end, where
the 104 mm slot ended level with it.

**Not re-run, and what each needs:**

- **The assembly sequence and the machining, shop, outsourcing and robot-build lists** still name the funnel block, the port
  and the jar: `analysis/assembly/` (`run_assembly.py`, `sequence.py`), `analysis/machining/` (`inventory.py`, `hours.py`,
  `setup_plan.py`), `analysis/route/route_calcs.py`, `cad/render_build.py`'s storyboard, `cad/render_machining.py`,
  `cad/robotbuild/kit_table.py`, `cad/vendor_parts.py`, `cad/oem/contact_check.py`, and the notes they write (`assembly.md`,
  `build-sequence.md`, `machining.md`, `robot-build/`). The first tall model, `cad/lpbf_model.py`, keeps its jar.
  - **Done since (2026-12-06):** the assembly (`sequence.py`, `run_assembly.py`: run 16, with the bin's steps planned but
    not recorded, [assembly.md](assembly.md) round 11); the machining chain (`inventory.py`, `dfm.py`, `setup_plan.py`,
    `hours.py`: 68 parts and 331.0 h, [machining.md](machining.md)); `route_calcs.py`
    ([robot-build/manufacturing-route.md](robot-build/manufacturing-route.md)); `render_build.py`'s storyboard,
    `render_machining.py` and `build-sequence.md` (build animation version 5); `kit_table.py`, re-run on version 5's
    renderer; `vendor_parts.py` and `contact_check.py`; and the notes they write.
  - **Still open:** the robot-build video's own data (`robot-build/hud.json`, `times.csv`), which is still the published
    video's; a recorded assembly run with the bin; and the shop and outsourcing lists (`analysis/shop/`,
    `analysis/outsourcing/`, `outsourcing.md`).

## 8. Open, and the bench checks that replace the estimates

| Open | What settles it |
|---|---|
| Every carry-over figure | the tracer run in section 2 (17-4 PH, then AlSi10Mg, magnet) with each tool |
| Bristle material and shedding | 500 strokes over a clean plate with each candidate strip (natural fiber, conductive nylon, carbon fiber); count bristles on a tack cloth; measure the strip's resistance to ground |
| How many brush passes | weigh what each of the first five passes brings to the bin |
| The ring seals after a powdery land is wiped | pressure-rise test of the clamped bin after ten dirty cycles |
| Ring load, friction, the torque at the crank | a load cell under one lobe, a torque wrench on a crank, ten cycles |
| A stop or detent for the cranks at "in" and "out" | not drawn; friction holds the cam within ±30° of the top in the lowest case, and a detent makes the two positions certain |
| A sensor that tells clamped from released | the present sensor sees the bin's rail in both; a second sensor on a lobe, or a flag on a crank, is not drawn |
| A cap for the bin in transit | not drawn; the bin leaves open, and its powder is a combustible metal powder |
| The robot follows a crank whose shaft bends up to 1 mm | force control or 1 mm of compliance at the grip; the job's path is a circle about the nominal axis |
| The cart's position for the bin job is left of the opening | from the right the forearm meets the open guard door's handle; moving that handle up the door would free the right side, and was not tried |
| The bin sensor's M12 nuts (M10.4) | fail the hand check as the jar sensor's did; the bracket needs an open slot or a clip mount |
| ~~The bin's O-ring groove is 2.3 mm wide, like the other face glands: 96 % fill at the worst tolerance, warm~~ | **Done 2026-12-06:** cut 2.6 mm wide (`BIN["groove_w"]` in `cad/lpbf_low.py`). `seals.py` re-run: fill 72 % nominal, 83 % cold and 84 % warm at the worst tolerance (was 82 / 94 / 96), verdict OK; squeeze unchanged (26 %, 19–31 %). Lands on the 6 mm flange: 1.5 mm inside the groove (over the bin's wall) and 1.9 mm outside it (was 2.2) |
| A full bin sets the soft-pump start (V/S ≥ 24 s; the L reservoir alone needs 16 s) | keep the start at the 25 s `vacuum-and-purge.md` already uses, or empty the bin before powder stands more than 56 mm deep at its front end |
| The bed's unfused powder: out with the module, or raised in steps and brushed into the bin | section 6; `requirements-later.md` §4 |

## 9. For byu-vcl's videos

Pin the model at the head of this run, which the PR comment that closes the run names. The model (`cad/lpbf_low.py`,
`cad/joints.py`, `cad/automation.py`, `cad/module_params.py`) was last changed in `20705c9`: its geometry and its part names are the
same at every later commit of the run. The later commits change the checkers (the vacuum job's first lane in
`analysis/robot/ops.py`, the brush cartridge's hand steps in `analysis/ops/operations.py`, the bin's seal in
`analysis/seals/seals.py`, the bin's rules in `analysis/audit/completeness.py`), their outputs, the BOM and the notes.

Part names that changed since `6e97f5f` (the names the videos' scripts match on):

| Gone | In its place |
|---|---|
| `Overflow funnel block (316L, bolted, FKM face O-ring)` | nothing (the slot opens into the bin) |
| `Overflow funnel O-ring (FKM 75A 2-042, face seal under the floor)` | `Overflow bin O-ring (FKM 75A 2-047, face seal on the floor's underside)` |
| `Overflow port (KF-40, weld stub to 40 mm)` | nothing |
| `Overflow jar (KF-40 flange on a 2.5 in. 316L cup, 47 mm, ~104 cm3, welded bottom)` | `Overflow bin (316L, 1.5 mm, welded: 27 x 148 mm mouth under the slot, 52 mm deep, 85 mm in front; ~260 cm3; face O-ring in its flange, a Nitronic 60 lift rail on each long wall)` |
| `Overflow clamp (KF-40 toggle, MKS 100318805; lever to the front)` | `Overflow bin cam shafts (…)`, `Overflow bin cam lobes, front (…)` and `…, back (…)`, `Overflow bin cam crank, left (…)` and `…, right (…)`, `Overflow bin crank grip, left (…)` and `…, right (…)`, `Overflow bin cam brackets (4 x 6061: …)`, `Overflow bin shaft front support (…)`, `Overflow bin shaft retaining rings (…)` |
| `Overflow jar grip fin (6061: tab on the cup, riser at x 117-125, I-section grip block at y -156 to -126, z -65 to -25, for the 2F-85)` | `Overflow bin grip fin (6061: a 12 x 12 stub from the bin's front wall to an I-section grip block at y -104 to -74, z -108 to -68, for the 2F-85)` |
| `Overflow-jar present sensor (inductive M12, PNP)` | `Overflow-bin present sensor (inductive M12, PNP)` |
| `Overflow-jar sensor bracket (6061, 6 mm, on the front-right leg)` | `Overflow-bin sensor bracket (6061, 6 mm, on the front-right leg)` |
| `Jar-sensor bracket screws, M4 x 10 316, …` | `Bin-sensor bracket screws, M4 x 10 316, …` |
| `Overflow-funnel screws, M4 x 12 316, counterbored (4 x …)` and `Overflow-funnel helical inserts, M4 x 6 18-8, in the floor (4 x …)` | `Overflow-bin bracket screws, M4 x 12 316, counterbored (8 x …)`, `Overflow-bin bracket helical inserts, M4 x 6 18-8, in the floor (8 x …)`, `Bin-shaft front support screws, M4 x 12 316, into the front-right leg (2 x …)` |

Only with `LPBF_BRUSH=1`: `Brush holder (6061, 18 x 31, quick-swap: the blade holder's blank, M3 holes in both long faces)`,
`Recoater brush strips (…)`, `Recoater brush bristles (…)` and `Brush-strip screws, M3 x 8 316 (…)` take the place of
`Blade holder (6061, 18 x 31, quick-swap)`, `HSS recoater blade (1.5 mm, wide nose)` and `Blade screws, M3 x 8 316 (…)`. The
`Blade-cartridge grip fin (…)` is drawn in both.

Unchanged in name, changed in shape: the chamber floor plate (the slot is 20 × 144, y −66 to 78), the cross-flow outlet plenum (its
right end is cut back 4 mm), the chamber legs (two M4 holes in the front-right leg's front face).

Other names a script may use:

| Was | Is |
|---|---|
| motion groups `cartridge, door, drawer, gdoor, module, piston, recoater, zstage` | the same, plus `bin` (path: 3 mm down, 260 mm out), `bincam` (the lobes, −3 to 0 mm), `bincrank` (the right crank, −180° to 0) and `bincrankl` (the left crank, 0 to 180°) |
| motion kinds `tx, ty, tz, rx, path` | plus `ry`: rotation about a line along y through `MOTION[g]["axis"] = (x, z)` |
| `lpbf_low.JAR` | `lpbf_low.BIN`, `lpbf_low.BIN_PATH`, `lpbf_low.BIN_RELEASED`, `lpbf_low.BRUSH` |
| `module_params` slot span y −52 to 52 | `module_params.OVF_Y = (-66.0, 78.0)` |
| robot job `overflow_jar` | `overflow_bin`; new job `brush_cartridge` |
| joint key `funnel` | `bin_brackets`; new `bin_front_support`; `jar_sensor` keeps its key |
| – | `LPBF_BRUSH=1` or `build(brush=True)` draws the brush cartridge in place of the blade cartridge |

byu-vcl's own candidate (`brush.py`) widened the slot to y −90 to 90 and kept the funnel, the port and the jar. Here the slot is
y −66 to 78 and there is no funnel, port, jar or clamp to show: a video of the alloy change shows the brush cartridge going into the
recoater arm, the recoater sweeping, two cranks being turned and the bin sliding out.
