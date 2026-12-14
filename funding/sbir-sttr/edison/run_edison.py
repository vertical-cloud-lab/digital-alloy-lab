"""Edison literature-and-programs searches behind funding/sbir-sttr/ (issue 437).

    python run_edison.py submit   # create the tasks, write _task_ids.json
    python run_edison.py wait     # block until every task finishes (run in the foreground only)
    python run_edison.py fetch    # save each answer as markdown, plus metadata and the full trajectory as JSON

The API key is read from EDISON_PLATFORM_API_KEY and never printed. E-mail addresses and phone
numbers are scrubbed from everything saved.
"""

import json
import os
import re
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames, TaskRequest

HERE = Path(__file__).resolve().parent
IDS_FILE = HERE / "_task_ids.json"
TERMINAL = {"success", "fail", "failed", "cancelled", "error"}
REDACTIONS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email redacted]"),
    (re.compile(r"(?i)\b(?:tel|phone|fax)\b\.?:?\s*[\d\s().+-]{7,}\d"), "[phone redacted]"),
    (re.compile(r"\+\d[\d\s().-]{8,}\d"), "[phone redacted]"),
]


def scrub(obj):
    if isinstance(obj, str):
        for pattern, repl in REDACTIONS:
            obj = pattern.sub(repl, obj)
        return obj
    if isinstance(obj, list):
        return [scrub(v) for v in obj]
    if isinstance(obj, dict):
        return {k: scrub(v) for k, v in obj.items()}
    return obj


CONTEXT = """\
Context. A university materials lab (Brigham Young University, Utah, USA) works on: (1) a low-cost
desktop laser powder bed fusion (LPBF) machine for small-batch alloy screening, with in-situ
monitoring (layer camera, coaxial photodiode, acoustic emission), closed-loop control, argon
cross-flow and inert-gas recirculation, and qualification of small printed parts; (2) a catalog of
real aerospace parts made by metal additive manufacturing, with CAD reconstructions to print small
test versions; (3) alloy design and powder: an ultrasonic atomizer making gram-to-kilogram lots of
new aluminum and copper alloy powders, CALPHAD screening, and Bayesian optimization over function
networks to choose experiments (aluminum alloys for LPBF made with fewer critical minerals);
(4) a self-driving, remotely operated "vertical cloud lab" with robots, cameras and a digital twin.
"""

PROGRAMS_QUERY = CONTEXT + """
Question. Which U.S. federal Small Business Innovation Research (SBIR) and Small Business
Technology Transfer (STTR) topics and awards, from 2020 to the present, have funded work like
(1)-(4) above? For each area, name the agencies and components (Air Force/AFWERX, Navy, Army, DLA,
MDA, DARPA, OSD, NASA, DOE including the Advanced Materials and Manufacturing Technologies Office,
NSF, NIST, others), example topic numbers and titles, typical Phase I and Phase II sizes, example
small-business awardees and their university or national-lab partners, and what came of the work
(Phase II, Phase III, products, papers). Point out recurring topic themes that a small business
partnered with a university lab could target next: for example low-cost or reduced-volume LPBF,
in-situ process monitoring and closed-loop control, feedstock powder production and
qualification, AI or Bayesian-optimization-guided alloy design for additive manufacturing,
qualification and certification of AM aerospace parts, and autonomous or self-driving
laboratories. Cite topic pages, award records and papers that acknowledge SBIR/STTR funding.
"""

STATUS_QUERY = """\
Question. The U.S. SBIR and STTR programs' statutory authority expired on September 30, 2025.
What happened after that, up to the most recent information available? Specifically: (a) was the
authority extended or reauthorized, by which bill (number and title), on what date was it signed,
and for how long; (b) what changed in the reauthorization compared with the 2022 SBIR and STTR
Extension Act, for example foreign-ownership and foreign-ties due diligence, Phase I and Phase II
award sizes or guidelines, new award types (such as a "strategic breakthrough" award), limits on
companies with many awards, the minimum share of STTR work at the research institution, the
commercialization benchmarks, and agency allocation percentages; (c) did any agencies pause
solicitations or awards during the lapse, and which have since resumed (DoD components, NASA, DOE,
NSF, NIH, NIST, USDA, DHS, DOT); and (d) what do analysts or practitioners say the changes mean for
a university faculty member partnering with a small business. Cite the SBA (sbir.gov), agency
notices, Congress.gov, the Federal Register and reputable news sources, with dates.
"""

TASKS = {
    "programs_literature_high": (JobNames.LITERATURE_HIGH, PROGRAMS_QUERY),
    "status_literature_high": (JobNames.LITERATURE_HIGH, STATUS_QUERY),
}


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit():
    c = client()
    ids = {}
    for key, (job, query) in TASKS.items():
        ids[key] = str(c.create_task(TaskRequest(name=job, query=query)))
        print("submitted", key, flush=True)
    IDS_FILE.write_text(json.dumps({"submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "tasks": ids}, indent=2) + "\n")


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "45")), poll=120):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    t0 = time.time()
    while True:
        statuses = {k: str(c.get_task(task_id=v, lite=True).status) for k, v in ids.items()}
        print(time.strftime("%H:%M:%S"), statuses, flush=True)
        if all(s in TERMINAL for s in statuses.values()) or time.time() - t0 > max_minutes * 60:
            return statuses
        time.sleep(poll)


def fetch():
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    for key, task_id in ids.items():
        task = c.get_task(task_id=task_id)
        data = task.model_dump(mode="json") if hasattr(task, "model_dump") else dict(task)
        answer = scrub(data.get("formatted_answer") or data.get("answer") or "")
        meta = {k: data.get(k) for k in ("task_id", "status", "job_name", "created_at", "query",
                                          "has_successful_answer", "total_cost", "total_queries")}
        meta = scrub(meta)
        (HERE / f"{key}.json").write_text(json.dumps(meta, indent=2) + "\n")
        if answer:
            (HERE / f"{key}.md").write_text(
                f"# Edison {meta.get('job_name')}: {key}\n\n"
                f"Task `{task_id}`, status {meta.get('status')}.\n\n"
                f"<details><summary>Query</summary>\n\n```text\n{meta['query']}\n```\n\n</details>\n\n"
                f"{answer}\n")
        verbose = scrub(c.get_task(task_id=task_id, verbose=True).model_dump(mode="json"))
        (HERE / f"{key}_trajectory.json").write_text(json.dumps(verbose, indent=1, default=str) + "\n")
        print(key, meta["status"], len(answer), "chars", flush=True)


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
