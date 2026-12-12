"""Monitoring and closed-loop parts of the fast-track machines, drawn to the makers' numbers (#260, PR 294; issue 353).

Every builder here is our own code. Its numbers were measured on the maker's STEP file (grade A in FIDELITY.md), read
off the maker's dimensioned drawing (B), or scaled from the maker's photo against a known dimension (C). No vendor
geometry is copied or committed: fetch.py downloads the vendor files into /tmp/ft-vcad/monitoring/ and checks each
one's sha256 against sources.csv, and verify.py compares these builders with the fetched STEP files.

Local frames. Unless a builder says otherwise:
- an optical part's axis is local +z. z = 0 is its face toward the object (the plate, the melt pool, the window), and
  the part runs toward +z, away from the object;
- a box-like instrument (PicoScope, LED driver, closed-loop box) sits on z = 0 with its front panel facing -y.

The *_parts() functions at the end place the parts in ft_model's frame (mm; origin at the powder plane's plate
center, +x recoat, +y back, +z up) and return (name, shape, color key, pid, opacity) rows for ft_model's add().
Part names keep the prefixes ft_checks keys on ("Camera port ring", "Camera port window", "Layer camera",
"Camera post", "Raking light from -x/-y", "Light port ring", "Photodiode branch", "AE sensor", "AE cable").
"""
from __future__ import annotations

import math

import cadquery as cq

V = cq.Vector
IN = 25.4


# --------------------------------------------------------------------------------------------------
# helpers (local, so this module does not import ft_model)
# --------------------------------------------------------------------------------------------------
def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _rbox(x0, x1, y0, y1, z0, z1, r):
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
    if r > 0:
        w = w.edges("|Z").fillet(r)
    return w.val().translate(V(x0, y0, z0))


def _cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, V(*p0), V(*d))


def _zc(r, z0, z1, x=0.0, y=0.0):
    """A cylinder along local z from z0 to z1 centered on (x, y)."""
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def _ztube(ro, ri, z0, z1):
    return _zc(ro, z0, z1).cut(_zc(ri, z0 - 1, z1 + 1))


def _fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def _comp(shapes):
    return cq.Compound.makeCompound([s for s in shapes if s is not None])


def _hex(af, z0, z1, x=0.0, y=0.0):
    """A hexagonal prism (across flats af) along z."""
    r = af / math.sqrt(3)
    pts = [(x + r * math.cos(math.radians(30 + 60 * k)), y + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).val().translate(V(0, 0, z0))


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def _mul(k, v):
    return tuple(k * c for c in v)


def frame(u, up=(0.0, 0.0, 1.0)):
    """(xdir, ydir, zdir) of a local frame whose +z is u and whose +y is as close to `up` as it can be."""
    u = _unit(u)
    up = _unit(up)
    if abs(_dot(u, up)) > 0.999:
        up = (1.0, 0.0, 0.0) if abs(u[0]) < 0.9 else (0.0, 1.0, 0.0)
    x = _unit(_cross(up, u))
    y = _cross(u, x)
    return x, y, u


def place_xz(shape, origin, xdir, zdir):
    """Move a shape so local (0, 0, 0) is at origin, local +x along xdir and local +z along zdir."""
    return shape.moved(cq.Location(cq.Plane(origin=V(*origin), xDir=V(*xdir), normal=V(*zdir))))


def place(shape, origin, u, up=(0.0, 0.0, 1.0)):
    """Move a shape built in its local frame so local (0, 0, 0) is at origin, local +z along u, local +y toward up."""
    x, _, z = frame(u, up)
    return place_xz(shape, origin, x, z)


def along(origin, u, s):
    return tuple(o + s * c for o, c in zip(origin, u))


# --------------------------------------------------------------------------------------------------
# Sources (grade A: the maker's STEP, measured; B: the maker's dimensioned drawing; C: the maker's photo or catalog
# figures, scaled from a known dimension). Origin: the maker's own country-of-origin field where it publishes one
# (Thorlabs' product data, read 2026-12-10), else what the maker states, else "not stated". sources.csv carries the
# files' URLs and sha256; FIDELITY.md grades every part drawn.
# --------------------------------------------------------------------------------------------------
TL = "https://www.thorlabs.com/item/"
READ = "2026-12-10"


def _tl(pn, step, dims, mon, origin="USA", grade="A"):
    return dict(mon=mon, vendor="Thorlabs", pn=pn, grade=grade, src=f"Thorlabs STEP {step}",
                url=TL + pn.replace("/", "_"), read=READ, origin=origin, dims=dims)


SOURCES = {
    # ---- MON1 layer camera ----
    "hq_camera": dict(mon="MON1", vendor="Raspberry Pi", pn="SC1220 (HQ Camera, CS mount)", grade="B",
                      src="RP-008200-DS-1 hq-camera-cs-mechanical-drawing.pdf (Raspberry Pi Product Information Portal)",
                      url="https://pip-assets.raspberrypi.com/categories/659-raspberry-pi-high-quality-camera/documents/"
                          "RP-008200-DS-1-hq-camera-cs-mechanical-drawing.pdf",
                      read=READ, origin="GBR (Raspberry Pi: made in Wales)",
                      dims="board 38 x 38 x 1.4, 4 x Ø2.5 holes on 30 mm centers; back-focus ring Ø36 with the CS "
                           "thread inside; mount Ø30.75 with a Ø22.4 bore; 18.58 from the ring's face to the back "
                           "connector (2.75 deep, 5.71 tall); lock-screw block 10.16 wide; tripod mount 13.97 wide "
                           "under the board with its 1/4-20 hole downward (its depth est. from RP-008199's photo)"),
    "lens_m0814": dict(mon="MON1b", vendor="Computar (CBC)", pn="M0814-MP2 (8 mm f/1.4, C-mount)", grade="B",
                       src="M0814-MP2 spec.pdf (Computar), its dimension drawing",
                       url="https://computarganz.s3.amazonaws.com/Computar+Active+Resources/M0814-MP2+spec.pdf",
                       read=READ, origin="not stated",
                       dims="Ø33.5 x 28.2 front to flange (0.4 + 6.3 focus ring + 12 + 6.2 iris ring + 3.3), C-mount "
                            "1-32 UN x 4, a 0.6 rear lip, M30.5 x 0.5 filter thread, front aperture Ø21.5, two lock "
                            "screws"),
    "lens_16mm": dict(mon="MON1", vendor="Raspberry Pi", pn="SC0123 (16 mm telephoto, C-mount)", grade="B",
                      src="the lens's datasheet ('16mm Tele Lens', 2020; its drawing: Ø39, 50.00 front face to "
                          "flange, M37 x 0.75, back focal length 17.53, C thread 4.00, the rear lip 11.60 before the "
                          "image plane, the lock screws 21.00 and 21.50 apart), as the reseller Welectron hosts it; "
                          "the rings' lengths and diameters scaled from the drawing. Raspberry Pi's documentation "
                          "(high-quality-camera.adoc, commit 187b6b9f60b2) gives the same φ39 x 50, 17.53 and "
                          "F1.4-F16, and names CGL Electronics as the maker",
                      url="https://www.welectron.com/mediafiles/datasheets/raspberrypi/"
                          "Raspberry-Pi-HQ-Camera-16mm-Tele-Lens-Datasheet.pdf",
                      read=READ, origin="not stated",
                      dims="Ø39 x 50.00 to the flange (8.0 barrel, 4.5 taper to Ø33.9, Ø36.9 x 3.5, focus ring Ø38.1 "
                           "x 12.0, Ø37.1 x 6.0, iris ring Ø38.1 x 13.0, Ø35.9 x 3.0), C thread 1-32 UN x 4.00, a "
                           "Ø21.6 rear lip to 5.93 behind the flange, M37 x 0.75 filter thread, two knurled lock "
                           "screws (Ø4.6 heads) at 21.0 and 42.5"),
    "lens_25mm": dict(mon="MON1", vendor="Computar (CBC)", pn="M2514-MP2 (25 mm f/1.4, C-mount), FT-1V", grade="B",
                      src="M2514-MP2 spec.pdf (Computar, 2008.05), its dimension drawing",
                      url="https://computarganz.s3.amazonaws.com/Computar+Active+Resources/M2514-MP2+spec.pdf",
                      read=READ, origin="not stated",
                      dims="Ø33.5 x 36 front to flange (4 front barrel Ø32 + 7.4 focus ring Ø33.5 + 12 + 9.3 iris "
                           "ring Ø33.5 + 3.3 Ø32), C-mount 1-32 UN x 4, a Ø18 rear lip 1.1, M30.5 x 0.5 filter "
                           "thread, effective front aperture Ø17.8, two lock screws (z 18.5 and 27.1, scaled from "
                           "the drawing's 36); replaces this branch's first estimate (Ø34, M27 x 0.5)"),
    "fesh1000": _tl("FESH1000", "23334-E0W.step", "Ø25.0 x 3.5 mounted, clear aperture Ø21.1", "MON1, MON4"),
    # ---- MON1 mount (MK-20) ----
    "tr_post": _tl("TR40/M", "0343-e0w.step (TR20/30/50/75/M the same family)", "Ø12.68, M6 tap 10.5 deep, M4 setscrew "
                   "5 out", "MON1"),
    "swc_m": _tl("SWC/M", "0511-e0w.step", "two 15.75 x 15.75 halves on a pivot along x, each with a Ø12.76 post bore "
                 "12.6 from the pivot, the bores 15.8 apart along it; thumbscrews to 25.1 / -21.6", "MON1"),
    "ap25e6m": _tl("AP25E6M", "0387-e0w.step", "1/4-20 to M6 adapter, 14.5 long, Ø4.3 collar 1.6", "MON1"),
    # ---- MON2/MON3 raking lights ----
    "mcwhl7": _tl("MCWHL7", "mcwhl7-e0w.step", "heat sink Ø30.5 x 50 with an SM1 internal thread 6 deep at the front, "
                  "back cap Ø25 to 56.5, board Ø22 to 58.1, contacts to 60.3; cable strain relief Ø9.5 at z 30.25-39.75 "
                  "out 34.9 from the axis", "MON2, MON3", origin="DEU"),
    "acl2520u": _tl("ACL2520U", "ctn002255-e0w.step", "Ø25.0 x 12.0 aspheric condenser, f 20.1; dropped (it "
                    "collimated the LED to a Ø22 beam, 0-39 % of the field: out/optics.json)", "MON2, MON3",
                    origin="CHN"),
    "ledd1b": _tl("LEDD1B", "20947-E0W.step", "base plate 93 x 60 x 6, body 78 x 60 x 47, knob to 66.5 above the "
                  "base, BNC, LED output and 15 V jack on the +x face", "MON2, MON3", origin="USA (KPS201 supply: GBR)"),
    "sm1_tube": _tl("SM1L10", "0371-E0W.step (SM1L03/05/15/20/25/30 the same family)", "Ø30.48 body, SM1 internal "
                    "thread its full length, a 3.81 male SM1 end with a Ø24.0 bore", "MON2-MON4"),
    "sm1rr": _tl("SM1RR", "0082-E0W.step", "Ø26.29 x 2.03, bore Ø22.9", "MON1-MON4"),
    "sm1t2": _tl("SM1T2", "0759-e0w.step", "male SM1 both ends, Ø26.28 x 12.7, Ø24.0 bore, two lock rings Ø31.75 x 2.79",
                 "MON2, MON3"),
    # ---- MON4 coaxial photodiode ----
    "dmsp1000": _tl("DMSP1000", "dmsp1000-e0w.step", "Ø25.4 x 3.0; inside the hurrySCAN's mirror block (#348's part), so "
                    "drawn only in the part still", "MON4"),
    "fbh700_40": _tl("FBH700-40", "ttn227773-e0w.step", "Ø25.0 x 3.5 mounted (FBH880-40, FBH900-40 the same)", "MON4"),
    "ac254_050_b": _tl("AC254-050-B", "7406-E0W.step", "Ø25.4 x 9.3 over both elements; f 50, back focal length 46.6",
                       "MON4", origin="CHN"),
    "p500k": _tl("P500K", "ttn236922-e0w.step", "Ø25.4 x 2.54 mount, Ø500 µm pinhole", "MON4", origin="CAN"),
    "st1xy_s": _tl("ST1XY-S", "1567-E0W.step", "body 66.04 x 66.04 x 17.0, carriage to 20.6, SM1 internal thread in the "
                   "carriage, 4-40 cage holes on 30 mm centers, micrometers 26.4 past one side and 28.5 past the next",
                   "MON4"),
    "pda36a2": _tl("PDA36A2", "ttn135069-e0w.step", "housing 49.8 x 59.3 x 22.5, the detector on the front face 25.0 "
                   "from the bottom and the side, BNC and power on top, gain knob on the side (measured on the STEP's "
                   "finite solids; 36 of its 158 are degenerate)", "MON4"),
    "er_rod": _tl("ER2", "0876-E0W.step (ER4; ER2 the same family)", "Ø6.0, 4-40 studs", "MON4"),
    "ccm1_p01": dict(_tl("CCM1-P01", "TTN050895-E0W.step (and its drawing TTN050895-E0W.pdf, rev C)", "38.1 cube, "
                         "black anodized aluminum, 1.27 x 45 deg edge chamfers; SM1 ports (Ø25.7 bores) on two adjacent "
                         "faces; 4-40 cage holes on 30 mm centers and two Ø2.4 location holes on each port face; a "
                         "2.05 wall on the other faces; an 8-32 post tap in the base; the MRA25-P01 right-angle mirror "
                         "(25 legs, protected silver) on the base, its hypotenuse facing both ports, a keeper over its "
                         "back half", "MON4"), read="2026-12-12"),
    # ---- MON5, MON8 ----
    "ae_r15i": dict(mon="MON5", vendor="MISTRAS (Physical Acoustics)", pn="R15I-AST", grade="B",
                    src="the R15I-AST product sheet: 1.13 in. diameter x 1.23 in. high, stainless case, ceramic face, "
                        "BNC on the side",
                    url="https://pdf.directindustry.com/pdf/physical-acoustics/r15i-ast/27111-396911.html",
                    read=READ, origin="USA (MISTRAS, Princeton Junction NJ); the PXR15 low option ships from China",
                    dims="Ø28.7 x 31.2, side BNC"),
    "ae_cable": dict(mon="MON5", vendor="Pomona", pn="BNC-C-36 (RG58C/U, BNC male both ends, 36 in.; any RG-58 BNC "
                                                 "cable)", grade="B",
                     src="Pomona data sheet D1094963 rev 101 (Model BNC-C): plug Ø0.57 x 1.10 in. max, cable OD "
                         "0.195 in., 80 C max",
                     url="https://www.pomonaelectronics.com/files/datasheets/bnc-m-on-50-ohm-rg58c-u-cable.pdf",
                     read=READ, origin="USA (made in USA, per the data sheet)",
                     dims="plug Ø14.4 x 27.9 mated 8 over the sensor's jack; cable Ø4.95 along a route of ours"),
    "picoscope_4824a": dict(mon="MON8", vendor="Pico Technology", pn="PicoScope 4824A", grade="C",
                            src="Pico's user's guide ps4000a.en-9 p. 17: the front and rear panels drawn to scale but "
                                "undimensioned (raster), scaled by the data sheet's 190 mm width (p. 24: 190 x 170 x 40 "
                                "mm including connectors); the depths from Batronix's product photo with its camera "
                                "solved (fit/picoscope_4824a.py: 58 points, 0.53 px rms, IoU 0.987). Not B: Pico "
                                "publishes no dimensioned drawing and no CAD, so every number is scaled",
                            url="https://www.picotech.com/download/manuals/ps4000a.en-9.pdf",
                            read="2026-12-11", origin="GBR (Pico Technology, St Neots)",
                            dims="190.0 x 147.6 (+-0.7) x 38.8 over the frames' corner pads, 168.6 deep over the "
                                 "corner bumpers (11.5 and 9.5 proud), the end frames 17.1 (+-0.2) deep, the body "
                                 "between them 33.4 high with 15 grooves on 10.0 pitch; eight "
                                 "BNCs on 20.03 (+-0.07) pitch at z 20.54 in a panel recessed 1.29, their necks 11.1 "
                                 "proud; at the rear the Gen BNC, the M4 ground stud and USB 3.0 B at x -22.8"),
    # ---- MON6 ----
    "swagelok_100_61bt": dict(mon="MON6", vendor="Swagelok", pn="SS-100-61BT (1/16 in. bulkhead union, bored through)",
                              grade="B", src="Swagelok catalog MS-01-140 rev AJ (Gaugeable Tube Fittings and Adapter "
                                             "Fittings), p. 16, Bulkhead Union, and its figure; BT from p. 70",
                              url="https://www.swagelok.com/downloads/webcatalogs/en/MS-01-140.pdf", read=READ,
                              origin="not stated (Swagelok, Solon OH)",
                              dims="A 1.24 in. (31.5) over the nuts finger-tight, D 0.34 in., hexes 5/16 in. across "
                                   "flats, panel hole 13/64 in. (5.2), panel 0.06-0.12 in. (the box wall's 0.075 "
                                   "fits); the split along A scaled from the figure"),
    "patch_tc": dict(mon="MON6", vendor="Labfacility", pn="XE-3450-001 (silicone patch thermocouple, type K, IEC, 1 m, "
                                                          "miniature plug)", grade="B",
                     src="Labfacility's data sheet TC-57 (Jan-24, as DigiKey serves it): 'Length 40mm x Width 13mm x "
                         "Height 5mm'; the dome, the lead's sleeve and the pad's corners scaled from its photo by the 40 "
                         "(fit/xe3450.py)",
                     url="https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5784/5425_XE-3450-001.pdf",
                     read="2026-12-11", origin="GBR (Labfacility, Bognor Regis)",
                     dims="40 x 13 x 5 wrapped round the beam tube or the window ring (40 round, 13 along): a 2.0 pad "
                          "on a 0.1 foil, its corners R 3.5 and 3.0 (the photo's outline), a dome 19.5 x 7.9 from 20.2 "
                          "to 39.7 along it (corners R 2.5, by eye), the lead's sleeve 3.1 x 11.5 out of its end. "
                          "Not the product page's 30 x 15; the TC-57's own photo is 14.3 (+-0.3) wide "
                          "by its 40: measure one on arrival"),
    "mini_plug": dict(mon="MON6", vendor="Labfacility", pn="IM-K-M (miniature flat-pin plug, type K, IEC)", grade="B",
                      src="Labfacility's drawing FAR007/0313 (as Farnell serves it): 20.15 x 16.60 x 8.00, the flat "
                          "pins 7.90 apart; the pins' length and section scaled off its schematic",
                      url="https://www.farnell.com/datasheets/2646663.pdf", read="2026-12-11", origin="GBR",
                      dims="20.15 x 16.60 x 8.00, two pins 10.1 x 3.2 x 0.9 (scaled) 7.90 apart; the cable's boot "
                           "3.2 across (ours)"),
    "patch_lead": dict(mon="MON6", vendor="RS Components (the same lead Labfacility fits)",
                       pn="PFA twin-twist thermocouple lead, type K, 1/0.2 mm", grade="B",
                       src="RS's data sheet: 'Overall diameter (approx.) 1.0mm' (RS refuses scripts: read in a "
                           "browser)",
                       url="https://docs.rs-online.com/6840/0900766b816701e7.pdf", read="2026-12-11", origin="GBR",
                       dims="1.0 across along a route of ours (patch_leads): bends R 5 and over, about 0.1 m of the "
                            "1 m used, the rest to coil or to run on toward the MCC 134"),
    # ---- MON10 closed-loop box (new) ----
    "pomona_3846": dict(mon="MON10", vendor="Pomona", pn="3846 (isolated BNC jack-to-jack bulkhead adapter)", grade="B",
                        src="Pomona data sheet D1094119 rev 100 (Model 3846)",
                        url="https://www.pomonaelectronics.com/files/datasheets/d3846_100.pdf", read=READ,
                        origin="not stated",
                        dims="32.5 long; flange Ø15.5 x 1.15, the outside jack 11.3, the 1/2-28 UNEF body and inside "
                             "jack 20 behind; nut hex 16 x 2.5, lock washer Ø15.8; panels to 4.45 (MON10's wall "
                             "spot-faced to 4.0); the thread's 12.8 scaled from the drawing"),
    "norcomp_172_015": dict(mon="MON10", vendor="NorComp", pn="172-015-102 (DA-15 male) and 172-015-202 (female), "
                                                              "solder cup", grade="A",
                            src="NorComp STEP files 172-015-103R001 and 172-015-203R001 (in 172-015-102.step.zip "
                                "and 172-015-202.step.zip), measured",
                            url="https://www.norcomp.net/series/172-series-solder-cup", read=READ,
                            origin="not stated",
                            dims="flange 39.2 x 12.5 x 0.72, Ø3.1 holes 33.32 apart; D out 6.5 (male, 26.65 x 9.3) "
                                 "or 6.2 (female, 24.75 x 7.95); rear shell 27.7 x 10.7 to 3.73 behind the flange, "
                                 "solder cups 20.9 x 4.2 to 6.88"),
    "red_pitaya": dict(mon="MON10", vendor="Red Pitaya", pn="STEMlab 125-14 Gen 2 (board)", grade="A",
                       src="Red Pitaya STEP 3D_STEM_125-14-Gen2.step (in 3D_STEM_125-14-Gen2.zip)",
                       url="https://downloads.redpitaya.com/doc/3D_models/3D_STEM_125-14-Gen2.zip", read=READ,
                       origin="SVN (Red Pitaya d.o.o., Solkan)",
                       dims="PCB 96.1 x 60 x 1.57; edge-launch SMAs 9.1 past one end, RJ45 and USB-C at the other: "
                            "107.4 overall; heat sink to 11.4 above the PCB; 4 holes on 84 x 54"),
    "hammond_1590e": dict(mon="MON10", vendor="Hammond", pn="1590E (die-cast aluminum)", grade="B",
                          src="Hammond drawing 1590E.pdf", url="https://www.hammfg.com/files/parts/pdf/1590E.pdf",
                          read=READ, origin="not stated",
                          dims="188 x 120 outside at the lid, 82 high with the 4 mm lid; inside 177.7 x 109.7 x 77; "
                               "6 x 6-32 cover screws"),
    "comepi_key": dict(mon="MON10", vendor="Comepi (sold by AutomationDirect)",
                       pn="ECX4410 key operator (2 positions maintained, key removable left only) + ECX4029-2 flange "
                          "+ ECX1040N-2 N.O. block", grade="B",
                       src="AutomationDirect drawings 2d/ECX4410.pdf, 2d/ECX4029-2.pdf, 2d/ECX1040N-2.pdf and the "
                           "ECX4410 cut sheet",
                       url="https://cdn.automationdirect.com/static/drawings/2d/ECX4410.pdf", read=READ,
                       origin="not stated",
                       dims="bezel Ø30; 24 in front of the panel, the key 25 more; body Ø21.7 to 17.9 behind; flange "
                            "24.7 x 39.5 x 7.8; block 9.8 x 38.6 x 26; the steps scaled from the side view"),
    "finder_4052": dict(mon="MON10", vendor="Finder", pn="40.52, 24 V DC coil, gold-plated contact option", grade="B",
                        src="Finder S40EN.pdf, page 3 (footprint 29 x 12.4, pins on 5.0 / 20 / 7.5) and its outline "
                            "drawing (15.7 high)", url="https://cdn.findernet.com/app/uploads/S40EN.pdf", read=READ,
                        origin="ITA (Finder)", dims="29 x 12.4 x 15.7 on the front-end board"),
    # ---- L9b, the step-response fixture at S2 (issue 353's extension E4) ----
    "det10a2": _tl("DET10A2", "ttn133878-e0w.step, drawing ttn133878-e0w.pdf, spec sheet ttn133878-d02.pdf",
                   "housing 49.8 x 59.3 x 22.5 as the PDA36A2's; SM1 boss Ø26.29 x 2.16 (SM05 inside), the Ø1.0 "
                   "photodiode 2.2 behind its face; BNC (x 7.62) and the A23 battery's cap (x -8.13) on top, 13.08 "
                   "back; M4 taps in the bottom and side faces 12.83 back (measured on the STEP's finite solids; 71 of "
                   "its 107 are degenerate)", "L9b"),
    "sm1l20": _tl("SM1L20", "0372-e0w.step", "SM1L10's section, 50.8 of internal thread, run onto the DET10A2's boss "
                  "as its hood", "L9b"),
}


# --------------------------------------------------------------------------------------------------
# SM1 hardware (Thorlabs; measured on the STEP files)
# --------------------------------------------------------------------------------------------------
SM1 = dict(od=30.48, thread=26.29, male=26.0, male_bore=24.0, male_l=3.81, ring_t=2.03, ring_bore=22.9)
SM1L = {"SM1L03": 7.62, "SM1L05": 12.7, "SM1L10": 25.4, "SM1L15": 38.1, "SM1L20": 50.8, "SM1L25": 63.5,
        "SM1L30": 76.2}


def sm1_tube(L_int, male_at="start"):
    """Thorlabs SM1Lxx lens tube: a Ø30.48 body L_int long, SM1-threaded inside its full length (a Ø26.29 bore here),
    and a 3.81 male SM1 end. male_at='start': the male end at z -3.81..0 (toward the object), the body z 0..L_int;
    'end': the body z 0..L_int and the male end z L_int..L_int+3.81."""
    body = _ztube(SM1["od"] / 2, SM1["thread"] / 2, 0.0, L_int)
    if male_at == "end":
        m = _ztube(SM1["male"] / 2, SM1["male_bore"] / 2, L_int, L_int + SM1["male_l"])
    else:
        m = _ztube(SM1["male"] / 2, SM1["male_bore"] / 2, -SM1["male_l"], 0.0)
    return _fuse([body, m])


def sm1rr(z0=0.0):
    """SM1RR retaining ring, z0..z0+2.03 (Ø26.1 in the Ø26.29 bore)."""
    return _ztube(SM1["thread"] / 2 - 0.1, SM1["ring_bore"] / 2, z0, z0 + SM1["ring_t"])


SM1T2 = dict(L=12.7, od=26.0, bore=24.0, ring_od=31.75, ring_t=2.79, rest=(1.78, 8.13))


def sm1t2(z_rings=SM1T2["rest"]):
    """SM1T2 coupler: male SM1 both ends, z 0..12.7, Ø26.0 with a Ø24 bore; two lock rings Ø31.75 x 2.79 starting at
    z_rings (the STEP's rest positions: 1.78 and 8.13)."""
    c = _ztube(SM1T2["od"] / 2, SM1T2["bore"] / 2, 0.0, SM1T2["L"])
    rings = [_ztube(SM1T2["ring_od"] / 2, SM1T2["od"] / 2 - 0.05, z, z + SM1T2["ring_t"]) for z in z_rings]
    return _fuse([c, *rings])


def filter_25(z0=0.0, t=3.5):
    """A Ø25 mounted filter (FESH1000, FBH700-40): Ø25.0 x t ring, clear aperture Ø21.1, the glass inside."""
    ring = _ztube(12.5, 10.55, z0, z0 + t)
    glass = _zc(10.55, z0 + 0.6, z0 + t - 0.6)
    return _fuse([ring, glass])


def ac254(z0=0.0):
    """AC254-050-B: Ø25.4, 9.3 over both elements."""
    return _zc(12.7, z0, z0 + 9.3)


P5K = dict(d=25.4, t=2.54, recess=(9.6, 0.63), hole=7.4, foil=0.65, pin=0.5)


def p500k(z0=0.0):
    """P500K mounted pinhole (drawing ttn236922 and its STEP): a Ø25.4 x 2.54 disc, z0 on the face with the Ø9.6 x 0.63
    recess that holds the 50 µm foil (the Ø500 µm hole at its center, the foil's plane 0.65 in), a Ø7.4 hole behind
    it."""
    d = _zc(P5K["d"] / 2, z0, z0 + P5K["t"]).cut(_zc(P5K["recess"][0] / 2, z0 - 1, z0 + P5K["recess"][1]))
    d = d.cut(_zc(P5K["hole"] / 2, z0, z0 + P5K["t"] + 1))
    foil = _ztube(P5K["recess"][0] / 2 - 0.01, P5K["pin"] / 2, z0 + P5K["recess"][1], z0 + P5K["recess"][1] + 0.05)
    return _fuse([d, foil])


def dmsp1000():
    """DMSP1000 short-pass dichroic: Ø25.4 x 3.0, centered on the origin, normal along z."""
    return _zc(12.7, -1.5, 1.5)


def er_rod(L):
    """Thorlabs ERn cage rod: Ø6.0 x L (its 4-40 studs sit in the plates' holes and are not drawn)."""
    return _zc(3.0, 0.0, L)


# --------------------------------------------------------------------------------------------------
# MON1: Raspberry Pi HQ Camera (RP-008200), C-mount lenses, filter adapter, wedge, port ring, post
# --------------------------------------------------------------------------------------------------
HQ = dict(board=38.0, pcb_t=1.4, hole_d=2.5, hole_in=4.0, ring_d=36.0, ring_l=5.8, thread_bore=25.5, mount_d=30.75,
          bore_d=22.4, depth=18.58, back_t=2.75, back_h=5.71, back_w=13.97, lock_w=10.16, lock_l=5.02, lock_out=0.8,
          tripod_w=13.97, tripod_l=7.62, tripod_drop=10.5, tripod_hole=6.6, cs_ffd=12.526)
HQ["pcb_z"] = HQ["depth"] - HQ["back_t"] - HQ["pcb_t"]       # 14.43: the board's front face behind the ring's face
HQ["tripod_y"] = -HQ["board"] / 2 - HQ["tripod_drop"]         # -29.5: the tripod mount's bottom face
HQ["tripod_z"] = HQ["pcb_z"] - HQ["tripod_l"] / 2             # its 1/4-20 hole's axis


def hq_camera():
    """Raspberry Pi HQ Camera, CS mount. Local frame: z = 0 at the back-focus ring's front face (the CS mount's
    reference), +z toward the board; the sensor at z 12.53 (the CS flange focal distance); +y toward the lock screw;
    the tripod mount (its 1/4-20 hole along -y) and the ribbon connector toward -y."""
    b = HQ["board"] / 2
    z_pcb = HQ["pcb_z"]
    ring = _ztube(HQ["ring_d"] / 2 - 0.4, HQ["thread_bore"] / 2, 0.0, HQ["ring_l"])
    knurl = []
    for k in range(36):                                   # the knurl's ridges (RP-008200's front view), 0.4 high
        a = math.radians(10 * k)
        knurl.append(_cyl(0.5, (17.3 * math.cos(a), 17.3 * math.sin(a), 0.4), (0, 0, 1), HQ["ring_l"] - 0.8))
    ring = ring.fuse(_comp(knurl)).clean()
    mount = _ztube(HQ["mount_d"] / 2, HQ["bore_d"] / 2, HQ["ring_l"], z_pcb)
    pcb = _box(-b, b, -b, b, z_pcb, z_pcb + HQ["pcb_t"])
    hi = b - HQ["hole_in"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            pcb = pcb.cut(_zc(HQ["hole_d"] / 2, z_pcb - 1, z_pcb + 3, sx * hi, sy * hi))
    sensor = _box(-4.25, 4.25, -4.25, 4.25, HQ["cs_ffd"] - 0.3, HQ["cs_ffd"])        # the 8.5 mm window
    lock = _box(-HQ["lock_w"] / 2, HQ["lock_w"] / 2, HQ["mount_d"] / 2 - 1.0, b + HQ["lock_out"], HQ["ring_l"] + 1.2,
                HQ["ring_l"] + 1.2 + HQ["lock_l"])
    lock = lock.fuse(_cyl(1.6, (0, b + HQ["lock_out"], HQ["ring_l"] + 3.7), (0, 1, 0), 2.2))   # the lock screw's head
    back = _box(-HQ["back_w"] / 2, HQ["back_w"] / 2, -b + 1.0, -b + 1.0 + HQ["back_h"], z_pcb + HQ["pcb_t"],
                HQ["depth"])                                                     # the ribbon connector on the back
    tw = HQ["tripod_w"] / 2
    tri = _box(-tw, tw, HQ["tripod_y"], -HQ["mount_d"] / 2 + 1.0, z_pcb - HQ["tripod_l"], z_pcb)
    tri = tri.cut(_cyl(HQ["tripod_hole"] / 2, (0, HQ["tripod_y"] - 1, HQ["tripod_z"]), (0, 1, 0), 9.0))  # 1/4-20, 8 deep
    return _fuse([ring, mount, pcb, sensor, lock, back, tri])


# C-mount lenses: body segments from the front face (length, diameter), filter thread (diameter, depth), lock screws'
# z, focal length, entrance pupil behind the front face (est.: from the front aperture and the field at full aperture)
LENS = {
    "M0814-MP2": dict(segs=((0.4, 31.0), (6.3, 33.5), (12.0, 32.0), (6.2, 33.5), (3.3, 32.0)), filt=(30.5, 4.0),
                      front_ap=21.5, screws=(3.6, 22.2), f=8.0, pupil=11.5),
    # SC0123 from its datasheet's drawing (issue 353): Ø39, 50.00 from the front face to the flange (the back focal
    # length 17.53 starts there: 67.53 optical length), the M37 x 0.75 filter thread, the lock screws 21.00 and 42.50
    # from the front face, the C thread 4.00 and a rear lip that ends 11.60 before the image plane. The rings are
    # scaled from the drawing (the 50.00 across, the Ø39 up): an 8.0 barrel, a 4.5 taper to Ø33.9, Ø36.9, the focus
    # ring Ø38.1, Ø37.1, the iris ring Ø38.1, Ø35.9; the lock screws a Ø3.1 neck 1.5 long and a Ø4.6 head 4.0 long.
    # A segment (l, d0, d1) is a taper. The filter thread's depth, the front aperture and the pupil are ours.
    "SC0123": dict(segs=((8.0, 39.0), (4.5, 39.0, 33.9), (3.5, 36.9), (12.0, 38.1), (6.0, 37.1), (13.0, 38.1),
                         (3.0, 35.9)), filt=(37.0, 4.5), front_ap=30.0, screws=(21.0, 42.5), f=16.0, pupil=16.0,
                   lip_l=17.53 - 11.60 - 4.0, lip_d=21.6, screw=(3.1, 1.5, 4.6, 4.0)),
    # M2514-MP2 from its spec sheet's drawing (issue 353): 4 + 7.4 + 12 + 9.3 + 3.3 = 36 to the flange, the C thread 4
    # and a Ø18 lip 1.1 behind it; the filter thread's depth is ours (within the 4 mm front barrel)
    "M2514-MP2": dict(segs=((4.0, 32.0), (7.4, 33.5), (12.0, 32.0), (9.3, 33.5), (3.3, 32.0)), filt=(30.5, 3.5),
                      front_ap=17.8, screws=(18.5, 27.1), f=25.0, pupil=16.0, lip_l=1.1),
}
LENS_BY_F = {8.0: "M0814-MP2", 16.0: "SC0123", 25.0: "M2514-MP2"}
LENS_NAME = {"M0814-MP2": "Computar M0814-MP2, 8 mm f/1.4", "SC0123": "Raspberry Pi 16 mm (SC0123)",
             "M2514-MP2": "Computar M2514-MP2, 25 mm f/1.4"}
C_THREAD = dict(d=25.4, l=4.0, lip_d=18.0, lip_l=0.6)


def c_lens_length(model):
    """Front face to flange (the lens's mount reference)."""
    return sum(seg[0] for seg in LENS[model]["segs"])


def c_lens_r(model):
    """The lens body's largest radius (the lock screws not counted)."""
    return max(max(seg[1:]) for seg in LENS[model]["segs"]) / 2


def c_lens(model="M0814-MP2"):
    """A C-mount lens: z = 0 at its front face, +z toward the camera; the flange at z = L (the body segments' sum),
    the 1-32 UN thread z L..L+4 and a rear lip (Ø18 x 0.6, or the lens's lip_d, lip_l). The filter thread's bore at
    the front; two lock screws (focus, iris) along -x: Ø5 out 5, or the lens's screw (neck Ø, neck length, head Ø, head
    length) from the ring they sit in."""
    d = LENS[model]
    z = 0.0
    segs, ring_r = [], []
    for seg in d["segs"]:
        l, r0, r1 = seg[0], seg[1] / 2, seg[-1] / 2
        segs.append(_zc(r0, z, z + l) if r0 == r1 else cq.Solid.makeCone(r0, r1, l, V(0, 0, z), V(0, 0, 1)))
        ring_r.append((z, z + l, min(r0, r1)))
        z += l
    L = z
    lip_d = d.get("lip_d", C_THREAD["lip_d"])
    segs.append(_ztube(C_THREAD["d"] / 2, lip_d / 2, L, L + C_THREAD["l"]))
    lip_l = d.get("lip_l", C_THREAD["lip_l"])
    segs.append(_ztube(lip_d / 2, 8.0, L + C_THREAD["l"], L + C_THREAD["l"] + lip_l))
    body = _fuse(segs)
    fd, fl = d["filt"]
    body = body.cut(_zc(fd / 2 + 0.1, -1.0, fl)).cut(_zc(d["front_ap"] / 2, -1.0, fl + 2.0))
    r_out = c_lens_r(model)
    for zs in d["screws"]:
        if "screw" not in d:
            body = body.fuse(_cyl(2.5, (-(r_out - 1.0), 0.0, zs), (-1, 0, 0), 6.0))
            continue
        nd, nl, hd, hl = d["screw"]
        r = next(rr for z0, z1, rr in ring_r if z0 <= zs <= z1)
        body = body.fuse(_cyl(nd / 2, (-(r - 0.5), 0.0, zs), (-1, 0, 0), nl + 0.5)).fuse(
            _cyl(hd / 2, (-(r + nl), 0.0, zs), (-1, 0, 0), hl))
    return body


def mk20_wedge(deg, z_mean=5.0):
    """MK-20c Scheimpflug wedge (fab/parts.py mk20_parts): Ø38 turned 6061, C-mount female on the lens side (z = 0)
    and a male CS-mount thread on the camera side, its camera face tilted +deg about local x through (0, 0, z_mean)
    (the sensor plane turns the same way: the plate, lens and sensor planes meet in one line). z_mean thick on the
    axis: it replaces the HQ camera's 5 mm C-CS ring, so the lens keeps its flange distance on the axis."""
    w = _zc(19.0, 0.0, z_mean + 3.0).cut(_zc(C_THREAD["d"] / 2 + 0.1, -1.0, C_THREAD["l"] + 0.2)).cut(
        _zc(11.0, -1.0, z_mean + 10.0))
    cutter = _box(-25, 25, -25, 25, 0.0, 10.0).rotate(V(0, 0, 0), V(1, 0, 0), deg).translate(V(0, 0, z_mean))
    w = w.cut(cutter)
    male = _ztube(C_THREAD["d"] / 2 - 0.15, 11.0, z_mean - 0.2, z_mean + 3.5)   # starts at the face: tilted, its rim
    #                                                                        stays clear of the lens's C thread
    male = male.rotate(V(0, 0, z_mean), V(1, 0, z_mean), deg)
    return _fuse([w, male])


MK19 = dict(win=(25.4, 3.0), slide=(25.4, 1.0))       # the port's window over its cover slide (fab/parts.py MK-19)
# MK-19b (new, replaces MK-19's flat ring at the camera port): a Ø50 x 6 flange on the enclosure's outside face and a
# Ø30.5 boss (an SM1 lens tube's wall over its thread) bored along the port's axis, kept that slim and short so the
# beam tube's -x half-shell still slides out past it (ft_checks.tube_removal). The flat ring's Ø20 aperture under a level window clipped the FT-1T3 field's far
# corners (8 mm lens, 36.6 deg off vertical: vendor/monitoring/out/optics.json); this bore is Ø23 along the axis, and
# the window, cover slide and FESH1000 sit square to it. Face groove for an AS568-028 (the bore's footprint on the face
# reaches r 14.3 at 36.6 deg, into the -026's groove); 4 x M3 at r 21.5 as MK-19, so the door's holes don't move.
MK19B = dict(d=50.0, plate_t=6.0, boss_r=15.24, bore=23.0, seat=25.6, seat_l=4.1, thread_l=5.6, zmin=1.5,
             screws_r=21.5, groove=(31.5, 37.5, 1.3))


def mk19b_stations(tilt_deg):
    """MK-19b's seat floor and end face along its axis from the enclosure's outside face (the axis's crossing): the
    seat's low rim 1.5 above the face."""
    e = math.radians(tilt_deg)
    s_w = (MK19B["zmin"] + MK19B["seat"] / 2 * math.sin(e)) / math.cos(e)
    return s_w, s_w + MK19B["seat_l"] + MK19B["thread_l"]


def mk19b_port_block(tilt_deg, screw_phase=0.0):
    """MK-19b camera port block, 6061 black anodized: local z = 0 on the enclosure's outside face, +z out, the axis
    (0, sin t, cos t) through the origin (+y: the axis's lean). A Ø23 bore along the axis; a Ø25.6 seat (the SM1
    thread's minor diameter) 4.1 deep for the 1.0 cover slide and the Ø25.4 x 3 fused-silica window (RTV at the
    window's top edge, as MK-19); then an SM1 internal thread 5.6 long holding a Thorlabs FESH1000 on the window with an
    SM1RR, so the port itself blocks 1070 nm (OD > 5) with or without the camera on it. The 4 x M3 sit at
    screw_phase + 45 + 90 k deg (local), so they can match taps already in the enclosure (MK-13's, at 45 + 90 k deg in
    the world). Returns (block, the slide and window, the FESH1000 with its SM1RR, s_w, s_end, axis): stations along
    the axis, the axis local."""
    e = math.radians(tilt_deg)
    a = (0.0, math.sin(e), math.cos(e))
    up = (0.0, 1.0, 0.0)
    s_w, s_end = mk19b_stations(tilt_deg)
    t = MK19B["plate_t"]

    def ax_cyl(r, s0, s1):
        return place(_zc(r, s0, s1), (0.0, 0.0, 0.0), a, up)

    boss = ax_cyl(MK19B["boss_r"], -40.0, s_end).cut(_box(-60, 60, -60, 60, -90, 0.0))
    blk = _zc(MK19B["d"] / 2, 0.0, t).fuse(boss)
    blk = blk.cut(ax_cyl(MK19B["bore"] / 2, -40.0, s_end + 1))
    blk = blk.cut(ax_cyl(MK19B["seat"] / 2, s_w, s_end + 1))
    blk = blk.cut(ax_cyl(SM1["thread"] / 2, s_w + MK19B["seat_l"], s_end + 1))
    gi, go, gd = MK19B["groove"]
    blk = blk.cut(_ztube(go / 2, gi / 2, -0.1, gd))
    for k in range(4):
        q = math.radians(screw_phase + 45 + 90 * k)
        x, y = MK19B["screws_r"] * math.cos(q), MK19B["screws_r"] * math.sin(q)
        blk = blk.cut(_zc(1.7, -1, t + 1, x, y))
        blk = blk.cut(_zc(3.0, t - 3.0, t + 40, x, y))          # c'bores for the M3 heads, open above through the boss
    s_f = s_w + MK19["slide"][1] + MK19["win"][1]
    glass = ax_cyl(MK19["win"][0] / 2, s_w, s_f)
    filt = place(_fuse([filter_25(s_f, 3.5), sm1rr(s_f + 3.5)]), (0.0, 0.0, 0.0), a, up)
    return blk, glass, filt, s_w, s_end, a


POST = dict(d=12.7, stud_d=4.0, stud=5.0, tap=10.5)      # TR50/M measured: Ø12.68 x 50.0, M4 stud 5 out, M6 tap 10.5 deep
TR_LENGTHS = (20.0, 30.0, 40.0, 50.0, 75.0)                # TR20/M ... TR75/M
# The camera's posts as bought (parts.csv): TR30/M for the 8 mm lens on FT-1T3 (MON1b), TR50/M for the 16 and 25 mm
# lenses (MON1), each the shorter of the two that reaches the clamp. On FT-1T3 a TR40/M or TR50/M runs into the camera.
CAM_POSTS = (30.0, 50.0)
SWC = dict(half=15.75, depth=15.75, pivot_to_bore=12.6, bore_x=7.9, bore_d=12.76, zA=(-13.6, 17.4), zB=(-13.6, 13.6))


def tr_post(L, stud=True):
    """Thorlabs TRxx/M post: Ø12.7 x L, the M6-tapped end at z 0, the M4 setscrew to L + 5."""
    p = _zc(POST["d"] / 2, 0.0, L).cut(_zc(3.05, -1.0, POST["tap"]))
    return p.fuse(_zc(POST["stud_d"] / 2, L, L + POST["stud"])) if stud else p


def swc_half(which):
    """One half of the Thorlabs SWC/M swivel post clamp (measured on 0511-e0w.step), in a frame with the pivot along
    x through the origin and the half's post bore along y at (x = -7.9 for 'A', +7.9 for 'B'; z = -12.6); each half
    15.75 along x and y; its clamp thumbscrew on the side away from the pivot."""
    zp = 9.3                                              # the pivot's height in the STEP's frame
    if which == "A":
        x0, x1, (z0, z1), xb = -SWC["half"], 0.0, SWC["zA"], -SWC["bore_x"]
        knob = _cyl(7.24, (-7.87, 0.0, 12.38 - zp), (0, 0, 1), 25.08 - 12.38)
    else:
        x0, x1, (z0, z1), xb = 0.0, SWC["half"], SWC["zB"], SWC["bore_x"]
        knob = _cyl(7.24, (7.87, 0.0, -8.92 - zp), (0, 0, -1), 21.62 - 8.92)
    h = _box(x0, x1, -SWC["depth"] / 2, SWC["depth"] / 2, z0 - zp, z1 - zp)
    h = h.cut(_cyl(SWC["bore_d"] / 2, (xb, -20.0, -SWC["pivot_to_bore"]), (0, 1, 0), 40.0))
    return h.fuse(knob)


def ap25e6m():
    """Thorlabs AP25E6M: 1/4-20 (Ø6.2 here, 6 long) to M6 (Ø5.9 here, 6.9 long) with a Ø4.3 x 1.6 collar; z = 0 at the
    1/4-20 end, the collar at z 6.0..7.6 (the faces it seats on)."""
    return _fuse([_zc(3.1, 0.0, 6.0), _zc(2.16, 6.0, 7.6), _zc(2.95, 7.6, 14.48)])


def mk20a_foot():
    """MK-20a camera post foot (fab): Ø30 x 6, an M6 tap, bonded to the door or the cube's top plate (z = 0)."""
    return _zc(15.0, 0.0, 6.0).cut(_zc(3.05, 1.0, 7.0))


# --------------------------------------------------------------------------------------------------
# MON2/MON3: MCWHL7 mounted LED, condenser tube, light-port block (MK-21a), LEDD1B
# --------------------------------------------------------------------------------------------------
MCW = dict(d=30.5, sink_l=50.0, cap_d=25.0, cap_z=56.5, board_d=22.0, board_z=58.11, L=60.32, thread_depth=6.0,
           relief_d=9.5, relief_z=(30.25, 39.75), relief_out=34.93, emitter_z=3.8)


def mcwhl7():
    """Thorlabs MCWHL7 mounted LED. Local z = 0 at its front face (SM1 internal thread, 6 deep; the LED emits toward
    -z from z 3.8), the finned heat sink to z 50, the back cap and board to 60.3; the cable's strain relief leaves
    along -y."""
    front = _ztube(MCW["d"] / 2, SM1["thread"] / 2, 0.0, MCW["thread_depth"]).fuse(
        _zc(MCW["d"] / 2, MCW["thread_depth"], 12.0))
    core = _zc(11.5, 12.0, MCW["sink_l"])
    fins = [_zc(MCW["d"] / 2, z, z + 1.6) for z in [12.0 + 3.0 * k for k in range(13)] if z + 1.6 <= MCW["sink_l"]]
    cap = _zc(MCW["cap_d"] / 2, MCW["sink_l"], MCW["cap_z"])
    board = _zc(MCW["board_d"] / 2, MCW["cap_z"], MCW["board_z"])
    pins = _zc(1.5, MCW["board_z"], MCW["L"])
    z0, z1 = MCW["relief_z"]
    relief = _cyl(MCW["relief_d"] / 2, (0.0, -10.0, (z0 + z1) / 2), (0, -1, 0), MCW["relief_out"] - 10.0)
    return _fuse([front, core, *fins, cap, board, pins, relief])


LEDD = dict(base=(-53.0, 40.0, -30.0, 30.0, -6.0, 0.0), body=(-39.0, 39.0, -30.0, 30.0, 0.0, 47.0),
            knob=(-8.0, 0.5, 12.0, 66.5))


def ledd1b():
    """Thorlabs LEDD1B T-Cube LED driver on its base plate (measured on 20947-E0W.step). z = 0 on the base plate's
    underside; the BNC modulation input, the LED output and the 15 V jack on the +x face."""
    b = LEDD
    parts = [_box(*b["base"]), _box(*b["body"])]
    kx, ky, kr, kz = b["knob"]
    parts.append(_zc(kr, 47.0, kz, kx, ky))
    parts.append(_cyl(5.0, (39.0, -2.0, 15.4), (1, 0, 0), 10.3))           # BNC jack to x 49.3
    parts.append(_cyl(6.0, (39.0, 18.0, 13.0), (1, 0, 0), 8.0))            # LED output (4-pin)
    parts.append(_cyl(4.0, (39.0, -18.0, 10.0), (1, 0, 0), 6.0))           # 15 V jack
    return _fuse(parts).translate(V(0, 0, 6.0))


MK21 = dict(w=46.0, plate_t=6.0, boss_r=18.0, bore=22.0, seat=(25.6, 4.1), thread_l=11.5, screws=17.0,
            groove=(28.6, 34.6, 1.3))
LIGHT_CPL_IN = 5.0                     # the SM1T2's length in MK-21a's thread


def mk21a_stations(el_deg):
    """MK-21a's seat floor and end face along the light's axis from the wall's outside face (the axis's crossing)."""
    e = math.radians(el_deg)
    s_w = (MK21["plate_t"] + MK21["seat"][0] / 2 * math.sin(e)) / math.cos(e) + 0.5   # the seat's floor clear of the
    return s_w, s_w + MK21["seat"][1] + MK21["thread_l"]                              # plate's top


def mk21a_light_block(el_deg):
    """MK-21a (new): light-port block, 6061. It sits on the wall's outside face (local z = 0 on that face, +z out, +y
    up the wall): a 46 x 46 x 6 plate, face-sealed by an AS568-026 O-ring round the wall's hole and held by 4 x M3 at
    (+-17, +-17), and a Ø36 boss along the light's axis (out of the wall and up at el_deg, through the origin). In
    the boss: the Ø22 light bore, a Ø25.6 x 4.1 seat (the SM1 thread's minor diameter) for the Ø25.4 x 3 window over
    a 1.0 cover slide, square to the axis, then an SM1 internal thread 11.5 long: a FESH1000 on the window under an
    SM1RR (so the port blocks 1070 nm by itself when the LED is off it), and the LED's SM1T2. Returns (block, window,
    FESH1000 with its SM1RR, s_end, axis): the end face's distance along the axis and the axis's unit vector, local."""
    e = math.radians(el_deg)
    a = (0.0, math.sin(e), math.cos(e))
    w, t = MK21["w"] / 2, MK21["plate_t"]
    rs = MK21["seat"][0] / 2
    s_w, s_end = mk21a_stations(el_deg)
    up = (0.0, 1.0, 0.0)

    def ax_cyl(r, s0, s1):
        return place(_zc(r, s0, s1), (0.0, 0.0, 0.0), a, up)

    plate = _box(-w, w, -w, w, 0.0, t)
    boss = ax_cyl(MK21["boss_r"], -30.0, s_end).cut(_box(-60, 60, -60, 60, -80, 0.0))
    blk = plate.fuse(boss)
    blk = blk.cut(ax_cyl(MK21["bore"] / 2, -40.0, s_end + 1))
    blk = blk.cut(ax_cyl(rs, s_w, s_end + 1))
    blk = blk.cut(ax_cyl(SM1["thread"] / 2, s_w + MK21["seat"][1], s_end + 1))
    gi, go, gd = MK21["groove"]
    blk = blk.cut(_ztube(go / 2, gi / 2, -0.1, gd))
    for sx in (-1, 1):
        for sy in (-1, 1):
            blk = blk.cut(_zc(1.7, -1, t + 1, sx * MK21["screws"], sy * MK21["screws"]))
            blk = blk.cut(_zc(3.0, t - 3.0, t + 40, sx * MK21["screws"], sy * MK21["screws"]))   # c'bores for the heads
    s_f = s_w + MK19["slide"][1] + MK19["win"][1]
    win = ax_cyl(MK19["win"][0] / 2, s_w, s_f)
    filt = place(_fuse([filter_25(s_f, 3.5), sm1rr(s_f + 3.5)]), (0.0, 0.0, 0.0), a, up)
    return blk, win, filt, s_end, a


def light_stack(s0):
    """The raking light along its axis (local z; z = s0 at the MK-21a's end face): an SM1T2 5 deep in the block's
    thread, one of its lock rings against the block's end face and the MCWHL7 threaded on against that ring (4.9 into
    its 6 mm thread; the other ring left off). No condenser: the bare LED's cone fills the field through the Ø22 bore
    (vendor/monitoring/out/optics.json), where the ACL2520U collimated it to a Ø22 beam. Returns ({name: shape}
    local, the LED emitter's z)."""
    rt = SM1T2["ring_t"]
    cpl = sm1t2((LIGHT_CPL_IN,)).translate(V(0, 0, s0 - LIGHT_CPL_IN))
    led = mcwhl7().translate(V(0, 0, s0 + rt))
    return dict(coupler=cpl, led=led), s0 + rt + MCW["emitter_z"]


# --------------------------------------------------------------------------------------------------
# MON4: coaxial photodiode branch (MK-22a plate, SM1L15 with the doublet and the filters, ER2 cage rods, ST1XY-S
# with the pinhole, PDA36A2)
# --------------------------------------------------------------------------------------------------
MK22 = dict(w=60.0, t=8.0, r=3.0, cage=15.0, screws=22.0, rod_in=4.0)


def mk22a_plate():
    """MK-22a coaxial branch plate (fab/parts.py mk22_cage): 60 x 60 x 8 R3, SM1-threaded bore, 4 x Ø6.1 for 30 mm
    cage rods at (+-15, +-15), 4 x M4 counterbored at (+-22, +-22) to the mirror block. z = 0 on the block."""
    p = _rbox(-30, 30, -30, 30, 0.0, MK22["t"], MK22["r"]).cut(_zc(SM1["thread"] / 2, -1, MK22["t"] + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(_zc(3.05, -1, MK22["t"] + 1, sx * 15.0, sy * 15.0))
            p = p.cut(_zc(2.25, -1, MK22["t"] + 1, sx * 22.0, sy * 22.0))
            p = p.cut(_zc(4.0, MK22["t"] - 4.5, MK22["t"] + 1, sx * 22.0, sy * 22.0))
    return p


STXY = dict(w=66.04, plate=(3.56, 65.54), plate_bore=26.4, t_body=17.02, car=(3.76, 19.88), opening=(37.6, 0.7),
            bore=26.29, cage=15.0, mic_r=4.65, mic_x=(6.32, 26.4, 0.27), mic_y=(12.2, 28.5, 0.0))
STXY["t"] = STXY["plate"][0] + STXY["t_body"]               # 20.58


def st1xy_s():
    """Thorlabs ST1XY-S XY translator (drawing 1567-E0W and its STEP), re-framed: local z = 0 on the back plate's outer
    face, the one with the #4 clearance holes on 30 mm centers that mates to the ER rods; the back plate 66.04 x 65.54
    x 3.56 (bore Ø26.4), then the frame 66.04 square to z 20.58 with the Ø37.6 opening 0.7 deep at its front; the
    moving carriage inside it (z 3.76-19.88), SM1-threaded right through (the STEP's two SM1RRs sit at its ends; the
    front one comes out for the coupler). The micrometers out along +x (26.4 past the side, at z 6.3) and +y (28.5 past
    the top, at z 12.2): the STEP's -x and +y, turned with the part so its back plate faces the rods."""
    w = STXY["w"] / 2
    pt, ph = STXY["plate"]
    plate = _box(-w, w, -ph / 2, ph / 2, 0.0, pt).cut(_zc(STXY["plate_bore"] / 2, -1, pt + 1))
    frame = _box(-w, w, -w, w, pt, STXY["t"])
    od, dep = STXY["opening"]
    frame = frame.cut(_zc(od / 2, STXY["t"] - dep, STXY["t"] + 1)).cut(_zc(STXY["bore"] / 2, pt - 1, STXY["t"] + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            plate = plate.cut(_zc(1.4, -1, pt + 1, sx * STXY["cage"], sy * STXY["cage"]))
    zx, lx, yx = STXY["mic_x"]
    zy, ly, xy = STXY["mic_y"]
    mic1 = _cyl(STXY["mic_r"], (w, yx, zx), (1, 0, 0), lx)
    mic2 = _cyl(STXY["mic_r"], (xy, w, zy), (0, 1, 0), ly)
    return _fuse([plate, frame, mic1, mic2])


PDA = dict(x=(-24.77, 25.0), y=(-25.0, 34.32), t=22.48, boss=(26.0, 2.1), sm05=13.6, det=0.8, edge=2.0,
           adapter=(30.48, 7.4), conn_z=13.1, knob_z=13.2, knob=(9.48, 2.71))   # the BNC's and power jack's axes 13.1
#                         behind the boss; the gain knob Ø9.48, 2.71 proud of the side (the STEP's solid 80; the
#                         switch's shaft, solid 127, ends 2.2 out, which the first draw took for the knob)


def pda36a2():
    """Thorlabs PDA36A2 (drawing ttn135069 and its STEP's finite solids), re-framed: local z = 0 on the face of its
    SM1-threaded boss (Ø26 x 2.1 here, SM05 inside), the detector's active area 0.8 behind it on the axis, the housing
    from z 2.1 to 22.48 (49.8 x 59.3, front edges rounded); +y toward the BNC and power connectors on the top face;
    the gain switch on the -x side."""
    x0, x1 = PDA["x"]
    y0, y1 = PDA["y"]
    t = PDA["t"]
    bd, bl = PDA["boss"]
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, t - bl, centered=False).edges("|Z").fillet(3.0)
    try:
        w = w.faces("<Z").edges().fillet(PDA["edge"])
    except Exception:  # noqa: BLE001  (OCC can refuse the second fillet; the edge is cosmetic)
        pass
    h = w.val().translate(V(x0, y0, bl))
    boss = _ztube(bd / 2, PDA["sm05"] / 2, 0.0, bl + 0.5).cut(_zc(PDA["sm05"] / 2, -1, PDA["det"]))
    zc = PDA["conn_z"]
    bnc = _cyl(4.8, (7.6, y1, zc), (0, 1, 0), 11.6).fuse(_cyl(6.25, (7.6, y1 + 5.0, zc), (0, 1, 0), 2.0))
    pwr = _cyl(5.7, (-8.1, y1, zc), (0, 1, 0), 8.5)
    knob = _cyl(PDA["knob"][0] / 2, (x0, -11.4, PDA["knob_z"]), (-1, 0, 0), PDA["knob"][1])
    die = _box(-1.8, 1.8, -1.8, 1.8, PDA["det"], PDA["det"] + 0.5)
    return _fuse([h, boss, bnc, pwr, knob, die])


def pda_adapter():
    """The SM1 adapter that comes with the PDA36A2 (dashed on its drawing): Ø30.48, internally SM1-threaded, screwed
    onto the boss up to the housing's face, so it reaches 5.3 past the boss: z -5.3..2.1 in pda36a2()'s frame."""
    od, L = PDA["adapter"]
    bl = PDA["boss"][1]
    return _ztube(od / 2, SM1["thread"] / 2, bl - L, bl)


MON4_GAP = 6.0          # the SM1T2's two lock rings (2.79 each) between the carriage's face and the PDA's adapter
MON4_ROD = 45.0         # ER2 rods cut to 45 (the cut end in MK-22a's set-screw holes): the PDA36A2 then clears the
#                         gantry's -x diagonal brace by 3 mm (it reached 2.8 into it on full-length ER2s)


def photodiode_branch():
    """MON4's branch along local +z from the mirror block's back face (z = 0), +y up. Returns ({name: shape} local,
    stations). MK-22a on the block (z 0..8); an SM1L15 screwed into it holding, on SM1RRs, the FESH1000 (the laser
    block: OD > 5 at 1070 nm) and the FBH700-40 in the collimated return, then the AC254-050-B; four ER2 rods 4 mm into
    MK-22a's holes (ER2s cut to 45) carry the ST1XY-S by its back plate. The PDA36A2 carries the P500K in its own SM1 adapter, foil side
    toward the light and pressed onto its boss by an SM1T2 whose other end screws 3.9 mm into the ST1XY-S's carriage.
    The detector is 2.69 behind the foil, so even an f/2 cone leaves at most a Ø1.9 spot on the 3.6 mm die. The rods
    set the pinhole's distance; the doublet sits where its back focal length (46.6) puts the focus on the foil."""
    out = {}
    out["plate"] = mk22a_plate()
    zt0 = MK22["t"]
    L15 = SM1L["SM1L15"]
    out["tube"] = sm1_tube(L15, "start").translate(V(0, 0, zt0))
    rod0 = MK22["t"] - MK22["rod_in"]
    z_st = rod0 + MON4_ROD                                    # the ST1XY-S's back plate
    z_cf = z_st + STXY["car"][1]                              # the carriage's front face
    z_ad = z_cf + MON4_GAP                                    # the PDA adapter's front face
    z_boss = z_ad + PDA["adapter"][1] - PDA["boss"][1]        # the PDA's boss face, 5.3 into the adapter
    z_p5 = z_boss - P5K["t"]                                  # the P500K's recessed face, toward the light
    z_foil = z_p5 + P5K["foil"]
    z_det = z_boss + PDA["det"]
    z_cpl = z_p5 - SM1T2["L"]                                 # the SM1T2's end pressing on the P500K
    z_bv = z_foil - 46.6
    z_d = z_bv - 9.3
    optics = [sm1rr(z_d - SM1["ring_t"]), ac254(z_d), sm1rr(z_bv)]
    z = z_d - SM1["ring_t"]
    for th in (3.5, 3.5):                                     # FBH700-40, then FESH1000 nearer the block
        z -= th
        optics.append(filter_25(z, th))
        z -= SM1["ring_t"]
        optics.append(sm1rr(z))
    out["optics"] = _comp(optics)
    out["translator"] = st1xy_s().translate(V(0, 0, z_st))
    out["pinhole"] = p500k(z_p5)
    rings = (z_cf - z_cpl, z_ad - SM1T2["ring_t"] - z_cpl)    # one lock ring on the carriage, one on the adapter
    out["coupler"] = sm1t2(rings).translate(V(0, 0, z_cpl))
    out["rods"] = _comp([er_rod(MON4_ROD).translate(V(sx * 15.0, sy * 15.0, rod0)) for sx in (-1, 1) for sy in (-1, 1)])
    out["adapter"] = pda_adapter().translate(V(0, 0, z_boss))
    out["detector"] = pda36a2().translate(V(0, 0, z_boss))
    st = dict(z_tube=(zt0, zt0 + L15), z_filters_start=z, z_doublet=(z_d, z_bv), z_translator=z_st,
              z_carriage_face=z_cf, z_coupler=(z_cpl, z_cpl + SM1T2["L"]), z_coupler_in_carriage=z_cf - z_cpl,
              z_pinhole=z_foil, z_detector=z_det, foil_to_detector=z_det - z_foil, z_end=z_boss + PDA["t"])
    assert z >= zt0 and z_bv + SM1["ring_t"] <= zt0 + L15, "the optics must fit in the SM1L15"
    assert zt0 + L15 < z_st, "the SM1L15 must end before the ST1XY-S"
    assert z_cf - z_cpl >= 3.0, "the SM1T2 needs a few turns in the carriage"
    return out, st


# --------------------------------------------------------------------------------------------------
# MON5 acoustic emission, MON8 PicoScope
# --------------------------------------------------------------------------------------------------
AE = dict(d=28.7, h=31.2, bnc_z=21.0, face_t=1.0)
# The AE cable, drawn as a Pomona BNC-C (RG58C/U with BNC plugs; data sheet D1094963 rev 101): the plug Ø14.4 x 27.9
# max, the cable 0.195 in. OD, 80 C max. Mated, the plug's sleeve covers the jack's front 8 (ours); its route is ours.
RG58 = dict(od=0.195 * IN, plug=(14.4, 27.9), over=8.0)


def ae_r15i():
    """MISTRAS R15I-AST: Ø28.7 x 31.2 (1.13 x 1.23 in.), ceramic face at z = 0, a side BNC along +x at z 21 with the
    cable's mated plug (RG58: Ø14.4, to 30.9 out from the case's side)."""
    case = _zc(AE["d"] / 2, AE["face_t"], AE["h"]).fuse(_zc(AE["d"] / 2 - 1.0, 0.0, AE["face_t"]))
    jack = _cyl(5.0, (AE["d"] / 2 - 1.0, 0.0, AE["bnc_z"]), (1, 0, 0), 12.0)
    pd, pl = RG58["plug"]
    plug = _cyl(pd / 2, (AE["d"] / 2 + 11.0 - RG58["over"], 0.0, AE["bnc_z"]), (1, 0, 0), pl)
    return _fuse([case, jack, plug])


def ae_hold_down(y_top):
    """The AE sensor's hold-down (part of MON5, made): a 2 mm 6061 bracket, 10 wide. Local frame: z = 0 on the block's
    AE face, the sensor's axis along +z at the origin, +y up; y_top = the block's top face above the sensor's axis. A
    tab flat on the AE face above the sensor (one M3 into a tap to add to MK-15's +x face), a leg out over the sensor
    0.5 below the block's top face, and a leg down over the sensor's back with a nylon M4 thumbscrew pressing it. Nothing
    sits on the block's top face, which comes within 3 mm of the rod gland plate at the top of the stroke."""
    hb = AE["h"] + 1.0
    w = 5.0
    y0 = AE["d"] / 2 + 0.5                                # the tab's foot, 0.5 over the sensor
    y1 = y_top - 0.5                                      # the bracket's top, 0.5 under the block's top face
    tab = _box(-w, w, y0, y1, 0.0, 2.0)
    out = _box(-w, w, y1 - 2.0, y1, 0.0, hb + 2.0)
    down = _box(-w, w, -6.0, y1, hb, hb + 2.0)
    screw = _zc(2.0, AE["h"], hb + 8.0)
    m3 = _zc(2.75, 2.0, 4.6, 0.0, y0 + 3.2)               # the M3's head on the tab
    return _fuse([tab, out, down, screw, m3])


# PicoScope 4824A (MON8), rebuilt for #363 (fidelity wave 2, child 7) from Pico's own figures (fit/picoscope_4824a.py
# measures them; out/fit_picoscope_4824a.json has every number with its uncertainty):
#  - the user's guide ps4000a.en-9, p. 17: to-scale orthographic drawings of the front and rear panels, 3,671 px
#    across the 190 mm width (both end frames trace to the same outline);
#  - the data sheet, p. 24: 190 x 170 x 40 mm "including connectors"; p. 2: BNCs "a minimum 20 mm" apart;
#  - Batronix's top-front photo, its camera solved from features the drawing places: the depths along y.
# Local frame: x across (channel A at -x), y from front to back (the inputs at -y), z up from the feet's soles.
PICO = dict(
    D=147.62,                    # frame face to frame face (fit 147.62 +- 0.67, Pico's 170 over the connectors a prior)
    Lb=17.13,                    # each end frame's depth (fit 17.13 +- 0.18; +-0.4 for its rounded back edge)
    top=37.03, H=38.79,          # the frames' top bars and the corner pads' crests (drawing: 37.14, 38.74 +- 0.11)
    z_top=33.43,                 # the blue top's surface (fit 33.43 +- 0.20)
    body=dict(hw=90.5, z0=4.0, r=3.0),   # the case between the frames: half-width, bottom, the top's long edges (photos)
    opening=(88.8, 9.15, 30.63, 2.0),    # the frames' openings: half-width, z0, z1, corner radius (drawing)
    panel=1.29,                  # the panels behind the frames' faces (fit 1.29 +- 0.27)
    bnc=dict(pitch=20.026, z=20.54, d=9.43, out=11.09, flange=(12.0, 1.5), lug=(1.5, 1.2, 2.5)),   # out: fit 11.09 +- 0.17
    grooves=dict(pitch=10.0, w=4.8, depth=0.8, long=(32.0, 115.8), top=(89.4, 115.8), bot=(32.0, 59.0)),
    pads=((-76.65, -58.33), (-56.78, -38.46), (-37.11, -18.79), (-17.34, 0.98), (2.43, 20.75), (22.15, 40.47),
          (42.03, 60.35), (61.64, 79.96)),          # the colored channel labels A-H, x extents (drawing)
    pad_z=(13.79, 30.48), led=(0.0, 16.22, 2.91),
    feet=dict(x=71.05, d=11.7, h=3.44),
    bumper=dict(x0=77.5, front=11.5, rear=9.5),   # the frames' corners (|x| > x0, the outline's full height) stand
    #   proud of the faces: 11.5 (10.5-12.0) at the front, 9.5 (8.0-12.5) at the rear, fitted to the photo's silhouette
    #   (fit/picoscope_4824a.py, bumpers()); over them 168.6, the front ones 0.4 past the BNCs' tips
    gen=(70.0, 20.71), m4=(0.0, 19.29, 8.7, 8.5, 2.0, 3.0), usb=(-22.77, 21.79, 12.2, 13.5, 11.6, 12.5, 9.0),
)
# The end frames' outline (both ends, drawing), (x, z) pairs for the left half, the right mirrored: the side, its bar
# at x -93.3 between two pads (-94.66 at z 9.5-10, -94.97 at z 29); the top corner from the side over the top pad
# (crest 38.79 at x -84) to the top bar (37.03); the bottom corner under the bottom pad (1.37 at x -86) to the bottom
# bar (3.44).
PICO_SIDE = ((-94.30, 8.0), (-94.46, 8.5), (-94.56, 9.0), (-94.66, 9.5), (-94.66, 10.0), (-94.51, 10.5), (-94.15, 11.0),
             (-93.58, 11.5), (-93.27, 12.0), (-93.27, 17.0), (-93.32, 20.0), (-93.37, 22.5), (-93.47, 25.0),
             (-93.47, 26.5), (-93.78, 27.0), (-94.35, 27.5), (-94.72, 28.0), (-94.92, 28.5), (-94.97, 29.0),
             (-94.92, 29.5), (-94.80, 30.0), (-94.64, 30.5), (-94.50, 31.0))
PICO_TOP = ((-94.0, 32.01), (-93.5, 32.74), (-93.0, 33.41), (-92.5, 34.03),
            (-92.0, 34.50), (-91.5, 34.96), (-91.0, 35.38), (-90.5, 35.69), (-90.0, 36.00), (-89.5, 36.26),
            (-89.0, 36.51), (-88.5, 36.83), (-88.0, 37.14), (-87.5, 37.39), (-87.0, 37.70), (-86.5, 37.96),
            (-86.0, 38.17), (-85.5, 38.38), (-85.0, 38.58), (-84.5, 38.69), (-84.0, 38.79), (-83.5, 38.79),
            (-83.0, 38.69), (-82.5, 38.33), (-82.0, 37.76), (-81.5, 37.34), (-81.0, 37.08), (-80.5, 37.03))
PICO_BOT = ((-94.0, 7.22), (-93.5, 6.39), (-93.0, 5.62), (-92.5, 4.94), (-92.0, 4.48),
            (-91.5, 3.96), (-91.0, 3.55), (-90.5, 3.18), (-90.0, 2.82), (-89.5, 2.51), (-89.0, 2.25), (-88.5, 2.04),
            (-88.0, 1.79), (-87.5, 1.63), (-87.0, 1.48), (-86.5, 1.42), (-86.0, 1.37), (-85.5, 1.42), (-85.0, 1.58),
            (-84.5, 1.79), (-84.0, 2.04), (-83.5, 2.25), (-83.0, 2.46), (-82.5, 2.72), (-82.0, 3.23), (-81.0, 3.29),
            (-80.0, 3.34), (-79.0, 3.39), (-77.5, 3.44))


def _xz_prism(pts, y0, y1):
    """A prism of the closed (x, z) polygon pts from y0 to y1."""
    w = cq.Wire.makePolygon([V(x, y0, z) for x, z in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), V(0.0, y1 - y0, 0.0))


def pico_outline():
    """The end frames' outline in (x, z), closed: the left half from the bottom bar round the side to the top bar,
    then the right half mirrored back down."""
    left = list(reversed(PICO_BOT)) + list(PICO_SIDE) + list(PICO_TOP)
    return left + [(-x, z) for x, z in reversed(left)]


def _xz_rrect(hw, z0, z1, r, n=4):
    """A rectangle |x| <= hw, z0..z1 with its corners rounded r, as (x, z) points."""
    pts = []
    for cx, cz, a0 in ((hw - r, z1 - r, 0), (-hw + r, z1 - r, 90), (-hw + r, z0 + r, 180), (hw - r, z0 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * j / n)), cz + r * math.sin(math.radians(a0 + 90 * j / n)))
                for j in range(n + 1)]
    return pts


def _stadium_z(x, y0, y1, w, z0, z1):
    """A slot along y (x across), rounded ends, from y0 to y1 overall, z0..z1."""
    r = w / 2
    s = [_box(x - r, x + r, y0 + r, y1 - r, z0, z1), _zc(r, z0, z1, x, y0 + r), _zc(r, z0, z1, x, y1 - r)]
    return _fuse(s)


def _bnc_jack(face_y, x, z, out_dir):
    """A BNC jack on a panel at y = face_y, its rim PICO['bnc']['out'] past the frame's face, along out_dir (-1 front,
    +1 rear): the flange on the panel, the Ø9.55 barrel, two bayonet lugs at the top and bottom, the rim's recess."""
    b = PICO["bnc"]
    L = PICO["panel"] + b["out"]
    fd, ft = b["flange"]
    d = (0.0, float(out_dir), 0.0)
    parts = [_cyl(fd / 2, (x, face_y, z), d, ft), _cyl(b["d"] / 2, (x, face_y, z), d, L)]
    lr, lh, lz = b["lug"]
    for sz in (1, -1):
        parts.append(_cyl(lr / 2, (x, face_y + out_dir * (L - lz), z + sz * (b["d"] / 2 - 0.5)), (0.0, 0.0, sz), lh + 0.5))
    jack = _fuse(parts)
    return jack.cut(_cyl(3.75, (x, face_y + out_dir * (L - 1.0), z), d, 2.0))      # the insulator's recess


def picoscope_4824a(bumpers=True):
    """PicoScope 4824A in its local frame (see PICO): two gray end frames (the drawing's outline, Lb deep) around the
    blue case, whose top carries 15 grooves on a 10 mm pitch; the frames' corner bumpers standing proud of their faces
    (bumpers=False leaves them out, for the fit); the front panel 1.29 behind the front frame's face with eight BNCs
    (20.03 apart, rims 11.09 past the face), their colored labels and the LED; the rear panel with the generator's
    BNC, the M4 earth terminal and the USB 3.0 type-B port; four feet. Over the connectors 147.62 + 2 x 11.09 = 169.8,
    over the bumpers 168.6 (Pico: 170)."""
    D, Lb, pn = PICO["D"], PICO["Lb"], PICO["panel"]
    yf, yr = -D / 2, D / 2
    ol = pico_outline()
    ox, oz0, oz1, orr = PICO["opening"]
    shapes = []
    for y0 in (yf, yr - Lb):                                  # the two end frames, their openings cut pn deep
        fr = _xz_prism(ol, y0, y0 + Lb)
        cut_y0, cut_y1 = (yf - 1.0, yf + pn) if y0 == yf else (yr - pn, yr + 1.0)
        shapes.append(fr.cut(_xz_prism(_xz_rrect(ox, oz0, oz1, orr), cut_y0, cut_y1)))
    if bumpers:                                               # the corners proud of the faces (both sides of each)
        bp = PICO["bumper"]
        for y0, y1 in ((yf - bp["front"], yf + 0.5), (yr - 0.5, yr + bp["rear"])):
            mid = _box(-bp["x0"], bp["x0"], y0 - 1.0, y1 + 1.0, -1.0, PICO["H"] + 1.0)
            shapes.append(_xz_prism(ol, y0, y1).cut(mid))
    bd = PICO["body"]
    hw, r, zt = bd["hw"], bd["r"], PICO["z_top"]
    prof = [(-hw, bd["z0"]), (hw, bd["z0"]), (hw, zt - r)]
    prof += [(hw - r + r * math.cos(math.radians(a)), zt - r + r * math.sin(math.radians(a))) for a in range(15, 91, 15)]
    prof += [(-hw + r - r * math.cos(math.radians(a)), zt - r + r * math.sin(math.radians(a))) for a in range(90, -1, -15)]
    body = _xz_prism(prof, yf + Lb - 1.0, yr - Lb + 1.0)
    g = PICO["grooves"]
    slots = []
    for k in range(15):
        x = (k - 7) * g["pitch"]
        spans = (g["long"],) if (k < 4 or k > 10) else (g["top"], g["bot"])
        for a, b in spans:
            slots.append(_stadium_z(x, yf + a, yf + b, g["w"], zt - g["depth"], zt + 1.0))
    body = body.cut(_comp(slots))
    shapes.append(body)
    fp, rp = yf + pn, yr - pn                                  # the panels' planes
    b = PICO["bnc"]
    for i in range(8):
        shapes.append(_bnc_jack(fp, (i - 3.5) * b["pitch"], b["z"], -1))
    z0, z1 = PICO["pad_z"]
    for x0, x1 in PICO["pads"]:                                # the channel labels, 0.3 proud of the panel
        shapes.append(_box(x0, x1, fp - 0.3, fp, z0, min(z1, oz1 - 0.05)))
    lx, lz, ld = PICO["led"]
    shapes.append(_cyl(ld / 2, (lx, fp, lz), (0, -1, 0), 0.3))
    gx, gz = PICO["gen"]
    shapes.append(_bnc_jack(rp, gx, gz, 1))
    mx, mz, hd, sq, sh, hh = PICO["m4"]
    shapes += [_box(mx - sq / 2, mx + sq / 2, rp, rp + sh, mz - sq / 2, mz + sq / 2),
               _cyl(hd / 2, (mx, rp + sh, mz), (0, 1, 0), hh)]
    ux, uz, uw, uh, iw, ih, idp = PICO["usb"]
    shapes.append(_box(ux - uw / 2, ux + uw / 2, rp, rp + 0.3, uz - uh / 2, uz + uh / 2))     # the shell's lip
    ft = PICO["feet"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            shapes.append(_zc(ft["d"] / 2, 0.0, ft["h"] + 0.5, sx * ft["x"], sy * (D / 2 - Lb / 2)))
    s = _fuse(shapes)
    return s.cut(_box(ux - iw / 2, ux + iw / 2, rp - idp, rp + 1.0, uz - ih / 2, uz + ih / 2))   # the port's opening


def pico_usb_port():
    """Where a USB 3.0 type-B plug goes in (local frame): the opening's center on the rear panel's plane, and +y."""
    ux, uz = PICO["usb"][:2]
    return (ux, PICO["D"] / 2 - PICO["panel"], uz), (0.0, 1.0, 0.0)


# MON8b (#363 integration): the PicoScope's USB 3.0 cable, L-com CA3A-90UB-1M (a straight type A plug, an up-angle
# type B plug). L-com's drawing CA3A-90UB rev A gives: each plug's nose 11.75 (0.463 in.) min out of its hood; the B
# plug 27.5 (1.08 in.) over its nose and hood along the mating axis, so its hood is 15.75 deep; the cable Ø5.5 (0.217
# in.) nominal, minimum bend radius 55 (2.17 in.). The hoods' widths and heights and the strain reliefs are not
# dimensioned: est. from the drawing's proportions. The port is 22.5 from the Dell tower's bezel, too close for a
# straight B plug (about 35 before its cable can bend); the up-angle hood's back clears the bezel by 3.8. The B nose is
# drawn 11.0 x 10.4, inside child 7's 11.6 x 12.5 opening, seated 8.8 of its 9.0 depth (the receptacle is ours).
USB3 = dict(od=5.5, R=55.0, nose=11.75, mate=27.5, seat=8.8,
            b_nose=(11.0, 10.4), b_hood=(17.0, 8.0, 20.0), b_relief=(9.0, 6.5, 14.0),     # hood: width, below, above
            a_hood=(8.5, 16.0, 30.0), a_relief=(7.5, 6.5, 12.0), a_gap=0.5)
# the Dell tower's front USB 5 Gbps port, in ft_model's frame less the bench's z: ft_electrical.PC_X0/PC_Y0 plus
# dell_tower.FRONT_PORTS['front_usb_5g'] (standing on end, 6.5 x 13.6); checked against the built tower in the checks
PC_FRONT_USB = (470.0 + (124.32 + 130.82) / 2, -30.0, (216.16 + 229.80) / 2)


def usb_b_up_plug():
    """The CA3A-90UB's up-angle B plug in the PicoScope's frame: its nose in the rear USB port, the hood behind the
    rear frame's face, the strain relief and the cable leaving up (+z). Returns (shape, where the relief ends)."""
    (ux, rp, uz), _ = pico_usb_port()
    nw, nh = USB3["b_nose"]
    y0 = rp - USB3["seat"]
    y1 = y0 + USB3["nose"]
    y2 = y0 + USB3["mate"]
    hw, hb, ha = USB3["b_hood"]
    nose = _box(ux - nw / 2, ux + nw / 2, y0, y1, uz - nh / 2, uz + nh / 2)
    hood = _rbox(ux - hw / 2, ux + hw / 2, y1, y2, uz - hb, uz + ha, 2.0)
    yc = (y1 + y2) / 2
    d0, d1, L = USB3["b_relief"]
    relief = cq.Solid.makeCone(d0 / 2, d1 / 2, L, V(ux, yc, uz + ha), V(0, 0, 1))
    return _fuse([nose, hood, relief]), (ux, yc, uz + ha + L)


def usb_a_plug(port):
    """The CA3A-90UB's straight A plug in a port standing on end (its 12 mm side vertical) on a face toward -y, in
    ft_model's frame: the hood 0.5 in front of the face (the shell inside the receptacle isn't drawn), the relief,
    the cable leaving -y. Returns (shape, where the relief ends)."""
    x, y, z = port
    w, h, L = USB3["a_hood"]
    y0 = y - USB3["a_gap"]
    hood = _rbox(x - w / 2, x + w / 2, y0 - L, y0, z - h / 2, z + h / 2, 2.0)
    d0, d1, Lr = USB3["a_relief"]
    relief = cq.Solid.makeCone(d0 / 2, d1 / 2, Lr, V(x, y0 - L, z), V(0, -1, 0))
    return _fuse([hood, relief]), (x, y0 - L - Lr, z)


def usb_cable_parts(px, py, zb):
    """MON8b in ft_model's frame, the PicoScope at (px, py, zb): the up-angle B plug, the A plug in the tower's front
    USB 5 Gbps port, and the cable between them at R 55: up 279 from the B plug in the 22 mm between the scope and the
    tower, over the closed-loop box to 132 in front of the port, down, and back into the A plug. Returns (rows, info)."""
    bp, b_end = usb_b_up_plug()
    b_end = (b_end[0] + px, b_end[1] + py, b_end[2] + zb)
    ax, ay, az = PC_FRONT_USB
    ap, a_end = usb_a_plug((ax, ay, az + zb))
    R = USB3["R"]
    zt = a_end[2] + 2 * R + 1.6                       # the high leg: the drop to the A plug holds its two bends
    y3 = a_end[1] - R - 5.0
    pts = [b_end, (b_end[0], b_end[1], zt), (a_end[0], y3, zt), (a_end[0], y3, a_end[2]), a_end]
    cab, info = lead_path(pts, [R] * 3, USB3["od"] / 2)
    plugs = _comp([bp.translate(V(px, py, zb)), ap])
    hood_b = USB3["mate"] - USB3["nose"]
    total = info["length_mm"] + (hood_b + USB3["b_hood"][2] + USB3["b_relief"][2]) + \
        (USB3["nose"] + USB3["a_hood"][2] + USB3["a_relief"][2])
    info.update(total_with_plugs_mm=round(total, 1), bought_mm=1000.0)
    return [("PicoScope USB 3.0 cable's plugs: L-com CA3A-90UB-1M, up-angle B in the scope, straight A in the "
             "tower's front 5 Gbps port (MON8b)", plugs, "black", "MON8b", 1.0),
            ("PicoScope USB 3.0 cable, Ø5.5 at R 55 (L-com CA3A-90UB-1M; MON8b)", cab, "cable", "MON8b", 1.0)], info


# MON10's shelf (#363 integration): the box's base (183.4 x 115.4) is wider than the 113.4 between the scope's end
# frames, so it bore on about 1 mm of each. The shelf is a 1.6 mm (0.063 in.) 5052-H32 sheet, laser cut and bent:
# a plate over the whole scope resting on the four corner pads' crests (z 38.79), and a 7.3 mm flange down over each
# end frame's top bar, between its corner bumpers (1.5 clear of each), which locate it both ways; the rear flange is
# notched round the USB plug. The box sits on the plate, two M4 flat heads up through it into the box's floor (not
# drawn). Ours; local frame as PICO.
SHELF = dict(t=1.6, gap=0.3, half_x=94.0, flange_x=76.0, flange_z=31.5, notch=10.5)


def mon10_shelf():
    """The shelf in the PicoScope's frame (see SHELF)."""
    t, g = SHELF["t"], SHELF["gap"]
    H, D = PICO["H"], PICO["D"]
    yo = D / 2 + g + t
    plate = _box(-SHELF["half_x"], SHELF["half_x"], -yo, yo, H, H + t)
    fx, fz = SHELF["flange_x"], SHELF["flange_z"]
    fl = [_box(-fx, fx, -yo, -yo + t, fz, H + 0.01), _box(-fx, fx, yo - t, yo, fz, H + 0.01)]
    ux = PICO["usb"][0]
    notch = _box(ux - SHELF["notch"], ux + SHELF["notch"], D / 2 + 1.0, yo + 1.0, fz - 1.0, H + t + 1.0)
    fl[1] = fl[1].cut(notch)                              # the rear flange and the plate's edge, round the USB hood
    return _fuse([plate.cut(notch)] + fl)


# --------------------------------------------------------------------------------------------------
# MON6 thermocouples (issue 353): the box-air probe's bulkhead union and the two surface patches
# --------------------------------------------------------------------------------------------------
# Swagelok SS-100-61BT: the 1/16 in. bulkhead union (Swagelok MS-01-140 rev AJ, p. 16: A 1.24 in. over the nuts
# finger-tight, D 0.34, both hexes 5/16 in. across flats, panel hole 13/64 in., panel 0.06-0.12 in.), bored through
# for the probe (the BT suffix of its ordering-number table, p. 70; the 1/16 in. sheath then passes both nuts and is
# gripped by both ferrule sets). Along A, the nut, hex and shank lengths are scaled from the catalog's figure.
SWG = dict(A=1.24 * IN, F=5 / 16 * IN, hole=13 / 64 * IN, panel=(0.06 * IN, 0.12 * IN), bore=1 / 16 * IN + 0.05,
           shank_d=4.8, split=dict(nut=0.268, neck=0.048, hex=0.099, shank=0.316, locknut=0.094))


def swagelok_100_61bt(panel_t):
    """The bulkhead union in a panel panel_t thick: z = 0 on the face its body hex bears on, +z away from the panel on
    that side; the panel at z -panel_t..0 with the locknut on its other face. Bored through for the 1/16 in. probe."""
    lo, hi = SWG["panel"]
    assert lo - 0.01 <= panel_t <= hi + 0.01, f"a {panel_t:.2f} panel is outside the union's {lo:.2f}-{hi:.2f}"
    sp = {k: v * SWG["A"] for k, v in SWG["split"].items()}
    hx, nk, nt, sh, ln = sp["hex"], sp["neck"], sp["nut"], sp["shank"], sp["locknut"]
    F = SWG["F"]
    body = _fuse([_hex(F, 0.0, hx), _zc(SWG["shank_d"] / 2, hx, hx + nk), _hex(F, hx + nk, hx + nk + nt),
                  _zc(SWG["shank_d"] / 2, -sh, 0.0), _hex(F, -panel_t - ln, -panel_t), _hex(F, -sh - nt, -sh)])
    return body.cut(_zc(SWG["bore"] / 2, -sh - nt - 1.0, hx + nk + nt + 1.0))


def box_air_parts(O, inward, panel_t, inside=60.0, outside=20.0):
    """MON6's box-air probe: O on the box wall's inner face, `inward` into the box. The union's body hex is inside (13
    in from the wall, against 16.5 for its locknut side), the locknut outside. The probe runs `inside` into the box and
    `outside` past the outer nut (its lead and plug are routed by hand)."""
    u = _unit(inward)
    xd = (1.0, 0.0, 0.0) if abs(u[0]) < 0.9 else (0.0, 1.0, 0.0)
    f = place_xz(swagelok_100_61bt(panel_t), O, xd, u)
    z_far = (SWG["split"]["shank"] + SWG["split"]["nut"]) * SWG["A"]
    probe = place_xz(_zc(1 / 32 * IN, -(z_far + outside), inside), O, xd, u)
    return [("Box-air thermocouple, 1/16 in. sheathed type K probe (MON6)", probe, "ss", "MON6", 1.0),
            ("Box-air probe's bulkhead union: Swagelok SS-100-61BT, bored through (MON6)", f, "ss_dark", "MON6", 1.0)]


# Labfacility XE-3450-001 (type K, IEC colors), rebuilt for #363 (fidelity wave 2, child 7). Labfacility's data sheet
# TC-57 (Jan-24, as DigiKey serves it for this order code) dimensions the molded patch: "Length 40mm x Width 13mm x
# Height 5mm", on a self-adhesive aluminum foil backing, the lead PFA-insulated 1/0.2 mm twin-twist, 1 m. Its photo
# (fit/xe3450.py, scaled from the 40) places the oval dome, 19.5 x 7.9, from 20.2 to 39.7 along the length, and the
# lead's black sleeve, Ø3.1 x 11.5, leaving that end on the center line. The lead: RS's data sheet for the same 1/0.2
# PFA twin-twist (type K), 1.0 mm overall. The plug: Labfacility's miniature in-line plug IM-K-M (FAR007/0313):
# 20.15 x 16.60 x 8.00, flat pins 7.90 apart, about 10 out (scaled). Labfacility's product page sells the same order
# code as "30 x 15mm" with that plug (its photo shows a tapered tent molding): measure the patch on arrival.
# The pad's corners are rounded as the photo's outline fits best (fit/xe3450.py: 3.5 at the tab's end, 3.25-3.75, and
# 3.0 at the sleeve's, 3.0-3.25; IoU 0.946 square, 0.960 rounded); the dome's, 2.5 at both ends, are read by eye (+-1).
PATCH = dict(L=40.0, W=13.0, H=5.0, pad=2.0, foil=0.1, dome=(19.5, 7.9), dome_x=(20.2, 39.7), sleeve=(3.1, 11.5),
             lead=1.0, sleeve_h=2.6, corner=(3.5, 3.0), dome_r=2.5)
PLUG = dict(L=20.15, W=16.60, T=8.00, pin_pitch=7.90, pin=(10.1, 3.2, 0.9), cable_r=1.6)


def _sector(r0, r1, a0, a1, z0, z1):
    """A ring sector about local z: radii r0..r1, angles a0..a1 (radians, from +x toward +y), z0..z1."""
    ring = _ztube(r1, r0, z0, z1)
    d = 4.0 * r1
    keep = cq.Solid.makeBox(d, d, z1 - z0 + 2.0, V(0.0, -d / 2, z0 - 1.0))
    hi = keep.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(a1) + 90.0)      # removes angles beyond a1
    lo = keep.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(a0) - 90.0)      # removes angles below a0
    return ring.cut(hi).cut(lo)


def _round_corners(sol, r0, r1, z_abs, ends):
    """Rounds a ring sector's corners as seen from outside (radii r0..r1, z within +-z_abs): at each end face,
    ends = ((angle, +1 if the sector lies above that angle else -1, radius), ...), cuts away what lies outside a
    quarter circle in the face's tangent plane. Cut rather than filleted: OCC's fillet fails on the 0.1 foil."""
    for ang, into, rc in ends:
        if rc <= 0.0:
            continue
        for top in (1, -1):
            # local frame: x along the tangent (-x into the sector before the mirror below), y radial, z up
            box = cq.Solid.makeBox(rc + 1.0, r1 - r0 + 4.0, rc + 1.0, V(-1.0, r0 - 2.0, z_abs - rc))
            cut = box.cut(cq.Solid.makeCylinder(rc, r1 - r0 + 6.0, V(rc, r0 - 3.0, z_abs - rc), V(0, 1, 0)))
            if top < 0:
                cut = cut.mirror("XY")
            if into > 0:
                cut = cut.mirror("YZ")
            sol = sol.cut(cut.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(ang) - 90.0))
    return sol


def patch_tc(r):
    """The patch on a cylinder of radius r about local z: its 40 around (centered on +x, the dome's end toward +angle),
    its 13 along z centered on z = 0. The foil 0.1, the pad 2.0, the dome to the 5.0 overall; the pad's corners and the
    dome's rounded in plan (PATCH["corner"], PATCH["dome_r"]), their edges square in section. Returns (patch, sleeve
    end, lead direction) in the local frame."""
    L, W, H, pad, foil = PATCH["L"], PATCH["W"], PATCH["H"], PATCH["pad"], PATCH["foil"]
    dl, dw = PATCH["dome"]
    d0, d1 = PATCH["dome_x"]
    c0, c1 = PATCH["corner"]
    a = lambda s: (s - L / 2) / r                                         # arc length from the patch's start -> angle
    pad_ends = ((a(0.0), 1, c0), (a(L), -1, c1))
    ae = min(d1, L - 0.2)
    parts = [_round_corners(_sector(r, r + foil, a(0.0), a(L), -W / 2, W / 2), r, r + foil, W / 2, pad_ends),
             _round_corners(_sector(r + foil - 0.01, r + foil + pad, a(0.0), a(L), -W / 2, W / 2), r + foil - 0.01,
                            r + foil + pad, W / 2, pad_ends),
             _round_corners(_sector(r + foil + pad - 0.01, r + H, a(d0), a(ae), -dw / 2, dw / 2), r + foil + pad - 0.01,
                            r + H, dw / 2, ((a(d0), 1, PATCH["dome_r"]), (a(ae), -1, PATCH["dome_r"])))]
    sd, sl = PATCH["sleeve"]
    ae = a(L - 1.0)                                                       # the sleeve starts 1 inside the dome's end
    rr = r + foil + PATCH["sleeve_h"]
    p0 = (rr * math.cos(ae), rr * math.sin(ae), 0.0)
    t = (-math.sin(ae), math.cos(ae), 0.0)
    parts.append(_cyl(sd / 2, p0, t, sl + 1.0))
    end = tuple(p + (sl + 1.0) * u for p, u in zip(p0, t))
    return _fuse(parts), end, t


def patch_on(axis_pt, axis, toward, r):
    """A patch wrapped on a cylinder of radius r (axis through axis_pt along `axis`), centered on the side `toward`.
    Returns (shape, sleeve end, the lead's direction there) in the model's frame."""
    sh, end, t = patch_tc(r)
    xd, zd = _unit(toward), _unit(axis)
    yd = _cross(zd, xd)
    to_w = lambda p: tuple(o + p[0] * a + p[1] * b + p[2] * c for o, a, b, c in zip(axis_pt, xd, yd, zd))
    to_d = lambda v: tuple(v[0] * a + v[1] * b + v[2] * c for a, b, c in zip(xd, yd, zd))
    return place_xz(sh, axis_pt, xd, zd), to_w(end), to_d(t)


def mini_plug():
    """Labfacility's miniature flat-pin plug (IM-K-M) in its local frame: the body 20.15 (x) x 16.60 (y) x 8.00 (z)
    on z = 0, the cable entering its -x end (Ø3.2 boot, ours), the two flat pins out of its +x end 7.90 apart."""
    L, W, T = PLUG["L"], PLUG["W"], PLUG["T"]
    pl, pw, pt = PLUG["pin"]
    body = _rbox(-L / 2, L / 2, -W / 2, W / 2, 0.0, T, 1.0)
    parts = [body, _cyl(PLUG["cable_r"], (-L / 2 - 4.0, 0.0, T / 2), (1, 0, 0), 4.5)]
    for sy in (-1, 1):
        parts.append(_box(L / 2 - 0.5, L / 2 + pl, sy * PLUG["pin_pitch"] / 2 - pw / 2, sy * PLUG["pin_pitch"] / 2 + pw / 2,
                          T / 2 - pt / 2, T / 2 + pt / 2))
    return _fuse(parts)


def plug_at(origin, xdir, zdir):
    """The plug placed with its cable entry at origin (the cable's axis), pins along xdir, its 8.00 along zdir."""
    L, T = PLUG["L"], PLUG["T"]
    sh = mini_plug().translate(V(L / 2 + 4.0, 0.0, -T / 2))               # the cable entry to the origin
    return place_xz(sh, origin, _unit(xdir), _unit(zdir))


def lead_path(points, radii, r=None, seg_deg=10.0):
    """The PFA twin-twist (Ø1.0) through points, each corner on its bend radius (as lo_parts.filleted_path). Returns
    (shape, info) with the length and each bend."""
    r = PATCH["lead"] / 2 if r is None else r
    P = [V(*p) for p in points]
    n = len(P)
    assert len(radii) == n - 2, (len(radii), n)
    tang = []
    for i in range(1, n - 1):
        u = (P[i - 1] - P[i]).normalized()
        w = (P[i + 1] - P[i]).normalized()
        th = math.acos(max(-1.0, min(1.0, u.dot(w))))
        R = radii[i - 1]
        tang.append((u, w, th, R, R / math.tan(th / 2) if th < math.pi - 1e-9 else 0.0))
    for i in range(n - 1):
        L = (P[i + 1] - P[i]).Length
        need = (tang[i - 1][4] if i >= 1 else 0.0) + (tang[i][4] if i < n - 2 else 0.0)
        if need > L + 1e-6:
            raise ValueError(f"lead leg {i} ({L:.1f} mm) is shorter than its bends need ({need:.1f} mm)")
    pts, bends, length = [P[0]], [], 0.0
    for i in range(1, n - 1):
        u, w, th, R, t = tang[i - 1]
        a, b = P[i] + u * t, P[i] + w * t
        length += (a - pts[-1]).Length
        pts.append(a)
        c = P[i] + (u + w).normalized() * (R / math.sin(th / 2))
        turn = math.pi - th
        k = max(1, int(math.ceil(math.degrees(turn) / seg_deg)))
        ra, rb = a - c, b - c
        for j in range(1, k + 1):
            f = j / k
            pts.append(c + ra * (math.sin((1 - f) * turn) / math.sin(turn)) + rb * (math.sin(f * turn) / math.sin(turn)))
        length += R * turn
        bends.append(dict(R=R, deg=round(math.degrees(turn), 1)))
    length += (P[-1] - pts[-1]).Length
    pts.append(P[-1])
    sol = [cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()) for a, b in zip(pts[:-1], pts[1:])
           if (b - a).Length > 1e-6]
    sol += [cq.Solid.makeSphere(r, p, V(0, 0, 1), -90, 90, 360) for p in pts[1:-1]]
    return cq.Compound.makeCompound(sol), dict(length_mm=round(length, 1), bends=bends,
                                               min_R=min([b["R"] for b in bends], default=None))


PARK = dict(dx=12.0, dy=(15.0, 40.0), gap=0.3, R=5.0)   # the plugs' cable entries: ro + dx out in x, wy + dy (ours)


def patch_leads(ring, flange_top, tube, tcs):
    """The two patches' leads and plugs (MON6), drawn: ring = (wx, wy, z, ro), the window ring's center, base (the
    door's or the top plate's top) and radius; flange_top, the window flange's top; tube = (tx, ty, z_mid, r); tcs the
    two patch_on() results (tube, ring). Each lead leaves its sleeve, runs at R 5 bends (5 x its 1.0) to its plug,
    which lies on the surface the ring sits on, +x of the ring, pins to +x: the window ring's at wy + 15, the beam
    tube's at wy + 40. Returns (lead shapes, plug shapes, info)."""
    wx, wy, z, ro = ring
    tx, ty, zm, rt = tube
    gap, R = PARK["gap"], PARK["R"]
    zc = z + gap + PLUG["T"] / 2                     # the plugs' cable axis, lying on the surface
    xe = wx + ro + PARK["dx"]                        # their cable entries (the boot's end)
    ent = [(xe, wy + PARK["dy"][1], zc), (xe, wy + PARK["dy"][0], zc)]     # tube's, ring's
    leads, plugs, info = [], [], {}
    # the tube's: along the tangent, down beside the tube to 4 over the flange, out past the ring, down, to its plug
    (_, e, t) = tcs[0]
    p1 = tuple(a + 8.0 * b for a, b in zip(e, t))
    ang = math.atan2(p1[1] - wy, p1[0] - wx)
    zt = flange_top + 4.0
    p3 = (wx + (ro + 6.0) * math.cos(ang), wy + (ro + 6.0) * math.sin(ang), zt)
    pts = [e, p1, (p1[0], p1[1], zt), p3, (p3[0], p3[1], zc), ent[0]]
    sh, inf = lead_path(pts, [R] * (len(pts) - 2))
    leads.append(sh); info["beam tube"] = inf
    # the window ring's: along the tangent, round the ring 3 off its face, descending to the plugs' axis
    (_, e, t) = tcs[1]
    a0 = math.atan2(e[1] - wy, e[0] - wx)
    a1 = math.atan2(ent[1][1] - wy, (wx + ro + 3.0) - wx) - math.radians(8.0)
    rr = ro + 3.0
    p1 = tuple(a + 4.0 * b for a, b in zip(e, t))
    a0 = math.atan2(p1[1] - wy, p1[0] - wx) + math.radians(8.0)
    n = max(2, int(math.degrees(a1 - a0) / 12.0))
    arc = [(wx + rr * math.cos(a0 + (a1 - a0) * k / n), wy + rr * math.sin(a0 + (a1 - a0) * k / n),
            e[2] + (zc - e[2]) * k / n) for k in range(n + 1)]
    pts = [e, p1] + arc + [(ent[1][0] - 7.0, ent[1][1], zc), ent[1]]
    sh, inf = lead_path(pts, [R] + [0.9 * rr] * n + [R, R])      # the arc's corners just inside it
    leads.append(sh); info["window ring"] = inf
    for p in ent:
        plugs.append(plug_at(p, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)))
    for k in info:
        info[k]["spare_mm"] = round(1000.0 - info[k]["length_mm"] - PATCH["sleeve"][1], 0)
    return leads, plugs, info


# --------------------------------------------------------------------------------------------------
# MON10 (new): the closed-loop box. Red Pitaya STEMlab 125-14 Gen 2 (measured), front-end board (ours) carrying the
# enable relay (Finder 40.52), the 0-10 V stage, buffers, ceiling clamp and watchdog, and a pluggable terminal block,
# in a Hammond 1590E die-cast box; the enable key switch and the connectors on its walls.
# --------------------------------------------------------------------------------------------------
# Red Pitaya, measured on 3D_STEM_125-14-Gen2.step (its frame: X along the board, the SMA end at -X, Z = 0 on the
# PCB's top): (x0, x1, y0, y1, z0, z1) of the PCB and the parts that set the outline
RP = dict(standoff=8.0, Xc=-48.05, Yc=-23.7, t=1.57,
          pcb=(-96.1, 0.0, -53.7, 6.3, -1.57, 0.0), sink=(-84.2, -29.0, -44.21, -3.19, 0.0, 11.4),
          rj45=(-23.02, 1.61, -47.69, -29.91, -3.54, 11.34), e1=(-84.84, -44.22, -53.71, -44.9, -2.79, 9.29),
          e2=(-84.84, -44.22, -2.91, 5.9, -2.79, 9.29), usbc=(-14.3, 2.2, -19.65, -7.55, 0.17, 1.42),
          bottom=((-9.26, 1.29, -26.6, -17.4, -4.87, -0.29), (-9.26, 1.29, -9.8, -0.6, -4.87, -0.29),
                  (-9.26, 1.29, -43.4, -34.2, -4.87, -0.29)),
          pins=((-82.68, -77.12, -26.48, -20.92, -4.69, 11.71), (-36.08, -30.52, -26.48, -20.92, -4.69, 11.71)),   # the heat
          # sink's push pins, through the board (the STEP's own 5 mm standoffs at the holes are replaced by ours)
          coils=((-29.95, -23.65, -37.28, -30.98, 1.0, 7.7), (-29.96, -23.66, -47.43, -41.13, 1.0, 7.7)),
          sma=((-103.1, -87.43, -48.84, -37.18), (-103.11, -87.43, -10.22, 1.34), (-105.21, -90.36, -35.1, -25.04),
               (-105.21, -90.36, -22.36, -12.3)), sma_z=(-3.56, 4.36),
          holes=((-88.1, 3.3), (-88.1, -50.7), (-4.1, 3.3), (-4.1, -50.7)))
RP["tip"] = -105.21 - RP["Xc"]                              # -57.16: the SMA tips, board frame
RP["end"] = 2.2 - RP["Xc"]                                  # +50.25: the USB-C / RJ45 end
HAM = dict(L=188.0, W=120.0, H=82.0, lid=4.0, Li=177.7, Wi=109.7, Hi=77.0, base=(183.4, 115.4))
FIN = dict(l=29.0, w=12.4, h=15.7)
FE = dict(L=58.0, W=100.0)


def _rect_wire(L, W, z):
    return cq.Wire.makePolygon([V(-L / 2, -W / 2, z), V(L / 2, -W / 2, z), V(L / 2, W / 2, z), V(-L / 2, W / 2, z)],
                               close=True)


def hammond_1590e():
    """Hammond 1590E die-cast box, lid on top: 188 x 120 at the lid, tapering to 183.4 x 115.4 at the base (draft),
    82 high with the 4 mm lid; inside 177.7 x 109.7 x 77 (drawing). z = 0 on its base. Returns (body, lid)."""
    L, W, H, lt = HAM["L"], HAM["W"], HAM["H"], HAM["lid"]
    bl, bw = HAM["base"]
    zt = H - lt
    outer = cq.Solid.makeLoft([_rect_wire(bl, bw, 0.0), _rect_wire(L, W, zt)], True)
    Li, Wi = HAM["Li"], HAM["Wi"]
    floor = H - HAM["Hi"]
    inner = cq.Solid.makeLoft([_rect_wire(Li - 4.6, Wi - 4.6, floor), _rect_wire(Li, Wi, zt + 0.01)], True)
    body = outer.cut(inner)
    lid = _rbox(-L / 2, L / 2, -W / 2, W / 2, zt, H, 2.0)
    return body, lid


def red_pitaya_board():
    """STEMlab 125-14 Gen 2 board, no case (measured on its STEP): the 96.1 x 60 x 1.57 PCB, the heat sink and its two
    push pins, the RJ45, USB-C and the parts under the board at one end, the E1 / E2 headers along the long edges,
    the four edge-launch SMA jacks (IN1, IN2, OUT1, OUT2) reaching 9.1 past the other end; 107.4 overall. Board
    frame: z = 0 on the PCB's underside, its long axis along y with the SMA end toward -y."""
    Xc, Yc, t = RP["Xc"], RP["Yc"], RP["t"]

    def b(x0, x1, y0, y1, z0, z1):                         # STEP frame -> board frame (+90 deg about z)
        return _box(-(y1 - Yc), -(y0 - Yc), x0 - Xc, x1 - Xc, z0 + t, z1 + t)

    parts = [b(*RP["pcb"]), b(*RP["sink"]), b(*RP["rj45"]), b(*RP["e1"]), b(*RP["e2"]), b(*RP["usbc"])]
    parts += [b(*q) for q in RP["bottom"] + RP["pins"] + RP["coils"]]
    z0, z1 = RP["sma_z"]
    zc = (z0 + z1) / 2 + t
    for x0, x1, y0, y1 in RP["sma"]:
        parts.append(b(-96.1 - 1.0, x1, y0 + 2.0, y1 - 2.0, z0, z1))           # the launch body on the board's end
        parts.append(_cyl(3.1, (-((y0 + y1) / 2 - Yc), -96.1 - 1.0 - Xc, zc), (0, -1, 0), x1 * 0 + (-96.1 - 1.0 - x0)))
    pcb = _fuse(parts)
    for X, Y in RP["holes"]:
        pcb = pcb.cut(_zc(1.6, -1.0, t + 1.0, -(Y - Yc), X - Xc))
    return pcb


def front_end_board():
    """Our front-end board, 58 x 100 (what the 1590E leaves beside the Red Pitaya and its SMA jacks): the 0-10 V
    output stage, the photodiode buffers, the power ceiling's clamp, the watchdog, the Finder 40.52 enable relay (29 x
    12.4 x 15.7; its NC contacts carry the recipe path) and an 8-way pluggable terminal block (5.08 pitch, 41 x 15 x
    16 with its plug). z = 0 on the PCB's underside."""
    L, W = FE["L"] / 2, FE["W"] / 2
    pcb = _box(-L, L, -W, W, 0.0, 1.6)
    relay = _box(-L + 8.0, -L + 8.0 + FIN["w"], 2.0, 2.0 + FIN["l"], 1.6, 1.6 + FIN["h"])
    tb = _box(-20.5, 20.5, W - 16.0, W - 1.0, 1.6, 17.6)
    ics = [_box(x - 4.0, x + 4.0, y - 5.0, y + 5.0, 1.6, 3.4) for x in (4.0, 16.0) for y in (-38.0, -23.0, -8.0)]
    trim = _box(8.0, 18.0, 8.0, 18.0, 1.6, 8.0)
    return _fuse([pcb, relay, tb, *ics, trim])


# The enable key switch: Comepi's 22 mm ECX4410 key operator (2 positions maintained, the key removable in the left
# position only), its ECX4029-2 mounting flange and one ECX1040N-2 N.O. contact block, as AutomationDirect sells them
# (drawings 2d/ECX4410.pdf, 2d/ECX4029-2.pdf and 2d/ECX1040N-2.pdf, 2025-02-06, read 2026-12-10). The key can't come out
# while the box is enabled, which control/README.md §12's "connected only while the key is in" needs. The drawings give
# the bezel Ø30, 24 in front of the panel and the key 25 beyond, the body Ø21.7 to 17.9 behind; the flange
# 24.7 x 39.5 x 7.8; the block 9.8 x 38.6 x 26. The steps are scaled from the operator's side view (marked "not to
# scale": 3.8 to 4.2 units per mm by segment): a Ø22.5 x 4.1 front ring and a Ø24.6 head ahead of the 12.6 bezel, the
# latch ring Ø29.6 from 5.6 to 11.3 behind; the key's blade 7.1 wide and its bow 18. The flange sits at the body's
# back and the block behind it (the flange's screws reach forward to the panel).
KSW = dict(bezel=(30.0, 12.6), head=(24.6, 22.5, 4.1), front=24.0, key=25.0, blade=7.1, bow=18.0, body=(21.7, 17.9),
           latch=(29.6, 5.6, 11.3), flange=(24.7, 39.5, 7.8), block=(9.8, 38.6, 26.0), hole=22.3)


def key_switch_22(wall=5.5):
    """The enable key switch (KSW): z = 0 on the panel's outside face, +z out; the key's flat and the flange's 39.5
    along y. Returns (part, the cut: the Ø22.3 hole and a Ø32 spot-face inside to `wall`, clear of the latch ring).
    On MON10's right wall the 1590E's draft puts the inside face 5.7 to 6.1 from the bezel's plane, more than the
    latch ring's 5.6; the spot-face leaves a flat 5.5."""
    bd, bl = KSW["bezel"]
    hd, fd, fl = KSW["head"]
    f, k = KSW["front"], KSW["key"]
    bod, bz = KSW["body"]
    ld, l0, l1 = KSW["latch"]
    fx, fy, ft = KSW["flange"]
    cx, cy, cz = KSW["block"]
    key = [_box(-1.0, 1.0, -KSW["blade"] / 2, KSW["blade"] / 2, f, f + 0.4 * k),
           _box(-1.25, 1.25, -KSW["bow"] / 2, KSW["bow"] / 2, f + 0.4 * k, f + 0.85 * k),
           _box(-1.25, 1.25, -5.5, 5.5, f + 0.85 * k, f + k)]
    assert l0 > wall, (l0, wall)
    return (_fuse([_zc(bd / 2, 0.0, bl), _zc(hd / 2, bl, f - fl), _zc(fd / 2, f - fl, f), *key,
                   _zc(bod / 2, -bz, 0.0), _zc(ld / 2, -l1, -l0),
                   _box(-fx / 2, fx / 2, -fy / 2, fy / 2, -bz, -bz + ft),
                   _box(-cx / 2, cx / 2, -cy / 2, cy / 2, -bz - cz, -bz)]),
            _fuse([_zc(KSW["hole"] / 2, -12.0, 2.0), _zc(16.0, -12.0, -wall)]))


# Pomona 3846: an isolated BNC jack-to-jack bulkhead adapter (Pomona data sheet D1094119 rev 100): 32.5 long; the
# flange Ø15.5 x 1.15 with one jack 11.3 out, the 1/2-28 UNEF body and the other jack 20 behind it; a 16 hex nut 2.5
# thick and a Ø15.8 lock washer; panels to 4.45 thick; the jacks' bodies Ø9.5. The thread's length (12.8) is scaled
# from the drawing's 32.5. The BNC shell is isolated from the flange (Delrin), so the PD signal's ground isn't the box.
POM = dict(L=32.5, flange=(15.5, 1.15), out=11.3, thread=(12.7, 12.8), jack_d=9.5, nut=(16.0, 2.5),
           washer=(15.8, 0.6), panel_max=4.45)


def pomona_3846(panel_t):
    """z = 0 on the flange's back, +z out; the panel panel_t thick behind it (at most 4.45: MON10's 5.2 wall is
    spot-faced from inside to leave 4.0 at each one). The adapter with its washer and nut."""
    assert panel_t <= POM["panel_max"] + 0.01, panel_t
    fd, ft = POM["flange"]
    td, tl = POM["thread"]
    back = POM["L"] - POM["out"] - ft
    wd, wt = POM["washer"]
    na, nt = POM["nut"]
    return _fuse([_zc(fd / 2, 0.0, ft), _zc(POM["jack_d"] / 2, ft, ft + POM["out"]), _zc(td / 2, -tl, 0.0),
                  _zc(POM["jack_d"] / 2, -back, -tl), _zc(wd / 2, -panel_t - wt, -panel_t),
                  _hex(na, -panel_t - wt - nt, -panel_t - wt)])


def bnc_bulkhead(gap=0.32, wall=5.2, keep=4.0):
    """MON10's BNC: a Pomona 3846 with its flange `gap` off the drafted wall's outside face (z = 0 here), the wall
    `wall` thick, spot-faced Ø20 from inside to leave `keep`. Returns (part, the wall's hole and spot face)."""
    return (pomona_3846(gap + keep),
            _fuse([_zc(6.45, -12.0, 2.0), _zc(10.0, -12.0, -(gap + keep))]))


# Norcomp 172-015-102 (DA-15 male, solder cup) and 172-015-202 (female), measured on their STEP files (172-015-103R001
# and -203R001): flange 39.2 x 12.5 x 0.72 with Ø3.1 holes 33.32 apart; the D out 6.5 (male: 26.65 x 9.3 at its root,
# 26.05 x 8.69 at its end) or 6.2 (female: 24.75 x 7.95, 24.0 x 7.2), its sides at 10 deg; behind the flange the rear
# shell 27.7 x 10.7 to 3.73 and the solder cups 20.9 x 4.2 to 6.88.
DSUB = dict(flange=(39.2, 12.5, 0.72), holes=(33.32, 3.1), rear=(27.7, 10.7, 3.73), cups=(20.9, 4.2, 6.88),
            male=((26.65, 9.3), (26.05, 8.69), 6.5), female=((24.75, 7.95), (24.0, 7.2), 6.2), slope=10.0, shell_t=0.55)


def _d_wire(w_top, h, z):
    """A D-sub's D at z: w_top wide at +y, h tall, its sides at DSUB['slope'] (corners square)."""
    wb = w_top - 2 * h * math.tan(math.radians(DSUB["slope"]))
    return cq.Wire.makePolygon([V(-w_top / 2, h / 2, z), V(w_top / 2, h / 2, z), V(wb / 2, -h / 2, z),
                                V(-wb / 2, -h / 2, z)], close=True)


def dsub15_shell(gender="male"):
    """A Norcomp 172-015 DA-15 with its flange on the panel's outside: z = 0 on the flange's back, +z out; the rear
    shell and solder cups through the wall's cut-out. Returns (part, the wall's cut-out)."""
    fw, fh, ft = DSUB["flange"]
    (w0, h0), (w1, h1), out = DSUB[gender]
    hx, hd = DSUB["holes"]
    fl = _box(-fw / 2, fw / 2, -fh / 2, fh / 2, 0.0, ft)
    for sx in (-1, 1):
        fl = fl.cut(_zc(hd / 2, -1.0, ft + 1.0, sx * hx / 2, 0.0))
    d = cq.Solid.makeLoft([_d_wire(w0, h0, ft), _d_wire(w1, h1, ft + out)], True)
    if gender == "male":                    # a 0.55 shell round the pins, the insulator's face 1.0 above the flange
        w = DSUB["shell_t"]
        d = d.cut(cq.Solid.makeLoft([_d_wire(w0 - 2 * w, h0 - 2 * w, ft + 1.0),
                                     _d_wire(w1 - 2 * w, h1 - 2 * w, ft + out + 0.01)], True))
    rw, rh, rd = DSUB["rear"]
    cw, ch, cd = DSUB["cups"]
    rear = cq.Solid.makeLoft([_d_wire(rw, rh, -rd), _d_wire(rw, rh, 0.0)], True)
    cups = _box(-cw / 2, cw / 2, -ch / 2, ch / 2, -cd, -rd + 0.01)
    cut = _fuse([_box(-rw / 2 - 0.3, rw / 2 + 0.3, -rh / 2 - 0.3, rh / 2 + 0.3, -12.0, 0.5)] +
                [_zc(hd / 2, -12.0, 0.5, sx * hx / 2, 0.0) for sx in (-1, 1)])
    return _fuse([fl, d, rear, cups]), cut


def mon10_box():
    """MON10, the closed-loop box: {name: shape} in the box's frame (z = 0 on its base, the front panel at -y).
    Inside: the Red Pitaya on 8 mm standoffs at the left, its long side along x and its SMA end toward -x (short SMA to
    BNC leads to the front panel); the front-end board on 8 mm standoffs at the right. Front wall (-y): BNC 'PD in',
    BNC 'PD to PicoScope', BNC 'recipe power in', DA-15 'from the RTC4', DA-15 'to the laser'. Right wall (+x): the
    enable key switch. Back wall (+y): an RJ45 coupler and the 24 V jack. The walls are cut for all of them."""
    body, lid = hammond_1590e()
    floor = HAM["H"] - HAM["Hi"]
    Li, Wi = HAM["Li"] / 2, HAM["Wi"] / 2
    zs = floor + RP["standoff"]
    rp = red_pitaya_board().rotate(V(0, 0, 0), V(0, 0, 1), -90)            # SMA end to -x: (x, y) -> (y, -x)
    xr, yr = -Li + 3.0 - RP["tip"], -Wi + 10.0 + 30.0                         # the SMA tips 3 inside the wall
    xf = xr + RP["end"] + 3.0 + FE["L"] / 2
    so = [_zc(2.5, floor, zs, xr + (X - RP["Xc"]), yr + (Y - RP["Yc"])) for X, Y in RP["holes"]]
    so += [_zc(2.5, floor, zs, xf + sx * (FE["L"] / 2 - 4.0), sy * 45.0) for sx in (-1, 1) for sy in (-1, 1)]
    zp = floor + 52.0
    yo, xo = HAM["W"] / 2 - 0.3, HAM["L"] / 2 - 0.3                         # just outside the drafted walls here
    items = []
    for x in (-70.0, -48.0, -26.0):
        items.append([g.rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(x, -yo, zp)) for g in bnc_bulkhead()])
    for x, gender in ((6.0, "male"), (52.0, "female")):                     # one of each: the cables can't swap
        items.append([g.rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(x, -yo, zp)) for g in dsub15_shell(gender)])
    items.append([g.rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(xo, 20.0, zp - 6.0)) for g in key_switch_22()])
    items.append([_box(-40.0, -24.0, yo - 12.0, yo + 7.5, zp - 7.0, zp + 7.0),
                  _box(-40.1, -23.9, yo - 12.0, yo + 1.0, zp - 7.1, zp + 7.1)])                  # RJ45 coupler
    items.append([_cyl(5.5, (0.0, yo - 12.0, zp), (0, 1, 0), 21.0), _cyl(5.6, (0.0, yo - 12.0, zp), (0, 1, 0), 13.0)])
    for _, cut in items:
        body = body.cut(cut)
    return {"Closed-loop box: Hammond 1590E (MON10)": body, "Closed-loop box lid (MON10)": lid,
            "Red Pitaya STEMlab 125-14 Gen 2 (MON10)": rp.translate(V(xr, yr, zs)),
            "Front-end board: 0-10 V stage, buffers, ceiling clamp, watchdog, enable relay (MON10)":
                front_end_board().translate(V(xf, 0.0, zs)),
            "Standoffs, M3 x 8 (MON10)": _comp(so),
            "Closed-loop box panel parts: 3 isolated BNC (Pomona 3846), 2 DA-15 (Norcomp 172), key switch, RJ45, "
            "24 V jack (MON10)":
                _comp([p for p, _ in items])}


# --------------------------------------------------------------------------------------------------
# Assemblies in ft_model's frame. Each returns rows (name, shape, color key, pid, opacity) and a dict of numbers.
# --------------------------------------------------------------------------------------------------
def lens_for(f_mm):
    return LENS_BY_F[float(f_mm)]


def port_axis(cam):
    """MK-19b's axis: cam['port_u'] where camera_geometry gives it (the box's port is bored for the FT-1T3 view, so
    the Ø40 and Ø25 views look a few degrees off its axis), else the camera's own axis u."""
    return _unit(tuple(cam.get("port_u", cam["u"])))


def camera_stack(cam, model=None):
    """The camera's stations along its axis u from W (s = 0, where u crosses the enclosure's outside face): MK-19b's
    seat floor and end face (along the port's axis), the lens's front face (1.5 clear of the block's end face, more
    when u is off the port's axis), its flange, the wedge's camera face on the axis (the CS reference), the sensor,
    and the entrance pupil (est.: LENS[...]['pupil'] behind the lens's front face)."""
    model = model or lens_for(cam["f_mm"])
    d = LENS[model]
    u, pu = _unit(tuple(cam["u"])), port_axis(cam)
    tilt_p = math.degrees(math.acos(max(-1.0, min(1.0, pu[2]))))
    s_w, s_end = mk19b_stations(tilt_p)
    dl = math.acos(max(-1.0, min(1.0, _dot(u, pu))))
    r_lens = c_lens_r(model)
    s_l = s_end / math.cos(dl) + 1.5 + r_lens * math.tan(dl)
    s_fl = s_l + c_lens_length(model)
    s_cam = s_fl + 5.0
    return dict(model=model, port_tilt_deg=tilt_p, off_port_deg=math.degrees(dl), s_window=s_w, s_port_end=s_end,
                s_lens=s_l, s_flange=s_fl, s_camera=s_cam, s_sensor=s_cam + HQ["cs_ffd"], s_pupil=s_l + d["pupil"])


def mk19b_frame(cam):
    """MK-19b's frame on the enclosure: (its local x in the world, the port's tilt, the screw phase that puts its
    4 x M3 at 45 + 90 k deg in the world)."""
    pu = port_axis(cam)
    h = _unit((pu[0], pu[1], 0.0))
    xw = _cross(h, (0.0, 0.0, 1.0))
    tilt_p = math.degrees(math.acos(max(-1.0, min(1.0, pu[2]))))
    return xw, tilt_p, (-math.degrees(math.atan2(xw[1], xw[0]))) % 90.0


def camera_port(cam):
    """MK-19b with its glass and filter in ft_model's frame: (block, slide and window, FESH1000 and SM1RR), on the
    enclosure's outside face at W, its axis the port's (local y: the axis's horizontal lean)."""
    W = tuple(cam["W"])
    xw, tilt_p, phase = mk19b_frame(cam)
    blk, glass, filt, _, _, _ = mk19b_port_block(tilt_p, phase)
    return tuple(place_xz(x_, W, xw, (0.0, 0.0, 1.0)) for x_ in (blk, glass, filt))


def camera_parts(cam, s_clamp=15.0, L_arm=30.0):
    """MON1 in ft_model's frame from camera_geometry()'s W (where the axis crosses the enclosure's outside face), u,
    tilt, focal length and Scheimpflug angle (and port_u, MK-19b's axis): the MK-19b block on the face with its
    window, cover slide and FESH1000, the lens, the MK-20c wedge, the HQ camera tilted by the Scheimpflug angle, and
    its post: the MK-20a foot on the face, a TRxx/M post, the SWC/M swivel clamp (pivot along the camera's horizontal
    x), a TR30/M arm and the AP25E6M into the camera's tripod mount."""
    W, u = tuple(cam["W"]), tuple(cam["u"])
    st = camera_stack(cam)
    model = st["model"]
    xl, yl, _ = frame(u)
    blk, glass, filt = camera_port(cam)
    rows = [(f"Camera port ring: MK-19b block bored {st['port_tilt_deg']:.1f} deg off vertical (MK-19)", blk,
             "alu_dark", "MK-19", 1.0),
            ("Camera port window, Ø25.4 x 3 fused silica, over a 1.0 cover slide", glass, "glass", "MK-19", 0.5),
            ("Camera port window's filter: Thorlabs FESH1000 short-pass with an SM1RR (MON1)", filt, "black", "MON1",
             1.0)]
    rows.append((f"Layer camera lens: {LENS_NAME[model]} (MON1)", place(c_lens(model), along(W, u, st["s_lens"]), u),
                 "black", "MON1", 1.0))
    sch = cam["scheimpflug_deg"]
    rows.append((f"Layer camera wedge, {sch:.1f} deg (MK-20c)", place(mk20_wedge(sch), along(W, u, st["s_flange"]), u),
                 "alu", "MK-20", 1.0))
    zc = st["s_camera"]
    camb = hq_camera().translate(V(0, 0, zc)).rotate(V(0, 0, zc), V(1, 0, zc), sch)
    rows.append(("Layer camera: Raspberry Pi HQ Camera, CS mount (MON1)", place(camb, W, u), "pcb", "MON1", 1.0))
    # the post: the tripod hole's mouth (camera-local, turned with the camera), then in world coordinates
    a = math.radians(sch)
    ty, tz = HQ["tripod_y"], HQ["tripod_z"]
    ty_r = ty * math.cos(a) - tz * math.sin(a)
    tz_r = ty * math.sin(a) + tz * math.cos(a) + zc
    T0 = _add(W, _mul(ty_r, yl), _mul(tz_r, u))
    dvec = _unit(_add(_mul(-math.cos(a), yl), _mul(-math.sin(a), u)))     # out of the tripod hole, turned
    ap = place_xz(ap25e6m().translate(V(0, 0, -6.0)), T0, xl, dvec)       # 1/4-20 up in the hole, collar on the face
    arm0 = along(T0, dvec, 1.6)
    arm = place_xz(tr_post(L_arm, stud=False), arm0, xl, dvec)
    zB = _cross(xl, dvec)                                                 # half B: bore along dvec
    Q0 = _add(along(arm0, dvec, s_clamp), _mul(SWC["pivot_to_bore"], zB), _mul(-SWC["bore_x"], xl))
    halfB = place_xz(swc_half("B"), Q0, xl, zB)
    zA = _cross(xl, (0.0, 0.0, 1.0))                                      # half A: bore vertical
    halfA = place_xz(swc_half("A"), Q0, xl, zA)
    pA = _add(Q0, _mul(-SWC["bore_x"], xl), _mul(-SWC["pivot_to_bore"], zA))
    zf = W[2]
    need = pA[2] + SWC["depth"] / 2 + 3.0 - (zf + 6.0)
    L_post = next((L for L in CAM_POSTS if L >= need), CAM_POSTS[-1])
    foot = mk20a_foot().translate(V(pA[0], pA[1], zf))
    post = tr_post(L_post).translate(V(pA[0], pA[1], zf + 6.0))
    rows.append((f"Camera post, foot and swivel clamp: MK-20a, TR{L_post:.0f}/M, SWC/M, TR{L_arm:.0f}/M arm, AP25E6M "
                 "(MK-20)", _comp([foot, post, halfA, halfB, arm, ap]), "alu_dark", "MK-20", 1.0))
    info = dict(st, T0=T0, d=dvec, Q0=Q0, post_xy=(pA[0], pA[1]), post_len=L_post, post_need=need, arm_len=L_arm)
    return rows, info


def light_parts(key, lg, wall_t):
    """MON2 / MON3 in ft_model's frame: the MK-21a block on the wall's outside face where the light's axis crosses it,
    the window and FESH1000 in its boss, the SM1T2 and the MCWHL7. lg: light_geometry()'s row (port_in 1 mm inside the
    wall's inner face; u from the plate center out to the light; n the wall: '-x' or '-y')."""
    n = (-1.0, 0.0, 0.0) if lg["n"] == "-x" else (0.0, -1.0, 0.0)
    p, u = tuple(lg["port_in"]), tuple(lg["u"])
    O = along(p, u, (wall_t + 1.0) / _dot(u, n))           # the axis on the wall's outside face
    el = lg["el"]
    blk, win, filt, s_end, a_loc = mk21a_light_block(el)
    xw = _cross((0.0, 0.0, 1.0), n)                         # wall frame: local y up, local z = n

    def pw(s):
        return place_xz(s, O, xw, n)

    side = "-x" if key == "MON2" else "-y"
    # the window and filter rows keep the block's name: the sight lines skip them, and they swing with the cube's door
    rows = [(f"Light port ring and window (MK-21, {key})", pw(blk), "alu", "MK-21", 1.0),
            (f"Light port ring and window (MK-21, {key}): the window, Ø25.4 x 3 fused silica", pw(win), "glass",
             "MK-21", 0.5),
            (f"Light port ring and window (MK-21, {key}): Thorlabs FESH1000 short-pass with an SM1RR", pw(filt),
             "black", key, 1.0)]
    stack, z_em = light_stack(s_end)
    e = math.radians(el)
    ax_up = (0.0, math.cos(e), -math.sin(e))
    rows.append((f"Raking light from {side}, {el:.0f} deg: SM1T2 coupler ({key})",
                 pw(place(stack["coupler"], (0.0, 0.0, 0.0), a_loc, ax_up)), "thor", key, 1.0))
    rows.append((f"Raking light from {side}, {el:.0f} deg: Thorlabs MCWHL7 LED ({key})",
                 pw(place(stack["led"], (0.0, 0.0, 0.0), a_loc, ax_up)), "alu_dark", key, 1.0))
    return rows, dict(O=O, s_end=s_end, z_emitter=z_em, emitter=along(O, u, z_em))


def photodiode_parts(origin, axis=(-1.0, 0.0, 0.0), up=(0.0, 0.0, 1.0)):
    """MON4 in ft_model's frame: origin on the mirror block's back face at the beam axis, the branch along axis."""
    br, st = photodiode_branch()

    def pl(s):
        return place(s, origin, axis, up)

    rows = [("Photodiode branch plate on the mirror block (MK-22a, MON4)", pl(br["plate"]), "alu", "MK-22", 1.0),
            ("Photodiode branch optics: SM1L15 with AC254-050-B, FESH1000, FBH700-40 (MON4)",
             pl(_comp([br["tube"], br["optics"]])), "thor", "MON4", 1.0),
            ("Photodiode branch cage: ER2 rods cut to 45 (4), ST1XY-S (MON4)", pl(_comp([br["rods"], br["translator"]])),
             "thor", "MON4", 1.0),
            ("Photodiode branch detector: Thorlabs PDA36A2 with its SM1 adapter, the P500K in it, on an SM1T2 (MON4)",
             pl(_comp([br["detector"], br["adapter"], br["pinhole"], br["coupler"]])), "thor", "MON4", 1.0)]
    return rows, st


# Thorlabs CCM1-P01 (#407): the cage cube that turns the branch up since #363's merge (the model named it "CM1-P01
# class": Thorlabs replaced the CM1-P01 with the CCM1-P01 in November 2016, the same cube outside), measured on Thorlabs'
# STEP TTN050895-E0W (fetched 2026-12-12, not committed). a: the cube; cav: the cavity's half-width, its vertical
# corners' radius and its floor and roof (local y); port: the SM1 bores (drawn at the thread's Ø26.29, as this file
# draws every SM1 internal thread; the STEP's are Ø25.7) and the wall; cage: 4-40 holes (pitch, tap
# drill, depth); loc: the location holes (pitch, Ø, depth); tap: the base's 8-32 post tap (CCM1-P01/M: M4), through
# into the cavity; prism: the MRA25-P01's legs, its right-angle corner (x, z) and its top (y); keeper: the plate over
# the mirror's back half (y from, to, outline in x-z). Ours against the STEP: the housing 4.8 % fuller (the base's
# pockets under the mirror, all inside) and 1.5 % short (0.8 % with the STEP's Ø25.7 ports); the mirror 0.1 %.
CCM1 = dict(a=38.1, ch=1.27, cav=(17.0, 3.17, -12.7, 17.05), port=(SM1["thread"], 2.05),
            cage=(30.0, 2.26, 3.0), loc=(31.24, 2.4, 2.03), tap=(3.45, 6.35), prism=(25.0, -12.7, -12.7, 12.48),
            keeper=(12.48, 17.05, ((-17.01, -12.18), (-17.01, 10.66), (-13.83, 13.83), (13.83, -13.83), (10.66, -17.01),
                                   (-12.18, -17.01))))


def ccm1_p01():
    """Thorlabs CCM1-P01, a 30 mm cage cube with an MRA25-P01 protected silver right-angle mirror. Local frame: the
    cube's centre on the origin, the input port facing +x, the output port facing +z, the base toward -y; the mirror
    turns light coming in along -x to +z. Returns (housing, mirror)."""
    C = CCM1
    a2 = C["a"] / 2
    ci, cr, cy0, cy1 = C["cav"]
    h = cq.Workplane("XY").add(_box(-a2, a2, -a2, a2, -a2, a2)).edges().chamfer(C["ch"]).val()
    cav = (cq.Workplane("XZ").rect(2 * ci, 2 * ci).extrude(-(cy1 - cy0)).edges("|Y").fillet(cr).val()
           .translate(V(0, cy0, 0)))
    h = h.cut(cav)
    pd = C["port"][0]
    h = h.cut(cq.Solid.makeCylinder(pd / 2, a2 + 1, V(0, 0, 0), V(1, 0, 0)))
    h = h.cut(cq.Solid.makeCylinder(pd / 2, a2 + 1, V(0, 0, 0), V(0, 0, 1)))
    s, dd, dp = C["cage"]
    ls, ld, lp = C["loc"]
    for u in (-1, 1):
        for w in (-1, 1):
            h = h.cut(cq.Solid.makeCylinder(dd / 2, dp + 1, V(a2 + 1, u * s / 2, w * s / 2), V(-1, 0, 0)))
            h = h.cut(cq.Solid.makeCylinder(dd / 2, dp + 1, V(u * s / 2, w * s / 2, a2 + 1), V(0, 0, -1)))
        h = h.cut(cq.Solid.makeCylinder(ld / 2, lp + 1, V(a2 + 1, 0, u * ls / 2), V(-1, 0, 0)))
        h = h.cut(cq.Solid.makeCylinder(ld / 2, lp + 1, V(u * ls / 2, 0, a2 + 1), V(0, 0, -1)))
    td, th = C["tap"]
    h = h.cut(cq.Solid.makeCylinder(td / 2, th + 1, V(0, -a2 - 1, 0), V(0, 1, 0)))
    k0, k1, pts = C["keeper"]
    h = h.fuse(cq.Workplane("XZ").polyline(list(pts)).close().extrude(-(k1 - k0)).val().translate(V(0, k0, 0))).clean()
    L, x0, z0, y1 = C["prism"]
    pr = (cq.Workplane("XZ").polyline([(x0, z0), (x0 + L, z0), (x0, z0 + L)]).close().extrude(-L).val()
          .translate(V(0, y1 - L, 0)))
    return h, pr


def ae_parts(face_x, yc, zc, z_top):
    """MON5 on the rod-end block's +x face (x = face_x), the sensor's axis along +x at (yc, zc); its BNC toward -y.
    z_top: the block's top face. Returns rows and the cable's start (the BNC plug's end)."""
    O = (face_x, yc, zc)
    s = place_xz(ae_r15i().rotate(V(0, 0, 0), V(0, 0, 1), 180), O, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0))   # BNC to -y
    hd = place_xz(ae_hold_down(z_top - zc), O, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0))
    plug_end = (face_x + AE["bnc_z"], yc - (AE["d"] / 2 + 11.0 - RG58["over"] + RG58["plug"][1]), zc)
    return [("AE sensor on the rod-end block: MISTRAS R15I-AST (MON5)", s, "mon", "MON5", 1.0),
            ("AE sensor hold-down, 2 mm 6061 L, nylon M4 (MON5)", hd, "alu", "MON5", 1.0)], plug_end



# --------------------------------------------------------------------------------------------------
# L9b (S2 test; issue 353's extension E4): the laser's step response, read off the dump's scatter by a
# DET10A2 on a post
# --------------------------------------------------------------------------------------------------
DET = dict(boss=(26.29, 2.16), sm05=12.88, pd=2.2, can=(9.14, 0.71, 3.94), conn_z=13.08, tap_z=12.83, tap=(4.0, 6.0),
           bnc=(7.62, 12.5, 0.7, 9.6, 11.58), cap=(-8.13, 13.2, 10.9, 7.46))
# measured on ttn133878-e0w.step's finite solids (71 of its 107 are degenerate); pd: the spec sheet's 'PD surface
# depth' 0.09 in. (2.2; the STEP's die is 2.28 behind the boss's face); the BNC's 12.5 base and 9.6 barrel, 11.58 out
# of the top face; the battery cap a 13.2-to-10.9 cone, 7.46 out; the M4 taps' minor diameter 3.45 (drawn at the
# post stud's 4.0 so the stud sits in them without overlap)


def det10a2():
    """Thorlabs DET10A2 (drawing ttn133878, its STEP and its spec sheet), in pda36a2()'s frame: local z = 0 on the face
    of its SM1 boss (Ø26.29 x 2.16, the SM1 thread outside and the SM05 inside), the TO can's window 0.71 behind
    it and the Ø1.0 photodiode 2.2 behind it, flush with the housing's face as the drawing says; the housing from
    z 2.16 to 22.48 (49.8 x 59.3, front edges rounded); +y toward the BNC (x 7.62) and the A23 battery's cap (x -8.13)
    on the top face, both 13.08 behind the boss's face; M4 taps in the -y and +x faces, 12.83 behind it. Unlike the
    PDA36A2 it has no gain knob and no power jack."""
    x0, x1 = PDA["x"]
    y0, y1 = PDA["y"]
    t = PDA["t"]
    bd, bl = DET["boss"]
    w = cq.Workplane("XY").box(x1 - x0, y1 - y0, t - bl, centered=False).edges("|Z").fillet(3.0)
    try:
        w = w.faces("<Z").edges().fillet(PDA["edge"])
    except Exception:  # noqa: BLE001  (OCC can refuse the second fillet; the edge is cosmetic)
        pass
    h = w.val().translate(V(x0, y0, bl))
    cd, c0, c1 = DET["can"]
    h = h.cut(_zc(DET["sm05"] / 2, bl - 1.0, c1))                        # the SM05 bore, 1.8 into the housing
    td, tl = DET["tap"]
    h = h.cut(_cyl(td / 2, (0.0, y0 - 1.0, DET["tap_z"]), (0, 1, 0), tl + 1.0))
    h = h.cut(_cyl(td / 2, (x1 + 1.0, 0.0, DET["tap_z"]), (-1, 0, 0), tl + 1.0))
    boss = _ztube(bd / 2, DET["sm05"] / 2, 0.0, bl + 0.5)
    can = _zc(cd / 2, c0, c1 + 0.5)
    zc = DET["conn_z"]
    bx, b_d0, b_l0, b_d1, b_l = DET["bnc"]
    bnc = _cyl(b_d0 / 2, (bx, y1 - 0.5, zc), (0, 1, 0), b_l0 + 0.5).fuse(_cyl(b_d1 / 2, (bx, y1, zc), (0, 1, 0), b_l))
    cx, c_d0, c_d1, c_l = DET["cap"]
    cap = cq.Solid.makeCone(c_d0 / 2, c_d1 / 2, c_l + 0.5, V(cx, y1 - 0.5, zc), V(0, 1, 0))
    return _fuse([h, boss, can, bnc, cap])


def det_hood(L_int=SM1L["SM1L20"]):
    """The hood: an SM1Lxx lens tube's inside thread run onto the DET10A2's SM1 boss up to the housing's face, in
    det10a2()'s frame (the tube from z 2.16 - L_int to 2.16, its male end beyond, toward the object)."""
    return sm1_tube(L_int, male_at="start").translate(V(0, 0, DET["boss"][1] - L_int))


def det_view(L_int=SM1L["SM1L20"]):
    """(half-angle in degrees, the mouth's distance in front of the photodiode): what the photodiode can see past the
    hood's mouth (the male end's Ø24.0 bore), taken from the diode's center."""
    mouth = L_int + SM1["male_l"] - DET["boss"][1] + DET["pd"]
    return math.degrees(math.atan(SM1["male_bore"] / 2 / mouth)), mouth


STEPFIX = dict(below=5.3, az=200.0, el=25.0, R=110.0, L_arm=20.0, s_clamp=11.0, hood="SM1L20")
# aimed 5.3 into the dump's Ø24 mouth, from 200 deg round (toward the box's -x front corner, clear of the water lines
# on +x) and 25 deg up, the photodiode 110 from the aim point: a TR75/M then reaches the clamp (68.6 needed) and the
# hood's mouth 50 from the beam's axis; steeper or farther needs a post longer than a TR75/M


def step_fixture_parts(target, floor_z, az_deg=STEPFIX["az"], el_deg=STEPFIX["el"], R=STEPFIX["R"],
                       s_clamp=STEPFIX["s_clamp"], L_arm=STEPFIX["L_arm"], hand=1.0, hood=STEPFIX["hood"]):
    """L9b at S2, in ft_model's frame: the DET10A2 with an SM1Lxx hood, its photodiode R from `target` (the dump's
    mouth) along a line az_deg round from +x and el_deg above the horizontal, looking back down that line; a TR30/M
    arm in its -y M4 tap, the SWC/M swivel clamp (its pivot horizontal, across the line of sight; hand = -1 mirrors it),
    and a TRxx/M post standing on the deck at floor_z (an M6 setscrew into a tap in MK-01, not drawn). Returns
    (rows, info)."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    out = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))        # target -> detector
    pd = along(target, out, R)
    O = along(pd, out, -DET["pd"])                                                     # the boss's face
    xl, yl, _ = frame(out)
    xl = _mul(hand, xl)
    det = place(det10a2(), O, out)                                                     # hand only mirrors the clamp
    tube = place(det_hood(SM1L[hood]), O, out)
    T0 = _add(O, _mul(PDA["y"][0], yl), _mul(DET["tap_z"], out))                      # the -y tap's mouth
    dvec = _mul(-1.0, yl)                                                              # out of the tap
    arm = place_xz(tr_post(L_arm), along(T0, dvec, L_arm), xl, _mul(-1.0, dvec))       # stud into the tap
    zB = _cross(xl, dvec)
    Q0 = _add(along(T0, dvec, s_clamp), _mul(SWC["pivot_to_bore"], zB), _mul(-SWC["bore_x"], xl))
    halfB = place_xz(swc_half("B"), Q0, xl, zB)
    zA = _cross(xl, (0.0, 0.0, 1.0))
    halfA = place_xz(swc_half("A"), Q0, xl, zA)
    pA = _add(Q0, _mul(-SWC["bore_x"], xl), _mul(-SWC["pivot_to_bore"], zA))
    need = pA[2] + SWC["depth"] / 2 + 3.0 - floor_z
    L_post = next((L for L in TR_LENGTHS if L >= need), None)
    if L_post is None:
        raise ValueError(f"the step-response post needs {need:.1f} mm, longer than a TR75/M")
    post = tr_post(L_post).translate(V(pA[0], pA[1], floor_z))
    view, mouth = det_view(SM1L[hood])
    rows = [(f"Step-response detector: Thorlabs DET10A2 with an {hood} hood (L9b)", _comp([det, tube]), "thor", "L9b",
             1.0),
            (f"Step-response detector's post: TR{L_post:.0f}/M on the deck, SWC/M swivel clamp, "
             f"TR{L_arm:.0f}/M arm (L9b)", _comp([post, halfA, halfB, arm]), "alu_dark", "L9b", 1.0)]
    info = dict(pd=pd, O=O, out=out, post_xy=(pA[0], pA[1]), post_len=L_post, post_need=need, view_deg=view,
                mouth=along(pd, out, -mouth), seen_r=R * math.tan(math.radians(view)), bnc_dir=yl)
    return rows, info

BENCH = dict(pico=(535.0, -125.0), ledd=((150.0, -320.0), (290.0, -320.0)))   # x 290, not 540: beside #352's
# interlock station's left end (IDEC FB3W-413Z at x 360-560), as #352 found on its test merge (#363); #409: side by
# side along the bench's front, both in front of the right front post's foot plate (from y -235.8)


def bench_parts(zb):
    """MON8, MON10 and the LED drivers on the bench (z = zb its top): the PicoScope where ft_model's envelope was, its
    USB cable to the PC (MON8b), the closed-loop box on its shelf on top of it (front panels both to -y), the two
    LEDD1B drivers beside the safety relay box."""
    px, py = BENCH["pico"]
    rows = [("Digitizer: PicoScope 4824A (MON8)", picoscope_4824a().translate(V(px, py, zb)), "blue", "MON8", 1.0)]
    rows += usb_cable_parts(px, py, zb)[0]
    rows.append(("Closed-loop box shelf: 1.6 mm 5052, bent, on the PicoScope's corner pads (MON10)",
                 mon10_shelf().translate(V(px, py, zb)), "alu_dark", "MON10", 1.0))
    for name, shp in mon10_box().items():
        col = "alu" if "Hammond" in name or "lid" in name else ("pcb" if "board" in name or "Pitaya" in name else "black")
        rows.append((name, shp.translate(V(px, py, zb + PICO["H"] + SHELF["t"])), col, "MON10", 1.0))   # on the shelf
    ld = [ledd1b().translate(V(x, y, zb)) for x, y in BENCH["ledd"]]
    rows.append(("LED drivers: Thorlabs LEDD1B (2), for MON2 and MON3", _comp(ld), "thor", "MON2", 1.0))
    return rows


def light_emitter(lg, wall_t):
    """The MCWHL7's emitter in ft_model's frame (no geometry built): where light_parts() puts it."""
    n = (-1.0, 0.0, 0.0) if lg["n"] == "-x" else (0.0, -1.0, 0.0)
    u = tuple(lg["u"])
    O = along(tuple(lg["port_in"]), u, (wall_t + 1.0) / _dot(u, n))
    _, s_end = mk21a_stations(lg["el"])
    return along(O, u, s_end + SM1T2["ring_t"] + MCW["emitter_z"])
