#!/usr/bin/env python3
"""Dec 20 follow-up for issue 159: the Oct 26 SEM session, and the refit against Ronnie's measured standards.

1. The Oct 26, 2026 SEM session (Box folder "2026-10-27"): reads the SEM's own record (FEI tag 34682) from every
   TIFF of the session, and TEAM's record of its three spectra (.msa and .spc kV, .xml working distance), fits each
   spectrum's Duane-Hunt limit, and writes data/box-2026-12-20/oct26_session.csv and MANIFEST.csv. Needs --box-dir,
   a local copy of that Box folder's files (TIFFs and TEAM files of 9fxeqt, 4yghtr, c3k0n5 and abc57t, saved as
   "<lot>__<Box file name>").
2. Draws figures/oct26_session_kv.png (from the committed CSV and spectra) and, with --box-dir,
   figures/oct26_databars.png (the data bars burned into three of the session's TIFFs).
3. Duane-Hunt limits of the measured standards in data/standards-2026-11/ (caliber issue 12).
4. Compares the DTSA-II refit against those standards (scripts/dtsa2_fit_measured_standards.py, output
   data/dtsa2/measured_standards_quant.csv) with the k-ratios and mass fractions printed in Ronnie's two reports.

    python oct26_session.py --box-dir /tmp/box/oct26   # all steps
    python oct26_session.py                             # steps 2 (kV figure only), 3 and 4
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import re
import sys
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from box_followup import dh_fit, header  # noqa: E402
from edx_analysis import read_msa  # noqa: E402

OUT = ROOT / "data" / "box-2026-12-20"
SPEC = ROOT / "data" / "box-2026-12-19" / "spectra"
STD = ROOT / "data" / "standards-2026-11"
DTSA = ROOT / "data" / "dtsa2"
FIG = ROOT / "figures"
# validated categorical slots (light mode, same as box_followup.py): SEM record / 5 kV, TEAM header / 20 kV, spectra
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#00b894"
INK, INK2 = "#191919", "#666666"
# Box file of each committed Oct 26 spectrum and of its TEAM records
SPECTRA = {"2026-10-26_9fxeqt_area": ("9fxeqt", "EDS 9fxeqt"),
           "2026-10-26_4yghtr_spot": ("4yghtr", "EDS sun spot"),
           "2026-10-26_4yghtr_broad": ("4yghtr", "EDS broader sarea")}
BARS = [("abc57t", "annotated 137x.tif", "first image of the session"),
        ("4yghtr", "small particles annotated 137x_002.tif", "4yghtr, 31 min before its first spectrum"),
        ("9fxeqt", "not annotated 137x_002.tif", "last image, 14 min before the first spectrum")]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clock(date: str, time: str) -> datetime:
    for fmt in ("%m/%d/%Y %I:%M:%S %p", "%d-%b-%Y %H:%M"):
        try:
            return datetime.strptime(f"{date} {time}", fmt)
        except ValueError:
            continue
    raise ValueError(f"{date} {time}")


def spc_kv(p: Path) -> float:
    try:
        from rsciio.edax import file_reader
    except ImportError:  # optional: pip install rosettasciio
        return float("nan")
    return float(file_reader(str(p))[0]["original_metadata"]["spc_header"]["kV"])


def session_table(box: Path) -> pd.DataFrame:
    import tifffile

    recs, files = [], []
    for p in sorted(box.glob("tif/*.tif")):
        lot, name = p.name.split("__", 1)
        with tifffile.TiffFile(p) as t:
            md = t.fei_metadata
        g = lambda s, k: md[s][k]  # noqa: E731
        recs.append(dict(when=clock(g("User", "Date"), g("User", "Time")), kind="image", lot=lot,
                         box_file=f"2026-10-27/{lot}/{name}", sem_hv_kV=float(g("EBeam", "HV")) / 1e3,
                         sem_current_nA=round(float(g("EBeam", "BeamCurrent")) * 1e9, 3), sem_spot=g("Beam", "Spot"),
                         sem_wd_mm=round(float(g("Stage", "WorkingDistance")) * 1e3, 3),
                         sem_hfw_um=round(float(g("EBeam", "HFW")) * 1e6, 1)))
        files.append((f"/2026-10-27/{lot}/{name}", p, "SEM image (FEI metadata; data bar)"))
    for stem, (lot, base) in SPECTRA.items():
        msa = SPEC / f"{stem}.msa"
        h = header(msa)
        _, e, c = read_msa(msa)
        dh, dse = dh_fit(e, c, float(h["BEAMKV   -kV"]))
        xml = (box / f"{lot}__{base}.xml").read_text()
        spc = box / f"{lot}__{base}.spc"
        recs.append(dict(when=clock(h["DATE"], h["TIME"]), kind="spectrum", lot=lot, box_file=f"2026-10-27/{lot}/{base}",
                         team_kV_msa=float(h["BEAMKV   -kV"]), team_kV_spc=spc_kv(spc),
                         team_wd_mm_xml=float(re.search(r'WorkingDistance="([\d.]+)"', xml).group(1)),
                         team_takeoff_deg=float(h["TakeOff Angle"]), live_s=float(h["LIVETIME  -s"]),
                         counts=int(c.sum()), counts_above_5p5keV=int(c[e > 5500].sum()),
                         duane_hunt_keV=round(dh, 3), duane_hunt_se_keV=round(dse, 3)))
        files += [(f"/2026-10-27/{lot}/{base}.xml", box / f"{lot}__{base}.xml", "TEAM record (working distance)"),
                  (f"/2026-10-27/{lot}/{base}.spc", spc, "TEAM record (kV in TEAM's own format)")]
    df = pd.DataFrame(recs).sort_values("when").reset_index(drop=True)
    df.insert(0, "time", df.pop("when").dt.strftime("%Y-%m-%d %H:%M:%S"))
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "oct26_session.csv", index=False)
    pd.DataFrame([dict(box_path=b, bytes=p.stat().st_size, sha256=sha256(p), use=u) for b, p, u in files]) \
        .to_csv(OUT / "MANIFEST.csv", index=False)
    return df


def kv_figure(df: pd.DataFrame, out: Path) -> None:
    t = pd.to_datetime(df["time"])
    img, spe = df["kind"] == "image", df["kind"] == "spectrum"
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.5, 4.9), gridspec_kw=dict(width_ratios=[1.15, 1]))
    # A: what each record says, in time order
    a.scatter(t[img], df.loc[img, "sem_hv_kV"], s=70, marker="o", color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
    a.scatter(t[spe], df.loc[spe, "team_kV_msa"], s=90, marker="X", color=ORANGE, edgecolor="white", linewidth=1.5, zorder=3)
    a.scatter(t[spe], df.loc[spe, "duane_hunt_keV"], s=80, marker="D", color=GREEN, edgecolor="white", linewidth=1.5, zorder=4)
    t0, t1 = t[img].min(), t[img].max()
    a.text(t0, 6.4, f"SEM's own record, all {img.sum()} images:\nHV 5.00 kV, 0.10 nA, WD 10.03-10.06 mm",
           color=INK, fontsize=9.5, va="bottom")
    s0 = t[spe].min()
    a.text(s0, 17.2, "TEAM's record, 3 spectra:\n20.0 kV (.msa and .spc),\nWD 30.00 mm (.xml)", color=INK,
           fontsize=9.5, va="top", ha="right")
    dh = df.loc[spe, "duane_hunt_keV"]
    a.text(s0, 2.9, f"Duane-Hunt limit of the\nsame spectra: {dh.min():.2f}-{dh.max():.2f} keV", color=INK, fontsize=9.5,
           va="top", ha="right")
    for lot in ["abc57t", "c3k0n5", "4yghtr", "9fxeqt"]:
        m = img & (df["lot"] == lot)
        a.text(t[m].min() + (t[m].max() - t[m].min()) / 2, 0.6, lot, ha="center", fontsize=8.5, color=INK2)
    for lot in df.loc[spe, "lot"].unique():  # one label per lot (4yghtr has two spectra 3 min apart)
        m = spe & (df["lot"] == lot)
        a.text(t[m].min() + (t[m].max() - t[m].min()) / 2, 21.1, lot + (f" \u00d7{m.sum()}" if m.sum() > 1 else ""),
               ha="center", fontsize=8.5, color=INK2)
    a.set_ylim(0, 22.5)
    a.set_xlim(t0 - pd.Timedelta(minutes=3), t[spe].max() + pd.Timedelta(minutes=4))
    a.xaxis.set_major_formatter(mdates.DateFormatter("%-I:%M"))
    a.set_xlabel("Oct 26, 2026 (PM, local time)")
    a.set_ylabel("Beam energy (kV or keV)")
    a.set_title("A. Oct 26 session: what each record says", loc="left", fontsize=11)
    # B: the spectra themselves, against real 5 kV and 20 kV spectra from the same detector
    for k, (stem, lw) in enumerate([("2026-10-26_9fxeqt_area", 1.4), ("2026-10-26_4yghtr_spot", 1.4),
                                    ("2026-10-26_4yghtr_broad", 1.4)]):
        _, e, c = read_msa(SPEC / f"{stem}.msa")
        al = c[(e > 1400) & (e < 1580)].max()
        b.plot(e / 1000, np.convolve(c, np.ones(5) / 5, "same") / al, color=GREEN, lw=lw, zorder=3,
               label="Oct 26 spectra (3), header 20 kV" if k == 0 else None)
    for f, col, lab, ls, z in [("Al_20kV.msa", ORANGE, "Al standard at 20 kV (Nov 13)", "-", 2),
                               ("Al_5kV.msa", BLUE, "Al standard at 5 kV (Nov 13), dashed", (0, (4, 2)), 4)]:
        _, e, c = read_msa(STD / f)
        al = c[(e > 1400) & (e < 1580)].max()
        b.plot(e / 1000, np.convolve(c, np.ones(5) / 5, "same") / al, color=col, lw=1.4, ls=ls, zorder=z, label=lab)
    b.set_yscale("log")
    b.set_ylim(3e-6, 2)
    b.set_xlim(0, 21)
    b.set_xlabel("Photon energy (keV)")
    b.set_ylabel("Counts per channel / Al Kα peak (5-channel mean)")
    b.set_title("B. The continuum ends at 5 keV, not 20", loc="left", fontsize=11)
    b.legend(frameon=False, fontsize=9, loc="upper right")
    for ax in (a, b):
        ax.grid(True, color="#e6e6e6", lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def databar_figure(box: Path, out: Path) -> None:
    import tifffile

    fig, axs = plt.subplots(len(BARS), 1, figsize=(12, 1.05 * len(BARS) + 0.2))
    for ax, (lot, name, note) in zip(axs, BARS):
        with tifffile.TiffFile(box / "tif" / f"{lot}__{name}") as t:
            im = t.pages[0].asarray()
        ax.imshow(im[2048:], interpolation="lanczos")
        ax.set_axis_off()
        ax.set_title(f"Box 2026-10-27/{lot}/{name}: {note}", loc="left", fontsize=9, color=INK)
    fig.tight_layout(h_pad=0.4)
    fig.savefig(out, dpi=130)
    plt.close(fig)


def standards_duane_hunt() -> pd.DataFrame:
    recs = []
    for p in sorted(STD.glob("*.msa"), key=lambda q: (q.stem.split("_")[0], float(q.stem.split("_")[1][:-2]))):
        h = header(p)
        _, e, c = read_msa(p)
        kv = float(h["BEAMKV   -kV"])
        dh, dse = dh_fit(e, c, kv)
        recs.append(dict(file=p.name, date=h["DATE"], time=h["TIME"], header_kV=kv, probe_nA=float(h["PROBECUR -nA"]),
                         live_s=float(h["LIVETIME  -s"]), takeoff_deg=float(h["TakeOff Angle"]),
                         counts=int(c.sum()), duane_hunt_keV=round(dh, 3), duane_hunt_se_keV=round(dse, 3)))
    df = pd.DataFrame(recs)
    df.to_csv(STD / "duane_hunt.csv", index=False)
    return df


def report_values(script: Path) -> list:
    tree = ast.parse(script.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "REPORT":
            return ast.literal_eval(node.value)
    raise KeyError("REPORT")


def compare_reports() -> pd.DataFrame:
    q = pd.read_csv(DTSA / "measured_standards_quant.csv")
    recs = []
    for label, script in [("dec17_5kV_vs_5kV_standards", "dtsa2_matrix_check_5kv.py"),
                          ("dec17_15kV_header_vs_15kV_standards", "dtsa2_matrix_check.py")]:
        for row in report_values(HERE / script):
            name, kmg, kal, ksi, wf = row[:5]
            r = q[(q["set"] == label) & (q["spectrum"] == name)].iloc[0]
            tot = sum(wf)
            for el, k, w, wn in (("Mg", kmg, wf[0], wf[0] / tot), ("Al", kal, wf[1], wf[1] / tot), ("Si", ksi, wf[2], wf[2] / tot)):
                recs.append(dict(set=label, spectrum=name, element=el, k_report=k[0], dk_report=k[1],
                                 k_refit=round(r[f"k_{el}"], 5), dk_refit=round(r[f"dk_{el}"], 5),
                                 wf_report=w, wf_refit=round(r[f"{el}_wf"], 5),
                                 norm_wt_pct_report=round(100 * wn, 2), norm_wt_pct_refit=round(100 * r[f"{el}_norm"], 2)))
    df = pd.DataFrame(recs)
    df["k_diff"] = (df["k_refit"] - df["k_report"]).round(5)
    df["k_diff_in_report_sd"] = (df["k_diff"] / df["dk_report"].where(df["dk_report"] > 0, 0.00005)).round(2)
    df.to_csv(DTSA / "measured_standards_vs_report.csv", index=False)
    return df


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--box-dir", type=Path, help="local copy of the Oct 26 files from the Box folder 2026-10-27")
    args = ap.parse_args()
    if args.box_dir:
        session_table(args.box_dir)
        databar_figure(args.box_dir, FIG / "oct26_databars.png")
    kv_figure(pd.read_csv(OUT / "oct26_session.csv"), FIG / "oct26_session_kv.png")
    pd.set_option("display.width", 200)
    print(standards_duane_hunt().to_string(index=False))
    c = compare_reports()
    for label, g in c.groupby("set"):
        print(f"{label}: max |k_refit - k_report| = {g['k_diff'].abs().max():.5f} "
              f"(max {g['k_diff_in_report_sd'].abs().max():.1f} report SDs); "
              f"max |normalized wt % difference| = {(g['norm_wt_pct_refit'] - g['norm_wt_pct_report']).abs().max():.2f}")


if __name__ == "__main__":
    main()
