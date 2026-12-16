#!/usr/bin/env python3
"""Second Edison wave for private issue 89: deeper checks on the three feedstock pitches
that the first wave and the full-text reading point to.

    python build_queries_wave2.py > queries-wave2.json
    # then submit queries-wave2.json with the source repo's Edison batch script (not in this copy),
    # which writes tasks-wave2.json
"""
import json

from build_queries import LAB, PROGRAM

ASK = (
    "Answer as a critical reviewer would before funding: (1) the strongest prior work, with DOIs, and exactly what "
    "it did and did not show; (2) the physical reasons the idea could fail, with order-of-magnitude estimates where "
    "possible; (3) the competing hypotheses and the single most decisive experiment to separate them, including the "
    "control that removes the trivial explanation; (4) a nine-month labor-only first study with this lab's equipment, "
    "with a go/no-go measurement at month three; (5) what a three-year version would establish that nobody has; "
    "(6) how to state the long-standing challenge in one paragraph for the program manager, with the two or three "
    "citations that prove it is long-standing; (7) groups who would review it critically and any ARO, ARL or other "
    "DoD funding in the area. Cite primary literature with DOIs and mark inference explicitly. "
)

WAVE2 = [
    ("w2-1-nanoparticle-laden-powder-by-ultrasonic-atomization", "LITERATURE_HIGH",
     "Pitch to test: make aluminum (or magnesium) powder that carries a dense, uniform dispersion of ceramic "
     "nanoparticles by ultrasonically atomizing a cavitation-dispersed nanocomposite melt. Motivation: Xiaochun Li's "
     "group showed that high-intensity ultrasonic cavitation de-agglomerates and wets nanoparticles in molten Al and "
     "Mg (Yang and Li 2007, doi:10.1115/1.2714583; Chen et al. 2015, doi:10.1038/nature16445), and Lin et al. 2019 "
     "(doi:10.1038/s41467-019-12047-2) wrote that 'it has been a long-standing problem to produce aluminum matrix "
     "nanocomposites with a high density of dispersed nanoparticles' and that 'it is not feasible to produce "
     "aluminum powders with dense dispersed nanoparticles by gas atomization of bulk AMNCs so far', citing the "
     "viscosity of nanocomposite melts and molten-salt contamination. Gas-atomized Al-Cu-Mg with 7.6 wt% in-situ TiB2 "
     "exists (Chen et al. 2017, doi:10.3390/app7030250). In an ultrasonic atomizer the melt spreads as a thin film on "
     "a sonotrode vibrating at tens of kHz, where inertial cavitation has been imaged (Priyadarshi et al. 2024, "
     "doi:10.1016/j.addma.2024.104033), and each droplet then freezes in flight. Questions: how do nanoparticle "
     "loading and the resulting melt viscosity and yield stress change capillary-wave and cavitation breakup on the "
     "sonotrode (Ohnesorge and related numbers, Lang wavelength), and up to what loading is atomization plausible; "
     "which particle chemistries are stable in molten Al and Mg at atomization temperatures (TiB2, TiC, Al2O3, AlN, "
     "SiC with Al4C3 risk, Y2O3, MgO, MgAl2O4) and which wet; do particles stay dispersed in the film or are they "
     "pushed, expelled to droplet surfaces, or engulfed as a function of droplet size and front velocity (critical "
     "velocity theories, the Xu-Chen-Choi-Li 2012 capture theory); does the dispersion survive laser powder bed "
     "fusion remelting or field-assisted sintering; and is there any prior ultrasonic or centrifugal atomization of "
     "particle-laden melts? "),
    ("w2-2-oxide-and-nitride-skin-as-designed-dispersoid", "LITERATURE_HIGH",
     "Pitch to test: treat the surface film of atomized aluminum powder as a designed reactant rather than a "
     "contaminant. During ultrasonic atomization, control the atmosphere (argon with ppm-to-percent levels of O2, N2, "
     "or both) to grow an oxide, nitride or oxynitride shell of chosen thickness and chemistry on each droplet, then "
     "use reactive consolidation (field-assisted sintering, hot extrusion, laser powder bed fusion, or nitrogen "
     "sintering as in Sercombe and Schaffer, Science 2003, doi:10.1126/science.1086989, where Al reacted with "
     "nitrogen to form a rigid AlN skeleton) to turn shells into a dispersoid network or skeleton. The historical "
     "anchor is sintered aluminum powder (SAP, Irmann 1949 onward), where the native oxide of atomized powder became "
     "the dispersoid and gave creep resistance at 300 to 500 C, plus gas atomization reaction synthesis at Ames "
     "Laboratory. Questions: what controls the thickness, phase (amorphous vs gamma-Al2O3, AlN, MgO or MgAl2O4 when "
     "Mg is present) and continuity of the film on a droplet as a function of cooling rate, droplet size and gas "
     "chemistry; how does the film break up and redistribute during consolidation (prior particle boundaries, "
     "oxide fragments, Campbell bifilms); what dispersoid spacing and volume fraction is achievable and what creep "
     "and high-temperature strength followed in SAP and modern analogs; is Mg- or Li-assisted film disruption or "
     "reactive sintering usable; what is known about nitride formation on Al droplets at 1 atm; and which "
     "measurement (XPS depth profiles, TEM of shells, in-situ heating) decides between the 'film is a defect' and "
     "'film is a resource' views? "),
    ("w2-3-scrap-aluminum-made-printable", "LITERATURE",
     "Pitch to test: turn iron-rich recycled aluminum into printable, strong feedstock by using rapid solidification "
     "in atomization (and remelting in laser powder bed fusion) to change the phase selection, size and morphology of "
     "Fe-rich intermetallics, possibly with Mn, Cr, Ce, Zr or nanoparticle inoculants, so that tramp iron becomes a "
     "dispersion strengthener instead of a source of brittle beta-Al5FeSi needles. Anchors: Raabe et al., Progress in "
     "Materials Science 2022 (doi:10.1016/j.pmatsci.2022.100947); Raabe, Tasan and Olivetti, Nature 2019 "
     "(doi:10.1038/s41586-019-1702-5); 1980s rapid-solidification Al-Fe-V-Si and Al-Fe-Ce alloys. Questions: what "
     "cooling rates and droplet sizes suppress beta in favour of alpha or metastable Al-Fe phases (Al6Fe, Al(m)Fe, "
     "quasicrystals); what Fe and Si levels have been printed crack-free and with what ductility; is there "
     "expeditionary or Army work on scrap-to-powder; and what is the composition window question that is still "
     "open? " ),
]

PRECEDENT2 = [
    ("w2-p5-any-atomization-of-nanocomposite-melts", "PRECEDENT",
     "Has anyone made metal powder containing more than about 5 vol% dispersed ceramic nanoparticles (Al, Mg or Cu "
     "matrix) by atomizing a nanocomposite melt by any method (gas, centrifugal, rotating electrode, ultrasonic, "
     "plasma), and what limited the achievable loading?"),
    ("w2-p6-designed-oxide-shell-as-dispersoid-in-am", "PRECEDENT",
     "Has anyone deliberately controlled the oxide or nitride shell on atomized aluminum powder (by atmosphere during "
     "atomization) and then used it as the dispersoid source in a consolidated part made by additive manufacturing or "
     "field-assisted sintering, in the spirit of sintered aluminum powder (SAP)?"),
]


def main():
    q = [{"key": k, "job": j, "query": t + ASK + PROGRAM + LAB} for k, j, t in WAVE2]
    q += [{"key": k, "job": j, "query": t} for k, j, t in PRECEDENT2]
    print(json.dumps(q, indent=2))


if __name__ == "__main__":
    main()
