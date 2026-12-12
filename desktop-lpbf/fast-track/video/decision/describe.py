"""The decision video's YouTube title and description (PR 294), built from the same files as the video.

    /tmp/venv/bin/python describe.py [commit]     # out/description.txt and out/title.txt

Chapters come from out/chapters.txt (compose.py plan), the six configurations from configs.py, the simulation
findings from figs_sims.py, the estimates from facts.py's status column. The source links are permalinks to
`commit` (default: the checkout's HEAD), so they keep working after the branch is merged. YouTube rejects '<' and
'>' in a description and stops at 5,000 characters, so both are checked here. The upload helper
(youtube/yt_service.py on main) appends the link to the comment that asked for it.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import configs as CF
import facts as FA
import figs_sims as FS
from facts import F, date_s, usd, usd_range

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"

TITLE = "Desktop LPBF fast track: which machine, laser and parts route? (decision video v2, PR 294)"
# What version 2 corrects in the first upload (KZq7omeYP78, 2026-12-12 03:05 UTC).
VERSION_NOTE = ("Version 2 (2026-12-12) corrects the first upload's dates for configuration F and what a 120 V laser "
                "needs from the room: a 20 A circuit of its own.")

ESTIMATE_WORDS = {
    "L1v1.lead_weeks": "a new 300 W laser's lead time (10 to 12 weeks)",
    "chiller.price": "the chiller's price ($1,000 to $2,500)",
    "o2.cube": "the vacuum cube's oxygen level (under 100 ppm)",
    "prc.price": "the PRC lasers' price, duty and lead time (sold by quote)",
}


def head_commit():
    return subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=HERE, capture_output=True,
                          text=True).stdout.strip()


def config_lines():
    out = []
    for c in CF.build():
        total = usd_range(*c["total"]) if c["total"] is not None else usd_range(*c["rest"]) + " + the laser"
        fc = f"{date_s(c['fc'][0])} to {date_s(c['fc'][1])}" if c.get("fc") else ""
        if c.get("fc_est") and c.get("fc"):
            fc += " (estimate)"
        route = {"a": "machined at BYU", "b": "flat parts cut at rush"}[c["route"]]
        mach = "FT-1V (vacuum cube)" if c["id"] == "F" else "FT-1"
        fc = f"first coupons {fc}" if c.get("fc") else "no first-coupon date until the laser is quoted"
        out.append(f"{c['id']}  {c['name']}: {mach}, {c['laser_s']}, {route}. {total}; {fc}.")
    return out


def sim_lines():
    lo3, hi3 = FS.shear_range("FT-1T3")
    it = F("xom.in_time")
    return [
        "The final simulations (models and hand calculations; nothing has been built or measured):",
        f"1. The plate's cooling, not the laser, sets the build time: holding the plate within 10 K, three tensile "
        f"bars take about {F('t3h10.L1'):.1f} h with any laser, the 200 W included.",
        f"2. The frame is under its 60 Hz minimum: {F('f1.machined'):.1f} Hz as drawn ({F('f1.flat'):.1f} Hz with the "
        f"flat-stacked head mount), {F('f1.full'):.1f} Hz with the full head, {F('f1.stiffer_full'):.1f} Hz with two "
        f"more diagonals on thick foot plates, {F('f1.stiffer_full_rigid_feet'):.1f} Hz only with the feet held rigid.",
        f"3. The three-bar bed's peak gas shear is not settled: {lo3:.3f} to {hi3:.3f} Pa over the meshes run, "
        f"against {FS.LIFT[0]} to {FS.LIFT[1]} Pa where loose powder can start to lift.",
        f"4. The Ø40 hopper drops {FS.g('FT-1-d40', 'dose_factor_pulsed'):.0f} layers' worth of powder a stroke as "
        "drawn; it needs a narrower slot or a shutter.",
        f"Xometry priced {F('xom.pieces')} of {F('xom.pieces') + F('xom.not_priced')} machined pieces: "
        f"{usd(it['usd'])} when each is bought only where it arrives by its need date.",
    ]


def main():
    sha = sys.argv[1] if len(sys.argv) > 1 else head_commit()
    tree = f"{REPO}/tree/{sha}/desktop-lpbf/fast-track"
    blob = f"{REPO}/blob/{sha}/desktop-lpbf/fast-track"
    chapters = (OUT / "chapters.txt").read_text().strip().splitlines()
    est = [ESTIMATE_WORDS[k] for k in ESTIMATE_WORDS if k in F]
    lines = [
        "Which machine, which laser, and which way to make the parts? A decision video for the desktop laser powder "
        "bed fusion (LPBF) fast track in vertical-cloud-lab/digital-alloy-lab, pull request 294: cost, schedule, "
        "performance and risk, six configurations side by side, and a recommendation. Every number on screen is "
        "read from the repository's files (2026-12-12).",
        "",
        VERSION_NOTE,
        "",
        "Chapters",
        *chapters,
        "",
        "The six configurations (cost to the nearest $500; first coupons for an order on Mon Dec 14, 2026, early to "
        "late end; B changes A's parts route, C to E change B's laser, F changes A's machine):",
        *config_lines(),
        "",
        "Recommendation: B. Build FT-0 and grow it into FT-1, with flat parts cut at rush and two people in the shop "
        "for two weeks. Buy the planned used 400 W laser if its seller confirms it and the room's two-pole circuit "
        "is free; if not, switch to C (the 200 W laser on 120 V). Ask IPG to quote the air-cooled 300 W laser as "
        "the one to keep. D wins if first coupons can wait 10 to 12 weeks for that laser, E for a new laser with a "
        "warranty, F if oxygen must stay under 100 ppm, A with two people and no outside budget.",
        "",
        *sim_lines(),
        "",
        "Still estimates: every 316L number; the share of the beam the plate absorbs (30 to 60 %); "
        + "; ".join(est) + "; the approvals' turnaround; D's and F's dates.",
        "",
        "Sources:",
        f"Scripts, data, narration text and QA: {tree}/video/decision",
        f"The fast-track design study: {blob}/README.md",
        f"Simulations of every configuration: {tree}/analysis/out/configurations",
        f"Parts, prices and the three sourcing runs: {blob}/parts.csv and {tree}/sourcing",
        f"Instant quotes (OSH Cut, SendCutSend, JLCCNC): {blob}/quotes/README.md",
        f"Xometry quotes: {blob}/fab/out/xometry/tables.md",
        f"Flat-part redesign and its schedule: {blob}/flat/README.md",
        f"Room and power (CB 154): {blob}/day0/cb154-facility.md",
        "",
        "Narration: Kokoro-82M (voice af_heart), an open text-to-speech model, not a recording of a person.",
    ]
    text = "\n".join(lines)
    for ch in "<>":
        text = text.replace(ch, "")
    if len(text) > 4850:                 # the upload helper appends about 130 characters
        raise SystemExit(f"description is {len(text)} characters; YouTube allows 5,000")
    (OUT / "description.txt").write_text(text + "\n")
    (OUT / "title.txt").write_text(TITLE + "\n")
    print(f"out/description.txt: {len(text)} characters; title {len(TITLE)} characters; links at {sha[:8]}")


if __name__ == "__main__":
    main()
