"""Submit the two Edison literature tasks for issue 323 (simulations, data sets, equations, ML)."""
import datetime as dt
import json
import os
import pathlib

from edison_client import EdisonClient, JobNames

OUT = pathlib.Path(__file__).resolve().parents[1]

Q_THEORY = (
    "I want to connect the composition and microstructure of a flywheel rotor alloy (for mechanical "
    "energy storage) to its vibration and rotordynamic stability, using simulation and equations I can "
    "actually run. Please identify, with key papers (authors, year, venue, DOI) and the numbers they report: "
    "(1) Rotordynamics theory and codes for flywheel rotors: Jeffcott/Laval rotor, gyroscopic effects and "
    "Campbell diagrams, critical speeds, unbalance response, the internal (rotating) damping instability and "
    "its threshold speed (Kimball, Newkirk, Crandall, Genta, Dimentberg; viscous versus hysteretic internal "
    "damping), hub-rim interface friction, Morton effect / thermal bow, and which open-source codes implement "
    "them (ROSS rotordynamics in Python, Code_Aster, CalculiX, OpenModelica, Chrono) versus commercial or "
    "licensed ones (XLTRC2, DyRoBeS, MADYN 2000, ARMD, ANSYS Rotordynamics, Abaqus). "
    "(2) Rotating disk and rim mechanics: Lame and plane-stress rotating disk solutions, shape factor K and "
    "specific energy e = K sigma/rho, constant-stress (Stodola/de Laval) disk profiles, Lamb-Southwell spinning "
    "disk vibration, centrifugal stiffening and spin softening, burst criteria (average hoop stress, Robinson). "
    "(3) Material damping mechanisms and their constitutive equations, with typical loss factors for steels, "
    "titanium, aluminum and high-damping alloys: Zener thermoelastic damping, Snoek and Zener anelastic "
    "relaxations, Granato-Lucke dislocation damping, magnetomechanical damping (Fe-Cr, Fe-Cr-Al, Fe-Ga), "
    "twin-boundary damping (Mn-Cu, Ni-Ti), and how composition, grain size, dislocation density, precipitates "
    "and texture set them. "
    "(4) Composition and microstructure to stiffness, strength, fatigue and dimensional stability: "
    "single-crystal elastic constants and texture averaging (Voigt-Reuss-Hill, self-consistent) for bcc Fe and "
    "alpha/beta Ti, high-modulus steels (Fe-TiB2), hardenability of large forgings (Grossmann ideal diameter, "
    "ASTM A255, Jominy), martensite start and retained austenite (Andrews, Koistinen-Marburger), precipitation "
    "strengthening in maraging steels (KWN models), Murakami sqrt(area) inclusion fatigue model, Paris-law "
    "crack growth and leak-before-burst for rotors, creep and stress relaxation driving unbalance growth. "
    "(5) Microstructure-scale simulation tools that feed these: CALPHAD (Thermo-Calc, pycalphad, OpenCalphad), "
    "precipitation kinetics (TC-PRISMA, MatCalc, kawin), crystal plasticity and homogenization (DAMASK, "
    "PRISMS-Plasticity, MOOSE, FFT solvers), phase field, and residual stress from quenching (DEFORM, "
    "Sysweld, Abaqus user subroutines). "
    "(6) Machine-learning models used for any of these links (composition to strength or fatigue of steels, "
    "universal interatomic potentials for elastic constants, ML for damping, ML or digital twins for flywheel "
    "unbalance and bearing fault detection, physics-informed neural networks for rotordynamics). "
    "For each link in the chain composition -> microstructure -> property -> rotor vibration/stability, say "
    "whether it has been validated quantitatively against experiments on rotors or only on coupons, give the "
    "magnitude of the effect (for example how much a modulus or loss-factor change moves a critical speed or "
    "the instability threshold), and say plainly where the chain is broken or my framing is wrong. End with a "
    "short list of the equations and open-source tools a small alloy-design lab should implement first."
)

Q_DATA = (
    "List the openly downloadable data sets and pretrained machine-learning models that are relevant to "
    "designing a metallic flywheel rotor or hub (for kinetic energy storage) for low vibration and good "
    "rotordynamic and dimensional stability. For each, give the exact name, URL or DOI, licence, size, number of "
    "entries, which properties it contains, and one paper that used it. Cover: (a) composition and processing "
    "to mechanical property data for steels, titanium and aluminium alloys and high-entropy alloys: for example "
    "the NIMS MatNavi fatigue data set used by Agrawal et al. 2014, the Citrine/matbench steel yield strength "
    "set, the MPEA mechanical property data set (Borg et al. 2020), Materials Project and AFLOW elastic "
    "tensors (de Jong et al. 2015), NIST or NASA alloy data, MMPDS or MIL-HDBK-5 extracts, Ti-alloy and "
    "Al-alloy data sets on Zenodo or Figshare; (b) material damping or internal friction or loss factor data "
    "sets (high-damping alloys, steels, cast irons, metal matrix composites) and elastic modulus versus "
    "temperature data; (c) hardenability, Jominy and CCT/TTT data for alloy steels; (d) inclusion and "
    "cleanliness versus fatigue data (for example gigacycle fatigue of bearing and rotor steels); (e) rotor "
    "vibration data sets with imbalance, misalignment or rub (for example the Fraunhofer unbalance data set "
    "on Fordatis by Mey et al. 2020, MaFaulDa, Case Western bearing data, Paderborn, XJTU-SY, IMS, PRONOSTIA, "
    "any flywheel spin-test or flywheel energy storage system data); (f) pretrained models: universal "
    "interatomic potentials (MACE-MP-0, CHGNet, M3GNet/MatGL, SevenNet, ORB, eqV2) benchmarked on elastic "
    "constants (for example the matbench-discovery or MDR phonon/elasticity benchmarks), composition-based "
    "property models (CrabNet, Roost, MODNet, ALIGNN) with reported errors on elastic moduli or yield "
    "strength. Flag what is truly open versus registration-only or paywalled, and say which data sets "
    "actually connect composition or microstructure to vibration, damping or rotor stability (I suspect "
    "very few do). Present the result as tables."
)

client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
for sub, job, q in [("edison-sim-theory", JobNames.LITERATURE_HIGH, Q_THEORY),
                    ("edison-datasets-ml", JobNames.LITERATURE, Q_DATA)]:
    task_id = client.create_task({"name": job, "query": q})
    rec = {"task_id": str(task_id), "job": str(job.name if hasattr(job, "name") else job), "query": q,
           "submitted_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    (OUT / sub / "_task_id.json").write_text(json.dumps(rec, indent=2) + "\n")
    print(sub, rec["job"], rec["task_id"])
