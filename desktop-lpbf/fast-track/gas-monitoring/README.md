# Gas monitoring: the argon manifold, the HEPA and the analyzer checks (issue 495)

For [issue 495](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/495), which closes gaps the every-step
video ([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md)) found in chapters 7 and 8: beats 7.0008, 7.0031,
8.0013, 8.0016, 8.0020, 8.0024, 8.0056 and 8.0061. The powder, tools, stock and ordering gaps of the same issue are in
[`../supply/README.md`](../supply/README.md), whose §0 maps every gap to its file. It picks:

- the cylinder pressure transducers and an automatic cylinder changeover for the argon manifold;
- the box-pressure transmitter;
- the HEPA element, a pressure-drop gauge across it, and the point to change the element;
- the certified span gas and a spare cell for the trace O₂ analyzer.

Each comes with its part number, how it connects, and the I/O it needs.

Nothing here was ordered. Prices and stock were read on 2026-12-17 (UTC times in §6), mostly through headed Chrome on
the runner with its traffic sent through a lab Pi on BYU's network, by navigation only (no clicks, no typing, no
sign-in). Every number says where it comes from: **(source)** for a page or datasheet, **(model)** for
`../fast_track.py`, **(estimate)** for a judgment.

The rows other files take in:

| where | what |
|---|---|
| [`../parts.csv`](../parts.csv) | G2c (changeover), G2d (cylinder transducers), G4b (HEPA gauge), G5b (span gas), G5c (spare cell), G6b (box-pressure transmitter), C3b (second analog board) |
| [`../control/make_tables.py`](../control/make_tables.py) → [`../control/io-list.csv`](../control/io-list.csv) | G-14 to G-17: the four 4-20 mA inputs (the box transmitter on the MCC 128's ch 6; the HEPA transmitter and the cylinder transducers on an MCC 118, C3b) |
| [`../bom-full/lines/`](../bom-full/lines/) `gas-water.csv`, `electrical.csv` | the same parts as BOM lines, in the sub-assembly "Gas monitoring and changeover" (B0579-B0589), with their `later` rows in [`../budget-35k/decisions.csv`](../budget-35k/decisions.csv). They supersede [`../supply/bom-lines.csv`](../supply/bom-lines.csv), written while PR 473 was open |
| §2.6 below | what the supervisor does with each signal, for the supervisor run (`ftctl` is not changed here) |
| §3.3 below | the HEPA change point, for the written-procedures run's HEPA change procedure |

## Under the $35,000 cap (Dec 17)

FT-1 has a hard $35,000 hardware cap, labor excluded (issue 544, [`../budget-35k/`](../budget-35k/README.md)). The gas
monitoring bought now stays the trace O₂ analyzer (G5) and the room O₂ monitor (S4). Everything this README adds waits
in `later`, with what stands in for it until then:

| id | when it is bought (`decisions.csv`) | until then |
|---|---|---|
| G2c | with G2b, and only if EHS allows two FT-1 cylinders on a manifold | no changeover: FT-1 has one cylinder |
| G2d, C3b | after first coupons | the operator reads the 25GX regulator's inlet gauge before each build and checks it covers the build's argon |
| G6b | after first coupons | PR 506's Magnehelic 2010 box gauge shows the box pressure on the gas panel (PR 506 is open, and the gauge isn't in this BOM or the $34,957: $79-92 there) |
| G4b | after first coupons | the HEPA's rise is read on the same box gauge, at the build's set flow (§3.3) |
| G5b | before G5's first scheduled span check, 2-3 months after it arrives | the arrival check of §4.1, inside eBay's 30-day return window |
| G5c | when the span checks show a weak cell | no spare cell: a dead cell stops builds for the days a new one takes |

- **One FT-1 cylinder.** FT-1's argon cylinder will be a third cylinder in CB 154, beside the atomizer's two, pending
  EHS (Sterling's comment of Dec 17, 08:37 UTC). G2b's two-cylinder header and the second cylinder are `later` too: they
  are the build powder's matching cut. Until EHS allows a second cylinder, a T3 build (about 1.6 cylinders) changes
  cylinders at about 60 % of the build ([`../budget-35k/t3.md`](../budget-35k/t3.md#ehss-cylinder-rule)'s fallback),
  and the changeover (§2.1) waits with them.
- **C3b is now an MCC 118** (§2.4): $102.00 against the MCC 128's $199.00.

## 1. Summary

| id | what | part number | price | I/O |
|---|---|---|---|---|
| G2c | automatic (semi-automatic) changeover, one size-300 cylinder each side, CGA 580 | Harris SG 900 BR 1R 1L 580 | about $2,000 (source: a listing, not opened; §2.1) | none (mechanical) |
| G2d | a pressure transducer on each cylinder, with cable and tee | AutomationDirect ProSense SPTD25-20-3000H + CD12L-0B-020-A0 + Swagelok SS-4-ST | $133.00 + $12.50 each (source); the tee not read | G-14, G-15 |
| G6b | box-pressure transmitter, ±15 in. w.c., LCD | Dwyer MSX-W24-IN-LCD | $250-490 (estimate from the MSX-W12's $254.80, source) | G-16 |
| G4b | HEPA pressure-drop transmitter, 0-5 in. w.c., LCD | Dwyer MSX-W12-IN-LCD | $254.80, 26 in stock (source) | G-17 |
| G4 | HEPA element (unchanged) and housing (the two spare elements are G4b's, §3) | McMaster 9179K14 in 5169K72 | $48.73 an element (source) | - |
| C3b | an MCC 118, for the cylinder transducers and the HEPA transmitter (FT-1) | Digilent MCC 118 (6069-410-000) | $102.00; DigiKey 805, Mouser 477 in stock (source: read through the lab Pi rig, Dec 12) | 8 inputs, 3 used |
| G5b | span gas, 500 ppm O₂ in N₂, 105 L, ±2 %, with a stainless fixed-flow regulator | GASCO 105ES-159-500 + GASCO 70-SS-0.5 | $120.99 (source: a listing, not opened) + $409.95 (source) | - |
| G5c | spare cell for the Alpha Omega Series 3000 | Alpha Omega 3SEN | $572.00, 1 in stock (source) | - |

All together about $4,000 for FT-1 (estimate: the sum of the rows, with the spare elements and the fittings not read),
all of it `later` under the cap (above).
Of that, the changeover is about $2,000 and replaces G2b's manual header (about $500 of it, PR 473's lines); it is
needed only with two cylinders, that is for the T3 bed (§2.1).

## 2. The argon manifold

### 2.1 The changeover (G2c): Harris SG 900 BR 1R 1L 580

**Why.** A T3 build takes about 15 std m³ of argon, 1.6 size-300 cylinders (model: `argon_t3()`; parts.csv G2b). So the
T3 bed needs two cylinders on one line. G2b's manual header (Harris 9103310) can feed both cylinders together. But then
both empty at the same time, and changing either one stops the gas. A changeover feeds from one side. When that side
runs down, the other side takes over without a gap in the flow, and the empty cylinder can be swapped mid-build.

**Under the cap it waits** (above): FT-1 has one cylinder until EHS allows a second, so G2c is bought with G2b, if at
all.

**What** (source: Harris, *Gas Distribution Systems* catalog, pp. 32-33): the SG 900 BR is a semi-automatic switchover
in chrome-plated brass barstock. It comes with:

- a wall panel and brackets;
- diaphragm shut-off valves on the headers;
- 24 in. stainless pigtails with check valves (the ordering code's `1R 1L`: one cylinder on each side);
- a line regulator.

Its ratings are 3,000 psig in, 0-125 psig out and 750 SCFH of oxygen or inert gas, with 1/4 in. NPT inlets and outlet;
`580` is the CGA 580 gas service (N₂, He, Ar). FT-1T3 needs 154 SCFH of argon at Provo (source: parts.csv G1b), about a
fifth of that rating.

- **Switching:** the user sets which side is primary with a lever. The switchover moves to the reserve side by itself
  when the primary runs down, and the lever resets it. The individual regulators need no adjustment.
- **Options** (source: the same pages): high-pressure alarm system, 3,000 psig, P/N 4300324. It needs 115 VAC for its
  alarm box (source: p. 54, for the regulator alarm kit). It isn't needed: the transducers (§2.2) do the same job
  through the Pi.
- **Price:** about $2,000 (source, weak). A search result for a Zoro and Grainger listing (Grainger KH2004, "Harris Gas
  Switchover System, Argon, Helium, Nitrogen, 0.965"-14 Inlet, 1/4 in NPT F Outlet, 0 to 125 psi") showed about $2,000 (the figure is under Sources).
  Its specs match the SG 900 BR 1R 1L 580, but neither page opened through the Pi (both returned nothing), so the
  match isn't confirmed. Ask the local gas supplier for a quote too: they sell Harris.
- **How it connects:**
  - each cylinder's CGA 580 valve → its pigtail → a street tee (G2d, for the transducer) → the switchover's inlet;
  - the switchover's 1/4 NPT outlet → a 1/4 NPT male × 3/8 in. tube connector → G3b's main solenoid → the needle
    valve → G1b's Dwyer RMC-104 → the box.
  - The switchover's own line regulator takes the place of G1b's Harris 25GX. The 25GX stays the regulator for one
    cylinder: FT-1 on the Ø40 bed before the T3 parts come, and the fallback if the switchover is off the line.
- **What it replaces:** G2b's header and its fittings (PR 473's lines B0235, B0252 and the pigtails and adapters under
  G2b in `bom-full/lines/gas-water.csv`). G2b keeps the second cylinder.
- **The CAD:** it draws the 9103310 header on the Justrite stand's panel (`cad/vendor/gas-vacuum/gv_model.py`,
  `harris_200`). The SG 900 BR's panel is about 11 × 9 in. (source, read off the catalog's layout sketch, whose
  dimensions aren't labeled clearly). Redrawing it belongs with the CAD, not here.
- **Order it with G2b,** in the order list's "wait" group, because the T3 bed decision holds both (that decision is
  Sterling's).

### 2.2 The cylinder transducers (G2d): AutomationDirect ProSense SPTD25-20-3000H

Specs (source: AutomationDirect's SPTD25 datasheet and the part's page):

- 0-3,000 psig, 4-20 mA on two wires from 8.5-36 VDC;
- ±0.5 % of full range (±15 psig);
- 1/4 in. NPT male port, M12 4-pin connector;
- wetted parts 17-4PH stainless; proof pressure 7,250 psig, burst 14,500 psig;
- load up to (V − 8.5 V)/21.5 mA, so 720 Ω at 24 V;
- 1 ms step response.

The datasheet says "Not cleaned for oxygen service", which doesn't matter on argon.

The 0-3,000 psig range covers any size-300 argon fill, and matches the switchover's 3,000 psig inlet rating (source).
The SPTD25-20-5000H (0-5,000 psig) costs the same. It would suit a higher-pressure cylinder up to 5,000 psig, but
G2c's inlet is rated 3,000 psig, so such a cylinder would change the changeover too (estimate: none of the repo's argon
quotes is for one).

**Price and stock:** $133.00, "Backordered", "45 more, earliest 12/30/2026" (source, read 2026-12-17T03:46Z). The
cable, CD12L-0B-020-A0 (M12 axial female to pigtail, 2 m, PVC), is $12.50 with the same earliest date (source). Both
are `later` under the cap, bought after first coupons; ordered then, they arrive in about a week (estimate: ground from
AutomationDirect's Georgia warehouse).

**How each connects:**

- **Process:** a 1/4 NPT 316 street tee (Swagelok SS-4-ST, male × female × female; price and rating not read) between
  each pigtail and the switchover's inlet, with the transducer in the branch. Seal the threads with PTFE tape or
  paste, and leak-check at cylinder pressure with snoop. If the delivered switchover has a spare 1/4 NPT port on
  each inlet gauge, use that instead.
- **One cylinder** (before G2c, and on FT-0 and FT-1V if they get one): the same transducer on the regulator's inlet,
  through a tee at the inlet gauge's port. On the 25GX that port is standard. On FT-0's McMaster 78595A5 its size
  wasn't read.
- **Electrical:**
  - 24 V (+) from the cabinet's control supply → M12 pin 1 (brown);
  - pin 3 (blue) → a 250 Ω shunt at the Pi;
  - the shunt's other end → 0 V.
  - The MCC 118 (C3b) reads 1-5 V across the shunt on its one range, ±10 V. Below 3.6 mA (0.9 V) the loop is open: the reading is
    NaN and the supervisor reports a fault, as G-07 does today.
  - The pin colors are the M12 convention for a two-wire 4-20 mA device (estimate); check them on the cable's label.

**Why not a third transducer on the line:** the box-pressure transmitter (§2.3) and the trace analyzer already show a
regulator that has failed, low or high, so a line-pressure transducer would add nothing they don't already catch
(estimate).

### 2.3 The box-pressure transmitter (G6b): Dwyer MSX-W24-IN-LCD

The Dwyer Series MSX Magnesense (source: DS-MSX Rev. 5):

- service "Air and non-combustible, compatible gases" (argon is one);
- ±1 % FSO, ±1 %/year stability;
- 4-20 mA on two wires from 10-36 VDC;
- pressure limit 6 psi for ranges 2-4;
- process connections: barbs for 1/8-1/4 in. ID tubing;
- NEMA 4X.

The ordering code picks wall mount (`W`), bidirectional (`2`), range 4 (15 in. w.c., 4,000 Pa: ±37 mbar), inches of
water (`IN`), with the LCD (`LCD`).

**Why ±15 in. w.c.:**

- The box runs at +5-10 mbar, its relief opens below +20 mbar, and the door's corners lift at +22 mbar (source:
  parts.csv E6). A blocked exhaust takes the box past +20 in a quarter second (model: `gas_line()`).
- The transmitter has to see the whole span up to the door's lift with room to spare: +37 mbar covers it.
- Bidirectional also shows a box under room pressure. That can happen after the flow stops while the gas cools,
  and a box below the room pulls air in through any leak.
- 1 % of the range is about ±0.4-0.75 mbar (estimate: 1 % of 15 or of 30 in. w.c.).

**Price:** Kele has no page for the W24. Its MSX-W12-IN-LCD is $254.80 (list $490), "26 IN STOCK" (source, read
2026-12-17T03:46Z), so the W24 is about $250-490 (estimate: the same series and housing). Dwyer sells it direct
through DwyerOmega, whose page blocked the runner. If the W24 has a long lead, the MSX-W23-IN-LCD (±28 in. w.c.,
±70 mbar) does the job, with half the resolution.

**How it connects:**

- **Pressure:** the high port goes by 1/8 in. ID tubing to a barbed tee in the line of the box pressure gauge (that
  gauge, its tap and the relief are the wiring-and-gas run's). The low port stays open to the room; put it inside the
  cabinet if the room has drafts.
  - The transmitter's LCD can stand in for that gauge if the wiring-and-gas run agrees. It reads in in. w.c.: +20 mbar
    is +8.0 in.
  - The tap carries no flow, so it takes in little fume. Bring the tube off the top or side of the tap, never the
    bottom (estimate).
- **Electrical:** a 4-20 mA loop like §2.2's into the MCC 128's ch 6 (G-16). It draws up to 21 mA (source).
- **It is a reading, not an interlock.** The passive relief (E6) protects the door: software is too slow for a
  blocked exhaust (model: 0.23 s from +10 to +22 mbar). The transmitter shows the purge and lasing pressures, logs
  them with each build, and warns (§2.6).

### 2.4 The inputs: the MCC 128's ch 6, and an MCC 118 (C3b)

The MCC 128 (C3) has two inputs free in every configuration, ch 6 and ch 7: ch 0-2 carry the three O₂ signals, and
the loop option claims ch 3-5 (source: `../control/io-list.csv`). The Pi has no GPIO left (source: io-list G-11). The
gate-permit board's PERMIT_OK takes one of the two (source: `../control/custom-control/gate-permit-board.md`).

- **The box-pressure transmitter takes ch 6,** in every configuration; ch 7 is PERMIT_OK's.
- **The HEPA transmitter goes on the MCC 118 (C3b), ch 2,** with the cylinder transducers. Both are bought after first
  coupons, for FT-1. FT-1V has no MCC 118 in parts.csv, so it reads the HEPA drop on the transmitter's LCD, or gets a
  C3b of its own ($102).
- **The two cylinder transducers go on an MCC 118** (C3b, FT-1 only; `later`, with G2d):
  - Digilent MCC 118, SKU 6069-410-000, $102.00; DigiKey 805 and Mouser 477 in stock (source:
    `../../pareto/controls/reads.csv`, read through the lab Pi rig on 2026-12-12T07:23Z). Mouser's API confirmed it on
    Dec 18: $102.00, 477 in stock, 20 days' lead past that. Digi-Key's API still refuses the stored client ID (401);
  - ±10 V only, 12-bit: 1-5 V across the 250 Ω shunt spans about 820 counts, about 3.7 psi a count on the 0-3,000
    psig transducers (model: 4 V / (20 V / 4,096)), plenty for a cylinder gauge;
  - it stacks on the first boards with its own address jumper (source: MCC's DAQ HAT documentation, which allows up
    to eight boards on one Pi; not re-read today);
  - it leaves five inputs free. A second MCC 128 ($199.00) would keep one board type; MCC's `daqhats` library drives
    both, so the supervisor's calls differ by the board's class (estimate).
- **Power:** the four loops add at most 4 × 22 mA = 88 mA at 24 V, about 2.1 W (source: each datasheet's maximum),
  on the cabinet's 24 V control supply. The wiring run can fold that into `power-budget.csv`'s 24 V CTRL line.

### 2.5 I/O rows (io-list G-14 to G-17)

Added to `../control/make_tables.py`'s `IO` list after G-13 and written into `io-list.csv` by it:

| id | device | signal | level | to |
|---|---|---|---|---|
| G-14 | SPTD25-20-3000H on cylinder A (G2d) | cylinder A pressure, psig | 4-20 mA = 0-3,000 psig | 250 Ω → MCC 118 (C3b) ch 0 |
| G-15 | SPTD25-20-3000H on cylinder B (G2d; with G2c) | cylinder B pressure, psig | 4-20 mA = 0-3,000 psig | 250 Ω → MCC 118 (C3b) ch 1 |
| G-16 | Dwyer MSX-W24-IN-LCD (G6b) | box pressure, mbar gauge | 4-20 mA = −15 to +15 in. w.c. | 250 Ω → MCC 128 ch 6 |
| G-17 | Dwyer MSX-W12-IN-LCD (G4b) | HEPA housing drop, mbar | 4-20 mA = 0-5 in. w.c. (set on the unit) | 250 Ω → MCC 118 (C3b) ch 2 |

Ch 3-7 of the MCC 118 stay free; ch 7 of the MCC 128 is PERMIT_OK's.

### 2.6 What the supervisor can do with them (for the supervisor run)

These are proposals with estimated thresholds; `ftctl` isn't changed here. All four signals go in the build log every
second (estimate: as the O₂ signals are).

| check | when | rule (estimate) | state |
|---|---|---|---|
| **Enough argon** | preflight | the argon left, Σ (p − 200 psig) / p_full × 9.5 std m³ over the cylinders on the line, must be at least 1.2 × the build's planned use (`ftctl`'s simulated build: purge plus build at its flows). p_full is the reading when a full cylinder was put on; 200 psig is the changeover pressure the regulator was sized for (source: `fast_track.py` `REG_CHANGEOVER_PSIG`, an estimate there) | HOLD, naming the cylinder to change |
| **Low cylinder** | armed | the feeding side under 500 psig | warning |
| **Switched over** | armed | the reserve side's pressure starts to fall | log it, and remind the operator to reset the lever and swap the empty cylinder |
| **Box over pressure** | lasing | box over the relief's set point − 2 mbar for 2 s (the relief margin of `fast_track.py`) | warning: a loaded HEPA or a part-blocked exhaust; with the HEPA's rise (§3.3) it says which |
| **Box under room** | armed | box below 0 mbar for 5 s | warning: air can come in |
| **Purge check** | purge | box pressure rises to its purge value within 10 s of the main valve opening | HOLD if it doesn't: a hose off or the lid open |
| **HEPA** | lasing, at the set flow | the rise over the reading logged when the element was new (§3.3) | warning at 3/4 of the change point; at the change point, HOLD before the next build (not mid-build) |
| **Loop open** | always | any of G-14 to G-17 under 3.6 mA | fault, as G-07 |

## 3. The HEPA

### 3.1 The element (G4): keep McMaster 9179K14 in the 5169K72 housing

- **9179K14** (source, read 2026-12-17T03:46Z): "HEPA Polyester Plastic and Fiberglass Element, for Vacuum-Rated Air
  Intake Filter, 2-11/16" High", 99.97 % efficiency, "For Use With: Air, Inert Gas", $48.73 each, "Delivers Friday".
- **5169K72**, its housing (source, same read): $107.84, "Delivers Friday"; 1/2 NPSC ports, max 18 scfm, 220 °F.
- **Buy two spare elements with G4b** (estimate: one to change and one in hand while the next is ordered). They are in
  parts.csv's G4b, but bom-full's G4b lines (B0583, B0585: $299.80) leave them out, so add them ($97.46) when G4b is
  bought (`later`). The
  reliability plan prices two spares at $50-150 each (source: `../../reliability/maintenance-plan.md`); McMaster's
  price is $48.73.
- **No rated final drop is published.** McMaster names neither the element's maker nor its rated drop. Its specs
  match Solberg's "HE" series (99.97 % at 0.3 µm, and the 5169K72's 220 °F is Solberg's −15 to 220 °F element
  range). Solberg's manual gives:
  - change-out at "10" to 15" / 250-380mm H2O Over Initial Delta P";
  - "Always document initial pressure drop during start-up when element is clean" (source: Solberg, *IOM Inlet Vacuum
    Filters*, §3 Table 4 and §C);
  - HEPA media at 5-9 CFM/ft² by duty (Table 2).

  So the element's own limit is a 250 mm w.c. (24.5 mbar) rise over its clean drop (estimate: that the McMaster
  element is a Solberg HE).
- **Media velocity:** at 27 L/min the media runs at 1.1-3.0 CFM/ft²; at 86 L/min, 3.5-9.4 (model: 300-800 cm² of
  media, `fast_track.py` `HEPA_MEDIA_CM2`, an estimate). The Ø40 bed's flow is well inside Solberg's band; the T3
  bed's reaches its top. That agrees with G4's note: over about 3 mbar at 86 L/min, two housings in parallel or a
  bigger one.

### 3.2 The pressure-drop gauge (G4b): Dwyer MSX-W12-IN-LCD

The same series as §2.3, unidirectional, range 2: 5 in. w.c. (12.5 mbar). Kele's listing gives its scales as "RANGE 1,
2, 3, 5" in. w.c., selectable on the unit, and its media as "Air, Inert Gas, ..."; it shows the drop on its LCD at the housing and sends it to the Pi (G-17).

- **Price:** $254.80, "26 IN STOCK", media "Air, Inert Gas" (source: Kele, read 2026-12-17T03:46Z).
- **Range:** set it to 5 in. w.c. (12.5 mbar). The housing reads about 0.5-0.7 mbar clean at 27 L/min and about
  2.0 at 86 L/min with the bigger bores (model), and the change points (§3.3) are under 9 mbar. 1 % of 5 in. is
  ±0.12 mbar (source: ±1 % FSO).
- **Taps:** one 1/8 NPT tap on each side of the housing: the high side in the line just before the housing's inlet,
  the low side just after its outlet. A brass 1/2 NPT tee with a 1/8 NPT branch suits each port (part numbers not
  read; about $30-60 for both with the barbs, estimate). Bring the tubes off the tops of the taps (estimate).
- It costs less than a Magnehelic plus a separate transmitter (estimate), and the gauge reads at the housing without
  the PC.

### 3.3 The change point (for the written-procedures run's HEPA change procedure)

**Change the element on whichever comes first:**

1. **The box's limit:** while lasing, the box has to stay at least 2 mbar under the relief's set point R (source:
   `fast_track.py` `RELIEF_MARGIN_MBAR`, an estimate there). The element's drop is the only term in the exhaust that
   grows with use. So its allowed rise is R − 2 mbar − p₀, where p₀ is the box's pressure while lasing with a new
   element.
2. **The element's limit:** a rise of 250 mm w.c. (24.5 mbar) over its clean drop (§3.1).

The box's limit always comes first here. Measure the clean reading (the G4b gauge at the build flow) and p₀ (G-16) at
commissioning and at each element change. Log both, as Solberg asks.

| bed and exhaust | flow | box lasing, new element p₀ | housing reading, new | allowed rise (R 18.5-19.5 mbar) | **change at a rise of** | warn at |
|---|---|---|---|---|---|---|
| Ø40, CB75 check valve, CAD bores | 27 L/min | 8.5 mbar (model) | 0.7 mbar (model) | 8.0-9.0 | **7.5 mbar (3.0 in. w.c.)** | 5.5 mbar |
| Ø40, CB75, bigger bores | 27 L/min | 8.0 | 0.5 | 8.5-9.5 | **7.5 mbar (3.0 in. w.c.)** | 5.5 mbar |
| T3, CB75, bigger bores | 86 L/min | 14.9 | 2.0 | 1.6-2.6 | **1.5 mbar (0.6 in. w.c.)**, about twice the element's clean drop | 1.1 mbar |
| T3, low-crack check valve, bigger bores | 86 L/min | 8.5 | 2.0 | 8.0-9.0 | **7.5 mbar (3.0 in. w.c.)** | 5.5 mbar |
| T3, CB75, CAD bores | 86 L/min | 19.6 | 3.8 | none | don't run: G3b's note already asks for the bigger bores | - |

- **The numbers** come from `fast_track.py`'s `exhaust_budget()` (model), whose clean element drop is itself an
  estimate (0.85-2.25 mbar at 86 L/min). R is the relief's set point. That relief is the wiring-and-gas run's. The
  model's lowest workable R for the T3 bed with bigger bores and the CB75 is 18.5 mbar, and it must stay under
  20 mbar (source: parts.csv E6), so the table takes R from 18.5 to 19.5.
- **Recompute it at commissioning:** change at a rise of R − 2 − p₀, with the relief's real set point and the
  measured p₀, rounded down to the next 0.5 mbar.
- **Until G4b (`later`), read it on the box gauge.** The element's drop is the only exhaust term that grows with use
  (1. above), so the box's own rise at the build's set flow is the element's rise. On PR 506's Magnehelic 2010 (0-10
  in. w.c.; PR 506 is open, and the gauge isn't in the $34,957: see [the cap](#under-the-35000-cap-dec-17)):
  - log p₀, the box's reading while lasing with a new element, at commissioning and at each change;
  - warn, and order a spare element, at p₀ plus the warn column (on the Ø40 at 27 L/min: 8.5 + 5.5 = 14.0 mbar,
    5.6 in. w.c., model);
  - change at p₀ plus the change column (8.5 + 7.5 = 16.0 mbar, 6.4 in. w.c., model), and never let the box pass
    R − 2 while lasing (16.5 mbar, 6.6 in. w.c., at R = 18.5).
  - The T3 bed with the CB75 changes at a 1.5 mbar rise (0.6 in. w.c.): small on the gauge's 0-10 in. w.c. scale, so read it with care,
    or fit G4b before the T3 builds (estimate).
- **Compare readings at the same flow only.** The element's drop scales about linearly with flow and the ports' with
  its square (model). Take the reading at the build's set flow, and the rise against the new element's reading at
  that same flow.
- **For the Ø40 bed the element is held well under its own rating** (7.5 of 24.5 mbar). For the T3 bed with the CB75 it
  is held to about twice its clean drop. That is the `HEPA_LOADED = 2.0` the model sized the relief with, so the two
  agree.
- **A rise is not the only reason to change it.** The written-procedures run's dust hazard analysis may cap the
  condensate an element can hold by mass or by builds, and the element is handled as a fire hazard and bagged out
  under argon (PR 266 §3.7, as the fast-track README cites it). Those rules are the procedures run's, and whichever limit comes first applies.

## 4. The analyzer checks

### 4.1 Span gas (G5b): 500 ppm O₂ in N₂, GASCO 105ES-159-500, with a GASCO 70-SS-0.5 regulator

**What the analyzer's manual asks** (source: Alpha Omega Instruments, *Series 3000 Trace Oxygen Analyzer Instruction
Manual*, Rev 4.0619, §6):

- the sensor is linear, so one calibration gas is enough, and "NO ZERO CALIBRATION IS REQUIRED";
- the calibration gas is a "defined concentration of oxygen with a balance of nitrogen", at 30-70 % of the range used
  most, for three-range analyzers;
- a two-stage regulator delivering under 1 psig, with a metal diaphragm, "preferably stainless steel";
- stainless or copper tubing ("DO NOT USE RUBBER OR PLASTIC TUBING");
- 0.5 L/min, then a step to 1 L/min to check that the reading doesn't change (a change means a leak);
- a check every 2-3 months if the lab has no protocol of its own. That is more often than the reliability plan's six
  months, and the manual's figure is the one to use.

**Until G5b (`later`): the arrival check.** G5 is a used unit with eBay's 30-day returns, so check on arrival that its
cell responds, without opening it to air. The manual says air (209,000 ppm), or anything above the analyzer's highest
range, "must be avoided to help preserve the longevity of the sensor", and asks for the isolation valves to be closed
whenever the analyzer is off line (source: the manual, Rev 4.0619: its notes on the sensor, the optional Sensor
Auto-Isolation and intermittent use).

1. **On UHP argon:** flow G2's argon through the sample line at 0.5 L/min. The reading should fall to a few ppm
   (estimate: UHP argon is 99.999 %); the manual allows about an hour for a sensor that has seen air to settle.
2. **At the first purge:** keep the sample isolation valve (G-04) closed until the box is below 10,000 ppm by the
   purge's volume changes (model), then open it. The reading should come down with the box. `ftctl` opens G-04 on
   the percent sensor instead (G6 below 1.5 %, `trace_open_below_pct` in `../control/ftctl/config.py`), and G6 is
   `later` under the cap. Until G6 is fitted, `ftctl` needs a purge-time fallback for this step, opening at no more
   than 10,000 ppm (for the supervisor run: 1.5 % is also above the cell's top range).
3. If either fails, return G5 inside the 30 days. Neither check gives the reading's accuracy: that is G5b's job, at the
   first scheduled span check.

**Why 500 ppm.** FT-1 starts a build below 1,000 ppm and trips at 1,500 ppm (source: `../control/README.md`). The
analyzer's widest range is 0-10,000 ppm (source: io-list G-05), so it is a three-range unit, most likely the
0-100/1,000/10,000 ppm "Y" range (estimate: the listing doesn't give its model code). Builds run on its 0-1,000 ppm
range, so 300-700 ppm; 500 ppm is in the middle. If the recirculating loop (#426) is fitted, it runs at 70-100 ppm on
the 0-100 range; add a 50 ppm cylinder then (GASCO's numbering suggests 105ES-159-50, not checked).

**What:**

- **GASCO 105ES-159-500:** 500 ppm O₂, balance N₂, 105 L, C-10 connection, ±2 %, 1,200 psi. A Zoro listing at $120.99
  (source, weak: a search result; Zoro's pages return nothing to the Pi, so it wasn't opened).
- **Regulator: GASCO 70-SS-0.5,** stainless, fixed 0.5 L/min, C-10, "designed for reactive calibration gases", 1,500 psi
  gauge: $409.95, "Typically ships in 2 weeks" (source: Darley, read 2026-12-17T04:02Z). It is fixed-flow, not the
  two-stage regulator the manual describes, but it is the stainless stock part that fits a C-10 cylinder at the
  manual's 0.5 L/min.
  - For the manual's 1 L/min step, use a 1.0 L/min regulator (GASCO 70-SS-1.0 class, not read), or skip the step and
    leak-check the span line with the box's own line instead (estimate).
  - GASCO's brass 70-0.5 is about $142 (source, weak: a PartsSource search result) if the stainless one's lead is a
    problem.
- **How it connects:** a span port on the analyzer's sample line, so the cell isn't opened to air for a check:
  - a 1/4 in. stainless tee and a ball valve just before the analyzer's inlet; close the sample isolation valve G-04
    during the check;
  - the regulator's outlet → 1/8 in. stainless tube → the span port.
  - The sample line and G-04 are the wiring-and-gas run's; these parts aren't chosen here.
- **How long it lasts:** 105 L at 0.5 L/min is 210 minutes (model: simple division, ignoring the last of the
  cylinder). At 15-20 minutes a check that is about ten checks, two years at the manual's interval (estimate). Check
  the cylinder's certificate for its expiry date (not read).

### 4.2 The spare cell (G5c): Alpha Omega 3SEN

- **3SEN**, "Replacement sensor for Series 3000 oxygen analyzer": $572.00, "1 in stock" (source: Instrumart, read
  2026-12-17T04:02Z). The manual's appendix is the MSDS "for the 3SEN Oxygen Sensor" (source), so 3SEN is the
  standard cell.
- **Before ordering, check the analyzer's label** once it arrives: a unit built with the optional CO₂-resistant sensor
  would need its own cell (source: the datasheet lists that option). The cell's warranty is one year from shipment
  (source: manual).
- **Keep it sealed until needed.** The manual says to keep a new cell's time in air as short as possible: it may take
  about an hour to settle on calibration gas, longer the more air it saw (source: manual §7.1). Change it when the
  span checks need adjusting more and more often (source: manual §7.1).
- **Buy it with G5 or after the first span checks?** G5 is a used eBay unit with a cell of unknown age (source: parts.csv
  G5). Buying the spare with it would cost $572 now and give the backup the reliability plan asks for; under the cap it
  is `later`. The first span
  check (§4.1) shows whether the installed cell is weak. Here it is in the FT-1 group, after the analyzer; it doesn't
  hold the first builds.

## 5. Notes for other rows

- **G1b:** with G2c, the Harris 25GX serves only the single-cylinder configuration (§2.1). Keep it: it is the
  regulator FT-1 uses before the T3 parts and the fallback, and it is cheap.
- **G2b:** with G2c, its manual header, pigtails and outlet adapter would drop out, leaving the second cylinder's
  $110-300. parts.csv's G2b keeps the fast-track's text (the Dec 17 merge kept it), and under the cap G2b and the
  second cylinder are `later` (above).
- **G4:** unchanged. The two spare elements are in parts.csv's G4b row, with the gauge, but not in bom-full's G4b lines
  (§3).
- **The maintenance plan** (`../../reliability/maintenance-plan.md`) estimated these items: transducers, pre-build gas
  check and changeover $1,000-2,500; HEPA gauge $175-400; box transmitter $100-250; span gas $150-300; trace cell
  $300-600. Read against those:
  - transducers and changeover: about $2,500 (source + estimate);
  - HEPA gauge: $255 plus taps;
  - box transmitter: $250-490, over its high end;
  - span gas with a stainless regulator: about $530, over its high end because of the regulator;
  - cell: $572.

## 6. Sources

| read (UTC) | what | where |
|---|---|---|
| 2026-12-17 | Harris *Gas Distribution Systems* catalog, SG 900 BR pp. 32-33, alarm kits p. 54 | [acomee.com.mx (PDF)](https://www.acomee.com.mx/catalogos/catalogosh/HARRIS%20GAS%20DISTRIBUTION%20SYSTEMS.pdf) |
| 2026-12-17 | search result: Zoro / Grainger KH2004, $1,973.99; both pages blank through the Pi | (not opened) |
| 2026-12-17T03:46Z | SPTD25-20-3000H, $133.00, backordered, earliest 12/30/2026; CD12L-0B-020-A0 $12.50 | [automationdirect.com](https://www.automationdirect.com/pn/SPTD25-20-3000H) |
| 2026-12-17 | ProSense SPTD25 datasheet | [automationdirect.com (PDF)](https://cdn.automationdirect.com/static/specs/prosensesptd25transmitters.pdf) |
| 2026-12-17 | Dwyer DS-MSX Rev. 5 | [omega.com (PDF)](https://assets.omega.com/spec/DS-MSX.pdf) |
| 2026-12-17T03:46Z | Kele MSX-W12-IN-LCD, $254.80, 26 in stock | [kele.com](https://www.kele.com/product/pressure/dry-differential-pressure-transmitter-multi-range/dwyer/msx-w12-in-lcd) |
| 2026-12-17T04:02Z | Kele MSX-W24-IN-LCD: "Page Not Found" | (same path, `msx-w24-in-lcd`) |
| 2026-12-17T03:46Z | McMaster 9179K14 ($48.73) and 5169K72 ($107.84), "Delivers Friday" | [9179K14](https://www.mcmaster.com/9179K14/), [5169K72](https://www.mcmaster.com/5169K72/) |
| 2026-12-17 | Solberg *IOM Inlet Vacuum Filters* (US) | [solbergmfg.com (PDF)](https://www.solbergmfg.com/cdn/shop/files/IOM_Inlet-Vacuum-Filters_US.pdf) |
| 2026-12-17 | Alpha Omega Series 3000 manual (Rev 4.0619) and datasheet | [manual (PDF)](https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf), [datasheet (PDF)](https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Datasheet.pdf) |
| 2026-12-17T04:02Z | Instrumart 3SEN, $572.00, 1 in stock | [instrumart.com](https://www.instrumart.com/products/45861/aoi-3sen-replacement-sensor) |
| 2026-12-17 | search result: GASCO 105ES-159-500 at Zoro, $120.99 | (not opened) |
| 2026-12-17T04:02Z | Darley: GASCO 70-SS-0.5, $409.95, "Typically ships in 2 weeks" | [shop.darley.com](https://shop.darley.com/product/gasco-70-series-stainless-steel-calibration-gas-regulator-fixed-05-lpm-c10-70ss05/01t2E00000QZeXEQA1) |
| 2026-12-17 (order list) | Digilent MCC 128, $199.00, in stock | [`../shop/out/live-reads-2026-12-17.csv`](../shop/out/live-reads-2026-12-17.csv) |
| 2026-12-12T07:23Z | Digilent MCC 118 (6069-410-000), $102.00; DigiKey 805, Mouser 477, Newark 5 | [`../../pareto/controls/reads.csv`](../../pareto/controls/reads.csv) (through the lab Pi rig) |
| 2026-12-18T02:06Z | Mouser API (`scripts/vendor_api.py mouser 6069-410-000`): MCC 118, $102.00 at 1, 477 in stock, lead "20 Days"; Digi-Key's API: 401 "Invalid clientId" at the token step | Mouser Search API; [mouser.com](https://www.mouser.com/ProductDetail/Digilent/6069-410-000) |
| 2026-12-17T08:37Z | Sterling: a $35,000 hardware cap; FT-1's cylinder a third in CB 154, pending EHS | [issue 495](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/495) |
