"""Write ../test_order.csv: the order each anchor part sees its part-level tests, and the station that shows each.

The order comes from thread 3's ``qualification/cross-field/test_matrix.csv`` (issue 638, PR 642): the part-level
rows with a ``sequence`` number, sorted. The default ref is thread 3's branch as fetched into
``origin/claude/issue-638-20261223-0210``; run it against another ref, or ``main`` once thread 3 lands:

    git fetch origin claude/issue-638-20261223-0210
    python test_order.py [git-ref]

If the matrix can't be read, a provisional order (this thread's own reading of the field threads' qualification
notes) is written instead and every row is marked ``provisional``.
"""
import csv
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "test_order.csv")
REF = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/issue-638-20261223-0210"
PATH = "qualification/cross-field/test_matrix.csv"

# which animated station shows each matrix row (this thread's choice)
STATION = {
    # E1: Stuttgart hydrogen micro-injector
    "E1-T02": "ct", "E1-T03": "leak", "E1-T04": "flow", "E1-T09": "cutup", "E1-T05": "rig", "E1-T06": "hprig",
    "E1-T07": "ct_post", "E1-T08": "gtengine", "E1-T10": "field",
    # E2: 501F-class row-1 vane
    "E2-T02": "ct", "E2-T03": "thermography", "E2-T04": "cutup", "E2-T05": "coat", "E2-T06": "gtengine",
    "E2-T07": "field",
    # I1: lumbar interbody cage (ASTM F2077, F2267)
    "I1-T02": "ct", "I1-T03": "spine_static", "I1-T04": "spine_shear", "I1-T05": "spine_torsion",
    "I1-T06": "spine_fatigue", "I1-T07": "spine_shear_fatigue", "I1-T08": "spine_torsion_fatigue",
    "I1-T09": "subsidence", "I1-T10": "pushout", "I1-T11": "impaction", "I1-T12": "debris",
    # I3: patient-specific mandible plate (ASTM F382)
    "I3-T02": "scan", "I3-T03": "fourpoint", "I3-T04": "fourpoint_fatigue", "I3-T08": "release",
    # N1: PWR bottom nozzle
    "N1-T02": "ct", "N1-T03": "penetrant", "N1-T04": "static", "N1-T05": "flowloop", "N1-T06": "debrisloop",
    "N1-T07": "fullloop", "N1-T08": "gsi191", "N1-T10": "reactor", "N1-T11": "pool",
    # N2: HFIR rabbit capsule
    "N2-T02": "metrology", "N2-T03": "ct", "N2-T04": "burst", "N2-T05": "proof", "N2-T06": "leak",
    "N2-T09": "hfir", "N2-T10": "hotcell",
}


def station_for(row):
    if row["row_id"] in STATION:
        return STATION[row["row_id"]]
    t = row["test"].lower()
    for key, st in (("ct ", "ct"), ("leak", "leak"), ("burst", "burst"), ("fatigue", "fatigue"),
                    ("static", "static"), ("flow", "flow"), ("cut-up", "cutup")):
        if key in t:
            return st
    return "ct"


# this thread's provisional order (field threads' ANCHORS.md notes), used only if thread 3's matrix can't be read
PROVISIONAL = {
    "E1-h2-burner": [("ct", "CT of holes and bores", "ASTM E1570"), ("leak", "Proof and helium leak", "ASTM E499"),
                     ("flow", "Flow calibration", "OEM flow spec"), ("rig", "Atmospheric hydrogen rig", "OEM"),
                     ("hprig", "High-pressure rig", "OEM"), ("gtengine", "Engine test", "OEM")],
    "E2-cooled-vane": [("ct", "CT of the cooling passages", "ASTM E1570"),
                       ("thermography", "Water flow and hot-air thermography", "OEM"),
                       ("cutup", "Metallurgical cut-up", "ASTM E3"), ("gtengine", "Engine test", "OEM"),
                       ("field", "Field validation", "OEM")],
    "I1-interbody-cage": [("ct", "CT of the lattice", "ASTM E1570"), ("spine_static", "Static compression", "ASTM F2077"),
                          ("spine_shear", "Compression-shear", "ASTM F2077"), ("spine_torsion", "Torsion", "ASTM F2077"),
                          ("spine_fatigue", "Fatigue", "ASTM F2077"), ("subsidence", "Subsidence", "ASTM F2267")],
    "I3-patient-specific": [("scan", "3D scan against the plan", "FDA AM guidance"),
                            ("fourpoint", "Static bending", "ASTM F382"),
                            ("fourpoint_fatigue", "Bending fatigue", "ASTM F382"),
                            ("release", "Per-patient release", "21 CFR 820")],
    "N1-debris-filter": [("ct", "CT of the struts", "ASTM E1570"), ("static", "Mechanical load", "vendor"),
                         ("flowloop", "Pressure drop", "vendor"), ("debrisloop", "Debris capture", "vendor"),
                         ("reactor", "Lead use assemblies", "10 CFR 50 App. B"), ("pool", "Poolside inspection", "vendor")],
    "N2-irradiation-capsule": [("ct", "CT of the housings", "ASTM E1570"), ("leak", "Helium leak", "ASTM E499"),
                               ("burst", "Out-of-pile burst", "experimenter"), ("hfir", "HFIR irradiation", "HFIR"),
                               ("hotcell", "Hot-cell PIE", "experimenter")],
}


def read_matrix(ref):
    try:
        txt = subprocess.run(["git", "show", f"{ref}:{PATH}"], check=True, capture_output=True, text=True,
                             cwd=HERE).stdout
        sha = subprocess.run(["git", "log", "-1", "--format=%h", ref, "--", f":/{PATH}"], check=True,
                             capture_output=True, text=True, cwd=HERE).stdout.strip()
        return list(csv.DictReader(io.StringIO(txt))), sha
    except subprocess.CalledProcessError:
        return None, None


def main():
    rows, sha = read_matrix(REF)
    out = []
    if rows:
        for r in rows:
            if not r.get("sequence", "").strip() or r["level"] != "part":
                continue
            out.append(dict(part_id=r["part_id"], seq=int(r["sequence"]), row_id=r["row_id"],
                            station=station_for(r), test=r["test"], standard=r["standard"],
                            source=f"thread 3 qualification/cross-field/test_matrix.csv @ {sha}"))
    have = {o["part_id"] for o in out}
    for pid, lst in PROVISIONAL.items():
        if pid in have:
            continue
        for k, (st, test, std) in enumerate(lst, 1):
            out.append(dict(part_id=pid, seq=k, row_id="", station=st, test=test, standard=std,
                            source="provisional (this thread)"))
    out.sort(key=lambda o: (o["part_id"], o["seq"]))
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"wrote {len(out)} rows from {'thread 3 @ ' + sha if rows else 'the provisional order'}")


if __name__ == "__main__":
    main()
