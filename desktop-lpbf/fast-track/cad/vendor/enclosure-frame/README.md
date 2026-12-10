# The enclosure, frame and gantry, drawn from their makers' files (#350)

This folder draws the fast track's box, cube, T-slot frame and interlocks as they really are. `ft_model.py` uses
these parts in every state (S1, S2, FT-0, FT-1 with its three beds, FT-1V). [`FIDELITY.md`](FIDELITY.md) grades
each part by its source and says what the vendors' files showed that the old envelopes had wrong.

| File | What |
|---|---|
| [`ef_cube.py`](ef_cube.py) | Ideal Vacuum's 12 in. Cube: frame P107540, plate P108171, hinge P106868 (shut), quick knob P107936, O-ring, 1/4-20 SHCS, KF-25 U-clamp P108102 and port |
| [`ef_saginaw.py`](ef_saginaw.py) | Saginaw SCE-16EL1208SSLP: body and collar, door pan, poured gasket, SCE-DLSBB latch, SCE-3918SS hinges and L-pins, collar studs, ground studs, label |
| [`ef_tslot.py`](ef_tslot.py) | 80/20 30-3030 and 45-4545 sections, mitred cuts, 30-4302 / 30-4336 brackets, M6 button heads, 13117 T-nuts |
| [`ef_safety.py`](ef_safety.py) | Omron D4NS-2CF safety switch, D4DS-K1 key, our key bracket |
| [`ef_parts.py`](ef_parts.py) | places all of the above for `ft_model.build()`: the cube with its door hardware and KF ports, the interlocks, the frame's brackets and feet |
| [`fetch_vendor.py`](fetch_vendor.py) | downloads the vendor files (URL and sha256 for each) into `/tmp/ef-vcad`. None of them may be redistributed, so none is committed |
| [`ef_verify.py`](ef_verify.py) | compares our parts with the vendor files, by volume and by booleans |
| [`ef_checks.py`](ef_checks.py) → `../../out/ef-checks.md` | tool access (the box's latches, the cube's plate screws, its door knobs and KF clamp screws) and the two door swings on their real pivots |
| [`ef_render.py`](ef_render.py) → [`img/`](img/) | before/after stills of each part |

```bash
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/fetch_vendor.py         # the vendor files, sha256-checked
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_verify.py            # ours against theirs (~10 min)
python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_checks.py            # tool access and door swings
git show aa46fe0b:desktop-lpbf/fast-track/cad/ft_model.py > /tmp/ef-old/ft_model_old.py
xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_render.py /tmp/ef-old/ft_model_old.py
```

Changes to the shared `ft_model.py` are kept small:

- it imports `ef_parts`, `ef_saginaw` and `ef_tslot`, and its T-slot helpers return 80/20's sections;
- the cube's constants (plate 301.75 mm, a 7.62 mm flange plus a 7.62 mm boss, opening 256.54 mm) and the box's
  lid height (`levels()["roof_in"]`, from Saginaw's STEP) change;
- `door_hinge()` returns the L-pins' axis, and `open_door()` turns the latch cams before the lid swings;
- `DOOR_GROUP` adds the gasket and the interlock key.

Both moves ripple into the other subsystems:

- FT-1V's process stack is 7.7 mm lower than before. `P["dz_cube"]` is 13.3 mm, not 21.0, and the posts are 7.7 mm
  shorter.
- The box's lid, and the window stack on it, are 15.7 mm higher in S2, FT-0 and FT-1.
