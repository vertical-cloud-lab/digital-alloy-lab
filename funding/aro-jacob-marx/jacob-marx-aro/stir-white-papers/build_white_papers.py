"""Build the ARO STIR white paper (pitch A) and the one-page versions of pitches B and C for private issue 89.

Public copy for DAL (Dec 15, 2026): the contact e-mail, the itemized budget and the journal figure panels
are left out. ``budget()`` returns the rounded total only, and ``figs/`` holds captioned placeholders,
so the documents built here differ from the ones sent.

Each document is written here as structured text, rendered to .docx with python-docx, and converted to
PDF with LibreOffice so the two formats share one layout. The script checks each PDF's page count against
its target (2 pages for pitch A, 1 for B and C) and writes PNG previews of every page to ``previews/``.

    python build_white_papers.py            # everything
    python build_white_papers.py --only a   # one document (a, b or c)
    python build_white_papers.py --slide    # use the Li-group slide itself as Figure 1

Needs python-docx, pymupdf, and ``soffice`` (LibreOffice) on PATH. The body font is Times New Roman;
LibreOffice substitutes the metric-compatible Liberation Serif, so the page breaks match Word's.

Sources for every claim are in ``README.md``.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path

import pymupdf
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).parent
FIGS = HERE / "figs"
PREVIEWS = HERE / "previews"

NAVY = RGBColor(0x00, 0x2E, 0x5D)
MUTED = RGBColor(0x52, 0x60, 0x6D)

PI_LINE = "Submitted by: Sterling G. Baird, Assistant Professor of Mechanical Engineering, Brigham Young University"
TOPIC_LINE = (
    "Research topic: Synthesis and Processing of Materials, **ARL-BAA-0013** (BAA W911NF-23-S-0001) · "
    "TPOC: Dr. Jacob C. Marx, Army Research Office"
)
DATA_RIGHTS = (
    "This white paper contains no proprietary data and no technical data or computer software to be "
    "managed with restrictions."
)


# --------------------------------------------------------------------------------------------- budget


def budget():
    """Public copy: the total only, rounded to the nearest $500 (labor only, F&A included)."""
    return [("Total", "9 months", 60_000)]


# --------------------------------------------------------------------------------------------- content

A_TITLE = "A Designed Particle Inventory in Every Powder Particle: Measuring What a Rapidly Freezing Metal Droplet Captures"

PITCH_A = [
    ("header", [
        TOPIC_LINE,
        PI_LINE,
        "Short-Term Innovative Research (STIR) white paper · 9 months · Estimated cost: $60,000 (labor only, "
        "F&A included) · October 2026",
    ]),
    ("p", "**Objective.** Since sintered aluminum powder in the 1950s and mechanical alloying in 1970, many "
          "high-performance structural alloys have depended on particles built into the powder: nucleants that make "
          "crack-prone alloys printable, reinforcements, and dispersoids. Each success has been engineered for "
          "one alloy, because there is no measured, transferable law for what a freezing liquid captures. We "
          "propose to measure that law where it is most extreme and least explored: in metal droplets that "
          "freeze in milliseconds. The STIR will measure, for ceramic particles of two sizes and two "
          "chemistries in aluminum, the fraction engulfed by the solidification front versus pushed ahead of "
          "it, as a function of droplet size (front speed), and test whether one dimensionless criterion "
          "fitted in Al predicts the outcome in a second matrix (Cu) without refitting."),
    ("p", "**Why it is still open.** A particle meeting a solidification front is engulfed above a critical "
          "front speed and pushed below it (Uhlmann, Chalmers and Jackson 1964). The critical speed depends on "
          "interfacial forces known only to within an order of magnitude. Even the thermodynamic criterion "
          "“can only make qualitative predictions” and applies at best to slow growth (Asthana and Tewari "
          "1993), and the data come from slow, flat fronts. "
          "Xiaochun Li’s group showed that ultrasonic cavitation disperses and wets nanoparticles in molten "
          "Al and Mg (Fig. 1), a line of work ARO has supported (W911NF-14-1-0644), and Agarwal’s ARO award "
          "built processing maps for nanotube-reinforced Al made by ultrasonic cavitation (W911NF-19-1-0097). "
          "Both start from bulk melts, and in a casting the slow front pushes particles to grain boundaries. Turning such melts into powder is the step that fails: “it "
          "is not feasible to produce aluminum powders with dense dispersed nanoparticles by gas atomization” "
          "(Lin et al., *Nat. Commun.* 2019). We know of no atomized Al, Mg or Cu powder verified above about "
          "5 vol% of dispersed nanoparticles (Chen et al. 2017; Xie et al. 2020). The closest attempt "
          "(20 vol% micron SiC, on a rePowder like ours) found about 3.5% SiC in powder sections, "
          "blamed segregation and clogging, and closed no mass balance (Jedynak et al. 2024), so nobody knows "
          "whether the particles were lost in the crucible, on the plate, or rejected by the freezing droplets."),
    ("figure", "li-group-figure.png", 7.0,
     "**Figure 1.** Xiaochun Li’s group. (a) A 3.5 kW niobium probe in a 1.2 kg crucible "
     "of A356 under argon. (b) 30 nm SiC in A356 at 2 wt%; 1.0–1.5 wt% raised the yield strength by "
     "100–135%, but at 2 wt% microclusters remained and the gain fell to about 40%. (c) 14 vol% SiC in "
     "Mg–Zn, concentrated by evaporating metal from a cavitation-dispersed melt (yield strength 710 MPa "
     "after high-pressure torsion). (d) Once wetted, "
     "an energy barrier keeps particle pairs apart. Each was a casting, cooled slowly. In this public "
     "copy each panel is a captioned placeholder: the originals, Yang and Li, *J. Manuf. Sci. Eng.* 129, "
     "497 (2007), Figs. 1 and 2b, and Chen et al., *Nature* 528, 539 (2015), Figs. 1b and 1c, are not "
     "openly licensed."),
    ("p", "**Innovation: the atomizer as a capture instrument.** In our AMAZEMET rePowder the melt flows as a "
          "thin film over a 40 kHz plate, which agitates it (cavitation has been imaged in such films, "
          "Priyadarshi et al. 2024, though this is debated), then breaks into droplets that freeze in flight. "
          "A 100 g pour gives about 10^{8} independent droplets spanning a decade in diameter, and sieving sorts "
          "them into front-speed classes. Our preliminary heat-balance and capture calculation puts the front "
          "speed after recalescence at about 6 mm/s in 20 µm Al droplets and 0.8 mm/s in 200 µm droplets. That "
          "range brackets the critical speed predicted for 0.1 µm alumina (about 4 mm/s, uncertain by ×/÷15). "
          "The Shangguan–Ahuja–Stefanescu model therefore predicts engulfment in the finest sieve class "
          "and pushing in the coarser ones, while a van der Waals force balance (as in Xu, Chen, Choi and Li "
          "2012) predicts engulfment in every class. The sieve classes of a single pour decide between them, "
          "and 2 µm particles, engulfed in every class by both models, are the internal control. We found no "
          "prior measurement of engulfed fraction against droplet size with a closed mass balance."),
    ("p", "**Approach.** All work uses equipment under BYU’s direct control: the rePowder (induction "
          "melting to 1300 °C under argon, O_{2} monitored in ppm), sieves, and BYU’s electron microscopy "
          "(SEM/EDS/EBSD, FIB, TEM) and ICP facilities."),
    ("bullets", [
        "**Melts.** Aluminum carrying (i) in-situ TiB_{2} from a commercial Al–Ti–B master alloy, "
        "already wetted and a known nucleant, and (ii) 0.1 µm and 2 µm α-alumina added as pressed "
        "Al/Al_{2}O_{3} pellets; a particle-free melt is the control. Loadings of 1–5 vol% stay near the "
        "single-particle limit the theories assume; a 10–20 vol% arm finds where viscosity stops atomization.",
        "**Measurements on every pour.** A full mass balance (charge, crucible residue, plate deposit, chamber "
        "fines, four sieve bins); particle content of each bin by matrix dissolution and ICP; and particle "
        "position in at least 200 sectioned powder particles per bin by automated SEM/EDS: spread through the "
        "section (engulfed), gathered where the droplet froze last (pushed), or on the surface (rejected). "
        "Cell or dendrite spacing calibrates each bin’s cooling rate.",
        "**Closed loop.** After each pour a Gaussian-process classifier of particle fate against front-speed "
        "ratio, particle size and loading picks the next melt where the capture boundary is least certain, "
        "locating the transition in about 20 pours instead of a grid.",
        "**Transfer test (months 7–9).** Fit the one unknown interfacial parameter on Al, then predict "
        "without refitting where the same alumina particles end up in Cu, atomized at about 1200 °C. The two "
        "models weight conductivity mismatch and van der Waals attraction differently, so Cu separates them.",
    ]),
    ("p", "**Month-3 go/no-go.** On three replicate 100 g pours of Al with in-situ TiB_{2}: (1) the boron "
          "mass balance (TiB_{2} carries all of it) closes to within ±10%; (2) at least half of the charged "
          "particles report to the powder (the Jedynak trial kept about 3.5 of 20 vol%); and (3) particle "
          "position is resolved in each sieve bin to ±10% at 95% confidence. **Go:** the size series, the "
          "alumina pair and the Cu test proceed. **No-go,** reported to ARO at month 3: no new chemistries, "
          "and months 4–9 use the same mass balance to find where the particles are lost (crucible, plate "
          "film or flight), the first measured loss budget for this process."),
    ("p", "**Schedule and deliverables.** Months 1–3: baseline and TiB_{2} pours, mass-balance protocol, "
          "gate. Months 4–6: alumina at two sizes, four size classes each, closed-loop placement of the "
          "boundary. Months 7–9: model discrimination, Cu transfer test, loading arm. Deliverables: a "
          "measured capture map with uncertainties; which classic model, if either, predicts it, with the "
          "fitted interfacial parameter; the loading limit of ultrasonic atomization; open data and code; and "
          "an Early Career Program proposal that tests the law at melt-pool front speeds in printed and "
          "consolidated parts."),
    ("p", "**Army relevance.** A transferable capture law would let feedstock for printable high-strength "
          "aluminum, metal-matrix nanocomposites and dispersion-strengthened alloys be designed rather than "
          "found one alloy at a time (the Zr-based nucleants that made 7075 printable were found by screening "
          "thousands of candidates; Martin et al., *Nature* 2017). Lightweight printable metals and small-batch feedstock made at the point of "
          "need serve Army platforms. The work spans thrust 2 (an ultrasonic processing force arranging "
          "particles) and thrust 1 (capture under rapid solidification)."),
    ("budget", "**Cost estimate** (labor only: the PI and one graduate and one undergraduate research assistant, F&A "
               "included; no equipment, materials, travel or tuition requested; total rounded to the nearest $500)."),
    ("p", "**PI qualifications.** Sterling G. Baird (Assistant Professor of Mechanical Engineering, BYU, since "
          "December 2025) directs the Vertical Cloud Lab for autonomous alloy discovery. B.S. Applied Physics (BYU, 2018); M.S. Mechanical Engineering (BYU, "
          "2021; grain boundary structure–property models); Ph.D. Materials Science and Engineering (Utah, "
          "2023; Bayesian optimization, self-driving labs, and aluminum microstructure informatics for "
          "Fehrmann Materials). At the Acceleration Consortium (Toronto, 2023–2025) he built a $600k "
          "self-driving laboratory, developed the Honegumi Bayesian-optimization tool, and consulted on "
          "Meta’s Ax Platform."),
    ("small", DATA_RIGHTS),
]

B_TITLE = "The Powder’s Skin as a Designed Reactant: Setting the Oxide or Nitride Film on Aluminum Powder During Atomization"

PITCH_B = [
    ("header", [
        TOPIC_LINE,
        PI_LINE,
        "Short-Term Innovative Research (STIR) concept · 9 months · Estimated cost: $60,000 (labor only, "
        "F&A included) · October 2026",
    ]),
    ("p", "**Question.** Every aluminum powder particle carries an oxide film a few nanometers thick. In "
          "sintered aluminum powder (SAP, 1950s) and extruded powder alloys that film becomes the strengthening "
          "dispersion; in castings and laser powder bed fusion it is treated as a defect; in reactive processing "
          "magnesium scavenges it so that nitrogen can turn the aluminum into an AlN skeleton (Sercombe and "
          "Schaffer, *Science* 2003). Can the "
          "atmosphere and thermal history of a freezing droplet choose the chemistry, thickness and continuity "
          "of that film, and does a designed film convert into a predictable dispersoid network on "
          "consolidation?"),
    ("p", "**Why it is open.** No rule links the skin to its fate across alloys. The full chain, an "
          "atmosphere-set shell on atomized Al turned into shell-derived dispersoids in a consolidated part, "
          "has not been shown: gas atomization reaction synthesis grew shells on Fe-based powder (Rieken et "
          "al. 2011), US 9,551,048 redistributed native Al skins by extrusion, and EP 3565681 B1 claims O- or "
          "N-rich shells grown during atomization, with stainless-steel examples. The risk that could sink the "
          "idea is known too: atmosphere barely changes the oxygen content of Al powder, which tracks particle "
          "size (US 9,551,048), and ppm-level O_{2} grows only 2–5 nm of oxide in flight, so a designed "
          "shell needs percent-level O_{2}, or N_{2} with traces of O_{2}."),
    ("p", "**Approach and decisive test.** Atomize one Al alloy in three atmospheres (high-purity Ar; "
          "Ar + 0.5% O_{2}; Ar + N_{2} with trace O_{2}) and compare matched sieve fractions: film thickness, "
          "chemistry and continuity (TEM/EELS on FIB sections) and O and N contents. Consolidate all three by "
          "one route (pressureless reactive sintering in N_{2}, after Sercombe and Schaffer) and measure the "
          "interparticle bond fraction, where the oxide ends up and in which phase, hardness, and 300 °C "
          "indentation creep. The tension to resolve: a continuous shell gives more dispersoid but weaker "
          "bonds between particles."),
    ("p", "**Month-3 go/no-go.** Go if at least two atmospheres give films that differ in thickness, chemistry "
          "or continuity by more than twice the pour-to-pour scatter at matched particle size. No-go: grow the "
          "films after atomization instead (controlled oxidation or nitridation of sieved powder in a furnace) "
          "and keep the consolidation question, which still measures the skin-to-outcome rule."),
    ("p", "**Risks and prerequisites.** AMAZEMET has not cleared reactive gases for this machine, and oxygen "
          "would also oxidize the molybdenum plate. Nanometer films need TEM and XPS. The amorphous-to-γ "
          "alumina transition (2.4 to 3.66 g/cm^{3}) cracks the shell, and Mg turns alumina into spinel; both "
          "belong to the rule being measured."),
    ("p", "**Fit and cost.** It takes up the reactive sintering of metals raised in our October 6 conversation, "
          "in thrust 1 (phases formed at 1 atm, kinetics) and thrust 2 (processing forces). The $60,000 is labor "
          "only (the PI and one graduate and one undergraduate research assistant), F&A included. "
          "AMAZEMET’s clearance for these gases would be secured before "
          "award."),
    ("p", "**Deliverables.** Whether, and how far, atmosphere sets the skin of Al powder at matched size; a "
          "skin-to-outcome map (film state against bond fraction, dispersoid phase and hardness after one "
          "consolidation route); and an Early Career Program proposal that extends the rule across alloys "
          "and consolidation routes."),
    ("small", DATA_RIGHTS),
]

C_TITLE = "Tramp Iron as a Strengthener in Scrap Aluminum: Does Droplet Size Switch Which Iron Phase Forms, and Does the Choice Survive?"

PITCH_C = [
    ("header", [
        TOPIC_LINE,
        PI_LINE,
        "Short-Term Innovative Research (STIR) concept · 9 months · Estimated cost: $60,000 (labor only, "
        "F&A included) · October 2026",
    ]),
    ("p", "**Question.** Iron is the impurity recycled aluminum cannot shed. In castings it forms brittle "
          "β-Al_{5}FeSi plates, so scrap is diluted with primary metal (Raabe, Tasan and Olivetti, *Nature* "
          "2019). Rapid solidification refines Fe-bearing phases, but “more cooling eliminates β” is "
          "not a general law. At fixed Fe, Si and Mn, does droplet size switch which Fe phase forms (its "
          "identity, not just its size), and does that choice survive a second solidification or "
          "consolidation?"),
    ("p", "**Why it is open.** Atomized Al–Fe has been studied by size (Juarez-Islas, Zhou and Lavernia "
          "1999), drop tubes report a change in constitution with droplet size, and scrap-derived powder has "
          "been printed (Monti et al. 2025). But phase selection is calibrated one alloy at a time and has not "
          "been followed through a second solidification. CALPHAD puts the stable and metastable Al–Fe "
          "eutectics 1.6 K apart (our preliminary pycalphad run), so the outcome is set by kinetics. ARL has "
          "already evaluated scrap-to-powder in a containerized foundry (Pepi, Zander and Gillan, *JOM* 2018); "
          "the open part is the phase engineering."),
    ("p", "**Approach and decisive test.** Scrap-representative Al–Si–Fe melts at fixed Fe "
          "(0.5–1.5 wt%), with Mn as the positive control (it favors compact α-Al(Fe,Mn)Si) and Sr as "
          "the negative control. Each 100 g pour is sieved into size classes, with cooling rate calibrated "
          "from cell or dendrite spacing; phase identity per class by XRD, EBSD/EDS and TEM, against CALPHAD and Scheil "
          "predictions that include metastable phases. A closed loop picks the next composition where the "
          "phase boundary is least certain. Memory test (split melt): atomize half of one melt, anneal the "
          "other half’s powder so its Fe phases coarsen, match sieve cut, oxygen and surface, and "
          "remelt both the same way (laser tracks or printed coupons). If the parts differ, the powder carries a memory; if not, the second "
          "solidification resets it. Either outcome is a result."),
    ("p", "**Month-3 go/no-go.** Go if, at fixed Fe, Si and Mn, the size classes (keeping the coarse tail) "
          "show a change in Fe-phase identity, with the Mn and Sr controls behaving as expected. Our heat "
          "balance puts the binary Al–Fe change seen in drop tubes at about 210–300 µm on the rePowder, "
          "so most sieve classes may fall on one side of it. If no switch appears between 20 and 300 µm, move "
          "to the Mn/Fe ratio at which CALPHAD places the switch inside that window."),
    ("p", "**Risks.** It reads as applied unless framed as phase selection. Printed Al–Si can crack even "
          "above 99% density (Hyer et al. 2021). The remelting half of the memory test needs a laser system "
          "under BYU’s control; otherwise it moves to the follow-on."),
    ("p", "**Fit and cost.** Thrust 1 (phase selection and its kinetics), with an Army payoff in expeditionary "
          "manufacturing from scrap. The $60,000 is labor only (the PI and one graduate and one "
          "undergraduate research assistant), F&A included."),
    ("p", "**Deliverables.** A size-resolved Fe-phase selection map for scrap-representative Al–Si–Fe(–Mn) "
          "with calibrated cooling rates; a blind test of CALPHAD-plus-kinetics predictions against it; the "
          "split-melt answer on whether the powder’s phase memory survives remelting, if a BYU laser system "
          "is available; and an Early Career Program proposal that carries the map through printing."),
    ("small", DATA_RIGHTS),
]

DOCS = {
    "a": ("pitch-a-stir-white-paper", A_TITLE, PITCH_A, 2, "STIR white paper"),
    "b": ("pitch-b-oxide-skin-one-page", B_TITLE, PITCH_B, 1, "STIR concept"),
    "c": ("pitch-c-scrap-aluminum-one-page", C_TITLE, PITCH_C, 1, "STIR concept"),
}


# --------------------------------------------------------------------------------------------- rendering

TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\})")


def add_runs(par, text, size=None, color=None):
    """Add text to a paragraph, honoring **bold**, *italic*, _{sub} and ^{sup}."""
    for piece in TOKEN.split(text):
        if not piece:
            continue
        run_text, style = piece, None
        if piece.startswith("**") and piece.endswith("**"):
            run_text, style = piece[2:-2], "b"
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            run_text, style = piece[1:-1], "i"
        elif piece.startswith("_{"):
            run_text, style = piece[2:-1], "sub"
        elif piece.startswith("^{"):
            run_text, style = piece[2:-1], "sup"
        if style == "b" and TOKEN.search(run_text):  # bold text containing sub/superscripts
            for inner in TOKEN.split(run_text):
                if inner:
                    _run(par, inner, size, color, bold=True)
            continue
        _run(par, run_text, size, color, style=style)


def _run(par, text, size, color, style=None, bold=False):
    if text.startswith("_{"):
        text, style = text[2:-1], "sub"
    elif text.startswith("^{"):
        text, style = text[2:-1], "sup"
    r = par.add_run(text)
    r.bold = bold or style == "b"
    r.italic = style == "i"
    r.font.subscript = style == "sub"
    r.font.superscript = style == "sup"
    if size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return r


def para(doc, text="", size=None, color=None, after=3, before=0, align=None, keep_next=False, indent=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing = 1.0
    if align:
        p.alignment = align
    if keep_next:
        pf.keep_with_next = True
    if indent is not None:
        pf.left_indent = Inches(indent)
    if text:
        add_runs(p, text, size, color)
    return p


def field(par, instr, size):
    """Insert a simple Word field (PAGE, NUMPAGES) into a paragraph."""
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instr)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    par._p.append(fld)


def set_cell_border(cell, **edges):
    tcpr = cell._tc.get_or_add_tcPr()
    borders = tcpr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcpr.append(borders)
    for edge, val in edges.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), "6")
        el.set(qn("w:color"), "808080")
        borders.append(el)


def budget_table(doc, caption):
    para(doc, caption, after=1, keep_next=True)
    rows = budget()
    table = doc.add_table(rows=len(rows), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [Inches(3.7), Inches(2.2), Inches(1.0)]
    for i, (item, effort, cost) in enumerate(rows):
        bold = item in ("Total direct cost (labor only)", "Total")
        for j, txt in enumerate((item, effort, f"${cost:,}")):
            cell = table.rows[i].cells[j]
            cell.width = widths[j]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if j == 2:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = p.add_run(txt)
            r.font.size = Pt(9.5)
            r.bold = bold
            if i in (0, len(rows) - 1):
                set_cell_border(cell, **{"top" if i == 0 else "bottom": "single"})
            if item.startswith("Total direct") or item == "Total":
                set_cell_border(cell, top="single")
    grid = table._tbl.tblGrid
    for col, w in zip(grid.findall(qn("w:gridCol")), widths):
        col.set(qn("w:w"), str(int(w.inches * 1440)))
    for col, w in zip(table.columns, widths):
        col.width = w


def build(key, use_slide=False):
    stem, title, blocks, target_pages, footer_label = DOCS[key]
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Inches(0.75))
    sec.top_margin, sec.bottom_margin = Inches(0.6), Inches(0.6)
    sec.footer_distance = Inches(0.3)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(11)
    # Footer: label and page x of y
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run(f"S. G. Baird, BYU · {footer_label} · ARL-BAA-0013 · page ")
    r.font.size, r.font.color.rgb = Pt(8.5), MUTED
    field(fp, "PAGE", 8.5)
    r = fp.add_run(" of ")
    r.font.size, r.font.color.rgb = Pt(8.5), MUTED
    field(fp, "NUMPAGES", 8.5)

    para(doc, f"**{title}**", size=13.5, color=NAVY, after=3)
    spacer = False
    for block in blocks:
        kind = block[0]
        if kind == "header":
            lines = block[1]
            for i, line in enumerate(lines):
                para(doc, line, size=9, color=MUTED, after=(5 if i == len(lines) - 1 else 0))
        elif kind == "p":
            para(doc, block[1], after=3, before=(4 if spacer else 0))
            spacer = False
        elif kind == "bullets":
            for item in block[1]:
                p = para(doc, "", after=2, indent=0.22)
                p.paragraph_format.first_line_indent = Inches(-0.14)
                add_runs(p, "• " + item)
            doc.paragraphs[-1].paragraph_format.space_after = Pt(4)
        elif kind == "figure":
            name, width, caption = block[1], block[2], block[3]
            path = FIGS / ("li-group-ultrasonic-dispersion-background.png" if use_slide else name)
            p = para(doc, after=1, align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
            p.add_run().add_picture(str(path), width=Inches(width))
            para(doc, caption, size=9, after=5)
        elif kind == "budget":
            budget_table(doc, block[1])
            spacer = True
        elif kind == "small":
            para(doc, block[1], size=8.5, color=MUTED, after=0, before=2)
    out = HERE / f"{stem}.docx"
    doc.save(out)
    return out, target_pages


def to_pdf(docx_path):
    subprocess.run(
        ["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(docx_path)],
        check=True,
        capture_output=True,
    )
    return docx_path.with_suffix(".pdf")


def previews(pdf_path):
    PREVIEWS.mkdir(exist_ok=True)
    for old in PREVIEWS.glob(f"{pdf_path.stem}-p*.png"):
        old.unlink()
    doc = pymupdf.open(pdf_path)
    for i, page in enumerate(doc):
        page.get_pixmap(dpi=110).save(PREVIEWS / f"{pdf_path.stem}-p{i + 1}.png")
    return len(doc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=sorted(DOCS))
    ap.add_argument("--slide", action="store_true", help="use the Li-group slide itself as Figure 1")
    args = ap.parse_args()
    if not shutil.which("soffice"):
        raise SystemExit("soffice (LibreOffice) is required for the PDF step")
    for row in budget():
        print(f"  {row[0]:<62} {row[1]:<36} ${row[2]:>7,}")
    ok = True
    for key in [args.only] if args.only else sorted(DOCS):
        docx_path, target = build(key, use_slide=args.slide)
        pdf = to_pdf(docx_path)
        n = previews(pdf)
        flag = "OK" if n == target else f"WRONG (target {target})"
        ok &= n == target
        print(f"{pdf.name}: {n} page(s) {flag}")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
