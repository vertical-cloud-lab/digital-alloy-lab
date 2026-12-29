# A lab-built collection cup for the rePowder atomizer (#269)

On Nov 13 2026 a C63000 bronze run made shot instead of powder. The shot piled up on the stock cup's splash
plate and butterfly valve, just under its seals: it burned the EPDM valve seat and cracked the borosilicate tube
(`atomizer-runs/2026-11-13/` on the analysis branches). AMAZEMET can't give a date for a replacement, so this
folder designs one the lab can make in days to weeks.

**The current plan for the cup (#646, PR 647, 2026-12-28) is the all-catalog cup in
[`robot/catalog/`](robot/catalog/README.md).**
- **What it is:** a P109688 adapter (KF-50 to 3 in tri-clamp) stays on the cone. The pot is a 3 × 4 in spool and
  an end cap, joined by standard tri-clamps with PTFE gaskets, and it comes off at a toggle clamp.
- **Cost and build:** $439 of parts, no welds and one chamfer. It holds a full crucible as loose powder.
- **Use:** by hand from the start. The UR10e can work its toggle clamp later, with a bracket that holds the clamp's
  fixed half ($925 more for the robot).
- **It takes the twist-collar cup's place** in [`robot/`](robot/README.md), which is no longer the current plan.

B′ below remains the folder's lab-built design.

**Recommendation: B', a 316L cup in two parts joined by a 3 in sanitary tri-clamp: an adapter turned from 4 in
bar, and a welded pot.**
- **It fits the room Gage measured on 2026-12-04.** The cone's sealing face is 240 mm above the floor (the photo
  reads 244), and its flange is a KF-50: 75.89 mm OD, 48.88 mm bore. B' is 210 mm long, so it hangs 26 mm above
  the floor. PR #302 assumed 300 mm of room.
- **The adapter** stays on the cone's KF-50 outlet, the only seal at the chamber. It's one piece: a KF-50 flange
  on top, bored 50.0 so nothing steps in under the cone's 48.88 bore, then 45° out to 72.9 and a 3 in tri-clamp
  flange 39.7 mm under the KF face. Nothing inside it can catch hot metal.
- **The pot** is a 3 in ferrule, 136 mm of 3 in tube and a turned end cap with an 8 mm floor and an R6 inside
  corner, joined by two TIG welds. It holds a loose 304 catch puck and a full-length liner with a 1.5 mm gap to the
  wall, and comes off after every run with its full 72.9 mm opening.
- **With 816 g of shot** (the Nov 13 charge) the pile tops out 84 mm under the gasket. The gasket peaks at 129 °C
  and the KF O-ring at 63 °C.
- **B is no longer offered.** PR #302's welded upper part (KF stub + 102 mm reducer) leaves only a 67 mm-deep pot
  in 210 mm: 816 g would reach 10 mm above its gasket, and at 400 g its gasket already reaches 169 °C (B': 65 °C).
- **Monitoring:** two clamp-on thermocouples feed a 2-channel alarm: top 85 °C, bottom 150 °C.
- **Cost:** $1,228 for every line in [`BOM.md`](BOM.md), all priced on 2026-12-05: $457 for bar, tube,
  sanitary and KF parts, $192 for the thermocouple alarm, $542 for welding and testing (fixture bar, copper chill
  ring, hydro-test rig) and $37 for the lanyard. The rig's $211 relief valve is the largest single line; `BOM.md`
  gives a cheaper one. The work is four lathe parts (the adapter from 4 in bar, 59 min) and a milled welding
  fixture.

**Before ordering, check two things.** First, the size and width of the KF clamp on the machine. The photos show
a side port on the cone's neck, its underside 12.4 ± 3 mm above the sealing face. The clamp fits under it today,
so reuse it. Second, find a lathe that holds 4 in bar, or a shop to turn the adapter.

![four cups under the cone, cut in half, on the measured floor](cad/img/lineup.png)

| | Stock (Nov 13) | **B': adapter + pot** | A: catalogue KF nipple | C: quartz rebuild |
|---|---|---|---|---|
| What it is | KF flange, reducer, DN65 butterfly valve (EPDM seat), borosilicate tube between plates | KF-50 to 3 in tri-clamp adapter turned from 4 in bar; pot = ferrule + 136 mm of 3 in tube + end cap (R6 inside), puck and liner | KF-50 nipple 160 mm, blank on the bottom; puck and liner | stock plates, fused-quartz tube, a spacer in place of the valve, a sleeve over the top seal, a pan over the bottom seal |
| Seals near the hot metal | valve seat right under the inlet, glass seals top and bottom | the KF O-ring at the cooled cone (63 °C at 816 g of shot); the tri-clamp gasket, 84 mm above an 816 g pile (129 °C) | bottom O-ring next to the puck | glass seals at both ends |
| Shot it takes before its hottest seal reaches 150 / 200 °C | the seat burns at once; the glass cracks if shot reaches it (S cases) | **over 816 g**, the largest case run | about 120 / 220 g | under 400 g: bottom glass seal 264 °C at 400 g |
| Under the cone (240 mm) | in use | 26 mm above the floor | 63 mm above the floor | the stock cup's height |
| Usable volume above the puck | — | 460 cm³ in the liner | 159 cm³ | about 600 cm³ (estimate) |
| Catalogue cost | repair: spares kit or AMAZEMET first; generic parts $260 ([`repair.md`](repair.md)) | **$1,228**, all lines ($457 for bar, tube, sanitary and KF parts) | $198 | about $520 |
| Build | — | 4 lathe parts (one from 4 in bar), 2 TIG welds, 1 milled fixture, hydro and leak tests | order and assemble | turn a spacer and sleeve, cut the quartz; valve removal not checked |
| Edison's ranking | — | best long-term (welded metal) | fastest interim | not recommended |

## Animations: making B′, and repairing the stock cup (2026-12-05)

Both animations put each step's parts beside the 3D view: catalogue part number, price, and a tick once the part
is in. The links are in [`BOM.md`](BOM.md); every B′ and repair price was read on 2026-12-05 through a lab Pi's
network (McMaster and some other vendors block datacenter addresses). Full-size MP4s sit next to the GIFs.
`cad/howto_anim.py` renders both in about a minute.

**Making B′** ($1,228.15, every line priced): order, machine, weld the pot, test, fit it out, install under the
cone, and take the pot off after a run.

![making B': order, machine, weld, test, fit out, install, pot off](cad/img/make_bprime.gif)

**Repairing the stock cup** ([`repair.md`](repair.md)): what burned and cracked on Nov 13 (with Gage's Nov 17
photos), taking it apart, a new valve seat, new glass seals and glass, the splash plate turned 180°, and the cup
back on the cone for a leak test. Every part is in the spares kit or from AMAZEMET first; generic parts are
$260.33 once the measurements in `repair.md` confirm they fit. The repaired cup is the same design that failed,
so it needs the shields, the splash plate the right way round and the stop rules.

![repairing the stock cup: damage, take apart, valve seat, seals and glass, reinstall](cad/img/repair_stock.gif)

## How B' got here

The design changed five times during the analyses, and each change is recorded in the history:

1. **Floor:** a sharp welded floor corner reached 87 MPa (0.82 of yield) with 816 g of shot. The floor became a
   turned end cap with an R6 inside corner, which brought it to 61 MPa.
2. **Neck:** an independent review of the build documents found that **the 70 mm puck and liner could not pass the
   47.5 mm KF neck** of a cup welded shut below it. Dropping the liner put the hot pile against the pressure wall:
   700 MPa elastic at the contact, so it would yield in every bad run.
3. **Split:** the cup now splits at a 3 in tri-clamp. The pot opens at 72.9 mm, the liner and its gap come back,
   a fused lump can be got out, the KF joint stays made up between runs, and the pot is carried away capped.
4. **Adapter (B'):** the split's gasket sat 30 mm above an 816 g pile and reached 263 °C. Turning the upper part
   in one piece puts the joint 40.5 mm under the KF face, where the gasket stayed under 70 °C in the 250 mm cup
   of that iteration. It also does away with the reducer and two welds. An independent check of the B'
   documents found that the top thermocouple's band didn't fit between the KF clamp and the shoulder; the neck
   is now 7 mm longer.
5. **The room (2026-12-04):** Gage's tape put the cone's sealing face 240 mm above the floor, not the 300 mm
   assumed, so the cup is 210 mm long instead of 250. At that length B's pot is too shallow for 816 g, so B' is
   the build. The cone's bore measured 48.88, wider than a 2 in stub's 47.5, which would have left a 0.7 mm step
   facing up at the joint, so the adapter is bored 50.0. The photos also show a side port on the cone's neck; it
   is in the model and the collision sweep. The pot's tube grew from 82 mm (B) to 136 mm, and its liner now runs
   its full length. With that liner the top thermocouple reaches 72 °C in a normal 816 g run, so its alarm went
   from 70 °C to 85 °C.

## What the analyses show

| Check | Result | Where |
|---|---|---|
| Measurements on the machine (2026-12-04) | calipers: the cone's flange is 75.89 OD with a 48.88 bore, a KF-50. Tape: its sealing face is 24.4 cm above the concrete floor, read against both the tape's cm and inch scales (Gage's safe value, 24 cm, is the one used). At the flange's scale the same photo gives the neck (55.2 OD) and a side port (15.6 OD, its underside 12.4 mm above the face) | `dims/measure_dec4.py`, [`dims/README.md`](dims/README.md), `dims/img/12-14` |
| Thermal FEA, CalculiX, 22 cases | B' keeps the KF O-ring at 29 / 40 / 63 °C for 100 / 400 / 816 g of shot landing at 1050 °C, and the tri-clamp gasket at 35 / 65 / 129 °C (pile conductivity 2–20 W/m K: 119–133 °C; a liner cut to 80–105 mm: 114–117 °C). **What it can't take is shot held near the KF seal:** 25 g fused in the bore under the joint takes the O-ring to 167 °C, and 100 g to 345 °C (gasket 163 °C). That is why nothing goes inside its top and the shields must be in. A good run (816 g of powder at 400 °C) leaves the bottom thermocouple at 86 °C, against 107–317 °C for shot. At the same length B's gasket reaches 169 °C with 400 g (B': 65 °C). A's bottom O-ring passes 200 °C at about 220 g; C's bottom glass seal reaches 264 °C at 400 g | `analysis/thermal.py`, [`thermal_summary.md`](analysis/out/thermal_summary.md) |
| The Nov 13 failure, reconstructed | 120 g of shot against the stock cup's EPDM seat puts it at 1013 °C, but the glass stays at 50 °C. 300 g that falls into the glass puts it at 931 °C, the bottom EPDM seal at 412 °C, and at least 55 MPa of tension in the borosilicate (short-term strength ~40 MPa): it cracks, as it did | `S_seat_120`, `S_glass_300` |
| Model checks | energy is conserved (558 kJ to within 0.03 kJ at 0.5 s; what leaves only grows), and the pile in the mesh weighs 816.0 g (`analysis/energy_check.py`, B_816_adapter). Steady film, radiation and surface-flux cases match closed-form answers to 0.001 K (`analysis/verify_axifea.py`). Mesh convergence, checked on an earlier iteration of B: a 0.55× finer mesh moved the O-ring peak 0.5 K and the hang-up peak 7 K, on the safe side | `analysis/` |
| Structural FEA, the pot | 9.5 MPa at +1.2 bar (1.5 × relief) and 8.9 MPa under full vacuum. Worst thermal stress with 816 g of shot: 61 MPa, and at most 0.52 of yield, at the end cap's R6 corner | `analysis/structural.py`, [`structural_summary.md`](analysis/out/structural_summary.md) |
| Structural FEA, the adapter in a hang-up | Shot fused under the KF joint takes the adapter past yield locally at its bore, 10 s in (elastic estimates: 2.0 × yield for 25 g, 4.95 × for 100 g). That is a self-limiting thermal stress: it leaves a small permanent set, not a crack. While hot, the KF face tilts 26–46 µm across the O-ring land | `structural.py` (upper), [`structural_summary.md`](analysis/out/structural_summary.md) |
| Hand calculations | buckling under vacuum 173× at 400 °C (the pot's 136 mm tube); UG-34 flat head needs 1.4 mm (8 used); the KF clamp gives ~1.8 kN finger-tight against 0.84 kN of separating force at +1.2 bar; the liner keeps ≥1.29 mm of gap when hot; the puck and liner clear the pot's opening by 2.9 / 3.05 mm | `analysis/handcalcs.py`, [`handcalcs.md`](analysis/out/handcalcs.md) |
| Glass (C) | with the pan and sleeve, the glass itself is fine (quartz 0.8–1.5 MPa, borosilicate 5.6 MPa); its bottom seal is what fails | `analysis/structural.py` |
| KF under pressure | standard rings are rated to ~1.5 bar abs (Pfeiffer, Edwards); the relief opens at ~1.8 bar abs, so an over-pressure ring (50 psig) is part of the design | `bom/README.md` |
| Fit and interferences | B' and A clear the floor by 26 and 63 mm; no part of any cup overlaps another or the cone, its flange and side port, or the clamps | `cad/build.py`, [`checks.md`](cad/out/checks.md) |
| Collisions at the KF joint | the adapter goes on and off clear of the cone and its side port with the clamp off; a hinged clamp left hanging open hits its flange (38 positions). Every run, the pot drops 5 mm and slides out clear | `cad/build_gif.py`, `cad/out/build_collisions.json` |
| Lathe CAM | end cap (a blind pocket), puck, liner (132.5) and pot tube (136.0) cut in a 2D stock-removal simulation: no gouges, at most 0.1 mm left, no rapids through stock. So is the adapter: its flange backs and neck are plunged, then traced with a 3 mm grooving-and-turning insert, in a 59 min cycle | `cam/lathe_cam.py`, `cam/out/lathe_*.png` |
| Mill CAM | the 120 mm weld fixture (the pot's tube spans it, its ferrule and end cap past the ends) cut in CAMotics 1.2.0 matches the CAD within the 0.5 mm grid, with an 18 min cycle. The first run found a real bug: nested comments skipped a tool change | `cam/mill_cam.py`, `cam/out/mill_fixture_sections.png` |
| CAD against vendor STEP models | McMaster's KF-50 stubs and 139.7 mm nipple are within 1 % by volume. The A&N stub and Duniway nipple had no STEP model to check | `cad/vendor_check.py`, [`vendor_check.md`](cad/out/vendor_check.md) |
| Edison final design check | agrees with the ledge-free design and the alarms. Asked for: no sharp welded floor corner (done); a hydro proof instead of a 1.5× pneumatic one (in the procedure); rate-of-rise targets of about 0.04 / 0.004 mbar/min; low heat input with chills; a safety lanyard; logging the thermocouples, ideally with rate-of-rise logic and a latched trip; and the vendor's written rating for the KF joint with the over-pressure ring | `edison/literature_high_final_design_check.md` |

[`cad/img/build_b.gif`](cad/img/build_b.gif) (`cad/build_gif.py`) is the animation that goes with these checks:
the collision sweep of the adapter and the pot against the cone and its side port, and a bad run coloured from the
thermal FEA. The step-by-step build with every part's price is in the animations section above.

## Build it

- [`procedure.md`](procedure.md):
  - check the clamp, order, machine (the adapter from 4 in bar), and weld the pot in the fixture with a back-purge;
  - hydro proof of the pot, a bench soap test of the assembled cup, and rate-of-rise on the machine;
  - thermocouple alarms (top 85 °C, bottom 150 °C) and a safety lanyard;
  - install, run limits, and pot removal.
- [`checklist.md`](checklist.md): one printable page for the person at the atomizer.
- [`repair.md`](repair.md): repairing AMAZEMET's glass cup instead: what to replace, what to measure, the steps.
- [`cad/img/measure_guide.png`](cad/img/measure_guide.png): where the dimensions still needed are (M1-M8).
- [`BOM.md`](BOM.md): every line linked to its catalogue page (prices checked 2026-12-05); alternatives in
  [`bom/README.md`](bom/README.md).
- [`cad/drawings/collection_cup_drawings.pdf`](cad/drawings/collection_cup_drawings.pdf): B' assembled over the
  measured floor (sheet 1), the pot's turned parts (2), the weld fixture (3), A (4) and the adapter (5).
- `cam/gcode/`: lathe programs for the adapter, end cap, puck, liner and pot tube; mill programs for the fixture.
- `cad/out/option_b_adapter.step` (B'), `option_a.step`, `machine_cone_section.step`, `cam/out/fixture_b.step`;
  `option_b.step` is PR #302's B, for reference.

## Until B' is built

A is all catalogue parts and arrives first, but it is small and its bottom joint sits next to the pile. With its
30 mm puck it takes about 120 g of copper-alloy shot before the bottom O-ring passes 150 °C. A 60 mm puck would
raise that to about 250 g (FEA: bottom O-ring 148 °C, top 91 °C); this variant isn't drawn. Use A for aluminium
runs and small copper charges only, always with the shields. It fits the measured room with 63 mm to spare.

## Rules this design depends on

1. AMAZEMET's shields lie in the cone's mouth on every run: one for aluminium, more for copper alloys.
2. Nothing sits inside the adapter: no splash plate, no valve, no ledge. On Nov 13 the shot burned the seal
   because it was held right under it.
3. The O₂ hard stop and the plate stop rule from the Nov 13 analysis still apply. B' survives a bad run; it
   doesn't prevent one.
4. After a top alarm, replace the KF O-ring and the tri-clamp gasket. After a bottom alarm, look at the gasket,
   the liner and the end cap.

## Still open

- **(measure)** The size stamped on the existing KF clamp, and its width (M1 in
  [`measure_guide.png`](cad/img/measure_guide.png)). Reuse that clamp: the cone's side port sits 12.4 ± 3 mm above
  the sealing face, and a KF clamp reaches half its width, less 2 mm, above it (11.2 mm for McMaster's 26.4 mm
  clamp).
- **(measure)** The bore of the centring ring at the cone joint (M2). A photo fit (low confidence) read about 44 mm, a
  reduced-bore ring; standard KF-50 rings are 49.4-50. A bore under the cone's 48.88 mm leaves a ledge facing up at
  the O-ring, where held shot does the most damage, so if it is under 48.88, fit the new standard ring (B8).
- **(check)** Room to slide the pot out (M3): about 160 mm clear toward the operator, from 26 to 236 mm above the
  floor. The cooling-water hoses loop down to the floor near the cone; the collision sweep modelled only the cone.
- **What the side port is for.** It is closed in the photos. A fitting on it must stay clear of the KF clamp.
- **B' needs a machinist's check before cutting.**
  - Its tri-clamp flange (6.0 mm land, 20° back, Ø80 start) uses unsourced standard sizes, and its gasket
    groove isn't drawn or programmed. Copy the whole flange from a bought 3 in ferrule.
  - Its lathe programs groove the flange backs and neck with a 3 mm grooving-and-turning insert, which the
    simulation treats as a square-cornered rectangle and doesn't load-check. The centring-ring recess is cut in
    one 2.4 mm-wide pass; take two if it chatters.
  - It needs a chuck that holds 4 in bar. If the shop has none, a job shop can turn this one part. A catalogue
    KF-50 to 3 in tri-clamp adapter would also do if its bore is 50 mm or wider with no step facing up; the 2 in
    version wasn't found at McMaster, Duniway or A&N, and the 3 in one hasn't been searched for.
- **The 85 °C top alarm rests on the FEA.** Log the first runs: a normal run's top trace should peak at about
  30–70 °C some 20–40 minutes after the pour. Set the alarm from the traces if they differ.
- The 1.5 mm gap between the liner and the pot's wall is shadowed by the adapter's 50 mm bore, so falling shot
  can only reach it by bouncing. If powder does collect there, it comes out when the liner is lifted.
- The centring-ring recess depth. McMaster's approximate STEP says 2.6 mm, but that would leave too thin a face
  gap for the 3.81 mm over-pressure ring. 2.0 mm (at most 2.09 mm by the ring) is used.
- The stock cup's height (234 mm) is a photo estimate. In the model it leaves 4 mm to the floor, less than the
  7 mm drop that frees the ring, yet it does come off the machine, so it is shorter than estimated or the face
  sits nearer the photo's 244 mm. Option C keeps that height.
- Option C assumes the stock valve can be unbolted from its reducer and top plate. Nobody has checked.

## Files

| Path | What |
|---|---|
| `params.py` | every size, load and property; the source of each interface number |
| `dims/` | interface sizes: calipers and tape on the machine (2026-12-04), photos and training/teardown video frames |
| `bom/` | catalogue lookups (2026-11-27, and 2026-12-05 through a lab Pi), vendor dimensions from drawings and STEP files, `bom_lines.py` + `make_bom.py` → `BOM.md` and `parts_links.csv` |
| `edison/` | design review, precedent search and a final design check (Edison Scientific), with full trajectories; AMAZEMET and national-lab staff names redacted |
| `cad/` | CadQuery model (`parts.py`), checks (`build.py`), renders, drawings, build GIF and collision sweep (`build_gif.py`), the step-by-step animations and measuring guide (`howto_anim.py`), vendor check |
| `repair.md` | repairing AMAZEMET's glass cup: what to replace, what to measure, the steps |
| `cam/` | lathe and mill CAM with their simulations |
| `analysis/` | CalculiX thermal and structural FEA, hand calculations, energy audit, verification |
| `run_all.sh` | re-runs everything in order (about an hour on 4 cores) |
