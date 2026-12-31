"""PROCEDURE.md from procedure.yaml and out/check.json (version 4 of the fast-track video, #363)."""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def esc(s):
    return str(s or "").replace("|", "/").replace("\n", " ")


def main():
    doc = yaml.safe_load(open(HERE / "procedure.yaml"))
    steps = doc["steps"]
    chk = json.load(open(HERE / "out" / "check.json"))
    F = chk["findings"]
    edison = HERE / "out" / "edison_fixes.md"
    md = ["# Desktop LPBF fast track: the assembly procedure, S1 to FT-1V", "",
          "For [issue #363](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363), version 4 of the "
          "progression video. This file is generated: [`procedure.yaml`](procedure.yaml) is the machine-readable list "
          "(every step with its prerequisites, support, tool, fasteners and source), made by "
          "[`procedure4.py`](procedure4.py) from the merged model on `claude/desktop-lpbf-fast-track` "
          f"(model hash `{doc['meta']['model']}`), and the animation is generated from the yaml.", "",
          "**How the order is made.** Each stage's new parts (from `cad/ft_model.py`, with every compound split into "
          "the pieces a person handles: each extrusion, bracket, screw, T-nut and washer) are placed by section in a "
          "real build order (unpack and stage, frame, square and level, bench, optics, box, electrical, gas, cables "
          "last). Within a section a part goes in after what it rests on or bolts to, found from the geometry "
          "(python-fcl: parts within 1 mm are in contact). A fastener goes in as soon as every part it joins is in. "
          "A T-nut goes in just before the part whose screws thread into it. A cable, hose or tube goes in after the "
          "parts at both its ends. Subassemblies (the brace pivots, the cabinet's back panel, the head plate, the "
          "window stack, the cassette, the gas panel, the cylinder stand, the piston module, the hopper, the T3 bed, "
          "the cube) are built on the assembly table part by part, then carried to the machine as one.", "",
          "**The check** ([`check_procedure.py`](check_procedure.py), output [`out/check.md`](out/check.md)) fails the "
          "render if a step comes before a prerequisite, if a unit is placed twice or never, if a cable or tube goes "
          "in before either end, or if a hex key's axis (120 mm out from a screw's head) is blocked by a part already "
          "in place. A part blocked by one kept from an earlier stage gets a take-off and refit pair of steps.", ""]
    gp = HERE / "out" / "gate.json"                    # the render gate's verdict (check_procedure.py)
    g = json.load(open(gp)) if gp.exists() else None
    if g:
        md += [f"**Render gate: {g['gate']}.** " + ", ".join(f"{k}: {v}" for k, v in g["hard"].items()) +
               ". Open items, which don't stop the render: " + ", ".join(f"{k}: {v}" for k, v in g["soft"].items()) +
               f" ({g['accepted_access']} blocked hex keys accepted with reasons in "
               "[`out/access_known.md`](out/access_known.md)).", ""]
    else:
        st = chk.get("ok")
        md += [f"**Check: {'PASS' if st else 'FAIL'}.** " + ", ".join(f"{k}: {len(v)}" for k, v in F.items()) + ".", ""]
    ren = [s for s in steps if s.get("v4_id")]
    if ren:                                            # fasteners/apply_procedure.py's RENUMBER
        md += [f"**Step IDs.** {' and '.join(sorted({s['stage'] for s in ren}))} are renumbered in their new order: the box "
               "and its mounting screws go on in S1, before the scan head, rather than in S2 (Dec 31). Each of the "
               f"{len(ren)} renumbered steps keeps its old ID as `v4_id` in `procedure.yaml`; the video's "
               "`out/timeline.json` and the every-step chapters cite those.", ""]
    # summary
    md += ["## Summary", "", "| Stage | Steps | Parts placed | Fasteners | T-nuts | Table builds | Removed | Lines laid |",
           "|---|---|---|---|---|---|---|---|"]
    for s_ in doc["meta"]["stages"]:
        ss = [s for s in steps if s["stage"] == s_]
        md.append(f"| {s_} | {len(ss)} | {sum(len(s['units']) for s in ss if s['kind'] in ('place', 'move', 'module-part'))} | "
                  f"{sum(s.get('fasteners', {}).get('count', 0) for s in ss if s['kind'] in ('fasten', 'module-fasten'))} | "
                  f"{sum(s.get('fasteners', {}).get('count', 0) for s in ss if s['kind'] == 'tnut')} | "
                  f"{sum(1 for s in ss if s['kind'] == 'module-start')} | {sum(len(s['units']) for s in ss if s['kind'] == 'remove')} | "
                  f"{sum(1 for s in ss if s['kind'] == 'lay')} |")
    # fasteners by type
    ft = collections.Counter()
    tools = {}
    for s in steps:
        f = s.get("fasteners")
        if f and s["kind"] in ("fasten", "module-fasten", "tnut"):
            ft[f["type"]] += f["count"]
            tools[f["type"]] = f["tool"]
    md += ["", "## Fasteners by type", "", "| Type | Count | Tool |", "|---|---|---|"]
    md += [f"| {esc(k)} | {v} | {esc(tools[k])} |" for k, v in ft.most_common()]
    if any(s.get("joint") for s in steps):
        md += ["", "Torques: from FT-1's fastener schedule ([`../../fasteners/`](../../fasteners/README.md), issue 485): "
               "each step's torque is labeled model (VDI 2230), source (the maker's value) or estimate, and ends with "
               "the torque tool that sets it (TD-1 to TD-4: Wera torque screwdrivers, 0.1 to 6 N·m; TW-1 and TW-2: "
               "click wrenches, 2.5 to 100 N·m; `fasteners.torque_tool` in `procedure.yaml`); the Swagelok fittings are 1-1/4 "
               "turns past finger-tight (Swagelok's tube fitter's manual) and the KF clamps hand-tight.", ""]
    else:
        md += ["", "Torques: none of the makers' pages read for this list gives a torque for these joints, so every "
               "fastener is marked \"snug (no torque given: estimate)\"; the Swagelok fittings are 1-1/4 turns past "
               "finger-tight (Swagelok's tube fitter's manual) and the KF clamps hand-tight.", ""]
    md += ["## Fastener counts against parts.csv", "", "| Row | Item | parts.csv | Model | Match |", "|---|---|---|---|---|"]
    md += [f"| {b['row']} | {esc(b['item'])} | {b['parts_csv'] if b['parts_csv'] is not None else 'not stated'} | "
           f"{b['model']} | {b['match'] if b['match'] is not None else '-'} |" for b in chk.get("bom", [])]
    if edison.exists():
        md += ["", edison.read_text()]
    md += ["", "## Open items from the check", ""]
    for k in ("access", "refit", "floats", "line_ends", "order", "twice", "never"):
        v = F.get(k, [])
        if v:
            md += [f"### {k} ({len(v)})", ""] + [f"- {esc(x)}" for x in v] + [""]
    # the steps
    md += ["## The steps", ""]
    for s_ in doc["meta"]["stages"]:
        md += [f"### {s_}", "", "| Step | Kind | What | Needs | Rests on / joins | Tool | Fasteners | Why / source |",
               "|---|---|---|---|---|---|---|---|"]
        for s in [x for x in steps if x["stage"] == s_]:
            f = s.get("fasteners") or {}
            fs = f"{f.get('count', '')} x {f.get('type', '')}; {f.get('torque', '')}" if f else ""
            if f.get("torque_tool"):
                # the tool ids; a nylon-insert nut's high drag can move the setting into the next tool (TD-2/TD-3)
                fs += "; " + "/".join(re.findall(r"\bT[DW]-\d\b", f["torque_tool"]))
            sup = "; ".join(re.sub(r"\s*\(.*$", "", x)[:40] for x in s.get("support", [])[:3])
            src = s.get("source", "") or f.get("source", "")
            url = s.get("url", "")
            src = f"[{esc(src)}]({url})" if url else esc(src)
            md.append(f"| {s['id']} | {s['kind']} | {esc(s['title'])[:110]} | {', '.join(s.get('prereq', [])[:4])} | "
                      f"{esc(sup)} | {esc(s.get('tool', ''))} | {esc(fs)} | {esc(s.get('what', ''))}: {esc(s.get('why', ''))}. {src} |")
        md.append("")
    from anim4_text import us_spelling                 # the model's labels in US spelling, as on screen
    (HERE / "PROCEDURE.md").write_text(us_spelling("\n".join(md) + "\n"))
    print("PROCEDURE.md:", len(md), "lines")


if __name__ == "__main__":
    main()
