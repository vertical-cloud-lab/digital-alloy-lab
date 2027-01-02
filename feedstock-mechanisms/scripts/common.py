"""Shared style, palette and data loading for the feedstock-mechanisms figures (issue 456)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
FIG = ROOT / "figures"
REPO = ROOT.parent

# Categorical slots 1-3 of the reference palette (validated all-pairs, light mode); gray for lots whose
# alloy is not recorded. Text stays in text inks.
C_NAB = "#257de0"     # NAB C63000
C_4047 = "#f47230"    # Al 4047
C_6063 = "#00b894"    # Al 6063
C_OTHER = "#9c9c9c"   # Al lots, alloy not recorded
INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
SIM = "#4d4d4d"       # simulation lines (with dashes)
LIT = "#191919"       # literature markers (hollow)

LOTS = {
    # lot: (label, alloy key, color, marker, run)
    "k7m2q9": ("NAB C63000, lot k7m2q9", "nab", C_NAB, "o", "Oct 27"),
    "c3k0n5": ("Al 4047, lot c3k0n5", "al4047", C_4047, "s", "Oct 22"),
    "4yghtr": ("Al 6063, lot 4yghtr", "al6063", C_6063, "D", "Oct 6"),
    "9fxeqt": ("Al lot 9fxeqt (alloy not recorded)", "al?", C_OTHER, "v", "?"),
    "abc57t": ("Al lot abc57t (alloy not recorded)", "al?", C_OTHER, "^", "?"),
    "09pol5": ("Al lot 09pol5 (alloy not recorded)", "al?", C_OTHER, "<", "?"),
    "by02uy": ("Al lot by02uy (alloy not recorded)", "al?", C_OTHER, ">", "?"),
    "lo7ty1": ("Al lot lo7ty1 (alloy not recorded)", "al?", C_OTHER, "p", "?"),
}
# SEM fields imaged 2026-10-28 at 3.2 nA carry burned-in size labels that the inpainting did not remove,
# and their contrast is low; they are kept in the data but left out of the shape-by-size statistics.
LABELED_LOTS = {"09pol5", "by02uy", "lo7ty1"}

NAB_PSD_COMMIT = "80f3fa5da412337820a02751113275d5b68aa1d7"  # PR 226 head
NAB_PSD_PATH = "atomizer-runs/2026-10-27-nab-k7m2q9/psd/results/particles.csv"
KEEP_COLS = ["field", "ecd_um", "weight", "included", "shape_ok", "flag", "form_factor", "circularity",
             "aspect_ratio", "ellipse_ratio", "solidity", "solidity_norm", "aspect_ratio_norm", "px_um"]


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9.5, "axes.labelsize": 8.5,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "legend.fontsize": 7.5, "figure.dpi": 150, "savefig.dpi": 200, "lines.linewidth": 2.0,
        "axes.titleweight": "bold", "axes.titlelocation": "left"})


def particles() -> pd.DataFrame:
    """All sized particles of the NAB lot (PR 226) and the Al lots (this folder), with lot labels."""
    out = DATA / "particles_all_lots.csv"
    if out.exists():
        return pd.read_csv(out)
    frames = []
    nab = subprocess.run(["git", "-C", str(REPO), "show", f"{NAB_PSD_COMMIT}:{NAB_PSD_PATH}"], check=True,
                         capture_output=True, text=True).stdout
    from io import StringIO
    d = pd.read_csv(StringIO(nab))[KEEP_COLS]
    d.insert(0, "lot", "k7m2q9")
    frames.append(d)
    for lot in LOTS:
        p = DATA / "al-lots-psd" / lot / "particles.csv"
        if p.exists():
            d = pd.read_csv(p)[KEEP_COLS]
            d.insert(0, "lot", lot)
            frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    df["flag"] = df["flag"].fillna("")
    df["alloy"] = df["lot"].map(lambda l: LOTS[l][1])
    df.to_csv(out, index=False, float_format="%.5g")
    return df


def counted(df: pd.DataFrame) -> pd.DataFrame:
    """Particles that enter the distributions: whole, in their own patch, above the size cut."""
    return df[df["included"].astype(bool)]


def wilson(k, n, z=1.96):
    """Wilson 95 % interval for a proportion k/n."""
    if n == 0:
        return np.nan, np.nan
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def save(fig, name: str):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")


def note(ax, text, x=0.0, y=-0.22, size=6.8, color=INK2, **kw):
    ax.text(x, y, text, transform=ax.transAxes, fontsize=size, color=color, va="top", ha="left", wrap=True, **kw)
