"""Upload the video to the lab's YouTube channel, unlisted, with its description and step timestamps.

    python robot/catalog/video/upload_v.py describe      # print the title and description (and write out/youtube.json)
    python robot/catalog/video/upload_v.py upload        # upload out/catalog_cup_ur10e.mp4 unlisted; adds the link

Uses youtube/yt_service.py with YOUTUBE_UPLOAD_TOKEN_PICKLE_B64 (CLAUDE.md, "YouTube uploads"). The helper adds a
"Requested in <link>" line pointing at the comment that started the run.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
OUT = HERE / "out"
TITLE = "Catalog collection cup: a fixed UR10e changes the pot (simulation)"
OLD = "https://www.youtube.com/watch?v=RFvjUSDNbbk"


def chapters():
    import storyboard_v as SB
    seq = SB.build()
    out, last = [], None
    for i, st in enumerate(seq):
        key = (st.get("step"), st.get("caption"))
        if st.get("step") and key[0] != (last[0] if last else None):
            out.append((i / SB.FPS, f"{st['step'][0]}. {st['caption']}" + (
                {"person": " (by hand)", "unsolved": " (not worked out yet)"}.get(st.get("badge"), ""))))
        last = key
    return [(0.0, "The cell and the cup")] + out, len(seq) / SB.FPS


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def description(commit=None, notes=()):
    ch, dur = chapters()
    commit = commit or subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=8", "HEAD"], capture_output=True,
                                      text=True).stdout.strip()
    tree = (f"https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/{commit}/atomizer-collection-cup/robot/"
            "catalog")
    L = ["Simulation, not a test. A UR10e bolted down beside the gas atomizer in CB 154 changes the pot of the "
         "all-catalog collection cup: an Ideal Vacuum KF-50 to 3 in tri-clamp adapter that stays on the cone, and a "
         "pot made of a 3 x 4 in tri-clamp spool with an end cap. A plate under the pot holds it while the clamp is open.",
         "",
         "The arm only moves where its path has been solved at the chosen base (450 mm left of the cone, 1.05 m in "
         "front). Steps that aren't solved yet are labeled on screen: BY HAND or NOT WORKED OUT YET.", ""]
    L += list(notes) + ([""] if notes else [])
    L += ["Please leave timestamped comments.", ""]
    L += [f"{stamp(t)} {txt}" for t, txt in ch]
    L += ["", f"Replaces the twist-collar version: {OLD}",
          f"CAD, analysis and the script that made this: {tree}"]
    return "\n".join(L), dur


def main(what):
    desc, dur = description()
    if what == "describe":
        print(TITLE)
        print(desc)
        print(f"({dur:.1f} s)")
        return
    if what == "upload":
        sys.path.insert(0, str(REPO / "youtube"))
        import yt_service as Y
        mp4 = OUT / "catalog_cup_ur10e.mp4"
        vid = Y.upload_video(str(mp4), TITLE, desc, privacy="unlisted",
                             tags=["UR10e", "gas atomizer", "collection cup", "tri-clamp", "simulation"])
        url = f"https://www.youtube.com/watch?v={vid}"
        (OUT / "youtube.json").write_text(json.dumps(dict(id=vid, url=url, title=TITLE, privacy="unlisted",
                                                          description=desc), indent=1) + "\n")
        print(url)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "describe")
