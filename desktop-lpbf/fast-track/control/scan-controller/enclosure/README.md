# FT-1 scan controller enclosure (issue 551)

**Choice: a Hammond 1590D die-cast aluminum box, natural finish, with a bent aluminum hood over the pluggable
terminals that carries M16 cable glands. The box sits on the bench where FT-1's PC tower stood (P3).**

Of the three options, only the 1590D takes the 166 x 100 mm board as laid out. The model shows no clashes and
27.4 mm of room over the tallest part (model). The box bonds to PE through four points:

- an M5 stud and the floor screws;
- the DB-25's shell, through its jack posts;
- the laser and status cables' shields, 360 degrees in EMC glands.

The parts cost about $76 (BOM below, mostly estimates).

Its shielding with the hood fitted is 53 dB at 2 MHz with the lid on its six screws, and 59 dB with a conductive
gasket in the lid (plane wave, model). Like any thin non-magnetic box, it does almost nothing against 60 Hz magnetic
fields, so distance has to do that job. P3 is the fields model's quietest bench position, and there the box clashes
with nothing in FT-1's model once the PC is gone (model).

The other two options lose:

- **Plastic DIN-rail housing with a tinplate can.** It shields about as well over the logic (52 dB at 2 MHz, model),
  but its board must be 208 x 86.5 mm, its connectors sit outside the can, and it can't bond to PE.
- **Conductive 3D print.** Proto-pasta conductive PLA is 30 ohm cm printed along the layers and 115 across (vendor
  data). That is about 4 million times aluminum's resistivity, and a 3 mm wall shields about 9 dB, with 0 dB magnetic
  at every frequency (model).

Every number here is labeled. **Drawing:** Hammond's dimensioned 1590D drawing (data sheet). **KiCad model:** KiCad 9's
stock 3D models, and the routed board's STEP from [`../kicad/`](../kicad/). **Model:** this CadQuery model, or the
fields sub-agent's shielding model in [`../sim/fields/`](../sim/fields/). **Published:** handbook or vendor values.
**Est.:** an estimate. Nothing here has been built or measured.

![The closed box](img/enclosure-closed.png)

## 1. The three options compared

![The three options](img/options-side-by-side.png)

| | (a) Die-cast aluminum: Hammond 1590D + hood (chosen) | (b) Plastic DIN-rail housing + tinplate shield can | (c) Conductive 3D-printed box |
|---|---|---|---|
| Fit | The 166 x 100 board fits, with an R6 notch at the front-middle screw boss. 27.4 mm clear over the tallest part (model). | **Doesn't fit.** The 12-module CamdenBoss CNMB/12 class housing (212.1 x 90 x 58) takes a 208 x 86.5 board (maker's data), so the board would be redrawn long and narrow. | Fits: designed around the board. 185 x 118 x 57 outside (model). |
| Shielding at 2 MHz (plane wave / magnetic, with openings) | 53 / 34 dB, lid on 6 screws; 59 / 35 dB with a lid gasket (model) | 52 / 50 dB over the logic only; connectors and cables are outside the can (model) | 9 / 0 dB conductive PLA; 37 / 0 dB graphene PLA; 49 / 22 dB Electrifi (model) |
| Shielding at 60 Hz (magnetic) | 0.2 dB (model) | 4.9 dB (model) | 0 dB (model) |
| Grounding | The box is chassis: M5 stud and 4 mm2 to PE, floor screws to the panel. The DB-25 shell bonds through its jack posts, and the cable shields bond 360 degrees in the EMC glands on the hood. | The can is the logic ground and the DIN clip is plastic, so the box can't bond to PE. Cable shields need a separate clamp bar. | Poor. Carbon-black PLA is ~30 ohm cm (published), so a stud or heat-set insert makes a contact of tens to hundreds of ohms (est.). |
| Cost | ~$76 for the parts (BOM in section 5; box ~$17-34 from search-result listings, the rest est.) | Housing ~$20-40, can ~$10-30 (est.), plus a board redesign | Filament ~$15-25 for conductive PLA, ~$150+ for Electrifi (est.) |
| Lead time | A stock part at distributors (est. 2-5 days); the hood is bent in-house (est. 1.5 h) | Housing in stock (est.); board redesign 1-2 weeks (est.) | A 10-14 h print (est.) |
| Machining | D cutout and spot-face, 3 rectangular cutouts, USB slot, 8 holes, 3 tapped M3 (est. 2-3 h by hand, under 1 h on a CNC mill) | Terminal windows cut in plastic; the can soldered to the board | None: printed with the openings, plus brass heat-set inserts |
| Thermal path | Board → 4 brass standoffs → 2.5 mm aluminum floor → bench. 793 cm2 of outside surface (model). | PC/ABS (k ~0.2 W/m K, published typical), inside the cabinet's warm air | PLA softens near 55-60 °C (published Tg); k ~0.2-0.5 W/m K (est.) |

Shielding effectiveness, in dB, with every opening included (model). The (a) rows use the fields sub-agent's
functions, [`../sim/fields/shielding.py`](../sim/fields/shielding.py), with this design's openings:

- the DB-25 flange, held at its two jack screws;
- the 12 x 9 USB cutout;
- the 24 V nylon gland;
- the hood's gasketed rear seam;
- the lid seam.

The EMC glands close on the cable shields. The other rows are the fields sub-agent's own, from
[`../sim/fields/out/shielding.json`](../sim/fields/out/shielding.json).

| Option | 60 Hz H | 20 kHz H | 100 kHz plane | 2 MHz plane | 30 MHz plane | 300 MHz plane |
|---|---|---|---|---|---|---|
| (a) 1590D + hood, conductive gasket in the lid | 0.2 | 31.9 | 84.7 | 58.7 | 35.2 | 15.2 |
| (a) 1590D + hood, lid on its 6 screws | 0.2 | 31.9 | 79.1 | 53.1 | 29.6 | 9.6 |
| (a) fields sub-agent's 1590 with open plug cutouts, gasketed lid | 0.2 | 29.8 | 82.3 | 56.3 | 32.8 | 12.8 |
| (b) tinplate can over the logic | 4.9 | 20.6 | 77.7 | 51.7 | 28.2 | 8.2 |
| (c) conductive PLA (Proto-pasta), 3 mm | 0.0 | 0.0 | 9.2 | 9.1 | 7.9 | 0.9 |
| (c) graphene PLA, 3 mm | 0.0 | 0.0 | 39.4 | 37.0 | 23.7 | 5.0 |
| (c) Electrifi, 3 mm | 0.0 | 0.0 | 70.8 | 48.5 | 25.2 | 5.2 |

The filament numbers behind (c) are vendor data, collected in
[`../sim/fields/out/shielding.json`](../sim/fields/out/shielding.json):

| Filament | Resistivity (ohm cm) | sigma (S/m) | 3 mm wall, ohm/sq |
|---|---|---|---|
| Proto-pasta conductive PLA, printed along layers | 30 (115 across layers) | 3.3 | 100 |
| Graphene PLA | 0.6 | 167 | 2 |
| Electrifi | 0.006 | 16 700 | 0.02 |
| Die-cast aluminum, for comparison | 7e-6 | 1.4e7 | 3.6e-5 (2 mm) |

The fields model puts the magnetic pickup at every candidate position far below every threshold (simulated, see
[`../sim/fields/out/placement.json`](../sim/fields/out/placement.json)), so the box's job is less shielding than a
clean ground. It gives the cable shields, the DB-25 shell and the board's chassis holes one metal skin to end on.

## 2. The model

![Exploded](img/enclosure-exploded.png)

[`scan_enclosure.py`](scan_enclosure.py) builds it in CadQuery. The box frame: the origin is at the box's outside
bottom center, +x runs along its length, the connector ("front") wall is at y = -59.75, and +z is up.

**The box (drawing).**

- Outside: 187.75 x 119.5 x 56.0 (box with lid).
- Inside: 178.86 x 111.61 at the floor, 183.25 x 115.00 at the rim, 51.0 deep.
- Floor 2.5, lid plate 1.9 (4.0 with its lip).
- Six 6-32 lid screws on a 178 x 110 pattern, in full-height bosses. The mid bosses leave 100.11 clear, which makes
  their radius 4.94.
- From that inside draft the long walls run from 3.95 at the floor to 2.25 at the rim. The outside is taken as
  straight (est.); the real casting has a little outside draft too.
- Mass: body 443 g and lid 122 g (model volume x 2.74 g/cm3, published density for A380), hood 38 g. About 720 g
  with the hardware, not counting the board (est.).

**The board (KiCad STEP).**

- 166 x 100 x 1.6 on four M3 x 8 brass hex standoffs (5.5 AF, female-female), held by M3 x 6 flat heads countersunk
  from below the floor. Its bottom is at z = 10.5 and its top at 12.1.
- KiCad to box: box_x = x - 83.0; box_y = -55.12 + (100.0 - y). The connector edge sits 1 mm inside the front
  wall's inside face.
- Three changes were made to the board for the box, and the routed board has all three:
  - **J2's flange.** The DB-25's flange front face sits on the wall's inside, with pin row 1 at y = 87.9. KiCad's
    model puts the flange 13.1 mm in front of pin row 1, so the footprint's nominal position would have put the
    flange 2.1 mm into the wall.
  - **Mating faces.** J3, J4 and J1's mating faces sit at the board edge.
  - **The notch.** It is R6.0 at (83, 100.2), clearing the boss by 0.73 mm. R5.5 left 0.24.

**Fit inside the box (model, with the routed board's STEP).**

- No part of the board touches the body, lid or hood, except the DB-25's flange. That rests on the wall's inside:
  0.00 mm at its bottom edge, opening to 0.4 mm at its top because of the draft.
- J3 and J4 are 1.40 mm from the wall and J1 is 1.26 mm.
- The board is 0.73 mm from the front-middle boss, 1.06 mm from the corner bosses, 6.77 mm from the end walls and
  5.18 mm from the back-middle boss.
- The tallest part is the DB-25 at z = 24.6, which leaves 27.4 mm to the lid's lip.

**Openings (model; box frame, mm).**

| Opening | Where | Size | What for |
|---|---|---|---|
| DB-25 (J2, XY2-100 HEAD) | front wall, x -46.0, z 18.35 | D cutout 41.0 wide at the top x 11.0, 10-degree sides; 2 x 3.2 holes at 47.04 c/c; outside spot-face 62 x 18 x 2.0 deep | The D cutout passes the mating (male) plug's shell. The spot-face leaves a 1.42 mm wall, so standard 4.8 mm jack posts let the plug seat fully on a 3.4 mm casting. The jack posts clamp the flange to bare aluminum. |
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
- Each plug has an M16 x 1.5 gland on its axis, at z = 20:
  - nickel-plated brass EMC glands (LAPP SKINTOP MS-SC-M class) for LASER and STATUS IN, with brass lock nuts, so
    the cable shields end 360 degrees on metal bonded to the box;
  - a nylon gland for 24 V.
- The glands reach 55.5 mm in front of the wall, and the hood is what puts them there. The plugs mate from outside
  with only 1 mm between the board edge and the wall, so a gland in the wall would leave no room to plug in inside.
- To unplug a terminal: undo the three screws and slide the hood back along the cables.

**Labels (model).** All are engraved 0.4 mm deep:

- lid: "FT-1 SCAN CONTROLLER", "XY2-100 | LASER GATE + 0-10 V | STATUS IN", "24 V DC, 2.2 W max", the lab and the
  issue, and "CONNECTORS THIS SIDE";
- front wall: "XY2-100 HEAD" over the DB-25, and "PE" over the stud;
- right end: "USB";
- left end: "ETH (opt.)";
- hood: "LASER", "STATUS IN" and "24 V" over their glands.

![Lid off](img/enclosure-inside.png)

![Lid labels](img/enclosure-lid-labels.png)

## 3. Where it goes in FT-1

The candidate positions and the box's axes at each come from the fields sub-agent's
[`../sim/fields/out/placement.json`](../sim/fields/out/placement.json); its ranking is P3, P1, P4, P2.
`scan_enclosure.py place` builds FT-1 (`ft_model.build("FT-1")`, vendor CAD off) and places the box, hood, glands
and board at each position. It then intersects the following with FT-1's 599 parts:

- the box, the hood, the glands and the mated plugs (a DB-25 metal backshell, 55 x 17 x 60, est.);
- a 30 mm pull zone beyond each plug and gland, as `ft_electrical.py` checks;
- the XY2-100 cable's bend zone: radius 64 mm, which is 7.5 x its 8.5 mm OD for a shielded cable.

Results are in [`out/placement.json`](out/placement.json) (model):

| Position | Clashes | Nearest parts | Verdict |
|---|---|---|---|
| **P3**, on the bench where the PC tower stood; connector side toward the back (+y) | **0**. The ten overlaps it had were all with the PC, its RTC4 and the PC's mains plug, which the box replaces. | Bench top 0 (it sits on it), stand base plates 49.4 mm, stand brackets 55.0 mm, stand screws 69.8 mm, uprights 79.1 mm | **Fits.** Chosen. |
| P1, in the cabinet at rail B's free right end | 28 as given: the given floor plane (x = 448) lies behind the back panel's face (x = 467). Moved out onto rail B (floor at x 485) it still has 15. | The vertical duct, the B-C duct, rail B's end clamp, the USB-RS485 adapter, field terminals, rail C | **Doesn't fit.** The free length on rail B between its end clamp (y 192) and the vertical duct (y 354) is 162 mm, against the box's 188, and the hood's glands land on the B-C duct. |
| P4, on the gantry's back cross-beam | 2 as given: the box sits 0.3 mm into the beam (1.3 cm3) and the head plate's top flange (0.4 cm3). On a 3 mm spacer: 0 clashes, 2.7 mm clear. | Cross-beam, brace pivots, head-plate flange | Fits on a 3 mm spacer, but the USB, 24 V and status runs get long. |
| P2, low right on the back panel by rail D | not modeled. The fields sub-agent gives it as nominal only, since the free space is smaller than the box. | | |

**What the box replaces at P3.** The box takes the place of:

- the PC tower (a Dell Pro Tower) with its SCANLAB RTC4 board;
- the PC's mains cord;
- the PC's Ethernet cable to the Pi.

The XY2-100 and laser cables now start at the box, on the PC's old route up to the cabinet. The PicoScope's and the
Zaber stage's USB cables, which went to the PC, are assumed to go to the Pi instead.

The USB cable from the Pico 2 can enter the cabinet through its bottom "eth" gland, which the PC's Ethernet used
(suggested). The USB end of the box (the right end; box +x is world -x) has its plug and 30 mm pull zone clear
(model).

![P3](img/placement-P3-wide.png)

![P3 close](img/placement-P3-close.png)

P1 and P4, for comparison: [`img/placement-P1.png`](img/placement-P1.png), [`img/placement-P4.png`](img/placement-P4.png).

## 4. Exports (`out/`)

Each file is kept under 10 MB. Anything bigger is zipped, and the with-board versions leave out the board's
0603/0805 passives (parts under 5 mm).

| File | What |
|---|---|
| `scan-controller-enclosure.step.zip`, `.stl` | the enclosure alone: box, lid, hood, glands, screws, stud |
| `scan-controller-enclosure-with-board.step.zip`, `.stl.zip` | the same with the routed board (KiCad STEP) |
| `scan-controller-enclosure-placed-P3.step.zip`, `.stl.zip` | placed at P3 in FT-1's world frame |
| `enclosure-body.stl`, `enclosure-lid.stl`, `enclosure-hood.stl` | single parts, for machining and the hood's flat pattern |
| `option-din-concept.step/.stl`, `option-printed-concept.step/.stl` | the other two options, concept level |
| `enclosure.json` | dimensions, walls, material, masses, openings, fit checks, placement summary |
| `options.json` | the comparison, with every shielding number |
| `placement.json` | every position's clashes, the overlaps resolved by removing the PC, and the nearest parts |
| `enclosure_bom.csv` | the priced BOM |
| `ft1_context.json` | FT-1's parts and bounding boxes (from `ft1_context.py`) |

## 5. BOM

[`out/enclosure_bom.csv`](out/enclosure_bom.csv) totals **$76.44** for the required items, or $91.44 with the
optional conductive gasket.

Only one price was read live: the 2 m USB A to micro-B cable, Adafruit 2185, $4.95, read 2026-12-17 08:47 UTC. Every
other row says why it is an estimate:

- Hammond's, Digi-Key's and TME's pages answer the runner with a Cloudflare check, and Mouser's with a captcha.
- Digi-Key's API refused the token (401), and this job has no Mouser API key.
- McMaster's pages give no price without JavaScript.

The 1590D is entered at $24. Search-result listings read the same day put it at GBP 17.38 (Rapid), AUD 36.38 (RS
Australia), CAD 47.16 (Digi-Key Canada) and USD 17.42 (Octopart). The hood is BYU-built: about $5 of 0.063 in. 5052
and about 1.5 h of shop time, not priced. A SendCutSend-style part would be about $25-35 at qty 1 (est., not quoted).
CLAUDE.md's route for vendor pages that block the runner, the CubXL-Pi browser rig, could turn the estimates into
live reads in a later session.

## 6. Open items

- **Measure a real 1590D before machining.** The boss radius and the inside draft come from the drawing; the outside
  draft and the corner radii are estimates. The notch's clearance is 0.73 mm (model).
- **The DB-25 flange.** It meets the drafted wall at its bottom edge and is 0.4 mm off at its top. The jack posts pull
  it flat. A 0.4 mm inside spot-face would seat it fully (optional).
- **USB.** It needs a cable with a slim micro-B overmold (check 11 x 8 mm or smaller). An optional 5 mm board tab under
  the Pico would bring the receptacle within 2 mm of the wall.
- **The hood is a sketch.** Its corners need fold-over tabs and rivets, or a weld. Match the EMC glands' clamping
  ranges to the actual cable ODs.
- **The Ethernet knockout** is a placeholder; place it once the W5500 module's footprint and orientation are fixed.
- **If the PC stays** (for example for the PicoScope), P3 isn't free and none of the cabinet positions fits the
  1590D as the cabinet stands. Then P4 on a spacer is the fallback, or the cabinet's vertical duct moves.

## 7. How to rerun

CadQuery 2.8 in a Python 3.12 venv, with pyvista and Pillow for the renders. Scratch files go to `$SCX_SCRATCH`
(default `/tmp/scx`). KiCad's stock 3D models are read from `$KICAD9_3DMODEL_DIR` (default
`/usr/share/kicad/3dmodels`) when the board's STEP isn't there.

```bash
python scan_enclosure.py build      # model, fit checks, out/*.step|stl, out/enclosure.json (~1 min)
python scan_enclosure.py options    # out/options.json, concept models of (b) and (c)
python scan_enclosure.py place      # builds FT-1 once (~2-7 min, cached in $SCX_SCRATCH/near), clashes, out/placement.json
xvfb-run -a -s "-screen 0 1920x1080x24" python scan_enclosure.py render   # img/*.png
xvfb-run -a -s "-screen 0 1920x1080x24" python scan_enclosure.py video    # img/video/: assembly/, cabinet/, options.png
python ft1_context.py               # out/ft1_context.json (FT-1's part list and bounding boxes)
```

The video frames (1920 x 1080) feed [`../video/`](../video/):

- `img/video/assembly/` holds 72 turntable frames of the closed box, then 48 frames of the exploded assembly;
- `img/video/cabinet/` holds 48 frames flying in to P3;
- `img/video/options.png` shows the three options.

The frames are regenerated by `video` and can stay out of git.
