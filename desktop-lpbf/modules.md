# Heated plate, swappable plates and hoppers, automation: as built in the low-profile model

Written 2026-11-17 for [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (issue #260), in answer to:
"implement these thoroughly and completely ... heated build plate; ability to swap out build plate sizes; ability to use
different hopper sizes; automation-friendliness (e.g., cleaning of chamber, removal of build plate)".
[`requirements-later.md`](requirements-later.md) set out what each needs. This note is what went into the low-profile model
[`cad/lpbf_low.py`](cad/lpbf_low.py), how it was checked, and the real parts behind it.

Nothing here has been built, quoted or reviewed by BYU's LSO or EHS. Prices are list prices read on vendor pages through
the lab Pi on 2026-11-17; machining is not priced.

| File | What it is |
|---|---|
| [`cad/module_params.py`](cad/module_params.py) | every number for the modules, reservoirs and interlocks; the CAD and the thermal FEA both read it |
| [`cad/modules_low.py`](cad/modules_low.py) | geometry: build module and heater stack, Z stage and coupling, reservoirs |
| [`cad/lpbf_low.py`](cad/lpbf_low.py) | the machine: `build(module="S25" / "M50" / "L75", reservoir="S" / "M" / "L")` |
| [`cad/render_modules.py`](cad/render_modules.py) | the stills and GIFs in [`cad/img/modules/`](cad/img/modules/) |
| [`analysis/thermal_module.py`](analysis/thermal_module.py) | CalculiX thermal FEA of each module → [`analysis/out/thermal/thermal.md`](analysis/out/thermal/thermal.md) |
| [`analysis/interference.py`](analysis/interference.py) | exact interference sweeps, now per variant → [`out/interference.md`](analysis/out/interference.md) (M50) and [`out/variants/`](analysis/out/variants/) |
| [`options-mcmaster.csv`](options-mcmaster.csv), [`options-vendors.csv`](options-vendors.csv) | 28 McMaster-Carr and 27 other-vendor parts, each read live from its own page (price, sold-as, key specs, URL, time) |

| Requirement | What the model has now |
|---|---|
| Heated build plate | a heater stack on every piston: plate on a bayonet, 6061 heater block with 24 V cartridges, three type K thermocouples and a 240 °C thermal cutoff, three Macor standoffs and two 316 shields, the bore seal on the cool piston head, a hollow rod that carries the leads out. Sized by FEA for 200 °C, 500 °C reserved |
| Swappable plate sizes | three build modules, Ø25 / Ø50 / Ø75, in one Ø96 floor port, coupled to the Z arm by a pot magnet. Blade, dose line, cross-flow and overflow are sized for Ø75 |
| Swappable hoppers | a fixed metering base; S / M / L reservoirs (38 / 97 / 233 cm³) on one dovetail dock, each with a shutter and an NFC tag; a load cell for inventory; a blanked side port for ≥ 500 cm³ |
| Automation-friendliness | the plate rises 8 mm proud for a gripper and a through-beam confirms it; cover-slide drawer; lift-out wall liners; 5 mm corners and floor coves; sensors that confirm each step; a module-swap path that the sweeps check |

![The three modules, cut at y = 0](cad/img/modules/three-modules.png)

## 1. Heated build plate

![Heater stack, exploded](cad/img/modules/heater-stack-exploded.png)

**The stack, top down** (plate top at z_p, 50 mm from the plate top to the piston-head bottom):

| Layer | Thickness | Material and parts |
|---|---|---|
| Build plate | 10 mm | 6061-T6, or 5083-H321 where it is held at 200 °C (see [`low-profile.md`](low-profile.md) §3). A Ø12 bayonet spigot with three lugs underneath; a 3 × 1.5 mm gripper groove around the rim; a carbon-filled PTFE split-ring wiper just under the top edge that keeps powder out of the hot gap; graphite foil between the plate and the block |
| Heater block | 14 mm | 6061-T6 with the bayonet socket. **24 V, 50 W, Ø6 × 22 mm cartridges** (McMaster 3714N36, $30.14) in vertical holes from below: 2 / 3 / 5 in S25 / M50 / L75. **Three type K thermocouples**: control at the centre, edge, and an independent limit (McMaster 3871K606: ungrounded, 0.04 in. 316 sheath, 1,290 °F; $148.67). **Thermal cutoff** 240 °C in series with the heaters (Cantherm RT240, $1.06) |
| Thermal break | 8 mm | three Macor standoffs Ø8 (Ø5 in S25) cut from McMaster 8489K75 rod ($68.59, rated 1,470 °F), and two 0.005 in. polished 316 shields (McMaster 2317K275) in the argon gap |
| Piston head | 18 mm | 6061-T6 (Tier A) or 316L with a water channel (Tier B). Carries the bore seal (aramid felt + carbon-filled PTFE scraper) on the **cool** side, and pockets under the heaters for their leads |
| Hollow rod | 77 mm | 5/8 in. × 0.065 in. 316 tube (McMaster 11119N35; welded, so polish it for the O-ring gland). Inert inside: the leads run down it to a potted cable exit (Torr Seal) at the rod end, beside a 416 stainless striker |

**What the thermal FEA found** ([`thermal.md`](analysis/out/thermal/thermal.md): axisymmetric CalculiX, CAX8, 1 mm mesh, power within 0.6 % of a
0.5 mm mesh, energy balance closed to 0.03 %). It has been run four times; the first two runs changed the design:

| Run | Design | What it found | Change |
|---|---|---|---|
| 1 | 1 / 2 / 4 × 40 W; 0.10 mm plate gap; bare Al plate–block face; 0.03 mm spigot fit | S25 and M50 never reach 200 °C (they level at 179 and 182 °C); the worst steady loss is 47 / 90 / 135 W. The hot plate closes its gap in the cooler spigot: +5 µm on M50, **−36 µm (seized) on L75** | 2 / 3 / 5 × 50 W cartridges; cold plate clearance 0.10 / 0.15 / 0.20 mm |
| 2 | as built after run 1 | gaps now 51–96 µm hot; S25's block sits at its 240 °C cutoff (it pushes its heat through a small face); powder in the gaps would more than double the power; a 0.03 mm spigot fit closes to −23 µm hot | graphite foil under the plate (5000 W/m²K); a carbon-filled PTFE wiper on the plate rim; spigot fit 0.10 mm with two dowels locating the module on its flange |
| 3 | final (`module_params.py` as committed) | the table below, before the stack screws | – |
| 4 (2026-11-23) | the heater-stack screws modelled (3 × M3 316, M2.5 on S25, through bored Macor rings; a calibrated ring in the mesh, [`hot-swap.md`](hot-swap.md) §4); S25 on its 3/8 in. rod; current standoff radii | heater power up by 0.8 W at most; S25's head and bore seal 9–12 K warmer, and its magnet 9 K cooler at the build end (the thinner rod carries less heat down); the rest within 5 K | none |

Final run (run 4), 200 °C at the plate top centre, chamber at 25 °C:

| Module | Heater power, build start / end | Installed | Block max | Plate centre − edge | Hot plate clearance | Heat-up at full power | Cool-down to 50 °C |
|---|---|---|---|---|---|---|---|
| S25 | 45 / 30 W | 2 × 50 = 100 W | 221 °C | 1.2–1.6 °C | 51–67 µm | 1 min (block reaches 242 °C) | 16 min |
| M50 | 73 / 52 W | 3 × 50 = 150 W | 206 °C | 1.6–2.0 °C | 56–82 µm | 3 min (211 °C) | 29 min |
| L75 | 98 / 72 W | 5 × 50 = 250 W | 204 °C | 1.9–2.3 °C | 64–96 µm | 4 min (209 °C) | 41 min |

- **Where the heat goes.** 65–87 % of the heater power leaves through the plate's and block's radial gaps into the bore wall, and on
  through the spigot into the chamber floor. Build start, with the plate inside the 316L spigot, is the worst case. The lumped
  estimate in `requirements_budgets.py` agrees at the build end (49 W against 52 W for Ø50) and is low at the start, because it has
  no plate-to-bore gap.
- **Seals and magnet, clean argon gaps:** bore seal ≤ 125 °C (aramid/PTFE: 204 °C), rod-gland O-rings ≤ 119 °C (FKM: 200 °C),
  spigot O-ring ≤ 56 °C (84 °C with a 60 °C chamber), coupling face ≤ 61 °C. The last is 18 °C under the 79 °C rating of the
  McMaster pot magnet (5679K95), with only 10 W/m²K on the rod end in the model (the Z arm under it is a better sink than that).
- **Powder in the gaps is the largest risk.** If powder fills the plate and block gaps, M50 needs 227 W at the build start (more than
  the 150 W installed) and the coupling face reaches 74 °C at the build end. That is why the plate now carries a rim wiper. Use a samarium-cobalt pot
  magnet, or a 3–5 mm G10 washer under the striker, for margin.
- **The heat-up has to be capped.** Full power takes S25's block to 242 °C, at its cutoff, by the time the plate reaches 200 °C.
  The supervisor's PID runs on the plate's control thermocouple with its output limited by a block ceiling of ~225 °C.
- **Heat into the chamber:** 42–93 W at the build start, mostly through the floor, so a long build warms the chamber. With the floor
  edge at 60 °C the heater power drops by ~17 %.
- **Tier B (500 °C, reserved):** M50 needs 235 W with a water-cooled 316L head and flange; seals stay ≤ 159 °C. But the 6061 block
  reaches 520 °C, too near its ~580 °C solidus, so **Tier B needs a steel or ceramic heater block**, and plates need ≥ 0.3 mm cold
  clearance (0.20 mm runs at −61 µm). High-temperature cartridges: McMaster 3618K422 (120 V, 1/4 × 1-1/2 in., 100 W, 1,400 °F,
  $95.22). Coolant flow interlock: AutomationDirect FSD75-AP-6H ($228).
- **Update 2026-11-19 ([`preheat-and-plates.md`](preheat-and-plates.md)):** with 6061's mean expansion to 500 °C (not the
  20–100 °C value used here), the M50 plate closes ≥ 281 µm and needs ≥ 0.31 mm cold; L75 needs ~0.45 mm. For Al powders at 500 °C
  that means a graphite or ceramic-fibre hot seal over that gap, or an Al insert in a Ti-6Al-4V or 17-4 PH carrier ring. The same
  note sets out which alloys and uses would justify Tier B at all. At 200 °C, today's clearances leave 49 / 52 / 58 µm hot.

**Control and interlocks:**
- 24 V heater supply Mean Well LRS-350-24 ($34.81), switched by a Crydom D1D12 DC solid-state relay ($85.22; 12 A, and L75 draws
  10.4 A, so give it a heat sink or use the 20 A D1D20). PID in the supervisor through the MAX31856 boards already in BOM line C5.
- **Independent over-temperature limit:** DwyerOmega CN708 ($204.60; type K, 16 A relay, manual reset) on each module's limit
  thermocouple, opening the heater supply. The 240 °C thermal cutoff in the block is the last line.
- **Door interlock:** the guard lock stays locked while the plate is above 50 °C, as well as while lasing or off atmosphere. The
  supervisor holds it from the control thermocouple. A second, hardware channel needs a second relay: the two-relay CNI32-AL-DC
  ($442.57) lists a 56-week lead time; a bimetal 50 °C thermostat (Sensata-Airpax 67F series; DigiKey lists the 67F050, normally
  open, $8.33) is the cheap route, in its normally closed version so that a broken wire keeps the door locked.
- The heater runs only when O₂ is below the set point under argon.
- Preheat temperature and time-at-temperature go into the dataset as recipe variables (requirements-later.md §1).

## 2. Swappable build-plate sizes: build modules

| Module | Bore (honed) | Plate, cold clearance | Cylinder blank (McMaster) | Heaters | Steady at 200 °C (FEA) | Powder, 15 mm build | Reservoir |
|---|---|---|---|---|---|---|---|
| S25 | 25.4 | Ø25.2, 0.10 mm | 89495K18, 1-1/4 × 0.188 in. 316, $66.07 / 6 in. | 2 × 50 W | 30–45 W | 18 g (12 cm³) | S, 38 cm³ |
| M50 | 50.8 | Ø50.5, 0.15 mm | 11119N55, 2-1/4 × 1/4 in. 316, $144.98 / ft | 3 × 50 W | 52–73 W | 72 g (49 cm³) | M, 97 cm³ (L for > 29 mm) |
| L75 | 76.2 | Ø75.8, 0.20 mm | 89495K4, 3-1/2 × 3/8 in. 316 (turn OD to 82.6), $188.68 / 6 in. | 5 × 50 W | 72–98 W | 163 g (111 cm³) | L, 233 cm³ |

Powder at 30 µm layers, 1.8 dose factor, AlSi10Mg, as in `requirements_budgets.py`. Every blank is bored and honed to H7 with a 3 mm wall.

**One port, one coupling:**
- **Floor port Ø96.** Each module's spigot (turned from a 4 in. 316 bar, McMaster 9260K5, $266.77 for 5 in.) fills it flush with
  the floor, 0.10 mm radial clearance, and seals with a radial FKM O-ring, **2-238** (groove Ø90.2; ID 88.5 mm, 2 % stretch). A
  Ø6 dowel and a diamond pin in the floor's underside locate the module through two lugs on its flange; the loose spigot fit keeps
  a hot spigot from binding in the aluminium port. The O-ring row in
  `options-mcmaster.csv` is the 2-240 (9464K367), one size too large; swap it for 2-238 in the same FKM family.
- **Flange and screws.** A Ø100 flange with two tabs (cut from 316 plate: the 4 in. bar is too small for it) pulls up against the
  floor's underside with two captive M6 knurled screws (McMaster 95966A705, 18-8) into stainless helical inserts (91732A782).
  **Round 6 (2026-11-25): zero-point clamps instead** ([`hot-swap.md`](hot-swap.md) §3.2a).
  - **Machine side:** two SCHUNK NSE-HT mini 88-20 V1 (ID 1460874) hang from the floor at (100, 40) and (−102, −26).
  - **Module side:** each module carries two 6061 arms, bolted under two new flange ears at 50° and 135°. Each arm holds a SCHUNK
    SPC-HT mini 20 pin (ID 1393006) up into a module. The arms are the same for S25, M50 and L75.
  - **Release:** 6 bar opens both, and springs hold the module with the air off.
  - **Locating:** the dowel and diamond pin still locate it.
  - **The captive M6 are removed.** The tabs and the two floor inserts stay as a hand fallback.
- **Z coupling.** The hollow rod ends in a 416 stainless striker that sits on a pot magnet in the Z arm (McMaster 5679K95: Ø25 × 7 mm,
  44 lbf). The bore centres the piston and the magnet only has to pull it down, so it works as a floating joint with no backlash in
  the pull direction. MuJoCo puts the piston's holding force at 3.4 N against a 196 N magnet.
- **Bottom flange** carries a double FKM O-ring rod gland (2-114, McMaster 9464K982) and a front handle.

**Layout changes this forced** (all checked by the sweeps):
- **The chamber is 40 mm deeper (190 mm inside).** A ±50 mm dose line for Ø75 ran into the recoater carriage, nut and screw on the
  back wall. The chamber is now ~6.4 L instead of 5.0 L.
- **The blade holder is 18 × 31 mm (was 18 × 19).** The Ø75 blade is 104 mm long, so the holder cantilevers ~106 mm instead of
  66 mm. Deflection goes as L³/h³, so the deeper holder keeps the tip near the 3.4 µm the earlier FEA found. The dose chute now ends
  37 mm above the floor so the holder passes under it. The recoater FEA (case 4 in `analysis/fea/fea.py`) has not been re-run on
  this holder.
- **Cross-flow.** The inlet slot is 120 × 8 mm and the outlet slot 124 × 8 mm. The outlet plenum is now flat (16 mm) where the module
  passes under it, with a deeper boot at the right end for the KF-25 port. At 2 m/s the blower must move ~115 L/min for Ø75
  (requirements-later.md §2).
- **Overflow** moved to x = 90–110 mm, a 104 mm slot over a KF-40 jar with a 90 mm half nipple (~120 cm³).
  - **Round 5 (2026-11-23):** a 45 mm, 2 in. cup (~65 cm³) on an MKS toggle clamp, so it slides straight out to the front.
  - **Round 6 (2026-11-25):** the outlet and jar moved to the slot's front end, (94, −46), so the right-hand zero-point module fits
    behind it. The joint is at z −82, and the cup is 2.5 in. × 0.065 in. 316L down to z −129: ~104 cm³, ~22 mm of L75 build.
  - **The jar has a robot grip fin:** an I-section level with the module's grip block, 100 mm right of it.
  - **Caveat:** the funnel's pocket now slopes only 13° to that outlet, so the slot's back end won't drain by gravity alone
    ([`hot-swap.md`](hot-swap.md) §3.2a lists the options).
  - **2026-12-06 ([`powder-recovery.md`](powder-recovery.md)): the funnel, the port, the jar and its clamp are gone.** The slot is
    20 × 144 mm (y −66 to 78), the length of the recoater's brush cartridge, and opens straight into a 316L bin (260 cm³, 221 cm³
    usable) sealed to the floor's underside by a 2-047 face O-ring in its own flange. The bin stands on four eccentric lobes on two
    shafts; half a turn of the crank on each shaft's front end drops it 3 mm, and it slides out to the front over the shafts. Its
    grip block is under the chamber's front edge. A 15 mm build sends 24 cm³ (Ø50) or 55 cm³ (Ø75) to it, so it holds 136 mm of
    Ø50 build or 61 mm of Ø75 build; the jar held 64 and 29 mm. Nothing below the floor plate is shared between alloys.
- **Z stage.** It hangs lower: the heated stack plus the rod's travel (−42 to +8 mm) put the arm 181 mm below the powder plane at
  the bottom of a build. The process module's base plate gets a window for the arm, actuator and folded servo, and a slot to the
  front edge for the module's rod end. **Round 6 (2026-11-25):** the servo folds to the back of the actuator.
  - **Servo:** at (0, 130), connector block to −x, on a 60 mm wide bracket and 2:1 belt housing that runs back to y 160. The base
    plate's window now reaches y 166.
  - **Z flange:** x −45..48. Its left screw pair moved from x −33 to x −37, so the heads come down past the bracket (A2.36).
  - **Why:** the right-hand zero-point module hangs where the servo was. **The machine is still 564 mm tall** (581.2 mm since the real levelling mounts went in, 2026-11-19: [`fasteners.md`](fasteners.md)).

**Swapping a module** (by hand, between campaigns, with the chamber at atmosphere):

![Module swap](cad/img/modules/module-swap.gif)

1. Plate out (§4), piston to z_p = 0, a clamp-on collar (McMaster 6435K35) on the rod under the bottom flange.
2. Undo the two thumb screws. The Z arm drops 45 mm: the magnet lets go, because the collar holds the piston. (Since round 6: release
   air on instead of the screws; the zero-point modules open, [`hot-swap.md`](hot-swap.md) §3.2a.)
3. Lower the module 40 mm so the spigot clears the port and passes under the outlet plenum, slide it 170 mm forward, raise it
   18 mm under the door hinges, 20 mm further forward, 12 mm more, and out over the guard sill. Unplug its M12 power and type K plugs.

The interference sweep runs this whole path (400 mm) for every module; it is clear. Keeping a build inert during a swap
(requirements-later.md §4, route 2) is not supported: the module leaves through the floor, so the port opens to air.

### 2.1 B3, the tensile-bar module: by the robot, and by hand as the fallback (D8, 2026-12-09)

Until D8 a person swapped B3 between campaigns with the two zero-point clamps unbolted, and took its plate out by hand
([`tensile-bars.md`](tensile-bars.md)). Sterling asked for robot handling ([`decisions.md`](decisions.md), D8 item 2). What changed:

- **The clamps hang 44 mm lower.** Their pin faces are at z −165 (were −121) and their plates' tops at −135. B3's body
  (x ±66.3, its gland plate's bottom at −86) drops its 40 mm out of the port and passes 9 mm over them, the heads of its
  gland-plate screws 5 mm (at 39 mm lower they touched the left plate in the robot's audit). Every module's arms
  hang 44 mm deeper to reach the clamps; nothing else under the floor moved but the two release-air tubes, which run down
  to the fittings.
- **B3 has two zero-point arms of its own.** Each is a 16 × 16 6061 hanger screwed under the gland plate (2 × M5) at
  (46, 14) and (−46, −14), clear of the plate's ten M4 heads and 4–5 mm from the clamps' bodies, with an 8 mm plate out to
  the same SPC-HT mini 20 pin as the round modules. The clamps hold B3 as they hold every module, so its four port screws
  are gone. The 3.53 mm cord wants about 1.4 kN for its full 25 % squeeze. The clamps' springs pull 2 × 0.5 kN, which
  squeezes it about 20 % (the force goes as the squeeze to the 1.5 power): enough to seal for the pump-down. The
  pump-down's air load on the port (about 1.2 kN) then closes the flange onto the ceiling, and the clamps take up the
  slack. After the backfill the locked clamps hold it there; if they let it back, the cord sits at about 20 %, still
  sealed against the +5–20 mbar of argon. The arms then carry up to about 0.7 kN each, about 145 MPa at the 8 mm
  plate's root (6061-T6 yields at 276 MPa). The turbo port stays unconnected, as on the round modules: 2 × 2.5 kN would
  overload these arms too. Check the first B3 swap with the rate-of-rise test (seals.md §7) before its build.
- **B3's plate lifts straight out.** A Ø12 × 7 pull stud under it has a neck 0.6 mm deep, and four ball-nose spring
  plungers in the heater block (McMaster 85015A47, the blade cartridge's: M6 × 1, Ø3.5 ball, 1 mm travel, 9–13 N; at 45°,
  clear of the six heaters, the thermocouples and the standoffs) hold it down by its neck. Lifting, the stud pushes each
  ball 0.55 mm back into its body; the robot pulls it through at about 50–60 N. (The first drawing had a 1.5 mm neck, more
  than a plunger's travel; the robot's audit caught it.) There is no twist: a plate in a rectangular bore can't take one.
  The control thermocouple stops 1.2 mm under the stud's socket, 8.5 mm below the plate (was 5). The plungers' 18-8
  springs run at the plate's 200 °C: check their force after the first hot builds.
- **The B3 plate fingers.** The 2F-85 reaches in through the front door, so its fingers close across the approach, along
  x: across B3's 112 mm length, past the plate fingers' 77 mm. (Across its 51 mm they would have to close along y, the
  approach direction.) A second pair of caps, in a second fork stand on the MiR, carries the same cranked blades 21 mm
  outboard of the pads. Their lips then span 34–119 mm over the gripper's stroke: open at 118 mm over the plate's ends,
  closed at 109.1 mm in its rim groove. No tool changer: the arm swaps caps at the stands, as it does now
  ([`analysis/robot/eoat.py`](analysis/robot/eoat.py)).

**By the robot** (`ops.py`'s `plate_drawbar` and `module_swap` on B3; results in [`robot-ops.md`](robot-ops.md)):
1. Plate: chamber door open, piston at +8 (the rim groove at z 1–4), B3 plate fingers on. In over the sill, the lips at
   the plate's two ends, close to 109.1 mm, lift 20 mm through the detent, out through the door. The new plate goes in
   the same way back and is pushed down through the detent (about 50–60 N).
2. Module: release air on (both clamps open), the Z arm drops 45 mm off the rod end. The stock pads take the handle's grip
   block and carry B3 along its path: down 40 mm past the clamps, 1 mm to +x (clear of the outlet plenum's KF-25 flange),
   158 mm forward, up to −23, 32 mm forward, up to +4 and out over the guard sill. The next B3 goes in the same way back,
   and the release air goes off.

**By hand** (the fallback, with the chamber at atmosphere):
1. Plate: open the chamber door, piston to +8. A plate lifter (a bar with two hooks 109 mm apart at their tips, which
   take the rim groove at the plate's ends) lifts it straight up through the detent, about 50–60 N. The plate is 154 g and
   at up to 200 °C after a build: wait for the door interlock's temperature, or wear heat-resistant gloves.
2. Module: release air on, then lower B3 40 mm, move it 1 mm to the right and take it out along the same path as the robot.
   Its two arms hang 87 mm under it: set it down on a stand that takes the gland plate, not on the arms. Unplug its M12
   power and type K plugs.
3. With no release air (a fault): the clamps don't open by hand. Unbolt the two clamp assemblies as before D8 (each
   plate's two posts come off their M6 studs; each release-air tube pulls out of its push-in elbow); B3 then drops with
   the clamps on its pins.

**What a changeover still needs a person for.** The port insert that the round modules seal in is four M4 screws from below
into the rebate's ceiling. Going from round modules to B3, a person takes it out (and fits it again going back); B3's plug
fills the port by itself. Within a campaign the robot swaps a B3 for a B3, or a round module for a round one. Making the
insert ride on each round module would make the changeover a robot job too; not designed.

## 3. Swappable hoppers: metering base + reservoirs

![Reservoirs](cad/img/modules/reservoirs.png)

- **Metering base (fixed):** a 6061 block on the lid with a fluted roller along Y over the full 100 mm dose line, its own PTFE
  V-ring shaft seal and NEMA 17 stepper. The dovetail dock, the NFC antenna and the docked sensor are on top.
- **Reservoirs:** 304 stainless wedge (plane-flow) hoppers with 35° walls over an 8 mm slot, from 0.036 in. sheet (McMaster 8983K56).
  The outlet slot sets the dose length for the module it serves: 45 / 70 / 95 mm. Every reservoir slides out to the front on the same
  dovetail, and every handle sits at z = 258 mm, so one gripper pose fits all three.

| Reservoir | Inside (x × y × z, mm) | Volume | Outlet | Covers |
|---|---|---|---|---|
| S | 26 × 46 × 36 | 38 cm³ | 45 mm | the full 40 mm stroke on Ø25 (33 cm³) |
| M | 26 × 72 × 56 | 97 cm³ | 70 mm | 29 mm on Ø50 |
| L | 48 × 110 × 56 | 233 cm³ | 95 mm | 32 mm on Ø75, or 71 mm (the full stroke) on Ø50 |

- **Shutter:** a spring-closed slide under the slot (McMaster 8969T3 316 springs), opened by a cam on the dock as the reservoir slides
  home, so a reservoir comes off full without spilling. Ball-plunger detents (85015A47) locate it.
- **Identity:** an on-metal NTAG213 tag on each reservoir (atlasRFIDstore 3001300, $2.30) carries alloy, lot and tare, read by a
  PN532 reader in the dock face (Adafruit 364, $39.95). An industrial alternative is the ifm DTI410 head (price on quote).
- **Weighing:** a 3 kg single-point load cell under the dock rails (Laumas ALLUE3, AutomationDirect, $122) on a NAU7802 24-bit ADC
  (SparkFun SEN-15242, $5.95), for inventory and a short-feed alarm. It cannot resolve one 0.04–0.33 g dose; as in requirements-later.md
  §3, dose mass is calibrated against roller turns for each powder, and the overflow bin is weighed after each build to close the
  mass balance.
- **≥ 500 cm³:** a blanked KF-16 port on the metering base's side is kept for a reservoir beside the chamber with an auger. Not modelled
  further. Under the beam tube there is no height for a taller reservoir.

### 3.1 From the atomizer's collection pot to a reservoir, and back from the bin: a robot station (decided 2026-12-09)

On 2026-12-09 Sterling decided that a robot, not a person, does this step ([`decisions.md`](decisions.md) item 17). This
section designs the station: where it is, which robots, each step with its actor, grip, gas and record, the checks before
buying, and its cost against the hand kit. It is a design on paper. The station has no CAD model and no robot job yet; the
two printer-end jobs it hands over to (the reservoir onto the dock, the bin off its cranks) are planned in
[`robot-ops.md`](robot-ops.md) and were re-run on 2026-12-09. Prices are estimates without quotes, rounded to $500. The hand
procedure of 2026-12-06 stays at the end of the section as the fallback.

**The atomizer's end** ([PR 331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331), merged as `e633e9f`:
[`atomizer-collection-cup/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/e633e9f/atomizer-collection-cup/README.md)):

- The collection cup splits at a 3 in tri-clamp. Its lower half is a welded 316L pot (a ferrule, 136 mm of 3 in tube and an end
  cap) holding a loose 304 catch puck and a full-length 304 liner, with 460 cm³ of usable volume inside the liner. With puck and
  liner it weighs about 2.0 kg (estimated from PR 331's sizes); with powder, its plain cap (B27) and the clamp, up to about 2.9 kg.
- The pot comes off after every run with its full 72.9 mm opening; B27 *"carries the pot to the glovebox or bench under argon"*.
  How it comes off by robot is byu-vcl's part of the atomizer cell (PR 318), which so far plans AMAZEMET's stock container,
  not this pot.

**The printer's end** (this folder): reservoirs of 38 / 97 / 233 cm³ (S / M / L), filled through the opening under an O-ring
lid held by two M3 screws, with a sprung shutter under the outlet and an NFC tag (alloy, lot, tare); every handle at z 258 mm;
the overflow bin (190 × 53 × 88 mm with its rails and grip block) on two cranks under the floor.

**What this step has to do** for the specification in [`powder-spec.md`](powder-spec.md): sieve at 63 µm (after a No. 60
scalp) in argon; send a sample of each run out for size, oxygen and hydrogen before it is blended, since each run must meet
the specification on its own (NASA-STD-6030 Table 9 f); blend the runs that make one lot; measure each lot's flow and its
apparent and tap density in the box, so the powder goes back to the lot, and send out its SEM sample; fill reservoirs from a
released lot only; write the lot record; and on the way back, re-sieve the bin's powder into its own lot as reused. (Until
2026-12-09 this sent one sample a lot for size and oxygen, and checked flow and density on the first lot of each alloy
only; the per-run check, hydrogen and flow on every lot are PR 340's, folded into `powder-spec.md` §8.)

#### Where, and which robots

**An argon glovebox with a small arm inside, loaded through a robot-operated antechamber by the lab's mobile arm.** Three
ways were weighed:

| Way | For | Against | Verdict |
|---|---|---|---|
| **A. Glovebox with an arm inside** | one arm handles the step's dozen differently shaped parts (the pot's clamp and cap, the loose puck and liner, the screens, a funnel, the reservoir's lid screws, the bin's cap); the hand procedure's steps map onto it one for one; the glove ports stay, for service and the fallback | an arm in argon brings grease, heat and particles into the box; a larger box; the arm is serviced through the gloves or by opening the box | **chosen** |
| B. Sealed transfer, no glovebox (docking valves and a closed powder line, as AM sieving stations do) | no box | the pot's puck and liner are loose and fall out when it is tipped; a run gives tens of grams, and a closed line holds up more powder in its corners than a run makes (PR 175, on the Russell AMPro Lab); the reservoir fills through a lid opening, not a valve | rejected |
| C. Glovebox with fixtures only and the arm outside ([PR 185](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/185)'s recommendation for the powder doser) | no arm in argon | a single-purpose fixture for every step, each a design of its own; PR 185's job (dosing into vials) is one motion, this one is twelve | rejected for this job |

PR 185's reasons for keeping arms out of the box (outgassing, gearbox particles, heat in the purifier's loop, service that
breaks the atmosphere) are real; they become check 5 below rather than a reason to choose C.

- **Outside: the lab's mobile unit**, a UR12e with a Robotiq 2F-85 and a RealSense D405 on a MiR250 (byu-vcl PR 318; the same
  unit [`robot-ops.md`](robot-ops.md) plans every printer job on). It carries the capped pot from the atomizer to the station,
  a filled reservoir from the station to the printer's dock (job `reservoir`), and the capped bin back (job `overflow_bin`). At
  the station it loads and unloads the antechamber's tray. Before it reaches for anything it docks its grounding shoes on the
  station's floor plate, as byu-vcl's MiRs do at every parking spot.
- **Inside: a UR3e** (3 kg payload, 500 mm reach) with a second 2F-85, on a pedestal in the box. It runs the same software as
  the UR12e, and its wrist turns without limit, so it unscrews the clamp's wing nut by turning, as byu-vcl's arm 1 does. Its
  control box, power supply and PC stay outside, with one cable through a feedthrough. Everything it lifts is under 1 kg
  except the pot, which the slide and the cradle move instead.

**The station inside the box** (on a bonded stainless deck; motors, the ultrasonic generator and the controller outside the
box or rated for the dust):

| # | Fixture | What it does |
|---|---|---|
| F1 | Antechamber, robot-operated and heated | powered outer and inner doors, a slide tray with nests (pot, bin, reservoir, pan, sample vial), its own evacuate-and-refill cycle (three times, below 1 mbar, refilled with argon), and heaters for drying (check 3) |
| F2 | Tipping cradle | takes the pot from the slide in a V-clamp on its tube, turns it 135° over F3, and back; a load cell under it weighs the pot |
| F3 | Grate and transfer cup | a 10 mm grate catches the puck and the liner; the powder falls through into a transfer cup on a stand below it, which the arm pours into F4's hopper. (The first layout had the hopper under the grate, which stacked the pot, the grate and the doser in one column and put the pot's top out of the UR3e's reach: `analysis/robot/station_reach.py`, 2026-12-09) |
| F4 | Feeder: the lab's powder doser | its auger meters 1–5 g/min onto F5, PR 175's "doser as the feeder"; a servo flap sends its outlet either to F5 or to a reservoir's funnel on F6. One auger cartridge per alloy |
| F5 | Fed screen | a 3 in No. 60 scalp over a 63 µm (No. 230) screen, low-frequency vibration to move the powder and ultrasonic deblinding at 35–36 kHz on the mesh (PR 175); what passes falls into the run's jar on F6. One screen set per alloy family |
| F6 | Balance | 0.01 g, at least 3 kg capacity, one nest that takes the lot jar or a reservoir |
| F7 | Reservoir nests and NFC writer | two docks' dovetails, bonded: one on F6 under the doser's outlet, where the reservoir is filled and weighed, and one at the front left with the writer under it, where its lid comes off and goes back on |
| F8 | Racks | the pot's cap and clamp, the funnels, the lot jars (316 cans with a lid the gripper twists), the oversize, fines and scrap jars, the drying pan, a natural-fiber brush, an electric screwdriver for the M3 lid screws, sample vials |
| F9 | The box's own analyzers and purifier | O₂ and H₂O below 1 ppm; the station waits on them |
| F10 | Ultrasonic sieve (200 mm, to 25 µm), only if lots fail the fines cap routinely | a lot that fails goes to development builds ([`powder-spec.md`](powder-spec.md) §5); about $8,500, not bought until then. Until 2026-12-09 this was a 20 µm sonic sifter for any lot that failed |
| F11 | Flow and density kit | Hall and Carney funnels, an apparent-density cup and a tap density tester on the deck ([`powder-spec.md`](powder-spec.md) §8, BOM line P4); each lot's 50 g samples go back to its jar. Used through the gloves at first: no robot job is designed for it |

#### The steps

| # | Step | Who | Grip | Powder is in | Gas | Record (the station writes it) |
|---|---|---|---|---|---|---|
| 1 | At the atomizer, after the bottom thermocouple reads below 60 °C: pot off, B27 and its clamp on | the atomizer's arms (byu-vcl's part) or the UR12e | the pot's 76.2 mm tube under the ferrule, whose 90.9 mm flange rests on the fingers (form-fit; it fits the 2F-85's 85 mm stroke, the flange doesn't) | the capped pot | the tower's argon | heat id (the atomizer's run id), time |
| 2 | Pot to the station; outer door opens; pot into the tray's nest; door shuts; three evacuate-and-refill cycles | UR12e, F1 | as 1 | the capped pot | argon inside; the antechamber goes from air to argon | time in |
| 3 | Inner door opens; the slide brings the pot to the cradle, which clamps and weighs it | F1, F2 | the cradle's V-clamp on the tube | the capped pot | box argon | gross mass |
| 4 | Wing nut off (about two turns of the wrist), clamp opened and racked, cap lifted and racked | UR3e | fingertips on the wing nut's wings, then on the clamp's half, then on the cap's rim | the open pot | box argon | – |
| 5 | Cradle tips the pot over the grate; the powder falls into the transfer cup, the puck and liner onto the grate | F2, F3 | – | the transfer cup | box argon | – |
| 6 | Liner and puck picked off the grate, tapped on a bonded anvil over it, put back in the pot; pot righted, capped, clamped and sent out | UR3e, F2, F1, then UR12e | across the liner's and the puck's outside diameters | – | – | pot net = gross − tare |
| 7 | The cup poured into the doser's hopper; the doser meters it onto the screen; what passes falls into the run's jar on the balance | UR3e, F4, F5, F6 | across the cup's outside diameter, from the side | the run's jar | box argon | mass passed |
| 8 | Each screen's retained powder tipped into the oversize jar (back to the atomizer's charge) | UR3e | a tab on each screen ring | the oversize jar | box argon | oversize mass |
| 9 | About 5 g of the run scooped into a sample vial, which leaves through the antechamber for the outside lab (size by laser diffraction, the < 20 µm cap included; O and H by inert-gas fusion); the run's jar closed and racked until its results pass | UR3e, F1 | the vial's cap; the jar from the side | the run's jar (on hold) | box argon | sample id, then the results |
| 10 | Steps 1–9 again for each run the lot needs; the runs that passed tipped into one lot jar, closed and turned end over end in the cradle to blend it, once; the lot's flow and apparent and tap density measured on F11 (the powder goes back) and an SEM sample sent out; the lot released when these are recorded | UR3e, F2, F11, F1 | the jar's lid knob, the jar in the cradle | the lot jar | box argon | heats in the lot, blend time, flow, densities, SEM sample id |
| 11 | An empty reservoir in through the antechamber onto F7's front nest; lid screws out, lid racked; the reservoir onto F6's nest under the doser's outlet; the lot jar tipped into the doser's hopper; the doser fills the reservoir by mass to 80 % (41 / 104 / 251 g of AlSi10Mg for S / M / L); the reservoir back to F7, lid on, screws in | UR12e, F1, UR3e, F4, F6 | the reservoir's handle (the one the printer's robot uses); the screwdriver's grip block | the reservoir | box argon | reservoir id, tare, net |
| 12 | The tag written (alloy, lot, tare, net, date); the reservoir out through the antechamber, to the printer's dock (operation U1, job `reservoir`); the dock reads the tag and weighs it | F7, F1, UR12e | the handle | the docked reservoir | argon behind the lid's O-ring and the shutter during the trip; then the chamber's vacuum-argon cycles (U2) | dock: tag, mass, minutes out of the box |
| 13 | **The way back.** After the build and the brush pass (U4) the bin comes off its cranks (job `overflow_bin`), is capped, and goes to the station | UR12e | the bin's grip block | the capped bin | air above the powder (the chamber was vented to open its door) | bin gross − tare = the build's overflow |
| 14 | In the box the bin is uncapped and emptied onto the drying pan; the pan goes into the antechamber and is dried under vacuum (check 3), then comes back | UR3e, F1 | the bin's grip block; the pan's handle | the pan | vacuum, then argon | drying time and temperature |
| 15 | The pan tipped into the hopper; steps 7–8 into the same lot's jar, which counts one more reuse (`-R1`, `-R2`, …); the bin brushed out and sent back to its kit | UR3e, F4, F5 | the pan's handle | the lot jar | box argon | reused mass, reuse count, oversize |

Steps 9 and 10 were reordered on 2026-12-09 so that each run is checked before it is blended. The station's reach check of
the same day solved the same grasps under the old numbering (the jar off the balance and into the cradle as step 9, the vial
into the antechamber's tray as step 10).

**Inerting** is the antechamber's cycle for everything that comes in, the purifier for the box, and the chamber's own cycles for
a docked reservoir. The reservoir travels without the hand procedure's transfer can: it is closed by its lid's O-ring and its
shutter, and the MiR drives straight to the dock. If the first moisture checks show that its powder picks up water on the way,
the can comes back, with a lid the UR12e can twist.

**Drying.** Powder that has only seen argon (tower, capped pot, box) is not dried. Powder that has seen air (the bin's, or
bought powder) is dried in the pan in the heated antechamber, pumped down slowly so the powder is not lifted, and never in a
reservoir or a bin, whose rings, springs and tags nobody has rated for the heat.

**Cross-contamination.** Per alloy: the doser's auger cartridge and hopper, the lot jars, the funnel, the reservoirs, the bin,
the brush cartridge. Per alloy family (aluminum with copper oxide is a thermite pair, as byu-vcl notes): the screens. Shared and
cleaned by the arm between alloys: the grate, the cradle, the balance nest, the deck, brushed and then checked by the arm's
camera against a white card.

#### What changes in the four checks, and one more

1. **The antechamber** (was "the airlock"). It now has to be robot-operated as well as big enough: powered doors and a slide,
   at a height the UR12e reaches from the MiR (byu-vcl puts its fixtures on a 150 mm shelf over the cabinet top, at about
   930 mm), and wide enough for the capped pot (about 125 mm across and 190 mm tall), the bin and the L reservoir. A Ø150 ×
   300 mm mini antechamber, like byu-vcl's tray K box, passes all three on paper.
2. **EHS** ([`safety.md`](safety.md)): EHS has approved the lab's aluminum work ([`decisions.md`](decisions.md) item 5,
   2026-12-09), so the check is now whether that approval covers a station that runs unattended. The dust hazard analysis
   (NFPA 660 Chapter 7; NFPA 652 and 484 are part of NFPA 660 since 2024) covers the box with its fines, oversize and scrap jars; the ultrasonic generator and the doser's motor in argon; the bin's trip
   capped in air; the MiR's bonding at the station; the arm's grease in the box.
3. **Drying.** The heated antechamber's temperature and vacuum, and the first moisture measurements on the bin's powder and
   on a reservoir after its trip, set the drying recipe. Without heat in the antechamber, the bin's powder is scrapped.
4. **Yield.** Unchanged and now pressing: PR 175 estimates that about 17 % of an aluminum run passes 63 µm, so a 172 g
   charge gives about 29 g in the cut and one 15 mm build on Ø50 (about 80 g) needs about three runs, blended into one lot.
5. **The arm in argon** (new). Whether Universal Robots supports a UR3e in a box at below 1 ppm O₂ and H₂O, with which
   grease, and how much heat it puts into the purifier's loop. PR 185 found the subject "essentially unpublished".

#### Cost, against the hand kit

| Part | Estimate |
|---|---|
| Glovebox, argon, purifier and analyzers, four glove ports, about 1.8 m long | $35,000–60,000 |
| Antechamber with powered doors, a slide tray and heaters | $15,000–35,000 |
| UR3e with a 2F-85, its feedthrough and grease change | $30,000–40,000 |
| Fed screen: the doser as feeder, the 63 µm screen with ultrasonic deblinding, the No. 60 scalp (PR 175: $10,000–30,000) | $10,000–30,000 |
| Balance, NFC writer, cradle, grate and hopper, nests, racks, bonded deck | $5,000–15,000 |
| Lot jars, sample vials, funnels, caps for the bins, the screwdriver | $1,000–3,000 |
| Station controller, interlocks and integration | $5,000–15,000 |
| **Total** | **about $100,000–200,000** |

Against [`bom.csv`](bom.csv) line P2, the hand kit, at about $500–2,000, and line P1, the glovebox without a purifier, at about
$1,500–4,500. Most of the difference is the inert box with a robot-operated antechamber and the arm inside it. The station is lab
equipment shared with the atomizer, so `bom.csv` carries it as line P3 at quantity 0, an option outside the printer's total.
A lot that fails its fines cap goes to development builds; an ultrasonic sieve (about $8,500) comes only if failures become
routine ([`powder-spec.md`](powder-spec.md) §5). The lot checks, a flow and density kit ($4,000–6,000 once) and about $500 a
lot at outside labs, are line P4, also at quantity 0. The mobile unit outside is the lab's already
(byu-vcl PR 318) and is not counted.

**The UR3e's grasps, checked (2026-12-09).** [`analysis/robot/station_reach.py`](analysis/robot/station_reach.py) lays out
the box (1200 × 760 × 900 mm inside) with F1–F8 as boxes of their sizes and the UR3e on a 300 mm pedestal at (100, 150), and
solves every grasp of steps 4–15 above, 26 of them, with the UR3e's closed-form inverse kinematics (all eight branches). A pose
passes when the arm's links are at least 5 mm from everything, the gripper at least 5 mm from everything but what it holds, and
each joint is within 80 % of its torque maximum (54, 54, 28, 9, 9 and 9 N·m,
[Universal Robots](https://www.universal-robots.com/articles/ur/robot-care-maintenance/max-joint-torques-cb3-and-e-series/))
with the part, the 2F-85 and its camera; the approach pose 60 mm back along the tool is solved on the same branch. **All 26
pass** ([report](analysis/out/robot/station_reach.md)). Nine needed the grasp turned about the vertical or about the closing
axis, which the report's "Grasp used" column records. The heaviest load is the overflow bin coming off the tray, at 45 % of the
elbow's maximum with 1.0 kg; the closest calls are the bin held upside down over the drying pan (7.1 mm), the No. 230 screen
(8.1 mm) and the pan tipped over the grate (9.0 mm). The first layout (the hopper under the grate, one reservoir nest, every
grasp as drawn) passed 16 of 25.

![The UR3e at four of the 26 grasps: the wing nut, the cup tipped into the hopper, the lid screw driven from above, and the bin emptied over the drying pan. The orange dot is the grasp point.](analysis/out/robot/station_reach.png)

**What that check leaves out:** the paths between poses (only the poses and their approaches are solved), the held part
against the fixtures (the gripper is checked, the part in it is not), the screwdriver's reaction torque, and the UR12e at the
antechamber's outer door. Those need a CAD cell of the station (the box, F1–F8, the two arms) and jobs like the ones
[`robot-ops.md`](robot-ops.md) runs on the printer. byu-vcl's atomizer cell would hand over the capped pot at step 1; its
plan still sieves in air and uses AMAZEMET's stock container.

#### Fallback: by hand in the glovebox (defined 2026-12-06)

If the station is not built, or is down, a person does steps 1–15 in a glovebox with the kit on line P2. The differences: the
pot is carried by hand and emptied onto the alloy's pan, where the puck and liner are picked out; the lab's sieve stack is
used by hand in the box, 10–20 g at a time with the cover on (PR 175's stack was bought as 8 in: cover, No. 60, No. 230 and
pan, with a No. 325, No. 100 and No. 140 on order); the reservoir is filled through the alloy's funnel on the box's balance; the reservoir crosses
the lab in the transfer can and goes onto the dock within two minutes of the can being opened; the record is the same, written
by hand into the powder log. One kit per alloy (its reservoirs, bin, brush cartridge, funnel, scoop, two pans and its jars) is
kept in a labeled tote; the stack, the balance pan, the stand and the box floor are shared and cleaned between alloys.

## 4. Automation-friendliness

![Robot-facing state](cad/img/modules/automation-open.png)

![Plate, drawer and reservoir in sequence](cad/img/modules/automation.gif)

**Taking the plate out (route 1 of requirements-later.md §4):**
1. At the end of a build, the recoater sweeps loose powder into the overflow. Wait for the plate to cool below 50 °C (§1: 15–40 min).
   When the alloy changes, the brush cartridge then takes the blade cartridge's place and sweeps the floor into the bin
   ([`powder-recovery.md`](powder-recovery.md)).
2. Vent to atmosphere; the guard lock releases only now. The guard door slides open and the chamber door drops down.
3. The piston rises 8 mm above the floor (the axis now runs −42 to +8 mm). A heat-resistant through-beam across the bore at z = +5 mm
   confirms the plate is up: Omron E32-T61-S fibres (rated 350 °C, $547.09) and an E3NX-FA41 amplifier ($353.03).
4. A gripper takes the plate by its rim groove and turns it 60° to free the bayonet, then lifts it out. A new plate goes in the
   reverse way. The plate locates on the block's flat face and spigot, so a swap needs no re-levelling. After a swap, the layer
   camera or a touch-off confirms the plate height.

**Cleaning the chamber:**
- Internal corners are 5 mm, with 5 mm coves where the walls meet the floor. The blade path (|y| ≤ 52 mm) stays flat.
- **Lift-out liners** of 0.5 mm 316L (McMaster 2317K278) on the back and side walls take the condensate. They come out through the
  door and are washed. Each liner goes with an alloy family, like the lab's funnels and sieves.
- **Cover-slide drawer.** The cover slide sits in a drawer that pulls out of the lid's front edge, with an FKM O-ring on its front
  plate, so it is changed without lifting the lid (at atmosphere only). The slides are Ø2 in. × 3 mm fused silica (Edmund 25-250,
  $105 each at 6–25); an AR-coated 1 mm version is $315 (Edmund 11-742).
- **Vacuum.** McMaster sells one vacuum rated for metal dust: 5572N116 ($3,189.78; NEC Class II Div 1 and 2, Groups E, F, G; NFPA 484).
  It is a dry HEPA unit and needs 35 scfm of compressed air. A wet immersion separator is the safer choice for Al condensate
  (Ruwac MX200 series, recommended for aluminum; price on quote). Never compressed air (low-profile.md §3). Since 2026-12-06 the
  recoater's brush cartridge collects what is in its reach, and the vacuum is for the band along the front wall, the spill at plate
  exchange, the door's sill and seal land, and by hand at service the back band and the two ends (`powder-recovery.md` §5).

**Sensors that confirm every step**, so a supervisor, CubOS or a robot can drive the sequence and refuse a step that hasn't been confirmed:

| Step | Sensor | Part |
|---|---|---|
| plate up at the exchange height | fibre through-beam across the bore | Omron E32-T61-S + E3NX-FA41 |
| plate temperature (control, edge, limit) | 3 type K per module | McMaster 3871K606 → MAX31856 (C5) and CN708 |
| module seated | inductive, under the floor, sees the module flange | AutomationDirect PAM-AP-1H (M12, PNP), $12.50 |
| overflow bin present | inductive beside the bin's right-hand rail (it sees the rail clamped and released: `powder-recovery.md` §8) | PAM-AP-1H |
| cover-slide drawer closed | inductive on the lid's front face | PAM-AP-1H |
| reservoir docked | inductive at the back of the dock | PAM-AP-1H |
| reservoir identity and fill | NFC tag + reader; load cell | NTAG213 + PN532; Laumas ALLUE3 + NAU7802 |
| O₂, pressure, door lock | as before (README §3.6–3.7) | |

## 5. Checks

- **Interference, exact B-rep** ([`interference.md`](analysis/out/interference.md), [`variants/`](analysis/out/variants/)): 143 parts per variant,
  M50/M, L75/L and S25/S. Five states (closed; recoater at the end with the piston at its bottom stop; plate exchange with the doors
  open and the plate up 8 mm; doors open with the reservoir and drawer out; module dropped with the arm released) and 25-step sweeps of
  8 motion groups: recoater, piston (−42 to +8 mm), chamber door, guard door, reservoir, drawer, Z-arm release and the whole module
  path. **0 interferences in every state and sweep, for all three variants.** Getting there found and fixed: the dose chute and the
  recoater drive (chamber made deeper), the arm and the longer blade, the holder and the chute, the stepper and the lid screws, the
  rail and the new corner fillets, the reservoir lid, the module path against the outlet plenum and the overflow clamp, the module's
  handle against the guard sill, and (after the FEA) the first dowel positions inside the port and a flange lug against the Z mount.
- **Round 6 (2026-11-25), zero-point clamps, folded Z servo, jar at the slot's front end:** 276 parts.
  - **M50 and L75:** 0 interferences in 6 static states (incl. calibration) and 8 sweeps.
  - **Tightest new gaps on the module's path:** arms to the jar's toggle clamp 2.36 mm; flange tabs over its ring 2.48 mm.
  - **S25:** not run before the merge ([`hot-swap.md`](hot-swap.md) §3.2a).
- **Powder recovery (2026-12-06): the overflow bin on two cranks and the brush cartridge** ([`powder-recovery.md`](powder-recovery.md) §7):
  292 parts on M50, 365 with the monitoring hardware, one more with the brush cartridge (`LPBF_BRUSH=1`).
  - **Interference:** 0 in 6 states and 12 sweeps on M50, S25 and L75, each with and without the monitoring hardware, and on M50
    with the brush cartridge. Four sweeps are new: the cam lobes, each crank's half turn, the bin's way out.
  - **Tightest new gaps:** the module's path 2.69 mm from the bin's cam brackets and 9.0 mm from its grip block; the sliding bin
    1.0 mm from its brackets and 2.0 mm from the outlet plenum; the left crank 4.0 mm from the bin's grip fin.
  - **Robot and hand:** the robot's 22 jobs pass with and without the monitoring hardware, every job that existed before with its
    old figures; the bin job runs 626 frames in 34.9 s, 1.0 mm at its tightest, the elbow at 50.5 %, with 70 N at each crank's grip.
    By hand M50 gives 105 pass / 1 warn / 22 fail (99 / 1 / 23 before) and 107 / 1 / 22 with the monitoring hardware; S25 and L75
    give M50's results step for step over the ten operations the bin, the brush or the door touch ([`powder-recovery.md`](powder-recovery.md) §7).
  - **Mass:** 290.4 kg on the tray (291.1 before), process module 94.4 kg, tips at 0.68 g.
  - **Seals:** a full bin, 85 mm deep at its front end, is the deepest powder bed in the vacuum: the soft-pump start is V/S ≥ 24 s
    (16 s with the 47 mm jar), 1.4 min to 1 mbar ([`seals.md`](seals.md) §6).
  - **Not re-run:** the chamber's vacuum FEA (the funnel's load, the 104 mm slot), the gas-flow CFD (the outlet plenum is 4 mm
    shorter at its right end), MuJoCo (it skips the bin's and the cranks' motion kinds).
- **MuJoCo** ([`mujoco.md`](analysis/out/mujoco.md)): the Z-arm sweep touches nothing, and the drawer's only contact is its own slot in the lid (convex pieces fill the slot). The piston carries 0.34 kg and needs
  4.2 N peak; the Z arm 3.7 N. MuJoCo moves each group on its own joint, so in the piston sweep the arm does not follow the rod and
  the contact it reports at −42 mm is not real; the exact check, which moves them together, is clear.
- **Mass** ([`mass.md`](analysis/out/mass.md)): 264 kg on the tray (was 254), process module 81.5 kg, tips at 0.73 g.
- **Thermal FEA:** §1.

## 6. Parts and money

Fetched prices for one machine with all three modules and reservoirs (the CSVs list every part, alternative and caveat):

| Line | What | Fetched parts |
|---|---|---|
| H1 | heater stacks: 10 cartridges, 9 thermocouples and plugs, Macor, shims, cutoffs, M12 power connectors | ~$2,190 |
| H2 | heater supply, DC SSR, limit controller | $325 |
| B1 | module cylinders, spigot bar, hollow rods | $693, plus plate for the flanges, welding and honing |
| B2 | O-rings, captive screws, inserts, pot magnet, striker, collars | $163 (the captive screws came off in round 6) |
| B3 | zero-point clamps: 2 × SCHUNK NSE-HT mini 88-20 V1 ($2,680 each), 6 × SPC-HT mini 20 pins (ask SCHUNK), arms, plates, posts (round 6) | $5,360 + pins |
| B4 | release air: valve, union Y, M5 elbows, FEP tube (round 6) | ~$200 |
| R1 | reservoir sheet, detents, shutter springs | $73, plus fabrication |
| A1 | proximity sensors, fibre through-beam, NFC, load cell and ADC | $1,132 |
| A2 | liner sheet, six cover slides, metal-dust vacuum | $3,857 (the vacuum is $3,190) |

About $8,400 in parts, before machining and before Tier B. [`bom.csv`](bom.csv) carries these as lines H1–A2.

## 7. Open items

- **From the atomizer's collection pot to a reservoir: a robot station since 2026-12-09** (§3.1, [`decisions.md`](decisions.md)
  item 17): an argon glovebox with a UR3e inside, loaded through a robot-operated antechamber by the lab's MiR250 and UR12e; about
  $100,000–200,000 (BOM line P3, an option outside the printer's total). Open: the five checks at the end of §3.1 (the
  antechamber, EHS, drying, the yield, the arm in argon), and the station's CAD cell and robot jobs. The 2026-12-06 hand
  procedure (line P2) is the fallback. Nothing in either has been tried.
- **The overflow bin and the brush cartridge** (2026-12-06, [`powder-recovery.md`](powder-recovery.md) §8): every carry-over figure
  is an estimate until the tracer run; the bristle material, a cap for the bin, a detent and a clamped/released sensor for the
  cranks, and where the bed's unfused powder goes are open.
- **Heaters.** McMaster's 24 V cartridge (3714N36) lists no temperature rating and has PTFE in its lead insulation; Slice
  Engineering's 50 W lists 250 °C. The blocks run at 204–221 °C, so prefer a 400 °C-rated cartridge (E3D lists one, priced in GBP)
  or Tier B's 120 V cartridges.
- **Heat-up with the block cap** is not modelled yet, nor the wiper's own heat path or a partly powder-filled gap.
- **Thermocouples cost $149 each at McMaster.** Probes from a thermocouple vendor are likely cheaper; not fetched.
- **Thermal cutoff and SSR:** the Cantherm RT240 lists only an AC rating; check its DC breaking rating at 24 V / 10 A.
- **Pot magnet:** samarium-cobalt instead of NdFeB, or a G10 washer under the striker (§1).
- **Recoater holder:** re-run case 4 of `analysis/fea/fea.py` on the 18 × 31 holder.
- **Graphite foil and the 2-238 O-ring** are specified but not priced.
- **Hardware door-lock channel** for "plate above 50 °C" (§1).
- **Fasteners and the bottom flange** (2026-11-19, [`build-sequence.md`](build-sequence.md)): **done in [`fasteners.md`](fasteners.md).**
  Every joint is now drawn with real McMaster parts and its holes; the bottom flange is a gland plate bolted to a welded collar; the Macor standoffs are clamped rings on one
  screw each from a slotted counterbore in the piston head into an insert in the block. How the swapped parts should be held:
  [`hot-swap.md`](hot-swap.md).
- **Inert module swap** (route 2) is not possible through the floor. If it is needed, the chamber door would have to dock to the
  glovebox (route 3).
