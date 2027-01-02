"""Visibility summary over every rendered shot: the anchor's minimum visible fraction per shot (and where), plus the
per-station minimum for the test sequences. Writes ``assemblies/cross-field/visibility_summary.csv`` and prints
Markdown tables. The still-quality in-place render (``inplace``) is summarized too when it was measured.

    python summary.py            # reads $DAL637_OUT (default /tmp/dal637/out)
    python summary.py fidelity   # grade counts per scene
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("DAL637_OUT", "/tmp/dal637/out")
ORDER = ["e1_burner", "e2_vane", "i1_cage", "i3_plate", "n1_nozzle", "n2_capsule"]
IDS = dict(zip(ORDER, ["E1-h2-burner", "E2-cooled-vane", "I1-interbody-cage", "I3-patient-specific",
                       "N1-debris-filter", "N2-irradiation-capsule"]))


def read(path):
    if not os.path.exists(path):
        return []
    return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(path))]


def row(part, shot, rows, station="", f0=None, f1=None):
    rs = [r for r in rows if (f0 is None or f0 <= r["frame"] <= f1)]
    if not rs:
        return None
    m = min(rs, key=lambda r: r["visible_fraction"])
    last = max(rs, key=lambda r: r["frame"])
    return dict(part_id=IDS[part], shot=shot, station=station, frames=len(rs),
                min_visible=round(m["visible_fraction"], 3), at_frame=int(m["frame"]),
                mean_visible=round(sum(r["visible_fraction"] for r in rs) / len(rs), 3),
                frames_below_0p5=sum(r["visible_fraction"] < 0.5 for r in rs),
                last_frame_visible=round(last["visible_fraction"], 3),
                min_in_frame=round(min(r["in_frame_fraction"] for r in rs), 3),
                min_screen_fraction=round(min(r.get("screen_bbox_fraction", 0) for r in rs), 4))


def main():
    out = []
    for p in ORDER:
        for shot in ("assembly", "inplace"):
            r = row(p, shot, read(os.path.join(OUT, p, shot, "visibility.csv")))
            if r:
                out.append(r)
        tdir = os.path.join(OUT, p, "tests")
        rows = read(os.path.join(tdir, "visibility.csv"))
        r = row(p, "tests", rows)
        if r:
            out.append(r)
            tl = json.load(open(os.path.join(tdir, "timeline.json")))
            for st in tl["stations"]:
                # only the dwell at each station; the travel between stations is a transition
                r = row(p, "tests", rows, f"{st['seq']}. {st['station']} ({st['row_id']})", st["f_start"], st["f_end"])
                if r:
                    out.append(r)
    path = os.path.join(HERE, "..", "visibility_summary.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print("| Part | Shot | Frames | Min visible | At frame | Mean | Frames < 0.5 | Last frame |")
    print("|---|---|---|---|---|---|---|---|")
    for r in out:
        if not r["station"]:
            print(f"| `{r['part_id']}` | {r['shot']} | {r['frames']} | **{r['min_visible']:.2f}** | {r['at_frame']} | "
                  f"{r['mean_visible']:.2f} | {r['frames_below_0p5']} | {r['last_frame_visible']:.2f} |")
    print()
    print("| Part | Test station | Frames | Min visible | At frame | Mean | Frames < 0.5 | Min screen fraction |")
    print("|---|---|---|---|---|---|---|---|")
    for r in out:
        if r["station"]:
            print(f"| `{r['part_id']}` | {r['station']} | {r['frames']} | **{r['min_visible']:.2f}** | {r['at_frame']} | "
                  f"{r['mean_visible']:.2f} | {r['frames_below_0p5']} | {r['min_screen_fraction']:.4f} |")


def fidelity():
    """Grade counts per scene, from each exploded shot's scene.json."""
    print("| Part | Anchor (grade) | Components A / B / C / D | Triangles |")
    print("|---|---|---|---|")
    for p in ORDER:
        f = os.path.join(OUT, p, "exploded", "scene.json")
        if not os.path.exists(f):
            continue
        sc = json.load(open(f))
        comps = sc["components"]
        anchor = [c for c in comps if c["role"] == "anchor"][0]
        n = {g: sum(c["grade"] == g for c in comps) for g in "ABCD"}
        print(f"| `{IDS[p]}` | {anchor['label']} ({anchor['grade']}) | {n['A']} / {n['B']} / {n['C']} / {n['D']} | "
              f"{sc['triangles']:,} |")


if __name__ == "__main__":
    import sys
    fidelity() if sys.argv[1:] == ["fidelity"] else main()
