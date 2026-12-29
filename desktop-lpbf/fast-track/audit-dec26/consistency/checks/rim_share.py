"""C-08, recomputed on Dec 29 apart from dump_circle.py: the share of a Gaussian beam that falls outside the dump
lens's clear aperture when the beam's center is a given distance off the lens axis.

    python rim_share.py > rim_share.txt

Inputs as the report gives them: beam 2.4 mm across at the lens (1/e2 radius 1.2 mm), lens clear to a 2.7 mm radius.
A 10 mm circle at the focal plane is 3.0 to 5.0 mm in radius at the lens, 120 mm above it. Plain grid integration.
"""
import numpy as np
w = 1.2          # 1/e^2 radius at the lens, mm (beam 2.4 mm across)
a = 2.7          # clear aperture radius, mm
n = 1601
x = np.linspace(-12, 12, n); dx = x[1] - x[0]
X, Y = np.meshgrid(x, x)
def outside(rc):
    I = 2 / (np.pi * w * w) * np.exp(-2 * ((X - rc) ** 2 + Y ** 2) / (w * w))
    tot = I.sum() * dx * dx
    return float((I * ((X ** 2 + Y ** 2) > a * a)).sum() * dx * dx / tot)
for rc in (0.0, 0.25, 0.5, 3.0, 3.5, 4.0, 5.0):
    print(f"beam center {rc:4.2f} mm off the lens axis: {100 * outside(rc):6.2f} % outside the 2.7 mm clear radius; at 400 W {400 * outside(rc):7.2f} W")
