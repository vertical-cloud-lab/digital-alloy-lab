"""Fabrication and documentation outputs for the scan controller board (issue 551), all from scan-controller.kicad_pcb.

    python3 export.py            # DRC, Gerbers + drill (zip), JLC BOM + CPL, STEP, renders, ../design/board_spec.json
    python3 export.py renders    # just the 3D renders (or: renders top block-permit)
    python3 export.py check      # run the order checks on the files already in ./out; write nothing but the record
    python3 export.py gerbers jlc --dest /tmp/x     # write the order files somewhere else (a dry run)
    python3 export.py ... --override CHECK="reason"  # let one failing check through, with a reason (also: overrides.json)

Writes into ./out and ./renders. kicad-cli does the work; this script only orders it and reshapes the BOM and CPL into
JLCPCB's formats.

The order gate (added 2026-12-25, issue 551). The Gerbers, the BOM and the CPL are what JLCPCB receives, so they are
first written to a temporary folder and checked there (assembly_checks.py: KiCad DRC with the custom rules, vias in
SMD pads, JLC's real part bodies against our courtyards, paste, mask, spacing, edges). They are copied into ./out only
if every check passes, or a failing check has an override that names it and gives a reason. Overrides live in
order-overrides.json (reviewed in git) or come from --override; an override can pin max_count, so a new instance of
the same problem still fails. The record of every check and override is saved next to the files, in
out/jlc/ORDER-CHECKS.md and out/jlc/order-checks.json. JLCPCB paused this board's assembly on 2026-12-24 for vias in
SMD pads that KiCad's default DRC allows; the gate exists so that a hold like that is found here first.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design as D  # noqa: E402

PCB = HERE / "scan-controller.kicad_pcb"
OUT = HERE / "out"
REN = HERE / "renders"
SPEC = HERE.parents[1] / "design" / "board_spec.json"      # rev A's file. Round 6 must not write it: make_order.sh has no "spec"
# step. export.py with no step named, or with "spec", would overwrite it (checks/run_checks.sh runs that in scratch only)
OVERRIDES = HERE / "order-overrides.json"
ORDER_STEPS = ("gerbers", "jlc")          # the steps that write files JLCPCB receives
ZIP = "scan-controller-gerbers.zip"
BOM = "scan-controller-bom.csv"
CPL = "scan-controller-cpl.csv"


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


def gerbers(dest=OUT):
    g = dest / "gerbers"
    if g.exists():
        shutil.rmtree(g)
    g.mkdir(parents=True)
    layers = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
    run("pcb", "export", "gerbers", "--layers", layers, "--subtract-soldermask", "--no-x2", "--no-netlist",
        "-o", str(g) + "/", PCB)
    run("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm",
        "--generate-map", "--map-format", "gerberx2", "-o", str(g) + "/", PCB)
    z = dest / ZIP
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(g.iterdir()):
            zf.write(f, f.name)
    print("gerbers:", len(list(g.iterdir())), "files ->", z.name, z.stat().st_size, "bytes")


def jlc_bom_cpl(dest=OUT):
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
    j = dest / "jlc"
    j.mkdir(parents=True, exist_ok=True)
    nat = lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))  # noqa: E731
    with open(j / BOM, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (val, fp, lc), refs in sorted(lines.items(), key=lambda kv: nat(sorted(kv[1], key=nat)[0])):
            w.writerow([val, ",".join(sorted(refs, key=nat)), fp, lc])
    missing = sorted({r for (v, fp, lc), refs in lines.items() if not lc for r in refs}, key=nat)
    with open(j / CPL, "w", newline="") as f:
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


def renders(names=None):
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
    only = set(names) if names else None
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


# ------------------------------------------------------------------------------------------------
# the order gate
# ------------------------------------------------------------------------------------------------
def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def load_overrides(cli=()):
    """{check: override} from order-overrides.json and --override CHECK=REASON.

    Each override must name a check and give a reason (20 characters or more). Optional: by, date and max_count; with
    max_count, the override covers the check only while its count stays at or below it."""
    items = []
    if OVERRIDES.exists():
        for o in json.loads(OVERRIDES.read_text()).get("overrides", []):
            items.append(dict(o, source=OVERRIDES.name))
    for arg in cli:
        check, _, reason = arg.partition("=")
        items.append(dict(check=check.strip(), reason=reason.strip(), source="--override"))
    out = {}
    for o in items:
        if not str(o.get("check", "")).strip() or len(str(o.get("reason", "")).strip()) < 20:
            raise SystemExit(f"order gate: an override must name the check and give a reason (20+ characters): {o}")
        if o["check"] in out:
            raise SystemExit(f"order gate: two overrides for {o['check']}")
        out[o["check"]] = o
    return out


def gate(bom, cpl, overrides):
    """Run every order check on the board and these BOM and CPL. Returns (results, rows, blocked)."""
    import assembly_checks as A  # noqa: E402  (kept local: only the order steps need it)
    results = A.run_all(PCB, bom, cpl, out_dir=OUT / "assembly_checks")
    known = {r["check"] for r in results}
    unknown = sorted(set(overrides) - known)
    if unknown:
        raise SystemExit(f"order gate: override for an unknown check {unknown}; the checks are {sorted(known)}")
    rows, blocked = [], []
    for r in results:
        o = overrides.get(r["check"])
        if r["status"] != "fail":
            state = r["status"] + (" (override not needed)" if o else "")
        elif o and o.get("max_count") is not None and r.get("count", 0) > int(o["max_count"]):
            state = f"FAIL: count {r.get('count')} is over the override's max_count {o['max_count']}"
            blocked.append(r)
        elif o:
            state = "fail, overridden"
        else:
            state = "FAIL"
            blocked.append(r)
        rows.append(dict(check=r["check"], status=r["status"], count=r.get("count"), state=state,
                         summary=r.get("summary", ""), threshold=r.get("threshold", ""), override=o))
    return results, rows, blocked


def write_record(where, rows, blocked, files, wrote):
    """The gate's record, saved next to the order files: order-checks.json and ORDER-CHECKS.md."""
    where.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    used = [r for r in rows if r["override"] and r["state"].startswith("fail, overridden")]
    rec = dict(generated_utc=now, board=PCB.name, board_sha256=sha256(PCB), wrote_order_files=wrote,
               passed=not blocked, checks=rows, overrides_used=[dict(r["override"], count_now=r["count"]) for r in used],
               files={pathlib.Path(f).name: sha256(f) for f in files if pathlib.Path(f).exists()})
    (where / "order-checks.json").write_text(json.dumps(rec, indent=1) + "\n")
    md = [f"# Order checks: {PCB.name}", "",
          f"Written by `kicad/export.py` at {now}. Board sha256 `{rec['board_sha256'][:12]}…`. "
          + ("**Passed:** every check passed or has an override with a reason." if not blocked else
             "**Refused:** at least one check failed with no override, so no order files were written."), "",
          "| Check | Result | Count | What it found |", "|---|---|---|---|"]
    for r in rows:
        md.append(f"| `{r['check']}` | {r['state']} | {r['count']} | {r['summary']} |")
    if used:
        md += ["", "## Overrides", ""]
        for r in used:
            o = r["override"]
            extra = ", ".join(f"{k} {o[k]}" for k in ("by", "date", "max_count") if o.get(k) is not None)
            md.append(f"- **`{r['check']}`** (count {r['count']}; {extra}; from {o['source']}): {o['reason']}")
    md += ["", "## Files", ""] + [f"- `{n}`: sha256 `{h}`" for n, h in rec["files"].items()]
    (where / "ORDER-CHECKS.md").write_text("\n".join(md) + "\n")
    return where / "ORDER-CHECKS.md"


def report(rows, blocked):
    for r in rows:
        print(f"  {r['check']:<22} {r['state']:<40} {r['count']}")
    if blocked:
        print("order gate: REFUSED. Fix these, or add an override that names the check and gives a reason "
              f"({OVERRIDES.name} or --override CHECK=\"reason\"):")
        for r in blocked:
            print(f"  - {r['check']}: {r.get('summary', '')}")


def order(steps, dest, overrides):
    """Write the order files through the gate: stage them, check them, then copy them into dest."""
    stage = pathlib.Path(tempfile.mkdtemp(prefix="scan-controller-order-"))
    if "gerbers" in steps:
        gerbers(stage)
    if "jlc" in steps:
        jlc_bom_cpl(stage)
    src = lambda name: (stage if (name == BOM or name == CPL) and "jlc" in steps else dest) / "jlc" / name  # noqa: E731
    results, rows, blocked = gate(src(BOM), src(CPL), overrides)
    report(rows, blocked)
    if blocked:
        write_record(stage / "jlc", rows, blocked, [], wrote=False)
        print(f"order gate: no order files written to {dest} (the refused set is in {stage})")
        raise SystemExit(2)
    if "gerbers" in steps:
        if (dest / "gerbers").exists():
            shutil.rmtree(dest / "gerbers")
        shutil.copytree(stage / "gerbers", dest / "gerbers")
        shutil.copy2(stage / ZIP, dest / ZIP)
    if "jlc" in steps:
        (dest / "jlc").mkdir(parents=True, exist_ok=True)
        for name in (BOM, CPL):
            shutil.copy2(stage / "jlc" / name, dest / "jlc" / name)
    files = [dest / ZIP, dest / "jlc" / BOM, dest / "jlc" / CPL]
    print("order gate: passed; record:", write_record(dest / "jlc", rows, blocked, files, wrote=True))
    shutil.rmtree(stage)


def check_only(dest, overrides):
    """Run the gate on the order files already in dest and write the record next to them. Writes no order files."""
    bom, cpl = dest / "jlc" / BOM, dest / "jlc" / CPL
    results, rows, blocked = gate(bom, cpl, overrides)
    report(rows, blocked)
    rec = write_record(dest / "jlc", rows, blocked, [dest / ZIP, bom, cpl], wrote=False)
    print("record:", rec)
    if blocked:
        raise SystemExit(2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Scan controller outputs; the order files go through the order gate.")
    ap.add_argument("steps", nargs="*", help="drc gerbers jlc spec renders step check (default: all but check); "
                                            "'renders NAME ...' picks renders")
    ap.add_argument("--override", action="append", default=[], metavar='CHECK="reason"',
                    help="let one failing order check through; the reason is saved next to the files")
    ap.add_argument("--dest", default=None, help="write the order files (and the record) here instead of ./out")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    steps = a.steps or ["drc", "gerbers", "jlc", "spec", "renders", "step"]
    dest = pathlib.Path(a.dest).resolve() if a.dest else OUT
    if steps[0] == "renders":  # python3 export.py renders [name ...]: the names pick renders, not steps
        renders(steps[1:])
        raise SystemExit(0)
    ovr = load_overrides(a.override)
    if "check" in steps:
        check_only(dest, ovr)
        raise SystemExit(0)
    unknown = set(steps) - {"drc", "gerbers", "jlc", "spec", "renders", "step"}
    if unknown:
        raise SystemExit(f"unknown step(s) {sorted(unknown)}")
    done = False
    for w in steps:
        if w in ORDER_STEPS:
            if not done:
                order([s for s in steps if s in ORDER_STEPS], dest, ovr)
                done = True
            continue
        {"drc": drc, "spec": board_spec, "renders": renders, "step": step}[w]()
