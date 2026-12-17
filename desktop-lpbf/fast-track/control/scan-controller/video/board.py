"""The board's geometry for the video's layout slides (issue 551), read from the KiCad board file.

parse() reads ../kicad/*.kicad_pcb (the first one found) with a small S-expression reader: the outline (Edge.Cuts),
every footprint (reference, value, footprint name, position, side, absolute pad rectangles) and every copper zone
(net name, layer, outline). Domains are the ground zones' nets: GND (logic), GND_H (head), GND_L (laser), 0V_F
(field). Without a board file yet (phase 1), fallback() gives the planned outline, the connector edge from
../design/board_spec.json and rough domain rectangles, marked as a plan.

    /tmp/venv312/bin/python board.py      # prints what it found
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SC = HERE.parent
DOMAIN_NET = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD"}


# ---------------------------------------------------------------- S-expressions
def _tokens(text: str):
    for m in re.finditer(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+', text):
        yield m.group(0)


def sexp(text: str):
    stack, cur = [], []
    for t in _tokens(text):
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done, cur = cur, stack.pop()
            cur.append(done)
        else:
            cur.append(t[1:-1] if t.startswith('"') else t)
    return cur[0] if cur else []


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None


def fnum(x) -> float:
    return float(x)


# ---------------------------------------------------------------- the board
def board_file() -> Path | None:
    """The routed board (kicad/scan-controller.kicad_pcb); any other board file only if that one is missing."""
    routed = SC / "kicad" / "scan-controller.kicad_pcb"
    if routed.exists():
        return routed
    for p in sorted((SC / "kicad").glob("**/*.kicad_pcb")):
        if "backup" not in p.parts and not p.name.startswith("_") and "unrouted" not in p.name:
            return p
    return None


def rot(x, y, deg):
    """KiCad rotates counterclockwise on screen, with +y down."""
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def parse(path: Path | None = None) -> dict | None:
    path = path or board_file()
    if path is None:
        return None
    root = sexp(path.read_text())
    # outline
    xs, ys = [], []
    for g in root:
        if not (isinstance(g, list) and g and g[0] in ("gr_line", "gr_rect", "gr_arc", "gr_poly")):
            continue
        lay = kid(g, "layer")
        if not lay or lay[1] != "Edge.Cuts":
            continue
        for k in ("start", "end", "mid"):
            p = kid(g, k)
            if p:
                xs.append(fnum(p[1]))
                ys.append(fnum(p[2]))
        pts = kid(g, "pts")
        if pts:
            for xy in kids(pts, "xy"):
                xs.append(fnum(xy[1]))
                ys.append(fnum(xy[2]))
    if not xs:
        return None
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    fps = []
    for f in kids(root, "footprint"):
        at = kid(f, "at")
        fx, fy = fnum(at[1]), fnum(at[2])
        fr = fnum(at[3]) if len(at) > 3 else 0.0
        props = {p[1]: p[2] for p in kids(f, "property") if len(p) > 2}
        side = kid(f, "layer")[1]
        pads = []
        for pd in kids(f, "pad"):
            pa, sz = kid(pd, "at"), kid(pd, "size")
            if pa is None or sz is None:
                continue
            px, py = rot(fnum(pa[1]), fnum(pa[2]), fr)
            pr = fnum(pa[3]) if len(pa) > 3 else 0.0
            w, h = fnum(sz[1]), fnum(sz[2])
            if abs(math.sin(math.radians(pr))) > 0.7:
                w, h = h, w
            net = kid(pd, "net")
            pads.append(dict(x=fx + px, y=fy + py, w=w, h=h, kind=pd[2], net=(net[2] if net and len(net) > 2 else "")))
        if pads:
            bx0 = min(p["x"] - p["w"] / 2 for p in pads)
            bx1 = max(p["x"] + p["w"] / 2 for p in pads)
            by0 = min(p["y"] - p["h"] / 2 for p in pads)
            by1 = max(p["y"] + p["h"] / 2 for p in pads)
        else:
            bx0 = bx1 = fx
            by0 = by1 = fy
        fps.append(dict(ref=props.get("Reference", "?"), value=props.get("Value", ""), lib=f[1], x=fx, y=fy,
                        rot=fr, side=side, pads=pads, bbox=(bx0, by0, bx1, by1)))
    zones = []
    for z in kids(root, "zone"):
        nn = kid(z, "net_name")
        layers = kid(z, "layers") or kid(z, "layer")
        pol = kid(z, "polygon")
        if not pol:
            continue
        pts = [(fnum(xy[1]), fnum(xy[2])) for xy in kids(kid(pol, "pts"), "xy")]
        zones.append(dict(net=nn[1] if nn and len(nn) > 1 else "", layers=list(layers[1:]) if layers else [],
                          pts=pts))
    rel = str(path.relative_to(SC)) if path.is_relative_to(SC) else str(path)
    return dict(file=rel, outline=(x0, y0, x1, y1), footprints=fps, zones=zones, plan=False)


def fallback() -> dict:
    spec = json.loads((SC / "design" / "board_spec.json").read_text())
    w, h = spec["board"]["w"], spec["board"]["h"]
    fps = []
    for c in spec["connectors"]:
        if "x0" not in c:
            continue
        fps.append(dict(ref=c["ref"], value=c["what"].split(",")[0], lib="", x=(c["x0"] + c["x1"]) / 2, y=h - 6,
                        rot=0.0, side="F.Cu", pads=[], bbox=(c["x0"], h - 12, c["x1"], h + 2)))
    # the floorplan in spec.md §8 and the main agent's plan, roughly (phase 1 only)
    rects = {"HEAD": (0, 50, 62, 100), "LASER": (66, 50, 94, 100), "FIELD": (97, 50, 122, 100),
             "LOGIC": (0, 0, 170, 46)}
    net = {v: k for k, v in DOMAIN_NET.items()}
    zones = [dict(net=net[d], layers=["In1.Cu"], pts=[(a, b), (c, b), (c, e), (a, e)])
             for d, (a, b, c, e) in rects.items()]
    zones.append(dict(net="GND", layers=["In1.Cu"], pts=[(126, 46), (170, 46), (170, 100), (126, 100)]))
    return dict(file="design/board_spec.json (plan)", outline=(0.0, 0.0, w, h), footprints=fps, zones=zones,
                plan=True)


def load() -> dict:
    return parse() or fallback()


def refs(b: dict, names) -> list[dict]:
    """Footprints by reference (a list, or a space-separated string)."""
    names = set(names.split() if isinstance(names, str) else names)
    return [f for f in b["footprints"] if f["ref"] in names]


def bbox(fps: list[dict], margin: float = 0.0):
    """The union of the footprints' pad boxes, in board mm (x0, y0, x1, y1)."""
    return (min(f["bbox"][0] for f in fps) - margin, min(f["bbox"][1] for f in fps) - margin,
            max(f["bbox"][2] for f in fps) + margin, max(f["bbox"][3] for f in fps) + margin)


def match(b: dict, pattern: str) -> list[dict]:
    """Footprints whose value, reference or footprint name matches the regex (case-insensitive)."""
    rx = re.compile(pattern, re.I)
    return [f for f in b["footprints"] if rx.search(f["value"]) or rx.fullmatch(f["ref"]) or rx.search(f["lib"])]


if __name__ == "__main__":
    b = load()
    print(b["file"], "outline", b["outline"], len(b["footprints"]), "footprints", len(b["zones"]), "zones",
          "(plan)" if b["plan"] else "")
    for z in b["zones"]:
        print("  zone", z["net"], z["layers"], len(z["pts"]), "points")
