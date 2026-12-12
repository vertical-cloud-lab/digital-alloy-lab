"""FreeCAD CAM on the simplified pieces (issue 391, task 2): fab/cam.py unchanged except for its paths.

fab/cam.py (FreeCAD 1.0.2's CAM workbench, headless; PR 266's freecad_cam.py method) reads /tmp/ft-fab and writes into
fab/. This copies it to /tmp/pareto-cam/cam.py with SCR = /tmp/pareto-fab (simplify.py's BREPs and pieces.json),
G-code into out/gcode/ and the results into out/cam_variants.json, and runs it under freecadcmd.

    python desktop-lpbf/pareto/outsourced-parts/simplify.py      # first
    python desktop-lpbf/pareto/outsourced-parts/cam_variants.py  # FreeCAD at $FREECADCMD or the extracted AppImage
"""
from __future__ import annotations

import os
import pathlib
import re
import subprocess

from common import FAB, OUT

FREECADCMD = os.environ.get("FREECADCMD", "/tmp/setup/squashfs-root/usr/bin/freecadcmd")


def main():
    src = (FAB / "cam.py").read_text()
    src = re.sub(r"try:\n    HERE = os\.path\.dirname\(os\.path\.abspath\(__file__\)\)\nexcept NameError:\n    HERE = .*\n",
                 f"HERE = {str(FAB)!r}\n", src)
    src = src.replace('SCR = "/tmp/ft-fab"', 'SCR = "/tmp/pareto-fab"')
    src = src.replace('GDIR = os.path.join(HERE, "gcode")', f'GDIR = {str(OUT / "gcode")!r}')
    src = src.replace('OUT_JSON = os.path.join(HERE, "out", "cam.json")', f'OUT_JSON = {str(OUT / "cam_variants.json")!r}')
    assert "pareto-fab" in src and "cam_variants.json" in src and f"HERE = {str(FAB)!r}" in src
    d = pathlib.Path("/tmp/pareto-cam")
    d.mkdir(exist_ok=True)
    (d / "cam.py").write_text(src)
    (OUT / "gcode").mkdir(exist_ok=True)
    cmd = [FREECADCMD, "-c", "import runpy; runpy.run_path('/tmp/pareto-cam/cam.py', run_name='__main__')"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    print(r.stdout[-3000:])
    print(r.stderr[-2000:])


if __name__ == "__main__":
    main()
