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

### 3.1 From the atomizer's collection pot to a reservoir, and back from the bin (defined 2026-12-06)

Until 2026-12-05 nothing in this folder said how powder gets from the atomizer into a reservoir; that day's review listed ten
questions. This section answers them as one step list ([`decisions.md`](decisions.md) item 17). It is a procedure and a parts
list, not a tested one: nothing here has been tried, the prices are estimates without quotes, and four checks at the end have to
be made before the parts are bought. The first two blocks are the facts the step starts from, as recorded on 2026-12-05.

**The atomizer's end** ([PR 331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331) at `9455fd0`, not merged:
[`atomizer-collection-cup/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9455fd0/atomizer-collection-cup/README.md)):

- The collection cup splits at a 3 in tri-clamp. Its lower half is a welded 316L pot (a ferrule, 136 mm of 3 in tube and an end
  cap) holding a loose 304 catch puck and a full-length 304 liner, with 460 cm³ of usable volume inside the liner.
- The pot comes off after every run with its full 72.9 mm opening. A plain 3 in tri-clamp cap (its BOM line B27) "carries the pot
  to the glovebox or bench under argon". That is the last thing PR 331 says about the powder.

**The printer's end** (this folder):

- Reservoirs of 38 / 97 / 233 cm³ (S / M / L: 51 / 130 / 314 g of AlSi10Mg powder at the model's 1.35 g/cm³). Each fills through
  the opening under its O-ring lid (4 mm plate, two M3 screws): 16 × 22 mm on S, 16 × 48 mm on M and 38 × 86 mm on L. The shutter
  under the outlet is sprung shut when the reservoir is off the dock. The NFC tag carries alloy, lot and tare.
- Filling is one line in each of three places: operation U1's "Fill it in the glovebox (or under argon in a hood): ~80 g per 15 mm
  build; weigh, close, NFC tag" (15 min; a note, not a checked step), the README's "Cartridges are filled in the glovebox, or by the
  automated powder line" (§3.3) and its "Sieve, load and unload in an inert glovebox" (§4).
- Of the things this step needs, [`bom.csv`](bom.csv) had only the glovebox (line P1) until 2026-12-06; line P2 is now the transfer
  kit below. The sieve stack is the lab's own order (PR 175) and is not counted twice.
- The spreading and process notes assume powder sieved to 15–63 µm and dried ([`powder-spreading.md`](powder-spreading.md)), and
  [`vacuum-and-purge.md`](vacuum-and-purge.md) says water in the powder matters more to aluminium prints than the pump does.

**Who and where.** A person, in the glovebox, for the first builds. The pot, its clamp and its cap are hand parts, and "the
automated powder line" (README §3.3) stays undefined; what a robot would need is the last row of the table of answers.

**One kit per alloy**, kept together in a labeled tote: its reservoirs, its overflow bin with the bin's O-ring, its brush
cartridge, a funnel, a scoop, two pans and its jars (in-size surplus, oversize, fines). Shared between alloys: the pot with its
puck and liner (they belong to the atomizer), the sieve stack until a second one is bought, the balance pan, the reservoir stand
and the glovebox floor.

| # | Step | Powder is in | Gas | Record (one line per run in the powder log) |
|---|---|---|---|---|
| 1 | The atomizer run ends. When the pot's bottom thermocouple reads below 60 °C (PR 331's procedure, §8) the pot comes off the tri-clamp and its plain 3 in cap goes on, at the tower | the capped pot | the tower's argon | run id (the atomizer log's date and run number), alloy, operator; pot gross mass on the atomizer bench's balance (pot, puck, liner and cap have a tare) |
| 2 | The capped pot goes through the glovebox's airlock | the capped pot | argon | time in |
| 3 | In the box: cap off, the pot emptied onto the alloy's pan. Puck and liner are picked out, tapped over the pan and set aside; they go back to the atomizer with the pot | the alloy's pan | glovebox argon | – |
| 4 | Sieve by hand, 50 to 100 g per load, lid on: scalp (No. 60), 63 µm, the lower cut, pan | the stack | glovebox argon | mass of each fraction |
| 5 | Oversize and shot into the alloy's "oversize" jar (back to the atomizer's charge); fines into its "fines" jar (kept under argon; their disposal is EHS's) | two jars | glovebox argon | – |
| 6 | Reservoir on the stand (the dock's dovetail, bonded to the box's ground), lid off (two M3), the alloy's funnel in the opening. Filled by mass to 80 % of its volume: 41 g (S), 104 g (M) or 251 g (L) of AlSi10Mg. Lid on | the reservoir | glovebox argon | reservoir id, tare, net mass |
| 7 | What is left of the in-size fraction into the alloy's surplus jar | the surplus jar | glovebox argon | surplus mass; lot = run id |
| 8 | The reservoir's tag is written (alloy, lot, tare, net, date) with a USB reader at the box. The reservoir, lid on and shutter shut, goes into the transfer can and out through the airlock | the reservoir in its can | argon in the can | tag contents = the log's line |
| 9 | At the printer the can is opened and the reservoir slides onto the dock (operation U1) within two minutes. The dock's reader checks the tag against the job; the dock's load cell checks the net mass (to its inventory resolution, not a dose's). The chamber's vacuum-argon cycles (U2) then also purge the reservoir, whose shutter the dock has opened | the docked reservoir | air for up to two minutes behind a shut shutter, then the chamber's argon | dock: tag, mass |
| 10 | **The way back.** After the build and the brush pass (operation U4) the bin comes off its two cranks, gets its cap, and goes through the airlock; the brush cartridge goes to the kit as it is | the capped bin | air above the powder until the airlock is purged | bin gross less its tare = overflow of that build |
| 11 | In the box the bin is emptied through the same stack: the scalp takes spatter. In-size powder goes back into the same alloy's reservoir or surplus jar, logged as reused once more (lot `run id-R1`, `-R2`, …). The bin and its ring are wiped and go back to the kit | reservoir or surplus jar | glovebox argon | reused mass, reuse count, oversize mass |
| 12 | The build module's bed, if it leaves in its cylinder with the module (`requirements-later.md` §4, route 2; `powder-recovery.md` §6), is broken out in the box and joins step 11 | – | glovebox argon | bed powder mass |

**Mass balance of the step.** Pot net = oversize + fines + reservoir fills + surplus + what stays on the tools, all on the box's
balance (0.01 g). From the reservoir onward `requirements-later.md` §3 and `powder-recovery.md` §6 close it: dosed = bed + bin +
floor.

**The ten questions of 2026-12-05, answered.**

| # | Question | Answer |
|---|---|---|
| 1 | Where the pot is opened, and in what gas | in the glovebox, in argon, and nowhere else; U1's "under argon in a hood" and PR 331's "bench under argon" are not used for fresh fines. Check 1 below: the airlock has to pass the capped pot |
| 2 | Getting the powder out | poured onto a pan; the puck and liner are picked out there and return with the pot |
| 3 | Sieving | the lab's 3 in stack (PR 175), by hand in the box. The lower cut (15 or 20 µm) is decisions.md item 18 and is not decided here; the step is the same for either |
| 4 | Drying | powder that has only seen argon (tower, capped pot, box) is not dried. Powder that has seen air (bought powder, a pot opened on a bench) is dried in a pan before step 4, never in a reservoir: a reservoir carries FKM rings, springs and an NFC tag that nobody has rated for 200 °C. The oven is check 3 below |
| 5 | Filling | a funnel per alloy into the opening under the lid, the reservoir on a stand with the dock's dovetail, both bonded to ground; filled by mass to 80 % |
| 6 | Weighing and the record | the balance in the box; one line per run in the powder log, keyed by the atomizer's run id, which is the lot; the tag is written at step 8 with a USB reader, and the dock reads it back |
| 7 | Matching the amounts | one pot of in-size powder is 12 S, 4.8 M or 2.0 L reservoirs; what an aluminum run yields in the cut is still not recorded (check 4), so the surplus jar is sized for a whole pot |
| 8 | Cross-contamination | per alloy: reservoirs, bin, brush cartridge, funnel, scoop, pans, jars. Shared and cleaned between alloys: the stack (until there are two), the balance pan, the stand, the box floor, wiped and then checked with a white wipe. The pot, puck and liner are the atomizer's and follow its rules |
| 9 | By hand or by robot | by hand. For a robot the reservoir already has its handle and the bin its grip block; the pot, clamp, cap, sieve stack and funnel do not, and none is drawn |
| 10 | The way back | steps 10 to 12: the same station, the same stack, the same log |

**Small parts (BOM line P2, estimates, no quotes), for two alloys:** a 0.01 g balance for the box ($150–600); two funnels
($40–120); a reservoir stand with the dock's dovetail ($50–150); four pans ($40–120); two conductive, non-sparking scoops
($20–60); twelve jars ($60–300); a transfer can for a filled reservoir ($30–150); a USB NFC reader ($30–60); two bin caps
($40–120); bonding leads and clamps ($20–60); totes and labels ($30–80). Together $510–1,820.

**Four checks before anything is bought.**

1. **The airlock.** The capped pot with its clamp is about 125 mm across and 190 mm tall (standard 3 in tri-clamp sizes and PR 331's
   136 mm of tube; its drawing has the exact figures); the L reservoir and the bin (190 × 53 × 88 mm with its rails and grip
   block) have to pass too. The airlock of the glovebox on line P1 is not recorded in this folder.
2. **EHS** ([`safety.md`](safety.md)): opening fresh aluminum fines, the fines jar and its disposal, and the bin traveling
   capped but in air from the printer to the box.
3. **Drying.** Whether the lab has a vacuum oven that can be backfilled with argon and opened below 50 °C. Without one, only
   powder that has stayed in argon is used.
4. **Yield.** What an aluminum run gives in the cut, so the number of runs per build (about 80 g per 15 mm on Ø50) and the size of
   the surplus jar are known.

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

- **From the atomizer's collection pot to a reservoir: defined on 2026-12-06** (§3.1, [`decisions.md`](decisions.md) item 17), as
  a hand procedure in the glovebox with a kit per alloy (BOM line P2, estimates). Open: Sterling's yes, and the four checks at the
  end of §3.1 (the glovebox's airlock against the capped pot, EHS, drying, and what an aluminum run yields in the cut). Nothing in
  it has been tried.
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
