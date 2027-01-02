"""Edison queries for the Dec 2026 research menu for Jacob Marx (ARO Synthesis and Processing of Materials).

Writes queries.json. Submit and fetch with scripts/edison/batch.py:
    python scripts/edison/batch.py submit queries.json tasks.json
    python scripts/edison/batch.py fetch tasks.json results
"""
import json

CONTEXT = (
    "Context: an assistant professor of mechanical engineering at Brigham Young University runs a lab with an "
    "AMAZEMET rePowder ultrasonic atomizer (induction melting up to 1300 C, 40 kHz plate, 100-200 g batches; aluminum "
    "alloys and a nickel-aluminum bronze, Cu-Al-Ni-Fe, have been atomized, the bronze at high yield and sphericity "
    "without tuning), a precise powder doser, a desktop laser powder bed fusion machine on order, CALPHAD "
    "(Thermo-Calc, pycalphad), Bayesian optimization (including Bayesian optimization of function networks and "
    "SAASBO), BYU's supercomputer, an automated corrosion cell, and BYU's electron microscopy facility (SEM, EBSD, "
    "FIB, TEM). He is pitching to the Army Research Office program Synthesis and Processing of Materials "
    "(ARL-BAA-0013, program manager Jacob Marx). The program 'seeks to discover and illuminate the governing "
    "processing-microstructure-property relationships'; its thrusts are Elucidation of Phase Transformations "
    "('discovering the kinetic mechanisms governing phase transformations and new means of manipulating them', "
    "'defining the relationships between properties of the prior phase and the structural properties of the "
    "transformed phase') and Advanced Methods for Structural Materials Processing ('ultrasonic arrangement, plasma "
    "manipulation and interactions, biological and novel molecular precursors, and electromagnetic field "
    "interactions'). The program manager wants mechanisms and maps rather than processes, problem statements broader "
    "than one material system, additive manufacturing as a tool rather than the subject, and ideas from the "
    "feedstock side (making unprintable materials printable across a range of compositions; reactive sintering of "
    "metals). His portfolio includes grain-boundary design (complexions, segregation, TTT diagrams for grain "
    "boundary transitions), fields during processing (flash sintering, electric fields, magnetic fields during freeze "
    "casting, microwaves), nonequilibrium synthesis (combustion and rapid-heating synthesis, Manukyan W911NF-21-1-0045; "
    "detonation; dusty plasmas), Allison Beese's CALPHAD plus Scheil plus cracking framework for graded materials by "
    "directed energy deposition (W911NF-23-2-0143), and Arvind Agarwal's ultrasonic-cavitation processing maps for "
    "nanotube-reinforced aluminum (W911NF-19-1-0097). He declined a short-term pitch on pushing versus engulfment of "
    "ceramic particles in atomized aluminum droplets. Answer with citations (DOIs), separate established results from "
    "open questions, and flag where you are inferring."
)

Q = [
    {
        "key": "01-metastable-starting-state-decomposition",
        "job": "LITERATURE_HIGH",
        "query": CONTEXT + "\n\nQuestion to test (idea 1): every additively manufactured or powder-metallurgy part "
        "starts from a metastable state set by rapid solidification (supersaturated solid solution, martensite, fine "
        "cells, metastable intermetallics), and heat treatments designed for wrought or cast material often fail on "
        "it, so post-processing is re-derived alloy by alloy (for example AlSi10Mg, IN718, and nickel-aluminum bronze "
        "after laser powder bed fusion). Proposed material-agnostic question: at fixed composition, how does the "
        "starting metastable state (degree of supersaturation, martensite fraction, cell size, metastable phases) "
        "change the decomposition path and kinetics on reheating (which phases form, in what sequence, how fast), and "
        "can one CALPHAD-based kinetic framework (precipitation models such as TC-PRISMA or kawin, plus diffusion) "
        "predict that path from a measured starting state across alloy families? Instrument: sieve classes of one "
        "ultrasonically atomized powder as a series of starting states at fixed composition (cooling rates of about "
        "1e3 to 1e5 K/s), plus laser-melted tracks as a further state, reheated at controlled rates. Please: (1) "
        "summarize prior work showing starting-state (as-solidified or as-built) dependence of aging or decomposition "
        "in Al (Al-Sc-Zr, Al-Fe, AlSi10Mg), Cu (nickel-aluminum bronze: decomposition of beta-prime martensite and "
        "retained beta, kappa phases), Ni alloys and steels, including 1980s rapid-solidification work; (2) say "
        "whether a general framework or a transformation diagram parameterized by the starting state exists, and "
        "where current models stop (for example the hybrid Scheil-equilibrium step in the Beese and Bocklund graded "
        "materials work, which has no kinetics); (3) give the decisive experiment and the strongest counterevidence; "
        "(4) list any ARO or ARL funded work on this (W911NF numbers); (5) rate novelty and state as sharply as "
        "possible what is still open.",
    },
    {
        "key": "02-powder-skin-fate-prior-particle-boundaries",
        "job": "LITERATURE_HIGH",
        "query": CONTEXT + "\n\nQuestion to test (idea 2): the surface film on metal powder (native oxide, or a "
        "deliberately grown oxide or nitride) becomes the prior-particle boundary in every consolidated powder part. "
        "There it can dissolve (Ti, Zr; copper oxide at high temperature or in hydrogen), break up into dispersoids "
        "(sintered aluminum powder, extrusion), react into a new phase (Mg reducing Al2O3 to MgAl2O4 or MgO; "
        "nitridation into an AlN skeleton as in Sercombe and Schaffer, Science 2003), or persist as a continuous weak "
        "film (prior particle boundaries in powder-metallurgy nickel superalloys; oxide films in laser powder bed "
        "fusion of aluminum). Proposed material-agnostic question: is there a transferable fate map for the "
        "interparticle film, set by a few dimensionless groups (for example film thickness relative to a critical "
        "fracture thickness, imposed interfacial strain relative to the film's fracture strain, and the time for "
        "dissolution or reaction relative to the consolidation time), that predicts the fate across metals and "
        "consolidation routes (pressureless and reactive sintering, hot pressing or SPS, extrusion, cold spray, laser "
        "melting), so that the film can be designed as a reactant (reactive sintering of metals) instead of removed? "
        "Please: (1) summarize what is known for each fate and system (Al, Cu and copper alloys such as aluminum "
        "bronze, Ni superalloys, Ti, steels), including prior particle boundary studies in powder-metallurgy "
        "superalloys, sintered aluminum powder and HITEMAL-type aluminum, US 9,551,048 (Haynes, Walcher, Balog), "
        "oxide breakup in cold spray (Hassani-Gangaraj and Schuh), Sercombe and Schaffer, and EP 3565681 B1; (2) say "
        "whether any cross-system framework exists and where it stops; (3) give the decisive experiment and the "
        "counterevidence; (4) list ARO or ARL funded work (W911NF numbers); (5) rate novelty and state what is open.",
    },
    {
        "key": "03-magnetic-field-as-nucleation-driving-force-knob",
        "job": "LITERATURE_HIGH",
        "query": CONTEXT + "\n\nQuestion to test (idea 3, high risk): a static magnetic field adds a magnetic Gibbs "
        "energy (about -mu0*Ms*H per unit volume for a ferromagnetic phase, about -delta_chi*B^2/(2*mu0) for "
        "paramagnetic differences) without changing temperature or composition, and to first order without changing "
        "diffusivity or interfacial energy. Temperature, by contrast, changes all of them at once, which is why the "
        "driving-force dependence of nucleation rates is hard to test. Proposal: use a 9 T field as a clean knob on "
        "the driving force to test classical nucleation theory and polymorph selection during precipitation. "
        "Candidates: aging supersaturated Cu-Co (the LeGoues and Aaronson nucleation test system; Co precipitates are "
        "ferromagnetic at aging temperatures) and Cu-Fe (coherent fcc Fe precipitates transform to bcc alpha-Fe above "
        "a critical size; the field should favor ferromagnetic bcc Fe and shift that size) at 0 T and 9 T, from "
        "rapidly solidified supersaturated atomized powder, measuring number density, size and precipitate crystal "
        "structure; then the Fe-rich kappa phases in nickel-aluminum bronze. The program manager mentioned a new hot "
        "press with a 9 T magnet (about 2000 C, about 1 to 2 inch die) and asked for ideas for it. Please: (1) "
        "summarize experimental work on high-field effects on precipitation, nucleation and polymorph selection in "
        "metals (Fe-C, Fe-Cu, Fe-Ni, Cu-Co, Cu-Fe, Al alloys), including the Japanese (Ohtsuka, Wada and others), "
        "Chinese and ORNL (Ludtka, Kesler) work, with magnitudes; (2) say whether anyone has used a field "
        "specifically to test the driving-force dependence of nucleation theory, or to shift the fcc-to-bcc "
        "transition size of Fe precipitates in Cu; (3) estimate effect sizes for Cu-Co and Cu-Fe at 9 T and 500 to "
        "700 C and whether they would be measurable (number density, onset time, critical size, magnetization); (4) "
        "list facilities with 9 T or stronger furnaces or hot presses (ORNL, NHMFL, Argonne's 9 T press, any Army or "
        "ARL facility); (5) list ARO or ARL funding of magnetic-field processing (for example the ARO-funded 2.5 T "
        "deformation machine at the University of North Texas); (6) rate novelty and risk.",
    },
    {
        "key": "04-impurity-tolerance-across-alloy-families",
        "job": "LITERATURE",
        "query": CONTEXT + "\n\nQuestion to test (idea 4, high risk): impurity tolerance as a design target across "
        "alloy families. Recycled aluminum cannot shed Fe, which forms brittle beta-Al5FeSi plates in castings; "
        "recycled copper alloys carry Fe, Pb and Sn; scrap-derived powder is now being printed. Proposed "
        "material-agnostic question: what decides whether an impurity that is harmful after slow solidification "
        "becomes harmless or useful after rapid solidification (kept in solution, refined, or switched to a "
        "different phase), and can a CALPHAD-plus-kinetics model predict the impurity tolerance limit (mechanical and "
        "corrosion) as a function of cooling rate across alloy families, tested on size-sorted atomized powder and on "
        "laser-melted tracks? Please summarize: (1) rapid-solidification and additive-manufacturing studies of "
        "Fe-bearing Al (scrap-derived laser powder bed fusion powder such as Monti et al. 2025; drop-tube and "
        "atomized Al-Fe and Al-Si-Fe), Cu alloys with impurities, and Mg impurity tolerance limits; (2) whether 'more "
        "cooling eliminates beta' is general, and what is known about phase identity switches (alpha-Al(Fe,Mn)Si "
        "versus beta, metastable Al-Fe phases) with cooling rate; (3) Army or ARL work on scrap-to-powder (Pepi, "
        "Zander and Gillan, JOM 2018) and any ARO funding; (4) what is open and the decisive experiment; (5) novelty.",
    },
    {
        "key": "05-reactive-sintering-of-metals-densify-or-swell",
        "job": "LITERATURE",
        "query": CONTEXT + "\n\nQuestion: reactive sintering of metal powders. What determines whether a reaction "
        "designed into a powder compact densifies it or makes it swell? Cases: gas-metal reactions (nitridation of "
        "Al-Mg in Sercombe and Schaffer, Science 2003; nitriding of steels and Ti), intermetallic formation from "
        "elemental or master-alloy powders (Ni-Al, Ti-Al, Cu-Al, Fe-Al), displacement reactions (Al with CuO, Fe2O3 or "
        "TiO2) and transient liquid phase sintering. Is there a general map (reaction enthalpy, molar volume change, "
        "liquid formation and its solubility, Kirkendall asymmetry, the scale of mixing, heating rate) that predicts "
        "densification versus swelling across systems, and where does it stop? Which of these have been used to make "
        "printable or near-net-shape metal parts (for example reactive additive manufacturing alloys), and what has "
        "ARO funded in this space (for example Manukyan, W911NF-21-1-0045)? What would a decisive, material-agnostic "
        "experiment look like for a lab that can make 100 g batches of custom Al and Cu alloy powders?",
    },
    {
        "key": "06-nickel-aluminum-bronze-rapid-solidification-open-questions",
        "job": "LITERATURE",
        "query": CONTEXT + "\n\nQuestion: in nickel-aluminum bronze (about Cu-9 to 10Al-4 to 5Ni-4 to 5Fe-1Mn, "
        "C95800 and C63000), what microstructures do gas or ultrasonic atomization and laser powder bed fusion or "
        "directed energy deposition produce (beta-prime martensite, retained beta, alpha, kappa I to IV), how do "
        "they decompose on heat treatment, how does that depend on cooling rate, and which questions about phase "
        "transformations in rapidly solidified nickel-aluminum bronze are still open? Include the link to corrosion "
        "(selective phase attack in seawater) and any work that uses nickel-aluminum bronze as a model for "
        "multiphase decomposition generally. List who funds this work (ONR, ARO, others).",
    },
    {
        "key": "07-precedent-droplet-size-sets-aging-path",
        "job": "PRECEDENT",
        "query": "Has anyone measured, at fixed alloy composition, how the cooling rate of atomized powder (for "
        "example different sieve size classes from one atomization run) changes the precipitation or decomposition "
        "sequence and kinetics on subsequent aging or heating?",
    },
    {
        "key": "08-precedent-field-aging-cu-co-cu-fe",
        "job": "PRECEDENT",
        "query": "Has anyone aged a supersaturated Cu-Co or Cu-Fe alloy in a static magnetic field of 5 T or more and "
        "compared precipitate number density, size or crystal structure against a zero-field control?",
    },
]

with open("queries.json", "w") as f:
    json.dump(Q, f, indent=2)
print(len(Q), "queries written")
