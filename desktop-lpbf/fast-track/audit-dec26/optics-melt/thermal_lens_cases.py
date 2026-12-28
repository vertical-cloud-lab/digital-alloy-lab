"""Thermal focus shift in millimeters: the geometry factors of thermal_lens.py times what the glass could be.

Shift / z_R = C x G, with C = chi x P_abs / (kappa x M2 x lambda) for one thin element and G from thermal_lens.py
(0.5 for a parked beam). chi = dn/dT + (n - 1)(1 + nu) alpha: index change plus the faces' bulge (an upper estimate of
the bulge term for a lens held at its rim). LINOS does not state the glass of 4401-288-000-20 or a CW rating, so the
lens is bracketed by three glass families. The absorbed share is for the whole lens (bulk over about 45 mm of glass
plus six coated faces) and is put in one thin element at the front element's G: an upper bound of that family.

Run:  python thermal_lens_cases.py     (needs out/thermal_lens_G.json)
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
LAM, M2 = 1.07e-6, 1.1
ZR_MM = {"5 mm beam": 3.88, "7.5 mm beam": 1.72}

# family: (kappa W/m/K, chi 1/K low, chi high, absorbed share low, high, note)
GLASS = {
    "fused silica": (1.38, 9.6e-6, 10.1e-6, 1e-4, 5e-4, "dn/dT 9.6e-6, alpha 0.5e-6; 10-100 ppm/cm bulk + coatings"),
    "crown, N-BK7 type": (1.11, 5.4e-6, 6.7e-6, 2e-3, 5e-3,
                          "dn/dT 1.1-2.4e-6, alpha 7.1e-6; internal transmittance 0.999 / 10 mm at 1060 nm"),
    "flint or lanthanum type": (0.80, 8e-6, 14e-6, 2e-3, 5e-3, "kappa 0.7-1.0, alpha 6-9e-6, n 1.65-1.8; estimate"),
}


def C(chi, kappa, P_abs):
    return chi * P_abs / (kappa * M2 * LAM)


def main():
    G = json.loads((HERE / "out" / "thermal_lens_G.json").read_text())
    front = [c for c in G["cases"] if c["element"].startswith("f-theta, front")]
    out = dict(rows=[])
    P_lens = 250.0                                         # W through the lens for a 255 W hatch (duty is inside G)
    print("f-theta lens, hatching at 255 W (shift in units of z_R; x 3.88 mm for a 5 mm beam, x 1.72 for 7.5 mm)")
    print(f"{'build':52s} {'glass':24s}  mean over the layer     peak in the layer   astigmatism (y - x), peak")
    for c in front:
        g_mean = 0.5 * (c["Gx_mean"] + c["Gy_mean"])
        g_peak = max(c["Gx_max"], c["Gy_max"])
        g_ast = c["Gy_max"] - c["Gx_max"]
        for name, (kappa, chi_lo, chi_hi, a_lo, a_hi, note) in GLASS.items():
            lo, hi = C(chi_lo, kappa, a_lo * P_lens), C(chi_hi, kappa, a_hi * P_lens)
            row = dict(build=c["case"], glass=name, C_low=lo, C_high=hi, mean_zR=[lo * g_mean, hi * g_mean],
                       peak_zR=[lo * g_peak, hi * g_peak], astig_zR=[lo * g_ast, hi * g_ast],
                       peak_mm_5mm_beam=[lo * g_peak * 3.88, hi * g_peak * 3.88],
                       spot_growth_at_peak=[math.hypot(1, lo * g_peak), math.hypot(1, hi * g_peak)])
            out["rows"].append(row)
            print(f"{c['case'][:52]:52s} {name:24s}  {lo * g_mean:5.2f} - {hi * g_mean:5.2f}        "
                  f"{lo * g_peak:5.2f} - {hi * g_peak:5.2f}       {lo * g_ast:5.2f} - {hi * g_ast:5.2f}")
    print("\nparked beam at 400 W (S2 power steps; G = 0.5), whole-lens absorption in one thin element:")
    for name, (kappa, chi_lo, chi_hi, a_lo, a_hi, note) in GLASS.items():
        lo, hi = 0.5 * C(chi_lo, kappa, a_lo * 400), 0.5 * C(chi_hi, kappa, a_hi * 400)
        tau = None
        out.setdefault("parked_400W", {})[name] = dict(zR=[lo, hi], mm_5mm_beam=[lo * 3.88, hi * 3.88])
        print(f"  {name:24s} {lo:5.2f} - {hi:5.2f} z_R = {lo * 3.88:5.1f} - {hi * 3.88:5.1f} mm (5 mm beam)   [{note}]")
    # the window and the slide, clean and sooted (fused silica)
    kappa, chi = 1.38, 9.9e-6
    print("\nwindow and cover slide (fused silica), hatching at 255 W, worst build (G peak 0.028):")
    for label, a in (("clean, 50 ppm absorbed", 5e-5), ("slide with 1 % absorbing soot", 1e-2),
                     ("slide with 3 % absorbing soot", 3e-2)):
        s = C(chi, kappa, a * 240.0) * 0.028
        out.setdefault("window_slide", {})[label] = s
        print(f"  {label:32s} {s:5.2f} z_R = {s * 3.88:4.1f} mm")
    (HERE / "out" / "thermal_lens_cases.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
