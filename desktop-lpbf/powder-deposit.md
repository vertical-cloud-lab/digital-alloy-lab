# Powder deposit: does FT-1's hopper lay an even line? (issue #346)

DEM of FT-1's vibrated hopper as drawn, and of the spread behind it, with the hopper's walls and the cord shaken the way
a MuJoCo model of the stage, arm, hopper and vibration motor says they move. The powder is calibrated against
published data for gas-atomized Al-Si powders. Nothing here has been checked on hardware. The contacts are softened and
the hopper runs use coarse grains, so read the absolute numbers as estimates and the mechanisms and trends as the
result. Sterling's question was whether the hopper can lay enough powder evenly, and whether one of the
powder-doser heads on a gantry would do better ([#347](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/347) works that idea in parallel).

## Short answer

*(Runs still going; this section is updated as they finish.)*

- **The hopper won't run short. As drawn, it lays far too much.** With the motor on, powder fills the 1.0 mm gap
  between the slit's lips and the bed, and the moving bed drags it out under the back lip as a sheet about as thick
  as that gap: its top at 0.92–0.97 mm, 0.98 mg/mm², 39 mg per mm of slit per second at 40 mm/s (Γ 1, 12 V). The line
  is even: CV 4 % per 4 mm of travel and 8 % per 2 mm, most of that the coarse grains' counting noise. It has no gaps,
  and it starts under the slit at the left park, 8 mm before the plate. ftctl runs the vibrator for the whole
  stroke, so that is 7.7 g out of the hopper for a 0.31 g layer (25×). The overflow cup and slot (~20 cm³) fill in
  about 4 layers, and the 125 cm³ hopper lasts about 23.
- **With the motor off, the slit arches and nothing comes out** (1.8 mg/mm when the plug is pulled, then nothing over
  13 mm of travel). So the motor is a valve. While it runs, the lip gap sets the outflow, not the voltage: 7.5 V gives
  28 mg/mm/s and 12 V gives 39.
- **The vibration motor shakes the cord as much as the slit** (MuJoCo, 3D). At 12 V, half full, the cord's gap over a
  40 µm layer swings from −52 to +150 µm at the far end, and it gets worse as the hopper empties.
- **The spread, not the dose, limits the layer.** The still cord at a 40 µm gap, at real particle size with Γ 1, packs
  0.22 in the gap and covers 44 % of the plate, with 11 % of it in holes wider than D50. That is what #260 found for a
  cohesive lot.

## 1. How it was modeled

| File | What it does |
|---|---|
| [`dem.py`](analysis/powder/deposit/dem.py) | the powder: AlSi10Mg, 2,680 kg/m³; the spec-limit size distribution (volume log-normal, D50 37 µm, σ_ln 0.32, cut at 20 and 75 µm: D10/D50/D90 25.5/37.1/54.8 µm, 2.7 vol% under 20 µm and 4.8 % over 63 µm, the edges of `powder-spec.md`'s ≤ 5 % each side); Hertz–Mindlin with JKR adhesion (work of adhesion Γ), rolling (SDS) and twisting resistance, viscoelastic damping set for a restitution of about 0.6, sliding friction 0.5 between particles and 0.4 on steel. Run in LAMMPS 2025-12 (GRANULAR package). |
| [`calib.py`](analysis/powder/deposit/calib.py) | calibration: a heap poured onto a 5 mm table (Girnth et al. 2024's geometry), and the Hall (2.54 mm) and Carney (5.08 mm) cones |
| [`motor_mujoco.py`](analysis/powder/deposit/motor_mujoco.py) | the stage, arm, hopper, motor and cord in MuJoCo; it writes the motion the DEM's walls follow |
| [`hopper_dem.py`](analysis/powder/deposit/hopper_dem.py) | the hopper's deposit: a 1 mm slice of the hopper, slit, cord and clamp in the hopper's frame, with the bed sliding under it at the stage's speed, so a whole stroke fits in a 37 mm box. The walls move as MuJoCo says, through LAMMPS Python variables read every step. The slice is periodic along the slit, and the hopper is topped up so its level holds. |
| [`spread_dem.py`](analysis/powder/deposit/spread_dem.py) | the spread at real particle size: a 0.4 mm-wide strip, periodic across the blade, where the cord (still or shaking as MuJoCo says), PR 266's HSS wide-nose blade or a brush pushes a pile over a rough last layer (fixed 30 µm bumps on 35 % of the floor) |
| [`budget.py`](analysis/powder/deposit/budget.py) | grams per stroke, dose factor, the overflow cup's fill and the hopper's life, from the hopper DEM's discharge rate |

**Coarse-graining.** The hopper slice can't hold real particles on this runner, so it uses particles l times larger
(l = 4 or 6), with the same density, friction, restitution and rolling resistance. Γ is scaled by l, which keeps the
bulk cohesive strength (pull-off force over particle area) the same, so cohesive arching across the slit is
preserved, while each grain's own Bond number falls as 1/l. The time step scales with l. Section 7 gives the
refinement checks. The spreading strip runs at real size (l = 1).

**Softened modulus.** E is 5 MPa in the hopper and the calibration (1 MPa in the spreading strip, checked at 5 MPa),
not 75 GPa, which keeps the time step near 1 µs. At the worst load here (a 10 mm column at 40 g of vibration), the
overlap stays under about 1 % of a diameter. Girnth et al. found the angle of repose holds down to about 75 MPa, so
E is the softest assumption here; section 7 has the check.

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
clamp. It sits in the hopper's own frame, with the bed sliding under it at the stage's speed. The walls follow the 3D
MuJoCo motion at mid slit, the hopper starts half full, and the stroke starts from the left park (−64) at 40 mm/s.
Coarse grain l = 6 (D50 0.22 mm), Γ 1 mJ/m² (the cohesive lot) unless noted. The column above the slit is 6 mm
deep (7 mm in the first run), enough that the outflow doesn't depend on it.

**The bed drags a sheet out of the slit, as thick as the gap under the lips.** Once the motor runs, powder fills the
gap between the lips and the bed. When the stage moves, the bed carries that powder out under the back lip as a
slab that rides with the bed. In the lab's frame, the slab sits still on the plate: the hopper lays a sheet about as
thick as its lip gap, the way a slot-die coater does, whatever the layer needs. The cord, 17 mm behind, then
scrapes the sheet down to the layer and pushes the rest ahead of it.

![The as-drawn T3 hopper, 12 V](analysis/out/powder/deposit/hopper_t3_12V_l6_t_end0.8_z_top0.007.gif)

What the runs show (table below, figures `hopper_*.png`):

- **As drawn, 12 V:** the gap under the lips fills during the 50 ms the motor runs before the stage moves, and from
  the first millimeter of travel the bed drags out a sheet with its top at 0.92–0.97 mm, the lip gap, at
  39 mg per mm of slit per second, 0.99 mg/mm² of plate (solid-equivalent 0.37 mm, packing ~0.39).
  The sheet's front reaches the cord after ~15 mm of travel, and from then on the cord holds it all back (in this coarse-grained model the cord stands 0.11 mm off the bed, half a coarse grain, so it passes almost nothing; section 5 does the layer at real size). Over the 29 mm run the outflow held at 39 mg/mm/s with 30 mg/mm piled against the cord. In the lab's frame the sheet starts under the slit
  at the left park, 8 mm before the plate, so the cord is fed from 8 mm before the plate's edge onward: no start-up
  gap on the plate.
- **With the lips 2 mm up** (my first reading of the assembly), the sheet is 1.7 mm and the rate ~80 mg/mm/s:
  the outflow scales with the lip gap, not with the slit's width or the motor.
- **Motor off, the slit arches and nothing more comes out.** When the plug is pulled, 1.8 mg per mm of slit drops
  into the gap under the lips, the bed drags that one lump away, and the slit stays shut for the rest of the run
  (13 mm of travel): 1.8 mg/mm in all against 39 mg/mm/s with the motor on. So in this powder (Γ 1) the motor is a
  valve. It doesn't meter: once it runs, the gap does.
- **At 7.5 V the sheet is a little thinner and looser:** its top at 0.8–0.9 mm and 0.73 mg/mm² instead of 0.98, at
  28 mg/mm/s instead of 39. The slit's vertical shake at 7.5 V is 2.9 g against 6.7 g at 12 V (half full, mid slit). So
  the voltage moves the dose by about a third. The gap sets its scale.

## 5. The spread

*(running)*

## 6. Powder per stroke

*(running)*

## 7. Fidelity

*(running)*

## 8. Remedies and costs

*(running)*

## 9. The full machine's dose path and brush

*(running)*

## 10. Bench checks

*(to come)*

## 11. Not done, and how to resume it

*(to come)*
