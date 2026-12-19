#!/usr/bin/env python3
"""Rubber-duck section 6 (PR 294): the diverging lens over the Kentek dump for S2's power steps (README section 3.2
item 4), at 400 W.

Lens: Edmund #21-027 (page id 47630), Ø6.0 mm x -12 mm FL, UV fused silica plano-concave, CA 5.4 mm, R1 -5.50 mm,
Rabs < 0.25 % at 1064 nm (vendor, read Dec 19 02:17-02:19 UTC). Alternatives: an Ø8 mm x -12 mm (Thorlabs
LC4291-1064; CA taken as 90 %, estimate) and Edmund #21-029, Ø9 mm x -13.5 mm (CA 90 %, estimate).
Beam: Gaussian, collimated 1/e2 diameter Dc = 5.0 mm (IPG's usual) or 7.5 mm, converging from the f-theta
(F = 254.4 mm) toward the focal plane; the lens sits h above it. Kentek ABD-2CNP: 50.8 mm target, 150 W/cm2 (vendor);
the peak of a Gaussian is 2 P / (pi w^2), so 400 W needs a 1/e2 diameter of 26.1 mm or more.

  python dump_lens.py
"""
import math

import numpy as np

F, P = 254.4, 400.0
Z_R = 3.88            # Rayleigh range at the focus (5 mm beam, M2 1.1; ft1t3-optics.md)
SLIDE_HOLDER_LIP = 125.5
LENSES = (("#21-027 Ø6 x -12 (CA 5.4, vendor)", 5.4, -12.0),
          ("Ø8 x -12 (CA ~7.2, estimate)", 7.2, -12.0),
          ("#21-029 Ø9 x -13.5 (CA ~8.1, estimate)", 8.1, -13.5))


def at_lens(dc, h):
    """1/e2 diameter of the converging beam h above the focus."""
    return dc * h / F


def source(h, f):
    """The diverging beam's virtual source, s above the lens."""
    return h * abs(f) / (h - abs(f))


def spot(dc, h, f, L):
    return at_lens(dc, h) * (1 + L / source(h, f))


def need_L(dc, h, f, d_t=26.1):
    return source(h, f) * (d_t / at_lens(dc, h) - 1)


def clipped(w, a, dx, n=801):
    """Share of a Gaussian (1/e2 radius w) outside a circle of radius a centered dx from the beam."""
    x = np.linspace(-5 * w, 5 * w, n)
    X, Y = np.meshgrid(x, x)
    i = np.exp(-2 * (X ** 2 + Y ** 2) / w ** 2)
    i /= i.sum()
    return float(i[(X - dx) ** 2 + Y ** 2 > a ** 2].sum())


def main():
    print(f"The slide holder's lower lip is at z {SLIDE_HOLDER_LIP}: with the holder in, the lens's center can be at"
          " about h 120 at most.\n")
    print("On the #21-027 (5 mm beam): h, beam on the lens, peak / average irradiance, W per cm of diameter")
    for h in (100, 120, 140):
        d = at_lens(5.0, h)
        a = math.pi * (d / 20) ** 2
        print(f"  h {h}: {d:.2f} mm, {2 * P / a / 1e3:.1f} / {P / a / 1e3:.1f} kW/cm2, {P / (d / 10):.0f} W/cm")
    print("\nW on the lens's rim and mount at 400 W (centered / 0.5 mm / 1.0 mm off), and the target distance for 26.1 mm:")
    for name, ca, f in LENSES:
        for dc in (5.0, 7.5):
            for h in (100, 120, 140):
                w = at_lens(dc, h) / 2
                c = [clipped(w, ca / 2, dx) * P for dx in (0.0, 0.5, 1.0)]
                print(f"  {name}, Dc {dc}, h {h}: {c[0]:.3f} / {c[1]:.3f} / {c[2]:.3f} W; target >= "
                      f"{need_L(dc, h, f):.0f} mm below the lens")
    print("\nOn the Kentek's target (#21-027, 5 mm beam): spot (1/e2) and Gaussian peak at 400 W")
    for h in (120, 140):
        for L in (100, 112, 120, 134, 140):
            d = spot(5.0, h, -12.0, L)
            print(f"  h {h}, L {L}: {d:.1f} mm, {8 * P / (math.pi * (d / 10) ** 2):.0f} W/cm2")
    print("\nThe lens's own reflections (Rabs < 0.25 % a face: at most 1 W each at 400 W):")
    for h in (120, 140):
        eta = 1 / (1 + (h / Z_R) ** 2)    # a flat face h above focus returns a waist 2h out of place
        print(f"  plano face up at h {h}: ghost focus at z {2 * h}; core coupling on the lens axis {eta:.1e} "
              f"({1000 * eta:.2f} mW of 1 W)")
        w = at_lens(5.0, h) / 2
        ang = math.atan(w / 2.75)          # concave face up: a mirror of f = R/2 = 2.75 mm
        r = (298 - h) * math.tan(ang)
        print(f"  concave face up at h {h}: focus 2.75 mm above it, then a ±{math.degrees(ang):.0f}° cone, radius "
              f"{r:.0f} mm at the lens nose: {1000 / (math.pi * (r / 10) ** 2):.1f} mW/cm2")


if __name__ == "__main__":
    main()
