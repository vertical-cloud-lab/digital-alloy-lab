"""Edison questions for issue #317: a campaign built on single-track blown-powder
laser DED with in-situ synchrotron diffraction, in-house ultrasonic atomization,
DED prints on an InssTek MX-Lab (University of Utah) and a FormAlloy, Thermo-Calc
AM Module and open-source physics/thermodynamics simulations, and ex-situ
characterization (Vickers, SEM, EDS, EBSD, tensile, corrosion).

The context block names no people. It describes the lab and the plan only.
"""

CONTEXT = """\
CONTEXT (do not summarize this back): An academic additive-manufacturing alloy
lab is scoping a joint campaign and proposal. Assets: (a) in-house ultrasonic
atomization of small (0.5-2 kg) lots of custom pre-alloyed powder (AMAZEMET
rePOWDER, induction melting); (b) a compact blown-powder laser DED machine
(InssTek MX-Lab, 300-500 W fiber laser) at a partner university for single
tracks, thin walls and small blocks; (c) a larger blown-powder DED machine
(FormAlloy) for bigger deposits and tensile blanks; (d) Thermo-Calc, including
its Additive Manufacturing (AM) Module (steady-state and transient melt-pool
models, CALPHAD-derived properties, printability maps, G and R, heat-source
calibration against measured single tracks), plus open-source thermodynamics
(pycalphad, ESPEI, kawin, scheil) and open-source melt-pool/thermal codes;
(e) ex-situ characterization: Vickers hardness, SEM, EDS, EBSD, tensile tests,
corrosion (potentiodynamic polarization, EIS, immersion). The new element is
single-track (and few-layer) DED performed AT A SYNCHROTRON BEAMLINE with
in-situ, time-resolved X-ray diffraction, to measure the phase-transformation
sequence, solidification path, lattice parameters and strain during deposition
and reheating, and to test CALPHAD/Scheil and melt-pool model predictions.
Alloy families of interest: copper alloys for marine use (nickel-aluminum
bronze, Cu-Ni 90-10 and 70-30 with Fe/Mn/Cr) and aluminum alloys for AM
(AlSi10Mg baseline; Al-Mn-Cr-Zr, Al-Ce, Al-Ni and other critical-mineral-lean
compositions). The campaign is run as cost-aware Bayesian optimization over a
network of linked models (composition -> powder -> track -> microstructure ->
properties).
"""

OUTPUT = """\
OUTPUT FORMAT: For each relevant item give the full citation with DOI, the
facility and beamline (if any), the process (blown-powder DED / laser metal
deposition, wire-laser DED, LPBF, laser remelting of a plate), the alloy and
composition, and the key quantitative details (X-ray energy, beam size,
frame rate or time resolution, detector, laser power, speed, spot size,
cooling rates, phases seen, measured vs predicted values). Tag each item:
[CITE] worth citing; [SETUP] describes hardware we could reuse or copy;
[NUMBERS] gives a quantitative benchmark; [CALPHAD] compares with CALPHAD,
Scheil or a melt-pool model; [NOVELTY-RISK] overlaps the proposed work (say
how); [GAP] shows something not yet done. If the literature does not answer
part of the question, say so plainly instead of padding with loosely related
work. End with a ranked "Top 5 things the team should know" list.
"""


def q(body: str) -> str:
    return CONTEXT + "\n" + body.strip() + "\n\n" + OUTPUT


BATCHES = {}

# Batch 1: survey. In-situ synchrotron diffraction of DED and laser single
# tracks (the new element), CALPHAD/melt-pool validation on single tracks,
# single-track DED as an alloy-screening step and what can be measured on it,
# alloy-specific transformation questions for NAB/Cu-Ni and Al, open-source
# simulation tools, and a precedent check for the whole campaign.
BATCHES[1] = {
    "b1-01-insitu-xrd-ded": {
        "job": "LITERATURE_HIGH",
        "query": q("""
QUESTION: What has been done with in-situ, time-resolved synchrotron X-ray
diffraction (and, secondarily, X-ray imaging) DURING blown-powder laser
directed energy deposition (DED / laser metal deposition / laser cladding),
including single tracks, thin walls and few-layer builds? Cover every
facility and setup you can find: e.g. APS (1-ID, 32-ID and post-upgrade
beamlines), CHESS (including the FAST beamline), NSLS-II, SSRL, ALS, Diamond
(I12 and the blown-powder additive manufacturing process replicator,
BAMPR), ESRF, PSI/SLS, DESY/PETRA III, SPring-8, CLS. For each: the DED rig
(purpose-built replicator or a commercial head), how powder, shielding gas
and laser safety were handled on the beamline, X-ray energy and geometry
(transmission vs reflection, beam size), time resolution, what was measured
(phase fractions vs time, solidification path, solid-state transformations
on reheating, lattice strain/residual stress, cooling rates from peak
shifts), and the alloys (Ti-6Al-4V, 316L, IN718/IN625, Al alloys, Cu alloys,
steels, high-entropy alloys). Which studies compared the measured phase
sequence with CALPHAD/Scheil or with a melt-pool thermal model? Has any
group put a COMPACT COMMERCIAL DED machine or head (InssTek, FormAlloy,
Meltio, Optomec, DMG MORI, BeAM or similar) on a beamline? Contrast with
the larger body of in-situ LPBF work (e.g. APS 32-ID imaging, PSI MS
diffraction) only where it informs DED.
"""),
    },
    "b1-02-calphad-meltpool-single-track-validation": {
        "job": "LITERATURE",
        "query": q("""
QUESTION: How well do CALPHAD-coupled melt-pool models predict single-track
results, and how are they calibrated? Cover Thermo-Calc's Additive
Manufacturing Module (any version, 2023b onward) and its validation against
measured single-track melt-pool width/depth, the heat-source (absorptivity,
spot) calibration procedure, and whether the module or similar tools apply
to blown-powder DED rather than powder bed fusion. Also cover analytical
models (Rosenthal, Eagar-Tsai) fed with CALPHAD properties, and how predicted
thermal gradient G and solidification rate R, Scheil phase fractions and
microsegregation compare with single-track cross-sections (SEM/EDS/EBSD) and
with in-situ measurements. Give the size of the errors reported.
"""),
    },
    "b1-03-single-track-ded-screening": {
        "job": "LITERATURE",
        "query": q("""
QUESTION: How have single tracks, single beads and thin walls made by
blown-powder laser DED been used as a fast alloy-screening step, and what
property measurements have been made directly on them? Cover high-throughput
or combinatorial DED (graded compositions, in-situ powder blending such as
the HT-READ workflow with a FormAlloy machine, rapid alloy prototyping),
and the workflow from track to measurement: sectioning and polishing,
Vickers/nano-indentation maps, SEM/EDS for dilution and segregation, EBSD for
grain size/texture/phase, small-scale or sub-size tensile specimens cut from
thin walls (and how well they agree with standard specimens), and
corrosion testing on small deposits (microcapillary or scanning droplet
cells, masked coupons). Which of these steps have been automated, and with
what throughput?
"""),
    },
    "b1-04-cu-al-transformations-for-insitu": {
        "job": "LITERATURE",
        "query": q("""
QUESTION: For the two alloy families above, which phase transformations
during laser deposition and re-heating are uncertain enough that in-situ
synchrotron diffraction would settle them? For nickel-aluminum bronze and
aluminum bronzes: beta -> martensite (beta'), the kappa phases (I-IV), alpha
precipitation, and how cooling rate and later-layer reheating change them;
for Cu-Ni: microsegregation and any ordering or second phases with Fe, Mn,
Cr. For aluminum AM alloys: supersaturation and later precipitation of
Al3Zr/Al3Sc (L1_2), Al6Mn and quasicrystals in Al-Mn(-Cr), Al11Ce3, Al3Ni,
Si networks in AlSi10Mg. Report what has been measured by in-situ
diffraction (any heating source: laser, welding, DSC-coupled, flash heating,
levitation) and what remains inferred only from post-mortem microscopy or
CALPHAD.
"""),
    },
    "b1-05-open-source-sim-stack": {
        "job": "LITERATURE",
        "query": q("""
QUESTION: Which OPEN-SOURCE physics- and thermodynamics-based simulation
tools can model blown-powder laser DED single tracks and thin walls, and how
well are they validated? Cover thermal/melt-pool codes (e.g. AdditiveFOAM,
OpenFOAM-based solvers, Truchas, ExaCA and Myna from the ExaAM project,
MOOSE-based codes, FEniCS/JAX-based models such as JAX-AM, GAMMA, Fluidity,
analytical Rosenthal/Eagar-Tsai implementations), powder-stream/catchment
models, microstructure codes (cellular automata, phase field such as
PRISMS-PF and MOOSE/Marmot), and thermodynamics/kinetics (pycalphad, ESPEI,
scheil, kawin, OpenCalphad). For each, give the license, what it outputs,
DED-specific validation (melt-pool size, thermal history, grain structure),
and computational cost per track. Which have been coupled to CALPHAD
properties or used inside an optimization loop?
"""),
    },
    "b1-06-precedent-campaign": {
        "job": "PRECEDENT",
        "query": """Has anyone combined single-track blown-powder laser directed energy deposition measured with in-situ synchrotron X-ray diffraction, CALPHAD-based predictions (Thermo-Calc or Scheil) of the phase sequence, and a closed-loop or Bayesian-optimization alloy design campaign that also makes its own atomized powder?""",
    },
}
