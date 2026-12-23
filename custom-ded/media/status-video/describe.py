"""Write the YouTube description for the copper DED status video (issue 524) from the cut's timeline.

    python3 describe.py      # description.md (the text that goes up), after compose.py and a push

Links are pinned to commits on GitHub, so they keep working after branches are merged or deleted: the study's own
files to the commit the video was built from (scenes.STUDY, `main` after PR 471 was merged), and this folder to
the commit checked out here (it must already be on GitHub). YouTube refuses angle brackets in a description and caps
it at 5,000 characters; both are checked, with room for the "Requested in" line yt_service.py appends.
"""
from __future__ import annotations

import json
import re
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes as S  # noqa: E402

REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TITLE = "Copper DED or aluminum LPBF first? The study's answer, for the PIs (preliminary cut, v2)"
ISSUES = {1: 512, 2: 513, 3: 514, 4: 515, 5: 516, 6: 518, 7: 519, 8: 520, 9: 521, 10: 522, 11: 523}  # pings, posted 2026-12-17

# Where each answer goes: the row of custom-ded/decisions.md it settles and the drafted ping in
# custom-ded/pings/README.md it feeds (both as merged in PR 471), so an answer can become the next ping.
QMAP = {
    "Q1": ("1 (which machine first)",
           "Wave A, pings 1–3, as drafted",
           "A yes keeps the order and starts the slow steps now. A no should name what changes the order. The video "
           "gives two triggers that would put the DED first (first-year throughput as the only goal; no usable "
           "aluminum powder from the atomizer, with no blended feed to fall back on) and two that would start it in "
           "parallel (the ONR Young Investigator proposal funded, with a third student; the LPBF slipping past its "
           "15-week top). Either "
           "reopens decision 1, with the twin in `compare/`."),
    "Q2": ("4 (is pure copper a requirement)",
           "Ping 2 (issue 513), the trial (pure copper by TIG); ping 10's heat-source child (issue 522)",
           "No keeps 1 kW of IR, as the study suggests. Yes needs about 2 kW of IR on the panel on the atomizer's "
           "transformer, blue at about 0.5 kW, or TIG with cold wire in an argon box (decision 4, and "
           "`sim/meltpool/`), which changes the BOM and the circuit question (Q3)."),
    "Q3": ("2 (power) and 3 (1 or 1.5 kW)",
           "Ping 1 (issue 512), the CB 154 power check, which asks Facilities about both; then ping 4 (issue 515), "
           "the laser and fiber CAD child",
           "Picks which route to fund once ping 1 has both prices, and so the laser the BOM carries. The panel "
           "never runs with the atomizer, which costs about 4 % of the pair's output in the twin (`compare/`, "
           "section 3), and lets the laser be 1.5 kW."),
    "Q4": ("5 (feeders: how many, bought or built)",
           "Ping 6 (issue 518), the feeders and gas CAD child; ping 10's feeder child (issue 522)",
           "Sets how much of the Cu-Ni-Al-Fe-Mn box the first machine reaches: three feeders reach 3–5 % of it, "
           "five all of it (decision 5)."),
    "Q5": ("8 (trial at Mines and Utah before buying)",
           "Ping 2 (issue 513), the process trial",
           "Orders what the trial measures, before the requests go to the two labs."),
    "Q6": ("none directly; the safety study's head tilt and return photodiode",
           "Ping 3 (issue 514), back reflection for CuDED-1",
           "Real cases of damage, and what stopped them, set what the ray trace checks first."),
    "Q7": ("none; it assigns people",
           "Pings 4–9 (issues 515, 516 and 518–521), the six CAD children, one subsystem each, named as on "
           "the card; ping 11 (issue 523), the build plan",
           "Names a student owner for a subsystem, who then follows that child's issue."),
}


def stamp(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    on_remote = subprocess.run(["git", "branch", "-r", "--contains", sha], capture_output=True, text=True).stdout
    assert on_remote.strip(), f"{sha} is not on GitHub yet: push first"

    def study(path):
        return f"{REPO}/blob/{S.STUDY[:12]}/{path}"

    def here(path):
        return f"{REPO}/blob/{sha[:12]}/{path}"

    lines = [
        "Our lab at BYU asked whether to build a custom copper directed energy deposition (DED) machine instead of "
        "the custom aluminum laser powder-bed fusion (LPBF) machine it has been designing. This is the study's "
        "answer for the PIs: build both, the aluminum LPBF first and the copper DED second, and start the DED's "
        "slow steps now. It covers the leading DED design (CuDED-1), its cost, what 1 kW of IR prints, safety, why "
        "the DED is the better discovery machine, the fast track, and what would move the DED to first.",
        "",
        "This is a preliminary cut, v2. It reflects the study as merged in PR 471 (issue 469), a one-day design study: "
        "nothing has been bought, built or quoted by a person, and BYU's Laser Safety Officer, EHS and Facilities "
        "have not reviewed it. Design work that started after PR 471 (CAD reconstructions, subsystem Pareto "
        "studies) is not in it. Prices over $1,000 are rounded to the nearest $500; the ones marked as estimates "
        "are ours. The machine shown is a CAD model and its run is an illustrative animation, not a simulation.",
        "",
        "We'd like your answers to seven questions. Please reply in a comment that starts with the question's "
        "number, for example \"Q3: ...\".",
        "",
    ]
    ask = lines.index("We'd like your answers to seven questions. Please reply in a comment that starts with the "
                      "question's number, for example \"Q3: ...\".")
    extra = []
    v1 = HERE / "out" / "youtube_v1.json"
    if v1.exists():
        extra += [
            f"v2 replaces v1 ({json.loads(v1.read_text())['url']}), uploaded the same day. An independent check of v1 "
            "found no wrong numbers, but places where it left out what the study says: when to start building the "
            "DED, that starting it in parallel needs a third student, and the baseline's tight fiber bend. v2 adds "
            "them, and makes questions 3 and 7 answerable.",
            ""]
    extra += [
        "The do-now steps are already open GitHub issues, so please add to those rather than starting new "
        f"requests: power and Facilities {REPO}/issues/{ISSUES[1]}, the Mines and Utah trial "
        f"{REPO}/issues/{ISSUES[2]}, back reflection {REPO}/issues/{ISSUES[3]}, and the six CAD children "
        f"{REPO}/issues?q=is%3Aissue+%22CAD+fidelity%22.",
        ""]
    lines[ask:ask] = extra
    for t, n, q in tl["questions"]:
        lines.append(f"{n} ({stamp(t)}): {q.replace(chr(0xa0), ' ')}")
    lines += ["", "Chapters"]
    for t, c in tl["chapters"]:
        lines.append(f"{stamp(t)} {c}")
    lines += [
        "",
        "Sources, in our public repository (the study as merged, PR 471):",
        f"The answer, the design and every number's source: {study('custom-ded/README.md')}",
        f"Open decisions: {study('custom-ded/decisions.md')}",
        f"LPBF against DED, and the campaign twin: {study('custom-ded/compare/README.md')}",
        f"Melt-pool model: {study('custom-ded/sim/meltpool/README.md')}",
        f"Fast track and Pareto study: {study('custom-ded/fast-track/README.md')}",
        f"Safety: {study('custom-ded/safety/README.md')}",
        f"The animation: {study('custom-ded/media/README.md')} (on its own, without narration: https://www.youtube.com/watch?v=fiUeDxkCFAE)",
        f"Drafted next steps: {study('custom-ded/pings/README.md')}",
        f"Script, number check and the code that made this video: {here('custom-ded/media/status-video/README.md')}",
        "",
        "Narration: Kokoro TTS (voice af_heart). Charts: matplotlib. CAD: CadQuery. Animation: PyVista.",
    ]
    text = "\n".join(lines)
    assert "<" not in text and ">" not in text, "YouTube refuses angle brackets"
    assert len(text) < 4800, len(text)          # room for the "Requested in" line yt_service.py appends
    if (HERE / "out" / "youtube.json").exists():
        print("out/youtube.json exists: the video is up, so description.md stays as uploaded")
    else:
        (HERE / "description.md").write_text(text + "\n")
        (HERE / "title.txt").write_text(TITLE + "\n")
        print(text)
        print(f"\n{len(text)} characters; study links pinned to {S.STUDY[:12]}, this folder to {sha[:12]}")
    write_questions(tl, study)
    write_transcript(tl)


def srt_cues(path):
    """(start, end, text) for each cue of an SRT file, text on one line."""
    def secs(t):
        h, m, rest = t.split(":")
        return int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))
    cues = []
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    for block in re.split(r"\n[ \t]*\n", text.strip()):
        lines = [x.strip() for x in block.strip().splitlines()]
        if len(lines) < 3:
            continue
        a, b = lines[1].split(" --> ")
        cues.append((secs(a), secs(b), " ".join(lines[2:])))
    return cues


def write_transcript(tl):
    """transcript.md: the narration as the captions show it (numerals, not spoken numbers), one paragraph per scene,
    each headed by its time in the cut, for anyone who would rather read than watch."""
    yt = HERE / "out" / "youtube.json"
    vid = json.loads(yt.read_text()).get("video_id") if yt.exists() else None
    cues = srt_cues(HERE / "captions.en.srt")
    md = ["# Transcript: Copper DED or aluminum LPBF first?", "",
          "The narration as the captions show it ([`captions.en.srt`](captions.en.srt)), one paragraph per scene, "
          "each headed by its time in the cut" + (f" ([on YouTube](https://www.youtube.com/watch?v={vid}))" if vid
                                                   else "") + ". The script with each scene's on-screen notes and "
          "sources is [`script.md`](script.md); the questions, with where each answer goes, are "
          "[`questions.md`](questions.md). Written by `describe.py`.", ""]
    # Each cue goes to the last scene starting at or before it (50 ms of slack for rounding), so no cue is used
    # twice; and each must end inside its scene.
    scenes = tl["scenes"]
    owner = [max(i for i, sc in enumerate(scenes) if sc["start"] - 0.05 <= c[0]) for c in cues]
    for c, i in zip(cues, owner):
        assert c[1] <= scenes[i]["start"] + scenes[i]["seconds"] + 0.05, (c, scenes[i]["id"])
    chapter = None
    for k, sc in enumerate(scenes):
        a = sc["start"]
        mine = [c for c, i in zip(cues, owner) if i == k]
        if sc["chapter"] != chapter:
            chapter = sc["chapter"]
            md += [f"## {chapter}", ""]
        at = stamp(a)
        if vid:
            at = f"[{at}](https://www.youtube.com/watch?v={vid}&t={int(a)}s)"
        head = sc["title"] if sc["title"][-1] in ".?!" else sc["title"] + "."
        md += [f"**{at} {head}** " + " ".join(c[2] for c in mine), ""]
    (HERE / "transcript.md").write_text("\n".join(md))
    print(f"wrote transcript.md ({len(cues)} cues in {len(tl['scenes'])} scenes)")


def write_questions(tl, study):
    """questions.md: each question with its time in the cut, who it is for, and where an answer goes."""
    yt = HERE / "out" / "youtube.json"
    vid = json.loads(yt.read_text()).get("video_id") if yt.exists() else None
    who = {s["title"]: s.get("who", "") for s in S.SCENES if s["visual"] == "qcard"}
    md = ["# The video's seven questions, and where each answer goes", "",
          "The video ends with seven numbered questions. Answers come back as comments that start with the "
          "question's number (on YouTube, or on [issue 524](" + REPO + "/issues/524)). Each row says which open "
          f"decision in [`custom-ded/decisions.md`]({study('custom-ded/decisions.md')}) the answer settles and "
          f"which drafted ping in [`custom-ded/pings/README.md`]({study('custom-ded/pings/README.md')}) it feeds, "
          "both as merged in PR 471. Written by `describe.py` from the cut's timeline.", ""]
    md += ["| Q | At | For | Question (as on the card) | Decision | Ping it feeds | What an answer changes |",
           "|---|---|---|---|---|---|---|"]
    for t, n, q in tl["questions"]:
        at = stamp(t)
        if vid:
            at = f"[{at}](https://www.youtube.com/watch?v={vid}&t={int(t)}s)"
        dec, ping, change = QMAP[n]
        md.append(f"| {n} | {at} | {who[n].removeprefix('For ')} | {q.replace(chr(0xa0), ' ')} | {dec} | {ping} "
                  f"| {change} |")
    assert set(QMAP) == {n for _, n, _ in tl["questions"]}
    md += ["", "Not asked in the video, and still open for Sterling (decisions.md: \"Nothing has been decided.\"), "
           "with the study's suggestions: decision 6 (atmosphere: the flow-purged Class 1 chamber, unless pure copper "
           "becomes a requirement, so it follows Q2), 7 (motion: the XY table), 9 (skip the arc fast track: the trial "
           "at Mines gives the same walls at no capital), 10 (take the rack variant, and measure the doors) and 11 "
           "(ask EHS to extend the approval to nickel-bearing copper powders). The video gives the suggestions for 9 "
           "and 10 but doesn't ask about them.",
           "", "To turn answers into pings: copy each answer under its question here, with a link to the comment, "
           "then edit the drafted ping it feeds so the child starts from the answer."]
    (HERE / "questions.md").write_text("\n".join(md) + "\n")
    print(f"wrote questions.md ({'with' if vid else 'without'} video links)")


if __name__ == "__main__":
    main()
