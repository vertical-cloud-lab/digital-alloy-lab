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
    """A timestamp at each new caption (the steps and their parts), with the badge when it isn't the arm's."""
    import storyboard_v as SB
    seq = SB.build()
    out, last = [], None
    tag = {"person": " (by hand)", "unsolved": " (not worked out yet)", "proposed": " (proposed)"}
    for i, st in enumerate(seq):
        cap = st["panel"][0] if st.get("panel") else st.get("caption", "")
        if cap and cap != last:
            step = f"{st['step'][0]}. " if st.get("step") else ""
            out.append((i / SB.FPS, step + cap + tag.get(st.get("badge"), "")))
        last = cap
    return out, len(seq) / SB.FPS


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def description(commit=None, notes=()):
    ch, dur = chapters()
    commit = commit or subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=8", "HEAD"], capture_output=True,
                                      text=True).stdout.strip()
    tree = (f"https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/{commit}/atomizer-collection-cup/robot/"
            "catalog")
    L = ["Simulation, not a recording. A UR10e on a fixed pedestal beside the gas atomizer in CB 154 changes the pot "
         "of the all-catalog collection cup. An Ideal Vacuum KF-50 to 3 in tri-clamp adapter stays on the cone; the pot "
         "is a 3 x 4 in tri-clamp spool with an end cap, hung on a Dixon toggle clamp. A plate under the pot catches it "
         "when the clamp opens.",
         "",
         "The arm moves only along the path solved in robot/catalog/clamp_ur.py for this layout (the clamp's hinge at "
         "the back, the pot sliding out to the left): opening the clamp, reaching in, sliding and lifting the pot, the "
         "carry to the stand, and the same frames backward to refit. What isn't solved is labeled on screen:",
         "- NOT WORKED OUT YET: the arm uses a different configuration for the lever, the pot and the carry, and the "
         "moves between them aren't solved. They're shown as cross-fades, not motion; two happen while it holds a pot, "
         "one each way.",
         "- BY HAND: capping the full pot (a second cap, gasket and toggle; no arm path for it yet), and putting the "
         "clean pot where the full one was set down, since the refit runs the solved frames backward from there.",
         "A bracket on the support holds the clamp's fixed half. The clamp's sizes are estimates until a bench test, "
         "and the stand's nests are drawn for the video.", ""]
    L += list(notes) + ([""] if notes else [])
    L += ["Please leave timestamped comments.", ""]
    L += [f"{stamp(t)} {txt}" for t, txt in ch]
    L += ["", f"Replaces the twist-collar version: {OLD}",
          f"CAD, analysis and the scripts that made this: {tree}"]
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
