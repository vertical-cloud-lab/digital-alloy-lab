"""Near-field magnetic interference from FT-1's neighbors onto the scan controller board and its cables (issue 551).

Method (model): every current-carrying cable in FT-1's CAD (out/ft1_layout.json, from geometry.py) is a go/return
pair of straight filament segments along its routed polyline; supplies, motors and the laser's chassis are magnetic
dipoles. B comes from the exact finite-segment Biot-Savart law (and the dipole formula), summed source by source.
The voltage a source induces in a victim is its flux linkage times the source's peak dI/dt:
- board nets: worst-orientation EMF A |dB/dt| at the worst point of the enclosure's volume, divided by the
  enclosure's magnetic SE at that source's frequency (out/shielding.json);
- the XY2-100 cable and the laser cable: worst-orientation flux through the differential-mode ribbon of a pair (1.2 mm
  wide, untwisted) and the common-mode ribbon between the cable and the frame (30 mm), segment by segment along each
  cable's route from the candidate position. A twisted pair then takes a 20 dB reduction (estimate), and a shield
  bonded at both ends the factor R / |R + j w L| of its loop (cut-off ~3 kHz, model).

Source strengths are estimates (labeled), anchored to data-sheet values where they exist (the HRP-600-24's 16.7 A
heater load, the hurrySCAN's +-15 V 6 A peak, the 15.2 A branch, the laser's 10 A label).

    python3 interference.py        # out/interference.json, out/placement.json
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
MU0 = 4e-7 * math.pi
LAY = json.loads((OUT / "ft1_layout.json").read_text())
SH = json.loads((OUT / "shielding.json").read_text())
CAB = {c["key"] + ("" if i == 0 else f"_{i}"): c for i, c in enumerate(LAY["cables"]) if True}


def cables(key):
    return [c for c in LAY["cables"] if c["key"] == key]


def part_center(prefix):
    for p in LAY["parts"]:
        if p["name"].startswith(prefix):
            b = p["bbox"]
            return [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2]
    raise KeyError(prefix)


# ------------------------------------------------------------------------------------------------
# Candidate board positions (world mm, box center) and the cables each one needs
# ------------------------------------------------------------------------------------------------
HEAD_DB25 = [-118.0, -1.0, 499.0]          # the head's DIGITAL IN (end of the CAD's XY2-100 route)
XY2_CAD = cables("xy2")[0]["pts"]          # RTC4 bracket -> head, as routed in the CAD (2.05 m)
LASER_CAD = cables("laser")[0]["pts"]      # RTC4 LASER -> the laser's control socket (1.12 m)
LASER_SOCKET = LASER_CAD[-1]
# the cabinet's bottom gland row (world): x = CAB_X + w, y = CAB_Y0 + u
GLAND_Z = 108.0

# The box: Hammond 1590D, 187.75 x 119.5 x 56 mm outside (Hammond drawing, via ../../enclosure); its connector side
# (box frame -y) carries a hood and glands that add ~56 mm. `axes` maps the box frame (x along the length, y across
# with the connector side at -y, z up through the lid) to world axes; `half` is the box's half-extent in world axes.
BOX = dict(model="Hammond 1590D", outside_mm=[187.75, 119.5, 56.0], hood_and_glands_mm=56.0)
POSITIONS = {
    "P1": dict(label="P1: in the cabinet, rail B's free right end (beside the Pi node)",
               center=[476.0, 270.0, 445.0], half=[28.0, 94.0, 60.0], inside_cabinet=True,
               axes={"box +x": "world +y", "box +y": "world +z", "box +z (lid)": "world +x (toward the door)"},
               connector_faces="world -z (down, toward the gland row)", connector_face_mm=[476.0, 270.0, 329.0],
               mount="DIN clip on rail B (or M4 into the back panel), floor ~11 mm off the panel",
               # down its own path at y = 250 (>= 95 mm from the mains and heater drops, crossing the heater's
               # rail-C run at 90 degrees) to a bottom gland, then the PC-era routes
               xy2=[[476.0, 270.0, 329.0], [476.0, 250.0, 329.0], [476.0, 250.0, 150.0], [530.0, 250.0, 110.0],
                    [539.0, 420.0, 20.0]] + XY2_CAD[2:],
               laser=[[476.0, 270.0, 329.0], [476.0, 250.0, 329.0], [476.0, 250.0, 150.0], [583.0, 250.0, 110.0],
                      [583.0, 445.0, -161.0]] + LASER_CAD[2:]),
    "P2": dict(label="P2: in the cabinet, back panel low right (by the mains terminals, rail D)",
               center=[530.0, 250.0, 160.0], half=[94.0, 60.0, 30.0], inside_cabinet=True,
               axes={"note": "nominal only: the free space by rail D is smaller than the box, so P2 means moving "
                             "terminals"},
               connector_faces="world +y", connector_face_mm=[530.0, 310.0, 160.0],
               mount="back panel (would need rail D's terminals moved)",
               xy2=[[530.0, 250.0, 160.0], [530.0, 405.0, 140.0], [539.0, 420.0, 20.0]] + XY2_CAD[2:],
               laser=[[530.0, 250.0, 160.0], [583.0, 445.0, 110.0], [583.0, 445.0, -161.0]] + LASER_CAD[2:]),
    "P3": dict(label="P3: on the bench where the PC tower stood (under the cabinet, outside it)",
               center=[547.0, 154.0, -244.6], half=[94.0, 60.0, 28.0], inside_cabinet=False,
               axes={"box +x": "world -x", "box +y": "world -y", "box +z (lid)": "world +z (lid up)"},
               connector_faces="world +y (back, where the PC's cables left)", connector_face_mm=[547.0, 214.0, -244.6],
               mount="floor on the bench top (z = -272.6), 4 x M4 or wood screws through the floor holes",
               xy2=[[547.0, 214.0, -244.6], [547.0, 270.0, -244.6], [539.0, 312.0, -161.0]] + XY2_CAD[1:],
               laser=[[547.0, 214.0, -244.6], [583.0, 270.0, -244.6], [583.0, 307.0, -161.0]] + LASER_CAD[1:]),
    "P4": dict(label="P4: on the gantry's back cross-beam, by the scan head (shortest DB-25)",
               center=[-60.0, 221.0, 470.0], half=[94.0, 28.0, 60.0], inside_cabinet=False,
               axes={"box +x": "world -x", "box +y": "world +z", "box +z (lid)": "world +y (away from the beam)"},
               connector_faces="world -z (down)", connector_face_mm=[-60.0, 221.0, 410.0],
               mount="floor against the cross-beam's back face (y = 193), M4 into T-nuts",
               xy2=[[-60.0, 221.0, 410.0], [-184.0, 221.0, 410.0], [-184.0, -1.0, 499.0], HEAD_DB25],
               laser=[[-60.0, 221.0, 410.0], [-250.0, 221.0, 410.0], [-250.0, 290.0, 300.0], [-250.0, 290.0, -160.0],
                      LASER_SOCKET]),
}
BOX_HALF = np.array([94.0, 60.0, 30.0])     # default half-extents (model)


def poly_len(p):
    p = np.asarray(p, float)
    return float(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)))


# ------------------------------------------------------------------------------------------------
# Sources. kind: pair (route polylines, separation s_mm) or dipole (center, m in A m^2).
# Waveform: a list of components (label, f_Hz, I_peak_A or m_peak, didt) where didt is the peak dI/dt (A/s) or,
# for dipoles, dm/dt (A m^2/s). Every number is an estimate unless its basis says otherwise.
# ------------------------------------------------------------------------------------------------
W60 = 2 * math.pi * 60.0
MAINS_INSIDE = [[480.0, 345.0, 130.0], [480.0, 410.0, 130.0], [480.0, 410.0, 735.0], [480.0, -105.0, 735.0],
                [480.0, -105.0, 660.0]]           # gland -> vertical duct -> top duct -> Q1 (estimate: not drawn)
HEATER_INSIDE = [[500.0, 125.0, 215.0], [500.0, 125.0, 300.0], [500.0, -80.0, 300.0], [500.0, 30.0, 300.0],
                 [500.0, 200.0, 300.0], [500.0, 345.0, 300.0], [500.0, 345.0, 130.0]]   # HRP -> K1/K2 -> SSRs -> terminals -> gland
LASER_CORD = [[-600.0, 521.0, -150.0], [-600.0, 579.0, -150.0], [-600.0, 579.0, -353.0]]
CHILLER_AT = [300.0, -650.0, -880.0]     # assumed: floor-standing in front of the bench's right end (hoses end there)
CHILLER_CORD = [[300.0, -500.0, -600.0], [300.0, -500.0, -1180.0]]


def mains_components(i_rms, f=60.0, h3=0.5):
    ip = i_rms * math.sqrt(2)
    return [("60 Hz", f, ip, 2 * math.pi * f * ip), ("180 Hz (rectifier harmonics)", 3 * f, h3 * ip,
                                                       2 * math.pi * 3 * f * h3 * ip)]


SOURCES = [
    dict(key="mains_cabinet", label="Cabinet mains wiring, gland up the ducts to Q1 (inside)", kind="pair",
         routes=[MAINS_INSIDE], s_mm=10.0, inside=True,
         comps=mains_components(15.2), basis="15.2 A, circuit B's peak load (control README), taken as rms; 3rd "
         "harmonic 50 % (estimate: the HDR-150s have no PFC); internal route estimated (not drawn in the CAD)"),
    dict(key="mains_cord", label="Cabinet mains cord, gland to the outlet (outside)", kind="pair",
         routes=[cables("mains_cab")[0]["pts"]], s_mm=4.0, inside=False,
         comps=mains_components(15.2), basis="as above; SJOOW 14 AWG cord, conductors ~4 mm apart (estimate)"),
    dict(key="heater_dc_cabinet", label="Heater 24 V DC loop in the cabinet (HRP-600-24, K1/K2, SSRs)", kind="pair",
         routes=[HEATER_INSIDE], s_mm=15.0, inside=True,
         comps=[("SSR edges (~100 us)", 3.2e3, 16.7, 16.7 / 100e-6),
                ("HRP-600 output ripple", 1.0e5, 0.05, 2 * math.pi * 1e5 * 0.05)],
         basis="16.7 A, the T3 bed's 8 cartridges at 24 V (control README); SSR switching time ~100 us and ripple "
               "0.1 A p-p (estimates)"),
    dict(key="heater_harness", inside=False,
         label="Heater cables: the bed harness and the well-block cable (H2), as the CAD routes them", kind="pair",
         routes=[c["pts"] for c in cables("heater")], s_mm=5.0,
         comps=[("SSR edges (~100 us)", 3.2e3, 16.7, 16.7 / 100e-6),
                ("HRP-600 output ripple", 1.0e5, 0.05, 2 * math.pi * 1e5 * 0.05)],
         basis="the full 16.7 A on each cable (bound: the CAD doesn't say which zone draws what); pairs not "
               "twisted, 5 mm apart in the sleeve (estimate)"),
    dict(key="pm15", inside=False, label="+-15 V cable to the scan head (galvo current)", kind="pair",
         routes=[c["pts"] for c in cables("pm15")], s_mm=2.5,
         comps=[("galvo current steps (~100 us)", 3.2e3, 6.0, 6.0 / 100e-6)],
         basis="+-(15 + 1.5) V at up to 6 A peak (hurrySCAN 20/30 data sheet, ft_electrical.py); 100 us rise (estimate)"),
    dict(key="zaber48", inside=False, label="Zaber 48 V cord (stepper chopping ripple)", kind="pair",
         routes=[c["pts"] for c in cables("zaber48")], s_mm=3.0,
         comps=[("chopper ripple", 3.0e4, 0.5, 2 * math.pi * 3e4 * 0.5)],
         basis="PS14S-48V37; 1 A p-p ripple at ~30 kHz on the supply cord (estimate; the drives are inside the stages)"),
    dict(key="station", inside=False, label="Interlock-station cable (K1's 24 V coil through the E-stop's NC contact)",
         kind="pair", routes=[c["pts"] for c in cables("station")], s_mm=3.0,
         comps=[("K1 coil interrupted by the E-stop (~1 us arc)", 1.6e5, 0.25, 0.25 / 1e-6)],
         basis="K1's coil 24 VDC ~6 W, 0.25 A (ft_electrical.py, WEG CWBS12 est.); the contact breaks it in ~1 us "
               "if the coil has no suppressor (estimate)"),
    dict(key="stack", inside=False, label="Stack-light cable (relay-switched 24 V lamps and buzzer)", kind="pair",
         routes=[c["pts"] for c in cables("stack")], s_mm=3.0,
         comps=[("relay contact edge (~1 us)", 1.6e5, 0.3, 0.3 / 1e-6)],
         basis="three LED lamps and a buzzer at 24 V, ~0.3 A together (estimate); relay edge ~1 us (estimate)"),
    dict(key="zaber_ac", inside=False, label="Zaber PS14S-48V37 AC cord", kind="pair",
         routes=[c["pts"] for c in cables("zaber_ac")], s_mm=4.0, comps=mains_components(1.5),
         basis="~150 W supply at 120 V: 1.5 A rms (estimate); 3rd harmonic 50 % (estimate)"),
    dict(key="laser_mains", inside=False, label="Laser mains cord (240 V, 10 A label)", kind="pair", routes=[LASER_CORD], s_mm=4.0,
         comps=mains_components(10.0), basis="IPG label 200-240 V 10 A (control README); cord route estimated"),
    dict(key="chiller_cord", inside=False, label="Chiller mains cord (17.4 A max)", kind="pair", routes=[CHILLER_CORD], s_mm=4.0,
         comps=mains_components(17.4, h3=0.2), basis="TEYU CW-6000DN on circuit C, 17.4 A max (control README); "
         "position assumed (the CAD has no chiller; its hoses end in front of the bench's right end)"),
    dict(key="hrp600", inside=True, label="HRP-600-24 heater supply (stray field)", kind="dipole",
         center=part_center("HRP-600-24 heater supply (24 V 27 A) [case]"),
         comps=[("switching", 1.0e5, 5e-3, 2 * math.pi * 1e5 * 5e-3)],
         basis="dipole sized for ~1 uT at 0.1 m at 100 kHz (estimate)"),
    dict(key="sdr240", inside=True, label="SDR-240-24 control supply", kind="dipole",
         center=part_center("SDR-240-24, 24 V control supply [case]"),
         comps=[("switching", 1.0e5, 2e-3, 2 * math.pi * 1e5 * 2e-3)], basis="estimate"),
    dict(key="hdr150_p", inside=True, label="HDR-150-15 (+15 V)", kind="dipole",
         center=part_center("HDR-150-15, the head's +15 V rail [body]"),
         comps=[("switching", 7.0e4, 2e-3, 2 * math.pi * 7e4 * 2e-3)], basis="estimate"),
    dict(key="hdr150_m", inside=True, label="HDR-150-15 (-15 V)", kind="dipole",
         center=part_center("HDR-150-15, the head's -15 V rail [body]"),
         comps=[("switching", 7.0e4, 2e-3, 2 * math.pi * 7e4 * 2e-3)], basis="estimate"),
    dict(key="hdr60", inside=True, label="HDR-60-5 (Pi supply)", kind="dipole",
         center=part_center("HDR-60-5, 5 V for the Pi node [body]"),
         comps=[("switching", 7.0e4, 1e-3, 2 * math.pi * 7e4 * 1e-3)], basis="estimate"),
    dict(key="contactors", inside=True, label="K1/K2 contactor coils (switching)", kind="dipole",
         center=part_center("K1 heater contactor (E-stop, HEAT_EN) [body]"),
         comps=[("coil turn-off (~5 ms)", 30.0, 1e-2, 1e-2 / 5e-3)], basis="leakage moment 0.01 A m^2 (estimate)"),
    dict(key="laser_psu", inside=False, label="Laser's internal supply (outside its chassis)", kind="dipole",
         center=part_center("IPG YLR-400-SM-EOS, 6U 19 in."),
         comps=[("switching", 1.0e5, 1e-2, 2 * math.pi * 1e5 * 1e-2), ("60 Hz", 60.0, 2e-2, W60 * 2e-2)],
         basis="~1.4 kW in a steel 6U chassis; 0.01-0.02 A m^2 outside it (estimate)"),
    dict(key="chiller", inside=False, label="Chiller compressor and fan (assumed position)", kind="dipole", center=CHILLER_AT,
         comps=[("60 Hz", 60.0, 5e-2, W60 * 5e-2)], basis="0.05 A m^2 (estimate); position assumed"),
    dict(key="head_galvos", inside=False, label="Scan head's galvo motors and drivers", kind="dipole",
         center=part_center("SCANLAB hurrySCAN 25 (SN 28805"),
         comps=[("galvo steps", 3.2e3, 5e-3, 5e-3 / 100e-6)], basis="estimate"),
]


# ------------------------------------------------------------------------------------------------
# Field solvers
# ------------------------------------------------------------------------------------------------
def seg_field(P, a, b, current=1.0):
    """B (T) at points P (N,3, m) from a straight filament a->b (m) carrying `current` (A)."""
    r1 = P - a
    r2 = P - b
    n1 = np.linalg.norm(r1, axis=1)
    n2 = np.linalg.norm(r2, axis=1)
    cr = np.cross(r1, r2)
    den = n1 * n2 * (n1 * n2 + np.einsum("ij,ij->i", r1, r2))
    den = np.where(np.abs(den) < 1e-18, np.inf, den)
    return (MU0 * current / (4 * math.pi)) * cr * ((n1 + n2) / den)[:, None]


def perp(t):
    z = np.array([0.0, 0.0, 1.0])
    p = np.cross(t, z)
    if np.linalg.norm(p) < 1e-6:
        p = np.cross(t, np.array([1.0, 0.0, 0.0]))
    return p / np.linalg.norm(p)


def pair_field(P, route_mm, s_mm, current=1.0):
    """B at P from a go/return pair along route (mm) with separation s (mm), 1 A unless stated."""
    pts = np.asarray(route_mm, float) / 1000.0
    s = s_mm / 1000.0
    B = np.zeros_like(P)
    for a, b in zip(pts[:-1], pts[1:]):
        t = b - a
        L = np.linalg.norm(t)
        if L < 1e-9:
            continue
        d = perp(t / L) * s / 2
        B += seg_field(P, a + d, b + d, current) + seg_field(P, b - d, a - d, current)
    return B


def dipole_field_worst(P, center_mm, m=1.0):
    """|B| upper bound (T) for a dipole of moment m (A m^2) of unknown orientation: mu0 m / (2 pi r^3)."""
    r = np.linalg.norm(P - np.asarray(center_mm) / 1000.0, axis=1)
    r = np.maximum(r, 0.03)
    return MU0 * m / (2 * math.pi * r ** 3)


def box_points(center_mm, half=BOX_HALF, n=3):
    c = np.asarray(center_mm, float)
    g = [np.linspace(-h, h, n) for h in half]
    pts = np.array([[c[0] + x, c[1] + y, c[2] + z] for x in g[0] for y in g[1] for z in g[2]])
    return pts / 1000.0


def resample(route_mm, step_mm=20.0):
    pts = np.asarray(route_mm, float)
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a)
        n = max(1, int(math.ceil(L / step_mm)))
        for k in range(1, n + 1):
            out.append(a + (b - a) * k / n)
    return np.array(out)


def source_B_at(src, P, unit=True):
    """B vectors (pair) or |B| bound (dipole) per unit source amplitude at points P (m)."""
    if src["kind"] == "pair":
        B = np.zeros_like(P)
        for r in src["routes"]:
            B += pair_field(P, r, src["s_mm"])
        return B
    return dipole_field_worst(P, src["center"])


def flux_worst(src, route_mm, width_m):
    """Worst-orientation flux (Wb per unit source amplitude) through a ribbon of `width_m` along route, split into the
    part on the source's side of the cabinet wall and the part across it: (same_side, across)."""
    pts = resample(route_mm) / 1000.0
    mids = (pts[:-1] + pts[1:]) / 2
    seg = np.diff(pts, axis=0)
    L = np.linalg.norm(seg, axis=1)
    tt = seg / np.maximum(L, 1e-12)[:, None]
    if src["kind"] == "pair":
        B = source_B_at(src, mids)
        Bp = np.linalg.norm(B - np.einsum("ij,ij->i", B, tt)[:, None] * tt, axis=1)
    else:
        Bp = source_B_at(src, mids)
    same = inside_cab(mids * 1000.0) == bool(src["inside"])
    phi = Bp * L * width_m
    return float(np.sum(phi[same])), float(np.sum(phi[~same]))


def se_H(option, f):
    """Magnetic SE (dB) of an enclosure option at f, interpolated from the shielding sweep."""
    sw = json.loads((OUT / "shielding_sweep.json").read_text())
    return float(np.interp(math.log10(f), np.log10(sw["f_Hz"]), sw[option]["H"]))


# ------------------------------------------------------------------------------------------------
# Victims and thresholds
# ------------------------------------------------------------------------------------------------
BOARD_LOOPS = {      # loop areas on the 4-layer board (estimates from the planned layout: trace over its plane)
    "rs422_board": dict(label="RS-422 pair on the board (driver to DB-25)", A_mm2=18.0, thr_V=0.2,
                        thr_basis="RS-422 receiver threshold +-200 mV (TIA/EIA-422)"),
    "analog_board": dict(label="0-10 V output (op-amp to J3)", A_mm2=40.0, thr_V=0.1,
                         thr_basis="0.1 V = 1 % of the 0-10 V command (the laser reads 1-10 V as 10-100 %, spec.md)"),
    "gate_board": dict(label="Gate, laser side (6N137 out NGATE, UCC27517 out, GATE_OUT to J3)", A_mm2=40.0,
                       thr_V=1.0,
                       thr_basis="the UCC27517's input thresholds (1.0-2.4 V, data sheet) against the 6N137's 0.4 V "
                                 "low level; the laser's own gate input is 5-24 V CMOS (spec.md); 1.0 V used "
                                 "(estimate)"),
    "gate_logic": dict(label="Gate, logic side (GATE_REQ, GATE_DRV, GATE_FINAL)", A_mm2=20.0, thr_V=0.4,
                       thr_basis="LVC logic at 3.3 V: 0.8 V input-low limit less a 0.4 V output-low level (data "
                                 "sheet; estimate)"),
    "clock": dict(label="XY2-100 clock, single-ended legs (XY_CLK Pico to U31, H_CLK U31 to U33)", A_mm2=15.0,
                  thr_V=0.4, thr_basis="as the logic-side gate: 0.4 V (data sheet; estimate)"),
    "wd_rc": dict(label="Watchdog RC timing nodes (74LVC1G123: U10 frame, U12 firmware)", A_mm2=5.0, thr_V=0.013,
                  thr_basis="a 1 % shift of the trip time: ~13 mV on the RC ramp (tw 30 us and 5 ms, spec.md "
                            "section 3; estimate)"),
    "heartbeat": dict(label="Heartbeat line WD_HB (Pico to U12's B input)", A_mm2=15.0, thr_V=0.4,
                      thr_basis="Schmitt-input hysteresis, ~0.4 V at 3.3 V (estimate)"),
    "permit_rc": dict(label="Permit one-shot RC nodes (U51 host 250 ms, U52 dwell 100 ms)", A_mm2=5.0, thr_V=0.013,
                      thr_basis="as the watchdog nodes: ~13 mV, a 1 % shift of the trip time (estimate)"),
    "dwell_filter": dict(label="Dwell-fault filter node FAULT_F (R62 1 k, C63 1 nF)", A_mm2=2.0, thr_V=1.0,
                         thr_basis="the 74LVC1G14's lowest positive-going threshold, ~1 V at 3.3 V (data sheet; "
                                   "estimate); a false fault only clears the permit latch (fail-safe)"),
}
CABLE_VICTIMS = {
    "xy2_dm": dict(label="XY2-100 cable, one pair (differential, at the head)", width_m=1.2e-3, twisted_dB=20.0,
                   thr_V=0.2, thr_basis="RS-422 receiver threshold +-200 mV (TIA/EIA-422)"),
    "xy2_cm": dict(label="XY2-100 cable, common mode (cable over the frame, 30 mm)", width_m=30e-3, twisted_dB=0.0,
                   thr_V=7.0, thr_basis="common-mode range -7..+12 V of RS-485-class receivers such as "
                   "the SP3485; TIA/EIA-422 itself asks for +-7 V"),
    "laser_analog_dm": dict(label="Laser cable, AOUT/AGND pair", width_m=1.5e-3, twisted_dB=0.0, thr_V=0.1,
                            thr_basis="0.1 V = 1 % of the 0-10 V command"),
}
# Loop areas from the routed board (kicad/scan-controller.kicad_pcb, 71df1afe): every layer carries its domain's
# ground pour, so a trace's loop is its routed length times the ~0.25 mm to the pour beside it (7628 prepreg 0.21 mm
# plus copper, JLC04161H-7628). Replaces the estimates above when the board file is present.
PCB = HERE.parents[1] / "kicad" / "scan-controller.kicad_pcb"
H_REF_MM = 0.25


def routed_lengths():
    import collections  # noqa: PLC0415
    import re  # noqa: PLC0415
    s = PCB.read_text()
    nets = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', s)}
    L = collections.defaultdict(float)
    for x1, y1, x2, y2, _w, _lay, n in re.findall(
            r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*'
            r'\(layer "([^"]+)"\)\s*\(net (\d+)\)', s):
        L[nets[int(n)]] += math.hypot(float(x2) - float(x1), float(y2) - float(y1))
    return L


def apply_routed_loops():
    if not PCB.exists():
        return None
    L = routed_lengths()
    h = H_REF_MM
    pairs = ["CLK", "SYNC", "X", "Y", "Z", "ST"]
    worst = max(pairs, key=lambda q: max(L[q + "_P"], L[q + "_N"]))
    rs = max(L[worst + "_P"], L[worst + "_N"])
    out_path = L["AOUT"] + L["OPA_OUT"]
    in_path = L["DAC_OUT"] + L["OPA_IN"] + L["OPA_FB"]
    gate = L["NGATE"] + L["GATE_DRV_L"] + L["GATE_OUT"]
    gate_logic = L["GATE_REQ"] + L["GATE_DRV"] + L["GATE_FINAL"]
    clk = L["XY_CLK"] + L["H_CLK"]
    wd = max(L["WDH_RC"] + L["WDH_C"], L["WDS_RC"] + L["WDS_C"])
    prc = max(L["HBP_RC"] + L["HBP_C"], L["DW_RC"] + L["DW_C"] + L["DW_JP"])
    dwf = L["FAULT_RAW"] + L["FAULT_F"]
    upd = {
        "rs422_board": (rs * h, f"{worst}_P/N, the longest RS-422 trace ({rs:.1f} mm) x {h} mm"),
        "analog_board": ((out_path + 4 * in_path) * h,
                         f"AOUT + OPA_OUT ({out_path:.1f} mm) plus 4 x the gain stage's input side (DAC_OUT, OPA_IN, "
                         f"OPA_FB: {in_path:.1f} mm; the OPA197 stage has a gain of 4), x {h} mm"),
        "gate_board": (gate * h, f"NGATE + GATE_DRV_L + GATE_OUT ({gate:.1f} mm) x {h} mm"),
        "gate_logic": (gate_logic * h, f"GATE_REQ + GATE_DRV + GATE_FINAL ({gate_logic:.1f} mm) x {h} mm"),
        "clock": (clk * h, f"XY_CLK + H_CLK ({clk:.1f} mm) x {h} mm"),
        "permit_rc": (prc * h, f"the larger permit RC node, HBP_RC + HBP_C or DW_RC + DW_C + DW_JP ({prc:.1f} mm) "
                               f"x {h} mm"),
        "dwell_filter": (dwf * h, f"FAULT_RAW + FAULT_F ({dwf:.1f} mm) x {h} mm"),
        "wd_rc": (wd * h, f"the larger watchdog RC node, WDH_RC + WDH_C or WDS_RC + WDS_C ({wd:.1f} mm) x {h} mm"),
        "heartbeat": (L["WD_HB"] * h, f"WD_HB ({L['WD_HB']:.1f} mm) x {h} mm"),
    }
    import hashlib  # noqa: PLC0415
    sha = hashlib.sha256(PCB.read_bytes()).hexdigest()[:12]
    for k, (a, basis) in upd.items():
        BOARD_LOOPS[k]["A_mm2_estimate_before_routing"] = BOARD_LOOPS[k]["A_mm2"]
        BOARD_LOOPS[k]["A_mm2"] = round(a, 2)
        BOARD_LOOPS[k]["A_basis"] = f"routed board (model; kicad_pcb sha256 {sha}...): " + basis
    return dict({k: round(v[0], 2) for k, v in upd.items()}, kicad_pcb_sha256_prefix=sha)


ROUTED = apply_routed_loops()
R_SHIELD = 0.015       # ohm/m, braid DC resistance (estimate, typical 24-28 AWG multi-pair braid)
L_SHIELD = 0.8e-6      # H/m, the shield-over-frame loop (estimate)


def shield_factor(f):
    """|V_inner / V_unshielded| for magnetic coupling with the shield bonded at both ends (model)."""
    return abs(R_SHIELD / (R_SHIELD + 1j * 2 * math.pi * f * L_SHIELD))


CAB_BOX = (437.0, -180.0, 140.0, 640.0, 429.6, 749.6)     # the cabinet's inside (world mm, from ft_electrical)
CAB_STEEL = dict(sigma=6.0e6, mu_r=200.0, t=1.905e-3, a=0.262)   # 14 ga carbon steel; volume-equivalent radius
CAB_SEAM_DB = 24.6   # the door's non-conductive gasket: ~0.5 m of seam between hinge and latch contacts, Bethe slot
                     # leakage 0.2 m inside (model); limits the cabinet's magnetic SE above ~1 kHz


def inside_cab(p_mm):
    x0, y0, z0, x1, y1, z1 = CAB_BOX
    p = np.asarray(p_mm, float)
    return (p[..., 0] > x0) & (p[..., 0] < x1) & (p[..., 1] > y0) & (p[..., 1] < y1) & (p[..., 2] > z0) & (p[..., 2] < z1)


def cabinet_se_H(f):
    import shielding as SHM  # noqa: PLC0415
    k = SHM.se_kaden_sphere(f, CAB_STEEL["sigma"], CAB_STEEL["mu_r"], CAB_STEEL["t"], CAB_STEEL["a"])
    return -20 * math.log10(10 ** (-k / 20) + 10 ** (-CAB_SEAM_DB / 20))


def evaluate():
    res = dict(positions={}, sources=[], notes=[])
    for s in SOURCES:
        res["sources"].append(dict(key=s["key"], label=s["label"], kind=s["kind"], basis=s["basis"],
                                   comps=[dict(label=c[0], f_Hz=c[1], peak=c[2], peak_rate=c[3]) for c in s["comps"]],
                                   **({"s_mm": s["s_mm"], "route_m": round(sum(poly_len(r) for r in s["routes"]) / 1000, 2)}
                                      if s["kind"] == "pair" else {"center_mm": [round(v, 1) for v in s["center"]]})))
    for pk, pos in POSITIONS.items():
        P = box_points(pos["center"], np.asarray(pos.get("half", BOX_HALF)))
        rows = dict(label=pos["label"], center_mm=pos["center"], xy2_len_m=round(poly_len(pos["xy2"]) / 1000, 2),
                    laser_len_m=round(poly_len(pos["laser"]) / 1000, 2), B=[], board={}, cables={})
        # B at the box per source component (worst point)
        board_emf = {k: [] for k in BOARD_LOOPS}
        cab_v = {k: [] for k in CABLE_VICTIMS}
        for s in SOURCES:
            Bu = source_B_at(s, P)
            Bmag = np.linalg.norm(Bu, axis=1) if Bu.ndim == 2 else Bu
            bmax = float(Bmag.max())                    # T per A (pair) or per A m^2 (dipole)
            flux = {}
            for vk, v in CABLE_VICTIMS.items():
                route = pos["xy2"] if vk.startswith("xy2") else pos["laser"]
                flux[vk] = flux_worst(s, route, v["width_m"])
            for (cl, f, pk_amp, rate) in s["comps"]:
                cab_att = 10 ** (cabinet_se_H(f) / 20) if s["inside"] != pos["inside_cabinet"] else 1.0
                rows["B"].append(dict(source=s["key"], comp=cl, f_Hz=f, B_peak_uT=round(bmax * pk_amp * 1e6 / cab_att, 5),
                                      dBdt_T_per_s=round(bmax * rate / cab_att, 6),
                                      through_cabinet_wall=bool(cab_att > 1.0)))
                for bk, b in BOARD_LOOPS.items():
                    emf = b["A_mm2"] * 1e-6 * bmax * rate / cab_att
                    board_emf[bk].append(dict(source=s["key"], comp=cl, f_Hz=f, V_open=emf,
                                              V_al=emf / 10 ** (se_H("metal_al_nogasket", f) / 20),
                                              V_steel=emf / 10 ** (se_H("metal_steel", f) / 20),
                                              V_print=emf / 10 ** (se_H("print_electrifi", f) / 20)))
                for vk, v in CABLE_VICTIMS.items():
                    same, across = flux[vk]
                    vv = (same + across / 10 ** (cabinet_se_H(f) / 20)) * rate / 10 ** (v["twisted_dB"] / 20)
                    cab_v[vk].append(dict(source=s["key"], comp=cl, f_Hz=f, V_unshielded=vv,
                                          V_shielded_360=vv * shield_factor(f)))
        for bk, lst in board_emf.items():
            tot = {k: sum(x[k] for x in lst) for k in ("V_open", "V_al", "V_steel", "V_print")}
            top = max(lst, key=lambda x: x["V_open"])
            b = BOARD_LOOPS[bk]
            rows["board"][bk] = dict(label=b["label"], A_mm2=b["A_mm2"], A_basis=b.get("A_basis", "estimate"),
                                     thr_V=b["thr_V"], thr_basis=b["thr_basis"],
                                     **{k: float(f"{v:.3g}") for k, v in tot.items()},
                                     margin_dB_open=round(20 * math.log10(b["thr_V"] / max(tot["V_open"], 1e-15)), 1),
                                     margin_dB_al=round(20 * math.log10(b["thr_V"] / max(tot["V_al"], 1e-15)), 1),
                                     worst_source=f"{top['source']} ({top['comp']})")
        for vk, lst in cab_v.items():
            tot_u = sum(x["V_unshielded"] for x in lst)
            tot_s = sum(x["V_shielded_360"] for x in lst)
            top = max(lst, key=lambda x: x["V_unshielded"])
            v = CABLE_VICTIMS[vk]
            rows["cables"][vk] = dict(label=v["label"], thr_V=v["thr_V"], thr_basis=v["thr_basis"],
                                      V_unshielded=float(f"{tot_u:.3g}"), V_shielded_360=float(f"{tot_s:.3g}"),
                                      margin_dB_unshielded=round(20 * math.log10(v["thr_V"] / max(tot_u, 1e-15)), 1),
                                      margin_dB_shielded=round(20 * math.log10(v["thr_V"] / max(tot_s, 1e-15)), 1),
                                      worst_source=f"{top['source']} ({top['comp']})",
                                      by_source={x["source"] + " / " + x["comp"]: float(f"{x['V_unshielded']:.3g}")
                                                 for x in sorted(lst, key=lambda y: -y["V_unshielded"])[:5]})
        # total |B| at the box from the 60 Hz family and the switching family (for the summary)
        b60 = sum(x["B_peak_uT"] for x in rows["B"] if x["f_Hz"] <= 200)
        bsw = sum(x["B_peak_uT"] for x in rows["B"] if x["f_Hz"] >= 2e4)
        bedge = sum(x["B_peak_uT"] for x in rows["B"] if 1e3 <= x["f_Hz"] < 2e4)
        rows["B_summary_uT"] = dict(mains_60_180Hz=round(b60, 3), edges_1_20kHz=round(bedge, 3),
                                    switching_20kHz_up=round(bsw, 4))
        res["positions"][pk] = rows
    return res


PRACTICAL = {   # what the field model does not score (engineering judgment, labeled as such in the JSON)
    "P1": ["short USB (~0.3 m) to the Pi node, 24 V and the status inputs local to the cabinet",
           "shares the cabinet with K1/K2, the SSRs and five switching supplies; the box sits ~60 mm from the three HDR "
           "supplies (CAD), ~50 mm from the right-hand mains duct and ~90 mm above the heater's rail-C wiring (those "
           "two routes estimated, not drawn in the CAD)",
           "uses rail B's last free length"],
    "P2": ["no free space by rail D for a 1590D without moving terminals",
           "on the heater's 16.7 A DC loop and the mains terminals: the worst board-level field of the four"],
    "P3": ["the PC tower's place: the XY2-100 and laser cables keep the routes already drawn for the PC (+~0.4 m)",
           "outside the steel cabinet, so the box carries its own PE bond (strap to the cabinet's PE stud)",
           "USB (~1.1 m), 24 V and the status/interlock pair enter the cabinet through the bottom gland the PC's cord used",
           "the heater harness runs on the bench ~100 mm from the box's left end (world x = 453; CAD): keep it there or farther",
           "the nearest switching part, the HRP-600-24, is ~0.4 m away (CAD)"],
    "P4": ["lowest fields and the shortest DB-25 (0.43 m)",
           "on the machine: powder and spatter near the build chamber, the chamber's heat, an operator's elbow",
           "24 V, USB (~2.5 m, unisolated) and the status pair would all run 2-3 m from the cabinet, a larger ground "
           "loop than the DB-25 it saves"],
}
RANK = ["P3", "P1", "P4", "P2"]


def placement(res):
    """out/placement.json: ranking, the recommended position in world coordinates, routing and grounding rules."""
    pos = {}
    for k, r in res["positions"].items():
        P = POSITIONS[k]
        c, h = np.asarray(P["center"]), np.asarray(P.get("half", BOX_HALF))
        pos[k] = dict(label=r["label"], rank=RANK.index(k) + 1, inside_cabinet=P["inside_cabinet"],
                      center_world_mm=[round(v, 1) for v in P["center"]],
                      box_bbox_world_mm=[round(v, 1) for v in list(c - h) + list(c + h)],
                      box_axes_in_world=P["axes"], connector_side_faces=P["connector_faces"],
                      connector_face_center_world_mm=P["connector_face_mm"], mount=P["mount"],
                      xy2_cable_m_model=r["xy2_len_m"], laser_cable_m_model=r["laser_len_m"],
                      B_at_box_uT_simulated=r["B_summary_uT"],
                      worst_board_margin_dB_open_box_simulated=min(b["margin_dB_open"] for b in r["board"].values()),
                      xy2_pair_margin_dB_simulated=r["cables"]["xy2_dm"]["margin_dB_unshielded"],
                      xy2_common_mode_margin_dB_simulated=r["cables"]["xy2_cm"]["margin_dB_unshielded"],
                      laser_analog_margin_dB_simulated=r["cables"]["laser_analog_dm"]["margin_dB_unshielded"],
                      laser_analog_pickup_mV_simulated=round(r["cables"]["laser_analog_dm"]["V_unshielded"] * 1e3, 4),
                      practical_notes_judgment=PRACTICAL[k])
    worst_k, worst_b = min(((k, b) for k, r in res["positions"].items() for b in r["board"].values()),
                           key=lambda kb: kb[1]["margin_dB_open"])
    worst_ck, worst_c = min(((k, c) for k, r in res["positions"].items() for c in r["cables"].values()),
                            key=lambda kc: kc[1]["margin_dB_unshielded"])
    return dict(
        what="Where the scan controller's box should go in FT-1, from the near-field interference model "
             "(interference.py) plus practical notes (judgment). Issue 551.",
        frame="world mm (ft_model / ft_electrical): origin at the powder plane's center, +x the recoat direction, "
              "+y toward the back, +z up; the bench top is z = -272.6, the cabinet's inside is x 437-640, "
              "y -180-430, z 140-750",
        box=BOX, recommended="P3", ranking=RANK,
        why=(f"Magnetic pickup is far below every threshold at all four positions (worst board net: {worst_k}'s "
             f"{worst_b['label']}, {worst_b['margin_dB_open']} dB under its threshold with no enclosure, loop areas "
             f"from the routed board; worst cable: {worst_ck}'s {worst_c['label']}, "
             f"{worst_c['margin_dB_unshielded']} dB, unshielded; simulated), so the ranking rests on the field each "
             "position sits in and on the "
             "electric/transient exposure: P3 sits in 30-130x less 60-180 Hz field than the cabinet positions (0.24 "
             "vs 7.7-31 uT, simulated) and keeps the box "
             "away from the contactors, SSRs and five switching supplies, while reusing the PC's cable routes. P4 is "
             "quieter still but puts the box on the machine and stretches the USB, 24 V and status wiring. "
             "P2 sits on the heater's 16.7 A loop."),
        positions=pos,
        routing=[
            "XY2-100: shielded twisted-pair DB-25 cable (6 pairs + overall braid), metal backshells clamping the braid "
            "360 degrees at both ends; no pigtails (see capacitance2d.json for the transient numbers)",
            "keep the XY2-100 and laser cables >= 100 mm from mains cords, the heater harness and the cabinet's "
            "mains/heater ducts over any run longer than 0.3 m; >= 50 mm from the Zaber 48 V cord; where they must "
            "cross, cross at 90 degrees",
            "the XY2-100 cable may share the gantry run with the +-15 V head cable (the CAD keeps them 16-20 mm apart): "
            "the head's own galvo current gives the largest pickup on it and is still ~83 dB under the RS-422 "
            "threshold at P3 (simulated)",
            "laser cable: AOUT/AGND and GATE+/GATE- each as a twisted pair inside an overall shield, the shield "
            "bonded at the box's EMC gland and at the laser's connector shell",
            "24 V, USB and the PE strap from the cabinet to the box run together (same gland, tied every 150 mm) so "
            "the ground loop they form encloses almost no area",
            "never route the XY2-100 or laser cable inside the cabinet's mains/heater ducts",
            "at P3 the CAD's PC-era XY2-100 route passes 52 mm (axis to axis) from the cabinet's mains cord for "
            "~0.1 m, 15 mm from the well-block heater cable (H2) and 56-100 mm from the stack-light cable for ~1 m (neighbors.json): "
            "move the first two stretches to >= 100 mm or cross at 90 degrees; with the braid bonded 360 degrees "
            "even a 2 kV EFT on that cord gives ~24 mV of common mode at the head (model)",
            "K1's 24 V coil runs through the E-stop's contact in the station cable, 94 mm from the box at P3: an "
            "unsuppressed DC coil broken there is the fastest transient near the box; fit a TVS or varistor across "
            "K1 and K2's coils (not a plain diode, which slows their release) unless the contactors have one built in",
        ],
        bundles=dict(
            signal="XY2-100 cable (may share the gantry run with the +-15 V head cable, as the CAD routes it); the "
                   "laser cable on its own path to the laser",
            box_supply="24 V pair, USB, the PE strap and the status-input cable, together, into the cabinet's bottom "
                       "gland (the status inputs come from the cabinet's relays and carry their contact transients)",
            keep_away_from_signal=">= 100 mm: the cabinet's mains cord, the laser's and the chiller's mains cords, "
                                  "the heater harness, the cabinet's mains and heater ducts, the box-supply bundle "
                                  "beyond its first 0.3 m; >= 50 mm: the Zaber 48 V cord; crossings at 90 degrees"),
        grounding=[
            "the box (die-cast Al) is chassis: bond its M5 ground stud to the cabinet's PE stud with 4 mm2 "
            "green/yellow wire, <= 0.5 m at P3 (the enclosure CAD's stud)",
            "the DB-25 shell and board locks go to the box wall (metal standoffs; flange screwed to the wall, paint-"
            "free contact); the XY2-100 braid bonds 360 degrees in the backshell at the box and at the head",
            "GND_H to chassis through 1 MOhm || 4.7 nF beside the DB-25 (spec.md): keep it; it is what holds the HEAD "
            "domain's common mode during a fast transient",
            "GND (LOGIC) meets chassis at one point, at the 24 V entry (0 ohm, spec.md); the 24 V return is also bonded "
            "to PE in the cabinet, so keep the 24 V pair and the PE strap together",
            "GND_L has no chassis tie on the board; the laser cable's shield bonds at the box's EMC gland and at the "
            "laser; GND_L is referenced at the laser end",
        ],
        board_loops_mm2=ROUTED or "estimates (routed board not found)",
        status="refined with the final model run; numbers are simulated or estimates as labeled",
    )


if __name__ == "__main__":
    import sys
    OUT.mkdir(exist_ok=True)
    res = evaluate()
    (OUT / "interference.json").write_text(json.dumps(res, indent=1))
    (OUT / "placement.json").write_text(json.dumps(placement(res), indent=1))
    for pk, r in res["positions"].items():
        print(pk, r["label"])
        print("   B (uT, worst point, sum of sources):", r["B_summary_uT"], " xy2", r["xy2_len_m"], "m  laser", r["laser_len_m"], "m")
        for bk, b in r["board"].items():
            print(f"   board {bk:13s} open {b['V_open']:.3g} V  Al {b['V_al']:.3g} V  margin open {b['margin_dB_open']} dB  worst {b['worst_source']}")
        for ck, c in r["cables"].items():
            print(f"   cable {ck:16s} unsh {c['V_unshielded']:.3g} V  sh {c['V_shielded_360']:.3g} V  margin {c['margin_dB_unshielded']} / {c['margin_dB_shielded']} dB  worst {c['worst_source']}")
