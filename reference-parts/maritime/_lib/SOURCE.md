# Where these tools come from

Copied on 2026-12-17 from
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
at commit [`561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa56a93718f6a9e7147e54f46e1080f60ee)
(read only; nothing was pushed there). The interfaces (`Dim`, `Source`, `Part`, `finish()`, `ft1_fit()`, the
`part.yaml` layout, the FT-1 beds and thresholds, the 3-slot, 3 GB `runbuild.py`) are unchanged, so a maritime
`build.py` runs against the aerospace `_lib` and the other way round.

| File | Source | Changes |
|---|---|---|
| `_lib/refpart.py` | `_lib/refpart.py` | marine alloys added to `DENSITY` (NAB, CuNi, duplex, Monel, CP Ti, HSLA, 5xxx Al); `RECONSTRUCTION.md` links the release zip for STEP and STL (`RELEASE_ZIP_URL`), since they are not in git here, and links sources inside the field folder (Edison answers) relative to the part's folder; three fixes (2026-12-18): STLs are meshed with an absolute chord tolerance and cleared of zero-area triangles (`export_stl`), and volumes and masses come from a fine triangulation (`volume_mm3`). See *Three fixes* below |
| `_lib/runbuild.py` | `_lib/runbuild.py` | the systemd unit name carries the slot number, so two builds whose slugs share their first 40 characters and start in the same second no longer collide (one stopped the other on 2026-12-18) |
| `../build_catalog.py` | `build_catalog.py` | adds the `field` and `regulator` columns at the end of `catalog.csv` (every aerospace column kept, in order); maritime system order; material classes for bronze, copper-nickel, duplex and Monel; an `in service` status class for parts installed aboard |
| `../build_gallery.py` | `build_gallery.py` | maritime system order and titles |
| `../make_print_sections.py` | `make_print_sections.py` | the `SECTIONS` table holds the maritime parts; pieces use the same `export_stl` and `volume_mm3` |
| `../rank_print_candidates.py` | `rank_print_candidates.py` | status words for ships (installed aboard, in service, approved, class-approved) |
| `../edison/run_edison.py` | `edison/run_edison.py` | fetched text is scrubbed with this repo's `scripts/edison_redact.py` |

## Three fixes (18 December 2026), worth porting to the aerospace repo

All three come from CadQuery or OpenCascade defaults and are in the aerospace copy at `561a5fa` too.

1. **STL tolerance.** `cq.exporters.export(shape, "x.stl", tolerance=tol, ...)` calls `Shape.exportStl` with
   `relative=True`, so the chord tolerance scales with each face's size. Large curved faces (propeller blades, crane
   hooks, the reducer's cone) came out as a few flat facets. Before the fix, 14 of the 108 maritime STLs were 1.4 to 14 % under
   their STEP volume, and the blade-edge print pieces had 8 to 22 triangles. `export_stl()` passes `relative=False`;
   the tolerance is still the larger of `tol` and 1/5000 of the bounding-box diagonal, so meshes stay bounded.
2. **Volume.** `Shape.Volume()` integrates with a fixed Gauss order. On the DEEP blade section's lofted,
   periodic-spline solid it gave 3.20e6 mm3 for a part whose fine mesh holds at 4.60e6 mm3 (30 % low, so its mass
   was too), and on the 350 t hook's extruded spline outline it was 2 % low. OCC's adaptive integration
   (`BRepGProp.VolumeProperties_s(shape, props, eps)`), which the first attempt of 18 December switched to, is right
   on the blade but does not converge on the hook: 222e6, 216e6 and 209e6 mm3 for eps 1e-3, 1e-6 and 1e-9, against
   a mesh volume that stays at 194.37e6 mm3 for chords from 0.4 mm down to 0.02 mm. Because the hook's plate
   thickness is solved from its stated 1,700 kg, the adaptive value made it 158 mm; with the mesh volume it is 176 mm
   (179 mm with `Shape.Volume()`).
   `volume_mm3()` therefore takes the volume of a fine triangulation of a copy of the shape (absolute chord
   tolerance of 1/5000 of the bounding-box diagonal, at least 0.005 mm), which converged to 0.05 % on every part
   checked. The build scripts that solve a dimension from a stated mass use it too. Rebuilt with it, the DEEP blade section's
   volume and mass rose 45 % over the `Shape.Volume()` figures; every other part moved by less than 0.4 %, and the only
   solved dimensions that changed are the hook's thickness and the Elgin waterbushing's bore depth (511 to 510 mm).
3. **Zero-area triangles.** Where several faces meet at a point (the apex of a cone or a dome, a fillet that runs
   out), OpenCascade's mesher leaves triangles with no area. They make a mesh fail trimesh's watertight check, and
   slicers want closed meshes. Before this fix, 16 of the 109 part STLs failed it. `export_stl()`
   now drops those triangles after writing (trimesh's `nondegenerate_faces`), which closed 10 of the 16. The other six
   are left for a later run. Five have edges shared by more than two triangles, where the solid, or two of its bodies,
   touch along a line: the tubing hanger protector, both WAAM crane hooks, the foil flap fairing and the Servogear
   tool. Two have open edges where a face did not mesh completely: the tkMS block (266 edges) and the 80 t hook (24).
   Their mesh volumes still match the B-rep to 0.3 %. All 30 print pieces are watertight.
