"""Which numbers in the video would a later version of the study change? Run it before making a v3.

The video was checked against the study as merged in PR 471 (scenes.STUDY). Every number it speaks or shows is a
fact with a quote from a committed file (scenes.py, onscreen.py). This re-reads each quote at other git refs, such
as `main` after the CAD and Pareto children merge or a child PR's head, and lists the facts whose quote is no longer
in its file there: the number may have changed, or only its wording. Each is listed with its scene and that scene's
time in the uploaded cut, so a v3 knows which scenes to redo (and factcheck.py, pointed at the new commit, confirms
the fixes).

    python3 stale.py                     # against origin/main (fetched first)
    python3 stale.py --prs               # against the head of every open custom-ded PR but this one
    python3 stale.py REF [REF ...]       # any refs or commits
    python3 stale.py --prs --out out/stale.md   # also write the result as markdown

GitHub (for --prs) through gh; git fetches use the origin remote. Nothing is pushed or posted.

It only knows the files the video quotes (the study's top-level READMEs and decisions.md). A child that records a
new number in its own folder, without editing those files, isn't seen: read its PR before reusing a scene.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import onscreen  # noqa: E402
import scenes as S  # noqa: E402

OWN_BRANCH = "claude/custom-ded-status-video"
# On-screen facts that back text a slide writes out literally, so no slide function names their key: their scene.
ALSO = {"char_hours": "twin", "twin_hours": "twin", "twin_limit": "twin", "clashes": "cad", "ir_1kw": "meltpool",
        "lpbf_allin": "cost", "pick_rule": "pareto", "six_subsystems": "donow", "year1": "movers",
        "laser_sizes": "q3", "panel_15": "q3"}
_cache: dict[tuple[str, str], str | None] = {}


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def file_at(ref: str, path: str) -> str | None:
    """The file's text at ref with whitespace runs collapsed (as factcheck.py reads it), or None if it isn't there."""
    if (ref, path) not in _cache:
        r = git("show", f"{ref}:{path}")
        _cache[(ref, path)] = re.sub(r"\s+", " ", r.stdout) if r.returncode == 0 else None
    return _cache[(ref, path)]


def screen_scenes() -> dict[str, str]:
    """On-screen fact key -> the first scene whose slide uses it: the slide function (slides.py's v_<visual>) whose
    body names the key in quotes. Keys no slide names literally are left out (shown without a time)."""
    first = {}
    for sc in S.SCENES:
        first.setdefault(sc["visual"], sc["id"])
    keys, out, visual = {k for k, _ in onscreen.ONSCREEN}, {}, None
    for line in (HERE / "slides.py").read_text().splitlines():
        m = re.match(r"def v_(\w+)", line)
        if m:
            visual = m.group(1)
        elif line and not line[0].isspace():
            visual = None
        for k in re.findall(r"[\"']([a-z0-9_]+)[\"']", line) if visual else []:
            if k in keys and visual in first:
                out.setdefault(k, first[visual])
    for k, sid in ALSO.items():
        assert k in keys and any(sc["id"] == sid for sc in S.SCENES), (k, sid)
        out.setdefault(k, sid)
    return out


def facts() -> list[tuple[str, str, dict]]:
    """(label, scene id or "", fact) for every sourced fact: spoken ones from scenes.py, on-screen ones from
    onscreen.py."""
    out = [(s["id"], s["id"], f) for s in S.SCENES for f in s["facts"] if f["src"]]
    where = screen_scenes()
    out += [(f"on screen: {k}", where.get(k, ""), f) for k, f in onscreen.ONSCREEN if f["src"]]
    return out


def scene_times() -> dict[str, float]:
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    return {sc["id"]: sc["start"] for sc in tl["scenes"]}


def stamp(t: float | None) -> str:
    return "-" if t is None else f"{int(t) // 60}:{int(t) % 60:02d}"


def check(ref: str) -> dict:
    sha = git("rev-parse", ref).stdout.strip()
    if not sha:
        raise SystemExit(f"unknown ref {ref}")
    changed_files = set(git("diff", "--name-only", S.STUDY, sha).stdout.split())
    rows = []
    for label, scene, f in facts():
        if f["src"] not in changed_files:
            continue  # file unchanged since the study: the quote is still there
        text = file_at(sha, f["src"])
        if text is None:
            rows.append(dict(where=label, scene=scene, say=f["say"], src=f["src"], state="file gone"))
        elif re.sub(r"\s+", " ", f["quote"]).strip() not in text:
            rows.append(dict(where=label, scene=scene, say=f["say"], src=f["src"], state="quote changed"))
    return dict(ref=ref, sha=sha, files_changed=len(changed_files), stale=rows)


def open_prs() -> list[tuple[str, str]]:
    raw = subprocess.run(["gh", "pr", "list", "--state", "open", "--limit", "100", "--json",
                          "number,headRefName,title"], check=True, text=True, stdout=subprocess.PIPE).stdout
    prs = [p for p in json.loads(raw) if p["headRefName"].startswith("claude/custom-ded")
           and p["headRefName"] != OWN_BRANCH]
    out = []
    for p in sorted(prs, key=lambda p: p["number"]):
        if git("fetch", "-q", "origin", p["headRefName"]).returncode == 0:
            out.append((f"PR {p['number']}: {p['title']}", git("rev-parse", "FETCH_HEAD").stdout.strip()))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("refs", nargs="*")
    ap.add_argument("--prs", action="store_true", help="check every open custom-ded PR's head")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    targets: list[tuple[str, str]] = []
    if a.prs:
        targets += open_prs()
    for ref in a.refs or ([] if a.prs else ["origin/main"]):
        if ref.startswith("origin/"):
            git("fetch", "-q", "origin", ref.removeprefix("origin/"))
        targets.append((ref, ref))
    times = scene_times()
    n_facts = len(facts())
    md = ["# Which of the video's numbers later versions of the study change", "",
          f"Run {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC by `stale.py`. The video was checked against "
          f"`{S.STUDY[:10]}` (PR 471); each of its {n_facts} sourced facts is re-read at each ref below. "
          "\"Quote changed\" means the quoted text is no longer in that file there: the number may have changed, "
          "or only its wording. Times are the scene's start in v2. Only the files the video quotes are read ("
          + ", ".join(f"`{x}`" for x in sorted({f['src'] for _, _, f in facts()})) + "), so a new number a child "
          "records only in its own folder isn't seen here.", ""]
    for label, ref in targets:
        r = check(ref)
        print(f"{label[:70]:70} {r['sha'][:10]}  {r['files_changed']:3} files changed, {len(r['stale'])} facts stale")
        md += [f"## {label} (`{r['sha'][:10]}`)", ""]
        if not r["stale"]:
            md += [f"None of the video's facts change ({r['files_changed']} files differ from the study).", ""]
            continue
        md += ["| Scene | At | Fact (as spoken or shown) | File | State |", "|---|---|---|---|---|"]
        for row in r["stale"]:
            at = stamp(times.get(row["scene"]))
            md.append(f"| {row['where']} | {at} | {row['say']} | `{row['src']}` | {row['state']} |")
            print(f"    {row['where'][:24]:24} {at:>5}  {row['say'][:56]:56} {row['src']} ({row['state']})")
        md.append("")
    if a.out:
        Path(a.out).write_text("\n".join(md) + "\n")
        print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
