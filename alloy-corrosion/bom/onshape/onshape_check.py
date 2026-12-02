"""Check what landed in Onshape against the repo's STL files: each part's body type, volume and bounding box; each
assembly's instances, which one is fixed, its mate features and transforms; and each assembly's bounding box against
the STLs moved the same way. Writes /tmp/onshape-import/check-<keys>.json (onshape.json is made from it)."""
import json, math, os, struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from onshape_session import OS
import onshape_plan as plan

state = json.load(open(os.environ.get("ONSHAPE_IMPORT_STATE", "/tmp/onshape-import/state.json")))
only = sys.argv[1:]
o = OS()


def stl(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    if 84 + 50 * n == len(b):
        a = np.frombuffer(b[84:], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n)
        tri = a["v"].astype(float)
    else:   # ascii
        v = [list(map(float, l.split()[1:4])) for l in b.decode().splitlines() if l.strip().startswith("vertex")]
        tri = np.array(v).reshape(-1, 3, 3)
    vol = np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6.0
    return tri.reshape(-1, 3), abs(vol)


def tmat(x, y, z, deg):
    return np.array(plan.transform(x, y, z, deg)).reshape(4, 4)


report = {}
for d in plan.DOCS:
    if only and d["key"] not in only:
        continue
    S = state[d["key"]]
    did, wid = S["did"], S["wid"]
    R = report.setdefault(d["name"], {"url": f"https://cad.onshape.com/documents/{did}", "parts": {}, "assemblies": {}})
    verts = {}
    for k, p in d["parts"].items():
        r = S["parts"][k]
        v, vol = stl(p["file"].replace(".step", ".stl"))
        verts[k] = v
        parts = o.api("GET", f"/api/v6/parts/d/{did}/w/{wid}/e/{r['eid']}")
        md = o.api("GET", f"/api/v6/metadata/d/{did}/w/{wid}/e/{r['eid']}/p/{r['pid']}")
        props = {q["name"]: q.get("value") for q in md.get("properties", [])}
        mp = o.api("GET", f"/api/v6/partstudios/d/{did}/w/{wid}/e/{r['eid']}/massproperties?partId={r['pid']}")
        body = mp["bodies"].get(r["pid"]) or mp["bodies"]["-all-"]
        os_vol = body["volume"][0] * 1e9
        bb = o.api("GET", f"/api/v6/partstudios/d/{did}/w/{wid}/e/{r['eid']}/boundingboxes")
        lo = np.array([bb["lowX"], bb["lowY"], bb["lowZ"]]) * 1000
        hi = np.array([bb["highX"], bb["highY"], bb["highZ"]]) * 1000
        dlo, dhi = np.abs(lo - v.min(0)).max(), np.abs(hi - v.max(0)).max()
        R["parts"][r["tab"]] = {"name": parts[0]["name"], "body_type": parts[0].get("bodyType"), "part_number": props.get("Part number"),
                                "volume_mm3": round(os_vol, 1), "stl_volume_mm3": round(vol, 1),
                                "volume_diff_pct": round(100 * (os_vol - vol) / vol, 3),
                                "bbox_mm": [round(float(x), 2) for x in (*lo, *hi)],
                                "bbox_max_diff_from_stl_mm": round(float(max(dlo, dhi)), 3)}
    for aname, insts in d["assemblies"]:
        a = S["assemblies"][aname]
        ad = o.api("GET", f"/api/v6/assemblies/d/{did}/w/{wid}/e/{a['eid']}")
        root = ad["rootAssembly"]
        occ = root["occurrences"]
        bb = o.api("GET", f"/api/v6/assemblies/d/{did}/w/{wid}/e/{a['eid']}/boundingboxes")
        lo = np.array([bb["lowX"], bb["lowY"], bb["lowZ"]]) * 1000
        hi = np.array([bb["highX"], bb["highY"], bb["highZ"]]) * 1000
        allv = []
        for k, (x, y, z, deg) in insts:
            m = tmat(x, y, z, deg)
            allv.append(verts[k] @ m[:3, :3].T * 1 + m[:3, 3] * 1000)
        allv = np.vstack(allv)
        exp_lo, exp_hi = allv.min(0), allv.max(0)
        # each instance's transform vs the plan (match by order of insertion)
        want = sorted([tuple(np.round(plan.transform(*t), 6)) for _, t in insts])
        got = sorted([tuple(np.round(q["transform"], 6)) for q in occ])
        R["assemblies"][aname] = {"instances": len(root["instances"]), "planned": len(insts),
                                  "fixed": sum(1 for q in occ if q.get("fixed")), "fixed_is_base": [q["path"][0] for q in occ if q.get("fixed")] == [i["id"] for i in root["instances"] if i["elementId"] == S["parts"][insts[0][0]]["eid"]], "mate_features": [f.get("featureType") for f in (o.api("GET", f"/api/v6/assemblies/d/{did}/w/{wid}/e/{a['eid']}/features").get("features") or [])],
                                  "transforms_match_plan": want == got,
                                  "bbox_mm": [round(float(x), 2) for x in (*lo, *hi)],
                                  "bbox_max_diff_from_stls_mm": round(float(max(np.abs(lo - exp_lo).max(), np.abs(hi - exp_hi).max())), 3)}
os.makedirs("/tmp/onshape-import", exist_ok=True)
json.dump(report, open("/tmp/onshape-import/check-" + ("-".join(only) or "all") + ".json", "w"), indent=1)
print(json.dumps(report, indent=1))
print("api calls:", o.calls)
o.close()
