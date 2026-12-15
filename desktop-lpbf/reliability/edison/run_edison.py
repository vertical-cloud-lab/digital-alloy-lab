"""Edison tasks for desktop-lpbf/reliability/ (issue 448).

A thin wrapper around ../../edison/run_edison.py that keeps the task folders here:

    python desktop-lpbf/reliability/edison/run_edison.py submit <folder> LITERATURE|LITERATURE_HIGH
    python desktop-lpbf/reliability/edison/run_edison.py wait <folder> [<folder> ...] [--max-minutes 45]
    python desktop-lpbf/reliability/edison/run_edison.py fetch <folder>

The API key is read from EDISON_PLATFORM_API_KEY and never printed.
"""

import importlib.util
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[2] / "edison" / "run_edison.py"
_spec = importlib.util.spec_from_file_location("run_edison", _SRC)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
m.HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    if cmd == "submit":
        m.submit(rest[0], rest[1])
    elif cmd == "fetch":
        m.fetch(rest[0])
    elif cmd == "wait":
        limit = 45.0
        if "--max-minutes" in rest:
            i = rest.index("--max-minutes")
            limit = float(rest[i + 1])
            rest = rest[:i] + rest[i + 2 :]
        m.wait(rest, limit)
    else:
        sys.exit(__doc__)
