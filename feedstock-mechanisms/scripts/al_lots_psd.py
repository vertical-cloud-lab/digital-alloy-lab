#!/usr/bin/env python3
"""Size and shape of the lab's atomized Al lots, from their SEM fields, with the NAB pipeline (issue 456).

The Al images are the 3072 x 2188 px PNG exports posted to issue 157 (copied to PR 288's branch), not
FEI TIFFs, so they carry no metadata. The pixel size is the horizontal field width printed in each data
bar, read by eye into ../data/al_sem_fields.csv, divided by 3072 px. Each low-magnification field is
cropped (the 137x fields from 2026-10-26 to their central 2048 x 2048 px, which stays inside the evenly
lit disk; the corners are vignetted to black), saved as a plain TIFF and passed to sem_psd.py, the NAB
pipeline from PR 226 (commit 80f3fa5, copied here unchanged), with its read_field() replaced. The fields
have no stage coordinates, so they are treated as independent (--no-dedupe); if two fields overlap, a
particle can be counted twice. Burned-in size labels on the 2026-10-28 images are inpainted
(--mask-annotations).

    python al_lots_psd.py                      # all lots in ../data/al_sem_fields.csv
    python al_lots_psd.py --lots c3k0n5 4yghtr # some lots

The images are read from git (PR 288's branch, pinned) unless --image-dir points at a folder laid out as
<lot>/<file>. Outputs go to ../data/al-lots-psd/<lot>/ (particles.csv, fields.csv, summary.json,
summary.md, run.log, figures/).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sem_psd  # noqa: E402  (PR 226's pipeline, unchanged)

ROOT = HERE.parent
SRC_REF = "9ae2c3486b67460fde43d0ec637b87d66ae1f26e"  # head of claude/issue-282-20261125-2157 (PR 288)
SRC_DIR = "preliminary-data/sem-eds-atomized-powders/al-lots-issue-157"
NX_FULL, NY_IMAGE = 3072, 2048  # image area above the 140 px data bar

CAL: dict[str, dict] = {}


def read_png_field(path: Path) -> dict:
    """Replacement for sem_psd.read_field: plain TIFF crop plus the calibration row."""
    c = CAL[path.name]
    img = np.asarray(Image.open(path).convert("L"), dtype=np.float32)
    ny, nx = img.shape
    px_um = c["hfw_um"] / NX_FULL
    h, m, s_ampm = c["time"].split(":")
    return {
        "field": path.stem,
        "file": path.name,
        "img": img,
        "nx": nx,
        "ny": ny,
        "px_um": px_um,
        "hfw_um": nx * px_um,
        "stage_x_um": 0.0,
        "stage_y_um": 0.0,
        "stage_r": 0.0,
        "stage_t": 0.0,
        "scan_rotation": 0.0,
        "hv_kV": float(c["kV"]),
        "current_nA": float(c["beam_current_nA"]),
        "detector": c["detector"],
        "dwell_us": float("nan"),
        "acquired": f"{c['date'][5:7]}/{c['date'][8:10]}/{c['date'][:4]} {c['time']}",
    }


def load_png(lot: str, name: str, image_dir: Path | None) -> Image.Image:
    if image_dir is not None:
        return Image.open(image_dir / lot / name)
    blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{SRC_REF}:{SRC_DIR}/{lot}/{name}"],
                          check=True, capture_output=True).stdout
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    tmp.write(blob)
    tmp.close()
    return Image.open(tmp.name)


def crop(im: Image.Image, how: str) -> Image.Image:
    im = im.convert("L").crop((0, 0, NX_FULL, NY_IMAGE))  # drop the data bar
    if how == "center2048":
        x0 = (NX_FULL - 2048) // 2
        im = im.crop((x0, 0, x0 + 2048, NY_IMAGE))
    return im


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--lots", nargs="*", default=None)
    ap.add_argument("--image-dir", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "data" / "al-lots-psd")
    ap.add_argument("--n-boot", type=int, default=1000)
    args = ap.parse_args(argv)

    cal = pd.read_csv(ROOT / "data" / "al_sem_fields.csv", dtype=str)
    cal = cal[cal["use_for_psd"] == "yes"]
    lots = args.lots or sorted(cal["lot"].unique())
    sem_psd.read_field = read_png_field
    for lot in lots:
        rows = cal[cal["lot"] == lot]
        if rows.empty:
            print(f"{lot}: no fields", flush=True)
            continue
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            annotated = False
            for r in rows.to_dict("records"):
                stem = f"{lot}_{Path(r['file']).stem}"
                crop(load_png(lot, r["file"], args.image_dir), r["crop"]).save(td / f"{stem}.tif")
                CAL[f"{stem}.tif"] = {**r, "hfw_um": float(r["hfw_um"])}
                annotated |= "inpainted" in str(r["note"])
            sem_args = [str(td), str(args.out_dir / lot), "--include", "*.tif", "--no-dedupe",
                        "--n-boot", str(args.n_boot)]
            if annotated:
                sem_args.append("--mask-annotations")
            print(f"== {lot}: {len(rows)} fields, sem_psd {' '.join(sem_args[2:])}", flush=True)
            sem_psd.main(sem_args)
        lean(args.out_dir / lot)
    return 0


def lean(out: Path) -> None:
    """Keep the committed outputs small: drop the large galleries and the per-run temp path."""
    figs = out / "figures"
    for name in ("gallery_largest.png", "overlay_example.png", "fields.png"):
        (figs / name).unlink(missing_ok=True)
    g = figs / "gallery_flagged.png"
    if g.exists():
        im = Image.open(g).convert("RGB")
        if im.size[0] > 1800:
            im = im.resize((1800, int(im.size[1] * 1800 / im.size[0])))
        im.save(figs / "gallery_flagged.jpg", quality=80)
        g.unlink()
    s = out / "summary.json"
    if s.exists():
        import json
        d = json.loads(s.read_text())
        d["image_dir"] = "(temporary crops)"
        s.write_text(json.dumps(d, indent=2) + "\n")


if __name__ == "__main__":
    sys.exit(main())
