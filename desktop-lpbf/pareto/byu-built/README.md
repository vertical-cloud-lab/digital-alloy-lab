# Desktop LPBF built mostly at BYU: what fits in $35,000 of purchases

[Issue 435](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/435). The Pareto front
([`../front/`](../front/), PR 396) assumed BYU only assembles the machine. Its knee costs about $75,000 all-in, and
nothing safe came in under $35,000. Here BYU students do the labor and most of the machining, the lab's own equipment
counts at $0, and only purchases count. The safety gate ([`../safety/`](../safety/)) runs unchanged on every design.
The whole study is in [`details.md`](details.md): the method, the shops, the checks and two code reviews.

![Function and weeks to first print against expected purchases, with the $35,000 line](front.png)

## The answer

Purchases are parts, material, outsourced work, shop charges, argon and powder for commissioning, tax as BYU pays it,
and shipping. Labor counts in hours and weeks. CB 154's facility work is kept apart: circuits, the exhaust run, the
field evaluation and the chiller's circuit. Prose rounds prices to $500; tables give the model's figures.

- **A safe machine fits, but it prints Ø40 coupons, not E8 bars.** The cheapest safe machine that prints E8 bars is
  about $37,000, about $2,000 over.
- **The front's knee machine, built this way, drops from about $54,000 of purchases to about $38,500**, for about 180
  more student-hours. Owned equipment, BYU's tax exemption, the stages built at BYU and the pieces made at BYU save
  the most.
- **The students' hours set the date.** Two students at 20 h a week are busy for 97-100 % of their hours until first
  print, 17.4-19.7 weeks away. A third student saves 3-4 weeks.

| | B: best under $35,000 | K: knee under $35,000 | C: cheapest that prints E8 bars |
|---|---|---|---|
| Laser | used YLR-300-AC, imported as-is (air-cooled) | refurbished YLR-200-SM-EOS with a TEYU CW-6000DN chiller | as K |
| Bed | Ø40 coupons | Ø40 coupons | Ø40 coupons, then the T3 bed's E8 bars |
| **Purchases, expected** (low to high) | **$34,847** ($28,166 to $45,387) | **$34,034** ($27,417 to $44,510) | **$36,947** ($29,789 to $47,949) |
| Chance of $35,000 or less | 53-57 % | 65-88 % | under 1 % to 23 % |
| Budget for a 90 % chance | $36,000-37,500 | $35,000-36,500 | $38,000-40,000 |
| Facility work, kept apart (expected) | $7,400 | $8,650 | $8,650 |
| Student hours (low to high) | 632 (365 to 1,129) | 626 (361 to 1,116) | 735 (420 to 1,313) |
| **Weeks to first print**, two students | **17.7** (7.4 to 43.3) | **17.4** (7.4 to 43.3) | **19.7** (8.1 to 48.9) |
| First print, expected | coupons, 2027-04-23 | coupons, 2027-04-22 | E8 bars, 2027-05-07 |
| Function (the front's score) | 0.780 | 0.695 | 0.844 |
| Safety gate | pass, strict and optimistic | pass, strict and optimistic | pass, strict and optimistic |
| Bill | [`bom/byu-L1v2-…`](bom/byu-L1v2-loop-box-d40-recipe47-g4b-d508-byu_belt-byu_screw-pinode-byu_shop-C.md) | [`bom/byu-L1b-…-d40-…`](bom/byu-L1b-chiller-box-d40-recipe47-g3-d508-byu_belt-byu_screw-pinode-byu_shop-C.md) | [`bom/byu-L1b-…-d40_then_t3-…`](bom/byu-L1b-chiller-box-d40_then_t3-byu_shop-bo-g3-d100-byu_belt-byu_screw-opta-byu_shop-C.md) |

All three build the recoater and piston stages at BYU, have students and the ME Prototyping Lab make the machined
pieces (the flat pieces go to laser cutters), and keep the vacuum pump.

- **B** has the most function under $35,000, but rests on an as-is import. The front puts the chance that the laser
  arrives dead at one in four, and its $4,500 would be lost.
- **K** is the front's knee rule applied under $35,000. Its laser comes with returns.
- **C** fits at its expected prices only with no sales tax at all and a workbench and a PC the lab frees up (about
  $34,500). Its chiller, Ø100 window and Ø40 stage can't go.

The chances come from a Monte Carlo over every price's range, run twice: once with every price independent, and once
with half of each price moving with the others. Asking for an 80 % chance of fitting gives two more designs. Neither
prints E8 bars:

- every price independent: B with the gantry as drawn and the Opta I/O node, function 0.747, about $34,000;
- half of each price shared: K with the drawn MK-11 gas nozzle and the Opta, function 0.611, about $33,000.

## What pushes each over $35,000

| If | B | K | C |
|---|---:|---:|---:|
| As picked | $34,847 | $34,034 | $36,947 |
| Sales tax on everything (the front's rule) | $36,121 | $35,402 | $38,516 |
| The Prototyping Lab won't take the CNC batch, so the made pieces go outside | $36,610 | $35,796 | $39,081 |
| A bench test set bought for the laser's arrival checks (about $3,500, [PR 345](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/345)) | $38,347 | $37,534 | $40,447 |
| A 10 % contingency held inside the $35,000 | $38,332 | $37,437 | $40,642 |
| An owned item fails its check | $38,502 | $37,688 | $40,602 |
| The field evaluation ($6,000 expected, gate POW-11) paid from the $35,000 | $40,847 | $40,034 | $42,947 |
| Every price at the high end of its range | $45,387 | $44,510 | $47,949 |

[`details.md`](details.md) has the rest: the dead-laser case, PF's machinists, all of CB 154's facility work, the
savings one step at a time from the front's knee, weeks by crew size and weekly hours, and the lasers that don't fit.

## Owned equipment counted at $0 ([`inventory.csv`](inventory.csv))

53 rows from DAL and byu-vcl, each with a source: 25 owned, 3 ordered, 25 not found. Five count at $0:

| Item | Bill line | Before it counts |
|---|---|---|
| Class D extinguisher, Amerex B570 | S3 | nothing: it counts now, but mount it on the wall within 75 ft of travel. Amerex's [Class D sheet](https://amerex-fire.com/upl/downloads/library/class-d-extinguishers.pdf) lists powdered aluminum among the fires it controls |
| The lab's Bambu H2D | MK-17b, MK-18a | nothing: already $0 in the front |
| Explosion-proof vacuum, Nilfisk CFM 118EXP | S20 ($3,190) | its nameplate must show Class II, Division 1, Group E and Nilfisk must approve AlSi10Mg in writing: its [spec sheet](https://www.zoro.com/static/cms/enhanced_pdf/ZKUaRZXMe0smXdeZTPeBmlaUnMFEXghyBgaUZEWnNeQTf.PDF) makes "commercial alloys" in Group E a case-by-case approval |
| Full-face respirators with P3 filters | S13, S14 | each operator fit-tested, and a NIOSH P100 label |
| Spare argon regulator | G1 | a CGA-580 flowmeter regulator to at least 70 scfh |

Owned but not counted, because they are the atomizer's or not to spec: the powder storage and Class D powder, the
coats, ESD straps, argon cylinders and regulator, the atomizer's water loop, the CB 154 bench, the Pi boards, an oil
pump, gloves, and 250 g of AlSi10Mg. No oscilloscope, glovebox or spare PC was found.

## The main make, buy or outsource calls ([`make_buy.csv`](make_buy.csv))

The table covers 79 made pieces and 16 rows of bought lines (some rows group several, and one row is the owned items).
Each made piece has CAM, setup, machine and deburr hours, a learning penalty, stock and the best outside quote
(PR 404), and every row has a reason. The counts below are C's, with both beds; B and K skip the T3 bed's 15 pieces.

- **Students, on the ME Prototyping Lab's manual mill and lathe** (no fee, stock only): 9 pieces, about 72 h.
- **The Prototyping Lab's assistants, on its Haas CNC:** 9 pieces held to ±0.0005 in., about 56 h of their time. The
  T3 bore goes to the PF Manufacturing Shop's wire EDM, at its last published $65/h.
- **Outsourced, because no BYU shop hones or laps:** the window seat, the Ø40 H7 well block and the rod-seal gland.
- **Flat pieces to OSH Cut and SendCutSend:** 27 pieces, about $1,000, plus about 56 h of tapping and deburring.
- **Built at BYU in place of bought:** the recoater stage, saving about $3,000, and the piston stage, saving about
  $1,500. Both are checked against the bed-recoater run's FE and DEM loads ([`checks.md`](checks.md)).
- **Kept as bought:**
  - the frame: 80/20 cuts it for about what uncut sticks cost to ship;
  - the bench, chamber box and cabinet enclosure;
  - the scan head and controller;
  - the optics and every safety item.
- **Dropped:** the second heater zone. The T3 bore is drawn 0.12 mm longer instead.

## Before ordering, settle with BYU

The machines listed in issue 455 match the ME Prototyping Lab's list. [`../../fast-track/shop/`](../../fast-track/shop/)
routes the pieces onto them. It makes 10 of the precision pieces that this study sends outside, and keeps the flat
plates and sheet parts at the vendors.

1. **ME Prototyping Lab:** will its assistants cut a research batch with no fee? That is 4 pieces and about 24 h of
   CNC time for B or K, 9 pieces and about 56 h for C. If not, the pieces go outside: about $2,000 more and 2-2.5
   weeks sooner.
2. **PF Manufacturing Shop:** its current rate and queue for the T3 bore's wire EDM.
3. **Financial Services:** whether small card orders can go tax-free. That is worth about $1,000 here.
4. **The owned items' checks,** above. Together they are worth about $3,500.
5. **Whether the field evaluation and Facilities' work come out of the $35,000.** The field evaluation alone is
   $2,500-20,000.

## Files

| File | What it is |
|---|---|
| [`details.md`](details.md) | The whole study: the answer in full, shops, checks, method, reviews, related work |
| [`inventory.csv`](inventory.csv), [`research/`](research/) | What the lab owns or has ordered; BYU's shops; the stage parts' prices |
| [`make_buy.csv`](make_buy.csv), `make_buy.py` | Make, buy or outsource for every made piece and the bought lines that could be made |
| [`bom/`](bom/) | The three bills, each with its one-at-a-time changes |
| `front.png` | The front with the $35,000 line |
| `byu.py`, `run_byu.py`, `report.py`, `robust.py`, `checks.py`, [`out/`](out/) | The model, the search, the report, the Monte Carlo and the checks |

To rerun (numpy, pandas, matplotlib; about 3 minutes):

```bash
python make_buy.py && python run_byu.py && python checks.py && python report.py && python robust.py
```

## Done and not done

Done:

- the inventory, the shops and the make, buy or outsource table;
- build-at-BYU levels for the stages, frame cutting, heaters, one heater zone, wire EDM, controls and I/O, each
  checked against the existing FE and DEM loads;
- a search of 36,000 designs, all gated, then 3,060 on student hours;
- the three designs with bills, what pushes each over $35,000, a Monte Carlo and the plot;
- two independent reviews of the model, with every finding fixed, and a third, read-only check of these numbers
  against the outputs.

Not done:

- No new FE, CFD or DEM case: each part BYU builds carries the load of the part it replaces.
- Nothing has been confirmed with BYU's shops or Financial Services.
- No owned item has been checked.
- No redrawn parts for the BYU stages, and no drawing of the longer T3 bore.
