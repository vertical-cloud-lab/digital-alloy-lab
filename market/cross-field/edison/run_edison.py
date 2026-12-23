"""Edison literature queries behind market/cross-field/part_volumes.csv (issue 636, thread 1 of the wave from issue 569).

    python run_edison.py submit [keys]     # create the tasks not yet in _task_ids.json
    python run_edison.py wait              # block until every task finishes (run in the foreground only)
    python run_edison.py fetch [keys]      # save each answer as markdown, plus metadata and the full trajectory as JSON
    python run_edison.py artifacts [keys]  # save the tables each task wrote (artifacts/), and an index of every file

Round 1 (02:20 UTC) asked one question per part plus one on qualification value. Round 2 (03:15 UTC) follows up the two
weakest inputs: named public sources for row-1 vane prices (E2), and the yearly count and cost of debris fuel failures
behind N1's benefit, which Edison's audit found to be the assumption that most changes the ranking.

Same layout as the aerospace wave's market/edison/run_edison.py (issue 570, PR 591). The API key is read from
EDISON_PLATFORM_API_KEY and never printed. E-mail addresses and phone numbers are scrubbed from everything saved
(scripts/edison_redact.py, issue 458).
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
additive manufacturing (AM) parts outside aerospace a new alloy, or a faster way to qualify an alloy
and process, would matter most for. For the part family below we need market numbers: who buys the
part (gas-turbine OEMs, aftermarket upgraders and plant owners; spine and craniomaxillofacial device
makers, their contract manufacturers and hospitals; nuclear fuel vendors and utilities; test-reactor
operators and the US Department of Energy programs that fund irradiations), units made per year
(US and worldwide, say which), the price per part today, the conventional manufacturing route's
price and lead time, the material, the incumbent supplier and process, and how hard qualification
is. Give every number with its source, year and units. When a number is an estimate, say so and
show the arithmetic. Prefer primary sources (company releases, regulatory filings and databases,
government and national-laboratory reports, conference papers, peer-reviewed papers, SEC filings)
over trade-press summaries, and say when only trade press is available. Use public sources only.
"""

QUERIES = {
    "e1_h2burner": """
Part family: hydrogen-ready premix burners, burner tips, fuel nozzles and premixers for heavy-duty and
industrial gas turbines, the class of Siemens Energy's printed SGT-800 burner tips (laser powder bed
fusion, Finspang, repaired and made new since about 2013-2017), the University of Stuttgart
micro-injector pilot burner printed in IN718, GE Vernova's DLN 2.6e and 7HA hydrogen burners,
Mitsubishi Power's multi-cluster burner for the M501JAC, Ansaldo Energia's FlameSheet and GT36
sequential burners, and Kawasaki's micro-mix burner. Questions: (1) the United States fleet of gas
turbines with announced or demonstrated hydrogen blending, plant by plant, with the turbine model,
number of units, number of burners or combustor cans per unit and the hydrogen fraction (start
with Intermountain Power Agency's IPP Renewed in Delta, Utah: two Mitsubishi M501JAC units starting
on 30 % hydrogen and targeting 100 % by 2045; also Long Ridge Energy (Ohio, GE 7HA.02), Georgia
Power and Southern Company tests, Duke Energy's DeBary, NYPA's Brentwood LM6000, Entergy's Orange
County Advanced Power Station, LADWP's Scattergood, ACES Delta, Florida Power & Light, WEC's
hydrogen tests, Constellation, and the DOE hydrogen hubs); (2) how many gas turbines are ordered
and shipped per year worldwide (2022-2026) by OEM and class, and how many burners or nozzles each
carries, so new-unit burner demand per year; (3) retrofit and replacement demand: combustion
inspection intervals, burner and nozzle replacement or repair rates, and upgrade kits for hydrogen;
(4) any public price for a gas-turbine fuel nozzle, burner tip or combustion upgrade kit, and the
price and lead time of a conventionally cast, machined and brazed burner against a printed one
(published lead-time cuts, e.g. Siemens' repair time from 44 weeks to 4 weeks); (5) alloys used
(Hastelloy X, IN625, IN718, Haynes 282, CoCr) and their temperature and oxidation limits under
hydrogen; (6) how burners are qualified (OEM rig tests at pressure, engine validation, flashback
margin, the cost and time of a combustion rig campaign).
""",
    "i1_cage": """
Part family: porous titanium interbody fusion cages (lumbar and cervical) made by laser or electron
beam powder bed fusion in Ti-6Al-4V, the class of Stryker's Tritanium PL and C cages, Globus
Medical's printed cages, NuVasive's Modulus, Medtronic's TiONIC cages, 4WEB Medical's Truss
Implants, SI-BONE, Camber Spine, Orthofix, Spineart, ZimVie and Xtant Medical's Fortilink-TC.
Questions: (1) the number of spinal fusion procedures in the United States per year (2018-2025,
e.g. from HCUP National Inpatient Sample and outpatient data), how many use an interbody device,
how many interbody devices per procedure, and the split between PEEK, titanium-coated PEEK, solid
titanium and 3D-printed porous titanium cages, with the printed share and how it changed over time;
(2) the price a US hospital pays for an interbody cage, by material (PEEK, printed titanium,
allograft), from purchasing databases, cost studies, Medicare or ECRI-type sources, Orthopedic
Network News, or peer-reviewed cost papers; (3) the number of FDA 510(k) clearances for
additively manufactured titanium interbody cages (product codes MAX, ODP, MQP), by maker and year,
and which makers print in-house against using contract manufacturers (Oerlikon, Lincotek, Tecomet,
Orchid Orthopedic Solutions, Marle, Croom Medical, 3D Systems, Sintavia, Amnovis and others); (4)
the price and lead time of a contract-printed cage against a machined PEEK or titanium cage (cost
per part, build-plate economics); (5) the qualification burden: FDA's 2017 guidance Technical
Considerations for Additive Manufactured Medical Devices, worst-case device selection, ASTM F2077,
F2267, F3001, ISO 10993, typical 510(k) cost and review time, and what a new alloy (for example a
beta titanium or a lower-modulus alloy) would have to show.
""",
    "e2_vane": """
Part family: cooled first-stage turbine vanes, nozzle segments and heat shields for heavy-duty and
industrial gas turbines (the class of Siemens Energy's printed SGT-800 vane 1 and SGT-A05 parts,
PSM's (Hanwha) ABD-900AM printed vane, GE's 7F and 7HA first-stage nozzles, Mitsubishi M501 and
Ansaldo first-stage vanes), made today by investment casting in nickel superalloys (IN738LC, IN939,
Rene 80, MAR-M247, CM247LC) or cobalt alloys (FSX-414) by Howmet, Precision Castparts, Doncasters,
Chromalloy and others. Questions: (1) the installed fleet of heavy-duty and industrial gas
turbines worldwide and in the US by OEM and frame, and the number of hot-gas-path inspections and
major inspections performed per year (fleet size x operating hours / interval of 24,000-32,000
equivalent operating hours; any published counts from OEMs, EPRI, aftermarket studies or service
agreements); (2) how many first-stage vane or nozzle segments are in one set for common frames
(7F, 7HA, 9HA, SGT-800, SGT6-5000F, M501F/G/J), and what share of sets is replaced rather than
repaired at each hot-gas-path inspection; (3) the price of a set of first-stage nozzles or vanes
(OEM and PMA aftermarket, e.g. PSM, EthosEnergy, Sulzer, MTU Maintenance, Chromalloy), the repair
cost, and the lead time of investment castings (2022-2025, often 40 to 80 weeks); (4) the printed
share of replacement vanes today, and published printed vanes (Siemens SGT-800, PSM ABD-900AM,
Sulzer, GE) with their alloys and lead times; (5) why cast gamma-prime superalloys crack in laser
powder bed fusion and which printable alloys exist (ABD-900AM, ABD-850AM, IN939, Haynes 282, CM247LC
variants); (6) the qualification route and its time (creep-rupture testing, rig and engine
validation, years of field exposure) and what a faster qualification would be worth.
""",
    "n2_capsule": """
Part family: irradiation-test capsules and small in-core experiment hardware for materials and fuel
testing in US research and test reactors, the class of Oak Ridge National Laboratory's laser powder
bed fusion 316H and 316L 'rabbit' capsules irradiated in the High Flux Isotope Reactor (HFIR) after
acceptance through HFIR's experiment safety basis, and the capsules, baskets and holders used in
Idaho National Laboratory's Advanced Test Reactor (ATR) and the MIT Nuclear Reactor Laboratory's
reactor (MITR), plus TREAT, NRAD and the BR2, HFR Petten and Halden reactors abroad. Questions:
(1) how many capsules or experiments are irradiated per year in HFIR (rabbits and target-region
capsules), ATR (drop-in capsules, instrumented lead and loop experiments, the ATR Critical facility)
and MITR (in-core sample assemblies), 2015-2025, with sources such as NSUF annual reports, ORNL and
INL reports, and papers; (2) who designs and fabricates capsules today (national-laboratory machine
shops, university shops, commercial vendors), from what materials (316L, 316H, 6061 aluminum,
molybdenum, TZM, vanadium alloys, SiC), and at what price or cost per capsule and per experiment
(including the cost of an NSUF Rapid Turnaround Experiment or a full ATR experiment); (3) lead time
for conventional capsule fabrication against the printed capsules; (4) the DOE programs that fund
irradiations and how many awards and dollars per year (Nuclear Science User Facilities, NEUP,
Advanced Reactor Technologies, Accident Tolerant Fuel, Fuel Cycle R&D, ARPA-E, Advanced Materials
and Manufacturing Technologies (AMMT), Transformational Challenge Reactor); (5) the qualification
route for printed capsule hardware (experiment safety basis, NQA-1, pressure boundary analysis,
burst tests, the draft ASME Section III Division 5 code case for laser powder bed fusion 316H) and
its cost and time.
""",
    "i3_psi": """
Part family: patient-specific (patient-matched) metal implants made by laser powder bed fusion in
titanium (CP Ti and Ti-6Al-4V) and cobalt-chromium: craniomaxillofacial (CMF) mandible
reconstruction plates, orbital floor and wall implants, cranial plates and meshes (KLS Martin
Individual Patient Solutions, DePuy Synthes TRUMATCH, Stryker, Materialise, 3D Systems VSP,
OssDsign, Xilloc, the US Army 3D Medical Applications Center's printed cranial plates under 510(k)
K253116), and patient-specific foot and ankle devices such as the printed Patient Specific Talus
Spacer (Additive Orthopaedics, now Paragon 28 and Zimmer Biomet; FDA Humanitarian Device Exemption
H200001, 2021) and restor3d's total talus replacement. Questions: (1) the annual number in the
United States of mandible reconstructions with free fibula flaps or reconstruction plates,
cranioplasties, and orbital reconstructions, and the share using patient-specific printed metal
implants (2015-2025); (2) the price of a patient-specific CMF plate, orbital implant or cranial
plate (hospital purchase price, Medicare or private payer data, cost-effectiveness studies,
HCPCS or CPT codes), against stock plates bent by hand, and the lead time (days from CT scan to
delivered implant); (3) the annual distribution number and actual units shipped under the talus
HDEs (the HDE annual distribution limit is 8,000 per indication; any published shipment counts,
HDE annual reports, or company statements) and the price of a printed talus; (4) which companies
make these implants in house and which use contract manufacturers; (5) the qualification route
(FDA's guidance on additively manufactured devices and patient-matched design envelopes, 510(k),
HDE, the per-part verification each patient's implant needs) and its cost and time.
""",
    "n1_debris": """
Part family: debris-filtering bottom nozzles (lower end fittings) of pressurized water reactor (PWR)
fuel assemblies and lower tie plate debris filters of boiling water reactor (BWR) assemblies, the
class of Westinghouse's additively manufactured bottom nozzle (AMBN, Inconel 718, laser powder bed
fusion), Westinghouse's debris filter bottom nozzle and P-grid, Framatome's TRAPPER and FUELGUARD
filters and Global Nuclear Fuel's Defender filter. Questions: (1) how many PWR and BWR fuel
assemblies are loaded per year in the United States and worldwide (2015-2025), by fuel vendor
(Westinghouse, Framatome, Global Nuclear Fuel, TVEL and others), and a table of which US plants buy
fuel from which vendor, starting with Arizona Public Service's Palo Verde (three Combustion
Engineering System 80 units; Westinghouse fuel, with a 2018-2019 request to the NRC to license
Framatome fuel as well); (2) the price of a fuel assembly and the fabrication cost share of the
bottom nozzle or filter, and the conventional route (cast or machined 304 stainless steel with
Inconel 718 filter plates) with its lead time; (3) Westinghouse's AMBN program: lead test
assemblies, first installation (Farley, Vogtle or others), the goal of region-reload readiness
around 2028, and any statement of the printed share expected afterward; (4) debris-fretting fuel
failure rates and their cost to a utility (IAEA, EPRI Fuel Reliability Program, NRC information
notices); (5) the qualification route (10 CFR 50 Appendix B, NRC topical reports, lead use
assemblies, in-reactor surveillance over several cycles) with its cost and time, and what a faster
qualification of a printed filter would be worth.
""",
    "qual_value": """
Question: outside aerospace, what does it cost, and how long does it take, to qualify a new alloy or
a new additively manufactured part, and what is a faster qualification worth, in four settings:
(1) FDA-regulated orthopedic and craniomaxillofacial implants (510(k), HDE and PMA; typical cost and
months from design freeze to clearance; FDA review times; test costs for ASTM F2077 and ISO 10993;
the value per month of earlier market entry for a spine or CMF product line); (2) nuclear fuel
components under NRC licensing (lead test or lead use assemblies, topical reports, number of cycles
of in-reactor data, cost and calendar time, e.g. Westinghouse's printed thimble plugging device and
bottom nozzle, accident tolerant fuel programs); (3) research-reactor experiment hardware (time from
proposal to irradiation to post-irradiation examination for an NSUF or ATR experiment, and cost);
(4) industrial gas-turbine hot-section and combustion parts (rig testing, creep-rupture programs,
engine validation, time from alloy discovery to first engine part, e.g. Siemens Energy and PSM
printed parts, ABD-900AM). Also give the value of earlier availability of hydrogen-capable gas
turbines and of avoided forced outages (dollars per megawatt-hour or per day of outage).
""",
}

CONTEXT_R2 = """\
Context. A university materials lab (Brigham Young University, Utah, USA) is estimating the market for metal additively
manufactured parts outside aerospace. This is a follow-up question. Give every number with its source, year and units.
When a number is an estimate, say so and show the arithmetic. Prefer primary sources (company releases, regulatory
filings and databases, government and national-laboratory reports, conference papers, peer-reviewed papers) over trade
press, and say when only trade press is available. Use public sources only.
"""

QUERIES_R2 = {
    "e2_prices_r2": """
Part family: cooled first-stage turbine vanes (nozzle segments) of heavy-duty and industrial gas turbines (GE 7F, 7FA,
7HA and 9F; Siemens SGT-800, SGT5-4000F and SGT6-5000F; Mitsubishi 501F, 501G and 501J; Ansaldo AE94.3A; Baker Hughes
NovaLT). A first answer put OEM spare prices at $1-3M a set of 22-32 segments, and aftermarket (PMA) prices 30-50 %
lower, citing trade press without naming the articles. Questions: (1) name every public, citable source (title,
publisher or agency, date, and URL or DOI) that states a price for a first-stage nozzle or vane set or segment, new or
repaired, for any heavy-duty or aeroderivative gas turbine. Look in utility rate cases, public-power board and city
council records, government procurement records and awards, EPRI reports, ASME Turbo Expo papers, conference talks,
court filings and trade-press articles. Quote the price, year and engine model. (2) The ratio of a new segment's price
to a repair's price, with sources. (3) The share of row-1 segments scrapped rather than repaired at a hot-gas-path
inspection, with sources. (4) The lead time of a new cast first-stage nozzle set in 2022-2026, with sources. Say
clearly when no public source exists.
""",
    "n1_failures_r2": """
Part family: debris-filtering bottom nozzles and lower tie plates of light-water reactor fuel. Questions: (1) how many
fuel assemblies (or rods) failed per year worldwide and in the United States in 2010-2024, by cause (debris fretting,
grid-to-rod fretting, pellet-cladding interaction, corrosion and crud, manufacturing). Use the IAEA's reviews of fuel
failures in water-cooled reactors (NF-T-2.1, NF-T-2.5 and later), EPRI's Fuel Reliability Program and INPO data,
conference papers (TopFuel, LWR Fuel Performance) and NRC documents, and give the number of reactors and assemblies each
count covers. (2) The debris-fretting share of failures for PWRs and BWRs, and how it changed after debris-filtering
bottom nozzles and lower tie plates were adopted (Westinghouse DFBN and P-grid, Framatome TRAPPER and FUELGUARD, GNF
Defender). (3) The cost of one fuel failure to a utility: lost generation from power suppression or a mid-cycle
outage, extra inspection and reconstitution, and discharged fuel value, with dollar figures, years and sources (for
example EPRI's statement that failures have cost individual utilities as much as $80 million). (4) Whether finer debris
filtering (smaller flow holes; printed filters such as Westinghouse's AMBN and StrongHold, or Framatome's printed BWR
filter) has been shown or claimed to cut debris failures further, and by how much. Say clearly when only estimates
exist.
""",
}

TASKS = {key: (JobNames.LITERATURE_HIGH, CONTEXT + q) for key, q in QUERIES.items()}
TASKS.update({key: (JobNames.LITERATURE_HIGH, CONTEXT_R2 + q) for key, q in QUERIES_R2.items()})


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
        time.sleep(10)
    IDS_FILE.write_text(json.dumps({"submitted_utc": old.get("submitted_utc") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "tasks": ids}, indent=2) + "\n")


def wait(max_minutes=float(os.environ.get("EDISON_WAIT_MINUTES", "45")), poll=240):
    """Block until every task is terminal or max_minutes pass. Python-side sleep; run in the foreground only."""
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    t0 = time.time()
    while True:
        statuses = {k: str(c.get_task(task_id=v).status) for k, v in ids.items()}
        print(time.strftime("%H:%M:%S"), statuses, flush=True)
        if all(s in TERMINAL for s in statuses.values()) or time.time() - t0 > max_minutes * 60:
            return statuses
        time.sleep(poll)


def fetch(keys=None):
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    for key, task_id in ids.items():
        if keys and key not in keys:
            continue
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


def artifacts(keys=None):
    """Save every artifact the literature tasks wrote: the tables as markdown, and an index of all files.

    Each task also stores a "pqa:docs" pickle: PaperQA's index of the papers it read, with their full-text chunks.
    It is listed in the index but not downloaded or committed: the text belongs to the papers' publishers
    (CLAUDE.md: link the DOI instead), the answers already cite each paper, and a pickle is unsafe to load.
    """
    import re
    c = client()
    ids = json.loads(IDS_FILE.read_text())["tasks"]
    out_dir = HERE / "artifacts"
    out_dir.mkdir(exist_ok=True)
    index_file = out_dir / "index.json"
    index = json.loads(index_file.read_text()) if keys and index_file.exists() else {}
    for key, task_id in ids.items():
        if keys and key not in keys:
            continue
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
    index_file.write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__":
    cmd, keys = sys.argv[1], sys.argv[2:] or None
    if cmd == "wait":
        wait()
    else:
        {"submit": submit, "fetch": fetch, "artifacts": artifacts}[cmd](keys)
