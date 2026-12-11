# Motion and powder handling, as the real parts (#349)

FT-1 high-fidelity reconstruction 2 of 6 ([issue #349](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/349)),
2026-12-10. The fast-track model drew the Zaber stages, the build piston and bed, and the recoater as envelopes. This
folder rebuilds them as they are: the stages from Zaber's STEP files with their connectors, plugs and cables; the
recoater's hopper as the bent 304 sheet `fab/parts.py` cuts, with its rivets, screws, cord clamp and the catalog
vibration motor; the piston, gland, seals, beds and heaters from `fab/parts.py` and the makers' sizes. `ft_model.build()`
hands its part list to `mp_model.upgrade()`, which swaps them in, in every state that has them (FT-0, FT-1 on its T3,
Ø40 and Ø25 beds, FT-1V, and the Thorlabs variant; S1 and S2 carry none of these parts), keeping each part's name so
the checks still find it.

[`FIDELITY.md`](FIDELITY.md) grades every part (A vendor CAD, B dimensioned drawing, C scaled photos, D envelope, and
M for a made part drawn from `fab/parts.py`), with the source, the date it was read, and how each D resumes. None is
still D: the heater and TC lead bundle, the last, is drawn as its wires (`mp_leads.py`).

| File | What it is |
|---|---|
| [`fetch_vendor_cad.py`](fetch_vendor_cad.py) | downloads the vendor files (Zaber STEP and drawing, the motor's drawing, the M8 plugs' PDFs) to `/tmp/ft-vcad/motion-powder` and checks each sha256. None is committed: no license found that allows redistributing them |
| [`mp_derive.py`](mp_derive.py) → [`derived/`](derived/), [`out/fidelity-scores.json`](out/fidelity-scores.json) | reads each STEP solid by solid and keeps our own description of it (three silhouettes, a hole table, slab outlines where a hull is not enough); `score` compares the rebuild with the STEP |
| [`mp_zaber.py`](mp_zaber.py) | the stages rebuilt from `derived/*.json` (fixed body, carriage or platform, knob, M8 receptacles, terminal block, LED), the M8 plugs, and cables swept along tangent arcs |
| [`mp_sheet.py`](mp_sheet.py) | the hoppers folded from fab's flat patterns at r = t, K 0.44, with their rivets and screw holes |
| [`mp_parts.py`](mp_parts.py) | the QFF-130DHVZ-12290 vibration motor, cartridge heaters with leads, AS568 O-rings, ISO 7380 and 4762 screws |
| [`mp_model.py`](mp_model.py) | `upgrade(parts, state, ...)`: the swap, the cable routes, the plate cartridges' and plate TC's leads down the rod (`_plate_leads`), the designed contacts (`JOINTS`, added to `ft_checks.py`'s) |
| [`mp_checks.py`](mp_checks.py) → [`out/mp_checks.md`](out/mp_checks.md), [`out/mp_checks.json`](out/mp_checks.json) | fasteners against the holes they go in (Zaber's STEP on one side, fab's hole tables on the other), the cables' bends over the recoater's travel, screw lengths against their threads, and fab's hopper before and after the fixes below |
| [`mp_render.py`](mp_render.py) → [`img/`](img/) | before and after stills of each part, and the recoater over its travel (GIF) |
| [`mp_leads.py`](mp_leads.py) | the well block's leads as wires (#363 child 8): each cartridge's two leads whole to their BS18-C splices, M16878/4 18 AWG extensions to the back wall's gland or into the cube's feedthrough 2 (FT-1V; the block TC's lead into feedthrough 1), the block TC beyond its hole, the AS21919 loop clamp on its standoff; bend radii and spare lead in `LAST` |
| [`fit_leads.py`](fit_leads.py) | the KT-CP0013 leads' diameters and sleeve length scaled off LulzBot's photo (fetched to `/tmp/mp-photos`, sha256-checked, not committed) |
| [`mp_leads_check.py`](mp_leads_check.py) | the bundle's own solids against each other (`ft_checks.py` counts the bundle as one joint) |
| [`mp_leads_clip.py`](mp_leads_clip.py) | the before-and-after clip of the leads (FT-1 Ø40, FT-1V) and the front knee brace |

```bash
cd desktop-lpbf/fast-track/cad
python vendor/motion-powder/fetch_vendor_cad.py                # vendor files to /tmp/ft-vcad/motion-powder (sha256)
python -I vendor/motion-powder/mp_derive.py derive             # derived/*.json from the STEP files (~11 min)
python -I vendor/motion-powder/mp_derive.py score              # out/fidelity-scores.json (~15 min)
python vendor/motion-powder/mp_checks.py                       # out/mp_checks.*  (~15 min, most of it the piston)
python ft_checks.py                                            # the whole machine's checks, with these parts (~35 min)
xvfb-run -a -s "-screen 0 1920x1080x24" python vendor/motion-powder/mp_render.py   # img/*.png; name sweep-ft1 sweep-ft1v for the GIFs
FT_MP_HIFI=0 python ft_checks.py                               # the same checks on the old envelopes
python -I vendor/motion-powder/fit_leads.py                    # the cartridge leads' photo fit (seconds)
python vendor/motion-powder/mp_leads_check.py FT-1:t3 FT-1:d40 FT-1V   # the bundle's own overlaps (~5 min a state)
FT_LEADS_HIFI=0 python ft_checks.py FT-1                       # the leads as the old Ø6 tube
```

The model needs only the committed `derived/*.json`, not the vendor files. The rebuilt stages are cached in
`/tmp/ft-mp-cache` (BREP, keyed by the sha256 of the json and `mp_derive.py`), so the first build takes about a minute
longer.

## What the real parts found, and what was changed

1. **The recoater's M8 plug went through the box.** A straight M8 plug on the X-LSM150B's prev receptacle ends 0.4 mm
   past the box's back wall. It is now a right-angle Murrelektronik 7000-08101 cordset, turning up, with the cable
   gland moved to (-125.4, 40) on the back wall with a 2-hole insert, and bends of R 25 (5 x OD = 22.5).
2. **The daisy chain was not wired.** The X-VSR20A's prev receptacle takes Zaber's X-USBDC (to the PC); its next one
   takes the recoater's cordset, whose far end gets a field-wireable M8 male (Murrelektronik 7000-08611); 48 V goes
   into the terminal block. The USB and 48 V cables were 1.7 mm apart and crossed: they now run side by side.
3. **Fab's hopper flat patterns did not fold to the hopper.** Folded at r = t they came out 58.58 (MK-28) and 47.58
   (MK-08) inside, not 57 and 46; wall B's flanges landed on wall A (191 mm³); rivet holes were 1.58 apart and the arm
   and V holes 0.79 off. Fixed in `fab/parts.py` (flats hw - 2r for A, hw - 2r - 2t for B) and the DXFs re-exported.
4. **Fab's MK-08c clamp taps were 3 mm under wall A's holes.** Moved to z 9.
5. **The arms started 0.79 inside the end wall**, and **MK-08's upper rivet heads stood 0.4 into the arm**: the arms
   start at the wall's outside face, the upper rivets are 2 mm lower.
6. **MK-08's clamp screws sat under the Ø25 outlet insert**: moved to y ±12.
7. **Swept with the real bracket, the shield's slot was too narrow**: the bracket's R6.5 foot fillet rose through the
   shield (0.14 clear) and its corners reached the slot's round ends. MK-12 and MK-12b: slot 14 wide, square ends.
8. **Fab's screws were too long for their threads.** The carriage's top plate is 3.7 mm on a solid block (Zaber's
   drawing and STEP), so the bracket's M3 x 10 bottoms out; the arm's x 12 and x 8 and the clamp's M2 x 5 and x 4 ran
   past their threads. Now M3 x 6, M3 x 10, M3 x 6 button and M2 x 3 button (fab's notes updated).
9. **The vibration motor's weight would cut 1.3 mm into the arm**: a 4 mm saddle under the motor (not yet in fab).
   Its cable is now a real one, Kabeltronik's PURtronic Highflex 2 x 0.14 (Ø3.0): the loop is R 30 (its 10 x OD
   moving) and the fixed bends R 18 (its 6 x OD; the tube before had 5 x OD). Alpha Wire's Ø4.01 pair would need a
   R 40 loop, more than the Ø40 hopper leaves (R 33.9).
10. **The Macor standoffs are Ø7.94, not Ø6.35** (5/16 in. rod, parts.csv H4b). **FT-0's rod collar was the wrong
    part number:** fab bought a Ruland MCL-8-A, Ruland's 8 mm metric collar, for the 1/2 in. rod. It is now the CL-8-A
    (1/2 in. bore, Ø28.6 x 10.3, #8-32), drawn with its clamp screw.
11. **The X-VSR20A's base has M6 holes at three corners of its 50 mm square only** (STEP): MK-15b's fourth tap gets
    no screw. Left as is: three M6 hold the stage.
12. **In FT-1V the stage cables share KF-25 feedthrough 1 with the block TC's lead** (4 + 2 + 2 of its 9 pins); the
    eight heater wires go to feedthrough 2 (#363's integration: all sixteen conductors had been on feedthrough 1). The
    M8 cordset, the motor cable, the TC's lead and the heater wires run on into the feedthroughs' vacuum-side plugs
    (they had stopped at the back plate's inner face, 40 mm short).
13. **At the end of a 15 mm build the T3 heater plate ran into its overflow cup.** The plate's underside goes 4 mm
    below the block's, and its +x end met MK-30's inner wall 0.7 mm deep (125 mm³). `out/checks.md` before #349
    already counted one clash at pz -15, with nothing changed for it. MK-25 now has a 1.5 x 5 relief along that
    end's underside (fab/parts.py, cut in the bottom-up setup): 0.8 clear. A new check in `mp_checks.py` runs the
    piston over its whole stroke on every bed (FT-0, FT-1 T3 / Ø40 / Ø25, FT-1V) with exact booleans, where
    `ft_checks.py` looks at its two ends on FT-1's default bed. The tightest gap left is the Ø40 plate 0.35 from
    MK-16's wall below pz -11.

## The checks with these parts

`ft_checks.py`, the full run on this branch's final parts ([`../../out/checks.md`](../../out/checks.md)):

- **Interference and beam path:** 0 clashes and 0 beam hits in FT-0, FT-1 (T3, Ø40 and Ø25 beds), FT-1V and the
  Thorlabs variant. S1 and S2 carry none of these parts.
- **The recoater's sweep** over its stage's whole travel, rebuilt with exact booleans at each step: 0 clashes in FT-1
  (T3, Ø40 and Ø25) and FT-1V.
- **python-fcl** (each moving group as a rigid mesh, in fine steps): 0 contacts for the recoater in FT-1 and FT-1V,
  and 0 for the piston. The base branch had 5 piston contacts: the T3 heater plate MK-25 on its overflow cup MK-30 at
  the bottom of the stroke, fixed by item 13's relief.
- **Smallest gaps in the sweep:** the motor cable's lower leg lies on the stage shield MK-12 (0.2 mm in the model), as
  a rolling loop's fixed leg lies on its tray. Next come the bracket and the shield's slot (1.35 mm) and the cord clamp
  over the well block and the substrate (1.5 mm).
- **The rest of `ft_checks.py`** reads as on the base branch: the beam tube's half-shells come out clean, the door
  opens to 25° (26° with the camera unclipped), and every bed swaps (the T3 block with its holder off).
- **The stages' small parts** (M8 receptacles, knob, inserts; see FIDELITY.md) were refined before this run. The
  plugs now sit in hollow receptacles, so their designed contacts shrink (474 to 254 mm³ for the X-USBDC's plug).
  The X-DC02 plug data was re-derived while the run was going, after it had loaded the old shape. A targeted
  re-check of that plug in FT-1, FT-1V and on the Ø40 and Ø25 beds found only its designed contact with the stage's
  connector (164 mm³).

`mp_checks.py` ([`out/mp_checks.md`](out/mp_checks.md)), 31 rows pass:

- every fastener in its hole: Zaber's STEP holes against fab's hole tables and the folded hoppers;
- every cable bend at or above its maker's least radius over the recoater's travel: the M8 cordsets at 5 x OD, the
  motor cable at 6 x OD fixed and 10 x OD in its rolling loop;
- every screw engaged at least 1 x d and short of its thread's end;
- the build piston over its stroke (pz +5 to -15) on every bed: 0 clashes.

The one **no** is item 11: three M6 hold the X-VSR20A, and the riser's fourth tap gets no screw. Two more **no** rows
are the hoppers as fab drew them before #349, kept for comparison.

## Stills (left: the envelopes before #349; right: the real parts)

| | |
|---|---|
| ![X-LSM150B](img/x-lsm150b.png) | ![X-LSM100B](img/x-lsm100b.png) |
| ![X-VSR20A](img/x-vsr20a.png) | ![Cables](img/cables.png) |
| ![Recoater, T3](img/recoater-t3.png) | ![Recoater, Ø40](img/recoater-d40.png) |
| ![Recoater, FT-1V](img/recoater-ft1v.png) | ![Bed, FT-0](img/bed-ft0.png) |
| ![Bed, T3](img/bed-t3.png) | ![Bed, Ø40](img/bed-d40.png) |
| ![Bed, Ø25](img/bed-d25.png) | |

The recoater over its stage's whole travel and back, FT-1 (T3) and FT-1V, with the motor cable's rolling loop:

| | |
|---|---|
| ![FT-1's recoater sweep](img/sweep-ft1.gif) | ![FT-1V's recoater sweep](img/sweep-ft1v.gif) |

## Files outside this folder that changed

- `cad/ft_model.py`: imports `mp_model`, calls `MP.upgrade()` at the end of `build()`, and takes the back-wall gland's
  position from `MP.M8_GLAND_XZ` (two places).
- `cad/ft_checks.py`: adds `mp_model.JOINTS` to its designed contacts, and leaves the vibration motor's rolling loop
  out of the rigid python-fcl sweep (the loop is not rigid; the exact sweep rebuilds it at each step).
- `fab/parts.py` and `fab/out/dxf/` (MK-08a, MK-08b, MK-12, MK-12b), `fab/out/pieces.json`: items 3 to 8, 10 (MK-17's part number) and 13.
  The CAM, G-code, drawings and hours of MK-08a/b/c/d/e/f, MK-12, MK-12b, MK-25 and MK-28a/b/c/d/e need fab's
  pipeline re-run (FreeCAD is not on this runner).
- `parts.csv`: M1e (the chain's plugs and cables), M3 (the motor's part number, ties and screws).
