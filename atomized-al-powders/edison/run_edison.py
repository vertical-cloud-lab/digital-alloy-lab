"""Edison literature checks for the Dec 17, 2026 SEM/EDX session on the atomized Al powders (issue 159).

    python run_edison.py submit   # create the tasks, write _task_ids.json (refuses to resubmit)
    python run_edison.py wait     # block until every task finishes (run in the FOREGROUND only)
    python run_edison.py fetch    # save each answer as markdown, plus metadata and the full trajectory as JSON

The API key is read from EDISON_PLATFORM_API_KEY and never printed. Everything saved goes through
scripts/edison_redact.py first, because this repo is public.
"""

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames, TaskRequest

sys.path.insert(0, str(next(p / "scripts" for p in Path(__file__).resolve().parents
                            if (p / "scripts" / "edison_redact.py").is_file())))
from edison_redact import scrub  # noqa: E402

HERE = Path(__file__).resolve().parent
IDS_FILE = HERE / "_task_ids.json"
TERMINAL = {"success", "fail", "failed", "cancelled", "error"}

CONTEXT = """\
Context. A university lab made aluminum alloy powder on a small ultrasonic atomizer (an AMAZEMET
rePOWDER: a melt stream poured onto a vibrating molybdenum or carbon-fiber plate, under argon with
13-140 ppm O2). Three powders were examined: 4047 (about Al-12Si), 6063 (Al-0.5Mg-0.4Si) and a mixed
melt of 4047 powder packed inside a hollowed 6063 bar. Particles are mostly spherical, 40-110 um. For
SEM/EDS the as-atomized powder was sprinkled on double-sided carbon tape on an aluminum stub, with no
conductive coating, and examined on a field-emission SEM at 15 kV and 3.3 nA (a current chosen for
EDS) with an EDAX Octane Plus SDD at 35 degrees elevation. Spectra were quantified in NIST DTSA-II
(XPP matrix correction) against measured MgO, pure Al and pure Si standards. The analytical totals
came out at only 4-8 %, and the normalized Si of the 4047 powders at about 3.5 wt %, far below the
11-13 wt % of the alloy.
"""

Q_CHARGING = CONTEXT + """
Question. In secondary-electron images of these uncoated powders, a few individual particles, which
look metallic, appear very bright while the whole region around each one goes dark (not the usual
faint halo or streaks of charging), and some show a moving, "lava flowing" contrast over their surface
while being imaged. What mechanisms explain this in metal powders, and in aluminum alloy powders in
particular? Cover: (1) particles that are electrically floating because their native oxide (Al2O3,
or MgO and MgAl2O4 on Mg-bearing alloys such as 6063; typical thicknesses), adhesive of the carbon
tape, or stacking on other particles isolates them from ground, and how much contact resistance an
oxide skin of a few nm gives; (2) how a negatively charged floating particle becomes bright while
its surroundings go dark (local fields deflecting or retarding secondary electrons from neighbors,
voltage contrast, detector type: Everhart-Thornley versus through-the-lens or in-lens); (3) what
produces moving or flowing contrast on a charging particle (charge spreading or trapping in a thin
oxide, surface discharge and breakdown, hydrocarbon contamination or the tape's adhesive creeping
under the beam, beam heating); (4) how charging and the reduced landing energy it causes show up in
EDS (Duane-Hunt limit below the beam energy, k-ratios, analytical totals, peak-to-background) and
how much a few hundred volts or a few kV of surface potential changes Al K and Si K intensities at 15
kV; (5) practical fixes and their trade-offs for powder SEM/EDS: carbon or metal coating (thickness
and its effect on Al, Si, Mg and O quantification), conductive carbon or copper tape and pressing
powder into indium foil, mounting in conductive epoxy and polishing, lower beam current or
voltage, low-vacuum or variable-pressure mode, charge-compensation gas. Give values with units and
DOIs, and say which statements come from aluminum or other metal powders and which from insulators
in general.
"""

Q_EDS_POWDER = CONTEXT + """
Question. (a) How accurate is standards-based EDS quantification (ZAF or phi-rho-z, for example XPP
or PAP in DTSA-II) on loose, uncoated spherical metal particles much larger than the electron range,
measured as an area scan over many particles at 15 kV? Give published analytical totals and the
relative errors for light elements, especially Si K in an Al matrix, whose absorption in Al is strong
(Si K-alpha lies above the Al K edge), and Mg K. What do particle-geometry effects (local tilt,
shadowing by neighboring particles, the support between particles) and different
working distances or detector geometry between standards and unknowns do to the totals and to
Si/Al and Mg/Al ratios? Which methods correct for them (peak-to-background quantification, the
Small/Newbury/Armstrong particle analyses, normalization), and how much better do they do? Is a
polished cross-section of powder in a mount, or ICP-OES after digestion, the accepted route to bulk
composition? (b) When two aluminum alloys are melted together (here 4047 powder inside a 6063
shell, a few minutes at 810-840 C under argon before pouring), how quickly does the melt homogenize,
should powder made from it follow a linear rule of mixtures in Si, Mg and Fe, and how much Mg is
lost by evaporation or oxidation during induction melting and atomization of Al-Mg-Si alloys? Give
values with units and DOIs.
"""

TASKS = {
    "literature_high_powder_charging_sem": (JobNames.LITERATURE_HIGH, Q_CHARGING),
    "literature_eds_on_loose_powder_and_mixed_melt": (JobNames.LITERATURE, Q_EDS_POWDER),
}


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


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "40")), poll=120):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    t0 = time.time()
    while True:
        statuses = {}
        for k, v in ids.items():
            try:
                statuses[k] = str(c.get_task(task_id=v).status)
            except Exception as exc:  # transient API errors: keep polling
                statuses[k] = f"error-polling ({type(exc).__name__})"
        print(time.strftime("%H:%M:%S"), statuses, flush=True)
        if all(s in TERMINAL for s in statuses.values()):
            return
        if time.time() - t0 > max_minutes * 60:
            print("giving up waiting; fetch later", flush=True)
            return
        time.sleep(poll)


def fetch():
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    for key, task_id in ids.items():
        task = c.get_task(task_id=task_id, verbose=True)
        data = scrub(task.model_dump(mode="json"))
        status = str(task.status)
        answer = ""
        env = data.get("environment_frame") or {}
        state = (env.get("state") or {}).get("state") or {}
        resp = state.get("response") or {}
        answer = (resp.get("answer") or {}).get("formatted_answer") or (resp.get("answer") or {}).get("answer") or ""
        if not answer:
            answer = data.get("formatted_answer") or data.get("answer") or ""
        (HERE / f"{key}.md").write_text(scrub(f"# {key}\n\nEdison task `{task_id}` ({status}).\n\n"
                                              f"## Query\n\n{TASKS[key][1]}\n\n## Answer\n\n{answer}\n"))
        (HERE / f"{key}_trajectory.json").write_text(json.dumps(data, indent=1) + "\n")
        print(key, status, len(answer), "chars", flush=True)


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
