"""Run the bought-chain interlock check and write out/interlock-bought.json and .txt (issue #392).

The model is fast-track/control/ftctl/interlock_bought.py: every safety relay in its RELAYS with every laser interlock
type in its LASERS; 1,048,576 transitions per two-loop pairing, plus every single fault. options.py reads the JSON
for the CTL-SAFE-* rows. Takes a few minutes.

    python3 interlock_run.py
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parents[1] / "fast-track" / "control"
sys.path.insert(0, str(CONTROL))

from ftctl import interlock_bought as ib  # noqa: E402
from ftctl.interlock import CONTACTS, DEVICES  # noqa: E402


def main():
    results = ib.check_all()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "interlock-bought.json").write_text(json.dumps(
        dict(model="ftctl/interlock_bought.py", devices=list(DEVICES), contacts=len(CONTACTS), results=results),
        indent=1))
    lines = [ib.report(results)]
    lines += ["", "Relays: " + "; ".join(f"{k}: {v['part']} ({v['source']})" for k, v in ib.RELAYS.items())]
    (out / "interlock-bought.txt").write_text("\n".join(lines) + "\n")
    for r in results:
        print(f"{r['relay']:20s} {r['laser']:12s} {r['transitions']:>10,d}  {r['verdict']}")


if __name__ == "__main__":
    main()
