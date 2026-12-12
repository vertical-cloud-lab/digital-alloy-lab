"""How each chart in the decision video was made: its tool and setup, how to read it, and its sources (v3, PR 414).

Version 2's simulation chapter showed its charts with no tool, settings or references (Sterling on PR 378,
2026-12-12: "no references or description of tooling and settings etc. for what the charts are telling me"). In
version 3 every chart and simulation result carries, on screen while it shows:

    a side panel, in beats   the tool and its setup (software and version, the model and what is simplified, the mesh
                             and its check, loads and boundary conditions, materials and their sources, key settings),
                             then how to read the chart (axes, units, colors, the threshold it is judged against)
    a reference line         the tool and the file the numbers come from
    "estimate" tags          on every assumed value the result rests on, and on anything no simulation covers

`describe.py` builds the description's sources list from SOURCES and PAPERS here, with links at COMMIT.

Paths on screen are under desktop-lpbf/fast-track/ (the "how to read this video" slide says so). Each fact below
cites the file and line or section it comes from; "TR" etc. are defined above each block.
"""
from __future__ import annotations

COMMIT = "256a710"        # claude/desktop-lpbf-fast-track when v3 began; analysis/ and sourcing/ are unchanged since
REPO = "vertical-cloud-lab/digital-alloy-lab"
FT = "desktop-lpbf/fast-track/"


def item(k, v, est=False):
    return dict(k=k, v=v, est=est)


def link(path: str) -> str:
    """A GitHub link to a repo file (or folder) at COMMIT; paths under the fast track may be given relative to it."""
    p = path if path.startswith(("desktop-lpbf/", "youtube/")) else FT + path
    kind = "tree" if p.endswith("/") else "blob"
    return f"https://github.com/{REPO}/{kind}/{COMMIT}/{p.rstrip('/')}"


M: dict[str, dict] = {}

# ------------------------------------------------------------------------------------------------ thermal model
# TR = analysis/out/configurations/thermal/README.md, RR = analysis/out/configurations/README.md,
# FTT = analysis/fea/ft_thermal.py, TT = analysis/configurations/thermal_table.py
M["thermal"] = dict(
    ref="ft_thermal.py · analysis/out/configurations/README.md §2 and §8 · thermal/README.md",
    beats=[
        dict(head="Tool and model", items=[
            # TR "Model": gmsh linear tetrahedra, own sparse solver, "CalculiX is not used"; RR:769 Python 3.12
            item("Tool", "the repo's own 3D heat-conduction code, ft_thermal.py: Python 3.12, gmsh, SciPy's sparse "
                         "solver (not CalculiX)"),
            # TR "Model" and "Laser heat": bodies meshed from the CAD; uniform flux, melt pool not resolved
            item("Model", "the bed's bodies from the CAD, joined by contact conductances; the laser as an even "
                          "flux over the scanned area, so the melt pool is not resolved"),
            # TR:161-162, 254-256
            # TC convergence.csv laser_t3: 3.25 -> 2.5 mm, plate rise within 0.28 %
            item("Mesh", "linear tetrahedra, 3.25 mm on the three-bar plate (51,842 nodes); 2.5 mm (78,897 nodes) "
                         "changes the rise by under 0.3 %"),
        ]),
        dict(head="Loads and materials", items=[
            # TR "Boundary conditions"
            item("Heaters", "PI loops hold the plate and the block at 200 °C"),
            item("Losses", "box air 39 °C, room 25 °C; the argon flow and radiation carry heat away"),
            # TR "Laser heat"; TR:299 "a range (0.3 to 0.6), not a measurement"
            item("Absorbed", "30 % of the beam's energy (60 % as the high end)", est=True),
            # TR "Boundary conditions": 2,000 W/m2K, an estimate
            # TR:303-304 the contact and the 0.1 mm plate-bore gap: "Both are estimates"
            item("Contact", "plate to heater 2,000 W/m²K; a 0.1 mm gap round the plate", est=True),
            # FTT:89-98, 167
            item("Materials", "6061, 304, Macor and PEEK from ASM, Incropera and data sheets; argon from NIST"),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "hours for one build of three tensile bars in AlSi10Mg, for each laser's best setting"),
            item("Blue", "scanning and recoating only, no pause"),
            item("Orange", "with the dwell that holds the plate's layer mean within 10 K of 200 °C"),
            # RR:338 "10 K is the band chosen here"; TR:94-97 the in-layer swing
            # TR:96-97 three-bar swing 4.1 K (30 %) and 8.6 K (60 %)
            item("10 K", "a band chosen here, not a process limit; the swing within a layer (4 to 9 K here) is not "
                         "counted"),
        ]),
    ],
    sources=[("Thermal model: method, mesh check, results", "analysis/out/configurations/thermal/README.md"),
             ("Thermal solver", "analysis/fea/ft_thermal.py")],
)

# ------------------------------------------------------------------------------------------------ frame FEA
# SR = analysis/out/configurations/struct/README.md, SM = analysis/out/fea/struct.md, FS = analysis/fea/ft_struct.py,
# SC = analysis/configurations/struct_cfg.py, FJ = analysis/fea/ft_joints.py
M["frame"] = dict(
    ref="CalculiX 2.21 · analysis/out/configurations/README.md §4 and §8 · struct/README.md",
    beats=[
        dict(head="Tool and model", items=[
            # SR:228 "Solver: CalculiX 2.21, SPOOLES, one core"; SC:518 *FREQUENCY, 6 modes; RJ: ARPACK
            item("Tool", "CalculiX 2.21: a *FREQUENCY step, first 6 modes (SPOOLES and ARPACK); mesh by gmsh"),
            # SR:217 model commit bd13fb26; SR:222 solids; SM:399 tubes with a catalog second moment (estimate)
            item("Model", "FT-1's frame from the CAD (bd13fb26) as solids; each T-slot bar a tube with a catalog "
                          "second moment", est=True),
            # SR:222 C3D10; SR:228 h = 12 mm; SR convergence: 48.63, 48.74, 48.74, 48.56 Hz at 16, 12, 9, 7 mm
            item("Mesh", "10-node tetrahedra, 12 mm (about 98,000 nodes); 16, 9 and 7 mm give 48.6 to 48.7 Hz"),
            # SR:224 7.14 kg one rigid body; SR:12 full head 10.37 kg; SC:626 3.23 kg point mass; FIDELITY.md est.
            item("Head", "scan head and lens, 7.14 kg, as one rigid body; the full head adds 3.2 kg as a point mass",
                 est=True),
        ]),
        dict(head="Joints, feet and material", items=[
            # SR "Joint stiffness classes": mid 3 kN m/rad, 20 kN/mm, from Huth's formula; SM:182 estimates
            # SC:145 "br" = J.SWEEP["kr3e6_braces1e8"]; FJ:80 kr_by brace 1e8, kt_by brace 1e5; FJ:300-308 every joint
            # touching a brace is a brace joint: all 16 brace ends (README.md:348)
            item("Joints", "each bolted joint 3 kN·m/rad and 20 kN/mm (Huth's formula); with two more diagonals, "
                           "all 16 brace ends 100 kN·m/rad and 100 kN/mm",
                 est=True),
            # SC:463 every translation fixed; SR:335 "the bench under them is rigid"; SR:22-27 g3 cases "feet fixed"
            item("Feet", "clamped in place, the bench not modeled (an upper bound), except on foot plates"),
            # SR:257, FJ:688 "both estimates"; SR:39 g3 middle on thick plates 41.5 Hz
            item("Foot plates", "springs of 100 kN·m/rad and 100 kN/mm; on them the frame as drawn gives 41.5 Hz",
                 est=True),
            # FS:66-69
            item("Material", "6061-T6: E 68.9 GPa, 2,700 kg/m³ (ASM, MatWeb); no damping"),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "the frame's first natural frequency, Hz, for each case"),
            # PR 266 analysis/fea/fea.py:903; SR:338 "the repo's criterion, not a computed spot vibration"
            item("Line", "the 60 Hz minimum, carried over from PR 266 so that building vibration can't excite the "
                         "scan head's mirrors; not a computed spot error"),
            item("Feet", "clamped on every bar but the fourth, which stands on thick foot plates"),
            item("Blue", "the one case over the line"),
            # RJ:10 mode 1
            item("Mode 1", "the head sways along the cross-beams"),
        ]),
    ],
    sources=[("Frame FEA: model, joint classes, mesh checks, cases", "analysis/out/configurations/struct/README.md"),
             ("Frame FEA, earlier rounds (joint stiffness, foot plates)", "analysis/out/fea/struct.md")],
)

# ------------------------------------------------------------------------------------------------ melt-pool model
# PW = analysis/configurations/process_window.py, PM = analysis/configurations/process_model.py,
# MP = process/meltpool.py, PRM = process/README.md, RR = analysis/out/configurations/README.md
M["window"] = dict(
    ref="Eagar–Tsai model (process/meltpool.py) · analysis/out/configurations/README.md §1",
    beats=[
        dict(head="Tool and model", items=[
            # PW:243; MP:8-9, MP:87; RR:257-258 no mesh, no seed
            item("Tool", "an Eagar–Tsai melt-pool model, the repo's own Python (process/meltpool.py); no mesh, "
                         "an integral checked against SciPy to 3 parts in 100,000"),
            # PRM:756, RR:266
            item("Model", "a moving Gaussian spot on a plate at 200 °C; no latent heat, no flow in the pool, no "
                          "powder layer, no keyhole physics"),
            # lasers.py:8, PM:54, RR:257
            item("Inputs", "76 µm spot (M² 1.1, 5 mm beam, f = 254 mm), 30 µm layers, 1.25 m/s; no optics loss"),
        ]),
        dict(head="Calibration and limits", items=[
            # PRM:565, PM:49
            item("Fit", "absorptivity 0.20, fitted to 15 published AlSi10Mg tracks"),
            # MP:191: King's threshold measured in 316L; PM:11-12 margin 0.75
            item("Keyhole", "King's criterion, measured in 316L: AlSi10Mg kept at 0.75 of it, 316L at it",
                 est=True),
            item("Fusion", "Tang's lack-of-fusion criterion, hatch at least 0.05 mm"),
            # PRM:554-555 Tang thesis Table 12; PM:44-45 316L assumed
            item("Materials", "AlSi10Mg from Tang's thesis; 316L handbook values and Kamath's tracks", est=True),
        ]),
        dict(head="How to read it", items=[
            item("Rows", "laser power at the bed, W, at 1.25 m/s, for each alloy"),
            item("Blue", "usable: fuses with margin and stays out of the keyhole regime"),
            item("Light blue", "the margin kept below keyholing (AlSi10Mg only); grays: lack of fusion, "
                               "keyholing"),
            item("Lines", "each laser's rated power; the 316L row is an estimate throughout", est=True),
        ]),
    ],
    sources=[("Process window and build rate by laser", "analysis/out/configurations/process/process_by_laser.csv"),
             ("Melt-pool model and its calibration", "process/README.md")],
)

M["buildrate"] = dict(
    ref="Eagar–Tsai model · analysis/out/configurations/README.md §1 · process/process_by_laser.csv",
    beats=[
        dict(head="How it is computed", items=[
            # metrics.csv:97: speed x hatch x layer while the beam is on
            item("Rate", "scan speed × hatch × 30 µm layer, while the beam is on: no recoating, jumps or dwell"),
            item("Setting", "each laser's best point in the window on the last slide, at its own spot"),
            item("200 W", "at 1.25 m/s it needs a 0.08 mm hatch: 77 % of the area rate"),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "cm³ an hour while scanning, for each laser"),
            item("Blue", "AlSi10Mg, from the calibrated model"),
            item("Orange", "316L", est=True),
            item("Last pair", "a 500 W laser with a 103 µm spot, from a different collimator"),
        ]),
    ],
    sources=[],
)

# ------------------------------------------------------------------------------------------------ gas flow (CFD)
# GR = analysis/out/configurations/gas/README.md, MC = analysis/cfd/make_case.py, GP = analysis/configurations/gas_post.py
M["gas"] = dict(
    ref="OpenFOAM v2406 (simpleFoam, k-ω SST) · analysis/out/configurations/README.md §3 and §8",
    beats=[
        dict(head="Tool and model", items=[
            # GR "Solver": OpenFOAM v2406 (opencfd/openfoam-run:2406), simpleFoam, steady, k-omega SST, isothermal
            item("Tool", "OpenFOAM v2406: simpleFoam, steady, k-ω SST turbulence, argon at room temperature"),
            # GR "Meshes": snappyHexMesh; geom.py:28-30 the Ø40 nozzle is a plain channel; bed: block's top face
            item("Model", "the whole box in 3D from the CAD; the bed a smooth, cold wall with no powder on it; the Ø40 "
                          "nozzle a plain 45 × 4 mm slot"),
            # GR "Boundary conditions"; MC:16
            item("Flow", "27 L/min on the Ø40 bed, 86 L/min on the three-bar bed; argon 1.65 kg/m³, 22.6 µPa·s"),
            # MC:436-437 intensity 0.05; GR "Boundary conditions" wall functions
            item("Walls", "no-slip, with wall functions; 5 % turbulence at the inlet"),
        ]),
        dict(head="Mesh and its check", items=[
            # GR "Meshes"; MC:76; GR:93-104 cell counts; GR:179 cells across the slot
            item("Meshes", "snappyHexMesh, 3 or 4 per case, 70,000 to 1.5 million cells; 5 to 13 cells across the "
                           "slot"),
            # GR:113-124: runs stop at 600 or 800 iterations; probes drift under 1 %
            # GR:106-121: set counts; T3 fine cut to 650; drift under 1 %, or under twice the scatter on T3
            item("Runs", "600 or 800 iterations (650 on the three-bar's finest); the probes then drift under 1 %, "
                         "or under twice their scatter on the three-bar bed"),
            # GR convergence: box good to about +/-5 %; cube +11 %, T3 +23 %: not settled
            item("Ø40 box", "peak shear good to about ±5 %"),
            item("Not settled", "the cube (11 %) and the three-bar bed (23 %): the peak moves between meshes"),
        ]),
        dict(head="Against what", items=[
            # GP:200-225: max over the Ø30 build area or the blanks; GR:30 single-cell value
            item("Peak", "the highest shear in one cell over the Ø30 build area, or over the three bars"),
            # GR:28; analysis/cfd/post.py:58 (Shao and Lu 2000)
            item("Lift range", "0.053 to 0.118 Pa: loose 63 µm powder can start to lift (Shao and Lu 2000)"),
            # desktop-lpbf/gas-flow.md:575-576
            item("Cohesion", "fitted to natural dust in air, uncertain by about 2×", est=True),
        ]),
        dict(head="How to read it", items=[
            # figs_sims.shear_range(): Ø40 fine and x 0.63; T3 repo fine and today's three meshes
            item("Bars", "the peak shear, Pa, over the meshes run: the two finest on the Ø40 bed; every mesh on the "
                         "three-bar bed, with an earlier study's"),
            item("Wash", "the lift range; past its right edge powder lifts on every estimate"),
            item("Blue", "the three-bar bed: its range reaches past the top"),
        ]),
    ],
    sources=[("Gas flow, meshes and spatter", "analysis/out/configurations/gas/README.md"),
             ("Every mesh of each flow case", "analysis/out/configurations/gas/convergence.csv")],
)

M["spatter"] = dict(
    ref="gas_spatter.py on OpenFOAM's flow · analysis/out/configurations/README.md §3 and §8",
    beats=[
        dict(head="Tool and model", items=[
            # GS track(); GR:127-136
            item("Tool", "the run's own droplet tracker in Python, through OpenFOAM's flow field"),
            item("Physics", "one-way: drag (Schiller–Naumann), gravity and buoyancy; no turbulent spread, no "
                            "bounce"),
            # GR:128-133; GR:223 equal weights
            item("Droplets", "AlSi10Mg, 10 to 150 µm, 1 to 10 m/s, 30 to 90°: 9,000 (18,000 with 316L), equally "
                             "weighted", est=True),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "the share of droplets that land back on the part's area, %"),
            item("Blue", "still argon"),
            item("Orange", "with the argon sheet"),
            item("Mesh", "fine on the Ø40 bed, medium on the three-bar bed"),
            # GR:207; convergence: box 1.81/3.29/3.26/3.03, T3 6.19/5.94/5.67 (v3.1: moved here, the first beat
            # overflowed once the coarsest mesh was named)
            item("Check", "half the path step changes a share by under 0.1 point; the finer meshes agree within "
                          "0.6 points (the coarsest Ø40 mesh: 1.8 %)"),
        ]),
    ],
    sources=[],
)

# ------------------------------------------------------------------------------------------------ powder (DEM)
# PD = desktop-lpbf/powder-deposit.md, DD = desktop-lpbf/analysis/powder/deposit/, budget.py, hopper_dem.py
M["powder"] = dict(
    ref="LAMMPS DEM (PR 355, no new run) · desktop-lpbf/powder-deposit.md §1, §6 and §7",
    beats=[
        dict(head="Tool and model", items=[
            # PD:526-527; DD/dem.py:7; DD/motor_mujoco.py
            item("Tool", "LAMMPS (Dec 2025 build), granular contact; the vibrator's motion from a MuJoCo model; "
                         "PR 355's run, not run again"),
            # PD:49, PD:415
            item("Model", "a 1 mm slice across the slot, repeating along it; the bed slides under at 40 mm/s"),
            # dem.py:48-49; PD:204 coarse grain x6
            item("Grains", "D50 37 µm powder, run as grains 6 × larger"),
            # PD:409
            item("Check", "4 × grains instead of 6 × changes the dose within 8 %; nothing tried on hardware"),
        ]),
        dict(head="Contact and settings", items=[
            # dem.py:8, :35-38; PD:129
            item("Contact", "Hertz–Mindlin with JKR adhesion, 1 mJ/m²; friction 0.5, rolling 0.2", est=True),
            # PD:62
            item("Stiffness", "softened to 5 MPa, so the time step stays near 1 µs"),
            # PD:151; hopper_dem.py t_off 0.15
            item("Vibrator", "160 to 170 Hz, run for 0.15 s and braked"),
        ]),
        dict(head="How to read it", items=[
            # hopper_dem.py:4-5, :28
            # powder-deposit.md:18 (the Ø40's lips 2 mm up), :201 (the 1.5 mm slit, lips 1.0 mm up)
            item("Rows", "FT-1T3's hopper: a 1.5 mm slot, lips 1.0 mm up; the Ø40's: 3.0 mm and 2.0 mm"),
            # budget.py:33 layer_um = 40; budget.py:71-78: the leak held for the rest of the stroke
            item("A stroke", "powder out, in 40 µm layers; Ø40: 22 × simulated, then extrapolated", est=True),
            item("A fill", "strokes from a full hopper, against the layers a build needs at 30 µm"),
        ]),
    ],
    sources=[("Powder hopper DEM (PR 355)", "desktop-lpbf/powder-deposit.md")],
)

# ------------------------------------------------------------------------------------------------ costs, hours, dates
M["machine-cost"] = dict(
    ref="fast_track.py costs() on parts.csv; orders/mock_orders.py for FT-1, Ø40 · data/machines.csv",
    beats=[
        dict(head="How it is computed", items=[
            item("Tool", "fast_track.py's costs() sums parts.csv, each line low to high"),
            # parts.csv read_utc: 2026-11-17 (G3, G4, H4) to 2026-12-11; 20 lines with basis "estimate", L10 among them
            item("Bought", "listings and quotes read Nov 17 to Dec 11, with the monitoring set; the chiller and about 20 "
                           "other lines are estimates", est=True),
            item("Laser", "the used 400 W and its chiller, in every stage"),
            # machines.csv cost_basis: parts.csv's F2 rows, written for an earlier hours.json
            item("Made", "stock, plus shop time at $65 an hour: parts.csv's F2 rows (PR 266's allowances), low to "
                         "expected hours", est=True),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "low to high cost, dollars, rounded to $500"),
            item("Blue", "FT-1 with the three-bar bed: the build path"),
            item("PR 266", "the full machine's parts list, all new, for scale"),
            # v3.1: moved here from the first beat, which overflowed once "Bought" named its read dates
            item("Left out", "assembly labor, contingency, sales tax, shipping: see the configurations chapter"),
        ]),
    ],
    sources=[("Costs and schedule script", "fast_track.py"), ("Parts list with prices and read times", "parts.csv")],
)

M["hours"] = dict(
    ref="fab/hours.py via flat/hours_flat.py · flat/README.md §Hours and calendar days saved",
    beats=[
        dict(head="How it is computed", items=[
            # flat/README.md:55-56 "PR 266's allowances as ../fab/hours.py applies them"
            item("Tool", "fab/hours.py: FreeCAD CAM cycle times plus PR 266's allowances, via flat/hours_flat.py"),
            item("Hours", "each made piece's shop hours, low, expected and high", est=True),
            item("Flat", "the flat study moves 25 pieces to laser-cut plate; the shop keeps the bores and turned "
                         "parts"),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "shop hours at the expected estimate"),
            item("Blue", "with the flat parts"),
        ]),
    ],
    sources=[("Shop hours, machined and flat", "flat/out/hours_flat.json"), ("Flat-part redesign", "flat/README.md")],
)

M["gantt"] = dict(
    ref="flat/schedule_flat.py on cad/ft_progression.py's tasks · flat/README.md §The 3-week schedule",
    beats=[
        dict(head="How it is computed", items=[
            # flat/schedule_flat.py:1-9, HOLIDAYS at :32-33 (acadcalendar.com, not confirmed with BYU HR)
            # flat/README.md:302-303 "... and Martin Luther King Jr. Day on Jan 18, which is assumed"
            item("Tool", "flat/schedule_flat.py: the critical path through the task network, over BYU working "
                         "days; Dec 24–25, Dec 31–Jan 1 and Jan 18 (assumed) off"),
            item("Case", "B: FT-1, used 400 W, flat parts at rush; order Mon Dec 14; two people"),
            # fast_track.py:661-664 (estimates)
            item("Approvals", "laser registration and powder review 5 to 15 working days; the new circuit 3 to 15",
                 est=True),
            # cad/ft_progression.py:70-100
            item("Steps", "each commissioning step 1 to 5 working days", est=True),
        ]),
        dict(head="How to read it", items=[
            item("Rows", "tasks, in the order they finish"),
            item("Blue", "the critical path; gray tasks have slack"),
            item("Dates", "the early end, then the late end"),
            item("Thin gray", "the late end: every order, approval and step at the long end of its range"),
            item("Shading", "BYU closed; the black line is 3 weeks from the order"),
        ]),
    ],
    sources=[("Schedule with flat parts", "flat/out/schedule_flat.json"),
             ("Task network and durations", "cad/ft_progression.py")],
)

M["first-coupons"] = dict(
    ref="flat/schedule_flat.py · flat/README.md §The 3-week schedule (first coupons by run)",
    beats=[
        dict(head="How it is computed", items=[
            item("Tool", "the same schedule, run for each parts route and crew"),
            item("Laser", "B's used 400 W, arriving in the first week"),
            item("Hours", "expected shop hours to the high estimate", est=True),
            item("Approvals", "at their early end"),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "first coupons, from the expected to the high estimate"),
            item("Blue", "flat parts with two people: configuration B"),
            item("Line", "3 weeks from the order"),
        ]),
    ],
    sources=[],
)

M["config-cost"] = dict(
    ref="configs.py build() · video/decision/out/configurations.csv",
    beats=[
        dict(head="How it is computed", items=[
            item("Tool", "configs.py: bought parts + made parts + shop time, low to high"),
            item("Shop time", "$65 an hour, from the low to the expected hours", est=True),
            item("Laser swap", "takes out the 400 W and its chiller, puts in the other laser with freight"),
            item("Chiller", "$1,000 to $2,500", est=True),
            item("E", "its laser is sold by quote, so its price is left out"),
        ]),
        dict(head="How to read it", items=[
            item("Colors", "the low estimate by kind: bought parts, made parts, shop time"),
            item("Gray", "up to the high estimate"),
            item("Blue name", "D, the plan"),
        ]),
    ],
    sources=[("The six configurations, every column", "video/decision/out/configurations.md")],
)

M["config-dates"] = dict(
    ref="configs.py build() · flat/out/schedule_flat.json",
    beats=[
        dict(head="How it is computed", items=[
            item("A to C", "the schedule above, for each route and laser"),
            item("D, used", "a purchase order (10 to 14 working days), shipping from abroad (5 to 15)", est=True),
            item("D, new", "the same order, then 10 to 12 weeks from IPG", est=True),
            item("D, then", "10 to 19 working days from the laser's arrival: S1, S2, FT-0, FT-1", est=True),
            item("F", "A's dates plus the 5 to 15 working days the cube adds", est=True),
        ]),
        dict(head="How to read it", items=[
            item("Bars", "first coupons, early end to late end"),
            item("Blue", "D, the plan, with each of its two lasers"),
            item("Line", "three weeks from the order"),
        ]),
    ],
    sources=[("Commissioning steps after the laser arrives", "cad/ft_progression.py")],
)

# ------------------------------------------------------------------------------------------------ the sources list
# (label, path) for the description, in the order the video uses them; papers and data sheets after.
SOURCES = [
    ("Video scripts, data, narration and QA", "video/decision/"),
    ("Every number the video states, with its source", "video/decision/out/inputs.md"),
    ("The fast-track design study", "README.md"),
    ("120 V lasers (the plan's laser)", "sourcing/2026-12-11-120v-lasers.md"),
    ("Parts and prices", "parts.csv"),
    ("Simulation run, all configurations", "analysis/out/configurations/README.md"),
    ("Melt-pool model and build rate", "analysis/out/configurations/process/process_by_laser.csv"),
    ("Thermal model of the bed", "analysis/out/configurations/thermal/README.md"),
    ("Frame FEA (CalculiX)", "analysis/out/configurations/struct/README.md"),
    ("Gas flow and spatter (OpenFOAM)", "analysis/out/configurations/gas/README.md"),
    ("Power and cooling", "analysis/out/configurations/power/README.md"),
    ("Room CB 154", "day0/cb154-facility.md"),
    ("Shop hours", "fab/out/hours.json"),
    ("Flat parts and schedule", "flat/README.md"),
    ("Quotes", "quotes/README.md"),
    ("All-in cost (lean FT-1)", "lean/README.md"),
]

PAPERS = [
    ("Shao and Lu 2000, dust lift threshold", "https://doi.org/10.1029/2000JD900304"),
    ("Eagar and Tsai 1983, melt-pool model", "Welding Journal 62, 346s"),
    ("King et al. 2014, keyhole threshold", "https://doi.org/10.1016/j.jmatprotec.2014.06.005"),
    ("Tang, Pistorius and Beuth 2017, lack of fusion", "https://doi.org/10.1016/j.addma.2016.12.001"),
    ("Tang 2017 thesis, AlSi10Mg properties", "https://doi.org/10.1184/R1/6720185.v1"),
    ("Kamath et al. 2014, 316L tracks", "https://doi.org/10.1007/s00170-014-5954-9"),
    ("Huth 1986, bolted-joint flexibility", "ASTM STP 927, 221-250"),
]


def panel(key: str, k: int) -> dict:
    return M[key]["beats"][k]


def nbeats(key: str) -> int:
    return len(M[key]["beats"])


def ref(key: str) -> str:
    return M[key]["ref"]
