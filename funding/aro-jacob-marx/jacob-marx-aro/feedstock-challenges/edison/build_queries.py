#!/usr/bin/env python3
"""Write queries.json for the private issue 89 feedstock grand-challenge Edison batch.

    python build_queries.py > queries.json
    # then submit queries.json with the source repo's Edison batch script (not in this copy),
    # which writes tasks.json

One shared context block (program, what the program manager said, the lab),
then one prompt per long-standing challenge. Two LITERATURE_HIGH tasks are
open-ended; the PRECEDENT tasks are narrow "has anyone done X" checks.
"""
import json

PROGRAM = (
    "Context. This is for white papers to the US Army Research Office program Synthesis and Processing of "
    "Materials (topic ARL-BAA-0013 of DEVCOM ARL BAA W911NF-23-S-0001, program manager Jacob Marx), which funds "
    "6.1 basic research on structural metals, ceramics and composites. Thrust 1, Elucidation of Phase "
    "Transformations: kinetics, new means of encouraging or impairing transformations, routes to phases previously "
    "accessible only via extreme pressures or temperatures. Thrust 2, Advanced Methods for Structural Materials "
    "Processing: new means and forces (ultrasonic arrangement, plasma manipulation and interactions, biological and "
    "novel molecular precursors, electromagnetic field interactions) or further exploring the underlying mechanisms "
    "of existing advanced manufacturing methods. In a one-on-one conversation on 6 Oct 2026 the program manager said "
    "that external-field control of the laser powder bed fusion melt pool sounds like incremental improvement; that "
    "a much bigger hurdle sits on the feedstock side (\"maybe there's a material we can't currently print, how do we "
    "make it printable? ... could we do that for a range of compositions?\"); that he is interested in reactive "
    "sintering type processes, especially for metals; and asked \"what's an overarching, long-standing challenge we "
    "have ... that we could overcome? Because I think that's where you can introduce some risk.\" He wants "
    "fundamental science anchored to such a challenge, and sees self-driving labs only as the tool that enables the "
    "materials science, never as the topic. "
)

LAB = (
    "The proposing lab (Sterling Baird, assistant professor of mechanical engineering at Brigham Young University; "
    "applied physics BS, mechanical engineering MS in hardware prototyping and grain boundary structure-property "
    "science, materials science PhD in AI for materials including microstructure informatics of additively "
    "manufactured aluminum alloys for an industry partner; builds self-driving labs) controls: an AMAZEMET rePowder "
    "ultrasonic atomizer with the induction melting module only (crucible melting up to about 1300 C, so aluminum, "
    "magnesium, copper and other lower-melting alloys; no plasma or arc module, so no steels, titanium, nickel "
    "superalloys or refractory metals for now; roughly 100 g batches under argon or helium; the melt flows onto a "
    "sonotrode plate vibrating at tens of kHz and breaks into droplets that solidify in flight, with droplet size set "
    "mostly by frequency), an Opentrons OT-2 liquid handler, cameras and computer vision, a six-axis robot arm, and "
    "Bayesian optimization software. Laser powder bed fusion is available through a partner. Characterization: SEM, "
    "EBSD, XRD, mechanical testing. The first award would be a nine-month, $60k, labor-only STIR grant with no "
    "capital equipment; a follow-on would be a three-year single-investigator or Early Career award. "
)

PER_TOPIC_ASK = (
    "Please answer in this structure. (1) State the challenge precisely and give its history: when it was first "
    "recognized, the landmark attempts with years, groups and DOIs, so it is clear how long it has been open. "
    "(2) Why it is still open: the fundamental barrier (thermodynamic, kinetic, transport, interfacial, or a "
    "measurement gap), as distinct from cost or engineering inconvenience; what each main approach achieved, with "
    "numbers. (3) What is settled and what is still contested, naming the competing explanations. (4) What a "
    "solution would unlock, including US Army or DoD relevance. (5) Where the feedstock lever sits: what can be done "
    "at the powder, droplet or precursor stage that process tuning downstream cannot do. (6) Two or three concrete, "
    "falsifiable mechanism questions this lab could attack, each with the decisive measurement; a nine-month "
    "labor-only first study using only the equipment listed; a riskier three-year version; and what the "
    "induction-only atomizer can and cannot do for it. (7) The groups working on it now and any visible ARO, ARL, "
    "ONR, AFOSR or DOE funding. (8) The ten most important papers to read in full, with DOIs. Cite primary "
    "literature throughout, give DOIs, and say explicitly when you are inferring rather than citing. If the "
    "challenge is less open than it looks, say so plainly. "
)

TOPICS = [
    ("01-unprintable-alloys",
     "Challenge: the printability gap. Many high-performance alloy classes still cannot be printed crack-free by "
     "fusion additive manufacturing: high-strength aluminum alloys (2xxx, 6xxx, 7xxx), high gamma-prime nickel "
     "superalloys, some tool steels, refractory metals and intermetallics. Feedstock-side fixes exist (for example "
     "Martin et al., Nature 2017, Zr-based nucleant nanoparticles on 7075 powder; Sc/Zr-modified Al; Cu additions "
     "to Ti in Zhang et al., Nature 2019), and solidification-cracking criteria exist (Rappaz-Drezet-Gremaud, Kou "
     "2015, Clyne-Davies), but is there yet a predictive, composition-general theory of printability? What parts of "
     "the hot-cracking, liquation and columnar-to-equiaxed problem remain unsolved at the level of mechanism, and "
     "how far can feedstock design (inoculants, nanoparticles, core-shell or compositionally graded powder "
     "particles, in-situ reactive additions) go where process tuning cannot? Could small droplets with known "
     "cooling rates be used to measure the nucleation and solidification-path quantities these theories need?"),
    ("02-nanoparticle-dispersion-in-melts",
     "Challenge: uniformly dispersing a high volume fraction of ceramic nanoparticles in a metal through the liquid "
     "(metal matrix nanocomposites), which has been pursued since at least the 1990s. Xiaochun Li's group (Wisconsin, "
     "then UCLA) used high-intensity ultrasonic cavitation to de-agglomerate and wet nanoparticles in molten Al and "
     "Mg (for example Yang, Lan and Li, Materials Science and Engineering A 2004; Yang and Li, Journal of "
     "Manufacturing Science and Engineering 2007; Li, Yang and Weiss 2008 on A356; Chen et al., Nature 2015, a dense "
     "uniform dispersion of SiC nanoparticles in magnesium with a self-stabilization theory; Lin et al., Nature "
     "Communications 2019, laser additive manufacturing of aluminum with dispersed nanoparticles; Sokoluk et al., "
     "Nature Communications 2019, nanoparticle-enabled welding of AA7075). Eskin and coworkers established much of "
     "the physics of ultrasonic melt treatment. Please give extra detail on what the Li group's papers actually "
     "showed (experimental setup, ultrasonic power and frequency, particle sizes and loadings, the proposed "
     "cavitation de-agglomeration and wetting mechanism, key micrographs and property gains with numbers, and the "
     "self-stabilization theory's assumptions), because we will build a background slide from it. Then: which parts "
     "of the mechanism are established and which contested (cavitation versus acoustic streaming, the sonocapillary "
     "effect, wetting improvement, oxide film breakup), what still limits volume fraction, uniformity and scale, "
     "and what is open for making nanoparticle-laden powder feedstock for additive manufacturing, including whether "
     "a melt can be atomized while the nanoparticles stay dispersed."),
    ("03-ods-without-mechanical-alloying",
     "Challenge: making oxide-dispersion-strengthened (ODS) alloys without mechanical alloying. Since Benjamin "
     "(1970) the standard route has been ball milling plus hot consolidation, which is slow, costly and "
     "contamination-prone. Liquid and near-liquid routes include gas atomization reaction synthesis (Rieken, "
     "Anderson and coworkers, Ames Laboratory), internal oxidation, direct oxide additions to the melt, and coating "
     "powder with oxide nanoparticles before laser powder bed fusion (Smith et al., Nature 2023, GRX-810). For "
     "aluminum there is the much older sintered aluminum powder (SAP) route where the native oxide of atomized "
     "powder becomes the dispersoid. Why have liquid routes struggled (oxide wetting and flotation, agglomeration, "
     "slag formation, yttrium loss, coarsening during melting), what dispersoid size, spacing and volume fraction "
     "each route reaches, and what remains genuinely open at the mechanism level? How could an ultrasonic "
     "atomizer's 20 kHz melt film (cavitation de-agglomeration) combined with in-flight freezing change the "
     "picture, and what would a fair test look like?"),
    ("04-high-temperature-aluminum",
     "Challenge: aluminum alloys that keep useful strength and creep resistance at 250 to 400 C, an aim since SAP "
     "in the 1950s and the rapid-solidification Al-Fe-V-Si and Al-Fe-Ce alloys of the 1980s, continued in L12 "
     "Al-Zr-Sc-Er alloys (Dunand, Seidman) and recent additively manufactured Al-Ce, Al-Ni, Al-Fe, Al-Zr and "
     "Al-Ce-Mg alloys (for example Plotkowski, Michi, Shyam and coworkers at Oak Ridge; the 2022 International "
     "Materials Reviews article on high-temperature aluminum by additive manufacturing). Why has this resisted "
     "solution for seventy years (solubility and diffusivity of slow diffusers, coarsening, the consolidation step "
     "destroying rapidly solidified structures, ductility)? Which strengthening architectures are now judged most "
     "promising, and what feedstock-stage control (cooling rate, supersaturation, dispersoid seeding, oxide "
     "content) is decisive? This is squarely within the induction-only atomizer's temperature range, so be "
     "specific about experiments it enables."),
    ("05-reactive-synthesis-and-sintering",
     "Challenge: reactive synthesis and reactive sintering of metallic systems: in-situ composites (for example "
     "Al-TiB2, Al-Al3Ti, Al-AlN, Al-TiC), self-propagating high-temperature synthesis, reactive powder blends "
     "(Ni-Al, Ti-Al, Al-Fe), reaction-assisted consolidation, and reactive additive manufacturing where the "
     "reinforcement or the matrix phase forms during the process. Why do reactive routes remain hard to control "
     "(competition between reaction heat release, densification and gas evolution, phase selection and "
     "intermediate phases, unreacted remnants, porosity, scale)? What feedstock architectures (core-shell, layered, "
     "composite droplets, precursor coatings, reactive gas during atomization) have been tried, and what are the "
     "open mechanism questions about reaction pathways and kinetics under rapid heating? Which reactive systems "
     "are accessible below 1300 C melting?"),
    ("06-oxide-films-and-interstitials",
     "Challenge: surface oxide and interstitial contamination of reactive-metal feedstock (Al, Mg, Al-Li, Ti) and "
     "its consequences: oxide films entrained into the melt (the bifilm concept of John Campbell, which remains "
     "debated), hydrogen porosity, prior particle boundaries in solid-state consolidation, oxygen pickup during "
     "powder reuse, and the effect of the oxide skin on melt-pool flow, wetting and spatter. What is known about "
     "the structure, thickness and chemistry of the native oxide on atomized Al and Mg powders and how atomization "
     "conditions set it? Which consequences are established and which contested? Is the oxide skin a defect to be "
     "removed or a resource (a dispersoid source, as in SAP) to be engineered? What open mechanism questions could "
     "be answered by controlling the atmosphere and cooling rate during ultrasonic atomization?"),
    ("07-metastable-structures-through-consolidation",
     "Challenge: retaining rapidly solidified metastable structures (extended solid solubility, quasicrystalline "
     "and amorphous phases, nanoscale dispersoids) in bulk parts. Since Duwez (1960) and the rapid solidification "
     "and powder metallurgy programs of the 1980s, consolidation (extrusion, HIP, field-assisted sintering, cold "
     "spray, severe plastic deformation) has tended to destroy what rapid solidification creates. Why did the "
     "1980s rapid-solidification aluminum alloys not succeed commercially, what has changed since (additive "
     "manufacturing, cold spray, flash and field-assisted sintering), and what is still open about phase selection "
     "as a function of droplet size, undercooling and cooling rate (Perepezko's droplet methods, nucleation "
     "kinetics, competitive growth)? How could size-classified droplets from an ultrasonic atomizer, whose sizes "
     "are narrowly distributed at a given frequency, serve as a calibrated phase-selection instrument, and which "
     "consolidation route best preserves the result?"),
    ("08-composition-space-feedstock-bottleneck",
     "Challenge: the feedstock bottleneck for alloy discovery in additive manufacturing. A new alloy composition "
     "normally needs a gas-atomization run of tens of kilograms and months of lead time, so additive manufacturing "
     "alloy development explores very few compositions. Alternatives include blended elemental powders with "
     "in-situ alloying (chemical inhomogeneity), multi-hopper directed energy deposition gradient libraries, wire "
     "and powder-fed wire-arc deposition, plasma spheroidization, powder coating, and small-batch ultrasonic "
     "atomization. What fundamental questions sit underneath this bottleneck (whether small-batch or in-situ "
     "alloyed material is representative of production feedstock, mixing and homogenization kinetics, how powder "
     "characteristics control printability), and is there a credible route to making printable feedstock across a "
     "composition range quickly enough that composition becomes an experimental variable? Where do closed-loop or "
     "Bayesian experimental designs already appear in feedstock work, and where would they be the instrument for "
     "mechanism rather than optimization?"),
    ("09-particle-solidification-front",
     "Challenge: particle pushing versus engulfment by a solidification front, open since Uhlmann, Chalmers and "
     "Jackson (1964) and treated by Stefanescu, Shangguan, Asthana, Garvin and Udaykumar and others; theories "
     "disagree on the critical front velocity by orders of magnitude, and the nanoparticle regime (Brownian motion, "
     "van der Waals and electrostatic interactions, the Xu, Chen, Choi and Li 2012 capture theory) is poorly "
     "tested in real metals. Why is it still unresolved (interfacial energies at high temperature, premelted "
     "films, in-situ observation in opaque melts), what experiments exist (transparent analogs, X-ray radiography, "
     "Al-SiC, levitation), and how could atomized droplets of different, known sizes and therefore different front "
     "velocities provide a clean test? This matters for oxide dispersion, nanoparticle feedstock and inoculation "
     "in additive manufacturing."),
    ("10-dense-ceramic-and-non-oxide-feedstock",
     "Challenge: additive manufacturing and pressureless processing of dense structural non-oxide ceramics (SiC, "
     "B4C, Si3N4, ultra-high-temperature ceramics) and the feedstock that would make them printable: covalent "
     "ceramics resist densification without additives or pressure, fusion routes crack, preceramic polymer routes "
     "shrink and leave porosity, and laser coupling is poor. What are the long-standing barriers, what has reactive "
     "processing (reaction bonding, reactive melt infiltration, polymer-derived ceramics, in-situ reactions in "
     "metal-ceramic feedstock) achieved, and which open mechanism questions on the feedstock side (precursor "
     "chemistry, particle architecture, sintering aids, field-assisted densification) look most tractable for a "
     "lab with liquid handling, cameras and closed-loop experiment design but no ceramic printer?"),
    ("11-fine-and-cohesive-powders",
     "Challenge: fine and cohesive powder feedstock. Powder bed processes are largely limited to particles above "
     "roughly 15 to 20 micrometres because finer powders are cohesive and do not spread, yet finer powders would "
     "allow thinner layers, finer features and different melt-pool physics; irregular low-cost powders (water "
     "atomized, hydride-dehydride) also spread poorly. Is there a physics-based theory of spreadability and layer "
     "packing (cohesion from van der Waals, capillary and electrostatic forces, satellites, surface oxide and "
     "moisture), and what has been tried (fluidization, vibration, electrostatic and acoustic spreading, surface "
     "modification of powder)? What remains open at the mechanism level and how does the atomization stage set "
     "the surface state that governs cohesion?"),
    ("12-ultrasonic-atomization-open-science",
     "Challenge: the open science of ultrasonic atomization of metals as a feedstock route. Droplet formation is "
     "attributed to Faraday capillary waves (Lang 1962 wavelength scaling), cavitation in the melt film, or both "
     "(a 2024 synchrotron study by Priyadarshi et al. in Additive Manufacturing imaged cavitation; NSF CBET 2534221 "
     "began in 2026 to test the mechanisms). Beyond droplet size: how do melt superheat, viscosity, surface tension "
     "and especially the oxide skin of aluminum change film breakup; how do particle-laden or multiphase melts "
     "(nanocomposite melts, semi-solid slurries, immiscible alloys) atomize; what sets satellite formation, "
     "internal porosity and gas entrapment; how does atmosphere composition change surface chemistry; and what is "
     "known about the thermal history of a droplet falling through still gas? Which of these are long-standing "
     "open questions in atomization science generally (gas, centrifugal, ultrasonic) rather than specific to one "
     "machine?"),
    ("13-impurity-tolerant-and-scrap-feedstock",
     "Challenge: impurity-tolerant alloys and scrap-derived feedstock. Recycled aluminum accumulates iron, silicon, "
     "copper and other tramp elements that form brittle intermetallics (for example beta-Al5FeSi needles), which "
     "has limited recycling for decades (see Raabe et al., Progress in Materials Science 2022, on the science of "
     "dirty alloys). Rapid solidification refines or suppresses these intermetallics, and the US Army has an "
     "interest in expeditionary manufacturing from battlefield or forward-deployed scrap. What is known about how "
     "cooling rate, nanoparticle or inoculant additions, and atomization change the morphology and phase selection "
     "of Fe-rich intermetallics; has scrap-derived powder been made for additive manufacturing or cold spray; and "
     "what are the open mechanism questions about turning impurity elements from defects into strengtheners?"),
]

OPEN_HIGH = (
    "Task: identify the set of long-standing, still-open grand challenges in the synthesis and processing of "
    "structural metals (and secondarily ceramics), with emphasis on the feedstock side (powder, droplets, wire, "
    "molecular or reactive precursors) of additive manufacturing and powder metallurgy. The program manager asked "
    "for an overarching, long-standing challenge where risk is justified, not incremental process improvement. "
    "For each challenge give: (a) a one-sentence statement; (b) when it was first recognized and the landmark "
    "attempts with years, groups and DOIs, so its age is clear; (c) the fundamental barrier that has kept it open "
    "(thermodynamic, kinetic, transport, interfacial, or a measurement gap), as distinct from cost; (d) what is "
    "settled and what is contested; (e) what a solution would unlock, including Army and DoD relevance "
    "(lightweight vehicle and armor structures, high-temperature lightweight alloys, expeditionary manufacturing "
    "from scrap, hypersonics and propulsion); (f) why the feedstock stage is or is not the right lever; (g) one "
    "risky but fundamental three-year research question and a nine-month labor-only first study with this lab's "
    "actual equipment; (h) the decisive measurement. Consider at least: unprintable alloy classes and a general "
    "theory of printability; dispersing nanoparticles and oxides in metals through the liquid; high-temperature "
    "aluminum; retaining rapidly solidified metastable structures through consolidation; particle and "
    "solidification-front interactions; oxide films and interstitials in reactive-metal powders; reactive "
    "synthesis and reactive sintering of metals and in-situ composites; impurity-tolerant alloys and "
    "scrap-derived feedstock; the composition-space bottleneck for additive manufacturing alloy discovery; fine "
    "and cohesive powders; dense non-oxide ceramic feedstock; ambient-pressure routes to phases that normally need "
    "extreme pressure (for example high-nitrogen steels); and any other challenge that experts describe as "
    "long-standing. Then rank the challenges twice: by importance to the field, and by fit to ARL-BAA-0013 and this "
    "lab (including the induction-only temperature limit). Say which ideas program managers have probably seen too "
    "often and which are under-explored. Finish with the 25 most important papers to read in full, with DOIs. "
    "Prefer primary literature and reviews by leading groups, and mark inference explicitly. Program links: "
    "https://arl.devcom.army.mil/collaborate-with-us/opportunity/arl-baa/ and "
    "https://cftste.experience.crmforce.mil/arlext/s/arl-opportunities (topic ARL-BAA-0013). The lab's current "
    "research thrusts: autonomous alloy discovery through additive manufacturing starting with aluminum alloys "
    "made on the ultrasonic atomizer; cost-aware Bayesian optimization over function networks that mirror the "
    "processing chain (thermodynamic calculation, atomize, print, test); cloud-accessible experiment hardware "
    "with camera monitoring; low-cost self-driving lab designs; grain boundary structure-property inference. "
    "More on the PI: the physics degree included condensed-matter work on carbon nanotube and graphene electrodes "
    "and a NASA Langley internship in Raman and FTIR spectroscopy; the MS included building a semi-automated "
    "2500 C ultra-high-purity induction furnace; the PhD (University of Utah, 2023) covered Bayesian optimization, "
    "generative models for crystal structures and an industry contract with Fehrmann Materials on microstructure "
    "informatics and strength-ductility models for additively manufactured aluminum alloys; at the Acceleration "
    "Consortium (University of Toronto, 2023 to 2025) he built a self-driving lab from scratch, wrote the Honegumi "
    "Bayesian optimization script generator and many automation hardware interfaces, and consulted on Meta's Ax. "
)

ROADMAP_HIGH = (
    "Task: find what roadmaps, decadal surveys, agency reports and recent funding calls identify as long-standing "
    "materials synthesis and processing challenges, especially feedstock challenges for metal additive "
    "manufacturing and powder metallurgy, and what the US Army in particular needs. Sources to check include the "
    "National Academies' Frontiers of Materials Research decadal survey (2019) and its reports and workshops on "
    "additive manufacturing and on materials for defense; the America Makes technology roadmap; the NIST "
    "measurement science roadmap for metal additive manufacturing (2013); TMS and ICME roadmaps; DOE and AFRL "
    "additive manufacturing reports; DEVCOM ARL's essential research programs (for example Sciences of Extreme "
    "Materials) and published ARL additive manufacturing and expeditionary manufacturing work; recent MURI "
    "topics on processing; DARPA materials processing programs; and the 2018 Current Opinion in Solid State and "
    "Materials Science review by Anderson, White and Dehoff on feedstock powder processing research needs. For "
    "each challenge give the source, the wording, and whether it has since been solved, partly solved or remains "
    "open, with evidence. Then identify which open challenges fit 6.1 basic research under ARL-BAA-0013 (Synthesis "
    "and Processing of Materials) and which are 6.2 or engineering problems, and list any ARO-funded work on "
    "feedstock, powder synthesis, atomization, reactive sintering, oxide dispersion or nanoparticle-enabled "
    "metals you can find (award numbers from acknowledgments are welcome). "
)

PRECEDENT = [
    ("p1-ultrasonic-atomization-of-nanocomposite-melt",
     "Has anyone produced metal powder by ultrasonic (vibrating sonotrode or vibrating plate) atomization of a melt "
     "that contains dispersed ceramic nanoparticles, i.e. a metal matrix nanocomposite melt such as Al-SiC, "
     "Al-TiB2, Al-TiC, Al-Al2O3 or Mg-SiC, including with an AMAZEMET rePowder? What did they find about whether "
     "the particles stayed dispersed inside the powder?"),
    ("p2-ultrasonic-atomization-ods",
     "Has anyone made oxide-dispersion-strengthened (ODS) alloy powder, or incorporated oxide nanoparticles such as "
     "Y2O3 or Al2O3 into metal powder, by ultrasonic atomization (sonotrode-based, for example the AMAZEMET "
     "rePowder)?"),
    ("p3-scrap-aluminum-ultrasonic-atomization",
     "Has anyone made additive manufacturing or cold spray powder from scrap or recycled aluminum with elevated iron "
     "content by atomization (gas or ultrasonic), and characterized how the Fe-rich intermetallics changed with "
     "cooling rate or particle size?"),
    ("p4-pushing-engulfment-in-droplets",
     "Has anyone measured nanoparticle or ceramic particle pushing versus engulfment by the solidification front as "
     "a function of droplet size or cooling rate in atomized or levitated metal droplets?"),
]


def main():
    q = [{"key": "00-open-feedstock-grand-challenges", "job": "LITERATURE_HIGH",
          "query": OPEN_HIGH + PROGRAM + LAB},
         {"key": "00b-roadmaps-and-army-needs", "job": "LITERATURE_HIGH",
          "query": ROADMAP_HIGH + PROGRAM}]
    q += [{"key": k, "job": "LITERATURE", "query": t + " " + PER_TOPIC_ASK + PROGRAM + LAB} for k, t in TOPICS]
    q += [{"key": k, "job": "PRECEDENT", "query": t} for k, t in PRECEDENT]
    print(json.dumps(q, indent=2))


if __name__ == "__main__":
    main()
