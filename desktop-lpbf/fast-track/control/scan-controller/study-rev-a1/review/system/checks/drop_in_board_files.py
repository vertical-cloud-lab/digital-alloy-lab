"""Is round 4's board the same as round 2's and the ordered board's from the outside? A check of item 7, section 8.

    python drop_in_board_files.py [core-maps.csv from PR 506's wiring/out] [out.json]

Item 7 says round 4's final board is a drop-in for round 2's from the machine's side. That rested on a comparison
of the two design scripts (`kicad/design.py` and `round4/design.py`). This script asks the same question of the
three board files, which are what gets made:

- the ordered board, `kicad/scan-controller.kicad_pcb`;
- round 2's, `study-rev-a1/round2/round2.kicad_pcb`;
- round 4's, `study-rev-a1/round4/scan-controller.kicad_pcb`.

For each pair it compares the outline and every part that the enclosure, a cable or a person's hand meets: the
connectors, the mounting holes, the RESET button, the jumpers, the Pico (and so its USB socket), the test points
and the indicator LEDs. For each of those it compares the footprint, the side, the place, the rotation, the value
and, pad by pad, the place, the net and the drilled hole. It then lists what else moved or changed value.

For round 4 it also reads the pin names that round 4 added to the silkscreen at J1, J3, J4 and J9 and checks each
against the net of the pad it stands at. Given the wiring plan's core map, it checks that the name the plan gives
for the far end of each core of the `scan_status` and `scan_24v` cables is printed on the board at a pad that
carries the matching net.

It reads the three files and writes nothing into them. It does not check heights, copper, clearances or the order
files: those are the layout review's.
"""
import csv
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE.parents[3]  # .../control/scan-controller
FILES = {
    "ordered": BOARD / "kicad" / "scan-controller.kicad_pcb",
    "round 2": BOARD / "study-rev-a1" / "round2" / "round2.kicad_pcb",
    "round 4": BOARD / "study-rev-a1" / "round4" / "scan-controller.kicad_pcb",
}
# what the enclosure, a cable or a hand meets
MEETS = re.compile(r"^(J\d+|MH\d+|SW\d+|JP\d+|A1|TP\d+|D(4|5|6|7|8|9|41|42|43|60|61|62))$")


def parse(text):
    """A small reader for KiCad's file format: lists, quoted strings and bare words."""
    tok = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+')
    stack = [[]]
    for m in tok.finditer(text):
        t = m.group(0)
        if t == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
        elif t == ")":
            stack.pop()
        elif t.startswith('"'):
            stack[-1].append(("s", t[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        else:
            stack[-1].append(t)
    assert len(stack) == 1, "unbalanced file"
    return stack[0][0]


def val(x):
    return x[1] if isinstance(x, tuple) else x


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None


def footprints(root):
    out = {}
    for fp in kids(root, "footprint"):
        at = kid(fp, "at")
        props = {val(p[1]): val(p[2]) for p in kids(fp, "property")}
        pads = {}
        for p in kids(fp, "pad"):
            net, pat, drill = kid(p, "net"), kid(p, "at"), kid(p, "drill")
            pads.setdefault(val(p[1]), []).append([
                round(float(pat[1]), 3), round(float(pat[2]), 3),
                val(net[2]) if net else None,
                [val(d) for d in drill[1:]] if drill else []])
        ref = props.get("Reference")
        assert ref not in out, ref
        out[ref] = dict(footprint=val(fp[1]), side=val(kid(fp, "layer")[1]),
                        x=round(float(at[1]), 3), y=round(float(at[2]), 3),
                        rotation=float(at[3]) if len(at) > 3 else 0.0,
                        value=props.get("Value"), pads=pads)
    return out


def outline(root):
    xs, ys, n = [], [], 0
    for kind in ("gr_line", "gr_rect", "gr_arc", "gr_circle", "gr_poly"):
        for g in kids(root, kind):
            lay = kid(g, "layer")
            if not lay or val(lay[1]) != "Edge.Cuts":
                continue
            n += 1
            for key in ("start", "end", "mid", "center"):
                k = kid(g, key)
                if k:
                    xs.append(float(k[1]))
                    ys.append(float(k[2]))
            pts = kid(g, "pts")
            for xy in (kids(pts, "xy") if pts else []):
                xs.append(float(xy[1]))
                ys.append(float(xy[2]))
    return dict(items=n, width_mm=round(max(xs) - min(xs), 3), height_mm=round(max(ys) - min(ys), 3),
                x=[min(xs), max(xs)], y=[min(ys), max(ys)])


def silk(root):
    out = []
    for g in kids(root, "gr_text"):
        at = kid(g, "at")
        if val(kid(g, "layer")[1]) == "F.SilkS":
            out.append(dict(text=val(g[1]).replace("\\n", " "), x=float(at[1]), y=float(at[2])))
    return out


def compare(A, B):
    """What differs between two boards, apart for the parts a person or the machine meets and for the rest."""
    fields = ("footprint", "side", "x", "y", "rotation", "value")
    meets = sorted(r for r in set(A) & set(B) if MEETS.match(r))
    diffs = []
    for r in meets:
        for f in fields:
            if A[r][f] != B[r][f]:
                diffs.append(dict(part=r, what=f, was=A[r][f], now=B[r][f]))
        for n in sorted(set(A[r]["pads"]) | set(B[r]["pads"])):
            pa, pb = A[r]["pads"].get(n), B[r]["pads"].get(n)
            if pa != pb:
                same_but_hole = (pa and pb and len(pa) == len(pb)
                                 and all(x[:3] == y[:3] for x, y in zip(pa, pb)))
                diffs.append(dict(part=r, what=f"pad {n}: the drilled hole only" if same_but_hole else f"pad {n}",
                                  was=pa, now=pb))
    rest = sorted(r for r in set(A) & set(B) if not MEETS.match(r))
    moved = [dict(part=r, value=B[r]["value"],
                  by_mm=round(((A[r]["x"] - B[r]["x"]) ** 2 + (A[r]["y"] - B[r]["y"]) ** 2) ** 0.5, 3),
                  rotation=[A[r]["rotation"], B[r]["rotation"]])
             for r in rest
             if (A[r]["x"], A[r]["y"], A[r]["rotation"], A[r]["side"]) != (B[r]["x"], B[r]["y"], B[r]["rotation"], B[r]["side"])]
    return dict(
        parts_a_person_or_the_machine_meets=len(meets),
        of_those_that_differ=sorted({d["part"] for d in diffs}),
        of_those_that_differ_in_more_than_a_hole_size=sorted({d["part"] for d in diffs if "hole only" not in d["what"]}),
        differences=diffs,
        only_in_the_first=sorted(set(A) - set(B)), only_in_the_second=sorted(set(B) - set(A)),
        other_parts=len(rest), other_parts_moved=moved,
        other_parts_value_changed=[dict(part=r, was=A[r]["value"], now=B[r]["value"]) for r in rest if A[r]["value"] != B[r]["value"]],
        other_parts_footprint_changed=[dict(part=r, was=A[r]["footprint"], now=B[r]["footprint"]) for r in rest if A[r]["footprint"] != B[r]["footprint"]])


def abs_pads(fp):
    assert fp["rotation"] == 0.0, "this check assumes the connector is not rotated"
    return {n: dict(x=round(fp["x"] + p[0][0], 3), y=round(fp["y"] + p[0][1], 3), net=p[0][2]) for n, p in fp["pads"].items()}


def printed_names(fps, texts):
    """Round 4's printed pin names, each with the pad it stands at and that pad's net."""
    rows = []
    want = {"IN1": "FIN1", "IN2": "FIN2", "IN3": "FIN3", "IN4": "FIN4", "0V": "0V_F", "5 V max": "FIN4",
            "1 +24V": "+24V_IN", "2 GND": "GND", "RESET 1": "BTN_RC", "GND 2": "GND",
            "1 GATE": "GATE_OUT", "3 AOUT": "AOUT", "4 GND": "GND_L"}
    # J4 and J1: a name stands above its pad, so the pad nearest in x. J9: beside its pad, so nearest in y.
    for ref, axis, box, names in (
            ("J4", "x", (118, 140, 79, 84), ("IN1", "IN2", "IN3", "IN4", "0V", "5 V max")),
            ("J1", "x", (144, 156, 83, 88), ("1 +24V", "2 GND")),
            ("J9", "y", (46, 53, 31, 37), ("RESET 1", "GND 2"))):
        pads = abs_pads(fps[ref])
        for t in texts:
            if t["text"] in names and box[0] <= t["x"] <= box[1] and box[2] <= t["y"] <= box[3]:
                n = min(pads, key=lambda k: abs(pads[k][axis] - t[axis]))
                rows.append(dict(connector=ref, printed=t["text"], at_pad=n, off_mm=round(abs(pads[n][axis] - t[axis]), 2),
                                 pad_net=pads[n]["net"], expected_net=want[t["text"]],
                                 ok=pads[n]["net"] == want[t["text"]]))
    # J3: a legend beside the connector, "<pin number> <name>"
    pads = abs_pads(fps["J3"])
    j3 = {"1 GATE": "GATE_OUT", "2 GND": "GND_L", "3 AOUT": "AOUT", "4 GND": "GND_L"}
    for t in texts:
        if t["text"] in j3 and 108 <= t["x"] <= 113 and 93 <= t["y"] <= 100:
            n = t["text"].split()[0]
            rows.append(dict(connector="J3", printed=t["text"], at_pad=n, off_mm=None, pad_net=pads[n]["net"],
                             expected_net=j3[t["text"]], ok=pads[n]["net"] == j3[t["text"]]))
    return rows


def against_the_wiring_plan(path, names):
    """Each core of the plan's two cables to the board: is its far-end name printed at a pad with the right net?"""
    plan_to_print = {"J4 IN1": ("J4", "IN1"), "J4 IN2": ("J4", "IN2"), "J4 IN3": ("J4", "IN3"), "J4 IN4": ("J4", "IN4"),
                     "J4 0V_F": ("J4", "0V"), "J1 +24 V": ("J1", "1 +24V"), "J1 0 V": ("J1", "2 GND")}
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["cable"] in ("scan_status", "scan_24v") and r["far_end"] not in ("-", "not connected"):
                conn, printed = plan_to_print.get(r["far_end"], (None, None))
                hit = [n for n in names if n["connector"] == conn and n["printed"] == printed]
                rows.append(dict(cable=r["cable"], core=r["core"], cabinet_end=r["cabinet_end"], plan_far_end=r["far_end"],
                                 printed_on_round_4=printed if hit else None,
                                 pad=hit[0]["at_pad"] if hit else None, pad_net=hit[0]["pad_net"] if hit else None,
                                 ok=bool(hit) and hit[0]["ok"]))
    return rows


def main():
    args = sys.argv[1:]
    core_map = pathlib.Path(args[0]) if args and args[0].endswith(".csv") else None
    out = pathlib.Path(args[-1]) if args and args[-1].endswith(".json") else None
    roots = {k: parse(p.read_text()) for k, p in FILES.items()}
    fps = {k: footprints(r) for k, r in roots.items()}
    res = dict(
        what="the three board files compared from the outside; read only, nothing built or measured",
        files={k: str(p.relative_to(BOARD)) for k, p in FILES.items()},
        footprints={k: len(v) for k, v in fps.items()},
        outline={k: outline(r) for k, r in roots.items()},
        round_2_to_round_4=compare(fps["round 2"], fps["round 4"]),
        ordered_to_round_2=compare(fps["ordered"], fps["round 2"]),
        ordered_to_round_4=compare(fps["ordered"], fps["round 4"]),
        printed_pin_names_by_board={k: sorted(t["text"] for t in silk(r)
                                              if re.fullmatch(r"IN[1-4]|0V|5 V max|1 \+24V|2 GND|RESET 1|GND 2|[1-4] (GATE|GND|AOUT)", t["text"]))
                                    for k, r in roots.items()},
    )
    names = printed_names(fps["round 4"], silk(roots["round 4"]))
    res["round_4_printed_pin_names"] = names
    res["round_4_printed_pin_names_all_at_the_right_pad"] = bool(names) and all(n["ok"] for n in names)
    if core_map:
        plan = against_the_wiring_plan(core_map, names)
        res["wiring_plan_cores_to_the_board"] = plan
        res["wiring_plan_every_far_end_name_is_printed_at_the_right_pad"] = bool(plan) and all(p["ok"] for p in plan)
    text = json.dumps(res, indent=1, ensure_ascii=False)
    if out:
        out.write_text(text + "\n")
    for k in ("round_2_to_round_4", "ordered_to_round_2", "ordered_to_round_4"):
        c = res[k]
        print(f"{k}: {c['parts_a_person_or_the_machine_meets']} outside parts compared; differ: {c['of_those_that_differ']};"
              f" in more than a hole size: {c['of_those_that_differ_in_more_than_a_hole_size']};"
              f" added: {c['only_in_the_second']}; removed: {c['only_in_the_first']};"
              f" other parts moved: {[(m['part'], m['by_mm']) for m in c['other_parts_moved']]};"
              f" values changed: {[(v['part'], v['was'], v['now']) for v in c['other_parts_value_changed']]}")
    print("outline:", {k: (v["width_mm"], v["height_mm"]) for k, v in res["outline"].items()})
    print("printed pin names by board:", {k: len(v) for k, v in res["printed_pin_names_by_board"].items()})
    for n in names:
        print("  ", n)
    for p in res.get("wiring_plan_cores_to_the_board", []):
        print("  ", p)
    print("all printed names at the right pad:", res["round_4_printed_pin_names_all_at_the_right_pad"],
          "| wiring plan:", res.get("wiring_plan_every_far_end_name_is_printed_at_the_right_pad"))


if __name__ == "__main__":
    main()
