"""Run one case of PR 556's pr510_scenarios.py on a joined tree: one_case.py <joined control> <case name> [kind]"""
import json, runpy, sys
dest, name = sys.argv[1], sys.argv[2]
kind = sys.argv[3] if len(sys.argv) > 3 else "fake"
sys.argv = ["pr510_scenarios.py", dest, "/dev/null", kind]
g = runpy.run_path(f"{dest}/tests/pr510_scenarios.py", run_name="not_main")
r = g["CASES"][name](kind)
print(json.dumps({k: r.get(k) for k in ("result", "fault", "message", "layers_done", "holds", "rows", "prompts")}, default=str, indent=0))
