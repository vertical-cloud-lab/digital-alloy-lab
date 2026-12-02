"""Put the corrosion setup's printed parts into the lab's Onshape, one document per group of parts that are
assembled together, in Vertical Cloud Lab > vcl-shared > CubXL > corrosion setup. That folder was made by hand,
with Onshape's Create > Folder (2026-12-02): the REST API has no call for folders.

It runs against the signed-in Chrome of the Onshape rig (root CLAUDE.md, "Onshape: signing in through the
browser"). Every call is the REST API, made by fetch() inside that page with its session (onshape_session.py).

For each document in onshape_plan.DOCS:
1. create it, owned by Vertical Cloud Lab, with no tabs;
2. import each STEP file. The copy sent has the part's name as its STEP product name, and its file name
   becomes the Part Studio's name. "Join adjacent surfaces" is on: without it, the bench cell clamp came in
   as a surface;
3. set each part's name, part number (its BOM row) and description;
4. make each assembly: insert its parts at onshape_plan.py's transforms, the first (the base part) fixed and the
   rest free, then hold them all with one Group mate. Fixing every part works too, but Onshape then flags each
   one with "More than one part is fixed".

What's done is kept in the state file, so a rerun carries on where the last one stopped.

    python onshape_import.py [doc key ...]   # all, or some of: cap tray cup tube waste tiprack bench keys
    python onshape_check.py [doc key ...]    # then check what landed against the repo's STL files
"""
import json, os, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from onshape_session import OS
import onshape_plan as plan

FOLDER = "226ec787c161201bff865f30"      # Vertical Cloud Lab > vcl-shared > CubXL > corrosion setup
COMPANY = "69eaf7207a4e49d261c433fb"     # Vertical Cloud Lab, the owner of everything in CubXL
STATE = os.environ.get("ONSHAPE_IMPORT_STATE", "/tmp/onshape-import/state.json")
os.makedirs(os.path.dirname(STATE), exist_ok=True)
state = json.load(open(STATE)) if os.path.exists(STATE) else {}
save = lambda: json.dump(state, open(STATE, "w"), indent=1)
only = sys.argv[1:]   # doc keys to do; all if empty

o = OS()


def elements(did, wid):
    return o.api("GET", f"/api/v6/documents/d/{did}/w/{wid}/elements")


def named_copy(p):
    t = open(p["file"], encoding="latin-1").read()
    t, n = re.subn(r"PRODUCT\('[^']*',\s*'[^']*'", f"PRODUCT('{p['name']}','{p['name']}'", t, count=1)
    assert n == 1, p["file"]
    os.makedirs("/tmp/onshape-import/steps", exist_ok=True)
    dst = f"/tmp/onshape-import/steps/{p['tab']}.step"
    open(dst, "w", encoding="latin-1").write(t)
    return dst


def import_part(did, wid, p):
    before = {e["id"] for e in elements(did, wid)}
    src = named_copy(p)
    tr = o.upload(f"/api/v6/translations/d/{did}/w/{wid}", src, os.path.basename(src),
                  {"formatName": "", "flattenAssemblies": "true", "translate": "true", "yAxisIsUp": "false",
                   "allowFaultyParts": "true", "notifyUser": "false", "joinAdjacentSurfaces": "true"})
    tid = tr["id"]
    for _ in range(120):
        st = o.api("GET", f"/api/v6/translations/{tid}")
        if st["requestState"] != "ACTIVE":
            break
        time.sleep(2)
    if st["requestState"] != "DONE":
        raise RuntimeError(f"translation of {p['tab']}: {st['requestState']} {st.get('failureReason')}")
    new = [e for e in elements(did, wid) if e["id"] not in before]
    ps = [e for e in new if e["elementType"] == "PARTSTUDIO"]
    assert len(ps) == 1, (p["tab"], [(e["name"], e["elementType"]) for e in new])
    eid = ps[0]["id"]
    parts = o.api("GET", f"/api/v6/parts/d/{did}/w/{wid}/e/{eid}")
    assert len(parts) == 1, (p["tab"], [(q["name"], q["partId"]) for q in parts])
    rec = {"eid": eid, "tab": ps[0]["name"], "pid": parts[0]["partId"], "part_name": parts[0]["name"],
           "other_new_tabs": [(e["name"], e["elementType"]) for e in new if e["id"] != eid]}
    # part number, description and (if the STEP name didn't carry) the name
    md = o.api("GET", f"/api/v6/metadata/d/{did}/w/{wid}/e/{eid}/p/{rec['pid']}")
    ids = {q["name"]: q["propertyId"] for q in md.get("properties", [])}
    want = {"Part number": p["pn"], "Description": p["desc"]}
    if rec["part_name"] != p["name"]:
        want["Name"] = p["name"]
    props = [{"propertyId": ids[k], "value": v} for k, v in want.items() if k in ids]
    o.api("POST", f"/api/v6/metadata/d/{did}/w/{wid}/e/{eid}/p/{rec['pid']}", {"properties": props})
    rec["metadata_set"] = sorted(want)
    return rec


for d in plan.DOCS:
    if only and d["key"] not in only:
        continue
    S = state.setdefault(d["key"], {"parts": {}, "assemblies": {}})
    if "did" not in S:
        doc = o.api("POST", "/api/v6/documents", {"name": d["name"], "description": d["desc"], "parentId": FOLDER,
                                                    "ownerType": 1, "ownerId": COMPANY, "isPublic": False,
                                                    "isEmptyContent": True})
        S["did"], S["wid"] = doc["id"], doc["defaultWorkspace"]["id"]
        save()
        info = o.api("GET", f"/api/v6/documents/{S['did']}")
        print(f"[{d['name']}] created; parent ok: {info.get('parentId') == FOLDER}; owner: {(info.get('owner') or {}).get('name')}"
              f"; tabs at start: {[(e['name'], e['elementType']) for e in elements(S['did'], S['wid'])]}")
    did, wid = S["did"], S["wid"]
    for k, p in d["parts"].items():
        if k in S["parts"]:
            continue
        S["parts"][k] = import_part(did, wid, p)
        save()
        r = S["parts"][k]
        print(f"  part {k}: tab {r['tab']!r}, part {r['part_name']!r} ({r['pid']}), extra tabs {r['other_new_tabs']}")
    for aname, insts in d["assemblies"]:
        if aname in S["assemblies"]:
            continue
        a = o.api("POST", f"/api/v6/assemblies/d/{did}/w/{wid}", {"name": aname})
        aid = a["id"]
        groups = []
        for n, (k, (x, y, z, deg)) in enumerate(insts):
            r = S["parts"][k]
            groups.append({"instances": [{"documentId": did, "elementId": r["eid"], "partId": r["pid"],
                                          "isAssembly": False, "isWholePartStudio": False, "isFixed": n == 0}],
                           "transform": plan.transform(x, y, z, deg)})
        o.api("POST", f"/api/v6/assemblies/d/{did}/w/{wid}/e/{aid}/transformedinstances", {"transformGroups": groups})
        ids = [i["id"] for i in o.api("GET", f"/api/v6/assemblies/d/{did}/w/{wid}/e/{aid}")["rootAssembly"]["instances"]]
        group = {"feature": {"btType": "BTMMateGroup-65", "featureType": "mateGroup", "name": "Group 1", "suppressed": False,
                             "parameters": [{"btType": "BTMParameterQueryWithOccurrenceList-67", "parameterId": "occurrencesQuery",
                                             "queries": [{"btType": "BTMIndividualOccurrenceQuery-626", "path": [i]} for i in ids]}]}}
        st = o.api("POST", f"/api/v6/assemblies/d/{did}/w/{wid}/e/{aid}/features", group).get("featureState", {})
        S["assemblies"][aname] = {"eid": aid, "n": len(insts), "grouped": True}
        save()
        print(f"  assembly {aname!r}: {len(insts)} instances, the first fixed, Group 1 {st.get('featureStatus')}")
print("api calls:", o.calls)
o.close()
