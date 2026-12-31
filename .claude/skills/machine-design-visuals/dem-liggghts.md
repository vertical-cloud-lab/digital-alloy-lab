# Granular flow with LIGGGHTS DEM

**Contents:** [When it is worth it](#when-it-is-worth-it) · [Model](#model) · [Sweep and run](#sweep-and-run) · [Forces](#forces-against-measured-data) · [Pictures](#pictures) · [Before trusting it](#before-trusting-it) · [Worked example](#in-the-worked-example)

An optional recipe for powder or grains moving through a machine (a blade spreading a layer, a hopper or doser
emptying, a feeder or a mixer) with the discrete element method (DEM) in LIGGGHTS.

## When it is worth it

DEM shows how particles arrange: coverage, holes, packing, segregation, and what a gap, a speed or cohesion changes.
That is worth its cost when no hand calculation can answer the question. It is not worth it for:

- what a hand calculation settles: Bond numbers, whether particles pass a gap, the jam load on a blade, how much a gap
  closes when parts heat up. Write these in a theory script first; in the worked example one found what the DEM didn't;
- loads to size a structure: DEM forces from softened contacts in a thin slice may be low (see "Forces");
- absolute packing density: softened contacts underestimate it, so treat it as a lower bound.

## Model

- **Domain:** a periodic slice across the tool, not the CAD: about 7 × D90 wide (0.4 mm for a 15-63 µm powder;
  published spreading DEM uses 0.3-0.5 mm) and a few millimeters along the motion. Holes wider than the slice can't
  form; say so. Write the tool as an STL from the script, with its real nose radius, and move it with
  `fix move/mesh ... linear`. A rough substrate is a wall plus fixed spheres standing proud of it.
- **Particles:** a log-normal size distribution by volume, cut where the powder is sieved. Dropping the finest tail
  saves time; report how much mass and how many particles it removes. Give each size bin its own atom type so cohesion
  can be set per pair. Insert with `insert/pack` at about 30 % solids and let it settle (2.5 ms at 10 g, then 1.5 ms
  at 1 g). Use a measured size distribution where you can.
- **Contact:** `pair_style gran model hertz tangential history cohesion sjkr rolling_friction epsd2` (Hertz-Mindlin,
  SJKR cohesion, EPSD2 rolling resistance), with restitution, sliding and rolling friction from a calibration paper for
  your material. LIGGGHTS warns that this combination isn't on its pre-compiled list and takes a slower generic path.
- **Softened stiffness:** E = 0.5 MPa, about 1.5 × 10^5 times softer than an aluminum alloy, with a time step of
  0.2 × the Rayleigh time of the smallest particle; the real modulus would need steps of about 2 ns.
  `fix check/timestep/gran` reports the step against the Rayleigh time. Store the step ratio, the 99th-percentile
  overlap and the share of contacts over 5 % overlap with each result.
- **Cohesion that keeps the real pull-off force:** for each type pair, set SJKR's k so its pull-off force equals JKR's
  1.5πΓR*: k = (9ΓE*²/(4π²R*))^(1/3), with E* the softened modulus of the run. Bracket the unknown work of adhesion Γ
  with two levels instead of guessing one: 0.2 and 1.0 mJ/m² spanned theory and published calibrations for an
  aluminum alloy powder, and neither is calibrated to a real powder.

## Sweep and run

- One case per process on one core (`processors 1 1 1`, `OMP_NUM_THREADS=1`). A driver script writes the input, the
  tool STL and the substrate, runs `liggghts -in in.spread -log log.liggghts`, and reduces the dumps to a JSON. Cap
  each case's memory (3 GB was enough); `environment.md` has the general form for running many.
- Sweep what you control against what you don't know: gap × speed × two cohesion levels, plus one run at 10 × the
  stiffness. 3,800-9,400 moving particles took 1-11 min a case; a 3 × 2 × 2 sweep is about an hour of single-core time.
- Measure only over the steady part of the stroke. With one seed and a 0.4 mm slice, packing differences under about
  0.02 are noise; run a second seed before trusting a small difference.
- **Install: not recorded.** The runs used LIGGGHTS 3.8 as a `liggghts` binary, and the record doesn't say how it was
  installed. Ubuntu's universe archive has `liggghts` 3.8.0+repack1, the same version and binary name, so
  `sudo apt-get install -y liggghts` is the likely route; **untested**. Python needs numpy, scipy, matplotlib, Pillow.

## Forces against measured data

The DEM's forces on a tool come from softened contacts in a thin slice, and they may be low. The one published
measurement of a spreading force found 0.006-0.041 N per cm of blade (Ti-6Al-4V, D50 36 µm, 30-100 µm layers,
100-500 mm/s; Brika and Brailovski 2023, doi:10.3390/jmmp7040135), well above what the worked example's DEM gave. Use
DEM forces to compare (could a guessed load be a spreading load at all?), not as a design load. If a load decides a
part, take it from a measurement, or size for the jam case by hand: a coarse particle wedged between tool and part.

## Pictures

No OVITO or ParaView. Write text dumps (`dump custom ... id type x y z radius vx vy vz`, about 40 frames over the
stroke plus a final one), read them with numpy, and draw with matplotlib (`Agg`):

- side view: a thin slice at mid-width, each particle a circle of its true radius (`EllipseCollection`), the tool
  filled gray, the gap as a dashed line; a GIF of 40 such frames quantized to 64 colors with Pillow, 120 ms a frame;
- top view: a height map, with the bare substrate in gray;
- summary: packing, coverage and holes against the gap, with the stiffness check as a hollow marker.

If you write GIFs with imageio instead, current versions read `duration` in milliseconds: `duration=0.12` stored a
0 ms delay in one GIF.

## Before trusting it

A stiffer run (packing and coverage rose with stiffness, so softened values are lower bounds), a second seed, and
weighings on hardware: the deposit per pass at several gaps and speeds, cold and at working temperature.

## In the worked example

A recoater on a desktop LPBF machine, AlSi10Mg-type powder (D50 36 µm, size distribution assumed). A 60 µm gap covered
about half the plate, with holes; 100 µm covered 70-77 %. Cohesion mattered more than speed: Γ 0.2 to 1.0 halved the
packing. The layer came out finer than the feed. Blade loads of 3 mN or less sat 15-100 times under the published
measurement and far under the FEA's 10 N blade load, which became a jam load. The theory script found the plate rises
112 µm at 200 °C, so a gap zeroed cold would strike: zero it hot. Nothing has been checked on hardware.

Source scripts: [dem_spread.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/dem_spread.py), [dem_figures.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/dem_figures.py), [powder_theory.py](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/powder_theory.py), [an input as run](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713/desktop-lpbf/analysis/powder/inputs/in.g100_v50_low)
