"""Redraw the atomizer touchscreen (main page and Advanced Ultrasonics page) as clean vector art.

The photos of the screen have glare and reflections, so the SOP uses these drawings instead.
Every label, value, button and icon below was read off the two photos posted in issue #251
(main page: img9, Advanced Ultrasonics: img7 in annotate_photos.py). Positions are measured
from the photos and squared up. Units: the screen's content area is 1600 x 880.

    python SOP/tools/draw_screens.py     # writes SOP/img/screen-*.svg and SOP/img/screen-*.png

Needs Google Chrome or Chromium to render the PNGs.
"""

import math
import os
import shutil
import subprocess
import tempfile

from PIL import ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS_TTF = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
IMG = os.path.join(HERE, "img")

W, H = 1600, 880  # screen content area
PAD = 48  # bezel around it
SCALE = 2  # PNG pixels per unit

SANS = "'Liberation Sans', Arial, Helvetica, sans-serif"
SERIF = "'DejaVu Serif', Georgia, serif"
WHITE = "#f4f5f6"
PANEL = "#202428"  # main working area
CARD = "#111316"  # darker cards inside it
GROUP = "#5d646b"  # outline of a button group
BLACK = "#0b0c0e"
GREY_BTN = "#2c3035"


def width(s, size):
    """Width of `s` in Liberation Sans at `size` units (what Chrome draws for SANS)."""
    return ImageFont.truetype(SANS_TTF, size * 10).getlength(s) / 10


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=21, anchor="start", fill=WHITE, family=SANS, weight="normal", extra=""):
    return ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" '
            'text-anchor="%s" %s>%s</text>' % (x, y, family, size, weight, fill, anchor, extra, esc(s)))


def rect(x0, y0, x1, y1, fill="none", stroke="none", sw=0, r=0):
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" stroke="%s" '
            'stroke-width="%s"/>' % (x0, y0, x1 - x0, y1 - y0, r, fill, stroke, sw))


def line(x0, y0, x1, y1, stroke=WHITE, sw=2):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>' % (
        x0, y0, x1, y1, stroke, sw)


def button(x0, y0, x1, y1, label, grey=False, size=19):
    """A touchscreen button: white outline, bold serif caption on one or two lines."""
    out = [rect(x0, y0, x1, y1, fill=GREY_BTN if grey else "#08090a",
                stroke="#454b52" if grey else WHITE, sw=2.4)]
    lines = label.split("\n")
    cy = (y0 + y1) / 2
    lh = size * 1.15
    top = cy - lh * (len(lines) - 1) / 2
    for i, s in enumerate(lines):
        out.append(text((x0 + x1) / 2, top + i * lh + size * 0.36, s, size=size, anchor="middle",
                        family=SERIF, weight="bold"))
    return "".join(out)


def field(x0, y0, x1, y1, value, size=22, stroke=WHITE, fill="#050607", anchor="middle", r=0, sw=2):
    out = [rect(x0, y0, x1, y1, fill=fill, stroke=stroke, sw=sw if stroke != "none" else 0, r=r)]
    x = (x0 + x1) / 2 if anchor == "middle" else x0 + 8
    out.append(text(x, (y0 + y1) / 2 + size * 0.36, value, size=size, anchor=anchor))
    return "".join(out)


def reading(x0, x1, y, label, value, size=21, label_w=None):
    """A label underlined in bold, a thin rule to the right edge, the value right-aligned."""
    lw = label_w if label_w else width(label, size) + 2
    return "".join([
        line(x0, y + 7, x1, y + 7, sw=1.6),
        line(x0, y + 7, x0 + lw, y + 7, sw=3),
        text(x0 + 2, y, label, size=size),
        text(x1 - 2, y, value, size=size, anchor="end"),
    ])


def dropdown(cx, cy):
    return ('<circle cx="%.1f" cy="%.1f" r="9.5" fill="#3d9df5"/>'
            '<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="white" stroke-width="2.4" '
            'stroke-linecap="round" stroke-linejoin="round"/>' % (cx, cy, cx - 4.5, cy - 2, cx, cy + 2.8, cx + 4.5, cy - 2))


def status_and_slider(ready_lit=False):
    """READY / WORKING / SCAN OK / ERROR boxes and the amplitude slider (50 to 100 %)."""
    out = [rect(588, 60, 1054, 129, fill=CARD), rect(588, 138, 1054, 220, fill=CARD)]
    for i, name in enumerate(["READY", "WORKING", "SCAN OK", "ERROR"]):
        cx = 646 + i * 116.5
        lit = ready_lit and name == "READY"
        out.append(rect(cx - 12, 66, cx + 12, 90, fill="#d7dbde" if lit else "none", stroke=WHITE, sw=2.2))
        out.append(text(cx, 120, name, size=21, anchor="middle"))
    x0, x1 = 616, 1024
    n = 24
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        major = i % 6 == 0
        out.append(line(x, 150, x, 166 if major else 160, sw=2 if major else 1.6))
        if major:
            out.append(text(x, 146, ["50", "62", "75", "88", "100"][i // 6], size=10, anchor="middle"))
    out.append(line(636, 191, x1, 191, sw=3.2))
    out.append(rect(596, 175, 636, 205, fill="#08090a", stroke=WHITE, sw=2.2))
    return "".join(out)


# ---- Sidebar icons, each centered on (cx, cy) ----

def icon_furnace(cx, cy):
    dots = "".join('<circle cx="%.1f" cy="%.1f" r="1.3" fill="%s"/>' % (x, cy - 45 + 5.6 * i, WHITE)
                   for x in (cx - 17.5, cx + 17.5) for i in range(6))
    wave = " ".join("%.1f,%.1f" % (cx - 28 + i * 1.0, cy + 24 - 4.5 * math.sin(i * 2 * math.pi / 14 - math.pi / 2))
                    for i in range(57))
    return ('<path d="M%.1f,%.1f V%.1f H%.1f V%.1f H%.1f V%.1f H%.1f V%.1f Z" fill="none" stroke="%s" '
            'stroke-width="2" stroke-linejoin="round"/>' % (cx - 22, cy - 50, cy - 8, cx + 22, cy - 50, cx + 13,
                                                              cy - 16, cx - 13, cy - 50, WHITE)
            + dots
            + rect(cx - 10, cy - 38, cx + 10, cy - 19, fill="#bfe4f0")
            + "".join(line(cx - 6, y, cx + 5, y, stroke="#3b6b7a", sw=1.4) for y in (cy - 33, cy - 28.5, cy - 24))
            + line(cx, cy - 8, cx, cy + 14, sw=1.6)
            + '<polyline points="%s" fill="none" stroke="%s" stroke-width="2"/>' % (wave, WHITE))


def icon_back(cx, cy):
    return ('<path d="M%.1f,%.1f H%.1f V%.1f H%.1f M%.1f,%.1f l9,-7 M%.1f,%.1f l9,7" fill="none" stroke="%s" '
            'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>' % (
                cx - 20, cy - 11, cx + 19, cy + 17, cx - 14, cx - 20, cy - 11, cx - 20, cy - 11, WHITE))


def icon_gear(cx, cy, r=21, sw=2.2, teeth=8, plain=False):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        rr = r if i % 4 in (0, 1) else r * 0.76
        pts.append("%.2f,%.2f" % (cx + rr * math.cos(a), cy + rr * math.sin(a)))
    gear = '<polygon points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (
        " ".join(pts), WHITE, sw)
    rr = r * 0.42
    if plain:
        return gear + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%s"/>' % (
            cx, cy, rr, WHITE, sw)
    # The side key's ring is open from 9 to 12 o'clock and has a dot in the middle
    return (gear + '<path d="M%.1f,%.1f A%.1f,%.1f 0 1 1 %.1f,%.1f" fill="none" stroke="%s" stroke-width="%s"/>'
            % (cx, cy - rr, rr, rr, cx - rr, cy, WHITE, sw)
            + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, r * 0.14, WHITE))


def icon_messages(cx, cy):
    return ('<path d="M%.1f,%.1f H%.1f V%.1f H%.1f L%.1f,%.1f L%.1f,%.1f H%.1f Z" fill="none" stroke="%s" '
            'stroke-width="2.2" stroke-linejoin="round"/>' % (
                cx - 20, cy - 24, cx + 18, cy + 2, cx - 6, cx - 17, cy + 14, cx - 13, cy + 2, cx - 20, WHITE)
            + "".join(line(cx - 13, y, cx + 11, y, sw=1.8) for y in (cy - 17, cy - 11.5, cy - 6))
            + '<circle cx="%.1f" cy="%.1f" r="11" fill="#e53935"/>' % (cx + 7, cy + 19)
            + text(cx + 7, cy + 24.5, "1", size=15, anchor="middle", fill="white", weight="bold"))


def icon_wave(cx, cy, s=1.0):
    x0, y0 = cx - 25 * s, cy + 22 * s
    pts = " ".join("%.1f,%.1f" % (cx - 19 * s + i * 0.5 * s, cy - 1 * s - 17 * s * math.cos(i * 3.5 * 2 * math.pi / 80))
                   for i in range(81))
    return ('<path d="M%.1f,%.1f V%.1f M%.1f,%.1f H%.1f" fill="none" stroke="%s" stroke-width="2"/>'
            '<path d="M%.1f,%.1f l-3.5,6 h7 Z M%.1f,%.1f l-6,-3.5 v7 Z" fill="%s"/>'
            '<polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (
                x0, y0, cy - 26 * s, x0, y0, cx + 27 * s, WHITE, x0, cy - 28 * s, cx + 29 * s, y0, WHITE, pts, WHITE))


def icon_user(cx, cy):
    return ('<path d="M%.1f,%.1f V%.1f Q%.1f,%.1f %.1f,%.1f A10.5,10.5 0 1 1 %.1f,%.1f Q%.1f,%.1f %.1f,%.1f V%.1f Z" '
            'fill="none" stroke="%s" stroke-width="2.2" stroke-linejoin="round"/>' % (
                cx - 20, cy + 21, cy + 11, cx - 20, cy + 2, cx - 6, cy - 1.4, cx + 6, cy - 1.4, cx + 20, cy + 2,
                cx + 20, cy + 11, cy + 21, WHITE))


def icon_save(cx, cy):
    return ('<path d="M%.1f,%.1f H%.1f L%.1f,%.1f V%.1f H%.1f Z" fill="none" stroke="%s" stroke-width="2.2" '
            'stroke-linejoin="round"/>' % (cx - 18, cy - 21, cx + 11, cx + 18, cy - 14, cy + 21, cx - 18, WHITE)
            + rect(cx - 10, cy - 21, cx + 8, cy - 9, stroke=WHITE, sw=2)
            + rect(cx - 12, cy + 1, cx + 12, cy + 16, stroke=WHITE, sw=2)
            + "".join(line(cx - 8, y, cx + 8, y, sw=1.6) for y in (cy + 5.5, cy + 9, cy + 12.5)))


def sidebar(icons):
    """The column of page keys on the right edge. icons: one drawing function per tile."""
    out = [line(1505, 40, 1505, 878, sw=2.2)]
    tops = [40, 165, 255, 345, 435, 525, 615]
    for y in tops[1:]:
        out.append(line(1505, y, 1594, y, sw=2.2))
    for i, f in enumerate(icons):
        cy = (tops[i] + tops[i + 1]) / 2 + (2 if i == 0 else 0)
        out.append(f(1549, cy))
    return "".join(out)


def frame(body):
    """Bezel, black glass and the page drawn in `body`."""
    vb = (-PAD, -PAD, W + 2 * PAD, H + 2 * PAD)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="%d" height="%d">'
            % (vb + (vb[2], vb[3]))
            + rect(-PAD, -PAD, W + PAD, H + PAD, fill="#8d9297", r=22)
            + rect(-PAD + 5, -PAD + 5, W + PAD - 5, H + PAD - 5, fill="none", stroke="#a9adb1", sw=2, r=18)
            + rect(-20, -20, W + 20, H + 20, fill="#d9dcdf", r=8)
            + rect(-16, -16, W + 16, H + 16, fill=BLACK, r=6)
            + body + "</svg>")


def main_page():
    b = [rect(10, 6, 1090, 872, fill=PANEL)]
    # Left column: gas wash, chamber buttons, pressure set-points
    b += [rect(53, 57, 533, 405, stroke=GROUP, sw=1.6, r=3), rect(326, 247, 530, 405, fill=CARD),
          field(335, 256, 521, 303, "1", size=26), text(428, 334, "CYCLES", anchor="middle"),
          button(328, 341, 528, 405, "GAS WASH")]
    b += [rect(56, 423, 533, 677, stroke=GROUP, sw=1.6, r=3),
          button(62, 430, 264, 494, "VACUUM\nPUMP"), button(328, 430, 528, 494, "VACUUM\nVALVE"),
          button(62, 519, 264, 583, "PROTECTIVE\nGAS"), button(328, 519, 528, 583, "VENT\nVALVE"),
          button(328, 607, 528, 671, "TRANSDUCER\nCOOLING")]
    b += [rect(56, 690, 533, 852, stroke=GROUP, sw=1.6, r=3),
          rect(68, 696, 268, 846, fill=CARD), rect(326, 696, 530, 846, fill=CARD),
          field(78, 704, 258, 748, "150 [mbar]", size=21, stroke="#cfd3d6"),
          text(168, 775, "PRESSURE [mbar]", anchor="middle"),
          button(72, 783, 264, 840, "PRESSURE\nCONTROL", size=18),
          field(336, 704, 520, 748, "-8.5e+02", size=21, stroke="#cfd3d6"),
          text(428, 775, "PRESSURE [mbar]", anchor="middle"),
          button(330, 783, 526, 840, "CHAMBER\nPREPARE", size=18)]
    # Center: ultrasonics
    b.append(rect(578, 52, 1062, 562, stroke=GROUP, sw=1.6, r=3))
    b.append(status_and_slider())
    b += [rect(588, 252, 787, 410, fill=CARD), field(598, 261, 778, 307, "0 [Hz]", size=21, stroke="none", fill="#2e3237"),
          text(688, 334, "SCANNED FREQ.", anchor="middle"), button(590, 341, 785, 405, "ULTRASONIC\nSCAN"),
          rect(845, 252, 1042, 410, fill=CARD), field(851, 262, 1036, 309, "40 [kHz]", size=34, anchor="start", r=5, sw=1.6),
          dropdown(1021, 286), text(943, 336, "SET FREQUENCY", anchor="middle"),
          button(848, 345, 1039, 406, "ULTRASONIC\nSTART", grey=True)]
    for i, (lab, val) in enumerate([("AMPLITUDE REAL", "0 [%]"), ("FREQUENCY", "0 [Hz]"), ("POWER", "0 [W]")]):
        b.append(reading(586, 1030, 452 + i * 44.5, lab, val))
    # Right: readings
    b.append(text(1138, 118, "INDUCTION ATOMIZATION", size=27))
    for i, (lab, val) in enumerate([("CHAMBER PRESSURE", "5 [mbar]"), ("INDUTHERM TEMP.", "23[°C]"),
                                    ("OXYGEN ACCURATE", "556 [ppm]")]):
        b.append(reading(1136, 1490, 203 + i * 43, lab, val, size=20))
    b.append(sidebar([icon_furnace, icon_back, icon_gear, icon_messages, icon_wave, icon_user]))
    return frame("".join(b))


def ultrasonics_page():
    b = [rect(10, 8, 1090, 872, fill=PANEL)]
    # Scan mode, set frequency, ultrasonic start, amplitude set
    b += [text(150, 72, "SCAN MODE", anchor="middle"),
          rect(46, 84, 150, 120, fill="#d5dad3"), rect(150, 84, 254, 120, fill="#15171a"),
          rect(46, 84, 254, 120, stroke=WHITE, sw=2),
          text(98, 109, "OFF", size=20, anchor="middle", fill="#4d5357"),
          text(202, 109, "ON", size=20, anchor="middle", fill="#cfd3d6"),
          field(52, 143, 290, 196, "40 [kHz]", size=38, stroke="#5a6066", fill="#1a1d20", anchor="start", r=5, sw=1.4),
          dropdown(274, 171),
          rect(322, 46, 529, 216, fill=CARD),
          button(330, 54, 521, 120, "ULTRASONIC\nSTART", grey=True),
          text(426, 150, "AMPLITUDE SET [%]", anchor="middle"),
          field(331, 159, 521, 208, "0[%]", size=24)]
    b.append(status_and_slider(ready_lit=True))
    # Scan plot: power (red axis, 0-400 W) and frequency (blue axis, 18000-41500 Hz) against time
    px0, py0, px1, py1 = 76, 246, 1039, 633
    rows = [py0 + (py1 - py0) * i / 4 for i in range(5)]
    b += ['<defs><clipPath id="plot"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath></defs>'
          % (px0, py0, px1 - px0, py1 - py0),
          rect(px0, py0, px1, py1, fill="#16191c")]
    for y in rows[1:4]:
        b.append(line(172, y, px1, y, stroke="#e6e9ec", sw=1.6))
    for i, x in enumerate([250, 424, 598, 771, 944]):
        b.append(line(x, py0, x, py1 + 8, stroke="#e6e9ec", sw=1.6))
        b.append(text(x, py1 + 27, "00:59:%02d" % (38 + 2 * i), size=17, anchor="middle"))
    b += [line(123, py0, 123, py1, stroke="#d8392e", sw=2.2), line(172, py0, 172, py1, stroke="#2f73ee", sw=2.6),
          rect(px0, py0, px1, py1, stroke=WHITE, sw=2.2),
          line(px0, py1, px0, py1 + 34, sw=2.2), line(px1, py1, px1, py1 + 34, sw=2.2)]
    labels = []
    for i, (pw, fq) in enumerate(zip(["400", "300", "200", "100", "0"], ["41500", "35625", "29750", "23875", "18000"])):
        y = rows[i]
        labels.append(text(0, 0, pw, size=17, anchor="middle", extra='transform="translate(118,%.1f) rotate(-90)"' % (y - 4)))
        labels.append(text(0, 0, fq, size=17, anchor="middle", extra='transform="translate(167,%.1f) rotate(-90)"' % (y - 4)))
    b.append('<g clip-path="url(#plot)">%s</g>' % "".join(labels))
    b += [text(0, 0, "Power", size=17, anchor="middle", extra='transform="translate(97,456) rotate(-90)"'),
          line(91, 404, 91, 428, stroke="#d8392e", sw=2),
          text(0, 0, "Frequency", size=17, anchor="middle", extra='transform="translate(147,452) rotate(-90)"'),
          line(141, 389, 141, 412, stroke="#2f73ee", sw=2.2),
          text(180, 271, "12/05/2026", size=19, fill="#ff4133")]
    b += [rect(916, 264, 974, 299, stroke="#8b9197", sw=1.5, r=4), icon_gear(945, 281.5, r=11, sw=1.5, teeth=12, plain=True),
          rect(981, 264, 1036, 299, stroke="#8b9197", sw=1.5, r=4),
          '<circle cx="999" cy="289" r="5" fill="none" stroke="%s" stroke-width="1.5"/>' % WHITE,
          '<circle cx="1018" cy="274" r="5" fill="none" stroke="%s" stroke-width="1.5"/>' % WHITE,
          '<path d="M997,291 L1020,272 M997,291 l1,-7 M997,291 l7,-1 M1020,272 l-1,7 M1020,272 l-7,1" stroke="%s" '
          'stroke-width="2.2" stroke-linecap="round"/>' % WHITE]
    # Scan settings
    for i, (lab, val) in enumerate([("F MIN", "39000"), ("F MAX", "41000"), ("SCAN STEP", "5"), ("F NOMINAL", "0.0")]):
        y = 702 + i * 42
        b += [line(81, y + 7, 529, y + 7, sw=1.6), line(81, y + 7, 85 + width(lab, 20), y + 7, sw=3),
              text(83, y, lab, size=20)]
        if lab != "F NOMINAL":
            b.append(rect(381, y - 20, 487, y + 4, fill="#050607", stroke=WHITE, sw=1.6))
        b += [text(434, y, val, size=19, anchor="middle"), text(497, y, "[Hz]", size=19)]
    for i, (lab, val) in enumerate([("F START", "40420"), ("F STOP", "39420"), ("F START OFFSET", "200"),
                                    ("F STOP OFFSET", "600")]):
        y = 702 + i * 42
        b += [rect(590, y - 21, 890, y + 5, fill="#050607"), line(590, y + 7, 1034, y + 7, sw=1.6),
              line(590, y + 7, 594 + width(lab, 20), y + 7, sw=3), text(592, y, lab, size=20),
              rect(890, y - 20, 989, y + 4, fill="#050607", stroke=WHITE, sw=1.6),
              text(940, y, val, size=19, anchor="middle"), text(1003, y, "[Hz]", size=19)]
    # Right: readings
    b.append(text(1138, 108, "ADVANCED ULTRASONICS", size=27))
    rows = [("AMPLITUDE REAL", "0 [%]"), ("FREQUENCY", "0 [Hz]"), ("POWER", "0 [W]"), ("VOLTAGE", "0.00 [V]"),
            ("PHASE", "0.0000 [rad]"), ("IMPEDANCE", "0 [Ω]"), ("PWM", "0     "), ("OUT CURR.", "0.00 [A]"),
            ("COMP CURR.", "0.00 [A]"), ("TIME", "0 [ms]"), ("ENERGY", "0 [J]")]
    for i, (lab, val) in enumerate(rows):
        y = 177 + i * 44.7
        if lab == "PWM":
            b += [line(1136, y + 7, 1490, y + 7, sw=1.6), line(1136, y + 7, 1140 + width("PWM", 20), y + 7, sw=3),
                  text(1138, y, lab, size=20), text(1446, y, "0", size=20, anchor="end")]
        else:
            b.append(reading(1136, 1490, y, lab, val, size=20))
    b.append(sidebar([lambda x, y: icon_wave(x, y, 1.15), icon_back, icon_gear, icon_messages, icon_save, icon_user]))
    return frame("".join(b))


def render(svg, png):
    """Render an SVG string to PNG with headless Chrome at SCALE pixels per unit."""
    w, h = (W + 2 * PAD) * SCALE, (H + 2 * PAD) * SCALE
    chrome = next(c for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c))
    page = ('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#fff}'
            'svg{display:block;width:%dpx;height:%dpx}</style></head><body>%s</body></html>' % (w, h, svg))
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "screen.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(page)
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=%d,%d" % (w, h),
                        "--user-data-dir=" + os.path.join(tmp, "profile"), "--screenshot=" + png,
                        "file://" + path], check=True, capture_output=True)
    print("wrote", png, os.path.getsize(png) // 1024, "KB")


def unit_to_px(x, y):
    """Map screen units to pixels in the rendered PNG (used by annotate_photos.py)."""
    return ((x + PAD) * SCALE, (y + PAD) * SCALE)


def main():
    os.makedirs(IMG, exist_ok=True)
    for name, svg in (("screen-main", main_page()), ("screen-ultrasonics", ultrasonics_page())):
        with open(os.path.join(IMG, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg + "\n")
        render(svg, os.path.join(IMG, name + ".png"))


if __name__ == "__main__":
    main()
