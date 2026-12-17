"""A contact sheet of the cut: one frame from the middle of each scene, labeled with its time, for anyone who wants
to see the whole video at a glance (the PR, the issue) before watching it.

    /tmp/venv312/bin/python sheet.py [video]     # contact-sheet.jpg; video defaults to cuded-status-v2.mp4 here

The frames come from the finished MP4 itself, so the sheet shows what was uploaded, animation included. Times are
the scenes' starts in out/timeline.json, which must describe the same file (the size is checked).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
COLS, TW, TH, GAP, STRIP = 4, 480, 270, 8, 34
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INK = (34, 34, 34)


def stamp(t: float) -> str:
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def frame(video: Path, t: float, out: Path) -> Image.Image:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
                    "-vf", f"scale={TW}:{TH}:flags=lanczos", str(out)], check=True)
    return Image.open(out).convert("RGB")


def main() -> None:
    video = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "cuded-status-v2.mp4"
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    if video.stat().st_size != tl["file"]["bytes"]:
        sys.exit(f"{video} is not the cut out/timeline.json describes ({video.stat().st_size} != {tl['file']['bytes']} bytes)")
    scenes = tl["scenes"]
    rows = -(-len(scenes) // COLS)
    cell_h = TH + STRIP
    sheet = Image.new("RGB", (COLS * TW + (COLS + 1) * GAP, rows * cell_h + (rows + 1) * GAP), (200, 200, 200))
    font = ImageFont.truetype(FONT, 20)
    d = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as tmp:
        for i, sc in enumerate(scenes):
            img = frame(video, sc["start"] + sc["seconds"] / 2, Path(tmp) / f"{i:02d}.png")
            r, c = divmod(i, COLS)
            x, y = GAP + c * (TW + GAP), GAP + r * (cell_h + GAP)
            sheet.paste(img, (x, y))
            d.rectangle((x, y + TH, x + TW - 1, y + cell_h - 1), fill=(255, 255, 255))
            label = f"{stamp(sc['start'])}   {sc['title']}"
            while d.textlength(label, font=font) > TW - 20:
                label = label[:-2].rstrip() + "\u2026"
            d.text((x + 10, y + TH + STRIP / 2), label, font=font, fill=INK, anchor="lm")
    out = HERE / "contact-sheet.jpg"
    sheet.save(out, quality=88, optimize=True)
    print(f"wrote {out.name}: {len(scenes)} scenes, {sheet.size[0]} x {sheet.size[1]}, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
