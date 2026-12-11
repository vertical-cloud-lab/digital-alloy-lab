# The enclosure, frame and gantry, drawn from their makers' files (#350)

This folder draws the fast track's box, cube, T-slot frame and interlocks as they really are. `ft_model.py` uses
these parts in every state (S1, S2, FT-0, FT-1 with its three beds, FT-1V). [`FIDELITY.md`](FIDELITY.md) grades
each part by its source and says what the vendors' files showed that the old envelopes had wrong.

| File | What |
|---|---|
| [`ef_cube.py`](ef_cube.py) | Ideal Vacuum's 12 in. Cube: frame P107540, plate P108171, hinge P106868 (shut), quick knob P107936, O-ring, 1/4-20 SHCS, KF-25 U-clamp P108102 and port |
| [`ef_saginaw.py`](ef_saginaw.py) | Saginaw SCE-16EL1208SSLP: body and collar, door pan, poured gasket, SCE-DLSBB latch, SCE-3918SS hinges and L-pins, collar studs, ground studs, label |
| [`ef_tslot.py`](ef_tslot.py) | 80/20 30-3030 and 45-4545 sections, mitred cuts, 30-4302 brackets, 14014 pivots, the 30-2565 45° support, M6 button heads, 13117 / 13129 and M8 13025 / 13049 T-nuts |
| [`ef_safety.py`](ef_safety.py) | Omron D4NS-2CF safety switch, D4DS-K1 key, our key bracket |
| [`ef_parts.py`](ef_parts.py) | places all of the above for `ft_model.build()`: the cube with its door hardware and KF ports, the interlocks, the frame's brackets and feet, the box's mounting; and the enclosure fan (Noctua NF-F12 industrialPPC-24V-2000 SP IP67 PWM) on its strip on the back left post (`fan_on_post`) |
| [`fetch_vendor.py`](fetch_vendor.py) | downloads the vendor files (URL and sha256 for each) into `/tmp/ef-vcad`. None of them may be redistributed, so none is committed |
| [`ef_verify.py`](ef_verify.py) | compares our parts with the vendor files, by volume and by booleans |
| [`ef_checks.py`](ef_checks.py) → `../../out/ef-checks.md` | tool access (the box's latches, the cube's plate screws, its door knobs and KF clamp screws) and the two door swings on their real pivots |
| [`ef_render.py`](ef_render.py) → [`img/`](img/) | before/after stills of each part |
| [`ef_export.py`](ef_export.py) | this subsystem alone as STEP assemblies for FT-1 and FT-1V: 17.4 and 33.0 MB, so they are not committed |
| [`ef_support45.py`](ef_support45.py) → `../../out/ef-support45.json` | the 30-2565's counterbores read off 80/20's own model of the part (its CAD tab's eDrawings preview, fetched to `/tmp/ef-vcad`, sha256-checked, not committed), and our support's fit to it |

```bash
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/fetch_vendor.py         # the vendor files, sha256-checked
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_verify.py            # ours against theirs (~10 min)
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_checks.py            # tool access and door swings
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_export.py /tmp/ef-step # the subsystem as STEP (not committed)
python -I desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_support45.py        # the knee brace against 80/20's model (~1 min)
git show 99c41ed5:desktop-lpbf/fast-track/cad/ft_model.py > /tmp/ef-old/ft_model_old.py   # PR #294's model
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_render.py /tmp/ef-old/ft_model_old.py
# ... /tmp/ef-old/ft_model_old.py frame frame-knee     # just those pairs
```

Changes to the shared `ft_model.py` are kept small:

- it imports `ef_parts`, `ef_saginaw` and `ef_tslot`, and its T-slot helpers return 80/20's sections;
- the cube's constants (plate 301.75 mm, a 7.62 mm flange plus a 7.62 mm boss, opening 256.54 mm) and the box's
  lid height (`levels()["roof_in"]`, from Saginaw's STEP) change;
- `door_hinge()` returns the L-pins' axis, and `open_door()` turns the latch cams before the lid swings;
- `DOOR_GROUP` adds the gasket and the interlock key;
- `P["door_open_deg"]` is 21 (the lid's free swing on its L-pins in FT-1);
- the posts' top (`z_up_top`, also in `fab/parts.py`) is 30 mm above FT-1V's cross-beam, not 10, so the beams' top
  brackets fit;
- the side diagonals and back knee braces are built between `ef_tslot.pivot_14014()` pivots, cut square;
- the front knee braces are 80/20 30-2565 45° supports (`ef_tslot.support_45()`), 91.9 mm each way from the corner,
  not 80, with their screws and T-nuts. The part keeps its name's prefix, so the FEA still finds them;
- the fan (FT-1 and FT-1V) hangs on a strip on the back left post's inner face (`ef_parts.fan_on_post`). In FT-1V
  it blows on the cube's left plate, not its back.

`ft_checks.py` gains the designed contacts of the new hardware (`JOINTS`), `ft_cassette.py` passes the cassette through
the cube's real opening, and `fab/parts.py` lists the frame's real bill (`fab/out/bought.csv`).

Both moves ripple into the other subsystems:

- FT-1V's process stack is 7.7 mm lower than before. `P["dz_cube"]` is 13.3 mm, not 21.0. The posts are 12.3 mm
  taller: 7.7 mm less for the stack, 20 mm more for the brackets.
- The box's lid, and the window stack on it, are 15.7 mm higher in S2, FT-0 and FT-1.
