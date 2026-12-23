"""NIFS Ku-band phased-array antenna for a multichannel Doppler reflectometer, printed by SLM in copper (C18150) and
tried on the PANTA linear plasma device: a WR-62-size waveguide wound into a 3-turn coil (118 mm outside diameter,
82.4 mm inside, 12.4 mm pitch) whose turns are fused into one thick-walled tube, with one radiating slot per turn on a
raised boss (18 mm wide) in a line along the axis, a straight feed leg at one end and a U-bend leg at the other (48 mm
between the legs) down to a base flange. Grade B: the coil's diameters, height, pitch, turn count, boss width and leg
spacing are labeled on S1 fig. 5(a) or stated in its text; the waveguide's inside height, slot size, boss height,
leg length and flange are estimated. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D metal powder additive manufacturing phased array antenna for multichannel Doppler reflectometer "
           "(Rev. Sci. Instrum. 93, 113535; DOI 10.1063/5.0101723)",
           "National Institute for Fusion Science (NIFS) with Kyushu University, Kyoto University, the University of "
           "Tokyo and QST", "2022-11",
           "https://nifs-repository.repo.nii.ac.jp/record/11604/files/13439_Rev.Sci.Instr.pdf", "CC BY 4.0",
           "SLM280PS, C18150 copper powder, 30 um layers, built at a 45 degree tilt; three turns, 12.4 mm between "
           "apertures, 118 mm turn diameter; design waveguide width 15.8 mm; inner Ra 12.5-25 um; fig. 5(a) drawing "
           "(118, 82.4, 34.6, 12.4, 18, 48); fig. 5(b) 16-turn photo; installed in a trial on PANTA"),
]
d = {
    "od": Dim(118.0, "S1 text and fig. 5(a): turn diameter 118 mm (outside)", "+-0"),
    "id": Dim(82.4, "S1 fig. 5(a): inside diameter 82.4 mm", "+-0"),
    "pitch": Dim(12.4, "S1: 12.4 mm between apertures, one per turn (fig. 5(a))", "+-0"),
    "turns": Dim(3, "S1: three turns", "+-0", unit="count"),
    "coil_h": Dim(34.6, "S1 fig. 5(a): coil height 34.6 mm (= 2 x 12.4 + 9.8, three passes of the waveguide)", "+-0"),
    "wg_rad": Dim(17.8, "derived from S1 fig. 5(a): (118 - 82.4) / 2 = 17.8 mm, the WR-62 outside broad wall", "+-0"),
    "wg_ax": Dim(9.8, "derived from S1 fig. 5(a): 34.6 - 2 x 12.4 = 9.8 mm, the WR-62 outside narrow wall", "+-0.1"),
    "in_broad": Dim(15.8, "S1: design inside width 15.8 mm (WR-62)", "+-0"),
    "in_narrow": Dim(7.9, "est.: WR-62 standard inside height 7.9 mm", "+-0.2"),
    "boss_w": Dim(18.0, "S1 fig. 5(a): aperture boss 18 mm wide", "+-0"),
    "boss_h": Dim(5.0, "est.: boss stands about 5 mm proud, scaled from S1 fig. 5(a)", "+-1.5"),
    "boss_ax": Dim(9.8, "est.: boss as tall as one waveguide pass (S1 fig. 5(a) top view)", "+-1"),
    "slot_l": Dim(16.0, "est.: obround slot about 16 mm long, scaled from S1 fig. 5(a)", "+-2"),
    "slot_w": Dim(6.5, "est.: slot about 6.5 mm wide, scaled from S1 fig. 5(a)", "+-1"),
    "leg_gap": Dim(48.0, "S1 fig. 5(a): 48 mm between the two legs' centerlines", "+-0"),
    "leg_drop": Dim(82.0, "est.: flange face about 82 mm below the coil axis, scaled from S1 fig. 5(a) (2.9 px/mm)", "+-4"),
    "flange_x": Dim(83.0, "est.: base flange about 83 x 73 mm, scaled from S1 fig. 5(a)", "+-4"),
    "flange_z": Dim(73.0, "est.: see flange_x", "+-4"),
    "flange_t": Dim(5.0, "est.: flange about 5 mm thick, scaled from S1 fig. 5(a)", "+-1.5"),
    "hole_d": Dim(3.4, "est.: six flange holes for M3 screws", "+-0.5"),
}
v = {k: dd.value for k, dd in d.items()}
P, N = v["pitch"], int(v["turns"])
Ro, Ri = v["od"] / 2, v["id"] / 2
Rm = (Ro + Ri) / 2                      # 50.1 mm, helix centerline radius
hb, hn = v["in_broad"] / 2, v["in_narrow"] / 2
ha = v["wg_ax"] / 2
assert abs(2 * P + v["wg_ax"] - v["coil_h"]) < 0.05


def rect_xz(r0, r1, z0, z1):
    """Closed rectangle in the XZ half-plane (x radial at angle 0, z axial)."""
    return cq.Wire.makePolygon([cq.Vector(r0, 0, z0), cq.Vector(r1, 0, z0), cq.Vector(r1, 0, z1),
                                cq.Vector(r0, 0, z1)], close=True)


def helix_sweep(r0, r1, z0, z1, height):
    path = cq.Wire.makeHelix(P, height, Rm)
    return cq.Solid.sweep(rect_xz(r0, r1, z0, z1), [], path, isFrenet=True)


# body: the three fused passes are one 34.6 mm tall section swept one turn up the helix (two half turns, fused)
half = helix_sweep(Ri, Ro, -ha, 2 * P + ha, P / 2)
half2 = half.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(cq.Vector(0, 0, P / 2))
body = half.fuse(half2).clean()
# the waveguide inside: 3 turns, entering at angle 0, z = 0 and leaving at angle 0, z = 3 x 12.4
channel = helix_sweep(Rm - hb, Rm + hb, -hn, hn, N * P)

# legs, in the plane of the entry and exit: the helix leaves angle 0 heading +y
drop = v["leg_drop"]
z_in, z_out = 0.0, N * P
leg_in = cq.Solid.makeBox(v["wg_rad"], drop + 0.5, v["wg_ax"], cq.Vector(Rm - v["wg_rad"] / 2, -drop, z_in - ha))
leg_in_ch = cq.Solid.makeBox(2 * hb, drop + 0.5 + 6, 2 * hn, cq.Vector(Rm - hb, -drop - 6, z_in - hn))
rU = v["leg_gap"] / 2
cU = cq.Vector(Rm + rU, 0, 0)            # U-bend center, on the coil's horizontal plane

def u_bend(w_half, a_half):
    prof = cq.Wire.makePolygon([cq.Vector(Rm - w_half, 0, z_out - a_half), cq.Vector(Rm + w_half, 0, z_out - a_half),
                                cq.Vector(Rm + w_half, 0, z_out + a_half), cq.Vector(Rm - w_half, 0, z_out + a_half)],
                               close=True)
    # revolve 180 degrees about the U's own axis (parallel to z through cU), over the top (+y)
    return cq.Solid.revolve(prof, [], -180, cU, cU + cq.Vector(0, 0, 1))

U = u_bend(v["wg_rad"] / 2, ha)
U_ch = u_bend(hb, hn)
leg_out = cq.Solid.makeBox(v["wg_rad"], drop, v["wg_ax"], cq.Vector(Rm + 2 * rU - v["wg_rad"] / 2, -drop, z_out - ha))
leg_out_ch = cq.Solid.makeBox(2 * hb, drop + 6.5, 2 * hn, cq.Vector(Rm + 2 * rU - hb, -drop - 6, z_out - hn))
# short overlap pieces where the U and the entry leg meet the coil body (y in -0.5..0)
stub_out = cq.Solid.makeBox(v["wg_rad"], 0.6, v["wg_ax"], cq.Vector(Rm - v["wg_rad"] / 2, -0.5, z_out - ha))
stub_out_ch = cq.Solid.makeBox(2 * hb, 1.2, 2 * hn, cq.Vector(Rm - hb, -0.6, z_out - hn))

# base flange under both legs, centered between them and on the coil's axial middle
fx, fz, ft = v["flange_x"], v["flange_z"], v["flange_t"]
zc = (z_in + z_out) / 2
flange = cq.Solid.makeBox(fx, ft, fz, cq.Vector(Rm + rU - fx / 2, -drop - ft, zc - fz / 2))
holes = []
for hx in (-fx / 2 + 6, fx / 2 - 6):
    for hz in (-fz / 2 + 6, 0.0, fz / 2 - 6):
        holes.append(cq.Solid.makeCylinder(v["hole_d"] / 2, ft + 2, cq.Vector(Rm + rU + hx, -drop - ft - 1, zc + hz),
                                           cq.Vector(0, 1, 0)))

# aperture bosses and slots at 90 degrees (the top), one per turn
bosses, slots = [], []
for k in range(N):
    zk = P * (0.25 + k)                   # helix height where it passes 90 degrees on turn k
    boss = cq.Solid.makeBox(v["boss_w"], v["boss_h"] + 2.0, v["boss_ax"],
                            cq.Vector(-v["boss_w"] / 2, Ro - 2.0, zk - v["boss_ax"] / 2))
    bosses.append(boss)
    L, W = v["slot_l"], v["slot_w"]
    slot = (cq.Workplane("XZ", origin=(0, Ro + v["boss_h"] + 1, zk)).slot2D(L, W, 0).extrude(v["wg_rad"]).val())
    slots.append(slot)

solid = body.fuse(leg_in, U, leg_out, stub_out, flange, *bosses).clean()
solid = solid.cut(channel, leg_in_ch, U_ch, leg_out_ch, stub_out_ch, *slots, *holes).clean()
result = cq.Workplane("XY").add(solid)

part = Part(
    slug="panta-slm-copper-helical-waveguide-antenna",
    name="NIFS Ku-band phased-array antenna for Doppler reflectometry: SLM copper (C18150) 3-turn coiled waveguide with "
         "radiating slots, tried on PANTA",
    catalog_id="panta-slm-copper-helical-waveguide-antenna", material="C18150", process="LPBF (SLM)", grade="B",
    grade_reason="the coil's outside and inside diameters, height, pitch, turn count, the boss width and the 48 mm leg "
                 "spacing are labeled on S1 fig. 5(a) or stated in S1's text; the waveguide's inside height (WR-62), "
                 "the slot size, boss height, leg length and flange are estimated from the drawing.",
    sources=S, dims=d,
    plausible=["a uniform helix (the 34.6 mm coil height matches three passes at any angle)",
               "the hand of the helix", "obround slots 16 x 6.5 mm", "six M3 holes in the flange"],
    pins_down=["SLM (SLM280PS) in C18150 copper, 30 um layers, built at a 45 degree tilt (S1)",
               "3 turns, 118 mm turn diameter, 12.4 mm between apertures; a 16-turn twin with the same spacing (S1)",
               "inside roughness Ra 12.5-25 um measured after cutting the 3-turn antenna open (S1)"],
    still_guessed=["how the slots couple to the waveguide (size, tilt)", "the leg and flange details",
                   "whether the turns are fused along their whole length (the 16-turn photo shows a smooth tube)"],
    min_wall=(v["wg_rad"] - 2 * hb) / 2, min_hole=v["slot_w"], section_axis="x",
    method="The three fused passes are one 34.6 mm tall rectangular section swept one turn along a 12.4 mm pitch helix "
           "(two half-turn sweeps fused); the WR-62 channel is a 15.8 x 7.9 mm rectangle swept three turns along the "
           "same helix and cut out. A straight leg at the entry and a revolved U-bend at the exit run down to a "
           "base flange; raised bosses carry one obround slot per turn at the top.",
    print_note="118 mm across and about 145 mm tall with the legs: no FT-1 bed takes it at full size. A top cap of "
               "the coil with the three slot bosses shows the slots breaking into the waveguide passes.",
    section_suggestion="the top cap of the coil with the three bosses (a box over the bosses, 11 mm tall)",
    role="Frequency-scanned phased-array antenna: the beam angle follows the frequency, so a Doppler reflectometer "
         "can steer its probe beam without moving parts.",
    view=(1.0, 0.9, 0.7),
)
finish(part, result, HERE)
