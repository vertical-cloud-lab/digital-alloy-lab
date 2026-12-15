"""Submit, wait for and fetch this folder's Edison tasks (issue 451).

Reuses desktop-lpbf/edison/run_edison.py with its folder pointed here:

    python desktop-lpbf/analysis/optics/back-reflection/edison/run.py submit <folder> LITERATURE_HIGH
    python desktop-lpbf/analysis/optics/back-reflection/edison/run.py wait <folder> [<folder> ...] [--max-minutes 45]
    python desktop-lpbf/analysis/optics/back-reflection/edison/run.py fetch <folder>

`wait` blocks in Python (time.sleep), so run it as one foreground call. The API key is read from
EDISON_PLATFORM_API_KEY and never printed.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("run_edison", HERE.parents[3] / "edison" / "run_edison.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.HERE = HERE

if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    if cmd == "submit":
        mod.submit(rest[0], rest[1])
    elif cmd == "fetch":
        mod.fetch(rest[0])
    elif cmd == "wait":
        limit = 45.0
        if "--max-minutes" in rest:
            i = rest.index("--max-minutes")
            limit = float(rest[i + 1])
            rest = rest[:i] + rest[i + 2:]
        mod.wait(rest, limit)
    else:
        sys.exit(__doc__)
