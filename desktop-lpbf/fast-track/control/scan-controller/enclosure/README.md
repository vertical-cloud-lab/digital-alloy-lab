# FT-1 scan controller enclosure (issue 551)

**The choice: a Hammond 1590D die-cast aluminum box, natural finish, with a bent aluminum hood over the three
pluggable terminals that carries M16 cable glands. It sits on FT-1's bench where the PC tower stood (P3).**

Why it wins:

- **It takes the board as routed.** The 166 x 100 mm board sits on four M3 x 8 standoffs, with an R6 notch at the
  front-middle lid boss. It clears that boss by 0.73 mm and the corner bosses by 1.06 mm, and has 27.4 mm under the
  lid (model). Checked against the routed board's own STEP, every cutout is centered on its connector to within
  0.2 mm, and nothing on the board touches the casting except the DB-25's flange, which is meant to (model).
- **It is chassis.** The box bonds to PE through an M5 stud and a 4 mm2 wire, the DB-25's shell bonds through its
  jack posts, and the LASER and STATUS IN cable shields end 360 degrees in brass EMC glands on the hood. Neither
  other option can do this.
- **Shielding (model).**
  - Plane wave at 2 MHz, the XY2-100 clock: 53 dB with the lid on its six screws, 59 dB with a conductive gasket in
    the lid. The fields model in [`../sim/fields/`](../sim/fields/) leaves the connector cutouts open, with no hood,
    and gives 52 and 58 dB; the hood is worth about 1 dB at this frequency.
  - Magnetic: 34 dB at 2 MHz and 32 dB at 20 kHz, but only 0.2 dB at 60 Hz, like any thin non-magnetic box.
  - At P3, magnetic pickup leaves every board net at least 88 dB under its threshold even with no box (simulated).
    What the box is for is the electric field of a fast burst on a nearby mains cord. It lifts the tightest net, the
    0-10 V stage's input, from 11 dB of margin to 32 dB, and the other critical nets to 55 dB or more (model,
    [`../sim/fields/`](../sim/fields/)). Its other job is a clean ground for the cable shields.
- **Cost: $97.93 for all the enclosure's parts** (BOM in section 5): $77.44 of it read live from distributors
  (quoted, 2026-12-17) and $20.49 estimated. The box itself is $27.07 (quoted, Newark). Machining (2-3 h by hand,
  est.) and bending the hood (1.5 h, est.) are shop time and not priced.
- **It fits at P3.** In FT-1's model it clashes with nothing once the PC is gone: 0 clashes (model). That covers the
  box, the hood, the glands, the mated plugs, a 30 mm pull zone at every plug and the XY2-100 cable's bend zone. The
  test is a real solid intersection against FT-1's parts (section 3, [`out/clash.json`](out/clash.json)).

The other two options lose:

- **(b) Plastic DIN-rail housing with a tinplate shield can.** The board doesn't fit: the 12-module housing takes a
  208 x 86.5 mm board (data sheet). It can't bond to PE, and its 52 dB at 2 MHz covers the logic only (model).
- **(c) Conductive 3D print.** Proto-pasta's conductive PLA is 30 ohm cm printed along the layers and 115 across
  (published, vendor data). That is about 4 million times die-cast aluminum's 7e-6 ohm cm. A 3 mm wall gives 9 dB at
  2 MHz and 0 dB magnetic at every frequency (model). Graphene PLA (0.6 ohm cm, published) reaches 38 dB. Electrifi
  (0.006 ohm cm, published) reaches 51 dB, close to the box, but it is hard to print and costs ~$150+ a spool (est.).

**Labels on numbers.** *Data sheet*: Hammond's dimensioned 1590D drawing, or a maker's outline. *Published*: handbook
or vendor values. *Model*: this CadQuery model with the routed board's KiCad STEP, or the fields sub-agent's
shielding model in [`../sim/fields/`](../sim/fields/). *Simulated*: the fields sub-agent's field solutions.
*Quoted*: a live price read. *Est.*: an estimate. Nothing here has been built or measured.

![The closed box](img/enclosure-closed.png)

## 1. The three options compared

![The three options](img/options-side-by-side.png)

| | (a) Die-cast aluminum: Hammond 1590D + hood (chosen) | (b) Plastic DIN-rail housing + tinplate shield can | (c) Conductive 3D-printed box |
|---|---|---|---|
| Fit | The 166 x 100 board fits, with an R6 notch at the front-middle screw boss. 27.4 mm clear over the tallest part (model). | **Doesn't fit.** The 12-module CamdenBoss CNMB/12 class housing (212.1 x 90 x 58) takes a 208 x 86.5 board (data sheet), so the board would be redrawn long and narrow. | Fits: designed around the board. 185 x 118 x 57 outside (model). |
| Shielding at 2 MHz, plane wave / magnetic, with openings | 53 / 34 dB, lid on 6 screws; 59 / 35 dB with a lid gasket (model) | 52 / 50 dB over the logic only; connectors and cables are outside the can (model) | 9 / 0 dB conductive PLA; 38 / 0 dB graphene PLA; 51 / 23 dB Electrifi (model) |
| Shielding at 60 Hz, magnetic | 0.2 dB (model) | 4.9 dB (model) | 0 dB (model) |
| Grounding | The box is chassis: M5 stud and 4 mm2 to PE, floor screws to the bench or a panel. The DB-25 shell bonds through its jack posts, and the cable shields bond 360 degrees in the EMC glands on the hood. | The can is the logic ground and the DIN clip is plastic, so the box can't bond to PE. Cable shields need a separate clamp bar. | Poor. Carbon-black PLA is ~30 ohm cm (published), so a stud or heat-set insert makes a contact of tens to hundreds of ohms (est.). |
| Cost | $97.93 for all the parts, box $27.07 (BOM in section 5; $77.44 quoted, $20.49 est.) | Housing ~$20-40, can ~$10-30 (est.), plus a board redesign | Filament ~$15-25 for conductive PLA, ~$150+ for Electrifi (est.) |
| Lead time | A stock part at distributors (est. 2-5 days); the hood is bent in-house (est. 1.5 h) | Housing in stock (est.); board redesign 1-2 weeks (est.) | A 10-14 h print (est.) |
| Machining | D cutout and spot-face, 3 rectangular cutouts, USB slot, 8 holes, 3 tapped M3 (est. 2-3 h by hand, under 1 h on a CNC mill) | Terminal windows cut in plastic; the can soldered to the board | None: printed with the openings, plus brass heat-set inserts |
| Thermal path | Board → 4 brass standoffs → 2.5 mm aluminum floor → bench. 793 cm2 of outside surface (model). | PC/ABS (k ~0.2 W/m K, published typical), inside the cabinet's warm air | PLA softens near 55-60 °C (published Tg); k ~0.2-0.5 W/m K (est.) |

Shielding effectiveness in dB, with every opening included (model). The (a) rows use the fields sub-agent's
functions, [`../sim/fields/shielding.py`](../sim/fields/shielding.py), with this design's openings: the DB-25 flange
held at its two jack screws, the 12 x 9 USB cutout, the 24 V nylon gland, the hood's gasketed rear seam, and the lid
seam. The EMC glands close on the cable shields. The other rows are the fields sub-agent's own, from
[`../sim/fields/out/shielding.json`](../sim/fields/out/shielding.json) as it stood at 09:40 UTC on 2026-12-17.

| Option | 60 Hz H | 20 kHz H | 100 kHz plane | 2 MHz plane | 30 MHz plane | 300 MHz plane |
|---|---|---|---|---|---|---|
| (a) 1590D + hood, conductive gasket in the lid | 0.2 | 31.9 | 84.7 | 58.7 | 35.2 | 15.2 |
| (a) 1590D + hood, lid on its 6 screws | 0.2 | 31.9 | 79.1 | 53.1 | 29.6 | 9.6 |
| (a) fields sub-agent's 1590 with open plug cutouts, gasketed lid | 0.2 | 31.8 | 83.9 | 57.9 | 34.3 | 14.3 |
| (b) tinplate can over the logic | 4.9 | 20.6 | 77.7 | 51.7 | 28.2 | 8.2 |
| (c) conductive PLA (Proto-pasta), 3 mm | 0.0 | 0.0 | 9.2 | 9.1 | 8.3 | 2.6 |
| (c) graphene PLA, 3 mm | 0.0 | 0.0 | 39.5 | 37.6 | 26.1 | 7.9 |
| (c) Electrifi, 3 mm | 0.0 | 0.0 | 72.5 | 51.3 | 28.1 | 8.1 |

The filament numbers behind (c), as the fields sub-agent collected them:

| Filament | Resistivity, ohm cm | sigma, S/m | 3 mm wall, ohm/sq |
|---|---|---|---|
| Proto-pasta conductive PLA, printed along the layers | 30, and 115 across the layers (published, vendor data) | 3.3 | 100 |
| Graphene PLA | 0.6 (published, the maker's figure) | 167 | 2 |
| Electrifi | 0.006 (published, retailer's sheet; 0.001-0.1 with print settings) | 16 700 | 0.02 |
| Die-cast aluminum, for comparison | 7e-6 (published, 21-27 % IACS) | 1.4e7 | 3.6e-5 (2 mm) |

## 2. The model

![Exploded](img/enclosure-exploded.png)

[`scan_enclosure.py`](scan_enclosure.py) builds it in CadQuery. The box frame: the origin is at the box's outside
bottom center, +x runs along its length, the connector ("front") wall is at y = -59.75, and +z is up.

**The box (data sheet).**

- Outside: 187.75 x 119.5 x 56.0 (box with lid).
- Inside: 178.86 x 111.61 at the floor, 183.25 x 115.00 at the rim, 51.0 deep.
- Floor 2.5, lid plate 1.9 (4.0 with its lip).
- Six 6-32 lid screws on a 178 x 110 pattern, in full-height bosses. The mid bosses leave 100.11 clear, which makes
  their radius 4.94.
- From that inside draft, the long walls run from 3.95 at the floor to 2.25 at the rim. The outside is taken as
  straight (est.); the real casting has a little outside draft too.
- Mass: body 443 g, lid 122 g (model volume x 2.74 g/cm3, the published density of A380), hood 38 g (model). About
  720 g with the hardware, not counting the board (est.).

**The board (model, from the routed board).**

- [`design/board_spec.json`](../design/board_spec.json) sets the outline (166 x 100 x 1.6), the notch, the four M3
  holes and the connectors' positions. The parts are the routed board's KiCad STEP
  (`../kicad/out/scan-controller.step.zip`). The STEP has no solid for the two isolated DC-DC converters PS1 and PS2
  (their footprint points at a WRL model), so they are drawn as 11.6 x 6.0 x 10.16 blocks (est., the maker's SIP-4
  outline).
- 4 x M3 x 8 brass hex standoffs (female-female), held by M3 x 6 flat heads countersunk from below the floor. The
  board's bottom is at z = 10.5 and its top at 12.1.
- KiCad to box: box_x = x - 83.0; box_y = -55.12 + (100.0 - y). The connector edge sits 1 mm inside the front
  wall's inside face.
- Three choices on the board follow the box, and the routed board has all three:
  - J2's flange front face sits on the wall's inside, with pin row 1 at y = 87.9.
  - J3, J4 and J1's mating faces sit at the board edge.
  - The notch is R6.0 at (83, 100.2).

**Fit inside the box (model).** Every board solid whose bounding box comes within 0.3 mm of the casting is
intersected with the body, lid and hood as solids. Three were: the substrate, its copper and J2. None overlaps.

| Check | Result (model) |
|---|---|
| Board to the front-middle boss (at the notch) | 0.73 mm |
| Board to the corner bosses | 1.06 mm |
| Board to the end walls, and to the back-middle boss | 6.77 mm, 5.18 mm |
| Tallest part: the DB-25, top at z = 24.6 | 27.4 mm under the lid's lip (z = 52.0) |
| DB-25 (J2): shell in its D cutout | centered to 0.01 mm; 1.44 mm clear at each side of the top, 1.45 above and 1.44 below; the flange rests on the wall (0.00 mm, no overlap); the shell stands 4.41 mm out of the spot face |
| LASER (J3), STATUS IN (J4) | centered to 0.00 mm; 0.98 mm a side and 2.13 above the header in the 18.6 and 22.4 wide cutouts; mating face on the board edge, 1.14 mm inside the wall; 1.40 mm from the casting |
| 24 V (J1) | centered to 0.00 mm; 1.02 mm a side and 1.6 above in the 14.2 wide cutout; 1.26 mm from the casting |
| USB (the Pico 2's receptacle) | centered to 0.00 mm across and 0.2 mm in height in the 12 x 9 cutout; 10.88 mm in from the outside face, 6.89 mm from the wall's inside |

The numbers are in [`out/enclosure.json`](out/enclosure.json) under `fit_checks`.

**Openings (model; box frame, mm).**

| Opening | Where | Size | What for |
|---|---|---|---|
| DB-25 (J2, XY2-100 HEAD) | front wall, x -46.0, z 18.35 | D cutout 41.0 wide at the top x 11.0, 10-degree sides; 2 x 3.2 holes at 47.04 c/c; outside spot-face 62 x 18 x 2.0 deep | The D cutout passes the mating (male) plug's shell (est.). The spot-face leaves a 1.42 mm wall, so standard jack posts let the plug seat fully on a 3.4 mm casting. The jack posts clamp the flange to bare aluminum. |
| LASER (J3) | front wall, x 16.0, z 16.3 | 18.6 x 11.0, R1 | The plug passes the wall to its header. The hood covers it. |
| STATUS IN (J4) | front wall, x 45.5, z 16.3 | 22.4 x 11.0, R1 | Same. |
| 24 V (J1) | front wall, x 67.5, z 16.8 | 14.2 x 11.0, R1 | Same. |
| USB (Pico 2) | right end wall, y 29.4, z 14.3 | 12 x 9, R1 | The receptacle is 10.9 mm in from the outside face, so the cable needs a slim micro-B overmold (11 x 8 or less, straight for 10 mm or more). A panel-mount extension doesn't fit: its straight male plug can't sit in the 6.9 mm between the Pico and the wall. |
| Hood screws | front wall, x 7.3, 41.8, 76.2, z 41 | M3 tapped through the 2.7 mm wall (about 5 threads) | Hold the hood's tab. |
| Ground stud | front wall, x -78, z 40 | 5.5 | M5 x 20 stainless stud, star washers both sides, flange nut. A 4 mm2 green/yellow wire runs to the cabinet's PE bar. |
| Floor | (+-60, +-25) | 4 x 4.5 | M4 x 12 pan heads from inside (fitted before the board), or #8 wood screws on the bench. |
| Standoffs | under the board's four holes | 4 x 3.4, 90-degree countersink | M3 x 6 flat heads, flush with the floor. |
| Ethernet knockout | left end wall, y 25, z 30 | 16.5 x 14 outline, engraved | Drilled only if the optional W5500 module is fitted; its position follows the module. |

**Hood and glands (model; est. where not from a drawing).**

- A bent 1.5 mm 5052 aluminum hood, open toward the wall, covers the three pluggable terminals: x 1.3 to 82.2,
  32 deep, z 4 to 36. A 10 mm tab up the wall takes three M3 screws with external-tooth washers. Its rear edges sit
  on a conductive fabric-over-foam gasket (est.).
- Each plug has an M16 x 1.5 gland on its axis, at z = 20, with a brass lock nut inside the hood:
  - LAPP SKINTOP MS-SC-M nickel-plated brass EMC glands for LASER and STATUS IN, so the cable shields end 360
    degrees on metal bonded to the box;
  - a polyamide SKINTOP ST-M gland for 24 V.
- The glands reach 55.5 mm in front of the wall, and the hood is what puts them there. The plugs mate from outside
  with only 1 mm between the board edge and the wall, so a gland in the wall would leave no room to plug in inside.
- To unplug a terminal: undo the three screws and slide the hood back along the cables.

**Labels (model).** All are engraved 0.4 mm deep:

- lid: "FT-1 SCAN CONTROLLER", "XY2-100 | LASER GATE + 0-10 V | STATUS IN", "24 V DC, 4 W max", the lab and the
  issue, and "CONNECTORS THIS SIDE";
- front wall: "XY2-100 HEAD" over the DB-25, and "PE" over the stud (plus a protective-earth symbol label, BOM);
- right end: "USB";
- left end: "ETH (opt.)";
- hood: "LASER", "STATUS IN" and "24 V" over their glands.

![Lid off](img/enclosure-inside.png)

![Lid labels](img/enclosure-lid-labels.png)

## 3. Where it goes in FT-1, and the clash check

The candidate positions and the box's axes at each come from the fields sub-agent's
[`../sim/fields/out/placement.json`](../sim/fields/out/placement.json), which ranks them P3, P1, P4, P2.

**What the check tests against.** `scan_enclosure.py place` builds FT-1 with `ft_model.build("FT-1")`, vendor CAD
off, and caches its 599 parts: the frame, bench, cabinet and its stand, chamber, gantry, PC and harnesses. For this
check it was built fresh (09:30 UTC, 2026-12-17). The box goes at each position, and so does an envelope around it:

- the closed box with its lid screws, the hood, the glands and the ground stud;
- the mated plugs: a DB-25 with a metal backshell (55 x 17 x 60, est.) and a USB plug (11 x 8 x 25, est.);
- a 30 mm pull zone beyond each plug and gland, as `ft_electrical.py` checks;
- the XY2-100 cable's bend zone: radius 64 mm, which is 7.5 x its 8.5 mm OD for a shielded cable.

**How.** It is a real solid test. Every FT-1 part whose bounding box overlaps an envelope solid is intersected with
it as a solid (OCCT's boolean common, through CadQuery), and the common volume is measured. A part clashes when that
volume is over 0.5 mm3, or when the boolean fails. Parts more than 60 mm from the envelope's bounding box are skipped.
Clearances are exact distances between solids. At P3, 34 of FT-1's parts lie within 60 mm of the envelope,
and 16 of them were intersected (76 booleans).

**Result (model).** P3: **0 clashes**. Its ten overlaps are all with the PC tower and the PC's mains plug, which the
box replaces. The bench top touches the floor (0 mm, no overlap), as it should. The next nearest parts are the cabinet
stand's base plates (49.4 mm), its brackets (55.0 mm), their screws (69.8 mm) and the stand's uprights (79.1 mm).
Everything is in [`out/clash.json`](out/clash.json), and the full lists are in [`out/placement.json`](out/placement.json).

| Position | Clashes (model) | Nearest parts | Verdict |
|---|---|---|---|
| **P3**, on the bench where the PC tower stood; connector side toward the back (+y) | **0** | Bench top 0 (it sits on it), stand base plates 49.4 mm, stand brackets 55.0 mm | **Fits.** Chosen. |
| P1, in the cabinet at rail B's free right end | 28 as given: the given floor plane (x = 448) lies behind the back panel's face (x = 467.5). Moved out onto rail B (floor at x = 485), still 15. | The B-C duct, the vertical duct, rail B's end clamp, the USB-RS485 adapter, field terminals | **Doesn't fit.** Rail B's free length between its end clamp (y 192.3) and the vertical duct (y 353.7) is 161.4 mm, against the box's 187.75, and the hood's glands land on the B-C duct. |
| P4, on the gantry's back cross-beam | 2 as given: the box overlaps the cross-beam (1.3 cm3) and the head plate's top flange (0.4 cm3). On a 3 mm spacer, 0, with 2.7 mm clear. | Cross-beam, head-plate flange, brace pivots | Fits on a 3 mm spacer, but the USB, 24 V and status runs get long. |
| P2, low right on the back panel by rail D | Not modeled: the fields sub-agent gives it as nominal only, since the free space there is smaller than the box. | | |

The spacer and rail-B variants are checked the same way in the same run (`variants` in `clash.json`).

**What the box replaces at P3:**

- the PC tower (a Dell Pro Tower) with its SCANLAB RTC4 board;
- the PC's mains cord;
- the PC's Ethernet cable to the Pi.

The XY2-100 and laser cables now start at the box, on the PC's old route up to the cabinet. The PicoScope's and the
Zaber stage's USB cables, which went to the PC, are assumed to go to the Pi instead. FT-1's model still draws those
four cables to the PC, so the P3 pictures hide them. The USB cable from the Pico 2 can enter the cabinet through its
bottom "eth" gland, which the PC's Ethernet used (suggested). The USB end of the box (the right end; box +x is world
-x) has its plug and 30 mm pull zone clear (model).

![P3](img/placement-P3-wide.png)

![P3 close](img/placement-P3-close.png)

P1 and P4, for comparison: [`img/placement-P1.png`](img/placement-P1.png), [`img/placement-P4.png`](img/placement-P4.png).

## 4. Exports (`out/`)

Each file is kept under 5 MB, and anything bigger is zipped. The with-board and placed files keep the board's parts
5 mm or larger, and draw its substrate as the outline, notch and M3 holes, without the copper (29 MB of STEP on its
own). The full routed board is [`../kicad/out/scan-controller.step.zip`](../kicad/out/scan-controller.step.zip).

| File | What |
|---|---|
| `enclosure-body.step`, `.stl` | the box, machined and engraved |
| `enclosure-lid.step.zip`, `enclosure-lid.stl` | the lid, engraved |
| `enclosure-hood.step`, `.stl` | the hood with its gland and screw holes |
| `scan-controller-enclosure.step.zip`, `.stl` | the enclosure: box, lid, hood, glands, screws, stud, standoffs |
| `scan-controller-enclosure-with-board.step.zip`, `.stl.zip` | the same with the routed board |
| `scan-controller-enclosure-placed-P3.step.zip`, `.stl.zip` | the same, placed at P3 in FT-1's world frame |
| `option-din-concept.step/.stl`, `option-printed-concept.step/.stl` | the other two options, concept level |
| `enclosure.json` | dimensions, walls, material, masses, openings, fit checks, placement summary |
| `clash.json` | the clash check: what it tests, how, and the result at each position |
| `options.json` | the comparison, with every shielding number |
| `placement.json` | every position's overlaps, the ones resolved by removing the PC, and the nearest parts |
| `enclosure_bom.csv` | the priced BOM |
| `ft1_context.json` | FT-1's parts and bounding boxes (from `ft1_context.py`) |

## 5. BOM

[`out/enclosure_bom.csv`](out/enclosure_bom.csv). The quoted prices are qty-1 prices read live on 2026-12-17 from
findchips.com's distributor listings (09:34 UTC) or the maker's own page. Digi-Key's API refused this job's
credentials (401), this job has no Mouser key, and Hammond's, Jameco's and McMaster's own pages don't serve prices to
the runner.

| Item | Part | Qty | Each | Basis |
|---|---|---|---|---|
| Box: Hammond 1590D, natural | Newark 81F3794 | 1 | $27.07 | quoted, Newark (also Powell $19.44, TME $24.92, RS $27.61) |
| Hood: bent 1.5 mm 5052 | BYU-built | 1 | $5.00 | est. (stock only; 1.5 h shop time not priced) |
| EMC gland M16, nickel-plated brass | LAPP SKINTOP MS-SC-M 16x1.5, 53112620 | 2 | $18.67 | quoted, Newark (RS $17.49, TME $4.58) |
| Gland M16, polyamide | LAPP SKINTOP ST-M 16x1.5, 53111010 | 1 | $0.99 | quoted, Newark |
| Lock nut M16, brass | LAPP SKINDICHT SM-M 16x1.5, 52103010 | 3 | $0.79 | quoted, Newark |
| Gasket on the hood's rear edges, 0.3 m | fabric-over-foam, to select | 1 | $5.00 | est. |
| Ground stud kit: M5 x 20 bolt, nuts, washers | to select | 1 | $2.50 | est. |
| PE bond: 1 m of 4 mm2 green/yellow, 2 ring lugs | to select | 1 | $4.00 | est. |
| Standoffs M3 x 8 hex, F-F, brass | Harwin R30-1010802 | 4 | $0.80 | quoted, Newark |
| Screws, washers: M3 flat and pan heads, M3 tooth washers, M4 pan heads | to select | 22 | $0.05-0.30 | est., $2.99 in all |
| Jack posts, 4-40 female screwlock | TE 5205818-2 | 2 | $0.76 | quoted, Newark |
| Labels: engraved, plus a protective-earth symbol label | to select | 1 | $1.00 | est. (engraving is machining time) |
| USB A to micro-B cable, 2 m, slim overmold | Adafruit 2185 | 1 | $4.95 | quoted, adafruit.com (08:47 UTC) |
| **Total** | | | **$97.93** | $77.44 quoted, $20.49 est. |
| Optional: conductive gasket in the lid, 0.6 m | fabric-over-foam, to select | 1 | $9.00 | est.; +5.6 dB at 2 MHz (model) |

## 6. Open items

- **Measure a real 1590D before machining.** The boss radius and the inside draft come from the drawing; the outside
  draft and the corner radii are estimates. The notch's clearance is 0.73 mm (model).
- **The DB-25 flange.** It meets the drafted wall at its bottom edge and is 0.4 mm off at its top. The jack posts pull
  it flat. A 0.4 mm inside spot-face would seat it fully (optional). Check that the jack posts' thread reaches through
  the 1.42 mm wall, the flange and a nut.
- **PS1 and PS2** have no 3D model on the board, so the fit check uses blocks of the maker's outline (est.). They
  stand 10.16 mm, well under the DB-25's 14.1 mm, so they can't set the lid clearance.
- **USB.** It needs a cable with a slim micro-B overmold (check 11 x 8 mm or smaller). An optional 5 mm board tab under
  the Pico would bring the receptacle within 2 mm of the wall.
- **The hood is a sketch.** Its corners need fold-over tabs and rivets, or a weld. Match the EMC glands' clamping
  range (4.5-9 mm, published) to the actual cable ODs.
- **The Ethernet knockout** is a placeholder; place it once the W5500 module's footprint and orientation are fixed.
- **FT-1's model** still draws the PC and its cables. Moving the XY2-100 and laser cables' ends to the box, and the
  PicoScope's and Zaber's USB to the Pi, is a change to `ft_electrical.py`, outside this folder.
- **If the PC stays** (for example for the PicoScope), P3 isn't free and none of the cabinet positions fits the
  1590D as the cabinet stands. Then P4 on a spacer is the fallback, or the cabinet's vertical duct moves.

## 7. How to rerun

CadQuery 2.8 in a Python 3.12 venv, with pyvista and Pillow for the renders. Scratch files go to `$SCX_SCRATCH`
(default `/tmp/scx`): the routed board's STEP is unzipped there, and FT-1's parts are cached there as BREP files.
KiCad's stock 3D models are read from `$KICAD9_3DMODEL_DIR` (default `/usr/share/kicad/3dmodels`) only when the
board's STEP isn't there.

```bash
python scan_enclosure.py build      # model, fit checks, out/*.step|stl, out/enclosure.json (~2 min)
python scan_enclosure.py options    # out/options.json, concept models of (b) and (c)
python scan_enclosure.py place      # builds FT-1 once (~2 min, cached in $SCX_SCRATCH/near), out/clash.json, out/placement.json
xvfb-run -a -s "-screen 0 1920x1080x24" python scan_enclosure.py render   # img/*.png
xvfb-run -a -s "-screen 0 1920x1080x24" python scan_enclosure.py video    # img/video/: assembly/, cabinet/, options.png
python ft1_context.py               # out/ft1_context.json (FT-1's part list and bounding boxes)
```

The video frames (1920 x 1080) feed [`../video/`](../video/):

- `img/video/assembly/` holds 72 turntable frames of the closed box, then 48 frames going from assembled to exploded;
- `img/video/cabinet/` holds 48 frames flying in to P3;
- `img/video/options.png` shows the three options.

The frames are regenerated by `video` and stay out of git.
