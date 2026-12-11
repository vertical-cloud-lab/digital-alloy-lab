"""The gas and vacuum P&ID as gv_model.py lays it out, checked against control/io-list.csv (#351, extension 3).

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_pid.py        # -> PID.md

The diagram follows gv_model's layouts (FT-1, with what FT-0 and FT-1V change in the notes). The table finds each
io-list.csv gas tag (G-01 to G-07) among the parts drawn in FT-0, FT-1 and FT-1V, and lists the drawn instruments and
actuators that have no io-list row.
"""
from __future__ import annotations

import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(CAD))
IO = CAD.parent / "control" / "io-list.csv"

PID = r'''```mermaid
flowchart LR
  subgraph SUP["Argon supply, beside the bench"]
    C1[("size 300 cylinder 1, CGA 580")] --> P1["pigtail + check valve"]
    C2[("size 300 cylinder 2 (FT-1)")] --> P2["pigtail + check valve"]
    P1 --> HDR["Harris 9103310 left header (FT-1)"]
    P2 --> HDR
    HDR --> AD["Harris 9005708 union bushing, 1/2 NPT coupling, 9005700 valve (NPS to CGA 580, a shutoff)"] --> REG["Harris 25GX regulator (FT-0, FT-1V: 78595A5 on the cylinder)"]
  end
  REG -->|"1/4 in. ID hose (FT-1: McMaster 7915A3; FT-0, FT-1V: the 78595A5's own)"| IN["panel inlet (FT-1: 79215A713 in 50785K66; FT-0, FT-1V: 7919A26)"]
  subgraph PNL["Gas panel, bench front-left"]
    IN --> FM["RMC-104 rotameter, 40-400 SCFH (FT-1)"] --> T1(("tee 1"))
    T1 --> G01["G-01 main valve, NC, 8077K237"] --> T2(("tee 2"))
    T1 --> NV["needle valve 7833K76"] --> G02["G-02 low-flow valve, NC, 8262G022"] --> T2
    T2 --> T3(("tee 3"))
    BR["breather"] --> G03["G-03 vent valve, NC, 8262G022"] --> T3
    G07["G-07 room O2, OX-6: its alarm relay opens K4"]
  end
  T3 -->|"3/8 in. tube"| BF["3/8 in. bulkhead, left wall"]
  subgraph BOX["Box (FT-0, FT-1), or in FT-1V the cube with KF25 tube feedthroughs"]
    BF --> NZ["slot nozzle MK-27 (Ø40 bed: MK-11a)"] --> COL["collector MK-27c (Ø40 bed: MK-11b, line 1 only)"]
    COL -->|"3/8 in. stub, SS-810-6-6"| B1["1/2 in. bulkhead, right wall"]
    COL -->|"3/8 in. stub, SS-810-6-6"| B2["1/2 in. bulkhead, back wall (Ø40: capped)"]
  end
  B1 -->|"1/2 in. line 1"| TEE(("3/4 in. union tee"))
  B2 -->|"1/2 in. line 2 (FT-1V: plugged)"| TEE
  TEE --> CB["CB75 check valve, flow down"] --> HEPA["HEPA 5169K72, 9179K14 element"] --> G06["G-06 percent O2, OX-6, at the discharge"]
  CB -->|"1/8 NPT tap, 1/4 in. PTFE"| G04["G-04 trace-cell valve, NC"] --> G05["G-05 Alpha Omega 3000, trace O2"]
  subgraph VAC["FT-1V vacuum, cube left and back plates"]
    K1["KF25 port"] --> NIP["KF25 nipple, 3 in."] --> ELB["KF25 elbow, up"] --> V["4123K45 ball valve, by hand"] -->|"MH-QF-B80 bellows, 80 in."| PUMP["4396K21 rotary-vane pump"]
    K2["KF25 port"] --> RED["KF25-KF16 reducer"] --> PVG["PVG-500 Pirani gauge, RJ45"]
    K3["2 x KF25 ports"] --> FTH["9C-K25 electrical feedthroughs"]
  end
```'''

MATCH = {"G-05": ("Alpha Omega",)}        # tags the drawn names don't carry: matched by the device
UNLISTED = [("PVG-500 Pirani gauge (FT-1V)", "Ideal Vacuum PVG-500", "its RJ45 carries the analog output and power; no "
             "io-list row reads it, so the pump-purge cycle (E3) has no pressure signal"),
            ("4396K21 pump motor (FT-1V)", "rotary-vane pump", "no io-list row switches it; by hand, or a relay to add"),
            ("4123K45 ball valve (FT-1V)", "pump isolation valve", "by hand, no position switch: fine if the pump-purge "
             "is run by hand, a row to add if ftctl runs it"),
            ("RMC-104 and the needle valve", "Gas panel: argon flowmeter", "set by hand, no signal (as planned)"),
            ("PMP-24 sample pump (parts.csv G8, 'maybe')", "PMP-24", "only if the box's +5-10 mbar can't push the "
             "sample through the AO 3000; it would need a relay and a place on the bench")]


def main():
    import ft_model as M
    import gv_model as GV
    io = [r for r in csv.DictReader(open(IO)) if r["id"].startswith("G-") and r["id"] <= "G-07"]
    drawn = {}
    for st in ("FT-0", "FT-1", "FT-1V"):
        M.build(st)
        drawn[st] = sorted({nm for lay in GV.LAST for nm, *_ in lay.rows})
    rows = []
    for r in io:
        keys = MATCH.get(r["id"], (r["id"],))
        hit = {st: [n for n in names if any(k in n for k in keys)] for st, names in drawn.items()}
        every = sorted({n for v in hit.values() for n in v}, key=len)
        want = "valve" if r["type"] == "solenoid" else ""
        best = next((n for n in every if want in n and not any(w in n for w in (" tube", "fitting", r["id"] + "'s"))),
                    every[0] if every else None)
        rows.append((r["id"], r["device"].split(" (")[0], r["signal"],
                     r["from"] if r["type"] == "solenoid" else r["connector / pin"],
                     best.split(" (")[0] if best else "NOT DRAWN",
                     ", ".join(st for st, v in hit.items() if v) or "-"))
    md = ["# Gas and vacuum P&ID, from the model (#351)", "",
          "Generated by `gv_pid.py` from `gv_model.py`'s layouts and `control/io-list.csv`. Solid lines are tube or "
          "hose; the tags are io-list.csv's.", "", PID, "",
          "## io-list.csv's gas tags in the model", "",
          "| Tag | io-list device | Signal | Wired to | Drawn as | States |", "|---|---|---|---|---|---|"]
    md += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in rows]
    md += ["", "## Drawn, with no io-list row", "", "| Part | Drawn as | Note |", "|---|---|---|"]
    for part, key, note in UNLISTED:
        st = [s for s, names in drawn.items() if any(key in n for n in names)]
        nm = min((n for names in drawn.values() for n in names if key in n), key=len, default=None)
        md.append(f"| {part} | {nm.split(' (')[0] + ' (' + ', '.join(st) + ')' if nm else 'not drawn'} | {note} |")
    (HERE / "PID.md").write_text("\n".join(md) + "\n")
    print("wrote PID.md:", sum(r[4] != "NOT DRAWN" for r in rows), "of", len(rows), "tags drawn")


if __name__ == "__main__":
    main()
