# Supply: the build powder, the powder tools, the shop's stock, receiving and storage (issue 495)

For [issue 495](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/495). The every-step video
([`../video/every-step/GAPS.md`](../video/every-step/GAPS.md)) shows gaps that no other follow-up of issue 476 covers.
This folder closes the ones about the powder, its tools, the shop's stock and ordering (chapters 1, 2, 6 and 7). The
gas-monitoring gaps (chapters 7 and 8) are in [`../gas-monitoring/README.md`](../gas-monitoring/README.md), and the
dump stand MK-31 (chapter 2) is in [`../fab/parts.py`](../fab/parts.py). Section 0 maps every gap to the file that
closes it.

**Nothing here was ordered.** ME Orders and approvals are Sterling's. Prices and stock were read on 2026-12-17, by
navigation only (no clicks, no typing, no sign-in). Most pages were read through headed Chrome on the runner, with its
traffic sent through a lab Pi on BYU's network. Every number says where it comes from: **(source)** for a page or a
file, **(model)** for a script's output, **(estimate)** for a judgment. Prices over $1,000 are rounded to the nearest
$500 in prose; the tables keep each page's own figure.

| file | what |
|---|---|
| this README | the choices and why; the receiving address (§8) and the storage plan (§9) |
| [`powder-lot-record.md`](powder-lot-record.md) | FT-1's first lot record (powder-spec.md §8's form), filled in as far as the order allows |
| [`../bom-full/lines/monitoring-safety.csv`](../bom-full/lines/monitoring-safety.csv) | P2-P6 as BOM lines, in the sub-assembly "Powder and lab tools" (B0590-B0598); the gas rows are in `gas-water.csv` and `electrical.csv`. [`bom-lines.csv`](bom-lines.csv), written while PR 473 was open, is superseded by them |
| [`../budget-35k/decisions.csv`](../budget-35k/decisions.csv) | each new row's phase under the $35,000 cap (below) |
| [`../parts.csv`](../parts.csv) | P2 (powder), P3 (vacuum oven), P4 (balance), P5 (sieve), P6 (blast cabinet); the gas rows are listed in the gas-monitoring README |
| [`../shop/order_list.py`](../shop/order_list.py) → [`../shop/order-now.md`](../shop/order-now.md) | the new rows in the order list, their groups, and §6's stock part numbers |

## Under the $35,000 cap (Dec 17, updated Dec 18)

FT-1 has a hard $35,000 hardware cap, labor excluded (issue 544, [`../budget-35k/`](../budget-35k/README.md)), and the
build powder has to be on the order list (Sterling's comment of Dec 17, 08:37 UTC). `check.py --cap` passes at
$34,957, $43 under, with issue 551's scan controller board merged in (model: `budget.py`).

- **Now: the powder (P2),** $830 (source) and its hazmat freight, $100 (estimate). It is on the order list in "wait",
  on one decision: where EHS lets 22 lb of aluminum powder be kept (§9.1).
- **Its matching cut: G2b's header set and the second cylinder** ($680) go to `later`. FT-1's one cylinder will already
  be a third in CB 154, beside the atomizer's two, pending EHS, so a fourth on a manifold waits for EHS anyway. Until
  then a T3 build changes cylinders partway ([`../budget-35k/t3.md`](../budget-35k/t3.md#ehss-cylinder-rule)).
- **The merge's matching cut (Dec 18):** merging issue 551's scan controller board put the plan $191 over. Two
  consumables are now bought in the sizes FT-1 uses, from McMaster, which the order list already uses. That saves $234
  (source: McMaster, read through the lab Pi at 01:49-01:50 UTC):
  - six 1 gal steel cans (4084T66, three packs of two, $52.26) in place of Uline's carton of 34 ($156) (§9.1);
  - one pint of 99 % isopropyl alcohol (3190K809, $8.74) in place of MSC's carton of 12 ($138.96) (§7).
- **Later:** the vacuum oven (P3), before reused powder is loaded or if the first coupons show hydrogen porosity. Until
  then each build takes fresh powder from a sealed container.
- **Checks of owned items, at $0 now:** the lab's balance (P4), the lab's 63 µm sieve (P5) and a BYU shop's
  glass-bead cabinet (P6). If one fails its check, its price moves to `now`, and the $43 doesn't cover any of them.
- **The stock** follows `bom-full`'s Speedy Metals rows, which the cap counts; McMaster's part numbers are the
  fallback (§6, §7).
- **Storage** uses the atomizer's powder storage (S21's own cabinet is bought only if EHS asks for one) and S22's wall
  bracket (the gas stand G10b is `later`; §9).

## 0. Every gap this issue closes, and where

| beat | gap in the video | what closes it | where |
|---|---|---|---|
| 1.0087, 1.0088 | most stock part numbers not chosen; the BOM and the order list name different vendors | a part number for every stock row: Speedy Metals first, as the BOM has it, McMaster the fallback; one vendor for the stock | §6, §7 |
| 1.0091 | the build powder isn't on any order list | P2: 10 kg of Carpenter PowderRange AlSi10Mg, 20-63 µm, from Additive Plus | §1, order list |
| 1.0119 | no receiving address or storage plan | the address, by kind of shipment, and a storage plan for powder, cylinders and optics | §8, §9 |
| 2.0096 | no blast cabinet for the substrate discs | P6, if 117 EB has none | §5 |
| 2.0132 | the dump stand MK-31 isn't designed | MK-31 in `fab/parts.py`: its pieces, fasteners, route, hours and CAM programs (voxel-checked) | [`../fab/parts.py`](../fab/parts.py) `mk31()`, [`../fab/gcode/MK-31_B.ngc`](../fab/gcode/MK-31_B.ngc) |
| 6.0074, 7.0014, 7.0020 | no balance that reads milligrams | P4 | §3 |
| 7.0006 | the vacuum oven isn't in parts.csv | P3, unless the lab has one | §2 |
| 7.0007 | powder-spec.md isn't on this branch | restored from PR 266, word for word, at [`../../powder-spec.md`](../../powder-spec.md); FT-1's first lot record filled in | [`powder-lot-record.md`](powder-lot-record.md) |
| 7.0008, 8.0013 | no pressure transducers on the argon manifold | G2d | [gas-monitoring §2.2](../gas-monitoring/README.md#22-the-cylinder-transducers-g2d-automationdirect-prosense-sptd25-20-3000h) |
| 7.0031, 8.0016 | no box-pressure transmitter | G6b | [gas-monitoring §2.3](../gas-monitoring/README.md#23-the-box-pressure-transmitter-g6b-dwyer-msx-w24-in-lcd) |
| 7.0065 | no sieve for recovered powder | P5 | §4 |
| 7.0024 | no bead blaster (the shop's is assumed) | P6, after asking 117 EB | §5 |
| 8.0020 | the HEPA element's rated final pressure drop isn't chosen | the change point | [gas-monitoring §3.3](../gas-monitoring/README.md#33-the-change-point-for-the-written-procedures-runs-hepa-change-procedure) |
| 8.0024 | the span gas and the spare cell aren't quoted | G5b, G5c | [gas-monitoring §4](../gas-monitoring/README.md#4-the-analyzer-checks) |
| 8.0056 | no transducers on the manifold, no automatic changeover | G2c, G2d | [gas-monitoring §2.1](../gas-monitoring/README.md#21-the-changeover-g2c-harris-sg-900-br-1r-1l-580) |
| 8.0061 | no pressure-drop gauge across the HEPA | G4b | [gas-monitoring §3.2](../gas-monitoring/README.md#32-the-pressure-drop-gauge-g4b-dwyer-msx-w12-in-lcd) |

Other runs own the neighboring gaps: the box relief valve and the box pressure gauge (the wiring-and-gas run), the
receiving procedure, the HEPA change procedure, the powder reuse limit and the dust hazard analysis (the
written-procedures run), and the powder per build (the hopper run).

## 1. The build powder (P2)

**Buy 10 kg of Carpenter Additive's PowderRange AlSi10Mg, 20-63 µm, from Additive Plus: $830, in stock.** It comes as
two sealed 5 kg containers (source: Additive Plus, read 2026-12-17T04:10Z).

- **Why AlSi10Mg:** the process files name it. Every starting set is for AlSi10Mg
  ([`../process/README.md`](../process/README.md) §2: 255 W, 1.25 m/s, 0.10 mm hatch, 30 µm layers for the cubes), and
  the lean costing budgets AlSi10Mg ([`../lean/README.md`](../lean/README.md)).
- **Why this powder** (source: the product page):
  - **The same cut as FT-1's spec.** Its size is 20-63 µm, FT-1's cut ([`../../powder-spec.md`](../../powder-spec.md)).
  - **A named US mill.** It is vacuum-induction melted and nitrogen atomized by Carpenter Additive, to AMS7018. The lot's
    certificate gives chemistry, D10/D50/D90, flow and apparent density.
  - **It ships now.** The page says "IN STOCK" and "Order today → ships by Dec 18", by ground carrier from Gardena, CA.
  - **The cheaper options aren't in stock.** CNPC's AlSi10Mg ($410 for 10 kg) and A-Powder's ($380) are made to order
    in China (source: the same page).
  - **No small pack was found.** The lean costing priced 1 kg at $70-194/kg but found no US cart price for it
    (`lean/prices.csv`, 2026-12-12). Additive Plus sells AlSi10Mg in 10 kg lots only.
- **How much the first builds need:**
  - 400-825 g for commissioning and five builds, including the heel left in the hopper (source: lean/README.md);
  - 45-50 g a build on the Ø40 (source: video beat 7.0012). The hopper run settles which.
  - So 10 kg is 12-25 times the first builds' need (model: 10,000 / 825 and 10,000 / 400). The rest serves the
    T3 bed's builds, the dose calibrations and the reuse study.
- **Cost:** $830, plus hazmat ground freight, $50-150 (estimate, lean/prices.csv), so about $1,000 in all. This
  replaces the lean costing's $120-340 for 1 kg.
- **Its limits are looser than FT-1's spec.** Carpenter's limits:
  - at most 10 wt% over 63 µm (ASTM B214);
  - at most 10 vol% under 20 µm (ASTM B822);
  - O 0.10 % (source: the product page).

  FT-1's spec allows 5 wt% and 5 vol%, and O ≤ 0.10 % (powder-spec.md §7). So:
  - ask for the lot's certificate before the powder ships;
  - copy its numbers into [`powder-lot-record.md`](powder-lot-record.md);
  - a lot over the fines cap still serves FT-1's development builds, but its record says so (fast-track README,
    §3.7).
- **Storage decides when to order.** 10 kg is 22 lb. Anyone who stores or processes 5 lb or more must notify the local
  emergency response agency and keep a written emergency plan (NFPA 660 22.10.1.1, as the fast-track README cites it).
  - So the order list waits on EHS's answer on where the powder is stored (§9.1).
  - It needs no other decision. It is in stock and ships the next business day, so it is in hand about a week after it
    is ordered (estimate: 2-4 business days by ground from California, then BYU's receiving).
  - It is needed before FT-0's first powder layer (source: video beat 1.0091).
- **How it is bought:** through ME Orders. Additive Plus takes a purchase order, an invoice or a card (source). Ask for
  the certificate of analysis with the order. Hazmat freight may need EHS's sign-off as a chemical purchase (ask EHS
  with §9.1's question).

## 2. The vacuum oven (P3)

**MTI DZF-6020, 25 L, to 200 °C, about $2,000 (110 V, ETL), with a two-stage rotary-vane pump. Buy them only if the lab has
no vacuum oven that reaches 200 °C.** Reads are from MTI, 2026-12-17T04:47Z.

- **The drying it has to do:** under vacuum, about 200 °C, for 2 h, the night before (source: video beat 7.0006, from
  Edison's review in [`../../vacuum-and-purge.md`](../../vacuum-and-purge.md)).
- **What the oven does** (source: MTI's page):
  - continuous working range RT + 10 °C to 200 °C, ±1 °C control, with over-temperature protection;
  - under 50 mTorr at 200 °C on a 240 L/min pump;
  - KF25 pump port, a vacuum gauge, an isolation valve and a leak valve for venting;
  - 300 × 295 × 275 mm inside, two shelves, 700 W at 110 V;
  - "Low stock: 1 left".
  - 200 °C is its top. MTI's DZF-6020-HT400P goes to 400 °C if the drying setting ever rises.
- **The pump isn't included.** MTI recommends a two-stage rotary-vane pump (source). The pump, its KF25 hose and an
  oil-mist filter add about $600-1,000 (estimate). The lab's own roughing pump will do if it pulls under 1 Torr.
- **Use** (estimate; the written-procedures run writes the steps):
  - spread the powder thin in a stainless tray, so it dries through;
  - let it cool under vacuum;
  - vent with argon through the leak valve, then open the door, so hot aluminum powder never meets air;
  - log the drying (temperature, time, gas) in the lot's record (§8's moisture row).
- **Not read:** Across International's AccuTemp AT09 (to 250 °C) showed a Cloudflare check through the lab Pi. The run
  stopped there, as CLAUDE.md asks.

## 3. The balance (P4)

**Ohaus Scout STX223: 220 g × 0.001 g, about $900-1,500.** Zoro listed it at $889.99; Transcat ("ships in 3-4
weeks"), Ward's and Fisher at about $1,000-1,500 (source, weak: search results, not opened; each figure is under Sources). Transcat's own page
showed no price ("Please contact Transcat Customer Service for availability"; read 2026-12-17T04:25Z).

- **Why milligrams:** one 30 µm layer on the Ø40 is about 50 mg (source: video beat 7.0012). Weighed ten strokes at a
  time, a dose reads to about 0.2 % (estimate). 220 g takes a transfer can plus a build's 45-50 g (video beat 7.0014).
- **Why this one:** it runs on 4 AA cells as well as its adapter (source: Transcat's page), so it works inside the
  glove bag (A01), or a glovebox later, without a power feedthrough. It also does powder-spec.md §8's 0.01 g weighings of the sieve fractions.
- **Check it** with a 200 g class F1 weight each month (estimate; the weight isn't chosen).

## 4. The sieve (P5)

**Gilson V8SF #230: an 8 in. all-stainless No. 230 (63 µm) ASTM E11 sieve, $109.80, with its pan (V8SFXPN, $50.10) and
cover (V8SFXCV, $26.80).** Each sieve is serial-numbered and comes with a certificate of conformance (source: Gilson,
read 2026-12-17T04:25Z).

- **Why 63 µm:** reused powder is sieved after every build at the top cut only, 63 µm (No. 230). The same sieve does the
  lot record's oversize check, by ASTM B214 (source: powder-spec.md §2.1 and §8).
- **Where:** dry, under argon in the glove bag (A01; the glovebox P1 is `later`). Its frame is 2-5/8 in. tall
  (2-1/8 in. stacked) and 8 in. across (source), so it goes in before the bag is sealed.
- The V8SF #230 BU adds a No. 35 backing cloth, if the fine mesh dents (source).
- The reuse limit, and the steps, are the written-procedures run's.

## 5. The blast cabinet (P6)

**Ask 117 EB first.** Issue 455's list of the shop's machines ([`../shop/machines.csv`](../shop/machines.csv)) names no
blast cabinet, so the shop's isn't confirmed. If it has none, buy **McMaster 3464K11**: a bench-top cabinet on a steel
stand, about $1,000, "Delivers Monday via freight" (source: McMaster, read 2026-12-17T04:25Z).

- **Why a cabinet:** the substrates (MK-05, MK-29b, MK-26) are glass-bead blasted evenly matte after facing. As faced,
  their tool marks return 4 W into the fiber's core at 400 W; blasted, 0.05 W (source: the fast-track README, from issue
  451's back-reflection study).
- **What 3464K11 is** (source):
  - 18 × 16 × 16 in. inside;
  - suction feed, a dust collector, an LED light and a foot pedal;
  - 10 lb of 100-mesh glass bead included;
  - 12 cfm at 80 psi of shop air, 120 V.
- **Its dust is aluminum.** Blasting aluminum leaves aluminum fines in the dust collector, so:
  - ask EHS before using a shared cabinet (the dust hazard analysis is the written-procedures run's);
  - keep its media for aluminum only, so no steel grit embeds in a substrate (estimate).
- The freestanding 3283K4 (about $2,000, "Delivers Tuesday via freight") if a bigger one is wanted (source).
- It is over 70 lb by freight (estimate), so it goes to the ELLB dock (§8).

## 6. Stock for the shop's pieces: part numbers

The order list (`shop/order-now.md` §6) buys the stock for the pieces the shop keeps for January. When the video was
made, 15 of its 20 rows had no part number (video beat 1.0087). Since the Dec 17 re-quote, Xometry and SendCutSend cut
most of those pieces, so the table has 9 rows (MK-31's, from issue 495, included). **Buy them from Speedy Metals, as `bom-full`'s rows have them:** the cap
counts those prices, and McMaster's cost about $130 more for the seven bars (model: the two columns' sums; not like
for like, since two Speedy rows also cover other blanks), more than the cap's $43 of headroom. McMaster's part numbers, read 2026-12-17T04:04-04:48Z (the cube on its own product page, the
rest from McMaster's tables), are the fallback for a size that can't arrive in time:

| piece | stock (fab/parts.py) | Speedy Metals, cut to length (bom-full row, FT-1) | McMaster fallback | McMaster price (source) |
|---|---|---|---|---|
| MK-22b | 6061 bar 3-1/2 × 3-1/2 in., sawn 40 long | **p-2507**, 2 in., $22.70 (B0560) | 8975K571, 3-1/2 in. cube, ±0.024 in. | $82.33, "Delivers Friday" |
| MK-10a | 6061 round tube for Ø95.25 × ID 88.9, 108.9 long | **p-4630**, 4 in. OD × 0.250 in. wall, 5 in., $22.45 (B0564); turn the OD to 95.25 | 9056K51, 4 in. OD × 1/4 in. wall, 1/2 ft | $50.12 |
| MK-10c | 1-3/4 in. 6061 plate, 140 × 140 | **p-2335**, flat bar 1-3/4 × 5-1/2 in., 6 in., $62.88 (B0550) | 89155K974, plate 1-3/4 × 6 × 6 in., 0/+0.060 in. | $75.04 |
| MK-15c | 6061 bar for a 44.45 × 69.85 × 43 blank | **p-2501**, 1-3/4 in. square, 13 in. with the other blanks, $36.79 (B0558) | 9008K51, 1-3/4 × 1-3/4 in., sawn 70 long, 1/2 ft | $31.68 |
| MK-06a | seamless 304 tube 1/2 in. OD × 0.035 in. wall, 89 long | **pc-4469**, 11 in., $6.71 (B0565); measure the OD on arrival | 89895K744, seamless 304, 1/2 in. ±0.005 in. OD | $11.88 a foot |
| MK-19b | 6061 round bar 2 in., 50 long each (2) | **p-2464**, 3 in., $9.24 (B0555): `later`, with the camera (MON1) | 8974K71, rod 2 in., 1/2 ft | $28.13 |
| MK-21a | 6061 round bar 2-1/2 in., 50 long each (2) | **p-2467**, 3 in. now for MK-29a's sleeve, $14.43 (B0556); the blocks' 4 in. ($19.24) is `later`, with the lights (MON2) | 8974K77, rod 2-1/2 in., 1/2 ft | $46.75 |
| MK-03s | Macor rod 5/16 in. × 6 in. | - | **8489K75** (unchanged, parts.csv H4) | $68.59 |
| MK-31 | 6061 round bar 3-1/2 in., sawn 31 long | **p-2472**, 2 in., $18.86 (B0557, with MK-02f's 4 in. on FT-1V) | not read | - |

From McMaster, the 8 read would come to $394.52 (model: the sum of the column). Notes:

- **MK-10a:** McMaster sells no 3-3/4 in. 6061 tube with a 1/8 in. wall; the only 3-3/4 in. one has a 3/4 in. wall
  (9056K47; source). The 4 in. × 1/4 in. tube has the bore already. Turning 3.2 mm off each side leaves the drawn
  3.18 mm wall, as PR 473's BOM planned with Speedy's 4 in. tube (model: (101.6 − 95.25) / 2).
- **MK-15c:** the order list's 1-3/4 × 2-3/4 in. bar isn't stocked (McMaster's 1-3/4 in. thick bars come 1-3/4, 2 and
  4 in. wide; source). The BOM's square bar gives the same blank, so it is used here.
- **MK-06a:** the rod runs through MK-07's two AS568-112 rod seals. Speedy's tube is the BOM's; its seamless or welded
  make and its tolerance weren't read. Measure its OD on arrival: below 12.65 mm the seals' squeeze drops (estimate).
  If it does, use McMaster's seamless 89895K744 (±0.005 in.) or its tight-tolerance 9773T18 (1/8 hard, ±0.003 in.,
  $29.44 a foot; source).
- **MK-21a:** Speedy's 7 in. covers the two light-port blocks and MK-29a (the Ø25 set's sleeve), as the BOM counts it.
  Under the cap only MK-29a's 3 in. is bought now (decision B0556). From McMaster, 1/2 ft covers MK-29a now, or the
  blocks later; both at once, 1 ft ($68.57; source).
- **MK-19b and MK-21a are made later,** with the camera and the lights (MON1, MON2; `../lean/README.md`: "Their blocks
  (MK-19b, MK-21a) and rings (MK-19) come later"). MK-19b's bar is `later` too, and so is MK-21a's 4 in. of p-2467;
  its other 3 in., for MK-29a, is bought now (decision B0556). In the January queue both pieces wait
  (`shop/break_plan.py` `WAIT_PIECES`), so MK-15c keeps its shop time.
- The part numbers are written into `fab/parts.py` (`stock_pn`: Speedy's, then McMaster's), so the shop's drawings,
  `fab/out/hours.csv` and the order list's §6 carry them.

## 7. Where the BOM and the order list name different vendors

The full BOM (PR 473, merged Dec 17) and the order list named different vendors for the same item in these places.
Each row gets one vendor here. Under the cap the BOM's vendor wins where its price is lower, since the cap counts the
BOM:

| what | BOM (PR 473) | order list | one vendor | why |
|---|---|---|---|---|
| the shop's stock (§6's 8 rows) | Speedy Metals, cut to length | McMaster | **Speedy Metals**, McMaster the fallback | the cap counts the BOM's Speedy prices, about $130 under McMaster's for the seven bars (§6). Speedy quoted 2-3 business days to ship (F1t's line), so it makes Jan 6; McMaster delivers in a day or two (read Dec 16, "Delivers tomorrow", and Dec 17, "Delivers Friday"), so a size needed for the Dec 21 session comes from McMaster on Sterling's card |
| B7's anchor clips (3 × 3 × 3/8 in. A36 angle) | Speedy p-3961, 1 ft, $21.60 | not listed (only the Simpson anchors) | **Speedy p-3961**, on the stock's order; McMaster 9017K88 ($24.23) the fallback | the BOM's price is the cap's; S1's bench is due Dec 28 (source: McMaster's A36 angle table, 2026-12-17T04:53Z) |
| B5's wall-tie angle (2 × 2 × 1/4 in. A36) | Speedy p-3947, 1 ft, $9.57 | not listed | **Speedy p-3947**; McMaster 9017K694 ($10.18) the fallback | as B7 |
| G6 and S4, the two Macurco OX-6 (exhaust and room) | JMAC Supply, $553.50 | Kele, $747.45 | **JMAC Supply** for S4 now; Kele the fallback; G6 is `later` | the cap counts JMAC's $553.50 with free shipping ("Limited Stock", re-read Dec 18 01:57 UTC). Kele's "3 IN STOCK" at $747.45 (Dec 16) would cost $194 more than the cap counts, more than the cap's $43 of room. A single Kele order for both units stopped mattering once G6 moved to `later`. The order list's S4 line now names JMAC (`shop/out/live-reads-2026-12-18-supply.csv`) |
| B0577, the isopropyl alcohol | MSC 92513779, a carton of 12, $138.96 | not listed (a build consumable) | **McMaster 3190K809**, one pint of 99 %, $8.74 | the BOM counts one bottle for the build, and its own note says a single bottle saves about $127. Later bottles are an operating cost (3190K812, a 1 gal can, is $45.45). Uline sells only cartons of 12 ($54.00, read Dec 18) |
| sub-lines inside a row (screws from Bolt Depot, the Pi's SD card and camera cable from PiShop.us, Push-Lok hose from Parker, a barb from MSC, Swagelok's thread sealant) | as listed | rolled into the row | **both stand** | not a conflict: the BOM breaks a row into lines the order list doesn't list one by one. They need adding to the order list's rows when PR 473 merges |

Left as they are, for other runs or for Sterling: B4's and G10's 6061 angles and plate (Speedy in the BOM, "(6061 angle
stock)" with no part number in the order list), L1's seller (eBay in parts.csv, OCO's store in the order list), and
the T3 gas parts (G3b is now bought; G2b is `later` under the cap, waiting for EHS).

## 8. The receiving address

BYU's rules (source: [`../shop/byu_orders.py`](../shop/byu_orders.py), from purchasing.byu.edu and pf.byu.edu):

- carrier packages (US Mail, FedEx, UPS) go to BYU Mail Services at 701 E. University Parkway, which brings them to the
  department;
- LTL freight, and freight over 70 lb, go to the ELLB freight dock at 2350 N. Freedom Blvd;
- Mail Services is open Mon-Fri 8:15 AM - 5:15 PM, closed Dec 24-25 and Dec 31 - Jan 1.

| what | ship to | then |
|---|---|---|
| **Parcels: most orders** | **Department of Mechanical Engineering, 350 Engineering Building (350 EB), Brigham Young University, Provo, UT 84602** (source: me.byu.edu's contact page). Put "Attn:" the person who placed the order and "for CB 154, desktop LPBF" on the address line | collected at 350 EB; stock and gauges to the shop (117 EB), everything else to CB 154 |
| **Freight over 70 lb:** the laser (L1) and the bench (B1); the gas stand (G10b), a glovebox (P1) and a blast cabinet (P6) if they are bought later | **the ELLB freight dock, 2350 N. Freedom Blvd, Provo, UT** (source: pf.byu.edu, via `byu_orders.py`), with the same attention line | the dock delivers to the building (2 business days assumed: `byu_orders.py`); the laser stays crated until S1's bench is up |
| **Argon cylinders** (G2 now; G2b `later`) and the span-gas cylinder (G5b, `later`) | the gas supplier delivers to **CB 154** on the lab's existing account (cylinders). FT-1's one cylinder is a third in CB 154, beside the atomizer's two, pending EHS (Sterling, Dec 17). The span gas comes by carrier, as a parcel | straight to the cylinder restraints (§9.2) |
| **The powder** (P2: a hazmat parcel, aluminum powder UN 1309, class 4.1, or UN 1396, class 4.3; its SDS says which) | **ask EHS first** whether a hazmat parcel may come through Mail Services to 350 EB, or must go to CB 154 or a chemical receiving point (§9.1) | straight into the powder cabinet, unopened |

- The ELLB's ZIP code isn't in the repo's sources: take it from ME Orders, who ship freight there.
- The packing slips, counts, damage checks and the receiving log are the written-procedures run's
  (`procedures/01-receiving.md` on its branch, which points here for the address and the storage plan).

## 9. The storage plan

Where each kind of part waits between its box and its use. The rooms are 117 EB (the shop) and CB 154 (the build's
lab, the lab's powder room); "estimate" marks a place that hasn't been agreed with whoever runs the room.

### 9.1 Powder (P2, and any fines)

- **Where:** in CB 154, in the atomizer's powder storage, away from water, heat and the exits (source: budget-35k's S21
  decision: S21's own steel cabinet, Uline H-2569M, is bought only if EHS asks for one of the machine's own). EHS names
  the place: whether the atomizer's storage has room for two 5 kg containers is unknown (source: S21's note).
- **How:**
  - in the supplier's sealed containers until the first use; then opened only in the glove bag (A01), under argon;
  - each container bonded to ground when it is opened (S17);
  - labeled with the lot id, the date received, the date opened, and its time in air;
  - reused powder goes in 1 gal steel cans, one lot to a can, with the lot's suffix (`-R1`, `-R2`; powder-spec.md §8).
    Six are bought now (McMaster 4084T66, tin-plated, tight-fitting lids, in place of S21's carton of 34). 10 kg fills
    about two (estimate: about 1.4 kg/L poured, 3.8 L a can); buy more as lots accumulate;
  - fines kept under argon in small, labeled, bonded containers until passivated (powder-spec.md §6);
  - each opening and each transfer logged in the lot record ([`powder-lot-record.md`](powder-lot-record.md)).
- **How much:** keep only what the next builds need open; keep the second 5 kg container sealed (estimate).
- **Ask EHS** (with the day-0 questions):
  1. Where may 22 lb of aluminum powder be stored, given NFPA 660 22.10.1.1's 5 lb notice and written plan?
  2. Does the lab's existing aluminum approval and emergency plan already cover it?
  3. May a hazmat parcel come through Mail Services to 350 EB?
- **Order it once EHS answers.** It is in stock, so it waits on nothing else (§1).

### 9.2 Gas cylinders (G2, G2b, the bump-test S23, the span gas G5b)

- **Where:** CB 154, upright on S22's wall bracket. The gas stand G10b is `later` under the cap (S22's bracket and two
  wall rails stand in for it), and Justrite quotes 60 business days for it anyway (source: the order list). FT-1's one
  cylinder is a third in the room, beside the atomizer's two, pending EHS (Sterling, Dec 17).
- **How** (source: the fast-track README §3.7a, from BYU's lab safety program):
  - each cylinder strapped to the wall twice, at about 1/3 and 2/3 of its height;
  - caps on whenever a regulator is off;
  - moved only on a cylinder cart.
- **Full and empty** stand apart, each tagged FULL, IN USE or EMPTY (estimate). Empties go back to the supplier on its
  next delivery.
- **Small cylinders** (S23's 17 % O₂ bump-test gas, G5b's 105 L span gas) stand in a cylinder stand or a bracket,
  near their instruments, not loose on a shelf (estimate).
- **The room's O₂ monitor** (S4) is where the argon is, at the height EHS sets (an open EHS question, video beat
  5.0067).

### 9.3 Optics (the scan head L3, the lens L4, the window L8b and its cover slides, filters, the laser's collimator)

- **Where:** CB 154, in a closed cabinet or a sealed tub with desiccant, on a shelf away from the powder and the glovebox
  (estimate). Powder dust on a lens or a window is the thing to avoid.
- **How** (estimate, with the written-procedures run's handling in `procedures/01-receiving.md`):
  - each in its original box until it is fitted, lens caps on;
  - handled with nitrile gloves, by the edges;
  - the scan head with its aperture covered, its mirrors never touched;
  - the laser's fiber in its coil, its end cap on, never bent tighter than the label allows (source: the receiving
    checks, video beat 1.0104).
- **The cover slides are consumables.** Keep the spares sealed, and log each slide's builds (the commissioning run sets
  the transmission loss that retires one).

### 9.4 The rest

| what | where | how |
|---|---|---|
| metal stock, Macor and the gauges | 117 EB (the shop) | on the shop's stock rack, tagged with the piece ids (the stock table, §6); the gauges with the shop's tools |
| the 80/20 lengths and the bench | CB 154 | the 80/20 flat on the bench or the floor along a wall, ends to tap marked (estimate) |
| electronics (C2, C3, the scan card L5b, the PC C1) | CB 154 | in their antistatic bags until wired, on the cabinet's shelf (estimate) |
| used one-offs (L1, L3, L4, L5b, G5) | CB 154 | tested inside their 30-day return windows (source: the order list), boxes kept until then |
| fasteners | CB 154 | in their bags, labeled by size, until used (source: video beat 1.0101) |
| the blast media, the oven, the balance, the sieve | CB 154 (the oven, the balance, the sieve), wherever P6 stands (the media) | the balance and the sieve in the glove bag or beside it; the oven on its own 20 A circuit if the lab's outlets are busy (estimate: 700 W, MTI) |

## Sources

| read (UTC) | what | where |
|---|---|---|
| 2026-12-18T01:49Z | McMaster paint cans: 4084T66, 1 gal., 6-1/2 x 7-1/2 in., tin-plated steel, tight-fitting lid, with handle, pack of 2, $17.42 (through the lab Pi) | [mcmaster.com](https://www.mcmaster.com/products/paint-cans/) |
| 2026-12-18T01:50Z | McMaster isopropyl alcohol: 3190K809, 99 %, 1 pt., $8.74; 3190K812, 1 gal., $45.45 (through the lab Pi) | [mcmaster.com](https://www.mcmaster.com/products/isopropyl-alcohol/) |
| 2026-12-18T01:48Z | Zoro (Qorpak MET-03099 six-pack of 1 gal cans; 3M 5413 tape): "Access is temporarily restricted" through the lab Pi too; not retried | (stopped) |
| 2026-12-18 | Uline S-16419, 99 % isopropyl alcohol, 16 oz, carton of 12, $54; S-7342 and S-12980 cans sold only by the carton of 34 ($156, $160) | [uline.com](https://www.uline.com/Product/Detail/S-16419/First-Aid/99-Isopropyl-Alcohol-16-oz-Bottle) |
| 2026-12-18 | Ellsworth: 3M 5413 Kapton tape, 1 in. x 36 yd, $117.15 at 1-2 rolls, in stock | [ellsworth.com](https://ellsworth.com/products/by-manufacturer/3m/tapes/single-coated/polyimide/3m-5413-polyimide-film-tape-amber-1-in-x-36-yd-roll) |
| 2026-12-18T01:57Z | JMAC Supply: Macurco OX-6, "Now: $553.50", "+ Free Shipping", "Limited Stock" | [jmac.com](https://jmac.com/Macurco_OX_6_p/macurco-ox-6.htm) |
| 2026-12-17T04:10Z | Additive Plus: Carpenter PowderRange AlSi10Mg 20-63 µm, 10 kg, $830, in stock, ships by Dec 18; spec and limits; CNPC $410, A-Powder $380 | [additiveplus.com](https://additiveplus.com/product/aluminum-alloy-powder-alsi10mg-lpbf-compatible-10-kg-22-lbs/) |
| 2026-12-17T04:10Z | Additive Plus shipping policy: USPS, UPS and FedEx from Gardena, CA; same-day shipping before noon Pacific | [additiveplus.com](https://additiveplus.com/shipping-policy/) |
| 2026-12-17T04:47Z | MTI DZF-6020 (DZF6020V110): $1,798.00, "Low stock: 1 left", specs | [mtixtl.com](https://mtixtl.com/products/dzf6020ft4) |
| 2026-12-17T04:26Z | Across International AT09: Cloudflare check, not read | (stopped) |
| 2026-12-17T04:25Z | Transcat: Ohaus STX223, specs, no price shown | [transcat.com](https://transcat.com/ohaus-scale-scout-stx-touch-screen-balance-220g) |
| 2026-12-17 | search results: STX223 at Zoro $889.99, Transcat $1,104.00, Ward's $1,242.00, Fisher $1,337.00 | (not opened) |
| 2026-12-17T04:25Z | Gilson V8SF #230 $109.80, pan $50.10, cover $26.80 | [globalgilson.com](https://www.globalgilson.com/8-inch-sieve-all-stainless-full-height-number-230) |
| 2026-12-17T04:25Z | McMaster 3464K11 $1,228.45 and 3283K4 $1,875.00, specs | [3464K11](https://www.mcmaster.com/3464K11/), [3283K4](https://www.mcmaster.com/3283K4/) |
| 2026-12-17T04:47-04:48Z | McMaster 8975K571 $82.33 and 89155K194 $131.09, "Delivers Friday"; 6061 round tube 4 in. OD (9056K51); 304 seamless tube 1/2 in. (89895K744, 9773T18) | [8975K571](https://www.mcmaster.com/8975K571/), [round tubes](https://www.mcmaster.com/products/round-tubes/material~6061-aluminum/od~4/), [304 tube](https://www.mcmaster.com/products/round-tubes/material~304-stainless-steel/od~1-2/wall-thickness~0-035/) |
| 2026-12-17T04:04-04:46Z | McMaster 6061 plate and bar at 1-3/4 and 3-1/2 in. (89155K974, 9008K51, 8975K571), rods at 2 and 2-1/2 in. (8974K71, 8974K77), 3-3/4 in. tube (9056K47) | [plates 1-3/4](https://www.mcmaster.com/products/aluminum-plates/thickness~1-3-4/), [rods 2 in.](https://www.mcmaster.com/products/rods/material~6061-aluminum/diameter~2/), [rods 2-1/2 in.](https://www.mcmaster.com/products/rods/material~6061-aluminum/diameter~2-1-2/) |
| 2026-12-17T04:53Z | McMaster A36 angles (9017K88, 9017K694) | [angles](https://www.mcmaster.com/products/angles/material~low-carbon-steel/) |
| 2026-12-17 | BYU Mechanical Engineering: 350 Engineering Building, Provo, UT 84602 | [me.byu.edu](https://www.me.byu.edu/contact-us) |
| (repo) | BYU's receiving rules, the order list's reads, the lean costing, the powder spec | [`../shop/byu_orders.py`](../shop/byu_orders.py), [`../shop/order-now.md`](../shop/order-now.md), [`../lean/README.md`](../lean/README.md), [`../../powder-spec.md`](../../powder-spec.md) |
