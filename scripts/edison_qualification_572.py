"""One Edison literature query for issue 572: specimen counts, costs and times for qualifying metal AM parts.

    python scripts/edison_qualification_572.py submit   # create the task, save its id
    python scripts/edison_qualification_572.py wait     # block (foreground) until it finishes, max ~50 min
    python scripts/edison_qualification_572.py fetch    # save the answer and the full trajectory, redacted

Outputs go to qualification/edison/. E-mail addresses and phone numbers are scrubbed with
scripts/edison_redact.py before anything is written (CLAUDE.md, "This repository is public").
"""

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from edison_redact import scrub  # noqa: E402

OUT = ROOT / "qualification" / "edison"
IDS = OUT / "_task_id.json"
JOB = "LITERATURE_HIGH"

QUERY = (
    "For metal additive manufacturing (mainly laser powder bed fusion) of aerospace parts, what specimen "
    "counts, costs and calendar times do published sources give for material, process and part "
    "qualification? Please answer in three parts and give every number with its source. "
    "(1) Specimen counts: the minimum number of specimens, powder lots (or heats), builds and machines "
    "required for A-basis, B-basis and S-basis design values (or equivalent statistically based design "
    "values) by MMPDS (Chapter 9, including its additive manufacturing data requirements), NASA-STD-6030 "
    "and NASA-STD-6033 (and their predecessors MSFC-STD-3716 and MSFC-SPEC-3717: qualified material "
    "process, material property suite, process control reference distribution, witness specimens per "
    "build), FAA AC 33.15-3 or other FAA/EASA AM guidance (EASA CM-S-008), the USAF structures bulletin "
    "EZ-SB-19-01, ECSS-Q-ST-70-80C, and the reduced counts allowed by equivalency (CMH-17/MMPDS style "
    "equivalence to an existing database) or point-design routes. Include LPBF Ti-6Al-4V, Inconel 625 or "
    "718, AlSi10Mg and CoCr where data exist. "
    "(2) Per-test costs and durations: published or reported per-specimen cost and turnaround for "
    "tensile (ASTM E8/E21), high- and low-cycle fatigue (E466/E606), fracture toughness (E399/E1820), "
    "fatigue crack growth (E647), chemistry including oxygen, nitrogen and hydrogen, density, "
    "metallography and X-ray CT of LPBF coupons and parts. "
    "(3) Program-level totals: the reported total cost and duration of qualifying an AM material, "
    "machine or part, for example NASA RS-25 or RL10 printed injectors, the Space Dynamics Laboratory / "
    "Velo3D titanium propellant tank (SmallSat 2024), the GE LEAP fuel nozzle and GE90 T25 housing, the "
    "Airbus/Arconic A350 titanium brackets, US Air Force F-22 or other depot sustainment AM parts, and "
    "AlSi10Mg CubeSat RF parts such as feed horns; and the cost and duration of part-level tests such as "
    "proof and burst, pressure cycling, random vibration, thermal vacuum, and rocket-engine hot fire."
)


def client() -> EdisonClient:
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if IDS.exists():
        print("already submitted:", json.loads(IDS.read_text())["task_id"])
        return
    task_id = client().create_task({"name": getattr(JobNames, JOB), "query": QUERY})
    rec = {"task_id": str(task_id), "job_name": getattr(JobNames, JOB).value, "query": QUERY,
           "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "issue": 572}
    IDS.write_text(json.dumps(rec, indent=2) + "\n")
    print("submitted", rec["task_id"])


def wait(max_minutes: float = 50.0, interval: int = 120) -> None:
    c = client()
    task_id = json.loads(IDS.read_text())["task_id"]
    t0 = time.time()
    while True:
        status = str(c.get_task(task_id=task_id, verbose=True).status)
        print("status:", status, f"({(time.time() - t0) / 60:.1f} min)", flush=True)
        if status in {"success", "fail", "failed", "cancelled", "error"}:
            return
        if time.time() - t0 > max_minutes * 60:
            print("still running; fetch later", flush=True)
            return
        time.sleep(interval)


def fetch() -> None:
    c = client()
    rec = json.loads(IDS.read_text())
    task_id = rec["task_id"]
    verbose = c.get_task(task_id=task_id, verbose=True)
    status = str(verbose.status)
    raw = scrub(verbose.model_dump(mode="json"))
    (OUT / "trajectory.json").write_text(json.dumps(raw, indent=1, default=str) + "\n")
    resp = c.get_task(task_id=task_id)
    answer = getattr(resp, "formatted_answer", None) or getattr(resp, "answer", None) or ""
    has_ok = getattr(resp, "has_successful_answer", None)
    header = (
        f"# Edison {rec['job_name']} answer for issue 572\n\n"
        f"task_id: {task_id}\nstatus: {status}\nhas_successful_answer: {has_ok}\n"
        f"submitted_utc: {rec['submitted_utc']}\n"
        f"fetched_utc: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n\n"
        "## Query\n\n" + rec["query"] + "\n\n## Answer\n\n"
        "Unverified literature-agent output: check each number against its cited source before use.\n"
        "The full trajectory is in trajectory.json beside this file.\n\n"
    )
    (OUT / "answer.md").write_text(header + scrub(str(answer)) + "\n")
    rec["status"] = status
    rec["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    IDS.write_text(json.dumps(rec, indent=2) + "\n")
    print(f"{status}: {len(str(answer))} chars saved")


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
