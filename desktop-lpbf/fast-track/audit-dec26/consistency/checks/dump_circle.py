"""Where does PR 508's power-ladder beam pattern land on the bought dump's lens?

PR 508 (c7437d4) commissioning/README.md section 5 and control/ftctl/commission.py dump_circle_layer():
    a closed 10 mm circle at the dump's center, 1000 mm/s, "the beam never parks", 10 % to 100 % power.
PR 294 (499a3a4) README.md section 3.2 item 4 and shop/jan4-changes/optics.csv row A35 (the dump that was bought):
    Kentek TRAP-IT ABD-2CNP, under 150 W/cm2 on its target, so a 6.0 mm plano-concave lens (clear aperture 5.4 mm)
    sits about 120 mm above the focal plane and the beam is parked on it to +/-0.5 mm.

Pure Python, no repo code. Lens numbers from the maker's data sheet (Qioptiq O-LM_DS-4401-288-000-20_2021.12-V4):
EFL 254.4 mm, back focal length 299.1 mm, working distance 296.2 mm.
"""
import json
import math

EFL = 254.4
H = 120.0                 # the diverging lens's height above the focal plane, mm
LENS_D, LENS_CA = 6.0, 5.4
BEAM_IN = 5.0             # collimated beam, 1/e2 diameter, mm
R_CIRCLE = 5.0            # PR 508's circle radius at the focal plane, mm

w = BEAM_IN * H / EFL / 2          # 1/e2 radius at the lens plane (geometric cone, far from the waist)


def share_inside(r_off, r_ap, w, n=600):
    """Share of a Gaussian beam (1/e2 radius w, center r_off from the axis) inside a round aperture of radius r_ap."""
    tot = ins = 0.0
    g = [(-3 * w + 6 * w * (i + 0.5) / n) for i in range(n)]
    for x in g:
        for y in g:
            v = math.exp(-2 * (x * x + y * y) / (w * w))
            tot += v
            if (x + r_off) ** 2 + y * y <= r_ap * r_ap:
                ins += v
    return ins / tot


out = dict(beam_at_lens_mm=round(2 * w, 2), rows=[])
# The f-theta is not telecentric and its exit pupil is not on the data sheet, so bound it: from the back focal
# distance (the nearest it can reasonably be) to infinity (telecentric). r(h) = r0 * (1 - h / L).
for L in (299.1, 400.0, 600.0, None):
    r = R_CIRCLE * (1 - (H / L if L else 0.0))
    out["rows"].append(dict(pupil_above_focus_mm=L or "telecentric", circle_radius_at_lens_mm=round(r, 2),
                            share_through_clear_aperture=round(share_inside(r, LENS_CA / 2, w), 3),
                            share_on_glass_at_all=round(share_inside(r, LENS_D / 2, w), 3)))
out["parked_centered_share"] = round(share_inside(0.0, LENS_CA / 2, w), 5)
out["parked_0p5mm_off_share"] = round(share_inside(0.5, LENS_CA / 2, w), 5)
out["peak_kW_cm2_at_lens"] = {P: round(2 * P / (math.pi * (w / 10) ** 2) / 1000, 1) for P in (40, 100, 400)}
# A flat, shiny holder face at the lens plane sends the converging cone back to a focus H above itself.
out["specular_refocus_above_focal_plane_mm"] = 2 * H
out["refocus_below_lens_bottom_mm"] = round(296.2 - 2 * H, 1)
print(json.dumps(out, indent=1))
