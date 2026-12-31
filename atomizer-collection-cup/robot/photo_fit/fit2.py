import math, sys
import numpy as np
sys.path.insert(0, "/tmp/photoE_fit/scripts")
import fit as F

PICKS = [
    ("cabinet top front left",  (-403.0, 148.0, 1600.0), (1151.7, 2690.0), 1.0, "cabinet (x videos, front y measured, top vendor)"),
    ("cabinet top front right", (342.0, 148.0, 1600.0),  (1850.0, 2736.6), 1.0, "cabinet"),
    ("cabinet top back right",  (342.0, 665.0, 1600.0),  (2183.0, 2729.5), 1.0, "cabinet (back y from videos/vendor)"),
    ("switch plate top left",   (192.0, 138.0, 1145.0),  (1739.4, 3455.6), 1.0, "main_switch (videos)"),
    ("switch plate top right",  (272.0, 138.0, 1145.0),  (1817.5, 3471.3), 1.0, "main_switch (videos)"),
    ("switch plate bottom right", (272.0, 138.0, 1055.0), (1818.4, 3579.7), 1.0, "main_switch (videos)"),
    ("lid knob ball",           (-153.4, -10.2, 1445.9), (1238.6, 2996.4), 1.0, "lid_knob_ball (videos)"),
]
LINES = [
    ("cabinet front left edge",  ((-403.0, 148.0, 1450.0), (-403.0, 148.0, 1600.0)), ((1149.3, 2800.0), (1151.7, 2690.0)), 1.0),
    ("cabinet front right edge", ((342.0, 148.0, 1500.0), (342.0, 148.0, 1600.0)), ((1850.0, 2820.0), (1850.0, 2737.0)), 1.0),
    ("cabinet back right edge",  ((342.0, 665.0, 300.0), (342.0, 665.0, 1600.0)), ((2221.0, 3990.0), (2183.0, 2730.0)), 1.0),
]
if __name__ == "__main__":
    sel = sys.argv[1:] or None
    picks = PICKS if not sel else [p for p in PICKS if any(s in p[0] for s in sel)]
    for ff in (3000.0, None):
        print("=== f", ff, " picks", len(picks))
        r = F.solve(picks, LINES, ff)
        F.report(r, picks, LINES, ff)
        np.save(f"/tmp/photoE_fit/cam2_{'fixed' if ff else 'free'}.npy", r.x)
