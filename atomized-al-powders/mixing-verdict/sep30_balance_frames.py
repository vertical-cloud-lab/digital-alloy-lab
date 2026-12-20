#!/usr/bin/env python3
"""The balance readings in the Sep 30 loading video (https://youtu.be/QXSj0j1OqL8), including the plug (issue 159).

The video is the phone camera on the doser bench, 1080 x 1920, 22:14 long. The readings below were read by eye from
every frame at 2 fps wherever something was on the pan (2:56-5:20, 16:56-17:58, 20:30-21:28), and at one frame per
4 s elsewhere, where the balance read 0.000x g. Each stable value is the one shown with the balance's stability mark.

    python sep30_balance_frames.py --video /tmp/yt/QXSj0j1OqL8.mp4      # figure + data/sep30_balance_readings.csv
    python sep30_balance_frames.py --fetch --proxy socks5://127.0.0.1:1082  # download first (yt-dlp and ffmpeg)

It also writes the readings from the Sep 29 video of nzyjn0's dose (https://youtu.be/prj_xgeuQtM, 720p, 68:45), read
the same way, to data/sep29_balance_readings.csv. That cup was only ever weighed with a paper funnel in it.

YouTube refuses the runner's IP. On Dec 20, yt-dlp through an SSH SOCKS tunnel to the atomizer HMI Pi got the
formats; through the CubXL Pi and the room-camera Pi YouTube asked it to sign in.
"""

from __future__ import annotations

import argparse
import csv
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VID = "QXSj0j1OqL8"
# (start s, end s, item, stable reading in g, note), read off the frames
READINGS = [
    (220, 230, "white threaded tube", 48.43, "48.41-48.44 g, not stable"),
    (240, 248, "blue cylinder", 48.14, "after a tare at 3:52-3:56"),
    (256, 270, "6063 cup A", 35.8859, "standing on the pan, before the dose; 35.8843-35.8859 g"),
    (276, 288, "6063 cup B", 36.7131, "a second cup; 36.7175 g with the draft shield off"),
    (296, 306, "plug", 2.8543, "short cylinder with a center vent hole; 2.8550 g with the draft shield off"),
    (1050, 1242, "6063 cup A, open end up", 35.8845, "35.8833-35.8850 g over 3 min, just before the dose"),
    (1264, 1286, "cup A in a glass beaker", 86.765, "86.7603-86.7674 g; then tared, and the 8.0010 g dose went in"),
]
# Sep 29, nzyjn0 (AlSi10Mg): (start s, end s, item, reading in g, note)
SEP29 = [
    (930, 1110, "6063 cup with a paper funnel in it", 35.645, "settling, 35.633-35.684 g"),
    (1570, 2220, "the same, after a re-zero", 35.6445, "35.640-35.650 g over 11 min; then tared at 37:10"),
    (2240, 3190, "the AlSi10Mg dose, over that tare", 7.993, "7.99 g from 41:00; the trial record says 7.9928 g"),
    (3210, 3250, "funnel lifted out, cup left on the pan", 7.0152, "7.0079-7.0152 g"),
    (3260, 3314, "cup taken off", -35.64, "-35.637 to -35.653 g, i.e. minus the tare"),
    (3330, 3346, "the funnel, with whatever powder stayed on it, after a re-zero", 0.9759, "0.9750-0.9760 g"),
    (3390, 3448, "nothing visible on the pan, after it was lifted off and wiped", 8.13, "a zero shift, not an object"),
]
# figure panels: (time s, label)
PANELS = [(262, "4:22  cup A, 35.8856 g"), (284, "4:44  cup B, 36.7131 g"),
          (303, "5:03  plug, 2.8543 g"), (1060, "17:40  cup A, open end up, 35.8848 g")]
PAN = (360, 1050, 920, 1470)    # balance pan and display, full-resolution frame
DISP = (690, 1260, 840, 1470)   # the display alone (shown rotated upright)


def frame(video: Path, t: float, out: Path) -> None:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", str(out)],
                   check=True)


def figure(video: Path, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    tiles = []
    with tempfile.TemporaryDirectory() as tmp:
        for t, label in PANELS:
            p = Path(tmp) / f"{t}.png"
            frame(video, t, p)
            im = Image.open(p).convert("RGB")
            pan = im.crop(PAN).resize((420, 315), Image.LANCZOS)
            disp = im.crop(DISP).rotate(-90, expand=True)
            disp = disp.resize((420, int(disp.height * 420 / disp.width)), Image.LANCZOS)
            tile = Image.new("RGB", (420, 36 + pan.height + disp.height), "white")
            ImageDraw.Draw(tile).text((6, 6), label, fill="#191919", font=font)
            tile.paste(pan, (0, 36))
            tile.paste(disp, (0, 36 + pan.height))
            tiles.append(tile)
    gap = 8
    sheet = Image.new("RGB", (len(tiles) * 420 + (len(tiles) - 1) * gap, max(t.height for t in tiles)), "white")
    for i, tile in enumerate(tiles):
        sheet.paste(tile, (i * (420 + gap), 0))
    sheet.save(out, quality=88)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--video", type=Path, default=Path(f"/tmp/yt/{VID}.mp4"))
    ap.add_argument("--fetch", action="store_true", help="download the 1080p video with yt-dlp first")
    ap.add_argument("--proxy", help="proxy for yt-dlp, e.g. socks5://127.0.0.1:1082 (an SSH -D tunnel to a lab Pi)")
    a = ap.parse_args(argv)
    if a.fetch:
        a.video.parent.mkdir(parents=True, exist_ok=True)
        cmd = ["yt-dlp", "-q", "--js-runtimes", "node", "-f", "137/bv*[ext=mp4]", "-o", str(a.video),
               f"https://www.youtube.com/watch?v={VID}"]
        if a.proxy:
            cmd[1:1] = ["--proxy", a.proxy]
        subprocess.run(cmd, check=True)
    with open(HERE / "data" / "sep30_balance_readings.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["video", "start_s", "end_s", "link", "item", "reading_g", "note"])
        for t0, t1, item, g, note in READINGS:
            w.writerow([VID, t0, t1, f"https://youtu.be/{VID}?t={t0}", item, g, note])
    with open(HERE / "data" / "sep29_balance_readings.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["video", "start_s", "end_s", "link", "item", "reading_g", "note"])
        for t0, t1, item, g, note in SEP29:
            w.writerow(["prj_xgeuQtM", t0, t1, f"https://youtu.be/prj_xgeuQtM?t={t0}", item, g, note])
    figure(a.video, HERE.parent / "figures" / "sep30_cup_and_plug.jpg")
    cup, plug, powder = 35.885, 2.8543, 8.0010
    print(f"charge: cup {cup} + plug {plug} + powder {powder} = {cup + plug + powder:.3f} g; "
          f"powder fraction {powder / (cup + plug + powder):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
