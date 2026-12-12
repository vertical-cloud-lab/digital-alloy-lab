#!/usr/bin/env python3
"""Narrated video and animated cost figures for advanced-manufacturing/ (#320).

    python make_video.py stills         # one PNG per scene, for checking layout -> OUT/stills/
    python make_video.py video          # TTS, render, mux -> OUT/grams_to_production.mp4
    ONLY=qualify,options python make_video.py video   # re-render only those scenes, reuse the other segments
    python make_video.py figures        # light-theme cost figures -> ../figures/cost_*.png and cost_ladder.gif

OUT defaults to /tmp/am-video. The narration is narration.md (one line per sentence). Prices come from
../costs.csv (one row per price observation, each with its source) and the metal handled per run from
../figures/metal_per_run.csv. Needs ffmpeg, numpy and matplotlib; `video` also needs kokoro-onnx and
soundfile, with the Kokoro v1.0 model files in KOKORO_DIR (default /tmp/tts):
kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0).
"""

import csv
import hashlib
import math
import os
import re
import subprocess
import sys
import textwrap
import wave
from multiprocessing import Pool
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
AM = HERE.parent
OUT = Path(os.environ.get("OUT", "/tmp/am-video"))
KOKORO_DIR = Path(os.environ.get("KOKORO_DIR", "/tmp/tts"))
VOICE = os.environ.get("VOICE", "af_heart")
SPEED = float(os.environ.get("SPEED", "1.0"))
FPS = 30
W, H = 1920, 1080
LEAD, GAP, TAIL = 0.9, 0.45, 1.3  # seconds: before the first sentence, between sentences, after the last

# Dataviz reference palette (validated): categorical slots 1-3 pass all-pairs in both modes; the blue
# ordinal ramps pass the ordinal checks (dark: 600 -> 150; light: 250 -> 700).
THEMES = {
    "dark": dict(bg="#191919", band="#0b0b0b", ink="#efefef", ink2="#9c9c9c", grid="#303030",
                 axis="#474747", blue="#338ced", orange="#e76624", aqua="#00a888",
                 tiers=["#1757ac", "#338ced", "#6aabf1", "#b6d5f8"],
                 gates=["#1757ac", "#2370cd", "#338ced", "#6aabf1", "#b6d5f8"]),
    "light": dict(bg="#ffffff", band="#f9f9f9", ink="#191919", ink2="#666666", grid="#e7e7e7",
                  axis="#c2c2c2", blue="#257de0", orange="#f47230", aqua="#00b894",
                  tiers=["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"],
                  gates=["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]),
}
TIERS = ["discovery", "screening", "pilot", "production"]
MASS_TICKS = [(1e-3, "1 g"), (1e-2, "10 g"), (1e-1, "100 g"), (1, "1 kg"), (10, "10 kg"),
              (100, "100 kg"), (1e3, "1 t"), (1e4, "10 t"), (1e5, "100 t")]
USD_TICKS = [(1e3, "$1k"), (1e4, "$10k"), (1e5, "$100k"), (1e6, "$1M"), (1e7, "$10M"),
             (1e8, "$100M"), (1e9, "$1B")]
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False, "text.parse_math": False})


# ---------------------------------------------------------------- narration and timing
MARK = re.compile(r"\{([^|}]*)\|([^}]*)\}")


def written(s):
    return MARK.sub(lambda m: m.group(1), s)


def spoken(s):
    return MARK.sub(lambda m: m.group(2), s)


def parse_narration():
    scenes = []
    for line in (HERE / "narration.md").read_text().splitlines():
        if line.startswith("## "):
            sid, _, title = line[3:].partition("|")
            scenes.append(dict(id=sid.strip(), title=title.strip(), lines=[]))
        elif scenes and line.strip():
            scenes[-1]["lines"].append(line.strip())
    return scenes


def synthesize(scenes):
    """One WAV per sentence, cached by voice and text. Returns per-scene lists of (path, seconds)."""
    import soundfile as sf
    from kokoro_onnx import Kokoro

    cache = OUT / "tts"
    cache.mkdir(parents=True, exist_ok=True)
    kokoro = None
    out = []
    for sc in scenes:
        clips = []
        for s in sc["lines"]:
            text = spoken(s)
            key = hashlib.sha1(f"{VOICE}|{SPEED}|{text}".encode()).hexdigest()[:16]
            p = cache / f"{key}.wav"
            if not p.exists():
                kokoro = kokoro or Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
                samples, sr = kokoro.create(text, voice=VOICE, speed=SPEED, lang="en-us")
                sf.write(p, samples, sr)
            info = sf.info(p)
            clips.append((p, info.frames / info.samplerate))
        out.append(clips)
    return out


def timeline(clips):
    """Sentence start times (cues) and the scene length, rounded up to whole frames."""
    t, cues = LEAD, []
    for _, d in clips:
        cues.append(t)
        t += d + GAP
    T = math.ceil((t - GAP + TAIL) * FPS) / FPS
    return cues, T


# ---------------------------------------------------------------- data
def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_costs():
    """Price observations from ../costs.csv, grouped by equipment id."""
    p = AM / "costs.csv"
    by_id = {}
    if not p.exists():
        return by_id
    with open(p, newline="") as f:
        for r in csv.DictReader(f):
            lo, hi = _f(r.get("usd_low")), _f(r.get("usd_high"))
            if lo is None and hi is None:
                continue
            lo, hi = lo or hi, hi or lo
            by_id.setdefault(r["id"], []).append(dict(kind=r["kind"], lo=lo, hi=hi, item=r["item"],
                                                      match=r.get("match", ""), row=r))
    return by_id


def select(cost, ids, flt="", kinds=("new", "used")):
    """Observations for one chart row: these ids, item matching `flt` (regex), no weak or partial rows."""
    out = []
    for i in ids.split("|"):
        for o in cost.get(i, []):
            if o["kind"] in kinds and o["match"] not in ("weak", "partial") and (
                    not flt or re.search(flt, o["item"])):
                out.append(o)
    return out


def load_ladder():
    p = AM / "figures" / "metal_per_run.csv"
    if not p.exists():
        return []
    with open(p, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["kg_lo"], r["kg_hi"] = float(r["kg_low"]), float(r["kg_high"])
        r["dx"], r["dy"] = float(r.get("label_dx") or 8), float(r.get("label_dy") or 6)
    return rows


def ladder_rows(cost):
    rows = []
    for r in load_ladder():
        obs = select(cost, r["id"], r.get("filter", ""))
        if obs:
            rows.append(dict(r, obs=obs))
    return rows


def price_summary(obs, kind):
    xs = [o for o in obs if o["kind"] == kind]
    if not xs:
        return None
    return min(o["lo"] for o in xs), max(o["hi"] for o in xs)


# ---------------------------------------------------------------- drawing helpers
def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, t0, d=0.6):
    return ease((t - t0) / d) if d > 0 else float(t >= t0)


def pop(t, t0, d=0.45):
    """0 -> 1 with a small overshoot, for markers appearing."""
    x = min(1.0, max(0.0, (t - t0) / d))
    if x <= 0:
        return 0.0
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def cue(cues, i, default=0.0):
    return cues[i] if 0 <= i < len(cues) else (cues[-1] if cues else default)


def style_axes(ax, th, xgrid=True, ygrid=True):
    ax.set_facecolor(th["bg"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(th["axis"])
    ax.tick_params(colors=th["ink2"], labelsize=15, length=4, width=1)
    if xgrid:
        ax.grid(True, axis="x", which="major", color=th["grid"], lw=1, zorder=0)
    if ygrid:
        ax.grid(True, axis="y", which="major", color=th["grid"], lw=1, zorder=0)
    ax.set_axisbelow(True)


def mass_axis(ax, th, lo=1e-3, hi=1e5, label="Metal per run (log scale)"):
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ticks = [(v, s) for v, s in MASS_TICKS if lo <= v <= hi]
    ax.set_xticks([v for v, _ in ticks])
    ax.set_xticklabels([s for _, s in ticks])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    if label:
        ax.set_xlabel(label, color=th["ink2"], fontsize=16, labelpad=10)


def usd_axis(ax, th, which="y", lo=1e3, hi=1e9, label="Approximate price, USD (log scale)"):
    ticks = [(v, s) for v, s in USD_TICKS if lo <= v <= hi]
    if which == "y":
        ax.set_yscale("log")
        ax.set_ylim(lo, hi)
        ax.set_yticks([v for v, _ in ticks])
        ax.set_yticklabels([s for _, s in ticks])
        ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        if label:
            ax.set_ylabel(label, color=th["ink2"], fontsize=16, labelpad=10)
    else:
        ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.set_xticks([v for v, _ in ticks])
        ax.set_xticklabels([s for _, s in ticks])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        if label:
            ax.set_xlabel(label, color=th["ink2"], fontsize=16, labelpad=10)


def money(v):
    if v >= 1e9:
        return f"${v / 1e9:.3g}B"
    if v >= 1e6:
        return f"${v / 1e6:.3g}M"
    if v >= 1e3:
        return f"${v / 1e3:.3g}k"
    return f"${v:,.0f}"


def header(fig, scene, t, th, sub=None):
    a = ramp(t, 0.05, 0.5)
    fig.text(0.05, 0.925, scene["title"], fontsize=scene.get("title_size", 34), color=th["ink"], alpha=a,
             weight="bold", va="center")
    if sub:
        fig.text(0.05, 0.875, sub, fontsize=17, color=th["ink2"], alpha=a, va="center")


def caption(fig, scene, t, cues, th):
    idx = [i for i, c in enumerate(cues) if c <= t + 0.05]
    if not idx:
        return
    text = written(scene["lines"][idx[-1]])
    fig.patches.append(Rectangle((0, 0), 1, 0.105, transform=fig.transFigure, facecolor=th["band"],
                                 edgecolor="none", alpha=0.94, zorder=50))
    fig.text(0.5, 0.0525, textwrap.fill(text, 112), ha="center", va="center", fontsize=18.5,
             color=th["ink"], zorder=51, linespacing=1.35)


# ---------------------------------------------------------------- scenes
def s_intro(fig, sc, t, cues, T, th, cost):
    fig.text(0.07, 0.64, "From grams to production", fontsize=62, color=th["ink"], alpha=ramp(t, 0.2, 0.8),
             weight="bold")
    fig.text(0.07, 0.56, "Equipment, workflows and approximate costs for scaling up a new alloy", fontsize=28,
             color=th["ink2"], alpha=ramp(t, 0.6, 0.8))
    fig.text(0.07, 0.505, "Vertical Cloud Lab  ·  digital-alloy-lab, issue 320  ·  December 2026", fontsize=19,
             color=th["ink2"], alpha=ramp(t, 1.0, 0.8))
    ax = fig.add_axes([0.07, 0.25, 0.86, 0.12])
    ax.set_facecolor(th["bg"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_yticks([])
    mass_axis(ax, th, label=None)
    ax.tick_params(axis="x", colors=th["ink2"], labelsize=17, length=0, pad=14)
    g = ramp(t, 1.2, max(1.0, T - 3.2))
    x_end = 10 ** (-3 + 8 * g)
    ax.plot([1e-3, x_end], [0, 0], color=th["blue"], lw=3, solid_capstyle="round", clip_on=False)
    for v, _ in MASS_TICKS:
        if v <= x_end:
            ax.plot([v], [0], "o", ms=6, color=th["ink2"], zorder=1, clip_on=False)
    ax.plot([x_end], [0], "o", ms=13, color=th["blue"], mec=th["bg"], mew=2, clip_on=False, zorder=3)
    ax.set_ylim(-1, 1)
    ax.set_xticklabels([s if v <= x_end * 1.01 else "" for v, s in MASS_TICKS])


LAB_ROWS = [  # (label, kg low, kg high, source in README §1)
    ("Ultrasonic atomizer charge", 0.169, 1.08, "169-1,080 g charges (run table, PR 286)"),
    ("LPBF hopper fill (Utah Aconity MIDI)", 1.0, 1.0, "about 1 kg"),
    ("DED hopper fill (Mines FormAlloy X2)", 2.0, 2.0, "about 2 kg"),
]
TIER_ROWS = [("Discovery", 5e-4, 0.05), ("Screening", 0.2, 10), ("Pilot", 5, 500), ("Production", 1e3, 1e5)]


def s_today(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "Metal per run, from the lab's steps to the scale tiers in the README (§1, §2)")
    ax = fig.add_axes([0.25, 0.2, 0.7, 0.62])
    style_axes(ax, th, ygrid=False)
    mass_axis(ax, th, lo=1e-4, hi=1e5)
    ax.set_xticks([v for v, _ in MASS_TICKS] + [1e-4])
    ax.set_xticklabels([s for _, s in MASS_TICKS] + ["0.1 g"])
    rows = [(lab, lo, hi, "lab", i) for i, (lab, lo, hi, _) in enumerate(LAB_ROWS)]
    rows += [(lab, lo, hi, "tier", i) for i, (lab, lo, hi) in enumerate(TIER_ROWS)]
    n = len(rows)
    ax.set_ylim(n + 0.45, -1.3)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows], fontsize=16, color=th["ink"])
    ax.tick_params(axis="y", length=0, pad=10)
    ax.spines["left"].set_visible(False)
    ax.text(1.2e-4, -0.95, "The lab's loop today", fontsize=16, color=th["ink2"], va="center")
    ax.text(1.2e-4, len(LAB_ROWS) - 0.45, "Scale tiers", fontsize=16, color=th["ink2"], va="center")
    for y, (lab, lo, hi, kind, i) in enumerate(rows):
        if kind == "lab":
            t0 = cue(cues, 1) + 0.9 * i
            color = th["orange"]
        else:
            t0 = cue(cues, 2) + 0.5 * i
            color = th["tiers"][i]
        g = ramp(t, t0, 0.7)
        if g <= 0:
            continue
        if hi > lo:
            x1 = 10 ** (math.log10(lo) + g * (math.log10(hi) - math.log10(lo)))
            ax.plot([lo, x1], [y, y], color=color, lw=14, solid_capstyle="round", zorder=3)
        else:
            ax.plot([lo], [y], "o", ms=16 * pop(t, t0), color=color, mec=th["bg"], mew=2, zorder=4)
    g = ramp(t, cue(cues, 3), 1.0)
    if g > 0:
        y = n - 0.2
        ax.annotate("", xy=(10 ** (0 + 3 * g), y), xytext=(1, y),
                    arrowprops=dict(arrowstyle="-|>", color=th["ink"], lw=2, mutation_scale=22), zorder=6)
        ax.text(31.6, y + 0.18, "about ×1,000 in mass, from the lab's kilogram to a tonne", fontsize=16,
                color=th["ink"], ha="center", va="top", alpha=ramp(t, cue(cues, 3) + 0.6, 0.5))


def load_cooling():
    rows = list(csv.DictReader(open(AM / "figures" / "cooling_rates.csv", newline="")))
    for r in rows:
        r["lo"], r["hi"] = float(r["low_K_per_s"]), float(r["high_K_per_s"])
        r["mid"] = math.sqrt(r["lo"] * r["hi"])
    return sorted(rows, key=lambda r: r["mid"])


def s_cooling(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "Solidification cooling rate by process, aluminum alloys (figures/cooling_rates.csv)")
    fam = {"Production casting": th["blue"], "Lab tools that bridge scales": th["aqua"],
           "AM and atomization": th["orange"]}
    rows = load_cooling()
    ax = fig.add_axes([0.33, 0.2, 0.63, 0.62])
    style_axes(ax, th, ygrid=False)
    ax.set_xscale("log")
    ax.set_xlim(0.05, 3e7)
    ax.set_xticks([0.1, 1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7])
    ax.set_xticklabels(["0.1", "1", "10", "100", "1,000", "10⁴", "10⁵", "10⁶", "10⁷"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Cooling rate during solidification, K/s (log scale)", color=th["ink2"], fontsize=16,
                  labelpad=10)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['process']} ({r['alloy']})" if r["alloy"] else r["process"] for r in rows],
                       fontsize=13.5, color=th["ink"])
    ax.tick_params(axis="y", length=0, pad=10)
    ax.spines["left"].set_visible(False)
    t_rows = cue(cues, 0) + 0.3
    for y, r in enumerate(rows):
        t0 = t_rows + 0.35 * y
        g = ramp(t, t0, 0.6)
        if g <= 0:
            continue
        c = fam[r["family"]]
        hl = 1.0
        if "wedge" in r["process"].lower() and t >= cue(cues, 5):
            hl = 1.0 + 0.6 * ramp(t, cue(cues, 5), 0.4)
        if r["hi"] > r["lo"]:
            x1 = 10 ** (math.log10(r["lo"]) + g * (math.log10(r["hi"]) - math.log10(r["lo"])))
            ax.plot([r["lo"], x1], [y, y], color=c, lw=9 * hl, solid_capstyle="round", zorder=3)
        else:
            ax.plot([r["lo"]], [y], "o", ms=13 * pop(t, t0) * hl, color=c, mec=th["bg"], mew=2, zorder=4)
    a = ramp(t, cue(cues, 2), 0.5)
    if a > 0:
        ax.axvline(130, color=th["ink2"], lw=1.2, alpha=a, zorder=2)
        ax.text(160, -0.35, "fastest bulk casting\nin the table: 130 K/s", fontsize=14, color=th["ink2"],
                alpha=a, va="top")
    a = ramp(t, cue(cues, 3) + 0.4, 0.8)
    if a > 0:
        y = len(rows) - 0.95
        x1 = 10 ** (math.log10(130) + a * (5 - math.log10(130)))
        ax.annotate("", xy=(x1, y), xytext=(130, y),
                    arrowprops=dict(arrowstyle="-|>", color=th["ink"], lw=2, mutation_scale=20), zorder=6)
        ax.text(3600, y - 0.35, "×1,000 to ×100,000", fontsize=16, color=th["ink"], ha="center", alpha=a)
    handles = [plt.Line2D([], [], color=c, lw=9, solid_capstyle="round", label=f) for f, c in fam.items()]
    leg = ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(1.0, 1.0), frameon=False, fontsize=14,
                    labelcolor=th["ink"])
    for h_ in leg.legend_handles:
        h_.set_alpha(ramp(t, t_rows, 0.6))
    for txt in leg.get_texts():
        txt.set_alpha(ramp(t, t_rows, 0.6))


def ladder_layout(rows):
    """Rows grouped by tier, discovery at the top and cheapest first within a tier. Returns the rows with a y
    position, the tier headers as (tier, y), and the largest y."""
    def mid(r):
        new = price_summary(r["obs"], "new")
        lo, hi = new if new else (min(o["lo"] for o in r["obs"]), max(o["hi"] for o in r["obs"]))
        return math.sqrt(lo * hi)

    out, heads, y = [], [], 0.0
    for tier in TIERS:
        grp = sorted((r for r in rows if r["tier"] == tier), key=mid)
        if not grp:
            continue
        heads.append((tier, y))
        for r in grp:
            y += 1.0
            out.append(dict(r, y=y))
        y += 1.3
    return out, heads, y - 1.3


def tier_focus(t, cues, ti):
    """Alpha for the rows of tier `ti`: all tiers at full strength, except while the narration is on one tier
    (cues 3-6), when the other tiers dim."""
    bounds = [cue(cues, i) for i in (3, 4, 5, 6, 7)]

    def target(state):  # 0: before cue 3; 1-4: tier 0-3 in focus; 5: from cue 7 on
        return 1.0 if state in (0, 5) or state - 1 == ti else 0.3

    state = sum(t >= b for b in bounds)
    if state == 0:
        return 1.0
    return target(state - 1) + (target(state) - target(state - 1)) * ramp(t, bounds[state - 1], 0.45)


def pulse_at(t, t0, d=1.2, amp=0.45):
    if t < t0 or t > t0 + d:
        return 1.0
    return 1 + amp * math.sin(math.pi * (t - t0) / d)


def s_ladder(fig, sc, t, cues, T, th, cost, gif=False):
    """Two panels sharing rows: metal per run on the left, price on the right, one row per machine."""
    if not gif:
        header(fig, sc, t, th, "New prices from public records; used prices from second-hand listings (costs.csv). "
                               "Metal per run from figures/metal_per_run.csv")
    rows, heads, last = ladder_layout(ladder_rows(cost))
    bot, top = (0.165, 0.835) if not gif else (0.085, 0.865)
    fs = 13 if not gif else 12
    ax1 = fig.add_axes([0.255, bot, 0.215, top - bot])
    ax2 = fig.add_axes([0.52, bot, 0.45, top - bot])
    for ax in (ax1, ax2):
        style_axes(ax, th, ygrid=False)
        ax.set_ylim(last + 0.8, -0.8)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="x", labelsize=fs + 1)
    mass_axis(ax1, th, label="Metal per run (log scale)")
    ax1.set_xticklabels([s_ if i % 2 == 0 else "" for i, (_, s_) in enumerate(MASS_TICKS)])
    usd_axis(ax2, th, which="x", lo=1e3, hi=1e9, label="Approximate price, USD (log scale)")
    for ax in (ax1, ax2):
        ax.xaxis.label.set_fontsize(fs + 2)
    lab_tr = matplotlib.transforms.blended_transform_factory(ax1.transAxes, ax1.transData)
    head_tr = matplotlib.transforms.blended_transform_factory(fig.transFigure, ax1.transData)
    gif_start = (0.4, 1.9, 3.4, 4.9)
    for tier, hy in heads:
        ti = TIERS.index(tier)
        t0 = gif_start[ti] if gif else cue(cues, 0) + 0.3
        ha = ramp(t, t0, 0.5) * (1.0 if gif else tier_focus(t, cues, ti))
        ax1.text(0.04, hy, tier.capitalize(), transform=head_tr, fontsize=fs + 1, weight="bold", color=th["ink"],
                 alpha=ha, va="center")
        for ax in (ax1, ax2):
            ax.axhline(hy, color=th["grid"], lw=1, alpha=ramp(t, t0, 0.5), zorder=1)
    k_in_tier = {tier: 0 for tier in TIERS}
    pulses = [] if gif else [cue(cues, 2), cue(cues, 7)]
    for k, r in enumerate(rows):
        ti = TIERS.index(r["tier"])
        kk = k_in_tier[r["tier"]]
        k_in_tier[r["tier"]] += 1
        t0 = gif_start[ti] + 0.15 * kk if gif else cue(cues, 0) + 0.5 + 0.07 * k
        g = ramp(t, t0, 0.6)
        if g <= 0:
            continue
        fa = 1.0 if gif else tier_focus(t, cues, ti)
        y = r["y"]
        ax1.text(-0.04, y, r["label"], transform=lab_tr, fontsize=fs, color=th["ink"], alpha=g * fa,
                 ha="right", va="center")
        lo, hi = r["kg_lo"], r["kg_hi"]
        if hi > lo * 1.05:
            x1 = 10 ** (math.log10(lo) + g * (math.log10(hi) - math.log10(lo)))
            ax1.plot([lo, x1], [y, y], color=th["ink2"], lw=6, solid_capstyle="round", alpha=fa, zorder=3)
        else:
            ax1.plot([lo], [y], "o", ms=10 * pop(t, t0), color=th["ink2"], mec=th["bg"], mew=2, alpha=fa, zorder=3)
        new = price_summary(r["obs"], "new")
        if new:
            plo, phi = new
            if phi > plo * 1.05:
                x1 = 10 ** (math.log10(plo) + g * (math.log10(phi) - math.log10(plo)))
                ax2.plot([plo, x1], [y, y], color=th["blue"], lw=6, solid_capstyle="round", alpha=fa, zorder=3)
            else:
                ax2.plot([plo], [y], "o", ms=10 * pop(t, t0), color=th["blue"], mec=th["bg"], mew=2, alpha=fa,
                         zorder=4)
        ua = ramp(t, t0 + 0.3, 0.5) * fa
        pl = max(pulse_at(t, p) for p in pulses) if pulses else 1.0
        for o in r["obs"]:
            if o["kind"] == "used" and ua > 0:
                ax2.plot([math.sqrt(o["lo"] * o["hi"])], [y], "o", ms=10 * pl, mfc=th["bg"], mec=th["orange"],
                         mew=2.2, alpha=ua, zorder=5)
    # legend, in the empty top-right corner of the price panel
    la = 1.0 if gif else ramp(t, cue(cues, 2), 0.6)
    if la > 0:
        ax2.plot([0.655, 0.695], [0.965, 0.965], transform=ax2.transAxes, color=th["blue"], lw=6,
                 solid_capstyle="round", alpha=la, clip_on=False)
        ax2.text(0.715, 0.965, "new: range of public prices", transform=ax2.transAxes, fontsize=fs, color=th["ink"],
                 va="center", alpha=la)
        ax2.plot([0.675], [0.915], "o", transform=ax2.transAxes, ms=10, mfc=th["bg"], mec=th["orange"], mew=2.2,
                 alpha=la, clip_on=False)
        ax2.text(0.715, 0.915, "used listing", transform=ax2.transAxes, fontsize=fs, color=th["ink"], va="center",
                 alpha=la)


TESTKIT = [  # (ids, label, filter on the item text)
    ("E057", "Eddy-current conductivity meter", ""), ("E058", "Ultrasonic flaw detector", "flaw"),
    ("E062", "Ultrasonic processor (cavitation)", ""), ("E063", "Salt-fog / cyclic corrosion cabinet", ""),
    ("E072", "Pin-on-disk tribometer", ""), ("E076", "Charpy impact tester", ""), ("E021", "Spark OES", ""),
    ("E071", "Laser flash (LFA)", ""), ("E073", "Indentation plastometer", ""),
    ("E078", "Automatic grinding and polishing", ""), ("E059", "Servo-hydraulic frame", ""),
    ("E055", "Quench and deformation dilatometer", ""), ("E079", "Robotic serial sectioning", ""),
    ("E064", "High-rate tensile frame", ""), ("E053", "Gleeble", ""), ("E058", "Industrial X-ray CT", "CT|TOMOGRAPHY|X3000"),
]


def s_testkit(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "New price ranges from public records; rings are used listings (costs.csv)")
    items = [(lab, select(cost, i, f)) for i, lab, f in TESTKIT]
    items = [(lab, obs) for lab, obs in items if obs]

    def key(x):
        new = price_summary(x[1], "new")
        return new[0] if new else min(o["lo"] for o in x[1])

    items.sort(key=key)
    ax = fig.add_axes([0.3, 0.2, 0.62, 0.64])
    style_axes(ax, th, ygrid=False)
    usd_axis(ax, th, which="x", lo=1e3, hi=1e7, label="Approximate price, USD (log scale)")
    n = max(1, len(items))
    ax.set_ylim(n - 0.4, -0.6)
    ax.set_yticks(range(n))
    ax.set_yticklabels([lab for lab, _ in items], fontsize=14, color=th["ink"])
    ax.tick_params(axis="y", length=0, pad=10)
    ax.spines["left"].set_visible(False)
    t_used = cue(cues, 5) if len(cues) > 1 else 0.0
    for y, (lab, obs) in enumerate(items):
        t0 = cue(cues, 0) + 0.4 + 0.3 * y
        g = ramp(t, t0, 0.6)
        if g <= 0:
            continue
        new = price_summary(obs, "new")
        if new:
            lo, hi = new
            if hi > lo * 1.02:
                x1 = 10 ** (math.log10(lo) + g * (math.log10(hi) - math.log10(lo)))
                ax.plot([lo, x1], [y, y], color=th["blue"], lw=10, solid_capstyle="round", zorder=3)
            else:
                ax.plot([lo], [y], "o", ms=13 * pop(t, t0), color=th["blue"], mec=th["bg"], mew=2, zorder=4)
        ua = ramp(t, t_used, 0.6) if len(cues) > 1 else 1.0
        for o in obs:
            if o["kind"] == "used" and ua > 0:
                ax.plot([math.sqrt(o["lo"] * o["hi"])], [y], "o", ms=11, mfc=th["bg"], mec=th["orange"],
                        mew=2.2, alpha=ua, zorder=5)
    handles = [plt.Line2D([], [], color=th["blue"], lw=10, solid_capstyle="round", label="new, range of records"),
               plt.Line2D([], [], color=th["orange"], marker="o", ms=11, mfc=th["bg"], mew=2.2, lw=0,
                          label="used listing")]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=14, labelcolor=th["ink"])


RENT = [  # (label, rent ids, rent filter, rent unit, buy ids, buy filter)
    ("Gleeble", "E053", "", "per hour", "E053", ""),
    ("LPBF printer", "E035", "", "per hour, powder extra", "E035", "EOS"),
    ("Lab HIP", "E031", "", "per run", "E031", ""),
    ("Production HIP", "E032", "", "per run", "E032", ""),
    ("VIM furnace", "E013", "VIM", "per order", "E010", "VIM|vacuum induction|VACUUM INDUCTION"),
]


def s_rent(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "Rates from university fee pages and federal purchase orders, against purchase prices (costs.csv)")
    ax = fig.add_axes([0.2, 0.2, 0.74, 0.62])
    style_axes(ax, th, ygrid=False)
    ticks = [(10, "$10"), (100, "$100"), (1e3, "$1k"), (1e4, "$10k"), (1e5, "$100k"), (1e6, "$1M"), (1e7, "$10M"),
             (1e8, "$100M")]
    ax.set_xscale("log")
    ax.set_xlim(10, 1e8)
    ax.set_xticks([v for v, _ in ticks])
    ax.set_xticklabels([s_ for _, s_ in ticks])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("USD (log scale)", color=th["ink2"], fontsize=16, labelpad=10)
    n = len(RENT)
    ax.set_ylim(n - 0.5, -1.1)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in RENT], fontsize=16, color=th["ink"])
    ax.tick_params(axis="y", length=0, pad=10)
    ax.spines["left"].set_visible(False)
    timing = [1, 2, 3, 3, 4]
    for y, (lab, ri, rf, unit, bi, bf) in enumerate(RENT):
        t0 = cue(cues, timing[y]) + (0.9 if y == 3 else 0.0)
        g = ramp(t, t0, 0.6)
        if g <= 0:
            continue
        rent = price_summary(select(cost, ri, rf, kinds=("service",)), "service")
        buy = price_summary(select(cost, bi, bf, kinds=("new",)), "new")
        if rent and buy:
            ax.plot([rent[1], 10 ** (math.log10(rent[1]) + g * (math.log10(buy[0]) - math.log10(rent[1])))],
                    [y, y], color=th["axis"], lw=1.5, zorder=2)
        for rng, color in ((rent, th["aqua"]), (buy, th["blue"])):
            if not rng:
                continue
            lo, hi = rng
            if hi > lo * 1.02:
                ax.plot([lo, hi], [y, y], color=color, lw=10, solid_capstyle="round", zorder=3, alpha=g)
            else:
                ax.plot([lo], [y], "o", ms=13 * pop(t, t0), color=color, mec=th["bg"], mew=2, zorder=4)
        if rent:
            ax.text(rent[0], y - 0.22, f"{money(rent[0])}-{money(rent[1])} {unit}" if rent[1] > rent[0] * 1.02
                    else f"{money(rent[0])} {unit}", fontsize=13, color=th["ink2"], ha="left", va="bottom",
                    alpha=ramp(t, t0 + 0.3, 0.4))
        if buy:
            ax.text(buy[0], y - 0.22, f"buy {money(buy[0])}-{money(buy[1])}", fontsize=13, color=th["ink2"],
                    ha="left", va="bottom", alpha=ramp(t, t0 + 0.3, 0.4))
    handles = [plt.Line2D([], [], color=th["aqua"], lw=10, solid_capstyle="round", label="rent: fee or order"),
               plt.Line2D([], [], color=th["blue"], lw=10, solid_capstyle="round", label="buy: new price")]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=14, labelcolor=th["ink"], ncol=2)


BRIDGES = [  # (tool, metal low kg, high kg, stands in for) from README §3
    ("Copper wedge or step mold", 0.1, 1.0, "casting cooling rates, 0.25-100 K/s"),
    ("Constrained-rod hot-tear mold", 0.5, 2.0, "hot-tearing ranking"),
    ("Gleeble cylinder", 0.003, 0.003, "rolling and forging schedules"),
    ("Dilatometer specimen", 0.0005, 0.0005, "multi-pass schedules, quench"),
    ("Laser single tracks on a plate", 0.07, 0.22, "AM solidification, same chemistry"),
    ("Small punch disc or PIP sample", 0.0001, 0.0006, "tensile (ranking)"),
]


def s_bridges(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "Metal each bridge needs, against the pilot tier (README §3, §7.4; plate: 50 × 50 × 10 mm, Al to Cu)")
    ax = fig.add_axes([0.3, 0.2, 0.65, 0.6])
    style_axes(ax, th, ygrid=False)
    mass_axis(ax, th, lo=1e-4, hi=1e3, label="Metal needed (log scale)")
    ax.set_xticks([1e-4] + [v for v, _ in MASS_TICKS if v <= 1e3])
    ax.set_xticklabels(["0.1 g"] + [s for v, s in MASS_TICKS if v <= 1e3])
    n = len(BRIDGES)
    ax.set_ylim(n - 0.4, -0.6)
    ax.set_yticks(range(n))
    ax.set_yticklabels([b[0] for b in BRIDGES], fontsize=15, color=th["ink"])
    ax.tick_params(axis="y", length=0, pad=10)
    ax.spines["left"].set_visible(False)
    a = ramp(t, cue(cues, 0) + 0.4, 0.8)
    ax.axvspan(5, 500, color=th["tiers"][2], alpha=0.12 * a, lw=0, zorder=1)
    ax.text(50, n - 0.55, "pilot tier, 5-500 kg", fontsize=14, color=th["ink2"], ha="center", alpha=a)
    timing = [1, 1, 3, 3, 4, 4]
    for y, (tool, lo, hi, what) in enumerate(BRIDGES):
        t0 = cue(cues, timing[y]) + (0.4 if y % 2 else 0)
        g = ramp(t, t0, 0.6)
        if g <= 0:
            continue
        if hi > lo:
            x1 = 10 ** (math.log10(lo) + g * (math.log10(hi) - math.log10(lo)))
            ax.plot([lo, x1], [y, y], color=th["aqua"], lw=11, solid_capstyle="round", zorder=3)
        else:
            ax.plot([lo], [y], "o", ms=14 * pop(t, t0), color=th["aqua"], mec=th["bg"], mew=2, zorder=4)
        ax.text(hi * 1.8, y, what, fontsize=13.5, color=th["ink2"], va="center", alpha=ramp(t, t0 + 0.3, 0.4))


GATES = [  # (gate, hours low, high, kg low, high, what) from README §9 W1
    ("G0", 1, 8, None, None, "CALPHAD: freezing range, cracking index"),
    ("G1", 24, 168, 0.01, 0.05, "arc buttons: DSC, hardness, aging"),
    ("G2", 168, 672, 0.5, 5, "wedge, step and hot-tear castings; book-mold ingot, Gleeble map, rolling"),
    ("G3", 720, 4380, 10, 500, "pilot heat: rolling, extrusion or a casting trial"),
    ("G4", 8760, 43800, 1e3, 1e5, "production heats, AMS or ASTM spec, MMPDS allowables"),
]


def s_gates(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "Workflow W1 in the README (§9): metal per gate against time per gate")
    ax = fig.add_axes([0.1, 0.2, 0.86, 0.62])
    style_axes(ax, th)
    ax.set_xscale("log")
    ax.set_xlim(0.5, 1.2e5)
    xt = [(1, "1 hour"), (24, "1 day"), (168, "1 week"), (720, "1 month"), (8760, "1 year"), (87600, "10 years")]
    ax.set_xticks([v for v, _ in xt])
    ax.set_xticklabels([s for _, s in xt])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Time per gate (log scale)", color=th["ink2"], fontsize=16, labelpad=10)
    ax.set_yscale("log")
    ax.set_ylim(3e-4, 3e5)
    yt = [(1e-3, "1 g"), (1e-1, "100 g"), (10, "10 kg"), (1e3, "1 t"), (1e5, "100 t")]
    ax.set_yticks([v for v, _ in yt])
    ax.set_yticklabels([s for _, s in yt])
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_ylabel("Metal per gate (log scale)", color=th["ink2"], fontsize=16, labelpad=10)
    prev = None
    for i, (g_, h0, h1, k0, k1, what) in enumerate(GATES):
        t0 = cue(cues, min(i + 1, len(cues) - 1)) + (0.0 if i < 4 else 1.6)
        g = ramp(t, t0, 0.6)
        if g <= 0:
            continue
        c = th["gates"][i]
        none = k0 is None
        if none:
            k0, k1 = 4.5e-4, 7e-4
        cx, cy = math.sqrt(h0 * h1), math.sqrt(k0 * k1)
        ax.add_patch(Rectangle((h0, k0), (h1 - h0) * g, k1 - k0, facecolor=c, edgecolor="none", zorder=3))
        ax.text(h0, k1 * 1.6, g_, fontsize=17, color=th["ink"], weight="bold", alpha=g, va="bottom")
        if none:
            ax.text(h1 * 1.25, cy, "no metal: " + what, fontsize=12.5, color=th["ink2"], va="center",
                    alpha=ramp(t, t0 + 0.3, 0.5))
        else:
            ax.text(h0, k0 / 1.8, textwrap.fill(what, 30), fontsize=12.5, color=th["ink2"],
                    alpha=ramp(t, t0 + 0.3, 0.5), va="top", linespacing=1.3)
        if prev is not None:
            ax.plot([prev[0], cx], [prev[1], cy], color=th["ink2"], lw=1.5, alpha=0.6 * g, zorder=2)
        prev = (cx, cy)
    a = ramp(t, cue(cues, len(cues) - 1), 0.6)
    if a > 0:
        ax.text(0.7, 1.5e4, "Most alloys should stop at G0 or G1\non the casting and wrought branches",
                fontsize=17, color=th["ink"], alpha=a, va="center", linespacing=1.4)


ACCESS = [  # (where, what, how) from README §10
    ("Ames Lab Materials Preparation Center", "arc, VIM and plasma melting, grams to 25 kg; rolling, swaging",
     "fee for service, cost recovery"),
    ("NETL Albany", "VIM 10-500 lb, VAR/ESR, 500-ton press forge, hot and cold mills", "DOE agreement"),
    ("METALLIC ADAM (NETL, PNNL, Ames)", "solid-phase processing 0.5-1,000 kg; alloys 0.1-10 kg", "program contact"),
    ("PNNL ShAPE", "powder, chips or billet straight to tube, rod and wire", "CRADA, or billets under an MTA"),
    ("Contract melters", "ACI Alloys, Sophisticated Alloys, VEM: VIM and arc", "quote"),
    ("BYU (in-house)", "6-inch rolling mill, furnaces, load frames, Charpy, MELD AFSD", "internal"),
]


def s_access(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "Where each pilot step can be done (README §10)")
    timing = [1, 2, 3, 3, 3, 4]
    y0, dy = 0.79, 0.105
    fig.text(0.06, y0 + 0.035, "Facility", fontsize=15, color=th["ink2"], alpha=ramp(t, 0.3, 0.5))
    fig.text(0.36, y0 + 0.035, "Capability", fontsize=15, color=th["ink2"], alpha=ramp(t, 0.3, 0.5))
    fig.text(0.80, y0 + 0.035, "Access", fontsize=15, color=th["ink2"], alpha=ramp(t, 0.3, 0.5))
    for i, (where, what, how) in enumerate(ACCESS):
        t0 = cue(cues, timing[i]) + (0.9 * (i - 2) if timing[i] == 3 else 0)
        a = ramp(t, t0, 0.5)
        if a <= 0:
            continue
        y = y0 - dy * (i + 0.5)
        c = th["orange"] if where.startswith("BYU") else th["blue"]
        fig.patches.append(Rectangle((0.045, y - 0.03), 0.006, 0.06, transform=fig.transFigure, facecolor=c,
                                     alpha=a, edgecolor="none"))
        fig.text(0.06, y, where, fontsize=18, color=th["ink"], alpha=a, va="center", weight="bold")
        fig.text(0.36, y, textwrap.fill(what, 48), fontsize=16, color=th["ink"], alpha=a, va="center",
                 linespacing=1.3)
        fig.text(0.80, y, textwrap.fill(how, 26), fontsize=16, color=th["ink2"], alpha=a, va="center",
                 linespacing=1.3)


def s_qualify(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "MMPDS data requirements (Battelle, 2015) and discovery-to-use timelines (README §7.3, §13)")
    ax = fig.add_axes([0.04, 0.2, 0.3, 0.6])
    ax.axis("off")
    ax.set_xlim(-0.8, 10.2)
    ax.set_ylim(-1.2, 11.5)
    t0 = cue(cues, 1)
    for h in range(10):
        for lot in range(10):
            k = h * 10 + lot
            s = pop(t, t0 + 0.035 * k, 0.3)
            if s > 0:
                ax.plot([h], [lot], "s", ms=19 * s, color=th["blue"], mec=th["bg"], mew=2)
    a = ramp(t, t0, 0.5)
    ax.text(4.5, 10.6, "10 heats × 10 lots: at least 100 tests", fontsize=17, color=th["ink"], ha="center", alpha=a)
    ax.text(4.5, -0.95, "heats →", fontsize=14, color=th["ink2"], ha="center", alpha=a)
    ax.text(-0.75, 4.5, "lots →", fontsize=14, color=th["ink2"], rotation=90, va="center", alpha=a)
    bx = fig.add_axes([0.6, 0.27, 0.36, 0.45])
    style_axes(bx, th, ygrid=False)
    bars = [("Ferrium M54: clean sheet to flight\nqualification and MMPDS", 0, 6, 2),
            ("Materials Genome Initiative:\nresearch to first use, typical", 10, 20, 3),
            ("GRCop (NASA Glenn): wrought,\nthen LPBF", 0, 25, 3)]
    bx.set_xlim(0, 26)
    bx.set_ylim(len(bars) - 0.4, -0.6)
    bx.set_yticks(range(len(bars)))
    bx.set_yticklabels([b[0] for b in bars], fontsize=14, color=th["ink"])
    bx.tick_params(axis="y", length=0, pad=10)
    bx.spines["left"].set_visible(False)
    bx.set_xlabel("Years", color=th["ink2"], fontsize=16, labelpad=8)
    for y, (lab, lo, hi, ci) in enumerate(bars):
        t1 = cue(cues, ci) + 0.5 * (y == 2)
        g = ramp(t, t1, 0.8)
        if g > 0:
            bx.plot([lo, lo + g * (hi - lo)], [y, y], color=th["orange"], lw=12, solid_capstyle="round")


OPTIONS = [  # (option, cost note) from README §12, with prices from costs.csv (§11)
    ("Give each process route its own branch in BOFN; run G0 (CALPHAD) on every campaign alloy", "no cost"),
    ("Buy the small casting kit: wedge, step and hot-tear molds, B108 bar molds, a crucible furnace", "$"),
    ("Find a Gleeble: ask BYU ME, then Mines ASPPRC or toll testing", "toll test"),
    ("Ask whether BYU's 6-inch mill rolls hot", "no cost"),
    ("Contact METALLIC ADAM and Ames MPC about pilot heats for finalists", "fee for service"),
    ("Plan the application tests for each target sector early (§7.2)", "S1-S3 per test"),
    ("Fund in-house pilot pieces through DURIP or MRI in the 2027 cycles", "$-$$$ each"),
]


def s_options(fig, sc, t, cues, T, th, cost):
    header(fig, sc, t, th, "README §12, with the cost of each step (§11)")
    timing = [1, 2, 3, 4, 4, 5, 5]
    y0, dy = 0.8, 0.088
    for i, (opt, note) in enumerate(OPTIONS):
        t0 = cue(cues, timing[i]) + (1.8 if i in (4, 6) else 0)
        a = ramp(t, t0, 0.5)
        if a <= 0:
            continue
        y = y0 - dy * i
        fig.text(0.06, y, f"{i + 1}", fontsize=24, color=th["blue"], alpha=a, va="center", weight="bold")
        fig.text(0.095, y, opt, fontsize=18, color=th["ink"], alpha=a, va="center")
        fig.patches.append(FancyBboxPatch((0.82, y - 0.022), 0.13, 0.044, boxstyle="round,pad=0,rounding_size=0.01",
                                          transform=fig.transFigure, facecolor=th["grid"], edgecolor="none",
                                          alpha=a))
        fig.text(0.885, y, OPTION_COSTS.get(i, note), fontsize=15, color=th["ink"], alpha=a, va="center",
                 ha="center")


OPTION_COSTS = {0: "no cost", 1: "used melter $5-13k", 2: "$50-280 per hour", 3: "no cost",
                4: "fee for service", 5: "S1-S3 per test", 6: "DURIP $50k-3M"}


def s_outro(fig, sc, t, cues, T, th, cost):
    a = ramp(t, 0.2, 0.8)
    fig.text(0.07, 0.62, "Sources, data and code", fontsize=44, color=th["ink"], alpha=a, weight="bold")
    fig.text(0.07, 0.53, "github.com/vertical-cloud-lab/digital-alloy-lab", fontsize=26, color=th["blue"], alpha=a)
    fig.text(0.07, 0.48, "advanced-manufacturing/  ·  README.md, equipment.csv, costs.csv, video/", fontsize=20,
             color=th["ink2"], alpha=a)
    fig.text(0.07, 0.36, "Prices are approximate, December 2026: new from public records and list prices,\n"
                         "used from second-hand listings seen through a lab network. Narration: Kokoro TTS.",
             fontsize=17, color=th["ink2"], alpha=ramp(t, 0.8, 0.8), linespacing=1.5)


SCENES = dict(intro=s_intro, today=s_today, cooling=s_cooling, ladder=s_ladder, testkit=s_testkit,
              bridges=s_bridges, gates=s_gates, access=s_access, rent=s_rent, qualify=s_qualify,
              options=s_options, outro=s_outro)


def draw_frame(fig, sc, t, cues, T, th, cost):
    fig.clf()
    fig.patch.set_facecolor(th["bg"])
    fig.patches.clear()
    SCENES[sc["id"]](fig, sc, t, cues, T, th, cost)
    caption(fig, sc, t, cues, th)
    fade = 1 - min(ramp(t, 0, 0.45), 1 - ramp(t, T - 0.45, 0.45))
    if fade > 0.001:
        fig.patches.append(Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor=th["bg"],
                                     edgecolor="none", alpha=fade, zorder=100))


# ---------------------------------------------------------------- rendering
def render_scene(job):
    i, sc, cues, T, theme, path = job
    th = THEMES[theme]
    cost = load_costs()
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "18", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for f in range(int(round(T * FPS))):
        draw_frame(fig, sc, f / FPS, cues, T, th, cost)
        fig.canvas.draw()
        ff.stdin.write(fig.canvas.buffer_rgba())
    ff.stdin.close()
    ff.wait()
    plt.close(fig)
    return path


def write_audio(clips_per_scene, timings, path, sr=24000):
    import soundfile as sf

    total = sum(T for _, T in timings)
    audio = np.zeros(int(math.ceil(total * sr)) + sr, dtype=np.float32)
    offset = 0.0
    for clips, (cues, T) in zip(clips_per_scene, timings):
        for (p, _), c in zip(clips, cues):
            x, r = sf.read(p, dtype="float32")
            assert r == sr, r
            s = int(round((offset + c) * sr))
            audio[s:s + len(x)] += x
        offset += T
    audio = audio[: int(round(total * sr))]
    peak = float(np.max(np.abs(audio))) or 1.0
    audio *= min(1.0, 0.89 / peak)
    sf.write(path, audio, sr)
    return total


def cmd_video(theme="dark"):
    OUT.mkdir(parents=True, exist_ok=True)
    scenes = parse_narration()
    clips = synthesize(scenes)
    timings = [timeline(c) for c in clips]
    jobs = [(i, sc, cues, T, theme, OUT / f"seg_{i:02d}_{sc['id']}.mp4")
            for i, (sc, (cues, T)) in enumerate(zip(scenes, timings))]
    only = {x for x in os.environ.get("ONLY", "").split(",") if x}  # e.g. ONLY=qualify,options re-renders those
    todo = [j for j in jobs if not only or j[1]["id"] in only]
    stale = [j[5].name for j in jobs if j[1]["id"] not in only and only and not j[5].exists()]
    if stale:
        raise SystemExit(f"ONLY is set but these segments are missing: {stale}")
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        pool.map(render_scene, sorted(todo, key=lambda j: -j[3]))
    total = write_audio(clips, timings, OUT / "narration.wav")
    lst = OUT / "segments.txt"
    lst.write_text("".join(f"file '{j[5]}'\n" for j in jobs))
    final = OUT / "grams_to_production.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(OUT / "narration.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(final)], check=True)
    # chapter list for the description
    t, chapters = 0.0, []
    for sc, (_, T) in zip(scenes, timings):
        chapters.append(f"{int(t // 60)}:{int(t % 60):02d} {sc['title']}")
        t += T
    (OUT / "chapters.txt").write_text("\n".join(chapters) + "\n")
    print(f"{final}  {total:.1f} s")
    print("\n".join(chapters))


def cmd_stills(theme="dark", at=0.9):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stills").mkdir(exist_ok=True)
    scenes = parse_narration()
    cost = load_costs()
    th = THEMES[theme]
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    for sc in scenes:
        n = len(sc["lines"])
        cues = [LEAD + 6.0 * k for k in range(n)]
        T = LEAD + 6.0 * n + TAIL
        draw_frame(fig, sc, T * at, cues, T, th, cost)
        fig.savefig(OUT / "stills" / f"{sc['id']}.png", facecolor=th["bg"])
    print(OUT / "stills")


def cmd_figures():
    """Light-theme static PNG and animated GIF of the cost ladder, and a PNG of the test kit, for the README."""
    th = THEMES["light"]
    cost = load_costs()
    figs = AM / "figures"
    sc = dict(id="ladder", title="", lines=[])
    fig = plt.figure(figsize=(16, 10), dpi=100)

    def frame(t):
        fig.clf()
        fig.patch.set_facecolor(th["bg"])
        s_ladder(fig, sc, t, [], 99, th, cost, gif=True)
        fig.text(0.04, 0.955, "Processing equipment: metal per run and approximate price, grams to production",
                 fontsize=20, color=th["ink"], weight="bold", va="center")
        fig.text(0.04, 0.915, "Prices as of December 2026, with a source for every row in costs.csv; metal per run "
                 "in figures/metal_per_run.csv", fontsize=12.5, color=th["ink2"], va="center")

    frame(99)
    fig.savefig(figs / "cost_ladder.png", facecolor=th["bg"])
    tmp = OUT / "gif"
    tmp.mkdir(parents=True, exist_ok=True)
    fps, dur = 15, 10.0
    for f in range(int(fps * dur)):
        frame(f / fps)
        fig.savefig(tmp / f"f{f:04d}.png", facecolor=th["bg"], dpi=80)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(tmp / "f%04d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none",
                    "-loop", "0", str(figs / "cost_ladder.gif")], check=True)
    plt.close(fig)
    sc = dict(id="testkit", title="Test and characterization equipment: approximate prices", lines=["x"],
              title_size=26)
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.patch.set_facecolor(th["bg"])
    s_testkit(fig, sc, 99, [0.0], 99, th, cost)
    fig.savefig(figs / "cost_testkit.png", facecolor=th["bg"], bbox_inches="tight", pad_inches=0.3)
    print(figs / "cost_ladder.png", figs / "cost_ladder.gif", figs / "cost_testkit.png")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "stills"
    {"video": cmd_video, "stills": cmd_stills, "figures": cmd_figures}[what]()
