"""Collect every case's post.json into out/cases.json and a markdown table (issue 502). Runs anywhere the case
folders are (on ORC, or on a runner after copying the post.json files back).

    python collect.py S3D_WORK OUT_DIR
"""
import glob
import json
import os
import sys


def main(work, out):
    rows = []
    for p in sorted(glob.glob(os.path.join(work, "*", "post.json"))):
        o = json.load(open(p))
        o.pop("layers_full", None)
        rows.append(o)
    os.makedirs(out, exist_ok=True)
    json.dump(rows, open(os.path.join(out, "cases.json"), "w"), indent=1, default=float)
    print(len(rows), "cases ->", os.path.join(out, "cases.json"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
