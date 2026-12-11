"""The decision video's YouTube title and description (PR 294), built from the same files as the video.

    /tmp/venv/bin/python describe.py        # out/description.txt and out/title.txt

Chapters come from out/chapters.txt (compose.py plan), the six configurations from configs.py, the estimates from
facts.py's status column. YouTube rejects '<' and '>' in a description and stops at 5,000 characters, so both are
checked here. The upload helper (youtube/yt_service.py on main) appends the link to the comment that asked for it.
"""
from __future__ import annotations

from pathlib import Path

import configs as CF
import facts as FA
from facts import date_s, usd_range

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
BRANCH = "claude/ft-decision-video-20261211"
REPO = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
TREE = f"{REPO}/tree/{BRANCH}/desktop-lpbf/fast-track"
BLOB = f"{REPO}/blob/{BRANCH}/desktop-lpbf/fast-track"

TITLE = "Desktop LPBF fast track: which machine, laser and parts route? (decision video, PR 294)"

ESTIMATE_WORDS = {
    "L1v1.lead_weeks": "a new 300 W laser's lead time (10 to 12 weeks, by IPG's other quote)",
    "chiller.price": "the chiller's price ($1,000 to $2,500)",
    "o2.cube": "the vacuum cube's oxygen level (under 100 ppm, on paper)",
    "o2.pr266": "the full machine's oxygen level",
    "pr266.weeks": "the full machine's weeks to first prints",
    "prc.price": "the PRC lasers' price, duty and lead time (sold by quote)",
}


def config_lines():
    out = []
    for c in CF.build():
        total = usd_range(*c["total"]) if c["total"] is not None else usd_range(*c["rest"]) + " + the laser"
        fc = f"{date_s(c['fc'][0])} to {date_s(c['fc'][1])}" if c.get("fc") else "no date until the laser is quoted"
        if c.get("fc_est") and c.get("fc"):
            fc += " (estimate)"
        route = {"a": "machined at BYU", "b": "flat parts cut at OSH Cut's rush"}[c["route"]]
        mach = "FT-1V, vacuum cube" if c["id"] == "F" else "FT-1"
        out.append(f"{c['id']}  {c['name']}: {mach}, {c['laser_s']}, {route}. {total}; first coupons {fc}.")
    return out


def main():
    chapters = (OUT / "chapters.txt").read_text().strip().splitlines()
    est = [ESTIMATE_WORDS.get(k, k) for k in FA.F.estimates()] if hasattr(FA.F, "estimates") else []
    if not est:
        est = [v for k, v in ESTIMATE_WORDS.items()]
    lines = [
        "Which machine, which laser, and which way to make the parts? A decision video for the desktop laser powder "
        "bed fusion (LPBF) fast track in vertical-cloud-lab/digital-alloy-lab, pull request 294: cost, schedule, "
        "performance and risk for each option, six configurations side by side, and a recommendation. Every number "
        "on screen is read from the repository's files as of 2026-12-11.",
        "",
        "Chapters",
        *chapters,
        "",
        "The six configurations (cost low to high, nearest $500; first coupons for an order on Monday, Dec 14, 2026, "
        "early to late end; B is the base and each other one changes one thing):",
        *config_lines(),
        "",
        "Recommendation: B. Build FT-0 and grow it into FT-1; buy the planned used 400 W laser if its seller confirms "
        "it; have the flat parts cut at rush speed; two people in the shop for the first two weeks. If the laser is "
        "gone or the 208/240 V circuit will be late, switch to C (the 200 W backup on 120 V).",
        "",
        "Still estimates (marked on screen): " + "; ".join(est) + "; the approvals' turnaround; D's shipping time.",
        "",
        "Simulations: the configuration-simulation run stopped early, so the video uses its partial results: the "
        "process window and build rate per laser (Eagar-Tsai melt-pool model; AlSi10Mg calibrated on 15 published "
        "tracks, 316L an estimate), and the gas-flow and powder numbers it collected from simulations already in the "
        "repository. Its structure, per-laser thermal, power-and-cooling and new CFD cases never ran, so none is shown.",
        "",
        "Sources (public, in the repository):",
        f"Video pipeline, data tables and narration text: {TREE}/video/decision",
        f"The fast-track design study: {BLOB}/README.md",
        f"Parts, prices and listings: {BLOB}/parts.csv and {TREE}/sourcing",
        f"Instant quotes (OSH Cut, SendCutSend, JLCCNC): {BLOB}/quotes/README.md",
        f"Flat-part redesign and its schedule: {BLOB}/flat/README.md",
        f"Simulation results (partial): {TREE}/analysis/out/configurations",
        f"Room and power (CB 154): {BLOB}/day0/cb154-facility.md",
        "",
        "Narration: Kokoro-82M (voice af_heart), an open text-to-speech model, not a recording of a person. "
        "Assembly animations from the CadQuery model, with occluding parts ghosted and the joint's visibility measured.",
    ]
    text = "\n".join(lines)
    for ch in "<>":
        text = text.replace(ch, "")
    if len(text) > 4900:
        raise SystemExit(f"description is {len(text)} characters; YouTube allows 5,000")
    (OUT / "description.txt").write_text(text + "\n")
    (OUT / "title.txt").write_text(TITLE + "\n")
    print(f"out/description.txt: {len(text)} characters; title {len(TITLE)} characters")


if __name__ == "__main__":
    main()
