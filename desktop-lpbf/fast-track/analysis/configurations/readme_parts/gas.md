## 3. Gas flow: the argon sheet, shear at the powder, and spatter

Scripts: `gas_cases.py`, `gas_run_case.sh`, `gas_post.py`, `gas_spatter.py`, `gas_plots.py`. Data and the full
write-up: [`gas/README.md`](gas/README.md). Status: `simulated` for the Ø40 bed in the box and in the cube, the
three-bar bed's coarse case and all spatter; `from repo` for the three-bar bed's headline numbers and mesh study.

**What was computed.** The argon cross-flow over the bed in OpenFOAM, on today's CAD: the Ø40 bed in the purge box
and in the vacuum cube (three meshes each), and the three-bar bed (coarse mesh). From each flow field:
the speed of the gas sheet 3 mm over the build area, the shear at the powder against the range where loose powder
starts to lift, the share of fume that reaches the collector, and where spatter droplets of 10 to 150 µm land.

**What it shows.**

- **The cube and the box give the same gas sheet.** Over the Ø40 bed the sheet runs at 2.63 m/s in the box and
  2.56 m/s in the cube on the finest meshes, and the two differ by less than 0.01 m/s on the medium ones. That
  0.07 m/s is less than either changes with the mesh. The enclosure is not a reason to pick one over the other.
- **The three-bar bed runs faster,** 2.85 to 2.91 m/s over the blanks at its 86 L/min.
- **The shear at the powder is inside the range where loose 63 µm powder can start to lift, on every bed.** That
  range runs from 0.053 to 0.118 Pa. The peak is 0.064 Pa on the Ø40 bed in the box and 0.067 Pa in the cube, a little over the bottom. On the
  three-bar bed it is 0.106 Pa on the repo's fine mesh, 90 % of the top, and 0.122 Pa on today's coarse case, just
  over the top on 0.4 % of the blanks' area. The three-bar bed's flow has the least margin against lifting powder.
- **The gas cuts the spatter that falls back on the part by a factor of ten or more.** On the Ø40 bed 3.3 % of
  AlSi10Mg droplets land back on the build area, against 52 % in still argon, and 3.0 % of 316L against 37 %. On the
  three-bar bed about 6 % land back, against 59 % and 42 %.
- **Large droplets are the ones that escape the sheet.** Droplets of 60 µm and less are almost all carried off. Of
  the 100 and 150 µm droplets about a third fly up out of the sheet to the walls and roof, and 9 % (AlSi10Mg) to
  19 % (316L) reach the cover slide.
- **Fume reaches the collector on the first pass:** 94 to 100 % in the box, 96 to 98 % in the cube and 86 % on the
  three-bar bed's coarse case.

![Where AlSi10Mg spatter lands on the Ø40 bed](plots/gas-spatter-alsi10mg-d40.png)

**How the numbers are made.** Steady `simpleFoam` with the k-ω SST model, argon at 27 L/min on the Ø40 bed and
86 L/min on the three-bar bed. Spatter droplets are tracked through the finished flow field with drag and gravity:
launch speeds of 1, 3 and 10 m/s at 30, 60 and 90° from random points of the build area, seed 20261211.

**Limits.**

- **The Ø40 box is not mesh-converged.** The sheet speed rises by about 5 % and the peak shear falls by 7 to 9 % at
  each of the two refinements, with no sign of leveling off, so 2.63 m/s and 0.064 Pa carry at least that much
  uncertainty. The spatter shares are settled (under 0.3 points between the two finest meshes).
- The cube is closer to settled but not converged either: at the last refinement its sheet speed rises 3.1 % and
  its peak shear falls 4.0 %, after rising 6.1 % at the one before. The likely reason in both enclosures is the
  sheet itself: it is 4 mm tall and has only 5, 8 and 10 cells across its height on the three meshes.
- The three-bar bed on today's CAD was run on one coarse mesh only. Its headline numbers in the table are still the
  repo's fine mesh of the same nozzle fix, whose own three-mesh study settles within 2 % for speed and 5 % for shear.
  Today's coarse case has a 17 % higher peak shear than the repo's coarse case; whether that is the new CAD or the
  mesh is not known.
- The lift range is one published correlation for 63 µm powder. Finer powder, 316L and a real spread layer's
  cohesion are not covered.
- Spatter has no bounce, break-up or cooling in flight, and the launch speeds and angles have equal weights instead
  of a measured distribution.
- `FT-0` uses the Ø40 box's flow. `PR266`'s flow was not modeled here.
