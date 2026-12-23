#!/usr/bin/env python3
"""Make the pictures in this folder: camhub's screen, run with stand-in cameras on a machine without any.

The stand-ins are the housings' CAD renders of what the front unit's two cameras see in each stack set-up
(renders/front_views.png on #147's branch), cropped to each camera's shape: the Wide's to 16:9, 800 x 450, and the
HQ's to 640 x 480. Needs git, and PyQt5 or PyQt6. From this folder:

    QT_QPA_PLATFORM=offscreen python3 make_images.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CAMHUB = os.path.dirname(HERE)
RENDERS = ("origin/claude/issue-147-20261222-2314:"
           "atomizer-viewport-cameras/housings/renders/front_views.png")
ROWS = {"measured": 236, "training": 748, "oct6": 1260}  # where each set-up's pictures start in front_views.png
TITLES = {"measured": "8 Oct set-up (how the lab runs it now)", "training": "Training set-up",
          "oct6": "6 Oct set-up (the melt landed on the upper sonotrode)"}

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt5 import QtCore, QtGui, QtWidgets
except ImportError:
    from PyQt6 import QtCore, QtGui, QtWidgets
Qt = QtCore.Qt
app = QtWidgets.QApplication(sys.argv[:1])
smooth = Qt.TransformationMode.SmoothTransformation
ignore = Qt.AspectRatioMode.IgnoreAspectRatio


def camhub(tmp, out, *args, settings=None, run_s=6.0):
    env = dict(os.environ, FRAMESHARE_DIR=os.path.join(tmp, "fs"))
    cmd = [sys.executable, os.path.join(CAMHUB, "camhub.py"), "--settings", settings or os.path.join(CAMHUB, "front.toml"),
           "--fake", "--no-streams", "--size", "800x480", "--screenshot", out, "--run-s", str(run_s), *args]
    subprocess.run(cmd, env=env, check=True, stderr=subprocess.DEVNULL)


def grid(cells, cols, w, h, heads, path, note=""):
    """cells: [(title or None, picture path)], laid out cols across at w x h, with column headings."""
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    top, title_h, gap = 52 if note else 30, 30, 10
    img = QtGui.QImage(cols * (w + gap) + gap, top + len(rows) * (h + title_h + gap), QtGui.QImage.Format.Format_RGB32)
    img.fill(QtGui.QColor(255, 255, 255))
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform)
    f = p.font()
    f.setPixelSize(16)
    f.setBold(True)
    p.setFont(f)
    p.setPen(QtGui.QColor(0, 0, 0))
    for j, head in enumerate(heads):
        p.drawText(gap + j * (w + gap), 22, head)
    f.setBold(False)
    f.setPixelSize(14)
    p.setFont(f)
    p.setPen(QtGui.QColor(80, 80, 80))
    if note:
        p.drawText(gap, 44, note)
    for i, row in enumerate(rows):
        y = top + i * (h + title_h + gap)
        for j, (title, pic) in enumerate(row):
            if title:
                f.setBold(True)
                p.setFont(f)
                p.setPen(QtGui.QColor(30, 50, 110))
                p.drawText(gap + j * (w + gap), y + 20, title)
            p.drawImage(QtCore.QRectF(gap + j * (w + gap), y + title_h, w, h), QtGui.QImage(pic))
    p.end()
    img.save(path)


with tempfile.TemporaryDirectory() as tmp:
    fig = os.path.join(tmp, "front_views.png")
    with open(fig, "wb") as f:
        f.write(subprocess.run(["git", "show", RENDERS], check=True, capture_output=True).stdout)
    views = QtGui.QImage(fig)
    for name, y in ROWS.items():  # the Wide's 634 x 340 tile, its middle 604 px (16:9); the HQ's 453 x 340
        views.copy(25, y, 604, 340).scaled(800, 450, ignore, smooth).save(os.path.join(tmp, f"{name}_wide.png"))
        views.copy(654, y, 453, 340).scaled(640, 480, ignore, smooth).save(os.path.join(tmp, f"{name}_hq.png"))
    pics = lambda n: ("--fake-image", f"wide={tmp}/{n}_wide.png", "--fake-image", f"hq={tmp}/{n}_hq.png")  # noqa

    camhub(tmp, os.path.join(HERE, "pip_layout_cad.png"), *pics("measured"))
    camhub(tmp, os.path.join(HERE, "pip_layout_bars.png"))
    camhub(tmp, os.path.join(HERE, "pip_enlarged.png"), *pics("measured"), "--tap", "2:0.15,0.8", run_s=4)

    right = os.path.join(tmp, "right.toml")
    with open(os.path.join(CAMHUB, "front.toml")) as f, open(right, "w") as g:
        g.write(f.read().replace('corner = "bottom-left"', 'corner = "bottom-right"'))
    cells = []
    for name in ROWS:
        for corner, settings in (("left", None), ("right", right)):
            out = os.path.join(tmp, f"{name}_{corner}.png")
            camhub(tmp, out, *pics(name), settings=settings)
            cells.append((TITLES[name] if corner == "left" else None, out))
    grid(cells, 2, 400, 240, ["Inset bottom-left", "Inset bottom-right"], os.path.join(HERE, "pip_corners.png"),
         "CAD renders (housings, #147) as the cameras; red dot: where the stream lands")

    # one camera failed: run camhub with that fake camera stopped and marked as failed
    shots = []
    for fail in ("hq", "wide"):
        out = os.path.join(tmp, f"fail_{fail}.png")
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import camhub\n"
                "class F(camhub.FakeCamera):\n"
                "    def __init__(self, cfg, n, box, image=None):\n"
                "        super().__init__(cfg, n, box, image)\n"
                f"        if cfg['name'] == {fail!r}:\n"
                "            self.running = False\n"
                "            self.error = f'camera {n} failed: Device or resource busy'\n"
                "camhub.FakeCamera = F\n"
                "sys.exit(camhub.main(sys.argv[2:]))\n")
        subprocess.run([sys.executable, "-c", code, CAMHUB, "--settings", os.path.join(CAMHUB, "front.toml"), "--fake",
                        "--no-streams", "--size", "800x480", "--screenshot", out, "--run-s", "4", *pics("training")],
                       env=dict(os.environ, FRAMESHARE_DIR=os.path.join(tmp, "fs")), check=True,
                       stderr=subprocess.DEVNULL)
        shots.append(out)
    grid([(None, shots[0]), (None, shots[1])], 2, 400, 240, ["The HQ failed", "The wide camera failed"],
         os.path.join(HERE, "pip_one_camera_failed.png"))

    # the rectangle's style on bright and dark backgrounds
    W, H = 640, 140
    img = QtGui.QImage(W, H, QtGui.QImage.Format.Format_RGB32)
    p = QtGui.QPainter(img)
    backs = [("white melt", (255, 255, 255)), ("yellow", (255, 236, 120)), ("orange glow", (255, 140, 20)),
             ("pale cyan", (120, 220, 230)), ("dark", (25, 25, 28))]
    w = W // len(backs)
    for i, (name, rgb) in enumerate(backs):
        p.fillRect(i * w, 0, w, H, QtGui.QColor(*rgb))
        r = QtCore.QRectF(i * w + 20.5, 30.5, w - 41, 69)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for c, width in ((QtGui.QColor(0, 0, 0, 210), 4), (QtGui.QColor("#00e5ff"), 2)):  # as camhub's outline()
            pen = QtGui.QPen(c)
            pen.setWidth(width)
            pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
            p.setPen(pen)
            p.drawRect(r)
        p.setPen(QtGui.QColor(255, 255, 255) if name == "dark" else QtGui.QColor(0, 0, 0))
        f = p.font()
        f.setPixelSize(13)
        p.setFont(f)
        p.drawText(QtCore.QRectF(i * w, 108, w, 24), int(Qt.AlignmentFlag.AlignCenter.value
                                                         if hasattr(Qt.AlignmentFlag.AlignCenter, "value")
                                                         else Qt.AlignmentFlag.AlignCenter), name)
    p.end()
    img.save(os.path.join(HERE, "outline_check.png"))
print("made", ", ".join(sorted(f for f in os.listdir(HERE) if f.endswith(".png"))))
