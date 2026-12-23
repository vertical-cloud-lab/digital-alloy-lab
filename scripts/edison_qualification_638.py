"""Edison literature queries for issue 638: how the six anchor parts outside aerospace get qualified.

    python scripts/edison_qualification_638.py submit   # create the three tasks, save their ids
    python scripts/edison_qualification_638.py wait     # block (foreground) until all finish, max ~50 min
    python scripts/edison_qualification_638.py fetch    # save each answer and its full trajectory, redacted

Round 1 has one query per field: medical implants (I1-interbody-cage, I3-patient-specific), nuclear
fission (N1-debris-filter, N2-irradiation-capsule) and energy (E1-h2-burner, E2-cooled-vane). Round 2
(keys nuclear-2 and medical-2) follows up the two gaps the first answers left thinnest: N1's flow loops
and cobalt limit, and I3's per-device release. `submit` skips keys already submitted. Outputs go to
qualification/cross-field/edison/<key>/. E-mail addresses and phone numbers are scrubbed with
scripts/edison_redact.py before anything is written (CLAUDE.md, "This repository is public").
Modeled on scripts/edison_qualification_572.py (issue 572, PR 590).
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

OUT = ROOT / "qualification" / "cross-field" / "edison"
JOB = "LITERATURE_HIGH"

QUERIES = {
    "medical": (
        "For laser powder bed fusion (LPBF) Ti-6Al-4V medical implants in the US, specifically (a) porous "
        "titanium lumbar or cervical interbody fusion cages (for example Stryker Tritanium PL, Xtant "
        "Fortilink-TC, Nexxt Matrixx, SI-BONE) and (b) patient-specific titanium implants (craniomaxillofacial "
        "mandible reconstruction plates such as KLS Martin IPS, cranial plates, and the HDE-approved Patient "
        "Specific Talus Spacer H200001), what do published sources (FDA guidance, FDA 510(k) and HDE decision "
        "summaries, ASTM and ISO standards, and peer-reviewed papers) give for the qualification route, the "
        "tests in the order they are run, specimen counts, cost and calendar time? Please answer in parts and "
        "give every number with its source. "
        "(1) Rules: FDA 'Technical Considerations for Additive Manufactured Medical Devices' (2017) and what it "
        "asks for (worst-case device, build-volume location, powder reuse, cleaning and residual powder, "
        "material characterization), FDA's Class II special controls guidance for intervertebral body fusion "
        "devices (2007), the 510(k) and HDE routes, typical FDA review times (days) and user fees, and how "
        "patient-specific devices are cleared against a design envelope. "
        "(2) Device tests and specimen counts: ASTM F2077 static and dynamic axial compression, compression-"
        "shear and torsion (number of specimens per test, runout cycles, test frequency), ASTM F2267 "
        "subsidence, ASTM F1877 wear debris, ASTM F1854 and F1044/F1147 for porous structures, ASTM F2052, "
        "F2213, F2182 and F2119 MR safety, ISO 10993-1 biocompatibility endpoints for a permanent implant "
        "(cytotoxicity, sensitization, irritation, systemic toxicity, genotoxicity, implantation), cleaning "
        "validation and residual manufacturing materials, sterilization validation (ISO 11137 or 11135) and "
        "shelf life, and fatigue tests of patient-specific plates (ASTM F382 or equivalent). "
        "(3) Material: ASTM F3001 (Ti-6Al-4V ELI by powder bed fusion) chemistry limits, including the "
        "0.13 wt % oxygen maximum, and minimum tensile properties; how oxygen and nitrogen rise with powder "
        "reuse in LPBF Ti-6Al-4V (wt % per reuse cycle, number of reuse cycles before the ELI limit is "
        "exceeded) and what reuse limits makers set; strut-size limits and fatigue of Ti-6Al-4V lattices. "
        "(4) Per-part inspection for patient-specific devices: what each part gets (CT, dimensional checks "
        "against the planned geometry, witness coupons per build), and how a lot of one is released. "
        "(5) Costs and times: published or reported cost and duration of F2077 testing, ISO 10993 test "
        "panels, sterilization validation, a 510(k) for a printed cage, and an HDE."
    ),
    "nuclear": (
        "For additively manufactured (mainly laser powder bed fusion) metal parts in nuclear fission reactors, "
        "specifically (a) debris-filtering bottom nozzles of PWR fuel assemblies, such as the Westinghouse "
        "additively manufactured bottom nozzle (AMBN, Inconel 718) and similar Framatome or Global Nuclear "
        "Fuel parts, and (b) irradiation-test capsules printed in 316L or 316H stainless steel, such as the "
        "ORNL LPBF rabbit capsules irradiated in HFIR and printed hardware for ATR or MITR experiments, what do "
        "published sources (NRC documents, DOE and national-laboratory reports, EPRI reports, ASME code cases "
        "and peer-reviewed papers) give for the qualification route, the tests in order, specimen counts, "
        "cost and calendar time? Please answer in parts and give every number with its source. "
        "(1) Fuel hardware (debris filter): 10 CFR 50 Appendix B quality assurance, the role of lead test or "
        "lead use assemblies (how many, how many cycles, poolside inspections) before region reloads, the "
        "fuel vendor's material and component specifications, flow-loop tests of pressure drop and debris "
        "capture efficiency (which loops exist, for example at Westinghouse, Framatome or universities, and "
        "how many tests), fretting and vibration tests, mechanical tests of printed Inconel 718 for this use, "
        "and the cobalt content fuel vendors or utilities limit in-core Inconel 718 to (wt %), with any "
        "published low-cobalt 718 limits. Also the timeline of the Westinghouse AMBN and of Westinghouse's "
        "printed thimble plugging device (Byron, 2020), and of Framatome's or TVA's printed fuel assembly "
        "brackets (Browns Ferry, 2021). "
        "(2) Irradiation capsules: how a printed capsule is approved under a test reactor's experiment safety "
        "basis (HFIR or ATR), NQA-1, the out-of-pile tests a printed capsule pressure boundary gets (burst "
        "and pressure tests, helium leak tests, weld and dimensional inspection, CT), who ran them, and how "
        "many; and the draft ASME Boiler and Pressure Vessel Code Section III Division 5 code case for LPBF "
        "316H (status, data required: number of heats, builds, creep and tensile tests, test durations), and "
        "ASME Code Case N-924 or other AM code cases. "
        "(3) Costs and times: published cost and duration of an irradiation in HFIR or ATR (a rabbit "
        "capsule, an NSUF rapid turnaround experiment), of post-irradiation examination, of flow-loop "
        "testing, and of qualifying a new fuel assembly component through lead test assemblies."
    ),
    "energy": (
        "For additively manufactured (mainly laser powder bed fusion) hot-section parts of land-based gas "
        "turbines, specifically (a) hydrogen-ready premix burner tips, premixers and pilot injectors in "
        "Inconel 718, Inconel 625 or Hastelloy X (for example Siemens Energy SGT-800 and SGT-600 printed "
        "burners, Ansaldo GT36 printed burners, Mitsubishi Power or GE Vernova hydrogen combustors, and the "
        "University of Stuttgart micro-injector pilot burner) and (b) cooled first-stage vanes and nozzle "
        "sectors in nickel superalloys (Siemens SGT-800 vane 1, PSM ABD-900AM vanes, and printed IN939, "
        "IN738LC, CM247LC or Mar-M509 vanes), what do published sources give for the qualification route, "
        "the tests in order, specimen counts, cost and calendar time? Please answer in parts and give every "
        "number with its source. "
        "(1) Material: ASTM F3055 (Inconel 718 by powder bed fusion) requirements and minimum properties, "
        "the heat treatments, and the tensile, LCF, high-cycle fatigue, thermomechanical fatigue, creep "
        "rupture and oxidation tests OEMs run on printed IN718 and gamma-prime superalloys, with specimen "
        "counts, temperatures and durations. "
        "(2) Creep rupture: how long the rupture tests for a new hot-section alloy run (1,000, 10,000 or "
        "30,000 h), how many heats and specimens, and how runouts and tests still running are treated as "
        "censored data in rupture-life models (Larson-Miller, ECCC data assessment, ISO or ASTM practice). "
        "(3) Part and rig tests: atmospheric and high-pressure combustion rig tests for hydrogen burners "
        "(flashback, lean blowout, emissions, thermoacoustics), cascade or engine tests of printed vanes, "
        "field validation with lead parts in a customer engine and inspection intervals, and which test "
        "facilities run them (for example DLR, Siemens Energy, university rigs). "
        "(4) Costs and times: published cost and duration of creep-rupture testing, combustion rig "
        "campaigns, and the overall time from first print to commercial release for the printed SGT-800 "
        "burner tips or vanes, and the cost of developing and qualifying a new superalloy."
    ),
    # Round 2 (2026-12-23): follow-ups on the gaps the round-1 answers left thinnest.
    "nuclear-2": (
        "For PWR fuel assembly debris-filtering bottom nozzles (including Westinghouse's additively "
        "manufactured AMBN in Inconel 718, Framatome's TRAPPER and GRIP bottom nozzles, and KEPCO Nuclear "
        "Fuel's designs), what do public sources (NRC documents, EPRI reports, IAEA reports, journal and "
        "conference papers) give for the following? Please answer in parts and give every number with its "
        "source. "
        "(1) Hydraulic flow loops where bottom nozzles were tested for pressure drop (loss coefficient), "
        "debris-capture efficiency, lift force, flow-induced vibration and flow endurance or fretting wear: "
        "facility names and operators (for example KAERI's PLUTO or FIVPET loops, Westinghouse or Framatome "
        "hydraulic loops such as HERMES, and university loops), flow rates, temperatures, test durations, the "
        "debris types and number of trials, and whether a single filter strip or a full-size assembly was "
        "tested. "
        "(2) Cobalt content limits applied to Inconel 718 and stainless steel used in-core in light-water "
        "reactor fuel assembly hardware (nozzles, grids, springs), in wt %, from EPRI cobalt reduction "
        "guidelines, utility or vendor specifications, and the cobalt content of commercial Inconel 718 "
        "powder sold for laser powder bed fusion. "
        "(3) How lead use or lead test assemblies with new fuel hardware are inserted under 10 CFR 50.59 and "
        "plant technical specifications: how many assemblies, for how many cycles, and what pool-side "
        "inspections follow. "
        "(4) Published costs or durations of such loop tests and lead assembly programs."
    ),
    "medical-2": (
        "For additively manufactured patient-specific titanium implants (craniomaxillofacial plates such as "
        "KLS Martin IPS, and patient-specific acetabular, talus or cranial implants) and porous Ti-6Al-4V "
        "interbody cages made by laser powder bed fusion, what do FDA 510(k) or HDE summaries, FDA's 2017 "
        "guidance 'Technical Considerations for Additive Manufactured Medical Devices', ISO/ASTM 52904 and "
        "peer-reviewed papers give for the following? Please answer in parts and give every number with its "
        "source. "
        "(1) Per-device inspection and release of a lot of one: dimensional verification against the "
        "planned geometry (3D scanning, CMM or CT, and tolerances), witness coupons per build and their tests "
        "(tensile, chemistry, density), visual and cleanliness checks, and the device history record; time "
        "and cost per device where reported. "
        "(2) How the design envelope (minimum and maximum dimensions) of a patient-specific device is "
        "verified by worst-case testing (for example ASTM F382 bending and bending fatigue for plates), with "
        "specimen counts and runout cycles. "
        "(3) How oxygen, nitrogen and hydrogen in Ti-6Al-4V powder rise with reuse in LPBF (wt % per cycle), "
        "and which reuse limits, sieving and refresh ratios are used to stay under ASTM F3001's 0.13 wt % "
        "oxygen. "
        "(4) Published lead times and costs of ASTM F2077 and F2267 cage testing and ASTM F382 plate testing "
        "at contract labs."
    ),
}


def client() -> EdisonClient:
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def ids_path(key: str) -> Path:
    return OUT / key / "_task_id.json"


def submit() -> None:
    c = client()
    for key, query in QUERIES.items():
        p = ids_path(key)
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():
            print(key, "already submitted:", json.loads(p.read_text())["task_id"])
            continue
        task_id = c.create_task({"name": getattr(JobNames, JOB), "query": query})
        rec = {"task_id": str(task_id), "job_name": getattr(JobNames, JOB).value, "query": query,
               "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "issue": 638,
               "field": key}
        p.write_text(json.dumps(rec, indent=2) + "\n")
        print(key, "submitted", rec["task_id"])


def wait(max_minutes: float = 50.0, interval: int = 120) -> None:
    c = client()
    t0 = time.time()
    done = set()
    while True:
        for key in QUERIES:
            if key in done or not ids_path(key).exists():
                continue
            task_id = json.loads(ids_path(key).read_text())["task_id"]
            status = str(c.get_task(task_id=task_id, verbose=True).status)
            print(key, "status:", status, f"({(time.time() - t0) / 60:.1f} min)", flush=True)
            if status in {"success", "fail", "failed", "cancelled", "error"}:
                done.add(key)
        if len(done) == len(QUERIES):
            return
        if time.time() - t0 > max_minutes * 60:
            print("still running; fetch later", flush=True)
            return
        time.sleep(interval)


def fetch() -> None:
    c = client()
    for key in QUERIES:
        p = ids_path(key)
        if not p.exists():
            continue
        rec = json.loads(p.read_text())
        task_id = rec["task_id"]
        verbose = c.get_task(task_id=task_id, verbose=True)
        status = str(verbose.status)
        raw = scrub(verbose.model_dump(mode="json"))
        (p.parent / "trajectory.json").write_text(json.dumps(raw, indent=1, default=str) + "\n")
        resp = c.get_task(task_id=task_id)
        answer = getattr(resp, "formatted_answer", None) or getattr(resp, "answer", None) or ""
        has_ok = getattr(resp, "has_successful_answer", None)
        header = (
            f"# Edison {rec['job_name']} answer for issue 638 ({key})\n\n"
            f"task_id: {task_id}\nstatus: {status}\nhas_successful_answer: {has_ok}\n"
            f"submitted_utc: {rec['submitted_utc']}\n"
            f"fetched_utc: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n\n"
            "## Query\n\n" + rec["query"] + "\n\n## Answer\n\n"
            "Unverified literature-agent output: check each number against its cited source before use.\n"
            "The full trajectory is in trajectory.json beside this file.\n\n"
        )
        (p.parent / "answer.md").write_text(header + scrub(str(answer)) + "\n")
        rec["status"] = status
        rec["fetched_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        p.write_text(json.dumps(rec, indent=2) + "\n")
        print(f"{key}: {status}: {len(str(answer))} chars saved")


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
