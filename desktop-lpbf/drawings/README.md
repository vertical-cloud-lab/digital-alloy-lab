# Shop drawings (generated, not checked)

One sheet per made part of the low-profile desktop LPBF, generated from the CadQuery model by
[`cad/drawings.py`](../cad/drawings.py) (issue #260, PR #266). **No machinist or engineer has checked them.** Every sheet
says so in red in its title block. Check each dimension against the model before you cut anything.

| File | What it is |
|---|---|
| `pdf/DLP-nnn-<part>.pdf` | One part per file: ANSI B (17 x 11 in.), third-angle projection, millimeters |
| `dxf/DLP-nnn-<part>.dxf` | The same part's views at 1:1 on layers `VISIBLE`, `HIDDEN`, `DIM` (ordinate dimensions), `TEXT` (the tables and notes) |
| `drawing-set.pdf` | Every sheet in one file, in drawing-number order |
| `index.csv`, `index.json` | One row per drawing: part name, other parts drawn by the same sheet, module, process, quantity, material, finish, BOM line, mass, size, scale, number of feature rows |

## What a sheet shows

- **Views:** front, top and right, with hidden lines dashed, from OpenCascade's hidden-line removal on the part's exact solid,
  and an isometric view that is not to scale. A part that sits turned in the machine (the purge lever, for example) is drawn
  square to its own faces, and a note says so.
- **Dimensions:** ordinate dimensions from a datum corner (the part's minimum X, Y and Z) to the planes of its flat faces.
- **Feature table:** every hole, bore and boss, with its diameter, axis, depth or "THRU", its position from the datum corner,
  and its specification where a joint in `cad/joints.py` cuts it: tapped (with the tap drill), STI thread for a helical insert
  (with the insert's part number), clearance, counterbore, reamed H7 for a dowel, or an SAE J1926-1 O-ring boss port.
  Identical features share one F-number, which labels them on the views. Corner radii are listed in one line.
- **Tolerances and finishes the analyses need:** read from the analysis or note named in brackets after each row (the seal
  checks in `analysis/out/seals/seals.md`, the tolerance table in `machining.md`, the door-seal FEA, `hot-swap.md` and so on).
  A row the source calls "suggested" says so. Every O-ring groove the model registers in `GLANDS` gets its depth and width at
  +/-0.05 mm and the surface finishes from Parker's handbook, as `seals.py` checks them.
- **Material, finish, quantity per machine, BOM line and mass** in the title block. Copies of a part that are the same solid
  are one drawing with their quantity; a mirror-image copy is counted and noted as opposite hand.

## Known limits

- Holes are drawn the size the model cuts them: a tapped hole at its thread's nominal diameter, an insert's hole at the
  insert's installed diameter. Cut them to the feature table's specification, not the drawn size. Threads are not drawn.
- The model leaves some features out, and the sheets say so where it matters: the overflow bin's cam lobes are modeled as
  plain cylinders (their sheet adds the Ø5 bore, 1.5 mm off center, from `lpbf_low.BIN`), and the lobes' set-screw holes and
  the shafts' flats are not modeled at all. The purge tube's fitting is the envelope of a bought fitting that is not chosen
  yet, so its sheet describes the bore-through modification.
- The general tolerance (ISO 2768-mK), edge breaks and the default Ra 3.2 µm in the title block are the generator's suggested
  defaults. No analysis sets them.
- The ordinate dimensions cover flat faces only. Cylindrical features are located in the feature table. A curved or sloped
  face that is neither is shown in the views but not dimensioned. Read it from the DXF or the STEP file.
- Welded and sheet parts are drawn as finished, with no flat patterns or weld symbols.

## Regenerating

From the repository root, on the runner set up by `cad/robotbuild/runner/setup.sh`:

```bash
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py             # every part, plus the assembly sheets
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py --priority  # the parts the brush and door work changed, and the chamber
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py "--only=Overflow bin,Brush holder"
```

`DWG_MODULES=M50` builds only the M50 machine, which is quicker when the parts you want are not in the S25 or L75 modules.
Drawing numbers follow the order the generator draws in (the priority parts first, then by BOM line), so they can change
when parts are added to the model. Refer to a part by its name as well as its number.
