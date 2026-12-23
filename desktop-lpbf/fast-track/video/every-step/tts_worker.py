#!/usr/bin/env python3
"""Synthesize narration as storyboards are written (#476): scans the main checkout and every agent worktree for
chN/storyboard.json, and speaks each sentence that has no cached WAV yet, a batch at a time inside a heavy slot
(released between batches so the other heavy jobs get turns). Runs until --until (UTC HH:MM) or until killed.

    python tts_worker.py --until 03:00 [--batch 30] [--chapters 0,1,2,3]
    ES_TTS_THREADS=2 python tts_worker.py --chapters 5,6,8     # a second worker on the other chapters
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import es  # noqa: E402

MAIN = HERE.parents[3]


def roots():
    """The agents' worktrees first (v2's drafts), then the main checkout."""
    rs = sorted((MAIN / ".claude" / "worktrees").glob("agent-*")) + [MAIN]
    return [r for r in rs if r.is_dir()]


_V1 = {}


def still_v1(n: int, p: Path) -> bool:
    """True while the main checkout's chapter n is still v1's storyboard (unchanged since es.BASE): its text is
    about to be replaced by a chapter agent's draft, so narrating it would waste the slot."""
    if n not in _V1:
        r = subprocess.run(["git", "-C", str(MAIN), "show", f"{es.BASE}:{es.REL}/ch{n}/storyboard.json"],
                           capture_output=True)
        _V1[n] = r.stdout if r.returncode == 0 else b""
    return bool(_V1[n]) and p.read_bytes() == _V1[n]


def pending(chapters=range(0, 9), first=()):
    todo, seen = [], set()
    for rank, r in enumerate(roots()):
        for n in chapters:
            p = r / es.REL / f"ch{n}" / "storyboard.json"
            if not p.exists():
                continue
            if still_v1(n, p):
                continue
            try:
                story = json.loads(p.read_text())
            except Exception:                    # noqa: BLE001  (a file being written)
                continue
            for b in story.get("beats", []):
                for s in es.sentences(b.get("say", "")):
                    k = es.tts_key(s)
                    if k in seen:
                        continue
                    seen.add(k)
                    if not es.tts_path(s).exists():
                        todo.append((r == MAIN, n, s))
    # worktrees before the main checkout, then chapters in playing order, so the early ones finish first
    todo.sort(key=lambda x: (x[1] not in first, x[0], x[1]))
    return [(n, s) for _, n, s in todo]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", default="03:30")
    ap.add_argument("--batch", type=int, default=30)
    ap.add_argument("--chapters", default="0,1,2,3,4,5,6,7,8",
                    help="only these chapters (run two workers on disjoint sets to narrate faster)")
    ap.add_argument("--first", default="", help="chapters to narrate before the others (the ones ready to render)")
    ap.add_argument("--slots", type=int, default=2, help="narration jobs at once, across workers")
    a = ap.parse_args()
    chs = [int(x) for x in a.chapters.split(",") if x.strip()]
    first = [int(x) for x in a.first.split(",") if x.strip()]
    hh, mm = map(int, a.until.split(":"))
    done = 0
    t_start = time.time()
    while True:
        now = time.gmtime()
        if (now.tm_hour, now.tm_min) >= (hh, mm):
            print("time's up", flush=True)
            return
        todo = pending(chs, first)
        if not todo:
            time.sleep(45)
            continue
        batch = todo[:a.batch]
        with es.heavy_slot("tts worker", slots=a.slots, pool="slots-tts"):   # narration has its own pool
            t0 = time.time()
            secs = 0.0
            for n, s in batch:
                y = es.synth(s)
                secs += len(y) / es.SR
                done += 1
        dt = time.time() - t0
        print(f"{time.strftime('%H:%M:%S', time.gmtime())} spoke {len(batch)} sentences ({secs:.0f} s of audio) in "
              f"{dt:.0f} s; {len(todo) - len(batch)} waiting; {done} in all since start "
              f"({(time.time() - t_start) / 60:.0f} min)", flush=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
