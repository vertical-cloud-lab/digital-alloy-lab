"""Compose the narrated cuts from the Blender renders (plain Python: Pillow, NumPy, Piper TTS, ffmpeg).

    python compose.py stills [part ...] # labeled exploded stills -> OUT/stills/ (all six, or the parts named)
    python compose.py retitle i3_plate  # redraw a labeled still's title bar from META (render and labels kept)
    python compose.py evidence          # evidence panels -> OUT/stills/
    python compose.py part e1_burner    # one part's narrated cut -> OUT/video/
    python compose.py full              # intro + all six parts + outro

Inputs (not in git): renders under $DAL637_OUT/<part>/{exploded,inplace,assembly,tests}/, evidence images under
$DAL637_EVIDENCE, footage under $DAL637_FOOTAGE, the Piper voice at $PIPER_VOICE (``piper`` on PATH). Captions are
written as .srt and burned in. Adapted from PR 598's aerospace cut (assemblies/scripts/compose.py there).
"""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import textwrap
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import narration as N  # noqa: E402

OUT = os.environ.get("DAL637_OUT", "/tmp/dal637/out")
EVD = os.environ.get("DAL637_EVIDENCE", "/tmp/dal637/evidence")
VOICE = os.environ.get("PIPER_VOICE", "/tmp/piper_voices/en_US-ljspeech-high.onnx")
WORK = os.path.join(OUT, "compose")
W, H = 1280, 720
FPS = 12
SR = 22050
ORANGE = (255, 130, 30)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SUB_STYLE = ("FontName=DejaVu Sans,FontSize=10,PrimaryColour=&H00FFFFFF,BackColour=&HA0000000,BorderStyle=4,"
             "Outline=0,Shadow=0,MarginV=16")      # the burned-in captions (ffmpeg's subtitles filter, libass)
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

META = {
    "e1_burner": dict(id="E1-h2-burner", name="Stuttgart micro-tube hydrogen injector", mat="IN718, LPBF",
                      grade="B", system="hydrogen burner in one can of a 501F-class can-annular combustor",
                      sys_grade="D"),
    "e2_vane": dict(id="E2-cooled-vane", name="501F-class row-1 turbine vane (PSM GTOP7)",
                    mat="nickel superalloy (proprietary), powder bed fusion", grade="C, rebuilt here",
                    system="first turbine stage of a 501F-class gas turbine", sys_grade="B (count, flow path), D"),
    "i1_cage": dict(id="I1-interbody-cage", name="Stryker Tritanium PL interbody cage", mat="Ti-6Al-4V, LPBF",
                    grade="B", system="lumbar spine, L4-L5 posterior interbody fusion (BodyParts3D anatomy)",
                    sys_grade="B (anatomy), D (screws, rods)"),
    "i3_plate": dict(id="I3-patient-specific", name="KLS Martin IPS mandible reconstruction plate",
                     mat="Ti-6Al-4V, laser sintered (CP titanium when machined)", grade="B",
                     system="mandible with a fibula free flap (BodyParts3D anatomy)",
                     sys_grade="B (anatomy), D (flap, screws)"),
    "n1_nozzle": dict(id="N1-debris-filter", name="Westinghouse AM debris-filtering bottom nozzle (AMBN)",
                      mat="Alloy 718, LPBF", grade="C",
                      system="lower end of a 17x17 PWR fuel assembly on the lower core plate",
                      sys_grade="B (lattice), D"),
    "n2_capsule": dict(id="N2-irradiation-capsule", name="ORNL LPBF 316H HFIR rabbit capsule",
                       mat="316H stainless steel, LPBF", grade="B",
                       system="HFIR flux trap: hydraulic tube, target basket, fuel elements, reflector",
                       sys_grade="D"),
}
ORDER = list(META)

EVIDENCE = {   # files in EVD, in panel order (credits in ../evidence_credits.csv)
    "e1_burner": ["E1_nasa_C-98-1740_ldi_array.jpg", "E1_nasa_C-98-1739_laminated_injector.jpg", "E1_catalog_render.png"],
    "e2_vane": ["E2_commons_v2500_hpt_ngv.jpg", "E2_gradeC_render.png", "E2_field_gradeD_render.png"],
    "i1_cage": ["I1_catalog_render.png", "I1_catalog_lattice.png"],
    "i3_plate": ["I3_catalog_render.png"],
    "n1_nozzle": ["N1_us11120918_fig1.png", "N1_us11120918_fig4.png", "N1_catalog_render.png"],
    "n2_capsule": ["N2_doe_ornl_printed_rabbit_capsule.jpg", "N2_ornl_hfir_core_cross_section.jpg",
                   "N2_ornl_hfir_fuel_element.jpg", "N2_catalog_render.png"],
}
FOOTAGE_DIR = os.environ.get("DAL637_FOOTAGE", "/tmp/dal637/footage")
# Public-domain footage, shown as representative, never as the part; credits in ../evidence_credits.csv.
FOOTAGE = {
    "n2_capsule": dict(file="doe_hfir_video.ogv", start=3.0, dur=13.0,
                       what="The High Flux Isotope Reactor's pool and core at Oak Ridge (DOE video)",
                       credit="U.S. Department of Energy and ORNL, public domain (Wikimedia Commons)",
                       label="Real footage: the reactor the capsule goes into",
                       say="Real footage: the High Flux Isotope Reactor at Oak Ridge, from a Department of Energy "
                           "video. The capsule rides into the flux trap at the center of its core."),
}
INTRO_FOOTAGE = dict(file="grx810_timelapse_medium.mp4", start=15.0, dur=8.0,
                     what="NASA Glenn printing its GRX-810 alloy by laser powder bed fusion, 2023",
                     credit="NASA/GRC, public domain (images.nasa.gov)",
                     say="All six are made by powder bed fusion: a laser melts metal powder one thin layer at a time.")


def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def credits():
    rows = list(csv.DictReader(open(os.path.join(HERE, "..", "evidence_credits.csv"))))
    return {r["file"]: r for r in rows}, rows


# ------------------------------------------------------------------------------------------------- audio

def tts(text, tag):
    os.makedirs(os.path.join(WORK, "tts"), exist_ok=True)
    say = N.spoken(text)
    h = hashlib.sha1(say.encode()).hexdigest()[:12]
    path = os.path.join(WORK, "tts", f"{tag}-{h}.wav")
    if not os.path.exists(path):
        subprocess.run(["piper", "--model", VOICE, "--output_file", path, "--length_scale", "1.0",
                        "--sentence_silence", "0.25"], input=say.encode(), check=True, capture_output=True)
    with wave.open(path) as w:
        return path, w.getnframes() / w.getframerate()


def read_wav(path):
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        if w.getframerate() != SR:
            x = np.linspace(0, len(a) - 1, int(len(a) * SR / w.getframerate()))
            a = np.interp(x, np.arange(len(a)), a).astype(np.int16)
    return a


# ---------------------------------------------------------------------------------------------- drawing

def panel(d, box, alpha=170):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=8, fill=(12, 14, 18, alpha))


def text_block(img, lines, xy=(24, 20), width=560, title_size=24, size=17):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    y = xy[1] + 12
    rows = []
    for k, (txt, kind) in enumerate(lines):
        f = font(title_size, True) if kind == "title" else font(size, kind == "bold")
        col = ORANGE if kind == "accent" else (235, 238, 242)
        wrap = textwrap.wrap(txt, width=int(width / (f.size * 0.55))) or [""]
        for ln in wrap:
            rows.append((ln, f, col, y))
            y += int(f.size * 1.28)
        y += 4
    panel(d, (xy[0], xy[1], xy[0] + width + 24, y + 6))
    for ln, f, col, yy in rows:
        d.text((xy[0] + 12, yy), ln, font=f, fill=col)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def corner(img, txt, pos="tr", size=15):
    d = ImageDraw.Draw(img)
    f = font(size)
    tw = d.textlength(txt, font=f)
    x = W - tw - 18 if pos.endswith("r") else 18
    y = 14 if pos.startswith("t") else H - size - 16
    d.rectangle((x - 6, y - 4, x + tw + 6, y + size + 6), fill=(12, 14, 18))
    d.text((x, y), txt, font=f, fill=(190, 196, 205))
    return img


def ring(img, x, y, r=26):
    d = ImageDraw.Draw(img)
    for k in range(3):
        d.ellipse((x - r - k, y - r - k, x + r + k, y + r + k), outline=ORANGE)
    return img


def fit_image(path, w, h, bg=(10, 11, 14)):
    im = Image.open(path).convert("RGB")
    im.thumbnail((w, h), Image.LANCZOS)
    c = Image.new("RGB", (w, h), bg)
    c.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return c


# ---------------------------------------------------------------------------------------------- charts

def chart_points(kind, pid, p):
    """Return (xs, ys in 0..1, x label, y label, notes, log) for a station chart; p is progress 0..1. The curve
    shapes are illustrative; the notes carry the numbers, all from thread 3's matrix notes or the part records."""
    t = np.linspace(0, 1, 200)

    def ramp_hold(a, b):
        return np.clip(t / a, 0, 1) * (t < b) + (t >= b) * np.clip(1 - (t - b) / 0.08, 0, 1)

    def yield_curve(knee, top=0.8, drop=None):
        y = np.where(t < knee, t / knee * top, top + (1 - top) * (1 - np.exp(-(t - knee) * 8)))
        if drop is not None:
            y = np.where(t > drop, y * np.clip(1 - (t - drop) * 6, 0.1, 1), y)
        return y

    def cycles():
        return 0.5 + 0.4 * np.sin(2 * np.pi * 14 * t)

    if kind == "leak":
        notes = {"E1-h2-burner": ["proof, then helium leak test", "of the fuel circuit (illustrative trace)"],
                 "N2-irradiation-capsule": ["each sealed capsule. ORNL's 2026 round", "robin: 3 of 8 failed at first, rebuilt"]}.get(pid, ["below the allowable rate"])
        return t, 0.9 * np.exp(-6 * t) + 0.05, "time", "leak rate (illustrative)", notes, False
    if kind == "flow":
        return t, np.sqrt(t), "pressure drop", "flow", ["effective area of each circuit,", "hole-to-hole uniformity"], False
    if kind == "rig":
        return t, np.clip((t - 0.1) / 0.7, 0, 1), "time", "hydrogen in the fuel, 0 to 100 %", \
            ["natural gas to 100 % H2: flashback margin,", "lean blowout, NOx and CO, dynamics",
             "Stuttgart: 80 % H2 / 20 % CH4 at phi 0.55"], False
    if kind == "hprig":
        return t, np.clip(t / 0.3, 0, 1) * 0.6 + np.clip((t - 0.4) / 0.4, 0, 1) * 0.4, "time", \
            "pressure, then hydrogen fraction", ["engine pressure and preheat,", "hydrogen blends to 100 %"], False
    if kind == "gtengine":
        notes = {"E1-h2-burner": ["the engine run is the maker's program:", "the part's instruments and data only"],
                 "E2-cooled-vane": ["full load: thermocouples and thermo-", "crystals on the vanes (Siemens Energy)"]}[pid]
        return t, ramp_hold(0.25, 0.9), "time", "engine load", notes, False
    if kind == "field":
        notes = {"E1-h2-burner": ["borescope at intervals; removal after ~8,000 h",
                                  "Siemens Energy's SGT-700 burner: > 8,000 h", "at Philippsthal from 2017"],
                 "E2-cooled-vane": ["borescope at intervals; removal at the", "first hot-gas-path interval",
                                    "PSM: 25,000 h on two SGT6-5000F units", "(planned life ~32,000 h)"]}[pid]
        return t, t, "time in service", "equivalent operating hours", notes, False
    if kind in ("spine_static", "spine_shear"):
        notes = ["ASTM F2077, worst-case construct", ">= 6 per static test (FDA)"]
        return t, yield_curve(0.6, drop=0.92), "displacement", "load", \
            notes + (["45 degree fixture"] if kind == "spine_shear" else []), False
    if kind == "spine_torsion":
        return t, yield_curve(0.5, top=0.75, drop=0.9), "rotation", "torque", \
            ["ASTM F2077, worst-case construct", ">= 6 per static test (FDA)"], False
    if kind in ("spine_fatigue", "spine_shear_fatigue", "spine_torsion_fatigue"):
        n = min(int(p * 5e6), 5_000_000)
        return t, cycles(), "cycles", "torque" if "torsion" in kind else "load", \
            [f"cycle {n:,} of 5,000,000 (runout)", "load-cycles curve; >= 2 at runout (FDA)"], False
    if kind == "subsidence":
        return t, yield_curve(0.35, top=0.7), "displacement", "load", \
            ["ASTM F2267: cage into foam blocks", "stiffness from the linear part"], False
    if kind == "pushout":
        return t, np.where(t < 0.55, t / 0.55, np.maximum(1 - (t - 0.55) * 3, 0.15)), "displacement", \
            "push-out force", ["expulsion from foam blocks", "(draft ASTM method, as in K152304)"], False
    if kind == "fourpoint":
        return t, yield_curve(0.5, top=0.75), "deflection", "bending moment", \
            ["ASTM F382: stiffness and strength,", "6 printed vs 6 predicate (plan)"], False
    if kind == "fourpoint_fatigue":
        return t, cycles(), "cycles", "bending moment", \
            ["printed equivalent or better than", "the machined predicate (K163579)"], False
    if kind == "static":
        return t, yield_curve(0.6), "displacement", "load", \
            ["axial (handling, holddown),", "lateral bending, thimble-screw joint"], False
    if kind == "flowloop":
        return t, t ** 2, "flow rate", "pressure drop", \
            ["loss coefficient at PWR Reynolds numbers", "AMBN: traps particles up to 13x smaller",
             "at the same pressure drop (Westinghouse)"], False
    if kind == "debrisloop":
        return t, np.where(t < 0.5, 0.65, 0.96), "standard nozzle, then AMBN", "debris resistance, 0 to 100 %", \
            ["small-debris tests (Westinghouse):", "65 % to 96 %"], False
    if kind == "fullloop":
        return t, 0.5 + 0.3 * np.sin(2 * np.pi * 23 * t) * np.exp(-((t - 0.5) ** 2) / 0.3), "time", \
            "rod vibration (illustrative)", ["fretting wear of the rods at the nozzle",
                                             "debris fretting: 33.7 % of PWR fuel", "failures, 2011-2015 (IAEA)"], False
    if kind == "gsi191":
        return t, 0.1 + 0.8 * (1 - np.exp(-4 * t)), "debris added", "head loss at the core inlet", \
            ["fibrous and particulate debris,", "with the new nozzle (with the NRC)"], False
    if kind == "burst":
        return t, np.where(t < 0.9, t / 0.9 * 0.82, 0.0), "time", "pressure", \
            ["ORNL, water at 20 C: 5,270 +-120 psi", "(monolithic), 4,764 +-36 psi (welded caps);",
             "capsule yield ~6,250-6,500 psi"], False
    if kind == "proof":
        return t, ramp_hold(0.3, 0.88), "time", "pressure", \
            ["hydrostatic test of each welded capsule", "ORNL: 316H capsules to 6,000 psi"], False
    if kind == "hfir":
        return t, t, "irradiation time", "dose, dpa", ["one HFIR cycle: about 1 dpa",
                                                      "ORNL's two: intact after ~1 and 2 dpa"], False
    return None


def draw_chart(img, kind, pid, p):
    cp = chart_points(kind, pid, p)
    if cp is None:
        return img
    xs, ys, xl, yl, notes, log = cp
    bw, bh = 400, 230 + 18 * max(0, len(notes) - 2)
    x0, y0 = W - bw - 20, H - bh - 70
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    panel(d, (x0, y0, x0 + bw, y0 + bh), alpha=190)
    ax0, ay0, ax1, ay1 = x0 + 46, y0 + 16, x0 + bw - 16, y0 + 156
    d.line((ax0, ay1, ax1, ay1), fill=(150, 155, 165), width=1)
    d.line((ax0, ay0, ax0, ay1), fill=(150, 155, 165), width=1)
    n = max(2, int(len(xs) * max(min(p, 1.0), 0.02)))
    pts = [(ax0 + float(x) * (ax1 - ax0), ay1 - float(min(max(y, 0), 1)) * (ay1 - ay0)) for x, y in zip(xs[:n], ys[:n])]
    if len(pts) >= 2:
        d.line(pts, fill=ORANGE, width=3)
    f = font(13)
    d.text((ax0, ay1 + 4), xl, font=f, fill=(190, 196, 205))
    d.text((x0 + 8, y0 + 4), yl, font=f, fill=(190, 196, 205))
    for k, nt in enumerate(notes):
        d.text((x0 + 12, ay1 + 24 + 18 * k), nt, font=font(14, True), fill=(235, 238, 242))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


# ------------------------------------------------------------------------------------------------ stills

def in_place(key):
    """The anchor in place: the assembly shot's last frame, from the high-quality hero render when there is one."""
    hero = os.path.join(OUT, key, "inplace", "f0120.png")
    return hero if os.path.exists(hero) else os.path.join(OUT, key, "assembly", "f0120.png")


def wrap_px(d, text, ff, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=ff) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def inset(base, d, path, box, caption, outline):
    x, y, w, h = box
    if not os.path.exists(path):
        return
    ins = fit_image(path, w, h)
    d.rectangle((x - 3, y - 3, x + w + 2, y + h + 2), outline=outline, width=3)
    base.paste(ins, (x, y))
    tw = d.textlength(caption, font=font(13))
    d.rectangle((x - 3, y - 24, x + max(w + 2, tw + 8), y - 4), fill=(12, 14, 18))
    d.text((x + 2, y - 22), caption, font=font(13), fill=(225, 228, 232))


def labeled_still(key):
    """Exploded still with labeled components and two insets: the printed part alone (it is a few pixels across
    in the full scene) and the part in place at the end of the assembly shot."""
    m = META[key]
    exp = os.path.join(OUT, key, "exploded")
    base = Image.open(os.path.join(exp, "exploded.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    labels = json.load(open(os.path.join(exp, "labels.json")))
    d = ImageDraw.Draw(base)
    f = font(14)
    fb = font(15, True)
    maxw = 236
    top, bot = 66, 500
    placed = []
    for side in ("l", "r"):
        items = sorted([l for l in labels if (l["x"] < 0.5) == (side == "l")], key=lambda l: l["y"])
        n = len(items)
        for k, l in enumerate(items):
            ff = fb if l["role"] == "anchor" else f
            lines = wrap_px(d, f"{l['label']}  [{l['grade']}]", ff, maxw)
            tw = max(d.textlength(t, font=ff) for t in lines)
            th = 18 * len(lines)
            ty = top + (bot - top) * (k + 0.5) / max(n, 1) - th / 2
            tx = 16 if side == "l" else W - tw - 16
            px, py = l["x"] * W, l["y"] * H
            ex = tx + tw + 6 if side == "l" else tx - 6
            placed.append((l, lines, ff, tx, ty, tw, th, ex, px, py))
    for l, lines, ff, tx, ty, tw, th, ex, px, py in placed:     # leaders under the boxes
        col = ORANGE if l["role"] == "anchor" else (225, 228, 232)
        d.line((ex, ty + th / 2, px, py), fill=col, width=2 if l["role"] == "anchor" else 1)
    for l, lines, ff, tx, ty, tw, th, ex, px, py in placed:
        col = ORANGE if l["role"] == "anchor" else (225, 228, 232)
        d.rectangle((tx - 5, ty - 2, tx + tw + 5, ty + th + 2), fill=(12, 14, 18))
        for j, t in enumerate(lines):
            d.text((tx, ty + 18 * j), t, font=ff, fill=col)
        r = 4 if l["role"] == "anchor" else 3
        d.ellipse((px - r, py - r, px + r, py + r), fill=col, outline=(12, 14, 18))
    iw, ih = 256, 144
    cap = "The printed part alone, enlarged"
    aj = os.path.join(exp, "anchor.json")
    if os.path.exists(aj):
        cap += " ({} x {} x {} mm)".format(*json.load(open(aj))["dims_mm"])
    inset(base, d, os.path.join(exp, "anchor.png"), (16, H - 36 - ih, iw, ih), cap, ORANGE)
    inset(base, d, in_place(key), (W - 16 - iw, H - 36 - ih, iw, ih),
          "In place: end of the assembly shot", ORANGE)
    title_bar(d, m)
    foot = ("Exploded view. Grades: A maker's CAD, B dimensioned or stated, C scaled from photos, D envelope or "
            "plausible. Blender Cycles.")
    d.rectangle((0, H - 30, W, H), fill=(12, 14, 18))
    d.text((16, H - 24), foot, font=font(13), fill=(190, 196, 205))
    return base


def title_bar(d, m):
    """The labeled still's title: id, name, material and grade. Drawn last, over everything; a title too long for
    the frame at 19 px is set smaller until it fits."""
    title = f"{m['id']}: {m['name']} ({m['mat']}; grade {m['grade']})"
    size = 19
    while size > 12 and d.textlength(title, font=font(size, True)) > W - 32:
        size -= 1
    d.rectangle((0, 0, W, 46), fill=(12, 14, 18))
    d.text((16, 12 + (19 - size) // 2), title, font=font(size, True), fill=(240, 242, 245))


def cmd_stills(keys=ORDER):
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
    for key in keys:
        im = labeled_still(key)
        im.save(os.path.join(OUT, "stills", f"{META[key]['id']}-exploded.png"))
        im.save(os.path.join(OUT, "stills", f"{META[key]['id']}-exploded.jpg"), quality=85)
        print("still", key)


def cmd_retitle(key):
    """Redraw the title bar of an existing labeled still (``OUT/stills/<ID>-exploded.png``) from META: for a change
    to the part's name or material that leaves the render and the labels as they are. The bar is the last thing
    labeled_still draws, so the result is the same as composing the still again from the same renders."""
    m = META[key]
    png = os.path.join(OUT, "stills", f"{m['id']}-exploded.png")
    im = Image.open(png).convert("RGB")
    title_bar(ImageDraw.Draw(im), m)
    im.save(png)
    im.save(os.path.join(OUT, "stills", f"{m['id']}-exploded.jpg"), quality=85)
    print("retitled", key)


def evidence_panel(key):
    """Our render of the part in place beside the public photos, drawings and test images, each credited."""
    m = META[key]
    tiles = []
    rend = in_place(key)
    if os.path.exists(rend):
        tiles.append((rend, f"Render, for comparison: the printed part in place at the end of the assembly shot "
                            f"(reconstruction; part grade {m['grade']}, surroundings {m['sys_grade']}).", True))
    cr, rows = credits()
    for f in EVIDENCE[key]:
        if os.path.exists(os.path.join(EVD, f)):
            row = cr.get(f, {})
            tiles.append((os.path.join(EVD, f), f"{row.get('shows', '')}. {row.get('credit', '')}, "
                                               f"{row.get('license', '')}.", False))
    img = Image.new("RGB", (W, H), (16, 18, 22))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 46), fill=(12, 14, 18))
    d.text((16, 12), f"{m['id']}: the real part, its system and its tests, beside the render", font=font(19, True),
           fill=(240, 242, 245))
    n = len(tiles)
    cols = 1 if n == 1 else (2 if n <= 4 else 3)
    rws = (n + cols - 1) // cols
    # the bottom 110 px stay free for the linked-only line and the burned-in captions
    cw, ch = (W - 40 - 20 * (cols - 1)) // cols, (H - 46 - 14 - 110 - 50 * rws) // rws
    for k, (path, cap, is_render) in enumerate(tiles):
        c, r = k % cols, k // cols
        x, y = 20 + c * (cw + 20), 56 + r * (ch + 50)
        img.paste(fit_image(path, cw, ch), (x, y))
        if is_render:
            d.rectangle((x - 2, y - 2, x + cw + 1, y + ch + 1), outline=ORANGE, width=2)
        lines = wrap_px(d, cap, font(12), cw)
        if len(lines) > 3:
            lines = lines[:2] + [" ".join(lines[2:])]
            while d.textlength(lines[2], font=font(12)) > cw and len(lines[2]) > 4:
                lines[2] = lines[2][:-5].rstrip() + "..."
        for j, ln in enumerate(lines):
            d.text((x, y + ch + 3 + 15 * j), ln, font=font(12), fill=ORANGE if is_render else (200, 205, 212))
    linked = [r for r in rows if r["part_id"] == m["id"] and r["file"] == "(not shown)"]
    yy = H - 112
    for r in linked[:1]:
        for k, ln in enumerate(wrap_px(d, f"Linked, not shown: {r['shows']} ({r['credit']}; {r['license']}).",
                                       font(13), W - 40)[:2]):
            d.text((20, yy + 17 * k), ln, font=font(13), fill=(255, 190, 120))
    return img


def title_card(lines, sub=None):
    img = Image.new("RGB", (W, H), (14, 16, 20))
    d = ImageDraw.Draw(img)
    y = H // 2 - 30 * len(lines)
    for k, ln in enumerate(lines):
        f = font(40 if k == 0 else 26, k == 0)
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=ORANGE if k == 0 else (235, 238, 242))
        y += 60 if k == 0 else 40
    if sub:
        for ln in textwrap.wrap(sub, 90):
            tw = d.textlength(ln, font=font(17))
            d.text(((W - tw) / 2, y + 20), ln, font=font(17), fill=(170, 176, 186))
            y += 26
    return img


# --------------------------------------------------------------------------------------------- timeline

class Cut:
    def __init__(self, name):
        self.name = name
        self.dir = os.path.join(WORK, name, "frames")
        shutil.rmtree(os.path.join(WORK, name), ignore_errors=True)
        os.makedirs(self.dir)
        self.n = 0
        self.audio = []      # (start_s, wav)
        self.caps = []       # (start_s, end_s, text)
        self.last = None
        self.markers = []    # (start_s, chapter title)

    def t(self):
        return self.n / FPS

    def frame(self, img):
        p = os.path.join(self.dir, f"{self.n:05d}.jpg")
        img.save(p, quality=92)
        self.last = p
        self.n += 1

    def hold(self, seconds):
        for _ in range(int(round(seconds * FPS))):
            p = os.path.join(self.dir, f"{self.n:05d}.jpg")
            os.link(self.last, p)
            self.n += 1

    def say(self, text, tag, at=None):
        start = self.t() if at is None else at
        path, dur = tts(text, tag)
        self.audio.append((start + 0.25, path))
        chunks = caption_chunks(text)
        tot = sum(len(c) for c in chunks)
        s = start + 0.25
        for c in chunks:
            e = s + dur * len(c) / tot
            self.caps.append((s, e, c))
            s = e
        return dur + 0.5

    def encode(self, out_mp4, crf=21):
        total = self.n / FPS
        audio = np.zeros(int(total * SR) + SR, dtype=np.int32)
        for s, pth in self.audio:
            a = read_wav(pth)
            i = int(s * SR)
            audio[i:i + len(a)] += a[:max(0, len(audio) - i)]
        audio = np.clip(audio, -32767, 32767).astype(np.int16)
        wav = os.path.join(WORK, self.name, "narration.wav")
        with wave.open(wav, "w") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(audio.tobytes())
        srt = os.path.splitext(out_mp4)[0] + ".srt"
        with open(srt, "w") as fh:
            for k, (s, e, c) in enumerate(self.caps, 1):
                fh.write(f"{k}\n{ts(s)} --> {ts(e)}\n{c}\n\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        os.path.join(self.dir, "%05d.jpg"), "-i", wav, "-vf",
                        f"fps=24,subtitles={srt}:force_style='{SUB_STYLE}'", "-c:v", "libx264", "-preset", "medium",
                        "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest",
                        "-movflags", "+faststart", out_mp4], check=True)
        return out_mp4, total


def ts(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def caption_chunks(text, n=54):
    words, out, cur = text.split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > n and cur:
            out.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
        if cur.endswith((".", ":", ";")) and len(cur) > 40:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


def render_frame(path):
    return Image.open(path).convert("RGB").resize((W, H), Image.BICUBIC)


def vis_rows(key, shot):
    p = os.path.join(OUT, key, shot, "visibility.csv")
    if not os.path.exists(p):
        return {}
    return {int(r["frame"]): r for r in csv.DictReader(open(p))}


def add_footage(cut, ft, tag, label="Real test footage, representative (not this part)"):
    src = os.path.join(FOOTAGE_DIR, ft["file"])
    if not os.path.exists(src):
        return
    tmp = os.path.join(WORK, "footage_" + tag)
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ft["start"]), "-t", str(ft["dur"]), "-i", src, "-an",
                    "-vf", f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,"
                           f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2", os.path.join(tmp, "%04d.png")], check=True)
    d_nar = cut.say(ft["say"], tag)
    n = 0
    last = None
    for fn in sorted(os.listdir(tmp)):
        img = Image.open(os.path.join(tmp, fn)).convert("RGB")
        img = text_block(img, [(label, "title"), (ft["what"], ""), (ft["credit"], "accent")], width=640,
                         title_size=18, size=14)
        cut.frame(img)
        last = img
        n += 1
    if last is not None and d_nar > n / FPS:
        cut.hold(d_nar - n / FPS)


def add_head(cut, key):
    """Title card, assembly animation and labeled exploded still."""
    m = META[key]
    nar = N.PARTS[key]
    cut.markers.append((cut.t(), f"{m['id']}: {m['name']}"))
    tc = title_card([m["id"], m["name"], m["mat"]], f"System: {m['system']} (grade {m['sys_grade']})")
    cut.frame(tc)
    d_nar = cut.say(nar["assembly"], key + "-asm")
    cut.hold(1.5)
    vis = vis_rows(key, "assembly")
    frames = sorted(f for f in os.listdir(os.path.join(OUT, key, "assembly")) if f.startswith("f"))
    for fn in frames:
        fr = int(fn[1:5])
        img = render_frame(os.path.join(OUT, key, "assembly", fn))
        img = text_block(img, [(f"{m['id']}: where it sits", "title"), (m["system"], "")], width=520)
        r = vis.get(fr)
        if r:
            corner(img, f"anchor visible: {float(r['visible_fraction']) * 100:.0f}%", "br")
        corner(img, "draft render, Blender Cycles", "tr")
        cut.frame(img)
    used = 1.5 + len(frames) / FPS + 1 / FPS
    if d_nar > used:
        cut.hold(d_nar - used)
    st = os.path.join(OUT, "stills", f"{m['id']}-exploded.png")
    cut.frame(Image.open(st).convert("RGB") if os.path.exists(st) else labeled_still(key))
    d_nar = cut.say(nar["exploded"], key + "-exp")
    cut.hold(max(5.0, d_nar) - 1 / FPS)


def add_tests(cut, key):
    """The test sequence, station by station, each with its narration line and chart."""
    m = META[key]
    nar = N.PARTS[key]
    tl = json.load(open(os.path.join(OUT, key, "tests", "timeline.json")))
    rows = {r["row_id"]: r for r in csv.DictReader(open(os.path.join(HERE, "..", "test_order.csv")))}
    vis_t = vis_rows(key, "tests")
    n_st = len(tl["stations"])
    for i, s in enumerate(tl["stations"]):
        a = 1 if i == 0 else s["f_start"] - tl["travel"]
        b = s["f_end"] + (6 if i == n_st - 1 else 0)
        line = nar["tests"].get(s["row_id"], f"Test {s['seq']}: {s['test']}.")
        d_nar = cut.say(line, f"{key}-t{i}")
        row = rows.get(s["row_id"], s)
        src = row["source"]
        last = None
        # when the line outlasts the clip, hold on the station's action (the flame, the spray, the rupture) rather
        # than on its last frame, when most stations have already stopped
        extra = d_nar - (b - a + 1) / FPS
        hold_at = action_frame(s) if "fail" in s else b
        for fr in range(a, b + 1):
            pth = os.path.join(OUT, key, "tests", f"f{fr:04d}.png")
            if not os.path.exists(pth):
                continue
            img = render_frame(pth)
            p = (fr - s["f_start"]) / max(s["f_end"] - s["f_start"], 1)
            img = text_block(img, [(f"Test {s['seq']} of {n_st}: {row['test']}", "title"),
                                   (row["standard"], ""), (f"Order: {src}", "accent")], width=600, title_size=19,
                             size=14)
            img = draw_chart(img, s["station"], m["id"], p)
            r = vis_t.get(fr)
            if r and "anchor_x" in r and float(r["screen_bbox_fraction"]) < 0.004:
                ring(img, float(r["anchor_x"]) * W, float(r["anchor_y"]) * H)
            corner(img, f"{m['id']}: test sequence, draft render", "tr")
            cut.frame(img)
            last = img
            if fr == hold_at and extra > 0:
                cut.hold(extra)
                extra = 0
        if extra > 0 and last is not None:
            cut.hold(extra)


TRUE_SCALE = {"gtengine", "field", "reactor", "pool", "hfir"}   # wide shot pushing in on the part


def action_frame(s):
    """The frame a station holds on while its narration finishes."""
    f0, f1 = s["f_start"], s["f_end"]
    if s["fail"]:
        return f1 - 1                    # rupture showing
    if s["station"] == "cutup":
        return f0 + 18                   # blade back up, section showing
    if s["station"] in TRUE_SCALE:
        return f1 - 4                    # pushed in on the part
    return f0 + 13


def add_rest(cut, key):
    """Real test footage (representative), then the evidence panel."""
    m = META[key]
    if key in FOOTAGE:
        add_footage(cut, FOOTAGE[key], key + "-footage",
                    **({"label": FOOTAGE[key]["label"]} if "label" in FOOTAGE[key] else {}))
    ev = os.path.join(OUT, "stills", f"{m['id']}-evidence.jpg")
    cut.frame(evidence_panel(key) if os.path.exists(EVD) or not os.path.exists(ev) else Image.open(ev).convert("RGB"))
    d_nar = cut.say(N.PARTS[key]["evidence"], key + "-ev")
    cut.hold(max(6.0, d_nar) - 1 / FPS)


def add_part(cut, key):
    add_head(cut, key)
    add_tests(cut, key)
    add_rest(cut, key)


def cmd_part(key):
    cut = Cut(key)
    add_part(cut, key)
    os.makedirs(os.path.join(OUT, "video"), exist_ok=True)
    out, dur = cut.encode(os.path.join(OUT, "video", f"{META[key]['id']}.mp4"))
    print("video", out, f"{dur:.1f} s")


def matrix_commit():
    src = next(csv.DictReader(open(os.path.join(HERE, "..", "test_order.csv"))))["source"]
    return src.rsplit("@", 1)[-1].strip()


def credits_card():
    return title_card(["Sources and credits", "assemblies/cross-field/README.md and evidence_credits.csv"],
                      f"Test order: thread 3's test matrix (issue 638, {matrix_commit()}). Anatomy: BodyParts3D 4.0, "
                      "Database Center for Life Science (CC BY 4.0), a reference body, not a patient. Narration: Piper "
                      "TTS, LJSpeech voice (public domain). Images and footage: NASA, ORNL and DOE (public domain, "
                      "some via Wikimedia Commons), US patent drawings (public domain), ORNL / U.S. Department of "
                      "Energy (credited), Olivier Cleynen on Wikimedia Commons (CC BY-SA 3.0, resized), and the "
                      "catalog's own reconstructions (MIT).")


def add_credits(cut):
    cut.markers.append((cut.t(), "Sources and credits"))
    cut.frame(credits_card())
    d_nar = cut.say(N.OUTRO, "outro")
    cut.hold(max(4.0, d_nar))


INTRO_CUES = ["hydrogen burner injector", "cooled turbine vane", "spinal fusion cage", "jaw reconstruction plate",
              "debris filter", "irradiation capsule"]     # where N.INTRO names each part, in ORDER


def six_grid(n_shown):
    """The six parts in place (the assembly shots' last frames), the first ``n_shown`` filled in."""
    img = Image.new("RGB", (W, H), (10, 11, 14))
    d = ImageDraw.Draw(img)
    t = "Six printed parts, where they sit"
    d.text(((W - d.textlength(t, font=font(28, True))) / 2, 24), t, font=font(28, True), fill=ORANGE)
    cw, ch, gap = 400, 225, 16
    x0 = (W - 3 * cw - 2 * gap) // 2
    for k, key in enumerate(ORDER):
        x, y = x0 + (k % 3) * (cw + gap), 76 + (k // 3) * (ch + 66)   # labels clear of the burned-in captions
        if k >= n_shown:
            d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=(44, 48, 56))
            continue
        img.paste(fit_image(in_place(key), cw, ch), (x, y))
        d.text((x, y + ch + 6), f"{META[key]['id']} (grade {META[key]['grade']})", font=font(15, True), fill=ORANGE)
        for j, ln in enumerate(wrap_px(d, META[key]["name"], font(14), cw)[:2]):
            d.text((x, y + ch + 27 + 18 * j), ln, font=font(14), fill=(215, 220, 226))
    return img


def cmd_full():
    cut = Cut("full")
    cut.frame(title_card(["Where the parts sit and how they're tested",
                          "Six metal AM parts from turbines, spines, jaws and reactors"],
                         "DAL issue 569, thread 2 (issue 637). Draft renders: Blender Cycles on a 4-core runner."))
    t0 = cut.t()
    d_nar = cut.say(N.INTRO, "intro")
    # the title card until the first part is named, then a grid of the six in place that fills in as each is named
    # (cue times are proportional to the cue's position in the line, close enough for one voice)
    cues = [t0 + 0.25 + d_nar * N.INTRO.index(c) / len(N.INTRO) for c in INTRO_CUES]
    for k, cue in enumerate(cues):
        cut.hold(max(0.0, cue - cut.t()))
        cut.frame(six_grid(k + 1))
    cut.hold(max(0.0, t0 + 1 / FPS + max(4.0, d_nar) - cut.t()))
    add_footage(cut, INTRO_FOOTAGE, "intro-footage", label="How the parts are made (real footage)")
    for key in ORDER:
        if os.path.exists(os.path.join(OUT, key, "tests", "timeline.json")):
            add_part(cut, key)
    add_credits(cut)
    os.makedirs(os.path.join(OUT, "video"), exist_ok=True)
    out, dur = cut.encode(os.path.join(OUT, "video", "cross-field-six-parts-full-cut.mp4"))
    with open(os.path.join(OUT, "video", "cross-field-six-parts-full-cut.chapters.txt"), "w") as fh:
        fh.write("0:00 Introduction\n")
        for s, title in cut.markers:
            fh.write(f"{int(s) // 60}:{int(s) % 60:02d} {title}\n")
    print("video", out, f"{dur:.1f} s")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "stills":
        cmd_stills(sys.argv[2:] or ORDER)
    elif c == "retitle":
        cmd_retitle(sys.argv[2])
    elif c == "part":
        cmd_part(sys.argv[2])
    elif c == "full":
        cmd_full()
    elif c == "evidence":
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for key in ORDER:
            evidence_panel(key).save(os.path.join(OUT, "stills", f"{META[key]['id']}-evidence.jpg"), quality=85)
            print("evidence", key)
