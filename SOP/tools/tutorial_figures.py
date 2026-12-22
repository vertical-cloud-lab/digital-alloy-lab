"""Figures 10 and 11 (stills from the ultrasonic-tower tutorial video) and its QR code.

The video is "Atomizer Ultrasonic System Take-apart and Rebuild Tutorial" on the lab's YouTube
channel. Download a copy once, then build:

    yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o /tmp/tower.mp4 https://youtu.be/yGVLBjf8XTs
    python SOP/tools/tutorial_figures.py /tmp/tower.mp4      # Figures 10 and 11, and the QR code
    python SOP/tools/tutorial_figures.py --qr-only           # only the QR code

Each panel is one frame of the video, picked as the sharpest within a second or two of the step.
Arrow tips are pixels in the 1920 x 1080 frame. Needs ffmpeg (or imageio-ffmpeg), Pillow and
qrcode.
"""

import argparse
import io
import os
import shutil
import subprocess

import qrcode
from PIL import Image, ImageDraw, ImageFont

from annotate_photos import BOLD, REG, RED, arrow, save, wrap

URL = "https://youtu.be/yGVLBjf8XTs"
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")

# (time in s, title, text, [(label, (x, y) label center, (x, y) arrow tip)])
TAKE_APART = [
    (103.75, "Upper sonotrode off",
     "Air tubes and cable unplugged first. Open the door slowly, turning it so the tower and plate "
     "knock nothing. With #17 wrenches, unscrew the upper sonotrode counterclockwise. Take the plate off.",
     []),
    (191.25, "Tower out of the door",
     "The tower is heavy: be ready for its weight. Hold it by the protective cup, open the tower "
     "clamp and lower it out the port. Don't bump it into anything.",
     [("TOWER CLAMP", (420, 560), (400, 780))]),
    (275.25, "Out of the protective cup",
     "At the table, take out the cup's 4 screws and pull the transducer out the top. Don't bump the "
     "transducer.", []),
    (534.25, "Transducer off the booster",
     "In the vise's soft jaws, #18 and #17 wrenches, counterclockwise. The transducer is the expensive "
     "part.", []),
    (666.75, "Booster housing off", "Take out its 4 hex screws and lift the housing off.", []),
    (713.50, "Booster housing and seal",
     "The seal must be clean and in place. To change the ratio, take the lower sonotrode off and turn "
     "the booster around.", [("SEAL", (330, 250), (700, 470))]),
]

REBUILD = [
    (1085.75, "Torque wrench",
     "Set the value on the scale. Flip the head so it tightens clockwise, and pull until it clicks. "
     "65 / 60 / 50 N·m.", [("SCALE (N·m)", (1350, 330), (930, 300))]),
    (1320.75, "Back into the protective cup",
     "Line up the screw holes. Tighten the screws until snug; no set torque.", []),
    (1448.00, "Tower into the door",
     "Seal on, tower up into the door, clamp hand-tight. Keep holding the tower until the clamp holds.",
     []),
    (1630.50, "Plate and upper sonotrode",
     "Plate seated flat, upper sonotrode on, 50 N·m. Aim the plate a little off: tightening swings it.",
     []),
    (1731.50, "Plate height",
     "Gauge plate pressed flat in the back view port's window seal and against the back glass. Its "
     "front end must come between the Sharpie lines on the upper sonotrode.",
     []),
    (1988.25, "Done",
     "IPA on the door seal and its face, door closed, air tubes and cable still plugged in.", []),
]


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def frame(video, t):
    raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-ss", "%.2f" % t, "-i", video, "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(raw)).convert("RGB")


def panel(im, number, title, text, marks, width=1100):
    """The frame with a numbered badge and optional labeled arrows, then a caption under it."""
    im = im.copy()
    d = ImageDraw.Draw(im)
    fs = 46
    fb = ImageFont.truetype(BOLD, fs)
    for label, (cx, cy), tip in marks:
        tw = d.textlength(label, font=fb)
        box = [cx - tw / 2 - 16, cy - fs * 0.7, cx + tw / 2 + 16, cy + fs * 0.7]
        start = (min(max(tip[0], box[0]), box[2]), box[3] if tip[1] > box[3] else box[1] if tip[1] < box[1] else cy)
        arrow(d, start, tip, RED, 9, 44)
        d.rounded_rectangle(box, radius=12, fill="white", outline=RED, width=7)
        d.text((cx, cy), label, font=fb, fill="black", anchor="mm")
    r = 58
    d.ellipse([22, 22, 22 + 2 * r, 22 + 2 * r], fill=RED, outline="white", width=7)
    d.text((22 + r, 22 + r), str(number), font=ImageFont.truetype(BOLD, 78), fill="white", anchor="mm")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)

    ft, fr = ImageFont.truetype(BOLD, 40), ImageFont.truetype(REG, 35)
    scratch = ImageDraw.Draw(im)
    lines = wrap(scratch, text, fr, width - 24)
    cap_h = 12 + 48 + len(lines) * 42 + 10
    out = Image.new("RGB", (width, im.height + cap_h), "white")
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    y = im.height + 12
    d.text((6, y), "%d. %s" % (number, title), font=ft, fill="black")
    y += 48
    for s in lines:
        d.text((6, y), s, font=fr, fill=(40, 40, 40))
        y += 42
    return out


def grid(panels, cols=2, gap=44):
    w = panels[0].width
    rows = (len(panels) + cols - 1) // cols
    heights = [max(p.height for p in panels[r * cols:(r + 1) * cols]) for r in range(rows)]
    out = Image.new("RGB", (cols * w + (cols - 1) * gap, sum(heights) + (rows - 1) * gap), "white")
    y = 0
    for r in range(rows):
        for c, p in enumerate(panels[r * cols:(r + 1) * cols]):
            out.paste(p, (c * (w + gap), y))
        y += heights[r] + gap
    return out


def build_qr():
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=16, border=2)
    qr.add_data(URL)
    qr.make(fit=True)
    path = os.path.join(OUT_DIR, "qr-tower-tutorial.png")
    qr.make_image(fill_color="black", back_color="white").get_image().convert("1").save(path, optimize=True)
    print("qr-tower-tutorial.png", os.path.getsize(path) // 1024, "KB")


def build(video):
    for name, steps in (("fig10-tower-take-apart.jpg", TAKE_APART), ("fig11-tower-rebuild.jpg", REBUILD)):
        panels = [panel(frame(video, t), i + 1, title, text, marks) for i, (t, title, text, marks) in enumerate(steps)]
        save(grid(panels), name, width=2244)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?", help="local copy of the tutorial video")
    ap.add_argument("--qr-only", action="store_true")
    a = ap.parse_args()
    build_qr()
    if not a.qr_only:
        build(a.video)
