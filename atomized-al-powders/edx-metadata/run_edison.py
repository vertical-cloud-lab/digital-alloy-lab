"""Edison literature checks: how often SEM/EDS files record wrong acquisition metadata (issue 159).

Prompted by the Dec 17, 2026 EDX spectra: every .msa header says 15 kV, the operator set the column
to 5 kV, and the Duane-Hunt limit of every spectrum is 5.04-5.09 keV.

    python run_edison.py submit   # create the tasks, write edison/_task_ids.json (refuses to resubmit)
    python run_edison.py wait     # block until every task finishes (run in the FOREGROUND only)
    python run_edison.py fetch    # save each answer as markdown, plus the full task and trajectory as JSON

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

HERE = Path(__file__).resolve().parent / "edison"
IDS_FILE = HERE / "_task_ids.json"
TERMINAL = {"success", "fail", "failed", "cancelled", "error"}

CONTEXT = """\
Context. A university lab measured EDS spectra on uncoated, loose aluminum-alloy powders (40-110 um
spheres on carbon tape) in a field-emission SEM with an EDAX Octane Plus silicon drift detector. The
spectra were acquired in, and exported as EMSA/MAS (.msa, ISO 22029) files from, EDAX TEAM EDS v4.5
(a 2017 build). All eight exported spectra (four sample stubs, acquired within about one hour) carry
the header values BEAMKV 15.0 kV; PROBECUR 3.32 nA, which is the value the operator measured with a
Faraday cup before acquiring; REALTIME 0.0 s; ELEVANGLE 35.0 degrees next to a vendor field "TakeOff
Angle 38.7"; and an automatically identified element list that includes Tm and Br. The operator is
confident the column was set to 5 kV, the setting used to image these powders in earlier sessions.
The Duane-Hunt limit (the high-energy end of the bremsstrahlung continuum) fitted on every spectrum
is 5.04-5.09 keV (+/- 0.02 keV), the same within 60 eV on all four stubs, with only 17-43 of about
1.1 million counts above 5.5 keV. Pure Al, pure Si and MgO standards had been measured at 15 kV the
day before. Quantified in NIST DTSA-II as 15 keV spectra against those standards, the analytical
totals came out at 4-8 %.
"""

Q_PREVALENCE = CONTEXT + """
Question. How common is it for SEM images and EDS spectra to carry wrong acquisition metadata, and
what quantitative evidence is there? Metadata here means the beam energy (accelerating voltage or
landing energy), probe current, live and real time, take-off angle and working distance,
magnification or pixel size, and detector energy calibration. Look for: (1) audits or surveys of
microscope and microanalysis metadata (in instrument files, in shared or published data sets and
repositories, and in papers), with error or omission rates; (2) interlaboratory comparisons and
round robins in SEM/EDS and EPMA where wrong or inconsistent parameters, entered by the operator or
supplied by the software, explained outlying results; (3) the measured accuracy of the nominal
accelerating voltage, magnification or scale, and probe current against calibration standards (for
example Duane-Hunt checks of the high voltage, or magnification calibration against reference
materials), with typical and worst-case errors; (4) published cases where the beam energy recorded
by an EDS system disagreed with the actual landing energy, and why: EDS software that is not
interfaced with the SEM, so that kV, current and geometry are typed in by hand or carried over from
an earlier session; beam deceleration or stage bias; specimen charging; high-voltage
miscalibration; (5) how often automatic peak identification lists wrong elements. Say which of these
are documented with numbers and which only as warnings or anecdotes. Give numbers with units, and
DOIs.
"""

Q_CHECK_AND_FIX = CONTEXT + """
Question. (1) How is the Duane-Hunt limit used to check the incident beam energy recorded with an EDS
spectrum? How accurately can it be fitted from a silicon drift detector spectrum (in eV); how do
pulse pile-up, incomplete charge collection, low count rates in the high-energy tail, and specimen
charging shift it; and what do NIST's guidance (Newbury and Ritchie; DTSA-II) and ISO standards for
EDS (for example ISO 22309 and ISO 15632) say about checking it routinely? (2) When the header of a
spectrum file records the wrong beam energy, what is recommended practice for the raw files and the
analysis? Should the operator edit the raw file, or keep it unchanged and record the correction
separately (data-integrity and FAIR guidance for instrument data, such as ALCOA+ and the EMSA/MAS
keyword set)? Can such spectra still be quantified correctly, for example against standards measured
at the true beam energy, or by standardless or peak-to-background methods, and with what accuracy
at 5 keV for Al K, Si K and Mg K? (3) How do EDS acquisition programs (EDAX TEAM or APEX, Oxford
AZtec, Bruker ESPRIT, Thermo Fisher Pathfinder) obtain the beam energy, probe current and geometry
they write into a spectrum: from a microscope interface, or from values the user enters, and is a
stale or default value a documented failure? Give numbers with units, and DOIs.
"""

TASKS = {
    "literature_high_metadata_error_prevalence": (JobNames.LITERATURE_HIGH, Q_PREVALENCE),
    "literature_duane_hunt_check_and_raw_file_practice": (JobNames.LITERATURE, Q_CHECK_AND_FIX),
}


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit():
    if IDS_FILE.exists():
        sys.exit(f"{IDS_FILE.name} already exists; refusing to resubmit")
    HERE.mkdir(parents=True, exist_ok=True)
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


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "35")), poll=90):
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
        env = data.get("environment_frame") or {}
        state = (env.get("state") or {}).get("state") or {}
        resp = (state.get("response") or {}).get("answer") or {}
        answer = resp.get("formatted_answer") or resp.get("answer") or ""
        if not answer:
            answer = data.get("formatted_answer") or data.get("answer") or ""
        (HERE / f"{key}.md").write_text(scrub(f"# {key}\n\nEdison task `{task_id}` ({status}).\n\n"
                                              f"## Query\n\n{TASKS[key][1]}\n\n## Answer\n\n{answer}\n"))
        (HERE / f"{key}_trajectory.json").write_text(json.dumps(data, indent=1) + "\n")
        print(key, status, len(answer), "chars", flush=True)


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
