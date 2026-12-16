# Holes and fasteners that didn't match

Two checks. The geometric one (`holes.py`) reads the assembled FT-1 model: every cylindrical hole against every screw, pin and rivet on the same axis. The semantic one (`lines/<area>-holes.csv`, one per area) reads fab/parts.py's hole tables, hole group by hole group, against the BOM's fastener lines.

## Geometric check, FT-1 model

- Holes found: 1090. Fastened: 275. Filled by another part (a heater, a thermocouple, a tube, a rod): 215. Empty: 600, of which 183 are in our made parts and the rest in bought parts (spare mounting holes in stages, the scan head, valves and brackets, which is normal).
- Fasteners found: 343. In a hole: 218. In a T-slot (80/20 T-nuts, no hole needed): 55. **With no hole: 70.**

### Empty holes in made parts

A made part's hole with nothing in it: a screw, heater or probe missing from the model, or a hole for something the model doesn't draw (gas distributor holes, tapped holes for later use). The semantic check below says which.

| id | part | Ø mm | holes |
|---|---|---|---|
| B5 | Fiber mast: two more 80/20 30-4302 brackets on the plate, its M8 x 25 flat head  | 6.81 | 4 |
| MK-03 | Well block, Ø40.00 bore (MK-03) | 2.5 | 11 |
| MK-04 | Heater plate Ø39.8 x 24 (MK-04) | 1.6 | 3 |
| MK-04 | Heater plate Ø39.8 x 24 (MK-04) | 2.5 | 1 |
| MK-05 | Substrate disc Ø39.8 x 6 (MK-05) | 2.4 | 3 |
| MK-06 | Piston rod (MK-06) | 2.5 | 1 |
| MK-07 | Rod gland plate, 2 O-rings (MK-07) | 2.5 | 2 |
| MK-11 | Slot nozzle 45 x 4 mm (MK-11) | 6.4 | 1 |
| MK-12 | Stage shield (MK-12) | 3.4 | 3 |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 4.2 | 4 |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 5.0 | 4 |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 5.5 | 4 |
| MK-15 | Piston-stage bracket plate and riser (MK-15) | 9.5 | 4 |
| MK-15 | Rod-end block: clamp, lead pocket, AE face (MK-15) | 11.0 | 4 |
| MK-15 | Rod-end block: clamp, lead pocket, AE face (MK-15) | 2.5 | 1 |
| MK-15 | Rod-end block: clamp, lead pocket, AE face (MK-15) | 6.6 | 4 |
| MK-19 | Camera port ring: MK-19b block bored 33.9 deg off vertical (MK-19) | 3.4 | 4 |
| MK-19 | Camera port ring: MK-19b block bored 33.9 deg off vertical (MK-19) | 6.0 | 4 |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR30/M, SWC/M, TR30/M arm, AP25E6M ( | 12.76 | 2 |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR30/M, SWC/M, TR30/M arm, AP25E6M ( | 6.1 | 3 |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR50/M, SWC/M, TR30/M arm, AP25E6M ( | 12.76 | 2 |
| MK-20 | Camera post, foot and swivel clamp: MK-20a, TR50/M, SWC/M, TR30/M arm, AP25E6M ( | 6.1 | 3 |
| MK-21 | Light port ring and window (MK-21, MON2) | 3.4 | 4 |
| MK-21 | Light port ring and window (MK-21, MON2) | 6.0 | 4 |
| MK-21 | Light port ring and window (MK-21, MON3) | 3.4 | 4 |
| MK-21 | Light port ring and window (MK-21, MON3) | 6.0 | 4 |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 4.5 | 4 |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 6.1 | 4 |
| MK-22 | Photodiode branch plate, 17 mm off the mirror block (MK-22a, MON4) | 8.0 | 4 |
| MK-22b | Collimator adapter on the input plate's port (MK-22b) | 3.3 | 1 |
| MK-22b | Collimator adapter on the input plate's port (MK-22b) | 4.5 | 5 |
| MK-24 | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 1.6 | 4 |
| MK-24 | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 2.0 | 1 |
| MK-24 | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 2.5 | 4 |
| MK-25 | Heater plate 112 x 51 x 24 (MK-25) | 2.0 | 1 |
| MK-25 | Heater plate 112 x 51 x 24 (MK-25) | 2.5 | 1 |
| MK-27 | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) | 3.0 | 25 |
| MK-27 | Slot nozzle 120 x 4 mm: plenum, 30-hole distributor (MK-27) | 1.5 | 30 |
| MK-27 | Slot nozzle 120 x 4 mm: plenum, 30-hole distributor (MK-27) | 6.6 | 1 |
| MK-29 | Heater plate Ø24.8 x 24 (MK-29) | 1.6 | 2 |
| MK-29 | Heater plate Ø24.8 x 24 (MK-29) | 1.7 | 1 |
| MK-29 | Heater plate Ø24.8 x 24 (MK-29) | 2.5 | 1 |
| MK-29 | Substrate disc Ø24.8 x 6 (MK-29) | 2.4 | 2 |
| MK-29 | Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29) | 3.4 | 3 |
| MK-31 | Dump stand (MK-31) | 6.6 | 1 |

### Fasteners with no hole

Mostly holes that are drilled at assembly and not drawn (the bench top, the cabinet's back panel, the bench legs), or vendor models drawn without their threaded ports.

| id | fastener part | shank Ø mm (est.) | solids |
|---|---|---|---|
| B2 | Foot-plate bolts under the bench top: fender washers and nylon-insert nuts (B2) | 7.03 | 8 |
| B5 | Mast base plate bolts under the bench top: fender washers and nylon-insert nuts (B5) | 7.03 | 4 |
| B7 | Bench anchor clip bolts: 3/8-16 x 4 in. through the legs, spacers, nylon-insert nuts (4) ( | 9.52 | 3 |
| B9 | Cabinet stand bolts under the bench top: fender washers and nylon-insert nuts (B9) | 7.03 | 12 |
| C6 | DIN rail A screws (#408): M6 x 12 pan heads and DIN 125 washers, every 100 mm | 6.49 | 3 |
| C6 | DIN rail B screws (#408): M6 x 12 pan heads and DIN 125 washers, every 100 mm | 6.49 | 5 |
| C6 | DIN rail C screws (#408): M6 x 12 pan heads and DIN 125 washers, every 50 mm | 6.49 | 10 |
| C6 | DIN rail D screws (#408): M6 x 12 pan heads and DIN 125 washers, every 100 mm | 6.49 | 2 |
| E1 | Box door ground stud, 1/4 in. | 6.3 | 1 |
| E1 | Concealed hinges' L-pins (2) | 4.98 | 2 |
| E1 | Concealed hinges' screws (4) | 8.12 | 4 |
| E1 | Saginaw ground stud on the hinge wall, 1/4 in. | 6.3 | 1 |
| L3 | hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring screws | 3.24 | 3 |
| L3 | hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring screws | 3.78 | 4 |
| L3 | hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring screws | 4.32 | 4 |
| L3 | hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring screws | 6.49 | 2 |
| L9 | Dump banjos, Parker 34982-8-4 on 3 mm spacers and M8 x 1.25 x 20 banjo bolts (Stafford M8x | 7.0 | 2 |

## Semantic check, fab hole tables against the BOM

85 hole groups and fastener groups checked; 24 didn't match.

| area | piece | hole | size | n | status | callout | note |
|---|---|---|---|---|---|---|---|
| frame | B5 fiber mast base plate (1/2 in. 6061-T651, 152 x 145) | C | M6 | 2 | fastener with no hole | M6 taps for B5's two 30-4302s' plate legs (parts.csv B5 'cut and tapped'; not drawn in the plate) | the screws are drawn (2 of B5's 4 M6 x 12); add the taps to the plate's drawing |
| frame | B5 fiber mast base plate (1/2 in. 6061-T651, 152 x 145) | D | M6 | 2 | count differs | M6 taps for L12's two mast-foot 30-4302s, whose plate legs sit on this plate | the model has 2 bracket legs on the plate with neither screw nor tap (they had #10 wood screws before #409); the BOM adds 2 x M6 x 12, and the plate needs 2 more M6 taps (4 in all) |
| frame | B9 cabinet stand base plate (4 off; 1/2 in. 6061-T651, 129 x 90) | C | M6 | 15 | fastener with no hole | M6 taps for the brackets' plate legs: a 30-4336 (2) and two 30-4302 (1 each) a plate, one 30-4302 on the notched left-leg plate (ft_electrical: 'the plate's leg is tapped'; not drawn) | 15 of B9's 30 drawn M6 x 12 (the other 15 go into the posts' T-nuts); add the taps to the plates' drawing: 4 + 4 + 4 + 3 |
| frame | B5 wall-tie angle, 2 x 2 x 1/4 in. steel, 60 wide | A | 1/2-13 | 2 | fastener with no hole | 17/32 in. through the wall leg - 1/2-13 bolts into P1010 spring nuts (not drawn in the angle) | the angle is drawn as a plain L: drill on assembly |
| frame | B5 wall-tie angle, 2 x 2 x 1/4 in. steel, 60 wide | B | M6 | 2 | fastener with no hole | 6.6 through the top leg, 36 apart - M6 into the boom's top slot (not drawn in the angle) | T-slot below; the angle's holes not drawn |
| frame | B5 Unistrut P1000 channel, 300 long, on the wall | A | 3/8 anchor | 2 | fastener with no hole | 1/2 in. through the channel's back, 220 apart - Titen HD into the wall | not drawn in the channel: drill on site; assumes a concrete or block wall |
| frame | L12 reel disc, 1/4 in. 5052, Ø380 | A | M6 | 4 | fastener with no hole | 6.6 through, on the mast's slot line at z +-50 and +-120 - M6 into the mast's slot | not drawn in the disc; put them on its DXF |
| frame | B1 bench top, 1-3/4 in. maple (drilled on site) | A | M8 | 24 | fastener with no hole | 9 mm through the top - B2 (8), B5 (4) and B9 (12) through-bolts | the top is drawn as a plain slab: drill through the plates on site |
| frame | B1 bench top, 1-3/4 in. maple (drilled on site) | B | M6 | 6 | fastener with no hole | 6.6 through the top - B3 hold-downs up into the base rails' T-nuts | not drawn; the model names M6 x 60, which would bottom on the 30-3030's core (tip 13.95 into a 9.18 slot): x 55 |
| frame | B1 bench top, 1-3/4 in. maple (drilled on site) | C | 1/4-20 | 8 | fastener with no hole | E-Z Lok 400-4 E-Z Knife insert, pilot hole per E-Z Lok - the chocks' 1/4-20 screws | not drawn; drill through the chocks' holes |
| frame | B1 bench top, 1-3/4 in. maple (drilled on site) | D | #10-24 | 4 | fastener with no hole | E-Z Lok #10-24 E-Z Knife insert - the small chocks' #10 screws | not drawn |
| frame | B1 bench legs, 2 in. square 14 ga (drilled on site) | A | 3/8-16 | 8 | fastener with no hole | 13/32 in. through both walls of each leg (2 a leg), after leveling | drilled on site (ef_fixture), not drawn: 4 bolts |
| gas-water | Gas panel plate and feet (made; not in fab/parts.py, no hole table) | - | M5 | 4 | fastener with no hole | M5 x 12 SHCS: the two angle feet to the plate | not drawn: holes to drill and tap when the plate is made |
| gas-water | Gas panel plate and feet (made; not in fab/parts.py, no hole table) | - | M4 | 8 (10 on FT-0, FT-1V) | fastener with no hole | M4 x 8 SHCS: the valve brackets (and FT-0's and FT-1V's 7919A26 shelf) to the plate | not drawn: 'screwed to the plate' (gv_model JOINTS) |
| gas-water | Gas panel plate and feet (made; not in fab/parts.py, no hole table) | - | M4 | 2 | fastener with no hole | M4 x 10 button head: G-07's 4 x 4 box to the plate | not drawn: 'box screwed to the panel' (JOINTS) |
| gas-water | Gas panel plate and feet (made; not in fab/parts.py, no hole table) | - | ? | 4 | fastener with no hole | RMC-104 to the plate's face (FT-1) | 'flowmeter screwed to the panel's face' (JOINTS): its thread and pattern aren't in the repo |
| gas-water | Gas panel plate and feet (made; not in fab/parts.py, no hole table) | - | #10 | 4 | fastener with no hole | #10 x 3/4 wood screws: the feet into the maple bench top (B1) | not drawn |
| gas-water | Gas panel valve brackets (made; not in fab/parts.py) | - | - | 4 | no fastener | the valves (G-01, G-02, G-03, needle valve) on their brackets' shelves | no clamp or screw drawn or ordered: the valves rest on the shelves, held by their tube fittings; decide whether each needs a strap |
| gas-water | OX-6 stand (made; not in fab/parts.py) | - | M5 / M4 | 2 + 2 | fastener with no hole | M5 x 12 joining its two 6 mm plates; M4 x 10 button heads holding G-06's 4 x 4 box | not drawn |
| gas-water | Justrite 35306 stand's panel (bought) | - | - | ? | no fastener | Harris 9103308 header bracket bolted to the stand's panel | 'bracket bolted to the stand's panel' (JOINTS): the bolts aren't drawn or ordered; assumed to come with the bracket, check |
| gas-water | EKSMA 990-0820 beam dump (bought) | - | M8 x 1.25 | 2 | fastener with no hole | banjo bolts M8 x 1.25 x 20 (Stafford M8x1.25-SBBP) with the Parker 34982-8-4 banjos, 3 copper washers and a spacer each | into the dump's own M8 x 1.25 water ports, the maker's thread (not drawn as a hole): fine |
| monitoring-safety | MK-22a | A | 6.1 | 4 | no fastener | 6.10 plain through - 30 mm cage rods (6 mm), bonded or held by M3 set screws from the edge | empty in the model: since #407 the ER2 rods stand on the CCM1-P01 cube, and the cube sits flush on MK-22a's -x face with nothing drawn joining the two (no rods in these holes, no SM1 coupler, no set screws; the M3 set-screw holes from the edge are not tabled). The cube-to-plate joint needs a decision |
| monitoring-safety | MK-22a | B | M4 | 4 | count differs | 4.5 through, c'bore 8.0 x 4.5 (M4 SHCS) - to the mirror block's back face: PATTERN EST. (the block was drawn from listing photos) | 4 c'bores, 2 screws: the model stands MK-22a 17 mm off the mirror block on 2 standoffs in its upper M4 holes (#363's merge); the lower 2 are empty. The block's pattern is estimated (PATTERN EST.) |
| monitoring-safety | MK-22 (standoffs) | - | M4 | 2 | fastener with no hole | Photodiode branch standoffs: 2 x Ø6 x 17, M4, MK-22a to the mirror block's back face (est.; MON4) | their M4 ends go into the input mirror block's back face (a laser-optics vendor part drawn from listing photos): the block's holes are estimated, not tabled; measure the block first |

