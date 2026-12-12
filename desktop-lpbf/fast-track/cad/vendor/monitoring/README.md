# Monitoring parts drawn to the makers' numbers (issue 353)

FT-1's monitoring subsystem (MON1-MON10 in [`../../README.md`](../../README.md#monitoring-mon1-mon10)), rebuilt from
the makers' STEP files and drawings as our own parametric code, and checked against the real parts' optics.

| File | What it is |
|---|---|
| `mon_parts.py` | the builders and the assemblies `ft_model` places: camera and port (MK-19b, lens, MK-20c wedge, HQ camera, post), lights (MK-21a, SM1T2, MCWHL7, FESH1000), MON4's branch (MK-22a, SM1L15 optics, ER2 cage, ST1XY-S, SM1T2, the PDA36A2 with the P500K in its adapter), the AE sensor, its hold-down and cable, MON6's patch thermocouples and the box-air probe's bulkhead union, the PicoScope, the LEDD1B drivers, the MON10 box, and L9b, the DET10A2 step-response fixture at S2. `SOURCES` names each part's source. |
| `FIDELITY.md` | each part's grade (A STEP, B drawing, C photo, D envelope), its source and origin |
| `extensions.md` | issue 353's extensions: E4 and E5 done; notes for E6 (the photodiode's buffered split), E3 (a thermal camera), E1 and E2; and the camera's distance with the real pupils |
| `sources.csv`, `fetch.py` | the 99 makers' files with URLs and sha256. None may be redistributed, so they are fetched to `/tmp/ft-vcad/monitoring/`, not committed. |
| `fit/picoscope_4824a.py`, `fit/xe3450.py` → `fit/out/*.json` | #363 (fidelity wave 2): the PicoScope 4824A read off Pico's p. 17 panel drawings and Batronix's photo with its camera solved (58 points, 0.53 px rms; IoU 0.987, 0.992, 0.993; the corner bumpers' depth from the silhouette), and the XE-3450-001 patch off the TC-57's photo (IoU 0.919 at the drawn 13 wide; 0.960 at the photo's 14.3, with the corner radii fitted to its outline). Every value with its 1 sigma; run from `cad/` as `python -m vendor.monitoring.fit.<name>` after `fetch.py` |
| `verify.py` → `out/verify.json` | our builders' extents and volumes against the makers' STEP files |
| `optics_check.py` → `out/optics.json` | the camera's field through every aperture to its lens's real entrance pupil, the lights' cones, the photodiode's field stop and its spot on the die |
| `tube_path.py` → `out/tube_path.json` | the beam tube's half-shells past MK-19b: straight out, and the −x half turned 180° then slid +x |
| `before_dump.py`, `render_parts.py` → `img/` | before (PR 294's head, `99c41ed`) and after stills of each part |
| `out/checks-monitoring.json`, `.md` | the full `ft_checks` run on this branch (on ecd3ca92, 18:29-18:56 UTC: 0 clashes in every state, the beam clear, the door 26 deg; with L9b in S2, whose detector is 24.7 mm from the beam, and MON10's Comepi key switch), kept here, because `../../out/checks.*` is shared by the six FT-1 sessions and is regenerated when they merge. It matches the runs on 40ceed4f (the GCX1420 key switch) and b7663174 (before the key switch) exactly, and the run on 62d221a except for S2's two L9b parts. The 16 mm lens was redrawn after it: see the next row. |
| `out/checks-lens16.json` | `ft_checks.py FT-0 FT-1`, then `ft_checks.py bedswap`, after the 16 mm lens was redrawn from its drawing (a1b02688), which put the camera 5 mm farther out in FT-0 and with the Ø40 and Ø25 beds. It covers interference and the beam in FT-0 and the four FT-1 runs (T3, the Thorlabs piston, Ø40, Ø25), and the bed swap: 0 clashes, and the same contacts, beam distances and swap paths as the full run. The camera's numbers and the sight lines use the lens's pupil, which didn't move. |
| `out/checks-camera-posts.json` | `ft_checks.py FT-0 FT-1 FT-1V`, the door swing and the bed swap, after the camera's posts were drawn as bought (`CAM_POSTS`: TR30/M on FT-1T3, TR50/M with the 16 and 25 mm lenses; the model drew TR20/M and TR40/M before), with the redrawn 16 mm lens. 0 clashes. The contacts, beam distances, door (26 deg) and swap paths are the same as the full run's. |
| `out/checks-child7.json` | #363 (fidelity wave 2, child 7): `ft_checks.py FT-1`, then `ft_checks.py S2 FT-0 FT-1V`, on a1b8b11d plus the XE-3450-001's rounded corners (8393cfe1 once rebased), so with the PicoScope's corner bumpers too (11:04-11:32 UTC). Every build has the same parts and the same 5 or 6 clashes as the shared `checks.json` (the hurrySCAN's input stack against MK-09, MON4's branch against the gantry's braces), none with the PicoScope, the patches, their leads or plugs; 0 beam hits; gas and vacuum 0 routes failing. Child 2's later merged run (e6dc1a98, with the bumpers, before the corners) agrees for these parts. Kept here, not merged: the merged runs had the K1/K2 relays' STEPs cached, which this runner lacked. |
| `mon_clip.py` → `out/joints-mon6-mon8.json`, the clip | #363, child 7: `prep` builds FT-1 and FT-1V once and measures the patches' and the PicoScope's joints with OCC (every seat 0.0 mm; the USB port 22.5 mm from the tower's bezel; the PicoScope's nearest neighbors); `render` draws the before-and-after clip ([youtu.be/y_5_-glUoDM](https://youtu.be/y_5_-glUoDM), unlisted; it supersedes [1ulfh9p75qU](https://youtu.be/1ulfh9p75qU), before the corner bumpers, and [mdXRuid4ZyU](https://youtu.be/mdXRuid4ZyU), before the patch's rounded corners) |

## Run it

From `desktop-lpbf/fast-track/cad/`:

```bash
python3 vendor/monitoring/fetch.py                                   # the makers' files, sha256 checked
(cd vendor/monitoring && PYTHONPATH=. python3 -P verify.py)
PYTHONPATH=.:vendor/monitoring python3 -P vendor/monitoring/optics_check.py
python3 -P vendor/monitoring/tube_path.py                            # the half-shells past MK-19b (~2 min)
PYTHONPATH=.:vendor/monitoring python3 -P ft_checks.py               # interference, beam, sight lines, doors (~25 min)
git worktree add /tmp/base 99c41ed5 && (cd /tmp/base/desktop-lpbf/fast-track/cad && \
  python3 <this dir>/before_dump.py /tmp/mon/before)
(cd vendor/monitoring && PYTHONPATH=.:../.. xvfb-run -a python3 -P render_parts.py /tmp/mon/before)
```

## What changed in the shared files

- `ft_model.py`:
  - imports `mon_parts`;
  - adds MON10 to the `MON` table;
  - MON4's, MON5's and MON8's blocks and the bodies of `_add_camera` and `_add_light` call `mon_parts`;
  - `camera_geometry` adds `port_u` (MK-19b's axis: the box's port is bored for the FT-1T3 view) and `pupil_s` (the
    real lens's entrance pupil);
  - `light_geometry` sets `src` to the LED's emitter;
  - MON6: the patches from `patch_on`, the box-air probe and its union from `box_air_parts`, and the back wall's hole
    for the union at 13/64 in.;
  - MON5's cable at RG-58's diameter, renamed;
  - S2's block adds L9b (`step_fixture_parts`, 4 lines).
- `ft_checks.py`: the sight lines use `pupil_s` and `src` (2 lines).
- `../../fab/parts.py`: MK-19b and MK-21a in place of MK-19's flat ring and `port_groove`; MK-13's tap note; MK-15c's
  M3 tap for the AE hold-down, and the hold-down itself (MK-15d, bent sheet).
- `../../parts.csv`: MON1, MON2, MON4 and MON6 itemized at the prices read 2026-12-10; MON10 (with its connectors)
  and L9b added, both at qty 0.
- #363's integration pass (child 7's and child 1's hand-offs):
  - `mon_parts.py`: the PicoScope's USB 3.0 cable (MON8b: L-com CA3A-90UB-1M, its up-angle B plug in the scope's
    rear port, the straight A plug in the PC's front USB 5 Gbps port, the cable at R 55 between them), and MON10's
    shelf (`mon10_shelf`), which raises the box 1.6. `bench_parts` adds both, so `ft_model.py` is unchanged here;
  - the PicoScope's Gen BNC stays capped: nothing uses the scope's signal generator;
  - `ft_model.py`'s fiber section and `../laser-optics/lo_parts.py` (`fiber_supports`, `loop_clamp`): the fiber's
    mast, boom, drop, clamps and the spare's reel (L12), the spare coil's keep-out moved onto the reel;
  - `ft_checks.py`: one joint, the supports' M6 screws in their T-nuts;
  - `../../parts.csv`: MON8b and L12 added; MON6 orders 2 × IM-K-M with the patches (the TC-57 gives bare tails);
    MON10 lists its shelf;
  - checked on b5bf110e: every part added or moved here (the PicoScope, MON8b, MON10 and its shelf, the fiber, its
    supports and the coil's keep-out) intersected with every other part, `ft_electrical`'s included, in S1, S2, FT-0,
    FT-1 (T3, Ø40, Ø25 and the Thorlabs piston) and FT-1V: no clash. The one overlap is the supports' M6 screws in
    their T-nuts (1271 mm³), a designed joint. The full `ft_checks.py` run is the integration's.

The part names keep the prefixes `ft_checks` keys on: "Camera port ring", "Camera port window", "Light port ring",
"Raking light", "Layer camera" and "Camera post". The windows and filters inside the light blocks carry the block's
name, so the sight lines skip them, and on the cube they swing with the door.

## Results

They are in [`../../README.md`](../../README.md#the-monitoring-parts-drawn-to-the-makers-numbers-issue-353-2026-12-10):
- the camera port's redesign (MK-19b) and why;
- the FESH1000 in every port;
- the lights' condenser dropped;
- MON4 restacked to the real parts (the P500K in the PDA36A2's adapter, 2.69 from the die);
- 0 clashes in every state, the AE hold-down off MK-15's top face, the PDA36A2 clear of the gantry brace;
- the beam tube's −x half-shell past MK-19b;
- #363's merge: #357 put the input mirror's kinematic mount on the block's chamfer and #362 pivoted the gantry's braces, so MON4 now folds up: MK-22a 17 mm off the block's back face on two Ø6 standoffs, a 30 mm cage cube with a 45° turning mirror on its −x face, and the branch standing on the cube's top (`ft_model.py`). #407 drew the cube from Thorlabs' STEP as the CCM1-P01 with its MRA25-P01 mirror. It had been a 41 mm "CM1-P01 class" estimate, and Thorlabs discontinued the CM1-P01 in 2016. The branch is now seated in the cube's top port, where before it floated 8 mm above it. The return is collimated there, so the extra 55 mm of path (66 mm on the estimate) moves no focus;
- the sight lines;
- L9b at S2 ([`FIDELITY.md`](FIDELITY.md#l9b-the-step-response-fixture-at-s2-new-issue-353s-extension-e4)).
