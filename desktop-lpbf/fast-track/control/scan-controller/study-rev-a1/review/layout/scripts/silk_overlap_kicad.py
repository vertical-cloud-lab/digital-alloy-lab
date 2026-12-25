#!/usr/bin/env python3
"""Count silkscreen collisions with KiCad's own test, which this project has switched off.

    python3 silk_overlap_kicad.py <board.kicad_pcb> <its .kicad_pro> <out.json>

The project file sets the DRC item "silk_overlap" to "ignore". This copies the board and the project file to a scratch
folder, sets that one item to "warning", runs kicad-cli's DRC and sorts the hits by what collides with what. KiCad
tests the drawn strokes (not the text boxes) and counts a hit when they touch, since the project's silkscreen
clearance is 0.
"""
import collections
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

board, pro, outpath = sys.argv[1:4]
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    shutil.copy(board, tmp / "b.kicad_pcb")
    d = json.load(open(pro))
    d["board"]["design_settings"]["rule_severities"]["silk_overlap"] = "warning"
    json.dump(d, open(tmp / "b.kicad_pro", "w"), indent=2)
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", str(tmp / "drc.json"), str(tmp / "b.kicad_pcb")],
                   check=True, stdout=subprocess.DEVNULL)
    hits = [x for x in json.load(open(tmp / "drc.json"))["violations"] if x["type"] == "silk_overlap"]


def kind(q):
    return "reference text" if "Reference field" in q else "other text" if "ext" in q else "outline or other shape"


kinds = collections.Counter()
refs, pairs = set(), []
for x in hits:
    ds = [i["description"] for i in x["items"]]
    kinds[" against ".join(sorted(kind(q) for q in ds))] += 1
    if all("Reference field" in q for q in ds):
        r = sorted(re.search(r"of (\S+)", q).group(1) for q in ds)
        refs.update(r)
        pairs.append(r)
out = {"silk_overlap_hits": len(hits), "by_kind": dict(kinds), "reference_texts_touching_another_reference_text": len(refs),
       "pairs": sorted(pairs)}
json.dump(out, open(outpath, "w"), indent=1)
print({k: v for k, v in out.items() if k != "pairs"})
