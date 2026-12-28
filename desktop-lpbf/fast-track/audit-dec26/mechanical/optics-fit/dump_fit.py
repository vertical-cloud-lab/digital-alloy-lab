"""Kentek TRAP-IT ABD-2CNP in the S2 place: does it stand under the lid, and what beam reaches its absorber with the
-12 mm lens. Dump dimensions from Kentek's LC-ABD-2C drawing as its European distributor publishes it (body Ø69.8 x
114.3, 137.9 over the fittings, aperture Ø50.8, four 4-40 x 12.7 holes on a Ø57.1 circle in the face, 150 W/cm2,
1000 W); the inner spike and outer cone scaled off the same drawing's hidden lines (est., +-2 mm).
Lens: Edmund 21-027, f -12.00 at 587.6 nm, about -12.24 at 1070 nm (thin lens, n 1.4496 against 1.4585).
"""
import csv, math, pathlib
OUT = pathlib.Path(__file__).parent
EFL = 254.4
F = 12.0 * (1.4585 - 1) / (1.4496 - 1)          # 12.24
DECK, FLOOR, LIP, CLAMP = -52.7, -62.7, 125.5, 157.82   # deck top, box floor, holder's lower lip, clamp ring underside
BODY, FIT = 114.3, 23.6                          # body length, the straight fittings' stand-out (137.9 - 114.3)
APEX, BASE, R_BASE = 16.3, 84.1, 10.7            # spike: apex and base depth below the face, base radius (est.)
HALF = math.radians(9.0)                         # spike half-angle (est.)
P0 = 400.0


def spot(h, L, D=5.0):
    """1/e2 diameter L below a -F lens sitting h above the focus."""
    dl = D * h / EFL
    s = h * F / (h - F)
    return dl * (1 + L / s)


rows = []
cases = [
    ("README plan: lens h 120, target 140 below (z -20)", 120.0, None, 140.0),
]
print("lens focal length at 1070 nm: -%.2f mm" % F)
print("README's plan needs the absorber at z %.0f or lower; a Kentek standing on the deck with its absorber there would"
      " have its back at z %.0f (deck top %.1f, box floor %.1f)" % (120 - 137, 120 - 137 - (BODY - APEX), DECK, FLOOR))
for label, under in (("straight push-in fittings and a 10 mm tube bent at R 40 (est.)", FIT + 45.0),
                     ("elbow fittings, 28 mm under the back (est.)", 28.0),
                     ("dump on its side is not possible: the beam comes down", None)):
    if under is None:
        continue
    za = DECK + under + BODY
    print("\n%s: aperture face at z %.1f (holder's lip %.1f: %+.1f; clamp ring %.1f: %+.1f)"
          % (label, za, LIP, LIP - za, CLAMP, CLAMP - za))
    for hold, zmax in (("holder in", LIP - 3.0), ("holder out", CLAMP - 3.0), ("lens in the window seat", 168.5)):
        zl = zmax
        if zl - za < 8:
            print("   %-22s no room for the lens (%.1f mm between the face and %s)" % (hold, zl - za, hold))
            continue
        S = zl - za
        for D in (5.0, 7.5):
            d_ap, d_apex, d_base = (spot(zl, S + x, D) for x in (0.0, APEX, BASE))
            pk = lambda d: 2 * P0 / (math.pi * (d / 20) ** 2)          # W/cm2, d in mm
            inside = 1 - math.exp(-2 * (R_BASE / (d_base / 2)) ** 2)   # share inside the spike's base radius
            clip = math.exp(-2 * (25.4 / (d_ap / 2)) ** 2)
            rows.append(dict(fittings=label, holder=hold, lens_z=round(zl, 1), standoff=round(S, 1), beam_mm=D,
                             d_on_lens=round(D * zl / EFL, 2), d_aperture=round(d_ap, 1), d_apex=round(d_apex, 1),
                             d_base=round(d_base, 1), peak_apex_Wcm2=round(pk(d_apex)), peak_base_Wcm2=round(pk(d_base)),
                             peak_on_cone_Wcm2=round(pk(d_apex) * math.sin(HALF)), share_on_spike=round(inside, 3),
                             clipped_at_aperture_W=round(P0 * clip, 3)))
            print("   %-22s lens z %.0f, %.0f above the face, %.1f mm beam: on the lens %.2f; at the face %.1f, spike apex %.1f,"
                  " spike base %.1f mm (1/e2); peak %.0f W/cm2 at the apex plane (%.0f on the cone's surface), %.0f at the base"
                  % (hold, zl, S, D, D * zl / EFL, d_ap, d_apex, d_base, pk(d_apex), pk(d_apex) * math.sin(HALF), pk(d_base)))
with open(OUT / "dump_fit.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("\nno lens: the f-theta's beam at the Kentek's spike apex is %.2f mm across (dump on the deck, elbows): %.0f kW/cm2 peak"
      % (5 * (DECK + 28 + BODY - APEX) / EFL, 2 * P0 / (math.pi * (5 * (DECK + 28 + BODY - APEX) / EFL / 20) ** 2) / 1e3))
print("Kentek rating: 150 W/cm2 and 1000 W; 400 W at 150 W/cm2 average needs a top-hat %.1f mm across, or a Gaussian of"
      " %.1f mm (1/e2) for a 150 W/cm2 peak" % (20 * math.sqrt(P0 / 150 / math.pi), 20 * math.sqrt(2 * P0 / 150 / math.pi)))
