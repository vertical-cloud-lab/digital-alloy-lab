"""Second way for M-11: the T3 rod's one 101.9 deg web, section properties by numeric integration of the tube
wall (no arc formulas), and the deflection and yield loads by direct beam sums.
Tube 12.7 OD x 0.889 wall (1/2 in. x 0.035 in.), web = the wall over 101.9 deg, window 6.5 mm tall."""
import json, math
ro, t = 6.35, 0.889; ri = ro - t
half = math.radians(101.9 / 2)
n_r, n_a = 400, 4000
A = Sx = Sy = Ixx = Iyy = 0.0
for i in range(n_r):
    r = ri + (i + 0.5) * t / n_r
    for j in range(n_a):
        a = -half + (j + 0.5) * 2 * half / n_a          # web centered on +y (the set screw's side)
        dA = r * (t / n_r) * (2 * half / n_a)
        x, y = r * math.sin(a), r * math.cos(a)
        A += dA; Sx += y * dA; Sy += x * dA; Ixx += y * y * dA; Iyy += x * x * dA
yc = Sx / A
I_weak = Ixx - A * yc ** 2        # about the centroidal axis parallel to x (the web bends toward/away from the axis)
I_strong = Iyy
# full tube
I_full = math.pi / 4 * (ro ** 4 - ri ** 4)
E, Sy_304 = 193e3, 205.0
h = 6.5                           # window height: the web is a short column/beam of this length
# plate: T3 112 x 51 with the rod socket 8.5 mm in front of the plate's center (ft_model T3["socket"]), so the long
# edges are 17 and 34 mm from the rod axis. A force F at a long edge puts a moment F * arm on the web about the x
# axis through the web's centroid (weak axis); rotation over the window height = M h / (E I); the edge moves arm * rot
arm_near, arm_edge, arm_end = 17.0, 34.0, 56.0
rot_per_Nmm = h / (E * I_weak)
F_002 = 0.02 / (arm_edge * arm_edge * rot_per_Nmm)
F_002_near = 0.02 / (arm_near * arm_near * rot_per_Nmm)
c_weak = max(ro - yc, yc - ri * math.cos(half))
M_yield_weak = Sy_304 * I_weak / c_weak
c_strong = ro * math.sin(half)
M_yield_strong = Sy_304 * I_strong / c_strong
out = dict(area_mm2=round(A, 2), centroid_from_axis_mm=round(yc, 3), I_weak_mm4=round(I_weak, 2), I_strong_mm4=round(I_strong, 1),
           I_full_mm4=round(I_full, 1), weak_over_full=round(I_weak / I_full, 4),
           force_at_far_long_edge_for_0p02mm_N=round(F_002, 1), force_at_near_long_edge_for_0p02mm_N=round(F_002_near, 1),
           yield_force_at_far_long_edge_N=round(M_yield_weak / arm_edge, 1), yield_force_at_near_long_edge_N=round(M_yield_weak / arm_near, 1),
           yield_force_at_plate_end_N=round(M_yield_strong / arm_end, 1))
print(json.dumps(out, indent=1))
