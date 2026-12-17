# What each trial result changes in CuDED-1

Each row below names a measured result and the specimens that give it ([`matrix.csv`](matrix.csv) test IDs). It
also names the CuDED-1 choice it settles (decision numbers from [`../decisions.md`](../decisions.md)) and the rule
that turns the number into the choice. The cutoffs come from the PR 471 melt-pool model through `plan.py`
([`out/decision_thresholds.csv`](out/decision_thresholds.csv)), or are labeled estimates, so they can be argued
with before the data arrive.

## 1. Laser power: 1 kW or 1.5 kW (decisions 2 and 3)

**The rule.** CuDED-1 should run at 1.3 × the fusion threshold (estimate, the same margin as the walls). A 1 kW
laser puts about 900 W on the work and 1.5 kW about 1,350 W, after about 10 % optics loss (estimate). The X2 is
close to CuDED-1 in spot size, so the model turns this into one number to read off the X2's track plates (model,
[`out/plan_summary.md`](out/plan_summary.md) section 10):

| Case (NAB or CuNi, 5–10 mm/s) | 1 kW suffices if the X2's measured threshold is at or below | 1.5 kW suffices if the X2's threshold is at or below | Effective absorptance needed for 1 kW | Published-IR band |
|---|---|---|---|---|
| Pads on a cold plate | about 830 W (X2-NAB-T, X2-CuNi-T) | about 1,250 W (beyond the X2's reach; use the MX, below) | NAB 0.39–0.42, CuNi 0.39–0.42 | NAB 0.24–0.41, CuNi 0.26–0.46 |
| Pads on a 400 °C plate | about 830 W on a 400 °C plate (the 400 °C option tracks) | about 1,250 W | NAB 0.28–0.30, CuNi 0.29–0.31 | as above |
| One-bead walls, cold | about 790–800 W (X2-NAB-TW, X2-CuNi-TW) | about 1,180–1,200 W | 0.13–0.19 | as above |

- **What the model expects.** If the published band holds, the cold-plate cases need absorptance at or above its
  top, so they will probably miss at 1 kW. The 400 °C cases sit in its lower half, and the walls lie well below it.
  So the likely outcome is **1 kW with a 400 °C heater for pads, and 1 kW for walls**. That is decision 4's
  "No" branch, now with a measurement behind it.
- **The MX reads the same rule at its own scale.**
  - Its cold-plate threshold at or below about 324–342 W → 1 kW suffices.
  - At or below about 486–514 W → 1.5 kW suffices (MX-NAB-T, MX-CuNi-T).
  - The MX reaches 500 W, so it can decide the 1.5 kW case that the X2 can't.
- **If the X2 shows no fusion at 1 kW on a cold plate and there is no heater,** read the X2's walls and the MX's
  plates. Then apply the model's 400 °C ratio (0.72–0.74, section 2) and flag it as a model step.
- **What it changes.**
  - 1 kW → decision 2 (b'), the 208 V 40 A circuit, and the 1 kW laser in the BOM.
  - 1.5 kW → decision 3's 1.5 kW module, and decision 2 (c') or (c'').

## 2. Preheat: does CuDED-1 keep the 400 °C plate heater?

- **Measured:** the ratio of the 400 °C threshold to the 25 °C threshold on the same machine and speed (the 400 °C
  option tracks against X2-*-T and MX-*-T). The model says 0.72–0.74 (section 2).
- **Rule:**
  - If row 1 lands on "1 kW with the heater", the heater is required.
  - If the measured ratio is above about 0.85 (estimate), the heater buys much less than modeled: choose 1.5 kW
    rather than lean on preheat.
  - If 1 kW works cold, the heater becomes optional.
- **What it changes:** the heater line of CuDED-1's BOM and its power share on the circuit (decision 2).

## 3. The model's absorptance, and whether it transfers between spot sizes

- **Measured:** the delivered power at which tracks first fuse on the X2 (1.2 mm spot) and on the MX (0.4 mm spot).
  Each gives `η_eff = A_base × P_fusion,base / P*`.
- **Rule** (agreement tolerance an estimate):
  - If the two `η_eff` values agree within about 15 %, the model's spot scaling holds. Put the measured `η_eff`
    into [`../sim/meltpool/materials.py`](../sim/meltpool/materials.py) and re-run the process windows for
    CuDED-1's 1 mm spot.
  - If they disagree, base CuDED-1 on the X2 alone, whose 0.83 transfer factor is the smaller extrapolation.
- **What it changes:** every power number in the copper DED study (the README's answer and decision 4).

## 4. Head tilt against back reflection

- **Measured:** track width, depth and continuity at 3° and 6° tilt against 0° at the same power and feed
  (X2-*-TT, MX-*-TT, and the 6° cubes on the X2).
- **Rule** (estimate):
  - If 6° keeps width and depth within 10 % of flat, tilt CuDED-1's head 6°. That is the free back-reflection guard
    listed in [`../safety/README.md`](../safety/README.md).
  - If only 3° does, tilt 3°.
  - If neither does, rely on the isolator and the return photodiode.
- **What it changes:** the head mount in CuDED-1's CAD, and the laser-hazard controls.

## 5. Catchment: how much powder each wall takes (decision 5, the 0.5 kg lots)

- **Measured:** the mass deposited (plates weighed before and after) over the mass fed (the feeders' logs, or the
  hopper weighed before and after) for each wall and cube on both machines.
- **Rule:** replace the 30 / 50 / 70 % cases in [`../lab-fit/feedstock_use.csv`](../lab-fit/feedstock_use.csv)
  with the measured value.
  - A 60 × 10 × 30 mm NAB wall takes 458 g fed at 30 % catchment and 196 g at 70 % (model, `feedstock_use.py`
    arithmetic).
  - So a catchment below about 40 % means a 0.5 kg lot makes one wall, not two (estimate).
- **What it changes:** the atomizer lot size and charge per composition; and how much CuDED-1's nozzle design
  matters (a coaxial nozzle focused at the spot, rather than the X2's).

## 6. Feeder heel and run-down (decision 5: bought or built feeders)

- **Measured:** on the X2 (X2-FR), run CuNi at 3 g/min until the feed starves. Log the feed rate against the
  hopper's fill, and weigh the heel left.
- **Rule** (estimate):
  - If the heel is above about 100 g, a bought disc feeder loses a fifth of each 0.5 kg lot. The same applies if
    the feed rate drifts more than 10 % as the hopper empties.
  - In either case, build the lab's small-heel weighing feeder (about $450 of parts,
    [`../design/architecture.md`](../design/architecture.md)), at least for atomizer lots.
- **What it changes:** decision 5's "buy two, build one" split.

## 7. Two-feeder blending (decision 5: how many feeders)

- **Measured:** on the X2 (X2-G1), the composition of each of the nine steps (EDS line scan or XRF on the polished
  side) against the feeder ratio that was set. Also measured:
  - the height over which each step change settles;
  - hardness and %IACS against Ni content.
- **Rule** (tolerances estimates):
  - If each step lands within about ±1.5 wt% Ni of its set point and settles within two layers (0.8 mm), blending in
    the head works. Then the alloy-discovery plan's feeder counts stand: 3 feeders reach 3–5 % of the box, the best
    4 reach 40 %, 5 reach 100 % ([`../lab-fit/alloy-discovery.md`](../lab-fit/alloy-discovery.md)).
  - If the composition lags or the powders separate in the line, use pre-blended lots or add a mixer before the
    nozzle. In that case more feeders buy less.
  - The property-against-Ni map also checks the Cu-Ni blend model in `plan.py` (Nordheim term, estimate).
- **What it changes:** the feeder count, and the splitter and channel count in CuDED-1's CAD (it stops at four
  channels today).

## 8. Chamber or local shielding (decision 6)

- **Measured:**
  - the X2 CuNi wall in the purged chamber against the same wall under local shielding only (X2-CuNi-W against
    X2-CuNi-WL, if Mines allows it): density, oxygen, %IACS, sections;
  - for pure Cu, TIG wall W1 in the argon tent against W2 under local shielding only (TIG-Cu-W1 against TIG-Cu-W2).
- **Rule** (estimate):
  - If the CuNi wall under local shielding is within 0.5 points of the chamber wall's density and picks up less than
    twice its oxygen, CuNi does not need the chamber's low oxygen. CuDED-1 still keeps a flow purge for NAB, whose
    aluminum oxidizes, unless the MX's local-shielding-only NAB walls say otherwise (question U4).
  - If W2 is porous where W1 is dense, as Williams et al. 2019 found, pure Cu needs the tent or a glovebox.
- **What it changes:** the enclosure choice (decision 6) and the argon budget.

## 9. The arc baseline (decision 9)

- **Measured:** density, hardness and %IACS of the ERCuNiAl CMT walls at 150 and 300 °C interpass (CMT-NAB-W),
  against the laser NAB walls.
- **Rule:**
  - If the laser NAB walls reach at least 99 % density (estimate cutoff), the laser route is confirmed, and the arc
    walls become the reference "wire NAB".
  - If the laser walls fail (porosity, cracks) but the CMT walls are dense, revisit decision 9: the arc becomes the
    fallback for NAB walls.
  - A hardness drop at 300 °C interpass caps CuDED-1's interlayer temperature. Wang et al. 2021 saw grains coarsen
    and strength fall as interpass temperature rose
    ([doi:10.3389/fmats.2021.739542](https://doi.org/10.3389/fmats.2021.739542)).
- **What it changes:** decision 9, and the interlayer dwell rule in CuDED-1's build software.

## 10. Pure copper by TIG (decision 4)

- **Measured:**
  - %IACS at four heights of W1, as Williams measured: 102 % at 45 mm above the steel base
    ([RAPDASA 2019](https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf));
  - the same over the full height of W3, built on a 300 °C Cu plate;
  - oxygen by inert-gas fusion.
- **Rule** (cutoffs estimates):
  - If W1 reaches at least 100 % IACS at 45 mm, the TIG cold-wire route is the lab's pure-Cu path ($6,000–15,000,
    estimate, [`../routes/README.md`](../routes/README.md)). Decision 4 then stays "no pure Cu on the first DED".
  - If W1 is below 95 %, the tent is not enough, which points to a glovebox (decision 6).
  - If W3 holds 100 % over its full height, build pure Cu on Cu plates and skip the 45 mm sacrificial height.
- **What it changes:** decision 4 and the TIG route's enclosure.

## 11. The lab's own powder

- **Measured:** density, sections and oxygen of the lab-made NAB walls and cubes (X2-NAB-*, MX-NAB-*), and the
  powder's oxygen before and after the trip.
- **Rule:**
  - If the lab NAB walls reach at least 99 % density (estimate) with no oxide films in the sections, the atomizer's
    powder is CuDED-1's NAB feedstock.
  - If not, buy gas-atomized NAB: Heeger lists a CuAl10Fe5Ni5 cut at 53–150 µm (search snippet,
    [Heeger](https://heegermaterials.com/spherical-powder/1775-cual10fe5ni5-spherical-copper-alloy-powder.html)).
- **What it changes:** the atomizer's role in the DED plan, and the powder line of the BOM.
