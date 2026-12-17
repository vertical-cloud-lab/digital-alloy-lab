"""Edison literature queries behind market/part_volumes.csv (issue 570, part of issue 568).

    python run_edison.py submit   # create the tasks, write _task_ids.json
    python run_edison.py wait     # block until every task finishes (run in the foreground only)
    python run_edison.py fetch    # save each answer as markdown, plus metadata and the full trajectory as JSON
    python run_edison.py artifacts  # save the tables each task wrote (artifacts/), and an index of every file

The API key is read from EDISON_PLATFORM_API_KEY and never printed. E-mail addresses and phone
numbers are scrubbed from everything saved (scripts/edison_redact.py, issue 458).
"""

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames, TaskRequest

HERE = Path(__file__).resolve().parent
IDS_FILE = HERE / "_task_ids.json"
TERMINAL = {"success", "fail", "failed", "cancelled", "error"}
sys.path.insert(0, str(next(p / "scripts" for p in HERE.parents if (p / "scripts" / "edison_redact.py").is_file())))
from edison_redact import scrub  # noqa: E402

CONTEXT = """\
Context. A university materials lab (Brigham Young University, Utah, USA) is choosing which metal
additive manufacturing (AM) parts a new alloy, or a faster way to qualify an alloy and process,
would matter most for. For each part family below we need market numbers: who buys the part
(launch and engine OEMs, satellite makers, aircraft-engine OEMs and their suppliers, airframers,
defense primes, depots and MRO shops, AM service bureaus, startups), units made per year, the price
per part today, the conventional manufacturing route's price and lead time, the material, the
incumbent supplier and process, and how hard qualification is. Give every number with its source,
year and units. When a number is an estimate, say so and show the arithmetic. Prefer primary
sources (company releases, government reports, NASA NTRS, conference papers, SEC filings) over
trade-press summaries, and say when only trade press is available.
"""

QUERIES = {
    "p1_injectors": """
Part family: printed main injectors for liquid rocket engines (LOX/H2 and LOX/CH4), the class of
NASA Marshall's 1.2K lbf LOX/GH2 shear-coax subscale injector PC020 (Inconel 625, laser powder bed
fusion, 32 elements, hot-fired 2013) and production injectors in the RL10 (Aerojet Rocketdyne, now
L3Harris), RS-25, BE-7 and BE-4 (Blue Origin), Rutherford (Rocket Lab), Raptor and Merlin (SpaceX),
Aeon (Relativity), Hadley and Ripley (Ursa Major), Archimedes and others. Questions: (1) how many
engines, and so main injectors, each OEM builds per year (2020-2026), with launch counts and engines
per vehicle; (2) the price or cost of an engine (for example the RL10 and RS-25 contract values per
engine) and the injector's share of it; (3) the price and lead time of a printed injector against a
conventionally machined, brazed and welded injector (published examples: NASA's 1.2K and 20K
injectors, the RL10C-X printed injector, RS-25 printed parts, the Low Cost Upper Stage Propulsion
project, the 'part count reduced from 115 to 2' type claims); (4) alloys used (Inconel 625 and 718,
GRCop-42 and -84, Monel K-500, C-103) and incumbent printers and service bureaus; (5) the
qualification burden (NASA-STD-6030 and -6033, MSFC-SPEC-3717, hot-fire test counts and cost).
""",
    "p2_tanks": """
Part family: small-satellite propellant tanks in titanium (Ti-6Al-4V), ESPA class and smaller,
including the additively manufactured half-ESPA tank with an integral printed vane propellant
management device that Space Dynamics Laboratory, Velo3D and ATI qualified in 2024 (SmallSat 2024
paper SSC24-XI-06: 600 psi proof, 1,875 psi burst, 1,005 pressure cycles, 14.1 Grms random
vibration; SDL's estimate of under $40K per tank in 8 to 12 weeks), and printed tanks or domes from
Lockheed Martin, Northrop Grumman, Nammo, Moog, IHI, Infinite Composites, Benchmark Space Systems,
Rafael and others. Questions: (1) how many spacecraft per year (2020-2026) carry chemical or
monopropellant or green propulsion, by class (cubesat, ESPA, small GEO, large GEO, constellations),
and tanks per spacecraft; (2) prices and lead times of conventional titanium tanks (forged and
machined hemispheres, electron-beam or TIG welded, with welded-in PMDs), with sources; (3) prices and
lead times of printed tanks; (4) the qualification route and its cost (AIAA S-080 and S-081,
MIL-STD-1522A, NASA-STD-6030, AFSPCMAN 91-710, burst and cycle tests).
""",
    "p3_fuelnozzle": """
Part family: additively manufactured fuel nozzle tips for aircraft gas-turbine engines, led by the
GE/CFM LEAP fuel nozzle tip (cobalt-chrome, laser powder bed fusion, GE Aviation Auburn, Alabama;
20 parts consolidated into 1; 30,000th tip in 2018 and the 100,000th nozzle in 2021) and including
the GE9X, GE Catalyst, Collins Aerospace (Delavan) and Woodward and Parker printed nozzles, Pratt &
Whitney and Rolls-Royce printed combustor parts. Questions: (1) LEAP engine deliveries per year
2016-2026 and the fuel nozzles per engine (LEAP-1A, -1B, -1C), so units of nozzle tips per year,
plus spares and MRO replacement demand (shop-visit intervals, scrap or replacement rates for fuel
nozzle tips); (2) any published or estimated price or cost of the LEAP nozzle tip and of the
predecessor (CFM56) brazed nozzle, and the 30 % cost reduction GE claims; (3) lead time of the
conventional 20-part brazed assembly against the printed tip; (4) the material and certification
route (FAA 14 CFR Part 33, AC 33.15-3, SAE AMS 7004, 7032, 7003, part-family qualification) and how
long GE took to qualify it.
""",
    "p4_airframebracket": """
Part family: additively manufactured titanium (Ti-6Al-4V) brackets and fittings for commercial
airframes, led by the Arconic (now Howmet Aerospace) engine-pylon bracket in series production on
the Airbus A350 XWB since September 2017, plus other A350 printed brackets (Premium Aerotec, Liebherr
Aerospace, Airbus cabin bracket connector), Norsk Titanium's DED structural parts on the Boeing 787,
and Spirit AeroSystems and GKN Aerospace parts. Questions: (1) A350 and 787 delivery rates per year
2017-2026 and the number of AM titanium brackets per aircraft (actual and eligible); (2) prices per
part or per kilogram of conventionally machined titanium brackets (from plate, bar or forgings, with
buy-to-fly ratios) against AM titanium parts; (3) conventional lead times for titanium forgings and
machined parts (2022-2025 supply chain) against AM lead times; (4) incumbent suppliers and the
qualification route (EASA and FAA, part classification, AMS 4999, 7003, 7004 and 7011, MMPDS,
Airbus AIPS and AIMS specifications), with its cost and time.
""",
    "p5_sustainment": """
Part family: additively manufactured spare parts for military aircraft sustainment, led by the
F-22 cockpit kick-panel titanium bracket installed on an operational F-22 at Hill Air Force Base,
Utah (Ogden Air Logistics Complex, 574th Aircraft Maintenance Squadron) in December 2018, replacing
an aluminum part that corroded, with a reported delivery time of three days. Include the Air Force
Rapid Sustainment Office, Ogden, Oklahoma City (Tinker) and Warner Robins air logistics complexes,
Navy fleet readiness centers, Army depots, and primes (Lockheed Martin, Boeing, Northrop Grumman).
Questions: (1) how many parts in the Air Force and DoD supply chain are obsolete, sole-source or
lack bidders (DMSMS), and typical conventional lead times for aircraft spare parts (months to years,
with examples for the F-22, F-15, F-16, B-1, B-52, C-5); (2) prices of conventional spares against
printed replacements, and published cost avoidance from AM sustainment parts; (3) how many AM parts
the services have approved or installed per year 2018-2026, and the F-22 fleet size and depot
throughput; (4) the qualification route for a printed spare (MIL-STD-1530, MIL-HDBK-1530, airworthiness
certification under MIL-HDBK-516, the Air Force's AM part criticality tiers, AFRL and Ogden
engineering approvals) with its cost and time.
""",
    "p6_rfhorns": """
Part family: additively manufactured RF parts for satellites: corrugated feed horns, waveguides,
filters and antenna feed chains in AlSi10Mg (also Scalmalloy, Ti-6Al-4V and Invar), including the
NIST and University of Colorado PolarCube 118.75 GHz corrugated feed horn printed in AlSi10Mg,
SWISSto12, Optisys, Airbus Defence and Space, Thales Alenia Space, Lockheed Martin, Boeing and
Maxar, Ball Aerospace, and the Trident II D5 aluminum connector backshell as a defense comparison.
Questions: (1) how many satellites are launched per year 2020-2026 by class (LEO broadband
constellations, Earth observation, GEO, cubesats) and how many feed horns, waveguides and RF
filters each carries; (2) prices and lead times of conventional RF parts (machined, electroformed,
dip-brazed, split-block) against printed ones, with published part-count, mass and cost savings;
(3) aluminum alloys used for printed RF parts and their limits (AlSi10Mg, AlSi7Mg, Scalmalloy,
A20X, 6061-RAM2, Al-Ce), surface roughness and conductivity; (4) qualification for space RF parts
(thermal vacuum, vibration, multipaction, passive intermodulation, ECSS-E-ST-20-01C, GEVS), its cost
and time.
""",
    "nonaero": """
Part family: metal additive manufacturing outside aerospace. For each sector: energy gas turbines
(Siemens Energy burner tips and blades, GE Vernova, Ansaldo, Mitsubishi), oil and gas (Baker Hughes,
Shell, Equinor, Halliburton and Schlumberger spare parts and downhole tools), semiconductor
equipment (ASML, Applied Materials, Lam Research and their suppliers: gas manifolds, wafer tables,
cooling plates), medical implants (Stryker, Zimmer Biomet, J&J DePuy: acetabular cups, spinal
cages), motorsport (Formula 1 teams, hypercars), and tooling (conformal-cooled injection mold and
die-casting inserts): (1) the main buyers; (2) typical alloys; (3) annual part volumes for the
leading part types; (4) price per part or per kilogram; (5) the conventional route's price and
lead time; (6) the qualification burden (FDA 510(k), ASME, API 20S, SEMI). Also give the size of
the metal AM part market by sector (Wohlers Report 2023-2026, AMPower Report, VoxelMatters) and the
share of aerospace and defense.
""",
    "qual_value": """
Question: what does it cost, and how long does it take, to qualify a new alloy and process for
flight parts made by metal additive manufacturing, and what is a faster qualification worth?
(1) Costs and durations reported for qualifying AM materials and processes: MMPDS A- and B-basis
allowables (lots, heats and specimen counts, cost), NASA-STD-6030 qualified material processes and
part production plans, FAA AC 33.15-3 and AC 20-107-style material specifications, SAE AMS 7000
series, and examples (GE LEAP fuel nozzle, Norsk Titanium on the 787, Aerojet RL10, NASA GRCop-42,
NASA GRX-810, HRL Al 7A77, Scalmalloy, Elementum 6061-RAM2, Al-Ce alloys), often quoted as millions
of dollars and many years; (2) the value of time to market and of schedule (per month of delay) for
aerospace parts, engines and launch vehicles; (3) studies estimating savings from model-based or
data-driven qualification (ICME, NIST, America Makes, ASTM AM CoE, DARPA Open Manufacturing,
AFRL), including 'qualification time from 10 years to 2' type claims; (4) adoption timelines of new
aerospace alloys from discovery to first flight part.
""",
}

TASKS = {key: (JobNames.LITERATURE_HIGH, CONTEXT + q) for key, q in QUERIES.items()}


def client():
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit(keys=None):
    c = client()
    old = json.loads(IDS_FILE.read_text()) if IDS_FILE.exists() else {"tasks": {}}
    ids = dict(old.get("tasks", {}))
    for key, (job, query) in TASKS.items():
        if keys and key not in keys:
            continue
        if key in ids:
            continue
        for attempt in range(12):  # Edison answers 429 when many sessions submit at once
            try:
                ids[key] = str(c.create_task(TaskRequest(name=job, query=query)))
                print("submitted", key, flush=True)
                break
            except Exception as e:  # tenacity.RetryError wrapping httpx.HTTPStatusError
                print("submit", key, "attempt", attempt + 1, "failed:", type(e).__name__, flush=True)
                time.sleep(75)
        IDS_FILE.write_text(json.dumps({"submitted_utc": old.get("submitted_utc") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                        "tasks": ids}, indent=2) + "\n")
        time.sleep(20)
    IDS_FILE.write_text(json.dumps({"submitted_utc": old.get("submitted_utc") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "tasks": ids}, indent=2) + "\n")


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "45")), poll=120):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    t0 = time.time()
    while True:
        statuses = {k: str(c.get_task(task_id=v).status) for k, v in ids.items()}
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
        status = str(data.get("status"))
        if status not in TERMINAL:
            print(key, "still", status, flush=True)
            continue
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


def artifacts():
    """Save every artifact the literature tasks wrote: the tables as markdown, and an index of all files.

    Each task also stores a "pqa:docs" pickle (62-110 MB here): PaperQA's index of the papers it read, with their
    full-text chunks. It is listed in the index but not downloaded or committed: the text belongs to the papers'
    publishers (CLAUDE.md: link the DOI instead), the answers already cite each paper, and a pickle is unsafe to load.
    """
    import re
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    out_dir = HERE / "artifacts"
    out_dir.mkdir(exist_ok=True)
    index = {}
    for key, task_id in ids.items():
        index[key] = []
        for it in c.list_files(trajectory_id=task_id).get("data", []):
            ds = it["data_storage"]
            md = ds.get("metadata") or {}
            entry = {"id": ds["id"], "name": ds["name"], "created_at": ds.get("created_at"),
                     "artifact_type": md.get("artifact_type"), "size": md.get("size")}
            if ds["name"].startswith("pqa:docs"):
                entry["saved_as"] = None
                entry["not_saved_because"] = "PaperQA document index (pickle of third-party full text); cited papers are listed in the answer"
                index[key].append(entry)
                continue
            got = c.fetch_data_from_storage(data_storage_id=ds["id"])
            content = getattr(got, "content", got)
            if isinstance(content, bytes):
                content = content.decode("utf-8", errors="replace")
            caption = ds.get("description") or md.get("artifact_caption") or ""
            slug = re.sub(r"[^a-z0-9]+", "_", ds["name"].lower()).strip("_")
            path = out_dir / f"{key}__{slug}.md"
            path.write_text(scrub(f"# {ds['name']}\n\nEdison task `{task_id}` ({key}).\n\n{caption}\n\n{content}\n"))
            entry["saved_as"] = f"artifacts/{path.name}"
            index[key].append(entry)
            print(key, "saved", path.name, flush=True)
    (out_dir / "index.json").write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "submit":
        submit(sys.argv[2:] or None)
    else:
        {"wait": wait, "fetch": fetch, "artifacts": artifacts}[cmd]()
