#!/usr/bin/env python3
"""Run the placement check on open-source KiCad boards and tabulate the results.

    python3 -I run_oss.py [--clones /tmp/oss] [--rules rules/generic-only.json] [--tag generic] [--only SLUG ...] [--jobs 4]
                          [--checker PATH] [--out DIR] [--extra ARGS...]
    python3 -I run_oss.py --board COPY.kicad_pcb --name SLUG [--rules ...] [--tag ...] [--extra --unrouted ...]

Each board in BOARDS below is a file in a public repository, cloned beforehand into --clones (see README.md for the
clone commands). The board files are third-party data: they are read with KiCad's own loader and never executed, and
nothing from them is copied into this repository. For every board this writes out/<slug>-<tag>.md and .json (the
checker's own reports) and, for the whole set, out/summary-<tag>.md and .json (one row per board: repo URL, commit,
layers, number of checks, pass, fail). --checker runs another copy of placement_check.py (a patched one, to compare);
--board checks a single file, such as a planted-fault copy made by plant_fault.py; --extra passes the rest of the
command line to placement_check.py (--unrouted, --fail-on must, --fill-zones).

Boards saved by KiCad 10 (file format 20260206) do not load in KiCad 9; boards in KiCad 5 or older formats are left
out by choice (the brief was "KiCad 6 and later"). Both are listed in the summary with the reason.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "..", "scripts", "placement_check.py")

# slug, name, clone folder, board path in the clone, repository URL (or download URL for a zip)
BOARDS = [
    ("libresolar-bms-c1", "Libre Solar BMS C1", "libresolar-bms-c1", "kicad/bms-c1.kicad_pcb",
     "https://github.com/LibreSolar/bms-c1"),
    ("sparkfun-xrp-controller", "SparkFun XRP Controller", "sparkfun-xrp-controller",
     "Hardware/SparkFun_XRP_Controller.kicad_pcb", "https://github.com/sparkfun/SparkFun_XRP_Controller"),
    ("gsg-hackrf-one", "Great Scott Gadgets HackRF One", "gsg-hackrf", "hardware/hackrf-one/hackrf-one.kicad_pcb",
     "https://github.com/greatscottgadgets/hackrf"),
    ("gsg-cynthion", "Great Scott Gadgets Cynthion", "gsg-cynthion", "cynthion.kicad_pcb",
     "https://github.com/greatscottgadgets/cynthion-hardware"),
    ("glasgow-revC3", "Glasgow Interface Explorer revC3", "glasgow", "hardware/boards/glasgow/revC3/glasgow.kicad_pcb",
     "https://github.com/GlasgowEmbedded/glasgow"),
    ("glasgow-revD1", "Glasgow Interface Explorer revD1", "glasgow", "hardware/boards/glasgow/revD1/glasgow.kicad_pcb",
     "https://github.com/GlasgowEmbedded/glasgow"),
    ("moteus-x1", "mjbots moteus x1", "mjbots-moteus", "hw/x1/moteus_x1.kicad_pcb", "https://github.com/mjbots/moteus"),
    ("moteus-r5", "mjbots moteus (hw/r5)", "mjbots-moteus", "hw/r5/moteus_r5.kicad_pcb",
     "https://github.com/mjbots/moteus"),
    ("moteus-c1", "mjbots moteus c1", "mjbots-moteus", "hw/c1/moteus_c1.kicad_pcb", "https://github.com/mjbots/moteus"),
    ("moteus-mjuart", "mjbots mjuart", "mjbots-moteus", "hw/mjuart/mjuart.kicad_pcb", "https://github.com/mjbots/moteus"),
    ("moteus-aux2-hall", "mjbots aux2 hall sample", "mjbots-moteus",
     "docs/guides/images/aux2-hall-sample/aux2-hall-sample.kicad_pcb", "https://github.com/mjbots/moteus"),
    ("antmicro-jetson-nano-baseboard", "Antmicro Jetson Nano Baseboard", "antmicro-jetson-nano-baseboard",
     "jetson-nano-baseboard.kicad_pcb", "https://github.com/antmicro/jetson-nano-baseboard"),
    ("bitaxe-gamma", "Bitaxe Gamma", "bitaxe-gamma", "bitaxeGamma.kicad_pcb", "https://github.com/bitaxeorg/bitaxeGamma"),
    ("opulo-lumenpnp-mobo", "Opulo LumenPnP motherboard", "opulo-lumenpnp", "src/PCB/mobo/mobo.kicad_pcb",
     "https://github.com/opulo-inc/lumenpnp"),
    ("olimex-esp32-poe-M2", "Olimex ESP32-PoE rev M2", "olimex-esp32-poe",
     "HARDWARE/ESP32-PoE-hardware-revision-M2/ESP32-PoE_Rev_M2.kicad_pcb", "https://github.com/OLIMEX/ESP32-POE"),
    ("olimex-esp32-poe-iso-O", "Olimex ESP32-PoE-ISO rev O", "olimex-esp32-poe-iso",
     "HARDWARE/ESP32-PoE-ISO-Rev.O/ESP32-PoE-ISO_Rev_O.kicad_pcb", "https://github.com/OLIMEX/ESP32-POE-ISO"),
    ("olimex-esp32-evb-L", "Olimex ESP32-EVB rev L", "olimex-esp32-evb", "HARDWARE/REV-L/ESP32-EVB_Rev_L.kicad_pcb",
     "https://github.com/OLIMEX/ESP32-EVB"),
    ("rpi-rp2350a-minimal-2024", "Raspberry Pi RP2350A minimal (2024)", "rpi-rp2350-minimal-2024",
     "RP2350A/RP2350_60QFN_minimal.kicad_pcb",
     "https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip"),
    ("rpi-rp2350b-minimal-2024", "Raspberry Pi RP2350B minimal (2024)", "rpi-rp2350-minimal-2024",
     "RP2350B/RP2350_80QFN_minimal.kicad_pcb",
     "https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip"),
    ("rpi-rp2350a-minimal-R4", "Raspberry Pi RP2350A minimal R4-S1", "rpi-rp2350-minimal",
     "RPI-RP2350A-MINIMAL_R4-S1_public/RPI-RP2350A-MINIMAL_R4-S1.kicad_pcb",
     "https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip"),
    ("sparkfun-esp32-p4-poe", "SparkFun IoT RedBoard ESP32-P4 PoE", "sparkfun-iot-redboard-esp32-p4",
     "Hardware/PoE/SparkFun_IoT_RedBoard-ESP32-P4_PoE.kicad_pcb",
     "https://github.com/sparkfun/SparkFun_IoT_RedBoard-ESP32-P4"),
    ("prusa-buddy-mini", "Prusa MINI Buddy board 1.0.0", "prusa-buddy-mini", "rev.1.0.0/BUDDY_v1.0.0.kicad_pcb",
     "https://github.com/prusa3d/Buddy-board-MINI-PCB"),
    ("libresolar-mppt-2420-hc", "Libre Solar MPPT 2420 HC", "libresolar-mppt-2420-hc", "kicad/mppt-2420-hc.kicad_pcb",
     "https://github.com/LibreSolar/mppt-2420-hc"),
]

KICAD6, KICAD9 = 20211014, 20241229
_PCBNEW = threading.Lock()          # pcbnew is not thread-safe: one board at a time in this process


def file_version(path):
    head = open(path, "rb").read(600).decode("utf-8", "replace")
    m = re.search(r"\(version\s+(\d+)\)", head)
    return int(m.group(1)) if m else None


def source_id(clone):
    """The commit of a git clone, or the sha256 of the zip a board came in."""
    if os.path.isdir(os.path.join(clone, ".git")):
        r = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", clone, "rev-parse", "HEAD"], capture_output=True,
                           text=True)
        return r.stdout.strip()
    for z in sorted(os.listdir(clone)):
        if z == "Minimal-KiCAD.zip":
            return "zip sha256 " + hashlib.sha256(open(os.path.join(clone, z), "rb").read()).hexdigest()
    return "?"


def board_facts(path):
    """Copper layers, footprints, tracks, vias, as KiCad reads them (data only)."""
    import pcbnew
    kb = pcbnew.LoadBoard(path)
    if kb is None:
        return None
    cu = list(kb.GetEnabledLayers().CuStack())
    tracks = sum(1 for t in kb.GetTracks() if t.GetClass() != "PCB_VIA")
    vias = sum(1 for t in kb.GetTracks() if t.GetClass() == "PCB_VIA")
    return dict(layers=len(cu), footprints=len(kb.GetFootprints()), tracks=tracks, vias=vias,
                zones=sum(1 for z in kb.Zones() if not z.GetIsRuleArea()))


def run_one(row, clones, rules, tag, outdir, extra, check=CHECK):
    slug, name, folder, rel, url = row
    clone = os.path.join(clones, folder)
    path = os.path.join(clone, rel)
    rec = dict(slug=slug, name=name, repo=url, path=rel,
               source="planted copy" if url.startswith("local copy") else source_id(clone) if os.path.isdir(clone) else "not cloned")
    if not os.path.exists(path):
        rec.update(status="missing", note="file not found in the clone")
        return rec
    v = file_version(path)
    rec["format"] = v
    if v is None or v < KICAD6:
        rec.update(status="left out", note=f"KiCad 5 or older file format ({v}): outside the brief (KiCad 6 and later)")
        return rec
    if v > KICAD9:
        rec.update(status="not loadable", note=f"file format {v} (KiCad 10): KiCad 9's pcbnew cannot read it")
        return rec
    with _PCBNEW:
        facts = board_facts(path)
    if facts is None:
        rec.update(status="not loadable", note="pcbnew.LoadBoard returned None")
        return rec
    rec.update(facts)
    if facts["tracks"] < 20:
        rec.update(status="left out", note="not routed")
        return rec
    md = os.path.join(outdir, f"{slug}-{tag}.md")
    js = os.path.join(outdir, f"{slug}-{tag}.json")
    t0 = time.time()
    # -I: the board is untrusted data; never let its folder or the environment put code on the path
    p = subprocess.run([sys.executable, "-I", check, path, rules, "--md", md, "--json", js, "--quiet"] + extra,
                       capture_output=True, text=True, cwd="/tmp")
    rec["seconds"] = round(time.time() - t0, 1)
    rec["exit"] = p.returncode
    if not os.path.exists(js):
        rec.update(status="checker error", note=(p.stderr or p.stdout)[-400:])
        return rec
    res = json.load(open(js))
    # keep the reports free of local paths
    res["board"] = f"{url} @ {rec['source'][:12]} : {rel}"
    res["rules"] = os.path.relpath(rules, HERE)
    json.dump(res, open(js, "w"), indent=1)
    txt = open(md).read().replace(f"# Placement check: {os.path.basename(path)}",
                                  f"# Placement check: {name}\n\n`{rel}` from {url} at `{rec['source']}`")
    open(md, "w").write(txt)
    n = {s: sum(1 for r in res["results"] if r["status"] == s) for s in ("PASS", "FAIL", "ERROR", "SKIP", "INFO")}
    rec.update(status="checked", checks=len(res["results"]), gate=res["gate"], **{k.lower(): v for k, v in n.items()},
               failures=[dict(id=r["id"], level=r["level"], text=r["text"]) for r in res["results"]
                         if r["status"] in ("FAIL", "ERROR")])
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--clones", default="/tmp/oss")
    ap.add_argument("--rules", default=os.path.join(HERE, "rules", "generic-only.json"))
    ap.add_argument("--tag", default="generic")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--checker", default=CHECK, help="placement_check.py to run (default: the one in ../scripts)")
    ap.add_argument("--board", help="check this one file instead of the list (a planted-fault copy, say)")
    ap.add_argument("--name", default="", help="with --board: slug for the report files")
    ap.add_argument("--extra", nargs=argparse.REMAINDER, default=[], help="passed on to placement_check.py")
    a = ap.parse_args()
    if a.board:
        row = (a.name or os.path.splitext(os.path.basename(a.board))[0], a.name or os.path.basename(a.board),
               os.path.dirname(os.path.abspath(a.board)), os.path.basename(a.board), "local copy: " + os.path.basename(a.board))
        rec = run_one(row, "/", os.path.abspath(a.rules), a.tag, a.out, a.extra, a.checker)
        print(json.dumps({k: v for k, v in rec.items() if k != "source"}, indent=1))
        sys.exit(0 if rec.get("gate") == "passed" else 1)
    rows = [r for r in BOARDS if not a.only or r[0] in a.only]
    os.makedirs(a.out, exist_ok=True)
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        recs = list(ex.map(lambda r: run_one(r, a.clones, os.path.abspath(a.rules), a.tag, a.out, a.extra, a.checker), rows))
    if a.only:
        prev = os.path.join(a.out, f"summary-{a.tag}.json")
        if os.path.exists(prev):
            old = {r["slug"]: r for r in json.load(open(prev))}
            old.update({r["slug"]: r for r in recs})
            recs = [old[r[0]] for r in BOARDS if r[0] in old]
    json.dump(recs, open(os.path.join(a.out, f"summary-{a.tag}.json"), "w"), indent=1)
    lines = [f"# Placement check on open-source boards: `{os.path.basename(a.rules)}`", "",
             "| Board | Repository | Commit | Layers | Checks | Pass | Fail | Info | Gate |", "|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        src = r["source"][:12] if not r["source"].startswith("zip") else r["source"][:23] + "..."
        if r["status"] == "checked":
            lines.append(f"| {r['name']} | {r['repo']} | `{src}` | {r['layers']} | {r['checks']} | {r['pass']} | "
                         f"{r['fail'] + r['error']} | {r['info']} | {r['gate']} |")
        else:
            lines.append(f"| {r['name']} | {r['repo']} | `{src}` | {r.get('layers', '')} | | | | | {r['status']}: {r['note']} |")
    open(os.path.join(a.out, f"summary-{a.tag}.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    for r in recs:
        for f in r.get("failures", []):
            print(f"{r['slug']}: {f['level']} {f['id']}: {f['text']}")


if __name__ == "__main__":
    main()
