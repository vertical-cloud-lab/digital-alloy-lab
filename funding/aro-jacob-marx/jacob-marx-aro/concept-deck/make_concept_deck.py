"""Build the concept deck for the Jacob Marx (ARO Synthesis and Processing of Materials, ARL-BAA-0013) research menu:
four ideas, each as three short text slides followed by its concept animation, 16 slides in all.

The ideas were reworked on 2026-10-07 around what Marx said at the 1:20 PM follow-up (corrected transcript):
ODS "is not a good fit for the program right now", metal AM is nearly out of his program, and he wants overarching
challenges "so much broader than just a single material system", with AM as "the tool, but not necessarily the end
product". So the four ideas are now four questions about what happens to a powder from the liquid to the part:

1. capture: what a freezing droplet captures (one law for second-phase capture across metals and particles);
2. selection: which phase a freezing droplet selects (phase-selection maps from size-sorted droplets);
3. inheritance: what the powder passes on through consolidation, with and without a 9 T field;
4. shape: when a powder's shape stops mattering (a contact-network law, with a fluidized bed as the instrument).

refined-ideas/README.md says what changed and why. The ODS and LPBF-field version of this deck is at commit 262f949
(ods-lpbf-concept-deck.pptx).

For every idea:

1. the overarching challenge it goes after (a headline, three short points, references),
2. prior work and where it stops short (the gap as the headline, four approach-and-limit rows with citations),
3. the question we would try to answer (the question as the headline, then what we'd vary, what we'd measure, and what
   would falsify it, one line each),
4. the concept animation: the committed MP4 from ``../ods-lpbf-gifs/out/mp4/`` filling the whole slide, corner to
   corner, with no title or text, starting on its own when the slide comes up.

No title slide (Sterling asked for none). The slides carry only ``ON_SLIDE``; the long form (``IDEAS``: the fuller
bullets, what Marx said that each idea answers, the fit with ARL-BAA-0013, the vary/measure/controls columns, the first
step, the full references) goes into each slide's speaker notes. The references on the slides are articles found by the
Edison queries and by full-text library searches.

Outputs, next to this script:

- ``concept-deck.pptx``
- ``slides/slide-01-*.png`` ... ``slide-16-*.png`` previews (rendered through LibreOffice, see ``--previews``)

Run::

    python make_concept_deck.py              # build the deck (renders any missing MP4 from its GIF with ffmpeg)
    python make_concept_deck.py --previews   # also render slides/*.png (needs soffice and pdftoppm on the PATH)

Needs python-pptx; ffmpeg or imageio-ffmpeg only if an MP4 in ``../ods-lpbf-gifs/out/mp4/`` is missing.

DAL copy (Dec 15, 2026): the GIFs and MP4s, the transcripts and the simulation notes cited below are not in this copy,
so the deck can't be rebuilt here. The source paths cited in the speaker notes and on the approach slide are left as
they were when the deck was built, so that this script matches concept-deck.pptx and its previews. Only those under
feedstock-challenges/, refined-ideas/ and portfolio/ are in this copy; the rest name folders of the private source
repo and are not links.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
GIF_OUT = HERE.parent / "ods-lpbf-gifs" / "out"
MP4_DIR = GIF_OUT / "mp4"
DECK = HERE / "concept-deck.pptx"
SLIDES_DIR = HERE / "slides"

W, H = 13.333, 7.5
X0, TEXT_W = 0.75, 11.83  # left margin and text width
TITLE_Y = 0.78
REFS_Y = 6.62
CARLITO = {False: "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf",
           True: "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"}

NAVY = RGBColor(0x00, 0x2E, 0x5D)  # BYU navy
BLUE = RGBColor(0x2A, 0x78, 0xD6)
ORANGE = RGBColor(0xEB, 0x68, 0x34)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x52, 0x60, 0x6D)
PANEL = RGBColor(0xF3, 0xF5, 0xF7)
LINE = RGBColor(0xD5, 0xDB, 0xE1)
FONT = "Calibri"

# Video slides start the animation on their own (PowerPoint's Playback > Start: Automatically). Set to False to fall
# back to python-pptx's default, where the video plays when clicked.
AUTOPLAY = True

# Uploads on the BYU Vertical Cloud Lab channel, all unlisted.
YOUTUBE = {
    "capture_map": "https://youtu.be/tbzfOFQb9Ow",
    "phase_map": "https://youtu.be/zvGsxNYv9k4",
    "split_melt": "https://youtu.be/NUcfQLVd_A4",
    "shape_memory": "https://youtu.be/kHODl_lU9-0",
}


# ----------------------------------------------------------------------------------------------- text helpers
def _runs(paragraph, text, size, color, bold=False, italic=False):
    """Fill a paragraph from text with **bold** spans."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = paragraph.add_run()
        r.text = part
        f = r.font
        f.name = FONT
        f.size = Pt(size)
        f.color.rgb = color
        f.bold = bold or (i % 2 == 1)
        f.italic = italic


def _bullet(paragraph, color=ORANGE, char="•"):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(0.4))))
    pPr.set("indent", str(-int(Inches(0.36))))
    for tag in ("a:buClr", "a:buFont", "a:buNone", "a:buChar", "a:buAutoNum"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    bu_clr = etree.SubElement(pPr, qn("a:buClr"))
    srgb = etree.SubElement(bu_clr, qn("a:srgbClr"))
    srgb.set("val", "%02X%02X%02X" % (color[0], color[1], color[2]))
    bu_font = etree.SubElement(pPr, qn("a:buFont"))
    bu_font.set("typeface", "Arial")
    bu_char = etree.SubElement(pPr, qn("a:buChar"))
    bu_char.set("char", char)


def textbox(slide, x, y, w, h, text="", size=14, color=INK, bold=False, italic=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, line_spacing=1.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    _runs(p, text, size, color, bold=bold, italic=italic)
    return tb


def bullets(slide, x, y, w, h, items, size=24, color=INK, space_after=20, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.0
        p.space_after = Pt(space_after)
        _bullet(p)
        _runs(p, text, size, color)
    return tb


def rect(slide, x, y, w, h, fill=PANEL, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.text_frame.text = ""
    _unstyle(s)
    return s


def _unstyle(shape):
    """Drop the theme style python-pptx attaches, so no theme shadow shows (LibreOffice draws it even under an empty
    effect list); fill and line are always set explicitly here."""
    for style in shape._element.findall(qn("p:style")):
        shape._element.remove(style)


def hline(slide, x, y, w, color=LINE, width=1.0):
    c = slide.shapes.add_connector(1, Inches(x), Inches(y), Inches(x + w), Inches(y))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    _unstyle(c)


def _n_lines(text, size, width, bold=True):
    """How many lines text wraps to in a text box `width` inches wide. Measured with Carlito, which has Calibri's
    metrics; assumes two lines if Carlito isn't installed (apt install fonts-crosextra-carlito)."""
    from PIL import ImageFont  # noqa: PLC0415

    try:
        font = ImageFont.truetype(CARLITO[bold], size=size * 10)  # 10 px per point
    except OSError:
        return 2
    max_w, lines, cur = (width - 0.1) * 72 * 10, 1, ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and font.getlength(trial) > max_w:
            lines, cur = lines + 1, word
        else:
            cur = trial
    return lines


def text_slide(prs, kicker, kind, title, number):
    """White slide: a navy hairline band, a small kicker, and the headline. Returns the slide and the y (inches) where
    the body should start, a fixed gap under the headline whether it runs to one line or two."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, 0.1, fill=NAVY)
    textbox(s, X0, 0.32, TEXT_W, 0.36, f"{kicker}  ·  {kind}".upper(), size=13, color=ORANGE, bold=True)
    textbox(s, X0, TITLE_Y, TEXT_W, 1.5, title, size=32, color=NAVY, bold=True, line_spacing=0.95)
    textbox(s, W - 1.15, 7.05, 0.6, 0.3, str(number), size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    return s, TITLE_Y + 0.03 + _n_lines(title, 32, TEXT_W) * 32 * 1.2 * 0.95 / 72 + 0.55


def refs_line(slide, refs):
    hline(slide, X0, REFS_Y, TEXT_W)
    textbox(slide, X0, REFS_Y + 0.06, TEXT_W - 0.6, 0.62, "References: " + " · ".join(refs), size=12, color=MUTED)


def _plain(text):
    return text.replace("**", "")


def _source_note(text):
    """The first version's notes, minus their 'Idea N of 4, slide M of 4: ...' lead-in (the slide numbers changed)."""
    return re.sub(r"^Idea \d of 4, slide \d of 4: [^.]*\. ", "", text)


def notes(slide, header, sections, sources):
    """Speaker notes: a header line, then each (label, items) block as a dashed list, then the sources."""
    lines = [header]
    for label, items in sections:
        if not items:
            continue
        lines += ["", label + ":"]
        lines += ["- " + _plain(t) for t in ([items] if isinstance(items, str) else items)]
    lines += ["", _plain(_source_note(sources))]
    slide.notes_slide.notes_text_frame.text = "\n".join(lines)


# ----------------------------------------------------------------------------------------------- slide types
def challenge_slide(prs, idea, number):
    v = ON_SLIDE[idea["slug"]]
    s, body_y = text_slide(prs, v["kicker"], "The challenge", v["challenge_title"], number)
    bullets(s, X0, body_y + 0.1, TEXT_W, REFS_Y - body_y - 0.2, v["challenge_points"])
    refs_line(s, v["challenge_refs"])
    notes(s, f"{v['kicker']}: the challenge (slide {number}). Long version, moved off the slide:",
          [("Headline in full", idea["challenge_title"]), ("Talking points", idea["challenge_bullets"]),
           ("What Marx said that this answers", idea["marx_bullets"]), ("Fit with ARL-BAA-0013", idea["fit_bullets"])],
          idea["challenge_notes"])
    return s


def prior_slide(prs, idea, number):
    v = ON_SLIDE[idea["slug"]]
    s, body_y = text_slide(prs, v["kicker"], "Prior work", v["prior_title"], number)
    lw, rx = 5.55, X0 + 6.0
    textbox(s, X0, body_y, lw, 0.3, "WHAT HAS BEEN DONE", size=12, color=MUTED, bold=True)
    textbox(s, rx, body_y, TEXT_W - 6.0, 0.3, "WHERE IT STOPS SHORT", size=12, color=ORANGE, bold=True)
    rows = v["prior_rows"]
    row_h = min(1.0, (REFS_Y + 0.55 - (body_y + 0.4)) / len(rows))
    for i, (approach, cite, limit) in enumerate(rows):
        y = body_y + 0.4 + i * row_h
        hline(s, X0, y, TEXT_W)
        textbox(s, X0, y + 0.08, lw, 0.42, approach, size=20, color=NAVY, bold=True)
        textbox(s, X0, y + 0.47, lw, 0.3, cite, size=14, color=MUTED)
        textbox(s, rx, y + 0.08, TEXT_W - 6.0, row_h - 0.12, limit, size=20, color=INK)
    notes(s, f"{v['kicker']}: prior work (slide {number}). Long version, moved off the slide:",
          [("Headline in full", idea["prior_title"]), ("What has been done", idea["prior_done"]), ("Where it stops short", idea["prior_short"]),
           ("The gap, as first written", idea["gap"])],
          idea["prior_notes"])
    return s


def question_slide(prs, idea, number):
    v = ON_SLIDE[idea["slug"]]
    s, body_y = text_slide(prs, v["kicker"], "The question", v["question_title"], number)
    cw, gap, top, ch = 3.75, 0.29, body_y + 0.25, 2.45
    ch = min(ch, REFS_Y - 0.1 - STRIP_H - 0.18 - top)          # leave room for the theory/simulation/experiment strip
    for i, (label, key) in enumerate((("We'd vary", "vary"), ("We'd measure", "measure"),
                                      ("Falsified if", "falsified"))):
        x = X0 + i * (cw + gap)
        rect(s, x, top, cw, ch)
        rect(s, x, top, cw, 0.07, fill=ORANGE if key == "falsified" else NAVY)
        textbox(s, x + 0.22, top + 0.3, cw - 0.44, 0.35, label.upper(), size=13, bold=True,
                color=ORANGE if key == "falsified" else NAVY)
        textbox(s, x + 0.22, top + 0.75, cw - 0.44, ch - 0.95, v["question_cards"][key], size=21, color=INK,
                line_spacing=1.05)
    approach_strip(s, idea["slug"], top + ch + 0.18)
    refs_line(s, v["question_refs"])
    notes(s, f"{v['kicker']}: the question (slide {number}). Long version, moved off the slide:",
          [("Headline in full", idea["question_title"]), ("The question in full", idea["question"]),
           ("What we'd vary", idea["vary"]), ("What we'd measure", idea["measure"]),
           ("Controls, and what would falsify it", idea["controls"]), ("First step", idea["first_step"]),
           ("How theory, simulation and experiment share the work (strip under the cards)", APPROACH[idea["slug"]]["notes"])],
          idea["question_notes"])
    return s


def _steps_text(name):
    meta = json.loads((GIF_OUT / f"{name}.json").read_text())
    dur = meta["n_frames"] / meta["fps"]
    lines = [f"{name}.gif / .mp4: {dur:.0f} s. Steps:"]
    for st in meta["substeps"]:
        t0, t1 = st["start_frame"] / meta["fps"], (st["end_frame"] + 1) / meta["fps"]
        lines.append(f"  {st['label']} ({t0:.0f}-{t1:.0f} s): {st['caption']}")
    return "\n".join(lines), dur


# PowerPoint's own timing tree for a video set to Start: Automatically: the slide's main sequence holds one
# after-previous "mediacall" effect that calls playFrom(0.0) on the video. python-pptx writes only the p:video node
# (cTn id 2, renumbered to 7 here), which plays on click.
_AUTOPLAY_SEQ = """<p:seq %s concurrent="1" nextAc="seek">
  <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
    <p:childTnLst>
      <p:par>
        <p:cTn id="3" fill="hold">
          <p:stCondLst>
            <p:cond delay="indefinite"/>
            <p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>
          </p:stCondLst>
          <p:childTnLst>
            <p:par>
              <p:cTn id="4" fill="hold">
                <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                <p:childTnLst>
                  <p:par>
                    <p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold"
                           nodeType="afterEffect">
                      <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                      <p:childTnLst>
                        <p:cmd type="call" cmd="playFrom(0.0)">
                          <p:cBhvr>
                            <p:cTn id="6" dur="{dur}" fill="hold"/>
                            <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                          </p:cBhvr>
                        </p:cmd>
                      </p:childTnLst>
                    </p:cTn>
                  </p:par>
                </p:childTnLst>
              </p:cTn>
            </p:par>
          </p:childTnLst>
        </p:cTn>
      </p:par>
    </p:childTnLst>
  </p:cTn>
  <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
  <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
</p:seq>"""


def _autoplay(slide, movie, dur_s):
    ctl = slide._element.xpath("./p:timing/p:tnLst/p:par/p:cTn/p:childTnLst")[0]
    media_ctn = ctl.xpath("./p:video/p:cMediaNode/p:cTn")[0]
    media_ctn.set("id", "7")
    xml = _AUTOPLAY_SEQ.replace("{dur}", str(int(round(dur_s * 1000)))).replace("{spid}", str(movie.shape_id))
    ctl.insert(0, parse_xml(xml % nsdecls("p")))


def video_slide(prs, idea, name, number):
    """The animation alone, corner to corner: no title, caption, link or slide number."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    movie = s.shapes.add_movie(str(MP4_DIR / f"{name}.mp4"), 0, 0, prs.slide_width, prs.slide_height,
                               poster_frame_image=str(GIF_OUT / f"{name}_still.png"), mime_type="video/mp4")
    steps, dur = _steps_text(name)
    if AUTOPLAY:
        _autoplay(s, movie, dur)
    v = ON_SLIDE[idea["slug"]]
    start = "starts on its own when the slide comes up" if AUTOPLAY else "plays when clicked"
    s.notes_slide.notes_text_frame.text = (
        f"{v['kicker']}: the animation (slide {number}). Full screen, no text on the slide; the video {start}.\n\n"
        f"{_plain(_source_note(idea['video_notes']))}\n\nYouTube (unlisted): {YOUTUBE.get(name, 'not uploaded')}\n\n{steps}")
    return s


# ----------------------------------------------------------------------------------------------- long form (speaker notes)
# The long form of each slide. It goes into the speaker notes; ON_SLIDE below is what the slides show. The four ideas
# were reworked on 2026-10-07 after the 1:20 PM follow-up with Marx (corrected transcript): the ODS and
# LPBF-field ideas of the first two versions became four questions about what happens to a powder from the liquid to
# the part (refined-ideas/README.md says what changed and why).
SRC_MARX = ("Marx's words: talk-transcript/part-4-corrected.md (the 1:20 PM follow-up) and "
            "talk-transcript/parts-3a-3-corrected.md (the one-on-one). Why the ideas changed: refined-ideas/README.md.")

IDEAS = [
    # ------------------------------------------------------------------------------------------ idea 1: capture
    dict(
        slug="capture",
        challenge_title="The challenge: every liquid route to a particle-strengthened or inoculated metal meets the same "
                        "fates (pushed, engulfed, clustered, dissolved), and no transferable law predicts which",
        challenge_bullets=[
            "**One problem under many names.** ODS alloys, metal-matrix nanocomposites, inoculants that make "
            "crack-prone alloys printable, reinforced castings and in-situ composites all need a second phase to "
            "survive the liquid and end up inside the solid, spread out. Each community studies its own pair.",
            "**The theory is old and qualitative.** Pushing and engulfment models balance drag, disjoining and "
            "interfacial forces on one particle at a flat front (Stefanescu 1988, Sasikumar 1989, Shangguan 1992). "
            "The 1993 review concluded they 'can only make qualitative predictions' (Asthana and Tewari); real fronts "
            "are dendritic, crowded and reactive.",
            "**The AM-ODS literature is 'isolated ... studies of individual matrix/oxide combinations'** (Wilms 2023), "
            "and the one rePowder run with ceramic in the charge kept about 3.5 % of 20 vol% SiC in the powder, without "
            "tracing the rest (Jedynak 2024).",
            "**Why now:** one 100 g ultrasonic-atomizer pour makes thousands of separate, small, fast-freezing droplets "
            "in a controlled atmosphere, and the lab's doser, folded into a steel module in the chamber, can meter "
            "particles into the stream. Particle chemistry, size, loading and front speed become knobs in one lab.",
            "**Why it matters beyond AM:** the same law governs inclusions in steelmaking, reinforcement in castings, "
            "inoculation in welds and DED, and dispersions in any powder route. It would say which 'ODS-equivalents' a "
            "liquid route can make at all, instead of trying them one at a time.",
        ],
        marx_bullets=[
            "\"With ODS alloys, what's an equivalent that people just haven't thought of, because the process doesn't "
            "exist yet? ... [is it] solving the ODS problem through interactions, [or] is it a process-based "
            "solution? ... problem statements that are more than just individual\" (follow-up, 1:37 to 2:42). This "
            "idea answers \"through interactions\", for every pair at once.",
            "\"I think the ODS alloys have a lot going on ... I don't think it's a good fit for the program right now "
            "... using that same framework, could you answer some other ones as well?\" (3:10 to 4:36). ODS becomes "
            "one point on the map, not the goal.",
            "On adding things at the melt: \"a lot of it is framing ... what are really big problems that you can take "
            "a bite of, and get us closer to either a new framework of processing or a new material pathway, if we "
            "understand how it interacts\" (3:10).",
        ],
        fit_bullets=[
            "**Thrust 1** (phase transformations): how a moving solidification front interacts with a second phase. "
            "**Thrust 2** (advanced methods): an in-chamber feed into an ultrasonic atomizer as the instrument.",
            "In his portfolio, Agarwal's ultrasonic-cavitation processing maps for nanotube-reinforced Al "
            "(W911NF-19-1-0097) are the bulk-melt precedent. This idea asks what droplet-scale freezing adds, across "
            "chemistries.",
            "Hardware: the rePowder (induction, 1300 °C ceiling: Al, Mg and Cu matrices first, hot matrices with a "
            "partner) and the lab's doser folded into a steel module on the chamber door "
            "(ods-lpbf-gifs/README.md, 'Inside the chamber').",
        ],
        challenge_notes="Sources: overarching-challenges/README.md (rank 1, second-phase capture and retention, score 94), "
                        "feedstock-challenges/edison/results/09-particle-solidification-front.md and "
                        "p4-pushing-engulfment-in-droplets.md, edison/results/11-oxides-via-ultrasonic-atomization.md. "
                        + SRC_MARX,
        prior_title="Prior work: particle capture has been studied one pair at a time, at slow fronts or inside a laser "
                    "melt pool",
        prior_done=[
            "**Pushing and engulfment theory and slow-front experiments**: Stefanescu 1988; Shangguan 1992; the PEPSI "
            "experiments (Stefanescu 1993); Wilde and Perepezko 2000 (dendritic fronts); Han 2022 (a particle engulfed "
            "by a growing crystal in binary alloys).",
            "**Ultrasound to disperse particles in bulk melts**: Chen 2015 (SiC in Mg, Nature); Agarwal's group, ARO "
            "W911NF-19-1-0097 (Mohammed 2023).",
            "**Nanoparticles that make crack-prone alloys printable**: Martin 2017 (ZrH₂ on 7075, Nature); Lin 2019 "
            "(dispersed nanoparticles in laser-melted Al).",
            "**Particles carried through atomizers**: Gupta and Lavernia 1993 (ceramic co-injected into a spray); "
            "Chen 2017 (gas-atomized Al with TiB₂ nanoparticles); Jedynak 2024 (rePowder, cast AlSi9Mg with 20 vol% "
            "SiC).",
        ],
        prior_short=[
            "Theory handles one particle at a flat front; measured and predicted critical speeds disagree, and the "
            "review calls the predictions qualitative.",
            "Bulk melts freeze slowly; each study uses one particle–matrix pair.",
            "Inside a laser melt pool, one particle–alloy pair at a time; the pool's flow and remelting confound "
            "capture with redistribution.",
            "Atomizer studies report concentration, not recovery: 20 vol% SiC in the charge became about 3.5 % in the "
            "powder, with where the rest went not traced.",
        ],
        gap="Gap: nobody has measured particle fate across chemistries and front speeds in one instrument, with a "
            "closed mass balance, to test whether one dimensionless map holds.",
        prior_notes=SRC_MARX,
        question_title="The question: can one dimensionless map predict a particle's fate in a freezing droplet, for "
                       "any metal and any particle?",
        question="Is the fate of a particle in a freezing droplet (pushed to the skin, engulfed, clustered, dissolved "
                 "or reacted) set by a few dimensionless groups (front speed over a critical speed, contact time over "
                 "dissolution time, and a wetting or interfacial-energy term), so that one map holds across matrix and "
                 "particle chemistries? Where it fails, which property breaks it?",
        vary=[
            "Particle: oxides (Al₂O₃, Y₂O₃), a boride (TiB₂), a carbide (SiC) and a nitride (TiN), chosen to span "
            "wetting, density contrast and reactivity; two sizes each; granulated so they fall as a stream.",
            "Matrix: Al, Mg and Cu alloys within the induction module's 1300 °C ceiling; hot matrices later, with a "
            "partner.",
            "Front speed: droplet size classes from each pour on BYU's 40 kHz plate, calibrated rather than assumed. "
            "AMAZEMET's 20 and 60 kHz plates (d50 about 35 to 100 µm across the three) would widen the range.",
            "Contact time: entry height on the stream (8 to 23 mm above the plate on the module's slide, about 4.5 to "
            "13 ms on the melt) at a fixed feed rate, and a pre-mixed charge as the long-contact arm (the old route A).",
        ],
        measure=[
            "Sectioned droplets per size class, each particle classed as at the skin, inside, clustered, or gone "
            "(SEM and EDS; TEM or APT with a partner for the smallest particles).",
            "Mass balance: fed (cartridge weighed, load cell in the chamber), each powder size class, droplet skins, "
            "plate deposit, crucible and dross, filters (ICP or XRF of a tracer element).",
            "Cooling rate per size class: dendrite arm spacing against an independent calibration, plus in-flight "
            "pyrometry where possible.",
        ],
        controls=[
            "Feed pulsed on and off within one pour; particle-free pours at each frequency.",
            "The map is fit on one matrix and tested on another with the same particles (a held-out prediction).",
            "Falsified if the held-out matrix's fates fall in the wrong regions, or if fate tracks particle chemistry "
            "alone and not front speed or contact time.",
        ],
        first_step="First step: one Al alloy, two particle types (one that wets, one that doesn't), two sizes, two entry "
                   "heights. A nine-month STIR could deliver the first two-chemistry map with its mass balance, positive "
                   "or negative. The in-chamber doser module has to be built outside the STIR (labor only, no capital "
                   "equipment).",
        question_notes="Cautions from the literature: the rePowder breaks a thin film by capillary waves, so don't assume "
                       "bulk-melt cavitation (Edison 11, overarching 02); in-flight additions may coat an already frozen "
                       "particle, so internal incorporation needs sectioned-particle proof; cooling rates must be "
                       "calibrated, not assumed from diameter (Edison 05). " + SRC_MARX,
        videos=[("capture_map", "")],
        video_notes="Concept animation on byu-vcl's rePowder CAD, with the lab's doser (powder-doser PR 176 parts) folded "
                    "into a steel module on the chamber door, its own outlet followed by a 3 mm capillary that ends beside the stream (no taper). Source: ods-lpbf-gifs/capture_gifs.py. Droplet colors "
                    "mark size classes; the particles, cross-sections, map and mass balance are drawn, not data.",
    ),
    # ------------------------------------------------------------------------------------------ idea 2: selection
    dict(
        slug="selection",
        challenge_title="The challenge: which phase forms when a liquid freezes fast (stable, metastable, supersaturated "
                        "or glassy) is still predicted alloy by alloy, though it sets the microstructure of every weld, "
                        "casting skin, spray deposit and printed part",
        challenge_bullets=[
            "**Equilibrium tools stop at the front.** CALPHAD gives what should form; Scheil–Gulliver adds a limiting "
            "solidification path but assumes local equilibrium at the interface. At 10³ to 10⁶ K/s, solute trapping "
            "and the race between nucleation and growth decide instead.",
            "**The maps that exist are calibrated one alloy family at a time.** Kurz–Trivedi-type selection maps reach "
            "ternary Fe–Cr–Ni (Fukumoto and Kurz 1999) and IN625 against LPBF (Mohammadpour and Phillion 2020), but "
            "each is fit to its own alloys and process. Jones (1994) asked for 'generic predictive modeling' in place "
            "of empiricism; Rodgers et al. (2026, Al–Ag) still name multicomponent extension as the open direction.",
            "**Beese's framework is his test case of what gets funded**: CALPHAD + Scheil + cracking criteria, mapping "
            "phase formation along composition paths dosed by DED, at roughly one thermal history. The converse, "
            "thermal history as a measured axis across compositions, has not been built systematically.",
            "**Why now:** one lab can now make the same melt into size-sorted droplets (100 g a pour), LPBF tracks and "
            "a wedge casting, so a model trained on droplets can be tested blind on the other two, with a closed loop "
            "choosing the next alloy.",
            "**Novelty, checked (refined-ideas Edison 02):** droplet-size maps are decades old (drop tubes, impulse "
            "atomization), and a 2026 Alberta thesis (Sahoo) puts impulse-atomized Al–Si–Sc and laser data on "
            "process-unified maps. Not found: a model trained only on calibrated droplet outcomes, frozen, that predicts "
            "held-out compositions and composition-matched LPBF tracks and castings without refitting.",
            "**Why it matters beyond AM:** welding, casting, thermal spray, LPBF and DED all sit on the same axes. One "
            "model that transfers between them is the piece each of them now rebuilds.",
        ],
        marx_bullets=[
            "\"Hers is mapping [phase] formation\" (follow-up, 18:15), and \"thinking about AM either as the tool, but "
            "not necessarily the end product ... where are the fundamentals that you want to rely upon\" (16:58).",
            "\"So much broader than just a single material system ... towards that foundational understanding that "
            "we're able to leverage\" (8:36).",
            "His BAA asks for \"kinetic mechanisms governing phase transformations\" and \"the relationships between "
            "properties of the prior phase and the structural properties of the transformed phase\". In the line "
            "before the one-on-one, Dave (Missouri S&T) pitched in-situ diffraction of undercooled melts to nucleate "
            "\"different phases than you normally would expect\".",
        ],
        fit_bullets=[
            "**Thrust 1**: elucidation of phase transformations, with the liquid as the prior phase. His slide 11, "
            "'Phase Evolution'.",
            "Portfolio precedent for the loop: Manukyan's high-throughput screening and Bayesian optimization of "
            "metastable nickel (W911NF-21-1-0045, W911NF-23-1-0070): machine learning serving a phase-selection "
            "question, which is how he said autonomy should be pitched. Nearest Army-funded solidification work: ARO "
            "MURI W911NF-25-2-0164 (Pollock, cellular solidification in LPBF superalloys).",
            "Hardware: rePowder (Al, Mg, Cu alloys), sieves, XRD, SEM and EBSD; LPBF tracks through the Aconity "
            "partner; a wedge-cast mold for the slow end.",
        ],
        challenge_notes="Sources: overarching-challenges/README.md (rank 2, composition-general non-equilibrium phase "
                        "selection, score 92), edison/results/05-cooling-rate-metastable-cartography.md, "
                        "feedstock-challenges/edison/results/07-metastable-structures-through-consolidation.md, "
                        "refined-ideas/edison/results/02-phase-selection-from-size-sorted-droplets-and-transfer.md. "
                        + SRC_MARX,
        prior_title="Prior work: droplet-size maps exist, but no droplet-trained model has been tested blind on another "
                    "process",
        prior_done=[
            "**Size-sorted droplets as a cooling-rate series**: Norman 1997 (drop tubes, atomization and levitation "
            "on one selection map; the Fe–Ni bcc/fcc boundary moved with droplet size); Ilbagi 2011 and Henein 2002 "
            "(impulse-atomized Al–Ni and Al–Cu); Zheng 2009 (gas-atomized Al 2024 in six size classes).",
            "**Selection maps beyond binaries**: Fukumoto and Kurz 1999 (ternary Fe–Cr–Ni); Mohammadpour and Phillion "
            "2020 (IN625, compared with LPBF).",
            "**Droplets and laser data on one map**: Sahoo 2026 (University of Alberta thesis, process-unified "
            "microstructure selection maps for impulse-atomized Al–10Si–0.4Sc and published laser results).",
            "**Autonomous phase-boundary mapping**: Ament 2021 (Bi₂O₃ by laser spike annealing, nested active "
            "learning); Nelaturu 2024 (DED alloy discovery with machine learning). Beese's CALPHAD + Scheil paths "
            "(Bocklund 2020; Sun 2024) map composition at roughly one thermal history.",
        ],
        prior_short=[
            "Cooling rate inferred, one alloy series per study, and size also changes undercooling and nucleant "
            "statistics.",
            "Each map is calibrated to its own alloy family and process.",
            "Assembled after the fact from existing measurements, not a blind prediction of new ones.",
            "Not metals freezing from a melt, and no transfer test between processes.",
        ],
        gap="Gap (Edison 02, bounded search): nobody has trained a phase-selection model only on calibrated droplet "
            "outcomes, frozen it, and predicted held-out compositions and composition-matched LPBF tracks and castings "
            "without refitting.",
        prior_notes=SRC_MARX,
        question_title="The question: trained only on droplets, can one model predict the first phase in a laser track "
                       "and a casting of the same alloys, without refitting?",
        question="Can a single, uncertainty-quantified CALPHAD-plus-nucleation and interface-response model, trained only "
                 "on calibrated particle-level phase outcomes from ultrasonic atomization, predict the first solid phase "
                 "in held-out compositions and in composition-matched LPBF single tracks and wedge-casting locations, "
                 "without changing its kinetic or nucleation parameters? Where it fails, is it missing rate overlap, "
                 "changed nucleation or epitaxy, or wrong thermodynamics and interface kinetics? (Edison 02's most "
                 "falsifiable form of the idea.)",
        vary=[
            "Composition: binary Al–Fe near 2 to 4 wt% Fe first (equilibrium Al₁₃Fe₄ against metastable Al₆Fe), "
            "after a feasibility screen; Al–Si as the fallback; a second alloy family planned from the start.",
            "Thermal history: size classes from each pour on BYU's 40 kHz plate (a 20 or 60 kHz plate would widen the "
            "range), kept only if calibrated fractions straddle a boundary (the drop-tube change in constitution in "
            "Al–Fe sits near 150 to 212 µm; the preliminary heat balance places it at about 210 to 300 µm on the "
            "rePowder, beyond every class below 90 µm).",
            "Held out: whole compositions, and both validation processes (LPBF single tracks with measured local G and "
            "V; a wedge casting with embedded thermocouples).",
            "The next composition, chosen by the loop where the boundary is least certain.",
        ],
        measure=[
            "First solid phase per particle: cross-sections, EBSD, XRD per sieve fraction, TEM where needed, read "
            "promptly so later transformations aren't mistaken for selection.",
            "Cooling history and undercooling per class, kept separate: a droplet heat balance validated against "
            "shadowgraphy and two-color pyrometry, dendrite-arm spacing against an independent calibration, and fast "
            "scanning calorimetry of single particles to check undercooling.",
            "In the validation processes: local G, V and thermal history in the LPBF tracks; thermocouples in the wedge.",
        ],
        controls=[
            "A preregistered phase classifier, measurement locations and prediction intervals.",
            "Baseline: CALPHAD and Scheil plus cooling rate alone. The model has to beat it on the held-out data.",
            "Falsified if the frozen model does no better than the baseline on held-out compositions, tracks and "
            "castings. A failure of a cooling-rate-only map is itself a result: it says droplet knowledge does not "
            "transfer without G, V and nucleation.",
        ],
        first_step="First step: a feasibility screen of Al–Fe on the induction module (full melting, yield, whether the "
                   "collected size tails straddle the Al₁₃Fe₄/Al₆Fe change). Then calibrate one composition series, "
                   "freeze the model, and predict a few tracks and one wedge casting blind. Pitch it as a test of the "
                   "limits of non-equilibrium phase-selection predictability, with a second alloy family planned, not "
                   "a universal map from one alloy.",
        question_notes="Cautions: composition × diameter is directly measurable, but composition × cooling rate is "
                       "defensible only after calibration, because a droplet is not one constant-rate experiment "
                       "(undercooling, recalescence, collisions, superheat; Edison 05). Matching cooling rate alone is not "
                       "a sufficient transfer condition: a melt pool has a substrate to grow from, spatially varying G and "
                       "V, and remelting (Edison 02). Do not promise amorphous binary Al alloys. Sources: "
                       "refined-ideas/edison/results/02-phase-selection-from-size-sorted-droplets-and-transfer.md. "
                       + SRC_MARX,
        videos=[("phase_map", "")],
        video_notes="Concept animation on byu-vcl's rePowder CAD. Source: ods-lpbf-gifs/phase_gifs.py. Droplet colors "
                    "mark size classes; the sieve stack, the map and its boundaries are drawn, not data.",
    ),
    # ------------------------------------------------------------------------------------------ idea 3: inheritance
    dict(
        slug="inheritance",
        challenge_title="The challenge: rapid solidification writes states into powder that no slow route can make, "
                        "and consolidation keeps some and erases others, with no transferable rule for which",
        challenge_bullets=[
            "**What a powder can carry.** Supersaturated solid solutions, metastable and quasicrystalline phases, "
            "nanoscale dispersoids, fine cells and segregation, and designed surface films (the GARS oxide shell that "
            "turns into internal dispersoids).",
            "**What consolidation does to it.** Sintering, hot pressing, HIP, SPS, extrusion, cold spray and laser "
            "remelting each keep some states, transform others and reset the rest. Solid- and liquid-phase sintering "
            "'generally result in the coarsening' of fine structures (Gutmanas 1990); LPBF re-forms phases rather "
            "than inheriting them (Hesselmann 2022).",
            "**Known case by case.** Retention is shown for one alloy and one route at a time (the 1980s rapidly "
            "solidified Al programs, GARS ODS, cold-sprayed Al), so every new alloy and route is a new campaign.",
            "**A field is a missing axis.** Fields during processing are a long-running theme of this program, but "
            "field and heating effects are rarely separated. A strong magnetic field adds a driving force set by B² "
            "and by magnetic-energy differences between grains or phases, without adding heat: 9 T raised a steel's "
            "austenite start by about 55 to 60 °C while pure Al's melting point moved 1 °C (Kesler 2022, ORNL).",
            "**Novelty, checked (refined-ideas Edison 01):** melt-spun MnBi has been compacted and then field-annealed "
            "(Gabay 2020), so 'first field treatment of consolidated rapid-solidification feedstock' is not available. "
            "Not found: the same atomized powder hot-pressed at 0 T and about 9 T on matched temperature, pressure and "
            "cooling histories, with the inheritance of each state variable measured.",
            "**Why it matters:** the same law decides whether a designed powder is worth making for any route, AM or "
            "not. It is the feedstock-to-part link Marx described.",
        ],
        marx_bullets=[
            "His 9 T hot press (one-on-one, 10:47): \"a new capability that the lab has: a hot press system that has a "
            "9 Tesla magnet ... like 2000 °C ... only an inch or so [in] diameter ... if you had ideas of what you'd "
            "want to do with something like that, what would you do?\"",
            "\"You're thinking down the right pathway as far as how we might pre-treat a powder ... your feedstock "
            "matters in that integration\" (14:42), and \"a reactive sintering type process ... but then what and "
            "why\" (Part 3, 2:00 to 2:25).",
            "\"Thinking about AM either as the tool, but not necessarily the end product\" (follow-up, 16:58). Here LPBF "
            "is one consolidation route among four.",
        ],
        fit_bullets=[
            "**Thrust 1**: \"defining the relationships between properties of the prior phase and the structural "
            "properties of the transformed phase\" (BAA), with the powder as the prior phase. **Thrust 2**: "
            "electromagnetic field interactions. His slide 12: \"How do external fields affect the formation of "
            "materials through conventional processing?\"",
            "Portfolio: fields during processing (Raj's flash sintering, van Benthem's electric fields on grain growth, "
            "Naleway's magnetic freeze casting); grain boundaries as something processing can design (about a dozen "
            "awards); Dillon's master sintering curve.",
            "Hardware: rePowder powder lots; SPS, HIP and LPBF through partners; the 9 T press at the lab he named. "
            "Access, specifications, and the '2000 MPa' both transcripts heard are to confirm with him.",
        ],
        challenge_notes="Sources: overarching-challenges/README.md (rank 3, feedstock-state transfer law, score 90), "
                        "feedstock-challenges/edison/results/07-metastable-structures-through-consolidation.md, "
                        "edison/results/04-field-assisted-annealing-gb.md, refined-ideas/edison/results/01-magnetic-field-"
                        "consolidation-of-rapidly-solidified-powder.md, portfolio/README.md. " + SRC_MARX,
        prior_title="Prior work: retention is shown alloy by alloy and route by route, and field effects are rarely "
                    "separated from heat",
        prior_done=[
            "**Rapidly solidified powders, consolidated**: Jacobson and McKittrick 1994 (review); Perepezko 2002 "
            "(atomized droplets); Sousa 2020 (rapidly solidified Al powder consolidated by cold spray, with ARL).",
            "**Oxide shells that become internal dispersoids (GARS)**: Rieken 2012; Saptarshi 2022 (LPBF of GARS "
            "14YWT).",
            "**Electric fields in sintering**: Munir 2006 (SPS review); Raj's flash sintering in Marx's portfolio.",
            "**Magnetic fields that move grain boundaries and shift transformations**: Molodov and Bozzolo 2010 (Zr "
            "annealed at 17 T: the field selected orientations and grew the mean grain from 21.6 to 35.3 µm, with "
            "about 2 kJ/m³ of magnetic pressure); Kesler 2022 (ORNL, 0 and 9 T thermal analysis).",
            "**Rapidly solidified feedstock, compacted, then field-annealed**: Gabay 2020 (melt-spun Mn–Bi–Mg ribbons, "
            "1.5 to 3 T after compaction; compaction temperature set how much metastable β′ survived).",
        ],
        prior_short=[
            "One alloy and one route at a time; no transfer rule.",
            "One chemistry; what the shell becomes depends on the later heat treatment.",
            "Field and Joule heating are hard to separate.",
            "Bulk metal and steel, not designed powder; the Zr authors found the magnetic pressure alone did not "
            "explain all the growth and texture.",
            "The field came after densification, not during it, and there was no matched 0 T and 9 T pressing.",
        ],
        gap="Gap: no transfer law from a measured powder state plus a measured temperature, pressure and field history "
            "to the retained state, tested across alloy families, and no matched 0 T and 9 T hot pressing of the same "
            "atomized powder (Edison 01, bounded search).",
        prior_notes=SRC_MARX,
        question_title="The question: which particle states survive, transform or reset along a measured temperature, "
                       "pressure and field history?",
        question="For powders whose state is measured (supersaturation, metastable-phase fraction, particle population, "
                 "cell size, grain size and texture, oxide film), can the consolidated state be predicted across alloy "
                 "families from thermal exposure, diffusion and transformation kinetics, boundary driving pressure "
                 "against pinning, and interparticle bonding? And does 9 T change only the terms where susceptibility "
                 "anisotropy or a magnetic phase supplies a competitive driving force? (Edison 01's form of the "
                 "question: the field is a controlled perturbation of the law, not the reason to use a new press.)",
        vary=[
            "Powder state, one variable at a time from the same melt: size class (supersaturation, cell size), a "
            "solute addition, an added dispersion (from idea 1), a surface film (atmosphere).",
            "Route: hot pressing at 0 T and at 9 T on matched schedules, SPS, HIP, laser remelting, and cold spray as "
            "the route that keeps the powder's microstructure.",
            "Field coupling (Edison 01's first comparison): a cubic Al-alloy powder as the null for orientation "
            "selection, an hcp Zn powder as the anisotropy-positive control, then a Cu-rich Cu–Co powder if a magnetic "
            "second phase can be made. Mn–Al and Mn–Bi respond strongly but are a stretch for this atomizer.",
        ],
        measure=[
            "Before and after: XRD and DSC (supersaturation, metastable fractions), EBSD (grain size, texture), TEM or "
            "APT with a partner (dispersoids), oxygen and nitrogen.",
            "The thermal history of every run, logged, so the 0 T and 9 T arms can be matched.",
        ],
        controls=[
            "Each powder batch split before processing; randomized 0 T and 9 T pairs; specimen-near temperature logged "
            "and density matched; a 0 T thermal-only, unpressed control; field during the hold versus only during a "
            "later anneal where the press allows; an intermediate field or a reversed specimen orientation to test the "
            "B² and orientation signature.",
            "Cubic Al as the null, hcp Zn as the positive control.",
            "Falsified if the retained state depends only on time at temperature, whatever the powder carried in; for "
            "the field, if 9 T moves the cubic null or leaves the Zn control unchanged at adequate boundary mobility. "
            "A well-powered null is a result.",
        ],
        first_step="First step: two alloys, three size classes each, consolidated by hot pressing and SPS through "
                   "partners, to fill the first rows of the transfer matrix. In parallel, ask Marx about access to the "
                   "9 T press, its specifications, and whether ARL scientists would collaborate.",
        question_notes="Magnitude check (Edison 01): for anisotropic susceptibility the boundary pressure scales as "
                       "Δχ·B²/(2μ₀); Molodov and Bozzolo estimated 2.0 kJ/m³ at 17 T and 700 °C in Zr, which extrapolates "
                       "to about 0.6 to 0.7 kJ/m³ at 9 T, against about 16 kJ/m³ of curvature pressure for 5 µm grains. So "
                       "the field can bias which grains grow; it will not drive densification. B² is a low-field, "
                       "paramagnetic prediction, not a law for saturated ferromagnets. Fe–1Cu precipitation was enhanced at "
                       "5 T but not at 10 T (Mitsui 2022), so effects need not be monotonic. No public record of an Army "
                       "9 T hot press was found; the 9 T equipment Edison found is ORNL's thermomagnetic systems. Treat "
                       "Marx's description as a lead to confirm with him. Sources: "
                       "refined-ideas/edison/results/01-magnetic-field-consolidation-of-rapidly-solidified-powder.md. "
                       + SRC_MARX,
        videos=[("split_melt", "")],
        video_notes="Concept animation: the rePowder from byu-vcl's CAD, and a concept 9 T hot press drawn from "
                    "primitives (not ARL's hardware; its specifications are unconfirmed). Source: "
                    "ods-lpbf-gifs/consolidation_gifs.py. The insets and the transfer matrix are illustrative.",
    ),
    # ------------------------------------------------------------------------------------------ idea 4: shape
    dict(
        slug="shape",
        challenge_title="The challenge: powder production targets spheres because blades spread spheres, not because "
                        "consolidation needs them, and whether shape still matters once a powder melts has never been "
                        "isolated",
        challenge_bullets=[
            "**Sphericity is a convention for dry, recoated powder.** Edison's verdict: 'a useful default for dry, "
            "mechanically recoated powder, not a physical requirement for making dense metal.'",
            "**The evidence is confounded.** Irregular water-atomized iron reached over 99 % density in electron-beam "
            "PBF with a standard rake (Kirchner 2022); milled 316L matched gas-atomized in DED (Jackson 2020); "
            "irregular tungsten in LPBF reached 88.5 % against 97.3 % (Field 2020). Each comparison also changed size "
            "distribution, oxide or spreading.",
            "**What's excluded today**: milled, flake, recycled, mechanically alloyed and coated powders, and cuts too "
            "fine to spread, all dismissed before anyone melts them.",
            "**Why now:** a fluidized layer removes the blade, so shape can be varied at fixed alloy, size and oxide, "
            "which no recoater allows; rePowder spheres milled for set times give matched shapes from one melt.",
            "**Why it matters beyond AM:** packing, contacts and heat or light coupling decide sintering, binder "
            "jetting, hot pressing and cold spray too. A law that says when shape is erased tells every powder route "
            "which feedstock it can use.",
        ],
        marx_bullets=[
            "\"We've always been targeting sphere morphology for powders, and what about other alternatives?\" "
            "(follow-up, 4:45).",
            "\"Could you couple it? Could you find a system in which you're starting from how you're making your "
            "powder, to form a specific morphology, towards that [end] state that we can't currently process ... for "
            "LPBF ... you're already going through melt, so I'm not sure how much it matters\" (6:40 to 7:34). His "
            "doubt becomes the null hypothesis.",
            "On ball-milled, non-spherical powder: \"I would have to think about it ... there's open opportunities "
            "down that realm\" (7:52).",
        ],
        fit_bullets=[
            "**Thrust 2**: \"exploring new means and forces\" (a gas-fluidized layer instead of a blade) to establish "
            "\"the technical foundation for new processing methods\". The core is a contact-network law, not a "
            "recoater.",
            "Portfolio: Wadley and Deshpande's vibrated granular packings (W911NF-19-1-0075) are the mechanism "
            "precedent for an agitated bed.",
            "BYU fluidized-bed background: Dale Tree and Brad Adams (ME), John Hedengren (ChemE), all on coarse "
            "particles.",
        ],
        challenge_notes="Sources: overarching-challenges/edison/results/03-sphericity-convention-and-morphology-"
                        "coupling.md (and README.md, rank 7, which warns this reads as AM optimization unless framed as "
                        "a contact-network law), edison/results/06-fluidized-powder-bed-lpbf.md, ods-lpbf-gifs/README.md "
                        "(Why a fluidized bed). " + SRC_MARX,
        prior_title="Prior work: non-spherical powders have been printed, but never with the spreading confound removed",
        prior_done=[
            "**Irregular powder in powder-bed fusion and DED**: Kirchner 2022 (water-atomized Fe, EB-PBF, over 99 %); "
            "Jackson 2020 (milled 316L, DED, 98.6 to 99.7 %); Field 2020 (irregular W, LPBF, 88.5 % against 97.3 %); "
            "Ning 2007 (irregular Cu needs over 550 m/s in cold spray against about 425 m/s for spheres).",
            "**Agitated recoaters for cohesive powder**: Drechsel 2024 (ultrasonically excited); Weissbach 2025 "
            "(oscillating roller).",
            "**Packing theory for non-spheres**: Baule 2013 (73 % for spherocylinders against 64 % for spheres, in "
            "bulk).",
            "**Vibrated granular packings**: AlMahri 2023 (Wadley and Deshpande, ARO).",
        ],
        prior_short=[
            "Shape changed along with size distribution, oxide and spreading.",
            "Still a blade, so spreading still filters which shapes arrive.",
            "Bulk packing, not a 30 µm layer that melts.",
            "No melting or consolidation.",
        ],
        gap="Gap: nobody has laid down spheres and non-spheres of one alloy, size and oxide the same way and asked when "
            "consolidation forgets the shape.",
        prior_notes=SRC_MARX,
        question_title="The question: which shape descriptors predict packing, contacts, absorption and fusion, and at "
                       "what energy does melting erase them?",
        question="At fixed alloy, size distribution and oxide content, which shape descriptors (aspect ratio, convexity, "
                 "roughness) predict a bed's packing topology, contact number, optical absorption and thermal coupling? "
                 "At what laser energy, relative to the fusion threshold, does melting erase those differences, and do "
                 "solid-state routes (sintering, binder jetting) keep them?",
        vary=[
            "Shape from one melt: rePowder spheres, the same spheres milled into flakes for set times, and blends; size "
            "cut and oxide matched and measured.",
            "Deposition: fluidized trough against a blade, for the shapes a blade can spread.",
            "Energy: single tracks and layers from below to well above the fusion threshold, with power and speed "
            "varied separately.",
            "A solid-state twin: the same layers sintered, where shape should persist.",
        ],
        measure=[
            "Bed: packing fraction and contact network (X-ray CT of a frozen layer), layer mass, roughness.",
            "Coupling: effective absorptivity (calorimetry), first-layer fusion, lack-of-fusion porosity.",
            "Solid state: neck growth and densification against time.",
        ],
        controls=[
            "Spheres through both the fluidized bed and the blade, to separate the bed's effect from shape's.",
            "Oxide and size matched and measured for every shape; blends to test interpolation.",
            "Falsified if, at matched packing, shape changes neither the fusion threshold nor sintering kinetics. That "
            "null (Marx's intuition) would still free non-spherical feedstock for fully melted routes.",
        ],
        first_step="First step: a bench fluidized cell and single-layer tests, not a printer retrofit, with spheres and "
                   "milled flakes of one Al alloy. Risk: fine, cohesive (Geldart C) powders channel unless vibrated or "
                   "sonicated (Xu and Zhu 2006).",
        question_notes="Edison 03's menu for this question: a thin-bed shape-jamming map, 'when does a melt erase the "
                       "powder's shape memory', and whether atomization can make a reproducible shape (go/no-go: if "
                       "non-sphericity costs unacceptable oxide pickup, stop and study sorting, coating or blending). "
                       + SRC_MARX,
        videos=[("shape_memory", "")],
        video_notes="Concept animation on byu-vcl's Aconity MIDI CAD; the trough, plenum and powder are concept parts. "
                    "Source: ods-lpbf-gifs/lpbf_gifs.py (the fluidized-bed scene, retold as idea 4). The insets are "
                    "drawn, not data.",
    ),
]


# ----------------------------------------------------------------------------------------------- what goes on the slides
# IDEAS above is the long form, and it lives in the speaker notes. ON_SLIDE is all the slides show. References are
# short forms of articles found by the Edison queries (feedstock-challenges/edison/ and refined-ideas/edison/ here, and
# two Edison sets that are not in this copy) and by full-text library searches (feedstock-challenges/papers/,
# portfolio/, and a literature folder that is not in this copy); the full citations are in each slide's notes.
ON_SLIDE = {
    "capture": dict(
        kicker="Idea 1 · What a freezing droplet captures",
        challenge_title="No law predicts whether a particle survives a freezing liquid, so every metal–particle pair is "
                        "tried alone",
        challenge_points=[
            "**Why it matters:** ODS alloys, nanocomposites and printability inoculants all need particles inside the "
            "solid, spread out",
            "**Still open:** pushing–engulfment theory is single-particle and, by its own review, qualitative",
            "**Why now:** one 100 g atomizer pour is thousands of separate freezing droplets, with particles metered in",
        ],
        challenge_refs=["Asthana & Tewari, J. Mater. Sci. 1993", "Martin et al., Nature 2017",
                        "Wilms, Laser AM of ODS steels, 2023"],
        prior_title="Particle capture has been studied one pair at a time, at slow fronts or inside a laser melt pool",
        prior_rows=[
            ("Pushing and engulfment at slow fronts", "Stefanescu 1988; Shangguan 1992; Wilde & Perepezko 2000",
             "One particle at a flat front; no rule across chemistries"),
            ("Ultrasound disperses particles in bulk melts", "Chen 2015; Mohammed 2023 (ARO)",
             "Slow fronts, one particle–metal pair per study"),
            ("Nanoparticle inoculants for printing", "Martin 2017; Lin 2019",
             "One pair at a time, inside a laser melt pool"),
            ("Particles through an atomizer", "Chen 2017; Jedynak 2024",
             "20 vol% SiC in the charge, about 3.5 % in the powder; the rest not traced"),
        ],
        question_title="Can one dimensionless map predict a particle's fate in a freezing droplet, for any metal and "
                       "any particle?",
        question_cards=dict(
            vary="Particle chemistry and size; matrix (Al, Mg, Cu); droplet size, which sets front speed",
            measure="Where each particle sits in sectioned droplets; a mass balance from feed to powder",
            falsified="A map fit on one metal fails on another with the same particles",
        ),
        question_refs=["Shi et al., Metall. Mater. Trans. A 2019", "Han et al., Crystals 2022",
                       "Jedynak et al., Mater. Res. Proc. 2024"],
    ),
    "selection": dict(
        kicker="Idea 2 · Which phase a freezing droplet selects",
        challenge_title="Which phase forms in a fast-freezing liquid is still calibrated one alloy family at a time",
        challenge_points=[
            "**Why it matters:** every weld, casting skin, spray deposit and printed part depends on it; AM is one user",
            "**Still open:** CALPHAD and Scheil assume equilibrium at the front, and no droplet-trained model has been "
            "tested on another process",
            "**Why now:** one lab can make the same melt into droplets, laser tracks and a casting, and test a model "
            "blind",
        ],
        challenge_refs=["Jones, Mater. Sci. Eng. A 1994", "Lavernia & Srivatsan, J. Mater. Sci. 2010",
                        "Rodgers et al., arXiv 2026"],
        prior_title="Droplet-size maps exist; no droplet-trained model has been tested blind on another process",
        prior_rows=[
            ("Size-sorted droplets as a rate series", "Norman 1997; Ilbagi 2011; Zheng 2009",
             "Rates inferred, one alloy series per study"),
            ("Selection maps beyond binaries", "Fukumoto & Kurz 1999; Mohammadpour 2020",
             "Each calibrated to its own alloys and process"),
            ("Droplets and laser data on one map", "Sahoo 2026 (Alberta thesis)",
             "Assembled after the fact, not predicted blind"),
            ("Autonomous phase-boundary mapping", "Ament 2021; Nelaturu 2024",
             "Not metals freezing; no transfer test"),
        ],
        question_title="Trained only on droplets, can one model predict the first phase in a laser track and a casting, "
                       "without refitting?",
        question_cards=dict(
            vary="Composition (Al–Fe, then a second family); size class; held-out alloys",
            measure="First phase per particle; cooling and undercooling per class, calibrated",
            falsified="It predicts held-out tracks and castings no better than Scheil plus cooling rate",
        ),
        question_refs=["Bocklund et al. (Beese), 2020", "Hesselmann et al., Addit. Manuf. 2022",
                       "Yang et al., J. Mater. Sci. 2021 (single-particle calorimetry)"],
    ),
    "inheritance": dict(
        kicker="Idea 3 · What the powder passes on",
        challenge_title="Rapid solidification writes states into powder; consolidation erases most of them, and no rule "
                        "says which survive",
        challenge_points=[
            "**Why it matters:** a designed powder is only worth making if its state survives into the part, by any "
            "route",
            "**Still open:** sintering, pressing and remelting each keep some states and reset others, shown case by "
            "case",
            "**Why now:** a 9 T hot press adds a driving force without adding heat: a new axis for the same question",
        ],
        challenge_refs=["Gutmanas, Prog. Mater. Sci. 1990", "Hesselmann et al., Addit. Manuf. 2022",
                        "Kesler et al. (ORNL, 9 T), J. Therm. Anal. Calorim. 2022"],
        prior_title="Retention is shown alloy by alloy; nobody has hot-pressed one powder at 0 T and 9 T and compared",
        prior_rows=[
            ("Rapidly solidified powders, consolidated", "Perepezko 2002; Sousa 2020 (with ARL)",
             "One alloy and one route at a time"),
            ("Oxide shells that become dispersoids (GARS)", "Rieken 2012; Saptarshi 2022",
             "One chemistry; depends on the heat treatment"),
            ("Strong fields select grains, shift phases", "Molodov & Bozzolo 2010; Kesler 2022",
             "Bulk metal and steel, not designed powder"),
            ("Melt-spun MnBi, field-annealed", "Gabay 2020",
             "Field after densification; no matched 0 T and 9 T"),
        ],
        question_title="Which particle states survive, transform or reset along a measured temperature, pressure and "
                       "field history?",
        question_cards=dict(
            vary="Powder state (size, solute, dispersoids, film); route; 0 or 9 T on Al, and Zn or Bi",
            measure="State before and after: XRD, DSC, EBSD texture, TEM; oxygen",
            falsified="Time at temperature alone sets the final state, or 9 T moves cubic Al but not Zn or Bi",
        ),
        question_refs=["Molodov & Bozzolo, Acta Mater. 2010", "Gabay et al., J. Alloys Compd. 2020",
                       "Mitsui et al., ISIJ Int. 2022"],
    ),
    "shape": dict(
        kicker="Idea 4 · When a powder's shape stops mattering",
        challenge_title="Powder is made spherical because blades spread spheres, not because melting needs them",
        challenge_points=[
            "**Why it matters:** milled, flake, recycled and mechanically alloyed powders are dismissed before anyone "
            "melts them",
            "**Still open:** every shape comparison so far also changed size, oxide or spreading",
            "**Why now:** a fluidized layer removes the blade, so shape can be varied on its own",
        ],
        challenge_refs=["Anderson et al., Curr. Opin. Solid State Mater. Sci. 2018", "Kirchner et al., Materials 2022",
                        "Field et al., Metall. Mater. Trans. A 2020"],
        prior_title="Non-spherical powders have been printed, but never with the spreading confound removed",
        prior_rows=[
            ("Irregular powder in PBF and DED", "Kirchner 2022; Jackson 2020; Field 2020",
             "Shape changed along with size, oxide and spreading"),
            ("Agitated recoaters for cohesive powder", "Drechsel 2024; Weissbach 2025",
             "Still a blade, so spreading still filters shape"),
            ("Packing theory for non-spheres", "Baule 2013",
             "Bulk packing, not a thin layer that melts"),
            ("High-frequency vibration of granular packings", "AlMahri et al. 2023 (ARO)",
             "No melting or consolidation"),
        ],
        question_title="Which shape descriptors predict packing, contacts, absorption and fusion, and when does melting "
                       "erase them?",
        question_cards=dict(
            vary="Shape at fixed alloy, size and oxide (spheres, milled flakes); laser energy",
            measure="Packing and contacts (CT); absorptivity; fusion threshold; sintering necks",
            falsified="At matched packing, shape changes nothing: the null hypothesis",
        ),
        question_refs=["Wischeropp et al., Addit. Manuf. 2019", "Meier et al., J. Mater. Process. Technol. 2019",
                       "Ning et al., Appl. Surf. Sci. 2007"],
    ),
}

# Citations in full, for the notes (the slides carry only author and year).
FULL_REFS = {
    "capture": "Full citations: Asthana and Tewari, J. Mater. Sci. 28, 5414 (1993). Stefanescu et al., Metall. Trans. A "
               "19, 2847 (1988). Shangguan, Ahuja and Stefanescu, Metall. Trans. A 23, 669 (1992). Wilde and Perepezko, "
               "Mater. Sci. Eng. A 283, 25 (2000). Han, Liu, Peng and Liu, Crystals 12, 1421 (2022). Shi, Meier and Luo, "
               "Metall. Mater. Trans. A 50, 3736 (2019). Chen et al., Nature 528, 539 (2015). Mohammed et al., J. Mater. "
               "Res. Technol. 25, 2405 (2023), Agarwal's group under ARO W911NF-19-1-0097 in Marx's program "
               "(portfolio/README.md). Martin et al., Nature 549, 365 (2017). Lin et al., Nat. Commun. 10, 4124 (2019). "
               "Chen et al., Appl. Sci. 7, 250 (2017). Jedynak et al., Mater. Res. Proc. 41, 156 (2024). Gupta, Mohamed, "
               "Lavernia and Srivatsan, J. Mater. Sci. 28, 2245 (1993). Wilms, Laser additive manufacturing of "
               "oxide-dispersion strengthened steels (thesis, 2023), doi:10.25926/buw/0-178.",
    "selection": "Full citations: H. Jones, Mater. Sci. Eng. A 179-180, 1 (1994), doi:10.1016/0921-5093(94)90154-6. "
                 "Lavernia and Srivatsan, J. Mater. Sci. 45, 287 (2010). Bocklund, Bobbio, Otis, Beese and Liu, "
                 "arXiv:2001.11611 (2020). Sun et al., MaterialsMap, Materialia (2024), doi:10.1016/j.mtla.2024.102153. "
                 "Zheng, Lin, Zhou and Lavernia, Metall. Mater. Trans. B 40, 995 (2009). Leonard et al., Mater. Des. 182, "
                 "108094 (2019). Perepezko, Sebright, Höckel and Wilde, Mater. Sci. Eng. A 326, 144 (2002). Bogno, "
                 "Delshad Khatibi, Henein and Gandin, arXiv (2016), nucleation undercooling in Al–Cu droplets. Thoma et "
                 "al., Metals 13, 1317 (2023). Hesselmann et al., Addit. Manuf. 57, 102959 (2022). Stan-Głowińska et al., "
                 "J. Mater. Sci. (2017), doi:10.1007/s10853-017-1011-z. Rodgers et al., arXiv:2605.17576 (2026), Al–Ag "
                 "near absolute stability. Norman et al., Mater. Sci. Eng. A 226-228, 48 (1997). Ilbagi et al., J. Phys. "
                 "Conf. Ser. 327, 012010 (2011). Henein, Mater. Sci. Eng. A 326, 92 (2002). Fukumoto and Kurz, ISIJ Int. "
                 "39, 1270 (1999). Mohammadpour and Phillion, IOP Conf. Ser. Mater. Sci. Eng. 861, 012005 (2020). Sahoo, "
                 "PhD thesis, University of Alberta (2026), process-unified microstructure selection maps of "
                 "Al–10Si–0.4Sc. Ament et al., Sci. Adv. 7, eabg4930 (2021). Nelaturu et al., Mater. Sci. Eng. A 891, "
                 "145945 (2024). Yang et al., J. Mater. Sci. 56, 12881 (2021).",
    "inheritance": "Full citations: Gutmanas, Prog. Mater. Sci. 34, 261 (1990), doi:10.1016/0079-6425(90)90003-r. "
                   "Hesselmann et al., Addit. Manuf. 57, 102959 (2022). Munir, Anselmi-Tamburini and Ohyanagi, J. Mater. "
                   "Sci. 41, 763 (2006). Perepezko, Sebright, Höckel and Wilde, Mater. Sci. Eng. A 326, 144 (2002). Sousa, "
                   "Walde, Champagne, Nardi, Sisson and Cote, Coatings 10, 1035 (2020). Rieken et al., J. Nucl. Mater. "
                   "428, 65 (2012). Saptarshi et al., JOM 74, 3303 (2022). Molodov and Bozzolo, Acta Mater. 58, 3568 "
                   "(2010). Jacobson and McKittrick, Mater. Sci. Eng. R 11, 355 (1994). Kesler et al., J. Therm. Anal. "
                   "Calorim. 147, 7449 (2022). Gabay, Hadjipanayis and Cui, J. Alloys Compd. 822, 153663 (2020). Mitsui "
                   "et al., ISIJ Int. 62, 413 (2022).",
    "shape": "Full citations: Anderson, White and Dehoff, Curr. Opin. Solid State Mater. Sci. 22, 8 (2018). Kirchner et al., "
             "Materials 15, 1567 (2022). Jackson et al., CIRP J. Manuf. Sci. Technol. 31, 233 (2020). Field et al., "
             "Metall. Mater. Trans. A 51, 1367 (2020). Ning, Jang and Kim, Appl. Surf. Sci. 253, 7449 (2007). Drechsel "
             "et al., Powder Technol. 432, 119153 (2024). Weissbach et al., arXiv:2504.18981 (2025). Baule et al., Nat. "
             "Commun. 4, 2194 (2013). AlMahri et al., PNAS 120, e2306209120 (2023), Wadley and Deshpande under ARO "
             "W911NF-19-1-0075 (portfolio/README.md). Wischeropp et al., Addit. Manuf. 28, 176 (2019). Meier et al., J. "
             "Mater. Process. Technol. 266, 484 (2019). Xu and Zhu, Powder Technol. 161, 135 (2006).",
}
for _idea in IDEAS:
    _idea["prior_notes"] = FULL_REFS[_idea["slug"]] + " " + _idea["prior_notes"]


# ----------------------------------------------------------------------------------------------- theory, simulation, experiment
# How each question is answered: theory sets the axes and predicts where the boundaries should fall, simulation says
# what to expect (open-source runs now, the commercial tools a funded project would use at scale), and the experiment
# on the rePowder decides. The preliminary results (simulation notes, not in this copy) close each animation. The strip under the question
# cards carries one line per column; the notes and the closing slide carry the rest.
STRIP_H = 1.32

APPROACH = {
    "capture": dict(
        theory="Critical capture speed against each droplet's front speed",
        simulation="Which particles survive the melt (thermochemistry); phase-field at scale",
        experiment="Doser-fed particles; sectioned droplets; a full mass balance",
        notes=[
            "Theory: classic single-particle capture models (Shangguan–Ahuja–Stefanescu 1992, and a van der Waals "
            "(Hamaker) force against lubrication drag) give a critical front speed V_cr for each particle and metal. A "
            "droplet heat balance (Ranz–Marshall in argon) gives each sieve class's front speed after recalescence: about "
            "6.3 mm/s at 20 µm, 2.7 at 50 µm, 1.4 at 100 µm and 0.8 at 200 µm for Al.",
            "Preliminary result (simulations/capture-theory/): for 50 nm oxides the four sieve classes straddle "
            "V_front/V_cr = 1 (Al–Al2O3, Cu–Y2O3 and Mg–Y2O3 engulfed below 38 µm, pushed above; Al–Y2O3 pushed in every "
            "class), and 1 µm particles are engulfed everywhere. The Hamaker model calls every 50 nm oxide point engulfed, "
            "so the two classic models disagree exactly where the experiment measures, and the Cu and Mg tests separate "
            "them (2x against 7-11x more engulfing than Al).",
            "Thermochemistry (NIST-JANAF; estimates hatched): SiC reacts to Al4C3 in Al once Si dilutes, TiC and "
            "Al2O3-in-Mg react, and Y2O3 in Al may go to Al3Y or YAlO3. CALPHAD with oxide databases (Thermo-Calc TCOX and "
            "TCAL, or FactSage) should settle those before particles are bought; open: pycalphad or OpenCalphad.",
            "At scale: phase-field of a particle at a dendritic front (MICRESS; open: PRISMS-PF or MOOSE) and CFD of particle "
            "entry into the stream (Fluent or FLOW-3D; open: Basilisk or OpenFOAM).",
            "The experiment decides which model, if either, holds: sectioned droplets per size class, particle positions "
            "(pushed to the last liquid, engulfed, clustered), and a mass balance from feed to powder.",
        ],
    ),
    "selection": dict(
        theory="A droplet heat balance turns each size class into a cooling rate",
        simulation="CALPHAD and Scheil for Al–Fe with Al₆Fe; CFD of the film",
        experiment="Phase per size class, then a blind test on tracks and castings",
        notes=[
            "Simulation of the instrument (simulations/atomizer-cfd/): Basilisk volume-of-fluid, 2-D, of a 72 µm liquid-Al "
            "film on the 40 kHz plate. Faraday waves grow at 20 kHz with Lang's 179 µm wavelength, and crests pinch off "
            "into 54-56 µm drops (Lang: 61 µm) at 20 µm plate amplitude. At scale: 3-D with the melt stream in ANSYS Fluent "
            "VOF or FLOW-3D, after measuring the plate's real amplitude (another converter measured 2.4-8 µm).",
            "Theory and CALPHAD (simulations/selection-calphad/): pycalphad and scheil on the open Sundman et al. 2009 "
            "Al-Fe database put the stable eutectic at 653.9 C and 1.82 wt% Fe. A metastable Al6Fe fitted to the published "
            "metastable eutectic sits 1.6 K lower, so thermodynamics cannot choose; the race is kinetic. Al-2Fe and Al-4Fe "
            "freeze 90-100 % as eutectic. At scale: Thermo-Calc TCAL with an assessed Al6Fe, its Scheil and TC-PRISMA "
            "modules, and phase-field (MICRESS; open: PRISMS-PF).",
            "Heat balance: about 2-3e5 K/s at 20 µm, 4-6e4 at 50 µm, 1-2e4 at 100 µm and 2-5e3 at 200 µm. The drop-tube "
            "change in constitution (150-212 µm, about 1-2e3 K/s) sits beyond the >90 µm class, and Edison's sources put "
            "the Al13Fe4-to-Al6Fe switch at only 1-3 K/s in castings. So with Al-Fe every class below 90 µm is on one "
            "side: keep the coarse tail, or start with an alloy whose transition falls at 1e4-1e5 K/s (Al-Si is the "
            "fallback). The feasibility screen in the plan is now a calculation.",
            "The experiment decides: the phase in each sieve class (XRD, EBSD on sectioned particles), cooling and "
            "undercooling calibrated per class, then the frozen model tested blind on laser tracks and a wedge casting.",
        ],
    ),
    "inheritance": dict(
        theory="Field pressure Δχ·B²/2μ₀ against the curvature pressure",
        simulation="Precipitation kinetics (Kampmann–Wagner) through each hot-press cycle",
        experiment="One melt split: 0 T and 9 T pressing, SPS, laser remelting",
        notes=[
            "Simulation (simulations/inheritance-kinetics/): kawin, an open Kampmann-Wagner code on pycalphad, with an open "
            "Al-Sc-Zr database. A fully supersaturated Al-0.4Sc powder spends 98-99 % of its supersaturation on every path. "
            "At the same 30 min hold at 450 C, a 20 K/min ramp leaves 14x more, 2.6x smaller Al3Sc than instant heating "
            "(2.9e21 against 2.0e20 per m3; 8.5 against 21.6 nm). A ramp to 550 C coarsens the population about 300-fold in "
            "number. So the path, not only temperature and time, sets what the powder passes on. Two kawin bugs that "
            "matter for ramps were patched in the script. At scale: TC-PRISMA or MatCalc, with DICTRA for diffusion.",
            "Theory for the 9 T arm: the field's pressure on a boundary is dchi*B^2/(2*mu0): 0.16 kJ/m3 for Zn, 0.38 Ti, "
            "0.56 Zr and 0.74 Bi at 9 T, zero for cubic Al. At 1-10 µm grain sizes, curvature (30-2000 kJ/m3) and Al3Sc "
            "pinning (85-820 kJ/m3) are 40 to 10,000 times larger. So 9 T can't steer fine-grained powder: compare "
            "texture, coarsen first, and consider Bi (about 5x Zn's push, melts at 271 C) as the positive control. Edison "
            "could not verify the Zn, Zr or Bi anisotropies, so they are sensitivity values.",
            "The experiment decides: one melt's powder split by size class into identical lots, consolidated along "
            "measured histories (0 T and 9 T hot pressing, SPS, laser remelting), with each state variable "
            "(supersaturation, precipitates, cells, oxide film, grain size and texture) measured before and after.",
        ],
    ),
    "shape": dict(
        theory="Packing of non-spheres; absorption by multiple reflection",
        simulation="DEM packing of spheres, flakes and rods; ray-traced absorptance",
        experiment="Fluidized layers of spheres against flakes; scan and sinter",
        notes=[
            "Simulation (simulations/shape-dem/): LAMMPS DEM dropped 1000 particles per bed, spheres, 7-sphere flakes and "
            "4-sphere rods with the same volume-equivalent sizes (d50 38 µm), with no blade and no cohesion. Packing "
            "fraction 0.60, 0.49 and 0.53; neighbors per particle 5.0, 5.4 and 5.8. A vibrated floor packed every shape "
            "about 0.03 tighter.",
            "Ray tracing (Monte Carlo, Fresnel, 1064 nm; checked against Boley et al. 2015): absorptance 0.68, 0.70 and "
            "0.68 for 316L (flat 0.34), 0.29, 0.29 and 0.28 for Al (flat 0.05). Shape moves absorptance by 0.02 at most, "
            "about the spread between quarters of one bed. So for optics Marx's null holds; shape still changes how much "
            "metal sits under the beam (17 % less for flakes) and how many contacts carry heat, which matter once the "
            "powder melts or sinters.",
            "At scale: EDEM or Rocky DEM for real particle shapes, CFD-DEM for the fluidizing gas (Barracuda; open: MFiX), "
            "and melt-pool CFD on the DEM beds (FLOW-3D AM; open: OpenFOAM-based solvers).",
            "The experiment decides: spheres and milled flakes of one alloy, laid down by the same fluidized layer at "
            "matched size and oxide, then scanned and sintered; density, track shape and contact-network measures against "
            "the shape descriptors.",
        ],
    ),
}

# The closing slide: one row per idea. Columns: theory, simulation (open source now; commercial at scale), experiment.
APPROACH_ROWS = [
    ("1 · Capture", "Critical capture speed against front speed", "Thermochemistry now; Thermo-Calc and MICRESS at scale",
     "Doser-fed particles, sectioned droplets"),
    ("2 · Selection", "Droplet heat balance; driving forces", "pycalphad, Basilisk CFD now; Thermo-Calc, Fluent at scale",
     "Phase per size class; blind transfer test"),
    ("3 · Inheritance", "Field pressure against curvature pressure", "kawin now; TC-PRISMA or MatCalc at scale",
     "Split melt: 0 T and 9 T press, SPS, laser"),
    ("4 · Shape", "Packing of non-spheres; multiple reflection", "LAMMPS DEM, ray tracing now; EDEM or Rocky at scale",
     "Fluidized layers: spheres against flakes"),
]
APPROACH_NOTES = [
    "One loop for all four questions. Theory sets the dimensionless axes and the null hypothesis; simulation turns it "
    "into predictions for this instrument and these alloys, with error bars, and says where to sample first; the "
    "experiment on the rePowder decides, and a closed loop picks the next condition where model and data disagree most.",
    "Each model is frozen before its test. Where it fails says which physics the theory leaves out, and that is the "
    "transferable result: AM and atomization are the instrument, not the product (Marx, 1:20 PM follow-up).",
    "Preliminary open-source runs (simulations/README.md) close each animation: capture theory; Basilisk CFD of the film "
    "and pycalphad CALPHAD for Al-Fe; kawin precipitation and the 9 T field pressure; LAMMPS DEM and ray tracing.",
    "What they already changed: the droplet classes straddle the capture boundary for 50 nm oxides and the two classic "
    "models disagree there; with Al-Fe every class below 90 µm sits on one side of the published change, so keep the "
    "coarse tail or pick another alloy; 9 T can't steer fine-grained powder, so compare texture and consider Bi over Zn; "
    "shape barely changes absorptance, so look at melting and sintering.",
    "Commercial tools a funded project would add where the open ones run out: Thermo-Calc (TCAL, TCOX, Scheil, DICTRA, "
    "TC-PRISMA), MICRESS, ANSYS Fluent or FLOW-3D, EDEM or Rocky DEM. Which methods and why: simulations/edison/digest.md.",
]


def approach_strip(slide, slug, y):
    """Under the question cards: THEORY -> SIMULATION -> EXPERIMENT, one line or two each."""
    a = APPROACH[slug]
    cw, gap = 3.75, 0.29
    textbox(slide, X0, y, TEXT_W, 0.3, "HOW WE'D ANSWER IT  ·  preliminary results close the animation", size=12,
            color=MUTED, bold=True)
    for i, (label, key) in enumerate((("1 · Theory", "theory"), ("2 · Simulation", "simulation"),
                                      ("3 · Experiment", "experiment"))):
        x = X0 + i * (cw + gap)
        hline(slide, x, y + 0.36, cw, color=ORANGE if key == "experiment" else NAVY, width=2.0)
        textbox(slide, x, y + 0.42, cw, 0.28, label.upper(), size=12, bold=True,
                color=ORANGE if key == "experiment" else NAVY)
        textbox(slide, x, y + 0.68, cw, STRIP_H - 0.68, a[key], size=15, color=INK, line_spacing=1.0)


def approach_slide(prs, number):
    """The closing slide: how theory, simulation and experiment share the work across the four questions."""
    s, body_y = text_slide(prs, "All four ideas", "Theory, simulation, experiment",
                           "Theory says where to look, simulation what to expect, and the experiment decides", number)
    cols = [(X0, 2.0, ""), (X0 + 2.05, 3.05, "THEORY"), (X0 + 5.2, 3.75, "SIMULATION · OPEN NOW, COMMERCIAL AT SCALE"),
            (X0 + 9.05, 2.78, "EXPERIMENT")]
    for x, w, head in cols:
        if head:
            textbox(s, x, body_y, w, 0.3, head, size=12, bold=True, color=ORANGE if head == "EXPERIMENT" else NAVY)
    row_h = (REFS_Y - 0.1 - (body_y + 0.4)) / len(APPROACH_ROWS)
    for r, row in enumerate(APPROACH_ROWS):
        y = body_y + 0.4 + r * row_h
        hline(s, X0, y, TEXT_W)
        for c, ((x, w, _), text) in enumerate(zip(cols, row)):
            textbox(s, x, y + 0.1, w - 0.15, row_h - 0.15, text, size=18 if c == 0 else 16,
                    color=NAVY if c == 0 else INK, bold=c == 0, line_spacing=1.0)
    hline(s, X0, REFS_Y, TEXT_W)
    textbox(s, X0, REFS_Y + 0.06, TEXT_W - 0.6, 0.62,
            "Disagreement between the frozen model and the experiment is the result: it says which physics the theory "
            "leaves out. Details: simulations/README.md.", size=12, color=MUTED)
    s.notes_slide.notes_text_frame.text = "\n".join(
        [f"How theory, simulation and experiment share the work (slide {number}).", ""] + ["- " + _plain(t) for t in APPROACH_NOTES])
    return s


# ----------------------------------------------------------------------------------------------- build
def ensure_mp4s():
    MP4_DIR.mkdir(exist_ok=True)
    names = [n for idea in IDEAS for n, _ in idea["videos"]]
    missing = [n for n in names if not (MP4_DIR / f"{n}.mp4").exists()]
    if not missing:
        return
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        import imageio_ffmpeg  # noqa: PLC0415

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    for n in missing:
        gif = GIF_OUT / f"{n}.gif"
        print("rendering", gif.name, "->", (MP4_DIR / f"{n}.mp4").name)
        subprocess.run(
            [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(gif), "-movflags", "+faststart",
             "-pix_fmt", "yuv420p", "-vf", "fps=15,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264",
             "-crf", "23", "-preset", "medium", str(MP4_DIR / f"{n}.mp4")],
            check=True,
        )


# An idea with two animations would get one full-screen slide each; these tags would tell their preview files apart.
VIDEO_TAGS = {}


def plan():
    """[(preview name, builder)] in slide order."""
    out = []
    for idea in IDEAS:
        for kind, fn in (("challenge", challenge_slide), ("prior-work", prior_slide), ("question", question_slide)):
            out.append((f"{idea['slug']}-{kind}", lambda prs, n, idea=idea, fn=fn: fn(prs, idea, n)))
        for name, _ in idea["videos"]:
            tag = f"-{VIDEO_TAGS[name]}" if name in VIDEO_TAGS else ""
            out.append((f"{idea['slug']}-video{tag}",
                        lambda prs, n, idea=idea, name=name: video_slide(prs, idea, name, n)))
    out.append(("approach", lambda prs, n: approach_slide(prs, n)))
    return [(f"slide-{i:02d}-{name}", fn) for i, (name, fn) in enumerate(out, start=1)]


def build():
    ensure_mp4s()
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    slides = plan()
    for n, (_, fn) in enumerate(slides, start=1):
        fn(prs, n)
    prs.save(DECK)
    print("wrote", DECK.name, f"({DECK.stat().st_size / 1e6:.1f} MB, {len(slides)} slides)")


def previews():
    """Render slides/*.png through LibreOffice (poster frames stand in for the videos)."""
    import tempfile  # noqa: PLC0415

    SLIDES_DIR.mkdir(exist_ok=True)
    for old in SLIDES_DIR.glob("slide-*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(DECK)], check=True,
                       stdout=subprocess.DEVNULL)
        pdf = Path(tmp) / (DECK.stem + ".pdf")
        subprocess.run(["pdftoppm", "-png", "-r", "110", str(pdf), str(Path(tmp) / "s")], check=True)
        pngs = sorted(Path(tmp).glob("s-*.png"))
        names = [name for name, _ in plan()]
        assert len(pngs) == len(names), (len(pngs), len(names))
        for png, name in zip(pngs, names):
            shutil.move(str(png), SLIDES_DIR / f"{name}.png")
    print("wrote", len(names), "previews to", SLIDES_DIR.name + "/")


def contact_sheet(cols=4, tile_w=600):
    """All the slide previews on one sheet, in order (contact-sheet.png)."""
    from PIL import Image  # noqa: PLC0415

    pngs = sorted(SLIDES_DIR.glob("slide-*.png"))
    first = Image.open(pngs[0])
    tw, th = tile_w, round(tile_w * first.height / first.width)
    pad = 12
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (225, 229, 234))
    for i, png in enumerate(pngs):
        tile = Image.open(png).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(tile, (pad + (i % cols) * (tw + pad), pad + (i // cols) * (th + pad)))
    sheet.save(HERE / "contact-sheet.png", optimize=True)
    print("wrote contact-sheet.png", f"({len(pngs)} slides)")


if __name__ == "__main__":
    build()
    if "--previews" in sys.argv[1:]:
        previews()
        contact_sheet()
