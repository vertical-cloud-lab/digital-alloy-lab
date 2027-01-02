#!/usr/bin/env python3
"""Build the Dec 2026 research-menu deck for Jacob Marx (ARO 0013): 6 slides, 16:9.

Style (Doumont): one message per slide, stated as a full-sentence title; minimal text; real lab
images where they exist. Titles 32 pt, all other text box text 24 pt or larger. Labels inside the
figures are 15-19 pt and are part of the figures.

Inputs
  figs/fig_idea*.png        drawn by make_figures.py (schematics and one calculation)
  DAL images (read-only clone of vertical-cloud-lab/digital-alloy-lab, see figs/README.md):
    --jars      k7m2q9 sieved-jars photo
    --sem       sem_2548x_particle.png (0.0531 um/px)
    --composite cu_prelim.pdf (the Oct 27 run composite)

    /tmp/deckvenv/bin/python make_deck.py --jars J --sem S --composite C
writes ../baird-aro-research-menu-2026-12.pptx and the processed images in figs/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import fitz  # pymupdf
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
FIGS = HERE / "figs"
OUT = HERE.parent / "baird-aro-research-menu-2026-12.pptx"

INK = RGBColor(0x19, 0x19, 0x19)
INK2 = RGBColor(0x66, 0x66, 0x66)
CARD = RGBColor(0xF4, 0xF4, 0xF4)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
ORANGE = RGBColor(0xF4, 0x72, 0x30)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Arial"  # metric-compatible with Liberation Sans, which renders the previews

TITLE_PT, BODY_PT = 32, 24


# ------------------------------------------------------------------------------------------------
# image preparation (real lab images; nothing is altered except crop, resize and a scale bar)
# ------------------------------------------------------------------------------------------------
def prep_images(jars: Path, sem: Path, composite: Path) -> dict[str, Path]:
    out = {}
    im = Image.open(jars).convert("RGB")
    W, H = im.size  # 1000 x 750: fine cut (left), 64-250 um cut (middle), coarse flakes (right)
    box = (int(0.03 * W), int(0.19 * H), int(0.655 * W), int(0.775 * H))
    im.crop(box).save(FIGS / "real_k7m2q9_two_cuts.jpg", quality=88)
    out["jars"] = FIGS / "real_k7m2q9_two_cuts.jpg"

    im = Image.open(sem).convert("RGB")  # 1700 x 1700 at 0.0531 um/px
    um_per_px = 0.0531
    d = ImageDraw.Draw(im)
    bar_px = round(20 / um_per_px)
    x1, y1 = im.width - 90, im.height - 110
    x0 = x1 - bar_px
    d.rectangle([x0 - 4, y1 - 4, x1 + 4, y1 + 26], fill=(0, 0, 0))
    d.rectangle([x0, y1, x1, y1 + 22], fill=(255, 255, 255))
    font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 84)
    tw = d.textlength("20 µm", font=font)
    d.text(((x0 + x1) / 2 - tw / 2, y1 - 110), "20 µm", font=font, fill=(255, 255, 255),
           stroke_width=4, stroke_fill=(0, 0, 0))
    im.resize((1000, 1000), Image.LANCZOS).save(FIGS / "real_k7m2q9_particle_sem.jpg", quality=88)
    out["sem"] = FIGS / "real_k7m2q9_particle_sem.jpg"

    doc = fitz.open(composite)
    page = doc[0]
    zoom = 2600 / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(
        FIGS / "real_k7m2q9_run_composite.jpg", quality=86)
    out["composite"] = FIGS / "real_k7m2q9_run_composite.jpg"
    return out


# ------------------------------------------------------------------------------------------------
# slide helpers
# ------------------------------------------------------------------------------------------------
def textbox(slide, x, y, w, h, paras, size=BODY_PT, color=INK, bold=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, space_after=8):
    """paras: list of str or (str, dict(bold=, color=, size=))"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, p in enumerate(paras):
        text, opt = (p, {}) if isinstance(p, str) else p
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.space_after = Pt(space_after)
        run = para.add_run()
        run.text = text
        f = run.font
        f.name = FONT
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = opt.get("color", color)
    return tb


def title(slide, text):
    textbox(slide, 0.5, 0.3, 12.33, 1.3, [text], size=TITLE_PT, bold=True, anchor=MSO_ANCHOR.TOP,
            space_after=0)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def picture(slide, path, x, y, w=None, h=None):
    kw = {}
    if w is not None:
        kw["width"] = Inches(w)
    if h is not None:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


# ------------------------------------------------------------------------------------------------
# slides
# ------------------------------------------------------------------------------------------------
def build(imgs: dict[str, Path]) -> Presentation:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1. the menu ----------------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    title(s, "Four mechanism questions, each mapped across alloy families, with powder as the tool")
    cards = [
        ("1", "Does the state a droplet froze into pick the path it takes on reheating?",
         "Core · Early Career Program", BLUE),
        ("2", "Which fate does a powder’s oxide skin take, and why?",
         "Core · single investigator", BLUE),
        ("3", "Can a magnetic field count the atoms in a critical nucleus?",
         "High risk · the 9 T hot press", ORANGE),
        ("4", "Can freezing fast enough make scrap-grade metal printable?",
         "High risk · STIR", ORANGE),
    ]
    for i, (num, q, tag, col) in enumerate(cards):
        x = 0.5 + (i % 2) * 6.27
        y = 1.75 + (i // 2) * 2.5
        card = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(6.06),
                                  Inches(2.3))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD
        card.line.fill.background()
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.12), Inches(2.3))
        bar.fill.solid()
        bar.fill.fore_color.rgb = col
        bar.line.fill.background()
        textbox(s, x + 0.3, y + 0.15, 0.6, 0.6, [num], size=32, bold=True, color=INK)
        textbox(s, x + 0.85, y + 0.17, 5.05, 1.35, [q], size=BODY_PT, bold=True)
        textbox(s, x + 0.85, y + 1.62, 5.05, 0.5, [tag], size=BODY_PT, color=INK2)
    textbox(s, 0.5, 6.78, 12.33, 0.5,
            ["Sterling Baird, BYU Mechanical Engineering · December 2026"], size=BODY_PT,
            color=INK2)
    notes(s, NOTES[0])

    # 2. idea 1 ------------------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    title(s, "How fast a droplet froze may decide which phases form when the alloy is reheated")
    picture(s, FIGS / "fig_idea1_ccurves.png", 0.4, 1.72, w=7.6)
    picture(s, imgs["jars"], 8.45, 1.8, w=4.4)
    textbox(s, 8.45, 4.95, 2.2, 0.5, ["< 63 µm"], align=PP_ALIGN.CENTER)
    textbox(s, 10.65, 4.95, 2.2, 0.5, ["64–250 µm"], align=PP_ALIGN.CENTER)
    textbox(s, 8.45, 5.55, 4.5, 1.6,
            ["Same bronze, two starting states. Test bronze and an aluminum alloy against one "
             "kinetic model."], size=BODY_PT)
    notes(s, NOTES[1])

    # 3. idea 2 ------------------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    title(s, "Two ratios may predict whether a powder’s oxide skin dissolves, breaks up, "
             "reacts or persists")
    picture(s, FIGS / "fig_idea2_fatemap.png", 0.4, 1.72, w=7.6)
    picture(s, imgs["sem"], 9.15, 1.8, w=3.0)
    textbox(s, 8.45, 4.85, 4.5, 0.9, ["Bronze particle: a patchy skin, not yet identified."],
            color=INK2)
    textbox(s, 8.45, 5.75, 4.5, 1.5,
            ["Test: Al, bronze and Cu powders through five routes, then the boundaries by TEM."])
    notes(s, NOTES[2])

    # 4. idea 3 ------------------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    title(s, "A field speeds nucleation more for larger nuclei, so a field sweep can count the "
             "atoms in a nucleus")
    picture(s, FIGS / "fig_idea3_field.png", 0.4, 1.72, w=7.6)
    textbox(s, 8.45, 1.85, 4.5, 5.3, [
        "Cu–Co: cobalt nuclei are magnetic at 600 °C.",
        "Control, Cu–Fe: fcc iron nuclei are not, so a change there points to transport.",
        "Uses the 9\u00a0T hot press you mentioned, with no load.",
        ("Field aging is not new; counting with it is.", dict(color=INK2)),
    ], space_after=18)
    notes(s, NOTES[3])

    # 5. idea 4 ------------------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    title(s, "Freezing fast enough may keep the iron in scrap aluminum harmless, so scrap-grade "
             "powder prints")
    picture(s, FIGS / "fig_idea4_tolerance.png", 0.4, 1.72, w=7.6)
    textbox(s, 8.45, 1.85, 4.5, 5.3, [
        "Map iron tolerance against cooling rate, with and without Mn.",
        "Sieve cuts and laser tracks on 6063 with 0.2–2 wt % Fe; CALPHAD for the boundaries.",
        ("Runs on BYU equipment alone, so it fits a STIR.", dict(color=INK2)),
    ], space_after=18)
    notes(s, NOTES[4])

    # 6. the instrument ----------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    title(s, "The samples already exist: one run with no tuning turned a kilogram of bronze into "
             "round powder")
    picture(s, imgs["composite"], 0.45, 1.75, w=12.43)
    textbox(s, 0.45, 6.5, 12.43, 0.6,
            ["Oct 27 run: 1.08 kg charge · ~91 % under 250 µm · 89 % with aspect ratio ≥\u00a00.9"],
            color=INK2)
    notes(s, NOTES[5])
    return prs


NOTES = [
    # 1
    "A research menu, as you suggested on Oct 6. Each idea asks a mechanism question across at least "
    "two alloy families and uses the lab's ultrasonic atomizer as an instrument (sieve cuts of one run "
    "are samples that froze at different rates), not as the product. Ideas 1 and 2 sit in thrust 1 "
    "(phase transformations; interactions during processing). Ideas 3 and 4 are the higher-risk pair. "
    "Award types are suggestions: Early Career (up to $120k a year for 3 years), single investigator, "
    "or STIR (up to $60k, 9 months, BYU facilities only).",
    # 2
    "Question: when does the metastable state that rapid solidification leaves behind (retained beta "
    "prime martensite in nickel-aluminum bronze; Fe and Zr supersaturation in aluminum) decide the "
    "decomposition path on reheating, and can one kinetic framework, started from the measured state "
    "rather than the nominal composition, predict it in both families? Prior work: alloy-by-alloy "
    "(AlSi10Mg, maraging steel, IN718, LPBF NAB); sieve fractions used as starting states for one alloy "
    "(duplex steel, Kateusz 2023; CuCr, Correia 1997; Al-Cr, Adkins 1989). CALPHAD-Scheil printability "
    "frameworks stop at solidification; precipitation models (KWN) cannot treat the eutectoid and "
    "martensitic reactions where the starting state matters most. Counterexample to test against: "
    "M789 steel ages the same from as-built and solutionized states (Morri 2023). Theory: when the "
    "starting state should matter (competing reactions). Simulation: CALPHAD kinetics and phase field "
    "on BYU's supercomputer. Experiment: DSC and interrupted aging of each cut; microscopy and XRD. "
    "Cooling rates are from the lab's droplet model (simulation): about 4e4 to 4e5 K/s for 20-63 um "
    "and 3e3 to 4e4 K/s for 64-250 um bronze droplets. Preliminary (DAL issue 456, figure B): the model "
    "puts the bronze lot's D10-D90 (35-72 um) at 4e4 to 1e5 K/s, 40-100 times the ~1e3 K/s above which "
    "nickel-aluminum bronze keeps beta prime martensite (literature), while equilibrium CALPHAD predicts "
    "alpha + kappa. No phase has been measured yet: XRD of the sieve cuts comes first. Composition "
    "matters as much as size: within C63000's specification the Scheil alpha fraction runs from 0 to 0.3, "
    "mostly with Al (DAL figure S1, simulation), so cuts of one melt are the clean comparison and each lot "
    "needs bulk chemistry.",
    # 3
    "Question: what decides the fate of the native oxide film on metal powder during consolidation "
    "(dissolve, break up into dispersoids, react into a new phase, or persist as a weak prior-particle "
    "boundary), and do two ratios predict it across metals and routes: contact strain over the "
    "strain the film survives, and time at temperature over the time to dissolve or react the film? "
    "Prior work maps one fate in one system: oxide percolation in cold spray (2026 preprint), jetting "
    "and oxide delamination (Hassani-Gangaraj and Schuh), nitridation of Al powder in N2 (Sercombe and "
    "Schaffer), oxide-decorated boundaries in HIPed superalloys. No cross-system fate map exists "
    "(Edison check). Systems: Al (alumina), bronze (mixed film), Cu (Cu2O, reducible). Routes: hot "
    "press, extrusion, sintering in N2, HIP, cold spray (collaborator). Theory: fracture mechanics of "
    "thin films and dissolution kinetics. Simulation: CALPHAD for which reaction is allowed. "
    "Experiment: TEM of prior-particle boundaries. This is also the reactive-sintering direction you "
    "mentioned. Preliminary (DAL issue 456, figures B and C): the bronze particle carries a bright, patchy "
    "surface layer, not yet identified (oxide or condensate). In two of the four runs where chamber O2 "
    "was also read during the pour, it rose 7-10 times (bronze: 24 to 240 ppm), so the skin is set in "
    "flight and the run logs under-record it. Powder oxygen by sieve cut (inert gas fusion) is next.",
    # 4
    "Question: can the field dependence of the nucleation rate measure the size of the critical "
    "nucleus? For a superparamagnetic Co nucleus of n atoms, classical nucleation theory to first "
    "order gives J(B)/J(0) = sinh(x)/x with x = n mu B / kT (the nucleation theorem with a magnetic "
    "driving force). With 1.5 Bohr magnetons per Co atom at 600 C, 9 T multiplies the rate by 1.05 for 50 atoms, "
    "1.46 for 150 and 11.5 for 450 (calculation, not data). Prior work: Cu-30Co annealed at 10 T "
    "(Yasuda 2003, coarsening of existing Co), Cu-Co precipitation under field (Takeda and Wada, "
    "Materials Letters 2013), Cu-2Fe aged in high field (Zuo 2016), Fe-Cu at 5 and 10 T; none used a "
    "field dose response to count atoms in the nucleus (Edison check, not proof of absence). "
    "Confounds: the field may also change diffusion and interface energy; the Cu-Fe control (fcc Fe "
    "nuclei are paramagnetic at aging temperatures) and a 0, 3, 6, 9 T series separate them. "
    "Experiment: atomized supersaturated Cu-Co and Cu-Fe powder; early-time precipitate counts by "
    "TEM and small-angle scattering. High risk: if the nucleus holds about 50 atoms, the effect is 5 % "
    "and hard to see.",
    # 5
    "Question: how much of a harmful impurity can rapid solidification absorb, and can CALPHAD plus "
    "nucleation kinetics predict the boundary across compositions? Fe in recycled Al forms brittle "
    "plate-like Al-Fe-Si phases; Mn is the known chemical fix (it switches the phase to a compact "
    "one). The map: Fe content against cooling rate, with and without Mn. Prior work: high-Fe Al alloys "
    "printed by LPBF (for example Al-7Si-0.7Mg-2.8Fe and Al-8Fe-4Ce), solid-state recycling of 6063 "
    "with about 0.9 % Fe; none maps tolerance against cooling rate across compositions. Experiment: "
    "6063 plus 0.2-2 wt % Fe, with and without Mn, atomized and sieved (about 2e3 to 2e5 K/s, lab "
    "droplet model) plus laser tracks; microscopy of the Fe phases; corrosion screen on the lab's "
    "robotic cell. Army relevance: expeditionary manufacturing from scrap (Pepi, Zander and Gillan, "
    "JOM 2018). Runs on BYU equipment alone, so it fits a STIR. The question starts inside the "
    "specification: for 24 compositions sampled within AA 4047, equilibrium CALPHAD puts beta-AlFeSi plates "
    "first in 3, all at 0.72-0.79 wt % Fe (DAL issue 456, figure S1, simulation).",
    # 6
    "Oct 27, 2026, run k7m2q9: nickel-aluminum bronze (UNS C63000), 1,079.9 g charge, 1,300 C melt, "
    "argon with 24 ppm O2, no parameter search. SEM size count of 5,937 particles: number-weighted D10, "
    "D50, D90 of 34.8, 46.9 and 71.5 um; median circularity 0.987. EDS (standards-free, unsieved): Cu "
    "81.9, Al 9.2, Ni 5.3, Fe 3.4 wt %. Not yet measured: oxygen, cross-sections, microstructure. "
    "Yield and shape (DAL issue 456, figure D): about 91 % of the charge came out under 250 um and about "
    "17 % under 63 um, so the powder is coarse for LPBF (approximate: the Oct 27 and Oct 28 runs were "
    "sieved together). 89 % of particles have a minor-to-major axis ratio of at least 0.9 (SEM), against "
    "82 % for ultrasonic and 43 % for gas-atomized CuAl9.5Fe (Mueller 2023, a different instrument, so a "
    "ranking rather than a match). "
    "Panels: melt and stream frames, the jar, an SEM field, one particle, EDS.",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jars", type=Path, required=True)
    ap.add_argument("--sem", type=Path, required=True)
    ap.add_argument("--composite", type=Path, required=True)
    a = ap.parse_args()
    imgs = prep_images(a.jars, a.sem, a.composite)
    prs = build(imgs)
    prs.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
