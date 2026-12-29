#!/usr/bin/env bash
# Does round 2's board come out of rev A's board with the two committed scripts and nothing else?
#
#   bash scripts/rebuild_round2.sh <out.json>
#
# 1. The pcb-design skill's via mover (PR 650, pinned below) with its default options on kicad/scan-controller.kicad_pcb.
# 2. study-rev-a1/round2/round2_layout.py on the result.
# 3. The rebuilt board against round2/round2.kicad_pcb, object by object (compare_boards.py), and the pours as copper
#    (the same area, whatever the order of their points).
# Everything is copied to a scratch folder first; kicad/ and round2/ are only read. Needs KiCad 9's Python, shapely
# and a fetched origin/skill/pcb-design. About a minute.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
STUDY=$(cd "$HERE/../../.." && pwd)
SC=$(cd "$STUDY/.." && pwd)
OUT=$(realpath -m "$1")
WORK=$(mktemp -d /tmp/rebuild_round2.XXXXXX)
SKILL=6d2e137f4147724a1a5357e0a21d3467107eaab2      # head of skill/pcb-design (PR 650) on 2026-12-25
git -C "$HERE" show "$SKILL:.claude/skills/pcb-design/scripts/move_vias_off_pads.py" > "$WORK/move_vias_off_pads.py"
echo "655ad0c3655a0ffb4829dcbbb7fe3fa4d4c663cafcb2ece474399e0bb75301f7  $WORK/move_vias_off_pads.py" | sha256sum -c - > /dev/null
cp "$SC/kicad/scan-controller.kicad_pcb" "$WORK/revA.kicad_pcb"
cp "$SC/kicad/scan-controller.kicad_pro" "$WORK/revA.kicad_pro"
cp "$STUDY/round2/round2_layout.py" "$WORK/"
cp "$STUDY/round2/round2.kicad_pcb" "$STUDY/round2/round2.kicad_pro" "$WORK/"
( cd "$WORK" && python3 move_vias_off_pads.py revA.kicad_pcb after-vias.kicad_pcb > mover.log 2>&1 \
    && cp revA.kicad_pro after-vias.kicad_pro && python3 round2_layout.py after-vias.kicad_pcb rebuilt.kicad_pcb > layout.log 2>&1 \
    && python3 "$HERE/dump_board.py" round2.kicad_pcb round2.json > /dev/null 2>&1 \
    && python3 "$HERE/dump_board.py" rebuilt.kicad_pcb rebuilt.json > /dev/null 2>&1 \
    && python3 "$HERE/compare_boards.py" round2.json rebuilt.json cmp.json > cmp.log 2>&1 )
python3 - "$WORK" "$OUT" <<'PY'
import json, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
work, out = sys.argv[1:3]
c = json.load(open(f"{work}/cmp.json"))


def fills(p):
    res = {}
    for z in json.load(open(p))["zones"]:
        for layer, polys in (z.get("filled") or {}).items():
            gs = [Polygon(pg["outer"], pg.get("holes") or []) for pg in polys]
            res[f"{z['name']} | {z['net']} | {layer}"] = (unary_union([g if g.is_valid else g.buffer(0) for g in gs]), json.dumps(polys, sort_keys=True))
    return res


a, b = fills(f"{work}/round2.json"), fills(f"{work}/rebuilt.json")
same_points = sum(1 for k in a if k in b and a[k][1] == b[k][1])
worst = max((a[k][0].symmetric_difference(b[k][0]).area for k in a if k in b), default=0.0)
res = {"vias": {k: (len(v) if isinstance(v, list) else v) for k, v in c["vias"].items()},
       "tracks": {k: c["tracks"][k] for k in ("a", "b", "unchanged", "removed", "added")},
       "footprint_differences": len(c["footprint_diffs"]), "pad_differences": len(c["pad_diffs"]),
       "drawings_only_in_one": len(c["drawings"]["only_a"]) + len(c["drawings"]["only_b"]),
       "pour_layers": len(a), "pour_layers_identical_point_for_point": same_points,
       "largest_pour_area_difference_mm2": round(worst, 6)}
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res))
same = (res["vias"]["unchanged"] == res["vias"]["a"] == res["vias"]["b"] and res["tracks"]["unchanged"] == res["tracks"]["a"] == res["tracks"]["b"]
        and not res["footprint_differences"] and not res["pad_differences"] and not res["drawings_only_in_one"] and worst < 1e-3)
print("round 2 rebuilds from rev A with the two scripts:", "YES" if same else "NO")
sys.exit(0 if same else 1)
PY
echo "scratch: $WORK"
