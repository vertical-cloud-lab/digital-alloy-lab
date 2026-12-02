"""Edison LITERATURE_HIGH tasks for issue #319 (magnesium LPBF).

Usage (Python 3.12 venv with edison-client; 3.14 breaks edison-client's deps):
    python edison_mg_lpbf.py submit   # submit the four tasks, write _task_ids.json
    python edison_mg_lpbf.py wait     # block until every task is done (foreground only)
    python edison_mg_lpbf.py fetch    # write <key>.md, <key>.json, <key>_trajectory.json (redacted)

Requires EDISON_PLATFORM_API_KEY in the environment. Redaction follows
edison-trajectories/skills-pr312-check/run_edison.py: e-mails, phone numbers, publisher
download-IP stamps, and (from an untracked file named by EDISON_REDACT_NAMES_FILE, one per line)
partner-company co-authors, since this repo is public.
"""

import json
import os
import pathlib
import re
import sys
import time

from edison_client import EdisonClient, JobNames

HERE = pathlib.Path(__file__).resolve().parent
IDS = HERE / "_task_ids.json"
DONE = {"success", "fail", "failed", "cancelled", "truncated", "error"}

REDACTIONS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email redacted]"),
    (re.compile(r"(?i)\b(?:tel|phone|fax)\b\.?:?\s*[\d\s().+-]{7,}\d"), "[phone redacted]"),
    (re.compile(r"\+\d[\d\s().-]{8,}\d"), "[phone redacted]"),
    # Publisher PDFs stamp the downloader's address into the text.
    (re.compile(r"(?i)((?:downloaded from|ip address)[: ]+)(?:\d{1,3}\.){3}\d{1,3}"), r"\1[redacted]"),
]
if os.environ.get("EDISON_REDACT_NAMES_FILE"):
    for _name in pathlib.Path(os.environ["EDISON_REDACT_NAMES_FILE"]).read_text().splitlines():
        if _name.strip():
            _pat = r"(?<![^\W\d_])" + re.escape(_name.strip()) + r"(?![^\W\d_])"
            REDACTIONS.append((re.compile(_pat, re.I), "[name redacted]"))


def scrub(obj):
    if isinstance(obj, str):
        for pat, rep in REDACTIONS:
            obj = pat.sub(rep, obj)
        return obj
    if isinstance(obj, list):
        return [scrub(x) for x in obj]
    if isinstance(obj, dict):
        return {k: scrub(v) for k, v in obj.items()}
    return obj

LAB = (
    "BYU Vertical Cloud Lab (a university lab doing AI-guided alloy design for laser powder bed "
    "fusion) runs an AMAZEMET rePOWDER ultrasonic atomizer with an induction-melting module "
    "(up to ~1300 C, bottom pour onto a vibrating sonotrode under inert gas) and makes Al-alloy "
    "LPBF powders; parts are printed on an Aconity MIDI open-architecture LPBF system at the "
    "University of Utah. The lab is assessing whether to add magnesium alloys."
)

# The submitted atomization query named that 2025 paper's first author, a partner-company
# employee; the name is replaced here and redacted in the fetched files.
QUERIES = {
    "atomization": f"""What is the published literature (2005-2026) on producing magnesium and magnesium-alloy powders suitable for laser powder bed fusion (LPBF/PBF-LB; typically a 15-63 or 20-63 um cut), and what does it imply for making Mg powder on a small ultrasonic atomizer? Cover, with citations and DOIs:
(1) Production routes for spherical Mg and Mg-alloy powder: inert gas atomization (close-coupled, free-fall, EIGA), centrifugal / rotating-disk atomization, plasma rotating electrode process (PREP), plasma spheroidization, and ultrasonic atomization (AMAZEMET rePOWDER and other sonotrode-based systems). For each route report particle size distribution, yield in the LPBF cut, sphericity, satellites, internal porosity and oxygen content.
(2) Which alloys have been atomized for additive manufacturing (pure Mg, AZ31, AZ61, AZ91, AM60, WE43 / Elektron 43, ZK60, Mg-Zn-Zr, Mg-Gd-Y-Zr, Mg-Ca, Mg-Zn-Ca, Mg-Ag, Mg-Li and others), and which companies sell LPBF-grade Mg powder.
(3) Process physics specific to Mg: high vapor pressure (Mg boils near 1090 C, Zn lower), evaporation losses and composition drift with superheat, melt oxidation and burning, protective atmospheres (argon, helium, SF6, HFC-134a, fluoroketone cover gases and their alternatives), crucible materials compatible with molten Mg (low-carbon steel, graphite, boron nitride, MgO, alumina) and the corrosion penalty of Fe, Ni or Cu pickup, sonotrode materials compatible with molten Mg (Ti-6Al-4V, Mo/TZM, Nb, steel), sonotrode wetting and erosion, and how superheat, sonotrode frequency and amplitude, and melt flow rate set particle size.
(4) Handling after atomization: controlled oxygen passivation, oxide and hydroxide film thickness, moisture pickup, storage, sieving under inert gas, and reuse of Mg powder in LPBF (oxygen growth per reuse cycle).
Context: {LAB} An AMAZEMET-led paper (2025) reported Mg-Ag alloys and AZ31B atomized on a rePOWDER. We want to know whether and how we could make LPBF-grade Mg-alloy powder on this machine: hardware changes, atmosphere, crucible and sonotrode materials, expected yield in 20-63 um, oxygen content, and the main failure modes. Rank the most load-bearing references and say which claims are strongly vs weakly supported.""",
    "safety": f"""What do the published literature, consensus standards and incident record (2000-2026) say about the fire, explosion and health hazards of fine magnesium and magnesium-alloy powders during powder production (atomization) and laser powder bed fusion, and what controls does a university lab need? Cover, with citations, DOIs or standard numbers:
(1) Combustion and explosion properties of Mg powders as a function of particle size and oxide content: minimum ignition energy (MIE), minimum explosible concentration (MEC), Kst and Pmax (dust explosion class), minimum ignition temperature of clouds and layers, limiting oxygen concentration in nitrogen, argon and CO2, and how these compare with Al, AlSi10Mg and Ti-6Al-4V powders. Reactivity with water and moisture (hydrogen generation), nitrogen (Mg3N2) and CO2.
(2) Hazards specific to LPBF of Mg: condensate, spatter and soot collected in filters (nanoscale and pyrophoric), filter-cartridge fires and passivation procedures, chamber oxygen limits, depowdering and sieving, wet separators vs dry filters, and documented fires or explosions in AM facilities involving Mg, Al or Ti powder.
(3) Hazards specific to melting and atomizing Mg: ignition of molten Mg, Mg vapor and fume, cover gases (SF6 is a very potent greenhouse gas; HFC-134a and fluoroketone substitutes can generate HF), handling freshly made unpassivated powder, and thermite-type reactions with iron oxide or oxide crucibles.
(4) Codes and practice: NFPA 484 (Combustible Metals) requirements that apply to Mg (dust hazard analysis, housekeeping, inerting, Class D extinguishing agents, no water), NFPA 652, 654, 68 and 69, the OSHA combustible dust National Emphasis Program, ISO/ASTM AM safety standards (e.g., ISO/ASTM 52931, 52938-1), transport classification of Mg powder (UN1418), storage limits, flame-resistant PPE, and how LPBF machine makers handle Mg (special Mg configurations, wet filtration, inerted powder-handling stations).
(5) Health: inhalation of MgO fume and ultrafine particles, metal fume fever, occupational exposure limits.
Context: {LAB} Both machines currently run Al alloys. Produce a concrete control checklist and a go/no-go list of what must be in place before the first Mg melt and the first Mg print, and flag every point where Mg differs from Al. Rank the most load-bearing references and say which claims are strongly vs weakly supported.""",
    "printability": f"""What is the state of the art (2010-2026) in laser powder bed fusion (LPBF / PBF-LB / SLM) of magnesium and magnesium alloys, and which alloys are most printable? Cover, with citations and DOIs:
(1) Alloys processed by LPBF (pure Mg, AZ31, AZ61, AZ91D, AM50/AM60, WE43, ZK60, Mg-Zn-Zr, Mg-Gd-Y-Zr such as GW103K, Mg-Gd-Zn-Zr, Mg-Y-Sm-Zn-Zr, Mg-Nd-Zn-Zr such as JDM1, Mg-Ca, Mg-Zn-Ca, Mg-Zn-Mn, Mg-Ag, Mg-Al-Sn, Mg-Li and others) with the best reported relative density, process parameters (laser power, scan speed, hatch spacing, layer thickness, volumetric energy density), the machine used, and as-built and heat-treated or HIPed tensile properties (yield strength, UTS, elongation), plus fatigue and corrosion rate where reported. Present this as a table.
(2) Physical causes of the narrow process window: low boiling point and high vapor pressure (keyhole and vapor-induced porosity, selective evaporation of Zn and Mg, composition drift), surface oxide films, low viscosity and surface tension, balling, spatter, hot and liquation cracking in Zn- or Al-rich alloys, and residual stress; the roles of layer thickness, spot size, shielding gas (argon vs helium) and gas-flow speed; printability maps or dimensionless numbers used for Mg; and any CALPHAD-based (for example Thermo-Calc TCMG, Scheil) alloy design for Mg LPBF.
(3) Microstructure and post-processing: grain refinement from rapid solidification, Zr and rare-earth effects, texture, oxide inclusions (for example Y2O3 in WE43), aging response, HIP, T5/T6 treatments, powder removal from lattices and chemical polishing of porous scaffolds.
(4) Machine-learning or data-driven studies of Mg LPBF parameters, and how large the available datasets are.
(5) Which groups and machines lead the field, and whether an Aconity or other open-architecture LPBF system has been used for Mg.
Context: {LAB} The lab already runs Bayesian-optimization-driven parameter development for Al alloys. Identify the best first Mg alloy for printability (for example WE43 vs ZK60 vs AZ91 vs pure Mg), realistic density and strength targets, and the largest open problems where autonomous closed-loop optimization of composition and process parameters could contribute. Rank the most load-bearing references and say which claims are strongly vs weakly supported.""",
    "applications": f"""What are the current and emerging applications of magnesium alloys made by laser powder bed fusion (LPBF), and what is the commercial and strategic landscape (2015-2026)? Cover, with citations and DOIs:
(1) Biomedical: biodegradable porous WE43 and Mg-Zn scaffolds and bone implants, cranio-maxillofacial and orthopedic fixation, and stents; in vitro and in vivo degradation results; clinical stage; regulatory approvals of Mg medical devices (for example MAGNEZIX screws and Magmaris scaffolds) and which, if any, are additively manufactured.
(2) Aerospace, defense, automotive and electronics: lightweight structural parts, heat sinks, housings, transmission components, and space hardware; whether LPBF Mg parts have flown or been qualified; how LPBF Mg compares with cast or wrought Mg and with LPBF Al and Ti in specific strength, stiffness, damping, fatigue, corrosion and flammability (including FAA rules for Mg in aircraft cabins).
(3) Energy and other uses: hydrogen storage, Mg batteries and anodes, dissolvable downhole tools, EMI shielding.
(4) Supply chain and critical minerals: Mg on U.S. critical mineral and critical material lists; the status of U.S. primary Mg production (US Magnesium, Utah); China's share of global primary Mg; rare-earth content (Y, Nd, Gd) of high-performance alloys such as WE43 and rare-earth-free alternatives; prices of LPBF-grade Mg powder vs Al powder.
(5) Market and players: companies offering Mg AM powder or Mg LPBF parts and services, market-size estimates, and the barriers (corrosion, safety, cost, missing qualification data) that keep LPBF Mg niche.
Context: {LAB} The lab's current focus is critical-mineral-lean Al alloys for DOE AMMTO-type programs. Identify which Mg LPBF applications are the most credible pull for a university lab with an ultrasonic atomizer, and how Mg fits a critical-minerals framing (for example rare-earth-lean Mg alloys). Rank the most load-bearing references and say which claims are strongly vs weakly supported.""",
}


def client() -> EdisonClient:
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit() -> None:
    c = client()
    ids = json.loads(IDS.read_text()) if IDS.exists() else {}
    for key, query in QUERIES.items():
        if key in ids:
            print(f"{key}: already submitted ({ids[key]['task_id']})")
            continue
        task_id = c.create_task({"name": JobNames.LITERATURE_HIGH, "query": query})
        ids[key] = {
            "task_id": str(task_id),
            "job": "LITERATURE_HIGH",
            "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        IDS.write_text(json.dumps(ids, indent=2) + "\n")
        print(f"{key}: submitted {task_id}", flush=True)


def statuses(c: EdisonClient) -> dict:
    ids = json.loads(IDS.read_text())
    return {k: str(c.get_task(task_id=v["task_id"]).status) for k, v in ids.items()}


def wait(max_minutes: float = 55.0, every: int = 120) -> None:
    c = client()
    t0 = time.time()
    while True:
        s = statuses(c)
        print(time.strftime("%H:%M:%S", time.gmtime()), s, flush=True)
        if all(v in DONE for v in s.values()):
            return
        if time.time() - t0 > max_minutes * 60:
            print("stopping wait: time limit reached", flush=True)
            return
        time.sleep(every)


def fetch() -> None:
    c = client()
    ids = json.loads(IDS.read_text())
    for key, meta in ids.items():
        task = c.get_task(task_id=meta["task_id"], verbose=True)
        status = str(task.status).split(".")[-1].lower()
        if status not in DONE:
            print(f"{key}: {status}, not fetched yet", flush=True)
            continue
        data = json.loads(task.model_dump_json()) if hasattr(task, "model_dump_json") else dict(task)
        data = scrub(data)
        (HERE / f"{key}_trajectory.json").write_text(json.dumps(data, indent=1) + "\n")
        env = (data.get("environment_frame") or {}).get("state", {}).get("state", {}) or {}
        resp = env.get("response", {}) if isinstance(env, dict) else {}
        answer = ""
        if isinstance(resp, dict):
            ans = resp.get("answer") or {}
            answer = ans.get("formatted_answer") or ans.get("answer") or ""
        if not answer:
            lite = c.get_task(task_id=meta["task_id"])
            answer = getattr(lite, "formatted_answer", None) or getattr(lite, "answer", None) or ""
        answer = scrub(str(answer))
        meta.update(status=status, fetched_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        (HERE / f"{key}.json").write_text(json.dumps(meta, indent=2) + "\n")
        (HERE / f"{key}.md").write_text(
            f"# Mg LPBF, {key} (Edison {meta['job']}, {status})\n\n"
            f"Task `{meta['task_id']}`, submitted {meta['submitted_utc']}, fetched {meta['fetched_utc']}. "
            "Issue #319. Redacted: e-mails, phone numbers, download-IP stamps, partner-company co-authors.\n\n"
            f"<details><summary>Query</summary>\n\n```text\n{scrub(QUERIES[key].strip())}\n```\n\n</details>\n\n"
            f"{answer or '(no answer text found; see the trajectory file)'}\n"
        )
        print(f"{key}: {status}, {len(answer)} chars", flush=True)
    IDS.write_text(json.dumps(ids, indent=2) + "\n")


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
