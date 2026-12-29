#!/usr/bin/env python3
"""Bridge candidates (adjacent pads) of rev A's board, round 2's board and the design under test, side by side.

    python3 cc_boards.py <name> [--against <other scratch name>]       # writes out/boards_<name>.json

--against adds the same comparison with another scratch copy's board (for one whose board file changed after the
decks were run: build a second scratch copy from the folder as it is now and compare the two).

Rev A: the committed sim/spice/out/faults_board.json. Round 2: read here from study-rev-a1/round2/round2.kicad_pcb
with rev A's design.py (a scratch copy named "round2" is built if there is none). The design under test: its scratch
copy's list. All three come from sim/spice/faults_board.py (pcbnew, measured from the board files).
For every part of the design under test that rev A does not have (round 4: C79), the nearest pads of other parts are
measured as well, from the pads' copper outlines on the board (pcbnew and shapely, every pad on the board, not only
the gate chain's): the list says which bridges a blob of solder on its pads could make. The same for a part whose pins
changed (the item 6 variant: J4, which gains pin 6).
--tracks NET1,NET2 measures, on the design's board and on the --against board, how near the copper of those nets
(tracks and vias) comes to pads and to tracks of other nets on the same copper layer, and lists what is within 1.0 mm
of the net on this board and was not on the other one.
"""
import json
import os
import pathlib
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r4-circuit-checks"))


def pairs(B):
    return {tuple(sorted([p["a"], p["b"]])): p for p in B["neighbor_pairs"] + B["close_pairs"]}


def against(A, B, label="rev A's"):
    pa, pb = pairs(A), pairs(B)
    add, rem = sorted(set(pb) - set(pa)), sorted(set(pa) - set(pb))
    gap = [dict(pair=list(k), rev_a_mm=pa[k]["gap_mm"], this_mm=pb[k]["gap_mm"]) for k in sorted(set(pa) & set(pb))
           if abs(pa[k]["gap_mm"] - pb[k]["gap_mm"]) > 0.005]
    pads_a = {(p["ref"], p["pad"]): p for p in A["pads"]}
    pads_b = {(p["ref"], p["pad"]): p for p in B["pads"]}
    nets = [f"{r}:{n}" for (r, n) in sorted(set(pads_a) & set(pads_b)) if pads_a[(r, n)]["net"] != pads_b[(r, n)]["net"]]
    s = (f"{len(pb)} pad pairs against {label} {len(pa)}: {len(add)} added, {len(rem)} removed, {len(gap)} with another gap; "
         f"{len(B['pads'])} pads against {len(A['pads'])}, {len(nets)} on another net; pads with a via in them "
         f"{B['pads_in_scope_with_via']} against {A['pads_in_scope_with_via']} (the via flag orders the runs and is "
         "printed in the list; it is not in any netlist)")
    return dict(summary=s, pairs=len(pb), pairs_added=[pb[k] for k in add], pairs_removed=[pa[k] for k in rem],
                gap_changed=gap, pads=len(pads_b), pads_added=[f"{r}:{n}" for r, n in sorted(set(pads_b) - set(pads_a))],
                pads_removed=[f"{r}:{n}" for r, n in sorted(set(pads_a) - set(pads_b))], pads_on_another_net=nets,
                pads_with_via=B["pads_in_scope_with_via"], same_fault_list_as_rev_a=not (add or rem or nets or
                                                                                         set(pads_a) != set(pads_b)))


NEAR = r'''
import json, sys
import pcbnew
import faults_board as FB
board = pcbnew.LoadBoard(sys.argv[1])
new = set(sys.argv[2].split(","))
pads = []
for fp in board.GetFootprints():
    for p in fp.Pads():
        if not (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
            continue
        pads.append(dict(name=f"{fp.GetReference()}:{p.GetNumber()}", ref=fp.GetReference(), net=p.GetNetname(),
                         front=p.IsOnLayer(pcbnew.F_Cu), back=p.IsOnLayer(pcbnew.B_Cu), poly=FB.pad_poly(p)))
out = {}
for a in pads:
    if a["ref"] not in new:
        continue
    rows = sorted(((round(a["poly"].distance(b["poly"]), 3), b["name"], b["net"]) for b in pads
                   if b["ref"] != a["ref"] and ((a["front"] and b["front"]) or (a["back"] and b["back"]))))
    own = [round(a["poly"].distance(b["poly"]), 3) for b in pads if b["ref"] == a["ref"] and b is not a]
    f = lambda r: dict(pad=r[1], net=r[2], gap_mm=r[0])
    out[a["name"]] = dict(net=a["net"], gap_to_the_part_s_other_pads_mm=own,
                          nearest_pads_on_other_nets=[f(r) for r in rows if r[2] != a["net"]][:4],
                          nearest_pads_on_the_same_net=[f(r) for r in rows if r[2] == a["net"]][:2],
                          pads_of_other_parts_on_other_nets_within_1mm=sum(1 for r in rows if r[2] != a["net"] and r[0] < 1.0))
print("NEAR_JSON " + json.dumps(out))
'''


def near(name):
    """Nearest pads to the pads of the parts that are new in this design (None if there are none)."""
    setup = json.loads((SCRATCH / name / "setup.json").read_text())
    new = [d["ref"] for d in setup["differs_from_rev_a"] if d["change"] == "new part" or
           (d["change"] == "changed" and "pins" in d)]
    if not new:
        return None
    sp = SCRATCH / name / "sim" / "spice"
    r = subprocess.run([sys.executable, "-B", "-c", NEAR, str(SCRATCH / name / "kicad" / "scan-controller.kicad_pcb"), ",".join(new)],
                       cwd=sp, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    line = [x for x in r.stdout.splitlines() if x.startswith("NEAR_JSON ")]
    if r.returncode != 0 or not line:
        return dict(not_run=(r.stdout + r.stderr)[-400:])
    return dict(about="measured with pcbnew from the design's board: copper outline to copper outline, pads sharing a "
                      "copper layer, every pad on the board", new_parts=new, pads=json.loads(line[0][10:]))


TRACKS = r'''
import json, sys
import pcbnew
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import faults_board as FB
mm = FB.mm
board = pcbnew.LoadBoard(sys.argv[1])
nets = sys.argv[2].split(",")
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
def vw(v, layer):
    try:
        return v.GetWidth(layer)
    except TypeError:
        return v.GetWidth()
items = []                                                  # (net, layer, shape, kind)
for t in board.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
        for L in LAYERS:
            items.append((t.GetNetname(), L, c.buffer(mm(vw(t, L)) / 2, 24), "via"))
    else:
        a, b = t.GetStart(), t.GetEnd()
        items.append((t.GetNetname(), t.GetLayer(), LineString([(mm(a.x), mm(a.y)), (mm(b.x), mm(b.y))]).buffer(mm(t.GetWidth()) / 2, 24), "track"))
pads = []
for fp in board.GetFootprints():
    for p in fp.Pads():
        for L in LAYERS:
            if p.IsOnLayer(L):
                pads.append((f"{fp.GetReference()}:{p.GetNumber()}", p.GetNetname(), L, FB.pad_poly(p)))
out = {}
for net in nets:
    mine = [i for i in items if i[0] == net]
    if not mine:
        out[net] = dict(no_copper=True)
        continue
    by = {L: unary_union([i[2] for i in mine if i[1] == L]) for L in LAYERS if any(i[1] == L for i in mine)}
    length = round(sum(i[2].length / 2 for i in mine if i[3] == "track"), 1)     # outline length / 2, about the run
    rows = sorted((round(by[L].distance(poly), 3), name, n) for name, n, L, poly in pads if L in by and n != net)
    seen, pr = set(), []
    for g, name, n in rows:
        if name not in seen:
            seen.add(name); pr.append(dict(pad=name, net=n, gap_mm=g))
    tr = {}
    for n, L, shp, kind in items:
        if n != net and L in by:
            g = round(by[L].distance(shp), 3)
            if n not in tr or g < tr[n]:
                tr[n] = g
    out[net] = dict(segments=sum(1 for i in mine if i[3] == "track"), vias=sum(1 for i in mine if i[3] == "via") // 2,
                    layers=[board.GetLayerName(L) for L in by], outline_half_length_mm=length,
                    pads_of_other_nets_within_1mm=[r for r in pr if r["gap_mm"] < 1.0],
                    nearest_pads_of_other_nets=pr[:6],
                    nearest_tracks_and_vias_of_other_nets=[dict(net=n, gap_mm=g) for n, g in sorted(tr.items(), key=lambda q: q[1])[:6]])
print("TRACKS_JSON " + json.dumps(out))
'''


def tracks(name, nets):
    sp = SCRATCH / name / "sim" / "spice"
    r = subprocess.run([sys.executable, "-B", "-c", TRACKS, str(SCRATCH / name / "kicad" / "scan-controller.kicad_pcb"), ",".join(nets)],
                       cwd=sp, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    line = [x for x in r.stdout.splitlines() if x.startswith("TRACKS_JSON ")]
    if r.returncode != 0 or not line:
        return dict(not_run=(r.stdout + r.stderr)[-400:])
    return json.loads(line[0][12:])


def main(name):
    A = json.loads((SC / "sim" / "spice" / "out" / "faults_board.json").read_text())
    if not (SCRATCH / "round2" / "sim" / "spice" / "out" / "faults_board.json").exists():
        sys.path.insert(0, str(HERE))
        import cc_scratch
        cc_scratch.build("round2", SC / "kicad" / "design.py", SC / "study-rev-a1" / "round2" / "round2.kicad_pcb", quiet=True)
    R2 = json.loads((SCRATCH / "round2" / "sim" / "spice" / "out" / "faults_board.json").read_text())
    T = json.loads((SCRATCH / name / "sim" / "spice" / "out" / "faults_board.json").read_text())
    out = dict(about=__doc__.split("\n\n")[2].replace("\n", " "),
               rev_a=dict(pairs=len(pairs(A)), pads=len(A["pads"]), pads_with_via=A["pads_in_scope_with_via"]),
               round2_against_rev_a=against(A, R2), **{f"{name}_against_rev_a": against(A, T)})
    out["new_part_neighbors"] = near(name)
    if "--against" in sys.argv:
        other = sys.argv[sys.argv.index("--against") + 1]
        O = json.loads((SCRATCH / other / "sim" / "spice" / "out" / "faults_board.json").read_text())
        so, sn = (json.loads((SCRATCH / x / "setup.json").read_text()) for x in (other, name))
        out[f"{name}_against_{other}"] = dict(
            against(O, T, label=f"{other}'s"),
            same_circuit_changes_from_rev_a=so["differs_from_rev_a"] == sn["differs_from_rev_a"],
            same_substituted_text=[(s["file"], s["old"], s["new"]) for s in so["substitutions"]] ==
                                  [(s["file"], s["old"], s["new"]) for s in sn["substitutions"]])
        print(f"{name} against {other}:", out[f"{name}_against_{other}"]["summary"], "| same circuit changes:",
              out[f"{name}_against_{other}"]["same_circuit_changes_from_rev_a"], "| same substitutions:",
              out[f"{name}_against_{other}"]["same_substituted_text"])
    if "--tracks" in sys.argv:
        nets = sys.argv[sys.argv.index("--tracks") + 1].split(",")
        here = tracks(name, nets)
        T2 = dict(about="measured with pcbnew and shapely from the boards: copper of the named nets (tracks and vias, as "
                        "drawn; zones are not included) to pads and to tracks and vias of other nets on the same copper "
                        "layer. A track is under solder mask, so a pad near a track is not a bridge candidate of the "
                        "fault list (that list is pad to pad); the gaps are given so the new routing can be judged",
                  nets=nets, this_board=here)
        if "--against" in sys.argv:
            other = sys.argv[sys.argv.index("--against") + 1]
            there = tracks(other, nets)
            T2[f"{other}_board"] = there
            T2[f"within_1mm_here_and_not_on_{other}"] = {
                n: [r for r in here[n].get("pads_of_other_nets_within_1mm", [])
                    if r["pad"] not in {q["pad"] for q in (there.get(n) or {}).get("pads_of_other_nets_within_1mm", [])}]
                for n in nets if "not_run" not in here and "not_run" not in there}
        out["net_copper_neighbors"] = T2
        for n in nets:
            v = here.get(n) if "not_run" not in here else None
            if v is None:
                print("   tracks: NOT RUN", str(here)[-300:]); break
            print(f"   {n}:", {k: v[k] for k in v if k not in ("nearest_pads_of_other_nets", "nearest_tracks_and_vias_of_other_nets", "pads_of_other_nets_within_1mm")},
                  "| pads within 1 mm:", [(q["pad"], q["net"], q["gap_mm"]) for q in v.get("pads_of_other_nets_within_1mm", [])],
                  "| nearest tracks:", [(q["net"], q["gap_mm"]) for q in v.get("nearest_tracks_and_vias_of_other_nets", [])])
            if "--against" in sys.argv and n in T2.get(f"within_1mm_here_and_not_on_{other}", {}):
                print(f"      not within 1 mm on {other}:", [(q["pad"], q["net"], q["gap_mm"]) for q in T2[f"within_1mm_here_and_not_on_{other}"][n]],
                      f"| {other}:", {k: there[n][k] for k in there[n] if k in ("segments", "vias", "layers", "outline_half_length_mm", "no_copper")} if n in there else None)
    (HERE / "out" / f"boards_{name}.json").write_text(json.dumps(out, indent=1) + "\n")
    print("round 2:", out["round2_against_rev_a"]["summary"])
    print(f"{name}:", out[f"{name}_against_rev_a"]["summary"], "| added:", [(p["a"], p["b"]) for p in out[f"{name}_against_rev_a"]["pairs_added"]])
    for k, v in ((out["new_part_neighbors"] or {}).get("pads") or {}).items():
        print("  ", k, v["net"], "| other nets:", [(q["pad"], q["net"], q["gap_mm"]) for q in v["nearest_pads_on_other_nets"]],
              "| same net:", [(q["pad"], q["gap_mm"]) for q in v["nearest_pads_on_the_same_net"]])
    if out["new_part_neighbors"] and "not_run" in out["new_part_neighbors"]:
        print("   nearest pads of the new parts: NOT RUN", out["new_part_neighbors"]["not_run"][-200:])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "round4")
