"""MK-22b collar torque by hand (Fable, Dec 30). Inputs: the drawing, Climax's GM2C table, an M6 screw."""
import math, json
E, G, NU = 68900.0, 26000.0, 0.33          # 6061-T6, MPa
DS = 34.96                                  # sleeve OD, mid-band of 35.00 -0.02/-0.06
Z_SLOT, Z_TOP, W_COL = 10.0, 36.0, 15.0     # saw cut's end, sleeve end, collar width (top flush)
L = (Z_TOP - W_COL/2) - Z_SLOT              # slot end to the collar's mid-plane = 18.5
D_SCREW = 6.0

def preload(T, K):                          # N per screw
    return T*1000.0/(K*D_SCREW)

def k_factor(mu, p=1.0, d2=5.35, dh=8.3):   # M6 x 1, head bearing mean dia 8.3
    return (p/(2*math.pi) + mu*d2/(2*math.cos(math.radians(30))) + mu*dh/2)/D_SCREW

def half(d, c):
    """one half-shell for barrel d and radial clearance c"""
    ri, ro = (d + 2*c)/2, DS/2
    t, R = ro - ri, (ro + ri)/2
    A = math.pi/2*(ro**2 - ri**2)
    ybar = 4/(3*math.pi)*(ro**3 - ri**3)/(ro**2 - ri**2)
    I = math.pi/8*(ro**4 - ri**4) - A*ybar**2
    f_b = L**3/(3*E*I)                      # bending, load at the collar's mid-plane
    f_s = L/(0.394*G*A)                     # shear, form factor of a thin half tube loaded on its symmetry axis
    k_cant = 1/(f_b + f_s)                  # (A) cross-section keeps its shape
    out = dict(t=t, R=R, A=A, ybar=ybar, I=I, k_cant=k_cant)
    for b in (15.0, 26.0):                  # (B) crown pushed in, feet stay: semicircular arch, width b
        Ir = b*t**3/12
        out[f"k_ring_b{int(b)}"] = E*Ir/(0.178*R**3)
    return out

rows = []
for d in (25.6, 27.0, 29.5):
    for c in (0.015, 0.025):
        h = half(d, c)
        kA = h["k_cant"]
        kB = 1/(1/kA + 1/h["k_ring_b26"])
        for T in (0.75, 1.00, 1.25, 1.50, 1.75):
            for K in (0.15, 0.20, 0.30):
                W = 2*preload(T, K)
                r = dict(d=d, c=c, T=T, K=K, W=round(W), t=round(h["t"], 2),
                         kA=round(kA), kB=round(kB),
                         N_A=round(max(0.0, W - kA*c)), N_B=round(max(0.0, W - kB*c)))
                # sleeve stress with the barrel in, model A (the larger): root moment S*L, S = min(W, kA*c)
                S = min(W, kA*c)
                M = S*L
                r["sig_root_cut_edge"] = round(M*(h["ybar"] - 0.65)/h["I"], 1)
                r["sig_root_crown"] = round(M*(DS/2 - h["ybar"])/h["I"], 1)
                # empty sleeve: all of W bends the half-shell
                Me = W*L
                r["empty_cut_edge"] = round(Me*(h["ybar"] - 0.65)/h["I"], 1)
                r["empty_crown"] = round(Me*(DS/2 - h["ybar"])/h["I"], 1)
                rows.append(r)

print("K from friction: mu 0.12 -> %.3f, 0.15 -> %.3f, 0.20 -> %.3f" % (k_factor(.12), k_factor(.15), k_factor(.20)))
print("L =", L)
for d in (25.6, 27.0, 29.5):
    for c in (0.015, 0.025):
        h = half(d, c)
        print(f"d={d} c={c}: t={h['t']:.2f} R={h['R']:.2f} I={h['I']:.0f} ybar={h['ybar']:.2f} "
              f"k_cant={h['k_cant']:.0f} k_ring15={h['k_ring_b15']:.0f} k_ring26={h['k_ring_b26']:.0f} "
              f"close A={h['k_cant']*c:.0f} N  close B={c/(1/h['k_cant']+1/h['k_ring_b26']):.0f} N")
print()
print(" d     c      T    K    W    N_A   N_B  root(cut,crown)  empty(cut,crown)")
for r in rows:
    if r["K"] == 0.20:
        print(f"{r['d']:5} {r['c']:.3f} {r['T']:5.2f} {r['K']:.2f} {r['W']:5d} {r['N_A']:5d} {r['N_B']:5d}"
              f"   {r['sig_root_cut_edge']:6.1f} {r['sig_root_crown']:6.1f}    {r['empty_cut_edge']:6.1f} {r['empty_crown']:6.1f}")
# (the table above is the record; no file is written)
