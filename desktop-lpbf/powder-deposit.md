# Powder deposit: does FT-1's hopper lay an even line? (issue #346)

DEM of FT-1's vibrated hopper as drawn, and of the spread behind it, with the hopper's walls and the cord shaken the way
a MuJoCo model of the stage, arm, hopper and vibration motor says they move. The powder is calibrated against
published data for gas-atomized Al-Si powders. Nothing here has been checked on hardware. The contacts are softened and
the hopper runs use coarse grains, so read the absolute numbers as estimates and the mechanisms and trends as the
result. Sterling's question was whether the hopper can lay enough powder evenly, and whether one of the
powder-doser heads on a gantry would do better ([#347](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/347) works that idea in parallel).

## Short answer

- **The hopper won't run short. As drawn, it can't stop.** With the motor on at any voltage from 6 to 12 V, powder
  fills the 1.0 mm gap between the slit's lips and the bed, and the moving bed drags it out under the back lip as a
  sheet about as thick as that gap: 0.8–0.9 mm, 0.7–1.0 mg/mm², 28–39 mg per mm of slit per second at 40 mm/s
  (Γ 1 mJ/m²; coarse grain l = 6, within 8 % of l = 4). The line is even: no gaps, a CV of 4 % per 4 mm of travel,
  the same a quarter full as half full (+5 %), and it starts 8 mm before the plate. ftctl runs the vibrator for the
  whole stroke, so that is **~7.7 g a stroke for a 0.31 g layer (25×)**. The overflow cup and slot fill in about 4
  layers, and the hopper is empty after about 23. At real particle size (DEME on a GPU, section 7) the sheet packs
  denser and the slit lays about 30 % more, ~10 g a stroke, so both come about a quarter sooner. The Ø40's lips sit 2 mm up, so it drags out a sheet twice as
  thick: ~6.5 g a stroke for a 0.07 g layer (~100×), and its 3 mm slot doesn't arch when the motor stops.
- **With the motor off, the base lot arches across the slit and nothing comes out.** The motor is a valve, not a meter: raised so that
  nothing bridges to the bed, the shaken slit pours at a free-flowing powder's rate (146 mg/mm/s), and no voltage
  sits in between. That holds for the base lot (Γ 1) in the DEM, at real particle size as well as coarse-grained, and bench check 1 tests it. A free-flowing lot (Γ 0.5) holds for ~0.2 s coarse-grained, and not
  at all at real size, then flows nearly as fast as with the motor on, so a lot like that needs a shutter under the slit (~$20–40).
- **So dose by time: pulse the vibrator and brake it.** Braked 0.15 s after switching on, the slit lays 10.8 mg/mm
  over the first 12 mm of travel and then arches: **0.60 g a stroke, 2.0× a layer** (braked at 0.3 s, 0.95 g). ftctl's
  relay lets the motor coast for 0.46 s, through the arm's first mode. Wired so its NC contact shorts the motor, the
  same relay stops it in 0.09 s. The cord then reaches the plate with the hopper quiet. The cost is a few lines in
  ftctl and $0–10. This works on the T3; the Ø40 also needs a shutter or a narrower slot.
- **The motor shakes the cord as much as the slit** (MuJoCo, 3D). At 12 V, half full, the cord's gap over a 40 µm
  layer swings −52..+150 µm at the far end, more as the hopper empties, and 9 V is the worst setting. With the pulse
  that no longer matters, because the motor is off before the cord reaches the plate.
- **The spread, not the dose, limits the layer.** At real particle size the still cord at a 40 µm gap packs 0.22 in
  the gap and covers 44 % of the floor, with 11 % in holes wider than D50, as #260 found, and
  30 or 50 µm gaps lay about the same. A second code (DEME) agrees within 6 points of coverage, and lays the same
  layer all along 112 mm of cord. Shaken at 12 V, as drawn, it lays half that (26 % covered, 28 % in holes), so the pulse
  helps the layer as well as the dose. The full machine's HSS blade lays as much as the still cord, but patchier
  (23 % in holes).
- **Against a doser on a gantry ([#347](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/347)):** the
  hopper isn't short of powder, so a gantry doser would buy closed-loop dose control and independence from the lip
  gap and the lot's flowability, for another axis and a few seconds a layer. Try the pulse first (with a shutter if
  the lot is free-flowing); bench checks 1 and 3 (section 10) decide.

## 1. How it was modeled

| File | What it does |
|---|---|
| [`dem.py`](analysis/powder/deposit/dem.py) | the powder: AlSi10Mg, 2,680 kg/m³; the spec-limit size distribution (volume log-normal, D50 37 µm, σ_ln 0.32, cut at 20 and 75 µm: D10/D50/D90 25.5/37.1/54.8 µm, 2.7 vol% under 20 µm and 4.8 % over 63 µm, the edges of `powder-spec.md`'s ≤ 5 % each side); Hertz–Mindlin with JKR adhesion (work of adhesion Γ), rolling (SDS) and twisting resistance, viscoelastic damping set for a restitution of about 0.6, sliding friction 0.5 between particles and 0.4 on steel. Run in LAMMPS 2025-12 (GRANULAR package). |
| [`calib.py`](analysis/powder/deposit/calib.py) | calibration: a heap poured onto a 5 mm table (Girnth et al. 2024's geometry), and the Hall (2.54 mm) and Carney (5.08 mm) cones |
| [`motor_mujoco.py`](analysis/powder/deposit/motor_mujoco.py) | the stage, arm, hopper, motor and cord in MuJoCo; it writes the motion the DEM's walls follow |
| [`hopper_dem.py`](analysis/powder/deposit/hopper_dem.py) | the hopper's deposit: a 1 mm slice of the hopper, slit, cord and clamp in the hopper's frame, with the bed sliding under it at the stage's speed, so a whole stroke fits in a 37 mm box. The walls move as MuJoCo says, through LAMMPS Python variables read every step. The slice is periodic along the slit, and the hopper is topped up so its level holds. |
| [`spread_dem.py`](analysis/powder/deposit/spread_dem.py) | the spread at real particle size: a 0.4 mm-wide strip, periodic across the blade, where the cord (still or shaking as MuJoCo says), PR 266's HSS wide-nose blade or a brush pushes a pile over a rough last layer (fixed 30 µm bumps on 35 % of the floor) |
| [`budget.py`](analysis/powder/deposit/budget.py) | grams per stroke, dose factor, the overflow cup's fill and the hopper's life, from the hopper DEM's discharge rate |
| [`gpu/`](analysis/powder/deposit/gpu/README.md) | the hopper slice and the spread at real particle size in Chrono DEM-Engine, with Slurm jobs for one GPU on BYU's ORC (section 7; run on ORC's P100s on 12 December 2026) |
| [`out/powder/deposit/`](analysis/out/powder/deposit/) | results: one JSON per run, the tables (`hopper_table.md`, `spread_table.md`, `calibration_table.md`, `budget_table.md`), figures and animations |

**Coarse-graining.** The hopper slice can't hold real particles on this runner, so it uses particles l times larger
(l = 6, checked at l = 4; l = 4 and 8 in the calibration), with the same density, friction, restitution and rolling resistance. Γ is scaled by l, which keeps the
bulk cohesive strength (pull-off force over particle area) the same, so cohesive arching across the slit is
preserved, while each grain's own Bond number falls as 1/l. The time step scales with l. Section 7 gives the
refinement checks. The spreading strip runs at real size (l = 1).

**Softened modulus.** E is 5 MPa in the hopper and the calibration (1 MPa in the spreading strip, checked at 5 MPa),
not 75 GPa, which keeps the time step near 1 µs. At the worst load here (a 10 mm column at 40 g of vibration), the
overlap stays under about 1 % of a diameter. Girnth et al. found the angle of repose unchanged down to about 75 MPa.
5 MPa is far below that, which is why Γ is calibrated at the modulus the runs use, and section 7 checks the
spread at 5 MPa against 1 MPa.

## 2. Calibration: which published data, and how well the model matches

Data (all via the Edison review in [`edison/followup-powder-spreading/answer.md`](edison/followup-powder-spreading/answer.md)):

| Measure | Value | Powder | Source |
|---|---|---|---|
| angle of repose, 5 mm table, 500 µm orifice | 60.7 ± 4.6° | AlSi10Mg | Girnth et al. 2024 |
| angle of repose, ASTM | 45° | gas-atomized AlSi10Mg | Kraner et al. 2020 |
| Hall flow (2.54 mm) | 0.95 g/s (53 s per 50 g) | gas-atomized AlSi10Mg | Kraner et al. 2020 |
| Hall flow | none | fine AlSi7Mg, D50 31 µm | Muñiz-Lerma et al. 2018 |
| Carney flow (5.08 mm) | 15.3 s per 50 g (3.3 g/s) | fine AlSi7Mg, D50 31 µm | Muñiz-Lerma et al. 2018 |
| apparent / tapped density | 1.40 / 1.50 g/cm³ (Hausner 1.06) | gas-atomized AlSi10Mg | Kraner et al. 2020 |
| JKR work of adhesion used in DEM | 0.8 (AlSi10Mg), 1.4 (AA2024), 0.5–3.5 explored | | Ye et al. 2026, Pekok et al. 2022, Girnth et al. 2024 |

**Heaps.** [`calib.py`](analysis/powder/deposit/calib.py) pours the powder in a 1 mm stream onto a 5 mm table (Girnth's
geometry, as a plane-strain ridge periodic along y) and takes the angle from the heap's height, tan α = 2H/D, as the
fixed-base method does. The flank slope is also fitted, between 20 and 80 % of the height.

**Cones.** A quarter of a 60° cone (frictionless symmetry planes), 6 mm of powder above a 2.54 mm (Hall) or
5.08 mm (Carney) orifice, settled with the orifice closed, then opened for 0.25 s.

| Test | l | Γ (mJ/m²) | μ_r | AoR from height (°) | flank slope (°) | heap packing | wall (min) |
|---|---|---|---|---|---|---|---|
| heap, 5 mm table | 4 | 0.5 | 0.1 | 30.9 | 29.8 | 0.46 | 11 |
| heap, 5 mm table | 4 | 0.5 | 0.2 | 36.5 | 33.4 | 0.45 | 11 |
| heap, 5 mm table | 4 | 1 | 0.2 | 42.2 | 34.1 | 0.40 | 11 |
| heap, 5 mm table | 8 | 1 | 0.1 | 29.1 | 16.4 | 0.42 | 1 |
| heap, 5 mm table | 8 | 1 | 0.3 | 36.4 | 39.3 | 0.42 | 1 |
| heap, 5 mm table | 8 | 4 | 0.1 | 45.4 | 42.6 | 0.40 | 1 |
| heap, 5 mm table | 8 | 4 | 0.3 | 51.8 | 34.9 | 0.34 | 1 |

| Test | l | Γ (mJ/m²) | μ_r | rate (g/s) | s per 50 g | out of the cone in 0.25 s | wall (min) |
|---|---|---|---|---|---|---|---|
| Hall (2.54 mm) | 6 | 1 | 0.2 | – | arched | 0% | 6 |
| Hall (2.54 mm) | 8 | 0 | 0.2 | 0.39 | 129 | 17% | 2 |
| Hall (2.54 mm) | 8 | 0.25 | 0.2 | – | arched | 3% | 2 |
| Hall (2.54 mm) | 8 | 0.5 | 0.2 | – | arched | 3% | 2 |
| Hall (2.54 mm) | 8 | 0.5 | 0.4 | – | arched | 2% | 2 |
| Hall (2.54 mm) | 8 | 1 | 0.2 | – | arched | 1% | 2 |
| Hall (2.54 mm) | 8 | 2 | 0.2 | – | arched | 0% | 2 |
| Carney (5.08 mm) | 8 | 0.5 | 0.2 | 2.04 | 25 | 86% | 2 |
| Carney (5.08 mm) | 8 | 1 | 0.2 | 0.72 | 69 | 39% | 3 |

![Heaps and cones against the published data](analysis/out/powder/deposit/calib.png)

- **The published lots disagree with each other by more than the model's knobs move it.** Kraner's gas-atomized
  AlSi10Mg flows through the Hall cone at 0.95 g/s, about what Beverloo's correlation gives a powder with no
  cohesion at its bulk density (0.78 g/s, with C 0.58 and k 1.5), and heaps at 45° by ASTM. Girnth's heaps at 61° on a
  5 mm table. Muñiz-Lerma's finer AlSi7Mg doesn't pass the Hall cone at all and passes Carney at 3.3 g/s, 0.73× the
  4.6 g/s Beverloo gives. So from lot to lot, 20–63 µm Al-Si powder runs from nearly free-flowing to cohesive.
  Moisture, oxide and the share of fines move it.
- **Heaps.** On the 5 mm table the model gives 31–42° for Γ 0.5–1 mJ/m² with μ_r 0.1–0.2 (l = 4), and 52° for Γ 4,
  μ_r 0.3 (l = 8). Coarse grains read low: at Γ 1 the l = 8 heaps give 29–36° for μ_r 0.1–0.3 against 42° at l = 4 with
  μ_r 0.2. Girnth's 61° needs about Γ 3–4 with μ_r of 0.3 or more, inside the 0.5–3.5 mJ/m² that Girnth's own DEM
  explored. Kraner's 45° sits near Γ 1, μ_r 0.2 (an ASTM heap is larger and reads lower than a 5 mm table).
- **Cones.** Carney at l = 8 gives 2.0 g/s at Γ 0.5 and 0.72 g/s at Γ 1. Coarse grains also slow an orifice: Beverloo's
  (D − 1.5 d)^2.5 takes 18 % off at l = 8 in the Carney cone. Corrected, Γ 0.5 gives ~2.5 g/s, and Muñiz-Lerma's
  3.3 g/s lies between Γ 0.25 and 0.5. The Hall cone has only ~9 coarse grains across its orifice at l = 8: it
  arches for any Γ ≥ 0.25 and passes 0.39 g/s with none (Beverloo gives ~0.5 g/s at that grain size). At this grain size
  it can't tell lots apart. A Hall cone at l ≤ 3 (25 grains across) could, at about 10× the cost (not run).
- **The heaps pack at 0.40–0.46 solids**, against 0.52 for Kraner's apparent density (1.40 of 2.68 g/cm³): cohesive
  DEM at this modulus packs a little loose.
- **Base case: Γ 1 mJ/m², μ_r 0.2**, between the lots (a 42° heap at l = 4, Carney 0.7 g/s). **Γ 0.5** stands for a
  free-flowing lot like Kraner's and **Γ 3** for a cohesive one like Girnth's. Section 4 runs the hopper at both ends.

## 3. The vibration motor shakes the cord as well as the slit

[`motor_mujoco.py`](analysis/powder/deposit/motor_mujoco.py) models FT-1's recoater in MuJoCo:

- **The stage:** the X-LSM150B carriage on a stiff position servo, following ftctl's move (40 mm/s, 1,000 mm/s²).
- **The arm, as drawn:** a 16 × 8 mm 6061 bar from the carriage bracket's upright (y 92) to the hopper's end wall:
  55 mm for the T3, 69 mm for the Ø40. It's modeled as three rigid segments joined by hinge springs (EI/ℓ each, which
  puts the tip compliance within 3 % of L³/3EI), bending in z and in x, plus torsion GJ/L about its axis.
- **The hopper:** a rigid body hanging off the arm's tip. The T3's center is 28.5 mm beyond the tip, so the arm's
  bending slope rolls it, and the far end of the slit moves more than the end at the arm. It carries 135 g of steel
  and 0–175 g of powder; the Ø40's is 45 g and 0–42 g.
- **The motor:** LJ Device's QFF-130DHVZ-12290, the io-list's "QFF-130 class": 12 V, 11,000 rpm no load, 8,000 rpm
  at 450 mA, and a 7.2 g half-disc counterweight with 27.5 g·mm of unbalance (datasheet rev A). A DC motor model
  drives the counterweight on the arm's top face, so the speed sags where the structure soaks up power (the
  Sommerfeld effect) rather than being imposed.
- **The cord:** the 3 mm silicone cord against the bed as three one-sided line contacts (near, middle and far
  thirds), with a 40 µm layer under it over the plate.

The structure's first two modes (rocking and rolling on the arm) are at 105–151 Hz and 147–203 Hz for the T3, rising
as it empties. They're at 205–268 Hz and 395–529 Hz for the Ø40. At 12 V the motor runs at 159–170 Hz, just above
the T3's two modes, and closer to them the emptier the hopper. The table gives the cord's gap over a 40 µm layer
(lowest..highest, µm; below 0 the cord presses into the bed), and the vertical acceleration at the slit in g:

| T3 case | motor (Hz) | near the arm | middle | far end | slit Γ_z, middle |
|---|---|---|---|---|---|
| full, 12 V | 170 | 12..70 | −10..93 | −33..115 | 4.8 |
| half full, 12 V | 169 | 4..83 | −24..116 | −52..150 | 6.7 |
| quarter full, 12 V | 169 | −21..111 | −69..165 | −117..218 | 11.6 |
| empty, 12 V | 159 | −136..271 | −305..478 | −474..686 | 41 |
| half full, 9 V | 122 | −72..186 | −179..316 | −286..447 | 15 |
| half full, 7.5 V | 103 | 8..78 | −21..111 | −50..145 | 2.9 |
| full, 7.5 V | 103 | −7..93 | −52..141 | −96..190 | 4.3 |
| half full, 6 V | 80 | 27..56 | 18..70 | 8..83 | 0.7 |
| full, 6 V | 80 | 23..56 | 9..68 | −5..81 | 0.8 |
| half full, 12 V, arm 2× stiffer | 165 | −75..177 | −184..299 | −292..421 | 27 |
| half full, 12 V, arm half as stiff | 170 | 11..95 | −10..149 | −32..204 | 8.7 |
| Ø40, full, 12 V | 169 | −64..155 | −114..211 | −165..267 | 19 |
| Ø40, half full, 7.5 V | 103 | 14..69 | 3..83 | −9..96 | 1.7 |

![The cord's gap against voltage, fill and time](analysis/out/powder/deposit/motor3d.png)

- **At 12 V the cord chatters, and it gets worse as the hopper empties.** Half full, the far end of the cord leaves a
  gap of up to 150 µm and then presses 52 µm into the bed, every 6 ms, while the end at the arm barely moves. Empty,
  the modes have risen to 151 and 203 Hz, straddling the motor, and the cord swings ±0.5 mm. In a build the hopper
  empties, so the same voltage gives a different layer at the start and at the end.
- **9 V is the worst setting**, not a gentler one: 122 Hz sits on the first mode.
- **6 V keeps the cord off the bed along the whole slit** (8–83 µm half full), but it shakes the slit at under 1 g.
  The DEM below shows whether that still makes the powder flow.
- **No voltage does both jobs.** The cord is clamped to the thing the motor shakes, so any shake strong enough to
  move cohesive powder through the slit also moves the blade. Section 8 gives the fixes. The simplest is to
  stop the motor before the cord reaches the plate (section 4).
- **A stiffer arm is worse at 12 V,** because it lifts the modes into the motor's band. Damping matters little.
- **The Ø40 is lighter and stiffer,** with modes at 205 Hz and above. At 12 V its cord still swings −114..211 µm mid
  slot, and 7.5 V keeps it at 3–83 µm.

- **Switching it off.** ftctl switches the vibrator through a DIN-rail interface relay, which opens the circuit, so
  the motor coasts down on its own friction. That takes 0.46 s, and on the way it passes through the arm's first
  mode, where the far end of the slit swings 0.82 mm peak to peak at 31 g, 4.6× its swing while running
  ([`motor_mujoco.py stop`](analysis/powder/deposit/motor_mujoco.py) → `motor_stop.json`). Braking it, by shorting the
  motor through the relay's NC contact or with an H-bridge's brake mode, stops it in 0.09 s. The far end then peaks at
  0.35 mm and is under 1 g 0.20 s after the switch, against 0.33 s when it coasts.

The first, planar pass of this model put the hopper on the tip of a 70 mm arm (the Ø40's length) with no overhang. It
gave −113..+200 µm at 12 V, half full, the number in the tracking comment. The 3D model replaces it; `motor.json`
and `motor.png` keep the planar run for reference.

## 4. What the hopper lays

[`hopper_dem.py`](analysis/powder/deposit/hopper_dem.py) runs a 1 mm slice of FT-1T3's hopper as drawn (MK-28): the
64° V, the 1.5 mm slit with its lips 1.0 mm above the powder plane, the 3 mm cord 17 mm behind the slit and its
clamp. It works in the hopper's frame, with the bed sliding under it at the stage's speed, so a stroke fits in a
37 mm box. The walls follow the 3D MuJoCo motion at mid slit, the hopper starts half full, and the stroke starts
from the left park (−64), 0.05 s after the motor is switched on, at 40 mm/s. Coarse grain l = 6 (D50 0.22 mm) and the
base powder (Γ 1 mJ/m², μ_r 0.2) unless noted. The column above the slit is 6 mm deep and topped up as it drains.
The slit's outflow doesn't depend on the column's depth.

**The bed drags a sheet out of the slit, as thick as the gap under the lips.** Once the motor runs, powder fills the
gap between the lips and the bed. When the stage moves, the bed carries that powder out under the back lip as a
slab that rides with it. In the lab's frame the slab lies still on the plate: the hopper lays a sheet about as thick
as its lip gap, as a slot-die coater does, whatever the layer needs. The cord, 17 mm behind, scrapes the sheet down
to the layer and pushes the rest ahead of it.

![The as-drawn T3 hopper at 12 V: the sheet, and the pile against the cord](analysis/out/powder/deposit/hopper_t3_12V_l6_t_end0.8_z_top0.007.gif)

![Outflow by motor schedule, against the lip gap, and with the slit raised](analysis/out/powder/deposit/hopper_summary.png)

| Run | hopper | lips (mm) | motor | Γ (mJ/m²) | l | run (s) | travel (mm) | out of the slit (mg/mm) | late rate (mg/mm/s) | sheet top (mm) | sheet reaches the cord at (mm) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `t3_12V_l6_t_end0.8_z_top0.007` | t3 | 1.0 | 12 V | 1 | 6 | 0.84 | 29.2 | 30.0 | 39 | 0.91 | 14.5 |
| `t3_12V_l4_t_end0.4_z_top0.007` | t3 | 1.0 | 12 V | 1 | 4 | 0.44 | 13.2 | 15.6 | 40 | 0.92 | – |
| `t3_12V_l6_t_end0.4_z_top0.007_fill0.25` | t3 | 1.0 | 12 V | 1 | 6 | 0.44 | 13.2 | 14.8 | 42 | 0.89 | 4.5 |
| `t3_7.5V_l6_t_end0.4_z_top0.007` | t3 | 1.0 | 7.5 V | 1 | 6 | 0.44 | 13.2 | 11.1 | 28 | 0.80 | – |
| `t3_6V_l6_t_end0.4_z_top0.007` | t3 | 1.0 | 6 V | 1 | 6 | 0.44 | 13.2 | 10.6 | 32 | 0.83 | – |
| `t3_12V_l6_t_end0.4_z_top0.007_z_lip0.0005` | t3 | 0.5 | 12 V | 1 | 6 | 0.44 | 13.2 | 5.9 | 16 | 0.44 | – |
| `t3_12V_l6_z_lip0.002` | t3 | 2.0 | 12 V | 1 | 6 | 0.44 | 13.2 | 29.3 | 82 | 1.67 | – |
| `t3_12V_l6_t_end0.3_z_lip0.008_z_top0.014` | t3 | 8.0 | 12 V | 1 | 6 | 0.34 | 9.2 | 35.3 | 146 | 2.03 | – |
| `t3_off_l6_t_end0.4_z_top0.007` | t3 | 1.0 | off | 1 | 6 | 0.44 | 13.2 | 1.8 | 0 | – | – |
| `t3_12V_l6_t_end0.3_z_top0.007_t_stage5` | t3 | 1.0 | 12 V, stage still | 1 | 6 | 0.34 | 0.0 | 3.3 | 3 | – | – |
| `t3_12V_l6_t_end0.5_z_top0.007_t_off0.15` | t3 | 1.0 | 12 V, braked at 0.15 s | 1 | 6 | 0.54 | 17.2 | 10.8 | 0 | 0.24 | 14.5 |
| `t3_12V_l6_t_end0.6_z_top0.007_t_off0.3` | t3 | 1.0 | 12 V, braked at 0.3 s | 1 | 6 | 0.64 | 21.2 | 17.1 | 5 | 0.75 | 14.5 |
| `t3_off_l6_t_end0.4_z_top0.007_gamma_w0.5` | t3 | 1.0 | off | 0.5 | 6 | 0.44 | 13.2 | 7.3 | 40 | 0.38 | – |
| `t3_12V_l6_t_end0.4_z_top0.007_gamma_w3` | t3 | 1.0 | 12 V | 3 | 6 | 0.44 | 13.2 | 9.4 | 23 | 0.75 | – |
| `d40_12V_l6_t_end0.4_z_top0.007` | d40 | 2.0 | 12 V | 1 | 6 | 0.44 | 13.2 | 35.5 | 87 | 1.91 | 10.5 |
| `d40_12V_l6_t_end0.4_z_top0.007_t_off0.15` | d40 | 2.0 | 12 V, braked at 0.15 s | 1 | 6 | 0.44 | 13.2 | 32.7 | 78 | 1.86 | 10.5 |

*Out of the slit: the mass that has left the hopper by the end of the run, per mm of slit. Late rate: the last
0.1 s. Sheet top: the sheet's height between the slit and the cord's pile at the end. In this coarse-grained slice
the cord can't come closer than half a coarse grain to the bed, so it passes almost nothing and the pile collects
it all; section 5 does the layer at real size.*

- **As drawn, 12 V: an even sheet ~0.9 mm thick, far more than a layer.** The gap under the lips fills during the
  50 ms before the stage moves, and from the first millimeter of travel the bed drags out a sheet with its top at
  0.91 mm, 0.98 mg/mm² (0.37 mm of solid, packing ~0.4), 39 mg per mm of slit per second. Per mm of travel the
  sheet's mass varies by 15 % (CV) in 1 mm bins, 8 % in 2 mm and 4 % in 4 mm, most of it the counting noise of
  ~90 coarse grains a bin: no gaps. The sheet's front reaches the cord after 14.5 mm of travel. In the lab's frame it
  starts under the slit at the left park, 8 mm before the plate, so the cord is fed from before the plate's edge:
  no start-up gap. Over the 29 mm run the outflow held at 39 mg/mm/s with 30 mg/mm out between the slit and the cord, in the sheet and the pile against the cord.
- **The gap sets the outflow.** Lips 2 mm up give a 1.7 mm sheet at 82 mg/mm/s, 0.5 mm up a 0.44 mm sheet at
  16 mg/mm/s (0.40 mg/mm²; a 0.5 mm gap is only ~2 coarse grains, so this one is the roughest). About 40 mg/mm/s per
  mm of gap at 40 mm/s.
- **The voltage hardly matters while the motor runs.** 7.5 V gives a sheet 0.80 mm high carrying 0.73 mg/mm²
  (28 mg/mm/s), and 6 V, where the slit shakes at under 1 g, 0.83 mm and 0.77 mg/mm² (32 mg/mm/s). Any shake keeps the
  powder from arching in the slit, and the bed's drag does the rest.
- **Motor off, the slit arches and nothing comes out.** When the plug is pulled, 1.8 mg per mm of slit drops into the
  gap under the lips, the bed drags that one lump away, and the slit stays shut for the rest of the run (13 mm of
  travel). So the motor is a valve.
- **A free-flowing lot doesn't stay shut.** At Γ 0.5 mJ/m² (a lot like Kraner's, section 2), with the motor off,
  the slit holds for ~0.2 s, creeping at ~1.5 mg/mm/s once the stage gets going, and then gives way: the bed drags
  powder out from under the lips faster and faster, 36–40 mg/mm/s by 0.4 s, the rate the motor gives the base lot.
  Kept up for a stroke, that is ~7.5 g, as much as the motor running all stroke. So the motor is a valve only for a
  lot cohesive enough to arch across the 1.5 mm slit; for a free-flowing one the slit as drawn doesn't shut. At real
  particle size (section 7) it doesn't even hold the 0.2 s: it flows at 38 mg/mm/s from 0.1 s on.
- **Raised 8 mm, so that nothing bridges from the slit to the bed, the shaken slit pours 146 mg/mm/s** (12 V). That
  is what Beverloo's correlation gives a free-flowing powder through a 1.5 mm slot (1.0 ρ_b √g (B − 1.5 d)^1.5:
  175 mg/mm/s at this grain size, ~240 at real size), 3.7× the drag-out at the 1 mm gap. Once shaken, the slit can
  supply far more than the bed takes, and a slit raised high enough to pour freely lays more still: a ridge ~2 mm
  high at 40 mm/s. Between arched (off) and pouring (on), the motor has no setting that meters.
- **With the stage still, the outflow chokes itself.** With the motor on at 12 V over a bed that doesn't move, powder
  runs out at 57 mg/mm/s at first, builds a heap under the slit as high as the lips (1.0–1.1 mm, spreading ~1.5 mm
  past each lip), and the heap buries the outlet. By 0.3 s, 3.3 mg per mm of slit is out, creeping on at
  2.6 mg/mm/s: a dose set by geometry, ~0.18 g over the slit's 55.4 mm, 0.6 of a 40 µm layer.
- **Braked 0.3 s after switching on, the outflow stops.** At 12 V, 11.3 mg/mm is out by the brake: a ~1 mm slab
  over the first 9.4 mm of travel. Powder keeps coming for another 0.23 s at a falling rate while the arm rings down
  (the middle of the slit stays above ~1 g for ~0.2 s after the brake, section 3), and then the slit arches:
  17.1 mg/mm in all, laid over the first ~18 mm of travel, and nothing after. That is 0.95 g a stroke, 3.1× a 40 µm
  layer. In the lab's frame the slab runs from 8 mm before the plate to ~10 mm onto it, and the cord reaches the
  plate after the motor has stopped.

- **Braked at 0.15 s, the dose falls to 2.0×.** 5.0 mg/mm is out by the brake, the same 5.8 mg/mm as after the 0.3 s brake (17.1 − 11.3) follows while the
  arm rings down, and the slit arches 0.36 s after switching on: 10.8 mg/mm in all, over the first ~12 mm of travel,
  0.60 g a stroke. The ring-down tail is the same at both brake times, so it is a fixed ~0.32 g, about one layer, for
  any pulse long enough to spin the motor up.

![The braked pulse: the slab, then the slit arches](analysis/out/powder/deposit/hopper_t3_12V_l6_t_end0.6_z_top0.007_t_off0.3.gif)

- **As the hopper empties, the sheet hardly changes.** A quarter full, the slit shakes at 11.6 g instead of 6.7 g,
  and the sheet carries 1.00 mg/mm² (41.5 mg/mm/s) against 0.98 (39.4) half full, +5 % at most. What drifts as the
  hopper empties is the cord's chatter (section 3), not the dose.
- **A cohesive lot drags out less, but still far too much.** At Γ 3 mJ/m² (a lot like Girnth's, section 2), 12 V,
  the sheet is thinner (its top at 0.75 mm, against 0.91 at Γ 1) and carries 23 mg/mm/s instead of 39: 4.5 g a
  stroke, 15× a layer. The powder still fills the lip gap and slides under the back lip less readily. So the lot,
  or the day's humidity, moves the dose by up to ~2×, which a dose set by time would need recalibrating for
  (section 8).
- **The Ø40's hopper lays a sheet twice as thick.** Its MK-08 slot is 3.0 mm wide with its lips 2.0 mm above the
  powder plane, and at 12 V the bed drags out a sheet 1.9 mm thick: 87 mg per mm of slot per second, close to the 82
  that the T3's 1.5 mm slit gives with its lips 2 mm up. So the lip gap sets the sheet, not the slot's width. Over
  the Ø40's 44 mm slot and 67 mm stroke that is ~6.5 g a stroke for a 0.07 g layer, ~100×: the 12 cm³ overflow
  slot fills in 3 layers and the 30 cm³ hopper empties in about 7.
- **And the Ø40's slot doesn't shut when the motor stops.** Braked 0.15 s after switching on, 14.7 mg/mm is out by
  the brake, and the bed keeps dragging powder out at 78 mg/mm/s, nearly the rate with the motor on: 32.7 mg/mm by
  0.4 s and no sign of stopping, ~6 g over a stroke. A 3.0 mm slot is too wide for the base lot to arch across, so
  on the Ø40 the pulse needs a shutter under the slot, or a slot near the T3's 1.5 mm with its lips brought down.

## 5. The spread behind it, at real particle size

[`spread_dem.py`](analysis/powder/deposit/spread_dem.py) runs a 0.4 mm-wide strip (periodic across the spreader,
~7 D90) at real particle size: a 1 mm² pile in front of the spreader is pushed ~3.6 mm at 40 mm/s over a rough last
layer (fixed 30 µm bumps on 35 % of the floor, 10 µm proud). The gap is measured from the floor's mid-plane, the
cohesion is the base case (Γ 1 mJ/m², μ_r 0.2) unless noted, and E is 1 MPa (5 MPa as a check). The spreaders:

- **the cord:** FT-1's 3 mm silicone cord, still, or moving as MuJoCo says the motor shakes it (its lowest point is
  held 0.3 D50 off the floor, standing in for the silicone's give);
- **the HSS blade:** PR 266's wide-nose blade with a full-radius 0.75 mm nose;
- **the brush:** PR 266's carbon-fiber brush option, as three staggered rows of stiff bristle bundles whose tips sit
  at the gap.

Measured over the middle of the stroke: the packing inside the gap, the solid laid (solid-equivalent thickness), the
share of the floor covered, the share in holes wider than D50, the roughness Sa of the layer's top, and the CV of the
solid laid per 0.1 mm of travel.

| Case | tool | gap (µm) | motor | Γ | E (MPa) | packing in the gap | solid laid (µm) | coverage | holes > D50 | Sa (µm) | CV per 0.1 mm | laid ÷ (0.5 × gap) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| brush_g40 | brush | 40 | still | 1 | 1 | 0.28 | 193.7 | 88% | 6% | 132.2 | 0.42 | 9.68 |
| cord_g30 | cord | 30 | still | 1 | 1 | 0.22 | 11.2 | 42% | 14% | 20.4 | 0.37 | 0.74 |
| cord_g40 | cord | 40 | still | 1 | 1 | 0.22 | 12.1 | 44% | 11% | 21.2 | 0.26 | 0.61 |
| cord_g40_12V | cord | 40 | 12 V | 1 | 1 | 0.12 | 6.0 | 26% | 28% | 17.4 | 0.35 | 0.30 |
| cord_g40_E5 | cord | 40 | still | 1 | 5 | 0.22 | 12.0 | 44% | 13% | 21.0 | 0.28 | 0.60 |
| cord_g50 | cord | 50 | still | 1 | 1 | 0.22 | 12.2 | 46% | 9% | 19.3 | 0.27 | 0.49 |
| hss_g40 | hss | 40 | still | 1 | 1 | 0.16 | 11.3 | 38% | 23% | 30.6 | 0.48 | 0.57 |

![Packing, coverage and holes for each spread run](analysis/out/powder/deposit/spread_compare.png)

![The still cord at a 40 µm gap](analysis/out/powder/deposit/spread_cord_g40.png)

- **The still cord at a 40 µm gap lays a thin, patchy layer**, as #260 found: 0.22 packing in the
  gap, 12 µm of solid (0.61 of a 50 %-packed layer), 44 % of the floor covered, 11 % in holes wider than D50, and a
  CV of 0.26 per 0.1 mm of travel.
- **Shaken at 12 V, as drawn, the cord lays half that:** 0.12 packing, 6 µm of solid, 26 % covered, 28 % in holes.
  With its gap swinging −24..+116 µm (mid slit, half full), it scrapes powder back off the floor and flings grains
  up to 0.35 mm. ftctl runs the motor for the whole stroke, so this is the layer FT-1 would lay as drawn. With the
  pulse (section 8), the cord crosses the plate still.
- **The brush model failed.** Three staggered rows of stiff 60 µm tufts at 120 µm pitch (`brush_lines()`) combed
  through the pile instead of pushing it, and the pile stayed where it was: the 194 µm of "solid laid" in the table
  is the pile, not a layer. A real carbon-fiber brush is far denser and its fibers bend. Modeling that needs fibers,
  not rigid tufts (section 11). Read the brush row as no result.
- **The gap hardly changes what's laid.** At 30, 40 and 50 µm the still cord lays 11.2, 12.1 and 12.2 µm of solid
  and covers 42, 44 and 46 % of the floor, with the same 0.22 packing in the gap; holes wider than D50 go 14, 11
  and 9 %, and the CV per 0.1 mm is worst at 30 µm (0.37 against 0.26–0.27). So a wider gap is just a thinner layer
  for its height (0.74, 0.61 and 0.49 of a half-packed layer): this cohesive lot lays what sticks to the rough floor
  and to itself, and widening the gap doesn't fill the holes.
- **PR 266's HSS blade lays as much as the cord, less evenly.** At 40 µm it lays 11.3 µm of solid (the cord 12.1),
  but covers 38 % of the floor (44 %), leaves 23 % in holes wider than D50 (11 %), and varies more along the stroke
  (a CV of 0.48 per 0.1 mm against 0.26; Sa 31 against 21 µm). Some of what each spreader lays sits above the gap.
  Followed through the run's frames, these are grains caught under the spreader's trailing side, which ride along
  and drop off on top of the layer as clumps. That is 28 % of what the blade lays and 14 % of what the cord lays,
  and it shows as the clumps in the blade's [thickness map](analysis/out/powder/deposit/spread_hss_g40.png). How much a real steel blade picks up depends on the
  powder's adhesion to it, which the model takes as equal to its adhesion to itself (Γ 1 mJ/m²).

## 6. Powder per stroke: dose, overflow, hopper life

[`budget.py`](analysis/powder/deposit/budget.py) turns each hopper run into grams per stroke
([`budget_table.md`](analysis/out/powder/deposit/budget_table.md)). The T3's slit is 55.4 mm long inside its end walls and
the stroke runs 140.5 mm from park to park at 40 mm/s (3.5 s). A 40 µm layer over the 112 × 51 mm plate at 0.5
packing is 0.31 g. Where parts cover the plate, they melt to full density, so a well-filled plate needs up to
~0.6 g per layer. The overflow cup (7.4 × 58 × 21 mm) and its slot (5 × 57 × 40 mm) hold ~20 cm³ (~29 g at
1.40 g/cm³), and the hopper holds 125 cm³ (~175 g).

| Case | discharge while moving (mg/mm/s) | out per stroke (g) | layer (g) | dose factor | overflow per stroke (cm³) | layers to fill cup + slot | layers per hopper |
|---|---|---|---|---|---|---|---|
| T3 as drawn, 12 V, l = 6 | 39 | 7.66 | 0.31 | 25.1 | 5.26 | 4 | 23 |
| T3, 12 V, l = 4 | 40 | 7.85 | 0.31 | 25.7 | 5.39 | 4 | 22 |
| T3, 12 V, 0.25 full, l = 6 | 42 | 8.08 | 0.31 | 26.5 | 5.55 | 4 | 22 |
| T3, 7.5 V, l = 6 | 28 | 5.41 | 0.31 | 17.7 | 3.65 | 6 | 32 |
| T3, 6 V, l = 6 | 32 | 6.27 | 0.31 | 20.5 | 4.26 | 5 | 28 |
| T3, 12 V, lips 0.5 mm up, l = 6 | 16 | 3.16 | 0.31 | 10.3 | 2.04 | 10 | 55 |
| T3, 12 V, lips 8 mm up, l = 6 | 146 | 28.36 | 0.31 | 93.0 | 20.04 | 1 | 6 |
| T3, motor off, l = 6 | – | 0.10 | 0.31 | 0.3 | 0.00 | – | 1759 |
| T3, 12 V, stage still, l = 6 | – | 0.18 | 0.31 | 0.6 | 0.00 | – | 958 |
| T3, 12 V, braked at 0.15 s, l = 6 | – | 0.60 | 0.31 | 2.0 | 0.21 | 98 | 292 |
| T3, 12 V, braked at 0.3 s, l = 6 | – | 0.95 | 0.31 | 3.1 | 0.46 | 45 | 184 |
| T3, motor off, Γ 0.5, l = 6 | 40 (leaking) | 7.48 | 0.31 | 24.5 | 5.13 | 4 | 23 |
| T3, 12 V, Γ 3, l = 6 | 23 | 4.46 | 0.31 | 14.6 | 2.97 | 7 | 39 |
| Ø40 as drawn, 12 V, l = 6 | 87 | 6.45 | 0.07 | 96.7 | 4.56 | 3 | 7 |
| Ø40, 12 V, braked at 0.15 s, l = 6 | 78 (leaking) | 6.02 | 0.07 | 90.3 | 4.25 | 3 | 7 |
| T3, any rate of 5 mg/mm/s for the whole stroke | 5 | 0.97 | 0.31 | 3.2 | 0.48 | 43 | 180 |
| T3, any rate of 10 mg/mm/s for the whole stroke | 10 | 1.95 | 0.31 | 6.4 | 1.17 | 17 | 90 |
| T3, any rate of 30 mg/mm/s for the whole stroke | 30 | 5.84 | 0.31 | 19.1 | 3.95 | 5 | 30 |
| T3, any rate of 60 mg/mm/s for the whole stroke | 60 | 11.68 | 0.31 | 38.3 | 8.12 | 3 | 15 |

- **As drawn (vibrator on for the whole stroke): ~7.7 g per stroke, 25× a layer.** The overflow cup and slot fill
  in about 4 layers, and the hopper is empty after about 23. ftctl's 20-cycle dose test
  (`commission.dose_spread_test`, pass at CV < 15 %) would overflow the cup by its fifth cycle. 6 and 7.5 V change
  that to 18–21×.
- **The Ø40 as drawn: ~6.5 g per stroke, ~100× its 0.07 g layer** (87 mg/mm/s over a 44.4 mm slot for the
  66.6 mm stroke). Its 12 cm³ overflow slot fills in 3 layers, and its 30 cm³ hopper lasts about 7.
- **The whole-stroke numbers assume the outflow holds for the whole stroke.** It held at 39 mg/mm/s for the 29 mm the
  longest run covered, with 30 mg/mm out between the slit and the cord. By the end of a stroke the pile would be ~140 mg per mm
  of cord, ~100 mm² in section: a ridge ~8 mm high filling the space between the cord and the hopper's back wall,
  spilling round the cord's ends onto the deck. Whether it chokes the slit first is open (section 11).
- **Pulsed, braked 0.3 s after switching on: 0.95 g a stroke (3.1×).** The overflow takes 0.46 cm³ a layer, so
  the cup and slot last ~45 layers and the hopper ~180 (7 mm of build at 40 µm). Braked at 0.15 s: 0.60 g a stroke (2.0×),
  0.21 cm³ of overflow a layer, ~98 layers to fill the cup and slot, ~290 a hopper. The 11 mm bars need 275 layers:
  one hopper covers them, and the overflow wants emptying twice during the build, or a cup three times the size.

## 7. Fidelity: what the numbers rest on

| Check | Result |
|---|---|
| Coarse grain in the hopper | as drawn at 12 V, l = 6 against l = 4: 39.4 against 40.3 mg/mm/s, the sheet 0.98 against 1.06 mg/mm² with its top at 0.91 against 0.92 mm. Within 8 %, so l = 6 is fine for the dose (0.4 s at l = 4 took 66 min on one core). At real size (DEME, below) the sheet's top is the same, 0.95 mm, but it packs denser (~0.5 against 0.40–0.43) and the rate is 52 mg/mm/s: coarse grains under-read the dose by about 30 %, more than the l = 6 to l = 4 step suggested |
| Coarse grain in the heaps | at Γ 1, l = 8 heaps read 29–36° (μ_r 0.1–0.3) against 42° at l = 4 (μ_r 0.2): coarse grains under-read cohesion, so the hopper's l = 6 errs toward a freer-flowing powder |
| Arching with the motor off | at l = 6 the 1.5 mm slit is ~7 coarse grains wide (~40 real ones), so some of the arching may be geometric, which coarse grains overstate, while Γ ∝ l keeps the cohesive part. The free-flowing lot (Γ 0.5) holds only ~0.2 s with the motor off and then leaks (section 4), so at real size, where geometric arching counts for less, the base lot might leak too. DEME at real size says it doesn't: the base lot arches after 0.68 mg/mm and holds for the rest of the 0.2 s run, while the free-flowing lot doesn't hold at all (below). Bench check 1 settles it |
| Modulus in the spread | the still cord at a 40 µm gap, 5 MPa against 1 MPa: packing in the gap 0.22 both, 12.0 against 12.1 µm of solid, 44 % covered both, holes wider than D50 13 against 11 %, CV 0.28 against 0.26, and the same 13–14 % of the laid powder sitting above the gap. So 1 MPa is fine for the spread, and the clumps above the gap (section 5) aren't an effect of the soft contacts. DEME at real size finds more of a difference: 10.9 against 13.1 µm of solid, 42 against 45 % covered, 14 against 12 % in holes. So 1 MPa may overstate the solid laid by up to ~20 %, while coverage and holes move by 2–3 points |
| Modulus in the hopper and calibration | 5 MPa throughout, the value the calibration was done at, so Γ is an effective value for that modulus. Not checked at a stiffer one |
| The cord in the hopper slice | it can't come closer than half a coarse grain (0.11 mm at l = 6) to the bed, so it lays no 40 µm layer there; the layer comes from the strip (section 5) |
| Slice and strip | the hopper is a 1 mm slice, periodic along the slit, at mid slit: no slit ends, no cord ends, and the vibration of the middle only (the ends differ, section 3). The strip is 0.4 mm wide and 6 mm long: it gives the layer's statistics, not the pile's history over 112 mm. DEME's run of the still cord over 112 mm of width lays the strip's numbers all along it (below), so the powder makes no streaks of its own; streaks from the cord's sag, its shake along the slit or an uneven dose along the slit aren't modeled |
| Run length | the hopper runs cover 9–29 mm of the 140 mm stroke (0.4–0.8 s) |
| MuJoCo | the arm as three rigid segments on hinge springs, tip compliance within 3 % of beam theory; damping ζ 3 % assumed (ζ 1 % and 10 % change the cord's swing mid slit by +11 % and −16 %); the motor from its datasheet with a DC motor model |

**Real size on a GPU (12 December 2026).** [`analysis/powder/deposit/gpu/`](analysis/powder/deposit/gpu/README.md)
runs the hopper slice and the spreading stroke at real particle size in Chrono DEM-Engine (DEME 3.2), with the same
contact law as the LAMMPS runs (JKR, Mindlin, SDS rolling, Marshall twisting) as a DEME custom force model. The runs
used ORC's P100s, because the L40S partition was full. Its README has the fixes DEME 3.2 needed, the measured speed
(3.8–5.4e7 particle-steps/s on a P100) and how to resume. In all, these runs and their tests took about 23 GPU-hours.

- **The hopper at real size.** DEME ran slices 0.25 mm wide (about 7 D50) between frictionless mirror planes, with
  2.1e5 spheres and no refill (item 5 of the GPU README), so the head falls from ~7.6 mm by under 1 mm over the run.
  Each 0.2–0.3 s slice took 1.6–2.1 h on a P100, 3 h at twice the width
  ([figure](analysis/out/powder/deposit/hopper_deme_vs_lammps.png)):
  - **Motor off, base lot (Γ 1): the slit arches at real size too.** 0.68 mg/mm leaves in the first 0.02 s after
    the plug is pulled, then nothing for the remaining 0.18 s of the run. At l = 6, 1.8 mg/mm leaves and then nothing
    for 0.4 s. So the arch isn't an artifact of coarse grains; at real size it forms sooner, with less spilled.
  - **Motor off, free-flowing lot (Γ 0.5): at real size the slit doesn't hold at all.** Both codes spill the same
    2.4 mg/mm in the first 0.05 s. At l = 6 the slit then holds for ~0.2 s before it leaks. At real size it only
    slows (0.8 mg/mm in the next 0.05 s), then flows steadily at 38 mg/mm/s, 10.8 mg/mm by 0.3 s. That is the rate
    LAMMPS's leak reaches (40), and three quarters of the base lot's rate with the motor on. Section 4's conclusion
    stands, more firmly: a lot like this needs remedy 6's shutter.
  - **Motor on, 12 V: the sheet packs denser, and the slit lays about 30 % more.** 14.1 mg/mm leaves in 0.3 s,
    against 11.1 at l = 6 and 11.5 at l = 4. Once flowing, the rate is 52 mg/mm/s against 40–41 in the same window
    (0.2–0.3 s). The sheet's top sits at the same height (0.95 mm against 0.91–0.92), so the difference is its
    packing: about 0.5 at real size against 0.40–0.43 coarse-grained, where the 1 mm gap holds only 4–6 coarse
    grains. If that rate holds over the stroke, the motor running throughout lays ~10 g a stroke, ~33 layers
    (section 6 has 7.7 g, 25×). The conclusion stands, with a bigger margin.
  - **The slice is wide enough.** Twice as wide (0.5 mm, 4.2e5 spheres), the 12 V run lays 8.90 mg/mm by 0.2 s
    against 8.85, within 1–4 % all along, with the sheet's top 5 % lower (0.90 mm against 0.95). So the mirror
    planes 0.25 mm apart don't set the rate.
  - **Braked at 0.15 s: the slit still shuts.** By 0.3 s it has laid 10.6 mg/mm (LAMMPS: 9.8 by then, and 10.8 in
    all), and it is still flowing at 25 mg/mm/s, 0.15 s after the brake, as the vibration rings down. The run ends
    there, so the final dose isn't known. If the ring-down tails off as LAMMPS's does, the pulse lays roughly
    12 mg/mm, ~10 % more than the coarse estimate.
  - **Not covered:** the cord. In 0.3 s the bed carries the sheet 9 mm, short of the cord 17 mm behind the slit.
    Nor a whole stroke, which needs refill.
- **The spread holds in a second code.** LAMMPS ran the strips at real size already, so DEME on the same 0.4 mm
  strips is a check of code, not of grain size. The two codes agree to within 6 points of coverage and 5 of holes
  wider than D50 ([figure](analysis/out/powder/deposit/spread_deme_vs_lammps.png)):

  | Case | DEME: packing in the gap, solid laid, coverage, holes > D50 | LAMMPS |
  |---|---|---|
  | cord, 30 µm | 0.21, 10.8 µm, 38 %, 19 % | 0.22, 11.2 µm, 42 %, 14 % |
  | cord, 40 µm | 0.22, 13.1 µm, 45 %, 12 % | 0.22, 12.1 µm, 44 %, 11 % |
  | cord, 50 µm | 0.23, 14.3 µm, 51 %, 8 % | 0.22, 12.2 µm, 46 %, 9 % |
  | cord, 40 µm, 5 MPa ¹ | 0.21, 10.9 µm, 42 %, 14 % | 0.22, 12.0 µm, 44 %, 13 % |
  | HSS blade, 40 µm | 0.12, 9.7 µm, 32 %, 26 % | 0.16, 11.3 µm, 38 %, 23 % |

  ¹ DEME's from the end of the stroke, without the 4 ms tail (see the last bullet).

  In both codes the still cord lays a thin, patchy layer, and PR 266's blade lays less than the cord, less evenly.
  In DEME the blade is worse still: 26 % in holes against the cord's 12 %, and a CV of 0.61 per 0.1 mm against 0.32.
  DEME finds more gap dependence than LAMMPS (10.8 to 14.3 µm of solid from 30 to 50 µm, against 11.2 to 12.2), so
  the 30 µm gap is the patchiest in both codes. A wider gap still lays a thinner layer for its height: 0.72, 0.66
  and 0.57 of a half-packed layer. The thickness maps of the 40 µm cord look alike
  ([DEME](analysis/out/powder/deposit/spread_deme_cord_g40.png),
  [LAMMPS](analysis/out/powder/deposit/spread_cord_g40.png)); DEME's has a few more clumps above the gap. The blade's
  map: [DEME](analysis/out/powder/deposit/spread_deme_hss_g40.png).
- **No streaks along 112 mm of cord.** DEME ran the still cord at 40 µm over 112 mm of width, as 8 strips of 14 mm
  (3.6 M particles, 3.9 GPU-h). It lays 12.95 µm of solid, covers 46 % and leaves 12 % in holes, as the 0.4 mm
  strip does. From strip to strip the solid varies by 1.2 %, and the coverage per mm of width stays within 41–50 %
  ([figure](analysis/out/powder/deposit/spread_deme_plate.png)). The width is twice the 51 mm the cord spans on
  FT-1T3 (the run took the plate's long side), over the strip's 3.6 mm of travel.
- **Not run at real size in DEME:**
  - the cord shaken at 12 V. Coming down to 11 µm over the bed, the cord crushes the spheres under it. LAMMPS's run
    ends about 100 spheres (0.8 %) short of the still cord's, lost from the box; DEME stops on a non-finite force.
  - the 4 ms tail after the stroke. The pile jams against the end wall, so the 112 mm run and the 5 MPa strip are
    measured at the end of the stroke. The 112 mm run, measured there, matches the 0.4 mm strip measured after the
    tail to within 1.2 % in solid laid and 1 point in coverage, so the tail changes little.

## 8. Remedies and costs

As drawn, the trouble is the opposite of the one the issue feared: the hopper isn't short of powder, it can't stop
laying it. Every remedy below follows from three DEM results: the bed drags out a sheet as thick as the lip gap while
the motor runs at any voltage; the slit arches shut when the motor is off (for the base lot; a free-flowing one leaks); and with the stage still, the outflow
chokes itself on its own heap.

| Remedy | What changes | Effect (DEM, T3, Γ 1) | Cost |
|---|---|---|---|
| **1. Pulse the vibrator and brake it** | ftctl switches VIBRATOR off ~0.15 s after switching it on; the motor is braked, not left to coast | braked 0.15 s after switching on: 10.8 mg per mm of slit, 0.60 g a stroke (2.0×), laid over the first 12 mm of travel and then nothing; braked at 0.3 s, 0.95 g (3.1×) | a few lines in `supervisor.py`; $0 if the relay is a changeover type, ~$10 for an H-bridge board with a brake mode |
| 2. Dose with the stage still | vibrator on for 0.3 s at the park, off, then the stroke | 0.18 g per dose (0.6 of a layer), set by the heap's geometry, not by time; two or three doses a layer, a few mm apart | $0; ~1–1.5 s per layer |
| 3. Lower the back lip | the sheet follows the gap | 0.5 mm: 16 mg/mm/s, 3.2 g per whole stroke (10×). The Ø40's lips, 2 mm up, are why it lays ~100× (section 4): bringing them to 1 mm or less matters more there | re-bend MK-28 or rivet on a shim strip, $0–20; on its own, not enough |
| 4. Run at 6 V | PWM or a buck module | the cord stays off the bed (8–83 µm); the sheet barely changes (32 against 39 mg/mm/s) | ~$5–10 |
| 5. Carry the cord on the carriage | the cord stops shaking with the hopper | needed only if the motor runs while the cord is over the plate | a new bracket, ~$20–50 |
| 6. A shutter under the slit | a spring-closed slide, opened by a small solenoid, like PR 266's reservoir shutter | backs up remedy 1 for a lot that doesn't arch with the motor off (the DEM's free-flowing lot, Γ 0.5, doesn't: it holds ~0.2 s, then leaks at 36–40 mg/mm/s, so a lot like that needs this) | ~$20–40 |
| 7. A metering roller or auger | positive displacement, as the full machine has | not run: nothing drawn to run | ~$100–300 in parts plus a new hopper |
| 8. A doser on a gantry ([#347](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/347)) | a separate metered line | not run here | another axis and a doser head; see #347 |

**Pulsing (remedy 1) is the one to try first.** With a changeover relay it needs no new parts. In the DEM, 12 V braked 0.3 s after
switching on gives 17.1 mg per mm of slit: 1.7 while the stage is still, 0.98 mg/mm² for each mm of travel up to the
brake, and 5.8 more while the arm rings down. So a stroke's dose is about 55.4 mm × (1.7 + 39 (t_off − 0.05) + 6) mg,
with t_off in seconds from switching on. That predicted ~0.64 g (2.1×) for a brake at 0.15 s, and the run gave
0.60 g (2.0×): 5.0 mg/mm by the brake and the same 5.8 mg/mm tail. The tail was the same at both brake times, so it
is a fixed ~0.32 g, about one layer, set by how long the arm rings down. A shorter pulse trims only what comes out
before the brake: the fit gives ~1.7× at 0.10 s. A plate well filled with parts needs up to ~0.6 g a layer (section 6), so for a full plate brake at ~0.25 s (~0.85 g by the fit). The slit arches within 12–18 mm of travel, so the cord crosses the plate with the hopper quiet: it spreads as
the still cord does in section 5, and its chatter (section 3) stops mattering. The flow stopped only because this lot
arches with the motor off. The DEM's free-flowing lot (Γ 0.5) doesn't: it holds ~0.2 s and then leaks at
36–40 mg/mm/s (section 4), and at real size it doesn't hold at all (38 mg/mm/s, section 7). For a lot like that, the pulse needs remedy 6's shutter, closed when the pulse ends. So does the Ø40 with any lot: braked at 0.15 s, its 3.0 mm slot keeps leaking at 78 mg/mm/s (section 4).

**Wiring the brake.** Put the motor between the relay's common contact and 0 V, with +12 V on the normally-open
contact and 0 V on the normally-closed one. Energized, the motor runs. Released, the NC contact shorts it, and its
own back-EMF stops it in 0.09 s instead of the 0.46 s it takes to coast through the arm's first mode (section 3).
An H-bridge in brake mode does the same.

**The code.** `Supervisor.move()` already starts the move without waiting and then polls until the axis is idle, so
the change is a one-shot callback in that wait: in `SPREAD`, `set_out("VIBRATOR", True)` as now, then switch it off
`dose_s` after switching it on (0.15 s for 2.0× a layer in the DEM, where the stage starts 0.05 s after the motor),
and keep the `finally` that switches it off at the end. Set
`dose_s` per bed and per lot from bench check 3 (section 10). The return stroke already runs with the vibrator off.

**Against a doser on a gantry (#347).** The DEM says FT-1's hopper can lay plenty, evenly, with no gaps and no
start-up shortfall on the plate. A doser on a gantry would buy closed-loop dose control and a line whose evenness
doesn't hang on the lip gap's flatness, at the price of another axis, a doser head and a few seconds a layer. Pulsing
the vibrator buys most of the dose control for nothing. The bench decides whether the gantry is worth it: it is if
the pulsed dose scatters by more than the 15 % that ftctl's dose test allows over 20 strokes, or if the lot doesn't
arch with the motor off, as the DEM's free-flowing lot doesn't. A shutter (remedy 6, ~$20–40) answers the second; a doser on a
gantry answers both. #347 compares the two when it's done.

## 9. The full machine's dose path and brush (PR #266), as far as drawn

**What is drawn** ([`modules.md`](modules.md) §3, `cad/lpbf_low.py`): S, M and L reservoirs, 304 wedge (plane-flow)
hoppers with 35° walls over an 8 mm slot, each with a spring-closed shutter; under them a fixed 6061 metering base
with a fluted roller along Y over the 100 mm dose line, on a NEMA 17; below that a 316L chute with a 9 mm channel
that ends 37 mm above the floor, so the blade holder passes under it. The dose is calibrated in roller turns for each
powder. The blade is the HSS wide-nose blade, with cords and a carbon-fiber brush as swap-ins. The roller's flutes
are not drawn (count, depth, clearance), so the roller itself can't go into the DEM yet.

What carries over from FT-1:

- **The full machine can't drag powder out the way FT-1's slit does.** Its chute ends 37 mm above the floor, and
  nothing under the roller touches anything that moves, so what leaves each layer is what the roller turns out.
  That is the positive-displacement metering FT-1's slit lacks, and section 4 is the reason to keep it.
- **Its line lands from 37 mm** (0.85 m/s at impact) as a 9 mm-wide curtain, and becomes a ridge in front of the
  blade. How evenly the flutes fill along the 100 mm roller sets how even the ridge is along Y; calibrating turns
  per powder covers the mean, not that spread. The nearest run here is FT-1's slit raised 8 mm (section 4), which
  pours freely once shaken. A free-falling line of cohesive powder needs a bench check of its own (section 10 covers FT-1) once the roller
  is drawn.
- **Its blade lays a patchier layer than FT-1's cord.** At real size, a 40 µm gap, the same powder and pile
  (section 5), the HSS wide-nose blade lays as much powder as the still cord (11.3 against 12.1 µm of solid), but
  covers less of the floor (38 against 44 %), leaves twice as much in holes wider than D50 (23 against 11 %), and
  drops more clumps on top. It rides a stiff ball-screw axis with no vibrator on it, so it doesn't chatter as FT-1's
  cord does. The cords PR 266 lists as swap-ins should spread like FT-1's still cord. Its carbon-fiber brush isn't
  modeled yet (the rigid-tuft model failed, section 5).

## 10. Bench checks that would confirm or overturn this

In order, cheapest first. Each takes the machine as drawn, a scale reading 0.01 g, and the lot to be used.

1. **Motor off, one stroke.** Fill the hopper, put the plate at the powder plane, and run one stroke with the
   vibrator off. Expect a lump of ~0.1 g and nothing after it. A stripe along the stroke means the lot is free-flowing
   enough to be dragged out without vibration (the DEM's Γ 0.5 lot would lay ~7.5 g), and the pulse in section 8 then
   needs a shutter.
2. **Motor on, one stroke, cord lifted.** Weigh what lands on the plate and the deck: the DEM says ~7.7 g per stroke
   at 12 V, a sheet about as thick as the lip gap. Measure the lip gap along the slit with feeler gauges first. The
   sheet follows it.
3. **The pulse.** Vibrator on for 0.15 s from the left park, braked, then the stroke with the motor off (the DEM
   says ~0.6 g). Weigh the slab before the cord gets to it, 20 times (`ftctl.commission.dose_spread_test` weighs the overflow, which works
   too once the dose is small). Compare the mean and CV with section 8, and repeat with the hopper full and a
   quarter full.
4. **The shake.** A high-g MEMS accelerometer (ADXL375 class, ±200 g; the far end sees up to ~40 g) on the hopper's far end at 6, 7.5, 9 and 12 V, full
   and near empty: the arm's modes should show at 105–151 and 147–203 Hz, and 9 V should be the worst. Then a
   coast-down and a braked stop, to see the resonance on the way down.
5. **The layer.** After a stroke at 40 µm, photograph the plate under raking light at the camera's resolution and
   compare the bare share with the table in section 5. With the cord still (the pulse), the base lot should leave ~55 % of the plate bare in one pass; with it shaken, as drawn, ~75 %.
6. **The powder.** Hall and Carney flow, a 5 mm table heap and tapped density for the lot, so that section 2 can
   place it between Γ 0.5 and Γ 3.

## 11. Not done, and how to resume it

Commands run from `desktop-lpbf/analysis/powder/deposit/`, with LAMMPS from Ubuntu's archive (`sudo apt install
lammps`: the 20251210 build has the GRANULAR and PYTHON packages) and `pip install mujoco numpy scipy matplotlib
pillow`; results land in `analysis/out/powder/deposit/`. A 0.4 s hopper run at l = 6 takes ~12 min on one core (the
Ø40 ~32), and a spreading stroke ~30 min (~65 at 5 MPa).

- **Refill in DEME.** Spheres added mid-run (`AddClumps` + `Update`) run away within a few ms of the first refill
  ([`gpu/README.md`](analysis/powder/deposit/gpu/README.md), item 5), so the real-size hopper runs go without it and
  last 0.2–0.3 s. Finding the cause unlocks longer real-size runs and the whole stroke at l = 2. To reproduce:
  `DEME_DEBUG_FAST=1 python gpu/hopper_deme.py run --case "t3_12V__W=1e-4"` on a P100 (the runaway shows by
  t = 0.05 s).
- **A whole stroke.** The coarse runs stop after 9–29 mm of the 140 mm stroke, so whether the pile against the cord
  keeps growing all stroke or chokes the slit is open. GPU: `t3_12V__t_end=3.6__l=2`, once refill works. CPU (~2 h):
  `python hopper_dem.py run --case "t3_12V__l=8__t_end=3.6__z_top=0.007"`.
- **The cord shaken at 12 V at real size in DEME.** The kinematic cord crushes spheres at its 11 µm low point and DEME
  aborts (section 7). It needs a cord that gives (a compliant mount, or a floor on the cord's travel), or a run that
  drops crushed spheres as LAMMPS does.
- **A wider real-size hopper slice.** The runs are 0.25 mm wide (0.5 mm as a check). A 1 mm slice (~8e5 spheres)
  would take about 7–8 h on a P100 for 0.3 s: `CASE=t3_12V__t_end=0.3 EXTRA=--no-refill sbatch -p m9g --gpus=1
  --time=10:00:00 gpu/orc/hopper.sbatch` from `~/dal_hpc` (see the README for the environment).
- **Along the slit.** Every hopper run is mid slit; the ends shake differently (section 3):
  `python hopper_dem.py run --case "t3_12V__l=6__t_end=0.4__z_top=0.007__pos=far"`, and `pos=near`.
- **The pulse's scatter, and the 0.3 s brake at real size.** One run per setting so far (the 0.15 s brake ran at real
  size, section 7). GPU: `t3_12V__W=0.00025__t_off=0.3__t_end=0.6` with `EXTRA=--no-refill`. The scatter from stroke
  to stroke needs the bench (check 3).
- **A 6 V pulse** (a weaker shake might ring down with a smaller tail): queued but not started before the cut-off:
  `python hopper_dem.py run --case "t3_6V__l=6__t_end=0.6__z_top=0.007__t_off=0.25"`.
- **A free-flowing lot under lower lips, or behind a shutter.** Whether lips 0.5 mm up stop the Γ 0.5 leak:
  `python hopper_dem.py run --case "t3_off__l=6__t_end=0.4__z_top=0.007__gamma_w=0.5__z_lip=0.0005"`. A shutter
  needs a new moving wall in `hopper_dem.py`.
- **The Ø40 with a narrower slot or lower lips.** Braked, its 3.0 mm slot keeps leaking; whether lips 1 mm up
  let it arch: `python hopper_dem.py run --case "d40_12V__l=6__t_end=0.4__z_top=0.007__t_off=0.15__z_lip=0.001"`;
  a 1.5 mm slot: add `__slit=0.0015`.
- **A brush that is a brush.** The rigid-tuft model combed through the pile (section 5). A dense brush of bending
  fibers (bonded chains, or tufts on springs) is new code in `spread_dem.brush_lines()`.
- **The full machine's roller.** Its flutes aren't drawn, so there is nothing to run until they are.
- **The spread under a real pile.** The strip pushes a 1 mm² pile; a 2× pulse leaves ~8 mm² in front of the cord:
  `python spread_dem.py run --case "cord_g40__pile=8"`.
- **The HSS blade at 30 and 50 µm, the cord at 7.5 V, a wet lot:** `python spread_dem.py run --case hss_g30` (and
  `hss_g50`, `cord_g40_7.5V`, `cord_g40_wet`).
- **A finer Hall cone** (l ≤ 3, ~25 grains across), which could tell lots apart:
  `python calib.py funnel --orifice 2.54 --l 3 --gamma 1.0 --mur 0.2`; and the l = 4 heap at Γ 0.5, μ_r 0.4:
  `python calib.py heap --l 4 --table 5 --gamma 0.5 --mur 0.4`.
- **Several layers in a row**, each spread over the last: not started.
- **The bench checks** in section 10: hardware.
