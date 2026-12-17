#!/usr/bin/env python3
"""Build the data package PDF for the 319-type Al-Si-Cu powder request (issue 480).

    python analysis.py && python recycle.py && python figures.py && python build_pdf.py

Writes ../al-si-cu-319-data-package.pdf and a PNG of every page in ../figures/pages/.
Numbers come from ../data/summary.json (analysis.py) and ../data/recycle_*.{json,csv} (recycle.py), so the PDF and
the README agree.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FIG = BASE / "figures"
OUT = BASE / "al-si-cu-319-data-package.pdf"
ROOT = HERE.parents[2]
S = json.loads((BASE / "data" / "summary.json").read_text())
R = json.loads((BASE / "data" / "recycle_summary.json").read_text())
LOOP = {r["estimate"]: r for r in csv.DictReader((BASE / "data" / "recycle_loop.csv").open())}
OPP = list(csv.DictReader((BASE / "data" / "oxygen_per_pass.csv").open()))


def lp(est: str, col: str) -> float:
    """A number from the recycle-loop table (data/recycle_loop.csv)."""
    return float(LOOP[est][col])


def opp(case: str, stream: str, share: float, col: str) -> str:
    """A cell from the oxygen-per-pass table (data/oxygen_per_pass.csv)."""
    for r in OPP:
        if r["case"] == case and r["stream"] == stream and float(r["share_of_charge"]) == share:
            return r[col]
    raise KeyError((case, stream, share, col))

# Fonts with full Unicode coverage (µ, ≥, ₂, ³), shipped with matplotlib.
FD = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DV", str(FD / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", str(FD / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVI", str(FD / "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

INK = colors.HexColor("#191919")
INK2 = colors.HexColor("#666666")
RULE = colors.HexColor("#d0d0d0")
TINT = colors.HexColor("#f3f6fb")
BLUE = colors.HexColor("#1757ac")

st = {
    "title": ParagraphStyle("title", fontName="DVB", fontSize=15.5, leading=19, textColor=INK, spaceAfter=3),
    "sub": ParagraphStyle("sub", fontName="DV", fontSize=8.2, leading=10.5, textColor=INK2, spaceAfter=8),
    "h": ParagraphStyle("h", fontName="DVB", fontSize=10.5, leading=13, textColor=BLUE, spaceBefore=7, spaceAfter=3),
    "b": ParagraphStyle("b", fontName="DV", fontSize=8.4, leading=11.2, textColor=INK, alignment=TA_LEFT,
                        spaceAfter=4),
    "li": ParagraphStyle("li", fontName="DV", fontSize=8.4, leading=11.2, textColor=INK, leftIndent=10,
                         bulletIndent=1, spaceAfter=2),
    "cap": ParagraphStyle("cap", fontName="DV", fontSize=7.2, leading=9.2, textColor=INK2, spaceAfter=5),
    "t": ParagraphStyle("t", fontName="DV", fontSize=7.4, leading=9.2, textColor=INK),
    "th": ParagraphStyle("th", fontName="DVB", fontSize=7.4, leading=9.2, textColor=INK),
    "key": ParagraphStyle("key", fontName="DV", fontSize=8.6, leading=11.6, textColor=INK, backColor=TINT,
                          borderPadding=(5, 6, 5, 6), spaceBefore=4, spaceAfter=8),
}

W = letter[0] - 1.3 * inch  # text width


def P(text: str, style: str = "b") -> Paragraph:
    return Paragraph(text, st[style])


def bullets(items: list[str]) -> list[Paragraph]:
    return [Paragraph(i, st["li"], bulletText="•") for i in items]


def img(name: str, width: float) -> Image:
    from PIL import Image as PI
    p = FIG / name if not str(name).startswith("/") else Path(name)
    w, h = PI.open(p).size
    return Image(str(p), width=width, height=width * h / w)


def table(rows: list[list[str]], widths: list[float], header: bool = True) -> Table:
    data = [[Paragraph(c, st["th"] if (header and i == 0) else st["t"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, hAlign="LEFT")
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK2),
             ("LINEBELOW", (0, 1), (-1, -1), 0.3, RULE), ("LEFTPADDING", (0, 0), (-1, -1), 3),
             ("RIGHTPADDING", (0, 0), (-1, -1), 3), ("TOPPADDING", (0, 0), (-1, -1), 2.2),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2)]
    t.setStyle(TableStyle(style))
    return t


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("DV", 6.8)
    canvas.setFillColor(INK2)
    canvas.drawString(0.65 * inch, 0.42 * inch,
                      "BYU Vertical Cloud Lab · rePOWDER data package for a 319-type Al-Si-Cu request · "
                      "2026-12-17 · preliminary")
    canvas.drawRightString(letter[0] - 0.65 * inch, 0.42 * inch, f"page {doc.page}")
    canvas.restoreState()


def build() -> None:
    sc = {r["estimate"]: r for r in S["yield_scenarios"]}
    cr = S["cup_route"]
    lots = {r["lot"]: r for r in S["lots"]}
    sieve = S["nab_sieve"]
    runs = S["runs_for_5kg"]
    story: list = []

    # ---------------------------------------------------------------- page 1: the machine and the runs so far
    story += [
        P("Ultrasonic atomization at BYU: what to expect for a 319-type Al-Si-Cu bar", "title"),
        P("Data package for an outside academic group's powder request (about 5 kg of 1-inch bar in, about 3 kg of "
          "15–63 µm powder wanted). Brigham Young University, Vertical Cloud Lab, December 17, 2026. Preliminary. Each "
          "number is labeled: <b>measurement</b>, <b>calculation</b> (from measurements), <b>literature</b>, or "
          "<b>estimate</b>.", "sub"),
        P("In short", "h"),
        P(f"<b>1. Rod fit.</b> 1-inch (25.4 mm) bar does not fit the crucible: the limit is 20 mm across. "
          f"<b>Please order 3/4-inch (19.05 mm) bar.</b><br/>"
          f"<b>2. Runs.</b> 300 g per run, so 5 kg of bar takes <b>{runs['300 g']} runs</b>, plus one tuning run.<br/>"
          f"<b>3. Yield.</b> One pass: <b>5–30 % of the bar</b> as 15–63 µm powder (mid {sc['mid']['yield_15_63_pct_of_bar_charged']:.0f} %), "
          f"{sc['low']['in_range_kg_from_5kg']:.2f}–{sc['high']['in_range_kg_from_5kg']:.1f} kg from 5 kg. <b>Re-charging the off-size</b> "
          f"raises that to {lp('low', 'pellets_kg_from_5kg'):.1f}–{lp('high', 'pellets_kg_from_5kg'):.1f} kg (mid {lp('mid', 'pellets_kg_from_5kg'):.1f} kg) "
          f"in more runs ({lp('mid', 'pellets_runs'):.0f} at mid instead of {lp('mid', 'one_pass_runs'):.0f}). 3 kg in range needs "
          f"{lp('high', 'pellets_bar_kg_for_3kg'):.0f}–{lp('low', 'pellets_bar_kg_for_3kg'):.0f} kg of bar with re-charging, "
          f"{sc['high']['bar_kg_for_3kg']:.0f}–{sc['low']['bar_kg_for_3kg']:.0f} kg without (estimates).<br/>"
          f"<b>4. Oxygen.</b> Modeled at about {lp('mid', 'one_pass_o_ppm'):.0f} ppm in one pass and {lp('mid', 'pellets_o_ppm'):.0f} ppm "
          f"on average with re-charging (worst run {lp('mid', 'pellets_max_run_o_ppm'):.0f} ppm) if the chamber stays near 50 ppm O₂ "
          f"(virgin AlSi10Mg: about 500 ppm; the AlSi10Mg powder spec "
          f"SAE AMS7018 allows 1,000 ppm for 20–63 µm). Not yet measured (page 5).<br/>"
          f"<b>5. Timing.</b> The atomizer should run by mid-February if its collection cup, damaged on Nov 13, "
          f"is repaired or a lab-built one is made in January (late February with AMAZEMET's replacement).", "key"),
        P("The machine", "h"),
        P("An AMAZEMET rePOWDER ultrasonic atomizer with the induction melting module, installed at BYU and commissioned "
          "on Sep 28, 2026. A 10 kW, 7 kHz induction coil heats a graphite crucible (225 cm³) to as much as 1300 °C under "
          "argon. A graphite sealing rod on the crucible's axis plugs a 0.5–0.7 mm nozzle in its floor. When the rod lifts, "
          "argon over-pressure pushes a thin stream of melt onto a plate (molybdenum for Al alloys) that vibrates at "
          "<b>40 kHz</b>. Capillary waves on the melt film throw off droplets. They freeze in flight through argon "
          "(about 20 ppm O₂ before the pour) and fall into a collection cup. An Al charge is 250–300 g. A run takes "
          "about an hour of hands-on work, and the pour itself 2–5 minutes."),
    ]
    photos = Table([[img(str(ROOT / "docs/static/images/run_melt.jpg"), W * 0.25),
                     img(str(ROOT / "docs/static/images/run_pour.jpg"), W * 0.25)]],
                   colWidths=[W * 0.27, W * 0.27], hAlign="LEFT")
    photos.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    cap = P("Left: looking down into the crucible, molten bronze (1300 °C) around the sealing rod; the solid charge "
            "stands in the ring between the rod and the wall. Right: the stream landing on the vibrating plate. "
            "Frames from the lab's run videos.", "cap")
    story += [Table([[photos, cap]], colWidths=[W * 0.56, W * 0.44],
                    style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)])]
    story += [
        P("Runs so far (Oct 2 to Nov 13, 2026)", "h"),
        table([
            ["Dates", "Alloy", "Runs", "Charge", "What happened (measurement where weighed, otherwise the run log)"],
            ["Oct 2–22", "Al 4047, Al 6063, Al (unrecorded)", "5", "169–180 g (3 logged)",
             "Some powder every run, but little. Set-up problems while the lab learned the machine: a pour too "
             "fast, a plate out of place, too little amplitude. The Al powder was not weighed."],
            ["Oct 27", "Nickel-aluminum bronze (C63000)", "1", "1,080 g",
             f"Atomized from the first seconds. Sieved: {sieve['oct27_lt250_pct_of_charge']:.0f} % of the charge below "
             f"250 µm, about {sieve['oct27_lt63_pct_of_charge_est']:.0f} % below 63 µm (calculation)."],
            ["Oct 28 – Nov 13", "C63000", "4", "816–952 g",
             "One good run (about 75 % of the charge as powder, by eye), one failed start, one generator trip, and on Nov 13 a run that made "
             "shot and damaged the collection cup. No run since."],
        ], [0.85 * inch, 1.45 * inch, 0.4 * inch, 0.7 * inch, W - 3.4 * inch]),
        Spacer(1, 4),
        P("SEM images, size distributions and shapes (5,937 bronze and 5,252 Al particles counted): pages 2–3. The estimate "
          "for your alloy: page 4. Re-charging the off-size, and oxygen: page 5. Rod fit and what we need from you: page 6.", "b"),
        PageBreak(),
    ]

    # ---------------------------------------------------------------- page 2: SEM
    story += [
        P("What the powder looks like", "h"),
        img("fig1_sem.png", W),
        P("The particles are mostly spherical. Some carry satellites, and there are a few elongated or fused drops. "
          "The bronze lot is the roundest and the most even; that run atomized from the first seconds, on a new "
          "plate. The Al lots came from early runs with set-up problems, so read them as a floor, "
          "not as what the machine can do. The close-ups show surface features: a patchy layer on the bronze, radial "
          "growth on a 4047 particle, and needles on a large 6063 particle. None of these has been identified yet.", "b"),
        Table([[img("fig3_shape.png", W * 0.48),
                [P("Roundness", "h"),
                 P("Of particles 32–250 µm, <b>89 %</b> of the bronze and <b>77 %</b> and <b>75 %</b> of the 4047 and 6063 have "
                   "an aspect ratio b/l of at least 0.9 (measurement). By dynamic image analysis, published ultrasonic "
                   "aluminum bronze from the same machine type had 82 %, and gas-atomized powder of the same alloy "
                   "43 % (literature: Müller et al. 2023, doi:10.1088/1757-899X/1296/1/012036). Image analysis and SEM "
                   "measure b/l differently, so compare these as a ranking, not number for number."),
                 P("<b>Not yet measured</b> on any lot: oxygen content, flow, apparent and tap density, chemistry "
                   "by size class, and laser-diffraction size distributions.")]]],
              colWidths=[W * 0.5, W * 0.5],
              style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
        PageBreak(),
    ]

    # ---------------------------------------------------------------- page 3: distributions
    nab, a63, a47 = lots["k7m2q9"], lots["4yghtr"], lots["c3k0n5"]
    story += [
        P("Size distributions", "h"),
        img("fig2_psd.png", W),
        P(f"<b>By SEM</b> (measurement): <b>{nab['mass_pct_15_63']:.1f} %</b> of the bronze powder's mass is in "
          f"15–63 µm, against <b>{a63['mass_pct_15_63']:.1f} %</b> for 6063 and <b>{a47['mass_pct_15_63']:.1f} %</b> "
          f"for 4047. Volume-weighted D50 is {nab['vol_d50_um']:.0f}, {a63['vol_d50_um']:.0f} and "
          f"{a47['vol_d50_um']:.0f} µm. Almost nothing is below 15 µm: under 0.1 % of the mass in every lot (particles "
          f"are counted from about 7–11 µm up). These "
          f"are shares of the collected powder, not of the charge. The Al runs weren't weighed, so their share of the "
          f"charge is unknown."),
        img("fig4_nab_sieve.png", W),
        P(f"<b>The only sieved powder.</b> The bronze from Oct 27 and 28 was sieved together. Of the powder below 250 µm, "
          f"<b>{sieve['lt63_pct_of_lt250_powder']:.1f} %</b> passed 63 µm, against "
          f"{nab['mass_pct_15_63'] / (100 - nab['mass_pct_gt250']) * 100:.0f} % by SEM. SEM's field-to-field spread on "
          f"that basis is about 16–59 %, so the sieve value is inside it. The SEM shares may run high (one possible "
          f"reason, not tested: fines may stick to the carbon tape better than large particles do), and the sieve is "
          f"the better number for the bronze. Laser diffraction on the next lots would settle it."),
        table([
            ["Lot", "Alloy and run", "Particles", "15–63 µm, % of powder (SEM)", "Volume D10 / D50 / D90, µm",
             "Count D50, µm"],
            *[[l, w, f"{lots[l]['particles']:,}",
               f"{lots[l]['mass_pct_15_63']:.1f} ({lots[l]['mass_pct_15_63_ci_particles']}; "
               f"{lots[l]['mass_pct_15_63_ci_fields']})",
               f"{lots[l]['vol_d10_um']:.0f} / {lots[l]['vol_d50_um']:.0f} / {lots[l]['vol_d90_um']:.0f}",
               f"{lots[l]['num_d50_um']:.0f}"]
              for l, w in [("k7m2q9", "C63000 bronze, Oct 27"), ("4yghtr", "Al 6063, Oct 6"), ("c3k0n5", "Al 4047, Oct 22"),
                           ("abc57t", "Al, run not recorded"), ("9fxeqt", "Al, run not recorded"),
                           ("09pol5", "Al, run not recorded †"), ("by02uy", "Al, run not recorded †"),
                           ("lo7ty1", "Al, run not recorded †")]],
        ], [0.65 * inch, 1.55 * inch, 0.65 * inch, 2.05 * inch, 1.35 * inch, W - 6.25 * inch]),
        P("Brackets: 95 % intervals from resampling particles; then from resampling SEM fields, which is wider and "
          "the fairer measure of sampling error. Particle counts from SEM fields with the lab's segmentation "
          "pipeline (ISO 9276-6 descriptors, edge-corrected). Mass is taken as diameter cubed. Lang's relation "
          "predicts the count median. † Burned-in image labels are counted as small particles; they barely move "
          "the mass shares but pull the count D50 down. Lot u23y78 (Oct 2) was imaged but not counted.", "cap"),
        PageBreak(),
    ]

    # ---------------------------------------------------------------- page 4: estimate for 319
    lr = S["mid_estimate_working"]
    story += [
        P("What to expect in 15–63 µm for a 319-type alloy", "h"),
        Table([[[
            P("Each estimate is the share of the <b>bar charged</b> that ends up as 15–63 µm powder."),
            *bullets([
                f"<b>Low, {sc['low']['yield_15_63_pct_of_bar_charged']:.0f} %:</b> the lab's Al runs as they were. SEM puts "
                f"{a47['mass_pct_15_63']:.0f}–{a63['mass_pct_15_63']:.0f} % of the Al powder in range. That method may "
                f"run high, and the Al runs made little powder (estimate from measurements).",
                f"<b>Mid, {sc['mid']['yield_15_63_pct_of_bar_charged']:.0f} %:</b> the lab's best weighed run, scaled to Al. Oct "
                f"27 put {sieve['oct27_lt63_pct_of_charge_est']:.0f} % of its charge below 63 µm. At 40 kHz an Al-Si-Cu "
                f"melt makes droplets about {lr['lang_ratio_al_over_nab']:.2f}× larger than bronze (Lang's capillary-wave "
                f"relation, literature). That keeps {lr['nab_in_range_kept_after_scaling']*100:.0f} % of the bronze's "
                f"in-range mass (calculation).",
                f"<b>Tuned setup, {sc['tuned']['yield_15_63_pct_of_bar_charged']:.0f} %:</b> no Al run has yet used the setup AMAZEMET's "
                f"trainer recommends for fine Al (reducing booster under a large Mo plate, slow pour). Our closest run's size "
                f"spread, scaled to Lang's median, puts 23.5 % of the powder in range; with 90 % of the charge atomized, about "
                f"20 % (calculation plus estimate). Published Al runs on AMAZEMET machines, scaled to 40 kHz, give 14–21 % "
                f"(Singh et al. 2026) to 49–65 % (Priyadarshi et al. 2024).",
                f"<b>High, {sc['high']['yield_15_63_pct_of_bar_charged']:.0f} %:</b> a tuned process, as published. Al-10Cu on a "
                f"rePOWDER had d50 65 µm (Ukabhai et al. 2025), so a little under half of it was below 63 µm (we use "
                f"40 %, as those sizes are from polished cross-sections, which read low), and a rePOWDER turned 77 % of a "
                f"bronze charge into powder (Müller et al. 2023): 0.40 × 0.77 ≈ 30 %. The lab hasn't reached this yet (literature).",
            ]),
        ], img("fig5_yield.png", W * 0.47)]], colWidths=[W * 0.52, W * 0.48],
            style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
        Spacer(1, 3),
        table([
            ["Estimate", "15–63 µm per pass, % of bar charged", "From 5 kg of bar: one pass",
             "From 5 kg: re-charging the off-size (foil packets / pressed pellets)", "Bar for 3 kg: one pass / re-charging (pellets)"],
            *[[n, f"{sc[e]['yield_15_63_pct_of_bar_charged']:.0f} %",
               f"{lp(e, 'one_pass_kg_from_5kg'):.2f} kg, {lp(e, 'one_pass_runs'):.0f} runs",
               f"{lp(e, 'foil_kg_from_5kg'):.2f} / <b>{lp(e, 'pellets_kg_from_5kg'):.2f} kg</b>, {lp(e, 'foil_runs'):.0f} / {lp(e, 'pellets_runs'):.0f} runs",
               f"{lp(e, 'one_pass_bar_kg_for_3kg'):.0f} kg / {lp(e, 'pellets_bar_kg_for_3kg'):.1f} kg"]
              for e, n in (("low", "Low"), ("mid", "Mid"), ("tuned", "Tuned setup"), ("high", "High"))],
        ], [0.85 * inch, 1.15 * inch, 1.3 * inch, 2.15 * inch, W - 5.45 * inch]),
        P("All kg columns allow 2 % of the bar for saw cuts. Re-charging puts the oversize, the shot above 250 µm, the "
          "metal left in the crucible and machining chips back into later runs, until the bar is used up or the oxygen "
          "cap stops it (estimates; page 5).", "cap"),
        P(f"<b>3 kg of 15–63 µm powder from 5 kg of bar would need 60 % of the bar in range:</b> twice the high estimate "
          f"for one pass. Re-charging the off-size closes much of the gap: from 5 kg, about {lp('mid', 'pellets_kg_from_5kg'):.1f} kg at mid, "
          f"{lp('tuned', 'pellets_kg_from_5kg'):.1f} kg with the tuned setup and {lp('high', 'pellets_kg_from_5kg'):.1f} kg at the high estimate. "
          f"The options are to order more bar (about {lp('tuned', 'pellets_bar_kg_for_3kg'):.0f} kg with re-charging if the tuned setup works, "
          f"{lp('mid', 'pellets_bar_kg_for_3kg'):.0f} kg at mid), to accept less powder, or to widen the cut. A weighed Al run in "
          f"January (page 6) will narrow the range before more bar is ordered.", "key"),
        P("What moves the distribution finer, and what we can change", "h"),
        *bullets([
            "<b>Frequency</b> sets the count median: d ≈ 0.34 (8πσ/ρf²)<super>1/3</super> (Lang 1962). That is about 94 µm at 20 kHz, "
            "<b>59 µm at 40 kHz</b> and 45 µm at 60 kHz for this alloy (calculation). Our unit is fixed at 40 kHz; "
            "60 kHz would need new hardware.",
            "<b>Melt flow rate</b> (nozzle bore, pour pressure) is our main lever. Less flow keeps the film thin; too "
            "much floods the plate. In molten solder, more feed raised the median from 118 to 143 µm (Wisutmethangoon "
            "et al. 2011, literature).",
            "<b>Amplitude:</b> enough to keep atomizing, but no more. Raising it from 60 to 90 % made the same solder "
            "coarser, 100 to 116 µm (literature).",
            "<b>Superheat:</b> a small effect on size (solder at 350 vs 270 °C: 130 vs 143 µm, literature); it mainly "
            "keeps the nozzle from clogging.",
            "<b>Where the stream lands:</b> a stream that misses the plate, or lands on a frozen lump, doesn't atomize "
            "(lab runs Oct 6, 8 and 21). A gauge now sets the plate height the same way every run.",
            "Lang's relation predicts the count median: 48 µm for bronze (the Oct 27 lot measured 47 µm) and 59 µm "
            "for this alloy (the 6063 lot measured 60 µm). What keeps most of the mass above 63 µm is a coarse tail, "
            "with volume D50 about 100 µm. Flooding, dripping and partial atomization make that tail, and the levers "
            "above act on it: the step from the low to the mid estimate.",
        ]),
        PageBreak(),
    ]

    # ---------------------------------------------------------------- page 5: re-charging the off-size, and oxygen
    ox = R["film_ppm_by_class_central"]
    fl = R["inflight_ppm_at_o2"]
    story += [
        P("Charging the off-size again, and what it does to oxygen", "h"),
        P("Everything outside 15–63 µm except the fines can go back into a later run: the oversize, the shot above 250 µm, "
          "the metal left in the crucible (cut below its oxide cap) and dry machining chips. The crucible is filled before "
          "pump-down, so revert goes in with the bar, on top of the slugs. At 7 kHz, loose powder barely couples to the "
          "field (skin depth 1–3 mm against 15–250 µm particles), so it has to be packed (calculation)."),
        table([
            ["Route", "Share of its metal back in a later pour (estimate)", "Can we do it now?"],
            ["Leftover metal and shot above 250 µm", "0.92 and 0.85", "Yes"],
            ["Oversize sealed in thin Al foil packets", "0.60", "Yes"],
            ["Oversize pressed into pellets, chips into pucks", "0.80 and 0.85 (chip briquettes in the literature: "
             "83–94 % without flux)", "Needs a press and die"],
            ["Oversize in cups bored from your bar, chips re-charged", "0.70 and 0.75", "Yes, but each cup uses 65 g of "
             "bar to carry 16 g of powder, so it adds little"],
            ["Loose powder into the liquid melt", "–", "No: the chamber has no feed port"],
        ], [2.6 * inch, 2.4 * inch, W - 5.0 * inch]),
        Spacer(1, 4),
        img("fig7_recycle_loop.png", W * 0.64),
        P("15–63 µm powder from 5 kg of bar: one pass, and re-charging by each route, 300 g per run (estimates). "
          f"The mid estimate goes from {lp('mid', 'one_pass_kg_from_5kg'):.2f} kg in {lp('mid', 'one_pass_runs'):.0f} runs to "
          f"{lp('mid', 'pellets_kg_from_5kg'):.2f} kg in {lp('mid', 'pellets_runs'):.0f} runs with pellets.", "cap"),
        P("Oxygen per pass (simulation; no lot has been measured yet)", "h"),
        *bullets([
            f"<b>Each re-melt carries the oxide film of what is charged:</b> about {ox['oversize_63_250']} ppm O on the "
            f"oversize, {ox['shot_gt250']} ppm on shot, {R['chip_film_ppm']} ppm on chips, and {ox['fines_lt15']:,} ppm on fines "
            f"below 15 µm (calculation, 4 nm film as measured on virgin AlSi10Mg powder, Raza et al. 2021). How much of it "
            f"reaches the new powder is the main unknown; we assume half.",
            f"<b>Pickup in flight follows the chamber's O₂ during the pour:</b> about {fl['50']['inventory']} ppm at 50 ppm "
            f"O₂, and {fl['240']['inventory']}–{fl['240']['bound']} ppm at the 240 ppm we read in one bronze pour.",
            f"<b>Result:</b> at 50 ppm O₂, shot, leftovers and chips can go round more than five times with the 15–63 µm "
            f"powder under 500 ppm, and the oversize {opp('central', '63-250 um oversize', 1.0, 'remelts_under_500')} times as a "
            f"whole charge or more than five as half of one. Fines would push it to "
            f"{int(opp('central', '<15 um fines', 1.0, 'pass_2_ppm')):,} ppm "
            f"on their first re-melt, so they never go back. If all the oxide is carried, the oversize as a whole charge "
            f"reaches {int(opp('conservative', '63-250 um oversize', 1.0, 'pass_2_ppm'))} ppm on its first re-melt. At 240 ppm "
            f"O₂ with a leak, fresh bar alone gives about {R['o2_240_leak_only_oversize']['share_1.0'][0]:,} ppm, and "
            f"{int(opp('pessimistic', '63-250 um oversize', 1.0, 'pass_1_ppm')):,} ppm with a 5 nm film, all oxide carried "
            f"and undried revert.",
        ]),
        img("fig8_oxygen_per_pass.png", W * 0.56),
        P("<b>What we will do:</b> hold the chamber under 50 ppm O₂ during the pour and log it every second, dry all "
          "revert, charge at most half revert while bar remains, and never re-charge fines or the oxide cap. Before your "
          "bar arrives, our own 4047 alloy goes through three passes in five runs (atomize, sieve, re-charge the off-size, atomize again) with O, N "
          "and H measured by inert gas fusion on each sieve cut of each pass. That measures the tuned setup's yield and "
          "the oxygen each pass adds.", "key"),
        PageBreak(),
    ]

    # ---------------------------------------------------------------- page 6: rod fit and what we need
    story += [
        P("Rod fit: please order 3/4-inch bar", "h"),
        Table([[[
            P("The charge stands in the ring between the sealing rod, on the crucible's axis, and the crucible wall. The "
              "lab's operating procedure allows <b>at most 20 mm across</b>; AMAZEMET's engineer gave the gap as "
              "\"around 20 mm\". Scaled from the furnace maker's drawing, the bore is about Ø57 mm and the rod about "
              "Ø12.6 mm, which leaves about 22 mm (calculation, not measured)."),
            *bullets([
                "<b>1-inch (25.4 mm) bar doesn't fit</b>, however short it is cut.",
                "<b>3/4-inch (19.05 mm) bar fits</b> with about 1 mm to spare. It is what we already run: our first "
                "bronze charges were slugs of 3/4-inch rod. Rods may stand above the crucible and sink as they melt.",
                "Turning 1-inch bar down to 3/4 inch here would lose <b>44 %</b> of it as chips. Quartering it lengthwise "
                "would lose about 15 % to saw cuts. The larger crucible would be a new part, AMAZEMET would have to "
                "confirm it fits this furnace, and its bore isn't documented.",
            ]),
        ], img("fig6_rod_fit.png", W * 0.44)]], colWidths=[W * 0.56, W * 0.44],
            style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]),
        P("Charge per run and number of runs", "h"),
        P(f"The crucible holds about 0.5 kg of liquid Al to the rim. The procedure calls for 250–300 g per Al run: a "
          f"smaller charge is gone before the plate is tuned, and a full crucible wears the plate out. We plan "
          f"<b>300 g per run</b>, three 125 mm pieces of 3/4-inch bar. That is the solid volume of our smaller bronze "
          f"charges, at a density of {S['density_used_g_cm3']:.2f} g/cm³ for this alloy (calculation from "
          f"composition). For 5 kg of bar: 5,000 g × 0.98 after saw cuts = 4,900 g, or 16.3 charges of 300 g, so "
          f"<b>{runs['300 g']} runs</b> of about {4900 / runs['300 g']:.0f} g ({runs['250 g']} runs at 250 g, "
          f"{runs['400 g']} at 400 g). Add one tuning run, and two or three runs per lab day."),
        P("What we need from you", "h"),
        *bullets([
            "<b>Bar diameter:</b> 3/4 inch (19.05 mm), at most 19.5 mm with its tolerance and never over 20 mm. 5/8 inch "
            "also works. Straight and clean: no paint, ink, lubricant or coating. Any length, since we cut it to about "
            "125 mm (5 in).",
            "<b>Quantity:</b> enough for the powder you need at the estimate you plan on (pages 4–5), plus 0.5 kg for a tuning "
            "run. If you can wait, order 5 kg now and decide on more after our weighed Al runs in January.",
            "<b>Re-charged material:</b> may we charge your bar's off-size (oversize, leftovers, chips) into later runs? We "
            "would record how many times each lot's metal was melted and report O, N and H by inert gas fusion. Is there an "
            "oxygen limit the powder has to meet?",
            "<b>Composition:</b> the certificate for the heat (Si, Cu, Fe, Mg, Mn, Zn, Ti), so we can compare powder "
            "chemistry against it.",
            "<b>Delivery date:</b> when the bar will arrive. We expect the atomizer to be running by mid-February "
            "(below).",
            "<b>The size cut and tests:</b> is 15–63 µm a hard limit, and would 63–150 µm be useful to you? We have 45, 63, "
            "106, 150 and 250 µm sieves. Which measurements do you need with the powder (size by laser diffraction, flow, "
            "density, oxygen), and should it be packed under argon?",
        ]),
        P("Timing", "h"),
        P("The Nov 13 run damaged the collection cup under the chamber. A repair (if the spares kit has the glass and "
          "seals; not yet checked) or a lab-built cup could be ready in January. AMAZEMET's replacement takes about "
          "four weeks from order plus shipping, so ordered in early January it would arrive about mid-February. Then come a chamber leak check, the clean-out from bronze back to Al, and "
          "a weighed restart run on our own 4047 alloy. With the repair or the lab-built cup, we expect to be running by "
          "mid-February, with little slack; with AMAZEMET's replacement, by late February."),
        P("Sources: the lab's run log, SOP and analyses at github.com/vertical-cloud-lab/digital-alloy-lab "
          "(folder outside-users/al-si-cu-319, issue 480). Literature: Lang 1962, doi:10.1121/1.1909020; Müller et al. "
          "2023, doi:10.1088/1757-899X/1296/1/012036; Ukabhai et al. 2025, doi:10.1051/matecconf/202541703001; "
          "Wisutmethangoon et al. 2011, doi:10.1016/j.powtec.2011.02.016; Jedynak et al. 2024, "
          "doi:10.21741/9781644903131-17; Raza et al. 2021, doi:10.1016/j.matdes.2020.109358; Priyadarshi et al. 2024, "
          "doi:10.1016/j.addma.2024.104033; Singh et al. 2026, doi:10.1007/978-3-032-13832-3_51; Puga et al. 2009, "
          "doi:10.1016/j.jmatprotec.2009.03.007; Mikita et al. 2026, doi:10.3390/app16126219; SAE AMS7018, "
          "doi:10.4271/AMS7018.", "cap"),
    ]

    doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=0.65 * inch, rightMargin=0.65 * inch,
                            topMargin=0.55 * inch, bottomMargin=0.65 * inch,
                            title="rePOWDER data package: 319-type Al-Si-Cu request", author="BYU Vertical Cloud Lab")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def pages_png(dpi: int = 110) -> list[Path]:
    import pymupdf
    outdir = FIG / "pages"
    outdir.mkdir(exist_ok=True)
    for old in outdir.glob("page-*.png"):
        old.unlink()
    doc = pymupdf.open(OUT)
    paths = []
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=dpi)
        p = outdir / f"page-{i}.png"
        pix.save(p)
        paths.append(p)
    return paths


if __name__ == "__main__":
    build()
    ps = pages_png()
    print(OUT.name, "pages:", len(ps))
