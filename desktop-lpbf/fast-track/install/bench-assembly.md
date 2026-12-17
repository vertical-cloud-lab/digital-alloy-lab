# The bench: assembly, torques, the top's level tolerance, and the anchors for EHS to confirm (#494)

This note covers three beats of the every-step video:

| Beat | What it says is missing |
|---|---|
| 5.0017 | "the bench's assembly sheet and torques, and a level tolerance for its top" |
| 5.0019 | "Open with EHS: confirm the anchoring. Drill size and depth are not in the repo" |
| 5.0030 | the pedestal's steps, if decision 9's fix is built ([`bench-stiffness.md`](bench-stiffness.md)) |

The bench is Global Industrial's 606987BL (`parts.csv` B1):

- a 72 × 36 in. top in 1-3/4 in. maple;
- 2 in. square, 14 ga steel legs, bolted, adjustable 30–42 in. in 2 in. steps, set at 36 in.;
- 2 × 1 in. top rails, and lower rails 6 in. above the floor;
- glides with 1/2-13 studs.

Global's own assembly sheet is still not in the repo. Its product page answers this runner with a captcha, and no
PDF for the 606987BL is at Global's usual document address. **Use the sheet in the box for the frame's own joints.**
This note adds what the build needs on top of it. Every number is labeled source, model or estimate.

## Short answer

- **Order:** frame upside down, legs set at 36 in., lower rails on, squared, then turned over. Then position it,
  level it on its glides, fit the B7 clips, re-level, and torque and mark every bolt. Two people (three to turn it
  over), about 1.5 h, not counting drilling (estimate).
- **Torques (estimate unless Global's sheet gives its own):**
  - into the 14 ga tube, kept below what crushes it: 5/16-18 at 10–12 ft-lb, 3/8-16 at 18–20 ft-lb;
  - through the maple, limited by the fender washers bearing on the wood: M8 at 6 N·m, M6 at 3–4 N·m;
  - re-torque the through-maple bolts after a week and a month, because the wood relaxes.
- **The top's level tolerance (estimate):**
  - level within 1 mm/m along and across;
  - the four corners in one plane within 1.5 mm;
  - flat within 0.5 mm under the machine's footprint.

  The machine's frame is then leveled to 0.5 mm/m on its own feet with shims (beat 3.0042). The bench only has to
  keep those shims thin.
- **The anchors for EHS** (B7: four Simpson Titen HD THD37300H, 3/8 × 3 in.; source: Simpson's catalog C-A-2021,
  p. 82):

  | Item | Value |
  |---|---|
  | Bit | 3/8 in. carbide (ANSI) |
  | Embedment | 2-1/2 in. |
  | Hole | at least 2-3/4 in. deep, blown clean |
  | Installation torque | 50 ft-lb at most with a torque wrench, or an impact wrench rated 150 ft-lb at most |
  | Edge distance | at least 1-3/4 in. (2-11/16 in. critical) |
  | Spacing | at least 3 in. |
  | Slab | at least 4 in. thick |

  Still open with EHS and Facilities:
  - the slab's thickness and grade;
  - whether it is post-tensioned or carries conduit or tubing at the four points;
  - how the silica dust from drilling is controlled.

## 1. Assembly, in order

Before starting:

- the room is measured (the wall, the skid's place: [`bench-stiffness.md`](bench-stiffness.md) §1);
- EHS has confirmed §3;
- if the pedestal is being fitted, it is set and anchored first (bench-stiffness.md §1, step 1).

| Step | What | Who, time (estimate) | Check |
|---|---|---|---|
| 1 | Unpack. Check the parts against Global's list. Leave the maple in CB 154 for a day or two before it's bolted down, so it settles to the room's humidity (estimate). | 1 person, 15 min | no shipping damage; the top flat by eye along a straightedge |
| 2 | Lay the top face down on blankets. Bolt the legs and top rails to it by Global's sheet, with the legs' adjustment holes at the 36 in. setting (914.4 mm, the height the gas lines are drawn to). Run every bolt in finger-tight. | 2 people, 30 min | all four legs on the same hole |
| 3 | Fit the lower rails 6 in. above the floor. Square the frame: the diagonals equal within 3 mm. | 2 people, 15 min | tape on the diagonals |
| 4 | Torque the frame's bolts in two passes, crosswise (§2). | 1 person, 10 min | |
| 5 | Turn it over. The top alone is about 52 kg (calc: 1,829 × 914 × 44.5 mm of maple at 705 kg/m³), so turn it with three people. Lift by the legs and the top's edge, never by a rail. | 3 people, 5 min | |
| 6 | Place it, with the back edge where the room's layout puts it. The CAD assumes 146 mm off the wall at `WALL_Y = 700` mm, which is not measured. | 2 people, 5 min | the laser's hoses and the mast's wall tie reach |
| 7 | Level the top on the four glides (§4). Snug the glides' jam nuts. | 1 person, 15 min | §4's three checks |
| 8 | Fit the B7 clips and anchors (§3). | 1–2 people, 45 min with the drilling | |
| 9 | Check the level again: a clip can pull a leg. Fix it at the glide, not at the clip. | 1 person, 5 min | §4 |
| 10 | Final torque of everything (§2), then a paint-pen stripe across each nut and bolt head. | 1 person, 10 min | every bolt striped |
| 11 | After the machine, the laser and the cabinet are on: check the level once more. Re-torque the through-maple bolts (B2, B3, B9) after one week and after one month. | 1 person, 10 min each | §4; torque log |

## 2. Torques

Global's sheet takes precedence wherever it gives a value. Otherwise use these. All are estimates for dry, plain or
zinc-plated threads.

| Joint | Fastener | Torque | Why that value |
|---|---|---|---|
| The bench frame: legs, top and lower rails (Global's bolts, size per its sheet) | 1/4-20 / 5/16-18 / 3/8-16, Grade 5, with nuts | 5–6 / 10–12 / 18–20 ft-lb | about two-thirds of the usual Grade 5 dry values (8 / 17 / 30 ft-lb), because 14 ga (1.9 mm) tube without crush sleeves dents before the bolt reaches its full preload |
| B7: clip to leg | 3/8-16 × 4 in. hex, washer spacers inside the leg, nylon-insert nut | 18–20 ft-lb | the same limit for the tube. The spacers carry the clamp. |
| B7: clip to slab | Titen HD 3/8 × 3 in. (THD37300H) | drive until the washer head seats on the clip; at most 50 ft-lb with a torque wrench, or an impact wrench rated 150 ft-lb at most | source: Simpson C-A-2021 p. 82 (Tinst,max 50 ft-lb; Timpact,max 150 ft-lb) |
| Glides | 1/2-13 stud jam nut | 15–20 ft-lb, after leveling | snug, so the leveling holds under vibration |
| B2: front-post foot plates through the top | 8 × M8 × 80 class 8.8, fender washer underneath, nylon-insert nut | 6 N·m | the washer bears on the maple: about 3.7 kN at 5 MPa (half of sugar maple's compression across the grain, about 10 MPa in the Wood Handbook) on a 32 mm fender washer. T = 0.2 × 3.7 kN × 8 mm. More crushes the wood and loosens later. |
| B3: base-rail hold-downs through the top | 6 × M6 × 60 SHCS into 80/20 13117 T-nuts | 3–4 N·m | the same bearing limit on a 25 mm fender washer |
| B9: cabinet stand plates through the top | 12 × M8 × 80 class 8.8 | 6 N·m | as B2 |
| B4: laser chocks into B8's inserts | 1/4-20 × 3/4 and #10-24 × 5/8 button heads | 3 N·m / 2 N·m | the threaded inserts in the maple strip first |

If the pedestal is fitted, the maple's eight edge bolts into the plate (3/8-16) go to 6–8 N·m, with the same washer
limit. The longer B2 and B3 bolts into the plate's tapped holes keep their B2 and B3 values.

## 3. The anchors (B7), as proposed for EHS

`parts.csv` B7 has four anchor clips:

- 3 × 3 × 3/8 in. A36 angle, 2-1/2 in. wide, with a 1/2 in. hole and a 13/32 × 1 in. slot;
- one inside each leg, bolted through the leg with a 3/8-16 × 4 in. bolt;
- each into the slab with one Simpson Titen HD THD37300H (3/8 × 3 in.).

fixturing.md §2 sizes them: the loaded bench is 614 lb and overturns unanchored in the design earthquake (Provo, SDS
1.05). The margins are 3.15 if CB 154 is at grade, and 1.04 if it is at roof level.

| Item | 3/8 in. Titen HD at 2-1/2 in. (B7) | Source |
|---|---|---|
| Drill bit | 3/8 in. carbide, ANSI tolerance, hammer drill | Simpson C-A-2021, p. 82 (dbit) |
| Clearance hole in the fixture | 1/2 in.: the clip's hole is 1/2 in. | p. 82 (dc); parts.csv B7 |
| Nominal embedment | 2-1/2 in. (the 3 in. anchor through the 3/8 in. clip gives 2-5/8 in.) | p. 82 (hnom); B7 |
| Minimum hole depth | 2-3/4 in. Drill to about 3 in. so the tapping dust has room, then blow it clean (not needed overhead). | p. 82 (hhole); install steps |
| Installation | through the clip, with the hex-washer head seated on the clip | p. 82, steps 2–3 |
| Maximum installation torque | 50 ft-lb with a torque wrench, or an impact wrench rated 150 ft-lb at most | p. 82 (Tinst,max, Timpact,max) |
| Minimum edge distance | 1-3/4 in. (critical edge distance 2-11/16 in.) | p. 82 (cmin, cac) |
| Minimum spacing | 3 in. | p. 82 (smin) |
| Minimum concrete thickness | 4 in. | p. 82 (hmin) |
| Axial stiffness in service (uncracked) | 672,000 lb/in (118 kN/mm) | p. 82 (βuncr, 3/8–3/4 in.). The FE uses 100 kN/mm a foot. |

**How to fit them:**

1. Level the bench first (§4).
2. Bolt each clip loosely to its leg. The slot lets the clip sit flat on the slab at any glide height.
3. Drill through the clip's 1/2 in. hole with the 3/8 in. bit, using the clip as the template.
4. Blow the hole clean.
5. Drive the anchor through the clip until the head seats.
6. Tighten the leg bolt.

**Dust.** Drilling concrete makes respirable crystalline silica. Use a hammer drill with a dust-extraction shroud on a
HEPA vacuum, the engineering control OSHA's Table 1 lists for handheld drills (29 CFR 1926.1153). EHS decides which
rule applies in a lab (29 CFR 1910.1053).

**The pedestal, if fitted** (bench-stiffness.md §1): two 1/2 in. Titen HD per base plate, eight in all.

| Item | Value (source: the same table) |
|---|---|
| Part | THD50400H, 1/2 × 4 in., at 3-1/4 in. embedment |
| Bit | 1/2 in. |
| Hole | at least 3-3/4 in. deep |
| Clearance hole in the base plate | 5/8 in. |
| Maximum installation torque | 65 ft-lb, or an impact wrench rated 340 ft-lb at most |
| Edge distance, spacing | 1-3/4 in.; 3 in. |
| Slab | at least 5 in. thick |

**Questions for EHS and Facilities** (not assumed here):

1. How thick is CB 154's slab, and is the room at grade? Our margins hang on it: 3.15 at grade, 1.04 at roof level.
2. Is the slab post-tensioned? Is there conduit, radiant tubing or anything else at the anchor points? If unsure,
   scan it before drilling.
3. Do you accept the Titen HD in this slab, at these embedments and edge distances, or do you want another anchor?
4. Which dust control do you want for the drilling?
5. Will you, or a contractor, drill and set the anchors, or may we?

## 4. The top's level tolerance

What the machine needs:

- Chapter 3 levels the gantry's frame to 0.5 mm/m with a 24 in. level and shims under its feet (beat 3.0042,
  estimate), "so the powder layer will be even".
- The bench sets how thick those shims get, and whether the machine's feet sit in one plane.

**Proposed (estimate):**

| Check | Tolerance | How |
|---|---|---|
| Level, along (72 in.) and across (36 in.) | within 1 mm/m (0.06°) | the 24 in. level at the middle and both ends, along and across. Read each spot twice, turning the level end for end between readings, and average, so the level's own error cancels. A 24 in. level's vial resolves about 0.5–1 mm/m, so for this check use a machinist's level (0.05 mm/m divisions) if the lab has one. |
| Twist: the four corners in one plane | within 1.5 mm | two strings corner to corner across the diagonals: they should just touch where they cross. Or a laser line across the four corners. |
| Flat under the machine (the 695 × 453 mm footprint of the front-post plates and base rails) | within 0.5 mm | a 1 m straightedge and feeler gauges, both ways and on the diagonals |

**If it is out of tolerance:**

- Level and twist are set with the glides.
- A top that isn't flat under the footprint (a bowed slab of maple) is shimmed under the machine's foot plates, not
  planed. Keep the shims at 1 mm or less, in stainless shim stock.
- More than 1 mm of bow under the footprint is a defect to take up with Global.

Then level the machine's own frame to 0.5 mm/m as chapter 3 does.

**After loading.** The loaded bench carries about 282 kg (beat 5.0014). The maple moves with the season. So check
the three numbers again:

- after the machine, the laser and the cabinet are on;
- after a month;
- whenever the first layers spread unevenly.

## Sources

- Simpson Strong-Tie, *Anchoring, Fastening, Restoration and Strengthening Systems for Concrete and Masonry*
  (C-A-2021), Titen HD, p. 82, "Installation Information and Additional Data", read from a seller's copy:
  <https://www.fastenersplus.com/cdn/shop/files/C-A-2016-Titen-HD-designinfo.pdf>. ICC-ES ESR-2713 is the evaluation
  report behind it.
- USDA Forest Products Laboratory, *Wood Handbook* (FPL-GTR-282, 2021), sugar maple, compression perpendicular to
  the grain (the values fixturing.md §1 already uses).
- OSHA 29 CFR 1926.1153 Table 1 (handheld drills: dust collection), and 29 CFR 1910.1053.
