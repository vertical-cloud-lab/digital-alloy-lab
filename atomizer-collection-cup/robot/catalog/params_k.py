"""Every size of the all-catalog cup ("K"), in the frame of ../../cad/parts.py (mm, z up, z = 0 at the mid-plane of
the cone's KF-50 joint; the cone's sealing face at +2.0, the cup's KF face at -2.0, the floor at params.Z_FLOOR =
-238.0, x to the operator's right, y away from the operator).

The cup, top to bottom (sgbaird's starting point, PR 647, 2026-12-28):
  1. Ideal Vacuum P109688, KF-50 to 3 in tri-clamp conical adapter, 304. It stays on the cone.
  2. a 3 in tri-clamp gasket (PTFE McMaster 43315K57, or FKM 5044K57) and a 3 in clamp;
  3. Zoro G8482857, a 3 x 4 in tri-clamp spool (3 in x 0.065 tube, flanged both ends);
  4. a second gasket and clamp;
  5. McMaster 4322K224, a 3 in tri-clamp end cap, 304.
The pot is 3 + 4 + 5: the spool with the cap clamped on its bottom. It comes off at the upper tri-clamp.

Sources (read 2026-12-28 unless noted):
- P109688: Ideal Vacuum's product page, second product image, a dimensioned drawing (KF-04-433): 4.25 in [107.88 mm]
  from the KF face to the tri-clamp face; tri-clamp flange 3.58 in [91]; bore at that end 2.87 in [72.90]; KF flange
  2.95 in [75]; KF face recess 2.06 in [52.20]. Measured off the same drawing at its own scale (11.82 px/mm, from
  the 107.88 and the 91 dimensions, which agree): a 2 in tube at the KF end, 50.9 OD and 47.3 ID (2 in x 0.065 in
  tube: 50.8 x 47.5), straight for 12.5 mm above the KF face; a cone to 76.2 OD (3 in tube) at 84.5 mm; straight
  3 in tube to the 3 in short weld ferrule (12.7 long). The page was read through the CubXL Pi's network (Ideal
  Vacuum turns away the runner); no login, and the CAD files behind the login weren't opened.
- G8482857: Zoro's listing (search result text): SPOOL-0300X4.00-7-4, 3 in tube, 0.065 in wall, 3.579 in flange
  OD, 3-A, overall length 4 in.
- 4322K224, 43315K57, 5044K57, 4322K155: the folder's own lookups (../../bom/vendor-lookups.csv, 2026-12-05).
- Dixon 13MHLA300: Dixon's catalog page 433 (Toggle Clamps - 13MHLA): 3 in, 150 psi at 70 F, 125 psi at 250 F,
  dimension A 3.717 in. MKS 100318806: MKS's product page: toggle clamp, NW50 ISO-KF, aluminum, A 6.34 in,
  B 4.73 in, C 0.89 in (23 mm wide), $33, with a pin through the lever against accidental release.
- The crucible: 225 cm3 by AMAZEMET's quote (Indutherm rates the same furnace's standard crucible at 245 cm3),
  never measured; about 499 g of Al to the rim with the sealing rod in (desktop-lpbf/200w-induction/README.md and
  models/atomizer_powder.py on branch claude/200w-atomizer-20261215). The SOP charge for Al is 250-300 g, the
  Nov 13 bronze charge was 816 g.
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import params as P  # noqa: E402

G = P.JOINT.ring_thk / 2          # 2.0: the cone's face at +G, the cup's KF face at -G

# ------------------------------------------------------------------------------------- the cone adapter
CONE = dict(
    part="Ideal Vacuum P109688", L=107.88,          # KF face to tri-clamp face (vendor drawing)
    kf_od=75.0, kf_lip=5.08, kf_recess_d=52.20,
    neck_od=50.8, neck_bore=47.5, neck_len=12.5,      # 2 in x 0.065 tube (measured off the drawing: 50.9 / 47.3)
    cone_end=84.5,                                    # where the cone reaches the 3 in tube, above the KF face
    tube_od=76.2, bore=72.9, ferrule_len=12.7,        # 3 in x 0.065 tube and a 3 in short weld ferrule
    wall=1.65, material="304",
)
# 3 in tri-clamp flange (the folder's TC3: OD 90.9, 6.0 thick at the hub, 20 deg back taper)
TC = P.TC3
TC_GAP = 1.6          # ferrule face to ferrule face with a gasket clamped (the folder's B'; bead not drawn)

SPOOL = dict(part="Zoro G8482857 (SPOOL-0300X4.00-7-4)", L=101.6, od=76.2, bore=72.9, material="304")
CAP = dict(part="McMaster 4322K224", t=6.35, od=90.91, material="304")
GASKETS = {
    "PTFE": dict(part="McMaster 43315K57", id=72.90, od=90.42, t=4.57, limit=(260, 300), price=4.31),
    "FKM": dict(part="McMaster 5044K57", id=74.17, od=90.68, t=5.08, limit=(200, 250), price=6.36),
}
# a 3 in tri-clamp, as drawn: band OD and axial width (estimates for the 13MHHM / 13MHLA class; Dixon gives
# only the 3.717 in inside diameter)
CLAMP3 = dict(id=94.4, od=112.0, w=24.0)

# --------------------------------------------------------------------------------------------- the stack
Z_KF_FACE = -G
Z_FA = Z_KF_FACE - CONE["L"]                    # the adapter's tri-clamp face (down)
Z_SPOOL_TOP = Z_FA - TC_GAP                     # the spool's top face
Z_UPPER_JOINT = (Z_FA + Z_SPOOL_TOP) / 2
Z_SPOOL_BOT = Z_SPOOL_TOP - SPOOL["L"]
Z_CAP_FACE = Z_SPOOL_BOT - TC_GAP
Z_LOWER_JOINT = (Z_SPOOL_BOT + Z_CAP_FACE) / 2
Z_CAP_BOT = Z_CAP_FACE - CAP["t"]
Z_LOWEST = Z_LOWER_JOINT - CLAMP3["w"] / 2      # the lower clamp's band hangs below the cap
DROP = 3.0           # the pot drops this far to take the gasket's bead out of the adapter's groove, then slides out
# The support under the pot, for the robot's layout L2 (clamp_ur.py: the toggle's hinge at the back, the pot out to
# the left, -x): a UHMW slide plate on the floor (McMaster 8752K845, 3/8 x 6 x 12 in, faced to DROP under the lower
# clamp: 9.1 mm at the cone's 240), a post with a V stop at its +x end, a bracket that holds the toggle clamp's fixed
# half at the back right (45 deg), and the alarm thermocouple on a leaf. The plate lies on the floor, so nothing can
# hang under it: the leaf is a spring-steel strip in a groove along the plate's middle (y = 0), fixed at its -x end,
# flush until x = -40, then bent up so its tip (with a 1/16 in MI thermocouple along it) presses on the cap's center.
# The lower clamp's band rides over it both ways and presses it into the groove: going out (-x) it meets the tip's
# downturn first, coming in (+x) it climbs the leaf's 11 deg rise.
SUPPORT = dict(x0=-225.0, x1=80.0, half_w=76.2,                 # the plate: 305 x 152.4
               post_x=72.0, post=(16.0, 40.0, 70.0),            # x, y, z
               bracket_deg=45.0, bracket_r=75.0, bracket=(25.4, 6.35),   # 1 x 1/4 in 6061 flat bar, on edge
               tab=(18.0, 25.4, 6.35),                          # radial, tangential, axial: two slotted screws to the band
               leaf=dict(x_fix=-120.0, x_rise=-40.0, x_tip=0.0, x_end=6.0, w=12.0, t=0.25, groove=(14.0, 2.0),
                         free_h=9.0))                           # free_h: the tip's height above the plate, unloaded
BEAD = {k: (g["t"] - TC_GAP) / 2 for k, g in GASKETS.items()}   # the bead's height above the flat, each side


def stack(face_above_floor=P.Z_JOINT_FACE, L=None):
    """Heights above the floor of the pot's bottom and lowest point, for the cone's face at face_above_floor and an
    adapter L long (default the vendor's 107.88)."""
    L = CONE["L"] if L is None else L
    below_face = 2 * G + L + TC_GAP + SPOOL["L"] + TC_GAP + CAP["t"]
    cap_bot = face_above_floor - below_face
    lowest = cap_bot - (CLAMP3["w"] / 2 - TC_GAP / 2 - CAP["t"])
    return dict(below_face=below_face, cap_bottom=cap_bot, lowest=lowest, after_drop=lowest - DROP)


def max_cone_length(face_above_floor=P.Z_JOINT_FACE, keep=8.0):
    """The longest adapter that keeps `keep` mm under the pot's lowest point (the lower clamp) while it is seated:
    the 3 mm drop plus 5 mm for an uneven floor."""
    s = stack(face_above_floor, 0.0)
    return s["lowest"] - keep


# ---------------------------------------------------------------------------------- capacity and charges
A_BORE = math.pi / 4 * SPOOL["bore"] ** 2 / 100.0        # cm2
RIM_MARGIN = 5.0          # the powder's top stays this far under the spool's top face (the pot's rim)
PUCK = dict(d=70.0, chamfer=2.0)                         # B''s catch puck (304 bar), height a variable
LINER = dict(od=69.85, wall=1.65, gap_top=3.0)           # B''s liner: 2-3/4 in x 0.065 in 304 tube on the puck


def capacity_cm3(puck_h=0.0, liner=False):
    """Room for powder above the puck (or the cap), inside the liner if there is one, up to RIM_MARGIN under the
    spool's top face. The lower gasket's 1.6 mm gap counts (the PTFE gasket's bore is the tube's)."""
    depth = SPOOL["L"] + TC_GAP - RIM_MARGIN
    if puck_h > 0:
        depth -= puck_h + 0.5
    if liner:
        a = math.pi / 4 * (LINER["od"] - 2 * LINER["wall"]) ** 2 / 100.0
        return a * (depth - 0.5) / 10.0
    return A_BORE * depth / 10.0


CRUCIBLE_CM3 = 225.0                # AMAZEMET's figure; Indutherm's is 245; never measured
RHO_LIQ = {"Al": 2.37, "bronze": 7.5}     # g/cm3: liquid Al near its melting point; liquid bronze (the lab's casting model)
RHO_SOLID = {"Al": 2.70, "bronze": 7.58}
PACKING = (0.55, 0.60)              # loose powder as a fraction of solid: as poured, and settled
CHARGE_G = {k: CRUCIBLE_CM3 * v for k, v in RHO_LIQ.items()}     # a full crucible: Al 533 g, bronze 1688 g


def powder_volume_cm3(alloy, mass_g=None, packing=PACKING[0]):
    m = CHARGE_G[alloy] if mass_g is None else mass_g
    return m / (RHO_SOLID[alloy] * packing)


if __name__ == "__main__":
    s = stack()
    print(f"stack below the cone's face: {s['below_face']:.2f} mm; cap bottom {s['cap_bottom']:.1f} mm and lower clamp "
          f"{s['lowest']:.1f} mm above the floor ({stack(P.Z_JOINT_FACE_PHOTO)['lowest']:.1f} at the photo's 244)")
    print(f"longest adapter that keeps 8 mm under the lower clamp: {max_cone_length():.1f} mm")
    for k in ("Al", "bronze"):
        print(f"full crucible of {k}: {CHARGE_G[k]:.0f} g, {powder_volume_cm3(k):.0f} cm3 loose "
              f"({powder_volume_cm3(k, packing=PACKING[1]):.0f} settled)")
    for ph, ln in ((0, False), (6, False), (12, False), (25, False), (12, True), (25, True), (0, True)):
        print(f"puck {ph:>2} mm, liner {ln!s:>5}: {capacity_cm3(ph, ln):5.0f} cm3")
