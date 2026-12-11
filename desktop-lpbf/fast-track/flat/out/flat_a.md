# Flat parts, worker A: 26 of FT-1's made pieces (#294)

Made 2026-12-11 04:14 UTC by `flat/flat_a.py` (`/tmp/venv/bin/python desktop-lpbf/fast-track/flat/flat_a.py`; `--check` adds the
assembly checks). Each flat layer is drawn in its machined piece's part frame (fab/parts.py's `pos`), so containment is a
boolean against parts.py's solid: *inside* means the flat version takes no space the machined piece did not (holes the
piece already had excepted). Files: `out/dxf/<pid>.dxf` (cut geometry on layer 0 at the cut size: taps at the tap drill,
c'sinks at the through hole; bend lines on `BEND`; mm), `out/step/<pid>.step` (as made, part frame; blanks in their
sheet frame), `out/step-machined/<pid>.step` (the pieces that stay machined, for a CNC quote), `out/flat_a.json`.
Vendors were not contacted; OSH Cut's rules are from its public catalog (read 2026-12-11), and every layer was checked
against them (hole sizes, walls, taps, c'sinks, bends, sheet size, one part per file): no errors.

**Assembly checks** (`world_parts()`, keyed by the ft_model Part *name*: ft_model's pid is `MK-09` for six parts):
- **FT-1, bed d40:** 0 clashes, 0 beam hits, 9 contacts (ft_checks' joint list) with 11 ft_model parts swapped for their flat versions; gaps under 3 mm: Head-plate top flange on both cross-beams to SCANLAB hurrySCAN 25 0.00, Piston-stage bracket plate and riser to T-slot base and support rails 0.00, Piston-stage bracket plate and riser to Zaber X-VSR20A-E01 piston stage 0.15, Head-plate gussets, 3 to hurrySCAN 45 deg input-mirror block 0.44, Piston-stage bracket plate and riser to Bracket-plate screws to the base rails, M6 0.47, Scan-head flange plate to hurrySCAN input turret 1.00, Inner clamp ring, Ø120 to Window ring, Ø100 seat 1.91, Stage shield to Carriage bracket and arm 2.00, Stage shield to Zaber X-LSM150B-E03 recoater stage 2.59, Inner clamp ring, Ø120 to Quarter-turn latch 2.73.
- **FT-1, bed t3:** 0 clashes, 0 beam hits, 9 contacts (ft_checks' joint list) with 11 ft_model parts swapped for their flat versions; gaps under 3 mm: Head-plate top flange on both cross-beams to SCANLAB hurrySCAN 25 0.00, Piston-stage bracket plate and riser to T-slot base and support rails 0.00, Piston-stage bracket plate and riser to Zaber X-VSR20A-E01 piston stage 0.15, Head-plate gussets, 3 to hurrySCAN 45 deg input-mirror block 0.44, Piston-stage bracket plate and riser to Bracket-plate screws to the base rails, M6 0.47, Scan-head flange plate to hurrySCAN input turret 1.00, Inner clamp ring, Ø120 to Window ring, Ø100 seat 1.91, Stage shield to Carriage bracket and arm 2.00, Stage shield to Zaber X-LSM150B-E03 recoater stage 2.59, Inner clamp ring, Ø120 to Quarter-turn latch 2.73.

| Piece | Becomes / why it stays | Vendor | Material, thickness | Bends | Taps | C'sinks | Hardware | Hand work left | Setups mill+lathe | Containment |
|---|---|---|---|---|---|---|---|---|---|---|
| MK-01 | flat: through features, taps and the overflow cut-out all laser-cut; only the 4 panel-stud counterbores stay (hand, drill press) | OSH Cut | MK-01: 6061 T6 0.375 in. | - | M5 x 4 | M3 (bot) x 8 | - | counterbore the 4 panel-stud holes (20 min); tap 11 x M3 through by hand in the cut Ø2.5 holes (OSH Cut taps M3 only to 9 mm deep) (15 min) | 2+0 -> 0+0 | inside |
| MK-09a | flat: a plate with through holes: countersinks for the head screws and gussets, T-nut slots for the top flange | OSH Cut | MK-09a: 6061 T6 0.5 in. | - | M5 x 4 | M6 (top) x 4, M5 (bot) x 6 | DIN 557 M5 square nut (top-flange T-nut slots) x 4 | drop the 4 DIN 557 M5 square nuts into the top-edge windows at assembly (2 min) | 3+0 -> 0+0 | 18.3 cm3 outside |
| MK-09c | machined, simplified: OSH Cut's check rejected the bent 3/16 in. L (insufficient flange support: its 4.0 mm tooling radius and the holes inside the minimum flange), and the plate leg cannot grow (the front gusset): bought angle, sawn and drilled, needs no mill **Simplest:** 6061-T6 unequal angle 1-1/2 x 1 x 3/16 in. sawn 30 long (4 from one 6 in. length; PN not read): the 1 in. leg on the plate (5 mm clear of the front gusset, where parts.py's 1-1/2 in. leg overlapped it by 6.8), the 1-1/2 in. leg on the beam as before; 2 x Ø5.5 and 1 x Ø6.6 on the drill press against a stop. Mill 2 -> 0 | (shop) | - | - | - | - | - | drill press, 4 brackets against a stop (30 min) | 2+0 -> 0+0 | inside |
| MK-09d | flat: a plate with through holes; c'bores become countersinks for flat heads | OSH Cut | MK-09d: 6061 T6 0.5 in. | - | - | M6 (top) x 4, M5 (top) x 10 | - | - | 2+0 -> 0+0 | 16.9 cm3 outside |
| MK-09e | flat: a triangle with 4 edge taps: the taps become T-nut slots with captive square nuts | OSH Cut | MK-09e: 6061 T6 0.375 in. x 3 | - | - | - | DIN 557 M5 square nut (T-nut slots) x 4 | drop 4 DIN 557 M5 square nuts per gusset into its windows at assembly (3 min) | 3+0 -> 0+0 | 4.2 cm3 outside |
| MK-09f | flat: a plate with through holes | OSH Cut | MK-09f: 6061 T6 0.375 in. | - | M5 x 4 | M5 (top) x 4 | - | - | 2+0 -> 0+0 | inside |
| MK-18a | flat: a block milled from 2-1/2 in. bar only to hold a target at the powder plane: a 1/4 in. plate on four bought M5 x 45 hex standoffs does it (OSH Cut's check rejected the bent C-channel: press-brake collision, taps in the bends' keep-out) | OSH Cut | MK-18a: 6061 T6 0.25 in. | - | M3 x 4 | M5 (top) x 4 | M5 x 45 hex standoff, aluminum, 8 mm AF, male-female (bought; male end into the deck's gland taps) x 4, M5 x 10 ISO 10642 flat head (plate to standoff) x 4 | measure the stand's top on the deck; shim washers under the standoffs if the S1 check needs +-0.05 (10 min) | 2+0 -> 0+0 | inside |
| MK-18b | already sheet: already a laser-cut plate; OSH Cut now countersinks its 4 holes | OSH Cut | MK-18b: 6061 T6 0.125 in. x 2 | - | - | M3 (top) x 4 | - | - | 0+0 -> 0+0 | inside |
| MK-22a | flat: the SM1 thread goes to a bought SM1-threaded cage plate; what is left is a plate with holes | OSH Cut | MK-22a: 6061 T6 0.188 in. | - | - | 4-40 (bot) x 4, M4 (top) x 4 | Thorlabs CP33/M class SM1-threaded 30 mm cage plate (bought) x 1, Thorlabs ER-series Ø6 cage rods, 4-40 tapped end (bought) x 4, 4-40 x 1/4 in. flat-head screw x 4 | - | 2+0 -> 0+0 | inside |
| MK-22b | stays machined: the Ø40.10 clamp bore runs along the block's 25 mm thickness, and the 2 x M6 bolts to the beam run 67 mm through its height in the same plane: a plate stack cannot carry both (a stack across the bore puts the bolts in-plane, a stack along it staircases the bore) **Simplest:** bore and outline only: saw 72 mm off the 1 x 3-1/2 in. bar and keep its 25.4 thickness (no flip to face 25.0: the block is 0.4 mm longer along the collimator, still under the beam); one mill setup cuts the outline and the Ø40.10 bore; the 2 x M6 (Ø6.6 x 67 through, Ø11 x 6.6 c'bore) and the M5 clamp-screw hole go to the drill press; the slit to the bandsaw as before. Mill 4 -> 1 | (shop) | - | - | - | - | - | drill press (25 min) | 4+0 -> 1+0 | 1.6 cm3 outside |
| MK-02a | machined, simplified: the window's seat (Ø100.5 +0.10/0, floor flat 0.02) is milled; the outline, aperture and holes come laser-cut on a 3/8 in. blank, so one setup remains **Simplest:** OSH Cut cuts a 3/8 in. blank with the Ø120 outline, the Ø90 aperture and 8 x Ø3.4; its rolled underside is the gasket face; one setup faces the top to 7.5 and cuts the Ø100.5 seat. Mill 2 -> 1 | OSH Cut | MK-02a-blank: 6061 T6 0.375 in. | - | - | - | - | - | 2+0 -> 1+0 | inside |
| MK-02b | flat: a stack: a 0.032 in. spacer is the window recess, a 3/16 in. plate carries the bore and the countersinks, a 1/8 in. ring bonded on is the tube's spigot | OSH Cut | MK-02b-1: 5052 H32 0.032 in.; MK-02b-2: 6061 T6 0.188 in.; MK-02b-3: 6061 T6 0.125 in. | - | - | M3 (top) x 8 | - | bond the spigot ring on the flange plate about its Ø88 bore (structural epoxy, by eye to 0.2 mm), cure overnight (15 min) | 2+0 -> 0+0 | inside |
| MK-02c | flat: a ring with taps | OSH Cut | MK-02c: 6061 T6 0.25 in. | - | M3 x 8, M4 x 4 | - | - | - | 1+0 -> 0+0 | 1.7 cm3 outside |
| MK-02d | flat: the slide pocket becomes a through-cut in a 0.063 in. spacer on a 3/16 in. base | OSH Cut | MK-02d-1: 6061 T6 0.188 in.; MK-02d-2: 6061 T6 0.063 in. | - | - | - | - | - | 1+0 -> 0+0 | 3.5 cm3 outside |
| MK-02e | flat: a ring with clearance holes | OSH Cut | MK-02e: 6061 T6 0.375 in. | - | - | - | - | - | 1+0 -> 0+0 | inside |
| MK-10a | stays machined: OSH Cut's tube laser has no 3-3/4 in. tube: its 3.5 x 0.125 in. (ID 82.6) would clip the beam (needs Ø88), and its 4 x 0.125 in. (OD 101.6) would need both spigots re-cut and 3.2 mm more radius in the box; the bought 3-3/4 in. tube is sawn, faced, bored and slit as before **Simplest:** the 8 x M3 toggle-clamp taps go to the drill press (tube in a V-block, positions from a wrap-around paper template, before slitting); sawing, facing both ends and the lower end's counterbore stay on the lathe (two chuckings: both ends butt on the flange and the collar). Mill 2 -> 0, lathe 2 -> 2 | (shop) | - | - | - | - | - | drill press (25 min) | 2+2 -> 0+2 | inside |
| MK-10c | stays machined: the lens seat (Ø121.2 x 34 deep on a 6 mm floor) and the tube spigot under it are one 1-3/4 in. piece **Simplest:** the on-its-side setup goes: the 2 x M3 interlock-switch taps and the 2 x M4 set-screw taps are radial holes, drilled and tapped on the drill press with the collar in a V-block. Mill 3 -> 2. A laser-cut stack (1/4 in. floor with the Ø80 bore, 3/4 + 1/2 in. rings cut Ø121.4, the Ø87 spigot as a bonded 1/8 in. ring like MK-02b) would take it to 0, not drawn here | (shop) | - | - | - | - | - | drill press (15 min) | 3+0 -> 2+0 | inside |
| MK-15a | flat: a plate with through holes | OSH Cut | MK-15a: 6061 T6 0.375 in. | - | - | M5 (bot) x 4 | - | - | 2+0 -> 0+0 | inside |
| MK-15b | flat: a block with 8 taps: two 3/8 in. plates (the lower one tapped) on a 0.050 in. shim | OSH Cut | MK-15b-1: 6061 T6 0.05 in.; MK-15b-2: 6061 T6 0.375 in.; MK-15b-3: 6061 T6 0.375 in. | - | M5 x 4, M6 x 4 | - | - | - | 2+0 -> 0+0 | 1.8 cm3 outside |
| MK-15c | machined, simplified: the AE face (flat 0.02, Ra 1.6) and the rod's path to the sensor must be one solid (each bolted joint in a stack attenuates acoustic emission), and the rod bore is held square to the base within 0.02. Simplified: the lead pocket opens to the bottom too (cut in the bottom-up setup, not its own), and the M4 clamp-screw hole goes to the drill press **Simplest:** lead pocket opened to the bottom (cut in the bottom-up setup), clamp-screw hole on the drill press: mill 4 -> 2 | (shop) | - | - | - | - | - | drill press (15 min) | 4+0 -> 2+0 | inside |
| MK-19 | machined, simplified: the AS568-026 face groove (floor Ra 0.8) and the window seat (flat 0.02) stay milled; the outline, aperture and holes come laser-cut **Simplest:** from OSH Cut blanks (outline, aperture, 4 holes cut); both setups stay (face groove below, window seat above) but no longer profile or drill | OSH Cut | MK-19-blank: 6061 T6 0.375 in. x 3 | - | - | - | - | - | 2+0 -> 2+0 | inside |
| MK-20a | flat: a disc with one tapped hole | OSH Cut | MK-20a: 6061 T6 0.188 in. | - | M6 x 1 | - | - | - | 0+2 -> 0+0 | inside |
| MK-20c | stays machined: C-mount threads (1-32 UN, inside and outside) and the wedge faces at 1.67 / 3.39 / 2.34 deg: turned **Simplest:** already the minimum: the two C-mount threads face opposite ways (two chuckings) and the angles need the sine vise; one batch of three shares the lathe set-ups. A bought C-mount tilt adapter would replace them (not sourced here) | (shop) | - | - | - | - | - | - | 0+2 -> 0+2 | inside |
| MK-12 | already sheet: already bent sheet; re-drawn as one bent solid for OSH Cut, with the carriage slot run on through the top/skirt bend (it ended 0.2 mm from it), square-ended and 17 mm wide so the bent carriage brackets clear it | OSH Cut | MK-12: 304 0.036 in. | MK-12: 2 x 90 deg, r 0.9 | - | - | - | - | 0+0 -> 0+0 | 0.1 cm3 outside |
| MK-17b | already sheet: already bent sheet; re-drawn as one bent solid of uniform thickness for OSH Cut | OSH Cut | MK-17b: 5052 H32 0.08 in. | MK-17b: 2 x 90 deg, r 2.0 | - | - | - | - | 0+0 -> 0+0 | 0.1 cm3 outside |
| MK-07 | stays machined: two AS568-112 rod-seal grooves (Parker gland, Ra 0.8) in a 12.95 throat and a face O-ring groove (Ra 0.4 face): lathe and mill **Simplest:** already the minimum: the top face (face seal, Ra 0.4) with its groove and the bottom face with the 4 c'bores are two mill setups, and the throat with its two internal grooves one 4-jaw chucking. A laser-cut 1/2 in. blank (outline, 4 x Ø5.5, a Ø10 pilot) would shorten them, not remove one | (shop) | - | - | - | - | - | - | 2+1 -> 2+1 | inside |

## Judgment calls

- **MK-01 deck: 3/8 in. 6061 at OSH Cut, not MIC-6.** SendCutSend's 3/8 in. MIC-6 (+-0.13, flat) was the first pick,
  but SendCutSend cuts no hole under half the thickness (4.8 mm), and the deck has 19 M3 holes. OSH Cut's 3/8 in. 6061
  is +-0.43 mm and rolled-flat. The deck is 0.48 mm thinner, so everything on it (stage, recoater, both well blocks)
  sits 0.48 mm lower and the powder plane is 0.48 mm under the focal plane: either set it at commissioning, or keep
  ft_model's 10.0 with a 0.020 in. 304 shim sheet under the deck (+0.03). The panel-stud counterbores are a 20 min hand
  job (Ø11 x 3.5 below, Ø16 x 3.5 above, a 2.5 mm web; the stud's weld base height is an estimate: measure it). OSH Cut
  taps M3 only to 3 x its major diameter (9 mm), under the 9.53 deck, so the 11 M3 holes (stage base, shield foot) are
  cut at the 2.5 tap drill and tapped by hand (15 min); OSH Cut taps the 4 x M5.
- **The gantry stays at least as stiff.** The flange plate and top flange go to 1/2 in. (12.7, was 12.0), the gussets to
  3/8 in. (was 5/16), the brackets are bought 6061 angle 1-1/2 x 1 x 3/16 in. (the beam leg as parts.py's, the plate
  leg 25.4 for 38.1). Only the far-side plate goes
  thinner (3/8 in., 9.53 for 10.0: 5 % less in-plane stiffness); give it 1/2 in. too if the FEA wants the margin
  (61.6 Hz against 60): it would stand 2.7 mm proud of its envelope toward the far brackets, which slide on their T-nuts.
- **Edge taps become T-nut slots.** The flange plate's top edge and each gusset's two edges get a 5.5 slot and an
  8.4 x 4.4 window for a DIN 557 M5 square nut (8 mm, inside the 12.7 and 9.53 plates). All SHCS in counterbores become
  ISO 10642 flat heads in OSH Cut countersinks.
- **Joints moved** (both sides are in this set): the bracket taps on both head plates go to 2 per end, 16 mm from the
  end and 7 mm either side of the beam's center line (were 10 and 25 on it), for the brackets' 1 in. leg on the plate.
  parts.py's 1-1/2 in. leg overlapped the gusset at y -100.6 by 6.8 mm, and its holes (14.8 and 29.8 from its corner)
  never met the plate's taps (10 and 25). The top flange's first plate screw moves from 40 to 50 mm (at 40 the slot,
  and parts.py's tap, run into the front gusset's screw hole) and sits 7.5 mm from the head face (was 6.0: the Ø11.4
  c'sink left 0.65 mm to the edge). The gussets' top-edge screws sit 25 and 40 mm out (were 15 and 40): at 15 the top
  slot crossed the vertical edge's slot and cut the corner off (OSH Cut found 3 parts in the DXF).
- **After OSH Cut's own check** (run by the quotes worker on the 03:19 files): the bent C-channel target stand (MK-18a)
  collided with the press brake, so it is a 1/4 in. plate on four bought M5 x 45 male-female hex standoffs in the deck's
  gland taps (target plate holes back at (+-24, +-24)); the bent 3/16 in. bracket (MK-09c) lacked flange support at
  OSH Cut's 4.0 mm radius and cannot grow, so it is bought angle on the drill press; MK-01's M3 taps were too deep (hand
  taps); MK-09e had 3 contours (fixed above); MK-12 and MK-17b are each one bent solid of uniform thickness. MK-12's
  carriage slot ended 0.2 mm from the top/skirt bend: it now runs on through the bend and 1 mm into the skirt, so that
  bend is on the two end bridges (6 and 16 mm) and the slot opens 2.8 mm down the skirt. MK-15b is 0.050 + 3/8 + 3/8 in.
  (the quote ran the earlier 3/4 in. layer). Every layer now passes the catalog rules and the one-part-per-file check;
  OSH Cut's own check has to be re-run on the new files.
- **Window stack.** MK-02b is three layers: a 0.032 in. 5052 spacer is the 0.7 recess (gasket squeeze 18 %, was 25 %), a
  3/16 in. plate with the Ø88 bore and the c'sinks, and a 1/8 in. Ø91 x Ø88 spigot ring bonded on. The tube then sits
  0.42 mm lower (its top keeps 2.6 mm of the collar's spigot, or turn it 0.4 longer). MK-02c is 1/4 in. (0.35 thicker
  downward); the holder is 3/16 + 0.063 + 3/8 in. (15.89, was 16.52) hung from it, so the slide sits 0.65 mm higher
  (ft_model's slide is moved with it in `world_parts`) and the holder's bottom 0.28 mm higher. The 0.063 in. spacer
  gives the 1.1 slide 0.3-0.7 mm of play; 0.050 in. sheet (1.27 +-0.18) could pinch it.
- **Piston stage.** Bracket plate 3/8 in.; the riser is two 3/8 in. plates on a 0.050 in. shim (OSH Cut's minimum
  hole in 3/4 in. is 4.8 mm, over the M5 tap drill). The stack is 29.85 (was 30.0): the stage sits 0.15 mm lower; with
  +-0.43 mm a plate, measure and pick the shim.
- **Stay machined, and why** (see the table): MK-07 (rod-seal glands), MK-10a (no 3-3/4 in. tube at OSH Cut; its 3.5 in.
  clips the beam, its 4 in. needs both spigots re-cut), MK-10c (lens seat), MK-20c (C-mount threads, wedge angles),
  MK-22b (a clamp bore along the block with two M6 through its height in the same plane). Simplified: MK-02a and MK-19
  from laser-cut blanks (MK-02a 2 -> 1 setup), MK-15c with the lead pocket opened to the bottom and the clamp-screw hole
  on the drill press (4 -> 2 setups); a stacked MK-15c was rejected because every bolted joint attenuates the
  acoustic emission between the rod and the AE face.
- **Tight spots to watch:** the 3/8 in. front gusset is 0.44 mm from the by-eye input-mirror block (each face sits
  0.76 mm further out than ft_model's 8 mm gusset); 1/4 in. gussets would give about 2 mm and stay inside
  the machined envelope, at 20 % less in-plane stiffness. Small holes: several tapped holes are under OSH Cut's
  recommended diameter (half the thickness) but over its minimum (taper possible); walls at the M3/M4 holes near the
  Ø120 rims (1.3-1.6 mm) are as the machined parts had them.
- Not done: OSH Cut's taps list (`/api/hardware`, `/api/taps`) was not queried, so tap-drill sizes are ISO (M3 2.5,
  M4 3.3, M5 4.2, M6 5.0); SendCutSend wants its own (M3 2.60 ... M6 5.16), so re-draw before sending there. Bend radii
  are taken as 1 t (OSH Cut's catalog gives k, not r): upload bent parts as STEP and let OSH Cut set the flat. The
  bent parts' containment excess is their inside bend fillets (and MK-12's 0.036 in. gauge, 0.914 for 0.91).
