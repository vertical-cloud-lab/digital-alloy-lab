# Shop drawings (generated, not checked)

One sheet per made part of the low-profile desktop LPBF, generated from the CadQuery model by
[`cad/drawings.py`](../cad/drawings.py), plus assembly sheets with balloons from
[`cad/drawings_assembly.py`](../cad/drawings_assembly.py) (issue #260, PR #266). There are 184 part sheets (2026-12-16: the sliding guard door's carriages and stiffeners,
DLP-176 and DLP-177, since its rails end at the guard's sides, [`guard-door/README.md`](../guard-door/README.md); the six
guard panels and the door moved up two numbers, to DLP-178–184. 182 on 2026-12-09 after D8, which added B3's two
zero-point arms; 180 with the tensile-bar modules, 165 that morning): the M50 machine with the monitoring hardware and the
brush cartridge has 136 (the port insert and the zero-point valve's bracket were new on 2026-12-09), the S25,
L75, B3 and M50C modules' and reservoirs' own parts add 13, 14, 15 and 4, and the default M50 adds the 2 made parts only it has: the blade holder (the brush cartridge takes its place in the
first build) and the LP blanking cap (the LP adapter boss takes its place). Until 2026-12-09 those two had no sheet. L75 has
four sheets fewer than before because every module now has the same 161 mm rod, and L75's striker disc and Macor rings are
drawn on the M50's sheets. **No machinist or engineer has checked them.** Every sheet
says so in red in its title block. Check each dimension against the model before you cut anything.

On 2026-12-16 only the sheets that changed were committed: DLP-176 to DLP-184, the index and the drawing set. The other
175 part sheets and the assembly sheets still carry 73732230's stamp. Regenerated that day, they differed only in that
stamp, the DXF writer's timestamps and GUIDs, and float noise below 10⁻¹² mm, so they were left as they were.

| File | What it is |
|---|---|
| `pdf/DLP-nnn-<part>.pdf` | One part per file: ANSI B (17 x 11 in.), third-angle projection, millimeters |
| `dxf/DLP-nnn-<part>.dxf` | The same part's views at 1:1 on layers `VISIBLE`, `HIDDEN`, `DIM` (ordinate dimensions), `TEXT` (the tables and notes) |
| `assembly/A1-...pdf` to `A6-...pdf` | Assembly sheets: shaded views of the machine (front left, the chamber open, from below, back right, and the S25 and L75 modules from below), with balloons on the parts that view shows: every made part with at least 60 pixels showing in the render, then bought parts with at least 900, up to 92 balloons a sheet. A blue balloon is a made part and carries its drawing number; a gray balloon is a bought part, listed with its BOM line and vendor part number. Fasteners are left out ([`fasteners.md`](../fasteners.md) lists them). `assembly/balloons.csv` lists every balloon |
| `drawing-set.pdf` | Every sheet in one file: the assembly sheets first, then the parts in drawing-number order |
| `index.csv`, `index.json` | One row per drawing: part name, other parts drawn by the same sheet, module, process, quantity, material, finish, BOM line, mass, size, scale, number of feature rows |

## What a sheet shows

- **Views:** front, top and right, with hidden lines dashed, from OpenCascade's hidden-line removal on the part's exact solid,
  and an isometric view that is not to scale. A part that sits turned in the machine (the purge lever, for example) is drawn
  square to its own faces, and a note says so.
- **Dimensions:** ordinate dimensions from a datum corner (the part's minimum X, Y and Z) to the planes of its flat faces.
- **Feature table:** every hole, bore and boss, with its diameter, axis, depth or "THRU", its position from the datum corner,
  and its specification where a joint in `cad/joints.py` cuts it: tapped (with the tap drill), STI thread for a helical insert
  (with the insert's part number), clearance, counterbore, reamed H7 for a dowel, or an SAE J1926-1 O-ring boss port.
  A hole takes the specs of the fasteners `joints.py` places on its axis, whichever joint `joints.CUTS` files its cut under.
  The model's own code gives the thread of a few holes it cuts outside `joints.py`, and `MODEL_HOLES` in `drawings.py` carries
  them: the fiber heads' M6 x 0.75, the M4 holes for the monitoring hardware in the chamber body and the lid, and the leveling
  mounts' M8. Identical features share one F-number, which labels them on the views. Corner radii are listed in one line.
- **Tolerances and finishes the analyses need:** read from the analysis or note named in brackets after each row (the seal
  checks in `analysis/out/seals/seals.md`, the tolerance table in `machining.md`, the door-seal FEA, `hot-swap.md` and so on).
  A row the source calls "suggested" says so. Every O-ring groove the model registers in `GLANDS` gets its depth and width at
  +/-0.05 mm and the surface finishes from Parker's handbook, as `seals.py` checks them.
- **Material, finish, quantity per machine, BOM line and mass** in the title block. The mass is the drawn solid's volume times the
  material's density. Copies of a part that are the same solid are one drawing with their quantity; a mirror-image copy is
  counted and noted as opposite hand.

## Known limits

- Holes are drawn the size the model cuts them: a tapped hole at its thread's nominal diameter, an insert's hole at the
  insert's installed diameter. Cut them to the feature table's specification, not the drawn size. Threads are not drawn.
- The model leaves some features out, and the sheets say so where it matters: the overflow bin's cam lobes are modeled as
  plain cylinders (their sheet adds the Ø5 bore, 1.5 mm off center, from `lpbf_low.BIN`), and the lobes' set-screw holes and
  the shafts' flats are not modeled at all. The left door balance crank's hub and the left arbor take the door drive's Ø6
  D-shaft (`cad/automation.py`), but the model cuts both bores round, so DLP-017 and DLP-021 give a plain Ø6 THRU with no
  flat. Size the D-flat from the drive's shaft before cutting. The purge tube's fitting is the envelope of a bought fitting that is not chosen
  yet, so its sheet describes the bore-through modification.
- The model drills no holes in the chamber door (DLP-033): the door balance cranks', latch brackets', handle's and hinge's
  fixings sit against it undrilled. The purge stop bracket's collar (DLP-025) has no split or pinch screw, and its Ø4 pin
  and washer are fused to it. The right door balance shaft's M12 x 1 end thread (DLP-020) is not modeled. Each sheet says so
  in a note or a row. The brush holder's two ball-plunger detents are spherical, so they are a row of their own, not in
  the feature table.
- A hole with no specification in its feature table is one for which neither `joints.py` nor the model's own code says what goes in it:
  158 rows on 81 sheets (184 on 85 before 2026-12-06's second check). Most are bores, O-ring counterbores and clearance holes. Find out what fits each one before cutting it.
- Where the model's material is a stand-in, the sheet gives the real one: the laser guard panels and the sliding guard door
  are 6061 in the model, and their sheets give the 0.063 in. 5052-H32 sheet that BOM line S9 buys. The panels are modeled
  1.5 mm thick and the door as a 4 mm envelope, and their sheets say so.
- The overflow bin's grip fin is 6061, and the model joins it to the 316L bin with no fastener. Its sheet says that 6061
  can't be welded to 316L, so how it is fixed has to be decided first.
- The general tolerance (ISO 2768-mK), edge breaks and the default Ra 3.2 µm in the title block are the generator's suggested
  defaults. No analysis sets them.
- `machining.md` gives the build module's bore fit for the M50 only (Ø50.80 H7, Ra ≤ 0.4 µm, honed). The S25 and L75 sheets
  apply the same fit at their own bores (Ø25.40 and Ø76.20, with H7's limits from ISO 286-2) and the plate gaps from
  `module_params.py`, and they say so. Each module's gland plate and rod glands come from its own entries in the model.
- If OpenCascade reports a part's solid as not valid, its sheet says so, because its mass and hidden lines may be wrong.
  None did on the run that made these sheets. The left bin crank did before 813dbb8, when its sheet gave 1.4 g for a 5.1 g part.
- The ordinate dimensions cover flat faces only. Cylindrical features are located in the feature table. A curved or sloped
  face that is neither is shown in the views but not dimensioned. Read it from the DXF, or from the STEP. The committed `cad/out/desktop-lpbf-low.step` was written on 2026-12-06 from `build()`'s default model (M50, 292 parts), which has the bin and the door balance but not the monitoring hardware or the brush cartridge; `python desktop-lpbf/cad/lpbf_low.py` writes it again.
- Welded and sheet parts are drawn as finished, with no flat patterns or weld symbols.

## Regenerating

From the repository root, on the runner set up by `cad/robotbuild/runner/setup.sh`:

```bash
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py             # every part, plus the assembly sheets
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py --priority  # the parts the brush and door work changed, and the chamber
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py "--only=Overflow bin,Brush holder"
```

`--priority` and `--only` number their sheets from DLP-001 and write their own index, so they write to `/tmp/dlp-drawings-subset` unless `--out=DIR` says otherwise. Only a full run replaces this folder.

The full run took 12 minutes on the runner beside two 4K video renders: about 6 for the part sheets and 6 for the assembly sheets. The assembly sheets alone took 3 minutes with less else running, and the whole run 5 minutes 15 seconds with no other heavy job (2026-12-06). They render each view twice
(shaded, then with every part a flat color of its own, so that each balloon's leader ends on a pixel where its part is the
one in front). `DWG_MODULES=M50` builds only the M50 machine, which is quicker when the parts you want are not in the S25 or L75 modules.
Drawing numbers follow the order the generator draws in (the priority parts first, then by BOM line), so they can change
when parts are added to the model. Refer to a part by its name as well as its number.
