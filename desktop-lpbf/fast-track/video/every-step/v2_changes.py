#!/usr/bin/env python3
"""What changed per chapter between v1 (es.BASE's storyboards, rendered from 4582bad) and v2 (issue 476).

    /tmp/venv/bin/python v2_changes.py            # writes CHANGES-V2.md and fills README.md's v2 block

For each chapter: beats, length (the rendered length once /tmp/es/out/chN.json exists, otherwise es.py's estimate),
gap banners, the share of beats that are pictures or clips, sections added and dropped, and the open PRs its beats
rest on (with how many beats each). Each chapter's own chN/CHANGES.md (written with the chapter) follows its row.
"""
from __future__ import annotations

import collections
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import es  # noqa: E402

ROOT = HERE.parents[3]


def v1_story(n: int) -> dict | None:
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{es.BASE}:{es.REL}/ch{n}/storyboard.json"],
                       capture_output=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def v1_seconds(n: int) -> float | None:
    p = HERE / "out" / "v1" / f"ch{n}.json"
    return json.loads(p.read_text())["seconds"] if p.exists() else None


def v2_seconds(n: int, story: dict) -> tuple[float, bool]:
    p = es.SCR / "out" / f"ch{n}.json"
    if p.exists():
        m = json.loads(p.read_text())
        if [b["id"] for b in m["beats"]] == [b["id"] for b in story["beats"]]:
            return m["seconds"], True
    return sum(es.beat_plan(ROOT, b, need_audio=False)["dur"] for b in story["beats"]), False


def sec_name(b: dict) -> str:
    s = (b.get("section") or "").split(" · ")[-1].strip()
    return re.sub(r"\s+", " ", s).lower()


def stats(story: dict) -> dict:
    bs = story["beats"]
    pics = sum(1 for b in bs if (b.get("visual") or {}).get("type") in {"image", "clip"})
    prs = collections.Counter(int(p) for b in bs for p in (b.get("prs") or []))
    secs = []
    for b in bs:
        s = sec_name(b)
        if s and s not in secs:
            secs.append(s)
    return {"beats": len(bs), "gaps": sum(1 for b in bs if b.get("gap")),
            "pics": round(100 * pics / max(len(bs), 1)), "prs": prs, "sections": secs}


def mins(s: float | None) -> str:
    return "?" if s is None else f"{s / 60:.1f}"


def main():
    rows, blocks, rest = [], [], []
    for n in range(0, 9):
        p = HERE / f"ch{n}" / "storyboard.json"
        if not p.exists():
            continue
        v2 = json.loads(p.read_text())
        a = stats(v2)
        old = v1_story(n)
        b = stats(old) if old else None
        s2, rendered = v2_seconds(n, v2)
        s1 = v1_seconds(n)
        name = v2["title"] if n == 0 else f"{n}. {v2['title']}"
        prs = ", ".join(f"{k} ({v})" for k, v in sorted(a["prs"].items(), key=lambda kv: (-kv[1], kv[0])))
        rows.append(f"| [{name}](ch{n}/STORYBOARD.md) | {b['beats'] if b else '-'} → {a['beats']} | "
                    f"{mins(s1)} → {mins(s2)}{'' if rendered else ' (est.)'} | {b['gaps'] if b else '-'} → {a['gaps']} | "
                    f"{a['pics']} % | {prs or 'none'} |")
        if prs:
            rest.append((n, name, a["prs"], a["beats"]))
        added = [s for s in a["sections"] if not b or s not in b["sections"]]
        dropped = [s for s in (b["sections"] if b else []) if s not in a["sections"]]
        blk = [f"## {name}", "",
               f"v1 → v2: {b['beats'] if b else '-'} → {a['beats']} beats, {mins(s1)} → {mins(s2)} min, "
               f"{b['gaps'] if b else '-'} → {a['gaps']} gap banners; {a['pics']} % of v2's beats are pictures or clips.",
               ""]
        if added:
            blk.append("Sections new in v2: " + "; ".join(added) + ".")
        if dropped:
            blk.append("Sections v1 had that v2 doesn't: " + "; ".join(dropped) + ".")
        if prs:
            blk.append(f"Rests on open PRs (beats): {prs}.")
        ch = HERE / f"ch{n}" / "CHANGES.md"
        if ch.exists():
            body = ch.read_text().strip().split("\n")
            if body and body[0].startswith("#"):
                body = body[1:]
            blk += ["", "\n".join(body).strip()]
        blocks.append("\n".join(blk))
    table = ["| Chapter | Beats | Minutes | Gap banners | Pictures or clips | Rests on open PRs (beats) |",
             "|---|---|---|---|---|---|", *rows]
    out = ["# Every-step video: what changed per chapter, v1 → v2", "",
           "Written by `v2_changes.py` from v1's storyboards (at `es.BASE`) and v2's. v1 is "
           "https://youtu.be/fHOmK-BAYaE (rendered from `4582bad`); v2 is the design as it stands on 2026-12-18 "
           "(`V2.md`). Each chapter's notes come from its `CHANGES.md`.", "", *table, ""] + blocks
    (HERE / "CHANGES-V2.md").write_text("\n".join(out).rstrip() + "\n")
    # README's v2 block: the table, and which chapters rest on unmerged work
    unmerged = ["| Chapter | Open PRs (beats that rest on each) | Share of the chapter's beats |", "|---|---|---|"]
    for n, name, prs, nb in rest:
        story = json.loads((HERE / f"ch{n}" / "storyboard.json").read_text())
        k = sum(1 for b_ in story["beats"] if b_.get("prs"))
        unmerged.append(f"| {name} | " + ", ".join(f"{p} ({c})" for p, c in sorted(prs.items(), key=lambda kv: -kv[1]))
                        + f" | {k} of {nb} |")
    block = ["**What changed per chapter** (details in [`CHANGES-V2.md`](CHANGES-V2.md)):", "", *table, "",
             "**Chapters that rest on unmerged work.** A beat that uses an open PR names it in an amber marker at the "
             "top right of the screen. The PRs are read at the heads pinned in `es.OPEN_PRS` (see `V2.md`):", "",
             *unmerged]
    rp = HERE / "README.md"
    txt = rp.read_text()
    if "<!-- v2 -->" in txt:
        txt = re.sub(r"<!-- v2 -->.*?<!-- /v2 -->", "<!-- v2 -->\n" + "\n".join(block) + "\n<!-- /v2 -->", txt,
                     flags=re.S)
        rp.write_text(txt)
    print("\n".join(table))
    print()
    print("\n".join(unmerged))


if __name__ == "__main__":
    main()
