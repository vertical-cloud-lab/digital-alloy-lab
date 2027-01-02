"""Render the background slide on ultrasonic dispersion of nanoparticles in molten metal
(Xiaochun Li's group) for the Jacob Marx conversation in private issue 89.

Outputs, next to this script:

- ``li-group-ultrasonic-dispersion-background.png`` (1920 x 1080)
- ``li-group-ultrasonic-dispersion-background.pptx`` (the image as one slide)

Public copy for DAL (Dec 15, 2026): ``figs/`` holds captioned placeholders in place of the
panels cropped from the two papers: Yang & Li, J. Manuf. Sci. Eng. 129, 497 (2007) and Chen et al.,
Nature 528, 539 (2015). Every number on the slide is quoted from those papers or
from Lin et al., Nat. Commun. 10, 4124 (2019). Run with ``python make_li_slide.py``;
needs matplotlib and python-pptx.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = Path(__file__).parent
FIGS = HERE / "figs"
STEM = "li-group-ultrasonic-dispersion-background"

ORANGE = "#eb6834"
INK = "#1f2933"
MUTED = "#52606d"
PANEL = "#f3f5f7"
LINE = "#c5ccd3"
NAVY = "#002e5d"  # BYU navy

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 14})


def image(fig, name, x, y, w):
    """Place figs/<name> with its lower-left corner at (x, y) slide units, width w."""
    img = mpimg.imread(FIGS / name)
    h = w * img.shape[0] / img.shape[1]
    ax = fig.add_axes([x / 192, y / 108, w / 192, h / 108])
    ax.imshow(img)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(LINE)
    return h


def column(ax, x, w, heading, sub):
    ax.add_patch(FancyBboxPatch((x, 24.5), w, 69, boxstyle="round,pad=0,rounding_size=1.2", fc=PANEL, ec=LINE, lw=1.2))
    ax.text(x + 1.5, 91, heading, fontsize=17, fontweight="bold", color=NAVY, va="center")
    ax.text(x + 1.5, 88, sub, fontsize=12, color=MUTED, va="center", style="italic")


def bullets(ax, x, y, items, fs=12.5, gap=1.0):
    """Stack bullet paragraphs downward from y; each item is a list of lines."""
    for lines in items:
        ax.text(x, y, "•", fontsize=fs, color=NAVY, va="top")
        ax.text(x + 1.8, y, "\n".join(lines), fontsize=fs, color=INK, va="top", linespacing=1.3)
        y -= len(lines) * fs * 0.185 + gap
    return y


def main():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 192)
    ax.set_ylim(0, 108)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 100), 192, 8, boxstyle="square,pad=0", fc=NAVY, ec="none"))
    ax.text(4, 104, "Background: ultrasonic cavitation disperses nanoparticles in molten metal",
            color="white", fontsize=25, fontweight="bold", va="center")
    ax.text(4, 96.5, "Xiaochun Li's group (Wisconsin, then UCLA) showed it works at low loading. "
            "Making printable powder from it is still open.", color=MUTED, fontsize=16, va="center")

    # ---- column 1: the problem
    column(ax, 4, 58, "The long-standing problem", "why nanoparticles and melts don't mix")
    bullets(ax, 6, 85, [
        ["Ceramic nanoparticles can strengthen a metal",
         "without the ductility loss of microparticles."],
        ["In a melt they cluster (van der Waals), float",
         "or sink, resist wetting, and a slow solidifying",
         "front pushes them into the grain boundaries."],
    ], fs=13)
    ax.text(6, 66.5, "“It is extremely difficult to disperse nanosized\n"
            "ceramic particles uniformly in molten aluminum.”",
            fontsize=13.5, color=NAVY, style="italic", va="top", linespacing=1.3)
    ax.text(6, 61, "Yang & Li, J. Manuf. Sci. Eng. 2007", fontsize=11.5, color=MUTED, va="top")
    image(fig, "yang2007-fig1-setup.png", 6, 26, 26.5)
    ax.text(35, 51, "Their setup:\n3.5 kW niobium\nprobe in a 1.2 kg\nA356 melt under\nargon, ~150 °C\nabove the melting\npoint, 1 h.\n\n"
            "Cavitation from a\nvibrating probe, as\non the rePowder\nsonotrode, but in\na crucible.",
            fontsize=12, color=INK, va="top", linespacing=1.3)

    # ---- column 2: aluminum, 2007
    column(ax, 65, 60, "Aluminum: A356 + 30 nm SiC", "Yang & Li, J. Manuf. Sci. Eng. 129, 497 (2007)")
    h1 = image(fig, "yang2007-fig2b-sem-2wt-sic.png", 67, 63, 27.5)
    image(fig, "yang2007-fig5a-strength.png", 96, 63, 27)
    ax.text(67, 63 + h1 + 0.6, "2 wt% SiC, dispersed (SEM)", fontsize=11, color=MUTED)
    ax.text(96, 63 + h1 + 0.6, "strength gain vs. SiC wt%", fontsize=11, color=MUTED)
    bullets(ax, 67, 60.5, [
        ["Transient cavitation implosions break up clusters,",
         "acoustic streaming stirs, and wetting of SiC by",
         "the melt improves (the authors' reading)."],
        ["1.0 to 1.5 wt% SiC: yield strength +100 to 135%,",
         "UTS +60 to 87% over as-cast A356."],
        ["At 2.0 wt% the gain fell to about 40%:",
         "microclusters remained."],
        ["Getting particles in was the bottleneck: they",
         "floated until cavitation pulled them under;",
         "pressed master-powder bars cracked and would",
         "not melt; sprayed nanoparticles clustered."],
    ], fs=12.5)

    # ---- column 3: magnesium, Nature 2015
    column(ax, 128, 60, "Magnesium: 14 vol% SiC", "Chen et al., Nature 528, 539 (2015)")
    h2 = image(fig, "chen2015-fig1b-sem-14vol-sic.png", 130, 66, 27.5)
    image(fig, "chen2015-fig1c-potential.png", 159, 63, 27)
    ax.text(130, 66 + h2 + 0.6, "14 vol% SiC in Mg (SEM, 400 nm bar)", fontsize=11, color=MUTED)
    ax.text(159, 63 - 2.2, "pair potential in the melt", fontsize=11, color=MUTED)
    bullets(ax, 130, 58.5, [
        ["20 kHz, 60 µm peak-to-peak ultrasound at 700 °C",
         "dispersed 1 vol% SiC; evaporating Mg then",
         "concentrated it to 14 vol%."],
        ["Still dispersed after ~4 h without ultrasound: an",
         "83° wetting angle sets a 3.9×10⁴ zJ barrier to",
         "contact, and kT (13.8 zJ) beats the weak van der",
         "Waals well (−12 zJ)."],
        ["Yield strength 710 MPa after HPT; 123 MPa at",
         "400 °C, about twice the best heat-resistant Mg."],
        ["Their caveats: ultrasound alone “is not effective",
         "for dispersing dense nanoparticles”, and at 1 vol%",
         "the slow front pushed particles to grain boundaries."],
    ], fs=12.5)

    # ---- bottom: what it means for feedstock
    ax.add_patch(FancyBboxPatch((4, 4), 184, 18.6, boxstyle="round,pad=0,rounding_size=1.2", fc="white", ec=NAVY, lw=2))
    ax.text(6, 21.3, "The same group, 2019 (Lin et al., Nat. Commun. 10, 4124), on making the powder:",
            fontsize=13.5, fontweight="bold", color=NAVY, va="top")
    ax.text(6, 18.4,
            "\u201cIt has been a long-standing problem to produce aluminum matrix nanocomposites (AMNCs) with a high "
            "density of dispersed nanoparticles \u2026 it is not\nfeasible to produce aluminum powders with dense dispersed "
            "nanoparticles by gas atomization of bulk AMNCs so far.\u201d",
            fontsize=13, color=INK, style="italic", va="top", linespacing=1.3)
    ax.text(6, 12.6,
            "Ultrasonic atomization spreads the melt as a thin film on a sonotrode vibrating at tens of kHz (cavitation there was imaged by "
            "Priyadarshi et al., Addit. Manuf. 2024,\nbut is still debated) and freezes each droplet in flight. A first rePowder trial with "
            "micron-size SiC kept only a few percent of it (Jedynak et al. 2024).",
            fontsize=12.5, color=INK, va="top", linespacing=1.3)
    ax.text(6, 7.4,
            "Open question: can that make the powder, and does a fast droplet front engulf the particles a slow casting "
            "front pushes?",
            fontsize=14, fontweight="bold", color=ORANGE, va="top")

    ax.text(4, 1.9, "Panels: placeholders for Yang & Li 2007 (doi:10.1115/1.2714583) and "
            "Chen et al. 2015 (doi:10.1038/nature16445).", fontsize=10.5, color=MUTED, va="center")
    ax.text(188, 1.9, "S. Baird, BYU Vertical Cloud Lab, Oct 2026", color=MUTED, fontsize=10.5, ha="right", va="center")

    png = HERE / f"{STEM}.png"
    fig.savefig(png, dpi=100)
    plt.close(fig)

    from pptx import Presentation
    from pptx.util import Emu

    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(str(png), 0, 0, width=prs.slide_width, height=prs.slide_height)
    prs.save(HERE / f"{STEM}.pptx")
    print("wrote", png)


if __name__ == "__main__":
    main()
