# Gas flow with OpenFOAM

**Contents:** [What to do](#what-to-do-and-why) · [Building the case](#building-the-case) · [Running it](#running-it) · [Mesh and convergence](#mesh-comparison-and-convergence) · [Velocities](#reporting-velocities) · [Post-processing](#post-processing-without-paraview) · [Worked example](#in-the-worked-example)

An optional recipe for checking a gas flow before making the parts that shape it: a shielding or cross-flow jet over a
work zone, the purge of a chamber or glovebox, flow through a furnace tube or a manifold, the pressure a blower must
supply. Run it when the flow decides hardware and a hand estimate (flow over nozzle area) can't say what reaches the
zone, for instance because the gas recirculates.

## What to do and why

- **Build the case from the parameter source.** A case writer with positions typed in repeats the old layout after a
  redesign, and nothing warns you.
- **Run a coarse and a fine mesh**, and compare integral numbers (pressure drop, flow split) and local ones (velocity at
  a height). Give anything that moves between them as a range.
- **Run a control whenever the scripts change:** rebuild the old design with the new scripts and check that it gives
  the old numbers, so a change in results comes from the design and not from the code.
- **Give every velocity with its height and averaging area**, and compare a target only with numbers taken the same way.
- **Treat steady RANS as an estimate of the mean flow**, and plan a measurement for first use (a hot-wire or vane
  anemometer at a few heights over the work zone).

## Building the case

Two routes worked. Both were written for one machine and are **untested** on another.

- **Boxes from parameters, no STL.** Read the parameter file as text (the CAD kernel isn't needed), and represent every
  gas space and every part standing in the gas as an axis-aligned box; a round hole becomes a square of equal area.
  Make a rectilinear hex grid whose lines fall on every box edge, one `blockMesh` block per grid box, and leave the
  solid boxes out. Grade toward the surface that matters (1 mm cells near the floor with the first cell center 0.5 mm
  up, 2 mm in a slot, 3 mm elsewhere; the coarse mesh multiplies every spacing by 1.5). `checkMesh` then reports zero
  non-orthogonality and skewness.
- **STL and snappyHexMesh**, for shapes that boxes can't hold: fuse the CAD's gas-bounding solids into one ASCII STL
  with named regions, then run `blockMesh`, `surfaceFeatureExtract`, `snappyHexMesh` (3 prism layers on the floor),
  `topoSet`, `createPatch` and `checkMesh`. About 240,000 cells meshed in 70 s.

Settings that worked, as a starting point:

- Gas incompressible and isothermal unless heat drives the flow (argon at 25 °C: ρ 1.65 kg/m³, μ 22.6 µPa·s).
- `flowRateInletVelocity` at the inlet port, a fixed pressure at the outlet, `noSlip` walls; inlet turbulence 5 % with
  a mixing length of 0.07 × the port diameter; Spalding wall functions.
- Steady `simpleFoam`, k-ω SST, `linearUpwind` for U: 1,500 iterations on the coarse mesh, then 600 on the fine one,
  started from the coarse field with `mapFields`.
- Screens and perforated plates as Darcy-Forchheimer porous zones. A vent that draws air back in becomes outflow-only.
- For a purge, `scalarTransportFoam` with a passive O2 fraction: v2406 solves a field named `T`, so call it that, and a
  deferred `limitedLinear01` correction cut its iterations from 100-1000 to about 20 a step. `rhoReactingBuoyantFoam`
  ran a buoyant purge and `buoyantSimpleFoam` a heated floor.
- Track particles in Python on the frozen steady field rather than in OpenFOAM: drag on spatter of a few sizes with an
  assumed launch speed, and fine condensate as tracers with a random walk on ν + ν_t/0.7. Compare the floor shear with
  the powder's pick-up threshold (the example used Shao and Lu 2000).

## Running it

OpenFOAM v2406 from the Docker image `opencfd/openfoam-run:2406`, with no source build. One
`docker run --rm --memory=4g --cpus=2` per case runs:

```bash
blockMesh && checkMesh
decomposePar                         # scotch, 2 subdomains
mpirun -np 2 simpleFoam -parallel
reconstructPar -latestTime
```

At 170,000-440,000 cells a case took 10-22 min on 2 CPUs and 3-4 GB, plus 2-3 min of post-processing. Docker's
`--memory` caps the solver; run one case at a time (`environment.md` covers capping the rest).

## Mesh comparison and convergence

- Integral numbers (pressure drop, flow split) settle sooner than local ones such as the edge of a jet. Quote a local
  value from a Richardson estimate on the pair. A conclusion that holds on both meshes can stand; a fraction that
  differs between them (say, of particles reaching a recess) is reported as a range.
- Steady RANS doesn't fully converge when a vortex wanders: U residuals stalled near 3e-3 and probes near the floor
  drifted 3-5 % over the last 500 iterations. Report the drift as part of the range.
- Steady k-ω SST is adequate for mean velocities and recirculation. It doesn't resolve unsteady vortices or the
  coupling between particles and flow, a transitional jet is outside what it was built for, and no validation against
  time-resolved measurements in a comparable chamber was found.
- Store every metric in a JSON so a re-run can be diffed number by number. A number quoted in the write-up but never
  stored can't be re-checked.

## Reporting velocities

Published velocity targets are taken in different places. In laser powder bed fusion, a porosity study's 2.5 m/s is
the nominal velocity in the inlet pipe (Reijonen et al. 2020, doi:10.1016/j.addma.2019.101030), while NIST measured
about 3.5 m/s at a nozzle 25 mm up and at most about 2 m/s at 10 mm above mid-plate on a commercial machine (Weaver et
al. 2021, doi:10.6028/NIST.AMS.100-43). Quote each velocity with its height and the area it averages ("1.5 m/s mean at
3 mm over the plate"), and compare a target only with a number taken the same way. Check the upper bound too: about
4 m/s starts lifting undisturbed 316L powder (Liu et al. 2026, doi:10.1016/j.amf.2026.200404), and a floor shear above
the powder's pick-up threshold does the same.

## Post-processing without ParaView

pyvista's `OpenFOAMReader` reads the case through an empty `case.foam` file. On a box grid, put the cell values back on
the rectilinear grid and sample with scipy's `RegularGridInterpolator`; on a snappyHexMesh mesh, `sample` onto a
pyvista `RectilinearGrid`. Then matplotlib (`Agg`): speed maps with `streamplot` at fixed heights, a mid-plane section,
floor shear with the pick-up thresholds as `tricontour` lines, particle fates, and coarse and fine profiles on one axis.

## In the worked example

At the design flow (115 L/min of argon) the cross-flow over a desktop LPBF machine's build plate averaged 1.5 m/s at
3 mm, and none of the plate reached the 2.5 m/s target; above about 20 mm one slow vortex filled the chamber. More flow
alone would have lifted the powder (bed shear grows about as Q^1.8, an estimate), so the fix was screened slots, a
larger outlet and 200 + 40 L/min, giving 2.6-3.3 m/s at 3 mm. The two meshes agreed within 1.3 % on pressure drop and
24 % at the jet's edge, and the conclusion held on both. The case writer kept the outlet at its old end after a
redesign, until it was changed to read the outlet from the model. Nothing has been measured.

Source scripts: [make_case.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/cfd/make_case.py) (box grid from parameters), [run_case.sh](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/cfd/run_case.sh), [post.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/61c286c5f133170b100a91d36a87404ca5798e33/desktop-lpbf/analysis/cfd/post.py), [geom.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/cfd/geom.py) and [run_case.sh](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/555a01d39707b8a14c54dfca2646d21931631c85/desktop-lpbf/fast-track/analysis/cfd/run_case.sh) (STL and snappyHexMesh)
