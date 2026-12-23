"""Fabrication and documentation outputs for the scan controller board (issue 551), all from scan-controller.kicad_pcb.

    python3 export.py            # DRC, Gerbers + drill (zip), JLC BOM + CPL, STEP, renders, ../design/board_spec.json
    python3 export.py renders    # just the 3D renders (or: renders top block-permit)

Writes into ./out and ./renders. kicad-cli does the work; this script only orders it and reshapes the BOM and CPL into
JLCPCB's formats.
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design as D  # noqa: E402

PCB = HERE / "scan-controller.kicad_pcb"
OUT = HERE / "out"
REN = HERE / "renders"
SPEC = HERE.parent / "design" / "board_spec.json"


def run(*args, timeout=900):
    r = subprocess.run(["kicad-cli", *map(str, args)], capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit(f"kicad-cli {' '.join(map(str, args[:3]))} failed")
    return r.stdout


def drc():
    rep = OUT / "drc.json"
    run("pcb", "drc", "--schematic-parity", "--format", "json", "--severity-all", "-o", rep, PCB)
    d = json.loads(rep.read_text())
    counts = {}
    for v in d["violations"]:
        counts.setdefault(f'{v["severity"]}: {v["type"]}', 0)
        counts[f'{v["severity"]}: {v["type"]}'] += 1
    summary = dict(errors=sum(c for k, c in counts.items() if k.startswith("error")), by_type=counts,
                   unconnected=len(d.get("unconnected_items", [])), schematic_parity=len(d.get("schematic_parity", [])),
                   kicad=d.get("kicad_version"), date=d.get("date"))
    (OUT / "drc-summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print("DRC:", summary)
    return summary


def gerbers():
    g = OUT / "gerbers"
    if g.exists():
        shutil.rmtree(g)
    g.mkdir(parents=True)
    layers = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
    run("pcb", "export", "gerbers", "--layers", layers, "--subtract-soldermask", "--no-x2", "--no-netlist",
        "-o", str(g) + "/", PCB)
    run("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm",
        "--generate-map", "--map-format", "gerberx2", "-o", str(g) + "/", PCB)
    z = OUT / "scan-controller-gerbers.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(g.iterdir()):
            zf.write(f, f.name)
    print("gerbers:", len(list(g.iterdir())), "files ->", z.name, z.stat().st_size, "bytes")


def jlc_bom_cpl():
    """JLCPCB's BOM (Comment, Designator, Footprint, LCSC Part #) and CPL (Designator, Mid X, Mid Y, Layer, Rotation).
    Mid X and Mid Y are in the Gerbers' frame (check_cpl_gerbers.py checks this from the Gerbers). LCSC numbers come
    from design.py, or from out/jlc_parts.json (resolved live from JLC's parts API) where design.py
    leaves them blank.

    Placement: out/jlc_footprint_check/result.json (jlc_footprint_check.py) lays JLC's own library footprint for each
    part's LCSC number over the KiCad pads and finds the rotation and origin offset that land it. A part whose fit is
    unambiguous gets that rotation, and its Mid X/Mid Y move to JLC's origin (see jlc_fit()). Every other part keeps
    its KiCad orientation and origin and is listed to check in JLC's placement preview. (Until 2026-12-21 this looked
    up out/jlc_rotations.json, kicad-jlcpcb-tools' unverified pattern table, under the wrong key, so no correction was
    ever applied: every CPL row carried the KiCad orientation and origin.)"""
    resolved = {}
    jp = OUT / "jlc_parts.json"
    if jp.exists():
        raw = json.loads(jp.read_text())
        # jlc_parts.py writes {"meta", "refs": {ref: {"lcsc": ...}}, "lines", "flags"}; older drafts used "parts"
        for ref, v in (raw.get("refs", raw.get("parts", raw)) if isinstance(raw, dict) else {}).items():
            if isinstance(v, dict) and v.get("lcsc"):
                resolved[ref] = v["lcsc"]
            elif isinstance(v, str):
                resolved[ref] = v
    fits = {}
    jf = OUT / "jlc_footprint_check" / "result.json"
    if jf.exists():
        fits = {ref: jlc_fit(v) for ref, v in json.loads(jf.read_text()).get("parts", {}).items()}
        fits = {ref: f for ref, f in fits.items() if f}

    board = pcbnew.LoadBoard(str(PCB))
    assembled = [p for p in D.PARTS if not p.dnp and not p.ref.startswith(("TP", "MH"))]
    lines = {}
    for p in assembled:
        lc = p.lcsc or resolved.get(p.ref, "")
        key = (p.value, p.footprint.split(":")[1], lc)
        lines.setdefault(key, []).append(p.ref)
    j = OUT / "jlc"
    j.mkdir(parents=True, exist_ok=True)
    nat = lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))  # noqa: E731
    with open(j / "scan-controller-bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (val, fp, lc), refs in sorted(lines.items(), key=lambda kv: nat(sorted(kv[1], key=nat)[0])):
            w.writerow([val, ",".join(sorted(refs, key=nat)), fp, lc])
    missing = sorted({r for (v, fp, lc), refs in lines.items() if not lc for r in refs}, key=nat)
    with open(j / "scan-controller-cpl.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for p in sorted(assembled, key=lambda q: nat(q.ref)):
            fp = board.FindFootprintByReference(p.ref)
            pos = fp.GetPosition()
            r, dx, dy = fits.get(p.ref, (fp.GetOrientationDegrees(), 0.0, 0.0))
            # The CPL must be in the Gerbers' frame. gerbers() plots from KiCad's own origin (no drill/place origin),
            # which is the board's top-left corner here, with +y up: Gerber y = -KiCad y, so the outline spans y -100
            # to 0. Until 2026-12-22 this wrote BOARD_H - y (from the lower-left corner), 100 mm above the pads.
            x = pcbnew.ToMM(pos.x) + dx
            y = -(pcbnew.ToMM(pos.y) + dy)
            w.writerow([p.ref, f"{x:.3f}mm", f"{y:.3f}mm", "Top", f"{r % 360:.0f}"])
    unfit = sorted((q.ref for q in assembled if q.ref not in fits), key=nat)
    print(f"JLC BOM: {len(lines)} lines, {len(assembled)} placements; no LCSC number yet: {missing}")
    print(f"CPL: {len(assembled) - len(unfit)} placements fitted to JLC's footprints; KiCad's kept for {unfit}")
    return missing


def jlc_fit(v):
    """(JLC rotation, dx, dy) for a part whose JLC footprint lands unambiguously on the KiCad pads, else None.

    dx, dy (mm, KiCad frame) move the CPL point from KiCad's footprint origin to JLC's. A symmetric part (two-pin
    passives and headers) fits equally well at two turns: keep KiCad's orientation if it is one of them, else take the
    check's best, which puts JLC's pin 1 on KiCad's pad 1. Left out, so they keep KiCad's orientation and origin and are checked in JLC's preview: parts with no
    JLC footprint data; polar parts whose polarity the check could not tie to pin names; fits worse than 0.5 mm; and
    fits less than 0.5 mm better than the next (non-equivalent) turn."""
    rot = v.get("best_jlc_rotation")
    if rot is None or any("polarity not verifiable" in f for f in v.get("flags", [])):
        return None
    if v.get("residual_mm", 9.0) > 0.5 or v.get("margin_to_next_rotation_mm", 0.0) < 0.5:
        return None
    tied = v.get("tied_rotations") or []
    k = (v.get("kicad_orientation") or 0.0) % 360
    if tied and any(abs((t - k + 180) % 360 - 180) < 0.5 for t in tied):
        rot = k  # KiCad's own turn is one of the equivalent ones: keep it
    dx, dy = v.get("offset_mm") or (0.0, 0.0)
    return float(rot), float(dx), float(dy)


def step():
    s = OUT / "scan-controller.step"
    run("pcb", "export", "step", "--subst-models", "--no-dnp", "--include-pads", "--min-distance", "0.01mm",
        "-f", "-o", s, PCB, timeout=1500)
    print("STEP:", s.stat().st_size, "bytes")


def renders():
    REN.mkdir(exist_ok=True)
    jobs = [
        ("hero-iso", dict(side="top", rotate="-40,0,-28", zoom="0.95", quality="high", floor=True, perspective=True)),
        ("top", dict(side="top", quality="high")),
        ("bottom", dict(side="bottom", quality="high")),
        ("front-edge", dict(side="front", zoom="1.6", quality="high")),
    ]
    # per-block close-ups: pan to the block's center. kicad-cli 9.0.8's --pan moves the board, not the camera, and one
    # unit is about 12.4 mm on this board (found by test renders, 2026-12-17): x is negated, y is not
    blocks = {"head": (36.0, 72.0, 2.2), "laser": (94.0, 72.0, 3.0), "field": (128.5, 70.0, 3.6),
              "logic": (75.0, 22.0, 1.9), "power": (150.0, 55.0, 2.6), "barrier": (70.0, 50.0, 2.4),
              "permit": (94.2, 37.7, 2.6)}
    for name, (bx, by, z) in blocks.items():
        jobs.append((f"block-{name}", dict(side="top", zoom=str(z), quality="high",
                                           pan=f"{-(bx - D.BOARD_W / 2) / 12.4:.2f},{(by - D.BOARD_H / 2) / 12.4:.2f},0")))
    only = set(sys.argv[2:]) if len(sys.argv) > 2 and sys.argv[1] == "renders" else None
    for name, o in jobs:
        if only and name not in only:
            continue
        args = ["pcb", "render", "-w", "1920", "-h", "1080", "--background", "opaque", "--side", o["side"],
                "--quality", o.get("quality", "basic"), "-o", REN / f"{name}.png"]
        for k in ("rotate", "zoom", "pan"):
            if k in o:
                args += [f"--{k}", o[k]]
        if o.get("floor"):
            args.append("--floor")
        if o.get("perspective"):
            args.append("--perspective")
        run(*args, PCB, timeout=900)
        print("render:", name)


def board_spec():
    """The board as the simulations and the enclosure need it: outline, holes, barriers, connectors, every part."""
    board = pcbnew.LoadBoard(str(PCB))
    parts = []
    for p in D.PARTS:
        fp = board.FindFootprintByReference(p.ref)
        bb = fp.GetCourtyard(pcbnew.F_Cu).BBox() if fp.GetCourtyard(pcbnew.F_Cu).OutlineCount() else \
            fp.GetBoundingBox(False, False)
        x0, y0, x1, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
        parts.append(dict(ref=p.ref, value=p.value, domain=p.domain, block=p.block, dnp=p.dnp,
                          x=round(pcbnew.ToMM(fp.GetPosition().x), 3), y=round(pcbnew.ToMM(fp.GetPosition().y), 3),
                          rot=fp.GetOrientationDegrees(), bbox=[round(v, 2) for v in (x0, y0, x1, y1)],
                          w=round(x1 - x0, 2), h=round(y1 - y0, 2)))
    tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    spec = dict(
        note="Generated by kicad/export.py from scan-controller.kicad_pcb. KiCad frame: mm, origin top-left, +y down; "
             "the field-connector edge is y = BOARD_H.",
        board=dict(w=D.BOARD_W, h=D.BOARD_H, thickness=1.6, layers=4, stackup="JLC04161H-7628",
                   notch=D.NOTCH, holes=[dict(x=x, y=y, d=3.2, ref=f"MH{i + 1}") for i, (x, y) in enumerate(D.HOLES)]),
        barriers=dict(horizontal_y=D.BAR_H, half_width=D.BAR_HW, vertical_x=D.BAR_X),
        domains={k: dict(ground=v[0], rects=v[1]) for k, v in D.DOMAINS.items()},
        connectors={r: next(q for q in parts if q["ref"] == r) for r in ("J1", "J2", "J3", "J4", "A1")},
        routing=dict(tracks=len(tracks), vias=len(vias),
                     track_length_mm=round(sum(pcbnew.ToMM(t.GetLength()) for t in tracks), 1)),
        parts=parts,
    )
    SPEC.write_text(json.dumps(spec, indent=1) + "\n")
    print("board_spec.json:", len(parts), "parts;", spec["routing"])


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    what = sys.argv[1:] or ["drc", "gerbers", "jlc", "spec", "renders", "step"]
    if what[0] == "renders":  # python3 export.py renders [name ...]: the names pick renders, not steps
        what = ["renders"]
    for w in what:
        {"drc": drc, "gerbers": gerbers, "jlc": jlc_bom_cpl, "spec": board_spec, "renders": renders,
         "step": step}[w]()
