"""Compose the narrated cuts from the Blender renders (plain Python: Pillow, NumPy, Piper TTS, ffmpeg).

    python compose.py stills            # labeled exploded stills -> OUT/stills/
    python compose.py part p1_injector  # one part's narrated cut -> OUT/video/
    python compose.py full              # intro + all six parts + outro
    python compose.py segment tests:p2_tank   # one re-cut segment for splice.py (also: segment credits)

Inputs (not in git): renders under $DAL571_OUT/<part>/{exploded,assembly,tests}/, evidence images under
$DAL571_EVIDENCE, the Piper voice at $PIPER_VOICE. Captions are written as .srt and burned in.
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

OUT = os.environ.get("DAL571_OUT", "/tmp/dal571/out")
EVD = os.environ.get("DAL571_EVIDENCE", "/tmp/dal571/evidence_dl")
VOICE = os.environ.get("PIPER_VOICE", "/tmp/piper_voices/en_US-ljspeech-high.onnx")
WORK = os.path.join(OUT, "compose")
W, H = 1280, 720
FPS = 12
SR = 22050
ORANGE = (255, 130, 30)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

META = {
    "p1_injector": dict(id="P1-injector", name="NASA 1.2K lbf LOX/GH2 shear-coax injector (PC020)",
                        mat="Inconel 625, laser powder bed fusion", grade="C",
                        system="1.2K lbf LOX/GH2 thrust chamber on a test stand", sys_grade="D"),
    "p2_tank": dict(id="P2-tank", name="SDL / Velo3D half-ESPA propellant tank", mat="Ti-6Al-4V, LPBF", grade="C",
                    system="ESPA ring, ESPA-class microsatellite, propulsion module", sys_grade="B (ring), D (bus)"),
    "p3_fuelnozzle": dict(id="P3-fuelnozzle", name="GE LEAP fuel nozzle tip", mat="CoCr, LPBF", grade="D",
                          system="LEAP-class annular combustor, 19 nozzles", sys_grade="D"),
    "p4_pylonbracket": dict(id="P4-pylonbracket", name="Arconic A350 XWB pylon bracket", mat="Ti-6Al-4V, LPBF",
                            grade="C", system="A350 XWB wing, engine pylon, Trent XWB nacelle", sys_grade="D"),
    "p5_kickbracket": dict(id="P5-kickbracket", name="F-22 cockpit kick-panel bracket", mat="Ti-6Al-4V, LPBF",
                           grade="C", system="F-22 forward fuselage and cockpit", sys_grade="B (canopy), D"),
    "p6_horn": dict(id="P6-horn", name="PolarCube 118.75 GHz corrugated feed horn", mat="AlSi10Mg, LPBF",
                    grade="B", system="3U CubeSat with a spinning-reflector radiometer", sys_grade="B (frame), D"),
}
ORDER = list(META)

EVIDENCE = {   # files in EVD, in panel order (credits in ../evidence_credits.csv)
    "p1_injector": ["P1_nasa_2013_printed_injector.jpg", "P1_nasa_2013_injector_ct.jpg", "P1_nasa_1400313.jpg",
                    "P1_nasa_rdre_hotfire.jpg"],
    "p2_tank": ["P2_nasa_punch_espa.jpg", "P2_nasa_gpm_vibe.jpg", "P2_catalog_render.png"],
    "p3_fuelnozzle": ["P3_us20140367494_fig3.png", "P3_nasa_grc_combustor_rig.jpg", "P3_catalog_render.png"],
    "p4_pylonbracket": ["P4_commons_a350_pylon_side.jpg", "P4_commons_a350_pylon_aft.jpg", "P4_catalog_render.png"],
    "p5_kickbracket": ["P5_usaf_190116-F-OD616-0001.jpg", "P5_usaf_f22_cockpit_museum.jpg"],
    "p6_horn": ["P6_nasa_tempestd.jpg", "P6_nasa_gpm_tvac.jpg", "P6_catalog_render.png"],
}
FOOTAGE_DIR = os.environ.get("DAL571_FOOTAGE", "/tmp/dal571/footage")
# Public-domain NASA test footage (NASA Image and Video Library), shown as representative tests, never as the part.
# file: the "~medium.mp4" rendition of the nasa_id, saved under FOOTAGE_DIR; credits in ../evidence_credits.csv.
FOOTAGE = {
    "p1_injector": dict(file="v1.mp4", start=4.5, dur=9.0,
                        what="NASA's 3D-printed rotating detonation rocket engine firing at Marshall, 2023",
                        credit="NASA/MSFC, public domain (images.nasa.gov, PN068 HF-12)",
                        say="Real footage: NASA's printed rotating detonation engine firing at Marshall in 2023. "
                            "It is a representative hot fire, not this injector."),
    "p2_tank": dict(file="v2.mp4", start=15.0, dur=8.0,
                    what="The James Webb Space Telescope on Goddard's shaker table",
                    credit="NASA/GSFC, public domain (images.nasa.gov)",
                    say="Real footage: the Webb telescope on Goddard's shaker table, a representative "
                        "vibration test, many times larger than this tank's."),
    "p6_horn": dict(file="v3.mp4", start=44.0, dur=8.0,
                    what="ICESat-2's ATLAS instrument going into a thermal vacuum chamber at Goddard",
                    credit="NASA/GSFC, public domain (images.nasa.gov)",
                    say="Real footage: ICESat-2's laser instrument going into a thermal vacuum chamber at Goddard, "
                        "a representative thermal vacuum test."),
}
INTRO_FOOTAGE = dict(file="v4.mp4", start=15.0, dur=8.0,
                     what="NASA Glenn printing its GRX-810 alloy by laser powder bed fusion, 2023",
                     credit="NASA/GRC, public domain (images.nasa.gov)",
                     say="All six are made by laser powder bed fusion: a laser melts metal powder one thin layer at "
                         "a time.")
CATALOG_RENDER_CREDIT = "Catalog reconstruction (vertical-cloud-lab/aerospace-am-reference-parts, MIT)"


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
    """Return (xs, ys in 0..1, x label, y label, notes, log) for a station chart; p is progress 0..1."""
    t = np.linspace(0, 1, 200)
    notes, log = [], False
    if kind == "proof":
        y = np.clip(np.minimum(t / 0.25, 1.0), 0, 1) * (t < 0.85) + (t >= 0.85) * np.clip(1 - (t - 0.85) / 0.1, 0, 1)
        notes = {"P2-tank": ["proof: 600 psi (1.5 x MEOP)"],
                 "P1-injector": ["proof at 1.2 x MEOP, each circuit,", "then helium leak check"],
                 "P3-fuelnozzle": ["proof (14 CFR 33.64), 1-min hold,", "then leak check"]}.get(
                     pid, ["proof pressure, then helium leak check"])
        return t, y, "time", "pressure", notes, log
    if kind == "leak":
        y = 0.9 * np.exp(-6 * t) + 0.05
        notes = (["at MEOP: helium sniffer, helium vacuum,", "nitrogen pressure decay"] if pid == "P2-tank"
                 else ["below the allowable rate"])
        return t, y, "time", "leak rate (illustrative)", notes, log
    if kind == "hold":
        y = np.clip(t / 0.3, 0, 1) * (t < 0.88) + (t >= 0.88) * np.clip(1 - (t - 0.88) / 0.08, 0, 1)
        return t, y, "time", "pressure", ["800 psi hold (2 x MEOP), SN1:", "no deformation, no leak"], log
    if kind == "cycle":
        y = 0.12 + 0.88 * (np.sin(2 * np.pi * 9 * t) > 0)
        return t, y, "time", "pressure", ["50 to 400 psi, SN1", f"cycle {min(int(p * 80), 80)} of 80 (4 x mission safe life)"], \
            log
    if kind == "cycle_fail":
        y = np.where(t < 0.9, 0.12 + 0.88 * (np.sin(2 * np.pi * 11 * t) > 0), 0.0)
        n = min(int(p / 0.9 * 1005), 1005)
        tag = "failed after 1,005 (SDL)" if p >= 0.9 else f"cycle {n:,}"
        return t, y, "time", "pressure", ["SN2, cycled to failure", f"{tag}; 80 required"], log
    if kind == "thermal":
        y = 0.5 + 0.38 * np.sign(np.sin(2 * np.pi * 12 * t + 0.3))
        return t, y, "time", "temperature", ["12 cycles, -20 to 80 \u00b0C, at MEOP (N2)", "13 thermocouples (SDL)"], log
    if kind == "burst" and pid == "P3-fuelnozzle":
        y = np.clip(t / 0.35, 0, 1) * (t < 0.88) + (t >= 0.88) * np.clip(1 - (t - 0.88) / 0.08, 0, 1)
        return t, y, "time", "pressure", ["burst pressure (14 CFR 33.64), held:", "three tips, no burst"], log
    if kind == "burst" and pid == "P1-injector":
        y = np.where(t < 0.3, t / 0.3 * 0.55, np.where(t < 0.55, 0.55, np.where(t < 0.9, 0.55 + (t - 0.55) / 0.35 * 0.45,
                                                                                   0.0)))
        return t, y, "time", "pressure", ["third unit: 1.5 x MEOP, held,", "then taken to failure"], log
    if kind == "burst":
        y = np.where(t < 0.9, t / 0.9, 0.0)
        return t, y, "time", "pressure", ["SN6: burst at 1,875 psi (4.7 x MEOP, SDL)",
                                          "crack through the 0.125 in wall:", "leak before burst"], log
    if kind == "vibe" and pid == "P3-fuelnozzle":
        # engine hardware: sine sweep plus dwell at engine-order frequencies, not a spacecraft random spectrum
        x = np.linspace(0, 1, 200)
        y = 0.25 + 0.5 * np.exp(-((x - 0.55) / 0.06) ** 2) + 0.12 * np.sin(2 * np.pi * 9 * x) ** 2
        return x, y, "frequency (sweep)", "response", ["sine sweep, then endurance at engine-order",
                                                        "frequencies (OEM levels; illustrative)"], log
    if kind == "vibe":
        # GEVS component qualification random spectrum, resampled so the trace can be drawn progressively
        lf = np.linspace(np.log10(20), np.log10(2000), 200)
        la = np.interp(lf, np.log10([20, 50, 800, 2000]), np.log10([0.026, 0.16, 0.16, 0.026]))
        note = ("GEVS qualification, 14.1 g RMS, 3 axes" if pid == "P2-tank"
                else "protoflight random, GEVS levels, 14.1 g RMS")
        return (lf - lf[0]) / (lf[-1] - lf[0]), (la - np.log10(0.01)) / (np.log10(0.3) - np.log10(0.01)), \
            "frequency, 20 to 2,000 Hz", "PSD, g^2/Hz (log)", [note], True
    if kind == "tvac":
        y = 0.5 + 0.4 * np.sign(np.sin(2 * np.pi * 4 * t + 0.3))
        return t, y, "time", "temperature", ["hot and cold plateaus (illustrative)"], log
    if kind == "static":
        x = np.linspace(0, 1, 200)
        y = np.where(x < 0.45, x / 0.45 * 0.667, 0.667 + (1 - np.exp(-(x - 0.45) * 4)) / (1 - np.exp(-0.55 * 4)) * 0.333)
        return x, y, "displacement", "load", ["limit load: no yield", "ultimate = 1.5 x limit"], log
    if kind == "fatigue":
        y = 0.5 + 0.4 * np.sin(2 * np.pi * 14 * t)
        note = "to 2-3 design lives" if pid == "P4-pylonbracket" else "durability (if the category requires it)"
        return t, y, "cycles", "load", [note], log
    if kind == "hotfire":
        y = np.clip(t / 0.08, 0, 1) * (t < 0.88) + (t >= 0.88) * np.clip(1 - (t - 0.88) / 0.05, 0, 1)
        return t, y, "time", "chamber pressure", ["Pc 720 psia (PC020)", "two units, to 2 x the service life",
                                                   "over 7,000 s on this design (NASA)"], log
    if kind == "flow":
        return t, np.sqrt(t), "pressure drop", "flow", ["flow coefficient per circuit"], log
    if kind in ("s11", "s11_post"):
        y = 0.25 + 0.12 * np.sin(2 * np.pi * 5 * t) * np.exp(-((t - 0.5) ** 2) / 0.2)
        return t, y, "110 to 127 GHz", "return loss (illustrative)", ["WR-08 band"], log
    if kind == "pattern":
        th = np.linspace(-40, 40, 200)
        g = np.exp(-(th / 13.0) ** 2 * 1.39)
        y = np.clip(1 + 10 * np.log10(np.maximum(g, 1e-4)) / 40, 0, 1)
        return (th + 40) / 80, y, "angle, -40 to 40 deg", "gain (computed, illustrative)", \
            ["measured gain 20.3 dB +-0.5 dB (NIST)"], log
    if kind == "rough":
        rng = np.random.default_rng(3)
        y = 0.5 + 0.25 * np.convolve(rng.normal(size=220), np.ones(8) / 8, "same")[:200] * (1 - 0.55 * (t > 0.5))
        return t, y, "trace length", "profile", ["Ra 7.6 \u00b5m built, 3.2 \u00b5m bead blasted (NIST/CU)"], log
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
    hero = os.path.join(OUT, key, "hero", "f0120.png")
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
    title = f"{m['id']}: {m['name']} ({m['mat']}; grade {m['grade']})"
    d.rectangle((0, 0, W, 46), fill=(12, 14, 18))
    d.text((16, 12), title, font=font(19, True), fill=(240, 242, 245))
    foot = ("Exploded view. Grades: A maker's CAD, B dimensioned or stated, C scaled from photos, D envelope or "
            "plausible. Blender Cycles.")
    d.rectangle((0, H - 30, W, H), fill=(12, 14, 18))
    d.text((16, H - 24), foot, font=font(13), fill=(190, 196, 205))
    return base


def cmd_stills():
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
    for key in ORDER:
        im = labeled_still(key)
        im.save(os.path.join(OUT, "stills", f"{META[key]['id']}-exploded.png"))
        im.save(os.path.join(OUT, "stills", f"{META[key]['id']}-exploded.jpg"), quality=85)
        print("still", key)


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
        d.text((20, yy), f"Linked, not shown: {r['shows']} ({r['credit']}; {r['license']}).", font=font(13),
               fill=(255, 190, 120))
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
        style = ("FontName=DejaVu Sans,FontSize=10,PrimaryColour=&H00FFFFFF,BackColour=&HA0000000,BorderStyle=4,"
                 "Outline=0,Shadow=0,MarginV=16")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        os.path.join(self.dir, "%05d.jpg"), "-i", wav, "-vf",
                        f"fps=24,subtitles={srt}:force_style='{style}'", "-c:v", "libx264", "-preset", "medium",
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
    vis_t = vis_rows(key, "tests")
    n_st = len(tl["stations"])
    for i, s in enumerate(tl["stations"]):
        a = 1 if i == 0 else s["f_start"] - tl["travel"]
        b = s["f_end"] + (6 if i == n_st - 1 else 0)
        line = nar["tests"].get(s["row_id"], f"Test {s['seq']}: {s['test']}.")
        d_nar = cut.say(line, f"{key}-t{i}")
        src = s["source"]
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
            img = text_block(img, [(f"Test {s['seq']} of {n_st}: {s['test']}", "title"),
                                   (s["standard"], ""), (f"Order: {src}", "accent")], width=600, title_size=19,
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


def action_frame(s):
    """The frame a station holds on while its narration finishes (timelines written since the final-matrix re-cut
    carry ``fail``; older ones hold on their last frame, as the released P4, P5 and P6 cuts do)."""
    f0, f1 = s["f_start"], s["f_end"]
    if s["fail"]:
        return f1 - 1                    # crack and spray showing
    if s["station"] == "cutup":
        return f0 + 18                   # blade back up, section showing
    if s["station"] == "engine":
        return f1 - 4                    # pushed in on the tip
    return f0 + 13


def add_rest(cut, key):
    """Real test footage (representative), then the evidence panel."""
    m = META[key]
    if key in FOOTAGE:
        add_footage(cut, FOOTAGE[key], key + "-footage")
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


def credits_card():
    return title_card(["Sources and credits", "assemblies/README.md and evidence_credits.csv"],
                      "Test order: thread 3's final matrix (155a475, PR 590); parts 1 and 2 were cut from a92010e and "
                      "parts 4 to 6 from its draft (0799ca6e), whose order for them is the same. Narration: Piper TTS, "
                      "LJSpeech voice (public domain). Images and test footage: NASA, U.S. Air Force, U.S. Space Force "
                      "(public domain); A350 pylon photos: Julian Herzog (CC BY 4.0, resized); NASA/JPL-Caltech "
                      "(credited); the catalog's own reconstructions (MIT).")


def add_credits(cut):
    cut.frame(credits_card())
    d_nar = cut.say(N.OUTRO, "outro")
    cut.hold(max(4.0, d_nar))


def cmd_segment(what):
    """One re-cut segment, for splice.py: ``tests:<key>`` (a part's test sequence) or ``credits``. Encoded near
    lossless, since splice.py encodes it again with the parts of the old cuts it keeps."""
    cut = Cut("segment-" + what.replace(":", "-"))
    if what == "credits":
        add_credits(cut)
        name = "credits"
    else:
        key = what.split(":", 1)[1]
        add_tests(cut, key)
        name = f"{META[key]['id']}-tests"
    d = os.path.join(OUT, "segments")
    os.makedirs(d, exist_ok=True)
    out, dur = cut.encode(os.path.join(d, f"{name}.mp4"), crf=10)
    print("segment", out, f"{dur:.3f} s")


def cmd_full():
    cut = Cut("full")
    cut.frame(title_card(["Where the parts sit and how they're tested",
                          "Six metal AM parts, their systems and their test sequences"],
                         "DAL issue 568, thread 2 (issue 571). Draft renders: Blender Cycles on a 4-core runner."))
    d_nar = cut.say(N.INTRO, "intro")
    cut.hold(max(4.0, d_nar))
    add_footage(cut, INTRO_FOOTAGE, "intro-footage", label="How the parts are made (real footage)")
    for key in ORDER:
        if os.path.exists(os.path.join(OUT, key, "tests", "timeline.json")):
            add_part(cut, key)
    add_credits(cut)
    os.makedirs(os.path.join(OUT, "video"), exist_ok=True)
    out, dur = cut.encode(os.path.join(OUT, "video", "six-parts-full-cut.mp4"))
    with open(os.path.join(OUT, "video", "six-parts-full-cut.chapters.txt"), "w") as fh:
        fh.write("0:00 Introduction\n")
        for s, title in cut.markers:
            fh.write(f"{int(s) // 60}:{int(s) % 60:02d} {title}\n")
    print("video", out, f"{dur:.1f} s")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "stills":
        cmd_stills()
    elif c == "part":
        cmd_part(sys.argv[2])
    elif c == "full":
        cmd_full()
    elif c == "segment":
        cmd_segment(sys.argv[2])
    elif c == "evidence":
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for key in ORDER:
            evidence_panel(key).save(os.path.join(OUT, "stills", f"{META[key]['id']}-evidence.jpg"), quality=85)
            print("evidence", key)
