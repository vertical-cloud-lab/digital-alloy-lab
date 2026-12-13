"""FT-1's recirculating argon loop, drawn as an option (issue 426): ``ft_model.build("FT-1", gas_loop=True)``.

The loop is for steady use after the first print and is not fitted by default (parts.csv G11 to G11m, qty 0). Its
topology and sizes are analysis/argon/loop.py's:

    box -> collector -> exhaust lines and the 3/4 in. tee -> settling trap -> ball valve -> HEPA -> ball valve
        -> tee: vent check valve (the CB75, moved here) to the hood -> cooler under a 120 mm fan -> canned blower
        -> low-crack check valve -> dryer (3A sieve) -> guard filter -> 3/4 in. supply line -> the box's feed

This file holds the loop's own parts (each with ``GP_.src()``; they register only when the loop is built, so
FIDELITY.md, written from the default model's sources, is unchanged), the layout ``gv_model.box_exhaust_outside(...,
loop=True)`` calls, the designed contacts (``LOOP_JOINTS``) and a script that builds the loop variant and checks it:

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_loop.py      # -> out/loop.{md,json}

What is drawn and what isn't is in ``NOT_DRAWN`` and README.md's section on the loop. World mm, ft_model's frame.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gv_core as G  # noqa: E402
import gv_parts as GP_  # noqa: E402
import gv_model as GV  # noqa: E402
import vendor_parts as VP  # noqa: E402  (gv_parts put desktop-lpbf/cad on sys.path)
from gv_core import GP, Hex, Port, box, cyl, fuse  # noqa: E402

V = cq.Vector
READ = "2026-12-13"
OUT = HERE / "out"

# --------------------------------------------------------------------------------------------------
# Where the loop goes (world): the trap hangs from the tee's branch where the CB75 was; the return line runs along the
# bench's back (behind the cabinet stand's uprights) to the bench's right end, where the HEPA, the vent, the cooler and
# the canned blower stand. The free space was probed against FT-1's parts (laser cables at z -153 and up behind the
# box, the cabinet stand's plates and brackets below z -200 at x 310-721).
# --------------------------------------------------------------------------------------------------
Z_RUN = -165.0                   # the return line's height (between the cabinet stand's brackets and the laser cables)
X_HEPA = 870.0                   # the HEPA's axis (lying along y, its outlet toward the front)
R_1IN = 101.6                    # 1 in. x 0.065 304 tube on a bench bender: 4 in. centerline radius (estimate)
R_125 = 95.25                    # 1-1/4 in. x 0.065 304 (the cooler): 3-3/4 in. centerline radius (estimate: a
#                                  mandrel bender's 3 x OD die)
TUBE_1 = dict(od=25.4, wall=1.65)        # 1 in. x 0.065 in. (the KF-25 stubs' own tube)
TUBE_125 = dict(od=31.75, wall=1.65)     # 1-1/4 in. x 0.065 in. (the cooler)

NOT_DRAWN = [
    "The 3/4 in. supply line from the dryer's guard filter back to the box's feed, and the 3/8 in. tee in the feed "
    "line just outside the left wall's bulkhead (gv_model.FEED, y -87.8, z 8) that it would join through a 3/4 x 3/8 "
    "reducer: no route through the frame was found in this pass. The probed free space: the bench's back strip "
    "(y 500-554, z -270 to -153) is clear from x -420 to 960 except the PC's mains cord at x 540-600; the box's left "
    "side is blocked by the frame's corner brackets and knee braces below z 0, the feed bulkhead at z 0-30 and MON2's "
    "light port above. The guard filter's outlet is drawn and named; the line starts there.",
    "The second HEPA housing in parallel (G11d, the loop's design point in loop.md): one housing is drawn. The second "
    "fits stacked above it, on a riser from the cradle, with a KF-25 tee before and after the pair, between the two "
    "ball valves: the model has nothing in x 760-930, y 400-545, z -100 to +120, and the bench runs to x 963. Beside "
    "it there is no room: toward +x is past the bench's edge, and toward -x is the return line.",
    "The two pressure switches (G11h, Dwyer 1910 class): LOOP_FLOW_OK across the nozzle (taps on the supply line just "
    "before the box and on the box) and BOX_P_OK from the box to the room. Not placed: the supply line they tap isn't "
    "drawn.",
    "G-06 (the exhaust OX-6) stays where it was, facing the place the HEPA's discharge was; in the loop it belongs at "
    "the vent's discharge (the CB75's outlet, to the hood).",
    "The vent's hose from the CB75 to the hood, and the make-up's needle valve and 0.5-5 L/min flowmeter (G11i).",
    "The T3 nozzle's feed: loop.md says its present Ø7 feed adds about 5.3 kPa at 110 L/min, so the loop's nozzle "
    "needs a 1/2 in. or larger feed (PR 397's new stacks take it). The inside of the box is not redrawn.",
    "The canned blower's after-cooler (a second G11e coil, which loop.py sizes: 31-42 C at the dryer instead of 41-68 C), "
    "between the can and the dryer. The bench's right end has no room for another 1.5 m coil under the blower; the "
    "free space above the check valve, beside the dryer, or a finned can are the places to look.",
    "The loop's trace sample line. loop.py takes the AO 3000's sample, and the dew-point transmitter's, from the "
    "blower's outlet before the dryer (+30 to +45 mbar) and returns it to the blower's inlet: the blower drives it, "
    "and it costs no argon. ftctl assumes that plumbing, so its cell sees the box only while the blower runs. The "
    "drawn trace line still starts at the trap's tap, as once-through; that tap stays for the once-through fallback.",
]

# Contacts by design, for the interference check of the loop variant (the default model's JOINTS are untouched)
LOOP_JOINTS = [
    ("Loop:", "Loop:", "KF joints, threads, welds and the bodies of one part"),
    ("Loop: settling trap", "Exhaust male connector", "3/4 NPT made up in the trap's inlet coupling"),
    ("Trace sample: tap fitting", "Loop: settling trap", "1/8 NPT in the trap's sample tap"),
]


# --------------------------------------------------------------------------------------------------
# Parts
# --------------------------------------------------------------------------------------------------
GP_.src("loop_trap", vendor="made (304)", pn="settling trap: 2-1/2 in. x 0.065 in. 304 tube pot, 140 long, 3/4 NPT "
        "half coupling in its top cap, a 1/8 NPT sample tap, a KF-25 weld stub out (McMaster 5786N23) and a KF-25 "
        "drain with a blank flange", grade="made", read=READ, url="", price="parts.csv G11c",
        dims="our design (estimate): pot Ø63.5 x 140, the gas in from the top (the tee's branch), out through the side "
        "88.7 below the inlet's face, a 55 mm sump under the outlet's axis, the drain 25 below the pot (room for a hand on "
        "its clamp); the sample tap 36.5 below the inlet's face, 38.5 "
        "off the axis, where the CB75's was, so the trace line is unchanged. K 1.5 (loop.py TRAP_K)", license="ours")


def loop_trap(H=140.0, r=31.75, z_out=88.7, L_out=20.0, L_drain=25.0):
    """The settling trap, in the CB75's frame (gv_parts.cb75): 'in' at z 0 facing -z (3/4 FNPT), the flow along +z (down
    when hung); 'tap' (1/8 NPT F) at (0, 38.5, 36.5) facing +y; 'out' (KF-25) toward -x at z z_out; 'drain' (KF-25)
    at the bottom facing +z."""
    zt = 4.0                                                   # the pot's top cap, 4 below the coupling's face
    cpl = GP_.hex_prism(34.93, 22.0, (0, 0, 0), (0, 0, 1))     # 3/4 NPT half coupling, 1-3/8 hex, 22 long
    pot = cyl(r, (0, 0, zt), (0, 0, 1), H)
    tap = cyl(8.0, (0, 30.0, 36.5), (0, 1, 0), 8.5)
    so = VP.kf_weld_stub(25, L_out + r - 2.0)                  # face at its z 0 facing +z, the tube to -z
    so = so.rotate(V(0, 0, 0), V(0, 1, 0), -90).translate(V(-(r + L_out), 0, z_out))     # face toward -x
    sd = VP.kf_weld_stub(25, L_drain + 2.0).translate(V(0, 0, zt + H + L_drain))          # face toward +z
    body = fuse([cpl, pot, tap, so, sd])
    body = body.cut(cyl(r - 1.65, (0, 0, zt + 1.65), (0, 0, 1), H - 3.3))                 # the pot's inside
    body = body.cut(cyl(GP_.NPT[0.75][0] / 2, (0, 0, -1.0), (0, 0, 1), zt + 3.0))          # the coupling's thread
    body = body.cut(cyl(GP_.NPT[0.125][0] / 2, (0, 31.0, 36.5), (0, 1, 0), 9.0))
    ports = {"in": Port((0, 0, 0), (0, 0, -1), "npt_f", 0.75), "tap": Port((0, 38.5, 36.5), (0, 1, 0), "npt_f", 0.125),
             "out": Port((-(r + L_out), 0, z_out), (-1, 0, 0), "kf", 25),
             "drain": Port((0, 0, zt + H + L_drain), (0, 0, 1), "kf", 25)}
    return GP("loop_trap", {"trap": body}, {"trap": GP_.SS}, ports,
              [Hex("inlet coupling (made up on the male connector on the bench)", (0, 0, 11.0), (0, 0, 1), 34.93, 22.0)])


GP_.src("kf25_blank", vendor="KF hardware class (Kurt J. Lesker, MDC, Ideal Vacuum)", pn="KF-25 blank flange, 304",
        grade="B", read=READ, url="https://www.mcmaster.com/5786N23/", price="parts.csv G11i",
        dims="Ø40 ISO 2861 rim (the 5786N23's 39.88), 4.8 thick (class)", license="our geometry")


def kf25_blank():
    """KF-25 blank: the sealing face at z 0 facing -z, the plate to +z."""
    k = VP.KF_REAL[25]
    return GP("kf25_blank", {"blank": cyl(k["fo"] / 2, (0, 0, 0), (0, 0, 1), 4.8)}, {"blank": GP_.SS},
              {"kf": Port((0, 0, 0), (0, 0, -1), "kf", 25)}, [])


GP_.src("p101972", vendor="Ideal Vacuum", pn="P101972, KF-25 x 1/2 MNPT adapter, 304", grade="A", read="2026-12-11",
        url="https://www.idealvac.com/files/cad/P101972.step", price="parts.csv G11i",
        dims="gv_model.iv_kf25_npt_half(), from its STEP's section (as kf25_flare_adapter's record): 40.65 long, 15/16 "
        "hex, KF-25 Ø39.9", license="our geometry; the STEP is fetched, not committed")


def p101972():
    """Ideal Vacuum P101972 (gv_model.iv_kf25_npt_half) as a part: 'kf' at z 0 facing -z, 'npt' at z 40.65 facing +z."""
    k = GV.IV_KF25_NPT
    return GP("p101972", {"adapter": GV.iv_kf25_npt_half()}, {"adapter": GP_.SS},
              {"kf": Port((0, 0, 0), (0, 0, -1), "kf", 25), "npt": Port((0, 0, k["L"]), (0, 0, 1), "npt_m", 0.5)},
              [Hex("P101972 hex (made up on the bench)", (0, 0, (k["hex0"] + k["hex1"]) / 2), (0, 0, 1), k["hex_af"],
                   k["hex1"] - k["hex0"])])


GP_.src("kf25_npt34", vendor="KF hardware class (Kurt J. Lesker, MDC)", pn="KF-25 x 3/4 MNPT adapter, 304",
        grade="D", read=READ, url="", price="parts.csv G11i",
        dims="estimate: P101972's flange and a 1-1/8 hex, 45 long to the pipe end", license="our geometry")


def kf25_npt34(L=45.0):
    """KF-25 x 3/4 MNPT: 'kf' at z 0 facing -z, 'npt' at z L facing +z."""
    fl = GP_.iv_kf25_flange(hub_r=13.0, rim=2.6, taper_deg=15.0, fo=39.88).rotate(V(0, 0, 0), V(1, 0, 0), 180)
    hx = GP_.hex_prism(28.58, 12.0, (0, 0, 8.0), (0, 0, 1))
    od = GP_.NPT[0.75][0]
    thr = G.cone(od / 2, od / 2 - 19.0 / 32.0, (0, 0, L - 19.0), (0, 0, 1), 19.0)
    neck = cyl(12.0, (0, 0, 3.0), (0, 0, 1), L - 19.0 - 2.0)
    s = fuse([fl, hx, neck, thr]).cut(cyl(9.5, (0, 0, -1.0), (0, 0, 1), L + 2.0))
    return GP("kf25_npt34", {"adapter": s}, {"adapter": GP_.SS},
              {"kf": Port((0, 0, 0), (0, 0, -1), "kf", 25), "npt": Port((0, 0, L), (0, 0, 1), "npt_m", 0.75)},
              [Hex("hex (made up on the bench)", (0, 0, 14.0), (0, 0, 1), 28.58, 12.0)])


GP_.src("loop_check", vendor="class (light-spring or swing check, KF-25 ends)", pn="3/4 in. low-crack check valve, "
        "Cv about 10, about 2 mbar to crack (loop.py CHECK_SUPPLY)", grade="D", read=READ, url="",
        price="parts.csv G11f", dims="estimate: Ø50 x 70 body between two KF-25 flanges, 110 face to face",
        license="our geometry")


def loop_check(L=110.0, d=50.0):
    """'a' (in) at z 0 facing -z, 'b' (out) at z L facing +z; the flow along +z (an arrow-shaped cap ring marks it)."""
    k = VP.KF_REAL[25]
    fa = VP.kf_weld_stub(25, 20.0).rotate(V(0, 0, 0), V(1, 0, 0), 180)
    fb = VP.kf_weld_stub(25, 20.0).translate(V(0, 0, L))
    body = fuse([cyl(d / 2, (0, 0, 20.0), (0, 0, 1), L - 40.0), fa, fb,
                 G.cone(d / 2, k["to"] / 2, (0, 0, L - 20.0), (0, 0, 1), 8.0)])
    return GP("loop_check", {"valve": body}, {"valve": GP_.SS},
              {"a": Port((0, 0, 0), (0, 0, -1), "kf", 25), "b": Port((0, 0, L), (0, 0, 1), "kf", 25)}, [])


GP_.src("loop_dryer", vendor="class (6 in. tri-clamp sanitary fittings, 316L) + lab supplier (3A sieve)",
        pn="dryer: a 6 in. tri-clamp spool 250 long, two end caps with 3/4 in. ports and KF-25 weld stubs, two clamps and "
        "FKM gaskets, two 316 mesh screens, 2.5 kg of 3A molecular sieve beads (8x12 mesh)", grade="D", read=READ,
        url="", price="parts.csv G11k", dims="estimate: 6 in. sanitary tube Ø152.4 x 2.1 (ASME BPE), ferrule flanges and "
        "caps Ø166.6, the clamps Ø190 x 22; the 200 mm bed in the 250 mm spool (analysis/argon/loop.py DRYER_PICK)",
        license="our geometry")


def loop_dryer(L=250.0, Ls=30.0, r_t=76.2, w=2.1, r_f=83.3, h_f=12.0, t_c=9.5, bed=200.0):
    """'a' (in) at z 0 facing -z, 'b' (out) at the top facing +z: KF-25 stubs on two tri-clamp end caps, the flow up
    through the bed between two screens."""
    z0, z1 = Ls + t_c, Ls + t_c + L                        # the spool's faces
    zt = z1 + t_c + Ls
    fa = VP.kf_weld_stub(25, Ls).rotate(V(0, 0, 0), V(1, 0, 0), 180)
    fb = VP.kf_weld_stub(25, Ls).translate(V(0, 0, zt))
    bore = cyl(r_t - w, (0, 0, z0 - 1.0), (0, 0, 1), L + 2.0)
    spool = fuse([cyl(r_t, (0, 0, z0), (0, 0, 1), L), cyl(r_f, (0, 0, z0), (0, 0, 1), h_f),
                  cyl(r_f, (0, 0, z1 - h_f), (0, 0, 1), h_f)]).cut(bore)
    caps = fuse([cyl(r_f, (0, 0, Ls), (0, 0, 1), t_c), cyl(r_f, (0, 0, z1), (0, 0, 1), t_c), fa, fb])
    for z in (Ls - 1.0, z1 - 1.0):
        caps = caps.cut(cyl(11.05, (0, 0, z), (0, 0, 1), t_c + 2.0))
    clamps = fuse([cyl(95.0, (0, 0, za), (0, 0, 1), t_c + h_f).cut(cyl(r_f + 0.5, (0, 0, za - 1.0), (0, 0, 1),
                                                                      t_c + h_f + 2.0))
                   for za in (Ls, z1 - h_f)])
    zb0 = z0 + (L - bed) / 2
    sieve = cyl(r_t - w - 0.5, (0, 0, zb0), (0, 0, 1), bed)
    screens = fuse([cyl(r_t - w - 0.5, (0, 0, zb0 - 1.0), (0, 0, 1), 1.0), cyl(r_t - w - 0.5, (0, 0, zb0 + bed), (0, 0, 1), 1.0)])
    return GP("loop_dryer", {"spool": spool, "end_caps": caps, "clamps": clamps, "sieve_bed": sieve, "screens": screens},
              {"spool": GP_.SS, "end_caps": GP_.SS, "clamps": GP_.SS_D, "sieve_bed": GP_.CREAM, "screens": GP_.SS_D},
              {"a": Port((0, 0, 0), (0, 0, -1), "kf", 25), "b": Port((0, 0, zt), (0, 0, 1), "kf", 25)}, [])


GP_.src("loop_guard", vendor="class (sintered 316L or a 0.3 um cartridge, KF-25 ends)", pn="the dryer's guard filter, "
        "3/4 in.", grade="D", read=READ, url="", price="parts.csv G11k", dims="estimate: Ø60 x 100 body between two "
        "KF-25 weld stubs, 140 face to face", license="our geometry")


def loop_guard(L=140.0, d=60.0):
    """'a' (in) at z 0 facing -z, 'b' (out) at z L facing +z."""
    fa = VP.kf_weld_stub(25, 20.0).rotate(V(0, 0, 0), V(1, 0, 0), 180)
    fb = VP.kf_weld_stub(25, 20.0).translate(V(0, 0, L))
    return GP("loop_guard", {"filter": fuse([cyl(d / 2, (0, 0, 20.0), (0, 0, 1), L - 40.0), fa, fb])}, {"filter": GP_.SS},
              {"a": Port((0, 0, 0), (0, 0, -1), "kf", 25), "b": Port((0, 0, L), (0, 0, 1), "kf", 25)}, [])


GP_.src("micronel_u65hn", vendor="Micronel AG", pn="U65HN-024KS-6 radial blower (24 V BLDC, Hall sensors, NTC)",
        grade="B", read=READ, url="https://inelso.ru/upload//specs/U65HN.pdf (a copy of Micronel's spec, rev. 02, "
        "2021-04-20)", price="parts.csv G11a",
        dims="the spec's drawing (p. 4): 73.8 +-0.5 across the volute and the outlet, 66.3 +-0.5 high, 66 +-1 long on the "
        "axis (inlet face to the motor's end), 38 +-1 from the inlet face to the volute's back; the outlet a Ø15 +-0.3 "
        "spigot, its axis 25.8 +-0.5 off the blower's, its end 42 +-0.5 from the axis; the inlet Ø24.2/22/17, 4 proud; "
        "300 mm leads to a Molex 43025-0800 and -0200; 240 g. The motor's finned body Ø46 is scaled from the drawing (C)",
        license="facts; the spec not reproduced")


def micronel_u65hn():
    """Frame: the blower's axis along local y, the inlet face at y -33 facing -y, the motor's end at y +33; the volute
    a Ø66.3 disc on the axis from y -29 to y 5; the outlet spigot along -z, its axis at x +25.8, its end at z -42."""
    vol = cyl(33.15, (0, -29.0, 0), (0, 1, 0), 34.0)
    inlet = fuse([cyl(12.1, (0, -33.0, 0), (0, 1, 0), 4.5)])
    motor = cyl(23.0, (0, 5.0, 0), (0, 1, 0), 28.0)
    spig = fuse([cyl(7.5, (25.8, -12.0, -42.0), (0, 0, 1), 30.0), cyl(9.0, (25.8, -12.0, -30.0), (0, 0, 1), 3.0)])
    s = fuse([vol, inlet, motor, spig]).cut(cyl(8.5, (0, -34.0, 0), (0, 1, 0), 10.0)).cut(
        cyl(5.5, (25.8, -12.0, -43.0), (0, 0, 1), 20.0))
    return s


GP_.src("loop_can", vendor="vacuum supplier class (Pfeiffer, Leybold, Kurt J. Lesker, MDC) + VACOM", pn="the blower's "
        "can: an ISO-K DN100 full nipple, 150 face to face, two ISO-K DN100 blank flanges (one with two KF-25 weld "
        "stubs, gas in and out; one with a KF-50 weld stub for a VACOM KF50-SUBD-15-DE-CE-SSG class 15-pin Sub-D "
        "feedthrough), ISO-K claw clamps and FKM centering rings", grade="D", read=READ,
        url="https://golem.fjfi.cvut.cz/wiki/HW/Vacuum/Feedthroughs/Electrical/VACOM_electrical_feedthroughs.pdf",
        price="parts.csv G11b",
        dims="estimate: ISO-K DN100 flange Ø130 x 12, tube Ø104 x 2 (ISO 1609 class sizes, no maker's table read "
        "today); blanks Ø130 x 10; KF-50 flange Ø75; the Sub-D's air side Ø60 x 45 (class). Sized to the U65HN's "
        "outline (73.8 x 66.3 x 66): across the can's Ø100 bore it fits with its axis across the can (corners 45-47 "
        "from the can's axis); a KF-50 nipple (Ø48 bore) or DN63 (Ø66) can't take it", license="our geometry")


def loop_can(L=150.0, t_fl=12.0, t_bl=10.0, r_in=50.0, r_fl=65.0):
    """The canned blower. Frame: the can's axis along z, blank A's outer face at z 0 (the gas ports toward -z), the
    nipple from z t_bl to t_bl + L, blank B beyond it (the Sub-D toward +z). Ports: 'in' and 'out' (KF-25, facing -z),
    'subd' (the feedthrough's air side, facing +z). The blower inside with its outlet spigot on 'out''s inner stub
    through a short FKM sleeve (the can is its inlet plenum)."""
    z0, z1 = t_bl, t_bl + L
    tube = cyl(r_in + 2.0, (0, 0, z0), (0, 0, 1), L).cut(cyl(r_in, (0, 0, z0 - 1), (0, 0, 1), L + 2))
    fls = fuse([cyl(r_fl, (0, 0, z0), (0, 0, 1), t_fl), cyl(r_fl, (0, 0, z1 - t_fl), (0, 0, 1), t_fl)]).cut(
        cyl(r_in, (0, 0, z0 - 1), (0, 0, 1), L + 2))
    claws = []
    for a in (45, 135, 225, 315):
        for zc in (z0, z1):
            claws.append(box(-9, 9, r_fl - 6, r_fl + 8, zc - 14, zc + 14).rotate(V(0, 0, 0), V(0, 0, 1), a - 90))
    clamps = fuse(claws)
    p_in, p_out = (-20.0, 25.0), (15.8, -14.0)
    blank_a = cyl(r_fl, (0, 0, 0), (0, 0, 1), t_bl)
    s_in = VP.kf_weld_stub(25, 50.0 + t_bl).rotate(V(0, 0, 0), V(1, 0, 0), 180).translate(V(*p_in, -50.0))
    s_out = VP.kf_weld_stub(25, 20.0 + t_bl).rotate(V(0, 0, 0), V(1, 0, 0), 180).translate(V(*p_out, -20.0))
    blank_a = fuse([blank_a, s_in, s_out])
    for p in (p_in, p_out):
        blank_a = blank_a.cut(cyl(11.05, (p[0], p[1], -60.0), (0, 0, 1), 60.0 + t_bl + 1.0))
    zb_ = z1 + t_bl
    blank_b = cyl(r_fl, (0, 0, z1), (0, 0, 1), t_bl)
    kf50 = fuse([cyl(25.4, (0, 0, zb_), (0, 0, 1), 15.0), cyl(37.5, (0, 0, zb_ + 15.0), (0, 0, 1), 3.0)])
    subd = fuse([cyl(30.0, (0, 0, zb_ + 18.0), (0, 0, 1), 12.0), box(-27.0, 27.0, -12.0, 12.0, zb_ + 30.0, zb_ + 48.0)])
    plug_in = box(-20.0, 20.0, -9.0, 9.0, z1 - 22.0, z1)                     # the vacuum side's mated plug
    # the blower: its axis along y (across the can), its outlet spigot on 'out'
    zb_ax = t_bl + 25.0 + 42.0                                              # the spigot's end 25 inside blank A
    bl = micronel_u65hn().translate(V(p_out[0] - 25.8, p_out[1] + 12.0, zb_ax))
    sleeve = cyl(11.0, (p_out[0], p_out[1], t_bl - 2.0), (0, 0, 1), 27.0 + 8.0).cut(
        cyl(7.4, (p_out[0], p_out[1], t_bl - 3.0), (0, 0, 1), 40.0))
    lid_ring = G.revolve([(r_in - 3.0, z0 - 2.5), (r_in + 1.5, z0 - 2.5), (r_in + 1.5, z0 + 2.5), (r_in - 3.0, z0 + 2.5)])
    return GP("loop_can", {"nipple": fuse([tube, fls]), "blank_A": blank_a, "blank_B": blank_b,
                           "claw_clamps": clamps, "subd_feedthrough": fuse([kf50, subd]), "subd_inner_plug": plug_in,
                           "blower": bl, "fkm_sleeve": sleeve, "centering_ring": lid_ring},
              {"nipple": GP_.SS, "blank_A": GP_.SS, "blank_B": GP_.SS, "claw_clamps": GP_.SS_D,
               "subd_feedthrough": GP_.SS_D, "subd_inner_plug": GP_.BLACK, "blower": "#cfd8dc",
               "fkm_sleeve": GP_.BLACK, "centering_ring": GP_.SS_D},
              {"in": Port((*p_in, -50.0), (0, 0, -1), "kf", 25), "out": Port((*p_out, -20.0), (0, 0, -1), "kf", 25),
               "subd": Port((0, 0, zb_ + 48.0), (0, 0, 1), "subd", 15)}, [])


GP_.src("fan_120", vendor="ebm-papst", pn="4414 F class, 119 x 119 x 25 mm, 24 V, with a wire guard",
        grade="B", read=READ, url="https://www.ebmpapst.com/", price="parts.csv G11e",
        dims="the 119 mm frame (119 x 119 x 25.4, Ø116 opening; the size class E7 already draws); the guard 6 deep",
        license="our geometry")


def fan_120():
    """'face' at z 0 facing -z (the blowing side), the frame to +z 25.4 and the guard on its intake side."""
    fr = box(-59.5, 59.5, -59.5, 59.5, 0, 25.4).cut(cyl(58.0, (0, 0, -1), (0, 0, 1), 28.0))
    hub = cyl(20.0, (0, 0, 2.0), (0, 0, 1), 21.0)
    guard = fuse([cyl(r, (0, 0, 25.4), (0, 0, 1), 6.0).cut(cyl(r - 1.5, (0, 0, 25.0), (0, 0, 1), 7.0))
                  for r in (20.0, 38.0, 56.0)])
    return GP("fan_120", {"fan": fuse([fr, hub]), "guard": guard}, {"fan": GP_.BLACK, "guard": GP_.SS_D},
              {"face": Port((0, 0, 0), (0, 0, -1), "air", 0)}, [])


GP_.src("loop_made", vendor="made (6061 and 304)", pn="the loop's stands (the cooler's clips, the fan's bracket, the "
        "blower can's saddle, the dryer's post and band) and the cooler's 1-1/4 x 1 in. butt-weld reducers", grade="made", read=READ, url="", price="shop stock",
        dims="drawn here", license="ours")


def kf_weld_end(p, d, L=12.7):
    """A KF-25 weld stub (McMaster 5786N23) with its face at p facing d (the tube going -d for L)."""
    s = VP.kf_weld_stub(25, L)
    gp = GP("kf25_stub", {"stub": s}, {"stub": GP_.SS}, {"kf": Port((0, 0, 0), (0, 0, 1), "kf", 25)}, [])
    return gp.at_port("kf", p, d)


def _joint(lay, label, port, wing=(0, 0, 1), pid="G11i"):
    ring, clamp = GP_.kf25_joint(port.p, port.d, wing)
    lay.part(f"{label}: KF-25 centering ring (FKM)", ring, pid)
    lay.part(f"{label}: KF-25 wing-nut clamp", clamp, pid)


def _line(lay, label, pts, tube, r, pid, color=GV.TUBE_C):
    """A welded line between KF stubs (the points are the tube's ends at the stubs' backs)."""
    rt = G.bent_tube(pts, tube["od"], tube["wall"], r, label, min_straight=0.0)
    return lay.route(label, rt, pid, color)


# --------------------------------------------------------------------------------------------------
# The layout
# --------------------------------------------------------------------------------------------------
def loop_return(lay, zb, mc):
    """Everything after the tee's branch male connector (mc): returns the trap (its 'tap' takes the trace sample, as
    the CB75's did) after adding the loop's parts to lay."""
    tr = GV.npt_female_on(loop_trap(), "in", mc.ports["npt"], up=(0, -1, 0))   # tap toward -x, outlet toward +y
    lay.part("Loop: settling trap, 3/4 FNPT in, KF-25 out and drain, in the CB75's place (made)", tr, "G11c")
    bl = kf25_blank().at_port("kf", tr.ports["drain"].p, tuple(-np.array(tr.ports["drain"].d)))
    lay.part("Loop: trap's drain, KF-25 blank flange", bl, "G11c")
    _joint(lay, "Loop: trap's drain", tr.ports["drain"], wing=(1, 0, 0))
    po = tr.ports["out"]
    _joint(lay, "Loop: trap to the spool", po, wing=(1, 0, 0))
    sp = GP_.kf25_nipple(124.2).at_port("b", po.p, tuple(-np.array(po.d)))
    lay.part("Loop: spool, KF-25 full nipple, 124 face to face (class, as gv_parts.kf25_nipple)", sp, "G11i")
    ps = sp.ports["a"]
    _joint(lay, "Loop: spool to the elbow", ps, wing=(-1, 0, 0))
    el = GP_.kf25_elbow().at_port("a", ps.p, tuple(-np.array(ps.d)), 0.0, (1, 0, 0))
    lay.part("Loop: return elbow, KF-25 90 deg (Ideal Vacuum P101225)", el, "G11i")
    pb = el.ports["b"]
    _joint(lay, "Loop: elbow to ball valve 1", pb, wing=(0, 1, 0))
    v1 = GP_.mcm_4123K45().at_port("a", pb.p, tuple(-np.array(pb.d)), 0.0, (0, 0, 1))
    lay.part("Loop: ball valve 1, KF-25, before the HEPA (McMaster 4123K45 for G11g's 3/4 in. valve)", v1, "G11g")
    pe = v1.ports["b"]
    _joint(lay, "Loop: ball valve 1 to the return line", pe, wing=(0, 1, 0))
    # the HEPA, lying along y at the bench's right end, its side inlet facing -x on the return line's axis
    y_in, z_in = pe.p[1], pe.p[2]
    he = GP_.mcm_5169K72().placed((X_HEPA, y_in - 48.8, z_in), xdir=(-1, 0, 0), zdir=(0, 1, 0))
    lay.part("Loop: HEPA housing and element, lying, outlet toward -y (McMaster 5169K72 + 9179K14, G4 moved)", he, "G4")
    lay.part("Loop: HEPA's raised cradle (made: 6061, V blocks on the bench)", GP_.hepa_cradle(he, zb), "G4")
    ai = GV.npt_into(p101972(), "npt", he.ports["in"])
    lay.part("Loop: HEPA inlet adapter, KF-25 x 1/2 MNPT (Ideal Vacuum P101972)", ai, "G11i")
    ao = GV.npt_into(p101972(), "npt", he.ports["out"])
    lay.part("Loop: HEPA outlet adapter, KF-25 x 1/2 MNPT (Ideal Vacuum P101972)", ao, "G11i")
    pa_in = ai.ports["kf"]
    _joint(lay, "Loop: return line to the HEPA", pa_in, wing=(0, 0, 1))
    sa = kf_weld_end(pe.p, tuple(-np.array(pe.d)))
    sb = kf_weld_end(pa_in.p, tuple(-np.array(pa_in.d)))
    lay.part("Loop: return line's KF-25 weld stubs (McMaster 5786N23), valve end", sa, "G11i")
    lay.part("Loop: return line's KF-25 weld stubs (McMaster 5786N23), HEPA end", sb, "G11i")
    p0 = np.array(pe.p) + np.array(pe.d) * 12.7
    p1 = np.array(pa_in.p) + np.array(pa_in.d) * 12.7
    _line(lay, "Loop: return line, 1 in. x 0.065 304, ball valve 1 to the HEPA (welded to KF-25 stubs)",
          [tuple(p0), tuple(p1)], TUBE_1, R_1IN, "G11i")
    pao = ao.ports["kf"]
    _joint(lay, "Loop: HEPA to ball valve 2", pao, wing=(1, 0, 0))
    v2 = GP_.mcm_4123K45().at_port("a", pao.p, tuple(-np.array(pao.d)), 0.0, (1, 0, 0))     # stem +x: the
    #                                     lever swings up past the bench's right edge (down it meets the bench)
    lay.part("Loop: ball valve 2, KF-25, after the HEPA (McMaster 4123K45 for G11g's 3/4 in. valve)", v2, "G11g")
    pv2 = v2.ports["b"]
    _joint(lay, "Loop: ball valve 2 to the vent tee", pv2, wing=(1, 0, 0))
    tee = GP_.kf25_tee().at_port("a", pv2.p, tuple(-np.array(pv2.d)), 0.0, (1, 0, 0))
    lay.part("Loop: vent tee, KF-25 (McMaster 4518K21), branch up to the vent", tee, "G11i")
    br = tee.ports["branch"]
    _joint(lay, "Loop: vent tee to the vent's adapter", br, wing=(1, 0, 0))
    ad = kf25_npt34().at_port("kf", br.p, tuple(-np.array(br.d)))
    lay.part("Loop: vent adapter, KF-25 x 3/4 MNPT (class)", ad, "G11i")
    cb = GV.npt_female_on(GP_.cb75(), "in", ad.ports["npt"], up=(1, 0, 0))
    lay.part("Loop: vent check valve, 3/4 FNPT, flow up to the hood (Control Devices CB75, moved from the "
             "exhaust's branch; sets the loop at about +5 mbar)", cb, "G3b")
    # the cooler: a U of 1-1/4 in. tube in the y-z plane from the tee's run, rising to the blower's level
    pt = tee.ports["b"]
    _joint(lay, "Loop: vent tee to the cooler", pt, wing=(1, 0, 0))
    d0 = np.array(pt.d)
    s0 = kf_weld_end(pt.p, tuple(-d0))
    lay.part("Loop: cooler's KF-25 weld stubs (McMaster 5786N23), inlet", s0, "G11e")
    q0 = np.array(pt.p) + d0 * 12.7                             # the stub's back
    red = 25.0                                                   # a 1-1/4 x 1 in. butt-weld reducer
    c0 = q0 + d0 * red
    lay.part("Loop: cooler's 1-1/4 x 1 in. reducers (made: butt-weld), inlet",
             GP("loop_made", {"r": G.cone(TUBE_1["od"] / 2, TUBE_125["od"] / 2, tuple(q0), tuple(d0), red)}, {"r": GP_.SS},
                {}, []), "G11e")
    y_far = -300.0
    z_top = Z_RUN + 2 * R_125 + 60.0
    y_end = 40.0
    pts = [tuple(c0), (X_HEPA, y_far, Z_RUN), (X_HEPA, y_far, z_top), (X_HEPA, y_end, z_top)]
    co = _line(lay, "Loop: cooler, 1-1/4 in. x 0.065 304 bent on a 3-3/4 in. radius, under the fan", pts, TUBE_125,
               R_125, "G11e")
    q1 = np.array(pts[-1])
    d1 = np.array((0, 1.0, 0))
    lay.part("Loop: cooler's 1-1/4 x 1 in. reducers (made: butt-weld), outlet",
             GP("loop_made", {"r": G.cone(TUBE_125["od"] / 2, TUBE_1["od"] / 2, tuple(q1), tuple(d1), red)}, {"r": GP_.SS},
                {}, []), "G11e")
    pk = q1 + d1 * (red + 12.7)                                  # the outlet stub's face
    s1 = kf_weld_end(tuple(pk), tuple(d1))
    lay.part("Loop: cooler's KF-25 weld stubs (McMaster 5786N23), outlet", s1, "G11e")
    # the fan blows across the U's lower half from +x, on a bracket
    fz = Z_RUN + 70.0
    fn = fan_120().placed((X_HEPA + TUBE_125["od"] / 2 + 8.0, y_far + 20.0, fz), xdir=(0, 1, 0), zdir=(1, 0, 0))
    lay.part("Loop: cooler fan, 120 mm 24 V with a guard (ebm-papst 4414 F class)", fn, "G11e")
    # the can: its axis along y, blank A facing -y toward the cooler's outlet; its 'in' on the cooler's stub
    pin_w = tuple(pk)
    can = loop_can()
    can = can.at_port("in", pin_w, (0, -1.0, 0), 0.0, (0, 0, 1))
    lay.part("Loop: canned blower (G11a: Micronel U65HN-024KS-6 in G11b's ISO-K DN100 can, its 15-pin KF-50 Sub-D)",
             can, "G11a")
    _joint(lay, "Loop: cooler to the blower can", can.ports["in"], wing=(1, 0, 0))
    po2 = can.ports["out"]
    _joint(lay, "Loop: blower can to the check valve", po2, wing=(1, 0, 0))
    ck = loop_check().at_port("a", po2.p, tuple(-np.array(po2.d)))
    lay.part("Loop: supply check valve, 3/4 in. low-crack, KF-25 (class)", ck, "G11f")
    # the dryer (G11k), standing in the free space above the check valve (the cooler runs under the valve's outlet):
    # an elbow up, the column with the flow upward through its bed, and the guard filter on top
    pc = ck.ports["b"]
    _joint(lay, "Loop: check valve to the dryer's elbow", pc, wing=(-1, 0, 0))
    de = GP_.kf25_elbow().at_port("a", pc.p, tuple(-np.array(pc.d)), 0.0, (0, 0, 1))
    lay.part("Loop: dryer's elbow, KF-25 90 deg (Ideal Vacuum P101225)", de, "G11i")
    pe = de.ports["b"]
    _joint(lay, "Loop: elbow to the dryer", pe, wing=(-1, 0, 0))
    dr = loop_dryer().at_port("a", pe.p, tuple(-np.array(pe.d)))
    lay.part("Loop: dryer, 3A molecular sieve in a 6 in. tri-clamp spool (G11k)", dr, "G11k")
    pd = dr.ports["b"]
    _joint(lay, "Loop: dryer to its guard filter", pd, wing=(-1, 0, 0))
    gd = loop_guard().at_port("a", pd.p, tuple(-np.array(pd.d)))
    lay.part("Loop: dryer's guard filter, KF-25 (class); the 3/4 in. supply line starts at its outlet (not drawn)",
             gd, "G11k")
    dbb = dr.bodies["clamps"].BoundingBox()
    cx, cy = (dbb.xmin + dbb.xmax) / 2, (dbb.ymin + dbb.ymax) / 2
    zm = (dbb.zmin + dbb.zmax) / 2
    yp = dbb.ymin - 12.0                                                     # the post clear of the clamps
    post = box(cx - 15.0, cx + 15.0, yp - 30.0, yp, zb, zm + 15.0)
    band = cyl(79.2, (cx, cy, zm - 12.5), (0, 0, 1), 25.0).cut(cyl(76.2, (cx, cy, zm - 13.5), (0, 0, 1), 27.0))
    arm = box(cx - 10.0, cx + 10.0, yp, cy - 78.0, zm - 12.5, zm + 12.5)
    lay.part("Loop: dryer's post and band clamp (made: 6061)",
             GP("loop_made", {"s": G.comp([post, band, arm])}, {"s": GP_.ALU}, {}, []), "G11k")
    # stands: the can's saddle and the cooler's clips on two posts from the bench (made)
    cb_ = can.bodies["nipple"].BoundingBox()
    zs = cb_.zmin
    ys0, ys1 = cb_.ymin + 20.0, cb_.ymax - 20.0
    xs0, xs1 = X_HEPA - 45.0, X_HEPA + 45.0
    posts = [box(xs0, xs0 + 20.0, y - 10.0, y + 10.0, zb, zs) for y in (ys0, ys1)]
    saddle = [box(xs0, xs1, y - 10.0, y + 10.0, zs - 10.0, zs) for y in (ys0, ys1)]
    clips = [box(X_HEPA - 25.0, X_HEPA + 25.0, y_far + 60.0 + k * 140.0, y_far + 80.0 + k * 140.0, zb,
                 Z_RUN - TUBE_125["od"] / 2) for k in range(2)]
    fbk = box(X_HEPA + TUBE_125["od"] / 2 + 8.0 + 25.4, X_HEPA + TUBE_125["od"] / 2 + 8.0 + 31.4 + 6.0,
              y_far + 20.0 - 20.0, y_far + 20.0 + 20.0, zb, fz - 59.5)
    lay.part("Loop: stands, the can's saddle, the cooler's clips and the fan's bracket (made: 6061)",
             GP("loop_made", {"s": G.comp(posts + saddle + clips + [fbk])}, {"s": GP_.ALU}, {}, []), "G11i")
    lay.notes.append(f"Loop (#426): cooler {co.length:.0f} mm of 1-1/4 in. tube in two bends (loop.py assumes 1.5 m "
                     f"and four bends; a longer coil needs room the bench's right end doesn't have; loop.cooler() with "
                     f"0.96 m still gives 31-38 C at the blower)")
    lay.notes += ["Loop (#426) not drawn: " + s for s in NOT_DRAWN]
    return tr


# --------------------------------------------------------------------------------------------------
# The loop variant's checks and report
# --------------------------------------------------------------------------------------------------
def _loop_names(parts):
    return [p.name for p in parts if p.name.startswith("Loop:")]


def interference(parts, joint):
    """The loop's parts (and the trace line, which now starts at the trap) against every part: OCC's common volume."""
    sys.path.insert(0, str(HERE.parents[1]))
    import ft_checks as FC   # noqa: PLC0415
    mine = [i for i, p in enumerate(parts) if p.name.startswith("Loop:")]
    bbs = [p.shape.BoundingBox() for p in parts]
    clashes, contacts = [], []
    for i in mine:
        for j in range(len(parts)):
            if j == i or (j in mine and j < i) or not FC.bb_overlap(bbs[i], bbs[j]):
                continue
            v = FC.common_volume(parts[i].shape, parts[j].shape)
            if not (v > FC.VOL_TOL or v != v):
                continue
            a, b = parts[i].name, parts[j].name
            why = joint(a, b)
            for x, y, w in LOOP_JOINTS:
                if why is None and ((x in a and y in b) or (x in b and y in a)):
                    why = w
            row = dict(a=a, b=b, volume_mm3=round(v, 1) if v == v else "OCC failed")
            (contacts if why else clashes).append({**row, "why": why} if why else row)
    return clashes, contacts


def main():
    sys.path.insert(0, str(HERE.parents[1]))
    import ft_model as M    # noqa: PLC0415
    import gv_checks as GC   # noqa: PLC0415
    import ft_checks as FC   # noqa: PLC0415
    t0 = time.time()
    parts = M.build("FT-1", bed="t3", gas_loop=True)
    t_build = time.time() - t0
    lays = list(GV.LAST)
    loop_lay = [lay for lay in lays if any(lb.startswith("Loop:") for lb, _ in lay.gps)]
    res = GC.check(parts, loop_lay)
    t1 = time.time()
    clashes, contacts = interference(parts, FC.joint)
    t_int = time.time() - t1
    rows = []
    for lay in loop_lay:
        for label, gp in lay.gps:
            if not label.startswith("Loop:"):
                continue
            s = GP_.SOURCES.get(gp.key, {})
            rows.append(dict(part=label, pid=next(r[3] for r in lay.rows if r[0].startswith(label)), key=gp.key,
                             grade=s.get("grade", "-"), source=f"{s.get('vendor', '-')}: {s.get('pn', '-')}"))
        for label, r in lay.routes:
            if label.startswith("Loop:"):
                rows.append(dict(part=label, pid=next(x[3] for x in lay.rows if x[0] == label), key="tubing",
                                 grade=GP_.SOURCES.get("tubing", {}).get("grade", "-"),
                                 source=f"{r.od:.2f} OD, {r.length:.0f} mm, bends {[round(a) for a in r.angles]} deg "
                                        f"at R {min(r.radii) if r.radii else '-'}"))
    bends = [b for b in res["bends"] if b["route"].startswith("Loop:") or "Trace" in b["route"]]
    wr = [w for w in res["wrench"] if w["part"].startswith("Loop:") or w["part"].startswith("Trace")
          or w["part"].startswith("Exhaust")]
    mine = [w for w in wr if w["part"].startswith("Loop:")]

    def n(rl, st=None):
        return sum(w["role"] == rl and (st is None or w["status"] == st) for w in mine)
    out = dict(summary=dict(parts=len(rows), build_s=round(t_build), checks_s=res["summary"]["seconds"],
                            interference_s=round(t_int), clashes=len(clashes), contacts=len(contacts),
                            routes=len(bends), routes_failing=sum(not b["ok"] for b in bends),
                            loop_nuts=n("nut"), loop_nuts_blocked=n("nut", "BLOCKED"), loop_backups_blocked=n(
                                "backup", "BLOCKED"), loop_by_hand=n("by hand"), loop_by_hand_blocked=n(
                                "by hand", "BLOCKED"), loop_bench=n("bench"), loop_bench_blocked_in_place=n(
                                "bench", "BLOCKED")),
               parts=rows, bends=bends, wrench=wr, clashes=clashes, contacts=contacts,
               notes=[n for lay in loop_lay for n in lay.notes if n.startswith("Loop")], not_drawn=NOT_DRAWN)
    OUT.mkdir(exist_ok=True)
    (OUT / "loop.json").write_text(json.dumps(out, indent=1, default=str))
    md = ["# FT-1's recirculating argon loop, drawn (#426, option; `gv_loop.py`)", "",
          "Built with `ft_model.build('FT-1', bed='t3', gas_loop=True)`; the default model is unchanged. Topology and "
          "sizes from `analysis/argon/loop.py` (`analysis/out/argon/loop.md`); parts from parts.csv G11 to G11m "
          "(qty 0). Grades as README.md's: B from a drawing or table, C photo, D class or estimate, made ours.", "",
          "## Summary", "", *GC._table([out["summary"]]), "## Parts", "", *GC._table(rows),
          "## Bend radius and the straight at each fitting (the loop's routes and the trace line)", "",
          *GC._table([dict(route=b["route"], kind=b["kind"], od_mm=b["od_mm"], length_mm=b["length_mm"],
                           bends=b["bends"], r_mm=b["smallest_r_mm"], min_r_mm=b["min_r_mm"],
                           ends="; ".join(f"{e['straight_mm']}/{e['need_mm'] or '-'}" for e in b["ends"]) or "-",
                           ok="yes" if b["ok"] else "NO") for b in bends]),
          "## Wrench and hand clearance (the loop's parts, the exhaust's and the trace line's)", "",
          *GC._table(wr), "## Interference: the loop's parts against every part (OCC common volume)", "",
          f"Clashes: {len(clashes)}.", "", *GC._table(clashes),
          f"Designed contacts: {len(contacts)} (KF joints, threads, welds; `LOOP_JOINTS` and ft_checks' JOINTS).", "",
          "## Not drawn", "", *[f"- {s}" for s in NOT_DRAWN], ""]
    (OUT / "loop.md").write_text("\n".join(md) + "\n")
    print(out["summary"])
    print("wrote", OUT / "loop.md", OUT / "loop.json")


if __name__ == "__main__":
    main()
