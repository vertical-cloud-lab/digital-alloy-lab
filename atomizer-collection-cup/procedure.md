# Build, test and use: B' (turned adapter + welded pot on a 3 in tri-clamp)

How to make, check and run the lab-built cup in `README.md`. The numbers come from `params.py`, the drawings in
`cad/drawings/`, the CAM in `cam/` and the analyses in `analysis/` (`analysis/out/*_summary.md`). Steps marked
**(measure)** need a person at the machine before anything is ordered or cut.

B' comes in two parts:
- **The adapter** is turned in one piece from 4 in 316L bar (drawing sheet 5). It has a KF-50 flange on top, bored
  50.0 so nothing steps in under the cone's 48.88 bore, a neck for the KF clamp and the top thermocouple, and a
  3 in tri-clamp flange 39.7 mm under the KF face. It stays clamped on the cone's KF-50 outlet between runs, with
  the centring ring and the over-pressure ring.
- **The pot** is a 3 in ferrule, 136.0 mm of 3 in tube and the turned end cap, welded (W2b, W3), with a catch puck
  and a 132.5 mm liner inside. It hangs from the adapter on a 3 in tri-clamp, comes off after every run, and is
  carried away capped. The whole cup is 210 mm from the KF face, so with the cone's face 240 mm above the floor
  (Gage, 2026-12-04) the pot's bottom clears the floor by 26 mm.

The puck (Ø70) and liner (Ø69.85) go in and out through the pot's 72.9 mm ferrule. They could not go through a
KF-50 neck, which is why the cup splits.

B (PR #302: a KF stub, a 3x2 in reducer and a ferrule welded into the upper part) is no longer offered. With 240 mm
of room its pot is too shallow for an 816 g charge.

## 0. Before ordering: three checks

The room under the cone and the cone's flange were measured on 2026-12-04 (`dims/README.md`): the sealing face is
240 mm above the floor (the photo reads 244), and the flange is 75.89 OD with a 48.88 bore, a KF-50.
1. **(measure)** The size stamped on the existing KF clamp, and its width. Reuse that clamp. The cone's neck has a
   side port (about 15.6 mm OD) whose underside sits 12.4 ± 3 mm above the sealing face. A KF clamp reaches
   half its width, less 2 mm, above that face: 9 mm for a 22 mm clamp, 11.2 mm for McMaster's 26.4 mm one. The
   clamp on the machine fits under the port today, and the adapter's flange is the standard KF-50, so it fits the
   same way.
2. **(check)** That AMAZEMET's cone shields are in the lab: thin discs about 200 mm across that lie in the cone's
   mouth (training video 5, 2:15–3:05). The design relies on them. AMAZEMET: one for aluminium, more for
   copper alloys.
3. **(check)** A lathe whose chuck holds 4 in (101.6 mm) bar, for the adapter. If the shop's can't, a job shop can
   turn this one part from sheet 5 and `cam/gcode/B_adapter_op*.nc`.

## 1. Order

The parts list is `BOM.md`, and alternatives are in `bom/README.md`.
- **Bar and tube:** 2-1/2 in of 4 in 316 bar for the adapter (B'1), and the 12 in lengths of 3 in tube (B3) and
  2-3/4 in tube (B5). One length of B5 makes two liners.
- **Sanitary parts:** the 3 in ferrule, clamp, gaskets and caps (B13, B24–B27) are standard 3-A / ASME BPE items,
  priced in `BOM.md` on 2026-12-05. One ferrule is enough: the adapter has its own tri-clamp flange.
- **Animation:** [`cad/img/make_bprime.gif`](cad/img/make_bprime.gif) shows these steps with each part's price.

## 2. Machine

| Part | Machine | Program | Check |
|---|---|---|---|
| End cap Ø76.2 × 20, 316/316L: 8 mm floor, 12 mm rim at the tube's wall, R6 inside corner | lathe (blind pocket) | `cam/gcode/B_bottom_cap_op1.nc`, `_op2.nc` | `cam/out/lathe_B_bottom_cap.png` |
| Pot tube, 3 in × 0.065, faced square to 136.0 | lathe (spider in the bore) | `B_body_tube_op1/2.nc` | `lathe_B_body_tube.png` |
| Liner, 2-3/4 in × 0.065 304, faced to 132.5 | lathe (collet or soft jaws) | `B_liner_op1/2.nc` | `lathe_B_liner.png` |
| Catch puck Ø70 × 25, 304; 6×45° underneath (clears the R6), 2×45° on top | lathe | `B_puck_op1/2.nc` | `lathe_B_puck.png` |
| Weld-alignment V-block, 6061 | mill, 2 setups | `fixture_op1.nc`, `fixture_op2.nc` | CAMotics, `cam/out/mill_fixture_sections.png` |
| The adapter, Ø90.9 × 39.7, from 4 in 316/316L bar (sheet 5), bored 50.0 at the KF face | lathe, 2 setups: the TC end, bore, cone and flange backs first (3 mm grooving-and-turning insert), then the KF face and its recess on soft jaws. Copy the tri-clamp flange and its gasket groove from a bought ferrule | `B_adapter_op1/2.nc` (59 min, without the groove) | `lathe_B_adapter.png` |

The programs are Haas/LinuxCNC-style metric G-code. Prove them out in the shop's own CAM or simulator, at the
shop's own speeds and feeds, before the first cut. Deburr everything. The liner must drop into the pot freely: the
gap is 1.5 mm a side when cold, and the FEA leaves at least 1.1 mm when hot.

## 3. Weld the pot (TIG, by a person qualified on thin stainless)

The adapter has no welds. The pot has two.
1. Clean every part with acetone, inside and out. Use stainless-only brushes.
2. **Set up:** lay the tube in the V-block's 90° V. The ferrule overhangs the block's x = 0 end (its 90.9 mm flange
   is wider than the V) and the end cap overhangs the far end: the 136 mm tube spans the 120 mm block, so both
   welds are made in one placement. The fixture's slot and 0.64 mm shim were for B's upper part and aren't used.
3. **Back-purge:**
   - tape over the open ends, feed argon at 5–10 L/min through a hole in one tape, and vent through the other;
   - purge at least 2 min (about 10 volume changes) before striking an arc;
   - keep the purge on until each weld is below about 300 °C.
4. Tack each seam three times, 120° apart.
   - W2b: the ferrule's weld end to the tube's top.
   - W3: the tube's bottom to the end cap's rim, wall to wall, 20 mm above the bottom.
5. Weld, rolling the part in the V.
   - Full penetration on 1.65 mm wall: pulsed DCEN at about 40–60 A, with a 1/16 in ER316L rod or autogenous with
     a good fit-up.
   - Keep the heat input at or below about 0.5 kJ/mm, in short balanced segments (Edison's final check).
   - Clamp a copper chill round the ferrule's flange for W2b.
   - The cap's turned R6 inside corner takes the floor's thermal stress, so don't add a fillet bead inside W3.
6. Check the inside of both welds with a borescope: full penetration, no sugaring, no drop-through. Then pickle or
   passivate the welds.
7. **Faces and alignment:**
   - Check the ferrule's face is flat (straight edge and a 0.05 mm feeler), unscratched, and free of weld spatter.
     Check the adapter's KF face and tri-clamp face the same way when it comes off the lathe.
   - The pot must hang straight: the tube square to the ferrule's face within about 0.5 mm over its length.
   - Dye-penetrant check the welds if the shop has it.

## 4. Pressure and leak tests

MAWP is set at +0.8 bar gauge, the chamber's relief setting.

| Test | How | Pass |
|---|---|---|
| Hydro proof of the pot, once | water-fill, close it with the 3 in tri-clamp cap with a port (B13), a gasket and the clamp. Pressurise to 1.2 bar gauge (1.5 × MAWP; the ASME VIII-1 minimum is 1.3 ×) through the B14b rig, which includes a relief valve set at about 1.5 bar. Hold 10 min, then drain, dry and passivate | no drop on the gauge, no weep. Edison prefers this to a pneumatic proof test. The adapter is solid bar with no welds, so it isn't proof-tested on its own |
| Bench soap test of the assembled cup | adapter + gasket + pot on the 3 in tri-clamp, with the KF-50 blank (B9), a centring ring, the over-pressure ring (B7, rated 50 psig) and a clamp (B10) on the adapter's top; argon at +0.3 bar from a regulator through B13's port. Snoop on both welds and both joints, then rinse and dry | no bubbles in 2 min |
| On the machine: rate of rise | cup installed, chamber pumped to full vacuum, pump valved off, gauge logged for 5 min. Record a baseline the first time and trend against it; some furnace-to-chamber leak through the graphite seals is normal | Edison's project-specific targets for 10–20 L are about 0.04 mbar/min (gross) and 0.004 mbar/min to purge well. If the HMI can't resolve that, the baseline trend still shows a Nov-13-size leak, which climbs about 25–30 mbar/min |
| On the machine: soap at overpressure | chamber at its normal +150 mbar | no bubbles at the KF joint, the tri-clamp or the welds |
| AMAZEMET's one-minute rule | after a refill above +50 mbar, with the sensor's argon bleed flowing (blue cabinet) | O₂ below 1000 ppm within a minute and falling steadily |

The FEA's stresses at these pressures are small: 9.5 MPa at +1.2 bar and 9.0 MPa under full vacuum, against a
172 MPa yield. The joints are the weak points.
- **KF joint:** standard KF rings are rated by Pfeiffer and Edwards only to about 1.5 bar absolute, and the relief
  opens at about 1.8 bar absolute. So the over-pressure ring is part of the design, not optional.
- **Tri-clamp:** sanitary clamps are pressure-rated (McMaster's: 450 psi).
- **Written ratings:** ask the KF vendor for its rating with the over-pressure ring (Edison's final check).

## 5. Fit out (on the bench)

1. Put the puck in the pot, chamfered side down, then the liner, which stands on it.
2. **Thermocouples:** Auber TC-K-WS washer probes, each under an all-stainless worm clamp with a band about 9 mm
   wide (B12).
   - **Top:** on the adapter's 58.6 mm neck, 12.5 to 21.5 mm under the KF face, just under the KF clamp. This stays
     on the adapter. Point its lead away from the cone's side port and water couplings.
   - **Bottom:** on the end cap's rim, 13.5 mm up from the bottom face (clear of W3 at 20 mm). This one comes off
     with the pot.

   Keep the fibreglass leads (316 °C) off the hot wall. Use a mini connector on the bottom lead so the pot can be
   unplugged.
3. Connect both to the 2-channel meter (Auber SYL-2813AC, in a fused enclosure: B15b). Each channel's relay
   drives the buzzer. A washer probe outside the wall lags the inside in a fast transient. Log both channels if
   the lab can (any USB type K logger), and keep the traces with the run record.

| Channel | Alarm | What the FEA says it means |
|---|---|---|
| Top | **85 °C** | With the pile in the pot, the top peaks at 29 / 43 / 70 °C for 100 / 400 / 816 g of shot, 20–40 minutes after it lands (72 °C if the pile conducts poorly). 85 °C within the first minute means hot metal is held near the KF joint, the Nov 13 failure mode: a 25 g hang-up crosses it at 17 s and peaks at 102 °C. **It can't save the O-ring:** with 25 g of shot fused in the bore just under the joint, the O-ring passes 150 °C at 2 s. Stop the pour, and replace the O-ring afterwards. |
| Bottom | **150 °C** | Shot is in the pot. It sounds 144 s after 816 g lands and 166 s after 400 g. A good run's powder (816 g arriving at 400 °C) peaks at 86 °C. 100 g of shot peaks at 107 °C, so no alarm doesn't prove there was no shot. **The stop rule during the pour stays visual:** if the plate isn't making powder within 20–30 s, close the sealing rod. |

## 6. Install

**Once** (and after any work on the KF joint): the adapter.
1. Shields in the cone's mouth: at least one for aluminium, more for copper alloys as AMAZEMET advises.
2. **Take the KF clamp off; don't leave it hanging open.** The collision check (`cad/out/build_collisions.json`)
   shows a hinged clamp opened to 110° still blocks the flange.
3. Lift the adapter straight up under the outlet. Seat the centring ring (stainless, FKM O-ring), fit the
   over-pressure ring round the O-ring, and close the KF clamp finger-tight, its wing nut turned away from the
   cone's side port and the cooling-water couplings beside the outlet. The hand calculation gives about 1.8 kN
   of clamping, against 0.84 kN of separating force at +1.2 bar.

**Every run:** the pot.

4. Pot fitted out (step 5). Fresh PTFE gasket on the ferrule if the last run was a bad one.
5. Lift the pot under the adapter, fit the gasket, close the 3 in tri-clamp, and plug in the bottom
   thermocouple. The pot hangs 26 mm above the floor.
6. Hang a stainless safety lanyard from the pot to the frame, slack, so a failed clamp can't drop it (Edison).
7. Check the pot hangs straight and the leads are clear of the door and the frame.

## 7. Run limits

- **KF O-ring:** B' keeps it at 29 / 40 / 63 °C for 100 / 400 / 816 g of shot on the puck.
- **Tri-clamp gasket:** 35 / 65 / 129 °C (133 °C if the pile conducts poorly). PTFE (260 °C) and FKM (204 °C) are
  both fine for a full charge of shot; EPDM (149 °C) isn't, so don't use EPDM gaskets.
- **Charge size:** 816 g, the Nov 13 charge, is the largest case run. Packed in the liner on the puck, its top is
  77 mm above the pot's floor and 84 mm under the gasket. Larger charges hold proportionally more heat.
- **Option A, if used in the meantime:** it takes about 120 g of copper-alloy shot before its bottom O-ring passes
  150 °C (`README.md`).
- **Still in force:** the O₂ hard stop and the plate stop rule from the Nov 13 analysis. This cup survives a bad
  run; it doesn't make one good.
- **Nothing inside the top:** don't add a splash plate, valve or any ledge inside the adapter. The Nov 13 seat
  burned because hot shot piled on a splash plate and valve right under the seal. In B' the bore only widens below
  the KF joint: 48.88 in the cone, 50.0 in the adapter, then 45° out to the pot's 72.9.

## 8. After the run

1. Wait until the bottom thermocouple reads **below 60 °C** before you open anything.
   - After a full charge of shot, the FEA's bottom thermocouple still reads about 149 °C an hour later.
   - After a good powder run it reads about 69 °C at an hour, and falls from there.
2. Unplug the bottom thermocouple and unclip the lanyard. Open the tri-clamp, lower the pot (a few mm clears the
   gasket), slide it out toward you, and fit the plain 3 in cap (B27) to carry it under argon. The adapter stays
   on the cone. The collision sweep (`cad/out/build_collisions.json`) finds this path clear.
3. Empty the pot over a sieve or tray; the puck and liner come out with the powder.
   - If metal is welded on, replace the puck or liner.
   - If the shot fused into a lump, it comes out through the 72.9 mm opening, or with the liner.
   - Self-mated stainless can gall in argon, so keep the edges rounded and the 1.5 mm gap. Don't use hydrocarbon
     anti-seize: it would end up in the powder.
4. **Replace parts after alarms:**
   - **Top alarm sounded:** replace the KF O-ring and the tri-clamp gasket. In a hang-up the O-ring runs hotter
     than that thermocouple, and 100 g hung up takes the gasket to 163 °C. Then take the adapter off and check it
     before it goes back on: the KF face flat across the O-ring land (a straightedge and a 0.05 mm feeler) and the
     bore not bulged. The FEA puts a hang-up's thermal stress past yield at the bore
     (`analysis/out/structural_summary.md`).
   - **Bottom alarm sounded:** look at the gasket, the liner and the end cap. After a full charge of shot the
     gasket reaches 129 °C, inside its rating, so replace it only if it looks marked.

## 9. What each check is based on

| Claim | Where |
|---|---|
| Seal, gasket and wall temperatures for 100–816 g of shot, a good run and a hang-up | `analysis/thermal.py`, `analysis/out/thermal_summary.md` |
| Energy conservation and the pile's mass in the model | `analysis/energy_check.py`, `analysis/out/energy_B_816_adapter.json` |
| Stresses: pressure, vacuum, the hot pot | `analysis/structural.py`, `analysis/out/structural_summary.md` |
| Clamp force, buckling, flat-head thickness, hot clearances | `analysis/handcalcs.py`, `analysis/out/handcalcs.md` |
| Install and removal paths at the KF joint, and the pot's removal | `cad/build_gif.py`, `cad/out/build_collisions.json` |
| Interfaces | `dims/README.md` (calipers and tape on 2026-12-04, photos and video frames), `bom/vendor_dims.json` (vendor drawings) |
| Design review and precedents | `edison/` |
