# The all-catalog cup: the current plan (#646, PR 647)

The atomizer's new collection cup, built from catalog parts joined by standard tri-clamps. A person can take it off
and refit it by hand from the day the parts arrive, and the UR10e can do the same later. It takes the twist-collar
cup's place (Sterling, PR 647, 2026-12-28): the twist collar cost too much for what it did. Its files stay in
[`../`](../README.md), marked as not the current plan.

**What changed with this plan:** no more full charges of hot shot. If a run starts throwing shot like Nov 13, it is
stopped, so the cup is sized for normal powder plus the little shot that lands before a stop. It still holds a full
crucible.

![the all-catalog cup on the measured cone, in section](out/img/fit_section.png)

## Recommendation

**Buy the catalog cup: $439 of parts, no welds, one chamfer** ([`BOM.md`](BOM.md), must-have group).

- **Top to bottom:**
  - the Ideal Vacuum P109688 adapter (KF-50 to 3 in tri-clamp), which stays on the cone;
  - a PTFE gasket and a Dixon 13MHLA300 toggle clamp, where the pot comes off;
  - a 3 × 4 in tri-clamp spool;
  - a PTFE gasket and a wing-nut clamp;
  - a 3 in end cap.

  The pot is the spool and the cap. A second cap, gasket and toggle close the full pot as soon as it's off.
- **It fits:** 23 mm under the cap and 18 mm under the lower clamp, at the cone's measured 246 mm.
- **It holds 410 cm³ bare,** a full crucible as loose powder (Al 359 cm³, bronze 405 cm³).
- **Two ways to run it:**
  - **Bare, for a full crucible of a proven alloy.** The lower gasket takes about 50 g of shot within PTFE's
    continuous rating, and about 100 g within its short-term rating.
  - **A 12 mm puck and a liner, for new alloys and first runs.** The pot then holds 296 cm³, about 80 % of a
    crucible, and 200 g of shot keeps the lower gasket's seal line at 209 °C. These inserts are $81 in the optional
    group.
- **The robot later adds $925,** plus the arm's pedestal, which isn't priced. That buys the support, the clamp
  bracket, the sensors, the alarm and the interlock. From the base already chosen, the UR10e can work the toggle
  clamp with one change: a bracket that holds the clamp's fixed half. Every frame solves.
- **Before ordering, a person checks four things** on the [measuring sheet](../measuring_sheet.pdf): where the
  cooling hoses hang (item 1), the cone's face height (2), the clear room at the floor (3), and the bore of the
  machine's centering ring (4).

## What it is

| Part | What | Height in the stack (mm) |
|---|---|---:|
| KF-50 joint | The machine's cone, centering ring, over-pressure ring and KF clamp, all unchanged except the new over-pressure ring | 4.0 |
| Adapter | Ideal Vacuum P109688: a 2 in × 0.065 tube at the KF end, a cone out to 3 in, a 3 in ferrule. Its KF bore gets a 45° chamfer out to 50 mm | 107.88 |
| Upper joint | PTFE gasket (McMaster 43315K57) in a Dixon 13MHLA300 toggle clamp (150 psi at 70 °F) | 1.6 |
| Spool | 3 in × 0.065 304 tube, flanged both ends, 4.00 in (Zoro G8482857) | 101.6 |
| Lower joint | PTFE gasket in a Dixon 13MHHM300 wing-nut clamp (350 psi at 70 °F) | 1.6 |
| End cap | Dixon 16AMP-G300 (same as McMaster 4322K224) | 6.35 |
| **Cone's face to the cap's bottom** | | **223.0** |

The sizes and their sources are in [`params_k.py`](params_k.py): the vendor's dimensioned drawing for the adapter,
the listings for the rest. The CAD is [`cad_k.py`](cad_k.py) (`out/catalog_cup.step`) and the drawings are
[`drawings/catalog_cup_drawings.pdf`](drawings/catalog_cup_drawings.pdf).

## 1. Does it fit? Yes, with 23 mm under the cap

**The adapter's length is published, as a drawing.** The second product image on Ideal Vacuum's P109688 page is a
dimensioned drawing (KF-04-433). It gives 4.25 in (107.88 mm) from the KF face to the tri-clamp face. I read the
public page through a lab Pi, because Ideal Vacuum turns away the runner, and didn't log in or open the CAD files.

- **The stack is 223.0 mm,** so under the cone's measured 246 mm (Audrey, Dec 29: the KF face to the concrete) it
  leaves:
  - **23.0 mm** under the cap;
  - **18.1 mm** under the lower clamp's band, which hangs about 5 mm below the cap and is the lowest point.

  [`out/fit.md`](out/fit.md) and the drawings still work at Gage's earlier 240 mm (17.0 and 12.1), the design's
  safe value. [`out/refined_check.md`](out/refined_check.md) re-runs the clearances at 246 on byu-vcl's refined
  model of the atomizer (`refined_check.py`).
- **The longest adapter that still fits is about 118 mm** at 246 (112 at 240), keeping 8 mm under the lower clamp
  (a 3 mm drop plus 5 mm for the floor). The fallback in `BOM.md` was for a face under about 236 mm; it measured
  246.
- **Taking the pot off:** open the upper clamp and drop the pot until the gasket's bead is out of the adapter's
  groove, then slide it out.
  - The bead stands 1.5 mm proud on PTFE.
  - By hand, the pot drops 18 mm to the floor.
  - With the robot, it drops 3 mm onto the support's plate and slides out to the left.
  - CAD sweep of the robot's way out (clamp off, the drop, a 160 mm slide, a 100 mm lift): 21 states, no overlaps
    ([`out/fit.md`](out/fit.md)).
- **Both clamps clear the machine:**
  - The machine's KF clamp is unchanged, and the adapter clears the cone's side port by 16 mm.
  - The upper clamp's band spans 101–125 mm below the cone's face. On byu-vcl's refined model it is 24 mm from the
    couplings and the adapter 28 mm ([`out/refined_check.md`](out/refined_check.md)).
  - The hoses: the closer one hangs in the plane through the axis (Audrey, Dec 30), 13 mm from the upper clamp's
    hinge (its path is estimated). Nothing of the cup reaches into the stay-out zone right of the couplings' 66 mm
    edge: 6 mm to spare at the clamps' hinges, which are modeled, not measured. Turn the toggle's lever and the
    lower clamp's wing nut away from the hoses (left, as drawn).
- **The KF joint has a step to remove.** The adapter's 2 in tube has a 47.5 mm bore, against the cone's measured
  48.88 mm. That leaves a 0.7 mm ledge facing up, right under the cone's bore, where shot could sit.
  - Fix: chamfer the adapter's KF bore at 45° out to 50 mm. That's minutes on a lathe, or a hand countersink.
  - Use a standard centering ring too (bore 49.4–50 mm): the photo hints that the machine's ring has a reduced
    bore (sheet item 4).
  - Below that the bore only widens: the 72.9 mm at the adapter's foot matches the spool and the PTFE gasket.
- **Volume, up to 5 mm under the spool's rim:** 410 cm³ bare, 358 cm³ on a 12 mm puck, 296 cm³ on the puck in a
  liner, and 251 cm³ on B′'s 25 mm puck in a liner.
- **The crucible, from the lab's records:** 225 cm³ by AMAZEMET's quote (Indutherm rates the same furnace's
  standard crucible at 245 cm³), never measured. That's about 499 g of Al to the rim with the sealing rod in
  (`desktop-lpbf/200w-induction/README.md` on `claude/200w-atomizer-20261215`). The 530 g in the request is a little
  high, which is on the safe side for sizing. As loose powder (55 % dense), a full crucible is 359 cm³ of Al
  (533 g) or 405 cm³ of bronze (1.69 kg).

## 2. Does it hold up? Yes for powder; for shot, it depends on the insert

The folder's own FEA (`../../analysis/thermal.py`: CalculiX, axisymmetric, with radiation) ran on this cup, 18 cases:
[`thermal_k.py`](thermal_k.py), with the table in [`out/thermal/summary.md`](out/thermal/summary.md).

**A full crucible of warm powder (400 °C) in the bare pot is fine.** The lower PTFE gasket's seal line reaches
171 °C for Al (533 g) and 184 °C for bronze (1.69 kg). The upper gasket reaches 125–139 °C and the KF O-ring 33–35 °C.

**Shot (C63000 at 1050 °C): the lower gasket is the one to watch.** In the bare pot the shot lies against the
gasket's inner edge, and the cap carries heat out under it. What decides the seal is the gasket's seal line (its
mid-face), against PTFE's limits of 260 °C continuous and 300 °C short-term:

| What's in the pot | Holds | 25 g of shot | 50 g | 100 g | 200 g |
|---|---:|---:|---:|---:|---:|
| nothing (bare) | 410 cm³ | 150 °C | 190 °C | **270 °C** | **387 °C** |
| liner only | 340 cm³ | | | 256 °C | 366 °C |
| 12 mm puck | 358 cm³ | | | 233 °C | 295 °C |
| **12 mm puck + liner** | **296 cm³** | | | **140 °C** | **209 °C** |
| 25 mm puck + liner (B′'s) | 251 cm³ | | | | 158 °C |

- **A full crucible fits only in the bare pot.** Hence the two ways to run it in the recommendation.
- **Keep PTFE at the bottom.** FKM changes the temperatures very little and has lower limits: at 100 g of shot its
  seal line reaches 265 °C, over FKM's 250 °C short-term limit.
- **PTFE on the upper joint too.** With a full crucible plus 100 g of late shot on top, the upper gasket reaches
  257 °C with bronze (195 °C with Al), over FKM's limit. The lever force doesn't favor FKM either (part 4).
- **Shot's inner edge chars the gasket** a fraction of a mm deep, even at 25 g. That's why the stop rule replaces it.

### The stop rule (bare pot)

| Shot in the pot | What to do |
|---|---|
| up to 50 g | Fine. Replace the lower gasket after the run, because its inner edge chars. |
| 50–100 g | Replace the gasket, and leak-check on the next pump-down. |
| over 100 g | Treat the lower joint as failed: new gasket, and look at the cap and the spool's ferrule. |

- **The operator's time is before the shot lands, not after.** Once it lands, nothing can be done: the seal line
  peaks 60–90 s later. So the rule is about how much lands before the stop.
- **What they'd see:** the folder's visual rule still applies. If the plate isn't making powder within 20–30 s,
  close the sealing rod. 50 g in 30 s is 1.7 g/s, so a person needs the melt rate from a run log (sheet item 17) to
  turn that into grams.
- **In the shot-tolerant mode** (puck + liner) the lower gasket stays under 213 °C with 200 g of shot. The heat
  reaches it over 5 minutes instead of seconds.

### The alarm, for runs with nobody watching

- **The spool's wall can't tell shot from powder.** A thermocouple 15 mm above the lower joint reads 191 °C for
  100 g of shot, against 202–214 °C for a full crucible of 400 °C powder.
- **The cap's center can, in the bare pot.** 25 g of shot or more passes 250 °C there within 3–7 s, while powder
  peaks at 156–169 °C.
  - So: a thermocouple pressed on the cap's center, alarming at 250 °C. The support's plate lies on the floor, so
    nothing can hang under it. Instead, a 1/16 in mineral-insulated probe lies along a spring-steel leaf in a groove
    down the plate's middle, and the leaf's bent-up tip presses it on the cap. The lower clamp's band rides over the
    leaf whichever way the pot slides and presses it into the groove. The leaf is a shop part to bench-test.
  - With the puck and liner the cap stays cooler (244 °C with 200 g), so the alarm can't tell. But then the gasket
    doesn't need it.
- **So, yes:** fit the alarm before any run that nobody watches. It's in the robot group: one thermocouple ($83), a
  2-channel meter ($70) and B′'s buzzer box. The meter's second channel reads the spool's wall, and its
  relay tells the arm when the pot is still too hot to open.

### The over-pressure ring: keep it

It costs $13.25 and is rated 50 psig on KF-50. Plain KF centering rings are rated:

- Edwards: "10⁻⁷ mbar – 1 bar" absolute, "vacuum use only";
- Lesker: "atmosphere to ~10⁻⁸ Torr", and it doesn't warrant positive pressure;
- MKS: "slight overpressure" with standard parts, and its over-pressure rings for "5–100 psig";
- Leybold: up to 2.5 bar.

The +0.15 bar run (2.2 psig) is "slight overpressure", which MKS and Leybold allow but Edwards and Lesker don't.
The +0.8 bar relief (11.6 psig) is squarely in MKS's over-pressure-ring range, and the KF joint is the chamber's
seal to the room. The toggle clamp's 150 psi rating covers the same pressures on the upper joint: the separating
force there is 96 N at +0.15 bar and 513 N at +0.8 bar.

## 3. Parts list

All in [`BOM.md`](BOM.md) (generated by [`bom_k.py`](bom_k.py)). Every line says why it's there. Prices are public
list prices, read 2026-12-28 unless marked otherwise. Nothing was ordered or quoted.

| Group | Total | What |
|---|---:|---|
| **Must have** (the cup, by hand) | **$438.64** | adapter, spool, 2 end caps (bottom and lid), wing-nut clamp, 2 toggle clamps (MRO's minimum; the second closes the lid and is the bench test's clamp), 6 PTFE gaskets, over-pressure ring, standard centering ring, and the chamfer |
| **Robot only** (and runs with nobody watching) | $925.45 | vented-chamber interlock ($360), the support's UHMW plate and 6061 for its post, V stop and bracket, the closed-check sensor, the alarm and cool-check thermocouples, the meter and buzzer box, a bonding cable; fingertips and the pedestal from the shop, not priced |
| Optional | $6,612.86 | the puck and liners ($81), two FKM gaskets and the MKS clamp for the bench test, Snoop, a tool changer pair ($1,244) and a second 2F-85 ($5,240) |

- **Cheaper:** with the eBay spool ($31.31, material and wall not stated) the must-have group is $339.96. Dernord's
  new 3 × 4 in spool (DER2267) is $74.99 delivered to Provo, $55 under Zoro's, once Dernord confirms in writing
  that 4 in is face to face and the bore is at least 72.9 mm. Austin Surplus sells 3 in caps and single-pin clamps
  new without a box (five caps for $5.00, clamps at $3.22): they'd replace K3 and K4 for about $16 less. eBay had a
  lot of ten Dixon-type toggles at about $16 each. No used KF-50 to 3 in adapter turned up.
  [`used-parts.md`](used-parts.md) has the whole search: the sites that turned the Pi away (eBay on 12-29, Amazon,
  Zoro), eBay searches ready for a person, what to check before buying used, and two ideas not recommended now (a
  two-piece cone, and a surplus half nipple with a welded bottom).
- **What the lab may already have** (spare clamps, seal rings and end plates, not yet confirmed as KF-50, sheet
  item 5; [where the calipers go](../out/img/kf_spares_guide.png)):
  - A standard-bore KF-50 centering ring replaces line K8.
  - KF-50 clamps and blanks aren't needed: the adapter never comes off the cone.
  - Any of B′'s tri-clamp parts that were bought count against K3, K4 and K6.
- **What isn't on it:** no weld fixture, filler rod or hydro-test rig, because nothing is welded. The parts are
  rated for sanitary pressure service, and the leak check is the pump-down's leak-up rate.

## 4. Can the UR10e work a regular clamp? Yes: the Dixon toggle on the upper joint, with one change

![plan views of the three layouts: the lever's path, the free half swung clear, the pot's slide](out/img/clamp_ur_plan.png)

[`clamp_ur.py`](clamp_ur.py) ([report](out/clamp_ur.md)) runs from the fixed base already chosen
(`front_left_out`, a 400 mm pedestal: [`../fixed_base_r.py`](../fixed_base_r.py)). It uses the folder's UR10e
kinematics and link capsules, models the 2F-85 as a body plus two fingers, and puts the catalog cup, both clamps, the
support and its bracket into the cell. Only what changed was checked again: the lever, the clamp, the pot's slide
and lift, and the carry to the stand. Each clamp was tried on its own joint: the Dixon on the upper tri-clamp joint,
the MKS on the KF joint.

- **The Dixon 13MHLA300 on the upper joint, hinge at the back, pot out to the left (layout L2): every frame solves.**
  - The steps are: open the lever, unhook the latch, swing the free half clear, reach in, grip, slide the pot 160 mm
    on the plate, lift it, and carry it to the stand. The clean pot comes back the same way.
  - The tightest gap is 5.8 mm, a finger to the clamp's fixed half. The arm's links keep 24 mm.
  - It uses at most 81 % of its reach and 43 % of its rated joint torque.
  - The free half swings away from the couplings (71 mm) and from where the hoses may hang (55 mm).
- **Force isn't the limit.** At every lever frame the arm can push at least 171 N along the lever's travel.
  - Closing the toggle takes an estimated 38 N at its tip on PTFE and 44 N on FKM. FKM needs less clamp force but
    more squeeze, so the load comes on earlier in the stroke.
  - The fingers hold the lever's tip from both sides, so the grip doesn't limit the push.
  - Sliding the pot on UHMW takes about 7 N.
- **The one change: a bracket for the clamp's fixed half.** A tri-clamp opened on a vertical joint falls off, and
  one arm can't hold both the clamp and the pot.
  - The bracket is an upright of 1 × 1/4 in flat bar on the support's plate, at the back right, with a tab screwed
    to the clamp's fixed half through slotted holes, so the band still centers itself as it closes. The free half
    swings on the clamp's own hinge.
  - It's in the simulation's obstacles; no gap changed.
  - A two-piece collar on the adapter doesn't fit: there's about 12 mm of straight 3 in tube between the cone and
    the clamp, and the narrowest 3 in collar found is 19 mm wide.
- **Rejected:**
  - **Hinge on the right, pot out toward the operator:** the wrist meets the chamber's underside (20 mm into it at
    the best approach), and the free half swings into where the hoses may hang.
  - **The MKS 100318806 on the KF joint:** its lever is about 45 mm long and sits about 8 mm off the band, so a finger
    won't fit between them (7 mm overlap). The arm also passes 6 mm into the base rail during the swing. And opening
    the KF joint frees the centering ring and the over-pressure ring with the cup, at the chamber's only seal.
- **Checking it's closed:**
  - the arm's pose says where the lever's tip ended up;
  - the wrist force sensor feels the toggle snap over;
  - an inductive sensor under the lever sees a ferritic screw in it only when the lever lies closed;
  - the pump-down's leak-up rate confirms the seal.
- **The lever's sizes are estimates,** because neither maker publishes them: 75 mm long, 10 mm off the band, opening
  110°. The bench test below measures them.
- Joint angles frame by frame are in `out/clamp_ur_path.json`, which the video in [`video/`](video/README.md) plays.

## Using it

**By hand (from the day the parts arrive):**

1. Vent the chamber and let the pot cool.
2. Hold the pot, open the toggle, and lower the pot 18 mm to the floor. Slide it out (about 110 mm clears the
   adapter) and lift it.
3. Fit the lid: the second end cap, a PTFE gasket and the second toggle.
4. Refit a clean pot with a fresh upper gasket: lift it onto the adapter, hold it, and close the toggle.
5. If shot landed, follow the stop rule: change the lower gasket at the wing-nut clamp.

**With the robot:** the same, except the pot drops 3 mm onto the support's plate when the arm opens the toggle, and
the arm slides it out to the left. The clean pot slides in against the V stop, and the toggle's taper lifts it 3 mm
as it closes. Before it opens anything, the arm checks:

- the vented-chamber switch;
- the meter's cool relay;
- after closing, the closed-check sensor.

## Bench test for Kanade: one toggle clamp, about an hour

You need one Dixon 13MHLA300, the spool (or any 3 in ferrule pair, one held in a vise), a PTFE and an FKM gasket, a
luggage scale or force gauge, calipers and a phone camera.

1. **Measure the lever:**
   - its length from pivot to tip;
   - how far it stands off the band when closed;
   - the angle it opens to;
   - the band's width and outside diameter.

   Photograph it with a ruler. The simulation assumed 75 mm, 10 mm, 110°, 24 mm and 112 mm.
2. **Lever force:** close the toggle on the PTFE gasket while pulling the lever's tip at right angles with the scale.
   Note the peak and where in the stroke it comes. Repeat on FKM. The estimates are 38 N and 44 N, and the arm can
   push 171 N.
3. **Unhook and swing:** with the lever open, does the latch unhook with a straight outward pull, and how far does it
   go (the simulation assumed 8 mm)? Does the free half swing 95° on its hinge without binding?
4. **The fixed half held:** clamp the fixed half to a block, standing in for the bracket, at the hinge side. Open,
   swing, and close it ten times. Does the free half clear the flanges, and does the band still seat evenly? Check
   the gap between the ferrules all round with feeler gauges.
5. **The 3 mm lift:** set the lower ferrule 3 mm low on shims and close the toggle. Does the band's lower lip catch
   it and pull it up?
6. **Repeat on PTFE:** close and open it 20 times, then check whether the lever force has dropped (the gasket taking
   a set) and whether the latch still holds.

Post the numbers and photos in issue 646. They replace the estimates in `clamp_ur.py`'s `CLAMPS`, and the
closed-check sensor's place follows from item 1.

## What needs a person

- **Measure** the [sheet](../measuring_sheet.pdf). These four come first:
  - where the cooling hoses hang (1);
  - the cone's face height and the floor's flatness (2);
  - the clear room at the floor (3);
  - the centering ring's bore (4).

  Then the spare KF parts (5), how the support can be fixed down (6) and a melt rate from a run log (17).
- **Order** (Sterling, through ME Orders). Nothing was ordered or quoted here. Zoro's spool price is a search
  listing, because Zoro blocks page reads.
- **On arrival,** check the adapter against the drawing. Its CAD sits behind a login and wasn't opened.
  - Calipers: the 107.88 mm length, the 47.5 mm KF bore, and the straight 3 in length above the ferrule.
  - Chamfer the KF bore.
- **The bench test** above (Kanade).
- **Decide the mode per alloy:** bare for a full crucible of proven alloys, puck and liner for new ones.
- **For the robot:**
  - build the support, the bracket and the alarm's leaf;
  - fit and wire the sensors and the alarm;
  - the pedestal and its anchors (the twist collar's list, `../BOM.md` T9, and the base's sheet items F1–F7).

## Files

| File | What |
|---|---|
| [`params_k.py`](params_k.py) | every size, with its source; the stack, capacity and charges |
| [`cad_k.py`](cad_k.py) | CadQuery model, fit checks and the removal sweep: `out/fit.{json,md}`, `out/img/fit_section.png`, `out/catalog_cup.step`, `out/cad/*.step` |
| [`thermal_k.py`](thermal_k.py) | the 18 thermal cases on the folder's FEA: `out/thermal/summary.{json,md}` and the gasket depths |
| [`clamp_ur.py`](clamp_ur.py) | the UR10e and the lever clamps: `out/clamp_ur.{json,md}`, `out/clamp_ur_path.json`, `out/img/clamp_ur_*.png` |
| [`bom_k.py`](bom_k.py) | the parts list: [`BOM.md`](BOM.md) |
| [`used-parts.md`](used-parts.md) | used, surplus and low-cost sources, read through the CubXL Pi on 2026-12-29 |
| [`drawings_k.py`](drawings_k.py) | the drawings: [`drawings/catalog_cup_drawings.pdf`](drawings/catalog_cup_drawings.pdf) |
| [`../measuring_sheet.py`](../measuring_sheet.py) | the measuring sheet, one Letter page front and back: [`../measuring_sheet.pdf`](../measuring_sheet.pdf) |
| [`video/`](video/README.md) | the UR10e changing the pot, from the solved paths (another session's work on this branch) |

```bash
python robot/catalog/cad_k.py          # fit (about 20 s)
python robot/catalog/thermal_k.py      # 18 FEA cases (CalculiX; about 40 min on 2 cores)
python robot/catalog/clamp_ur.py       # the arm and the clamps (about 90 s)
python robot/catalog/bom_k.py          # BOM.md
python robot/catalog/drawings_k.py     # the drawings
python robot/measuring_sheet.py        # the measuring sheet (headless Chrome)
```
