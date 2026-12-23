#!/usr/bin/env python3
"""One-shot timing ranges from the fitted parts (estimate). tw = K * R * C (Nexperia 74LVC1G123 Rev 8, note 3, p9).
Assumptions (each labeled): R 1 % (LCSC); C +-10 % X7R / +-5 % C0G (LCSC); X7R temperature 0-70 C from Samsung EM TCC
curves (CL31B105KBHNNN -2.1..+0.2 %, CL10B104KB8NNN -4.2..0 %, CL31B475KBHNNN -3.4..0 % as proxy for the TDK 3.3 uF);
DC bias at <=3.3 V ~0 % for 50 V parts (Samsung curves); X7R aging -5 % worst (estimate); K 0.95-1.05 for >=0.1 uF
(data sheet gives typ 1.0 and max 1.05 only; the 0.95 floor is an estimate)."""
cases = [
    # name, R ohm, C F, C tol, temp lo, temp hi, need_min_s, why
    ('U12 firmware watchdog (R38, C52)', 49.9e3, 100e-9, 0.10, -0.042, 0.0, 2e-3, 'heartbeat edge every 2 ms'),
    ('U51 P2 host permit (R60, C60)', 249e3, 1e-6, 0.10, -0.021, 0.002, 0.100, 'one missed 20 Hz beat'),
    ('U52 T_max (R61, C61)', 100e3, 1e-6, 0.10, -0.021, 0.002, 0.0502, 'longest good gate, 40 mm bed'),
    ('U52 T_max with JP2 (R61, C61+C62)', 100e3, 4.3e-6, 0.10, -0.034, 0.002, 0.293, 'T3 bar contour'),
]
for name, R, C, tol, tlo, thi, need, why in cases:
    lo = R * 0.99 * C * (1 - tol) * (1 + tlo) * 0.95 * 0.95
    nom = R * C
    hi = R * 1.01 * C * (1 + tol) * (1 + thi) * 1.0 * 1.05
    print(f'{name}: nominal {nom*1e3:.1f} ms, range {lo*1e3:.1f}-{hi*1e3:.1f} ms (estimate); needs > {need*1e3:.1f} ms ({why}); '
          f'margin at low end {lo/need:.2f}x')
# U10 frame watchdog: C0G 1 nF, K ~1.06 typ at 1000 pF, 3.3 V (Nexperia Fig. 14); no max given for 1 nF
R, C = 30.1e3, 1e-9
print(f'U10 frame watchdog (R10, C14): typ {R*C*1.06*1e6:.1f} us (K 1.06), C0G +-5 %, R 1 % -> '
      f'{R*0.99*C*0.95*1.0*1e6:.1f}-{R*1.01*C*1.05*1.2*1e6:.1f} us if K is 1.0-1.2 (estimate)')
