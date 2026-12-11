# Gas, vacuum and atmosphere sensing: the real parts (#351)

The fast-track model (`../../ft_model.py`) drew this subsystem as envelopes and bare pipes. This folder draws it as it
is bought and built: the argon supply, the gas panel, every tube, fitting and feedthrough with real ends, the exhaust
train and O2 sensing, and FT-1V's vacuum train. `ft_model.py` takes these layouts in place of the envelopes in every
state (S2 has the box but no gas; FT-0, FT-1 with each bed, FT-1V).

| File | What it does |
|---|---|
| [`gv_core.py`](gv_core.py) | Ports (a point, an outward direction, a kind and a size), parts placed by their ports, hex flats, tubes bent at a bender's radius, hoses |
| [`gv_parts.py`](gv_parts.py) | Each bought part, from the best source found, with its source recorded by `src()` |
| [`gv_model.py`](gv_model.py) | Places the parts in each state: inside the box or cube, the gas panel and supply, the exhaust train, the pump train; the designed contacts (`JOINTS`) for `ft_checks.py` |
| [`gv_checks.py`](gv_checks.py) | Bend radius and wrench clearance; `ft_checks.py` runs it on every gas state (section 9 of `../../out/checks.md`) |
| [`gv_render.py`](gv_render.py) | Before and after stills, the parts one by one, and FT-1's exhaust train and FT-1V's pump line exploded (`../../../img/gas-vacuum/`) |
| [`gv_export.py`](gv_export.py) | STEP export of the gas and vacuum parts, one named, colored assembly per state (written to `/tmp/gv-step`, not committed: about 10 MB a state) |
| [`gv_flow.py`](gv_flow.py) | Writes [`FLOW.md`](FLOW.md): FT-1's feed and exhaust pressure drops at 86 L/min on the drawn routes and fittings (`fast_track.py`'s terms), the split between the two exhaust lines, what brings the box down, and FT-0's and FT-1V's exhaust at 39 L/min |
| [`gv_pid.py`](gv_pid.py) | Writes [`PID.md`](PID.md): the gas and vacuum P&ID as the model lays it out, and `control/io-list.csv`'s gas tags found among the drawn parts |
| [`gv_probe.py`](gv_probe.py) | How far `gv_checks.py`'s wrench fits around a hex in 24 directions, and what stops it; with a distance, the hex moved back along its axis first (a what-if for a longer fitting); with `--crowfoot`, a crowfoot on a ratchet, with no extension, 3 in. or 6 in. (`--reach` and `--head` set its size) |
| [`gv_fidelity.py`](gv_fidelity.py) | Writes [`FIDELITY.md`](FIDELITY.md): every part's grade, source, date read and where it's used |
| [`gv_verify.py`](gv_verify.py) | Our parts against the vendors' STEP files, where one was read (`out/verify.md`) |
| [`gv_pump_fit.py`](gv_pump_fit.py) | FT-1V's pump (McMaster 4396K21, no CAD offered) fitted to McMaster's product image: a camera and the pump's sizes from its silhouette and eight keypoints (`out/pump_fit.json`: IoU 0.910, 6.0 px RMS, each size's +-) |
| [`fetch_vendor.py`](fetch_vendor.py) | Every vendor file read (81 rows), by URL and sha256 |
| [`gv_clip.py`](gv_clip.py) | The before-and-after clip of #363's child 4: each rebuilt part as drawn at a base commit beside today's, under one camera ([unlisted on YouTube](https://youtu.be/KdM-u3TSzfw); it replaces `lU4IdGDgd_Y`, whose parts stood still: PyVista 0.49's `screenshot()` renders only on its first call, so each frame now calls `render()`, and the parts lie on their sides so bodies of revolution show their turn) |
| [`gv_fit_25gx.py`](gv_fit_25gx.py) | The 25GX (grade C) fitted to its one public photo: a pinhole camera on the silhouette (IoU 0.873), five marked points' errors, and the outlet's angle measured on the photo (71 deg from straight down; drawn at 70) ([`out/fit_25gx.json`](out/fit_25gx.json)); the photo stays in `/tmp` |
| [`gv_fit_35306.py`](gv_fit_35306.py) | The Justrite 35306 stand (members grade C) fitted to the brochure's photo: silhouette IoU 0.872, six corners' errors, the panel measured in the photo ([`out/fit_35306.json`](out/fit_35306.json)); the photo stays in `/tmp` |
| [`gv_fit_header.py`](gv_fit_header.py) | The Harris header (valves grade C) against the catalog photo its valves were scaled from: silhouette IoU 0.815 and six points' errors ([`out/fit_header.json`](out/fit_header.json)); the photo stays in `/tmp` |
| [`gv_clip_supply.py`](gv_clip_supply.py) | The before-and-after clip of #363's child 3: the argon supply (FT-1 and FT-0 wide, then the valve, header, stand and the panel's two hose connections) as drawn at a base commit beside today's, under one camera ([unlisted on YouTube](https://youtu.be/yNWmoD8BWao); it replaces `7uw-TsY7bZE`, made before the 25GX's outlet was angled) |

## Running it

```bash
python desktop-lpbf/fast-track/cad/ft_checks.py                     # every check, with section 9 for these parts
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_checks.py   # just section 9 -> out/gv_checks.{json,md}
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fidelity.py # FIDELITY.md
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_pid.py      # PID.md
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_flow.py     # FLOW.md
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_export.py   # /tmp/gv-step/gas-vacuum-<state>.step
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_probe.py FT-1 "Exhaust bulkhead union 1" 10   # the right-wall nut 10 mm further in
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_probe.py FT-1 "Exhaust bulkhead union 1" --crowfoot --reach=30 --head=32   # a crowfoot on it
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/fetch_vendor.py --dir /tmp/gv-vendor    # then gv_verify.py
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_pump_fit.py /tmp/4396k21.png profiles   # McMaster's image, saved to /tmp (never committed)
git worktree add /tmp/gvbase 99c41ed5 && python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_render.py cache /tmp/gvbase
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_render.py
xvfb-run -a python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_clip.py --out /tmp/gv-clip   # -> gv_clip.mp4
xvfb-run -a python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_clip_supply.py --out /tmp/gv-clip3   # -> gv_clip_supply.mp4
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fit_25gx.py      # after fetch_vendor.py --only argon -> out/fit_25gx.json
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fit_35306.py     # after fetch_vendor.py --only argon -> out/fit_35306.json
python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fit_header.py    # after fetch_vendor.py --only argon -> out/fit_header.json
```

## Licenses

No vendor file is in this repository. McMaster-Carr, Ideal Vacuum, Accu-Glass, Swagelok, Brennan, Dwyer, ASCO,
Alicat, Harris, INFICON, Macurco, Alpha Omega, Parker, Dixon, Pexco and Control Devices publish CAD and drawings for their customers' use, not for
redistribution. Every part here is our own geometry, built from their dimensions, and `fetch_vendor.py` lists each file
we read with its URL and sha256 so anyone can fetch the same file and check it. McMaster's CAD needs a browser, so
those rows say how they were fetched (through a lab Pi) instead of downloading.

## Grades

A: from the vendor's STEP (measured against it); B: from a dimensioned drawing or a standard's table; C: scaled from
photos; D: a class part, sized from what parts of its kind measure; made: our own part. `FIDELITY.md` lists the D parts
and what would lift each.

## Checks

`gv_checks.py` tests every tube and hose against its bender's radius (or the hose maker's minimum) and against
Swagelok's straight length at each compression fitting, then every hex with an open-end wrench of its size: 30 degrees
of swing in 72 directions, a fist on the handle, the lid or door open and the recoater clear. A backup wrench needs one
free position; parts turned by hand (KF wing nuts, the 4123K45's lever) need room for a hand. A nut neither wrench
can swing on is tried with #361's crowfoot set (on a 3/8 in. drive, no extension, 3 in. or 6 in.). Hexes made up on
the bench are listed, not counted as blocked. The exhaust tee is made up before the cables are routed past it
(`BEFORE_CABLES`), so its test leaves the cables out. The method and its assumptions are in its docstring.

## FT-1V's pump line (#363, child 4 and the integration)

The pump is drawn from the photo fit, so its intake is where the image puts it: a flare cross on the block's top,
under the grip. A 3/8 in. flare to KF25 adapter (about 70 mm) standing up there would hit the grip, so the adapter
lies along +x on the cross's side branch (taken to be the 3/8 in.; the image can't say which branch is which) and the
KF clamp's wing nut points toward the room (up it meets the grip, down the motor). Child 4 moved the pump about 370 mm
further left on the floor (x -1624 to -1254, was -1250 to -882), so the bellows came down beside it, clear of the
bench and the laser: a 91 in. run, where McMaster's 3497N23 is 24 in.

**The integration orders a longer bellows rather than moving the pump again:** no floor spot is within a stock 24-48
in. one, because the valve's outlet faces up 1116 mm above the pump's KF face and the line has to clear the bench's
edge (about 75 in. at the shortest), and a pump on the bench would shake the optics. The bellows is Kurt J. Lesker's
MH-QF-B80 (KF25 both ends, 80 in. face to face, 1 in. ID, 0.008 in. wall; $335.00 on Lesker's table, 2026-12-11), the
longest stock KF25 bellows of the three makers read (McMaster's 3497N stops at 39 in., Ideal Vacuum's at 1000 mm).
`cube_outside()` lays it at its length: up off the valve, bent toward the laser at 190.5 mm (3497N23's minimum, taken
for it), over the laser, down 7.5 mm clear of the bench's left edge (x -886, solved by `fit_length`) and into the
pump's adapter. The pump stands where it reaches: x -1354 to -985, about 270 mm nearer the bench than child 4's (intake
x -1169, was -1438). Past its own clamps, valve and pump, the line clears the bench top by 7.5 mm, the gantry's
diagonal brace by 23.9 mm and the laser's chassis by 29.8 mm (OCC's distances); 2006.6 mm between its stubs, no bend
under 190.5.

## The header's outlet: Harris's three parts (#363's integration)

No maker lists one 1.00-11.5 NPS to CGA 580 adapter, so FT-1's header outlet takes three Harris parts: the 9005708
union bushing (1.00-11.5 NPS RH x 1/2 MNPT, brass, 3000 psig; Airgas lists it 2-3/16 in. long), a 1/2 NPT brass
coupling and a 9005700 valve (1/2 MNPT x CGA 580, the header's own station valve), whose CGA 580 takes the 25GX's nut.
Chosen because it keeps child 3's fitted 25GX and its 7915A3 hose and adds a shutoff at the header's outlet. Harris
publishes no lengths for the valve or the coupling, so `nps_cga580_adapter` stays one envelope (55 mm, grade D) until
the three are measured; then the 25GX turns 90 deg onto the valve's side outlet and the 7915A3 is laid again.

## Assembly order

Four steps the model and `gv_checks.py` assume, in the order they come up:

- **Exhaust bulkhead union 1 (right wall):** its inside nut sits under the box's top flange, where no wrench turns it,
  so it is made up on the bench on the right exhaust line's 1/2 in. tube. With the bed out, the union goes into the
  wall from inside; only its locknut (outside, the body hex held with a stubby) and the reducing union's 1/2 in. nut
  are turned in place.
- **The exhaust tee** (3/4 in. union tee) is made up before the electrical cables are routed past it
  (`BEFORE_CABLES`).
- **FT-1's exhaust bulkhead union 2 (back wall):** its nut takes a 7/8 in. crowfoot on a 3/8 in. drive ratchet (no
  extension, the handle at 90 deg); no open-end wrench swings there. The crowfoot's size is #361's what-if, not a
  measured tool.
- **The RMC-104's inlet:** the 50785K66 bushing and the 79215A713 adapter are made up on the bench before the meter
  goes on the panel (`BENCH`).
