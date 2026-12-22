#!/usr/bin/env python3
"""What changed per chapter between v2 (YouTube OJ2m_4qL7kQ, storyboards at V2_REF) and v2.1 (issue 476).

    /tmp/venv312/bin/python v21_changes.py        # writes CHANGES-V21.md

v2.1 marks every beat it changed or added with "v21": "changed" or "new" (a blue badge on screen). This script lists,
for each chapter: beats, length (the rendered length once /tmp/es/out/chN.json matches, otherwise es.py's estimate
from the cached narration), gap banners, and every marked beat as "v2 id -> v2.1 id: heading". v2's beats are matched
to v2.1's in order, by heading, skipping the beats marked new; a v2 beat with no match is listed as removed. Each
chapter's own chN/CHANGES-V21.md, if it has one, follows its list.
"""
from __future__ import annotations

import difflib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import es  # noqa: E402

ROOT = HERE.parents[3]
V2_REF = "d725ef468a289dfeb5673907e1d909bdce0667c3"   # v2 as rendered and uploaded on Dec 18 (YouTube OJ2m_4qL7kQ)


def v2_story(n: int) -> dict | None:
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{V2_REF}:{es.REL}/ch{n}/storyboard.json"],
                       capture_output=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def est_seconds(story: dict) -> float:
    return sum(es.beat_plan(ROOT, b, need_audio=False)["dur"] for b in story["beats"])


def seconds21(n: int, story: dict) -> tuple[float, bool]:
    p = es.SCR / "out" / f"ch{n}.json"
    if p.exists():
        m = json.loads(p.read_text())
        if [b["id"] for b in m["beats"]] == [b["id"] for b in story["beats"]]:
            return m["seconds"], True
    return est_seconds(story), False


def match(old: list[dict], new: list[dict]) -> tuple[dict, list[dict]]:
    """v2.1 beat index -> v2 beat (for the beats not marked new), and the v2 beats left unmatched."""
    kept = [i for i, b in enumerate(new) if b.get("v21") != "new"]
    a = [b.get("heading", "") for b in old]
    bb = [new[i].get("heading", "") for i in kept]
    sm = difflib.SequenceMatcher(a=a, b=bb, autojunk=False)
    pair, removed = {}, []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or tag == "replace":
            k = min(i2 - i1, j2 - j1)
            for d in range(k):
                pair[kept[j1 + d]] = old[i1 + d]
            removed += old[i1 + k:i2]
        elif tag == "delete":
            removed += old[i1:i2]
    return pair, removed


def main():
    rows, blocks = [], []
    tot = {"b2": 0, "b21": 0, "ch": 0, "new": 0, "rm": 0, "s2": 0.0, "s21": 0.0}
    for n in range(0, 9):
        p = HERE / f"ch{n}" / "storyboard.json"
        if not p.exists():
            continue
        new = json.loads(p.read_text())
        old = v2_story(n) or {"beats": []}
        pair, removed = match(old["beats"], new["beats"])
        ch = [(i, b) for i, b in enumerate(new["beats"]) if b.get("v21") == "changed"]
        nw = [(i, b) for i, b in enumerate(new["beats"]) if b.get("v21") == "new"]
        g2 = sum(1 for b in old["beats"] if b.get("gap"))
        g21 = sum(1 for b in new["beats"] if b.get("gap"))
        s2 = est_seconds(old) if old["beats"] else 0.0
        s21, rendered = seconds21(n, new)
        name = new["title"] if n == 0 else f"{n}. {new['title']}"
        rows.append(f"| [{name}](ch{n}/STORYBOARD.md) | {len(old['beats'])} → {len(new['beats'])} | "
                    f"{s2 / 60:.1f} → {s21 / 60:.1f}{'' if rendered else ' (est.)'} | {g2} → {g21} | {len(ch)} | "
                    f"{len(nw)} | {len(removed)} |")
        for k, v in (("b2", len(old["beats"])), ("b21", len(new["beats"])), ("ch", len(ch)), ("new", len(nw)),
                     ("rm", len(removed)), ("s2", s2), ("s21", s21)):
            tot[k] += v
        gaps_old = {b["gap"] for b in old["beats"] if b.get("gap")}
        gaps_new = {b["gap"] for b in new["beats"] if b.get("gap")}
        blk = [f"## {name}", "",
               f"v2 → v2.1: {len(old['beats'])} → {len(new['beats'])} beats, {s2 / 60:.1f} → {s21 / 60:.1f} min, "
               f"{g2} → {g21} gap banners. Marked: {len(ch)} changed, {len(nw)} new; {len(removed)} removed.", ""]
        marked = sorted(ch + nw)
        if marked:
            blk.append("| v2 | v2.1 | | Heading |")
            blk.append("|---|---|---|---|")
            for i, b in marked:
                o = pair.get(i)
                head = b.get("heading") or (b.get("visual") or {}).get("text", "")
                was = o.get("heading", "") if o else ""
                note = f" (was: {was})" if o and was and was != b.get("heading") else ""
                blk.append(f"| {o['id'] if o else '-'} | {b['id']} | {b['v21']} | {head}{note} |")
            blk.append("")
        if removed:
            blk.append("Removed: " + "; ".join(f"{b['id']} {b.get('heading', '')}" for b in removed) + ".")
            blk.append("")
        add, drop = sorted(gaps_new - gaps_old), sorted(gaps_old - gaps_new)
        if add:
            blk.append("Gap banners new or reworded in v2.1:")
            blk += [f"- {g}" for g in add]
            blk.append("")
        if drop:
            blk.append("Gap banners v2 had that v2.1 doesn't (closed, or reworded above):")
            blk += [f"- {g}" for g in drop]
            blk.append("")
        notes = HERE / f"ch{n}" / "CHANGES-V21.md"
        if notes.exists():
            body = notes.read_text().strip().split("\n")
            if body and body[0].startswith("#"):
                body = body[1:]
            body = ["#" + ln if ln.startswith("#") else ln for ln in body]   # its headings sit under the chapter's
            blk += ["\n".join(body).strip(), ""]
        blocks.append("\n".join(blk).rstrip() + "\n")     # a blank line before the next chapter's heading
    table = ["| Chapter | Beats | Minutes | Gap banners | Changed | New | Removed |", "|---|---|---|---|---|---|---|",
             *rows, f"| **Total** | **{tot['b2']} → {tot['b21']}** | **{tot['s2'] / 60:.1f} → {tot['s21'] / 60:.1f}** | "
                    f"| **{tot['ch']}** | **{tot['new']}** | **{tot['rm']}** |"]
    out = ["# Every-step video: what changed per chapter, v2 → v2.1", "",
           "Written by `v21_changes.py` from v2's storyboards (at `" + V2_REF[:7] + "`, rendered as "
           "https://youtu.be/OJ2m_4qL7kQ) and v2.1's. v2.1 brings chapters 0-8 up to date with the Dec 18 purchases "
           "and the Dec 19 rubber-duck review on PR 294, read at `" + es.BASE21[:7] + "` (`V21.md`). Every beat "
           "v2.1 changed or added carries a blue marker on screen. v2's minutes are es.py's estimate from the "
           "cached narration, so they can differ from the uploaded v2 by a few seconds a chapter.", "",
           *table, ""] + blocks
    (HERE / "CHANGES-V21.md").write_text("\n".join(out).rstrip() + "\n")
    print("\n".join(table))


if __name__ == "__main__":
    main()
