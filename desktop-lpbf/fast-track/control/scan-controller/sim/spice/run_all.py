"""Run every scan-controller ngspice simulation (issue 551) and regenerate out/*.json and img/.

    python3 run_all.py            # all five, about 10 minutes on one core
    python3 run_all.py gate rs422 # a subset, by module name

Needs ngspice (tested with 45.2), numpy and matplotlib. Each module writes its decks (*.cir) next to this file,
so any case can be rerun by hand with `ngspice -b <deck>.cir`.
"""
from __future__ import annotations

import importlib
import sys
import time

ORDER = ["rs422", "analog", "gate", "input24", "isosupply"]


def main(argv):
    names = argv or ORDER
    for name in names:
        t0 = time.time()
        print(f"== {name}", flush=True)
        importlib.import_module(name).main()
        print(f"== {name} done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
