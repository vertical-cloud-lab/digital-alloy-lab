"""Build topics.csv and the two ranked top-10 tables for funding/sbir-sttr/ (issue 437).

    python build_topics.py          # writes topics.csv and rewrites the tables between the markers in README.md

Every record below was read from the agency's own solicitation, topic page or Q&A on 2026-12-14 (the
`sources` field lists them). Fit scores (1-5) are judgment calls about how well the topic matches the
lab's work; see README.md for the rubric. Amounts are exact here; README prose rounds to the nearest $500.
"""

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKED = "2026-12-14"

# ---- links into the lab's own work -------------------------------------------------------------
DAL = "https://github.com/vertical-cloud-lab/digital-alloy-lab"
FT = f"{DAL}/tree/claude/desktop-lpbf-fast-track/desktop-lpbf"
FTB = f"{DAL}/blob/claude/desktop-lpbf-fast-track/desktop-lpbf"
L = {
    "lpbf": f"{DAL}/pull/294",
    "fasttrack": f"{FTB}/fast-track/README.md",
    "monitoring": f"{FTB}/monitoring.md",
    "control": f"{FT}/fast-track/control",
    "gasflow": f"{FTB}/gas-flow.md",
    "argon": f"{FT}/fast-track/analysis/argon",
    "refparts": "https://github.com/vertical-cloud-lab/aerospace-am-reference-parts",
    "printfirst": "https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/blob/main/PRINT_FIRST.md",
    "atomizer": f"{DAL}/blob/main/tms-2027-ultrasonic-atomization-abstract.md",
    "campaign": f"{DAL}/issues/277",
    "bofn": f"{DAL}/blob/main/bofn-llm-bo-synthesis.md",
    "lpbfparams": f"{DAL}/blob/main/tms-2027-lpbf-process-parameter-optimization-abstract.md",
    "calphad": f"{DAL}/blob/main/high-throughput-calphad.md",
    "vcl": "https://github.com/vertical-cloud-lab/byu-vcl",
    "twin": f"{DAL}/issues/276",
    "sdl": f"{DAL}/blob/main/literature-search-synthesis.md",
}


def links(*keys):
    return " ; ".join(L[k] for k in keys)


# ---- shared rule text ------------------------------------------------------------------------------
DOD_STTR_PI = ("PI's primary employment (more than half of a 40-hour week) must be with the small business or the "
               "research institution, so a BYU faculty member can be PI; the company needs one manager primarily "
               "employed there and not at the research institution")
DOD_SBIR_PI = ("PI's primary employment (more than half of a 40-hour week) must be with the small business at award "
               "and during the work; precludes full-time employment elsewhere")
DOD_OWN = ("Small business per 13 CFR 121.702: more than 50% owned and controlled by U.S. citizens or permanent "
           "residents, 500 or fewer employees with affiliates; firms majority-owned by multiple VC, hedge-fund or "
           "PE firms are ineligible at DoD; all R&D in the U.S.")
DOD_SEC_COMMON = ("Risk-based due-diligence security review of every award; Volume 7 foreign-affiliation disclosure; "
                  "one proposal per company per topic since 2026-10-01")
DOE_PI = ("SBIR: PI more than 50% employed by the company. STTR: PI may be primarily employed by the company or by "
          "the research institution (ConnectWerx eligibility page and Q&A)")
DOE_OWN = ("More than 50% owned and controlled by U.S. citizens or permanent residents; 500 or fewer employees with "
           "affiliates; DOE does not accept firms majority-owned by multiple VC, hedge-fund or PE firms")
DOE_SEC = ("Due-diligence review of foreign influence on every proposal; all R&D in the U.S.; no topic-specific "
           "ITAR or EAR language; pitches must not contain proprietary information; at most 3 pitches per company")
DOE_SRC = ("https://sbir-sttr.connectwerx.org/portfolio-items/fy26-fall-opportunity/ ; "
           "https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf ; "
           "https://sbir-sttr.connectwerx.org/eligibility-criteria/ ; "
           "https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/12/Topic-Lead-QA_26.12.10v2.xlsx")
NASA_PI = ("PI more than half employed by the company (NASA treats 19.9 or more hours a week elsewhere as a "
           "conflict); no co-PIs")
NASA_OWN = ("Small business per 13 CFR 121.701-705, 500 or fewer employees with affiliates; firms majority-owned by "
            "multiple VC, hedge-fund or PE firms are ineligible")
NASA_SEC = ("EAR and ITAR apply; non-U.S. persons may be restricted on export-controlled work; mandatory "
            "foreign-affiliation disclosure form; at most 2 proposals per company in Appendix 27A")
NASA_SRC = ("https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf ; "
            "https://sam.gov/workspace/contract/opp/1520abb90244427fbb2aa1c1964b841a/view")
NSF_PI = ("PI at least 51% employed by the company for SBIR and STTR alike (NSF counts more than 19.6 hours a week "
          "elsewhere as a conflict); an STTR needs one co-PI from the research institution, so a BYU faculty "
          "member can be co-PI but not PI")
NSF_OWN = ("At least 51% owned by U.S. citizens or permanent residents; 500 or fewer employees with affiliates; "
           "firms majority-owned by VC, hedge-fund or PE firms are not funded; the company must exist with a UEI "
           "before it pitches (since 2026-11-30)")
NSF_SEC = ("Foreign-risk due diligence with forms in the NSF portal; no senior personnel in a malign foreign talent "
           "program; CHIPS Act entity-of-concern rule applies; all R&D in the U.S.")
NSF_SRC = ("https://www.nsf.gov/funding/opportunities/small-business-innovation-research-small-business-technology/"
           "nsf26-510/solicitation ; https://seedfund.nsf.gov/apply/project-pitch-information/ ; "
           "https://seedfund.nsf.gov/assets/files/applicants/combined-topics.pdf")
NSF_P1 = "Up to $305,000 (with TABA and optional I-Corps); Fast-Track Phase I up to $400,000"
NSF_P2 = "Up to $1,250,000 (NSF Phase I awardees only); Fast-Track Phase II up to $1,155,000"
NSF_OPEN = "Project Pitch any time (NSF answers in about 1-2 months)"
NSF_CLOSE = "2027-03-04 17:00 local time (full proposal, by invitation); then 2027-07-07 and 2027-11-03"

# ---- the records -----------------------------------------------------------------------------------
# route: "STTR only", "SBIR only" or "SBIR or STTR". status: open / pre-release / upcoming / closed (watch).
R = []


def add(**kw):
    kw.setdefault("checked", CHECKED)
    R.append(kw)


add(key="doe-t2", agency="DOE", component="Office of Technology Commercialization, through ConnectWerx (AMP portal)",
    solicitation="FY26 Fall SBIR/STTR Phase I Opportunity (sbir.gov PPO-CWX-SB004); about 160 awards, up to $50M",
    topic="Topic 2", title="Innovations in Manufacturing and Scale-up for Energy Applications",
    url="https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf",
    route="SBIR or STTR", est_awards="2",
    p1="Up to $300,000 ($306,500 with TABA)", p1_period="6-12 months",
    p2="Conditional Phase II up to $2,000,000 after a go/no-go", p2_period="1-2 years",
    d2p2="Fast-Track only (Phase I plus conditional Phase II, fixed price, paid on milestones); no Direct to Phase II",
    open="2026-10-30", close="2026-12-16 14:00 ET (pitch; full application by invitation in Q1 2027)",
    status="open (pitch)",
    pi=DOE_PI, sb_min="SBIR: 2/3 in Phase I, 1/2 in Phase II. STTR: 40%",
    ri_min="STTR: 30% at one U.S. nonprofit research institution (university or FFRDC)", own=DOE_OWN, sec=DOE_SEC,
    areas="1, 3, 4", repo=links("monitoring", "control", "bofn", "atomizer", "lpbfparams"),
    fit=4, why=("Area (c) names in-line metrology, digital twins, 'SI-enabled design of experiments' and 'closed-loop "
                "process control', and area (a) names additive manufacturing and powder processing; but it must be "
                "pitched as an energy-manufacturing scale-up bottleneck with one measurable metric, pure materials "
                "discovery is excluded, and only about 2 awards are expected."),
    sources=DOE_SRC)

add(key="doe-t12", agency="DOE", component="Office of Nuclear Energy (NEET), through OTC and ConnectWerx",
    solicitation="FY26 Fall SBIR/STTR Phase I Opportunity (sbir.gov PPO-CWX-SB004)",
    topic="Topic 12", title="Nuclear Energy Enabling Technologies (NEET)",
    url="https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf",
    route="SBIR or STTR", est_awards="6",
    p1="Up to $300,000 ($306,500 with TABA)", p1_period="6-12 months",
    p2="Conditional Phase II up to $2,000,000 after a go/no-go", p2_period="1-2 years",
    d2p2="Fast-Track only; no Direct to Phase II",
    open="2026-10-30", close="2026-12-16 14:00 ET (pitch)", status="open (pitch)",
    pi=DOE_PI, sb_min="SBIR: 2/3 in Phase I, 1/2 in Phase II. STTR: 40%",
    ri_min="STTR: 30% (a DOE national lab may be the research institution instead)", own=DOE_OWN, sec=DOE_SEC,
    areas="1, 3", repo=links("bofn", "calphad", "atomizer", "lpbf"),
    fit=3, why=("Asks for 'new, high-performance materials enabled by advanced manufacturing for nuclear energy "
                "applications' and faster qualification, which suits CALPHAD plus BO plus small-lot powder and LPBF "
                "screening; but it needs a nuclear alloy and use case (steels or Ni alloys, not the lab's Al and Cu)."),
    sources=DOE_SRC)

add(key="doe-t13", agency="DOE", component="Office of Nuclear Energy, through OTC and ConnectWerx",
    solicitation="FY26 Fall SBIR/STTR Phase I Opportunity (sbir.gov PPO-CWX-SB004)",
    topic="Topic 13", title="Advanced Technologies for Used Nuclear Fuel and High-Level Waste Disposition",
    url="https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf",
    route="SBIR or STTR", est_awards="6",
    p1="Up to $300,000 ($306,500 with TABA)", p1_period="6-12 months",
    p2="Conditional Phase II up to $2,000,000 after a go/no-go", p2_period="1-2 years",
    d2p2="Fast-Track only; no Direct to Phase II",
    open="2026-10-30", close="2026-12-16 14:00 ET (pitch)", status="open (pitch)",
    pi=DOE_PI, sb_min="SBIR: 2/3 in Phase I, 1/2 in Phase II. STTR: 40%", ri_min="STTR: 30%", own=DOE_OWN,
    sec=DOE_SEC, areas="1, 3", repo=links("lpbf", "campaign"),
    fit=2, why=("DOE's topic Q&A counts 3D-printed lattices, foams and internal package parts as in scope (for "
                "example printed neutron-absorbing aluminum), but it is a new domain with a narrow market."),
    sources=DOE_SRC)

add(key="doe-t18", agency="DOE", component="Office of Science / OTC, through ConnectWerx",
    solicitation="FY26 Fall SBIR/STTR Phase I Opportunity (sbir.gov PPO-CWX-SB004)",
    topic="Topic 18",
    title="Data, Synthesis, and Characterization Strategies for SI-Driven Materials and Molecular Systems Discovery",
    url="https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf",
    route="SBIR or STTR", est_awards="11",
    p1="Up to $300,000 ($306,500 with TABA)", p1_period="6-12 months",
    p2="Conditional Phase II up to $2,000,000 after a go/no-go", p2_period="1-2 years",
    d2p2="Fast-Track only; no Direct to Phase II",
    open="2026-10-30", close="2026-12-16 14:00 ET (pitch)", status="open (pitch)",
    pi=DOE_PI, sb_min="SBIR: 2/3 in Phase I, 1/2 in Phase II. STTR: 40%", ri_min="STTR: 30%", own=DOE_OWN,
    sec=DOE_SEC, areas="4", repo=links("vcl", "sdl", "twin"),
    fit=2, why=("The self-driving-lab topic, with 11 awards, and its area (b) wants SI-assisted metadata capture like "
                "the lab's agent-run lab logs; but both areas are tied to molecular membranes for critical-mineral "
                "separations, so it fits the lab's SDL tooling only with a membrane use case."),
    sources=DOE_SRC)

add(key="nasa-go01", agency="NASA", component="Marshall Space Flight Center (lead center)",
    solicitation="FY2026-2027 SBIR/STTR BAA 80NSSC26R0003, Appendix 27A-I SBIR Phase I (SAM.gov 80NSSC27R0007)",
    topic="GO.01.27A", title="Permeable Additive Manufacturing",
    url="https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf",
    route="SBIR only", est_awards="",
    p1="Up to $225,000 (TABA counts inside the cap)", p1_period="6 months",
    p2="Up to $1,275,000 (Phase I awardees only)", p2_period="Up to 24 months",
    d2p2="No (BAA Amendment 3 added Direct to Phase II only through specific appendices; none open)",
    open="2026-12-07 (subtopics pre-released 2026-11-30)", close="2027-01-20 17:00 ET", status="open",
    pi=NASA_PI, sb_min="2/3 in Phase I, 1/2 in Phase II",
    ri_min="None required; a university can join as a subcontractor (up to 1/3 in Phase I, 1/2 in Phase II)",
    own=NASA_OWN, sec=NASA_SEC, areas="1, 3",
    repo=links("lpbf", "monitoring", "lpbfparams", "bofn", "atomizer"),
    fit=4, why=("LPBF coupons whose permeability is set by hatch spacing and energy density, with delamination to "
                "catch, in alloys the topic names (AlSi10Mg, Al-Fe-Zr 'CP1', GRCop-42): this is FT-1-sized parameter "
                "mapping plus monitoring plus BO; needs a permeability rig and the liquid-acquisition-device use "
                "case, and the lab's machine is not running yet."),
    sources=NASA_SRC)

add(key="nasa-enable01", agency="NASA", component="Marshall Space Flight Center (lead center)",
    solicitation="FY2026-2027 SBIR/STTR BAA 80NSSC26R0003, Appendix 27A-I SBIR Phase I (SAM.gov 80NSSC27R0007)",
    topic="ENABLE.01.27A", title="Hybrid Additive Manufacturing for Large-Scale Metal Components",
    url="https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf",
    route="SBIR only", est_awards="",
    p1="Up to $225,000 (TABA counts inside the cap)", p1_period="6 months",
    p2="Up to $1,275,000 (Phase I awardees only)", p2_period="Up to 24 months",
    d2p2="No", open="2026-12-07 (subtopics pre-released 2026-11-30)", close="2027-01-20 17:00 ET",
    status="open", pi=NASA_PI, sb_min="2/3 in Phase I, 1/2 in Phase II",
    ri_min="None required; university subcontract up to 1/3 in Phase I, 1/2 in Phase II", own=NASA_OWN,
    sec=NASA_SEC, areas="1, 2", repo=links("monitoring", "refparts", "printfirst"),
    fit=3, why=("Wants LPBF seed parts extended by laser-powder DED to parts over 1 m, with in-situ monitoring and a "
                "qualification path for fracture-critical parts; the lab can supply LPBF interface coupons, "
                "monitoring and the reference-part catalog (rocket-engine and structural parts), but a partner with "
                "large DED has to prime, and alloy development is not the point."),
    sources=NASA_SRC + " ; https://www.bwcoconsulting.com/fod/enable-01-27a")

for key, topic, title, areas, repo, fit, why in [
    ("nsf-si", "Scientific Instrumentation (NSF 26-511 pilot)",
     "Scientific Instrumentation: physical sciences, data sciences and other instrumentation", "1, 3, 4",
     links("lpbf", "atomizer", "vcl", "monitoring"), 4,
     ("A pilot for instruments sold to research labs, which is what a desktop LPBF for small-batch alloy screening, "
      "a gram-scale atomizer or a remotely run cloud-lab cell would be; the company has to employ the PI, and the "
      "26-511 mapping is inferred from scope, since NSF moves pitches between topics.")),
    ("nsf-m", "Advanced Manufacturing (M): M3, M4, M6, M7, M10",
     "Advanced Manufacturing (cybermanufacturing, distributed manufacturing, modeling and simulation, critical minerals)",
     "1, 2, 4", links("lpbf", "monitoring", "control", "refparts"), 4,
     ("The desktop LPBF with monitoring and closed-loop control, or distributed small-part production and "
      "qualification, as a product; NSF wants a commercial story more than research results.")),
    ("nsf-am", "Advanced Materials (AM): AM1, AM3, AM6", "Advanced Materials (engineering materials, metals and ceramics)",
     "3", links("campaign", "atomizer", "bofn", "calphad"), 3,
     ("Critical-mineral-lean aluminum and copper alloys and their powders as a product; needs a buyer for the "
      "alloy or powder, not just the discovery method.")),
    ("nsf-ih", "Instrumentation and Hardware Systems (IH): IH1, IH2, IH3",
     "Instrumentation and Hardware Systems (actuation and control, detection and characterization, imaging)",
     "1", links("monitoring", "control"), 3,
     "The in-situ monitoring and control package (layer camera, photodiode, acoustic emission) as a retrofit instrument."),
    ("nsf-sa", "Super Intelligence Applications (SA)", "Super Intelligence Applications", "3, 4",
     links("bofn", "lpbfparams", "vcl"), 3,
     ("BO and LLM-guided choice of alloy and process experiments as a software product for materials and AM "
      "companies; must show it beats existing tools on cost or time.")),
    ("nsf-r", "Robotics (R)", "Robotics", "4", links("vcl", "twin"), 2,
     "Robot-run lab operations and a lab digital twin; the commercial case is weaker than for the instruments."),
]:
    add(key=key, agency="NSF", component="Directorate for Technology, Innovation and Partnerships (America's Seed Fund)",
        solicitation=("NSF 26-510 (SBIR/STTR Phase I, Phase II, Fast-Track) and NSF 26-511 (scientific-instrumentation "
                      "pilot); about 180 SBIR and 50 STTR Phase I awards a year under 26-510"),
        topic=topic, title=title, url="https://seedfund.nsf.gov/topics/", route="SBIR or STTR", est_awards="",
        p1=NSF_P1, p1_period="6-18 months (Fast-Track Phase I 6-12)", p2=NSF_P2, p2_period="About 24 months",
        d2p2="Fast-Track yes (needs an NSF research award active in the past 5 years and customer-discovery training); no Direct to Phase II",
        open=NSF_OPEN, close=NSF_CLOSE, status="open (standing)", pi=NSF_PI,
        sb_min="SBIR: 2/3 in Phase I, 1/2 in Phase II. STTR: 40%", ri_min="STTR: 30%", own=NSF_OWN, sec=NSF_SEC,
        areas=areas, repo=repo, fit=fit, why=why, sources=NSF_SRC, group="nsf")

add(key="dod-n27tz02-nv013", agency="DoD (Department of War)", component="Navy, Office of Naval Research",
    solicitation="DoW 2027 STTR BAA (27.TZ), Release 2",
    topic="DON27TZ02-NV013",
    title=("Computational Frameworks for the Development and Qualification of Additive Manufacturing-Tailored Wire "
           "Feedstock for Naval Directed Energy Deposition"),
    url="https://www.dodsbirsttr.mil/topics-app/", route="STTR only", est_awards="",
    p1="Base up to $200,000 plus option up to $115,000 (TABA up to $6,500 on top)",
    p1_period="6-month base plus 6-month option",
    p2="Up to $2,000,000 including options and TABA", p2_period="Set at Phase II",
    d2p2="No", open="2026-12-02 (pre-released 2026-11-04; topic Q&A closes 2026-12-23 12:00 ET)",
    close="2027-01-06 12:00 ET", status="open",
    pi=DOD_STTR_PI, sb_min="40% (by direct plus indirect cost, in the base and in the option)",
    ri_min="30% at one research institution (Navy labs don't count; service academies do)", own=DOD_OWN,
    sec=(DOD_SEC_COMMON + "; topic not ITAR-restricted; the topic page lists CMMC Level 2 (self-assessment); the "
         "IP-allocation agreement with the research institution goes in with the proposal"),
    areas="3, 1", repo=links("bofn", "calphad", "campaign", "lpbfparams"),
    fit=3, why=("ICME plus 'Bayesian active learning' to co-design alloy and process for AM and reach B-basis "
                "allowables with less testing is the lab's BO and CALPHAD approach, and the Q&A allows any "
                "structural Navy alloy; but the process is wire-fed DED and the deliverable is tailored wire, so a "
                "partner with DED and wire capability has to run the experiments."),
    sources=("https://www.dodsbirsttr.mil/topics/api/public/topics/f6b9af32d49447a59dcd622e0e4806a2_86747/details ; "
             "DoW 2027 STTR BAA preface (Release 2) and Navy STTR 27.TZ Phase I instructions, both downloaded "
             "from DSIP"))

add(key="dod-arm26tx05-np002", agency="DoD (Department of War)", component="Army (ASA(ALT)), xTech",
    solicitation="DoW STTR 2026 CSO (26.TX), Release 5", topic="ARM26TX05-NP002", title="xTech|Search 10 Competition",
    url="https://www.xtech.army.mil/competitions/", route="STTR only", est_awards="Up to 16 finalists (per the topic text)",
    p1="Up to $300,000 (finalists only)", p1_period="6 months", p2="Not stated in the topic", p2_period="",
    d2p2="No", open="Competition per the xTech RFI; DSIP proposals open 2027-05-20",
    close="2027-06-22 (DSIP, finalists only)", status="pre-release",
    pi=DOD_STTR_PI, sb_min="40%", ri_min="30%", own=DOD_OWN, sec=DOD_SEC_COMMON + "; not ITAR-restricted",
    areas="1, 4", repo=links("lpbf", "vcl"),
    fit=2, why=("An open-topic prize competition (sensors, immersive and wearables, AI/ML, contested logistics and "
                "sustainment, or anything disruptive); a desktop LPBF for point-of-need parts could enter under "
                "contested logistics, but only finalists may propose, and commercial traction is scored."),
    sources="https://www.dodsbirsttr.mil/topics-app/ (ARM26TX05-NP002) ; https://www.xtech.army.mil/competitions/")

add(key="dod-arm26bx05-np011", agency="DoD (Department of War)", component="Army (ASA(ALT)), xTech",
    solicitation="DoW SBIR 2026 CSO (26.BX), Release 5", topic="ARM26BX05-NP011", title="xTech|Search 10 Competition",
    url="https://www.xtech.army.mil/competitions/", route="SBIR only", est_awards="Up to 16 finalists (per the topic text)",
    p1="Up to $300,000 (finalists only)", p1_period="6 months", p2="Not stated in the topic", p2_period="",
    d2p2="No", open="Competition per the xTech RFI; DSIP proposals open 2027-05-20",
    close="2027-06-22 (DSIP, finalists only)", status="pre-release",
    pi=DOD_SBIR_PI, sb_min="2/3 in Phase I, 1/2 in Phase II", ri_min="None required", own=DOD_OWN,
    sec=DOD_SEC_COMMON + "; not ITAR-restricted", areas="1, 4", repo=links("lpbf", "vcl"),
    fit=2, why="Same open-topic competition as the STTR version, on the SBIR side.",
    sources="https://www.dodsbirsttr.mil/topics-app/ (ARM26BX05-NP011) ; https://www.xtech.army.mil/competitions/")

add(key="dod-daf27bz03-nv044", agency="DoD (Department of War)", component="Air Force (AFMC)",
    solicitation="DoW 2027 SBIR BAA (27.BZ), Release 3", topic="DAF27BZ03-NV044",
    title="Mitigation of Environmental Assisted Cracking in 3rd Gen A7XXX alloys",
    url="https://www.dodsbirsttr.mil/topics-app/", route="SBIR only", est_awards="",
    p1="Up to $300,000 (TABA up to $6,500 on top)", p1_period="6 months", p2="Set at Phase II", p2_period="",
    d2p2="No", open="2027-01-06 (pre-released 2026-12-02)", close="2027-02-03 12:00 ET", status="pre-release",
    pi=DOD_SBIR_PI, sb_min="2/3 in Phase I, 1/2 in Phase II", ri_min="None required (university subcontract up to 1/3)",
    own=DOD_OWN, sec=DOD_SEC_COMMON + "; ITAR-restricted: foreign nationals must be disclosed and may be barred",
    areas="3", repo=links("campaign"),
    fit=2, why=("An aluminum-alloy topic (hydrogen-assisted intergranular cracking in thick 7085-type parts), but it "
                "wants surface treatments for existing aircraft structure, not new alloys or AM."),
    sources="https://www.dodsbirsttr.mil/topics-app/ (DAF27BZ03-NV044) ; DAF SBIR 27.BZ Phase I instructions (Release 3)")

add(key="dod-daf27bx03-dv018", agency="DoD (Department of War)", component="Air Force (AFMC)",
    solicitation="DoW SBIR 2027 CSO (27.BX), Release 3", topic="DAF27BX03-DV018",
    title="SI-Driven In-Situ Quality Assurance for Robotic Forming of Hypersonic Structures",
    url="https://www.dodsbirsttr.mil/topics-app/", route="SBIR only", est_awards="",
    p1="None (Direct to Phase II only)", p1_period="", p2="Up to $2,000,000", p2_period="Up to 24 months",
    d2p2="Direct to Phase II only; needs proof of Phase I-like feasibility done without SBIR money",
    open="2027-01-06 (pre-released 2026-12-02)", close="2027-02-03 12:00 ET", status="pre-release",
    pi=DOD_SBIR_PI, sb_min="1/2 (Phase II)", ri_min="None required (university subcontract up to 1/2)", own=DOD_OWN,
    sec=DOD_SEC_COMMON + "; ITAR-restricted", areas="1, 4", repo=links("monitoring", "twin"),
    fit=2, why=("Multimodal in-process sensing, ML and an as-built digital twin are the LPBF monitoring ideas, but "
                "the process is robotic dieless forming of superalloy sheet and the route is Direct to Phase II."),
    sources="https://www.dodsbirsttr.mil/topics-app/ (DAF27BX03-DV018) ; DAF SBIR 27.BX D2P2 instructions (Release 3)")

add(key="dod-daf27bz03-dv051", agency="DoD (Department of War)", component="Air Force (AFMC)",
    solicitation="DoW 2027 SBIR BAA (27.BZ), Release 3", topic="DAF27BZ03-DV051",
    title="Adaptation of Industrial Manufacturing Capability for Low-cost Production of Targeted Life Small Gas Turbine Engine Components",
    url="https://www.dodsbirsttr.mil/topics-app/", route="SBIR only", est_awards="",
    p1="None (Direct to Phase II only)", p1_period="", p2="Up to $2,000,000", p2_period="Up to 24 months",
    d2p2="Direct to Phase II only", open="2027-01-06 (pre-released 2026-12-02)", close="2027-02-03 12:00 ET",
    status="pre-release", pi=DOD_SBIR_PI, sb_min="1/2 (Phase II)", ri_min="None required", own=DOD_OWN,
    sec=DOD_SEC_COMMON + "; ITAR-restricted", areas="1, 3", repo=links("lpbf", "campaign"),
    fit=2, why=("Non-aerospace or industrial-grade materials and processes for short-life engine parts; AM of small "
                "parts and alloy substitution fit, but it is Direct to Phase II and engine-specific."),
    sources="https://www.dodsbirsttr.mil/topics-app/ (DAF27BZ03-DV051) ; DAF SBIR 27.BZ D2P2 instructions (Release 3)")

add(key="dod-don27bz02-nv023", agency="DoD (Department of War)", component="Navy, Office of Naval Research",
    solicitation="DoW 2027 SBIR BAA (27.BZ), Release 2", topic="DON27BZ02-NV023",
    title="Attritable Turbine for Low-Cost Attack Systems (ATLAS)",
    url="https://www.dodsbirsttr.mil/topics-app/", route="SBIR only", est_awards="",
    p1="Base up to $200,000 plus option up to $115,000", p1_period="6-month base plus 6-month option",
    p2="Up to $2,000,000", p2_period="Set at Phase II", d2p2="No",
    open="2026-12-02", close="2027-01-06 12:00 ET", status="open",
    pi=DOD_SBIR_PI, sb_min="2/3 in Phase I, 1/2 in Phase II", ri_min="None required (university subcontract up to 1/3)",
    own=DOD_OWN, sec=DOD_SEC_COMMON + "; ITAR-restricted", areas="1, 2", repo=links("lpbf", "refparts"),
    fit=2, why=("A low-cost, 10-15-hour turbofan for attritable aircraft, where AM cuts part count; the lab could "
                "print and qualify small parts, but the prime must be an engine designer."),
    sources="https://www.dodsbirsttr.mil/topics-app/ (DON27BZ02-NV023) ; Navy SBIR 27.BZ Phase I instructions (Release 2)")

add(key="nist-mfg", agency="NIST (Commerce)", component="Technology Partnerships Office",
    solicitation="NIST SBIR NOFO (FY2026 was 2026-NIST-SBIR-01; FY2027 not yet posted)",
    topic="Research area: Manufacturing",
    title="Manufacturing (metals-based additive manufacturing standards, manufacturing robotics, data infrastructure, digital twins)",
    url="https://www.nist.gov/tpo/small-business-innovation-research-program-sbir", route="SBIR only", est_awards="",
    p1="Up to $100,000 plus up to $6,500 TABA in FY2025 (up to 10 awards); no FY2026 or FY2027 figure published", p1_period="6 months (FY2025)",
    p2="Up to $400,000 in FY2025 (that NOFO's Phase I awardees only)", p2_period="", d2p2="Not offered in recent NOFOs",
    open="Not yet posted (past NOFOs opened between late October and March)", close="", status="closed (watch)",
    pi="PI primarily employed by the company (more than half time) at award and during the work", sb_min="2/3 in Phase I, 1/2 in Phase II", ri_min="None required; NIST runs no STTR (subawards up to 1/3 in Phase I)",
    own="Standard SBA ownership and size rules", sec="Standard foreign-disclosure and due-diligence review",
    areas="1, 4", repo=links("monitoring", "twin"),
    fit=3, why=("Names metals-based AM standards, manufacturing data and digital twins, which match the monitoring "
                "and data work; Phase I is small, and no FY2027 call is posted yet."),
    sources="https://www.nist.gov/tpo/small-business-innovation-research-program-sbir ; https://www.grants.gov/")

add(key="dod-don26bz01-nv030", agency="DoD (Department of War)", component="Navy",
    solicitation="DoW 2026 SBIR BAA (26.BZ), Release 1 (closed)", topic="DON26BZ01-NV030",
    title="Artificial Intelligence and Machine Learning (AI/ML) for Additive Manufacturing (AM)",
    url="https://www.dodsbirsttr.mil/topics-app/", route="SBIR only", est_awards="",
    p1="Per Navy instructions at the time", p1_period="", p2="", p2_period="", d2p2="",
    open="", close="2026-06-03 (closed)", status="closed (watch)",
    pi=DOD_SBIR_PI, sb_min="2/3 in Phase I, 1/2 in Phase II", ri_min="None required", own=DOD_OWN,
    sec=DOD_SEC_COMMON, areas="1, 3", repo=links("lpbfparams", "bofn", "monitoring"),
    fit=4, why=("Asked for tools that take material, geometry and machine and return optimized build parameters "
                "with property predictions, which is the lab's LPBF parameter BO; watch the monthly DoD releases "
                "for a repeat."),
    sources="https://www.dodsbirsttr.mil/topics-app/ (closed topic DON26BZ01-NV030)")

add(key="nasa-aero5-s26b", agency="NASA", component="Glenn Research Center",
    solicitation="FY2026-2027 BAA Appendix 26B-I SBIR (closed)", topic="AERO.5.S26B",
    title="Improved Material Discovery through Leveraging Novel Modeling and Experimental Approaches",
    url="https://www.nasa.gov/sbir_sttr/", route="SBIR only", est_awards="",
    p1="", p1_period="", p2="", p2_period="", d2p2="", open="2026-04-21", close="2026-05-21 (closed)",
    status="closed (watch)", pi=NASA_PI, sb_min="2/3 in Phase I, 1/2 in Phase II",
    ri_min="None required; university subcontract up to 1/3 in Phase I", own=NASA_OWN, sec=NASA_SEC,
    areas="3, 4", repo=links("bofn", "calphad", "sdl"),
    fit=4, why=("AI/ML and physics-based material design with high-throughput experiments, AM and in-situ "
                "monitoring, and AI agents for discovery: the closest NASA match to the alloy and SDL work; not "
                "flagged as returning."),
    sources="https://www.nasa.gov/sbir_sttr/ (2026 Appendix B subtopics)")

add(key="doe-genesis-t3t4", agency="DOE", component="OTC, through ConnectWerx (Genesis Mission)",
    solicitation="FY26 Phase I - Genesis Mission (closed)", topic="Topics 3 and 4",
    title="Designing Materials with Predictable Functionality; Achieving AI-Driven Autonomous Laboratories",
    url="https://sbir-sttr.connectwerx.org/portfolio-items/fy26genesismission/", route="SBIR or STTR", est_awards="About 40 in all four topics",
    p1="Up to $250,000 ($256,500 with TABA)", p1_period="", p2="", p2_period="", d2p2="",
    open="2026-07-22", close="2026-09-10 14:00 ET (closed)", status="closed (watch)",
    pi=DOE_PI, sb_min="SBIR: 2/3 in Phase I. STTR: 40%", ri_min="STTR: 30%", own=DOE_OWN, sec=DOE_SEC,
    areas="3, 4", repo=links("bofn", "vcl", "twin", "campaign"),
    fit=4, why=("SI-driven inverse materials design and SI-run autonomous laboratories are the alloy and cloud-lab "
                "work exactly; closed, and no second Genesis SBIR round is announced."),
    sources="https://sbir-sttr.connectwerx.org/portfolio-items/fy26genesismission/")

# ---- watch rows that are not single topics (README tables only, not topics.csv) ----------------------
WATCH = [
    dict(key="dod-sttr-next", agency="DoD (Department of War)", topic="FY2027 STTR BAA Releases 4-9",
         title="new topics pre-release on the first Wednesday of each month",
         url="https://www.dodsbirsttr.mil/topics-app/", route="STTR only", status="upcoming", fit=None,
         close="2027-02-24 to 2027-07-21", open="2027-01-06 (Release 4 pre-release)", faculty_pi=True,
         why=("Releases 4-9 pre-release 2027-01-06, 02-03, 03-03, 04-07, 05-05 and 06-02 and close four to seven "
              "weeks after opening; Navy AI/ML-for-AM and AM-alloy topics have appeared in past releases.")),
    dict(key="nasa-sttr-next", agency="NASA", topic="2027 STTR appendix (not announced)",
         title="NASA expects 2-3 appendices a fiscal year; its only 2026 STTR call ran 2026-04-21 to 05-21",
         url="https://www.nasa.gov/sbir_sttr/", route="STTR only", status="upcoming", fit=None,
         close="unknown", open="unknown", faculty_pi=True,
         why=("By analogy with 2026, a spring 2027 STTR appendix is plausible but unannounced; NASA STTR lets the "
              "research institution employ the PI.")),
    dict(key="dod-sbir-next", agency="DoD (Department of War)", topic="FY2027 SBIR BAA and CSO Releases 4-9",
         title="new topics pre-release on the first Wednesday of each month",
         url="https://www.dodsbirsttr.mil/topics-app/", route="SBIR only", status="upcoming", fit=None,
         close="2027-02-24 to 2027-07-21", open="2027-01-06 (Release 4 pre-release)",
         why="Same monthly schedule as the STTR BAA; watch for AM, alloy and in-situ-monitoring topics."),
]

# ---- ranking -----------------------------------------------------------------------------------------
ACTIONABLE = {"open (pitch)", "open", "open (standing)", "pre-release", "upcoming"}
STTR_FACULTY_PI = {"DOE", "DoD (Department of War)", "NASA"}   # NSF requires a company-employed PI


def faculty_pi(r):
    return r.get("faculty_pi", r["agency"] in STTR_FACULTY_PI)


def sortkey(r, sttr_list):
    watch = r["status"] not in ACTIONABLE
    unknown = r.get("fit") is None
    return (watch, unknown, -(r.get("fit") or 0), (not faculty_pi(r)) if sttr_list else False,
            r.get("close") or "9999")


def ranked(route_ok, sttr_list, rank_field):
    """Sort, collapse each group (NSF) into its best row, and write the rank onto every member."""
    rows = [r for r in R + WATCH if r["route"] in route_ok]
    rows.sort(key=lambda r: sortkey(r, sttr_list))
    out, leaders = [], {}
    for r in rows:
        g = r.get("group")
        if g and g in leaders:
            r[rank_field] = leaders[g][rank_field]
            continue
        out.append(r)
        r[rank_field] = len(out)
        if g:
            leaders[g] = r
    return out


sttr = ranked(("STTR only", "SBIR or STTR"), True, "rank_sttr")
sbir = ranked(("SBIR only", "SBIR or STTR"), False, "rank_sbir")

COLS = [
    ("rank_sttr", "STTR rank"), ("rank_sbir", "SBIR rank"), ("route", "route"), ("agency", "agency"),
    ("component", "component"), ("solicitation", "solicitation"), ("topic", "topic number"), ("title", "title"),
    ("url", "url"), ("status", "status"), ("open", "open date"), ("close", "close date"),
    ("est_awards", "estimated awards"), ("p1", "Phase I amount"), ("p1_period", "Phase I period"),
    ("p2", "Phase II amount"), ("p2_period", "Phase II period"), ("d2p2", "Direct to Phase II or Fast-Track"),
    ("pi", "PI employment rule"), ("sb_min", "minimum work at small business"),
    ("ri_min", "minimum work at research institution"), ("own", "ownership and size"),
    ("sec", "security and export control"), ("areas", "lab work areas (1 LPBF, 2 reference parts, 3 alloys and powder, 4 self-driving lab)"),
    ("repo", "matching work in the lab's repos"), ("fit", "fit (1-5)"), ("why", "fit reason"), ("sources", "sources"),
    ("checked", "checked"),
]


def write_csv():
    rows = sorted(R, key=lambda r: (r.get("rank_sttr") or 99, r.get("rank_sbir") or 99))
    with open(HERE / "topics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([c[1] for c in COLS])
        for r in rows:
            w.writerow([r.get(k, "") for k, _ in COLS])


def short_close(r):
    c = r["close"]
    m = re.match(r"(\d{4}-\d{2}-\d{2})( \d{2}:\d{2} [A-Za-z ]+?)?(\s*\(.*\))?$", c)
    return c if not m else (m.group(1) + (m.group(2) or ""))


def table(rows, n=10):
    out = ["| # | Agency | Topic | Route | Closes | Fit | Why |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows[:n], 1):
        close = short_close(r) or r["status"]
        if r["status"].startswith("closed"):
            close = "closed; watch for a repeat"
        elif r["status"] == "open (standing)":
            close = "pitch any time; next full proposals 2027-03-04"
        elif r["status"] == "pre-release":
            o = r["open"].split(" ")[0]
            close = short_close(r) + " (opens " + o + ")" if o[:1].isdigit() else r["close"]
        elif r["status"] == "upcoming":
            close = r["close"]
        title = f"[{r['topic']}: {r['title']}]({r['url']})"
        if r.get("group") == "nsf":
            others = [m for m in R if m.get("group") == "nsf" and m is not r]
            title = (f"[NSF 26-510 / 26-511, {r['topic']}]({r['url']}); also "
                     + ", ".join(m["topic"].split(" (")[0] for m in others))
        fit = "watch" if r.get("fit") is None else str(r["fit"])
        if r["status"].startswith("closed"):
            fit += " (closed)"
        cells = [str(i), r["agency"].replace(" (Department of War)", ""), title, r["route"], close, fit, r["why"]]
        out.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return "\n".join(out)


def update_readme():
    p = HERE / "README.md"
    if not p.exists():
        return
    t = p.read_text()
    for name, rows in (("sttr", sttr), ("sbir", sbir)):
        a, b = f"<!-- top10-{name}:begin -->", f"<!-- top10-{name}:end -->"
        if a in t and b in t:
            t = t[: t.index(a) + len(a)] + "\n" + table(rows) + "\n" + t[t.index(b):]
    p.write_text(t)


if __name__ == "__main__":
    write_csv()
    update_readme()
    print(f"{len(R)} records; STTR list {len(sttr)}, SBIR list {len(sbir)}")
