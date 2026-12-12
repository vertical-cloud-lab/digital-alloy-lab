## 3. Gas flow: the argon sheet, shear at the powder, and spatter

Scripts: `gas_cases.py`, `gas_run_case.sh`, `gas_post.py`, `gas_spatter.py`, `gas_plots.py`. Data and the full
write-up: [`gas/README.md`](gas/README.md). Status: `simulated` for the Ø40 bed in the box and in the cube, the
three-bar bed on today's CAD and all spatter; `from repo` for the three-bar bed's headline flow numbers and their
mesh study.

**What was computed.** The argon cross-flow over the bed in OpenFOAM, on today's CAD: the Ø40 bed in the purge box
and in the vacuum cube (four meshes each), the three-bar bed (three meshes), and the cube once more at 120 % flow.
From each flow field: the speed of the gas sheet 3 mm over the build area, the shear at the powder against the
range where loose powder starts to lift, the share of fume that reaches the collector, and where spatter droplets of
10 to 150 µm land.

**What it shows.**

- **The cube's gas sheet is about 3 % slower than the box's.** Over the Ø40 bed the sheet runs at 2.63 m/s in the
  box and 2.56 m/s in the cube on their fine meshes, and at 2.65 and 2.58 m/s on the finest ones, so the gap holds
  as the meshes are refined. Both averages are over the 2.5 m/s target, but the sheet is at the target or faster
  over 84 % of the build area in the box and over 65 % in the cube. Going by the 120 % case below, about 1 L/min
  more argon would close the gap (an estimate; that case was not run), so the gas flow is not a reason to pick one
  enclosure over the other.
- **The three-bar bed runs faster,** 2.85 to 3.02 m/s over the blanks at its 86 L/min.
- **The shear at the powder is inside the range where loose 63 µm powder can start to lift on the Ø40 bed, and
  reaches the top of it on the three-bar bed.** That range runs from 0.053 to 0.118 Pa. On the Ø40 bed the peak is
  0.064 to 0.067 Pa in the box and 0.067 to 0.076 Pa in the cube (the fine and the finest mesh of each), 55 to 64 %
  of the top. On the three-bar bed the peak is 0.106 Pa on the repo's fine mesh of the same nozzle fix, and 0.122,
  0.109 and 0.142 Pa on the coarse, medium and fine meshes of today's CAD. It has not settled with the mesh, and
  two of those three values are over the top. On the fine mesh 2.3 % of the blanks' area is over the top; the
  average over the blanks is 0.060 to 0.068 Pa, a little over the bottom. The three-bar bed's flow is the one that
  may lift powder.
- **The gas cuts the spatter that falls back on the part by a factor of 6 to 20.** On the Ø40 bed about 3 % of the
  droplets of either alloy land back on the build area (2.6 to 3.3 % across the box, the cube and their two finest
  meshes), against 52 % of AlSi10Mg and 37 % of 316L in still argon. On the three-bar bed 5.7 to 5.9 % of
  AlSi10Mg and 6.2 to 6.5 % of 316L land back (fine and medium mesh), against 59 % and 42 %.
- **Large droplets are the ones that escape the sheet.** Droplets of 60 µm and less are almost all carried off. Of
  the 100 and 150 µm droplets about a third fly up out of the sheet to the walls and roof, and 9 % (AlSi10Mg) to
  19 % (316L) reach the cover slide.
- **Fume reaches the collector on the first pass:** 99 to 100 % in the box, 98 to 99 % in the cube and 90 to 96 %
  on the three-bar bed.
- **More flow buys little spatter and costs margin.** At 120 % flow in the cube (32.4 L/min, medium mesh) the sheet
  speeds up by 19 %, to 2.96 m/s, and all of the build area is over the target. The peak shear rises by 31 %, to
  0.092 Pa, 78 % of the lift range's top. Spatter back on the build area falls only from 2.8 to 2.2 % (AlSi10Mg).

![Where AlSi10Mg spatter lands on the Ø40 bed](plots/gas-spatter-alsi10mg-d40.png)

**How the numbers are made.** Steady `simpleFoam` with the k-ω SST model, argon at 27 L/min on the Ø40 bed and
86 L/min on the three-bar bed. Spatter droplets are tracked through the finished flow field with drag and gravity:
launch speeds of 1, 3 and 10 m/s at 30, 60 and 90° from random points of the build area, seed 20261211.

**Limits.**

- **The sheet speed over the Ø40 bed is settled, in the box and in the cube, and each needed a fourth mesh to show
  it.** Over the three refinements it rose 4.8 %, 5.3 % and 0.7 % in the box, to 2.65 m/s on 899,285 cells, and
  6.3 %, 3.1 % and 0.5 % in the cube, to 2.58 m/s on 852,078 cells. The table quotes the fine meshes (2.63 and
  2.56 m/s). With the expected order of 2 the estimated error is 1.4 % in the box (2.61 to 2.69 m/s) and 1.0 % in
  the cube (2.55 to 2.61 m/s). The likely reason both cases converge slowly is the sheet itself: it is 4 mm tall and
  has only 5, 8 and 10 cells across its height on the coarse, medium and fine meshes.
- **The peak shear on the Ø40 bed is not settled to better than about 10 %.** It goes back and forth with the mesh:
  0.070, 0.064 and 0.067 Pa on the box's three finest meshes, and 0.070, 0.067 and 0.076 Pa on the cube's. The last
  step is +3.7 % in the box and +11 % in the cube, which is why the peak is given as a range above. Between the two
  finest meshes the mean shear on the build area moves by 4 to 7 % and the speed 1 mm over the bed by 5 to 7 %: the
  layer nearest the powder is the least resolved part of these flows. The share of spatter that lands back on the
  build area moves by 0.2 points or less in the box and by 0.5 to 0.7 points in the cube.
- **The three-bar bed's peak shear is not settled.** Today's CAD was run on three meshes (227,542, 804,594 and
  1,548,028 cells). The peak shear over the blanks goes 0.122, 0.109 and 0.142 Pa: down 12 %, then up 23 %. At the
  last step the mean shear rises 12 % and the sheet speed 2.7 % (2.91, 2.93 and 3.02 m/s), more than at the step
  before, so no error estimate can be made from these three. The fine case is also the least settled run: it was
  cut to 650 iterations to fit the session, its fields are averaged over iterations 500 to 650 where the other two
  use 500 to 800 (on the medium case that shorter window moves the probes' means by under 0.4 %), its speed probes
  still drift by 1 to 3 % over the last 130 iterations, and its mesh has 241 wrongly oriented face pyramids where
  the medium mesh has none. The table's headline
  flow numbers stay the repo's fine mesh of the same nozzle fix on the earlier CAD (0.106 Pa), whose own three-mesh
  study settles within 2 % for speed and 5 % for shear. Read the three-bar bed's peak shear as 0.106 to 0.142 Pa:
  at the top of the lift range, and possibly over it.
- The lift range is one published correlation for 63 µm powder. Finer powder, 316L and a real spread layer's
  cohesion are not covered.
- Spatter has no bounce, break-up or cooling in flight, and the launch speeds and angles have equal weights instead
  of a measured distribution.
- `FT-0` uses the Ø40 box's flow. `PR266`'s flow was not modeled here.
