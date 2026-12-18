# Swappable heated build modules: tensile bars in both orientations under the $35,000 cap (issue 544)

Sterling's four follow-ups of Dec 17, 08:31-08:35 UTC, worked from PR 557's [`../budget-35k/t3.md`](../budget-35k/t3.md)
and resumed on Dec 17-18 after the merge of PRs 554 and 555. The numbers come from [`modules.py`](modules.py)
(`python3 modules.py` rewrites the tables below and [`out/modules.json`](out/modules.json)). The budget lines are in
[`../budget-35k/adds.csv`](../budget-35k/adds.csv) (A40-A52, with A07 and A08 lengthened) and
[`../budget-35k/decisions.csv`](../budget-35k/decisions.csv). The fast-track branch's inputs as merged before this plan
(PR 557's T3 plan with issue 551's scan controller) are copied in [`base/`](base/) for comparison. Prose rounds prices
over $1,000 to the nearest $500, and the tables give exact amounts.

## The answer

- **Three modules on one interface, all bought now:**
  - **the shallow Ø40** (already in the fast-track plan), for first tracks and coupons;
  - **a new tall Ø40** for three vertical E8 sub-size bars, with a 120 mm stroke;
  - **PR 557's T3** for three flat bars.

  One BYU-built screw drive with 120 mm of stroke moves all three. Each module's rod is cut so that its end meets
  the drive's clamp at the same height.
- **Cost of each piece, bought now:**
  - the shared interface: **$215**, plus $264 later: a dead-leg purge valve, only if the first swap shows it's
    needed, and risers, only if no bench can take the drive's opening;
  - the tall Ø40: **$348**;
  - the T3: **$823**, plus $680 later for the two-cylinder header and the second cylinder;
  - the shallow Ø40: $856, already in the fast-track plan.
- **All three fit under the cap: about $34,000 with shipping and tax ($33,887), about $1,000 left ($1,113).** The
  fast-track branch as merged (PR 557's T3 plan and issue 551's scan controller) stands at $34,951, with $49 left. What
  pays for the tall Ø40 and leaves room:
  - the bench already in CB 154, in place of the $769 one;
  - FT-1's own single cylinder, the booth's third ($200);
  - the T3 header waits ($480);
  - the KMTS50E piston brackets and the AE hold-down wait ($179);
  - the dead-leg valve waits ($120): `ftctl` flushes the tall module's tube by stroking the bare plate in the purge.

  If the CB 154 bench fails its checks, buying the $769 bench still leaves $344.
- **The Nilfisk check still decides whether any of this fits.** If the lab's vacuum fails its check, buying the
  NFPA 484 vacuum ($3,190) puts this plan about $2,000 over ($2,077). Even the shallow Ø40 alone would be about $1,000
  over ($1,062). So read the Nilfisk's nameplate before ordering, as PR 557 said.
- **One module for both orientations (a tall T3) loses on every count:**
  - about 1.5 kg of powder per vertical build: three 0.5 kg lots and eight refills of T3's hopper;
  - 1.8-1.9 cylinders per build even with low flow between scans;
  - 15 h builds;
  - a 150 mm deep wire-EDM bore, about $1,000-2,500 (estimated, not quoted).

  The tall Ø40 makes the same three vertical bars from 323 g, 0.6 cylinder and about 10.6 h.
- **Order of builds:** the shallow Ø40 for first tracks (about Jan 14) and coupons (about Jan 26-27). Then the tall
  Ø40: it takes the fewest shop hours, runs on the Ø40's gas line and on FT-1's one cylinder, and the vertical bars
  are the weak direction. **First vertical bars: about Jan 30 - Feb 5.** Then the T3, **first flat bars about Feb
  2-10**, built one bar at a time on one cylinder (0.6-0.7 cylinder per build). Three bars per build need the
  industrial hygienist's OK for a fourth cylinder on a header, or the recirculating loop.
- **Vertical bars need 107 mm of build and a 120 mm stroke:**
  - the bar: E8 sub-size, L ≥ 100 mm;
  - the blank: 104 mm tall, 13 × 8 mm, on a 3 mm base, 3,567 layers at 30 µm.

  Three blanks fit in a row on a Ø39.6 plate, with 3.45 mm to the edge.
- **The CAD ([`cad/`](cad/README.md)) fits the tall module and its port, but not the drive as first planned:**
  - **The tube** clears the Ø57 port by 2.5 mm a side. At either end of the stroke it touches nothing except the
    shallow Ø40's overflow cup, MK-16. So the tall well top gets its own slot and cup outside the port, and port
    plate S gets a boss that keeps MK-16's floor.
  - **The drive's motor** hangs 157 mm under the bench top, so the bench needs a 141 × 117 mm opening, not a Ø75 hole.
    The 60 mm risers are dropped; 162 mm risers wait as the last resort.
  - **The screw kit mounts flipped,** the BK10 and the motor at the bottom: there's no room for the motor above a BK10
    at the box.
  - **The gland cap's purge port** goes on its underside, plugged, so the module lifts out upward.
  - **The rod** is 137 mm free, not 159, so its buckling margin is larger (14.7 kN). Its bore holds 13 mL of air that
    the purge can't sweep, so pot its top end.
- **Cylinders:** FT-1's own cylinder is the third in the inert-gas booth. The industrial hygienist's Oct 8 rule allows
  two, not manifolded, so **ask now**. The Macurco OX-6 room monitor (S4) is already in the now total. It is the
  likely condition, so order it with the first cylinder, not in "wait". No new stand: the third spot takes FT-1's
  cylinder, in S22's wall bracket.
- **Bench and 60 Hz:**
  - **Origin:** the 60 Hz minimum is the fast-track README's design number, taken from PR 266's 100 Hz goal. It is
    not Sterling's number, and nothing in the process needs it.
  - **What it protects:** the spot's place on the bed while the laser runs. 10 % of the 80-110 µm spot is 8-11 µm.
  - **The machine's own sources are small.** At the modeled 33.7 Hz, the recoater's stop, the fans, the chiller and
    the galvos each move the spot about 1.5 µm or less while the laser runs. That holds as long as no scan starts
    within 0.3 s of the recoater stopping (`ftctl` now waits for it) and no fan runs at the mode.
  - **The floor decides it.** Measured the usual way, as a 1/3-octave band, 100 µm/s of floor motion at the mode
    moves the spot 3.3 µm rms (9.8 µm at 3σ) at 33.7 Hz. The modeled bench and frame are fine on a floor under about
    80 µm/s. A 25 Hz frame needs a floor under about 60 µm/s, and 60 Hz allows about 150. (The first pass of Dec 17
    had the floor's band 3x too small.) A slab on grade is often under 50 µm/s, but pumps, compressors and the
    building's 1,800 rpm fans can put tones near the modes.
  - **The justified requirement:**
    - the first head-to-bed mode at least 25 Hz on a floor under 60 µm/s, 33 Hz under 80 µm/s, 40 Hz under 100 µm/s;
    - no head-to-bed mode within 15 % of a fan, pump, compressor or building tone;
    - at least 0.3 s between the spread and the scan.
  - **The frame and the bench matter about equally** (the FE already in [`fixturing.md`](../analysis/out/fea/fixturing.md)):
    - on a rigid base, the T-slot frame's first head-to-bed mode is 46.5 Hz; on the anchored bench, 33.7 Hz;
    - a welded steel frame reaches 70.1 Hz on a rigid base and 56.5 Hz on the bench over a 2 in. steel plate;
    - putting the front posts and the base frame on one 3/4 in. aluminum plate in the top only raised the T-slot
      frame from 35.6 to 37.2 Hz. So tying the front posts to the base rails alone won't take the bench out of the
      loop, as the first pass suggested.
  - **So a softer bench is fine on a quiet floor.** Check the bench and the floor
    ([below](#d-the-bench-and-the-60-hz-minimum)), then tap-test the machine once it's built.

## The pieces and what each costs

<!-- BEGIN pieces -->
| piece | bought now | what it is | made at BYU (labor, outside the cap) |
|---|---:|---|---|
| shared interface | $215 now + $264 later | one BYU screw drive with 120 mm of stroke (250 mm screw, 200 mm rails) hung beside the well, a Ø57 port through the deck and box floor, a port plate per module type, a quick rod clamp, the module plug (two heater zones, two thermocouples, an ID resistor), a 141 x 117 mm opening in the bench top for the drive; the dead-leg purge valve and the 162 mm risers (only if no bench can be cut) wait | drive frame, carriage arm, rod clamp, port plates T and S, the bench opening |
| Ø40 shallow (in PR 557) | $856 | Xometry's MK-03 well, MK-04 heater plate, MK-05 discs, its nozzle, collector, cup, hopper set, the Ø25 inserts | none new |
| tall Ø40 (new) | $348 | a 6061 well with a Ø52 tube bored Ø40.00 through (150 mm under the powder plane), its own Ø39.6 plate stack, rod, gland cap, 4 cartridges, a thermocouple, the MK-41 hopper (about 275 cm3) | well and tube, plate, discs, gland cap |
| T3 (in PR 557) | $823 now + $680 later | Xometry's MK-24-S block, the T3 stock and hardware (F1t), 8 cartridges, the 86 L/min regulator and flowmeter, the hopper set; the header and second cylinder wait | platen, substrates, nozzle and collector (37-83 h) |
<!-- END pieces -->

New lines (in [`../budget-35k/adds.csv`](../budget-35k/adds.csv), group "soon", ordered before the shops reopen on
Jan 5; most are estimates, to be read before ordering):

<!-- BEGIN lines -->
| line | piece | item | $ | basis |
|---|---|---|---:|---|
| A07 | interface | longer: SFU1204 C7 ball screw kit, 250 mm (the 200 mm read here is too short for the tall build module's 120 m | 10.00 | difference from PR 557's line: estimate: the same listing in 250 mm, about $10 over the 200 mm length's live r |
| A08 | interface | longer: the tall module's 120 mm stroke), with 2 x MGN12H carriage blocks | 6.00 | difference from PR 557's line: estimate: the 150 mm pair read $22.79 (stage_parts.csv group B, Dec 14); 200 mm |
| A40 | interface | Build-module interface: dead-leg purge valve set from the gas panel's purge line to the module's gland port: 2 | later: 120.00 | estimate (build-modules/README.md): a 24 V brass 1/8 NPT solenoid $45-70, needle valve $20-30, check valve $15 |
| A41 | interface | Build-module interface: module plugs for the carriage side and the shallow Ø40's and T3's module sides, each 3 | 49.96 | Mouser API Dec 18 00:00 UTC: 1327 and 1327G6 $0.62 at 10 (38,943 and 69,239 in stock), 1332 $0.50 at 10 (96,64 |
| A42 | interface | Build-module interface: port seals and locating: 2 FKM face-seal O-rings for the port plates, 2 FKM radial O-r | 40.00 | estimate |
| A43 | interface | Build-module interface: 6061 stock for the tall drive and the ports, as drawn in build-modules/cad: 1/2 x 4 in | 109.27 | Speedy Metals product pages, read from the runner Dec 18: 1/2 x 4 $2.18 per inch (00:12 UTC; 30 in. $65.40), 1 |
| A44 | interface | Build-module interface: six 162 mm risers under the base rails and the front gantry posts' feet, only if neith | later: 144.30 | Speedy Metals product page, read from the runner Dec 18 00:12 UTC: 2 in. square $3.70 per inch, 39 in. (six 16 |
| A45 | v40 | Tall Ø40 module (MK-40): 6061 3-1/2 in. square bar, 7 in., for the well top and its Ø52 tube, bored Ø40.00 thr | 79.45 | bom-full B0560: $11.35 per in. |
| A46 | v40 | Tall Ø40 module: 6061 2-1/2 in. round bar, 4 in., for its Ø39.6 heater plate, ten Ø39.6 substrates and the gla | 19.24 | bom-full B0556: $4.81 per in. |
| A47 | v40 | Tall Ø40 module: 304 tube 1/2 in. OD x 0.035 in. wall, 12 in., the rod (as B0565) | 7.32 | bom-full B0565: $0.61 per in. |
| A48 | v40 | Tall Ø40 module: 4 cartridge heaters, 24 V 50 W, Ø6 x 20 mm (2 in the plate, 2 in the well top), as B0149 | 80.00 | order rows B0149: $20.00 each |
| A49 | v40 | Tall Ø40 module: type K probe for its plate, as B0202 (Omega KMTXL-062U-6) | 45.00 | bom-full B0202: $45.00 |
| A50 | v40 | Tall Ø40 module: 2 AS568-112 FKM rod seals for the gland cap, a 1/8 NPT flush plug for its purge port (on the  | 20.00 | estimate; the O-rings are B0199 ($0.26 each at MSC) |
| A51 | v40 | Tall Ø40 module: MK-41 hopper, about 275 cm3 (40 mm in x, 46 mm in y at the blade, widening above the nozzle a | 75.00 | estimate: the T3 hopper set MK-28 is $58.64 |
| A52 | v40 | Tall Ø40 module: its module plug (3 Powerpole pairs: 3 red 1327, 3 black 1327G6, 6 PP15 1332 contacts; 2 Labfa | 21.53 | Mouser and Digi-Key APIs Dec 18 00:00 UTC, as A41 ($16.53 of connectors); the wire $5.00 (estimate) |
<!-- END lines -->

## Under the $35,000 cap

The offsets taken in [`../budget-35k/decisions.csv`](../budget-35k/decisions.csv):

<!-- BEGIN offsets -->
| row | change | fast-track, now | here, now | saved |
|---|---|---:|---:|---:|
| B0004 | the bench: the one in CB 154 (bought bench $769 if it fails the checks) | $769 | $0 | $769 |
| B0247 | argon: FT-1's own cylinder only; the second waits for the T3 header | $400 | $200 | $200 |
| G2b | the T3 two-cylinder header: later, after the industrial hygienist's OK | $480 | $0 | $480 |
| B0520 | S22: one two-cylinder wall bracket, not two | $134 | $134 | $0 |
| B0151 | MK-15a: bracket plate drawn for the KMTS50E; the BYU drive has its own frame | $94 | $0 | $94 |
| B0152 | MK-15b: riser, the same | $69 | $0 | $69 |
| B0154 | MK-15d: the AE hold-down waits with MON5 | $16 | $0 | $16 |
| | **total** | | | **$1,628** |
<!-- END offsets -->

The variants, each priced the same way as PR 557's (hardware now, plus known shipping, plus sales tax on card and
eBay buys):

<!-- BEGIN variants -->
| variant | now: hardware + known shipping + tax | under $35,000? | if the Nilfisk fails its check (+$3,190 for the vacuum) |
|---|---:|---|---|
| fast-track as merged (PR 557's shallow Ø40 + T3, issue 551's scan controller) | $34,951 | yes, $49 left | **no, $3,141 over** |
| **V1: shallow Ø40 + tall Ø40 + T3, the interface (recommended)** | $33,887 | yes, $1,113 left | **no, $2,077 over** |
| V1b: V1 with the bought bench (the CB 154 bench fails its checks) | $34,656 | yes, $344 left | **no, $2,846 over** |
| V2: shallow Ø40 + tall Ø40 now, T3 later | $33,435 | yes, $1,565 left | **no, $1,625 over** |
| V3: shallow Ø40 + T3 now, tall Ø40 later (fast-track with the offsets) | $33,325 | yes, $1,675 left | **no, $1,514 over** |
| V0: shallow Ø40 alone, with the offsets (the fallback) | $32,873 | yes, $2,127 left | **no, $1,062 over** |
| V4: one tall T3 module for both, in place of the tall Ø40 and T3 (plus the header and a second cylinder for every vertical build (1.8-1.9 cylinders): +$680 now) | $34,333-$35,933 | only at the low end | **no** |
<!-- END variants -->

- **V1 is the recommendation.** It keeps about $1,000 of headroom ($1,113), and $344 if the bench has to be bought.
- **V2 (T3 later)** would keep about $1,500 ($1,565). It gives up the flat bars until the next budget, and saves only
  the T3's $823 now, less the Ø40's own gas line that comes back without it.
- **V3** is the fast-track plan with the offsets: it has no vertical bars.
- **V0, the shallow Ø40 alone,** is the fallback, but if the Nilfisk fails even it is about $1,000 over.
- **V4, one tall T3 for both,** is over the cap at the high end of the EDM estimate. It also brings back the header
  and the second cylinder (+$680) for every vertical build.
- **Issue 552's piston and hopper board isn't in these totals yet.** Its own cap check
  (`control/custom-pcbs/cap_check.py`), run on this branch: $34,035 with the board, $34,104 with the 24 V branch
  fuses too, so $896 left.
- **Other offsets still open,** if a price comes in high:
  - 2 assembled scan controller boards and 3 bare ones in place of 5 assembled (about $140, issue 551);
  - the BYU-built control cabinet enclosure ($172-292 less);
  - the card and eBay buys without Utah tax ($541).

  Issue 549's own scan controller is already taken: it's what moved the Windows PC to later.

## A. The modules and the shared interface

### What swaps

A module is everything above the drive's clamp:

- the well;
- its plate stack: the substrate, the heater plate with its cartridges, and its thermocouple;
- its rod, with the pigtail potted in it at both ends;
- the seal where it passes the box floor: port plate S or T;
- for the tall Ø40, its own hopper (MK-41).

The machine keeps:

- the drive;
- the deck and box floor with the Ø57 port;
- the gas panel, the nozzle and collector for each width (the Ø40's and the T3's);
- the heater supply and its controllers;
- the dead-leg purge valve;
- the recoater.

| | shallow Ø40 (`d40`) | tall Ø40 (`v40`, new) | T3 (`t3`) |
|---|---|---|---|
| bore | Ø40.00, 40 mm deep | Ø40.00, 150 mm under the powder plane | 112.2 × 51.2 mm, R5 |
| plate | Ø39.8 (same alloy, same temperature as the heated well) | Ø39.6: the tube isn't heated, so the plate is 0.2 mm smaller (below) | 112 × 51 platen |
| stroke | 20 mm | 120 mm | 20 mm |
| what it builds | tracks, coupons | 3 vertical blanks 8 × 13 × 104 mm | 3 flat blanks 104 × 13 × 8 mm |
| heaters | 6 × 50 W, 2 zones, 12.5 A | 4 × 50 W, 2 zones, 8.3 A | 8 × 50 W, 2 zones, 16.7 A |
| gas | 27 L/min, the Ø40 nozzle | the same | 86 L/min, the T3 nozzle and the 25GX regulator |
| hopper | 30 cm3 (40 g) | MK-41, about 275 cm3 (370 g) | MK-28, 125 cm3 (168 g) |
| seal at the box floor | port plate S (MK-07 redrawn), face O-ring, 2 rod seals | port plate T, 2 radial O-rings on the tube's Ø52 | port plate S |
| recoater parks | −31.1 / +35.5 mm | −41.1 / +45.5 mm (hopper 40 mm in x) | −64.0 / +76.5 mm |

**The heater supply is already big enough.** PR 557 sized the 24 V supply (Mean Well HRP-600-24, 27 A), the DC SSR
(Crydom D1D20, 20 A) and the limit controller for the T3's 16.7 A (H2b), and every module draws less. One 20 A fuse
in the heater line covers all three.

### The shared interface ($215 now, $264 later)

1. **Drive.** The BYU-built screw piston (A07-A16) gets a 250 mm SFU1204 screw (A07, was 200 mm) and 200 mm MGN12
   rails (A08, was 150 mm). The CAD ([`cad/`](cad/README.md)) has 149.3 mm between the hard stops: the tall module's
   120 mm, 22 mm over the top and 7.3 mm under the bottom.

   The screw sits 72 mm beside the tall tube, on a tower plate hung from both support rails by a hanger plate (A43).
   A one-piece carriage arm reaches under the tube to a **quick rod clamp**: a split collar on the rod end, 20 mm tall
   in place of the 40 mm rod-end block.

   **Mount the kit flipped:** the BF10 at the top, 7 mm under the box, and the BK10 with the motor at the bottom.
   There's no room for the motor above a BK10 at the box. This keeps the kit's standard ends, at the same depth as the
   CAD's drawing, which put the motor at the BF10 end. The motor then hangs 157 mm under the bench top (item 6).

   Every module's rod is cut so that its end is at the clamp's top position when its plate is at the top of its
   stroke. The shallow modules use only the top 20 mm of the drive's travel.

   The X-VSR20A (20 mm of travel) can never drive the tall module. It stays in "later" only as the shallow modules'
   upgrade, if the BYU drive's steps fall short. MK-15a/b, the brackets drawn for the KMTS50E, wait with it.
2. **The floor port.** A Ø57 hole through the deck (MK-01) and the box floor, with four tapped holes and two dowel
   holes around it. MK-01 is ordered as drawn. BYU's shop cuts the port in January, in the deck and in the box
   floor. Each module type seals the port from below:
   - **port plate S:** MK-07, the rod gland plate, redrawn as a Ø100 flange with a face O-ring. It also gets **a boss
     that fills the port up to the floor of the deck's pocket**. The port takes 47 % of the floor under MK-16, the
     shallow Ø40's overflow cup, so without the boss the cup loses its floor (the CAD).
   - **port plate T:** a 6061 ring, Ø100 × 20, with two radial FKM O-rings on the tall tube's Ø52. It can't pass the
     port, so it comes off downward.
   - **The tall module's overflow:** MK-03's slot (x 22-29 mm) would land on the tube's wall, and MK-16 clashes with
     the tube (1,079 mm³). The tall well top (MK-40) gets its own slot and cup outside r 28.5, the port's edge.
3. **The module plug** (A41, A52). The heater and thermocouple pigtail already leaves through the hollow rod's lower
   end, outside the gas boundary. It gets a plug on the carriage:
   - three Anderson Powerpole PP15/45 pairs, dovetailed into one six-pole block so that the ID pair can never meet a
     heater lead: one pair for each heater zone and one for the ID;
   - two IEC mini type K connectors (Labfacility IM-K: the sockets on the carriage, the plugs on each module);
   - the ID: a 1 % resistor (1.0 k for the shallow Ø40, 2.2 k for its Ø25 sleeve, 4.7 k for the T3, 10 k for the
     tall Ø40), read by the Pi's MCC 128 on channel 6 (io-list M-01), that tells `ftctl` which module is in.

   Priced live on Dec 18 at 00:00 UTC through the Mouser and Digi-Key APIs: $50 for the carriage and the two
   modules in the fast-track plan, $17 more for the tall Ø40's side (in A52 with its wire). The contacts need a
   Powerpole crimper. If the lab has none, a third-party ratchet crimper for PP15/30/45 is well under $100 (estimate,
   not in the lines); Anderson's own hand tools are about $375 (Mouser, Dec 18).
4. **The dead-leg flush.** Under the tall module's plate, at the top of the stroke, is 0.14 L of air after a swap.
   The CAD gives 0.138 L around the rod. It also finds 13 mL inside the rod: the bore opens under the plate through
   the lead grooves and is closed at the potted plug. The strokes don't sweep that pocket, so pot the rod's top end
   around the leads too, as at the bottom.
   Mixed into the box's 23.5 L, that would be about 1,200 ppm O₂. `ftctl` flushes it in the purge, with the plate
   bare, once the box reads below 1.5 % O₂: it strokes the plate to 2 mm off the gland cap and back three times. Each
   stroke down pushes the gas under the plate out through the rope wiper into the box being purged, and each stroke
   up draws the box's argon back under it. A stroke leaves 1.6 % of the old gas, so the tube ends at the box's 1.5 %.

   It matters less than it looks. Through a build the plate's descent pushes the tube's gas out through the wiper
   and the powder over 10.6 h. Unflushed, that adds about 23 ppm to the box at the 2 L/min low flow between scans
   (1.7 ppm at 27 L/min); flushed, 1.6 ppm. Either is far under the 1,000 ppm start limit.

   So the valve set the first pass priced (A40: a 24 V solenoid, a needle valve and a check valve feeding argon into
   the gland cap's port, $120) waits in `later`. Buy it only if the first swap's O₂ check shows the strokes don't
   clear the tube. If it's ever fitted, it must be shut before the first dose: at 2 L/min the gas would rise through
   the powder at 26 mm/s and lift the bed.
5. **Locating and clamping.** Every well sits on the same Macor standoffs on the deck with the same screws, so the
   powder plane is the same for all three. The port plates use two Ø6 dowels and four M5 screws.
6. **Under the bench top.** The first pass checked only the rod clamp, which ends 29 mm under the bench top
   (z −272.6) at the bottom of the stroke. The CAD found that the drive itself goes much deeper:
   - the BF10 sits 49 mm below the bench top;
   - the coupler 81 mm;
   - the tower plate and motor bracket 89 mm;
   - the motor 157 mm.

   So a Ø75 hole and the 60 mm risers first priced aren't enough. The drive needs **a rectangular opening of at least
   141 × 117 mm through the bench top** (x −112 to +29 and y ±59 about the well's axis), with about 160 mm clear below
   it. Through it, the motor stays 244 mm clear of the bought bench's frame. If neither the CB 154 bench nor the
   bought bench's maple top can be cut, the fallback is 162 mm risers (A44, later, $144). They come last because
   raising the machine that far lowers its head-to-bed mode.

### The swap

Swaps happen cold. Each takes about 30 min, plus the purge.

1. **Clear the bed.** With the plate under 50 °C and the box open, vacuum the powder out (NFPA 484 vacuum).
2. **Release the module.** Unscrew the well from the standoffs. From below, open the rod clamp, unplug the module and
   take out the four port-plate screws.
3. **Take it out.** The plate stack passes the Ø57 port.
   - **A shallow module:** drive the arm to the bottom first, so there is 217 mm under the box for its 187 mm of plate
     stack and rod. Its plate, rod and port plate S then come out downward, then sideways toward +x, away from the
     drive (arithmetic, not swept).
   - **The tall module:** it comes out upward. It must rise 129 mm, and nothing touches up to 140 mm (the CAD's sweep).
     That holds only because its gland cap's purge port is on the cap's underside, plugged (A50): a radial fitting
     hits the box floor at 90 mm. Port plate T can't pass the port, so it comes off downward afterward.
4. **Fit the new module.**
   - Seat its well on the standoffs.
   - Fit its port plate, its rod in the clamp and its plug.
   - `ftctl` reads the ID resistor and refuses a mismatch with the bed in the recipe.
5. **Home and move.** Home the drive to the module's travel and move the plate to the top.
6. **Purge.** Close the box and purge. On the tall module, `ftctl` strokes the bare plate three times once the box
   is below 1.5 % O₂.
7. **Fit the module's own parts.** Each module needs its own hopper, its nozzle and collector, and its parks.

### `ftctl` changes for a swap (done, tested)

In [`../control/ftctl/`](../control/ftctl/), with [`../control/tests/test_modules.py`](../control/tests/test_modules.py)
(12 tests) and [`../control/tests/test_no_pct.py`](../control/tests/test_no_pct.py) (6 tests); all 196 of `control/tests`
pass:

- **The module registry** (`modules.py`): each module's stroke, tallest build, bed area, ID resistor, hopper and
  flush strokes; the two piston drives (the X-VSR20A's 20 mm and the BYU screw drive's 150 mm); the piston's window
  for each module; and the powder a recipe takes against the module's hopper.
- **`Config.for_bed("v40")`:** the tall Ø40's parks (−41.1 / +45.5 mm), dose, scan field (Ø39.6) and heat model. A
  module that needs more travel than the drive has moves the config to the BYU screw drive.
- **Before the purge:** the plug's ID resistor must name the recipe's module, or the run stops with
  `MODULE_MISMATCH` before anything moves or heats. On the BYU drive an unwired ID is refused too, since the
  piston's window depends on the module. A recipe taller than its module is refused the same way, and the log gives
  the powder it takes and where a refill pause would fall.
- **The dead-leg flush** (above), once the box is below `Gas.deadleg_below_pct` (1.5 %). The run of Dec 17 had the
  strokes at the start of the purge, which would have left the tube near the box's O₂ of that moment (about 10 %).
- **Homing:** the BYU drive homes up, to a switch at the top of its travel, so the recoater homes first and is clear
  of the plate.
- **`scan_settle_s` (0.3 s):** the time between the end of the spread and the scan, for the frame's ring after the
  recoater stops (section D). Set it from the tap test's measured mode and damping.
- **No percent O₂ sensor (`Gas.pct_fitted`, `--no-pct`).** The cap plan defers G6, the exhaust's percent-range
  transmitter, until after the first coupons ("the lid opens after a timed air purge"). `ftctl` needed it in four
  places: its 4-20 mA channel read as a lost signal (`O2_HIGH` at start-up), the trace cell opened on it, the flush and
  the heaters waited on it, and the vent ended on it. So FT-1 as bought could not have started a build.

  With `pct_fitted` False:
  - **The open channel isn't a fault.**
  - **The trace cell opens on time,** 103 s into the purge. By then even the fastest purge, argon filling the box from
    the floor through G9's diffuser (the CFD's 3.1 min to 1,000 ppm), leaves the box at the top of the cell's range.
    A working cell sealed in argon since the last build reads about 5,600 ppm before the box falls. One that never
    reads 2,000 ppm isn't seeing the box: `O2_HIGH`, as before.
  - **The flush and the heaters wait for the cell's settled, in-range reading.**
  - **The vent is timed:** 28 min with the cell isolated. That is 1.5 times the time to reach 19.5 % at the vent's
    ~10 L/min with study 3.4's slow mixing (3 times the perfect-mixing time).

  The cost is the cell's exposure if the purge mixes rather than displaces. With perfect mixing the box would be at
  about 5 % when the cell opens, and with study 3.4's slow mixing about 13 %, so the cell would saturate for a few
  minutes. It wouldn't give a false reading, but it would lose a little
  life. Fitting G6 later turns the flag back on. Issue 490's PR 510 adds `Config.now_set()` for the rest of the
  as-bought machine; this flag belongs in it.

## B. Vertical bars and the stroke

### Both orientations, and why vertical matters

- **The standards:**
  - [ASTM F3122](https://store.astm.org/f3122-14r22.html) is the guide for testing AM metals with the usual test
    standards (E8 for tension). It lists build orientation among the things to record.
  - [ISO/ASTM 52921](https://cdn.standards.iteh.ai/samples/104310/180ef1e7e7994d18a46e0aa829f0caa6/ASTM-ISO-ASTM52921-13-2019-.pdf)
    gives the orientation notation (XYZ, ZXY).
  - [ISO/ASTM 52909](https://knowledge.bsigroup.com/products/additive-manufacturing-of-metals-finished-part-properties-orientation-and-location-dependence-of-mechanical-properties-for-metal-powder-bed-fusion)
    covers the orientation and location dependence of mechanical properties for metal powder bed fusion. Testing
    across the build (Z) as well as in the plane is the usual practice.
- **What the vertical direction does in AlSi10Mg:**
  - Vertical (Z) AlSi10Mg bars usually show lower elongation than flat ones, because they fail along the melt-pool
    boundaries between layers ([UCLouvain](https://research.dial.uclouvain.be/bitstreams/235d93c6-8f92-4df2-abc0-95814439049d/download),
    [UCLouvain](https://dial.uclouvain.be/pr/boreal/object/boreal%3A242891/datastream/PDF_01/view)).
  - Some studies find only small differences ([IPPT](https://www.ippt.pan.pl/repository/open/o8072.pdf),
    [DTIC](https://apps.dtic.mil/sti/html/trecms/AD1230700/index.html)).
  - As-built strength also varies along Z by 80-100 MPa, because the lower layers age at the plate temperature for
    longer (Cerri et al. 2021, [doi:10.1007/s11665-021-05577-8](https://doi.org/10.1007/s11665-021-05577-8)).

### The height

- **The specimen:** E8/E8M's sub-size flat specimen: L ≥ 100, G 25, W 6, T ≤ 6, R ≥ 6, A ≥ 32, B ≥ 30, C about 10 mm.
- **The blank:** 104 × 13 × 8 mm, as T3's, so it can be machined to it. Upright on a 3 mm solid base, that is 107 mm
  of build and 3,567 layers at 30 µm.
- **The stroke:** 120 mm. That is the build plus 8 mm of margin, plus the 5 mm lift above the powder plane for loading
  the substrate.
- **The "85 mm"** in the T3 thread was the rejected feed-piston pocket's depth (`feed-piston/README.md`), not a
  build stroke. T3 builds 11 mm.

### Tall Ø40 against T3 and a tall T3

**Powder per build** (bed packing 0.50, dose factor 1.8):

<!-- BEGIN powder -->
| module | build height (mm) | powder in the bed (g) | dosed, x1.8 (g) | 0.5 kg lots | hopper (cm3, g) | refills |
|---|---:|---:|---:|---:|---|---:|
| Ø40 (shallow) | 15 | 25 | 45 | 0.09 | 30, 40 | 1 |
| tall Ø40 (vertical bars) | 107 | 180 | 323 | 0.65 | 275, 370 | 0 |
| T3 (flat bars) | 11 | 84 | 151 | 0.30 | 125, 168 | 0 |
| tall T3 (one module for both) | 107 | 818 | 1,472 | 2.94 | 125, 168 | 8 |
<!-- END powder -->

**Build time and argon**, on the used X-LSM150A recoater (26 mm/s). The low-flow column uses `ftctl`'s
`argon_low_between_scans`: the main flow is on only for the scan and the 0.5 s before it, and 2 L/min the rest of the
layer. It includes the purge (the Ø40's CFD, or T3's allowance) and the cool-down.

<!-- BEGIN builds -->
| module | bars | layers | scan + recoat per layer (s) | build (h) | argon, main flow throughout (std m3; cylinders) | argon, low flow between scans (std m3; cylinders) |
|---|---|---:|---:|---:|---|---|
| Ø40 (shallow) | 1 vertical | 500 | 1.0 + 6.1 | 1.0 | 1.6-1.7; 0.2-0.2 | 0.7-0.7; 0.1-0.1 |
| tall Ø40 (vertical bars) | 3 vertical | 3,567 | 3.1 + 7.6 | 10.6 | 14.8-14.9; 1.6-1.6 | 5.9-6.0; 0.6-0.6 |
| tall Ø40 (vertical bars), X-LSM150B | 3 vertical | 3,567 | 3.1 + 4.0 | 7.0 | 9.8-9.9; 1.0-1.0 | 5.5-5.6; 0.6-0.6 |
| T3 (flat bars) | 3 flat | 367 | 33.8 + 11.8 | 4.6 | 20.7-21.2; 2.2-2.2 | 15.8-16.3; 1.7-1.7 |
| T3 (flat bars) | 1 flat | 367 | 11.3 + 11.8 | 2.4 | 10.7-11.2; 1.1-1.2 | 5.8-6.3; 0.6-0.7 |
| tall T3 (one module for both) | 3 vertical | 3,567 | 3.1 + 11.8 | 14.7 | 64.6-65.0; 6.8-6.8 | 17.2-17.6; 1.8-1.9 |
<!-- END builds -->

**Under the box floor.** Powder plane at z = 0; levels from `cad/ft_model.py`.

- **The well:**
  - the tube's bottom is at −147 mm, and the gland cap's bottom at −159;
  - 82 mm of tube hang under the box (underside −64.61), 94 mm with the gland cap.
- **The drive:**
  - the rod clamp's top is at −162 at the top of the stroke;
  - its bottom is at −302 at the bottom of the stroke: 29 mm under the bench top. The drive's static parts go
    deeper, to 157 mm for the motor, hence the bench opening (interface item 6).

**Checks:**

- **Rod buckling and stiffness.** The rod is 1/2 in. × 0.035 in. 304 tube, with 159 mm free under the plate. The
  CAD has 137 mm free, from the plate's underside to the collar's top, and 14.7 kN, so the numbers below are
  conservative.
  - Buckling as a fixed-free column: 10.9 kN, against T3's worst piston load of 62 N with two O-rings (176×).
  - Compression under that load: 1.5 µm.
  - Heat matters more than load: 100 K over the rod's top 50 mm grows it 86 µm. Let the plate reach temperature
    before layer 1, and measure the drift at commissioning with the AS5311 scale (A16).
- **Plate clearance.** In the shallow Ø40, the Ø39.8 plate runs in a well at its own temperature with a 100 µm radial
  gap. The tall tube runs near 50 °C below the deck, which shrinks the gap:
  - the Ø39.8 plate at 200 °C: 30 µm;
  - the Ø39.8 plate at 250 °C: 6 µm, which is too tight.

  So the tall module's plate is Ø39.6. Its gap stays 107-200 µm from cold to 250 °C, and the same 3 mm rope wiper
  closes it. Heating the tube instead would put the box-floor O-rings near 200 °C.
- **Recoater collisions.** A 104 mm column of 8 × 13 mm deflects 3.8 µm under the blade's 0.4 N drag (107 N/mm). Its
  first bending mode is 620 Hz.
  - Build the bars on a solid 3 mm base with no lattice supports. Cut them off by saw or wire EDM.
  - The row runs along the recoater's stroke and across the gas flow, so no bar sits in another's plume.
  - Turning the row 5-15° to the blade is optional.
- **Heat build-up.** Each bar takes about 12 W, averaged over a 10.7 s layer (absorptivity 0.6). As a fin fed at its
  tip:
  - the top runs about 83 K over the plate;
  - the gauge's middle was about 48 K over the plate while it was built.

  Holding the gauge to +30 K would need 17 s layers and a 17 h build. So compare both orientations after the **same
  post-build stress relief** (for example 300 °C for 2 h), or run the plate cooler for the tall builds. Otherwise the
  vertical bars' extra hours near 250 °C are part of the "orientation" difference.
- **Build length.** The 10.6 h tall build runs past a working day. Either run it on a long attended day, or pause it
  overnight in the top grip, never in the gauge. With the X-LSM150B it would take 7.0 h.

## C. Cylinders in CB 154

- **The rule.** The College of Engineering's industrial hygienist allows at most two argon or nitrogen cylinders in
  the inert-gas booth, not manifolded, and no dewar, without asking first (issue 190, Oct 8). Under that rule no O₂
  detection is needed.
- **Where FT-1 stands.** The booth's two cylinders are the atomizer's, so FT-1's own is the third. The plan buys one
  now (B0247, qty 1 of 2) and puts it in the booth's third spot. No new stand is needed: G10b, Justrite's stand, stays
  replaced by S22's wall brackets and A05's wall rails, as in the fast-track plan. The atomizer's cylinders aren't
  shared.
- **Ask now:** "a third argon cylinder, not manifolded, with a fixed O₂ monitor (Macurco OX-6) in the room". The OX-6
  (S4, $553.50) is already in the now total. Order it with the first cylinder and mount it before FT-1's cylinder
  comes in.
- **A fourth cylinder on a header** (G2b and the second cylinder, $680) is a second, later question. It only serves
  three-bar T3 builds (1.7 cylinders each). Until then, T3 builds one bar at a time (0.6-0.7 cylinder each). The tall
  Ø40's three bars take 0.6 cylinder with low flow between scans, or 1.56 without it. If issue 426's low-flow mode
  fails its O₂ check, the tall build needs a cylinder change at about 60 % of the build, done in the top grip. The
  recirculating loop (issue 426, later) removes the question for every module.
- **S22** (two 2-cylinder wall brackets, one at 1/3 and one at 2/3 height) stays. If the third spot already has its
  own restraint at two heights, S22 isn't needed (−$134).

## D. The bench and the 60 Hz minimum

- **Where 60 Hz came from.** The fast-track README's design minimum, carried as R-FRAME-60HZ in
  [`../../pareto/requirements/requirements_front.csv`](../../pareto/requirements/requirements_front.csv). It comes from
  PR 266's 100 Hz goal. It isn't Sterling's number, and no process limit was derived for it.
- **What the process tolerates:**
  - **In the plane:** 10 % of the 80-110 µm spot, 8-11 µm of head-to-bed motion while the laser is on.
  - **Vertically:** a 100 µm spot has a Rayleigh range of about 7 mm, so µm don't matter for focus. The layer is
    30 µm, so a few µm between the blade and the plate during the spread would be 10 %, and the blade and the plate
    share one structure: the deck and the box.
- **The FE** ([`fixturing.md`](../../analysis/out/fea/fixturing.md), issue 409):
  - the first head-against-bed mode is 33.7 Hz (spot share 0.53) on the anchored bench, and 46.5 Hz on a rigid base;
  - the modes at 24.8 and 29.9 Hz move head and bed together (shares 0.30 and 0.26).

**Spot motion from each source** (single mode, modal mass 10 kg, 2 % damping, spot share 0.53):

<!-- BEGIN bench -->
| first head-to-bed mode (Hz) | recoater stop, peak (µm) | its rest 0.3 s later (µm) | fan unbalance (µm) | floor, 100 µm/s tone at the mode (µm) | floor, 100 µm/s as a 1/3-octave band: rms, 3σ (µm) | floor level that keeps 3σ under 8 µm (µm/s) | chiller 57.5 Hz (µm) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | 8.59 | 3.348 | 0.11 | 8.4 | 4.4, 13.2 | 61 | 0.090 |
| 33.7 | 4.73 | 1.327 | 1.03 | 6.3 | 3.3, 9.8 | 82 | 0.112 |
| 40 | 3.36 | 0.743 | 0.11 | 5.3 | 2.8, 8.2 | 97 | 0.142 |
| 60 | 1.49 | 0.155 | 0.02 | 3.5 | 1.8, 5.5 | 146 | 0.747 |
<!-- END bench -->

- **The recoater** stops at about 2 N (2 kg at 1 m/s²). That rings the frame by 5 µm at 33.7 Hz and 9 µm at 25 Hz.
  `ftctl` never scans while the recoater or the hopper moves, and now waits `scan_settle_s` (0.3 s) after the spread
  ends. By then the ring is down to 1.3 µm at 33.7 Hz and 3.3 µm at 25 Hz. On a 25 Hz frame, set it to 0.5 s
  (1.8 µm).
- **The hopper's vibration motor** (QFF-130DHVZ, about 200 Hz) runs only while dosing, before the spread.
- **Fans** (Noctua 33.3 Hz, the E3 pump 28.75 Hz) put about 0.04 N of unbalance into the frame. That moves the spot
  1 µm at worst if a fan sits on the mode, and 0.1 µm 15 % away from it. Detune the fan's PWM if a tap test finds a
  mode at its speed.
- **The chiller** stands on the floor. Its 57.5 Hz reaches the frame through the floor, at 0.1 µm at 33.7 Hz. It would
  be the largest source only for a frame mode near 60 Hz.
- **The galvo's reaction:** nanometers.
- **The floor** is the one source that can use up the 8 µm. Floors are measured, and the VC curves written, as rms
  velocity in 1/3-octave bands. At 100 µm/s in the band around the mode:
  - the spot moves 3.3 µm rms at 33.7 Hz, 9.8 µm at 3σ, so 33.7 Hz is fine up to about 80 µm/s;
  - at 25 Hz it is fine up to about 60 µm/s, at 40 Hz about 100, at 60 Hz about 150;
  - a pure tone right at the mode, from a pump or a fan in the building, moves it 6.3 µm per 100 µm/s at 33.7 Hz.

  For scale: VC-A, for optical benches and microscopes, is 50 µm/s; ISO's operating-theater curve is 100, office
  400, workshop 800. The first pass of Dec 17 (09:29) put the band's effect at a third of this: it divided by 2 where
  Miles' equation divides by the band's width, 0.23. The model also counts the whole mode as excited by the floor,
  which is conservative for a mode in which the head and the bed move against each other.

**So the 60 Hz minimum isn't needed, but the floor sets what is.** Replace R-FRAME-60HZ with:

- a first head-to-bed mode, measured by a tap test, of at least 25 Hz on a floor under 60 µm/s, 33 Hz under 80 µm/s,
  or 40 Hz under 100 µm/s (1/3-octave rms velocity at the mode);
- no head-to-bed mode within 15 % of a running fan, pump, compressor or building tone;
- at least 0.3 s between the spread and the scan (0.5 s below 30 Hz).

**The frame and the bench matter about equally.** The FE of issue 409 ([`fixturing.md`](../../analysis/out/fea/fixturing.md) §3)
already ran the cases that answer it. The first head-to-bed mode:

| frame | on a rigid base | on the anchored bench |
|---|---:|---:|
| T-slot as drawn (B10 braces) | 46.5 Hz | 33.7 Hz |
| T-slot, base and back-post joints doubled | 50.1 Hz (with B10, brace ends too) | 35.6 Hz |
| the same, front posts and base frame on one 3/4 in. aluminum plate in the top | | 37.2 Hz |
| welded steel | 70.1 Hz | 56.5 Hz (on a 2 in. steel plate in the top) |

- **The bench** costs 10-15 Hz whatever the frame.
- **The frame** is worth 20 Hz or more from T-slot to welded steel.
- **One plate under the head and the bed** gains under 2 Hz. The posts and the base frame then share a plate, but the
  plate still lies on the bench top. The first pass said that tying the front posts to the base rails would take the
  bench out of the loop; the plate case says it won't. Only a stand under the machine that is stiffer than the
  bench, or a stiffer frame, moves the mode much.

For the first coupons, the T-slot frame on the CB 154 bench is fine if the floor is under about 80 µm/s and a tap test
finds the head-to-bed mode near the modeled 30-35 Hz. Welded steel is the fix if the floor is noisy.

**Checks on the CB 154 bench and floor, for Sterling** (phone and tape measure, about 20 min):

1. **Is it free?** The inventory found CB 154's tables in use by the atomizer.
2. **Top:** what it is made of (steel, butcher block, laminate on particle board, phenolic) and how thick.
3. **Size:** at least 60 × 30 in. for FT-1 (the bought bench is 72 × 36).
4. **Frame and legs:** welded or bolted; braced or not (a lower shelf or cross rails count); leveling feet; whether
   it is anchored to the wall or floor.
5. **Knock test.**
   - Put the phone flat on the bench's middle. Use phyphox's acceleration spectrum, or any accelerometer app that
     shows a spectrum.
   - Thump the top beside it with the side of a fist. Note the first clear peak in Hz, and how long the ringing lasts.
   - Then lean on a corner and push it sideways by hand. Does it rack?
   - The modeled bench's top twists at 18.3 Hz. A first peak at about 15 Hz or more, with the ringing gone in under
     half a second and no racking, means FT-1 should land near the modeled mode.
6. **The floor.** Put the phone flat on the floor where the bench stands, for 60 s, with nobody walking and the
   atomizer's pumps, the compressor and the room's HVAC running as they would during a build. Then do the same on the
   bench top. Read the largest peak between 20 and 60 Hz.
   - Under about 0.01 m/s² (1 mg): quiet. That is roughly 50-60 µm/s at 30 Hz, near what a phone can resolve.
   - 0.01-0.02 m/s²: about 50-100 µm/s. Fine for the modeled 33.7 Hz frame only at the low end; note the peak's
     frequency, and keep the machine's modes 15 % away from it.
   - Over 0.02 m/s²: noisy for this frame. Look for the source (a pump on the same slab) or plan the welded frame.

   A phone is near its noise floor here. For a firm number, borrow a vibration meter or a piezo accelerometer.
7. **Room under the bed:** can a rectangular opening of at least 141 × 117 mm be cut through the top under the
   bed, offset toward the drive's side (interface item 6)? Is there nothing (a drawer, a shelf, a cross rail) within
   160 mm below it? If not, the bought bench's maple top can be cut. The 162 mm risers (A44, later) come last.
8. **The cylinder spot:** does the booth's third spot have its own restraint at two heights? If so, S22 isn't needed.

If the bench fails 1-5, buy B0004 ($769). The plan stays under the cap (V1b). If the floor fails 6, the bench doesn't
fix it: the frame does.

## Dates

The shops close Dec 18 - Jan 5. These dates follow PR 557's schedule ([`t3.md`](../budget-35k/t3.md)).

| milestone | date | what it waits for |
|---|---|---|
| order the new lines (A41-A52, A07 and A08 at 250 and 200 mm; A40 waits) | by Fri Dec 18 (ME Orders), or on the card by Jan 4 | this PR |
| ask the industrial hygienist about the third cylinder; read the Nilfisk's nameplate; the bench and floor checks (section D) | now | issue 190's contact; Sterling |
| first tracks, shallow Ø40 | about Jan 14 | PR 557's path, unchanged |
| first coupons, shallow Ø40 | about Jan 26-27 | the parameters |
| tall Ø40 made at BYU (well and tube, plate, discs, gland cap, port plate T, drive arm; about 12-20 h) | Jan 5-23 | the shop queue after FT-1's own pieces |
| **first vertical bars, tall Ø40** | **about Jan 30 - Feb 5** | the coupons' parameters; the swap and dead-leg O₂ check (1 day); a 10.6 h build |
| **first flat bars, T3** | **about Feb 2-10** | the T3 pieces (37-83 shop hours); the 86 L/min checks (1-3 days); one bar per build on one cylinder |
| three flat bars per build | after the industrial hygienist's OK for a header and a fourth cylinder | G2b and B0247's second cylinder (later, $680) |

## Not done yet in this PR

- **Drawings from the CAD's choices** ([`cad/`](cad/README.md) checks fit; it isn't a set of shop drawings):
  - MK-40's own overflow slot and cup, outside r 28.5;
  - port plate S's boss;
  - the tower, hanger and carriage-arm plates;
  - the rod potted at its top;
  - a seat for MON5's AE sensor on the arm or the collar (it sat on the old rod-end block).

  The MK-41 hopper isn't drawn. The shallow module's removal downward is worked out by hand, not swept in the CAD.
- **The drive's stock:** A43 is sized from the CAD's parts. A15's 1/2 × 6 in. bar doesn't make the CAD's 31 mm rail
  bases, so re-cut the drive's stock list (A15, A43) from the drawings before ordering.
- **No new FE run.** The issue 409 cases above already answer "frame or bench" and "one plate under both"; a case
  with the front posts bolted to extended base rails would land between the 35.6 and 37.2 Hz cases.
- **Most new lines are estimates** (A40, A42, A50, A51, and the wire in A52), as are the length changes to A07 and
  A08. Read live on Dec 18: the plugs (A41, A52) through the Mouser and Digi-Key APIs, and the bar stock (A43, A44) on
  Speedy Metals' pages. McMaster blocked the rig on Dec 16, and Amazon told a run on Dec 17 that reads by an AI agent
  break its terms, so A07, A08, A42 and A50 are read by hand before ordering.
- **Checks only people can do:**
  - read the Nilfisk's nameplate, which decides whether any plan fits;
  - ask the industrial hygienist about a third cylinder;
  - do the bench and floor checks (section D);
  - do the tap test once FT-1 is built.
- **Issue 490's PR 510** adds `Config.now_set()` for the as-bought machine, and its own screw-piston driver. Whichever
  merges second should set `gas.pct_fitted=False` in `now_set()` and reconcile the two screw-drive configs.
