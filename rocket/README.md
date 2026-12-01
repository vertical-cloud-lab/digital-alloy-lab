# A sounding rocket, modeled to find its metal-AM parts (#308)

A complete, parametric CAD model of a small liquid-propellant sounding rocket, built to answer one question:
**which of its parts are worth 3D printing in metal, in which alloy, on which machine.** Every part was scored,
the assembly was checked for interference (static, along every install path, and cold with LOX loaded), and the
parts that matter were simulated: engine thermochemistry (Cantera), regenerative cooling of the printed chamber,
FEA of the printed thrust structure (gmsh + CalculiX), and the flight (RocketPy, 6-DOF).

![Half section, coloured by metal-AM verdict](img/rocket_am_cutaway.png)

![Assembly sequence: the same install paths the interference sweep checks](img/assembly.gif)

## Answer: what to print

**Five parts are strong metal-AM candidates, eleven deserve a trade study, and the rest should stay
conventional.** The five strong candidates are 10.1 kg of the 63.1 kg dry mass (16 %); the trade-study parts
another 15.7 kg.

| Part | Process, alloy | Why print it | Fits |
|---|---|---|---|
| **Regen chamber + nozzle**, with integral inlet manifold and fuel elbow | LPBF GRCop-42 (alt. CuCrZr; IN718 works too) | 48 internal coolant channels that narrow through the throat, plus the manifold and elbow, in one part. With the chosen channels GRCop-42 runs the hot wall at 511 K and IN718 at 770 K, both under their ~1000 K limits; the copper wall sees ~10x less thermal strain. The lab's AlSi10Mg reaches 540 K, past its ~500 K limit | M 290 class and up; **not** BYU's M2 or the Aconity plates (302 mm tall) |
| **Injector**: LOX dome, fuel ring manifold, faceplate, bolting flange | LPBF Inconel 718 (alt. 316L) | one body instead of a brazed stack; print orifices undersize, then drill/EDM and water-flow them | AconityMIDI, M2, M 290 |
| **Pressurant manifold**: regulator body, check valves, fill, relief, transducer ports | LPBF 316L (alt. Ti-6Al-4V) | replaces a fitting tree of ~15 joints, so fewer leak paths; plan the oxygen-service cleaning of internal passages | all, including the AconityMINI |
| **Thrust structure**: six-strut truss + coupler ring | LPBF **AlSi10Mg** (alt. Scalmalloy, Ti-6Al-4V) | truss nodes and coupler in one part. FEA at 5.1 kN: 27 MPa peak, so the lab's own alloy is enough (MS +5.8 on yield) and 0.5 kg lighter than Ti-6Al-4V | M2, M 290 |
| **Torch igniter** | LPBF Inconel 718 | small part with internal mixing passages; cheap to print several | all |
| Main LOX and fuel valve bodies | LPBF 316L | integral actuator mount and line bosses; ball and seats stay conventional | all |
| Fin root brackets | LPBF AlSi10Mg | 4 printed root fittings could replace 8 brackets | M2, M 290 |
| Tank bulkheads (4) | LPBF AlSi10Mg / Scalmalloy | rib-stiffened web, integral bosses and the LOX anti-vortex baffle; ~30–40 % lighter. The LOX ones need cryogenic and LOX-impact testing of the printed alloy first (#254). O-ring lands get machined | M2, M 290 |
| Valve bracket, COPV cradles, avionics bulkheads, nose tip | LPBF AlSi10Mg / Ti-6Al-4V | modest mass savings; polymer AM often wins for the avionics parts | various |

Everything else stays conventional: tank walls and airframe tubes (an 8 in tube is cheaper and lighter
bought than printed), feed and pressurant lines, the bellows, the COPV, fins, the raceway, composites,
fasteners and soft goods. Full table with scores, criteria and bounding boxes:
[`out/am_candidates.md`](out/am_candidates.md); chart: [`img/am_scores.png`](img/am_scores.png).

**How the scoring works** (`am/assess.py`): each part gets 0–3 on geometry machining can't make (G),
consolidation (C), performance pay-off (B) and alloy readiness (M), minus a post-processing and qualification
penalty (X). Score = 100/3 × (0.30 G + 0.25 C + 0.30 B + 0.15 M) − 5 X; ≥ 60 is a strong candidate, ≥ 30 a
trade study. Each part's minimum oriented bounding box is checked against the AconityMINI (Ø140 plate) and
AconityMIDI (Ø170) at the University of Utah, BYU's Concept Laser M2 (250 × 250 × 280), an EOS M 290-class
(250 × 250 × 325) and M 400-class machine, and a large DED cell. The Aconity heights (200 mm) and the M2
envelope are nominal; check them against the actual machines.

**Where the lab's own work comes in.**
- AlSi10Mg is the right alloy for the thrust structure, the cradles and brackets, and possibly the bulkheads.
- The LOX bulkheads hinge on cryogenic properties and LOX compatibility of printed Al, which is #254.
- The chamber wants a copper alloy. The closest in-house thread is the copper atomization and DED work
  (#219, #213, #205); a bimetallic chamber (copper liner, DED superalloy jacket) is the usual route to bigger
  engines.

![Aft section turntable: engine module and feed system](img/turntable_aft.gif)

## The vehicle

| | |
|---|---|
| Propellants | LOX / 75 % ethanol–water (by mass), pressure-fed from a helium COPV |
| Engine | 4.5 kN sea level (5.1 kN vacuum), Pc 2.5 MPa, O/F 1.25, Isp 229 s SL / 261 s vac delivered, 16 s burn |
| Total impulse | 72 kN·s (sea level) |
| Airframe | 8 in (203.2 mm) OD, 4.68 m long; integral 6061-T6 tanks at 3.8 MPa MEOP |
| Mass | 63.1 kg dry, 96.2 kg at liftoff (33.0 kg propellant) |
| Flight (RocketPy) | 15.2 km apogee AGL (13.5–17.4 km for drag ±20 %), Mach 1.97, max-q 124 kPa, 4.3 g powered, 27 m/s off a 12 m rail, stability margin 3.0–3.6 cal |
| Model | 52 parts (CadQuery/OpenCascade), each with material, AM verdict and install direction |

![Exploded by assembly step](img/rocket_exploded.png)

**Scope.** This is a deliberately small, generic, student-class vehicle sized from public textbook relations
(Sutton & Biblarz; Huzel & Huang, NASA SP-125). The injector element pattern is drawn, not sized. Its total
impulse (72 kN·s, about 0.07 MN·s) is an order of magnitude below the 0.841 MN·s and 1.1 MN·s thresholds
the export controls use for liquid rocket engines (EAR 9A105 / USML IV(d), as I read them). It is unguided,
and its ballistic range is far below 300 km. The export-control review in #305 is the reference for the lab.
This is not legal advice: check with BYU's export-control office before taking any of it toward hardware.

## Interference

`cad/interference.py` runs three checks on the cached model:

1. **Static.** Every pair whose bounding boxes come within 10 mm (206 pairs) is intersected exactly with
   OpenCascade. Overlap over 0.5 mm³ counts as interference. The gap between non-overlapping parts is measured
   on the tessellated surfaces: under 0.15 mm counts as contact, under 2 mm as tight.
2. **Install paths.** Each part moves from its exploded start to its installed position along its install
   direction (the same moves as the animation), in steps of at most 10 mm. At each step it is intersected with
   everything already installed: meshes first (manifold3d), then exact OpenCascade for any hit, so sliding
   fits don't count.
3. **Cold state.** Thermal contraction of the LOX-wetted parts from 293 K to 90 K, and what absorbs it.

**The first pass found 8 interferences and 5 blocked install paths. All were real modeling or sequencing
errors** ([`out/interference_first_pass.md`](out/interference_first_pass.md)):
- the four coupler-bolt rings (intertank, engine bay, pressurant bay) had no tapped holes in the bulkhead
  shoulders they thread into (~2450 mm³ each);
- the thrust-structure strut ends poked through the coupler ring into the fin can (570 mm³);
- two avionics bolts hit the sled's threaded rods (124 mm³);
- two 0.01 mm overlaps (vent valve on its bulkhead, bellows on the MOV);
- the LOX vent valve couldn't be installed once the COPV was in;
- three bolt rings, fitted with the tube before them, blocked the next tube or the thrust structure from
  sliding on.

**After the fixes: 0 interferences, 73 contacts, and every one of the 35 install paths is clear**
([`out/interference.md`](out/interference.md)). The five tight gaps are all intended fits: the downcomer in
its bulkhead bore (0.20 mm), the M6 through-bolts in their holes (0.30 mm), the two ¼ in pressurant lines in
their ports (0.82 mm), and the raceway between the LOX-tank bolt heads (0.98 mm).

**Cold state, LOX loaded:**
- the 975 mm 316L downcomer shortens 2.6 mm. Held at both ends it would see ~520 MPa, far past yield, so it
  hangs from the LOX bulkhead and a bellows above the MOV takes the movement;
- the 647 mm LOX tank shortens 2.5 mm. The ambient raceway along it needs slotted holes, and the pressurant
  line keeps its two bends as expansion loops;
- the LOX bulkhead shoulders shrink 0.37 mm in radius inside the ambient intertank and pressurant-bay tubes.
  The radial bolts carry that joint; the O-rings sit between bulkhead and tank wall, which chill together.

## Simulations

### Engine: Cantera equilibrium

`engine/design.py` follows NASA CEA's approach with every C/H/O species in Cantera's NASA 9-coefficient set:
reactants at their formation enthalpies (liquid ethanol and water at 298 K, liquid oxygen at 90 K), chamber
equilibrium at constant (h, p), and an isentropic nozzle expansion with shifting equilibrium (frozen for
comparison).

- **Design point.** O/F 1.25, slightly fuel-rich of the 1.40 Isp peak for a cooler wall. Tc 3048 K,
  γ 1.19, M 22.9 g/mol, c* 1655 m/s ideal.
- **Isp.** 246 s at sea level, ideal (frozen: 239 s). With η_c* 0.95 and η_Cf 0.98: 229 s at sea level,
  261 s in vacuum.
- **Geometry.** Throat Ø40.1 mm, chamber Ø94.0 mm (contraction 5.5), exit Ø89.9 mm (ε 5.0, 85 kPa exit
  pressure), L* 1.1 m, 80 % Rao bell; 303 mm from injector face to exit.

![O/F sweep](img/engine_of_sweep.png)
![Chamber contour and wall layers](img/engine_contour.png)

### Regenerative cooling of the printed chamber

`analysis/regen.py` marches the coolant (the fuel, counter-flow from the exit manifold to the injector) along
the chamber:
- hot gas: Bartz with the σ correction, gas properties from Cantera;
- coolant: Gnielinski with Haaland friction at 20 µm as-built LPBF roughness, with rib fin efficiency;
- wall: 1-D conduction through a 1 mm hot wall.

It then searches channel heights, rib fraction and a fuel-rich outer injector row (barrier cooling). The
target is the lowest coolant pressure drop that keeps the hot wall under the alloy's limit and the
coolant-side wall under the coolant's ~490 K bubble point.

- **The first layout would have failed.** With 2.4/1.4/2.0 mm channels and 42 % ribs the coolant-side wall
  reaches ~1180 K (film boiling, burn-through) on a coolant drop of only 0.07 MPa.
- **Channels alone are not enough.** Even with the chosen 1.4/0.9/1.2 mm (barrel/throat/exit) channels and
  65 % ribs, the coolant-side wall reaches 860 K without barrier cooling.
- **Chosen design.** Those channels plus a fuel-rich outer row (near-wall O/F 0.5, about 1170 K gas at the
  wall). Coolant drop 0.84 MPa, peak flux 8.3 MW/m² (GRCop-42), coolant out at 367 K.

| Wall alloy (1 mm, same channels) | Hot wall | Coolant-side wall | Verdict |
|---|---|---|---|
| GRCop-42 (LPBF + HIP) | 511 K | 486 K | OK, 490 K of margin |
| CuCrZr (LPBF, aged) | 512 K | 486 K | OK |
| Inconel 718 (LPBF + HIP) | 770 K | 479 K | OK, 230 K of margin; ~290 K across the wall vs ~25 K for copper |
| AlSi10Mg (LPBF) | 540 K | 485 K | **fails** its ~500 K limit |

Printing roughness costs pressure drop but helps the wall: smooth (machined, 1 µm) channels would drop
0.53 MPa instead of 0.84 MPa, and the hot wall would run 555 K instead of 511 K. Bartz over-predicts throat
flux in small engines, so read these numbers as a comparison between alloys and layouts, not an absolute
prediction.

![Wall temperature by alloy](img/regen_wall_temps.png)
![Heat flux and coolant velocity](img/regen_flux_velocity.png)

### Thrust structure FEA (gmsh + CalculiX)

`analysis/fea_thrust_structure.py` meshes the cached CAD part with 87,603 quadratic tetrahedra (C3D10). The
load is the full vacuum thrust (5.14 kN) as a pressure on the injector seat; the outer coupler surface is
fixed. Margins use FS 1.25 on yield and 1.5 on ultimate.

| Alloy | Peak von Mises | MS yield | MS ultimate | Mass |
|---|---|---|---|---|
| **AlSi10Mg (LPBF)** | 27 MPa | +5.8 | +7.6 | 0.74 kg |
| Scalmalloy (LPBF) | 27 MPa | +12.9 | +11.8 | 0.74 kg |
| Ti-6Al-4V (LPBF + HIP) | 27 MPa | +25.3 | +22.7 | 1.22 kg |

The struts are far from Euler buckling (slenderness ~23). Topology optimisation could take most of the
remaining mass out.

![Thrust structure stress](img/fea_thrust_structure.png)

### Flight (RocketPy 6-DOF)

`analysis/flight.py` uses the CAD's mass, CG and inertia, and a LiquidMotor whose two tanks drain at the
engine's mixture ratio, so the CG moves during the burn. RocketPy computes the Barrowman centre of pressure;
the drag curve is assumed (typical of OpenRocket estimates for this shape), so apogee is also given for
drag ×0.8 and ×1.2. The site is Spaceport America (1401 m), ISA, no wind.

- **Apogee.** 15.2 km AGL at 59 s (13.5–17.4 km for drag ±20 %).
- **Burnout.** 4.9 km and 619 m/s; max Mach 1.97; max-q 124 kPa.
- **Loads.** 4.3 g powered. The 12 g peak is the parachute opening.
- **Launch.** 27 m/s off a 12 m rail; a 6 m rail gives only ~16 m/s at this thrust-to-weight of 4.8.
- **Stability.** 3.2 cal at liftoff, 3.6 at burnout, minimum 3.0 (transonic). That is over-stable, so the fins could
  shrink.
- **Recovery.** 8.5 m/s under the main.

![Flight profile](img/flight_profile.png)
![Flight animation](img/flight.gif)

### Hand calculations

`analysis/handcalcs.py` ([`out/handcalcs.md`](out/handcalcs.md)) changed two things in the model:
- **Tank joints.** The first CAD's 16 × M6 radial bolts per tank joint, 9 mm from the tube end, bear at
  379 MPa on the 0.125 in wall at MEOP: SF 1.02 on bearing yield, too weak. They are now **20 × M8 at 16 mm**
  (SF 1.7 bearing, 2.7 bolt shear, 2.9 tear-out). The raceway was narrowed to fit between the new bolt heads,
  and the interference check confirms a 0.98 mm gap.
- **Pressurant.** 0.25 kg of helium is needed. A 6.8 L bottle at 31 MPa gives only 0.77–0.99× of that,
  depending on how adiabatic the blowdown is. The model now carries a **9 L** bottle (1.02–1.31×).

The tank wall (hoop 120 MPa, SF 2.3 on yield) and the 16 mm bulkhead web (180 MPa, SF 1.5) pass.

## Files

| Path | What |
|---|---|
| `params.py` | every design input: engine, regen layout, airframe, tanks, materials, printer envelopes |
| `engine/design.py` | Cantera thermochemistry, O/F sweep, nozzle contour → `out/engine.json` |
| `cad/model.py`, `cad/geom.py` | the 52-part CadQuery model and helpers |
| `cad/build.py` | builds and caches the parts, mass properties (`out/parts.json`, `out/mass_properties.json`) |
| `cad/interference.py` | static, install-path and cold-state checks (`out/interference.md`) |
| `cad/export.py` | `out/stl/rocket_assembly.stl` and `out/stl/engine_module.stl` (decimated; GitHub shows them in 3-D), `out/step/*.step` for the strong AM candidates (chamber excepted) and the LOX aft bulkhead |
| `am/assess.py` | AM scoring and build-envelope fit (`out/am_candidates.md`) |
| `analysis/` | `regen.py`, `fea_thrust_structure.py`, `flight.py`, `handcalcs.py` |
| `viz/` | `render.py` (stills), `animate.py` (assembly, turntable, flight; GIF + MP4 in `img/`) |
| `run_all.sh`, `requirements.txt` | full re-run (~10 min on 4 cores) and the versions used |

The exact STEP of the chamber (~40 MB, because of the 48 channels) and of the whole assembly (~130 MB) are
not committed. `python cad/build.py` writes both to `out/cache/`.

## Limits and next steps

- **Injector.** The injector is a conceptual element pattern. Orifice sizing, injector stiffness and
  combustion stability are not done.
- **Regen model.** It is 1-D: no 3-D conduction in the ribs, and no boiling or film physics beyond the
  bubble-point guard. The Isp cost of the barrier cooling is not quantified. A conjugate CFD/thermal run on
  the chosen channel layout is the next check, then a hot-fire.
- **FEA.** Linear static, one load case: no thermal loads, lateral or max-q bending, fatigue, or bolt
  preload.
- **Flight.** The drag curve is assumed. No wind, no Monte Carlo dispersion, no fin flutter check
  (124 kPa max-q with CFRP fins deserves one).
- **Out of scope.** Recovery deployment hardware, avionics and ground support equipment are placeholders.
- **Print readiness.** Printing the strong candidates needs orientation and support studies, powder-removal
  paths for the channels and manifolds, HIP and CT plans, and proof and flow tests. The chamber needs an
  M 290-class or larger machine.
