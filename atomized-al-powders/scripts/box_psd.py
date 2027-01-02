#!/usr/bin/env python3
"""Size and shape from the full-resolution SEM fields in the Box copy (issue 159), with PR 226's sem_psd.py.

New fields, read as FEI TIFFs (pixel size from the file's own metadata):
- the Dec 17 low-magnification EDX field of each lot (80x, 0.84 um/px; 4yghtr 69x, 0.98 um/px): one field per lot,
  imaged seven to eight weeks after the Oct 26/28 fields, from a different stub;
- u23y78's two Oct 28 fields at full resolution (150x, 0.90 um/px). The earlier u23y78 numbers came from 1100 px
  exports of the same fields (2.51 um/px). Burned-in size labels are inpainted (--mask-annotations).

    python box_psd.py --tiff-dir "/tmp/box/Ronnie Guymon"   # writes ../data/box-2026-12-19/psd/

The table psd_by_session.csv sets these next to the Oct 26/28 rows of ../data/psd_shape_by_lot.csv.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent / "feedstock-mechanisms" / "scripts"))
import sem_psd  # noqa: E402  (PR 226's pipeline, unchanged)

OUT = ROOT / "data" / "box-2026-12-19" / "psd"
RUNS = {
    "9fxeqt_dec17": (["Al Dec 17 2026/9fxeqt/9fxeqt edx broader area_003.tif"], [], "Dec 17, 80x, 0.84 um/px (1 field)"),
    "c3k0n5_dec17": (["Al Dec 17 2026/c3k0n5/c3k0n5 edx broader area_002.tif"], [], "Dec 17, 80x, 0.84 um/px (1 field)"),
    "u23y78_dec17": (["Al Dec 17 2026/u23y78/u23y78 edx broader area_001.tif"], [], "Dec 17, 80x, 0.84 um/px (1 field)"),
    "4yghtr_dec17": (["Al Dec 17 2026/4yghtr/4yghtr edx scanned broader area.tif"], [], "Dec 17, 69x, 0.98 um/px (1 field)"),
    "u23y78_oct28_fullres": (["2026-10-28/u23y78/sem_annotations_001.tif", "2026-10-28/u23y78/sem_annotations_002.tif"],
                             ["--mask-annotations"], "Oct 28, 150x, 0.90 um/px (2 fields, full resolution)"),
}


def wq(x, w, q):
    o = np.argsort(x)
    c = np.cumsum(w[o]) / w.sum()
    return float(np.interp(q, c, x[o]))


def summarize(df: pd.DataFrame, lot: str, source: str, subset: str) -> dict:
    d = df[df["included"] == True]  # noqa: E712
    if subset == "unflagged only":
        d = d[d["flag"].isna()]
    x = d["ecd_um"].to_numpy()
    s = d[d["shape_ok"] == True]  # noqa: E712
    one, vol = np.ones_like(x), x ** 3
    return dict(lot=lot, source=source, subset=subset, n=len(d),
                D10n=wq(x, one, .1), D50n=wq(x, one, .5), D90n=wq(x, one, .9),
                D10v=wq(x, vol, .1), D50v=wq(x, vol, .5), D90v=wq(x, vol, .9), n_shape=len(s),
                circularity_med=s["circularity"].median(), aspect_ratio_med=s["aspect_ratio"].median(),
                frac_bl_ge_0p9=(s["aspect_ratio"] >= 0.9).mean(), solidity_med=s["solidity"].median())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tiff-dir", type=Path, required=True, help="local copy of the Box folder 'Ronnie Guymon'")
    a = ap.parse_args(argv)
    rows = []
    for name, (files, extra, source) in RUNS.items():
        with tempfile.TemporaryDirectory() as td:
            for i, f in enumerate(files, 1):
                shutil.copy(a.tiff_dir / f, Path(td) / f"{name}_{i}.tif")
            sem_psd.main([td, str(OUT / name), "--no-dedupe", "--n-boot", "1000"] + extra)
        for fig in ("gallery_largest.png", "gallery_flagged.png", "fields.png", "overlay_example.png"):
            (OUT / name / "figures" / fig).unlink(missing_ok=True)
        df = pd.read_csv(OUT / name / "particles.csv")
        for sub in ("all counted", "unflagged only"):
            rows.append(summarize(df, name.split("_")[0], source, sub))
    old = pd.read_csv(ROOT / "data" / "psd_shape_by_lot.csv")
    old.insert(1, "source", old["lot"].map(lambda l: "Oct 28, 2.51 um/px (2 downscaled exports)" if l == "u23y78"
                                           else "Oct 26, 0.98 um/px (PNG exports)"))
    tab = pd.concat([old, pd.DataFrame(rows)], ignore_index=True).sort_values(["lot", "subset", "source"])
    tab.round(4).to_csv(OUT / "psd_by_session.csv", index=False)
    print(tab.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
