"""Thickness maps (top views) and side views of the cord strips (issue #347): powder/dem_figures.py's routines pointed
at spread_cord.py's runs in /tmp/doserline/spread/. Writes ../out/spread/cord_topview.png and cord_sideview.png.

    /tmp/venv/bin/python spread_figs.py cord_g80_v40_low_D1.8 cord_g80_v40_low_D0.7 cord_g80_v40_high_D1.8
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spread_cord as sc  # noqa: E402  (sets dem_spread's cord geometry, WORK and OUT)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "powder")))
import dem_figures as F  # noqa: E402

F.D = sc.ds
F.OUT = sc.ds.OUT

if __name__ == "__main__":
    cases = sys.argv[1:]
    F.topviews(cases)
    os.replace(os.path.join(F.OUT, "dem_topview.png"), os.path.join(F.OUT, "cord_topview.png"))
    F.sideviews(cases)
    os.replace(os.path.join(F.OUT, "dem_sideview.png"), os.path.join(F.OUT, "cord_sideview.png"))
    print(os.path.join(F.OUT, "cord_topview.png"))
