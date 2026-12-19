#!/usr/bin/env python3
"""Dec 19 follow-up from the copy of Ronnie's SEM folder on Box (issue 159).

The copy holds the Dec 17 session (spectra in EDAX's .spc/.msa/.csv/.xml, and the SEM TIFFs of each EDX area and of
the charging), the Oct 26 and Oct 28 sessions on the same lots, an Al standard measured at 5-25 kV on Nov 13, and
AlSi10Mg spectra from April to September. This script:

1. reads TEAM's acquisition record (beam kV, take-off angle, amp time, detector resolution) from every committed
   spectrum and fits its Duane-Hunt limit, the energy where the continuum ends, which equals the landing energy;
2. fits Si Ka/Al Ka and Mg Ka/Al Ka for every 5 kV spectrum (same Gaussian fit as edx_analysis.py), so the lots can
   be compared across sessions and against two controls: the Al standard (Si- and Mg-free) and AlSi10Mg;
3. draws figures/edx_sessions.png;
4. with --tiff-dir (a local copy of the Box folder), reads the SEM's own record from each TIFF (FEI tag 34682)
   into data/box-2026-12-19/tiff_metadata.csv and draws figures/charging_flake.jpg.

    python box_followup.py                                   # steps 1-3, from the committed spectra
    python box_followup.py --tiff-dir "/tmp/box/Ronnie Guymon"  # also step 4

The spectra are renamed copies (data/box-2026-12-19/spectra/, MANIFEST.csv has each source path and sha256); the
Dec 17 spectra are the ones already in data/edx-2026-12-17/ (from the issue attachments: the same channels as
the Box copies, plus the #PROBECUR line with the probe current Ronnie typed in).
"""

from __future__ import annotations

import argparse
import re
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from edx_analysis import duane_hunt, fit_peaks, read_msa  # noqa: E402

BOX = ROOT / "data" / "box-2026-12-19"
SPEC = BOX / "spectra"
DEC17 = ROOT / "data" / "edx-2026-12-17"
FIG = ROOT / "figures"

# Si Ka/Al Ka and Mg Ka/Al Ka of nominal 4047 and 6063 simulated by DTSA-II at 5 keV (data/simulation_ratios.json)
SIM = {"si_4047": 0.09619612273994614, "mg_6063": 0.010086343760803173}
SESSION_COL = {"2026-10-26": "#257de0", "2026-10-28": "#f47230", "2026-12-17": "#00b894"}  # validated, light mode
INK, INK2 = "#191919", "#666666"
LOTS = ["9fxeqt", "c3k0n5", "u23y78", "4yghtr", "lo7ty1", "by02uy", "09pol5", "AlSi10Mg", "Al standard"]
LOT_LABEL = {"9fxeqt": "9fxeqt\n(logged 4047)", "c3k0n5": "c3k0n5\n(4047)", "u23y78": "u23y78\n(mix)",
             "4yghtr": "4yghtr\n(6063)", "lo7ty1": "lo7ty1\n(alloy not\nrecorded)", "by02uy": "by02uy\n(alloy not\nrecorded)",
             "09pol5": "09pol5\n(alloy not\nrecorded)", "AlSi10Mg": "AlSi10Mg\n(control)", "Al standard": "Al standard\n(control)"}


def header(path: Path) -> dict:
    h = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        if line.startswith("#"):
            k, _, v = line.lstrip("#").partition(":")
            h[k.strip()] = v.strip()
    return h


def spectra() -> list[dict]:
    """Every committed spectrum with its date, lot, area and file."""
    out = []
    for p in sorted(DEC17.glob("*.msa")):
        lot, area = p.stem.split("_", 1)
        out.append(dict(date="2026-12-17", lot=lot, area=area, path=p))
    for p in sorted(SPEC.glob("*.msa")):
        m = re.match(r"(\d{4}-\d{2}-\d{2})_(.+)", p.stem)
        date, rest = m.group(1), m.group(2)
        if rest.startswith("Al_standard"):
            lot, area = "Al standard", "bulk, " + rest.split("_")[-1]
        elif rest.startswith("AlSi10Mg"):
            lot, area = "AlSi10Mg", rest.replace("AlSi10Mg_", "").replace("_", " ")
        else:
            lot, area = rest.split("_", 1)
        out.append(dict(date=date, lot=lot, area=area, path=p))
    return out


def dh_fit(e, c, kv):
    """Duane-Hunt limit; the fit window sits below the end of the continuum (3.4-4.8 keV for a 5 keV beam).

    The window is not taken from the header's kV when the spectrum has next to no counts above 5.5 keV, since the
    header can be wrong. Above 10 kV this straight-line fit reads low (the detector's efficiency falls off), so
    there it only shows that the continuum reaches past 12 keV."""
    if kv <= 6 or c[e > 5500].sum() < 1e-3 * c.sum():
        return duane_hunt(e, c)
    return duane_hunt(e, c, 0.6 * kv * 1000, min(0.92 * kv * 1000, 20300.0))


def session_check(rows: list[dict]) -> pd.DataFrame:
    recs = []
    for r in rows:
        h = header(r["path"])
        hdr, e, c = read_msa(r["path"])
        kv = float(h["BEAMKV   -kV"])
        dh, dse = dh_fit(e, c, kv)
        recs.append(dict(date=r["date"], time=h.get("TIME"), lot=r["lot"], area=r["area"], team_kV=kv,
                         duane_hunt_keV=round(dh, 3), duane_hunt_se_keV=round(dse, 3),
                         counts_above_5p5keV=int(c[e > 5500].sum()), counts=int(c.sum()),
                         team_takeoff_deg=float(h.get("TakeOff Angle", "nan")), team_amp_time_us=float(h.get("AmpTime (usec)", "nan")),
                         team_reso_MnKa_eV=float(h.get("RESO (MnKa)", "nan")), live_s=float(h["LIVETIME  -s"]),
                         file=str(r["path"].relative_to(ROOT))))
    return pd.DataFrame(recs)


def ratios(rows: list[dict]) -> pd.DataFrame:
    recs = []
    for r in rows:
        h = header(r["path"])
        if float(h["BEAMKV   -kV"]) > 6 and r["date"] not in ("2026-10-26", "2026-12-17"):
            continue  # only spectra excited at 5 keV (Oct 26 and Dec 17 headers are wrong; their beam was 5 kV)
        hdr, e, c = read_msa(r["path"])
        pk = fit_peaks(e, c)
        si, mg = pk["Si"] / pk["Al"], pk["Mg"] / pk["Al"]
        recs.append(dict(date=r["date"], lot=r["lot"], area=r["area"],
                         Si_over_Al=si, d_Si_over_Al=pk["dSi"] / pk["Al"], Mg_over_Al=mg, d_Mg_over_Al=pk["dMg"] / pk["Al"],
                         Si_over_Al_rel_4047_sim=si / SIM["si_4047"], Mg_over_Al_rel_6063_sim=mg / SIM["mg_6063"],
                         fwhm_AlKa_eV=pk["fwhm_Al"], file=str(r["path"].relative_to(ROOT))))
    return pd.DataFrame(recs)


def mixing_pooled(rt: pd.DataFrame, f_design: float = 0.186) -> pd.DataFrame:
    """Rule of mixtures on Si Ka/Al Ka and Mg Ka/Al Ka with every session pooled (Oct 26, Oct 28, Dec 17).

    End members: the two 4047 lots (9fxeqt, c3k0n5) and the 6063 lot (4yghtr); the mixture is u23y78. Each spectrum
    counts once; uncertainties are standard errors of the means, so they include session-to-session spread."""
    recs = []
    for col in ("Si_over_Al", "Mg_over_Al"):
        g = {k: rt[rt["lot"].isin(v)][col].to_numpy() for k, v in
             {"4047": ["9fxeqt", "c3k0n5"], "6063": ["4yghtr"], "mix": ["u23y78"]}.items()}
        m = {k: v.mean() for k, v in g.items()}
        se = {k: v.std(ddof=1) / np.sqrt(len(v)) for k, v in g.items()}
        d = m["4047"] - m["6063"]
        f = (m["mix"] - m["6063"]) / d
        df_ = np.sqrt(se["mix"] ** 2 + se["6063"] ** 2 + (f * se["4047"]) ** 2) / d
        pred = m["6063"] + f_design * d
        recs.append(dict(ratio=col, n_4047=len(g["4047"]), n_6063=len(g["6063"]), n_mix=len(g["mix"]),
                         mean_4047=m["4047"], mean_6063=m["6063"], mean_mix=m["mix"], predicted_mix_at_design=pred,
                         f_implied=f, f_se=df_, design_f=f_design, sigma_from_design=(f_design - f) / df_))
    return pd.DataFrame(recs)


def figure(df: pd.DataFrame, out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "0.6", "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2})
    fig, axs = plt.subplots(2, 1, figsize=(10.5, 7.6), sharex=True)
    x0 = {lot: i for i, lot in enumerate(LOTS)}
    offs = {"2026-10-26": -0.22, "2026-10-28": 0.0, "2026-12-17": 0.22}
    for ax, col, dcol, title, ref, reflabel in (
            (axs[0], "Si_over_Al", "d_Si_over_Al", "A  Si Kα / Al Kα at 5 kV", SIM["si_4047"],
             "4047 (12 wt % Si), simulated flat sample"),
            (axs[1], "Mg_over_Al", "d_Mg_over_Al", "B  Mg Kα / Al Kα at 5 kV", SIM["mg_6063"],
             "6063 (0.68 wt % Mg), simulated flat sample")):
        ax.axhline(ref, color=INK2, lw=1.2, ls=(0, (5, 3)), zorder=1)
        ax.text(len(LOTS) - 0.45, ref, reflabel, ha="right", va="bottom", fontsize=8, color=INK2)
        for _, r in df.iterrows():
            ctrl = r["lot"] in ("AlSi10Mg", "Al standard")
            x = x0[r["lot"]] + (np.random.default_rng(zlib.crc32(r["file"].encode())).uniform(-0.18, 0.18) if ctrl
                                else offs[r["date"]] + (0.06 if r["area"] == "broad" else -0.06 if r["area"] == "cluster" else 0))
            color = INK2 if ctrl else SESSION_COL[r["date"]]
            open_ = r["area"] == "broad"
            ax.errorbar([x], [r[col]], yerr=[r[dcol]], fmt="s" if ctrl else "o", ms=8, color=color,
                        mfc="white" if open_ else color, mec=color, mew=1.8, elinewidth=1.0, capsize=0, zorder=3)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_ylabel("peak-area ratio", color=INK)
        ax.grid(axis="y", color="0.9", lw=0.6)
        ax.set_ylim(bottom=0)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[1].set_xticks(range(len(LOTS)))
    axs[1].set_xticklabels([LOT_LABEL[lot] for lot in LOTS], fontsize=8.3, color=INK)
    h = [plt.Line2D([], [], marker="o", ls="none", ms=8, color=SESSION_COL["2026-10-26"], label="Oct 26 session"),
         plt.Line2D([], [], marker="o", ls="none", ms=8, color=SESSION_COL["2026-10-28"], label="Oct 28 session"),
         plt.Line2D([], [], marker="o", ls="none", ms=8, color=SESSION_COL["2026-12-17"], label="Dec 17 session"),
         plt.Line2D([], [], marker="o", ls="none", ms=8, color=INK2, mfc="white", mew=1.8, label="broad area (open)"),
         plt.Line2D([], [], marker="s", ls="none", ms=8, color=INK2,
                    label="controls: AlSi10Mg (Aug 19, Sep 16 and 23), Al standard (Nov 13)")]
    axs[0].legend(handles=h, loc="center", bbox_to_anchor=(0.42, 0.6), fontsize=8, frameon=False, ncol=2)
    fig.text(0.01, 0.005, "Each point is one spectrum; bars are 1σ fit uncertainties. All spectra were excited at 5 kV "
             "(Duane-Hunt 4.99-5.10 keV), whatever TEAM's header says.", fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out, dpi=170)
    plt.close(fig)


def tiff_metadata(tiff_dir: Path) -> pd.DataFrame:
    import tifffile
    recs = []
    for p in sorted(tiff_dir.rglob("*.tif")):
        with tifffile.TiffFile(p) as t:
            md = t.fei_metadata or {}
        if not md:
            continue
        g = lambda s, k: (md.get(s) or {}).get(k)  # noqa: E731
        recs.append(dict(file=str(p.relative_to(tiff_dir)), date=g("User", "Date"), time=g("User", "Time"),
                         system=g("System", "SystemType"), hv_kV=float(g("EBeam", "HV") or g("Beam", "HV")) / 1e3,
                         current_nA=float(g("EBeam", "BeamCurrent")) * 1e9, spot=g("Beam", "Spot"),
                         wd_mm=round(float(g("Stage", "WorkingDistance") or g("Beam", "WD")) * 1e3, 3),
                         hfw_um=round(float(g("EBeam", "HFW")) * 1e6, 1), pixel_um=round(float(g("Scan", "PixelWidth")) * 1e6, 4),
                         dwell_us=float(g("Scan", "Dwelltime")) * 1e6, integrate=g("Scan", "Integrate"),
                         detector=f"{g('Detectors', 'Name')} {g('Detectors', 'Mode')}",
                         stage_x_mm=round(float(g("Stage", "StageX")) * 1e3, 4), stage_y_mm=round(float(g("Stage", "StageY")) * 1e3, 4)))
    return pd.DataFrame(recs)


def charging_figure(tiff_dir: Path, out: Path) -> None:
    """The 200x field around the flake (box = the 1500x field, placed from the stage coordinates) and the 1500x view."""
    import tifffile
    from PIL import Image, ImageDraw

    d = tiff_dir / "Al Dec 17 2026" / "4yghtr"
    panels = []
    for name in ("4yghtr charging broad area.tif", "4yghtr charging zoomed area_001.tif"):
        with tifffile.TiffFile(d / name) as t:
            md, im = t.fei_metadata, t.pages[0].asarray()
        panels.append((md, Image.fromarray(im).convert("RGB")))
    (m0, a), (m1, b) = panels
    px = float(m0["Scan"]["PixelWidth"]) * 1e6
    dx = (float(m1["Stage"]["StageX"]) - float(m0["Stage"]["StageX"])) * 1e6 / px
    dy = -(float(m1["Stage"]["StageY"]) - float(m0["Stage"]["StageY"])) * 1e6 / px
    half = float(m1["EBeam"]["HFW"]) * 1e6 / px / 2
    cx, cy = 3072 / 2 + dx, 2048 / 2 + dy
    dr = ImageDraw.Draw(a)
    for k in range(4):
        dr.rectangle([cx - half - k, cy - half * 2048 / 3072 - k, cx + half + k, cy + half * 2048 / 3072 + k], outline=(255, 255, 255))
    w = 1300
    a2 = a.resize((w, int(a.height * w / a.width)), Image.LANCZOS)
    b2 = b.resize((w, int(b.height * w / b.width)), Image.LANCZOS)
    canvas = Image.new("RGB", (2 * w + 20, a2.height), (255, 255, 255))
    canvas.paste(a2, (0, 0))
    canvas.paste(b2, (w + 20, 0))
    canvas.save(out, quality=88)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tiff-dir", type=Path, default=None, help="local copy of the Box folder 'Ronnie Guymon'")
    a = ap.parse_args(argv)
    rows = spectra()
    sc = session_check(rows)
    sc.to_csv(BOX / "session_check.csv", index=False)
    rt = ratios(rows)
    rt.round(5).to_csv(BOX / "edx_sessions.csv", index=False)
    mp = mixing_pooled(rt)
    mp.round(5).to_csv(BOX / "mixing_pooled.csv", index=False)
    figure(rt, FIG / "edx_sessions.png")
    pd.set_option("display.width", 220)
    print(sc[["date", "time", "lot", "area", "team_kV", "duane_hunt_keV", "team_takeoff_deg", "team_amp_time_us"]].to_string(index=False))
    print(rt[["date", "lot", "area", "Si_over_Al", "Mg_over_Al", "Si_over_Al_rel_4047_sim", "Mg_over_Al_rel_6063_sim"]].round(4).to_string(index=False))
    print(mp.round(4).to_string(index=False))
    if a.tiff_dir:
        tiff_metadata(a.tiff_dir).to_csv(BOX / "tiff_metadata.csv", index=False)
        charging_figure(a.tiff_dir, FIG / "charging_flake.jpg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
