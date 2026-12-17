#!/usr/bin/env python3
"""Put FT-1's fastener schedule (issue 485) into v4's assembly procedure, keeping every step's ID.

    python desktop-lpbf/fast-track/fasteners/apply_procedure.py           # rewrites ../video/v4/procedure.yaml
    python desktop-lpbf/fast-track/fasteners/apply_procedure.py --check   # writes nothing; exit 1 if it would change

It always starts from v4's procedure.yaml as committed at V4_REF (read with git), so it can be re-run after a change
to schedule.py. V4_REF is v4's own copy with PR 509's front-post feet steps (issue 493), the last edit another run
made to it. If another run has since edited procedure.yaml, it stops and names the steps that would change; --force
writes anyway. To take in such an edit, point V4_REF at its commit and re-run.

Why patch rather than regenerate: procedure4.py numbers its steps as it goes, and the assembly model has changed
since v4 was cut (its signature was 9b14865ba323; #408, #409, #426 and others have changed it since), so a fresh run
would renumber every step and break the every-step video's timeline and the chapter READMEs that cite steps by ID.
procedure4.py runs label() below before it writes, so a full regeneration keeps the torques and label fixes; the order
fixes and new steps are keyed to v4's step ids and would need mapping by hand.

What it does, from schedule.py's JOINTS:
  * sets the torque on every fastener step a joint matches (S1 to FT-1V), with the joint's ID;
  * fixes the labels the schedule names: the window stack's M3 flat heads (typed 'washer', tool 'hand'), the latches
    and rivets (typed 'nut', 'wrench'), the hinge screws ('M?'), the 16 brace pivot screws (all typed M8), the T-nuts
    by where they sit (13129 or 13117; 13049 or 13025), the bracket screws' lengths, the box screws' and banjos'
    counts;
  * fixes the order where v4 drives a screw before the part it goes into (MOVES below);
  * adds a step for each joint v4 doesn't have (#409's B2 brackets' post legs, B3, B4, B8, B9, B10, C6b; the screws
    of the parts that float in the model; the cassette's, stages' and ports' screws). New steps get a letter after the
    step they follow (S1-181a), no model units ('drawn: false'), and the joint's ID.
B2's plates, M12 flat heads, plate-leg screws, T-nuts and through-bolts are PR 509's rewrite of v4's feet steps
(S1-031 to S1-041, S1-181, S1-182; issue 493): this script sets their torques and screw lengths only.
Every change is listed in out/procedure-changes.csv.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PROC = HERE.parent / "video" / "v4" / "procedure.yaml"

spec = importlib.util.spec_from_file_location("schedule", HERE / "schedule.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

# the last commit that wrote v4's procedure.yaml before this script: PR 509's B2 feet steps (issue 493, 2026-12-17);
# before it, 132be95b (PR 294's safety kit, 2026-12-13)
V4_REF = "c19d190c29d158d88dec07c286de63f75327f335"
LEAVE = set()   # step ids left alone (was S1-031, S1-181, S1-182 until PR 509 settled them)
# joints whose v4 type named the wrong part: their steps' 'what' changes too
WRONG_PART = {"WINDOW", "LATCH", "RIVET", "HINGE", "E4-PIVOT-M6", "E4-TNUT", "E4-PIVOT-TNUT", "E4-KNEE-TNUT", "V-KF",
              "V-WINDOW"}
ISO = {"button head": "ISO 7380", "socket head": "ISO 4762", "flat head": "ISO 10642"}
# (steps to move, in order) -> after which step; prereqs to drop (artifacts of v4's support guess) and to add
MOVES = [
    (["S1-285"], "S1-283", {}, {},
     "the SM1L15 goes into the cube's top port before the ST1XY-S closes it (its Ø26.4 bore won't pass the tube)"),
    (["S2-009", "S2-010", "S2-011", "S2-012"], "S2-033", {}, {"S2-009": ["S2-033"], "S2-011": ["S2-033"]},
     "the box mounting screws go through the box's back: after the box is placed"),
    (["S2-008", "S2-013"], "S2-031", {"S2-022": ["S2-008"]}, {"S2-008": ["S2-022"]},
     "the holder hangs from the inner clamp ring (MK-02c) on 4 x M4: after the ring and the window stack"),
    (["FT-0-040", "FT-0-041"], "FT-0-048", {"FT-0-045": ["FT-0-040"], "FT-0-048": ["FT-0-040"]},
     {"FT-0-040": ["FT-0-048"]}, "the lead terminal bracket screws into the gland plate's taps: after the plate"),
    (["FT-0-067"], "FT-0-069", {"FT-0-069": ["FT-0-067"]}, {"FT-0-067": ["FT-0-069"]},
     "the LED threads onto the SM1T2 coupler: after the coupler"),
    (["FT-0-073"], "FT-0-074", {"FT-0-074": ["FT-0-073"]}, {"FT-0-073": ["FT-0-074"]},
     "the LED threads onto the SM1T2 coupler: after the coupler"),
    (["FT-1V-259"], "FT-1V-261", {"FT-1V-261": ["FT-1V-259"]}, {"FT-1V-259": ["FT-1V-261"]},
     "the LED threads onto the SM1T2 coupler: after the coupler (as in FT-0)"),
    (["FT-1V-266"], "FT-1V-267", {"FT-1V-267": ["FT-1V-266"]}, {"FT-1V-266": ["FT-1V-267"]},
     "the LED threads onto the SM1T2 coupler: after the coupler (as in FT-0)"),
    (["FT-1-031"], "FT-1-040", {}, {"FT-1-031": ["FT-1-040"]},
     "the bracket plate's screws go into the base rails' T-nuts: after the module is on the machine"),
]


def norm_type(t):
    """Write a metric screw as v4 does, so the counts by type don't split: 'M6 x 12 button head, 18-8' and
    'M12 x 35 flat head, 18-8 (ISO 10642)' become 'M6 x 12 button head (ISO 7380), 18-8' and
    'M12 x 35 flat head (ISO 10642), 18-8'. Types naming two screws are left as they are."""
    m = re.match(r"^(M\d+(?:\.\d)? x \d+(?:\.\d)?) (button head|socket head|flat head)\b(.*)$", t)
    if not m or " and " in m.group(3):
        return t
    iso = "(%s)" % ISO[m.group(2)]
    rest = m.group(3).replace(" " + iso, "").replace(iso, "")
    return "%s %s %s%s" % (m.group(1), m.group(2), iso, rest)


def short(t):
    """'M3 x 20 flat head (ISO 10642), 18-8' -> 'M3 x 20 flat head'"""
    return re.split(r" \(|, ", t, maxsplit=1)[0]


def label(st, note=None, leave=LEAVE):
    """Torque, torque tool, joint id and label fixes on every fastener step a joint in schedule.py matches.

    Works on any procedure procedure4.py writes, not only v4's: it matches steps by device, type and support, not
    by id. procedure4.py calls it with leave=() before it writes procedure.yaml."""
    if note is None:
        def note(*a):
            pass

    # torques and labels
    for s in st:
        f = s.get("fasteners")
        if not f or s["id"] in leave:
            continue
        hits = [j for j in S.JOINTS for p in j["proc"] if S.matches(p, s)]
        if not hits:
            continue
        j = hits[0]
        if j["leave"]:
            continue
        t = S.torque_text(j["cid"])
        if f.get("torque", "") != t:
            note(s["id"], "torque", f.get("torque", ""), t, j["jid"])
            f["torque"] = t
        tool = S.tool_for(S.C[j["cid"]]["T"])
        if tool:
            f["torque_tool"] = tool
        for sup, fx in j["fix"]:
            if sup and not any(re.search(sup, x) for x in s.get("support", [])):
                continue
            fx = {k: (norm_type(v) if k == "type" else v) for k, v in fx.items()}
            for k, v in fx.items():
                if f.get(k) != v:
                    note(s["id"], k, f.get(k, ""), v, j["jid"])
                    f[k] = v
            if "tool" in fx:
                s["tool"] = fx["tool"]
            if "type" in fx:
                if j["jid"] in WRONG_PART:
                    s["what"] = fx["type"]
                m = re.match(r"^\d+ x [^:]+: (.*)$", s["title"])
                if m:
                    nt = "%d x %s: %s" % (f["count"], short(fx["type"]), m.group(1))
                    note(s["id"], "title", s["title"], nt, j["jid"])
                    s["title"] = nt
            break
        s["joint"] = j["jid"]

    # the frame's T-nut steps carry no support, so a T-nut is in a 45 post (13129) when the bracket screw it
    # feeds is an M6 x 16 into a post
    feeds = {}
    for s in st:
        for p in s.get("prereq", []):
            feeds.setdefault(p, []).append(s)
    for s in st:
        if s.get("joint") != "E4-TNUT" or s["fasteners"]["type"] == S.T13129[0]:
            continue
        if any(d.get("joint") == "E4-BRK" and "x 16" in d["fasteners"]["type"] for d in feeds.get(s["id"], [])):
            f = s["fasteners"]
            note(s["id"], "type", f["type"], S.T13129[0], "E4-TNUT")
            f["type"], f["source"], s["what"] = S.T13129[0], S.T13129[1], S.T13129[0]
    return st


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if procedure.yaml would change")
    ap.add_argument("--force", action="store_true", help="write even if procedure.yaml has edits of its own")
    a = ap.parse_args(argv)
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True,
                          check=True).stdout.strip()
    rel = PROC.relative_to(root).as_posix()
    v4 = subprocess.run(["git", "show", "%s:%s" % (V4_REF, rel)], cwd=root, capture_output=True, text=True,
                        check=True).stdout
    text = PROC.read_text()
    doc = yaml.safe_load(v4)
    st = doc["steps"]
    log = []

    def note(sid, what, before, after, jid=""):
        log.append(dict(step=sid, change=what, before=before, after=after, joint=jid))

    # 1. torques and labels on v4's own fastener steps
    label(st, note)

    # 2. order fixes
    def pos(sid):
        return next(i for i, s in enumerate(st) if s["id"] == sid)

    for ids, after, drop, add, why in MOVES:
        blk = [st[pos(i)] for i in ids]
        for b in blk:
            st.pop(pos(b["id"]))
        k = pos(after) + 1
        st[k:k] = blk
        for b in blk:
            note(b["id"], "moved", "", "after %s: %s" % (after, why))
        for sid, ps in drop.items():
            s = st[pos(sid)]
            s["prereq"] = [p for p in s.get("prereq", []) if p not in ps]
            note(sid, "prereq dropped", " ".join(ps), "v4 guessed it rested on it")
        for sid, ps in add.items():
            s = st[pos(sid)]
            s["prereq"] = list(dict.fromkeys(s.get("prereq", []) + ps))
            note(sid, "prereq added", "", " ".join(ps))
        if "FT-1-031" in ids:
            st[pos("FT-1-031")]["kind"] = "fasten"

    # 3. new steps
    used = {}
    for j in S.JOINTS:
        c = S.C[j["cid"]]
        for n in j["new"]:
            anc = st[pos(n["after"])]
            used[n["after"]] = used.get(n["after"], 0) + 1
            sid = "%s%s" % (n["after"], "abcdefghijklmnopqrstuvwxyz"[used[n["after"]] - 1])
            new = dict(kind="module-fasten" if anc["kind"].startswith("module") else "fasten",
                       section=n.get("section") or anc["section"], title=n["title"], units=[], device=j["area"], tool=j["drive"],
                       fasteners=dict(type=norm_type(j["screw"]) if j["screw"] not in ("", "-") else j["nut"], count=n["n"], tool=j["drive"], torque=S.torque_text(j["cid"]),
                                      source=c.get("url") or "fasteners/torques.csv " + j["cid"]),
                       prereq=[n["after"]], support=[], what=j["joint"],
                       why=n["why"] or "issue 485: the fastener schedule's joint %s" % j["jid"],
                       stage=anc["stage"], id=sid, drawn=False, joint=j["jid"])
            tool = S.tool_for(c["T"])
            if tool:
                new["fasteners"]["torque_tool"] = tool
            if j["washer"] not in ("", "-"):
                new["fasteners"]["washer"] = j["washer"]
            if j["nut"] not in ("", "-"):
                new["fasteners"]["into"] = j["nut"]
            # after the anchor and any steps already added after it
            k = pos(n["after"]) + 1
            while k < len(st) and st[k]["id"].startswith(n["after"]) and st[k]["id"] != n["after"]:
                k += 1
            st.insert(k, new)
            note(sid, "new step", "", n["title"], j["jid"])

    # 4. every prereq before its step
    seen, late = set(), []
    for s in st:
        late += ["%s needs %s" % (s["id"], p) for p in s.get("prereq", []) if p not in seen]
        seen.add(s["id"])
    ids = [s["id"] for s in st]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        sys.exit("duplicate step ids: %s" % dup)

    doc["meta"]["fasteners_by"] = "desktop-lpbf/fast-track/fasteners/apply_procedure.py (issue 485): torques, label " \
                                  "and order fixes, and new steps (ids with a letter, drawn: false) on v4's steps"
    out = yaml.safe_dump(doc, sort_keys=False, width=140, allow_unicode=True)
    rows = log + [dict(step=x.split()[0], change="prereq after its step", before="", after=x) for x in late]
    with open(HERE / "out" / "procedure-changes.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["step", "change", "before", "after", "joint"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    kinds = {}
    for r in log:
        kinds[r["change"]] = kinds.get(r["change"], 0) + 1
    print("steps %d (%d new); changes: %s" % (len(st), kinds.get("new step", 0), kinds))
    if late:
        print("prereqs that come after their step (v4's own, or left by a move):", len(late))
        for x in late[:20]:
            print("  ", x)
    if a.check:
        if out != text:
            print("procedure.yaml differs from what the schedule gives")
        return 1 if out != text else 0
    if text not in (v4, out) and not a.force:
        now = {s["id"]: s for s in yaml.safe_load(text)["steps"]}
        new = {s["id"]: s for s in st}
        diff = sorted(i for i in set(now) | set(new) if now.get(i) != new.get(i))
        sys.exit("procedure.yaml has changed since V4_REF in ways this script didn't make, or schedule.py has: "
                 "%d steps would change (%s). Re-run with --force to overwrite them." % (len(diff), ", ".join(diff[:12])))
    PROC.write_text(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
