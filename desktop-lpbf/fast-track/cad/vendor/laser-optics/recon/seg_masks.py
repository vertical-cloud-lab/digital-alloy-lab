"""SAM 2.1 masks for the reconstruction (#363, child 1), from the prompts below, into /tmp/recon/masks_<name>.npy.

Inputs: the L1 listing photos, fetched into /tmp/lo-sources by ../fetch_sources.py. SAM 2.1 hiera-small on the CPU
(tools/sam.py: the checkpoint sam2.1_hiera_small.pt in /tmp/sam2ckpt, from facebookresearch/sam2). Each prompt is
a box and/or a point inside the part. Re-run, these reproduce the masks the fits used at IoU 0.96 to 0.999
(iou_vs_used below). strip_features.py makes the two fuse masks; fig28.py makes IPG Figure 2-8's.

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/recon/seg_masks.py
"""
import pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
from sam import Seg  # noqa: E402

SRC = pathlib.Path("/tmp/lo-sources")
OUT = pathlib.Path("/tmp/recon")
PROMPTS = {
    "strip_gland": ("L1_qrAAAeSwI8hq7o64.jpg", {"pos": [[746, 219]], "box": [709, 186, 905, 261]}, 0.9905),
    "strip_cable_out": ("L1_qrAAAeSwI8hq7o64.jpg", {"pos": [[1199, 154]], "box": [890, 110, 1201, 251]}, 0.9728),
    "strip_de9": ("L1_qrAAAeSwI8hq7o64.jpg", {"pos": [[717, 463]], "box": [687, 443, 763, 480]}, 0.9933),
    "strip_da15": ("L1_qrAAAeSwI8hq7o64.jpg", {"pos": [[721, 523]], "box": [676, 502, 768, 543]}, 0.9943),
    "strip_m12_interlock": ("L1_qrAAAeSwI8hq7o64.jpg", {"box": [680, 297, 721, 340]}, 0.9579),
    "strip_m12_reset": ("L1_qrAAAeSwI8hq7o64.jpg", {"box": [751, 293, 789, 330]}, 0.9867),
    "strip_bnc": ("L1_qrAAAeSwI8hq7o64.jpg", {"box": [675, 383, 723, 432]}, 0.9849),
    "strip_iec": ("L1_qrAAAeSwI8hq7o64.jpg", {"pos": [[707, 672]], "box": [660, 633, 762, 707]}, 0.9991),
    "front_collimator": ("L1_VysAAeSwqxRq7o61.jpg", {"pos": [[546, 269]], "box": [527, 239, 568, 291]}, 0.974),
    "front_cable": ("L1_VysAAeSwqxRq7o61.jpg", {"pos": [[766, 279]]}, 0.9604),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    segs = {}
    for name, (img, pr, iou_used) in PROMPTS.items():
        if img not in segs:
            segs[img] = Seg(str(SRC / img))
        kw = {}
        if "pos" in pr:
            kw["pos"] = [tuple(p) for p in pr["pos"]]
        if "box" in pr:
            kw["box"] = tuple(pr["box"])
        m, sc = segs[img].mask(**kw)
        np.save(OUT / f"masks_{name}.npy", m)
        print(f"{name}: {int(m.sum())} px, score {sc:.3f} (IoU with the mask the fits used: {iou_used})")


if __name__ == "__main__":
    main()
