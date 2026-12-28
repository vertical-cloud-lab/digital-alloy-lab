"""Draw the labelled arrows on the atomizer SOP photos.

The nine photos were posted by Gage in issue #251. Usage:

    python SOP/tools/annotate_photos.py --download /tmp/sop-photos   # fetch the originals once
    python SOP/tools/annotate_photos.py /tmp/sop-photos               # write SOP/img/fig*.jpg

Each label sits in a white margin beside the photo, with an arrow to the part it names. All
coordinates below are pixels in the original photo.
"""

import argparse
import os
import urllib.request

from PIL import Image, ImageDraw, ImageFont

PHOTOS = {
    "img1": "https://github.com/user-attachments/assets/5508435d-f307-4b92-abfc-fd1b78a6bdae",  # argon regulator
    "img2": "https://github.com/user-attachments/assets/f7b068fc-49ed-4a2b-881a-a7d619cb298d",  # open chamber
    "img3": "https://github.com/user-attachments/assets/78d8713f-1bcf-4da2-a589-c253bc31f566",  # furnace keypad
    "img4": "https://github.com/user-attachments/assets/b3a00751-ec94-4675-ba74-8700cdf18b3c",  # heat exchanger
    "img5": "https://github.com/user-attachments/assets/2805ae5b-3c86-427c-a05f-c5d52718dd85",  # furnace cabinet
    "img6": "https://github.com/user-attachments/assets/db1a225b-8c77-4981-9f53-364a62dae7c9",  # furnace top
    "img7": "https://github.com/user-attachments/assets/37188189-f258-4ef2-956b-f5b04036502e",  # ultrasonics page
    "img8": "https://github.com/user-attachments/assets/362b5217-232e-40af-86de-9dbe2a264030",  # collection cup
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
    """Return the photo with white margins (left, right, top, bottom) and labelled arrows.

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


def save(im, name, width=1800):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path = os.path.join(OUT_DIR, name)
    im.save(path, quality=84, optimize=True, progressive=True)
    print(name, im.size, os.path.getsize(path) // 1024, "KB")


# Keys of the furnace keypad in photo img3, as (x0, y0, x1, y1)
K = {
    "temp-": (455, 1425, 628, 1595), "temp+": (658, 1422, 832, 1592),
    "gas": (470, 1870, 635, 2030), "melt": (668, 1868, 835, 2028), "grain": (867, 1865, 1035, 2025),
    "seal": (1065, 1860, 1232, 2020), "turbo": (1262, 1855, 1430, 2015),
    "gstop": (475, 2060, 632, 2210), "gstart": (682, 2060, 830, 2210), "vac": (1068, 2048, 1230, 2205),
}

# Buttons of the main touchscreen page in photo img9
S = {
    "gaswash": (797, 1062, 1023, 1135), "vpump": (497, 1165, 723, 1240), "vvalve": (797, 1165, 1023, 1240),
    "pgas": (497, 1267, 725, 1340), "vent": (797, 1267, 1021, 1340), "tcool": (797, 1367, 1021, 1440),
    "pc": (507, 1562, 727, 1633), "scan": (1095, 1062, 1315, 1135), "ustart": (1385, 1070, 1602, 1138),
    "sfreq": (1105, 965, 1307, 1030), "status": (1130, 755, 1590, 830), "slider": (1098, 838, 1588, 905),
    "reads": (1090, 1158, 1600, 1295), "chp": (1700, 880, 2125, 915), "temp": (1700, 930, 2125, 965),
    "o2": (1700, 978, 2125, 1013),
}


def build(src):
    p = lambda n: os.path.join(src, n + ".jpg")
    os.makedirs(OUT_DIR, exist_ok=True)

    # Figure 1: furnace cabinet
    save(panel(p("img5"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=880, title="FURNACE KEYPAD", text="See Figure 2", tips=[(800, 900)]),
        dict(side="L", pos=1674, title="RED ROCKER SWITCH", text="If the green light is off, flip it down, then up",
             tips=[(262, 1674)]),
        dict(side="R", pos=1294, title="GREEN LIGHT", text="On the Generator Stop key. Must be on before you start",
             tips=[(1040, 1294)], boxes=[(950, 1250, 1035, 1338)]),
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

    # Figure 3: main touchscreen page, an overview and two close-ups
    s = S
    A = (470, 930, 1040, 1660)
    Bc = (1080, 700, 2150, 1560)
    over = panel(p("img9"), crop=(280, 600, 2420, 1760), margins=(0, 0, 0, 0), fsize=70,
                 boxes=[(A, RED), (Bc, RED)], tags=[(A[0] - 10, A[1] - 10, "A"), (Bc[0] - 10, Bc[1] - 10, "B")])
    pa = panel(p("img9"), crop=A, scale=2.0, margins=(760, 760, 0, 0), fsize=52, callouts=[
        dict(side="L", pos=1130, title="VACUUM PUMP", text="Chamber pump", tips=[(492, 1202)], boxes=[s["vpump"]]),
        dict(side="L", pos=1320, title="PROTECTIVE GAS", text="Argon into the chamber", tips=[(492, 1304)],
             boxes=[s["pgas"]]),
        dict(side="L", pos=1560, title="PRESSURE CONTROL", text="Holds the chamber at 150 mbar", tips=[(502, 1598)],
             boxes=[s["pc"]]),
        dict(side="R", pos=990, title="GAS WASH", text="Not used. Use the keypad's Gas Wash", tips=[(1028, 1098)],
             boxes=[s["gaswash"]], grey=True),
        dict(side="R", pos=1180, title="VACUUM VALVE", text="Opens the chamber to the pump", tips=[(1028, 1202)],
             boxes=[s["vvalve"]]),
        dict(side="R", pos=1370, title="VENT VALVE", text="Lets air in to open the chamber", tips=[(1026, 1304)],
             boxes=[s["vent"]]),
        dict(side="R", pos=1560, title="TRANSDUCER COOLING", text="Air to the transducer", tips=[(1026, 1404)],
             boxes=[s["tcool"]]),
    ])
    pb = panel(p("img9"), crop=Bc, scale=1.6, margins=(760, 760, 0, 0), fsize=52, callouts=[
        dict(side="L", pos=760, title="STATUS LIGHTS", text="Ready, Working, Scan OK, Error", tips=[(1125, 792)],
             boxes=[s["status"]]),
        dict(side="L", pos=930, title="AMPLITUDE SLIDER", text="Set 90 % before Ultrasonic Start", tips=[(1093, 872)],
             boxes=[s["slider"]]),
        dict(side="L", pos=1110, title="SCANNED FREQUENCY", text="Result of the scan, Hz", tips=[(1100, 997)],
             boxes=[s["sfreq"]]),
        dict(side="L", pos=1300, title="ULTRASONIC SCAN", text="Tests the stack", tips=[(1090, 1110)],
             boxes=[s["scan"]]),
        dict(side="R", pos=760, title="CHAMBER PRESSURE", tips=[(2130, 897)], boxes=[s["chp"]]),
        dict(side="R", pos=900, title="INDUTHERM TEMP.", text="Furnace temperature", tips=[(2130, 947)],
             boxes=[s["temp"]]),
        dict(side="R", pos=1080, title="OXYGEN ACCURATE", text="O₂ in ppm. Read it at 150 mbar, not under vacuum",
             tips=[(2130, 996)], boxes=[s["o2"]]),
        dict(side="R", pos=1250, title="ULTRASONIC START", text="Starts the vibration. Press again to stop",
             tips=[(1607, 1104)], boxes=[s["ustart"]]),
        dict(side="R", pos=1440, title="LIVE READINGS", text="Amplitude, frequency and power while vibrating",
             tips=[(1605, 1262)], boxes=[s["reads"]]),
    ])
    save(stack([over, pa, pb], 2400, gap=60), "fig3-touchscreen-main.jpg")

    # Figure 4: Advanced Ultrasonics page
    save(panel(p("img7"), crop=(250, 380, 2460, 1840), margins=(760, 0, 0, 0), fsize=60, callouts=[
        dict(side="L", pos=760, title="ULTRASONIC START", text="Same as on the main page", tips=[(690, 708)],
             boxes=[(695, 665, 945, 750)]),
        dict(side="L", pos=1000, title="AMPLITUDE SET [%]", text="Check it reads 90", tips=[(690, 862)],
             boxes=[(695, 800, 940, 865)]),
        dict(side="L", pos=1260, title="SCAN PLOT", text="One clear peak, 39,500 to 40,500 Hz", tips=[(335, 1200)]),
        dict(side="L", pos=520, title="STATUS LIGHTS", tips=[(1030, 660)], boxes=[(1035, 665, 1635, 755)]),
    ]), "fig4-touchscreen-ultrasonics.jpg")

    # Figure 5: argon cylinder and regulator
    save(panel(p("img1"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=755, title="DELIVERY PRESSURE", text="Set to 8 bar (116 psi)", tips=[(180, 755)]),
        dict(side="R", pos=420, title="CYLINDER PRESSURE", text="Write it down at the start and end of the run",
             tips=[(1445, 482)]),
        dict(side="R", pos=1000, title="CYLINDER VALVE", text="Open for the run. Close after every run",
             tips=[(1860, 830)]),
        dict(side="R", pos=1560, title="ADJUSTING HANDLE", text="Clockwise raises the delivery pressure",
             tips=[(1420, 1400)]),
    ]), "fig5-argon-regulator.jpg")

    # Figure 6: heat exchanger
    save(panel(p("img4"), margins=(0, 760, 0, 0), callouts=[
        dict(side="R", pos=1043, title="RED SWITCH", text="ON before heating (Generator Start). OFF at about 100 °C",
             tips=[(1600, 1043)]),
    ]), "fig6-heat-exchanger.jpg")

    # Figure 8: atomizing chamber, door open
    save(panel(p("img2"), margins=(760, 760, 0, 0), callouts=[
        dict(side="L", pos=900, title="DOOR (HATCH)", text="Carries the ultrasonic stack", tips=[(330, 1000)]),
        dict(side="R", pos=640, title="UPPER SONOTRODE", tips=[(1300, 760)]),
        dict(side="R", pos=1100, title="ULTRASONIC PLATE", text="Perpendicular to the door; stream lands high and centred",
             tips=[(1290, 1250)]),
        dict(side="R", pos=1500, title="CHAMBER SEAL", text="Wipe with IPA before closing", tips=[(1712, 1350)]),
        dict(side="R", pos=1900, title="CATCH BOWL", tips=[(1500, 1640)]),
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

    # Figure 9: collection cup
    save(panel(p("img8"), margins=(0, 760, 0, 0), callouts=[
        dict(side="R", pos=560, title="VIEW PORT", tips=[(1015, 657)]),
        dict(side="R", pos=1150, title="CUP CLAMP", tips=[(1110, 1240)]),
        dict(side="R", pos=1850, title="COLLECTION CUP", text="Powder collects here. Close its valve before taking it off",
             tips=[(1110, 1850)]),
    ]), "fig9-collection-cup.jpg")


def download(dest):
    os.makedirs(dest, exist_ok=True)
    for name, url in PHOTOS.items():
        path = os.path.join(dest, name + ".jpg")
        if not os.path.exists(path):
            urllib.request.urlretrieve(url, path)
            print("fetched", name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src", help="folder holding img1.jpg ... img9.jpg")
    ap.add_argument("--download", action="store_true", help="fetch the originals into src first")
    a = ap.parse_args()
    if a.download:
        download(a.src)
    build(a.src)
