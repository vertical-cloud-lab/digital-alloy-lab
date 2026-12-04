#!/usr/bin/env python3
"""Narrated ~1-minute summary video for issue #323 (flywheel metallurgy, vibration and stability).

    python make_video.py tts      # narration.json -> /tmp/fw-video/*.wav + timings.json (Kokoro TTS)
    python make_video.py render   # frames -> /tmp/fw-video/silent.mp4 (matplotlib + ffmpeg)
    python make_video.py mux      # -> flywheel_metallurgy.mp4 next to this file
    python make_video.py all

Needs numpy, matplotlib, soundfile, imageio-ffmpeg and kokoro-onnx, with the Kokoro v1.0 model files in
$KOKORO_DIR (kokoro-v1.0.onnx, voices-v1.0.bin; from github.com/thewh1teagle/kokoro-onnx releases).
Numbers on screen come from flywheel_numbers.py; sources are listed in ../README.md.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("FW_WORK", "/tmp/fw-video"))
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", "/tmp/tts-models"))
W, H, FPS = 1280, 720, 30
GAP = 0.35          # silence between sentences, s
LEAD, TAIL = 0.6, 1.6  # silence before the first and after the last sentence, s

sys.path.insert(0, str(HERE))
import flywheel_numbers as N  # noqa: E402

# ---------------------------------------------------------------- palette (dataviz reference palette, light)
SURF, TXT, TXT2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA, VIOLET = "#257de0", "#f47230", "#00b894", "#6a4ce2"
CRIT, GOOD = "#dc3c3d", "#0aac23"
MAT = {"steel": BLUE, "composite": ORANGE, "unlisted": "#9a9a9a"}


# ---------------------------------------------------------------- narration -> audio
def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro

    WORK.mkdir(parents=True, exist_ok=True)
    nar = json.loads((HERE / "narration.json").read_text())
    k = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
    sr = 24000
    t = LEAD
    pieces = [np.zeros(int(LEAD * sr), dtype=np.float32)]
    timings = []
    for si, scene in enumerate(nar["scenes"]):
        for ji, text in enumerate(scene["sentences"]):
            # spell out what the TTS would misread; the caption keeps the written form
            spoken = text.replace("A&M", "A and M").replace("4340", "forty-three forty")
            audio, sr = k.create(spoken, voice=nar["voice"], speed=nar["speed"], lang="en-us")
            audio = audio.astype(np.float32)
            dur = len(audio) / sr
            timings.append({"scene": scene["id"], "scene_index": si, "sentence_index": ji, "text": text,
                            "start": round(t, 3), "end": round(t + dur, 3)})
            pieces += [audio, np.zeros(int(GAP * sr), dtype=np.float32)]
            t += dur + GAP
    pieces.append(np.zeros(int((TAIL - GAP) * sr), dtype=np.float32))
    wav = np.concatenate(pieces)
    peak = float(np.max(np.abs(wav))) or 1.0
    sf.write(WORK / "narration.wav", 0.89 * wav / peak, sr)
    total = len(wav) / sr
    (WORK / "timings.json").write_text(json.dumps({"total": total, "sentences": timings}, indent=2))
    (HERE / "timings.json").write_text(json.dumps({"total": round(total, 3), "sentences": timings}, indent=2) + "\n")
    print(f"narration: {total:.1f} s, {len(timings)} sentences")


# ---------------------------------------------------------------- drawing helpers
def setup_mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for f in Path("/usr/share/fonts/truetype/lato").glob("Lato-*.ttf"):
        font_manager.fontManager.addfont(str(f))
    plt.rcParams.update({
        "font.family": ["Lato", "DejaVu Sans"], "font.size": 13, "text.color": TXT,
        "axes.edgecolor": "#bdbdbd", "axes.labelcolor": TXT, "axes.linewidth": 1.0,
        "xtick.color": TXT2, "ytick.color": TXT2, "axes.titleweight": "bold",
        "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    })
    return plt


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def header(fig, title, sub, t_scene):
    a = ease(t_scene / 0.6)
    fig.text(0.04, 0.935, title, fontsize=27, fontweight="bold", color=TXT, alpha=a, va="center")
    fig.text(0.04, 0.885, sub, fontsize=14.5, color=TXT2, alpha=a, va="center")


def caption(fig, text):
    import textwrap
    fig.patches.append(__import__("matplotlib").patches.Rectangle((0, 0), 1, 0.083, transform=fig.transFigure,
                                                                   facecolor="#f2f2f2", edgecolor="none", zorder=0))
    lines = textwrap.wrap(text, 105)
    fig.text(0.5, 0.0415, "\n".join(lines), ha="center", va="center", fontsize=15.5 if len(lines) == 1 else 14,
             color=TXT, linespacing=1.25)


def footer(fig, text):
    fig.text(0.04, 0.097, text, fontsize=9.5, color=TXT2, va="center")


def style_ax(ax, grid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(True, color=GRID, lw=0.8, zorder=0)
        ax.set_axisbelow(True)
    ax.tick_params(length=3)


def wheel_glyph(fig, rect, angle, color=TXT2):
    """Small spinning flywheel next to the title."""
    ax = fig.add_axes(rect)
    ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1); ax.set_aspect("equal"); ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 120)
    ax.fill(np.cos(th), np.sin(th), color="#eef3fb", zorder=1)
    ax.plot(np.cos(th), np.sin(th), color=color, lw=2.2, zorder=2)
    ax.plot(0.3 * np.cos(th), 0.3 * np.sin(th), color=color, lw=1.6, zorder=2)
    for k in range(5):
        a = angle + 2 * np.pi * k / 5
        ax.plot([0.3 * np.cos(a), np.cos(a)], [0.3 * np.sin(a), np.sin(a)], color=color, lw=1.6, zorder=2)


# ---------------------------------------------------------------- scene 1: who builds what
MAKERS = [  # (label, energy kWh, power kW, rotor, label dx, dy in points)
    ("Active Power", 2.83, 675, "steel", 8, 3),
    ("VYCON VDC-XXT", 1.75, 450, "steel", 8, 2),
    ("Amber Kinetics M32", 32, 8, "steel", 8, 2),
    ("Texas A&M (4340, shaftless)", 100, 100, "steel", -8, 6),
    ("Huachi", 125, 630, "steel", -8, 8),
    ("IET-CAS", 50, 500, "steel", -8, 0),
    ("Honghui", 37.8, 1000, "steel", 8, 6),
    ("Candela", 33.3, 1000, "steel", 8, -7),
    ("Piller", 16, 3000, "unlisted", 8, 0),
    ("OXTO", 7.5, 60, "steel", 8, 3),
    ("Beacon Power", 25, 100, "composite", 8, -8),
    ("Stornetic", 3.6, 60, "composite", 8, -3),
    ("Rotonix", 12, 1100, "composite", -8, -4),
    ("Levisys", 10, 40, "composite", -8, 0),
    ("KTSi", 1.5, 333, "composite", -8, -4),
    ("GKN Hybrid Power", 0.44, 120, "composite", 8, -2),
    ("UT-CEM (rail)", 130, 2000, "composite", 8, 0),
]


def scene_makers(fig, ts, T, si):
    header(fig, "Who builds energy-storage flywheels, and from what",
           "Published energy and power per unit, by rotor material", ts)
    wheel_glyph(fig, [0.905, 0.855, 0.07, 0.125], -ts * 9)
    ax = fig.add_axes([0.075, 0.2, 0.5, 0.63])
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(1.5, 6000); ax.set_ylim(0.25, 400)
    style_ax(ax)
    ax.set_xlabel("Power per unit (kW)"); ax.set_ylabel("Energy per unit (kWh)")
    P = np.logspace(0, 4, 50)
    for t_s, lab in ((15, "15 s"), (60, "1 min"), (900, "15 min"), (3600, "1 h"), (4 * 3600, "4 h")):
        E = P * t_s / 3600
        ax.plot(P, E, color="#cfcfcf", lw=1, ls=(0, (4, 3)), zorder=1)
        # label where the line leaves the plot (top or right edge)
        px = min(5000, 380 * 3600 / t_s)
        ax.text(px, px * t_s / 3600, lab, fontsize=10, color=TXT2, ha="right", va="bottom", rotation=33)
    n = len(MAKERS)
    shown = int(np.clip((ts - 0.5) / max(T * 0.55, 1e-6) * n, 0, n))
    for i, (lab, e, p, mat, dx, dy) in enumerate(MAKERS[:shown]):
        hollow = mat == "unlisted"
        ax.scatter([p], [e], s=95, facecolor="white" if hollow else MAT[mat], edgecolor=MAT[mat],
                   linewidth=2 if hollow else 1.8, zorder=3)
        ax.annotate(lab, (p, e), xytext=(dx, dy), textcoords="offset points", fontsize=10.5, color=TXT,
                    ha="left" if dx > 0 else "right", va="center", zorder=4)
    # legend
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], marker="o", ls="", ms=9, mfc=BLUE, mec=BLUE, label="Steel rotor"),
          Line2D([], [], marker="o", ls="", ms=9, mfc=ORANGE, mec=ORANGE, label="Composite rotor"),
          Line2D([], [], marker="o", ls="", ms=9, mfc="white", mec="#9a9a9a", mew=2, label="Rotor not published")]
    ax.legend(handles=hs, loc="lower right", frameon=False, fontsize=11)
    # right-hand notes
    a = ease((ts - 1.0) / 1.0)
    notes = [
        (BLUE, "Steel", "Active Power: forged 4340, 10,000 rpm, 339 m/s tip\n"
                        "Amber Kinetics M32: 5,000 lb rotor, 9,000 rpm, 32 kWh, 4 h\n"
                        "Texas A&M: 5,443 kg 4340 disk, 558 m/s tip\n"
                        "China grid units (Huachi, IET-CAS, Honghui,\n"
                        "Candela): steel, 5,200 to 10,500 rpm"),
        (ORANGE, "Composite", "Beacon Power: 2,000 lb carbon/glass rim, up to\n"
                              "600 m/s, 25 kWh, 100 kW; two 20 MW plants\n"
                              "Stornetic: CFRP, 45,000 rpm"),
        (TXT2, "Largest plant", "Dinglun, Changzhi (2024): 30 MW from 120\n"
                                "maglev units; rotor and MWh not disclosed"),
    ]
    y = 0.80
    for col, head, body in notes:
        fig.text(0.625, y, head, fontsize=14, fontweight="bold", color=col, alpha=a, va="top")
        fig.text(0.625, y - 0.042, body, fontsize=11.5, color=TXT, alpha=a, va="top", linespacing=1.35)
        y -= 0.07 + 0.042 * body.count("\n") + 0.04
    footer(fig, "Sources: Li & Palazzolo 2022 (J. Energy Storage); Dai et al. 2024 (Energies 17:5531); Kale & Secanell 2018; Li et al. 2018 (IEEE TIE); "
                "DOE/CEC Amber Kinetics reports; vendor pages; Sandia; energy-storage.news")


# ---------------------------------------------------------------- scene 2: the speed window
def jeffcott_amp(r, zeta=0.12):
    return r**2 / np.sqrt((1 - r**2) ** 2 + (2 * zeta * r) ** 2)


def scene_window(fig, ts, T, si):
    header(fig, "Vibration sets the bottom of the speed range, fatigue the top",
           "Usable energy = 1 − (n_min / n_max)², so both ends of the range matter", ts)
    # left: whirl amplitude vs speed (model), traced as the rotor spins up
    ax = fig.add_axes([0.07, 0.2, 0.4, 0.6])
    style_ax(ax)
    nmax, nres = 9000.0, 2500.0
    n = np.linspace(0, 10500, 600)
    amp = jeffcott_amp(n / nres)
    prog = ease(ts / max(T * 0.45, 1e-6))
    ncur = 10500 * prog
    ax.axvspan(3500, nmax, color=BLUE, alpha=0.09, lw=0)
    ax.axvspan(nmax, 10500, color=CRIT, alpha=0.07, lw=0)
    m = n <= ncur
    ax.plot(n[m], amp[m], color=TXT, lw=2.2)
    if prog > 0:
        ax.scatter([ncur], [jeffcott_amp(ncur / nres)], s=60, color=TXT, zorder=4)
    ax.set_xlim(0, 10500); ax.set_ylim(0, 4.6)
    ax.set_xlabel("Rotor speed (rpm)"); ax.set_ylabel("Whirl amplitude / mass offset (model)")
    ax.text(nres, 4.35, "rigid-body resonance\n~2,500 rpm (Amber Kinetics)", ha="center", va="top", fontsize=10.5)
    ax.text((3500 + nmax) / 2, 2.2, "operating range", ha="center", fontsize=12, color=BLUE, fontweight="bold")
    ax.text(9750, 2.2, "fatigue\nlimit", ha="center", fontsize=11, color=CRIT, fontweight="bold")
    ax.text(3700, 3.55, "Curve: Jeffcott rotor model, damping ratio 0.12.\nAmber Kinetics reports its main resonance\nnear 2,500 rpm, below the active range, and\n0.01 g housing vibration within it.",
            fontsize=10, color=TXT2, va="top", linespacing=1.3)
    # right: cycle life vs depth of discharge (TAMU fit), appears with the second sentence
    ax2 = fig.add_axes([0.575, 0.2, 0.385, 0.6])
    style_ax(ax2)
    dod = np.linspace(0.40, 0.95, 200)
    smax = N.smax_ksi
    base = np.array([N.nf(smax, d) for d in dod])
    better = np.array([N.nf(smax, d, 90.0) for d in dod])
    ax2.set_yscale("log"); ax2.set_xlim(40, 95); ax2.set_ylim(3e4, 1e8)
    ax2.set_xlabel("Depth of discharge (%)"); ax2.set_ylabel("Cycles to failure")
    s2 = ease((ts - 0.35 * T) / max(0.35 * T, 1e-6)) if si >= 1 else 0.0
    k = int(len(dod) * max(s2, 0.02))
    ax2.plot(100 * dod[:k], base[:k], color=BLUE, lw=2.4, label="4340 fit used by Texas A&M (limit 80 ksi)")
    if s2 > 0.15:
        k2 = int(len(dod) * ease((s2 - 0.15) / 0.85))
        ax2.plot(100 * dod[:k2], better[:k2], color=VIOLET, lw=2.4, ls=(0, (6, 2)), label="same rotor, fatigue limit +12% (90 ksi)")
    if s2 > 0.75:
        b85, g85 = N.nf(smax, 0.85), N.nf(smax, 0.85, 90.0)
        ax2.scatter([85, 85], [b85, g85], color=[BLUE, VIOLET], s=50, zorder=4)
        ax2.annotate(f"{b85/1e3:.0f}k", (85, b85), xytext=(-10, -16), textcoords="offset points", fontsize=11, ha="right")
        ax2.annotate(f"{g85/1e3:.0f}k cycles", (85, g85), xytext=(8, 8), textcoords="offset points", fontsize=11)
    ax2.legend(loc="upper right", frameon=False, fontsize=10.5)
    ax2.set_title("Cycle life of the Texas A&M 4340 disk (1.0 GPa peak stress)", fontsize=12.5, loc="left", color=TXT)
    footer(fig, "Sources: Amber Kinetics DOE final report (2017); fatigue fit log Nf = 11.62 - 3.75 log(S - 80), "
                "S = smax(1-R)^0.44, R = 1 - DOD, from Li et al. 2018 (IEEE TIE 65:6667). +12% limit is hypothetical.")


# ---------------------------------------------------------------- scene 3: balance under stretch
def scene_balance(fig, ts, T, si):
    header(fig, "A rotor that stretches unevenly loses its balance",
           "Speed-dependent mass offset from a one-sided 1% stiffness difference", ts)
    prog = ease(ts / max(T * 0.55, 1e-6))
    # left: exaggerated disk
    ax = fig.add_axes([0.04, 0.17, 0.36, 0.66])
    ax.set_xlim(-1.75, 1.75); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 361)
    ax.plot(np.cos(th), np.sin(th), color="#bdbdbd", lw=1.5, ls=(0, (4, 3)))
    A, dvis = 0.20 * prog, 0.55            # exaggeration: growth and stiffness asymmetry
    r = 1 + A * (1 - dvis * np.cos(th))
    x, y = r * np.cos(th), r * np.sin(th)
    rot = ts * 2.2
    xr, yr = x * np.cos(rot) - y * np.sin(rot), x * np.sin(rot) + y * np.cos(rot)
    ax.fill(x, y, color="#e8f0fb", zorder=1)
    ax.plot(x, y, color=BLUE, lw=2.4, zorder=2)
    for kk in range(6):  # spokes to show rotation
        a = rot + kk * np.pi / 3
        ax.plot([0, 0.85 * np.cos(a)], [0, 0.85 * np.sin(a)], color="#c9d8ee", lw=1.2, zorder=1.5)
    # centroid of the deformed outline (area centroid)
    area = 0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1])
    cx = np.sum((x[:-1] + x[1:]) * (x[:-1] * y[1:] - x[1:] * y[:-1])) / (6 * area)
    ax.plot([0], [0], marker="+", ms=16, mew=2.2, color=TXT, zorder=5)
    ax.scatter([cx], [0], s=70, color=CRIT, zorder=6)
    ax.text(1.38, 0, "stiffer\nside", ha="left", va="center", fontsize=11, color=TXT2)
    ax.text(-1.38, 0, "softer\nside", ha="right", va="center", fontsize=11, color=TXT2)
    ax.text(0, -1.42, "+ spin axis    ● center of mass   (deformation exaggerated)", ha="center", fontsize=10.5, color=TXT2)
    # right: offset vs speed against ISO balance tolerances
    ax2 = fig.add_axes([0.5, 0.2, 0.46, 0.6])
    style_ax(ax2)
    rpm = np.linspace(200, 5000, 300)
    w = rpm * N.RPM
    e1 = np.array([N.ecc_um(0.01, q, N.R) for q in rpm])
    e03 = np.array([N.ecc_um(0.003, q, N.R) for q in rpm])
    g25, g1 = 1e6 * 2.5e-3 / w, 1e6 * 1.0e-3 / w
    ax2.set_yscale("log"); ax2.set_xlim(0, 5200); ax2.set_ylim(0.05, 200)
    ax2.set_xlabel("Rotor speed (rpm)"); ax2.set_ylabel("Mass-center offset (µm)")
    ax2.plot(rpm, g25, color=TXT, lw=1.8, ls=(0, (5, 3)))
    ax2.plot(rpm, g1, color=TXT2, lw=1.4, ls=(0, (2, 2)))
    ax2.text(560, 1e6 * 2.5e-3 / (560 * N.RPM) * 1.25, "ISO G2.5 tolerance (turbines)", fontsize=10.5, color=TXT)
    ax2.text(560, 1e6 * 1.0e-3 / (560 * N.RPM) * 0.55, "ISO G1", fontsize=10.5, color=TXT2, va="top")
    m = rpm <= 200 + 4800 * prog
    ax2.plot(rpm[m], e1[m], color=CRIT, lw=2.6, label="1% stiffer on one side")
    ax2.plot(rpm[m], e03[m], color=ORANGE, lw=2.2, label="0.3% stiffer on one side")
    if prog > 0.98:
        ax2.scatter([5000], [N.ecc_um(0.01, 5000, N.R)], s=55, color=CRIT, zorder=5)
        ax2.annotate(f"{N.ecc_um(0.01, 5000, N.R):.1f} µm at 5,000 rpm\nvs 4.8 µm allowed (G2.5)", (5000, N.ecc_um(0.01, 5000, N.R)),
                     xytext=(-12, 16), textcoords="offset points", ha="right", fontsize=11)
    ax2.legend(loc="lower right", frameon=False, fontsize=10.5)
    ax2.set_title("Texas A&M 4340 disk: 2,133 mm, 5,000 rpm, 558 m/s tip", fontsize=12.5, loc="left")
    footer(fig, "Our estimate: plane-stress disk, E(θ) = E0(1 + δ cos θ), first order in δ: offset = 0.074 δ ρ ω² R³ / E. "
                "Uniform, stress-relieved forgings keep δ small (cf. ASTM A472 heat-stability test for turbine rotors).")


# ---------------------------------------------------------------- scene 4: composite rim on a metal hub
HUBS = [("Al 7075-T6", 0.70), ("AISI 4340 (Q&T)", 0.68), ("Ti-6Al-4V", 0.77), ("Maraging 300", 1.05),
        ("Beta Ti (Ti-15-3, aged)", 1.10), ("Gum metal (Ti-Nb-Ta-Zr-O)", 2.5)]


def scene_hub(fig, ts, T, si):
    header(fig, "On composite rotors, the metal hub has to keep up with the rim",
           "Beacon Power (2010): rim speed \"limited by hub strain and shaft dynamics\"", ts)
    prog = ease(ts / max(T * 0.6, 1e-6))
    ax = fig.add_axes([0.03, 0.15, 0.38, 0.7])
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 241)
    eps_rim = 0.95 * prog ** 2 * 1.0       # rim bore strain (%), grows with speed squared
    cap = 0.70                               # hub elastic strain limit (%), Al 7075 / 4340 class
    X = 0.32                                 # exaggeration per % strain
    r_in0, r_out0 = 0.58, 1.0
    r_in = r_in0 * (1 + X * eps_rim)
    r_out = r_out0 * (1 + X * eps_rim * 1.08)
    r_hub = r_in0 * (1 + X * min(eps_rim, cap))
    gap = r_in - r_hub
    dx = 0.85 * max(gap, 0.0)               # once free, the rim slides off-center within the gap
    ax.fill(np.r_[dx + r_out * np.cos(th), dx + r_in * np.cos(th[::-1])], np.r_[r_out * np.sin(th), r_in * np.sin(th[::-1])],
            color=ORANGE, alpha=0.85, lw=0, zorder=2)
    if gap > 0.004:
        ax.fill(dx + r_in * np.cos(th), r_in * np.sin(th), color=CRIT, alpha=0.9, lw=0, zorder=2.5)
    ax.fill(r_hub * np.cos(th), r_hub * np.sin(th), color="#9fbfe6", zorder=3)
    ax.plot(r_hub * np.cos(th), r_hub * np.sin(th), color=BLUE, lw=2, zorder=3.5)
    ax.fill(0.12 * np.cos(th), 0.12 * np.sin(th), color="#5b6b80", zorder=3.5)
    ax.plot([0], [0], marker="+", ms=14, mew=2, color="white", zorder=4)
    if gap > 0.004:
        ax.text(0, -1.46, "hub at its elastic limit: contact lost, rim slides off-center", ha="center",
                fontsize=11.5, color=CRIT, fontweight="bold")
    else:
        ax.text(0, -1.46, "hub stretching with the rim", ha="center", fontsize=11.5, color=TXT2)
    ax.text(0, 1.4, f"rim bore strain {eps_rim:.2f}%   (cartoon, strain exaggerated)", ha="center", fontsize=11, color=TXT)
    ax.text(0.79 * (1 + X * eps_rim), 0.79 * (1 + X * eps_rim), "carbon-fiber rim", fontsize=10.5, color=TXT,
            ha="left", va="bottom")
    ax.text(0, 0.30, "metal hub", fontsize=10.5, color=TXT, ha="center")
    # right: elastic strain capacity bars
    ax2 = fig.add_axes([0.6, 0.2, 0.36, 0.6])
    style_ax(ax2, grid=False)
    ax2.xaxis.grid(True, color=GRID, lw=0.8); ax2.set_axisbelow(True)
    names = [h[0] for h in HUBS][::-1]
    vals = np.array([h[1] for h in HUBS][::-1])
    gb = ease((ts - 0.15 * T) / max(0.4 * T, 1e-6))
    ax2.axvspan(0.41, 0.73, color=ORANGE, alpha=0.14, lw=0)
    ax2.text(0.57, len(HUBS) - 0.35, "CFRP rim hoop\nstrain, 600-800 m/s", ha="center", va="bottom", fontsize=10, color=TXT2)
    ax2.barh(range(len(HUBS)), vals * gb, height=0.55, color=BLUE, edgecolor="white", linewidth=2)
    for i, v in enumerate(vals):
        if gb > 0.95:
            ax2.text(v + 0.04, i, f"{v:.2f}%" if v < 2 else "~2.5%", va="center", fontsize=11, color=TXT)
    ax2.set_yticks(range(len(HUBS))); ax2.set_yticklabels(names, fontsize=11.5)
    ax2.set_xlim(0, 2.9); ax2.set_ylim(-0.6, len(HUBS) + 0.45)
    ax2.set_xlabel("Elastic strain before yield, yield / modulus (%)")
    footer(fig, "Beacon Power, DOE ESS 2010 update; handbook yield and modulus values; gum metal elastic strain from Saito et al. 2003 "
                "(Science 300:464). Real hubs also use press-fit preload or compliant shapes.")


# ---------------------------------------------------------------- scene 5: damping placement, conclusion
def whirl_orbit(zeta_e, zeta_i, r=1.6, eps=0.06, tau_end=70.0, dt=0.01):
    """Jeffcott rotor with stationary (zeta_e) and rotating (zeta_i) viscous damping, nondimensional.
    z'' + 2(ze + zi) z' + (1 - 2i zi r) z = eps r^2 exp(i r tau)."""
    n = int(tau_end / dt)
    z, v = 0.25 + 0.0j, 0.0j
    out = np.empty(n, dtype=complex)
    def acc(tau, z, v):
        return eps * r**2 * np.exp(1j * r * tau) - 2 * (zeta_e + zeta_i) * v - (1 - 2j * zeta_i * r) * z
    for k in range(n):
        tau = k * dt
        k1v = acc(tau, z, v); k1z = v
        k2v = acc(tau + dt / 2, z + dt / 2 * k1z, v + dt / 2 * k1v); k2z = v + dt / 2 * k1v
        k3v = acc(tau + dt / 2, z + dt / 2 * k2z, v + dt / 2 * k2v); k3z = v + dt / 2 * k2v
        k4v = acc(tau + dt, z + dt * k3z, v + dt * k3v); k4z = v + dt * k3v
        z = z + dt / 6 * (k1z + 2 * k2z + 2 * k3z + k4z)
        v = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        out[k] = z
    return out


_ORB = {}


def scene_damping(fig, ts, T, si):
    if not _ORB:
        _ORB["stator"] = whirl_orbit(0.10, 0.0)
        _ORB["rotor"] = whirl_orbit(0.01, 0.10)
    s_split = _SCENE_SENT_START.get(("damping", 1), T * 0.55)
    if ts < s_split:
        header(fig, "Put the damping in the bearing supports, not in the rotor",
               "Same rotor at 1.6x its resonance speed, nudged off-center at the start", ts)
        prog = ease(ts / max(s_split * 0.92, 1e-6))
        for j, (key, title, col, note) in enumerate((
                ("stator", "Damping in the bearing supports", BLUE, "settles to a small, steady orbit"),
                ("rotor", "Damping that spins with the rotor", CRIT, "whirl grows: unstable above (1 + c_stator / c_rotor) \u00d7 resonance"))):
            ax = fig.add_axes([0.06 + 0.47 * j, 0.19, 0.42, 0.62])
            ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.25, 1.25); ax.set_aspect("equal")
            style_ax(ax, grid=False)
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(True); s.set_color("#d0d0d0")
            orb = _ORB[key]
            k = max(2, int(len(orb) * prog))
            seg = orb[:k]
            scale = 1.0 / 0.9
            z = seg * scale
            z = np.where(np.abs(z) > 1.12, 1.12 * z / np.abs(z), z)
            ax.plot(z.real[-1500:], z.imag[-1500:], color=col, lw=1.6)
            ax.plot(z.real[:max(1, k - 1500)], z.imag[:max(1, k - 1500)], color=col, lw=0.8, alpha=0.25)
            ax.scatter([z.real[-1]], [z.imag[-1]], s=50, color=col, zorder=4)
            ax.plot([0], [0], marker="+", ms=14, mew=2, color=TXT)
            ax.set_title(title, fontsize=14, color=TXT, loc="left")
            if prog > 0.35:
                fig.text(0.06 + 0.47 * j + 0.21, 0.135, note, ha="center", va="top", fontsize=11.5, color=col, fontweight="bold")
        footer(fig, "Model: Jeffcott rotor, z'' + 2(ζs + ζr) z' + (1 - 2i ζr Ω/ω) z = unbalance; left ζs = 0.10, ζr = 0; right ζs = 0.01, ζr = 0.10. "
                    "Crandall 1980 (NASA CP-2133). Rotor path is the center's orbit, clipped at the frame.")
    else:
        t2 = ts - s_split
        header(fig, "What metallurgy can and cannot do for flywheel vibration",
               "Our ranking, by expected effect on the stable speed window", t2)
        items = [
            (BLUE, "Clean, uniform, stress-relieved steel", "VIM/VAR/ESR, symmetric quench: balance holds with speed, heat and time (estimate: 1% asymmetry = 2x G2.5)"),
            (BLUE, "Higher fatigue limit", "same rotor, more cycles or deeper discharge: +12% limit roughly doubles life at 85% depth of discharge"),
            (ORANGE, "High elastic-strain hub alloys", "maraging steel, beta titanium or no hub at all keep composite rims centered"),
            (TXT2, "Damping alloys in the bearing supports", "Fe-12Cr-3Al mounts cut amplitude 30% in one test; rotor-side damping (mostly joints) destabilizes"),
            (TXT2, "Stiffer steel (Fe-TiB2, +25% E/ρ)", "raises bending modes ~12%, but the TiB2 particles cost toughness"),
        ]
        for i, (col, head, body) in enumerate(items):
            a = ease((t2 - 0.35 * i) / 0.5)
            y = 0.77 - i * 0.12
            fig.patches.append(__import__("matplotlib").patches.Rectangle((0.05, y - 0.045), 0.008, 0.075, transform=fig.transFigure,
                                                                           facecolor=col, alpha=a, edgecolor="none"))
            fig.text(0.07, y + 0.012, head, fontsize=17, fontweight="bold", color=TXT, alpha=a, va="center")
            fig.text(0.07, y - 0.027, body, fontsize=12.5, color=TXT2, alpha=a, va="center")
        a = ease((t2 - 2.2) / 0.6)
        fig.text(0.05, 0.135, "Bearings, controls and containment still set most of a flywheel's vibration behavior.",
                 fontsize=13.5, color=TXT, alpha=a, fontweight="bold")
        footer(fig, "Full notes, sources and Edison Scientific literature reports: outputs/issue-323-flywheel/ in vertical-cloud-lab/digital-alloy-lab")


SCENES = {"makers": scene_makers, "window": scene_window, "balance": scene_balance, "hub": scene_hub, "damping": scene_damping}
_SCENE_SENT_START = {}


def render():
    plt = setup_mpl()
    tm = json.loads((WORK / "timings.json").read_text())
    total, sents = tm["total"], tm["sentences"]
    order = []
    for s in sents:
        if s["scene"] not in order:
            order.append(s["scene"])
    # scene spans: from its first sentence's start (scene 0 from t=0) to the next scene's first start
    starts = {sc: min(s["start"] for s in sents if s["scene"] == sc) for sc in order}
    spans = []
    for i, sc in enumerate(order):
        a = 0.0 if i == 0 else starts[sc] - GAP / 2
        b = total if i == len(order) - 1 else starts[order[i + 1]] - GAP / 2
        spans.append((sc, a, b))
    for s in sents:
        a0 = [sp for sp in spans if sp[0] == s["scene"]][0][1]
        _SCENE_SENT_START[(s["scene"], s["sentence_index"])] = s["start"] - a0
    ff = __import__("imageio_ffmpeg").get_ffmpeg_exe()
    out = WORK / "silent.mp4"
    proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                             "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    nframes = int(math.ceil(total * FPS))
    stills = {}
    for f in range(nframes):
        t = f / FPS
        sc, a, b = next((sp for sp in spans if sp[1] <= t < sp[2]), spans[-1])
        ts, T = t - a, b - a
        cur = [s for s in sents if s["scene"] == sc and s["start"] - GAP <= t]
        si = cur[-1]["sentence_index"] if cur else 0
        cap = next((s["text"] for s in sents if s["start"] - GAP / 2 <= t < s["end"] + GAP / 2), "")
        fig.clf()
        fig.patches.clear()
        SCENES[sc](fig, ts, T, si)
        caption(fig, cap)
        # thin progress bar on top
        fig.patches.append(__import__("matplotlib").patches.Rectangle((0, 0.994), t / total, 0.006, transform=fig.transFigure,
                                                                       facecolor=BLUE, edgecolor="none"))
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
        proc.stdin.write(np.ascontiguousarray(buf).tobytes())
        # keep one still per scene, at 85% of its span, for the README
        key = sc if sc != "damping" or ts < _SCENE_SENT_START.get(("damping", 1), 1e9) else "conclusions"
        if abs(ts - 0.85 * (T if key not in ("damping",) else _SCENE_SENT_START[("damping", 1)])) < 0.5 / FPS or \
                (key == "conclusions" and f == nframes - 1):
            stills[key] = buf.copy()
        if f % 150 == 0:
            print(f"frame {f}/{nframes}", flush=True)
    proc.stdin.close()
    proc.wait()
    from PIL import Image
    (HERE / "stills").mkdir(exist_ok=True)
    for i, (k, img) in enumerate(stills.items()):
        Image.fromarray(img).save(HERE / "stills" / f"{i + 1:02d}-{k}.png", optimize=True)
    print("wrote", out, "and", len(stills), "stills")


def mux():
    ff = __import__("imageio_ffmpeg").get_ffmpeg_exe()
    out = HERE / "flywheel_metallurgy.mp4"
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(WORK / "silent.mp4"), "-i", str(WORK / "narration.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out, f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("tts", "all"):
        tts()
    if cmd in ("render", "all"):
        render()
    if cmd in ("mux", "all"):
        mux()
