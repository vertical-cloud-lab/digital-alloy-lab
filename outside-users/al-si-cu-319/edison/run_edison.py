"""Edison literature queries for re-atomizing off-size powder, shot and chips, and the oxygen each pass adds
(PR 481, issue 480).

    python run_edison.py submit   # create the tasks, write _task_ids.json (refuses to resubmit)
    python run_edison.py status   # one status check per task, no waiting
    python run_edison.py wait     # block until every task finishes (run in the FOREGROUND only)
    python run_edison.py fetch    # save each answer as markdown, plus metadata and the full trajectory as JSON

The API key is read from EDISON_PLATFORM_API_KEY and never printed. Everything written is scrubbed of e-mail
addresses and phone numbers by scripts/edison_redact.py, because this repo is public.
"""

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames, TaskRequest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(p / "scripts" for p in HERE.parents if (p / "scripts" / "edison_redact.py").is_file())))
from edison_redact import scrub  # noqa: E402

IDS_FILE = HERE / "_task_ids.json"
TERMINAL = {"success", "fail", "failed", "cancelled", "error"}

CONTEXT = """\
Context. A university lab runs a small AMAZEMET rePOWDER ultrasonic atomizer. An induction furnace melts a
170-1,100 g charge in a 225 cm3 graphite crucible (boron-nitride coated, with a graphite sealing or stopper rod on
its axis). About 0.2 bar of argon over-pressure pours the melt through a 0.5-0.7 mm graphite nozzle onto a
molybdenum plate on a 40 kHz sonotrode, in an argon-filled chamber whose O2 sensor has read 18-1,000 ppm before
pours and 140-350 ppm during them. One pass turns about 5-30 % of the charge into 15-63 um powder. The rest is
63-250 um powder, coarser shot, metal left in the crucible or poured unatomized, and (when charges are machined)
dry machining chips. The lab next plans to atomize a 319-type Al-Si-Cu casting alloy (about 6.5 Si, 3.5 Cu wt %)
for laser powder bed fusion, and wants to re-charge the off-size powder, shot, leftovers and chips in later runs.
Oxygen and hydrogen pickup per re-melt pass is the main concern.
"""

Q_RECYCLING_ATOMIZATION = CONTEXT + """
Question. How do powder producers and researchers recycle off-size powder (oversize and fines), atomizer skull,
shot, splats and failed-run metal back into atomization (gas, close-coupled, EIGA, plasma, centrifugal and
ultrasonic)? For each route, give: how it is charged (directly, compacted into briquettes, canned, blended with
virgin ingot and at what ratio, or sent to a secondary smelter instead); the fraction of the off-size material that
makes it back into powder; and what each re-melt pass does to oxygen, nitrogen and hydrogen, inclusions and oxide
films, and the powder yield and size distribution. Focus on aluminum alloys (AlSi10Mg, AlSi7Mg, Al-Si-Cu such as
AlSi9Cu3, 2xxx, 6061), with Ti-6Al-4V, nickel superalloys and steels as reference. Give values with units, the
number of passes, blend ratios and DOIs, and mark each value as measured or estimated.
"""

Q_OXYGEN_REMELT = CONTEXT + """
Question. When aluminum alloy powder (10-250 um, carrying a native Al2O3 film a few nm thick) or dry machining chips
are re-melted under argon and re-atomized, how much oxygen and hydrogen go into the melt and into the new powder?
Cover: (1) oxide film thickness and bulk O against particle size and chip thickness, and how humidity and storage
change them (hydroxide, boehmite, adsorbed water); (2) what happens to the oxide shells of re-melted particles:
whether they dissolve, float to the surface as dross, settle, stick to the crucible, or survive in the melt as
entrained double oxide films (bifilms) or inclusions, and how much of that oxide ends up in powder made from the
melt; (3) measured O in metal or powder after 1, 2, 3 or more re-melt or reuse cycles; (4) the oxidation rate of a
quiescent Al melt surface in argon with 10-1,000 ppm O2 (mass per area per time), and of a falling stream and
droplets; (5) the effect of holding time, superheat, skimming, ceramic foam filtration, argon rotary degassing and
chloride or fluoride salt fluxes on removing oxide and hydrogen; (6) the melt loss or dross fraction when melting
powder or chips compared with solid ingot. Values with units and DOIs; mark each as measured or estimated.
"""

Q_CHIPS = CONTEXT + """
Question. Recycling aluminum machining chips: compare re-melting (loose chips, cold-pressed briquettes or pucks,
with and without salt flux, in induction or resistance furnaces, and charged into an existing melt or melted from
cold) with solid-state routes (cold compaction plus hot extrusion, ECAP, spark plasma sintering or hot pressing,
friction-stir consolidation). For each route give: the metal yield (% of chip mass recovered as sound metal); the
oxygen and hydrogen of the product; the compaction pressure and green density used for briquettes; the minimum
green density that keeps briquettes from floating, oxidizing internally or failing to melt; and whether the chips
were cut dry or with cutting fluid and how they were cleaned (solvent degreasing, drying or de-coating at what
temperature). Focus on Al-Si casting alloys (A356, A319, AlSi9Cu3) and 6xxx wrought alloys. Values with units and
DOIs; mark each as measured or estimated.
"""

Q_INDUCTION_POWDER = CONTEXT + """
Question. Induction heating and melting of metal powder: how well does a 1-100 kHz induction field couple to loose
powder, to cold-pressed compacts and to a solid billet, as a function of particle size against the electromagnetic
skin depth, the compact's relative density, and the oxide film that insulates particle from particle (especially
aluminum powder with its Al2O3 film)? Is there a green density or particle-contact level above which eddy currents
circulate across a compact? How do practitioners melt powder or chips in an induction furnace: a graphite crucible
acting as susceptor, a conductive container (a can or cup of the same alloy), a liquid heel, or adding powder into
an existing melt? Include small jewelry and dental induction casting furnaces (Indutherm-type) with graphite
crucibles if anything is published. Values with units and DOIs.
"""

Q_O_LIMITS = CONTEXT + """
Question. What oxygen, hydrogen and moisture limits are published or specified for aluminum alloy powder for laser
powder bed fusion (AlSi10Mg, AlSi7Mg, Al-Si-Cu such as AlSi9Cu3 and A319 or A320, Al-Cu 2xxx and A20X, Scalmalloy):
standards (ASTM, SAE AMS such as AMS 7018, ISO/ASTM 52907, aerospace specifications), powder suppliers' datasheets
(typical and maximum O, in ppm or wt %), and the levels reached in studies of powder reuse over many builds? What
does higher powder oxygen do in LPBF: hydrogen and lack-of-fusion porosity, oxide films in parts, melt-pool wetting
and balling, spatter, density, tensile ductility and fatigue? Give the oxygen levels at which each effect was
measured, with units and DOIs, and keep specification limits separate from measured values.
"""

Q_PRECEDENT_REATOMIZE = CONTEXT + """
Question (precedent check). Has anyone re-atomized off-size powder (oversize or fines), atomization shot or skull,
or machining chips back through an ultrasonic atomizer (AMAZEMET rePOWDER or another sonotrode or vibrating-plate
atomizer), or charged powder into such an atomizer's crucible (for example packed into a machined cup, compacted,
or canned), and compared the yield and oxygen of the second pass with the first? Answer yes or no first, with the
closest papers. Then list the closest precedents: (a) ultrasonic atomization of scrap, chips, supports, failed
prints or other recycled feedstock (including AMAZEMET's own work on atomizing scrap and chips); (b) gas or plasma
atomization of recycled powder or revert; and say exactly how each differs (feedstock form, how it was charged,
passes, which quantities were measured). Give DOIs.
"""

Q_ULTRASONIC_AL_SETUP = CONTEXT + """
Question. For ultrasonic atomization of aluminum alloys on a sonotrode or vibrating plate (AMAZEMET rePOWDER and
other systems at 20, 35, 40 and 60 kHz), what size distributions are published (D10, D50, D90; fraction in 15-63,
20-63 or 15-45 um; fraction of the charge turned into powder), and with which settings: frequency, vibration
amplitude at the plate (um), booster gain and booster or horn material (titanium, aluminum, steel), plate material
(molybdenum, niobium, titanium, ceramic-coated) and its reaction with molten aluminum, melt flow rate or nozzle
diameter, superheat and plate temperature? What do AMAZEMET's papers, application notes or theses recommend for
aluminum alloys (AlSi10Mg, AlSi7Mg, Al-Cu, Al-Si-Cu, 6061, 2024)? Which setting changes most raised the fine
fraction? Values with units and DOIs; mark each as measured or estimated.
"""

TASKS = {
    "literature_high_recycling_in_atomization": (JobNames.LITERATURE_HIGH, Q_RECYCLING_ATOMIZATION),
    "literature_high_oxygen_per_remelt": (JobNames.LITERATURE_HIGH, Q_OXYGEN_REMELT),
    "literature_high_chip_recycling": (JobNames.LITERATURE_HIGH, Q_CHIPS),
    "literature_induction_melting_powder": (JobNames.LITERATURE, Q_INDUCTION_POWDER),
    "literature_high_lpbf_al_oxygen_limits": (JobNames.LITERATURE_HIGH, Q_O_LIMITS),
    "precedent_reatomizing_offsize_ultrasonic": (JobNames.PRECEDENT, Q_PRECEDENT_REATOMIZE),
    "literature_high_ultrasonic_al_setup": (JobNames.LITERATURE_HIGH, Q_ULTRASONIC_AL_SETUP),
}


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit():
    if IDS_FILE.exists():
        sys.exit(f"{IDS_FILE.name} already exists; refusing to resubmit")
    c = client()
    ids, jobs, refused = {}, {}, {}
    for key, (job, query) in TASKS.items():
        try:
            ids[key] = str(c.create_task(TaskRequest(name=job, query=query)))
            jobs[key] = str(job)
        except Exception as exc:
            msg = f"{type(exc).__name__}: {str(exc)[:200]}"
            print(key, job, "refused:", msg, flush=True)
            refused[key] = {"job": str(job), "error": scrub(msg),
                            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            continue
        print(key, jobs[key], ids[key], flush=True)
    IDS_FILE.write_text(json.dumps({"submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "jobs": jobs, "tasks": ids, "refused": refused}, indent=2) + "\n")


def statuses(c, ids):
    out = {}
    for k, v in ids.items():
        try:
            out[k] = str(c.get_task(task_id=v).status)
        except Exception as exc:
            out[k] = f"poll-error:{type(exc).__name__}"
    return out


def status():
    print(time.strftime("%H:%M:%S", time.gmtime()), statuses(client(), json.loads(IDS_FILE.read_text())["tasks"]))


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "50")), poll=180):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    deadline = time.time() + max_minutes * 60
    while True:
        s = statuses(c, ids)
        print(time.strftime("%H:%M:%S", time.gmtime()), s, flush=True)
        if all(v in TERMINAL for v in s.values()) or time.time() > deadline:
            return
        time.sleep(poll)


def fetch(only=None):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    for key, task_id in ids.items():
        if only and key not in only:
            continue
        task = c.get_task(task_id=task_id)
        data = task.model_dump(mode="json")
        if str(data.get("status")) not in TERMINAL:
            print(key, "not finished:", data.get("status"), flush=True)
            continue
        answer = scrub(data.get("formatted_answer") or data.get("answer") or "")
        meta = scrub({k: data.get(k) for k in ("task_id", "status", "job_name", "created_at", "query",
                                                "has_successful_answer", "total_cost", "total_queries")})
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
    cmd = sys.argv[1]
    if cmd == "fetch":
        fetch(set(sys.argv[2:]) or None)
    else:
        {"submit": submit, "status": status, "wait": wait}[cmd]()
