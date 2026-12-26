"""The job file and the two drill-map files in the order zip, round 6's and round 4's (my own code; standard
library only, so it can be run with python3 -I on files unpacked from a zip).

    python3 -I zip_extras.py ZIP_DIR ROUND4_ZIP_DIR
"""
import glob
import json
import os
import re
import sys

print("1. The job file in the zip")
for z in sys.argv[1:3]:
    for f in glob.glob(os.path.join(z, "*.gbrjob")):
        j = json.load(open(f))
        gs = j.get("GeneralSpecs", {})
        print("  ", os.path.basename(os.path.dirname(f)) or z, {k: gs.get(k) for k in ("Size", "LayerNumber", "BoardThickness", "Finish")})
        for m in j.get("MaterialStackup", []):
            if m.get("Type") in ("Copper", "Dielectric"):
                print("      ", m.get("Type"), m.get("Name"), m.get("Thickness"), m.get("Material", ""))

print()
print("2. The two drill-map files: extent of what they draw, round 6's zip and round 4's")
for z in sys.argv[1:3]:
    for f in sorted(glob.glob(os.path.join(z, "*drl_map*"))):
        t = open(f, errors="replace").read()
        m = re.search(r"%FSLAX(\d)(\d)Y\d\d\*%", t)
        div = 10 ** int(m.group(2))
        unit = "mm" if "%MOMM" in t else "inch"
        xs = [int(a) / div for a in re.findall(r"X(-?\d+)", t)]
        ys = [int(a) / div for a in re.findall(r"Y(-?\d+)", t)]
        print(f"   {z.rstrip('/').split('/')[-1]:6} {os.path.basename(f):42} {unit} x {min(xs):8.2f} to {max(xs):8.2f}, y {min(ys):8.2f} to {max(ys):8.2f}; {len(t)} bytes")
