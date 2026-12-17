"""CuDED-1 electrical cabinet P12 (issue 521): the enclosure, the main disconnect, the branch breakers (schedule worked
out below from `custom-ded/design/power_budget.py`), the contactors, the safety and force-guided relays, the 24 V and
48 V supplies, DIN rails, terminals, duct, cable glands, the door devices, and the buck-boost transformer for a Raycus
laser on 208 V.

    python custom-ded/cad/lower_bay/cabinet.py        # build every part, print the table and the breaker schedule,
                                                      # check the assembly for overlaps, write /tmp/lb-cabinet/

Frames
------
- **Cabinet frame** (`cabinet_assembly()`, the enclosure's own `build`): machine orientation, X right, Y toward the
  machine's back, Z up; the origin at the enclosure body's front-bottom-left outside corner. The body spans X 0..609.6,
  Y 0..203.2 (its front flange's outer face at Y 0), Z 0..H; the door's outer face is at Y -27.1, and the two channel
  feet stand at Z -80..0.
- **Panel frame** (inside this file only): x right, y up, z out of the enclosure's back face toward the door; the
  body's lower-left back corner at the origin (the LPBF's `enclosures.py` frame). `_to_cab()` maps it to the cabinet
  frame: X = x, Y = D - z, Z = y.
- **DIN frame** (every DIN device's own `build`): x along the rail (the device from x 0 to its width), y up the panel
  (the rail's center line at y 0), z out of the panel (the panel's face at z 0, the TS35 rail's top at z 7.5).
- **Panel-device frame** (LRS-350, switch body, reserved blocks): x, y on the mounting face as in the DIN frame, the
  mounting face at z 0, the device toward +z.
- **Door-device frame** (PID controller, disconnect handle): the door's outer face at z 0, the operator's side +z,
  x right and y up as seen from the front; origin on the device's axis.
- **Transformer frame**: wall-mount, the mounting face at y 0 (the wall behind at +y), the body toward -y, z up from its
  bottom, x centered.

Sources and grades: each part's `Bought` record. Vendor files were read into /tmp/vendor-cad/lower-bay/ on 2026-12-17
and are never committed. Where a STEP was read, its numbers were measured with `cq.importers.importStep` and the solid
here is redrawn from them (grade A when the redrawn outline and ports agree with the STEP within ~1 mm).
"""
from __future__ import annotations

import importlib.util
import math
import sys
import time
from functools import partial
from pathlib import Path

import cadquery as cq

try:
    from .common import IN, Bought, Port, Source, box, compound, cyl, place
except ImportError:                                            # run as a script
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from lower_bay.common import IN, Bought, Port, Source, box, compound, cyl, place

HERE = Path(__file__).resolve().parent
READ = "2026-12-17"
V = cq.Vector
RAIL_H = 7.5                     # TS35 x 7.5 rail: its top 7.5 off the panel (EN 60715)
BODY_Z0 = 172.0                  # main session: the cabinet body's bottom at machine Z 172 (feet on the floor pan)
RACK_BODY_Z0 = 132.0             # rack variant: the 20 in. body on 40 mm tube feet, its top at Z 640 (cross members at 650)
Z_DEVICES_MIN = 400.0            # IEC 60204-1 11.2.1: maintained/adjusted devices 0.4-2.0 m above the servicing level
Z_TERMINALS_MIN = 200.0          # IEC 60204-1 11.2.1: terminals at least 0.2 m
Z_OPERATOR_MIN = 600.0           # IEC 60204-1 10.1.2: operator control devices at least 0.6 m


# ------------------------------------------------------------------------------------------------ sources
def _src(url, what, sha="", size=0, note=""):
    return Source(url=url, what=what, read_utc=READ, sha256=sha, size=size, note=note)


ADC = "https://ftp.automationdirect.com/support/drawings/3d/step/"
S = {
    "sag24": _src("https://www.saginawcontrol.com/wczip/sce-24h2408lp.zip",
                  "maker STEP (SCE-24H2408LP.stp in Saginaw's CAD zip, with the sales drawing)",
                  "b7463fb17931ea0408f7f1994aa11efda4744747090f90277423c5559d24684f", 21541492),
    "sag20": _src("https://www.saginawcontrol.com/wczip/sce-20h2408lp.zip",
                  "maker STEP (SCE-20H2408LP.stp in Saginaw's CAD zip, with the sales drawing)",
                  "771af8a695a2f3d504a4ed85420e457440678cc719b5bbfc01939e4d3529617a", 22098253),
    "lpbf_cab": _src("https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/"
                     "desktop-lpbf/cad/vendor/electronics/catalog.py",
                     "the LPBF's measurements of the same Saginaw STEP (SPEC['cabinet'], #407), ported"),
    "sirco": _src(ADC + "22013006.STEP", "maker STEP (AutomationDirect, Socomec 22013006)",
                  "0f92e54737d3fb1b12abb5896dfb61d9a56f8e73701c2e0881889b917deb11fa", 785162),
    "sirco_dwg": _src("https://cdn.automationdirect.com/static/drawings/2d/22013006.pdf", "2D drawing",
                      "43739efb597faebc59b510dacb5651371c7f3eff3fe5d9b45fce73c2e0e5aa3a", 109835),
    "sirco_cat": _src("https://cdn.automationdirect.com/static/specs/sircomul98compactnf.pdf",
                      "AutomationDirect catalog pages (SIRCO M UL 98 compact: parts, prices, dimensions)",
                      "fe1504601d12e1e423f2ec717a31f1204db66ae03c7b188e89f4f58568db0f1c", 2852122),
    "s0h": _src(ADC + "14841111.STEP", "maker STEP (AutomationDirect, Socomec 14841111 S0 handle)",
                "2b7593a47b85dd4132cd27994757890430579320445dd42cc82a3a9d12db226e", 16386979),
    "s0h_dwg": _src("https://cdn.automationdirect.com/static/drawings/2d/14841111.pdf", "2D drawing (37.0 proud, dia. 71)",
                    "873887b98a7402ee53d125292defdcc63b615c1b43c6af6ca00131950d0464ef", 89152),
    "shaft": _src(ADC + "14070520.STEP", "maker STEP (shaft 14070520, 200 mm; 14070515 is the 150 mm one)",
                  "4374f81c12ff60961a2002e0198ef4f6ac5effd6ded326e831b5c9ed8c71c822", 26258),
    "faz": _src(ADC + "FAZ-C20-2-NA.STEP", "maker STEP (AutomationDirect, Eaton FAZ-C20/2-NA)",
                "090ed5497258a76af26d68df1436c0bbbe106123eb9caeb911b67225af8d8775", 3875168),
    "faz_cs": _src("https://cdn.automationdirect.com/static/specs/cutsheet/FAZ-C20-2-NA_cutsheet.pdf",
                   "cut sheet (480Y/277 VAC / 96 VDC, UL 489, 14 kA)",
                   "dfbe2f4918aef2af9fa09db95f4cd3d02a1b5ec4b1d68b3ad70220cc15e225ea", 166378),
    "cwbs12": _src(ADC + "CWBS12-33-30C03.STEP", "maker STEP (AutomationDirect, WEG CWBS12-33-30C03)",
                   "873c05899609c3d76d4e59c0a2e590d692e1e7ade114d1b867d07dd35a9e017a", 9409099),
    "cwbs12_cs": _src("https://cdn.automationdirect.com/static/specs/cutsheet/cwbs12-33-30c03_cutsheet.pdf",
                      "cut sheet (12 A, 7-1/2 hp, 24 VDC coil, 3 NO / 3 NC safety auxiliaries, 5 kA SCCR)",
                      "b3994b4e6b39ab68c41c8489588cfe897c5d2832803d8988086cf0edaa750068", 200887),
    "lpbf_weg": _src("https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/"
                     "desktop-lpbf/cad/vendor/electronics/catalog.py",
                     "the LPBF's side profile of the CWBS12 traced off AutomationDirect's vector 2D drawing "
                     "(fit/weg_cwbs12.py, IoU 0.9986 against the STEP), ported"),
    "cwb9": _src(ADC + "CWB9-11-30C03.STEP", "maker STEP (AutomationDirect, WEG CWB9-11-30C03)",
                 "54fb39f622a3d6943e9e5a8677d655ee037baa47182114af48154af620189995", 6645461),
    "cwb9_cs": _src("https://cdn.automationdirect.com/static/specs/cutsheet/cwb9-11-30c03_cutsheet.pdf",
                    "cut sheet (9 A, 5 hp)", "8d26dae7c04039918474be3ead87925d32738335d099e2194fd8659601893115", 224631),
    "g9se": _src("https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf",
                 "Omron data sheet, p. 12 (dimensions and terminal arrangement)",
                 "f6c7b523577c2c3eb6e6348d49572d0bc41d8ecd6fb088acc9da704cdc12dfda", 4656765),
    "g7sa": _src("https://cdn.shopify.com/s/files/1/0260/9931/8830/files/G7SA2A2BDC24-Omron-datasheet-44403762.pdf",
                 "Omron G7SA data sheet (a distributor's copy), pp. 3-4: relay 40 x 13 x 24 max, P7SA-10F socket",
                 "17c794f4b533e7fc3da616e5825d1c7025e4358987f720bdf5cf255e18268660", 586782),
    "p7sa": _src("https://www.farnell.com/datasheets/2340400.pdf",
                 "Omron Common Sockets data sheet (Farnell's copy), p. 21: P7SA-10F 22.5 x 72 (+9 tabs) x 60.5 max, "
                 "holes 80 x 14.5", "d78001e10c8c4434ea5bae4ab9cb0636c48daa56b1f466f5ce87628f983ef6fe", 11993294),
    "ndr": _src("https://www.meanwell.com/upload/pdf/NDR-240/NDR-240-3D.zip", "maker STEP (NDR-240-3D.stp)",
                "e160a0d6eaf66b31cb3c9dfce8c4d813c44d70d64264411c29275e419ba1e44b", 637838),
    "ndr_spec": _src("https://www.meanwell.com/Upload/PDF/NDR-240/NDR-240-SPEC.PDF",
                     "data sheet (63 x 125.2 x 113.5; 1.3 A at 230 VAC; inrush 35 A at 230 VAC)",
                     "a6300257810387315e337bf4be4ed96388abc91fa35532883ecb257cc6fecf0c", 715764),
    "ndr_man": _src("https://meanwell.com/Upload/PDF/NDR%20DIN%20rail.pdf",
                    "NDR installation manual: 5 mm left and right, 40 mm above, 20 mm below; input terminals down",
                    "943ad5de24c51951ded0b0eb3aaee0200417cc921687cfed13f7ab87b80aa244", 1023541),
    "lrs": _src("https://www.meanwell.com/upload/pdf/LRS-350/LRS-350-3D.zip", "maker STEP (LRS-350(N2).stp)",
                "9c460430d044c05f5b9ad522d542ed270ed848458f14164a8dc0993a17a2193c", 650409),
    "lrs_spec": _src("https://www.meanwell.com/Upload/PDF/LRS-350/LRS-350-SPEC.PDF",
                     "data sheet (215 x 115 x 30; 3.4 A at 230 VAC; inrush 60 A at 230 VAC)",
                     "ac3e7b8d27dcd72277b6bdbb208586a2343a635edf1ff578fffd131a31713f6f", 674002),
    "lrs_man": _src("https://www.meanwell.com/Upload/PDF/Enclosed_Type_EN.pdf",
                    "enclosed-type installation manual: fans and vents unobstructed, 10-15 cm from a heat source",
                    "3e40e59123e5c23d498a468e851f89e5a9d89d99fdbdc82fe8c19348294e4940", 1032314),
    "dnt12": _src(ADC + "DN-T12-A.STEP", "maker STEP (AutomationDirect DN-T12-A)",
                  "c9b6b81221237b4dc06ac948659e7f2b240d32b515a74dc754b248fa04b11fb0", 404589),
    "dng10": _src(ADC + "DN-G10.STEP", "maker STEP (AutomationDirect DN-G10)",
                  "80c62b9afb35c1ecde11dceaf6421db39b573cbcb29c96c764ea23d31700a62c", 698876),
    "dneb35": _src(ADC + "DN-EB35.STEP", "maker STEP (AutomationDirect DN-EB35 end bracket)",
                   "266324a61604ae7a9540508fed8692704ad3b73e6466572abea7259211cb7389", 2225968),
    "duct": _src("https://assets.rs-online.com/v1698728530/Datasheets/f03aeba461ef94bcd3dc6f1f9beb251c.pdf",
                 "Panduit Type G duct spec sheet (RS copy)",
                 "ce1bae637f6141859774dc0f75a7003e245d923cda44e10e83bc2ae1a4d3629d", 79005),
    "m16": _src("https://www.hummel.com/fileadmin/pim_import/Datenblaetter/1209160050_EN.pdf",
                "HUMMEL HSK-K M16 data sheet (cable 4-8, H 22, SW 19, thread 8)",
                "d8211aaa70fbe7eff036f9aa79bba68d67dbb046b4b0033cd35f7e93c1975453", 233251),
    "m20": _src("https://www.hummel.com/fileadmin/pim_import/Datenblaetter/1209200050_EN.pdf",
                "HUMMEL HSK-K M20 data sheet (cable 6-12, H 27, SW 24, thread 9)",
                "caea6769295d0add8dca61fd773d235987bb66a6cc3f3d47753440b93c397fa2", 240436),
    "m25": _src("https://www.hummel.com/fileadmin/pim_import/Datenblaetter/1209250050_EN.pdf",
                "HUMMEL HSK-K M25 data sheet (cable 13-18, H 31, SW 33, thread 11)",
                "9d533a42cba42f4aa9b52752b0ba01bc3a68dbf2fecb73050003777022612b73", 249321),
    "solo": _src(ADC + "SL4848-VR-D.STEP", "maker STEP (AutomationDirect SOLO SL4848-VR-D)",
                 "52697706ad23876e652a2d99e9b4bc4952d19ad9347e94b865f4401be97eabb2", 5150747),
    "t181051": _src("https://hubbellcdn.com/specsheet/T181051.pdf",
                    "Acme (Hubbell) spec sheet: 0.5 kVA, H 9.06 x L 4.2 x W 4.37 in, 15 lb, NEMA 3R, wall mount",
                    "0c55f38fdc6cbb26396b21b572df83a833651455277a329f84640fd4ae3db321", 56282),
    "t181052": _src("https://hubbellcdn.com/specsheet/T181052.pdf",
                    "Acme (Hubbell) spec sheet: 0.75 kVA, H 9.68 x L 4.51 x W 4.75 in, 19 lb",
                    "f8fcba78d0a2435363422a6215e8e366edcccfa7d728916741b978fff9c976f0", 56092),
    "t111683": _src("https://hubbellcdn.com/specsheet/T111683.pdf",
                    "Acme (Hubbell) spec sheet: 1 kVA, H 10.5 x L 5.13 x W 5.5 in, 24 lb",
                    "6c6f2d4efb1a74f2555b9efa5f02390452e8241a08ee4acc0bdf31ba540cbbb3", 56063),
    "t111684": _src("https://hubbellcdn.com/specsheet/T111684.pdf",
                    "Acme (Hubbell) spec sheet: 1.5 kVA, H 11.62 x L 5.13 x W 5.5 in, 30 lb",
                    "71e520ad0e76905b6f48100a19a7801069652fe4902070511598c3d92dc66394", 56089),
    "mesa": _src("http://www.mesanet.com/pdf/parallel/7i96sman.pdf", "Mesa 7I96S manual (no board size given)",
                 "0f707fa26ff04fb9b58005ffbbac27d249179ce206d1cfce78e71791730f932b", 364263),
    "upn": _src("https://www.en-standard.eu/din-en-10279-hot-rolled-steel-channels-tolerances-on-shape-dimensions-and-mass/",
                "EN 10279 / DIN 1026-1 UPN 80 section: h 80, b 45, tw 6, tf 8 (standard section table)"),
}


# ------------------------------------------------------------------------------------------------ small helpers
def prof_x(profile, w, x0=0.0):
    """A solid from a side profile [(y, z), ...], extruded w along +x from x0."""
    return cq.Workplane("YZ").polyline(profile).close().extrude(w).val().translate(V(x0, 0, 0))


def cut_all(s, cuts):
    cuts = [c for c in cuts if c is not None]
    if not cuts:
        return s
    return s.cut(cq.Compound.makeCompound(cuts))


def clip_recess(w, x0=0.0):
    """The recess in a DIN device's back that takes the rail (35.2 wide, from the panel to the rail's top)."""
    return box(x0 - 1.0, x0 + w + 1.0, -17.6, 17.6, -1.0, RAIL_H + 0.05)


def cylz_(x, y, z0, h, r):
    return cyl((x, y, z0), (0, 0, 1), r, h)


def _to_cab(shape, ports, D):
    """Panel frame -> cabinet frame: X = x, Y = D - z, Z = y (a +90 deg turn about x, then D along Y)."""
    return place(shape, ports, (0.0, D, 0.0), rx_deg=90.0)


def _xf(shape, ports, xyz=(0, 0, 0), rz=0.0):
    return place(shape, ports, xyz, rz_deg=rz)


# ================================================================================================ the enclosure
def sag_spec(h_in=24):
    """Saginaw SCE-<h>H2408LP (24 W x h H x 8 D in, NEMA 4/12, 14 ga) with its back panel SCE-<h>P24, in the panel frame.

    24 in: every number is the LPBF's measurement of Saginaw's STEP (#407), checked here against the same STEP (read
    2026-12-17): body 609.6 x 609.6 x 203.2, door 27.13 proud of the flange, panel 531.82 square at z 8.26..30.48,
    keyhole feet at x 76.2 / 533.4 reaching 31.75 past the top and bottom. 20 in: Saginaw's STEP for SCE-20H2408LP
    (read 2026-12-17) has the same section, door, hinges, clamps and feet with the height 508.0: its back panel is
    533.4 wide x 430.22 tall, the studs on 19.25 x 15.25 in. (the sales drawing), the door 24.6..483.4. The door's print
    pocket of the 20 in. box is placed from the STEP's solid (x 55.4..258.6), its height est.
    """
    W, D, t = 24 * IN, 8 * IN, 1.905
    H = h_in * IN
    dH = H - 24 * IN
    if h_in == 24:
        panel = (38.89, 38.89, 531.82, 531.82)
        studs = ((60.35, 60.35), (549.25, 60.35), (60.35, 549.25), (549.25, 549.25))
        pocket = (67.04, 84.19, 379.08, 396.23, 102.71, 356.71, 197.82, 2.03)
        pn = "Saginaw SCE-24H2408LP enclosure (24 x 24 x 8 in, NEMA 4/12) with SCE-24P24 back panel"
    else:
        panel = (38.1, 38.89, 533.4, 430.22)
        sx, sy = 19.25 * IN, 15.25 * IN
        x0, y0 = (W - sx) / 2, (H - sy) / 2
        studs = ((x0, y0), (x0 + sx, y0), (x0, y0 + sy), (x0 + sx, y0 + sy))
        pocket = (55.42, 72.57, 241.47, 258.62, 249.72, 414.82, 197.82, 2.03)
        pn = f"Saginaw SCE-{h_in}H2408LP enclosure ({h_in} H x 24 W x 8 D in, NEMA 4/12) with SCE-{h_in}P24 back panel"
    return dict(pn=pn, W=W, H=H, D=D, t=t, collar=(34.925, 223.84),
                door=(7.48, 586.6, 24.6, 585.0 + dH, 209.37, 230.33),
                gasket=(26.73, 582.43, 27.17, 582.43 + dH, 15.5, 221.31, 228.42, 5.588),
                pocket=pocket, panel=panel, panel_t=3.175, panel_z=(8.26, 30.48), panel_ret=50.8, studs=studs,
                stud=(8.39, 24.51, 13.09, 27.31, 9.53, 43.18), nut=(18.9, 8.5),
                feet=(76.2, 533.4), foot=(50.8, 63.5, 31.75, 5.08, 0.38), foot_hole=(11.13, 15.87),
                foot_bolt=(19.05, 9.5, 10.4, 17.0, 7.3),
                hinge_y=(120.65, H - 120.65), clamp_y=(122.55, H - 122.55), hasp_y=H / 2 - 1.9)


def enclosure_parts(h_in=24, glands=(), door_cuts=()):
    """The enclosure in the panel frame, as {name: solid}: body (with the gland holes cut), feet, studs, back panel,
    door (with its device cutouts), gasket, hinges, clamps and hasp. Ported from the LPBF's `wall_cabinet()`
    (desktop-lpbf/cad/vendor/electronics/enclosures.py), simplified: the print pocket is a plain hat section.
    glands: [(face, (u, v), hole_d)] with face "bottom" (u = x, v = z) or "right"/"left" (u = z, v = y).
    door_cuts: [solid] cut from the door."""
    s = sag_spec(h_in)
    W, H, D, t = s["W"], s["H"], s["D"], s["t"]
    c0, ctop = s["collar"]
    body = box(0, W, 0, H, 0, D).cut(box(t, W - t, t, H - t, t, D - t))
    body = body.cut(box(c0 + t, W - c0 - t, c0 + t, H - c0 - t, D - t - 1, D + 1))           # the opening
    body = body.fuse(box(c0, W - c0, c0, H - c0, D, ctop).cut(box(c0 + t, W - c0 - t, c0 + t, H - c0 - t, D - 1,
                                                                   ctop + 1)))             # the collar
    cuts = [box(585.26, 594.57, s["hasp_y"] - 9.4, s["hasp_y"] + 9.4, D - t - 1, D + 1)]    # the hasp's slot
    for face, (u, v), hole_d in glands:
        r = hole_d / 2
        if face == "bottom":
            cuts.append(cyl((u, -1, v), (0, 1, 0), r, t + 2))
        elif face == "right":
            cuts.append(cyl((W - t - 1, v, u), (1, 0, 0), r, t + 2))
        elif face == "left":
            cuts.append(cyl((-1, v, u), (1, 0, 0), r, t + 2))
    fw, fl, fout, ft, fgap = s["foot"]
    hd, hoff = s["foot_hole"]
    by, bd, bz, nd, nh = s["foot_bolt"]
    feet, hw = [], []
    for fx in s["feet"]:
        for top in (True, False):
            y0 = H + fout - fl if top else -fout
            f = box(fx - fw / 2, fx + fw / 2, y0, y0 + fl, -fgap - ft, -fgap)
            hy = H + hoff if top else -hoff
            hole = cyl((fx, hy, -fgap - ft - 1), (0, 0, 1), hd / 2, ft + 2)
            if not top:
                hole = hole.fuse(box(fx - hd / 2, fx + hd / 2, y0 - 1, hy, -fgap - ft - 1, -fgap + 1))
            feet.append(f.cut(hole))
            yb = H - by if top else by
            cuts.append(cyl((fx, yb, -1), (0, 0, 1), bd / 2 + 0.3, t + 2))
            hw.append(cyl((fx, yb, -fgap - ft), (0, 0, 1), bd / 2, bz + fgap + ft).fuse(
                cyl((fx, yb, t), (0, 0, 1), nd / 2, nh)))
    body = cut_all(body, cuts)
    px0, py0, pw, ph = s["panel"]
    pt, (pz0, pz1) = s["panel_t"], s["panel_z"]
    nd_, nz_, cd_, cz_, td_, tz_ = s["stud"]
    r_ = s["panel_ret"]
    panel = box(px0, px0 + pw, py0, py0 + ph, pz1 - pt, pz1)
    for b in (box(px0, px0 + pt, py0 + r_, py0 + ph - r_, pz0, pz1 - pt),
              box(px0 + pw - pt, px0 + pw, py0 + r_, py0 + ph - r_, pz0, pz1 - pt),
              box(px0 + r_, px0 + pw - r_, py0, py0 + pt, pz0, pz1 - pt),
              box(px0 + r_, px0 + pw - r_, py0 + ph - pt, py0 + ph, pz0, pz1 - pt)):
        panel = panel.fuse(b)
    panel = cut_all(panel, [cyl((x, y, pz1 - pt - 1), (0, 0, 1), 6.35, pt + 2) for x, y in s["studs"]])
    for x, y in s["studs"]:
        hw.append(cyl((x, y, t), (0, 0, 1), nd_ / 2, nz_ - t).fuse(cyl((x, y, nz_), (0, 0, 1), cd_ / 2, cz_ - nz_)).fuse(
            cyl((x, y, cz_), (0, 0, 1), td_ / 2, tz_ - cz_)).fuse(cyl((x, y, pz1), (0, 0, 1), s["nut"][0] / 2,
                                                                   s["nut"][1])))
    dx0, dx1, dy0, dy1, dz0, dz1 = s["door"]
    door = box(dx0, dx1, dy0, dy1, dz0, dz1).cut(box(dx0 + t, dx1 - t, dy0 + t, dy1 - t, dz0 - 1, dz1 - t))
    fx0, wx0, wx1, fx1, qy0, qy1, qz, qt = s["pocket"]
    face = dz1 - t
    pocket = box(fx0, wx0, qy0, qy1, face - qt, face)
    for b in (box(wx1, fx1, qy0, qy1, face - qt, face), box(wx0, wx0 + qt, qy0, qy1, qz, face),
              box(wx1 - qt, wx1, qy0, qy1, qz, face), box(wx0, wx1, qy0, qy0 + qt, qz, face),
              box(wx0, wx1, qy0, qy1, qz, qz + qt)):
        pocket = pocket.fuse(b)
    door = door.fuse(pocket)
    gx0, gx1, gy0, gy1, gw, gz0, gz1, gr = s["gasket"]
    gasket = box(gx0, gx1, gy0, gy1, gz0, gz1).cut(box(gx0 + gw, gx1 - gw, gy0 + gw, gy1 - gw, gz0 - 1, gz1 + 1))
    hinges, notches = [], []
    for hy in s["hinge_y"]:
        knuckle = box(6.0, 23.3, hy - 12.7, hy + 12.7, 211.1, 231.8)
        notches.append(knuckle)
        hinges.append(box(10.1, 34.0, hy - 32.5, hy + 32.5, D, 227.7).cut(
            box(12.1, 32.0, hy - 30.5, hy + 30.5, D + 2.0, 228.0)).fuse(knuckle).fuse(
            box(12.0, 26.7, hy - 44.9, hy + 44.9, 216.7, 221.7)).fuse(box(19.1, 31.8, hy - 21.55, hy + 21.55, 198.6, D - t)))
    door = cut_all(door, notches + list(door_cuts))
    clamps = []
    for cy_ in s["clamp_y"]:
        clamps.append(box(588.0, 607.6, cy_ - 7.95, cy_ + 7.95, D, 216.6).fuse(
            cyl((601.45, cy_, 216.6), (0, 0, 1), 6.45, 224.8 - 216.6)).fuse(
            cyl((588.35, cy_, 196.2), (0, 0, 1), 7.15, D - t - 196.2)))
    hy = s["hasp_y"]
    clamps.append(box(585.3, 594.6, hy - 16.7, hy + 16.7, 190.5, 229.5).cut(
        box(584.3, 595.6, hy - 10.4, hy + 10.4, 206.0, 226.3)).cut(box(584.3, 595.6, hy - 10.4, hy + 10.4, 190.0, D + 0.5)))
    tab = box(dx1, 607.6, hy - 33.8, hy + 33.8, 207.5, 210.7).cut(box(dx1 - 1, 596.6, hy - 18.0, hy + 18.0, 206.0, 212.0))
    return dict(body=body, feet=compound(*feet), studs=compound(*hw), panel=panel,
                door=compound(door, gasket, tab), hinges=compound(*hinges), clamps=compound(*clamps)), s


def build_enclosure(h_in=24):
    """The whole enclosure in the cabinet frame (body, door, hardware, back panel), no gland holes."""
    parts, s = enclosure_parts(h_in)
    shp = compound(*parts.values())
    return _to_cab(shp, {}, s["D"])


# ================================================================================================ made: channel feet
UPN80 = dict(h=80.0, b=45.0, tw=6.0, tf=8.0)


def build_channel_feet(depth=8 * IN, xs=(50.0, 514.6)):
    """Two UPN 80 channels (EN 10279) under the body, front to back, in the cabinet frame: Z -80..0, Y 0..depth, the
    webs outboard at X xs[0] and xs[1] + b - tw, flanges pointing inward; two M8 holes in each top flange (est.)."""
    u = UPN80
    out = []
    for i, x0 in enumerate(xs):
        if i == 0:
            web = box(x0, x0 + u["tw"], 0, depth, -u["h"], 0)
            fl = [box(x0, x0 + u["b"], 0, depth, -u["h"], -u["h"] + u["tf"]), box(x0, x0 + u["b"], 0, depth, -u["tf"], 0)]
        else:
            web = box(x0 + u["b"] - u["tw"], x0 + u["b"], 0, depth, -u["h"], 0)
            fl = [box(x0, x0 + u["b"], 0, depth, -u["h"], -u["h"] + u["tf"]), box(x0, x0 + u["b"], 0, depth, -u["tf"], 0)]
        c = web.fuse(fl[0]).fuse(fl[1])
        xc = x0 + u["b"] / 2
        c = cut_all(c, [cyl((xc, y, -u["tf"] - 1), (0, 0, 1), 4.5, u["tf"] + 2) for y in (40.0, depth - 40.0)])
        out.append(c)
    return compound(*out), {}


def build_tube_feet(depth=8 * IN, xs=(50.0, 514.6), a=40.0, t=3.0):
    """Rack variant: two 40 x 40 x 3 steel tubes (the frame's stock, design M1) under the body, front to back, in the
    cabinet frame: Z -40..0, Y 0..depth, at X xs[0] and xs[1] + 45 - 40, two M8 holes each (est.). The 20 in. body must
    stay under the rack variant's floor-plate cross members (machine Z 650), so its feet are 40 mm, not 80."""
    out = []
    for i, x0 in enumerate(xs):
        xa = x0 if i == 0 else x0 + 45.0 - a
        tb = box(xa, xa + a, 0, depth, -a, 0).cut(box(xa + t, xa + a - t, -1, depth + 1, -a + t, -t))
        tb = cut_all(tb, [cyl((xa + a / 2, y, -t - 1), (0, 0, 1), 4.5, t + 2) for y in (40.0, depth - 40.0)])
        out.append(tb)
    return compound(*out), {}


# ================================================================================================ DIN hardware
def build_din_rail(L=100.0):
    """TS35 x 7.5 steel rail, L long along x from 0, slotted 6.3 x 18 every 25 (AutomationDirect DN-R35S1 class; the
    LPBF's din_rail(), the slot pattern from AutomationDirect's drawing as the LPBF read it). DIN frame."""
    t = 1.0
    wi = 13.5 - t
    prof = [(-13.5, 0.0), (13.5, 0.0), (13.5, RAIL_H - t), (17.5, RAIL_H - t), (17.5, RAIL_H), (wi, RAIL_H),
            (wi, t), (-wi, t), (-wi, RAIL_H), (-17.5, RAIL_H), (-17.5, RAIL_H - t), (-13.5, RAIL_H - t)]
    s = prof_x(prof, L)
    cuts, x = [], 12.5
    while x + 9.0 <= L - 2:
        cuts.append(box(x - 9.0, x + 9.0, -3.15, 3.15, -1, t + 1))
        x += 25.0
    return cut_all(s, cuts), {}


def build_end_stop():
    """AutomationDirect DN-EB35 end bracket (its STEP: 9.0 along the rail, 58.0 across, 36.0 above the rail's top),
    the profile between those extents est. DIN frame."""
    prof = [(-29.0, RAIL_H), (29.0, RAIL_H), (29.0, RAIL_H + 8.0), (10.0, RAIL_H + 36.0), (-10.0, RAIL_H + 36.0),
            (-29.0, RAIL_H + 8.0)]
    s = prof_x(prof, 9.0)
    s = s.cut(cyl((4.5, 0, RAIL_H + 20), (0, 0, 1), 2.6, 30))
    return s, {}


TERM = {
    # AutomationDirect DN-T12-A feed-through (24-12 AWG, 20 A) and DN-G10 earth: the profile across the rail (y) and
    # out from the panel (z); the extents from their STEP files (DN-T12-A -24.78..22.2 x 36.0 above the rail top;
    # DN-G10 +-29.0 x 34.5), the slopes between est. (the LPBF's TERMINALS).
    "dn_t12": dict(w=5.0, profile=[(-24.78, RAIL_H), (22.2, RAIL_H), (22.2, 28.0), (13.0, 43.5), (-14.0, 43.5),
                                   (-24.78, 28.0)], screws=(-7.48, 7.48)),
    "dn_g10": dict(w=7.0, profile=[(-29.0, RAIL_H), (29.0, RAIL_H), (29.0, 26.0), (16.0, 42.0), (-16.0, 42.0),
                                   (-29.0, 26.0)], screws=(-8.0, 8.0)),
}


def build_terminal(kind="dn_t12"):
    """One terminal block in the DIN frame: its profile with two clamp-screw wells open to the front and the wire
    entries in its two slopes (one wire each side). Ports: the field side (-y) and the panel side (+y)."""
    t = TERM[kind]
    w = t["w"]
    s = prof_x(t["profile"], w - 0.05).cut(clip_recess(w))
    zt = max(z for _, z in t["profile"])
    cuts = [cyl((w / 2, y, zt - 13.0), (0, 0, 1), min(1.9, w / 2 - 0.6), 14.0) for y in t["screws"]]
    cuts += [box(0.8, w - 0.85, (y - 9.0 if y < 0 else y + 3.0), (y - 3.0 if y < 0 else y + 9.0), zt - 20.0, zt - 14.0)
             for y in t["screws"]]
    s = cut_all(s, cuts)
    ports = {"field": Port("field", (w / 2, min(t["screws"]) - 9.0, zt - 17.0), (0, -1, 0), f"{kind} clamp, 24-12 AWG", 4.0),
             "panel": Port("panel", (w / 2, max(t["screws"]) + 9.0, zt - 17.0), (0, 1, 0), f"{kind} clamp", 4.0)}
    return s, ports


def build_end_cover():
    """DN-T12 end cover, 1.5 thick (est.), the DN-T12-A profile."""
    return prof_x(TERM["dn_t12"]["profile"], 1.5).cut(clip_recess(1.5)), {}


def build_duct(L=100.0, w=32.0, d=53.8, t=2.0, slot=7.9, pitch=20.3):
    """Panduit G1X2LG6 slotted duct (1 x 2 in, 32 wide on the panel, 53.8 tall with its cover; the LPBF's reading of
    Panduit's spec sheet), along x from 0, on the panel (z 0): base, two slotted walls, cover. Panel-device frame,
    y centered on the duct."""
    base = box(0, L, -w / 2, w / 2, 0, t)
    walls = box(0, L, -w / 2, -w / 2 + t, t, d - 2.5).fuse(box(0, L, w / 2 - t, w / 2, t, d - 2.5))
    cuts, x = [], pitch / 2
    while x + slot / 2 < L:
        cuts.append(box(x - slot / 2, x + slot / 2, -w / 2 - 1, w / 2 + 1, 12.0, d - 2.5))
        x += pitch
    walls = cut_all(walls, cuts)
    cover = box(0, L, -w / 2 - 0.5, w / 2 + 0.5, d - 2.5, d)
    return compound(base, walls, cover), {}


# ================================================================================================ breakers
FAZ_PROFILE = [(-52.25, 2.0), (52.75, 2.0), (52.75, 51.5), (22.75, 51.5), (22.75, 67.5), (-22.25, 67.5),
               (-22.25, 51.5), (-52.25, 51.5)]


def build_faz(poles=2):
    """Eaton FAZ-NA miniature breaker (UL 489), DIN frame. The STEP of FAZ-C20/2-NA (AutomationDirect) measured: 105.0
    tall, 17.7 per pole (35.4 for 2 poles), body 69.3 deep from its back, the toggle to 73.04 (x 30..46.6 of the
    STEP's height axis: y -10.25..6.35 here); the LPBF's side profile (shoulders at z 51.5, front window 45 wide)
    with the back 2.0 off the panel, so the toggle's top is 75.04 from the panel as in the STEP. Terminal screws
    (dia. 7.15 heads) at y +33.25 / -32.75, z 49.3 (the LPBF, off the STEP). 1 pole: the 2-pole cut to 17.7 (the LPBF:
    AutomationDirect has no 1-pole STEP at the same address; B)."""
    w = 17.7 * poles
    body = prof_x(FAZ_PROFILE, w).cut(clip_recess(w))
    cuts, screws = [], []
    for k in range(poles):
        cx = 17.7 * k + 8.85
        for yy in (33.25, -32.75):
            cuts.append(cyl((cx, yy, 49.3 - 8.0), (0, 0, 1), 3.6, 12.0))
            screws.append(cyl((cx, yy, 49.3 - 8.0), (0, 0, 1), 3.2, 1.5))
            ye = 52.75 if yy > 0 else -52.25
            cuts.append(box(cx - 3.0, cx + 3.0, (ye - 12.0 if yy > 0 else ye - 1.0), (ye + 1.0 if yy > 0 else ye + 12.0),
                            30.0, 40.0))
    body = cut_all(body, cuts)
    toggle = box(1.5, w - 1.5, -10.25, 6.35, 60.0, 75.04)
    ports = {"line": Port("line", (w / 2, 52.75, 35.0), (0, 1, 0), "FAZ box terminal, line (top)", 5.0),
             "load": Port("load", (w / 2, -52.25, 35.0), (0, -1, 0), "FAZ box terminal, load (bottom)", 5.0)}
    return compound(body, *screws, toggle), ports


# ================================================================================================ contactors
# WEG CWBS12-33-30C03 side profile (y, z) in the DIN frame, traced by the LPBF off AutomationDirect's vector 2D drawing
# (catalog.SPEC["contactor"], fit/weg_cwbs12.py: 0.25 mm tolerance; its main body matches the STEP's silhouette at IoU
# 0.9986). The feet stand 2.5 off the panel and the front plate is 140.0 out; the front safety block (BFBS) starts at
# z 101.1 and is 42.0 wide; the STEP read here measures the body 44.8 wide x 78.4 tall x 101.15 deep (the block is not
# in the STEP).
CWB_PROFILE = [
    (40.16, 3.18), (36.21, 2.48), (15.16, 2.48), (15.43, 5.50), (16.28, 6.02), (19.11, 6.28), (19.11, 7.48),
    (15.41, 7.48), (15.36, 6.98), (10.86, 6.98), (10.81, 7.48), (3.13, 7.48), (1.88, 7.08), (-0.81, 7.48),
    (-17.59, 7.48), (-17.62, 6.25), (-16.64, 6.05), (-16.62, 5.30), (-18.92, 2.48), (-37.86, 2.50), (-37.86, 18.70),
    (-31.36, 18.75), (-31.36, 42.85), (-36.36, 42.90), (-36.36, 48.20), (-35.86, 48.25), (-35.86, 55.30),
    (-34.67, 55.40), (-37.24, 55.42), (-37.79, 57.78), (-38.06, 77.47), (-35.32, 79.03), (-27.72, 79.10),
    (-27.72, 79.78), (-26.92, 80.30), (-26.74, 94.22), (-22.92, 95.68), (-14.26, 95.70), (-14.24, 100.10),
    (-14.87, 100.15), (-14.87, 101.10), (-15.22, 101.22), (-16.87, 110.45), (-21.47, 115.05), (-21.44, 137.20),
    (-16.89, 137.20), (-16.84, 138.60), (-6.97, 140.00), (9.06, 140.00), (18.96, 138.60), (19.01, 137.20),
    (23.58, 137.18), (23.58, 115.05), (18.98, 110.45), (18.18, 105.78), (22.16, 105.70), (22.18, 102.65),
    (18.68, 102.62), (17.28, 101.12), (16.78, 101.10), (16.58, 95.70), (25.24, 95.68), (28.98, 94.28), (29.24, 80.30),
    (30.04, 79.78), (30.04, 79.10), (37.61, 79.03), (40.36, 77.55), (40.18, 58.38), (39.56, 55.42), (36.98, 55.40),
    (38.18, 55.30), (38.18, 48.25), (38.68, 48.20), (38.68, 42.90), (33.68, 42.85), (33.68, 9.55), (40.16, 9.52)]
CWB_SCREWS = ((8.4, 33.43, 75.73), (22.4, 33.43, 75.73), (36.4, 33.43, 75.73), (7.25, 21.16, 92.35),
              (17.35, 21.16, 92.35), (37.55, 21.51, 92.37), (7.25, -18.84, 92.35), (17.35, -18.84, 92.35),
              (37.55, -19.19, 92.37), (8.4, -31.11, 75.73), (22.4, -31.11, 75.73), (36.4, -31.11, 75.73))


def build_cwb(safety_block=True):
    """WEG CWB contactor, DIN frame. safety_block=True: CWBS12-33-30C03 (the profile to the front plate at 140.0 and the
    BFBS block's 1.7 tab, overall 141.7, the block 42.0 wide from z 101.1). False: CWB9-11-30C03, the same frame cut at
    the STEP's front, z 2.5 + 98.65 = 101.15 (its STEP: 98.65 deep, 78.4 tall, 44.8 wide; the CWB9 body matches the
    CWBS12's within 0.5 mm, both STEPs read here). 12 terminal screws (dia. 5.8) in wells open to the front; the
    block's 8 screws at z 133. Ports: line (top), load (bottom), coil."""
    w = 44.8
    s = prof_x(CWB_PROFILE, w).cut(clip_recess(w))
    if safety_block:
        s = s.cut(box(-1, 1.4, -50, 50, 101.1, 150)).cut(box(43.4, 46, -50, 50, 101.1, 150))
        s = s.fuse(box(33.8, 40.8, -0.69, 2.81, 140.0, 141.7))
    else:
        s = s.intersect(box(-1, 46, -50, 50, -1, 101.15))
    cuts, heads = [], []
    for (x, y, z) in CWB_SCREWS:
        cuts.append(cyl((x, y, z - 5.0), (0, 0, 1), 3.3, 30.0))
        heads.append(cyl((x, y, z - 5.0), (0, 0, 1), 2.9, 2.0))
    if safety_block:
        for x in (7.25, 17.33, 27.45, 37.57):
            for y in (13.56, -11.43):
                cuts.append(cyl((x, y, 126.0), (0, 0, 1), 4.0, 20.0))
                heads.append(cyl((x, y, 126.0), (0, 0, 1), 2.9, 2.0))
    s = cut_all(s, cuts)
    ports = {"line": Port("line", (w / 2, 40.0, 70.0), (0, 1, 0), "L1-L3 box terminals (top)", 5.0),
             "load": Port("load", (w / 2, -37.9, 70.0), (0, -1, 0), "T1-T3 box terminals (bottom)", 5.0),
             "coil": Port("coil", (w / 2, 21.2, 98.0), (0, 1, 0), "A1/A2 24 VDC coil", 2.5)}
    return compound(s, *heads), ports


# ================================================================================================ relays
def build_g9se():
    """Omron G9SE-201 safety relay, DIN frame: 17.5 wide, 124 tall, 109 deep from its back on the rail's top to the
    front (Omron's data sheet p. 12; 111.6 with the rail latch), 3 mm chamfers at the front corners (est.). The push-in
    terminal holes on the front (positions the LPBF measured off the same drawing at 300 dpi, est. +-1) and the LED
    window. The screw-mount tabs (holes 133 apart) are pushed in on the rail and not drawn."""
    w, zf = 17.5, RAIL_H + 109.0
    prof = [(-62.0, RAIL_H), (62.0, RAIL_H), (62.0, zf - 3.0), (59.0, zf), (-59.0, zf), (-62.0, zf - 3.0)]
    s = prof_x(prof, w).cut(clip_recess(w))
    holes = [(6.4, y) for y in (20.6, 13.2, 5.6, -1.8, -9.3, -40.3, -49.0)] + \
            [(11.1, y) for y in (16.8, 9.4, 1.9, -5.5, -13.0, -44.0, -52.7)]
    s = cut_all(s, [cyl((x, y, zf - 6.0), (0, 0, 1), 2.15, 7.0) for x, y in holes])
    led = box(2.0, 15.5, 29.5, 59.0, zf, zf + 1.0)
    ports = {"io": Port("io", (w / 2, 0.0, zf + 5.0), (0, 0, 1), "push-in terminals on the front (A1, A2, T11-T33, 13-24)", 2.0)}
    return compound(s, led), ports


def build_g7sa():
    """Omron G7SA-3A1B (24 VDC) force-guided relay on a P7SA-10F socket, DIN frame. Socket 22.5 wide x 72 tall, a 9 mm
    screw tab at each end (holes dia. 4, 80 apart along the rail's normal, 14.5 apart across: the top tab at the left,
    the bottom at the right); the relay 40 x 13 x 24 max (G7SA data sheet p. 3); overall 60.5 max from the back with
    the release levers (p. 4). The socket's own height (28, with a 35 seat under the relay) and its back on the rail
    are est. from the side view. 10 M3.5 terminal screws (5 per end) in wells."""
    w = 22.5
    base = box(0, w, -36.0, 36.0, 1.0, 28.0).cut(clip_recess(w))
    seat = box(2.0, w - 2.0, -21.0, 21.0, 28.0, 35.0)
    tabs = box(0, 9.0, 36.0, 45.0, 1.0, 4.0).cut(cyl((4.0, 40.0, 0), (0, 0, 1), 2.0, 6)).fuse(
        box(13.5, w, -45.0, -36.0, 1.0, 4.0).cut(cyl((18.5, -40.0, 0), (0, 0, 1), 2.0, 6)))
    relay = box((w - 13.0) / 2, (w + 13.0) / 2, -20.0, 20.0, 35.0, 59.0)
    levers = box(6.0, 16.5, 21.0, 23.0, 28.0, 60.5).fuse(box(6.0, 16.5, -23.0, -21.0, 28.0, 60.5))
    pts = [(3.75, 31.0), (11.25, 31.0), (18.75, 31.0), (3.75, 24.5), (18.75, 24.5)]
    pts += [(x, -y) for x, y in pts]
    base = cut_all(base, [cyl((x, y, 20.0), (0, 0, 1), 2.6, 9.0) for x, y in pts])
    heads = [cyl((x, y, 20.0), (0, 0, 1), 2.2, 1.5) for x, y in pts]
    ports = {"top": Port("top", (w / 2, 36.0, 20.0), (0, 1, 0), "M3.5 screw terminals (coil, 23-24, 33-34)", 2.5),
             "bottom": Port("bottom", (w / 2, -36.0, 20.0), (0, -1, 0), "M3.5 screw terminals (11-12, 43-44)", 2.5)}
    return compound(base, seat, tabs, relay, levers, *heads), ports


# ================================================================================================ supplies
def build_ndr240():
    """Mean Well NDR-240-24 (24 V 10 A, DIN), DIN frame. From Mean Well's STEP: 63.0 wide, the body 124.0 tall and
    113.25 deep from its front (Mean Well's 113.5), the DIN clip block 54 wide x 10 deep behind it. The rail sits at the
    clip's middle (y 0 here = STEP z -3.65), so the body spans y -46.35..77.65 (est. +-5: Mean Well's drawing does not
    dimension it); the clip block's back on the rail's top (est.), the front 130.75 off the panel. TB1 (FG, N, L) at
    the bottom end, TB2 (-V, -V, +V, +V) at the top end, each 25.5 x 12.5 under the front (STEP), screws from the
    front. Clearances (installation manual): 5 left and right, 40 above, 20 below; input terminals down."""
    w = 63.0
    zb, zf = RAIL_H + 10.0, RAIL_H + 10.0 + 113.25
    clip = box(4.5, 58.5, -42.25, 42.25, RAIL_H, zb).cut(clip_recess(w))
    body = box(0, w, -46.35, 77.65, zb, zf)
    pockets = [box(18.0, 46.0, 63.0, 78.0, zf - 22.0, zf + 1), box(18.0, 44.0, -47.0, -32.0, zf - 22.0, zf + 1)]
    body = cut_all(body, pockets)
    tb2 = box(20.02, 45.52, 64.15, 76.65, zf - 21.7, zf - 4.0)
    tb1 = box(19.47, 42.47, -46.10, -33.60, zf - 21.7, zf - 4.0)
    tb2 = cut_all(tb2, [cyl((20.02 + 3.2 + 6.375 * k, 70.4, zf - 12.0), (0, 0, 1), 1.6, 9.0) for k in range(4)])
    tb1 = cut_all(tb1, [cyl((19.47 + 3.8 + 7.67 * k, -39.85, zf - 12.0), (0, 0, 1), 1.6, 9.0) for k in range(3)])
    pot = cyl((52.0, 55.0, zf), (0, 0, 1), 2.5, 1.0)
    ports = {"ac_in": Port("ac_in", (31.0, -46.35, zf - 12.0), (0, -1, 0), "TB1 FG/N/L screw terminals", 3.0),
             "dc_out": Port("dc_out", (32.8, 77.65, zf - 12.0), (0, 1, 0), "TB2 -V -V +V +V screw terminals", 3.0)}
    return compound(clip, body, tb1, tb2, pot), ports


def build_lrs350():
    """Mean Well LRS-350-48 (48 V 7.3 A, enclosed), panel-device frame: 215 x 115 x 30.9 from Mean Well's STEP, lying
    on its base (z 0 on the mounting face): the base plate, the U cover to z 30.9, the 9-way terminal block at the x 0
    end (x 2.5..17.2, y 4.5..91.5, z 8.6..23.6: STEP), its screws from the top, the 60 mm fan under the cover at the
    far end (x 137.4..197.4, y 48.3..108.3: STEP) with its grille. Four M4 holes in the base (32.5 / 182.5 x 32.5 /
    82.5: the LPBF's reading of the data sheet's drawing)."""
    L, Wd, Ht = 215.0, 115.0, 30.9
    base = box(0, L, 0, Wd, 0, 1.5)
    cover = box(15.0, L, 0, Wd, 1.5, Ht).cut(box(16.0, L - 1.0, 1.0, Wd - 1.0, 1.5, Ht - 1.0))
    endw = box(0, 15.0, 0, Wd, 1.5, 7.0)
    tb = box(2.5, 17.2, 4.5, 91.5, 8.6, 23.6)
    tb = cut_all(tb, [cyl((10.0, 9.4 + 9.5 * k, 16.0), (0, 0, 1), 1.9, 8.0) for k in range(9)])
    fan = cyl((167.4, 78.3, 13.5), (0, 0, 1), 29.0, 15.0)
    grille = cut_all(box(137.4, 197.4, 48.3, 108.3, Ht - 1.0, Ht), [cyl((167.4, 78.3, Ht - 2), (0, 0, 1), r, 3)
                                                                      for r in (26.0,)])
    holes = [cyl((x, y, -1), (0, 0, 1), 2.0, 3) for x in (32.5, 182.5) for y in (32.5, 82.5)]
    base = cut_all(base, holes)
    ports = {"terminals": Port("terminals", (0.0, 48.0, 16.0), (-1, 0, 0), "9-way screw block (L, N, FG, -V x3, +V x3)", 3.0),
             "fan": Port("fan", (167.4, 78.3, Ht), (0, 0, 1), "fan intake (keep clear)", 60.0)}
    return compound(base, cover, endw, tb, fan, grille), ports


# ================================================================================================ main disconnect
def build_sirco(shaft_to=100.0):
    """Socomec SIRCO M 22013006 (UL 98 non-fusible, 60 A, 3 poles, 600 VAC), panel-device frame: from its STEP, the
    body 78.8 wide (3 poles) x 142.7 tall x 64.0 deep; the drawing: 75.0 to the shaft coupling, 2 x M5 holes 131.4
    apart (on the body's vertical center line, est.), box terminals top (line) and bottom (load). The square shaft
    14070515/14070520 (the STEP: 11.67 x 5.0 section) from the coupling to z = shaft_to. Origin: the body's center on
    the mounting face; the shaft on x = y = 0 (est.: the drawing shows the shaft central)."""
    W, Hh, Dd = 78.8, 142.7, 64.0
    body = box(-W / 2, W / 2, -Hh / 2, Hh / 2, 0, Dd)
    body = cut_all(body, [box(-W / 2 + 4 + 26.3 * k, -W / 2 + 22.3 + 26.3 * k, y0, y1, 8.0, 40.0)
                          for k in range(3) for (y0, y1) in ((Hh / 2 - 16.0, Hh / 2 + 1.0), (-Hh / 2 - 1.0, -Hh / 2 + 16.0))]
                   + [cyl((0, yy, -1), (0, 0, 1), 2.75, 12.0) for yy in (65.7, -65.7)])
    hub = cyl((0, 0, Dd), (0, 0, 1), 13.0, 11.0)
    shaft = box(-5.835, 5.835, -2.5, 2.5, Dd + 11.0, max(shaft_to, Dd + 12.0))
    ports = {"line": Port("line", (0.0, Hh / 2, 24.0), (0, 1, 0), "L1-L3 box terminals, 60 A (top)", 10.0),
             "load": Port("load", (0.0, -Hh / 2, 24.0), (0, -1, 0), "T1-T3 box terminals (bottom)", 10.0)}
    return compound(body, hub, shaft), ports


def build_s0_handle():
    """Socomec S0 external handle 14841111 (red/yellow, NEMA 1/3R/12, lockable in OFF), door-device frame: the round
    escutcheon dia. 71.0 and the handle 37.0 proud of the door, the lever 88.0 long (AutomationDirect's drawing; the
    lever's section and the escutcheon's dome est. from its views), the shaft adapter 20 deep behind the door (est.).
    Shown in OFF (lever horizontal, toward -x)."""
    esc = cyl((0, 0, 0), (0, 0, 1), 35.5, 12.0)
    dome = cyl((0, 0, 12.0), (0, 0, 1), 24.0, 13.0)
    lever = box(-58.0, 30.0, -9.0, 9.0, 18.0, 37.0)
    neck = cyl((0, 0, -1.905), (0, 0, 1), 11.0, 1.905)
    back = cyl((0, 0, -22.0), (0, 0, 1), 16.0, 22.0 - 1.905 - 0.05)
    ports = {"shaft": Port("shaft", (0, 0, -22.0), (0, 0, -1), "S0 shaft adapter (shaft 14070515)", 11.7)}
    return compound(esc.fuse(dome).fuse(lever), neck, back), ports


# ================================================================================================ door devices
def build_solo():
    """AutomationDirect SOLO SL4848 (1/16 DIN) PID controller, door-device frame. Its STEP (SL4848-VR-D; the -LR-D with
    a 4-20 mA output for the cooling valve shares the housing): 48.77 square at the gasket, 89.41 overall; the bezel
    9.4 proud of the door and the case 44.7 square behind it (the LPBF's reading of the drawing); cutout 45 x 45."""
    bezel = box(-24.385, 24.385, -24.385, 24.385, 0, 9.4)
    disp = box(-18.0, 18.0, 1.0, 21.0, 9.4, 9.9)
    case = box(-22.35, 22.35, -22.35, 22.35, -(89.41 - 9.4), 0)
    term = box(-20.0, 20.0, -20.0, 20.0, -(89.41 - 9.4) - 0.0, -(89.41 - 9.4) + 6.0)
    ports = {"terminals": Port("terminals", (0, 0, -(89.41 - 9.4)), (0, 0, -1), "rear screw terminals", 3.0)}
    return compound(bezel, disp, case, term), ports


# ================================================================================================ glands
GLAND = {  # HUMMEL HSK-K (data sheets): thread, cable range, height above the wall, wrench size, thread length
    "M16": dict(d=16.0, cable=(4.0, 8.0), H=22.0, SW=19.0, GL=8.0, hole=16.5),
    "M20": dict(d=20.0, cable=(6.0, 12.0), H=27.0, SW=24.0, GL=9.0, hole=20.5),
    "M25": dict(d=25.0, cable=(13.0, 18.0), H=31.0, SW=33.0, GL=11.0, hole=25.5),
}


def build_gland(size="M20"):
    """HUMMEL HSK-K cable gland, frame: the wall's outer face at z 0, the gland toward +z, its thread into -z. The hex
    (SW across flats, 6 thick, est.), the dome to the data sheet's height H, the thread GL long through the wall and a
    locknut inside (SW, 5 thick, est.). The port is the dome's tip."""
    g = GLAND[size]
    r_hex = g["SW"] / 2 / math.cos(math.pi / 6)
    hexa = cq.Workplane("XY").polygon(6, 2 * r_hex).extrude(6.0).val()
    dome = cyl((0, 0, 6.0), (0, 0, 1), g["SW"] / 2 * 0.95, g["H"] - 6.0)
    thread = cyl((0, 0, -g["GL"]), (0, 0, 1), g["d"] / 2, g["GL"])
    nut = cq.Workplane("XY").polygon(6, 2 * r_hex).extrude(5.0).val().translate(V(0, 0, -1.905 - 5.0))
    bore = cyl((0, 0, -20), (0, 0, 1), g["cable"][1] / 2, 60)
    return compound(hexa.fuse(dome).cut(bore), thread.cut(bore), nut.cut(bore)), {
        "cable": Port("cable", (0, 0, g["H"]), (0, 0, 1), f"{size} HSK-K, cable {g['cable'][0]:g}-{g['cable'][1]:g} mm",
                      g["cable"][1])}


# ================================================================================================ buck-boost
BB = {  # Acme (Hubbell) 120 x 240 : 12/24 V single-phase encapsulated buck-boost, spec sheets (H, L, W in., lb)
    "T181051": dict(kva=0.5, H=9.06, L=4.2, W=4.37, lb=15, src="t181051"),
    "T181052": dict(kva=0.75, H=9.68, L=4.51, W=4.75, lb=19, src="t181052"),
    "T111683": dict(kva=1.0, H=10.5, L=5.13, W=5.5, lb=24, src="t111683"),
    "T111684": dict(kva=1.5, H=11.62, L=5.13, W=5.5, lb=30, src="t111684"),
}


def build_buckboost(pn="T181051"):
    """Acme encapsulated buck-boost transformer, transformer frame (mounting face y 0, body toward -y, z up from the
    bottom, x centered). The outline is the spec sheet's H x W (across the wall) x L (out from the wall); the wiring
    compartment's cover at the bottom front, a 7/8 in. knockout in its bottom and two mounting flanges with keyhole
    slots on the back are est. (the spec sheets give no detail; Acme's catalog drawing was not found)."""
    b = BB[pn]
    H, W, L = b["H"] * IN, b["W"] * IN, b["L"] * IN
    body = box(-W / 2, W / 2, -L, -3.0, 0, H)
    flange = cut_all(box(-W / 2 - 12.0, W / 2 + 12.0, -3.0, 0, H * 0.15, H * 0.85),
                     [cyl((sx * (W / 2 + 6.0), -4, zz), (0, 1, 0), 3.2, 6) for sx in (-1, 1) for zz in (H * 0.2, H * 0.8)])
    cover = box(-W / 2 + 6.0, W / 2 - 6.0, -L - 1.5, -L, 8.0, H * 0.33)
    ko = cyl((0, -L / 2, -1.0), (0, 0, 1), 14.0, 2.0)
    ports = {"leads": Port("leads", (0, -L / 2, 0.0), (0, 0, -1), "7/8 in. knockout (1/2 in. conduit), bottom (est.)", 12.0)}
    return compound(body.cut(ko), flange, cover), ports


# ================================================================================================ the breaker schedule
def _power_budget():
    p = HERE.parent.parent / "design" / "power_budget.py"
    spec = importlib.util.spec_from_file_location("cuded_power_budget", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


FAZ_RATINGS = (1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 32, 35, 40)   # FAZ-NA ratings used here (check stock)
WIRE_75C = ((15, "14 AWG"), (20, "12 AWG"), (30, "10 AWG"), (50, "8 AWG"), (65, "6 AWG"))  # NEC 310.16 75 C, 240.4(D)
CURVE_K = {"C": 5.0, "D": 10.0}     # magnetic trip, lower bound, x In (IEC 60898 / UL 489 supplementary curves)
NEC_430_248_208V = {0.25: 3.2, 0.333: 4.0, 0.5: 5.4}   # single-phase motor FLC at 208 V, NEC Table 430.248


def _next(r):
    for v in FAZ_RATINGS:
        if v >= r - 1e-9:
            return v
    return None


def _wire(a):
    for amps, awg in WIRE_75C:
        if a <= amps:
            return awg
    return "4 AWG"


def _pick(i_cont, inrush_pk=0.0, motor=False, i_max=None):
    """Smallest FAZ rating >= 125 % of the continuous current whose magnetic trip's lower bound (k x In x 1.414 as a
    peak) clears the inrush peak; C curve unless D gives a smaller rating; D for motors."""
    need = 1.25 * i_cont
    best = None
    for curve in (("D",) if motor else ("C", "D")):
        r = _next(max(need, inrush_pk / (CURVE_K[curve] * math.sqrt(2)) if inrush_pk else 0.0))
        if r is None or (i_max and r > i_max):
            continue
        if best is None or r < best[1]:
            best = (curve, r)
    return best


def breaker_schedule(verbose=True):
    """The branch breakers for scenario b' (a new 208 V 40 A two-pole circuit), loads from power_budget.py's LOADS and
    LASERS (continuous loads at 125 %, NEC 210.19/210.20; motors on D curves). Returns [dict] and prints the table."""
    pb = _power_budget()
    loads = {ld["key"]: ld for ld in pb.LOADS}
    lasers = {la["key"]: la for la in pb.LASERS}
    V208, VB = 208.0, 208.0 * (240.0 + 24.0) / 240.0          # the boost: 240 V primary + 24 V secondary in series
    rows = []

    def add(tag, what, poles, v, i, curve_amp, pn, wire_a=None, note="", contactor=""):
        curve, amp = curve_amp
        rows.append(dict(tag=tag, load=what, poles=poles, volts=v, amps=round(i, 2), amps_125=round(1.25 * i, 2),
                         curve=curve, rating=amp, part=pn.format(c=curve, a=amp), wire=_wire(wire_a or amp),
                         contactor=contactor, note=note))

    # Q1 laser. Raycus RFL-C1000: 4,000 W maximum consumption, 220 V +-10 % (the user guide, Tables 3 and 5, read by
    # the main session 2026-12-17); JPT YDFLC-1000: 3,000 W (power_budget.py). PF 0.95 (power_budget.py's estimate).
    p_r = 4000.0
    i_r = p_r / 0.95 / V208
    sel = _pick(i_r, inrush_pk=0.0)
    add("Q1", "Laser, Raycus RFL-C1000 (4,000 W max; through the buck-boost and K1)", 2, 208, i_r, sel,
        "Eaton FAZ-{c}{a}-2-NA", contactor="K1 WEG CWBS12-33-30C03 (AC-1 thermal 25 A, est.)",
        note=f"load {p_r / 0.95 / VB:.2f} A at {VB:.1f} V after the boost; the boost draws the same VA at 208 V; "
             "NEC 450.4(A) lets the autotransformer's input breaker be the next size above 125 % of its input current")
    la = lasers["L1000w"]
    i_j = la["wall"] / 0.95 / V208
    add("Q1 (alt.)", f"Laser, {la['label']} ({la['wall']:,} W, 220 VAC, no transformer)", 2, 208, i_j, _pick(i_j),
        "Eaton FAZ-{c}{a}-2-NA", contactor="K1 WEG CWBS12-33-30C03")
    la = lasers["L1500w"]
    i_15 = la["wall"] / 0.95 / V208
    add("Q1 (1.5 kW)", f"Laser, {la['label']} ({la['wall']:,} W): does not fit b' with the rest", 2, 208, i_15,
        _pick(i_15), "Eaton FAZ-{c}{a}-2-NA", contactor="K1 would need a CWBS18 or larger (AC-1 32 A, est.)",
        note="5.4 kW alone is 27.3 A, 85 % of b''s 32 A continuous limit; listed only for the transformer size")
    hl = loads["heater"]
    i = hl["max_w"] / hl["pf"] / V208
    add("Q2", f"Substrate heater ({hl['max_w']:,} W resistive)", 2, 208, i, _pick(i), "Eaton FAZ-{c}{a}-2-NA",
        contactor="K2 WEG CWBS12-33-30C03 (heater safety contactor; the Auber PID's SSR does the switching)")
    pl = loads["pump"]
    i_pb = pl["max_w"] / pl["pf"] / V208
    flc = NEC_430_248_208V[0.25]
    i = max(i_pb, flc)
    add("Q3", "Cooling pump motor (Procon 1/4 hp)", 2, 208, i, _pick(i, motor=True, i_max=2.5 * flc + 0.01),
        "Eaton FAZ-{c}{a}-2-NA", contactor="K4 WEG CWB9-11-30C03 (AC-3 9 A)",
        note=f"FLC {flc} A from NEC Table 430.248 (power_budget: {i_pb:.2f} A); breaker <= 250 % FLC (Table 430.52); "
             "needs overload protection (a thermally protected motor or a WEG RW17 overload relay, 2.8-4 A)")
    # 48 V drive supply: Mean Well LRS-350-48, 3.4 A typ. at 230 VAC, inrush 60 A cold start (its data sheet)
    i = 3.4 * 230.0 / V208
    add("Q4", "48 V drive supply, Mean Well LRS-350-48 (3 closed-loop NEMA 23 drives)", 2, 208, i, _pick(i, 60.0),
        "Eaton FAZ-{c}{a}-2-NA", contactor="K3 WEG CWBS12-33-30C03 (motion chain, safety relay 2)",
        note=f"power_budget motion {loads['motion']['max_w']} W -> {loads['motion']['max_w'] / 0.95 / V208:.2f} A; "
             "Mean Well's input current is used (no PFC)")
    i = 1.3 * 230.0 / V208
    add("Q5", "24 V control supply, Mean Well NDR-240-24", 2, 208, i, _pick(i, 35.0), "Eaton FAZ-{c}{a}-2-NA",
        note=f"power_budget controls {loads['controls']['max_w']} W; Mean Well 1.3 A typ. at 230 VAC, inrush 35 A")
    fd, ex = loads["feeders"], loads["extract"]
    va120 = fd["max_w"] / fd["pf"] + ex["max_w"] / ex["pf"]
    t_va = 750.0
    i = t_va / V208
    add("Q6", f"120 V loads through a 208:120 V {t_va:.0f} VA control transformer (feeders {fd['max_w']} W, "
              f"HEPA extractor {ex['max_w']} W: {va120:.0f} VA)", 2, 208, i,
        _pick(i, inrush_pk=12 * i * math.sqrt(2), i_max=1.67 * i + 0.01), "Eaton FAZ-{c}{a}-2-NA",
        note="PML X3W feeders are 120 VAC only and a two-pole 208 V circuit has no neutral; primary-only protection "
             "<= 167 % (NEC 450.3(B), 2-9 A); the transformer is not drawn (open question: a separate 120 V outlet "
             "would remove it)")
    i = fd["max_w"] / fd["pf"] / 120.0
    add("F1", "Powder feeders x 2 (120 V)", 1, 120, i, _pick(i), "Eaton FAZ-{c}{a}-1-NA")
    i = ex["max_w"] / ex["pf"] / 120.0
    add("F2", "HEPA extractor outlet (120 V)", 1, 120, i, _pick(i, motor=True), "Eaton FAZ-{c}{a}-1-NA")
    for tag, what, a in (("F3", "24 VDC safety circuits (G9SE x 2, K5, K6, e-stops, doors, key)", 1.5),
                         ("F4", "24 VDC I/O, gas solenoids, contactor coils (K1-K4)", 4.5),
                         ("F5", "24 VDC PC, Mesa 7I96S / 7I84U, O2 analyzer", 3.0),
                         ("F6", "24 VDC room O2 monitor, horn/strobe, stack light, 'laser in use' sign", 1.5)):
        add(tag, what, 1, 24, a, _pick(a), "Eaton FAZ-{c}{a}-1-NA",
            note="est. current; FAZ-NA DC rating 96 VDC for 2 poles (cut sheet), 48 VDC per pole est.")
    # the feeder: everything at its maximum vs. b''s 32 A continuous limit
    tot = (p_r / 0.95 + sum(ld["max_w"] / ld["pf"] for ld in pb.LOADS)) / V208
    man = (p_r / 0.95 + sum((ld["typ_w"] * 1.15 if ld.get("managed") else ld["max_w"]) / ld["pf"] for ld in pb.LOADS)) / V208
    summary = dict(total_strict_a=round(tot, 1), total_managed_a=round(man, 1), limit_a=32.0)
    if verbose:
        print("\nBreaker schedule, scenario b' (208 V 40 A two-pole; main disconnect Socomec 22013006, 60 A UL 98)")
        print(f"{'tag':<11} {'poles':>5} {'V':>4} {'I, A':>6} {'x1.25':>6} {'breaker':<20} {'wire':<7} load")
        for r in rows:
            print(f"{r['tag']:<11} {r['poles']:>5} {r['volts']:>4} {r['amps']:>6.2f} {r['amps_125']:>6.2f} "
                  f"{r['part']:<20} {r['wire']:<7} {r['load']}")
        print(f"feeder at 208 V with the 4.0 kW laser: {tot:.1f} A with every load at its maximum, {man:.1f} A with the "
              f"heater managed; b' allows 32.0 A continuous")
    return rows, summary


def buckboost_sizing(verbose=True):
    """Buck-boost (120 x 240 : 12/24 V, primaries in series and secondaries in series, boosting): output = 208 x 264 /
    240 = 228.8 V; the nameplate kVA = load amps x 24 V. Returns rows for the laser cases."""
    VB = 208.0 * 264.0 / 240.0
    out = []
    for label, w in (("Raycus RFL-C1000, 4,000 W max (user guide Tables 3, 5)", 4000.0),
                     ("JPT YDFLC-1000 class, 3,000 W (no transformer needed: 220 VAC)", 3000.0),
                     ("Raycus RFL-C020H (1.5 kW), 5,400 W max", 5400.0)):
        i = w / 0.95 / VB
        kva = i * 24.0 / 1000.0
        pn = next(k for k, b in BB.items() if b["kva"] >= kva)
        out.append(dict(case=label, load_w=w, v_out=round(VB, 1), load_a=round(i, 2), kva_needed=round(kva, 3),
                        unit=pn, unit_kva=BB[pn]["kva"], input_a=round(i * VB / 208.0, 2)))
    if verbose:
        print(f"\nBuck-boost, boost 208 -> {VB:.1f} V (120x240 : 12/24 V, 240 V primary + 24 V secondary in series)")
        for r in out:
            print(f"  {r['case']}: {r['load_a']} A at {r['v_out']} V -> {r['kva_needed']} kVA -> Acme {r['unit']} "
                  f"({r['unit_kva']} kVA); input {r['input_a']} A at 208 V")
    return out


# ================================================================================================ PARTS
def _b(key, name, maker, pn, grade, srcs, build, dims, notes, bom="", color="#8a8f96", mass=None, mass_src="",
       material=None):
    return Bought(key=key, name=name, maker=maker, part_number=pn, grade=grade, sources=[S[s] for s in srcs],
                  dims=dims, notes=notes, build=build, mass_kg=mass, mass_src=mass_src, bom_line=bom, color=color,
                  material=material)


PARTS = {}


def _reg(b):
    PARTS[b.key] = b
    return b


_reg(_b("enc_sce24", "Electrical cabinet, Saginaw SCE-24H2408LP with SCE-24P24 back panel", "Saginaw Control & "
        "Engineering", "SCE-24H2408LP + SCE-24P24", "A", ["sag24", "lpbf_cab"], partial(build_enclosure, 24),
        dict(W=609.6, H=609.6, D=203.2, door_proud=27.13, panel=(531.82, 531.82), panel_face_from_back=30.48,
             feet_x=(76.2, 533.4), feet_past_top_bottom=31.75),
        "Redrawn from the LPBF's measurements of Saginaw's STEP (#407), checked here against the same STEP: body, door, "
        "feet and back-panel extents agree to 0.1 mm. The print pocket's U-cut and the collar's lean are left out.",
        bom="C06", color="#c4c9ce", mass=29.0, mass_src="est. (14 ga steel, 24 x 24 x 8 in. with door and panel)"))
_reg(_b("enc_sce20", "Electrical cabinet, Saginaw SCE-20H2408LP with SCE-20P24 back panel (rack variant)", "Saginaw "
        "Control & Engineering", "SCE-20H2408LP + SCE-20P24", "A", ["sag20", "lpbf_cab"], partial(build_enclosure, 20),
        dict(W=609.6, H=508.0, D=203.2, door_proud=27.13, panel=(533.4, 430.22), studs_in=(19.25, 15.25)),
        "Saginaw's STEP for SCE-20H2408LP (read 2026-12-17): the same section as the 24 in. box at 508.0 tall; its sales "
        "drawing says 'subpanel not included' (order SCE-20P24, whose 533.4 x 430.2 outline is in the STEP).",
        bom="C06", color="#c4c9ce", mass=25.0, mass_src="est."))
_reg(_b("cab_feet", "Electrical cabinet feet, 2 x UPN 80 channel", "made (EN 10279 UPN 80 stock)", "UPN 80 x 203",
        "M", ["upn"], build_channel_feet, dict(h=80, b=45, tw=6, tf=8, length=203.2),
        "Made: two UPN 80 channels under the body, front to back, webs outboard; bolted to the body's bottom with two M8 "
        "each through sealed holes (est.). The main session's request: body bottom at machine Z 172 on 80 mm feet.",
        color="#5a5f66", mass=2 * 8.64 * 0.2032, mass_src="UPN 80: 8.64 kg/m (EN 10279)", material="steel"))
_reg(_b("cab_feet40", "Electrical cabinet feet, 2 x 40 x 40 x 3 steel tube (rack variant)", "made (frame stock)",
        "40 x 40 x 3 x 203", "M", [], build_tube_feet, dict(a=40, t=3, length=203.2),
        "Made: the frame's 40 x 40 x 3 tube (design M1), two lengths under the 20 in. body in the rack variant, so the "
        "body (machine Z 132-640) stays under the floor-plate cross members at Z 650 (issue 521 retry).",
        color="#5a5f66", mass=2 * 3.45 * 0.2032, mass_src="40 x 40 x 3 tube: 3.45 kg/m (est., EN 10219 table)",
        material="steel"))
_reg(_b("disc_22013006", "Main disconnect, Socomec SIRCO M 22013006 (UL 98, 60 A, 3 P)", "Socomec (AutomationDirect)",
        "22013006 + 14070515 shaft", "A", ["sirco", "sirco_dwg", "sirco_cat", "shaft"], build_sirco,
        dict(W=78.8, H=142.7, D=64.0, to_coupling=75.0, mount="2 x M5, 131.4 apart"),
        "Body from its STEP (78.8 x 142.7 x 64.0 measured); the hub and the terminal openings est. from the drawing. "
        "Rated 60 A for the 40 A two-pole feed (two poles used). $87 (AutomationDirect catalog page, read 2026-12-17).",
        bom="C07", color="#3a3d42", mass=0.6, mass_src="est."))
_reg(_b("disc_handle_s0", "Main disconnect handle, Socomec S0 14841111 (red/yellow, lockable)", "Socomec "
        "(AutomationDirect)", "14841111", "A", ["s0h", "s0h_dwg"], build_s0_handle,
        dict(escutcheon_d=71.0, proud=37.0, lever=88.0),
        "Outline from AutomationDirect's drawing (dia. 71, 37.0 proud, 88 long) and its STEP's extents; the lever's "
        "section est. Door-operated, padlockable in OFF; $29 (catalog page).", bom="C07", color="#d0302a"))
for poles in (1, 2):
    _reg(_b(f"faz_{poles}p", f"Breaker, Eaton FAZ-NA {poles}-pole (UL 489)", "Eaton (AutomationDirect)",
            f"FAZ-xx-{poles}-NA", "A" if poles == 2 else "B", ["faz", "faz_cs"], partial(build_faz, poles),
            dict(w=17.7 * poles, H=105.0, D=69.3, toggle_to=73.04),
            "2-pole from the STEP of FAZ-C20/2-NA (measured 105.0 x 35.4 x 73.04); every rating shares the housing. "
            + ("1-pole: the 2-pole profile at 17.7 wide (AutomationDirect publishes no 1-pole STEP there)." if poles == 1
               else ""), bom="C07", color="#e9e9e6"))
_reg(_b("cwbs12", "Contactor, WEG CWBS12-33-30C03 (safety, 24 VDC coil)", "WEG (AutomationDirect)", "CWBS12-33-30C03",
        "A", ["cwbs12", "cwbs12_cs", "lpbf_weg"], partial(build_cwb, True),
        dict(w=44.8, H=78.4, D=141.7, body_D=101.15),
        "Body from AutomationDirect's STEP (44.8 x 78.4 x 101.15 measured) and the LPBF's profile traced off the vector "
        "drawing (front safety block to 140.0 + 1.7 tab). Mirror contacts (3 NO / 3 NC) for the G9SE feedback loops.",
        bom="C07", color="#c4c7cb"))
_reg(_b("cwb9", "Contactor, WEG CWB9-11-30C03 (24 VDC coil)", "WEG (AutomationDirect)", "CWB9-11-30C03", "A",
        ["cwb9", "cwb9_cs", "lpbf_weg"], partial(build_cwb, False), dict(w=44.8, H=78.4, D=98.65),
        "Its STEP measured 44.8 x 78.4 x 98.65 (from 2.5 off the panel: 101.15, as the CWBS12's body); drawn as the "
        "CWBS12 profile cut at the STEP's front.", bom="C07", color="#c4c7cb"))
_reg(_b("g9se_201", "Safety relay, Omron G9SE-201", "Omron", "G9SE-201 DC24", "B", ["g9se"], build_g9se,
        dict(w=17.5, H=124.0, D=109.0, holes=133.0),
        "Outline from Omron's drawing (p. 12): 17.5 x 124 x 109 (111.6 with the latch); push-in holes est. +-1.",
        bom="S01", color="#2f3236"))
_reg(_b("g7sa_p7sa", "Force-guided relay, Omron G7SA-3A1B DC24 on P7SA-10F socket", "Omron",
        "G7SA-3A1B DC24 + P7SA-10F", "B", ["g7sa", "p7sa"], build_g7sa,
        dict(socket=(22.5, 72.0), tabs=9.0, depth=60.5, relay=(40, 13, 24), holes=(80.0, 14.5)),
        "Relay and socket outlines from Omron's drawings; the socket's internal steps est. K5 (cooling string) and K6 "
        "(room O2 interposing).", color="#3c4a7a"))
_reg(_b("ndr_240_24", "Supply 24 V, Mean Well NDR-240-24", "Mean Well", "NDR-240-24", "A", ["ndr", "ndr_spec", "ndr_man"],
        build_ndr240, dict(W=63.0, H=124.0, D=113.25, clip=10.0, clear=(5, 40, 20)),
        "From Mean Well's STEP (63.0 x 124.0 x 113.25 + 10 clip, terminal blocks measured); the rail's position in the "
        "clip est. (+-5).", bom="C05", color="#a7adb4"))
_reg(_b("lrs_350_48", "Supply 48 V, Mean Well LRS-350-48", "Mean Well", "LRS-350-48", "A", ["lrs", "lrs_spec", "lrs_man"],
        build_lrs350, dict(L=215.0, W=115.0, H=30.9),
        "From Mean Well's STEP of the LRS-350 case (215 x 115 x 30.9; terminal block and fan measured). On the "
        "cabinet's right side wall, 4 x M4 through the wall (est.).", bom="M04", color="#a7adb4"))
_reg(_b("din_rail", "DIN rail TS35 x 7.5", "AutomationDirect", "DN-R35S1", "B", ["lpbf_cab"], build_din_rail,
        dict(w=35.0, h=7.5, t=1.0, slots=(18.0, 6.3, 25.0)),
        "EN 60715 profile; slot pattern as the LPBF read AutomationDirect's drawing (DN-R35S1 STEP not public: 404).",
        bom="C07", color="#b8bcc0"))
_reg(_b("dn_eb35", "DIN end bracket, AutomationDirect DN-EB35", "AutomationDirect", "DN-EB35", "A",
        ["dneb35", "lpbf_cab"], build_end_stop, dict(w=9.0, across=58.0, height=36.0),
        "Extents from its STEP; the profile between est.", bom="C07", color="#3a3d42"))
_reg(_b("dn_t12", "Terminal block, AutomationDirect DN-T12-A (20 A)", "AutomationDirect", "DN-T12-A", "A",
        ["dnt12"], partial(build_terminal, "dn_t12"), dict(w=5.0, across=46.98, height=36.0),
        "Extents from its STEP; the slopes between est.", bom="C07", color="#8c9096"))
_reg(_b("dn_g10", "PE terminal, AutomationDirect DN-G10", "AutomationDirect", "DN-G10", "A", ["dng10"],
        partial(build_terminal, "dn_g10"), dict(w=7.0, across=58.0, height=34.5), "Extents from its STEP.",
        bom="C07", color="#d8c33a"))
_reg(_b("dn_end", "Terminal end cover (DN-T12 class)", "AutomationDirect", "DN-EC12 class", "B", ["dnt12"],
        build_end_cover, dict(w=1.5), "The DN-T12-A profile at 1.5 thick (est.).", bom="C07", color="#8c9096"))
_reg(_b("duct_g1x2", "Wiring duct, Panduit G1X2LG6 with cover", "Panduit", "G1X2LG6 + C1LG6", "B", ["duct", "lpbf_cab"],
        build_duct, dict(w=32.0, h=53.8, slot=7.9, pitch=20.3),
        "Outline as the LPBF read Panduit's spec sheet.", bom="C07", color="#bfc3bd"))
for g in GLAND:
    _reg(_b(f"gland_{g.lower()}", f"Cable gland HUMMEL HSK-K {g}", "HUMMEL", {"M16": "1.209.1600.50",
            "M20": "1.209.2000.50", "M25": "1.209.2500.50"}[g], "B", [g.lower()], partial(build_gland, g),
            dict(GLAND[g]), "Height, wrench size, thread and cable range from the data sheet; hex and locknut "
            "thickness est.", bom="C07", color="#2b2d30"))
_reg(_b("solo_sl4848", "Cooling-loop PID, AutomationDirect SOLO SL4848-LR-D", "AutomationDirect", "SL4848-LR-D", "A",
        ["solo"], build_solo, dict(face=48.77, depth=89.41, bezel=9.4, cutout=45.0),
        "Housing from the STEP of SL4848-VR-D (same housing, measured 48.77 sq x 89.41); -LR-D for the valve's 4-20 mA "
        "(choose -LV-D for a 0-10 V valve).", color="#2b2d30"))
_reg(_b("bb_t181051", "Buck-boost transformer, Acme T181051 (0.5 kVA, 120x240 : 12/24 V)", "Acme Electric (Hubbell)",
        "T181051", "B", ["t181051", "t181052", "t111683", "t111684"], partial(build_buckboost, "T181051"),
        dict(H=9.06 * IN, W=4.37 * IN, L=4.2 * IN, kva=0.5),
        "Outline from Hubbell's spec sheet (H x L x W); flanges, keyholes, wiring cover and knockout est. Sized by "
        "buckboost_sizing(): the RFL-C1000's 18.4 A at 228.8 V needs 0.44 kVA.", bom="C08", color="#55585c",
        mass=15 * 0.4536, mass_src="spec sheet, 15 lb"))


# ================================================================================================ the assembly
def _din_row(items, x0, y_rail, z_panel, gap=0.0):
    """Place DIN devices [(key, label, part, extra_gap)] side by side along x from x0 on a rail at y_rail; returns
    [(key, label, shape, ports, Bought)] in the panel frame and the x where the row ends."""
    out, x = [], x0
    for key, label, part, g in items:
        b = PARTS[part]
        shp, ports = b.build()
        w = shp.BoundingBox().xmax
        s2, p2 = place(shp, ports, (x, y_rail, z_panel))
        out.append((key, label, s2, p2, b))
        x += w + (g if g is not None else gap)
    return out, x


def _rail(key, x0, x1, y, zp, vertical=False):
    shp, _ = build_din_rail(x1 - x0)
    if vertical:
        shp = shp.rotate(V(0, 0, 0), V(0, 0, 1), 90)
        return (key, f"DIN rail {key}", shp.translate(V(y, x0, zp)), {}, PARTS["din_rail"])
    return (key, f"DIN rail {key}", shp.translate(V(x0, y, zp)), {}, PARTS["din_rail"])


def panel_layout(h_in=24, reserve_controls=True):
    """Every device's position in the panel frame. Returns (items, info). Rows from the top (24 in.): row A on rail y 503
    (breakers, the two safety relays), duct D1, row B on rail y 320.6 (contactors, force-guided relays, safety
    terminals), duct D2; the right column: vertical duct V1, the main disconnect (its handle's axis), the 24 V supply
    and the terminal rail T; the 48 V supply on the right side wall; the reserved block for the Mesa cards and the
    drives below D2 and the PC on the left side wall."""
    s = sag_spec(h_in)
    H, W, D = s["H"], s["W"], s["D"]
    zp = s["panel_z"][1]
    px0, py0, pw, ph = s["panel"]
    items, info = [], dict(rows={}, reserved=[], clear=[])
    # row A: the G9SE's top 44.6 + 17 under the body's top; the 17 mm keep the first breaker off the top-left back-panel
    # stud's nut (stud at x 60.3, y H - 60.3 - ...; nut dia. 18.9), which it overlapped by 1,160 mm3 (issue 521 retry)
    yA = H - 44.6 - 62.0 - 17.0
    d1 = (yA - 62.0 - 23.0 - 32.0, yA - 62.0 - 23.0)
    yB = d1[0] - 25.0 - 45.0                   # row B: the P7SA's top 25 under D1
    d2 = (yB - 45.0 - 21.0 - 32.0, yB - 45.0 - 21.0)
    xL, xR = 48.0, 436.0                       # rows A and B run x 48..436; V1 at 440..472; right column from 476
    # ---- row A
    rowA = [("ES_A1", "End bracket", "dn_eb35", 0.0)]
    sched, _ = breaker_schedule(verbose=False)
    tags = [r for r in sched if r["tag"] in ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "F1", "F2", "F3", "F4", "F5", "F6")]
    for r in tags:
        rowA.append((r["tag"], f"{r['tag']} {r['part']} ({r['load'].split(' (')[0]})", f"faz_{r['poles']}p", 0.0))
    rowA[-1] = rowA[-1][:3] + (6.0,)
    rowA += [("A1", "A1 safety relay 1 (laser chain)", "g9se_201", 4.0),
             ("A2", "A2 safety relay 2 (motion chain)", "g9se_201", 4.0), ("ES_A2", "End bracket", "dn_eb35", 0.0)]
    out, xend = _din_row(rowA, xL + 2.0, yA, zp)
    items += out
    items.append(_rail("rail_A", xL, xR, yA, zp))
    info["rows"]["A"] = dict(y_rail=yA, x=(xL, xend))
    # ---- D1, row B, D2
    for nm, (y0, y1) in (("D1", d1), ("D2", d2)):
        shp, _ = build_duct(xR - 45.0)
        items.append((nm, f"Wiring duct {nm}", shp.translate(V(45.0, (y0 + y1) / 2, zp)), {}, PARTS["duct_g1x2"]))
    rowB = [("ES_B1", "End bracket", "dn_eb35", 0.0),
            ("K1", "K1 laser mains contactor", "cwbs12", 4.0), ("K2", "K2 heater safety contactor", "cwbs12", 4.0),
            ("K3", "K3 48 V drive-supply contactor", "cwbs12", 4.0), ("K4", "K4 pump contactor", "cwb9", 8.0),
            ("K5", "K5 force-guided relay (cooling string)", "g7sa_p7sa", 3.0),
            ("K6", "K6 force-guided relay (room O2 interposing)", "g7sa_p7sa", 4.0),
            ("ES_B2", "End bracket", "dn_eb35", 2.0)]
    out, xend = _din_row(rowB, xL + 2.0, yB, zp)
    items += out
    # the safety terminals on row B's free end: 16 x DN-T12-A, end cover, end bracket
    tb = [(f"XS{k + 1}", f"Terminal XS{k + 1} (safety circuits)", "dn_t12", 0.0) for k in range(16)]
    tb += [("XS_end", "Terminal end cover XS", "dn_end", 0.0), ("ES_B3", "End bracket", "dn_eb35", 0.0)]
    out, xend2 = _din_row(tb, xend, yB, zp)
    items += out
    items.append(_rail("rail_B", xL, xR, yB, zp))
    info["rows"]["B"] = dict(y_rail=yB, x=(xL, xend2))
    # ---- right column: V1, disconnect, NDR-240, terminal rail T
    shp, _ = build_duct(max(H - 44.6 - 45.0, 100.0))
    v1 = shp.rotate(V(0, 0, 0), V(0, 0, 1), 90).translate(V(456.0, 45.0, zp))
    items.append(("V1", "Wiring duct V1 (vertical)", v1, {}, PARTS["duct_g1x2"]))
    xc_disc = 517.0
    stud_top = max(y for _, y in s["studs"])
    yc_disc = min(stud_top - 9.45 - 142.7 / 2 - 3.0, H - 44.6 - 25.0 - 142.7 / 2)
    spacer = 0.0
    if h_in != 24:      # 20 in.: the switch on a 10 mm spacer plate (est.) with its top 1.2 mm under the top-right
        spacer = 10.0   # stud's nut (the higher spot the first attempt used overlapped the nut by 2,700 mm3)
        yc_disc = stud_top - 9.45 - 1.2 - 142.7 / 2
    shp, ports = build_sirco(shaft_to=s["door"][5] - 22.5 - zp - spacer)
    if spacer:
        shp = compound(shp, box(-45, 45, -71.35, 71.35, -spacer, 0))
    s2, p2 = place(shp, ports, (xc_disc, yc_disc, zp + spacer))
    items.append(("Q0", "Q0 main disconnect, Socomec 22013006 (60 A UL 98)", s2, p2, PARTS["disc_22013006"]))
    info["disconnect"] = dict(axis_x=xc_disc, axis_y=yc_disc, spacer=spacer)
    ndr_top = yc_disc - 142.7 / 2 - 40.0
    y_ndr = ndr_top - 77.65
    items.append(_rail("rail_N", 476.0, 563.0, y_ndr, zp))
    shp, ports = PARTS["ndr_240_24"].build()
    s2, p2 = place(shp, ports, (486.0, y_ndr, zp))
    items.append(("G1", "G1 24 V supply, Mean Well NDR-240-24", s2, p2, PARTS["ndr_240_24"]))
    info["clear"].append(("NDR-240 air", (481.0, 554.0, y_ndr - 46.35 - 20.0, ndr_top + 40.0)))
    # terminal rail T (vertical) under the NDR's 20 mm bottom clearance, x center 520
    yT1 = y_ndr - 46.35 - 22.0
    yT0 = 72.0          # above the bottom-right stud's nut (x 549.3, y 60.3, dia. 18.9), which the PE terminals hit
    items.append(_rail("rail_T", yT0, yT1, 520.0, zp, vertical=True))
    nT = max(0, int((yT1 - yT0 - 2 * 9.0 - 2 * 7.0 - 1.5 - 2.0) // 5.0))
    seq = [("ES_T1", "End bracket", "dn_eb35")] + [(f"PE{k + 1}", f"PE terminal PE{k + 1}", "dn_g10") for k in range(2)]
    seq += [(f"XT{k + 1}", f"Terminal XT{k + 1} (power and field)", "dn_t12") for k in range(nT)]
    seq += [("XT_end", "Terminal end cover XT", "dn_end"), ("ES_T2", "End bracket", "dn_eb35")]
    yy = yT0 + 1.0
    for key, label, part in seq:
        shp, ports = PARTS[part].build()
        w = shp.BoundingBox().xmax
        sh = shp.rotate(V(0, 0, 0), V(0, 0, 1), 90).translate(V(520.0, yy, zp))
        pp = {k: Port(p.name, (520.0 - p.pos[1], yy + p.pos[0], zp + p.pos[2]), (-p.dir[1], p.dir[0], p.dir[2]), p.kind,
                      p.size) for k, p in ports.items()}
        items.append((key, label, sh, pp, PARTS[part]))
        yy += w
    info["terminals"] = dict(XT=nT, XS=16, PE=2, rail_T=(yT0, yT1))
    # ---- the 48 V supply on the right side wall (base on the wall's inner face, terminals down)
    shp, ports = PARTS["lrs_350_48"].build()
    # LRS frame (x along 215, y across 115, z out of the base) -> the wall: base normal -X, the 215 along +y (up),
    # the 115 along z (depth): rotate so local z -> -X, local x -> +y, local y -> +z
    wall_x = W - s["t"]
    y_l0 = H - 44.6 - 25.0 - 215.0
    sh = shp.rotate(V(0, 0, 0), V(0, 0, 1), 90).rotate(V(0, 0, 0), V(0, 1, 0), -90)
    bb = sh.BoundingBox()
    sh = sh.translate(V(wall_x - bb.xmax, y_l0 - bb.ymin, 45.0 - bb.zmin))
    sb = sh.BoundingBox()
    items.append(("G2", "G2 48 V supply, Mean Well LRS-350-48 (right side wall)", sh,
                  {"terminals": Port("terminals", (sb.xmin + 15.0, sb.ymin, (sb.zmin + sb.zmax) / 2), (0, -1, 0),
                                     "9-way screw block (down)", 3.0)}, PARTS["lrs_350_48"]))
    info["lrs"] = (sb.xmin, sb.xmax, sb.ymin, sb.ymax, sb.zmin, sb.zmax)
    # ---- reserved (not drawn): Mesa 7I96S, 7I84U, 3 x CL57T, mini PC
    if reserve_controls:
        info["reserved"].append(("Mesa 7I96S + 7I84U + 3 x CL57T drives (back panel)", (45.0, 436.0, py0 + 1.0, d2[0] - 6.0),
                                 "depth to z %.0f (the drives' 75.5 standing on edge + 10)" % (zp + 85.5)))
        info["reserved"].append(("mini PC (left side wall, VESA bracket)", (s["t"], s["t"] + 45.0, H - 44.6 - 25.0 - 125.0,
                                 H - 44.6 - 25.0), "z 45..165 along the wall; 125 x 115 x 45 envelope"))
    else:
        # 20 in. / rack variant: a second terminal row along the bottom instead of the reserved block
        yb = py0 + 30.0
        x_nut = s["studs"][0][0] + s["nut"][0] / 2 + 2.0     # start right of the bottom-left stud's nut
        items.append(_rail("rail_X", x_nut, xR, yb, zp))
        seq = [("ES_X1", "End bracket", "dn_eb35", 0.0)] + [(f"XB{k + 1}", f"Terminal XB{k + 1}", "dn_t12", 0.0)
                                                             for k in range(60)]
        seq += [("XB_end", "Terminal end cover XB", "dn_end", 0.0), ("ES_X2", "End bracket", "dn_eb35", 0.0)]
        out, _ = _din_row(seq, x_nut + 1.0, yb, zp)
        items += out
        info["terminals"]["XB"] = 60
    # door devices: the handle on the disconnect's axis, the PID at the door's upper left
    # the PID clear of the door's print pocket (the 20 in. door's pocket spans x 55-259, y 250-415)
    # (24 in.: its lowest point 0.6 m above the floor with the body at Z 172, IEC 60204-1 10.1; it was 23 mm short)
    info["door"] = dict(handle=(xc_disc, yc_disc), pid=(200.0, H - 150.0) if h_in == 24 else (330.0, H - 110.0))
    info.update(yA=yA, yB=yB, d1=d1, d2=d2, H=H, D=D)
    return items, info


GLANDS = [  # (name, bundle, size, cable OD est. mm, face, (u, v)) on the bottom (u = x, v = z from the back)
    ("laser_mains", "Laser mains from K1 via the buck-boost (SJOOW 12/3)", "M25", 14.0, "bottom", (440.0, 60.0)),
    ("laser_ilk", "Laser rear SERVICE DB9: interlock pins 6-7, remote key 1-2 (DB9 cable)", "M16", 6.5, "bottom", (360.0, 60.0)),
    ("laser_ctrl", "Laser DB25 control to the Mesa card (DB25 cable)", "M20", 9.0, "bottom", (395.0, 60.0)),
    ("motors_1", "Stage motors X, Y, Z (3 motor cables, multi-hole insert)", "M25", 7.5, "bottom", (150.0, 150.0)),
    ("motors_2", "Stage encoders and the Z brake (3 cables, multi-hole insert)", "M25", 6.5, "bottom", (200.0, 150.0)),
    ("heater", "Heater power (SJOOW 14/3)", "M20", 10.5, "bottom", (300.0, 150.0)),
    ("heater_tc", "Heater thermocouples x 2 (2-hole insert)", "M16", 4.5, "bottom", (340.0, 150.0)),
    ("feeders", "Powder feeders x 2, 120 V cords (SJOOW 16/3, 2-hole insert)", "M20", 8.5, "bottom", (250.0, 60.0)),
    ("gas_panel", "Gas panel solenoids and MFCs (12-core)", "M20", 9.0, "bottom", (290.0, 60.0)),
    ("pump", "Cooling pump (SJOOW 16/3)", "M20", 8.5, "bottom", (380.0, 150.0)),
    ("cooling_io", "Cooling skid: K5 string, flow, level, leak (10-core)", "M20", 8.5, "bottom", (420.0, 150.0)),
    ("doors", "Door switches A and B (2-hole insert)", "M20", 7.0, "bottom", (200.0, 60.0)),
    ("estops", "E-stop 1, e-stop 2 and the operator station (3-hole insert)", "M20", 7.0, "bottom", (150.0, 60.0)),
    ("room_o2", "Room O2 monitor and horn/strobe (2-hole insert)", "M16", 6.0, "bottom", (460.0, 150.0)),
    ("hepa", "HEPA extractor outlet (SJOOW 16/3)", "M20", 8.5, "bottom", (330.0, 60.0)),
    ("chamber", "Chamber O2 analyzer, pressure switches", "M20", 8.0, "bottom", (115.0, 150.0)),
    ("spare", "Spare (plugged)", "M20", 0.0, "bottom", (245.0, 150.0)),
    ("supply_in", "Supply in, 208 V 40 A two-pole + PE (SOOW 8/3 or 3/4 in. conduit)", "M25", 18.0, "right", (100.0, 110.0)),
]


def cabinet_assembly(height_in=24, reserve_controls=True, buckboost=True, door_open_deg=0.0, wall_feet=False,
                     feet="upn80", body_z0=BODY_Z0):
    """The electrical cabinet with everything in it, in the cabinet frame (X right, Y back, Z up; origin at the body's
    front-bottom-left outside corner; door outer face at Y -27.13; channel feet Z -80..0).

    height_in=24 (baseline, Saginaw SCE-24H2408LP) or 20 (rack variant, SCE-20H2408LP; use reserve_controls=False).
    buckboost: add the Acme T181051 on the right side wall's outside (X 609.6.. +111).
    wall_feet: Saginaw's four keyhole wall-mount feet, which reach 31.75 past the body's top and bottom. Off by default:
    the cabinet stands on its channel feet, and the top feet would hit the frame's floor-plate cross member at Y 260.
    feet: "upn80" (baseline, two UPN 80 channels) or "tube40" (rack variant, two 40 x 40 tubes).
    body_z0: the body's bottom in machine Z, for the height notes.
    Returns (items, notes): items [(key, display_name, shape, ports, Bought)]; notes a list of strings."""
    t0 = time.time()
    s = sag_spec(height_in)
    W, H, D = s["W"], s["H"], s["D"]
    zp = s["panel_z"][1]
    pitems, info = panel_layout(height_in, reserve_controls)
    # door devices and their cutouts (door-device frame: door outer face z 0 -> panel frame z 230.33)
    dz1 = s["door"][5]
    hx, hy = info["door"]["handle"]
    px_, py_ = info["door"]["pid"]
    door_cuts = [cyl((hx, hy, dz1 - 10), (0, 0, 1), 11.25, 20), box(px_ - 22.5, px_ + 22.5, py_ - 22.5, py_ + 22.5,
                                                                    dz1 - 10, dz1 + 1)]
    gl = [(f, uv, GLAND[sz]["hole"]) for _, _, sz, _, f, uv in GLANDS]
    eparts, _ = enclosure_parts(height_in, glands=gl, door_cuts=door_cuts)
    enc_b = PARTS["enc_sce24" if height_in == 24 else "enc_sce20"]
    door_keys = ("door",)
    body = compound(*[v for k, v in eparts.items() if k not in door_keys and (wall_feet or k != "feet")])
    door = eparts["door"]
    hshp, hports = build_s0_handle()
    hs, hp = place(hshp, hports, (hx, hy, dz1))
    sshp, sports = build_solo()
    ss_, sp_ = place(sshp, sports, (px_, py_, dz1))
    door_items = [("door", f"Electrical cabinet door ({enc_b.part_number.split(' ')[0]})", door, {}, enc_b),
                  ("Q0_handle", "Q0 disconnect handle, Socomec S0 14841111", hs, hp, PARTS["disc_handle_s0"]),
                  ("P1", "P1 cooling-loop PID, SOLO SL4848-LR-D (door)", ss_, sp_, PARTS["solo_sl4848"])]
    if door_open_deg:
        ax0, ax1 = V(14.65, 0, 221.45), V(14.65, 1, 221.45)
        door_items = [(k, n, sh.rotate(ax0, ax1, -door_open_deg), pp, b) for k, n, sh, pp, b in door_items]
    items = [("enclosure", f"Electrical cabinet, {enc_b.part_number}", body, {}, enc_b)] + door_items + pitems
    # glands
    gports = {}
    for name, bundle, sz, od, face, (u, v) in GLANDS:
        g, gp = build_gland(sz)
        if face == "bottom":                 # the wall's outer face at y 0, the gland toward -y
            g2, gp2 = place(g, gp, (u, 0.0, v), rx_deg=90.0)
        else:                                # right wall: outer face x W, toward +x
            g2, gp2 = place(g, gp, (W, v, u), ry_deg=90.0)
        bend = 6.0 * od
        p = gp2["cable"]
        gports[name] = Port(name, p.pos, p.dir, f"{sz} HSK-K gland, cable {GLAND[sz]['cable'][0]:g}-"
                            f"{GLAND[sz]['cable'][1]:g} mm", od,
                            f"{bundle}; cable OD {od:g} mm est., bend radius 6 x OD = {bend:.0f} mm (fixed)")
        items.append((f"gland_{name}", f"Gland {name} ({sz})", g2, {name: gports[name]}, PARTS[f"gland_{sz.lower()}"]))
    # to the cabinet frame
    out = []
    for key, name, shp, ports, b in items:
        s2, p2 = _to_cab(shp, ports, D)
        out.append((key, name if name.startswith("Electrical cabinet") else name, s2, p2, b))
    if feet == "tube40":
        fs, fp = build_tube_feet(D)
        out.append(("feet", "Electrical cabinet feet, 2 x 40 x 40 x 3 tube (made)", fs, fp, PARTS["cab_feet40"]))
    else:
        fs, fp = build_channel_feet(D)
        out.append(("feet", "Electrical cabinet feet, 2 x UPN 80 channel (made)", fs, fp, PARTS["cab_feet"]))
    if buckboost:
        bshp, bports = build_buckboost("T181051")
        # on the right side wall's outside: mounting face on X = W, body toward +X; centered at Y 100; its bottom at
        # Z 300, so it clears the HEPA housing's top (machine Z 450) beside the cabinet by 22 mm (issue 521 retry)
        b2, bp2 = place(bshp, bports, (0, 0, 0), rz_deg=90.0)
        b2, bp2 = place(b2, bp2, (W, 100.0, 300.0))
        out.append(("T1", "Buck-boost transformer, Acme T181051 (0.5 kVA, boost 208 -> 229 V)", b2, bp2,
                    PARTS["bb_t181051"]))
    seen = {}
    for nm in [o[1] for o in out]:
        seen[nm] = seen.get(nm, 0) + 1
    out = [(k, (n if seen[n] == 1 else f"{n} {k}"), sh, pp, b) for k, n, sh, pp, b in out]
    notes = _notes(height_in, reserve_controls, info, s, out, body_z0)
    notes.append(f"built in {time.time() - t0:.1f} s")
    return out, notes


def door_swing(height_in=24):
    """The door's hinge side, axis and swing: hinges on the left; the axis vertical at the knuckles' center (panel
    frame x 14.65, z 221.45 -> cabinet frame X 14.65, Y -18.25); the swept radius to the door's farthest point (the
    hasp tab at x 607.6) and to the handle's lever."""
    s = sag_spec(height_in)
    ax = (14.65, s["D"] - 221.45)
    r_door = math.hypot(607.6 - ax[0], 230.33 - 221.45)
    r_lever = math.hypot(517.0 + 30.0 - ax[0], 230.33 + 37.0 - 221.45)
    return dict(hinge_side="left (X 0)", axis_X=ax[0], axis_Y=round(ax[1], 2), Z=(s["hinge_y"][0], s["hinge_y"][1]),
                radius_door=round(r_door, 1), radius_handle=round(r_lever, 1),
                note="opens toward -Y (out of the lower bay); a 90 deg opening sweeps a quarter circle of R "
                     f"{max(r_door, r_lever):.0f} mm in front of the cabinet, from X {ax[0]:.0f} to X "
                     f"{ax[0] - max(r_door, r_lever):.0f} at 90 deg (it needs the lower bay's front doors open)")


def _notes(h_in, reserve, info, s, out, body_z0=BODY_Z0):
    H = s["H"]
    n = []
    dz = body_z0
    sw = door_swing(h_in)
    n.append(f"door: hinges {sw['hinge_side']}, axis X {sw['axis_X']}, Y {sw['axis_Y']}; swing radius "
             f"{max(sw['radius_door'], sw['radius_handle']):.0f} mm; {sw['note']}")
    hx, hy = info["door"]["handle"]
    n.append(f"disconnect handle center {hy:.1f} mm above the body's bottom (machine Z {hy + dz:.0f}), X {hx:.0f}; the "
             f"S0 handle stands 37.0 proud of the door, i.e. 64.1 in front of the body's front (Y -64.1): "
             f"{'over' if 64.1 > 43.0 else 'within'} the 43 mm allowance by {64.1 - 43.0:.1f} mm")
    n.append("PID (SOLO) bezel 9.4 proud of the door: 36.5 in front of the body's front (within 43)")
    for row in ("A", "B"):
        y = info["rows"][row]["y_rail"]
        n.append(f"row {row}: rail at {y:.1f} above the body's bottom (machine Z {y + dz:.0f})")
    n.append(f"ducts D1 {info['d1'][0]:.0f}..{info['d1'][1]:.0f}, D2 {info['d2'][0]:.0f}..{info['d2'][1]:.0f} "
             f"(machine Z {info['d2'][0] + dz:.0f}..{info['d1'][1] + dz:.0f})")
    for name, (x0, x1, y0, y1), extra in info["reserved"]:
        n.append(f"RESERVED (not drawn) {name}: X {x0:.0f}..{x1:.0f}, Z {y0:.0f}..{y1:.0f} in the cabinet frame "
                 f"(machine Z {y0 + dz:.0f}..{y1 + dz:.0f}); {extra}")
    lr = info["lrs"]
    n.append(f"LRS-350-48 on the right wall: X {lr[0]:.0f}..{lr[1]:.0f}, Z {lr[2]:.0f}..{lr[3]:.0f}, "
             f"Y {s['D'] - lr[5]:.0f}..{s['D'] - lr[4]:.0f}")
    t = info["terminals"]
    n.append(f"terminals: XT {t['XT']} + PE {t['PE']} on vertical rail T (Z {t['rail_T'][0]:.0f}..{t['rail_T'][1]:.0f}), "
             f"XS {t['XS']} on row B" + (f", XB {t['XB']} on the bottom rail" if "XB" in t else ""))
    # heights: every device's lowest point vs. the IEC limits
    low = []
    for key, name, shp, ports, b in out:
        if b is None or b.key in ("enc_sce24", "enc_sce20", "cab_feet", "din_rail", "duct_g1x2", "dn_t12", "dn_g10",
                                  "dn_end", "dn_eb35") or key.startswith("gland") or key in ("door", "T1"):
            continue
        zmin = shp.BoundingBox().zmin + dz
        lim = Z_OPERATOR_MIN if key in ("Q0_handle", "P1") else Z_DEVICES_MIN
        if zmin < lim - 0.5:
            low.append(f"{key} lowest point machine Z {zmin:.0f} (< {lim:.0f})")
    n.append("devices below the IEC 60204-1 heights: " + ("; ".join(low) if low else "none"))
    return n


# ================================================================================================ checks and main
def overlaps(items, tol=1.0, skip=()):
    """Pairs of items whose solids share more than tol mm3 (bounding boxes first)."""
    bbs = [(k, sh, sh.BoundingBox()) for k, _, sh, _, _ in items]
    hits = []
    for i in range(len(bbs)):
        for j in range(i + 1, len(bbs)):
            a, sa, ba = bbs[i]
            b, sb, bb = bbs[j]
            if (a, b) in skip or (b, a) in skip:
                continue
            if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or \
                    ba.zmin > bb.zmax or bb.zmin > ba.zmax:
                continue
            try:
                v = sa.intersect(sb).Volume()
            except Exception:  # noqa: BLE001
                v = -1.0
            if v > tol or v < 0:
                hits.append((a, b, round(v, 1)))
    return hits


def _faces(sh):
    try:
        return len(sh.Faces())
    except Exception:  # noqa: BLE001
        return -1


def render_png(items, path, views=(("front", (0.0, -1.0, 0.25)), ("iso", (1.0, -1.2, 0.8))), title=""):
    """Off-screen pyvista render of [(key, name, shape, ports, Bought)], one color per Bought (run under xvfb-run)."""
    try:
        import numpy as np
        import pyvista as pv
    except Exception as e:  # noqa: BLE001
        print(f"no render ({e})")
        return []
    pv.OFF_SCREEN = True
    meshes = []
    for key, name, sh, ports, b in items:
        vs, ts = sh.tessellate(0.6, 0.5)
        if not ts:
            continue
        pts = np.array([(v.x, v.y, v.z) for v in vs])
        faces = np.hstack([[3, *t] for t in ts])
        meshes.append((pv.PolyData(pts, faces), (b.color if b else "#999999")))
    out = []
    for vname, d in views:
        pl = pv.Plotter(off_screen=True, window_size=(1400, 1100))
        pl.set_background("white")
        for m, c in meshes:
            pl.add_mesh(m, color=c, smooth_shading=False, show_edges=False)
        pl.camera_position = "xz"
        pl.camera.azimuth = 0
        bb = compound(*[sh for _, _, sh, _, _ in items]).BoundingBox()
        ctr = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
        dist = 2.2 * max(bb.xlen, bb.ylen, bb.zlen)
        pl.camera.focal_point = ctr
        pl.camera.position = tuple(ctr[i] + d[i] / np.linalg.norm(d) * dist for i in range(3))
        pl.camera.up = (0, 0, 1)
        pl.add_text(f"{title} ({vname})", font_size=10, color="black")
        f = str(path).replace(".png", f"-{vname}.png")
        pl.screenshot(f)
        pl.close()
        out.append(f)
    return out


def main():
    out_dir = Path("/tmp/lb-cabinet")
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"{'key':<16} {'grade':<5} {'outline (mm)':<26} {'faces':>6} {'ports':<28} {'s':>5}")
    for key, b in PARTS.items():
        t0 = time.time()
        shp, ports = b.build()
        dt = time.time() - t0
        bb = shp.BoundingBox()
        print(f"{key:<16} {b.grade:<5} {bb.xlen:7.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  {_faces(shp):>6} "
              f"{','.join(ports)[:28]:<28} {dt:5.2f}")
    breaker_schedule()
    buckboost_sizing()
    for h, res in ((24, True), (20, False)):
        t0 = time.time()
        kw = {} if h == 24 else dict(buckboost=False, feet="tube40", body_z0=RACK_BODY_Z0)
        items, notes = cabinet_assembly(h, res, **kw)
        print(f"\ncabinet_assembly(height_in={h}, reserve_controls={res}): {len(items)} items, {time.time() - t0:.1f} s")
        for n in notes:
            print("  -", n)
        bb = compound(*[sh for _, _, sh, _, _ in items]).BoundingBox()
        print(f"  outline X {bb.xmin:.1f}..{bb.xmax:.1f}, Y {bb.ymin:.1f}..{bb.ymax:.1f}, Z {bb.zmin:.1f}..{bb.zmax:.1f}")
        t0 = time.time()
        # designed contacts: devices on their rails, rails on the panel, the enclosure parts with each other
        hits = overlaps(items, skip={("enclosure", "door")})   # the door's gasket bead pressed 2.5 on the collar
        print(f"  overlaps > 1 mm3: {len(hits)} ({time.time() - t0:.1f} s)")
        for a, b_, v in hits[:40]:
            print(f"    {a} x {b_}: {v} mm3")
        if h == 20:
            for f in render_png(items, out_dir / "sce20.png", views=(("front", (0.0, -1.0, 0.25)),),
                                title="20 in. variant"):
                print("wrote", f)
        if h == 24:
            comp = compound(*[sh for _, _, sh, _, _ in items])
            cq.exporters.export(comp, str(out_dir / "preview.stl"), tolerance=0.5, angularTolerance=0.4)
            for f in render_png(items, out_dir / "preview.png", title="CuDED-1 cabinet P12, door closed"):
                print("wrote", f)
            items_o, _ = cabinet_assembly(h, res, door_open_deg=110.0)
            for f in render_png(items_o, out_dir / "open.png", views=(("front", (0.15, -1.0, 0.2)),),
                                title="door open 110 deg"):
                print("wrote", f)
            with open(out_dir / "ports.txt", "w") as fh:
                for key, name, sh, ports, b in items:
                    for k, p in ports.items():
                        fh.write(f"{key}.{k}: pos {tuple(round(c, 1) for c in p.pos)} dir {tuple(round(c, 2) for c in p.dir)}"
                                 f" {p.kind} {p.note}\n")
    print(f"\nwrote {out_dir}/preview.stl")


if __name__ == "__main__":
    main()
