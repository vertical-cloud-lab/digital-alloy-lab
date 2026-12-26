"""Ask Edison three questions about the scan controller. ask.py submit | ask.py fetch  (needs EDISON_PLATFORM_API_KEY)"""
import json, os, pathlib, sys, time
from edison_client import EdisonClient, JobNames
H = pathlib.Path(__file__).resolve().parent
BOARD = ("Context: a 166 x 100 mm, 4-layer board drives a galvanometer scan head over XY2-100 (2 MHz clock, RS-422) and a 500 W class "
         "fiber laser through its hardware gate input and a 0-10 V power input. Four isolated ground domains. An RP2350 module requests the gate; "
         "74LVC logic combines the request with an arm line, a watchdog, a timer, and two status inputs from optocouplers, then a dual-input "
         "isolated gate driver (IN+ and IN-) makes the laser gate. The separate safety circuit (E-stop, door switches, contactor) is not on this board. ")
Q = {
 "gate": BOARD + "Question: what do published standards, safety design guides and failure-mode studies say about single-fault tolerance for an "
         "electronic laser enable or gate chain like this? Cover: redundant channels and common-cause failures (shared supply, shared clock, shared input "
         "nodes, adjacent pins), solder bridge and open-pin failure modes and their relative rates, start-up self tests that reveal latent faults, "
         "and whether such a logic chain may be credited in ISO 13849 or IEC 60825 terms or must be treated as functional only.",
 "environment": BOARD + "It sits in a sealed die-cast aluminum box (about 188 x 120 mm, natural finish, no vents) on a bench beside a metal 3D printer with "
         "contactors, solid state relays, 24 V and 48 V switching supplies, servo stages, heaters and a galvo amplifier; board power is 2-4 W. "
         "Question: what does the literature say must be checked for electronics like this in operation: internal temperature rise and electrolytic "
         "capacitor and optocoupler aging in sealed boxes, electrical fast transients and electrostatic discharge, common-mode currents on cables between "
         "isolated grounds, shield termination, conductive metal powder contamination, vibration, and moisture? Give numbers and typical limits.",
 "layout": "Question: for a 4-layer mixed-signal board assembled by a low-cost board house, what does published evidence say about solder joint "
         "defects from open via-in-pad (wicking, voiding, insufficient solder) in relation to via diameter, pad size and plugging; the smallest safe distance "
         "from via to pad; copper balance and thermal relief effects on tombstoning of 0402-0805 parts; and the value of design-for-manufacture "
         "checks and pre-production review in reducing first-build failures? Give numbers with sources.",
}
c = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"]); ids = H / "task_ids.json"
if sys.argv[1] == "submit":
    if ids.exists(): raise SystemExit("already submitted")
    ids.write_text(json.dumps({k: str(c.create_task({"name": JobNames.LITERATURE_HIGH, "query": q})) for k, q in Q.items()}, indent=1)); print(ids.read_text())
else:
    left = json.loads(ids.read_text())
    for _ in range(90):
        for k, i in list(left.items()):
            t = c.get_task(i, verbose=True)
            if str(t.status) in ("success", "fail", "cancelled", "truncated"):
                raw = json.loads(t.model_dump_json()); (H / f"{k}.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
                a = raw["environment_frame"]["state"]["state"]["response"]["answer"]["formatted_answer"]
                (H / f"{k}.md").write_text(f"{a or t.status}\n", encoding="utf-8"); print(k, t.status, len(a or "")); left.pop(k)
        if not left: break
        time.sleep(30)
    print("left:", list(left))
