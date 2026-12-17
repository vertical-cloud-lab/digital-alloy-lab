"""Write ../test_order.csv: the order each anchor part sees its part-level tests, and the station that shows each.

The order comes from thread 3's ``qualification/test_matrix.csv`` (issue 572): the rows with a ``sequence`` number,
sorted. Run it against thread 3's branch or ``main`` once that lands:

    python test_order.py [git-ref]     # default: origin/claude/issue-572-20261217-2132

If the matrix can't be read, a provisional order (this thread's own reading of the sources) is written instead and
every row is marked ``provisional``.
"""
import csv
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "test_order.csv")
REF = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/issue-572-20261217-2132"

# which animated station shows each matrix row (this thread's choice)
STATION = {
    "P1-T03": "ct", "P1-T05": "proof", "P1-T06": "flow", "P1-T07": "hotfire", "P1-T08": "ct_post", "P1-T04": "cutup",
    "P2-T03": "ct", "P2-T04": "proof", "P2-T05": "leak", "P2-T06": "vibe", "P2-T07": "cycle", "P2-T08": "burst",
    "P2-T09": "cutup",
    "P3-T03": "ct", "P3-T04": "proof", "P3-T05": "flow", "P3-T06": "vibe", "P3-T07": "rig", "P3-T08": "coking",
    "P3-T09": "engine",
    "P4-T03": "ct", "P4-T04": "static", "P4-T05": "fatigue", "P4-T06": "fit",
    "P5-T01": "ct", "P5-T02": "static", "P5-T03": "fatigue", "P5-T05": "fit",
    "P6-T02": "ct", "P6-T03": "rough", "P6-T04": "s11", "P6-T05": "pattern", "P6-T06": "vibe", "P6-T07": "tvac",
    "P6-T08": "s11_post",
}

PROVISIONAL = {
    "P1-injector": [("ct", "CT and first article inspection", "ASTM E1570"),
                    ("proof", "Proof pressure and helium leak test", "NASA-STD-5012"),
                    ("flow", "Water cold-flow calibration", "program-specific"),
                    ("hotfire", "Hot-fire campaign", "program qualification plan"),
                    ("ct_post", "Post-fire CT and flow re-check", "ASTM E1570")],
    "P2-tank": [("ct", "CT and internal volume", "ASTM E1570"), ("proof", "Proof at 1.5x MEOP (600 psi)", "AIAA S-080"),
                ("leak", "Helium leak test", "ASTM E499"), ("vibe", "Random vibration, 14.1 Grms", "GSFC-STD-7000"),
                ("cycle", "Pressure cycling", "AIAA S-080"), ("burst", "Burst", "AIAA S-080")],
    "P3-fuelnozzle": [("ct", "CT and first article inspection", "ASTM E1570"), ("flow", "Flow and spray pattern", "OEM"),
                      ("rig", "Combustor rig", "OEM rig plan"), ("engine", "Engine tests", "14 CFR 33")],
    "P4-pylonbracket": [("ct", "CT and first article inspection", "ASTM E1570"), ("static", "Static test", "14 CFR 25.305"),
                        ("fatigue", "Fatigue test", "14 CFR 25.571")],
    "P5-kickbracket": [("ct", "CT and fit check", "AS9102"), ("static", "Static test", "MIL-STD-1530D"),
                       ("fit", "Trial installation", "depot disposition")],
    "P6-horn": [("ct", "CT and dimensions", "ASTM E1570"), ("pattern", "Gain and pattern at 118.75 GHz", "program RF"),
                ("vibe", "Random vibration", "GSFC-STD-7000"), ("tvac", "Thermal vacuum", "GSFC-STD-7000")],
}


def read_matrix(ref):
    try:
        txt = subprocess.run(["git", "show", f"{ref}:qualification/test_matrix.csv"], check=True,
                             capture_output=True, text=True, cwd=HERE).stdout
        # the commit that last changed the matrix, not the branch tip
        sha = subprocess.run(["git", "log", "-1", "--format=%h", ref, "--", ":/qualification/test_matrix.csv"],
                             check=True, capture_output=True, text=True, cwd=HERE).stdout.strip()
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
                            station=STATION.get(r["row_id"], "ct"), test=r["test"], standard=r["standard"],
                            source=f"thread 3 test_matrix.csv @ {sha}"))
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
