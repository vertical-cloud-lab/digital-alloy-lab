#!/usr/bin/env python3
"""MK-10a's machining video: title cards, the lathe's 2D frames (lathe_check.py --frames) and the mill's 3D run
(../sim/gsim.py --video), in the order of work: L1A, L1B, R, (row B4), L2.

    /tmp/venv/bin/python make_video.py     -> sim/out/MK-10a_machining_simulated_Dec_31.mp4
"""
import pathlib
import subprocess
import sys

import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "sim" / "out"
FR = OUT / "lathe_frames"
R_MP4 = OUT / "MK-10a_beam_tube_the_seams_redraw_Dec_31.mp4"
FINAL = OUT / "MK-10a_machining_simulated_Dec_31.mp4"


def card(path, title, lines):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor("#1d2731")
    fig.text(0.06, 0.78, title, color="white", fontsize=26, fontweight="bold", va="top")
    fig.text(0.06, 0.62, "\n".join(lines), color="#d8dee4", fontsize=15, va="top", linespacing=1.6)
    fig.text(0.06, 0.06, "Simulation, not footage. desktop-lpbf/fast-track/shop/mk-10a (PR 680)", color="#9aa5b1",
             fontsize=11)
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    cards = OUT / "cards"
    cards.mkdir(exist_ok=True)
    card(cards / "0.png", "MK-10a, the beam tube: its machining, simulated", [
        "Redrawn Dec 31 for the tube on the list: 4 x 0.250 in. 6061 (L043), used as bought.",
        "L1A, L1B  the lathe (ST-25Y): face the foot, bore the counterbore; face the top end 2 mm long.",
        "R  the mill (VF-4): the two seams, with a slitting saw; tabs at both ends hold the halves.",
        "L2  after row B4 and a focus test: the last facing cut, the tabs still holding.",
        "The lathe is checked on its half-section (2D); the mill in 3D: machine, rotary, chuck, jaws, saw."])
    card(cards / "1.png", "R: the two seams on the VF-4", [
        "The rotary at A0 as a horizontal chuck, soft jaws on the foot end, a jaw straight up.",
        "A 2-1/2 x 1/32 in. slitting saw cuts the first seam from one side and the second from the other:",
        "no index, so both seams lie in one plane even if the zero is off.",
        "Each seam stops 4 mm short of the foot and 6 mm short of the top end: the tabs."])
    card(cards / "2.png", "L2: after row B4 and a focus test", [
        "The last facing cut brings the tube to its length, 108.7 - (B4 - 225.7) mm.",
        "The tabs still hold the halves. Then the tabs are sawn through by hand,",
        "and the two flat baffle strips are epoxied to the +x half.",
        "Nothing is cut until Michael Keyes has looked over the drawings."])
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    inputs = ["-loop", "1", "-t", "6", "-i", str(cards / "0.png"),
              "-framerate", "30", "-i", str(FR / "L1A" / "%04d.png"),
              "-framerate", "30", "-i", str(FR / "L1B" / "%04d.png"),
              "-loop", "1", "-t", "5", "-i", str(cards / "1.png"),
              "-i", str(R_MP4),
              "-loop", "1", "-t", "5", "-i", str(cards / "2.png"),
              "-framerate", "30", "-i", str(FR / "L2" / "%04d.png")]
    n = 7
    fil = "".join("[%d:v]fps=30,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:"
                  "color=white,format=yuv420p,setsar=1[v%d];" % (i, i) for i in range(n))
    fil += "".join("[v%d]" % i for i in range(n)) + "concat=n=%d:v=1:a=0[out]" % n
    cmd = [ff, "-loglevel", "error", "-y"] + inputs + ["-filter_complex", fil, "-map", "[out]", "-c:v", "libx264",
                                                        "-crf", "24", "-preset", "medium", "-movflags", "+faststart",
                                                        str(FINAL)]
    subprocess.run(cmd, check=True)
    print("wrote %s, %.1f MB" % (FINAL, FINAL.stat().st_size / 1e6))


if __name__ == "__main__":
    sys.exit(main())
