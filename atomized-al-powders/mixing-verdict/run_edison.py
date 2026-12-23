"""Edison rubber duck: does the u23y78 EDS result show the mixed charge failed to homogenize? (issue 159)

u23y78 is the Oct 2, 2026 run: the lab's own atomized "4047" powder packed in a hollow Al 6063 bar with a 6063
plug, melted and ultrasonically atomized. Its 5 kV EDS Si sits below the straight line between the end members.
Sterling asked whether that is inconclusive or a clear failure to mix, and to rubber-duck it with Edison.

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
Context (a university lab, December 2026). An AMAZEMET rePowder ultrasonic atomizer melts a charge in a small
induction-heated, boron-nitride-coated graphite crucible under argon (oxygen about 20 ppm) and pours it through a
nozzle onto a vibrating plate (about 40 kHz, pure Mo plate).

The charge (run of Oct 2, product lot u23y78): a hollow Al 6063 bar ("cup", 35.9 g, weighed) filled with 8.0 g
(weighed) of the lab's own ultrasonically atomized powder logged as Al 4047 (lot 9fxeqt: unsieved, roughly
30-250 um particles with native oxide skins, made in training runs three days earlier), closed with a 6063 plug of
about 5 g (not weighed). So about 16.4 wt % powder. It was heated to an 830 C setpoint. When it melted, the
operators said: "I see something that looks like the powder might be clumped up again ... No, I think it's mixing
... as the induction happens, it mixes it a little bit". It was held molten about 2.5-3 min and poured. The pour
pressure was too high and the plate too far away, so most of the charge poured un-atomized into the catch
crucible; the analyzed powder is the part that atomized. Two days earlier, the manufacturer's trainer ran the
lab's first mixed charge (commercial AlSi10Mg powder in a 6063 cup). He overheated it "to help homogenize the
material" and, before pouring, still saw "some leftover" on one side of the melt with "a visibly thicker layer of
oxide".

Measurement. EDS at 5 kV (the X-ray range in Al is about 0.3-0.4 um) on loose, uncoated powder on carbon tape,
rastered over areas of many particles, quantified in NIST DTSA-II (XPP) against measured MgO, Al and Si standards
at 5 kV. Analytical totals 23-47 % (gaps, tape, tilted faces). Normalized results:
- lots logged as Al 4047 (9fxeqt, the lot packed into the cup; c3k0n5, a later 4047 rod run): Si 2.1-2.7 wt %,
  Mg 2.0-3.2 wt % (4047 specification: Si 11-13, Mg <= 0.10);
- the Al 6063 lot (4yghtr, a rod run four days after the mixed charge): Si 1.65-1.69, Mg 1.40-1.51 (6063
  specification: Si 0.2-0.6, Mg 0.45-0.9);
- the mixture u23y78: Si 1.50-1.51, Mg 1.39-1.72.
Net Si K-alpha / Al K-alpha peak ratios over three sessions seven weeks apart: 9fxeqt 0.0093-0.0133; 6063 lot
0.0047-0.0065; mixture 0.0054-0.0058; two further lots of unrecorded alloy that read like 6063: 0.004-0.006.
Controls on the same SEM and detector at 5 kV: polished AlSi10Mg gives Si/Al 0.084-0.085 and 11.7-11.9 wt % Si
against the same standards; a pure Al standard gives no Si. Commercial gas-atomized AlSi10Mg powder at 15 kV gave
a Si/Al about 20 % below a polished AlSi10Mg print. Size and shape (from SEM images): the mixture lot is coarse and
irregular (volume-weighted D50 about 260 um; 32 % of particles with aspect ratio >= 0.9), the 6063 lot finer and
rounder (97 um; 70 %).

The inference being tested. A straight line between the end members predicts Si 1.79 wt % (Si/Al 0.0066) for
16.4 % powder; the mixture reads 1.50 (0.0055), slightly below the 6063 lot itself. The implied powder fraction is
-0.03 +/- 0.07 (statistical error of the means only, pooled over sessions), against 0.164 charged.
"""

Q_RUBBER_DUCK = CONTEXT + """
Questions. Act as a critical reviewer; give numbers with units and DOIs.
1. Does this evidence show that the mixed charge did not homogenize, or is it inconclusive? Weigh the expected
   signal (about +0.12 wt % Si, or +14 % in Si/Al, over the 6063 lot) against effects unrelated to bulk mixing:
   particle size and shape (absorption of Si K-alpha in Al is about 9x that of Al K-alpha), surface oxide
   thickness and Mg enrichment that depend on droplet size, cooling rate and oxygen level, lot-to-lot spread for
   nominally identical rod runs, end members from different runs, a single mixture with no replicate, and the
   fact that both "4047" lots read about a fifth of nominal Si, so either the 5 kV surface signal does not track
   bulk Si in these powders or the stock is not 4047.
2. When oxide-coated Al alloy powder (tens to hundreds of um) is packed inside a solid Al container and remelted
   under argon without flux, does it coalesce into the melt? Give published metal-recovery and coalescence data
   for remelting Al powder, chips or swarf, the role of the alumina/MgO/spinel film, dross formation, and whether
   stirring (induction or mechanical), superheat or time breaks the films up.
3. Mixing and homogenization times in small induction melts (tens to hundreds of grams), electromagnetic
   stirring velocities in such crucibles, and how fast Si from an Al-Si powder (or eutectic/primary Si) dissolves
   into an Al melt at about 830 C.
4. How well does low-kV EDS on loose atomized Al-Si(-Mg) powder represent the bulk? Evidence from XPS/AES depth
   profiles or EDS on atomized Al-Si and Al-Si-Mg powders for surface Si depletion, Mg or oxide enrichment, and
   their dependence on particle size, cooling rate and atmosphere.
5. Your verdict, and the cheapest decisive experiment (for example ICP-OES of the mixture, the packed powder and
   the 6063 stock; polished cross-sections at 15 kV; sampling the un-atomized metal in the catch crucible;
   particle-by-particle EDS on sections).
"""

Q_PRECEDENT = """\
Has anyone produced alloy powder or ingots by melting a charge made of a powder packed inside a solid metal tube,
can or cup of a different alloy (a "canned" or "powder-in-cup" charge, for example aluminum-alloy powder inside an
aluminum bar, or elemental or master-alloy powder packed in a tube), then atomizing it (ultrasonic, gas, centrifugal
or other) or casting it, and checked whether the product's composition matched the charge's average and was
homogeneous? Include high-throughput alloy screening by atomization or arc/induction melting of powder blends,
and remelting of compacted or loose Al powder in induction furnaces. Report what was measured (ICP, sections, EDS),
how close the product came to the target composition, and any failures attributed to oxide films or unmelted
powder. Give DOIs.
"""

TASKS = {
    "literature_high_mixing_rubber_duck": (JobNames.LITERATURE_HIGH, Q_RUBBER_DUCK),
    "precedent_powder_in_cup_charges": (JobNames.PRECEDENT, Q_PRECEDENT),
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


def status():
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    print({k: str(c.get_task(task_id=v).status) for k, v in ids.items()}, flush=True)


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "30")), poll=60):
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
        st = str(task.status)
        env = data.get("environment_frame") or {}
        state = (env.get("state") or {}).get("state") or {}
        resp = (state.get("response") or {}).get("answer") or {}
        answer = resp.get("formatted_answer") or resp.get("answer") or ""
        if not answer:
            answer = data.get("formatted_answer") or data.get("answer") or ""
        (HERE / f"{key}.md").write_text(scrub(f"# {key}\n\nEdison task `{task_id}` ({st}).\n\n"
                                              f"## Query\n\n{TASKS[key][1]}\n\n## Answer\n\n{answer}\n"))
        (HERE / f"{key}_trajectory.json").write_text(json.dumps(data, indent=1) + "\n")
        print(key, st, len(answer), "chars", flush=True)


if __name__ == "__main__":
    {"submit": submit, "status": status, "wait": wait, "fetch": fetch}[sys.argv[1]]()
