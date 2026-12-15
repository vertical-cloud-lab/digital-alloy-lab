"""Edison checks of the novelty claims and literature values behind feedstock-mechanisms/ (issue 456).

    python run_edison.py submit   # create the tasks, write _task_ids.json (refuses to resubmit)
    python run_edison.py wait     # block until every task finishes (run in the FOREGROUND only)
    python run_edison.py fetch    # save each answer as markdown, plus metadata and the full trajectory as JSON

The API key is read from EDISON_PLATFORM_API_KEY and never printed. Trajectories are scrubbed of
e-mail addresses and phone numbers before saving, because this repo is public.
"""

import json
import os
import re
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames, TaskRequest

HERE = Path(__file__).resolve().parent
ROUND = os.environ.get("EDISON_ROUND", "1")  # round 2: the satellite precedent check, added 2026-12-15; refused with HTTP 402 twice
IDS_FILE = HERE / ("_task_ids.json" if ROUND == "1" else f"_task_ids_round{ROUND}.json")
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
Context. A university lab runs a small ultrasonic atomizer (an AMAZEMET rePOWDER: a melt stream poured
onto a vibrating plate on a sonotrode, under argon, 0.2-1.1 kg charges). With the same machine and no
per-alloy parameter search beyond the plate and booster, it has made powder of aluminum alloys (4047,
about Al-12Si; 6063) and of a nickel-aluminum bronze (UNS C63000, Cu-10Al-5Ni-4Fe). The lab wants to
use the atomizer as an instrument for a materials-science question rather than as a powder supply:
what a freezing droplet captures (solute, second phases, oxide skin) and which phase it selects, as a
function of droplet size and composition, and how that state carries into a laser powder bed fusion
(LPBF) or directed energy deposition (DED) part.
"""

Q_PRECEDENT_PHASE = CONTEXT + """
Question (precedent check). Has anyone mapped phase selection or second-phase capture as a function of
particle size (for example by sieve class) across two or more alloy families in ultrasonically
atomized metal powder? Examples of what counts: eutectic Si fraction, primary Si, Fe- or Mg-bearing
intermetallics or Si supersaturation in Al-Si powders; retained beta, martensitic beta-prime and kappa
phases in nickel-aluminum bronze powders; amorphous or metastable phases in any alloy. Answer yes or
no first, with the closest papers. Then list the closest precedents in (a) ultrasonic atomization of a
single alloy, (b) gas, centrifugal or plasma atomization, (c) drop-tube, impulse atomization or
electromagnetic levitation studies, that map microstructure or phase selection against droplet size,
and say exactly how each differs from a size-resolved map across several alloy families made on one
ultrasonic atomizer (single alloy or several; atomization type; which quantities were measured and
how; whether CALPHAD or Scheil predictions were compared). Give DOIs.
"""

Q_PRECEDENT_OXIDE = CONTEXT + """
Question (precedent check). Has anyone measured the surface oxide (thickness, composition, coverage;
for example Al2O3, MgO or MgAl2O4 on Al-Si-Mg alloys, Al2O3 or Cu2O on aluminum bronzes) or the bulk
oxygen content as a function of particle size in ultrasonically atomized metal powder, and traced it
into the oxygen content, oxide films or porosity of printed parts (LPBF or DED)? Answer yes or no
first. Then give the closest precedents in gas-atomized powder: size-resolved oxygen by inert gas
fusion across sieve classes, XPS or Auger depth profiles of oxide thickness, and any study that
compared two or more alloy families in the same way. Give the measured values with units, the
particle sizes, the method, and DOIs. Mark clearly which values are measured and which are estimated
from a specific-surface-area model (oxygen proportional to 6 t rho_oxide / (d rho_metal)).
"""

Q_YIELD_SPHERICITY = CONTEXT + """
Question (literature values). What yields and sphericities are published for ultrasonic atomization
(AMAZEMET rePOWDER and other sonotrode or vibrating-plate atomizers; also ultrasonic gas atomization
where reported) for aluminum alloys (AlSi10Mg, Al-Si, 4047, 6061 or 6063) and copper alloys
(nickel-aluminum bronze C63000, C95400 or C95800, CuCrZr, CuSn10, pure Cu)? For each, give the charge
size and: the fraction of the charge converted to powder; the fraction in common AM cuts (15-45,
20-63, 45-106 or 50-150 um); D10, D50 and D90; sphericity or circularity and the method used to
measure it (SEM image analysis, dynamic image analysis such as Camsizer or QICPIC, or a qualitative
statement); satellite fraction; and oxygen content. Give the same for gas atomization (close-coupled
and free-fall, argon or nitrogen; EIGA; plasma atomization) of the same alloys as a reference.
Tabulate with DOIs, and say which sphericity numbers can be compared with each other, since
circularity from 2D SEM images and sphericity from dynamic image analysis are not the same quantity.
Also say whether any paper reports the same ultrasonic atomizer making several alloy families without
re-tuning its parameters, and the yields it got.
"""

Q_SIZE_SOLIDIFICATION = CONTEXT + """
Question (literature values). For atomized droplets and powders of (i) hypo- and near-eutectic Al-Si
alloys (AlSi10Mg, AlSi12, 4047) and (ii) nickel-aluminum bronze (Cu-9 to 11Al-4 to 5Ni-3 to 5Fe), what
do published studies report about how microstructure and phase selection change with particle size?
Cover: cooling rate against droplet diameter (Newtonian or other heat-transfer estimates, and measured
values), nucleation undercooling against size, cell or dendrite arm spacing against size with the
fitted relation (lambda = A * cooling_rate^-n, with A and n for these alloys), primary Si against
alpha-Al dendrites against eutectic, Si supersaturation in alpha-Al and where Mg and Fe go; for
nickel-aluminum bronze, retained beta or martensitic beta-prime against alpha plus kappa phases
(kappa I to IV) as a function of particle size or cooling rate; and how Scheil-Gulliver or equilibrium
CALPHAD predictions compare with the phase fractions observed in powder. Report the particle size or
cooling rate at which phase selection switches, with values, units and DOIs, and separate measured
values from model estimates.
"""

Q_OXIDE_LPBF = CONTEXT + """
Question (literature values). What are the published values of surface oxide thickness and oxygen
content for (a) gas-atomized AlSi10Mg and Al-Si powders, (b) copper alloy powders, especially
nickel-aluminum bronze and other Al-bearing bronzes, and (c) ultrasonically atomized powders? Give the
oxide thickness by XPS or Auger (nm), the skin's composition (Al2O3, MgO, MgAl2O4, SiO2, Cu2O), bulk O
by inert gas fusion (ppm by mass), how both depend on particle size and storage humidity, and how
much oxygen fresh powder picks up from atomization in argon with 10-250 ppm O2. Then give the
measured effects of powder oxygen in LPBF and DED of these alloys: porosity, oxide films and
inclusions, spatter, melt-pool wetting, ductility and fatigue, and any thresholds used in
specifications (for example a maximum O for AlSi10Mg or copper alloy AM powder). Give values with
units and DOIs, and separate measured values from estimates.
"""

Q_PRECEDENT_SATELLITES = CONTEXT + """
Question (precedent check). Has anyone measured how the fraction of particles carrying satellites (or
other attached or irregular particles) changes with particle size, for example by sieve class or by
binned image analysis of many particles, in ultrasonically atomized metal powder, and compared that
size trend between two or more alloys with different freezing ranges (for example a near-eutectic
Al-12Si alloy against a long-freezing-range 6063 or a copper alloy such as nickel-aluminum bronze)?
The lab's own data: in one lot of each alloy, the odds that a particle carries satellites rise about
5-fold per doubling of size in nickel-aluminum bronze, about 2.7-fold in 6063, and not at all in
4047. Answer yes or no first, with the closest papers. Then list the closest precedents in (a)
ultrasonic atomization, (b) gas, water, centrifugal or plasma atomization, (c) models of satellite
formation (collisions of fine and coarse droplets in the spray, recirculating fines, solidification
time against flight time), and say exactly how each differs (single alloy or several; which size
measure; satellites counted how; whether a mechanism such as the coarse droplet staying liquid
longer was tested). Give DOIs.
"""

TASKS_ROUND2 = {"precedent_satellites_by_size_across_alloys": (JobNames.PRECEDENT, Q_PRECEDENT_SATELLITES)}

TASKS = {
    "precedent_size_resolved_phase_selection": (JobNames.PRECEDENT, Q_PRECEDENT_PHASE),
    "precedent_size_resolved_oxide_skin": (JobNames.PRECEDENT, Q_PRECEDENT_OXIDE),
    "literature_high_yield_sphericity": (JobNames.LITERATURE_HIGH, Q_YIELD_SPHERICITY),
    "literature_high_size_dependent_solidification": (JobNames.LITERATURE_HIGH, Q_SIZE_SOLIDIFICATION),
    "literature_high_oxide_skin_lpbf": (JobNames.LITERATURE_HIGH, Q_OXIDE_LPBF),
}


if ROUND == "2":
    TASKS = TASKS_ROUND2


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit():
    if IDS_FILE.exists():
        sys.exit(f"{IDS_FILE.name} already exists; refusing to resubmit")
    c = client()
    ids, jobs = {}, {}
    for key, (job, query) in TASKS.items():
        try:
            ids[key] = str(c.create_task(TaskRequest(name=job, query=query)))
            jobs[key] = str(job)
        except Exception as exc:  # fall back to LITERATURE if a job type is unavailable
            print(key, job, "failed:", type(exc).__name__, "- retrying as LITERATURE", flush=True)
            ids[key] = str(c.create_task(TaskRequest(name=JobNames.LITERATURE, query=query)))
            jobs[key] = str(JobNames.LITERATURE)
        print(key, jobs[key], ids[key], flush=True)
    IDS_FILE.write_text(json.dumps({"submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "jobs": jobs, "tasks": ids}, indent=2) + "\n")


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "45")), poll=120):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    deadline = time.time() + max_minutes * 60
    while True:
        statuses = {}
        for k, v in ids.items():
            try:
                statuses[k] = str(c.get_task(task_id=v).status)
            except Exception as exc:
                statuses[k] = f"poll-error:{type(exc).__name__}"
        print(time.strftime("%H:%M:%S", time.gmtime()), statuses, flush=True)
        if all(s in TERMINAL for s in statuses.values()) or time.time() > deadline:
            return
        time.sleep(poll)


def fetch():
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    for key, task_id in ids.items():
        task = c.get_task(task_id=task_id)
        data = task.model_dump(mode="json")
        answer = scrub(data.get("formatted_answer") or data.get("answer") or "")
        meta = {k: data.get(k) for k in ("task_id", "status", "job_name", "created_at", "query",
                                          "has_successful_answer", "total_cost", "total_queries")}
        (HERE / f"{key}.json").write_text(json.dumps(meta, indent=2) + "\n")
        if answer:
            (HERE / f"{key}.md").write_text(
                f"# Edison {meta['job_name']} result: {key}\n\n"
                f"**Task ID:** `{task_id}`  \n**Status:** {meta['status']}\n\n"
                f"<details><summary>Query</summary>\n\n```text\n{meta['query']}\n```\n\n</details>\n\n"
                f"{answer}\n")
        verbose = scrub(c.get_task(task_id=task_id, verbose=True).model_dump(mode="json"))
        (HERE / f"{key}_trajectory.json").write_text(json.dumps(verbose, indent=1, default=str) + "\n")
        print(key, meta["status"], len(answer), "chars", flush=True)


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
