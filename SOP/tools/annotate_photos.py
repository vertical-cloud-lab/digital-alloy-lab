"""Draw the labeled arrows on the atomizer SOP photos.

The nine photos were posted by Gage in issue #251. Usage:

    python SOP/tools/annotate_photos.py --download /tmp/sop-photos   # fetch the originals once
    python SOP/tools/annotate_photos.py /tmp/sop-photos               # write SOP/img/fig*
    python SOP/tools/annotate_photos.py --screens                     # only Figures 3 and 4

Figures 3 and 4 (the touchscreen) use the clean redraws from draw_screens.py instead of the
photos, which have glare and reflections. Run draw_screens.py first if the drawings changed.

Each label sits in a white margin beside the photo, with an arrow to the part it names. All
coordinates below are pixels in the original photo.
"""

import argparse
import os
import urllib.request

from PIL import Image, ImageDraw, ImageFont

from draw_screens import unit_to_px

PHOTOS = {
    "img1": "https://github.com/user-attachments/assets/5508435d-f307-4b92-abfc-fd1b78a6bdae",  # argon regulator
    "img2": "https://github.com/user-attachments/assets/f7b068fc-49ed-4a2b-881a-a7d619cb298d",  # open chamber
    "img3": "https://github.com/user-attachments/assets/78d8713f-1bcf-4da2-a589-c253bc31f566",  # furnace keypad
    "img4": "https://github.com/user-attachments/assets/b3a00751-ec94-4675-ba74-8700cdf18b3c",  # heat exchanger
    "img5": "https://github.com/user-attachments/assets/2805ae5b-3c86-427c-a05f-c5d52718dd85",  # furnace cabinet
    "img6": "https://github.com/user-attachments/assets/db1a225b-8c77-4981-9f53-364a62dae7c9",  # furnace top
    "img7": "https://github.com/user-attachments/assets/37188189-f258-4ef2-956b-f5b04036502e",  # ultrasonics page
    "img8": "https://github.com/user-attachments/assets/362b5217-232e-40af-86de-9dbe2a264030",  # ultrasonic tower door, outside
    "img9": "https://github.com/user-attachments/assets/04f3ff54-609c-4e71-9386-8b892159ab20",  # main touchscreen page
}

BOLD = "/usr/share/fonts/truetype/lato/Lato-Black.ttf"
REG = "/usr/share/fonts/truetype/lato/Lato-Semibold.ttf"
RED = (214, 0, 28)
GREY = (110, 110, 110)
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def arrow(draw, start, tip, colour, width, head):
    """A line with a filled head at `tip`, drawn over a white halo so it shows on any background."""
    sx, sy = start
    tx, ty = tip
    dx, dy = tx - sx, ty - sy
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    bx, by = tx - ux * head, ty - uy * head  # base of the head
    px, py = -uy, ux
    tri = [(tx, ty), (bx + px * head * 0.45, by + py * head * 0.45), (bx - px * head * 0.45, by - py * head * 0.45)]
    halo = width + 10
    draw.line([start, (bx, by)], fill="white", width=halo)
    big = [(tx + ux * 7, ty + uy * 7),
           (bx + px * (head * 0.45 + 8) - ux * 6, by + py * (head * 0.45 + 8) - uy * 6),
           (bx - px * (head * 0.45 + 8) - ux * 6, by - py * (head * 0.45 + 8) - uy * 6)]
    draw.polygon(big, fill="white")
    draw.line([start, (bx, by)], fill=colour, width=width)
    draw.polygon(tri, fill=colour)


def panel(src, crop=None, scale=1.0, margins=(700, 700, 0, 0), callouts=(), fsize=56, boxes=(), tags=()):
    """Return the photo with white margins (left, right, top, bottom) and labeled arrows.

    callouts: dicts with side ('L', 'R', 'T', 'B'), pos (y for L/R, x for T/B), title, text,
    tips [(x, y)], optional boxes [(x0, y0, x1, y1)] to outline, optional grey=True.
    """
    im = Image.open(src).convert("RGB")
    ox, oy = 0, 0
    if crop:
        im = im.crop(crop)
        ox, oy = crop[0], crop[1]
    if scale != 1.0:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    L, R, T, B = margins
    W, H = im.size
    canvas = Image.new("RGB", (W + L + R, H + T + B), "white")
    canvas.paste(im, (L, T))
    d = ImageDraw.Draw(canvas)

    def P(x, y):
        return (L + (x - ox) * scale, T + (y - oy) * scale)

    fb, fr = font(BOLD, fsize), font(REG, round(fsize * 0.86))
    lw, head, pad = max(6, round(fsize * 0.17)), round(fsize * 0.95), round(fsize * 0.35)

    for (x0, y0, x1, y1), colour in boxes:
        d.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=round(fsize * 0.25), outline=colour, width=lw)
    for c in callouts:
        colour = GREY if c.get("grey") else RED
        for (x0, y0, x1, y1) in c.get("boxes", []):
            d.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=round(fsize * 0.25), outline=colour, width=lw)
        side = c["side"]
        boxw = (L if side == "L" else R if side == "R" else c.get("w", 900)) - 2 * pad - 30
        tl = wrap(d, c["title"], fb, boxw - 2 * pad)
        bl = wrap(d, c.get("text", ""), fr, boxw - 2 * pad) if c.get("text") else []
        lh_b, lh_r = round(fsize * 1.12), round(fsize * 1.0)
        th = len(tl) * lh_b + len(bl) * lh_r + 2 * pad
        tw = max([d.textlength(s, font=fb) for s in tl] + [d.textlength(s, font=fr) for s in bl]) + 2 * pad
        if side == "L":
            bx1 = L - 30
            bx0 = bx1 - tw
            cy = T + (c["pos"] - oy) * scale
            by0 = cy - th / 2
            anchor = (bx1, cy)
        elif side == "R":
            bx0 = L + W + 30
            cy = T + (c["pos"] - oy) * scale
            by0 = cy - th / 2
            anchor = (bx0, cy)
        elif side == "T":
            cx = L + (c["pos"] - ox) * scale
            bx0 = cx - tw / 2
            by0 = T - 30 - th
            anchor = (cx, T - 30)
        else:  # "B"
            cx = L + (c["pos"] - ox) * scale
            bx0 = cx - tw / 2
            by0 = T + H + 30
            anchor = (cx, by0)
        bx1 = bx0 + tw
        by1 = by0 + th
        for tip in c["tips"]:
            arrow(d, anchor, P(*tip), colour, lw, head)
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=round(fsize * 0.3), fill="white", outline=colour, width=lw)
        y = by0 + pad
        for s in tl:
            d.text((bx0 + pad, y), s, font=fb, fill=(0, 0, 0))
            y += lh_b
        for s in bl:
            d.text((bx0 + pad, y), s, font=fr, fill=(40, 40, 40))
            y += lh_r
    for (x, y, label) in tags:
        f = font(BOLD, round(fsize * 1.4))
        cx, cy = P(x, y)
        r = fsize * 0.95
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline="white", width=6)
        d.text((cx, cy), label, font=f, fill="white", anchor="mm")
    return canvas


def stack(images, width, gap=40):
    scaled = [im.resize((width, round(im.height * width / im.width)), Image.LANCZOS) for im in images]
    out = Image.new("RGB", (width, sum(im.height for im in scaled) + gap * (len(scaled) - 1)), "white")
    y = 0
    for im in scaled:
        out.paste(im, (0, y))
        y += im.height + gap
    return out


def lettered(im, letter, gutter=230):
    """The close-up with a gutter on its left holding its letter, as in the overview."""
    out = Image.new("RGB", (im.width + gutter, im.height), "white")
    out.paste(im, (gutter, 0))
    d = ImageDraw.Draw(out)
    r, cx, cy = 92, gutter // 2, im.height // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline="white", width=6)
    d.text((cx, cy), letter, font=font(BOLD, 136), fill="white", anchor="mm")
    return out


def save(im, name, width=1800):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path = os.path.join(OUT_DIR, name)
    if name.endswith(".png"):  # line art: PNG keeps the edges sharp
        im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
    else:
        im.save(path, quality=84, optimize=True, progressive=True)
    print(name, im.size, os.path.getsize(path) // 1024, "KB")


# Keys of the furnace keypad in photo img3, as (x0, y0, x1, y1)
K = {
    "temp-": (455, 1425, 628, 1595), "temp+": (658, 1422, 832, 1592),
    "gas": (470, 1870, 635, 2030), "melt": (668, 1868, 835, 2028), "grain": (867, 1865, 1035, 2025),
    "seal": (1065, 1860, 1232, 2020), "turbo": (1262, 1855, 1430, 2015),
    "gstop": (475, 2060, 632, 2210), "gstart": (682, 2060, 830, 2210), "vac": (1068, 2048, 1230, 2205),
}

SCREENS = os.path.join(OUT_DIR, "screen-%s.png")
U = unit_to_px  # screen units of draw_screens.py (content area 1600 x 880) to pixels in its PNGs


def UB(x0, y0, x1, y1):
    return U(x0, y0) + U(x1, y1)


def build_screens():
    """Figures 3 and 4 from the redrawn touchscreen."""
    main = SCREENS % "main"
    # Figure 3: the whole main page, then close-ups of its left part (A) and right part (B)
    A = (45, 318, 545, 858)
    Bc = (575, 50, 1600, 560)
    over = panel(main, margins=(0, 0, 0, 0), fsize=70, boxes=[(UB(*A), RED), (UB(*Bc), RED)],
                 tags=[U(A[0] + 6, A[1] + 6) + ("A",), U(Bc[0] + 6, Bc[1] + 6) + ("B",)])
    y = lambda v: U(0, v)[1]
    x = lambda v: U(v, 0)[0]
    pa = panel(main, crop=UB(*A), scale=1.0, margins=(760, 760, 0, 0), fsize=52, callouts=[
        dict(side="L", pos=y(440), title="VACUUM PUMP", text="Chamber pump", tips=[U(62, 462)],
             boxes=[UB(62, 430, 264, 494)]),
        dict(side="L", pos=y(600), title="PROTECTIVE GAS", text="Argon into the chamber", tips=[U(62, 551)],
             boxes=[UB(62, 519, 264, 583)]),
        dict(side="L", pos=y(790), title="PRESSURE CONTROL", text="Holds the chamber at the setpoint above it (150 mbar)",
             tips=[U(72, 811)], boxes=[UB(72, 783, 264, 840)]),
        dict(side="R", pos=y(373), title="GAS WASH", text="Not used. Use the keypad's Gas Wash", tips=[U(528, 373)],
             boxes=[UB(328, 341, 528, 405)], grey=True),
        dict(side="R", pos=y(475), title="VACUUM VALVE", text="Opens the chamber to the pump", tips=[U(528, 462)],
             boxes=[UB(328, 430, 528, 494)]),
        dict(side="R", pos=y(580), title="VENT VALVE", text="Lets air in to open the chamber", tips=[U(528, 551)],
             boxes=[UB(328, 519, 528, 583)]),
        dict(side="R", pos=y(685), title="TRANSDUCER COOLING", text="Air to the transducer", tips=[U(528, 639)],
             boxes=[UB(328, 607, 528, 671)]),
        dict(side="R", pos=y(800), title="CHAMBER PREPARE", text="Not used in this SOP", tips=[U(526, 811)],
             boxes=[UB(330, 783, 526, 840)], grey=True),
    ])
    pb = panel(main, crop=UB(*Bc), scale=1.0, margins=(760, 760, 0, 330), fsize=52, callouts=[
        dict(side="L", pos=y(95), title="STATUS LIGHTS", text="Ready, Working, Scan OK, Error", tips=[U(588, 95)],
             boxes=[UB(588, 60, 1054, 129)]),
        dict(side="L", pos=y(200), title="AMPLITUDE SLIDER", text="Set 90 % before Ultrasonic Start",
             tips=[U(594, 190)], boxes=[UB(588, 138, 1054, 220)]),
        dict(side="L", pos=y(300), title="SCANNED FREQUENCY", text="Result of the scan, Hz", tips=[U(598, 284)],
             boxes=[UB(598, 261, 778, 307)]),
        dict(side="L", pos=y(400), title="ULTRASONIC SCAN", text="Tests the tower", tips=[U(590, 373)],
             boxes=[UB(590, 341, 785, 405)]),
        dict(side="L", pos=y(505), title="LIVE READINGS", text="Amplitude, frequency and power while vibrating",
             tips=[U(584, 497)], boxes=[UB(584, 428, 1032, 556)]),
        dict(side="R", pos=y(150), title="CHAMBER PRESSURE", tips=[U(1492, 197)], boxes=[UB(1134, 176, 1492, 214)]),
        dict(side="R", pos=y(270), title="INDUTHERM TEMP.", text="Furnace temperature", tips=[U(1492, 240)],
             boxes=[UB(1134, 219, 1492, 257)]),
        dict(side="R", pos=y(400), title="OXYGEN ACCURATE", text="O₂ in ppm. Read it at 150 mbar, not under vacuum",
             tips=[U(1492, 284)], boxes=[UB(1134, 262, 1492, 300)]),
        dict(side="R", pos=y(530), title="ADVANCED ULTRASONICS", text="This key opens the page in Figure 4",
             tips=[U(1594, 480)], boxes=[UB(1508, 437, 1594, 523)]),
        dict(side="B", pos=x(943), w=1150, title="ULTRASONIC START",
             text="Starts the vibration. Press again to stop", tips=[U(943, 408)], boxes=[UB(848, 345, 1039, 406)]),
    ])
    save(stack([over, lettered(pa, "A"), lettered(pb, "B")], 2400, gap=70), "fig3-touchscreen-main.png", width=2400)

    # Figure 4: Advanced Ultrasonics page
    save(panel(SCREENS % "ultrasonics", margins=(760, 0, 300, 0), fsize=60, callouts=[
        dict(side="T", pos=x(425), title="ULTRASONIC START", text="Same as on the main page", tips=[U(425, 54)],
             boxes=[UB(330, 54, 521, 120)]),
        dict(side="L", pos=y(228), title="AMPLITUDE SET [%]", text="Shows the value set with the slider",
             tips=[U(331, 204)], boxes=[UB(331, 159, 521, 208)]),
        dict(side="L", pos=y(450), title="SCAN PLOT", text="A correct scan shows one peak and one trough across the whole scan",
             tips=[U(76, 440)],
             boxes=[UB(76, 246, 1039, 633)]),
        dict(side="T", pos=x(790), w=1300, title="STATUS LIGHTS", text="Ready, Working, Scan OK, Error",
             tips=[U(790, 60)], boxes=[UB(588, 60, 1054, 129)]),
        dict(side="T", pos=x(1215), w=820, title="AMPLITUDE SLIDER", text="Under the status lights. Sets the amplitude",
             tips=[U(1046, 178)], boxes=[UB(588, 138, 1054, 220)]),
    ]), "fig4-touchscreen-ultrasonics.png", width=2400)


def build(src):
    p = lambda n: os.path.join(src, n + ".jpg")
    os.makedirs(OUT_DIR, exist_ok=True)

    # Figure 1: furnace cabinet
    save(panel(p("img5"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=880, title="FURNACE KEYPAD", text="See Figure 2", tips=[(800, 900)]),
        dict(side="L", pos=1674, title="RED ROCKER SWITCH", text="If the green light is off, flip it down, then up",
             tips=[(262, 1674)]),
        dict(side="R", pos=1294, title="GREEN LIGHT", text="Bottom-right key, no label. Must be on before you start",
             tips=[(1425, 1300)], boxes=[(1326, 1262, 1420, 1352)]),
        dict(side="R", pos=2241, title="MAIN SWITCH", text="The big red switch. ON to start, OFF at shut-down",
             tips=[(1660, 2241)]),
    ]), "fig1-furnace-cabinet.jpg")

    # Figure 2: furnace keypad
    k = K
    save(panel(p("img3"), margins=(880, 880, 0, 0), fsize=60, callouts=[
        dict(side="L", pos=560, title="ACTUAL TEMPERATURE", tips=[(612, 615)], boxes=[(618, 562, 778, 676)]),
        dict(side="L", pos=900, title="FURNACE PRESSURE", text="Crucible, in bar", tips=[(522, 900)],
             boxes=[(528, 838, 768, 962)]),
        dict(side="L", pos=1180, title="TEMP − / TEMP +", text="Blank keys under the screen. Lower or raise the setpoint",
             tips=[(541, 1420), (745, 1417)], boxes=[k["temp-"], k["temp+"]]),
        dict(side="L", pos=1690, title="MELTING PRESSURE", text="Argon pressure on the furnace",
             tips=[(752, 1863)], boxes=[k["melt"]]),
        dict(side="L", pos=1950, title="GAS WASH", text="Furnace purge, 5 cycles", tips=[(465, 1950)], boxes=[k["gas"]]),
        dict(side="L", pos=2190, title="GENERATOR STOP", text="Stops heating. Green light = ready",
             tips=[(470, 2140)], boxes=[k["gstop"]]),
        dict(side="L", pos=2440, title="GENERATOR START", text="Starts heating", tips=[(756, 2215)], boxes=[k["gstart"]]),
        dict(side="R", pos=560, title="SETPOINT", text="Target temperature", tips=[(895, 638)],
             boxes=[(768, 612, 890, 664)]),
        dict(side="R", pos=1005, title="WARNINGS", text="Show on this line", tips=[(1445, 1005)],
             boxes=[(440, 972, 1440, 1038)]),
        dict(side="R", pos=1530, title="GRAINING PRESSURE", text="Pushes the melt out of the crucible",
             tips=[(951, 1860)], boxes=[k["grain"]]),
        dict(side="R", pos=1770, title="SEALING ROD", text="Lifts the rod to pour. Press again to close",
             tips=[(1149, 1855)], boxes=[k["seal"]]),
        dict(side="R", pos=2010, title="TURBO PRESS.", text="Extra push while held", tips=[(1435, 1960)],
             boxes=[k["turbo"]]),
        dict(side="R", pos=2330, title="VACUUM PUMP", text="Furnace pump (for Gas Wash)", tips=[(1149, 2210)],
             boxes=[k["vac"]]),
    ]), "fig2-furnace-keypad.jpg")

    build_screens()

    # Figure 5: argon cylinder and regulator
    save(panel(p("img1"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=755, title="DELIVERY PRESSURE", text="Should read 8 bar (116 psi)", tips=[(180, 755)]),
        dict(side="R", pos=420, title="CYLINDER PRESSURE", text="Write it down at the start and end of every run",
             tips=[(1445, 482)]),
        dict(side="R", pos=1000, title="CYLINDER VALVE", text="Open for the run. Close after every run",
             tips=[(1860, 830)]),
        dict(side="R", pos=1560, title="ADJUSTING HANDLE",
             text="Set when the argon tank is installed. Turn it only if the delivery pressure doesn't read ~8 bar",
             tips=[(1420, 1400)]),
    ]), "fig5-argon-regulator.jpg")

    # Figure 6: heat exchanger
    save(panel(p("img4"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=880, title="PRESSURE GAUGE", text="Check it at start-up", tips=[(270, 880)],
             boxes=[(272, 778, 482, 988)]),
        dict(side="L", pos=1760, title="WATER FILTER", text="See Maintenance", tips=[(765, 1720)]),
        dict(side="R", pos=1043, title="RED SWITCH",
             text="ON only after the cold purge, to get ready to heat (trial step 11). OFF at about 100 °C",
             tips=[(1600, 1043)]),
    ]), "fig6-heat-exchanger.jpg")

    # Figure 8: atomizing chamber, door open
    save(panel(p("img2"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=430, title="WINDOW SEAL", text="Back view port, inside. The gauge plate sits in it",
             tips=[(500, 800)]),
        dict(side="L", pos=900, title="ULTRASONIC TOWER DOOR", text="Carries the ultrasonic tower", tips=[(330, 1000)]),
        dict(side="L", pos=1400, title="LOWER SONOTRODE", tips=[(800, 1120)]),
        dict(side="L", pos=1900, title="GUARD PLATE", text="Hangs on the inside of the door", tips=[(505, 1500)]),
        dict(side="R", pos=640, title="UPPER SONOTRODE", tips=[(1300, 760)]),
        dict(side="R", pos=1100, title="ULTRASONIC PLATE", text="Perpendicular to the door; stream lands high and centered",
             tips=[(1290, 1250)]),
        dict(side="R", pos=1500, title="DOOR SEAL", text="The tower door closes on it. Wipe with IPA before closing",
             tips=[(1712, 1350)]),
        dict(side="R", pos=1850, title="CATCH BOWL", tips=[(1545, 1480)]),
        dict(side="R", pos=2200, title="CATCH BOWL STAND", text="Under the catch bowl", tips=[(1470, 1730)]),
    ]), "fig8-atomizing-chamber.jpg")

    # Figure 7: furnace, lid open
    save(panel(p("img6"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=1350, title="SEALING ROD", text="Stands on the nozzle in the crucible", tips=[(940, 1580)]),
        dict(side="L", pos=1950, title="INSULATION", tips=[(300, 1950)]),
        dict(side="R", pos=520, title="SEALING-ROD ARM", text="Swing it down over the crucible", tips=[(1250, 960)]),
        dict(side="R", pos=900, title="SAFETY PIN", tips=[(1590, 1000)]),
        dict(side="R", pos=1300, title="THERMOCOUPLE", text="Close to the crucible", tips=[(1360, 1190)]),
        dict(side="R", pos=1850, title="FURNACE SEAL", text="Wipe it and its mating surface with IPA", tips=[(1800, 1850)]),
    ]), "fig7-furnace-top.jpg")

    # Figure 9: the ultrasonic tower door from outside
    save(panel(p("img8"), margins=(760, 760, 0, 0), callouts=[
        dict(side="R", pos=560, title="BACK VIEW PORT", tips=[(1015, 657)]),
        dict(side="R", pos=1150, title="TOWER CLAMP", text="Holds the tower on the door. Hand-tight",
             tips=[(1110, 1240)]),
        dict(side="R", pos=1850, title="PROTECTIVE CUP", text="Covers the transducer. Never knock it",
             tips=[(1110, 1850)]),
        dict(side="L", pos=1300, title="HANDLES", text="Turn the tower, or slide it up or down, to square and aim the plate",
             tips=[(660, 1570), (1235, 1325)]),
    ]), "fig9-tower-door.jpg")


def download(dest):
    os.makedirs(dest, exist_ok=True)
    for name, url in PHOTOS.items():
        path = os.path.join(dest, name + ".jpg")
        if not os.path.exists(path):
            urllib.request.urlretrieve(url, path)
            print("fetched", name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?", help="folder holding img1.jpg ... img9.jpg")
    ap.add_argument("--download", action="store_true", help="fetch the originals into src first")
    ap.add_argument("--screens", action="store_true", help="only rebuild Figures 3 and 4 (no photos needed)")
    a = ap.parse_args()
    if a.screens:
        build_screens()
    else:
        if a.download:
            download(a.src)
        build(a.src)
