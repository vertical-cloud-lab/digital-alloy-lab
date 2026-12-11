## Thermal on FT-1T3's bed: the 112 x 51 plate at 200 °C, warm-up and heater supply, the bars' dwell, and the Ø25 sleeve

Finite-element heat transfer of FT-1's T3 bed as the CAD draws it at commit e03178c. The model covers:

- the 112 x 51 substrate and its heater plate in the 132 x 91 x 40 well block (112.2 x 51.2 R5 bore);
- 4 + 4 Ø6 x 20 mm 50 W cartridges: four in the plate, four in the block;
- the 304 slot nozzle and exhaust collector (MK-27) bolted to the block top, with 86 L/min of argon through them;
- the X-LSM150B at x 6.25, y 106, and the rest of the box as for the Ø40.

The Ø25 sleeve in the Ø40 well (`bed='d25'`) is covered at the end. Script: [`../../fea/ft_thermal.py`](../../fea/ft_thermal.py)
with `--bed t3` (or `--bed d25`). Numbers: [`thermal_t3.json`](thermal_t3.json). The Ø40 cassette's results
([`thermal.md`](thermal.md), [`thermal.json`](thermal.json)) are unchanged. Re-run on this commit with the X-LSM150B,
they give 11.0 + 45.8 W, as before.

**Update: MK-27 as drawn** (commit 262e1da, run on 2535e1a). The nozzle and collector are now drawn as made:

- 6061 bodies from z 2, on 2 mm PEEK base plates (MK-27b/d);
- the base plates close the slot channel, the plenum and the manifold from below, so the argon also runs over PEEK
  there;
- the nozzle body is x ±67.5 and the well block 136 long.

The rows marked *as drawn* re-run these cases on that geometry:

- steady with the argon on (lasing), steady idle, and the 4 + 4 warm-up (on 2535e1a);
- the bars' laser cases (on 6b02246): the steady sweep, the layer transients with no dwell and with the +10 K
  dwell, and the block-offset sweep. 6b02246 adds MK-27's screen pack and deflector pin, which the thermal
  stand-in leaves out.

The other rows are kept as first run on e03178c: the 304 stand-ins with bare joints, and with 3 mm PEEK spacers.

### Short answer

- **MK-27 as drawn: 31.3 + 77.2 = 108.5 W with the argon on, and 24.1 + 62.3 = 86.4 W idle** (plate + block, fan).
  - That is within 2.5 W of the 3 mm spacer case (106.0 / 87.5 W). The 2 mm PEEK base plates do the spacers'
    job.
  - The block spans **196.4-202.7 °C (6.2 K)** with the argon on, and 197.5-201.9 °C (4.4 K) idle.
  - The argon leaves the nozzle at 36 °C and the collector's ports at **63 °C**. It carries 46.6 W out.
  - The top face over the blanks spans 0.65 K with the argon on and 0.25 K idle. The nozzle body averages 46 °C
    and the collector 79 °C.
  - Warm-up (4 + 4, 400 W): the substrate is at 199 °C after **8.9 min**, and the block thermocouple after
    **15.1 min**.
  - **The HRP-600-24 choice does not change.** The warm-up still draws 400 W (67 % of its rating), and its steady
    duty is 14-18 %. Laser heat only lowers what the heaters draw.
  - **The dwell results stand** (the laser cases re-run as drawn). +10 K on the blanks' cycle mean allows
    **46.1 W** absorbed (46.6 W in the first run): **54.1 s layers at A = 0.3 to 108.3 s at A = 0.6, 5.5-11.0 h**
    for the bars' 11 mm. The block heater keeps 46-73 W in hand inside the +5 to +20 K bands.
  - **No dwell at A = 0.6 (125 W) has no block-heater headroom as drawn.** The block heater switches off at about
    116 W absorbed (A ≈ 0.56 with no dwell). At A = 0.6 it is off from 7 min in, and the block drifts to 210.9 °C.
    The blanks' cycle mean reaches +52 K after 16 min and +59 K at the plateau, against +50 K in the first run,
    which kept 46 W in hand. At A = 0.3 with no dwell (+18 K) the block heater keeps 49 W.
  - **ftctl:** one value in `for_bed("t3")` changes. `block_JK` goes from 581 to 616 J/K for the 136 mm block (see
    The bars' dwell).
- **Heater power at the set point, MK-27 as first drawn** (304, bare joints, e03178c). This holds the substrate top
  center and the block thermocouple at 200 °C, with the fan (box air 39 °C) and the argon on.
  - It takes **30.2 W in the plate and 134.6 W in the block: 165 W**. Idle, with the argon off, it is 24.6 + 92.5 =
    117 W. In still air (box air 71 °C) it is 148.6 W with the argon on.
  - The plate's four cartridges are 6.6 times what it needs.
  - The block's four carry 67 % of their 200 W with the argon on.
  - The plate thermocouple reads 201.4 °C when the substrate top is at 200 °C.
- **Where it goes** (bare joints). 92 W of the block's heat flows by conduction into the 304 nozzle and collector bolted to its top. The argon running
  through them carries 71 W of it out, and the argon over the bed picks up another 18 W. In all, **89 W leaves in
  the argon**, which is heated from 25 °C to 97 °C at the exhaust. The box air gets 71 W, and the floor 5 W.
- **Insulating spacers under the nozzle and collector are the biggest change available** (3 mm of PEEK modeled).
  - Heater power drops to **106 W** with the argon on (87 W idle).
  - The block's spread drops from 16 K to 7 K.
  - The exhaust leaves at 62 °C instead of 97 °C.
  - The whole bed reaches 199 °C 3.7 min sooner.
  - MK-27 as drawn has them: its 2 mm PEEK base plates give 108.5 W with the argon on and 86.4 W idle.
- **Uniformity.** Over the three blanks (plate-local x −52..52, y −22.5..22.5) the top face is **199.66-200.44 °C
  (0.78 K)** with the argon on, and 0.29 K with it off.
  - The ends run 0.23 K *warmer* than the middle, not cooler.
  - The larger difference is front to back. The upstream bar, nearest the nozzle, averages 199.89 °C and the
    downstream bar 200.27 °C.
  - No cartridge needs to move for the plate's sake.
- **The block's spread is 16 K** (190.1-206.1 °C) with the argon on, and 6.4 K with it off. The front long wall
  under the nozzle runs coolest: 192.8 °C at its middle and 190.1 °C at its top edge. The block is warmest at the
  cartridges, at 206 °C.
- **Zaber stages (50 °C rating).**
  - The **X-LSM150B takes the box air's temperature**: 36.7 °C mean and 39.0 °C max with the fan, but 58.7 °C mean
    and 71.0 °C max in still air.
  - The X-VSR20A platform sits at 26.6 °C (27.8 °C in still air).
  - This bed's own load would set the box air at 31.6-35.4 °C with the fan, but 47-60 °C in still air. That is over
    50 °C when idle, so **the fan is needed**, as for the Ø40.
- **Warm-up from 20 °C (all 8 cartridges, 400 W).**
  - The substrate is at 199 °C after **9.6 min**, and within ±1 K after 12.9 min.
  - The block thermocouple is at 190 °C after 9.8 min and at **199 °C after 18.5 min**. The block is the slow part.
  - Capping the plate at 150 W (350 W in all) adds 1-2 min. Capping it at 100 W (300 W) adds 3-5 min.
  - **Moving two cartridges from the plate to the block (2 + 6, still 400 W)** brings the whole bed to 199 °C in
    13.8 min, and the plate stays within 5 K of the block on the way up.
  - With MK-27 as drawn, the 4 + 4 brings the substrate to 199 °C in 8.9 min and the block in 15.1 min.
- **Supply.** Eight 50 W cartridges draw 400 W, 16.7 A at 24 V, against the LRS-350-24's 14.6 A.
  - The LRS-350-24 would only work with the controller capping the total, with no margin for cartridge tolerance.
  - A **600 W supply (HRP-600-24 class)** runs all eight at 67 % of its rating during warm-up. Its steady duty is
    88-165 W (15-28 %), or 86-109 W (14-18 %) with MK-27 as drawn.
- **The bars' dwell.** Inputs: 8,321 J delivered per layer into three 104 x 13 mm bars at build_time_v2.py's starting
  set, with 33.0 s of laser-on time in a 39.9 s layer (83 %).
  - With no dwell, the blanks' mean climbs to **+18 K at A = 0.3** (62.6 W absorbed) and **+50 K at A = 0.6**
    (125 W).
  - Keeping the cycle mean within +10 K allows **46.6 W** absorbed. That means a **54 s layer at A = 0.3 to a 107 s
    layer at A = 0.6** (14-67 s of dwell), or **5.5-10.9 h** for the bars' 11 mm against 4.1 h with no dwell.
  - The Ø40 allows only 14.0 W (16-32 s layers) for its 746 J coupons. The T3 allows 3.3 times the absorbed heat,
    but each layer of the bars brings 11 times the energy.
  - At A = 0.6 a layer lifts the blanks' mean by 18 K, so the band has to apply to the cycle mean, not the peak.
  - These are the first run's numbers. As drawn they are +18 / +59 K with no dwell, 46.1 W allowed, 54-108 s
    layers and 5.5-11.0 h.
- **What helps the dwell most.** Run the block 20 K below the plate, with the plate heater off, during a build.
  - This allows **82.8 W**: no dwell at A = 0.3, a 60 s layer at A = 0.6, and 4.1-6.2 h for 11 mm.
  - As drawn it allows 82.3 W (a 61 s layer at A = 0.6, 4.1-6.2 h). The block heater keeps ~16 W there, and runs
    out at about 100 W absorbed, the +20 K row.
- **Ø25: yes.** One 50 W axial cartridge carries **7.4 W** at the set point (15 % duty), and the Ø40 block's
  4 x 50 W carry 49.7 W.
  - The Ø24.8 top is within 0.06 K.
  - From 20 °C, the substrate is at 199 °C after **8.4 min** and settled within ±1 K after 12.2 min. The block
    thermocouple is at 199 °C after 11.2 min.

**Recommended for the CAD** (`cad/ft_model.py` not edited here):
1. Insulating spacers (about 3 mm, PEEK or glass-mica) between the block top and the nozzle and collector, with as
   few stainless screws as hold them. **Done in 262e1da** as MK-27's 2 mm PEEK base plates. The FE gives 108.5 W
   with them, against 106.0 W with 3 mm spacers and 165 W with bare joints.
2. An HRP-600-24-class supply for the heaters.
3. Two of the plate's cartridges moved to the block, giving 2 + 6:
   - plate: 2 x Ø6 x 20 from below at plate-local (±36, 0), on the center line between the drawn rows;
   - block: the four drawn, plus 2 x Ø6 x 20 upright from below into the middles of the long walls at (0, ±35.55),
     z −40 to −20 under the top, beneath the nozzle and the collector where the block runs coolest. They clear the
     Macor standoffs at (±48, ±40), but the leads need room in the gap under the block.

   The drawn 4 + 4 layout also works. Option 3 is about warm-up time and the block's cool spots, not capacity.
   With MK-27 as drawn the block spreads only 6.2 K, so option 3 is now mainly about warm-up time. The 2 + 6 was
   not re-run as drawn.

### Steady at 200 °C

The plate loop and the block loop hold the substrate top center and the block thermocouple (in the −x end wall, 8 mm below the top) at
200 °C. FE on 70k nodes; the as-drawn rows use 80k, which includes the meshed PEEK base plates. The first six rows
are MK-27 as first drawn (304, on e03178c): bare joints, then 3 mm PEEK spacers.

| Case | Plate + block = total (W) | Plate TC (°C) | Over the blanks: range / ends − middle (K) | Block, min-max (°C) | X-LSM150B mean / max (°C) | X-VSR20A platform (°C) | Argon out (°C) | Box-air load (W) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fan, argon on (lasing) | **30.2 + 134.6 = 164.8** | 201.44 | 0.78 / +0.23 | 190.1-206.1 | 36.7 / 39.0 | 26.6 | 96.7 | 71.0 |
| Fan, argon off (idle) | 24.6 + 92.5 = 117.0 | 201.05 | 0.29 / +0.19 | 196.3-202.7 | 36.7 / 39.0 | 26.6 | - | 112.1 |
| Still air, argon on | 27.5 + 121.0 = 148.6 | 201.39 | 0.75 / +0.21 | 190.6-205.8 | 58.7 / 71.0 | 27.8 | 97.7 | 43.0 |
| Still air, argon off | 19.6 + 73.1 = 92.8 | 200.83 | 0.23 / +0.14 | 197.0-202.1 | 58.7 / 71.0 | 27.8 | - | 77.3 |
| Fan, argon on, spacers | **30.8 + 75.2 = 106.0** | 201.56 | 0.68 / +0.21 | 196.0-203.1 | 36.7 / 39.0 | 26.6 | 62.1 | 55.2 |
| Fan, argon off, spacers | 23.8 + 63.6 = 87.5 | 201.04 | 0.27 / +0.17 | 197.1-202.0 | 36.7 / 39.0 | 26.6 | - | 82.6 |
| **Fan, argon on, MK-27 as drawn** | **31.3 + 77.2 = 108.5** | 201.55 | 0.65 / +0.21 | 196.4-202.7 | 36.7 / 39.0 | 26.6 | 62.6 | 56.9 |
| Fan, argon off, MK-27 as drawn | 24.1 + 62.3 = 86.4 | 201.03 | 0.25 / +0.16 | 197.5-201.9 | 36.7 / 39.0 | 26.6 | - | 81.5 |

The box air is 39 °C with the fan and 71 °C in still air, as in the study and the Ø40 FE. In the still-air rows the
hotter box air cuts the load.

The box-air load is what heats the box air: the heaters' total less what the argon carries out and what the floor
passes to the room. Put the fan rows' loads into the study's lumped box (hA 10.7 W/K with the fan, 3.2 W/K still),
and this bed alone sets the box air at:

| Case | Fan | Still air |
|---|---:|---:|
| Argon on | 31.6 °C | 47.1 °C |
| Idle | 35.4 °C | 59.8 °C |
| With spacers | 30.1-32.7 °C | 42.1-50.6 °C |
| MK-27 as drawn | 30.3-32.6 °C | 42.7-50.3 °C |

The study's 39 °C and 71 °C add the laser and other loads. They are kept here so the cases compare with the Ø40.

**Where the heat goes** (fan, argon on). As drawn, "nozzle and collector" includes their PEEK base plates, which
floor the slot channel, the plenum and the manifold:

| Path | Bare joints (W) | MK-27 as drawn (W) |
|---|---:|---:|
| Plate heaters → plate stack | 30.2 | 31.3 |
| Plate stack → its top and edges (cross-flow, radiation) | 21.1 | 23.1 |
| Plate stack → block (the 0.1 mm gap and the rope seal) | 6.6 | 5.7 |
| Plate stack → rod | 2.5 | 2.5 |
| Block heaters → block (plus the plate stack's share, above) | 134.6 | 77.2 |
| Block → nozzle and collector, through the joints (bare: 2,000 W/m²K; as drawn: 2 mm PEEK) | **91.8** | **30.8** |
| Block → its own faces (natural convection, radiation, its top in the cross-flow) | 46.8 | 49.5 |
| Block → Macor standoffs | 2.6 | 2.6 |
| Nozzle and collector → argon inside them | 70.7 (nozzle 43.8, collector 26.9) | 25.1 (nozzle 14.2, collector 11.0) |
| Nozzle and collector → their outer faces | 21.0 | 5.7 |
| Argon over the bed (substrate and block top) | 18.1 | 21.5 |
| **Out with the argon** | **88.8** | **46.6** |
| Into the box air | 71.0 | 56.9 |
| Through the box floor to the room | 4.9 | 4.9 |

**The argon** (86 L/min, 1.24 W/K):

| Point | Bare joints | With spacers | MK-27 as drawn |
|---|---:|---:|---:|
| Cylinder | 25 °C | 25 °C | 25 °C |
| Plenum and distributor holes | +34.8 W | +11.4 W | +6.8 W |
| Slot channel | +8.3 W | +2.8 W | +7.2 W |
| Nozzle exit | 60 °C | 37 °C | 36 °C |
| Over the bed (mean) | 68 °C | 45 °C | 45 °C |
| Collector inlet | 75 °C | 54 °C | 54 °C |
| Out of the collector's ports | **97 °C** | 62 °C | **63 °C** |
| Nozzle body, mean | 137 °C (304) | 62 °C (304) | 46 °C (6061) |
| Collector body, mean | 165 °C (304) | 87 °C (304) | 79 °C (6061) |

Most of the bare nozzle's 43.8 W goes in at the plenum and the distributor holes (34.8 W). The 1/2 in. exhaust hoses,
the tee and whatever filter sits on the exhaust should be rated for about 100 °C, or have the spacers. The warmer
argon does not hurt the plate: the spread over the blanks is 0.78 K with the 60 °C argon and 0.68 K with the 37 °C
argon.

As drawn, the exhaust leaves at 63 °C. Half of the nozzle's 14.2 W goes in at the slot channel (7.2 W), whose PEEK
floor sits on the 200 °C block. The base plates run from 197-199 °C where they sit on the block down to 38 °C
(the nozzle's) and 69 °C (the collector's). Their means are 103 °C and 141 °C. The slot channel's pickup in the first two columns is
understated (see Method).

**Uniformity.** The profile along the plate (figure, bottom) is flat to 0.3 K. The ends sit 0.2 K above the middle,
and the cartridges at x ±36 hold the ends up. The spread over the blanks is front to back: the bars average 199.89,
200.13 and 200.27 °C from the nozzle side to the collector side. The cross-flow's heat-transfer coefficient is
highest at the slot exit and falls off downstream. The coolest spot, 199.6 °C, is the middle of the upstream edge.
The cross-flow is strongest there, the cartridges are 36 mm away on each side, and the rod draws 2.5 W from the
plate's middle at (0, −8.5).

**The block** spreads 190.1-206.1 °C with the argon on, and the bore wall 192.0-204.2 °C.

| Part of the block (argon on) | °C |
|---|---:|
| Coldest point: the front face's top edge, under the nozzle | 190.1 |
| Front long wall, middle | 192.8 |
| Front long wall, ends | 196.5-197.3 |
| Back long wall, middle, under the collector | 199.6 |
| Back long wall, ends | 202.8 |
| Hottest point: at a cartridge | 206.1 |

With the spacers the block spans 196.0-203.1 °C, and with the argon off 196.3-202.7 °C. With MK-27 as drawn it
spans 196.4-202.7 °C with the argon on (the bore wall 196.8-201.2 °C), and 197.5-201.9 °C idle.

**Clearance.** At the set point the plate is 3-4 K warmer than the bore's long walls. That closes the 0.1 mm
per-side end clearance along x by 4-5 µm (1-2 µm idle). The worst cases are below: −41 µm during the 4 + 4 warm-up, and
−61 µm with 125 W of laser heat and no dwell.

**Other parts.** The gland O-rings run at 50/41 °C with the fan and 64/54 °C in still air, as for the Ø40. The rod
carries 2.5 W down from the plate. The X-VSR20A's stage body sits at 26.0 °C.

![Plate top at the set point](thermal-t3-plate.png)

*Top: the substrate's top face at the set point, argon on (fan, bare joints). The three rectangles are the blanks.
Circles mark the plate's four cartridges, × the plate TC, and the square the rod socket. Bottom: the top face along x,
averaged across the blanks, argon on and off.*

### Warm-up and the heater supply

The bed warms from 20 °C under PI, with the argon off (idle purge) and the box air at 39 °C. The loops are the Ø40's,
with gains as fractions of each group's full power. Each variant below caps a group's total power. The 2 + 6 and
4 + 6 rows put the block's 300 W through the four drawn cartridge positions, which is a fair stand-in for the warm-up
time but not for where the heat goes. FE on 46k nodes; the as-drawn row uses 53k. All rows but the last are MK-27
as first drawn (304, on e03178c).

| Heaters (plate + block) | W | Substrate at 190 / 199 °C | Substrate within ±1 K | Block TC at 190 / 199 °C | Plate ahead of the block, max | End clearance change, min |
|---|---:|---:|---:|---:|---:|---:|
| **4 + 4 x 50 W** (the drawn layout), bare joints | 200 + 200 | 8.1 / **9.6 min** | 12.9 min | 9.8 / **18.5 min** | 31 K | −41 µm |
| Plate held to 150 W (the LRS-350-24's 350 W) | 150 + 200 | 10.0 / 11.5 min | 14.4 min | 11.0 / 19.6 min | 18 K | −24 µm |
| Plate held to 100 W (2 + 4) | 100 + 200 | 12.8 / 14.6 min | 14.6 min | 12.7 / 21.2 min | 6.5 K | −8 µm |
| **2 + 6 x 50 W** | 100 + 300 | 9.9 / 11.7 min | 11.7 min | 8.7 / **13.8 min** | 4.8 K | −6 µm |
| 4 + 6 x 50 W | 200 + 300 | 6.8 / 7.9 min | 7.9 min | 7.1 / 12.9 min | 16 K | −20 µm |
| 4 + 4, spacers under the nozzle and collector | 200 + 200 | 7.4 / 8.6 min | 10.9 min | 8.3 / **14.8 min** | 22 K | −29 µm |
| **4 + 4, MK-27 as drawn** (6061 on 2 mm PEEK) | 200 + 200 | 7.6 / **8.9 min** | 11.5 min | 8.7 / **15.1 min** | 24 K | −32 µm |

- The block is the slow part. With 4 x 50 W the block TC reaches 190 °C in 9.8 min, then takes another 8.7 min to
  reach 199 °C.
  - That last part is the PI's integral time of 400 s, so a feed-forward of the block's steady power, or a shorter
    integral time, would trim it.
  - The time to 190 °C is set by the heat: the block holds 581 J/K and its nozzle and collector another 231 J/K.
    As drawn, the 136 mm block holds 616 J/K.
- The 2 + 6 layout gets both loops to 199 °C within 2 min of each other. In the 2 + 6 run the block leads at first,
  which opens the clearance by up to 21 µm, and the plate never runs more than 5 K ahead.
- The spacers decouple the nozzle and collector's 231 J/K and cut the steady load. They save 3.7 min with the same 4 + 4.
- MK-27 as drawn does the same. Its 6061 bodies hold 115 J/K behind the PEEK, and the block thermocouple is at
  199 °C after 15.1 min, 3.4 min sooner than with bare joints.
- The steady load at the end of the hour is 25.7 + 91.2 = 117 W idle (24.7 + 62.8 W with spacers, 24.1 + 62.7 W as
  drawn). The first hour takes 0.59 MJ (0.48 MJ with spacers or as drawn).
- The X-VSR20A's platform comes within 1 K of its final 26.5 °C after 60 min and within 0.5 K after 82 min (85 min
  on the Ø40). That is the room warming it, not the bed.

![Warm-up](thermal-t3-warmup.png)

*Warm-up from 20 °C: substrate top (solid) and block TC (dashed); total heater power; the change in the 0.1 mm
end clearance along x, where negative means closing. Four of the table's rows are drawn: the 4 + 4 with bare joints,
the 150 W plate cap, the 2 + 6, and the 4 + 4 with MK-27 as drawn.*

**The supply.** At 24 V a 50 W cartridge draws 2.08 A.

| Load | Power | Current at 24 V |
|---|---:|---:|
| All eight cartridges on (warm-up) | 400 W | 16.7 A |
| Steady, fan, argon on (the worst case) | 165 W | 6.9 A |
| Steady with spacers | 88-106 W | 3.7-4.4 A |
| Steady, MK-27 as drawn (idle to lasing) | 86-109 W | 3.6-4.5 A |

- **LRS-350-24** (350 W, 14.6 A): short by 2.1 A at nominal power, and cartridges commonly come 5-10 % over their
  rated power at 24 V. It could only run the bed with the controller capping the sum. The 150 W plate cap is that
  case: 1-2 min slower, with no headroom left for tolerance or any other 24 V load.
- **HRP-600-24 class** (600 W):
  - 400 W is 67 % of its rating, with ~200 W of headroom during warm-up;
  - steady duty is 15-28 % (14-18 % with MK-27 as drawn);
  - a 4 + 6 layout (500 W) would still fit, at 83 %.

  **Use the 600 W supply.** MK-27 as drawn does not change this: the warm-up still draws all 400 W, and the
  LRS-350-24 is still short.

**Cartridge count and layout.**
- **Keep eight cartridges.** Fewer only slows the warm-up: 6 x 50 W takes 21 min. Eight at 400 W already carries the
  worst steady load, 165 W, 2.4 times over (109 W as drawn, 3.7 times).
- **The plate's four are oversized** (30 W needed of 200 W). During a build the plate heater is off as soon as the
  laser brings 32 W, and A = 0.3 brings 47-63 W. Two in the plate (100 W, 3.3 times the steady need) are enough.
- **The block's four set the warm-up and run at 67 % duty.** With the argon on, the middle of the front wall, under
  the nozzle, runs at 193 °C against 197-203 °C at the walls' ends. As drawn, they run at 39 % duty (77.2 of
  200 W), and the whole block stays within 196.4-202.7 °C.
- **Proposed layout:**
  - Plate: 2 x Ø6 x 20 from below at plate-local (±36, 0). These are 14 mm in from the dowels at (±50, 0) and clear
    of the TC hole at (0, 13) and the rod socket.
  - Block: the four drawn (along x at y ±35.55, z −20), plus 2 x Ø6 x 20 upright from the block's underside into the
    middles of the long walls at (0, ±35.55), z −40 to −20. Those heat the walls under the nozzle and collector.

  The FE ran this as 100 W in the plate and 300 W in the block through the drawn positions. It did not run the new
  positions, so the block's spread with them is not computed. It would be lower than with 4 x 50 W at the ends.
  Spacers and the 2 + 6 layout together were not run.

### The bars' dwell

**Inputs.**
- The parameters are build_time_v2.py's starting set, scan_program.py's `PSETS['nominal']`:
  - hatch: 255 W at 1.25 m/s, 0.10 mm apart, 30 µm layers;
  - contours: 150 W at 0.8 m/s.
- Over 40 layers this delivers 8,321 J a layer into the three 104 x 13 mm bars (8,234-8,394 J), with 33.0 s of
  laser-on time and 34.3 s of scan list.
- The X-LSM150B's recoat (140.5 mm between the T3 parks, 1,000 mm/s², spread at 40 mm/s) adds 5.6 s. That makes a
  **39.9 s layer, laser on 83 %** of it.
- FT-1's absorptivity is A = 0.3-0.6. That is 2,496-4,993 J absorbed a layer, or 62.6-125.2 W averaged over a
  layer with no dwell.
- In the FE, the bars are scanned in turn, downstream first. Each gets its third of the layer's absorbed energy as a
  uniform flux over its footprint during its 11 s. Both heater loops stay under PI.
- The case is pz 0, the first layers: the heat lands on the bare substrate. FE on 46k nodes, with 1 s steps.
- **Two runs.** The first run is MK-27 as first drawn (304, bare joints, on e03178c). The *as drawn* rows re-run
  every laser case on 6b02246 with MK-27 as drawn (6061 on 2 mm PEEK base plates), on 53k nodes.

**Steady at a mean absorbed power** (the FE sweep, heaters under PI, argon on):

| Absorbed (W) | 0 | 10 | 20 | 30 | 45 | 62.6 (A = 0.3) | 90 | 125.2 (A = 0.6) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Blanks' mean (°C), first run | 200.1 | 200.9 | 201.8 | 202.6 | 209.2 | 218.0 | 231.7 | 249.1 |
| Plate heater (W), first run | 31.8 | 21.9 | 12.0 | 2.2 | 0 | 0 | 0 | 0 |
| Block heater (W), first run | 132.5 | 132.4 | 132.4 | 132.3 | 120.5 | 104.2 | 79.0 | 46.7 |
| End clearance change (µm), first run | −5 | −5 | −5 | −5 | −13 | −23 | −39 | −59 |
| **Blanks' mean (°C), as drawn** | 200.1 | 200.9 | 201.8 | 202.6 | 209.4 | 218.2 | 231.9 | **259.2** |
| Plate heater (W), as drawn | 31.3 | 21.4 | 11.5 | 1.6 | 0 | 0 | 0 | 0 |
| **Block heater (W), as drawn** | 77.3 | 77.3 | 77.2 | 77.2 | 65.0 | 48.8 | 23.8 | **0 (off)** |
| Block TC (°C), as drawn | 200.0 | 200.0 | 200.0 | 200.0 | 200.0 | 200.0 | 200.0 | **210.9** |
| End clearance change (µm), as drawn | −3 | −3 | −3 | −3 | −11 | −21 | −37 | −56 |

The first ~32 W of laser heat only replace the plate heater. Above that, the blanks' mean rises 0.49 K per W. The
plate stack passes ~2.0 W/K to the block: 92 W across 45 K at 125 W absorbed. Compare 0.83 W/K for the Ø40. In the
first run the block heater never switches off: at 125 W it still carries 47 W, so the block holds 200 °C.

**As drawn**, the blanks follow the first run's curve to within 0.3 K up to 90 W, and the plate stack passes the
same ~2.0 W/K to the block (88 W across 43 K at 125 W). The block heater starts from 77 W instead of 132 W, and
falls by 0.91 W per W absorbed above 45 W, so it **switches off at about 116 W absorbed**. With no dwell that is
A ≈ 0.56. Above that the block rises above its set point. At 125.2 W (A = 0.6, no dwell) both heaters are off, the
block settles at 210.9 °C, and the blanks' mean at 259.2 °C (+59 K, against +49 K in the first run).

**No dwell** (39.9 s layers, 24 layers = 16 min; the climb has a time constant of ~5 layers):

| | A = 0.3 (62.6 W), first run | A = 0.3, as drawn | A = 0.6 (125.1 W), first run | A = 0.6, as drawn |
|---|---:|---:|---:|---:|
| Blanks' mean, cycle mean at the plateau | **218.2 °C (+18 K)** | **218.5 °C (+18 K)** | **249.9 °C (+50 K)** | **252.2 °C at 16 min, still climbing; 259.2 °C (+59 K) at the plateau** |
| Blanks' mean within a layer | 215.4-219.5 °C | 215.7-219.8 °C | 244.3-252.4 °C | 246.2-254.8 °C |
| Hottest point of the blanks | 224.2 °C | 224.5 °C | 262.2 °C | 264.6 °C |
| Plate TC | 214.6-215.0 °C | 215.0-215.4 °C | 241.9-242.6 °C | 243.9-244.9 °C |
| Block heater / block TC max | 104 W / 200.7 °C | 49 W / 200.8 °C | 46 W / 202.2 °C | **0 W from 7 min / 204.3 °C at 16 min, 210.9 °C at the plateau** |
| End clearance change, min | −24 µm | −22 µm | −61 µm (of 100) | −57 µm |

**The block heater's headroom with no dwell, as drawn.** At A = 0.3 it carries 49 W of its 200 W, so the block holds
200 °C. At A = 0.6 it has none. It switches off 7 min into the build. The block then drifts up on its own time
constant: 204.3 °C after 24 layers, and 210.9 °C at the plateau, where it would need about −8 W to hold 200 °C. The
first run kept 46 W in hand at A = 0.6. Either way the plate TC passes ftctl's 225 °C soft limit with no dwell at
A = 0.6, so that case is not one the machine would run; the dwell rule keeps it out.

**Shortest layer period** (as for the Ø40). The cycle mean is the steady state at the mean absorbed power,
interpolated from the sweep. Build hours are for the bars' 11 mm, 367 layers of 30 µm. With no dwell the build is
4.1 h.

| Band over 200 °C | What is held | Run | Allowed (W) | A = 0.3 | A = 0.45 | A = 0.6 | 11 mm |
|---|---|---|---:|---:|---:|---:|---:|
| +5 K | blanks' mean, cycle mean | first run | 35.5 | 70.3 s | 105.5 s | 140.6 s | 7.2-14.3 h |
| +5 K | blanks' mean, cycle mean | as drawn | 35.3 | 70.7 s | 106.1 s | 141.4 s | 7.2-14.4 h |
| **+10 K** | **blanks' mean, cycle mean** | first run | **46.6** | **53.6 s** (13.7 s dwell) | 80.4 s (40.5 s) | **107.1 s** (67.2 s) | **5.5-10.9 h** |
| **+10 K** | **blanks' mean, cycle mean** | **as drawn** | **46.1** | **54.1 s** (14.2 s dwell) | 81.2 s (41.3 s) | **108.3 s** (68.4 s) | **5.5-11.0 h** |
| +20 K | blanks' mean, cycle mean | first run | 66.6 | 39.9 s (no dwell) | 56.2 s | 75.0 s | 4.1-7.6 h |
| +20 K | blanks' mean, cycle mean | as drawn | 66.1 | 39.9 s (no dwell) | 56.6 s | 75.5 s | 4.1-7.7 h |
| +10 K | hottest point of the blanks, cycle mean | first run | 45.8 | 54.5 s | 81.8 s | 109.0 s | 5.6-11.1 h |
| +10 K | hottest point of the blanks, cycle mean | as drawn | 45.4 | 55.0 s | 82.5 s | 110.0 s | 5.6-11.2 h |
| +10 K | plate TC (what a dwell rule reads) | first run | 55.3 | 45.1 s | 67.7 s | 90.3 s | 4.6-9.2 h |
| +10 K | plate TC (what a dwell rule reads) | as drawn | 54.7 | 45.6 s | 68.5 s | 91.3 s | 4.6-9.3 h |
| +10 K | blanks' mean, peak (half the swing on top) | first run | 39.1 at A = 0.3 | 63.9 s | - | 432 s (11.5 W): not practical | 6.5 h at A = 0.3 |
| +10 K | blanks' mean, peak (half the swing on top) | as drawn | 38.7 at A = 0.3 | 64.6 s | - | 446 s (11.2 W): not practical | 6.6 h at A = 0.3 |

**The dwell results stand as drawn.** Every band allows 0.2-0.6 W less than in the first run. That lengthens a
layer by at most 1.2 s, apart from the peak band at A = 0.6, which was impractical anyway. The +10 K builds take
5.5-11.0 h instead of 5.5-10.9 h. Inside these bands (35-66 W absorbed) the block heater keeps 46-73 W in hand as
drawn, so the block holds 200 °C.

The FE transients at the +10 K periods confirm the interpolation:

- **At A = 0.3:** the cycle mean settles at 210.1 °C. Within a layer the blanks' mean swings 6.8 K (206.1-213.0 °C),
  the hottest point reaches 217.7 °C, and the plate TC moves 1.3 K. As drawn (54.1 s layers): 210.0 °C, a 7.0 K
  swing (206.1-213.0 °C), 217.9 °C at the hottest point, and the plate TC moves 1.4 K. The block heater carries
  62-64 W.
- **At A = 0.6:** the cycle mean settles at 210.0 °C. The swing is **17.9 K** (202.9-220.8 °C), the hottest point
  reaches 230.6 °C, and the plate TC moves 6.7 K. As drawn (108.3 s layers): 210.0 °C, an 18.0 K swing
  (202.9-221.0 °C), 230.8 °C at the hottest point, and the plate TC moves 6.8 K. The block heater carries 55-67 W.

A layer of the bars at A = 0.6 is 5 kJ into a 404 J/K plate stack: 12 K as one lump, and more at the top. So at
A = 0.6 a band on the peak is out of reach at any dwell, as for the Ø40's bare substrate. The band belongs on the
cycle mean or on the plate TC. With 11 mm of bars built and powder round them, the swing at the substrate falls;
on the Ø40, 15 mm of coupons cut it by 6 times.

![Laser heat](thermal-t3-laser.png)

*Left: the blanks' mean over the layers. No dwell is 39.9 s layers; the +10 K dwell runs at 53.6 s and 107.1 s
(54.1 s and 108.3 s as drawn). Heaters under PI. Solid lines are the first run, dashed lines MK-27 as drawn. Right:
the shortest layer period that holds the blanks' cycle mean within each band: bars for the first run, circles as
drawn.*

**Against the Ø40** ([`thermal.md`](thermal.md), case 3):

| | Ø40, five coupons | T3, three bars (first run) | T3, MK-27 as drawn |
|---|---:|---:|---:|
| Energy delivered a layer | 746 J | 8,321 J (11 times) | 8,321 J |
| No-dwell layer | 6.46 s | 39.9 s | 39.9 s |
| Plate heater at idle (what the laser displaces first) | 11.0 W | 31.8 W | 31.3 W |
| Plate stack → block | 0.83 W/K | ~2.0 W/K | ~2.0 W/K |
| No dwell, cycle-mean excess at A = 0.3 / 0.6 | +40 / +106 K | **+18 / +50 K** | **+18 / +59 K** (the block heater off at A = 0.6) |
| Allowed at +10 K (cycle mean) | 14.0 W | **46.6 W** (3.3 times) | **46.1 W** |
| Layer period at +10 K, A = 0.3 / 0.6 | 15.9 / 31.9 s | **53.6 / 107.1 s** | **54.1 / 108.3 s** |
| Dwell share of the layer at +10 K | 59-80 % | 26-63 % | 26-63 % |

The T3 runs much closer to its band with no dwell. It needs a dwell of only 26-63 % of each layer, against 59-80 %
for the Ø40. Each layer is longer, so the build is long in hours.

**Running the block 20 K below the plate** (block TC 180 °C, plate heater held off, FE sweep at 30-125 W):

| Held | Run | Allowed (W) | A = 0.3 | A = 0.45 | A = 0.6 | 11 mm |
|---|---|---:|---:|---:|---:|---:|
| Blanks' mean at 200 °C exactly | first run | 62.8 | - | - | - | - |
| Blanks' mean at 200 °C exactly | as drawn | 62.4 | - | - | - | - |
| +5 K | first run | 72.8 | 39.9 s (no dwell) | 51.4 s | 68.6 s | 4.1-7.0 h |
| +5 K | as drawn | 72.3 | 39.9 s (no dwell) | 51.8 s | 69.1 s | 4.1-7.0 h |
| **+10 K** | first run | **82.8** | **39.9 s (no dwell)** | 45.2 s | **60.3 s** | **4.1-6.2 h** |
| **+10 K** | **as drawn** | **82.3** | **39.9 s (no dwell)** | 45.5 s | **60.7 s** | **4.1-6.2 h** |
| +20 K | first run | 102.8 | 39.9 s | 39.9 s | 48.6 s | 4.1-5.0 h |
| +20 K | as drawn | 100.6 | 39.9 s | 39.9 s | 49.6 s | 4.1-5.1 h |

That is 1.8 times what the block at 200 °C allows. The catch is that with its heater off, the plate's temperature
follows the absorbed power. At A = 0.3 with no dwell the blanks sit at 199.9 °C, but at 30 W they would sit at
183.6 °C. So:

- keep the plate loop armed at the substrate's 200 °C, so its heater only covers a shortfall;
- choose the dwell from the plate TC over the first layers.

The plate-loop-armed variant was not run for the T3. On the Ø40 it allowed about 20 % less than the heater-off case.
At the same absorbed power the offset barely moves the end clearance, because the plate runs cooler too: −25 µm at
62.6 W, against −23 µm with the block at 200 °C.

**As drawn** (the sweep re-run): the block at 180 °C idles on less, so the lever has less room. The block heater
carries 64 W at 30 W absorbed and 18 W at 80 W, keeps **~16 W at the +10 K row** (82.3 W), and runs out at about
100 W. The +20 K row (100.6 W) sits right there: at 100 W the block heater is off and the block is at 180.3 °C. Past
it the block drifts up with the plate, and the lever stops working. The allowed powers move by 0.4-0.5 W at 0 to
+10 K, and by 2.2 W at +20 K.

**For ftctl** (`control/ftctl/config.py`, `Thermal.for_bed("t3")`; not edited here). One value changes with MK-27
as drawn: `block_JK=581.0` should be **616** J/K, the heat capacity of the 136 mm block (581 J/K was the 132 mm
block's).

- The rest matches the as-drawn FE: the held 31.3 and 77.2 W, `plate_block_WK=2.0` (2.06 W/K in the as-drawn
  sweep), the 404 J/K plate stack, and the 4 + 4 x 50 W.
- The docstring's 5.5-10.9 h becomes 5.5-11.0 h.
- The dwell rule on the plate TC (`dwell_band_K`) needs no change: the plate TC's +10 K band allows 54.7 W as
  drawn, against 55.3 W.
- Neither does `soft_limit_C`. The block's highest is 210.9 °C, in the no-dwell A = 0.6 case, which the dwell rule
  does not let happen.

### Ø25: the sleeve in the Ø40 well

The Ø25 sleeve sits in the Ø40 well (Ø39.8 OD, Ø25.0 bore, 40 tall, a Ø50 x 4 flange under the block). The Ø24.8
substrate and heater plate have one 50 W axial cartridge, and the Ø40 block keeps its 4 x 50 W. The argon is the
Ø40's cross-flow (2.5 m/s at the slot) and the fan is on.

| | Ø25 |
|---|---:|
| Plate cartridge at the set point | **7.4 W of 50 W** |
| Block (4 x 50 W) | 49.7 W |
| Plate TC (set point for 200 °C at the top) | 202.4 °C |
| Substrate top over Ø24.8 | 199.94-200.00 °C (0.06 K) |
| Sleeve | 196.1-197.0 °C |
| Block | 194.6-201.2 °C |
| Plate → sleeve / block → sleeve / sleeve → cross-flow and box | 2.7 / 3.0 / 5.7 W |
| Plate → rod / its own faces | 2.6 / 2.1 W |
| Gap changes at the set point (plate in sleeve / sleeve in block) | −1.0 / +0.9 µm |
| X-LSM150B max, X-VSR20A platform | 39.0 °C, 26.7 °C |

The warm-up from 20 °C under PI is 1 x 50 W plus 4 x 50 W, with the argon off:

| Milestone | Time |
|---|---:|
| Substrate at 199 °C | **8.4 min** |
| Substrate within ±1 K (1.4 K overshoot) | 12.2 min |
| Block TC at 199 °C | 11.2 min |

During warm-up the plate runs up to 55 K ahead of the sleeve, which closes the 0.1 mm gap by 16 µm. So **one 50 W
axial cartridge holds the Ø24.8 plate at the set point, about 7 times over**. The plate loop's set point should be
~202.4 °C at the TC for a 200 °C top.

### Method (changes to `ft_thermal.py`)

- **`--bed t3|d40|d25`.** The default is `d40`: the Ø40 and `thermal.json`, reproducible as before.
  - A d40 re-run on e03178c, with the X-LSM150B in place of the X-LSM100B, gives 11.01 + 45.77 W against
    `thermal.json`'s 11.0 + 45.8 W, and the X-LSM150B at 36.8 °C mean and 39.0 °C max.
  - The T3 and Ø25 runs write `thermal_t3.json`. Run them as
    `python ft_thermal.py --bed t3 steady|warmup|laser|sens|post` and `--bed d25 steady|warmup`.
- **Bodies.**
  - The substrate, heater plate and block are built from `ft_model.T3`. The plate carries its rope groove and rod
    socket; the block has its bore and overflow slot.
  - The rope, standoffs, rod, gland, clamp, X-VSR20A, deck, floor and X-LSM150B are taken from the CAD by name.
  - The Ø25's plate, sleeve and flange are built from `ft_model.D25`, in the Ø40 block.
- **Heaters.** There are two PI loops.
  - Plate: 4 x Ø6 x 20 at `T3['hp_heaters']`, on the plate TC at `T3['hp_tc']`.
  - Block: 4 x Ø6 x 20 along x at y ±35.55, z −20, on a TC in the −x end wall.
  - The steady cases solve for the two powers that put the substrate top center and the block TC at 200 °C.
- **Nozzle and collector.** These are thermal stand-ins for MK-27 (304). Their envelopes, plenum, feed, slot channel,
  collector channel and manifold are as `t3_gas()` draws them.
  - The 30 Ø1.5 distributor holes and the 25 Ø3 baffle holes are left out, because gmsh fails where they meet the
    plenum and the manifold. Their UA is put on the slot's back wall and on the baffle's face.
  - The joint to the block is 2,000 W/m²K, the model's default for bolted joints. The spacer case uses 77 W/m²K:
    3 mm of PEEK (k 0.25 W/mK) in series with its two faces.
- **MK-27 as drawn** (`model_mount(..., as_drawn=True)`). Run it as
  `python ft_thermal.py --bed t3 steady t3_pz0_fan_asdrawn t3_pz0_fan_gasoff_asdrawn`,
  `--bed t3 warmup t3_8x50_asdrawn`, `--bed t3 laser asdrawn` and `--bed t3 sens asdrawn`. The laser and sens runs
  write `laser['t3_pz0_asdrawn']` and `sens['t3_block_minus20K_plate_off_asdrawn']`. `post` derives the periods
  from them into `derived_asdrawn`, next to the first run's `derived`.
  - `t3_nozzle()` and `t3_collector()` rebuild from the current `t3_gas()` and block (2535e1a for the steady and
    warm-up runs, 6b02246 for the laser runs). The bodies are 6061 from z 2, with the CAD's feed and port tabs.
    6b02246's screen pack and deflector pin (MK-27e/f) are not in the stand-in.
  - Under them are the 2 mm PEEK base plates, meshed as bodies (k 0.25 W/mK, cp 1.34 kJ/kgK, ε 0.9). Every joint is
    2,000 W/m²K, so block to nozzle is about 111 W/m²K: 2 mm of PEEK in series with two faces.
  - The base plates floor the slot channel, the plenum and the manifold, and carry those passages' gas regions too.
    The block heats the argon there through the PEEK.
  - The plenum (Ø10, its bottom on the split in the CAD) is cut 0.5 mm lower, so that it opens onto the base plate in
    a 4.4 mm slit instead of touching it along a line, which gmsh cannot mesh.
- **Passage faces with the argon on.** A face inside a body's gas passages is not coupled across a still-gas gap to
  another body: the gas there flows, and its forced convection is the coupling. Contact (gaps under 0.06 mm) is kept.
  - As drawn, without this rule the slot channel's 6061 roof was coupled across the 4 mm channel to its PEEK floor,
    and the slot took up 0.0055 W/K instead of 0.117 W/K.
  - In the first-drawn one-body stand-ins, a ray from the slot's roof passed through the nozzle's own floor (the
    ray-cast skips the body it starts from) and found the block 6 mm below. So the old rows' slot channel has UA
    0.076 W/K, against 0.117 W/K as drawn. That understates their argon pickup by up to ~4 W bare and ~1.5 W with
    spacers. Those rows were not re-run.
- **The argon** (86 L/min, ṁcp 1.24 W/K).
  - Laminar forced convection inside the passages, at h (W/m²K, estimates, ±50 %):

    | Feed | Plenum | Distributor holes | Slot | Collector channel | Baffle holes | Manifold | Ports |
    |---:|---:|---:|---:|---:|---:|---:|---:|
    | 130 | 60 | 300 | 36 | 36 | 150 | 35 | 40 |

  - The gas temperature is marched through the regions in order. Each region takes Q = UA (Tw − Tin) / (1 + UA / 2ṁcp).
  - The cross-flow over the bed is a laminar flat-plate h from the slot exit at 3.0 m/s (86 L/min through 120 x 4 mm).
    Its gas temperature is the nozzle's exit temperature.
  - Idle means the argon is off and natural convection acts everywhere.
- **Mesh.** Steady cases use 70k nodes. Warm-ups, the laser cases and the block-offset sweep use 46k nodes, which
  give 31.8 + 132.5 W at the set point against 30.2 + 134.6 W on 70k nodes (0.3 % in total). As drawn, the steady
  cases use 80k nodes, and the warm-up and the laser cases 53k. On 53k the set point takes 31.3 + 77.3 W, against
  31.3 + 77.2 W on 80k.
  - The laser runs as drawn ran with 2 threads, one at a time, under a 3 GB resident-memory cap. They peaked at
    1.4 GB and took 6 min (laser) and 2 min (sens).
- **Output.** `thermal_t3.json` writes each trace on one line. The Ø40's `thermal.json` is not rewritten here.

### Not done, and what is uncertain

- **The argon's heat-transfer coefficients and the nozzle and collector joints.** The argon's h inside the nozzle and
  collector is an estimate (±50 %), and so is the joints' 2,000 W/m²K. Together they set the 92 W that the bare block
  loses into the nozzle and collector, and so most of the difference between 106 W and 165 W. The screws through a
  spacer, a parallel path, are not modeled.
  - As drawn, the 2 mm of PEEK sets most of the joint's resistance (30.8 W through it), so the faces' 2,000 W/m²K
    matters less. What matters more is PEEK's k (0.25-0.29 W/mK by grade) and the screws through the base plates,
    which are not modeled.
- **The old rows are on e03178c's geometry** (a 132 mm block, one-body 304 stand-ins) and the as-drawn rows on
  2535e1a's and 6b02246's (a 136 mm block, 6061 on PEEK). The old rows are kept for comparison. Their slot channel's
  pickup is understated (Method).
- **The no-dwell A = 0.6 transient as drawn has not reached its plateau after 24 layers.** With the block heater off,
  the block drifts up on its own time constant. The plateau (+59 K, block 210.9 °C) is the steady sweep's
  125.2 W point.
- **The switch-off at 116 W is not a sweep point.** It lies on the line through the block heater's last two powered
  points, 62.6 W and 90 W (`derived_asdrawn['block_heater_off_above_W']`). The block heater's power and the block TC
  with no dwell at each A (`block_heater_nodwell_W`, `tc_block_nodwell_C`) are interpolated with that switch-off in
  place: at A = 0.45 (93.8 W), 20.3 W and 200.0 °C.
- **The Ø40's nozzle and collector still have no internal-flow model.** In the Ø40 model, 11.1 W is conducted into
  them and lost from their outer faces. The T3 shows the argon through a nozzle on a 200 °C block can carry far more, so
  the Ø40's block power with the gas on may be understated. This was not run.
- **Only the first layers were modeled.** That is the bare substrate at pz 0, with no powder, no bars built and no
  powder in the overflow. The laser's heat is a uniform flux over each bar for its 11 s, with the melt pool and the
  scan track not resolved.
- **Not run:**
  - the spacer case with the laser on. With spacers the block idles at 75 W, so at A = 0.6 with no dwell, where the
    plate pushes ~90 W into it, its heater would switch off and it would rise above 200 °C. That does not happen
    inside the +10 K dwell, at ~20 W into the block;
  - the still-air cases and the other warm-up variants with MK-27 as drawn;
  - the 2 + 6 layout at its own cartridge positions;
  - the block offset with the plate loop armed.
- **The warm-up times use the Ø40's PI gains.** The block's last 10 K are set by its 400 s integral time.
- **The box air is a boundary condition**, 39 °C or 71 °C as in the study. The lumped-box estimates for this bed
  above leave out the stages' motors and the electronics.
