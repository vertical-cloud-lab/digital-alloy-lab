"""The makers' own CAD (#352): fetched, checked and cached outside the repo, never committed.

None of the makers' STEP files used here may be redistributed: Mean Well grants no right to; AutomationDirect's models
are for its customers' use; ebm-papst reserves its rights (its terms, section 11). So the repo holds only this table:
each file's URL, size and sha256, and the move that puts the file in its builder's local frame. `python -m
vendor.electronics.fetch_vendor` (run from desktop-lpbf/cad) downloads the files into CACHE and checks them.

When a part's file is in the cache, `swap(item, key)` replaces the drawn bodies with the maker's solids and keeps the
drawn item's ports and meta (where its cables plug in, its width on the rail). Without the cache, or with
DAL_VENDOR_CAD=0, the drawn model stands; it is drawn from the same makers' drawings and STEP measurements (grade B).
FIDELITY.md grades every part. The STEP header of some Mean Well files names a Mean Well employee and a local path;
nothing from a header is copied here.
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import zipfile

import cadquery as cq

from .geom import Item, comp

CACHE = pathlib.Path(os.environ.get("DAL_VENDOR_CACHE") or
                     pathlib.Path.home() / ".cache" / "digital-alloy-lab" / "vendor-electronics")
ENABLED = os.environ.get("DAL_VENDOR_CAD", "1") != "0"

MW = "Mean Well: no terms published for its 3D downloads, so no right to redistribute (meanwell.com footer: all rights " \
     "reserved)"
AD = "AutomationDirect: 3D models are provided for its customers' use (support.automationdirect.com/faq/3dmodelsfaq.php)"
EBM = "ebm-papst: copyright reserved on drawings and documents (terms and conditions, section 11)"
IDEC = "IDEC: its site's terms of use (section 1) forbid duplicating, modifying or transmitting its materials without " \
       "IDEC's prior consent"
DIG = "Digilent / Measurement Computing: its drawings carry 'all rights reserved' and the STEP states no license"
DIG_HOW = "files.digilent.com answers HTTP 403 to datacenter addresses: fetch from a lab network or through a lab Pi"
IDEC_DL = "https://www.idec.com/en-us/medias/download/"     # IDEC's media download page
IDEC_HOW = "IDEC's download page runs in a browser (its button calls /api/downloadmedia with a session token): open " \
           "the URL in a browser, or the part's CAD tab on idec.com, and save the file"

# file name in the cache -> where it comes from. Read 2026-12-10.
FILES = {
    "HRP-600-3D.zip": dict(url="https://www.meanwell.com/upload/pdf/HRP-600/HRP-600-3D.zip", bytes=713274,
                           sha256="fda5d2f0e0f000e07354e09504d1b8324079126146f8928745fa8a28723e0a3d", lic=MW),
    "LRS-350-3D.zip": dict(url="https://www.meanwell.com/upload/pdf/LRS-350/LRS-350-3D.zip", bytes=650409,
                           sha256="9c460430d044c05f5b9ad522d542ed270ed848458f14164a8dc0993a17a2193c", lic=MW),
    "SDR-240-3D.zip": dict(url="https://www.meanwell.com/upload/pdf/SDR-240/SDR-240-3D.zip", bytes=3640700,
                           sha256="fa6416767388ed18970d77f0427c108bfa4d288b3f18654269e6ae34d60c8278", lic=MW),
    "HDR-150-3D.zip": dict(url="https://www.meanwell.com/upload/pdf/HDR-150/HDR-150-3D.zip", bytes=1288652,
                           sha256="461dee6208cb050b6dde6418a3faeed50756ce47af569829848f8d576d9bf1ba", lic=MW),
    "HDR-60-3D.zip": dict(url="https://www.meanwell.com/upload/pdf/HDR-60/HDR-60-3D.zip", bytes=398061,
                          sha256="7fc83104d457d6afe0890f621c2546cdeb4118fd42c842c1eced4b6bb2872123", lic=MW),
    "DDR-30-3D.zip": dict(url="https://www.meanwell.com/upload/pdf/DDR-30/DDR-30-3D.zip", bytes=412288,
                          sha256="e9d0e174c633af56fe92de6621bf51059273d2fa0165485b16c21cfef59029f3", lic=MW),
    "SL4848-VR-D.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/SL4848-VR-D.STEP",
                             bytes=5150747,
                             sha256="52697706ad23876e652a2d99e9b4bc4952d19ad9347e94b865f4401be97eabb2", lic=AD),
    "FAZ-C20-2-NA.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/FAZ-C20-2-NA.STEP",
                              bytes=3875168,
                              sha256="090ed5497258a76af26d68df1436c0bbbe106123eb9caeb911b67225af8d8775", lic=AD),
    "DN-T12-A.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/DN-T12-A.STEP", bytes=404589,
                          sha256="c9b6b81221237b4dc06ac948659e7f2b240d32b515a74dc754b248fa04b11fb0", lic=AD),
    "DN-G10.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/DN-G10.STEP", bytes=698876,
                        sha256="80c62b9afb35c1ecde11dceaf6421db39b573cbcb29c96c764ea23d31700a62c", lic=AD),
    "DN-EB35.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/DN-EB35.STEP", bytes=2225968,
                         sha256="266324a61604ae7a9540508fed8692704ad3b73e6466572abea7259211cb7389", lic=AD),
    "XW1E-BV4xxMx-rev10.STEP": dict(how=IDEC_HOW, url=IDEC_DL + "XW1E-BV4xxMx-rev10.STEP", bytes=4233373,
                                    sha256="97790a64eb669de1dc4788f129a9df8df6073a6a2b0279529885654295ac04c2", lic=IDEC),
    "HW1K-xxxx--xH-rev10.STEP": dict(how=IDEC_HOW, url=IDEC_DL + "HW1K-xxxx--xH-rev10.STEP", bytes=2477436,
                                     sha256="3a255c7857190f0fee9a8ebde8b362691dc23b03780c75e332e4deb637ded1f6", lic=IDEC),
    "HW1B-x1xxx-rev10.STEP": dict(how=IDEC_HOW, url=IDEC_DL + "HW1B-x1xxx-rev10.STEP", bytes=2353861,
                                  sha256="75af9da15dc06c2fa18f9317a0dfffc74dba0693e672b8897120dfb55fb4df66", lic=IDEC),
    "HW1P-1Q.STEP": dict(how=IDEC_HOW, url=IDEC_DL + "HW1P-1Q.STEP", bytes=667580,
                         sha256="b2d84e570275def5ffe55204a53d9179b3a97880dfebb579d078f1dcffde18ec", lic=IDEC),
    "CWBS12-33-30C03.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/CWBS12-33-30C03.STEP",
                                 bytes=9409099,
                                 sha256="873c05899609c3d76d4e59c0a2e590d692e1e7ade114d1b867d07dd35a9e017a", lic=AD),
    # WEG's BFB-22, the CWB series' 2 NO + 2 NC front block: the CWBS12-33's front block (a BFBS) has no STEP, and
    # fit/weg_bfb22.py finds the BFB-22's housing matches the CWBS drawing's block. Read 2026-12-11.
    "BFB-22.STEP": dict(url="https://ftp.automationdirect.com/support/drawings/3d/step/BFB-22.STEP", bytes=11350277,
                        sha256="95d6a0da0ca28acdb9ed42a7af8ebb540d5be20209de2b53dc0678be80bfe52e", lic=AD),
    "4414F-977376.zip": dict(url="https://img.ebmpapst.com/products/datasheets/4414F-977376.zip", bytes=709758,
                             sha256="b8b9f230690e1c57dd52a3d802432cadac69caadf8c539095d7d228a1156469d", lic=EBM),
    # Digilent (Measurement Computing): the MCC 134's STEP, read 2026-12-11. files.digilent.com refuses datacenter
    # addresses (HTTP 403), so fetch it from a lab network (it worked through a lab Pi) or by hand.
    "MCC_134.stp": dict(url="https://files.digilent.com/drawings/MCC_134.stp", bytes=2600066,
                        sha256="c1f66dec974714e89d344b3bed088dc814fa2c605c672f80c5f3b1965e0149b1", lic=DIG, how=DIG_HOW),
}

_I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
_DN = ((0, 0, 1), (1, 0, 0), (0, 1, 0))      # AutomationDirect terminal blocks: x across the rail, y out, z along it

# IDEC's operators: the panel's front face at z 0 (HW) or 21.08 (XW1E: its head's front 32.0 ahead of the panel, as
# IDEC's drawing gives); `drop_in` removes the solids inside a box of the local frame (the contact blocks a part number
# doesn't have: IDEC's HW files carry four)
_HW_LAYER2 = (-80.0, 80.0, -80.0, 80.0, -75.0, -36.0)
_IDEC_NAMES = dict(black="bezel and body", red="head", brass="key", blue="contact blocks", steel="hardware")

# catalog key -> the file, the member in a zip, and local = R @ file + t (R a proper rotation, mm). `clip` keeps only
# what lies inside a box in the file's frame (one pole of a two-pole breaker); `drop` removes solids whose bounding box
# in the local frame matches (a rail that came with the model); `colors` paints solids by their local bounding box.
MODELS = {
    # HRP-600: X from the fan (AC input) end, Y from the side nearest the AC block, Z up from the bottom face
    "hrp600": dict(file="HRP-600-3D.zip", member="HRP-600.stp", R=((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
                   t=(263.08, 167.36, 0.0), color="mw",
                   colors=(((-11.5, 15.0, 2.5, 38.0, 8.0, 24.5), "black"), ((212.5, 234.0, 22.5, 92.5, 8.0, 30.0),
                                                                            "black"), ((1.5, 28.0, 39.0, 102.0, 1.5, 63.0), "black"))),
    # LRS-350: x from the terminal end, y across, z up (the case's bottom 0.9 above z 0)
    "lrs350": dict(file="LRS-350-3D.zip", member="LRS-350(N2).stp", R=_I, t=(-48.08, -172.29, -0.6), color="mw",
                   colors=(((2.0, 17.5, 4.0, 92.0, 7.5, 23.6), "black"), ((137.0, 198.0, 48.0, 109.0, 12.5, 29.0),
                                                                         "black"))),
    # SDR-240: U across (0-63), V up from the bottom face, W out from the case back; the rail center at V 62.03, the
    # panel at W -12.90
    "sdr240": dict(file="SDR-240-3D.zip", member="SDR-240-3D.stp", R=((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
                   t=(75.74, 50.6 - 62.03, 100.05 + 12.90), color="mw", drop=("rail", 34.0, 36.0), keep=("bracket",)),
    # HDR / DDR: X from the left edge, Y down from the top, Z back from the front; the rail's top on Z 53.70 (HDR-150)
    # or 54.4 (HDR-60, DDR-30), its center 45.0 / 44.85 below the top
    "hdr150_15": dict(file="HDR-150-3D.zip", member="HDR-150.stp", R=((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                      t=(-143.42, 51.82 + 45.0, 7.5 + 53.70 - 58.0), color="light_gray"),
    "hdr60_5": dict(file="HDR-60-3D.zip", member="HDR-60.stp", R=_I, t=(-169.65, 51.82 + 44.85, 7.5 + 54.4 - 58.0),
                    color="light_gray"),
    "ddr30_12": dict(file="DDR-30-3D.zip", member="DDR-30.stp", R=_I, t=(-178.40, 51.82 + 44.85, 7.5 + 54.4 - 58.0),
                     color="light_gray"),
    # SOLO: origin at the bezel's front face, body toward -z; the panel's front face is z 0 here (the 2.28 gasket
    # plate behind the 9.40 bezel)
    "solo": dict(file="SL4848-VR-D.STEP", R=_I, t=(0.0, 0.0, 11.68), color="dark"),
    # FAZ: x along its 105 (the latch end, +x, at the bottom), y out from the housing back (the panel at y -2.0),
    # poles centered at z 0 and -17.7
    "breaker_2p": dict(file="FAZ-C20-2-NA.STEP", R=((0, 0, -1), (-1, 0, 0), (0, 1, 0)), t=(8.85, 40.25, 2.0),
                       color="white"),
    "breaker_1p": dict(file="FAZ-C20-2-NA.STEP", R=((0, 0, -1), (-1, 0, 0), (0, 1, 0)), t=(8.85, 40.25, 2.0),
                       color="white", clip=(-20.0, 100.0, -10.0, 80.0, -8.85, 8.85)),
    "dn_t12": dict(file="DN-T12-A.STEP", R=_DN, t=(0.0, 0.0, 7.5), color="term_gray"),
    "dn_g10": dict(file="DN-G10.STEP", R=_DN, t=(3.5, 0.0, 7.5), color="pe_yellow"),
    "dn_eb35": dict(file="DN-EB35.STEP", R=_DN, t=(0.0, 0.0, 7.5), color="gray"),
    "xw1e": dict(file="XW1E-BV4xxMx-rev10.STEP", R=_I, t=(0.0, 0.0, -21.08), color="black", names=_IDEC_NAMES,
                 colors=(((-20.5, 20.5, -20.5, 20.5, 7.0, 32.5), "red"),)),
    "hw1k": dict(names=_IDEC_NAMES, file="HW1K-xxxx--xH-rev10.STEP", R=_I, t=(0.0, 0.0, 0.0), color="black", drop_in=(_HW_LAYER2,),
                 colors=(((-8.0, 7.0, -7.0, 8.0, 0.0, 31.0), "brass"), ((-15.0, 0.1, -21.0, 21.0, -50.0, -16.0), "blue"),
                         ((-0.1, 15.0, -21.0, 21.0, -50.0, -16.0), "blue"))),
    "hw1b": dict(names=_IDEC_NAMES, file="HW1B-x1xxx-rev10.STEP", R=_I, t=(0.0, 0.0, 0.0), color="black",
                 drop_in=(_HW_LAYER2, (-15.0, 0.1, -21.0, 21.0, -50.0, -16.0)),
                 colors=(((-12.0, 12.0, -12.0, 12.0, 9.5, 13.0), "blue"), ((-0.1, 15.0, -21.0, 21.0, -50.0, -16.0), "blue"))),
    "hw1p": dict(names=_IDEC_NAMES, file="HW1P-1Q.STEP", R=_I, t=(0.0, 0.0, 0.0), color="black",
                 colors=(((-12.0, 12.0, -12.0, 12.0, 2.5, 7.5), "red"),)),
    # Digilent's MCC 134 (Creo assembly, 8 solids): x along the 65 edge centered, y up from the board's bottom face, z
    # along the 56.5 edge with the terminals' edge at z 28.0 -> the HAT frame of mcc_hat.py (x + 32.5, 28.0 - z, y)
    "mcc134": dict(file="MCC_134.stp", R=((1, 0, 0), (0, 0, -1), (0, 1, 0)), t=(32.5, 28.0, 0.0), color="pcb_blue",
                   names=dict(pcb_blue="board", term_green="terminal blocks", black="headers", dark="posts"),
                   colors=(((9.0, 41.0, -0.1, 7.3, -2.0, 10.2), "term_green"), ((54.9, 60.1, 35.0, 42.8, -1.1, 10.0),
                                                                                "black"),
                           ((7.0, 58.0, 49.0, 56.3, 0.4, 5.3), "black"), ((6.7, 43.8, 2.2, 4.8, -1.3, 8.1), "dark"))),
    # WEG CWBS12-33-30C03 (AutomationDirect's STEP): X up the contactor's height, Y out from the feet (-82.166) to the
    # front plate (18.984), Z across its width. Into the din.py frame as fit/weg_cwbs12.py measured it: x = 22.755 - Z
    # (a proper rotation, the width mirrored), y = -X - 5.736 (the rail's center), z = Y + 84.666 (the feet 2.5 off the
    # panel). The file lacks the front auxiliary block: the BFB-22's file stands in for it ("contactor_block"), or
    # the drawn block stays (keep).
    "contactor": dict(file="CWBS12-33-30C03.STEP", R=((0, 0, -1), (-1, 0, 0), (0, 1, 0)), t=(22.755, -5.736, 84.666),
                      color="#c4c7cb", keep=("aux block", "aux block screws", "marker tag")),
    # WEG's BFB-22 front block (AutomationDirect's STEP), for the CWBS12-33's block, which no STEP exists for. The
    # contactor file's axes (X up the height, Y out, Z across), centered on the block. fit/weg_bfb22.py places it:
    # x = 22.4 - Z, y = 1.061 - X (its 8 screws on the drawing's front view within 0.03 mm), z = Y + 111.75 (the
    # housing's back on the contactor STEP's front face, z 101.15). din.weg_contactor puts it in place of the drawn
    # block when the contactor's file is cached too, pocketed against the contactor's solid.
    "contactor_block": dict(file="BFB-22.STEP", R=((0, 0, -1), (-1, 0, 0), (0, 1, 0)), t=(22.4, 1.061, 111.75),
                            color="#b9bcc1", names={"#b9bcc1": "aux block", "steel": "aux block screws"},
                            colors=(((2.5, 42.5, 7.0, 18.0, 118.0, 134.0), "steel"),
                                    ((2.5, 42.5, -16.0, -6.0, 118.0, 134.0), "steel"))),
    # ebm-papst 4414 F: z 0 on the strut (exhaust) face, +z to the hub (inlet) face; the drawn fan has its outlet
    # (struts) at z = depth
    "fan": dict(file="4414F-977376.zip", member="4400 F 9293505444_CKB_001_-.stp", R=((1, 0, 0), (0, -1, 0), (0, 0, -1)),
                t=(0.0, 0.0, 25.55), color="fan", colors=(((-57.5, 57.5, -57.5, 57.5, 1.0, 21.0), "dark"),)),
}

_MEM = {}
_NAMES = dict(steel="hardware", black="terminal blocks", dark="dark parts", pe_yellow="PE terminal")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def path(name):
    return CACHE / name


def have(key):
    m = MODELS.get(key)
    return bool(ENABLED and m and path(m["file"]).exists())


def _read_step(m):
    """The STEP's shape, from the cached file (a zip member is extracted next to it, never into the repo)."""
    src = path(m["file"])
    f = FILES[m["file"]]
    if sha256(src) != f["sha256"]:
        raise RuntimeError(f"{src.name}: sha256 does not match the table; re-run fetch_vendor")
    if m.get("member"):
        xdir = CACHE / "x" / src.stem
        xdir.mkdir(parents=True, exist_ok=True)
        dst = xdir / pathlib.PurePath(m["member"]).name
        if not dst.exists():
            with zipfile.ZipFile(src) as z:
                name = next(n for n in z.namelist() if n.endswith(m["member"]))
                dst.write_bytes(z.read(name))
        src = dst
    return cq.importers.importStep(str(src)).val()


def _location(m):
    from OCP.gp import gp_Trsf                          # noqa: PLC0415
    R, t = m["R"], m["t"]
    tr = gp_Trsf()
    tr.SetValues(*(float(v) for v in (R[0][0], R[0][1], R[0][2], t[0], R[1][0], R[1][1], R[1][2], t[1],
                                      R[2][0], R[2][1], R[2][2], t[2])))
    return cq.Location(tr)


def _inside(bb, box):
    x0, x1, y0, y1, z0, z1 = box
    return bb.xmin >= x0 and bb.xmax <= x1 and bb.ymin >= y0 and bb.ymax <= y1 and bb.zmin >= z0 and bb.zmax <= z1


def solids(key):
    """[(shape, color key)] of the maker's model in the builder's local frame, or [] without the cached file. Cached
    as BREP next to the source so a second build skips the STEP import."""
    if not have(key):
        return []
    if key in _MEM:                         # a fresh copy per build: OCC's booleans can change their arguments'
        return [(s_.copy(), c_) for s_, c_ in _MEM[key]]   # tolerances in place, and a later build then miscounts
    m = MODELS[key]
    rule = hashlib.sha256(repr(sorted((k, v) for k, v in m.items())).encode()).hexdigest()[:8]
    tag = FILES[m["file"]]["sha256"][:12] + "-" + rule              # a new move or color rule makes a new cache
    bdir = CACHE / "brep" / f"{key}.{tag}"
    out = []
    if bdir.is_dir() and any(bdir.iterdir()):
        for p in sorted(bdir.glob("*.brep")):
            out.append((cq.Shape.importBrep(str(p)), p.stem.split("_", 1)[1]))
    else:
        shp = _read_step(m)
        if m.get("clip"):
            x0, x1, y0, y1, z0, z1 = m["clip"]
            shp = shp.intersect(cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0)))
        shp = shp.moved(_location(m))
        drop = m.get("drop")
        groups = {}
        for s in shp.Solids():
            if not s.isValid():
                s = s.fix()                                    # a few makers' solids need healing to boolean
            bb = s.BoundingBox()
            if drop and drop[0] == "rail" and drop[1] <= bb.ylen <= drop[2] and bb.zmax <= 7.6 and bb.xlen > 40.0:
                continue                                       # the rail that came with the supply's model
            if any(_inside(bb, b_) for b_ in m.get("drop_in", ())):
                continue                                       # contact blocks the part number doesn't have
            col = m["color"]
            if s.Volume() < 40.0:
                col = "steel"                                  # screws, studs, small hardware
            for box_, c in m.get("colors", ()):
                if _inside(bb, box_):
                    col = c
                    break
            groups.setdefault(col, []).append(s)
        tmp = bdir.with_name(f"{bdir.name}.tmp{os.getpid()}")        # written whole, then renamed: two builds
        tmp.mkdir(parents=True, exist_ok=True)                           # running side by side never read half
        for k, (col, ss) in enumerate(sorted(groups.items())):
            c = comp(ss)
            c.exportBrep(str(tmp / f"{k}_{col}.brep"))
            out.append((c, col))
        try:
            tmp.rename(bdir)
        except OSError:
            import shutil                                                # noqa: PLC0415
            shutil.rmtree(tmp, ignore_errors=True)
    _MEM[key] = out
    return [(s_.copy(), c_) for s_, c_ in out]


def swap(it, key, suffix="maker CAD"):
    """The drawn item with its bodies replaced by the maker's solids (ports and meta kept), or the item unchanged."""
    ss = solids(key)
    if not ss:
        it.meta.setdefault("grade", "B")
        return it
    out = Item(it.key, it.label, meta=dict(it.meta))
    out.ports = dict(it.ports)
    names = dict(MODELS[key].get("names", {}))
    for sfx, shp, col in it.bodies:                       # drawn bodies the maker's file lacks (SDR-240's bracket)
        if sfx in MODELS[key].get("keep", ()):
            out.add(sfx, shp, col)
    for shp, col in ss:
        out.add(names.get(col) or _NAMES.get(col, suffix), shp, col)
    out.meta.update(grade="A", source=MODELS[key]["file"])
    return out
