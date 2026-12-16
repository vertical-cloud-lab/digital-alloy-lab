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

245 hole groups and fastener groups checked; 44 didn't match.

| area | piece | hole | size | n | status | callout | note |
|---|---|---|---|---|---|---|---|
| bed-recoater | MK-01 | F | 5.5 | 4 | count differs | 5.50 plain through - the box's four #10 panel studs (4.8): 5.5 through (ft_model 5.6) | MISMATCH: the table has 4 x Ø5.5 holes (and 16 mm nut c'bores) for #10 panel studs, ft_vendor's older Saginaw estimate; the model (ef_saginaw.py, Saginaw's STEP) has 3/8-16 collar studs, the front 2 through Ø18 holes under turned clamp cups and nuts, the back 2 cut off flush. A 3/8-16 stud can't pass a 5.5 hole: the table should follow the model. Ordered 4 nuts (the larger count) |
| bed-recoater | (model) Bracket-plate screws to the base rails, M6 (4) | - | M6 | 4 | fastener with no hole | Bracket-plate screws to the base rails, M6 (4): their ends in the base rails' T-slots | through MK-15a A into drop-in T-nuts in the rails' top slot; the T-nuts are a line here |
| bed-recoater | (model) Vibration motor saddle, 4 mm, and 2 x 304 cable ties (M3) | - | - | 2 | fastener with no hole | 2 x 304 cable ties round the motor, saddle and arm | no hole needed |
| electrical | C6 back panel: Saginaw SCE-24P24, 1/8 in. steel pan (bought; drilled and tapped in the lab; no fab table) | A | M6 | 22 | fastener with no hole | DIN rail A-D screws (#408): M6 x 12 pan heads on DIN 125 washers (22: A 5, B 5, C 10, D 2), into M6 taps (drill 5.0) at the rails' screw slots | the model draws the 22 screws 'into the back panel's tapped holes', but the pan is drawn with only its stud and corner holes and no table lists the taps: add a drilling table for the panel. Screw length checks: washer 1.6 + rail 1.0 (A 1.5) + pan 3.2 leaves 6 mm of thread through the tap, inside the 22 mm behind the pan |
| electrical | C6 back panel: Saginaw SCE-24P24, 1/8 in. steel pan (bought; drilled and tapped in the lab; no fab table) | C | M4 | 2 | fastener with no hole | LRS-350 shelf's M4 screws: the 2 through the shelf's upright leg into the pan (FT-0) | FT-0: two drawn screws into M4 taps the pan doesn't show (no table) |
| electrical | S1 interlock station box, IDEC FB3W-413Z (bought): its rear M4 holes (144 x 62) | R | M4 | 4 | no fastener | the box on the bench top, on its back | nothing fixes the station to the bench in the model or the BOM; an E-stop station needs it: 4 M4 screws of a length to suit the bench top |
| electrical | H3 well-block leads' loop clamp on an M4 x 35 female-female standoff (deck MK-01 / MK-01c) | - | M4 | 1 | fastener with no hole | Well-block heater and TC leads: AS21919WCH05 loop clamp on an M4 x 35 standoff from the deck | the standoff stands on the deck, but neither deck plate's hole table (MK-01, MK-01c) has a hole for its screw |
| enclosure-optics | MK-10c | A | M3 | 2 | count differs | M3 x 4 deep thread, tap drill 2.50 x 5.0 - beam-tube interlock switch D4NS-2CF (S5) on the +x side (est.) | the count matches (2) but the SIZE differs: fab taps M3 x 4 deep (est.); the D4NS-2CF's mounting holes are M4 through its 30 mm body (Omron datasheet, ef_safety.py), so tap M4 x 8 |
| enclosure-optics | MK-10d | A | M3 | 2 | count differs | M3 x 4 deep thread, tap drill 2.50 x 5.0 - beam-tube interlock switch D4NS-2CF (S5) on the +x side (est.) | as MK-10c holes A: size differs (M3 tapped, the D4NS takes M4) |
| enclosure-optics | MK-02 | - |  |  | fastener with no hole | Window-stack screws, M4 x 12 flat head, flush (6) [model, FT-1V] | drawn as 6 x M4 flat heads at r 40; fab's MK-02g/h/MK-13 have 8 x M5 at r 42 (fab's change log). Not ordered: the 8 x M5 x 25 flat heads are |
| enclosure-optics | MK-18b | - |  |  | fastener with no hole | 4 x M3 x 8 button heads through the target plate into MK-18a's holes B | MK-18b (80 x 80 x 1/8 in., 2 made) has n_holes 0: add 4 x 3.4 on a 48 mm square to its flat pattern |
| enclosure-optics | E5 | - |  |  | fastener with no hole | KF-25 bulkhead U-clamps P108102 with their #10 screws (30) [model, FT-1V] | the six KF-25 ports (Ø26.2 bore, five #10-32 taps each) are bored in the P108171 plates in house but are not in fab/parts.py (pareto/cnt-leads: 'the ports are not in fab/parts.py'); whether P108102 comes with screws is not known |
| enclosure-optics | S5 | - |  |  | fastener with no hole | Lid switch D4NS-2CF: 2 x M4 x 40 through the box's latch-side wall (not drawn) | the wall's 2 holes (Ø4.5, the D4NS's 20/22 mm figure-8 pattern) are not drawn or tabled; the box is bought, so they are drilled on arrival |
| enclosure-optics | S5 | - |  |  | fastener with no hole | Door switch D4NS-2CF: 2 x M4 x 35 into the cube's right plate (not drawn) | 2 M4 taps in a P108171 flange, not drawn or tabled |
| enclosure-optics | S5 | - |  |  | fastener with no hole | Keys D4DS-K1 on their L-brackets: 2 x M4 x 12 a key, 2 a bracket foot (not drawn) | the L-bracket is not in fab/parts.py and the door holes are not drawn; the beam tube's key (2 more screws) is not drawn at all |
| enclosure-optics | S6 | - |  |  | fastener with no hole | 4 x M3 x 6 button heads through the 67L075 thermostats' TO-220 tabs (not drawn) | no M3 taps for the thermostats in MK-10 or MK-02 (2 on the beam tube, 2 on the window ring) |
| enclosure-optics | MK-31 | - |  |  | fastener with no hole | The dump's M6 through the stand: 1 x M6 x 30 flat head (not drawn) | MK-31 has no fab/parts.py entry, so no holes are tabled: a c'sink under the plate (it stands on the deck) and the length (2 mm into the dump's 6.5 deep M6) need checking |
| enclosure-optics | E7 | - |  |  | fastener with no hole | Fan bracket feet to the wall (not drawn) | the bracket's two 18 mm feet (fan.py) have no holes or fasteners; nothing is ordered for them |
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
| gas-water | HEPA cradle (made; not in fab/parts.py) | - | M5 | 4 | fastener with no hole | M5 x 12 SHCS: the two V blocks to the cradle's base, from below | not drawn; the housing rests in the V blocks (JOINTS), and the cradle sits loose on the bench |
| gas-water | Trace-cell valve stand (made; not in fab/parts.py) | - | - | ? | no fastener | G-04 on its 3 mm angle stand | nothing drawn or ordered holds the valve to the stand or the stand down; add 2 x M4 if it needs it |
| gas-water | Justrite 35306 stand's panel (bought) | - | - | ? | no fastener | Harris 9103308 header bracket bolted to the stand's panel | 'bracket bolted to the stand's panel' (JOINTS): the bolts aren't drawn or ordered; assumed to come with the bracket, check |
| gas-water | EKSMA 990-0820 beam dump (bought) | - | M8 x 1.25 | 2 | fastener with no hole | banjo bolts M8 x 1.25 x 20 (Stafford M8x1.25-SBBP) with the Parker 34982-8-4 banjos, 3 copper washers and a spacer each | into the dump's own M8 x 1.25 water ports, the maker's thread (not drawn as a hole): fine |
| monitoring-safety | MK-22a | A | 6.1 | 4 | no fastener | 6.10 plain through - 30 mm cage rods (6 mm), bonded or held by M3 set screws from the edge | empty in the model: since #407 the ER2 rods stand on the CCM1-P01 cube, and the cube sits flush on MK-22a's -x face with nothing drawn joining the two (no rods in these holes, no SM1 coupler, no set screws; the M3 set-screw holes from the edge are not tabled). The cube-to-plate joint needs a decision |
| monitoring-safety | MK-22a | B | M4 | 4 | count differs | 4.5 through, c'bore 8.0 x 4.5 (M4 SHCS) - to the mirror block's back face: PATTERN EST. (the block was drawn from listing photos) | 4 c'bores, 2 screws: the model stands MK-22a 17 mm off the mirror block on 2 standoffs in its upper M4 holes (#363's merge); the lower 2 are empty. The block's pattern is estimated (PATTERN EST.) |
| monitoring-safety | MK-22 (standoffs) | - | M4 | 2 | fastener with no hole | Photodiode branch standoffs: 2 x Ø6 x 17, M4, MK-22a to the mirror block's back face (est.; MON4) | their M4 ends go into the input mirror block's back face (a laser-optics vendor part drawn from listing photos): the block's holes are estimated, not tabled; measure the block first |

