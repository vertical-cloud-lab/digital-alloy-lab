"""Second way for the piston rails' class (M-07, added after the comparison with PR 561's row STR-19).

HIWIN's MG series catalog (2025), table 2-4-5, gives the running parallelism of an MGN block over a rail 125 to
200 mm long as 15 um (class C), 9 um (H) and 4 um (P). An unclassed rail has no figure. The catalog bounds the
block's path, not its angle, and the plate's tilt comes from the angle. Two shapes for the path's error d over a
rail of length L, and the change of the block's angle over a build's stroke s:
- a smooth bow (a parabola of depth d): 8 d s / L^2;
- two half-waves along the rail (y = d/2 sin(pi z / w), w = L/2): at most d k sin(k s / 2), k = pi / w.
Shorter waves than the block (MGN12H: 45 mm long) are averaged out by its balls, so they are left out.
The plate's tilt change across its length b is the angle change times b.
"""
import json, math
L, s, b = 150.0, 15.0, 112.0          # rail length, a T3 build's stroke, the T3 plate's length (mm)
out = {}
for cls, d_um in (("C", 15.0), ("H", 9.0), ("P", 4.0)):
    d = d_um / 1000.0
    bow = 8 * d * s / (L * L) * b * 1000.0
    k = math.pi / (L / 2)
    wave = d * k * math.sin(k * s / 2) * b * 1000.0
    out[cls] = {"running_parallelism_um": d_um, "tilt_change_um_across_plate_bow": round(bow, 1),
                "tilt_change_um_across_plate_two_waves": round(wave, 1)}
out["against"] = "PR 561 row STR-19: 20-25 um (C), 5 um (H), 100-190 um (unclassed); a T3 layer is 30 um"
print(json.dumps(out, indent=1))
