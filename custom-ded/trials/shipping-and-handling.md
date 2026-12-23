# Shipping and handling for the trial's Ni-bearing powders

This file covers moving the trial's powders and wire to Mines and Utah and back, and handling them at the hosts.
[`../safety/README.md`](../safety/README.md) covers handling at BYU: exhaust, glovebox, respirators, combustible
dust. It is a plan for BYU EHS to check, not a classification. EHS signs any hazmat shipment (decision 11 in
[`../decisions.md`](../decisions.md); questions E1–E6 in
[`outreach/shipping-and-mta-questions.md`](outreach/shipping-and-mta-questions.md)).

## What moves

| Item | Ni content | Mass per trip (plan) | Route |
|---|---|---|---|
| NAB C63000, lab-made, 45–150 µm | 4.0–5.5 wt% ([CDA C63000](https://alloys.copper.org/alloy/C63000)) | Utah: one 0.5 kg lot. Mines: 0.7–2 kg (small charge or full fill) | hand-carried to Utah (45 miles, ONR YIP Facilities); shipped by ground or driven to Mines |
| CuNi 90/10 (C70600) or 70/30 (C71500), bought | 9–11 or 29–33 wt% | Utah: 0.5 kg. Mines: 2 kg | shipped from the maker to BYU, then as above. A maker could ship straight to Mines if Mines agrees (question M7) |
| Cu powder, bought | none | Mines: 2 kg | as above |
| C71500 powder for the gradient, bought | 29–33 wt% | Mines: 2 kg | as above |
| ERCuNiAl wire, 1.2 mm | 4.0–5.5 wt% (AWS A5.7) | one spool | solid wire, no transport rules (estimate) |
| 99.99 % Cu wire, 1.0 mm | none | 2 kg | solid wire |

Each row's mass comes from [`lots.csv`](lots.csv) and [`feedstock_totals.csv`](feedstock_totals.csv).

## Hazard classification (what the SDSs say)

- **Cu-30Ni powder (C71500).** ATI's SDS for its PM021 Cu-Ni powder classes it as Acute Tox 4 (oral), Skin
  Sensitizer 1, Carcinogen 2, STOT RE 1 (respiratory tract, repeated inhalation) and acute and chronic aquatic
  toxicity ([ATI PM021 SDS](https://www.atimaterials.com/Products/Documents/sds/NorthAmerica/NA-EN/PM/PM021%20Copper%20Nickel%20Alloy%20Powder%20NA-EN%20Rev1.pdf)).
- **CuNi 90/10.** Expect the same health classes, since Ni is above 1 %. One maker's SDS for solid C70600 goes
  further, to Carcinogen 1A ([Poongsan SDS](https://www.poongsan.co.kr/include/images/cs/SDS-PS-19_eng.pdf)), so
  use whichever SDS the powder's maker supplies.
- **NAB.** The lab makes it, so no maker's SDS exists. BYU has to write one or adopt a similar alloy's (question E4).
  - An Al-bronze powder SDS from Stanford Advanced Materials classes its powder as a flammable solid and ships it as
    UN3089, Division 4.1 ([SAM SDS](https://samaterials.com/tds/1697117536-spherical-aluminum-bronze-powder-sds.pdf)).
  - That is a conservative choice by one supplier, not a test result.
  - With 4–5.5 % Ni, NAB powder also carries the Ni health classes (estimate, by analogy with the ATI sheet).
- **Exposure limits for Ni** (from [`../safety/README.md`](../safety/README.md)):
  - OSHA PEL 1 mg/m³ ([OSHA](https://www.osha.gov/chemicaldata/509));
  - NIOSH REL 0.015 mg/m³, a potential carcinogen ([NIOSH](https://www.cdc.gov/niosh/npg/npgd0445.html));
  - ACGIH TLV 1.5 mg/m³ elemental and 0.2 mg/m³ insoluble compounds, both inhalable.
- **Exposure limits for Cu dust:** OSHA and ACGIH both 1 mg/m³ (ATI SDS above).

## Transport rules (49 CFR), as read for these amounts

1. **Division 4.1 (flammable solid) only if the powder burns fast enough.** A metal powder is Division 4.1 if it can
   be ignited and react over the whole length of a test sample in 10 minutes or less
   ([49 CFR 173.124(a)](https://www.law.cornell.edu/cfr/text/49/173.124)).
   - No burn test exists for these powders.
   - Coarse 45–150 µm Cu-alloy powder is unlikely to pass it (estimate).
   - Unless the maker's SDS or EHS says Division 4.1, the powders are not flammable solids for transport.
2. **Class 9 only above the Ni reportable quantity.** ATI's SDS says the Cu-Ni powder is DOT-regulated only in bulk,
   by vessel, or when the particles under 100 µm in one package reach nickel's reportable quantity of 100 lb. Only
   then is it UN3077, Class 9.
   - The trial's packages are under 3 kg each.
3. **So, as read here, a ground shipment of these lots is not hazmat** unless the maker's SDS assigns Division 4.1.
   EHS confirms (question E2).
4. **If any powder is classed Division 4.1, Packing Group III,** BYU staff can still drive it as a material of
   trade ([49 CFR 173.6](https://www.law.cornell.edu/cfr/text/49/173.6)). The limits:
   - at most 30 kg per package and 200 kg on the vehicle;
   - packaging that is sift-proof, securely closed and held in place;
   - each package marked with its common name;
   - the driver told what is on board.

   This covers the drive to Utah, or a drive to Mines. A commercial shipment of Division 4.1 goes through EHS's
   trained shipper.

## Packing (each powder lot)

1. **Inner jar.** Sieve and jar each lot in the glovebox: one alloy and one size cut per jar, at most 1 kg per jar
   (estimate). Backfill with argon, close, and tape the lid.
2. **Bag.** Seal the jar in a heavy bag with a desiccant pack outside the jar.
3. **Outer box.** Pack it in a rigid box with cushioning, so the jar cannot move.
4. **Label each jar.** Give the alloy, the lot (for example `k7m2q9`), the size cut, the net mass, the date, and the
   GHS pictograms from its SDS: health hazard and exclamation mark for the Ni alloys, and environment where the SDS
   lists it.
5. **Mark the box** with the common name (for example "copper-nickel alloy powder").
6. **Paperwork in the box:** a contents list and a copy of each SDS. E-mail the SDSs to the host before the trip
   (questions M7 and U8).
7. **Weigh and record.** Weigh each jar before it leaves BYU and again when it comes back, and record both in
   `results/powder_log.csv` (template in this folder). That gives the catchment and the losses.

## At the hosts

The host's own rules come first: Mines' and Utah's EHS, and their machine SOPs. The lab brings:

- nitrile gloves and disposable sleeves;
- P100 half masks for anyone covered by BYU's respiratory program (fit-tested), for loading and cleaning;
- sealable bags and jars for overspray;
- a printed SDS for each powder;
- the 3° and 6° wedge plates and the substrate plates, machined at BYU (same-alloy plates for the tracks).

What the lab asks of the hosts:

- **Load the hoppers in a glovebox or under local exhaust.** Clean with a HEPA vacuum rated for combustible dust,
  never compressed air (see [`../safety/README.md`](../safety/README.md)).
- **Cross-contamination at Utah.** The MX-Lab sits in a titanium research center (the
  [Utah DED page](https://3dprinting.metallurgy.utah.edu/direct_energy_deposition/index.php) describes titanium work).
  Ask how they clean the feeders, hoses and nozzle between copper and titanium powders, and who does it
  (question U8).
- **Cross-contamination at Mines.** The X2's four feeders may hold other users' powders. Ask which feeders the trial
  can use, and whether hoses are swapped or purged (question M3).

## Overspray, leftovers and waste

- **Overspray:** collect it per alloy and per day in labeled jars, and keep it apart from the host's powders.
  - Bring it back to BYU, sieve it, and check its oxygen before any reuse.
  - [`../lab-fit/feedstock.md`](../lab-fit/feedstock.md) treats sieved overspray as reusable after an oxygen and
    shape check.
- **Gradient overspray is a blend,** so keep it as a mixed lot or discard it.
- **Unused hopper powder** comes home in its own jar if the host allows (questions M3 and U3), and its oxygen is
  checked before reuse.
- **All specimens and plates come back to BYU,** where they are cut. Ask the host to keep nothing unless agreed
  (question M9).
- **Waste:** anything left at the host (filters, wipes, swept powder) goes into the host's hazardous-waste stream.
  Ask who pays (questions M7 and U8).

## Before each trip (checklist)

1. EHS has extended the approval to Ni-bearing powders, or approved this trial (E1).
2. There is an SDS for every powder, including the lab's NAB (E4).
3. Powders are characterized before packing: size, flow, O and N (see the measurement table in
   [`README.md`](README.md)).
4. The jars are packed, labeled and weighed, and the box is marked.
5. The host has the SDSs and has confirmed the date, the feeders, and the plan for overspray.
6. The driver knows what is on board (49 CFR 173.6(c), if any powder is classed hazmat).
