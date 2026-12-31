# The fast-track machine on the shop's own machines (issue 455)

[Issue 455](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/455) (2026-12-15) lists the machines and
printers the build can use, and asks for the machining and assembly processes to match them. This folder gives each of
the 79 made pieces in [`../fab/parts.py`](../fab/parts.py) a route on those machines. It checks each step against the
machine's envelope and materials, moves the fab model's hours onto the machines, and sets the assembly order to follow
what comes off them. Nothing has been made, quoted or checked by the shop.

| Listed in issue 455 | Here |
|---|---|
| Haas ST-25Y mill-turn | **ST-25Y**: CNC lathe, 10 in. chuck, 3 in. bar, live tools and a ±51 mm Y axis |
| Haas DM-1 (3-axis) | **DM-1**: 20 x 16 x 15.5 in., 40 taper, 10,000 rpm |
| Haas VF-4 (4-axis) | **VF-4** with its rotary: 50 x 20 x 25 in., 40 taper, 8,100 rpm |
| ShopSabre IS-M 408, Pro 404 | CNC routers, 50 x 98 in. and 60 x 50 in. |
| Langmuir Systems Titan 25T | CNC press brake, 25 t, 33 in. long |
| Plasma table (make to come) | plasma table |
| Epilog CO2 laser | 40 x 28 in.: engraving, and cutting nonmetals |
| Bambu Lab H2D, A1, A1 mini; Prusa MK3S, MK4S, XL 5-tool | FDM printers |
| Formlabs Form 4 (Grey V5, Clear V5, Tough 2000) | SLA printer |
| H3C, coming in a few months | Bambu Lab H3C: not used yet. Its 65 °C chamber and 350 °C nozzle match the H2D's, so it can share the PC pieces |

[`machines.csv`](machines.csv) has each machine's envelope, materials and sources. The CNC list is the one the
BYU-built study read off the ME Prototyping Lab's (EB 117) booking site
([`../../pareto/byu-built/research/shops.csv`](../../pareto/byu-built/research/shops.csv)): VF-4, DM1, ST-25Y, the two
ShopSabre routers, a CNC press brake, a plasma table, a 40 x 28 in. laser, and a Form 4 with Tough, Clear and Gray
resin. The issue adds the makes and the FDM printers. The lab owns the H2D and two A1 minis. On that booking site, lab
assistants write the CAM and run the Haas machines, and the laser and routers take "no assistance needed" bookings.
The issue doesn't name the shop. If it is another one, the routes stand and only who runs the machines changes.

**Winter break (Dec 17, 2026 to Jan 15, 2027):** [`order-now.md`](order-now.md) is the order list (order now, order
soon, wait, with today's stock, lead times and order-by dates), and [`break-plan.md`](break-plan.md) is the day-by-day
schedule built from this plan: who makes which piece on which machine, with what supervision, and the critical path
to first tracks. Since Dec 16 the shops are closed over the break (Dec 18 - Jan 5), so
[`out/cnc-compare.md`](out/cnc-compare.md) decides which CNC pieces to buy now (SendCutSend, Xometry) and which to make
in 117 EB from Jan 6.

## Short answer

- **Every made piece has a route on the listed machines**: 79 pieces, 195 steps. Every step fits its machine's
  envelope and takes a material the machine accepts ([`out/checks.md`](out/checks.md)).
- **The recommended mix** ([`out/routes.md`](out/routes.md), [`out/queue.md`](out/queue.md)):
  - **47 pieces made here:** 21 on the ST-25Y, 13 on the DM-1, 6 that start on the VF-4 (it does the tilted and
    slitting steps for 4 more), 4 on the H2D, 2 on the Pro 404 router, and 1 at the bench.
  - **30 cut outside:** 23 flat plates at OSH Cut and SendCutSend, as the BYU-built study has them, and the 7 bent
    sheet pieces. That is $938 at the low end of the study's best quotes.
  - **2 bought.** MK-24's bore still goes to wire EDM, and the two port blocks are anodized outside.
- **What the list changes from the BYU-built study** ([`../../pareto/byu-built/make_buy.csv`](../../pareto/byu-built/make_buy.csv)):
  1. **The 10 precision pieces it sent to outside CNC shops are made here.** These are:
     - the window seats MK-02a and MK-02g;
     - the Ø40 H7 well block MK-03, the rod gland MK-07 and the Ø25 H7 sleeve MK-29a;
     - the port blocks MK-19b and MK-21a;
     - the cube's plates MK-13, MK-14 and MK-21c.

     Their seats, glands and H7 bores are turned or faced features. The ST-25Y and the VF-4's rotary are the right
     machines for them. This saves $2,684 of quotes, most of them Xometry economy at 21-23 days. It costs 47.5 shop
     hours. Each piece has a measurement gate, and its old quote is the fallback ([Gates](#gates)).
  2. **18 pieces it gave to students on the manual machines go to the CNC.** These are:
     - the four piston rods, made from tube in one chucking;
     - the beam tubes, the window flanges and the drop tube;
     - the arms, gussets, brackets and slide holders, whose programs are already posted.

     The study's own learning penalty for first-time manual work is 2.5-3 times the model's hours.
  3. **MK-02b is turned, not cut flat.** Its flat version is a bonded stack of three layers. Its 0.032 in. spacer
     (0.81 ±0.08 mm) stands in for the turned 0.70 +0.05/0 recess, which drops the window gaskets' squeeze from 25 %
     to 18 % ([`../flat/flat_a.py`](../flat/flat_a.py)). Turned, the recess, bore and spigot come from one chucking.
  4. **The PEEK base plates (MK-27b/d) are cut on the router.** PEEK is a plastic, which the routers take, and the
     vacuum table holds the 2 mm sheet flat: about 0.6 h each, against 2.4 h on the mill.
  5. **MK-20a and MK-20c are printed**, as the printed study has them.
- **The flat plates stay at the vendors.** Making the 23 here would add about 75 hours, 49 of them on the mills, to
  save about $850.
  Their programs are posted in [`../fab/gcode/`](../fab/gcode/), so the mills are the fallback for a late, lost or
  changed plate.
- **Hours**, expected, people and machines, not counting printer time ([`out/load.md`](out/load.md)):

  | Mix | To FT-1's first coupons | Every piece (low-high) |
  |---|---:|---:|
  | Recommended | **104 h** | 241 h (139-360) |
  | Everything on the list's machines | 164 h | 315 h (157-473) |

  For the recommended mix, the 104 h to FT-1 split as follows:

  | ST-25Y | DM-1 | VF-4 | Bench | CAM |
  |---:|---:|---:|---:|---:|
  | 19 | 13 | 8 | 31 | 34 |

  The H2D prints for 7.7 h unattended. The CAM figure is the fab model's allowance for writing programs fresh. The mill
  programs are already posted, so for them CAM means a Haas post and a prove-out. The ST-25Y's programs are still to
  be written.
- **The ST-25Y is the busiest machine:** 44 h (25-70) for every piece, and 19 h of it by FT-0. Book it first. Any
  DM-1 piece can move to the VF-4, using the same programs.
- **Not on the list, still needed:**
  - MK-24's wire EDM and black anodizing (both outside);
  - a bead-blast cabinet for MK-05's top faces;
  - a saw for blanks, and tapping at the bench;
  - the measuring tools in `../../tooling-bom.csv` section K.

  Honing is needed only if a gate fails.
- **Confirm with the shop before relying on these steps:**
  - who runs the CNC, and whether it takes a research batch;
  - whether the DM-1's and the VF-4's holders are the same kind (both are 40 taper, CT or BT), so tools move between them;
  - aluminum on the routers: ShopSabre sells both for aluminum, but the booking site lists wood, foam and plastic;
  - Macor on the ST-25Y;
  - the ST-25Y's jaws for thin tube;
  - the plasma table's make;
  - which dies the Titan 25T has: the 0.8 mm hopper walls want its narrowest, the 30° acute die's 8 mm V.

## How each kind of piece is made

### Turned pieces: the ST-25Y (21)

Live tools and a Y axis put a piece's holes, notches and flats in the same chucking as its turned faces, so they stay
true to the bore. In the fab plan, the lathe part of these pieces was an estimate with no program, and their holes took
1-3 more setups on the mill. Haas gives the ST-25Y a 10 in. chuck, 3 in. bar through the spindle, Ø298 x 572 mm of
cutting, ±51 mm of Y and live tools to 4,000 rpm (BMT65), so all 21 fit. The live tools are slow for small end mills in
aluminum. Drilling and short slots are fine, and the MK-10a/b slitting stays on the VF-4.

| Pieces | How |
|---|---|
| MK-06a-d, piston rods | 1/2 in. seamless 304 tube through a collet. Face, chamfer the lead-in, part off. Cut the 7 x 6.5 lead notches and the set-screw dimple with a radial live tool. Polish the gland zone to Ra 0.4 with 320 then 600 grit while it turns. This replaces the cut-off saw and the mill setups. Pot the leads overnight at the bench |
| MK-04, MK-29c, heater plates | turn the OD, faces, rope groove and rod socket. Drill the heater and thermocouple holes with live tools on the C axis, and cut the lead grooves on the Y axis. Face to length in soft jaws |
| MK-05, MK-29b, substrate discs (10 each) | turn the bar once, then face, chamfer and part off each disc. Face each to 6.00 in soft jaws. Glass-bead the top faces (a blast cabinet, not on the list) |
| MK-29a, Ø25 sleeve | Ø39.80 OD and Ø25.00 H7 bore in one chucking: concentric within 0.02 |
| MK-07, rod gland | from a Ø3-1/2 in. bar slug in the chuck (the 60 x 60 square's diagonal is 85 mm, and bar feeds only to 3 in.): the throat and the two AS568-112 grooves with an internal grooving insert, and the top face faced (circular lay for the face seal). The 60 x 60 outline and bolt holes with Y-axis live tools, then part off |
| MK-02a, MK-02g, MK-02b, MK-02h, window rings and flanges | from round bar in place of the plate blank. The seat floor, seat bore and base face in one chucking, which gives the circular lay that MK-02g's drawing asks for. The spigots and bores are concentric. Holes with live tools |
| MK-02f, drop tube | flanges, tube and bore turned, its milled features with live tools |
| MK-10a, MK-10b, beam tubes | **MK-10a was redrawn Dec 31: cut it only from [`mk-10a/`](mk-10a/).** The 4 x 0.250 in. tube is used as bought: L1A faces the foot and bores the Ø92 counterbore, L1B and L2 face the top end, and there are no holes until decision 4. The seams are slit on the VF-4, with tabs holding the halves. MK-10b is not redrawn yet, and should be redrawn the same way before it is cut. Its Dec 15 plan has full-wrap soft jaws and M3 toggle-clamp holes from a radial live tool |
| MK-19b, MK-21a, port blocks | turn the collar, boss, bore and seat, and single-point the SM1 thread (1.035-40) inside. The flange plane goes to the VF-4 |
| MK-03s, MK-24s, Macor standoffs | carbide, slow, flood coolant, if the shop allows ceramic on the lathe; otherwise by hand as the fab plan has it |

### Milled pieces: the DM-1 and the VF-4

The posted programs ([`../fab/gcode/`](../fab/gcode/), [`../fab/out/setup-sheets.md`](../fab/out/setup-sheets.md))
were written for "a Haas VF-4 class 3-axis mill (8100 rpm)" ([`../fab/tools.py`](../fab/tools.py)). They run on either
machine as they are: the DM-1 is also 40 taper and spins to 10,000 rpm. Two things are still open from round 3: a Haas post, and a prove-out on the control's graphics.

- **DM-1 (13 here):**
  - the small and medium pieces;
  - the T3 bed's milled pieces;
  - MK-03's Ø40 H7 bore, with a fine boring head as the fab plan has it. An 80 mm square block doesn't suit a
    3-jaw chuck.

  Its 10,000 rpm (12,000 or 15,000 as options) is above the 8,100 rpm the programs assume, which helps the 1/8 in.
  and 2 mm cutters and MK-27a's 30 Ø1.5 holes. Every piece fits its travel.
- **VF-4 (10 here):**
  - the cube's deck MK-01c (a 245 mm blank, too big for a vise);
  - the lens collars MK-10c/d, whose radial taps the rotary does instead of an on-its-side setup. **MK-10c was redrawn Dec 31: cut it only from [`mk-10c/`](mk-10c/).** Its setups A and B are on the DM-1, and C, the three set screws at 120°, is on the VF-4's rotary. MK-10d is not redrawn yet;
  - the cube's plates MK-13, MK-14 and MK-21c, whose tilted bores are done on a sine plate or tilting table (a 302 mm
    plate can't swing on a rotary table);
  - the port blocks' flange planes: the rotary indexes to each tilt (33.9, 24.8, 15.0 and 30.0 deg) in place of the
    sine plate's gauge blocks, inside the ±0.25 deg tolerance;
  - the beam tubes' seams, slit with a 0.8 mm slitting saw on the rotary, indexed 180 deg between seams;
  - the plates over 200 mm (MK-01, MK-09a/d/f, MK-15a), if they are made here.
- **The box's holes** (S2's "box cut and fitted") go on the VF-4 too. They are:
  - in the door: the Ø94 window bore and the Ø28 camera port;
  - in the floor: the Ø20 rod hole and 4 x Ø5.5;
  - the bulkheads: Ø14.6 for the feed, and Ø19.5 x 2 for the exhaust;
  - 2 x Ø16 cable glands, the 13/64 in. thermocouple union, 2 x Ø25.5 dump glands, and 2 x Ø28 light ports.

  The door comes off and is clamped flat; the body goes on its side for each wall, with a backing block inside.
  Drill the holes under 7 mm and interpolate the rest with a 1/4 in. end mill. These come from `../cad/ft_model.py`. A hydraulic knockout set is the
  hand fallback.

### Sheet metal: bought cut and bent; the Titan 25T and the plasma table for changes

The hopper walls (MK-08a/b, MK-28a/b, 0.8 mm 304) need a fiber laser's edge. Their 1.5 mm powder slit and rivet holes
wouldn't survive plasma's kerf and heat on sheet that thin. The shields and the AE bridge (MK-12, MK-12b, MK-15d) cost
$16-25 each from the vendor. All 7 are ordered on day 0, as the fab plan has it, and arrive well before FT-1 needs them
on day 12.

The in-house route is for a change during commissioning:
- the blank from the plasma table, or sheared;
- holes and slots on the DM-1, with the sheet screwed to a sacrificial plate;
- the bends on the Titan 25T.

A rule of thumb is a V opening of 6-8 times the thickness, so 5-6 mm for 0.8 mm sheet. Langmuir's narrowest is the
8 mm V of its 30° acute die (the 4-way die starts at 16 mm). It air-bends to 90°, with a larger inside radius and a
longer minimum flange than a vendor's tooling, so check the drawings' flanges against it. The Titan bends 1/8 in.
stainless up to 24 in. and 1/8 in. 6061-T6 up to 33 in. long, so none of the 7 is near its capacity.

### Plastic: the routers

- **MK-27b/d**, the T3 bed's 2.0 mm PEEK base plates, go on the Pro 404's vacuum table. Cut them with a 1/8 in.
  single-flute O-flute bit, from the outline in the CAD. That takes about 0.6 h each, against 2.4 h on the mill.
- **Fixtures:** the routers also make MDF spoilboards and fixture plates for the mills, and the acrylic or MDF
  templates below.
- **Aluminum:** only if the shop says the routers may cut it. ShopSabre sells both machines for aluminum, but the
  booking site lists wood, foam and plastic. If the shop allows it, the IS-M 408 could cut some of the flat aluminum
  plates now bought from the vendors. That wasn't costed.

### The printers

| Printer | Here | Why this one |
|---|---|---|
| H2D (lab's own) | MK-18a, MK-20a, MK-20c, MK-17b in PC (the printed study's four); clips, strain reliefs, fan duct and the Pi's case outside the box in PC or ASA | the only printer on the list now with a heated chamber (65 °C) and a 350 °C nozzle, which PC wants; the H3C will be the second. Read its nozzle diameters before each print (0.2 or 0.4 mm for any nozzle the print uses, CLAUDE.md) |
| Prusa XL 5-tool | the full-size deck drill and tap template (306 x 245), the beam tube's half-shells as fit-check copies | the largest bed on the list (360 mm) |
| A1, MK4S, MK3S, A1 mini | PLA or PETG fit-check copies: the window stack (MK-02a/d/e), the T3 block and heater plate (MK-24/25), camera and photodiode mounts, the guide-laser alignment target | quick and open; they keep the H2D free for PC |
| Form 4, Clear V5 | the T3 nozzle and collector (MK-27a/c) as cold-flow copies | SLA holds the 30 Ø1.5 holes, which FDM won't. Clear shows the flow. Measure the sheet with an anemometer at 86 L/min before 15 h of metal is cut (printed study §5) |
| Form 4, Tough 2000 or Grey V5 | the blade-height jig, drill and tap guides, gauges for the hand work | precise, and stiff enough for a jig |

**Nothing printed goes inside the box.** The printed study's rules stand: heat, scattered 1070 nm light, the beam
enclosure, aluminum powder, the seals and outgassing. Resin also stays off parts near the lid. The gas just under the
cover slide reaches 54-56 °C with the bed at 200 °C ([`../analysis/out/cfd/results.md`](../analysis/out/cfd/results.md)),
and the resins' heat deflection temperatures at 1.8 MPa are 53-59 °C: Tough 2000 53 °C (V1) or 57 °C (V2), Grey and
Clear V5 59 °C (Formlabs datasheets, linked in [`machines.csv`](machines.csv)). The printed study's table has 59 / 50 °C
for Tough 2000, from an older datasheet.

### The Epilog laser

- **Engraving:** piece IDs (MK-xx) and the cabinet's panel labels, through anodize or on two-ply laminate.
- **Templates:** acrylic or MDF drill templates cut in minutes from a DXF. The deck's hole pattern is an example,
  against 7.5 h to print it.

It doesn't cut metal: Epilog says a CO2 laser isn't suited to it. Nothing with PVC or vinyl in it goes in, which
Epilog forbids. Polycarbonate isn't banned, but Epilog says it discolors. PEEK isn't on Epilog's lists; it goes on the
router. The 40 x 28 in. bed fits Epilog's Fusion M2 40 or the older Fusion 40, both discontinued; the serial plate
says which.

### What still goes out

| What | Where | Why |
|---|---|---|
| MK-24's 112.2 x 51.2 R5 bore and 5 x 57 overflow slot | BYU's PF Manufacturing Shop wire EDM (BYU-built), or an outside shop ($350-1,250, 6-16 working days) | nothing on the list cuts a 40 mm deep R5 bore and a 5 mm slot beside a 1.9 mm wall |
| Black anodizing of MK-19b, MK-21a (and MK-18b) | an outside finisher | not on the list |
| 23 flat plates and 7 bent sheet pieces | OSH Cut and SendCutSend (BYU-built's quotes) | cheaper in hours; see above |
| A precision piece whose gate fails | its BYU-built quote (`make_buy.csv`) | the fallback |

## Gates

A precision piece is measured before anything is made to fit it. Tool lines are in `../../tooling-bom.csv`.

| Piece | Feature | Pass | Measured with | If it fails |
|---|---|---|---|---|
| MK-03 | Ø40 H7 bore | 40.000-40.025 at 3 depths, Ra ≤ 0.8 | dial bore gauge 35-60 (K1), comparator plate (K11) | re-bore oversize and turn the heater plate and discs to suit, or the Xometry quote |
| MK-29a | Ø25 H7 bore, OD | 25.000-25.021; OD 39.775-39.800 | telescoping gauges and micrometers (K3, K2); a 18-35 mm bore gauge is not in the BOM | the Xometry quote |
| MK-07 | rod grooves, throat, top face | groove Ø17.17 +0.05/0 x 3.62 +0.13/0; Ra 0.8 groove, 0.4 face | K3, K2, K11 | the JLCCNC quote |
| MK-02a, MK-02g | window seat | flatness 0.02 (0.01 on MK-02g) by indicator sweep on the machine, Ra 0.8 / 0.4 | K11 | a finish pass on the DM-1, then the quote |
| MK-13, MK-14 | spot faces | flatness 0.02, Ra 0.4 | K11 | the Xometry quote |
| MK-19b, MK-21a | seat, face, SM1 thread, tilt | seat flatness 0.02, face Ra 0.4; a Thorlabs SM1 lens tube threads in; tilt by the rotary's index | K11 | the Xometry quote |
| MK-06a-d | gland zone | OD 12.62-12.73, Ra 0.4 | K2, K11 | polish again, or a new tube |

The comparator plate is a visual check. The portable roughness tester (K10, $3,768.75) is optional in the BOM. The
first piece of each kind settles whether the comparator is enough.

## Assembly, matched to the shop

The states and the order of work are the progression's ([`../cad/out/progression.md`](../cad/out/progression.md),
[`../cad/README.md`](../cad/README.md)). What the shop changes is when each sub-assembly's pieces exist and which
fixtures help. [`out/queue.md`](out/queue.md) lists each state's pieces by machine.

### Before metal: fit-check copies (any FDM printer, or the Form 4)

1. **The window stack** (MK-02a/d/e): check it on the box's door, with the O-ring seats and the slide's swap, before
   the ST-25Y cuts the ring.
2. **The beam tube's half-shells** (MK-10a, XL): fit them on the head and check the 2.1 mm beam margin with the guide
   laser at S1, before the tube is slit.
3. **The T3 block and heater plate** (MK-24/25): check the bed swap, the blade's travel and the nozzle's seat while the
   real block is at the wire EDM.
4. **The T3 nozzle and collector** (Form 4, Clear V5): the cold-flow check of the gas sheet.

### State by state

| State | Comes off | Assembly, and what the shop changes |
|---|---|---|
| **S1**, the optics bench (pieces by working day 4) | DM-1: angle brackets MK-09c, gussets MK-09g, collimator adapter MK-22b. H2D: target stand MK-18a. Vendor: deck MK-01, head plates MK-09a/d/e/f, target plate MK-18b, coaxial branch plate MK-22a | 80/20 frame (bought cut), head plate, gussets and far-side support on both cross-beams, then the scan head, the collimator adapter on its input plate, the coaxial branch, and the guide-laser target at the powder plane. The deck MK-01 is there from S1 and moves onto the box's panel studs in S2. Measure the collimator's Ø27 before MK-22b is bored (fab plan) |
| **S2**, full power into the dump (day 5.5) | VF-4: the box's holes; lens collar MK-10c; the tube's seams. ST-25Y: window ring MK-02a and flange MK-02b, tube ends MK-10a. Vendor: clamp ring MK-02c, slide holder MK-02d/e. The dump stand MK-31 isn't in `fab/parts.py` yet: its legs on the ST-25Y, its plate on the DM-1 | cut the box first (VF-4); window stack on the door; collar on the lens; the half-shells on their spigots with the toggle clamps; the dump on its stand; interlocks wired and proven |
| **FT-0**, first tracks (day 10) | ST-25Y: heater plate MK-04, discs MK-05, rod MK-06a, gland MK-07, port blocks MK-19b/21a (then the VF-4 and anodizing), Macor MK-03s. DM-1: well block MK-03. H2D: lead bracket MK-17b, camera foot MK-20a, wedges MK-20c. Vendor: nozzle MK-11a, collector MK-11b, cup MK-16 | **make MK-06a and MK-04 first:** the plate-and-rod (the heater plate on the rod, its cartridges in, their leads potted in the rod's lower end) needs an overnight cure. The well block goes on its Macor standoffs; the plate-and-rod goes down through its bore and the gland in the box's floor, held by the FT-0 collar; the nozzle, collector and cup go beside the block. FT-0 spreads layers by hand with the spreader bar. The port blocks wait on anodizing, so order it as soon as they come off the VF-4 |
| **FT-1**, first coupons (day 12) | DM-1: rod-end block MK-15c. Vendor: hopper walls MK-08a/b (riveted and sealed with RTV at the bench, the slit set to 1.5 with a shim), cord clamp MK-08c, arm MK-08d, carriage bracket MK-08e, shield MK-12, piston stage plates MK-15a/b, AE bridge MK-15d | the progression's FT-0 to FT-1 order of work: stage, riser and bracket plate under the box; the rod into the rod-end block; then the recoater stage, shield, arm and hopper on the deck |
| **FT-1T3**, the T3 bed (after FT-1's first coupons) | ST-25Y: rods MK-06c/d, sleeve MK-29a, Ø25 discs and heater plate MK-29b/c, Macor MK-24s. DM-1: T3 block MK-24 (then wire EDM), heater plate MK-25, substrates MK-26, nozzle MK-27a, collector MK-27c. Pro 404: PEEK plates MK-27b/d. Bench: screen pack MK-27e. Vendor: T3 hopper MK-28a/b, clamp, arm, bracket MK-28c-e, inserts MK-29d, cup MK-30 | the T3 pieces are made while FT-1 runs on the Ø40. The block's wire EDM (6-16 working days out and back) sets the date, so send it first. The PEEK plates are bonded to the nozzle and collector with RTV and their M2 screws, with the screen pack laid in the roof groove |
| **FT-1V**, the cube (day 17) | VF-4: cube plates MK-13, MK-14, MK-21c, deck MK-01c, collar MK-10d, the short tube's seams. ST-25Y: ring MK-02g, flange MK-02h, drop tube MK-02f, long rod MK-06b, tube ends MK-10b. DM-1: slide holder MK-02i/j, arm MK-08f. Vendor: shield MK-12b | the progression's FT-1 to FT-1V order of work. The long rod is a second plate-and-rod assembly made ahead, potted like MK-06a |

**At the bench, every state:**
- deburr and tap;
- check tapped holes with the thread plug gauges (K5-K8);
- ream dowel holes;
- pot the rods;
- rivet and RTV the hoppers;
- bond the light baffles and the PEEK plates.

These are the "hand" hours in [`out/load.md`](out/load.md): 31 h to FT-1 in the recommended mix. Most of them are the
flat plates' taps and counterbores. A short DM-1 program can do those counterbores in place of a drill press, which
isn't on the list.

## Files

| File | What it is |
|---|---|
| [`machines.csv`](machines.csv) | the issue-455 machines: envelopes, materials, what each does here, sources |
| [`route.py`](route.py) | the routes, the checks and the hours (standard library only) |
| [`out/routes.csv`](out/routes.csv), [`out/routes.md`](out/routes.md) | every piece: recommended source, route here, steps, gate, fallback, BYU-built's call, hours |
| [`out/queue.md`](out/queue.md) | what each machine makes, state by state |
| [`out/load.csv`](out/load.csv), [`out/load.md`](out/load.md) | hours per machine and state, both mixes |
| [`out/checks.md`](out/checks.md) | each step's envelope and material check |
| [`out/summary.json`](out/summary.json) | the counts and totals quoted here |
| [`order-now.md`](order-now.md), [`order_list.py`](order_list.py) | the break's order list and the script that writes it, with [`out/order-now.csv`](out/order-now.csv) |
| [`out/live-reads-2026-12-16.csv`](out/live-reads-2026-12-16.csv) | every vendor page read live on Dec 16: quote, price, lead time, read time |
| [`cnc_compare.py`](cnc_compare.py), [`out/cnc-compare.md`](out/cnc-compare.md), [`out/cnc-compare.csv`](out/cnc-compare.csv) | buy or make each CNC piece on the path to FT-1, with no shop until Jan 6: SendCutSend now, Xometry now, or 117 EB from Jan 6 |
| [`out/sendcutsend-cnc-2026-12-16.csv`](out/sendcutsend-cnc-2026-12-16.csv), [`out/sendcutsend-cnc-2026-12-16/`](out/sendcutsend-cnc-2026-12-16/) | SendCutSend's CNC prices and dates, read live on Dec 16 with no login, and a screenshot of each read |
| [`break-plan.md`](break-plan.md), [`break_plan.py`](break_plan.py) | the break's day-by-day schedule and the script that writes its tables |
| [`out/break-days.md`](out/break-days.md), [`out/break-summary.md`](out/break-summary.md), [`out/break-plan.csv`](out/break-plan.csv), [`out/break-plan.ics`](out/break-plan.ics) | the schedule by session, by day, as a CSV and as a calendar |
| [`rubber-duck-dec18.md`](rubber-duck-dec18.md) | the Dec 19 review of the Dec 18 buys: a verdict on each decision, the Jan 4 list, the questions to send and what the review changed |
| [`jan4_list.py`](jan4_list.py), [`jan4_summary.py`](jan4_summary.py), [`jan4-changes/`](jan4-changes/), [`out/jan4.csv`](out/jan4.csv), [`out/jan4-doc.md`](out/jan4-doc.md), [`out/jan4-summary.md`](out/jan4-summary.md), [`out/jan4-totals.json`](out/jan4-totals.json) | the corrected ME Orders list for Mon Jan 4: the cap plan's unbought lines with the review's changes merged, by vendor in the order to place them |
| [`jan4_plan.py`](jan4_plan.py), [`jan4_v2.py`](jan4_v2.py), [`out/jan4-v2.md`](out/jan4-v2.md), [`out/late-dates.json`](out/late-dates.json) | the schedule with everything else ordered on Jan 4: S1, S2, first tracks and FT-1 by case |
| [`out/questions-dec19.md`](out/questions-dec19.md) | the questions for Sterling to send to vendors and BYU offices |
| [`duck/`](duck/), [`zaber_accept.py`](zaber_accept.py) | the review's optics models (window cone, dump lens, head tilt) and the used stage's acceptance test |
| [`out/break-scenarios.md`](out/break-scenarios.md), [`out/break-plan.json`](out/break-plan.json) | finish dates by scenario (no shop until Jan 6 with the CNC pieces bought or all made here, 101 CTB's Dec 21 session, and the plan before the closure; two, three or four people; low, expected and high hours) |

```bash
python3 desktop-lpbf/fast-track/shop/route.py
python3 desktop-lpbf/fast-track/shop/cnc_compare.py   # reads out/sendcutsend-cnc-2026-12-16.csv and ../fab/out/xometry-quotes.csv
python3 desktop-lpbf/fast-track/shop/order_list.py    # reads out/cnc-compare.csv
python3 desktop-lpbf/fast-track/shop/break_plan.py    # reads out/order-now.csv and out/cnc-compare.csv
python3 desktop-lpbf/fast-track/shop/jan4_list.py     # the cap plan's unbought lines and jan4-changes/ -> out/jan4.csv
python3 desktop-lpbf/fast-track/shop/jan4_summary.py  # out/jan4.csv -> out/jan4-summary.md and out/jan4-doc.md
python3 desktop-lpbf/fast-track/shop/jan4_v2.py > desktop-lpbf/fast-track/shop/out/jan4-v2.md
```

It reads `../fab/out/pieces.json` and `hours.csv`, `../flat/out/hours_flat.csv`, `../printed/out/slice.csv` and
`../../pareto/byu-built/make_buy.csv`.

## Not done

- **Nothing confirmed with the shop.** That covers who runs the CNC, its queue, and the open points in the short answer.
- **No lathe programs.** The ST-25Y's hours are the fab model's lathe and mill estimates, moved unchanged. A mill-turn
  should need fewer setups than the model counts: up to 0.75 h for each mill setup that the live tools absorb, which
  isn't counted. The mill programs still need a Haas post and a prove-out.
- **The BYU-built study's cost model was not re-run.** Its purchases change by about -$2,700 of outside quotes for the
  10 precision pieces made here, and by +$45 for MK-02b turned. The changes in student hours aren't modeled.
- **MK-02e and MK-02j are still unresolved** (26.6 mm tall in the model, programs for 10.9; `../fab/README.md`), and
  MK-31 isn't in `fab/parts.py`.
- **The sheet-metal fallback was checked only on paper,** against the Titan 25T's published capacity and dies. There
  was no test bend, and no check against the plasma table, whose make isn't known yet.
- **The specs are the makers' published figures, not read off the shop's machines.** Still to read there: the VF-4's
  table width (Haas's sites differ) and which rotary it has, the routers' spindles, the Epilog's model and power, the
  Titan's dies, and whether the Tough 2000 is V1 or V2.
