"""Shop drawings for every made part of the low-profile desktop LPBF (issue #260, PR #266), generated from the model.

One sheet per made part (ANSI B, 431.8 x 279.4 mm, third-angle projection, millimeters): front, top and right views with
hidden lines (OpenCascade's hidden-line removal on the part's exact B-rep), an isometric view, ordinate dimensions from a
datum at the part's minimum corner, every hole, bore and boss in a feature table with its spec (tapped, STI for a helical
insert, clearance, counterbore, reamed for a dowel, SAE port; read from the joints that cut it, joints.py), a table of the
tolerances and finishes the analyses need (gland checks, bores, fits, lifts), and notes and a title block with the
material, finish, quantity and mass. A part whose feature table does not fit continues on a second sheet. Copies of a part
that are the same solid are drawn once (QTY n); opposite-hand copies are noted.

Plus assembly sheets: shaded views of the machine with a balloon on every made part and a parts list keyed to the
drawing numbers.

"Made" parts: every part inventory.py's kind() calls machined from stock or sheet-and-weld, plus the made parts it files
as bought (the overflow bin and its cam parts, the purge tube's fitting, stop, lever and sleeve, the door balance's shaft and
covers, the liners and tabs, ...: EXTRA below), for the M50 machine with the monitoring hardware and the brush cartridge,
the S25 and L75 modules' own parts, and the parts only the default M50 has (the LP blanking cap, since 2026-12-09).

The drawings are generated, not checked: no machinist or engineer has reviewed them. Every sheet says so.

Run (from the repo root; about 12 min for the whole set with the assembly sheets, on the runner with other jobs going):
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings.py [--only=KEY,KEY] [--no-assembly]
        [--no-parts] [--out=DIR]
  --only: draw only the parts whose name contains one of the keys (comma-separated); --priority: only the PRIORITY parts.
  Both number from DLP-001 and write to /tmp/dlp-drawings-subset unless --out is given.
Writes desktop-lpbf/drawings/: pdf/<number>-<slug>.pdf, dxf/<number>-<slug>.dxf (views at 1:1, ordinate dimensions,
tables), drawing-set.pdf (every sheet, the assembly sheets first), index.csv and index.json; then the assembly sheets
(cad/drawings_assembly.py) unless --no-assembly. drawings/README.md is written by hand.
"""
from __future__ import annotations

import csv
import datetime
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import textwrap
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "analysis" / "machining"))

import cadquery as cq  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface  # noqa: E402
from OCP.BRepClass3d import BRepClass3d_SolidClassifier  # noqa: E402
from OCP.BRepMesh import BRepMesh_IncrementalMesh  # noqa: E402
from OCP.GCPnts import GCPnts_QuasiUniformDeflection  # noqa: E402
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line  # noqa: E402
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt  # noqa: E402
from OCP.HLRAlgo import HLRAlgo_Projector  # noqa: E402
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape, HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape  # noqa: E402
from OCP.TopAbs import TopAbs_EDGE, TopAbs_IN  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopoDS import TopoDS  # noqa: E402

import fasteners as FS  # noqa: E402
import joints as J  # noqa: E402
import lpbf_low as M  # noqa: E402
import module_params as MP  # noqa: E402

OUT = REPO / "desktop-lpbf" / "drawings"
SHEET_W, SHEET_H = 431.8, 279.4                   # ANSI B landscape, mm
BORDER = 8.0
COL_X = 280.0                                     # right column (tables, notes, title block) starts here
TB_H = 66.0                                       # title block height
TODAY = "2026-12-09"                              # the date the set is generated: set it when re-running

# -------------------------------------------------------------------------------------------------- what counts as made
EXTRA = {  # name key -> process, for made parts that inventory.kind() files as bought
    "Overflow bin (": "sheet",
    "Overflow bin cam shafts": "stock", "Overflow bin cam lobes": "stock", "Overflow bin cam crank": "stock",
    "Overflow bin crank grip": "stock",
    "Vacuum port adapter plate": "stock", "Dovetail rails for the reservoirs": "stock",
    "Lift-out wall liner": "sheet", "Liner pull tab": "sheet", "LW cover-slide clip": "sheet", "LW purge channel": "sheet",
    "LW purge fitting": "stock", "LW purge tube (": "stock", "LW purge tube's key sleeve": "stock", "LW purge stop bracket": "stock",
    "LW purge lever": "stock", "Door balance shaft": "stock", "Door balance spring covers": "stock",
    "Drawer latch wing head": "stock", "Z sensor flag": "sheet", "AE waveguide": "stock", "AE cartridge": "stock",
}
EXCLUDE = ("Thorlabs", "Rack side panels")        # bought parts kind() files as made (an SM1 lens tube; the rack's own panels)
PRIORITY = [  # drawn first, in this order: the parts the brush and door work changed, then the chamber
    "Overflow bin (", "Overflow bin cam brackets", "Overflow bin shaft front support", "Overflow bin cam shafts", "Overflow bin cam lobes",
    "Overflow bin cam crank", "Overflow bin crank grip", "Overflow bin grip fin", "Overflow-bin sensor bracket", "Brush holder",
    "Door balance cranks", "Door balance housing", "Door balance spring seat", "Door balance shaft", "Door balance spring covers",
    "LW purge fitting", "LW purge stop bracket", "LW purge lever", "LW purge tube's key sleeve", "LW purge tube (", "LW purge channel",
    "Process chamber body", "Chamber floor plate", "Chamber lid", "Chamber door",
]
MATERIAL = {
    "al6061": ("6061-T6 aluminum (ASTM B209 plate / B221 bar)", 2.70),
    "mic6": ("MIC-6 cast aluminum tooling plate", 2.70),
    "ss316l": ("316L stainless steel (ASTM A240 sheet and plate / A276 bar)", 8.00),
    "ss304": ("304 stainless steel (ASTM A240 / A276)", 7.93),
    "steel": ("steel", 7.85),
    "macor": ("Macor machinable glass ceramic (Corning)", 2.52),
    "misc": ("see the part name", 1.40),
}
MAT_FROM_NAME = [  # the name states the real material where p.mat is a stand-in
    ("17-4 PH", "17-4 PH stainless steel, H1025 (AMS 5643 bar; heat treat per AMS 2759/3)", 7.80),
    ("303 SS", "303 stainless steel (ASTM A582)", 8.00),
    ("acetal", "acetal homopolymer (Delrin 150)", 1.41),
    ("416 stainless", "416 stainless steel, hardened", 7.75),
    ("Nitronic 60", "316L sheet, with Nitronic 60 (UNS S21800) rails welded on", 8.00),
    ("1 mm 304", "304 stainless steel tube, 1 mm wall", 7.93),
    ("316L", "316L stainless steel (ASTM A240 / A276)", 8.00),
    (" 316,", "316 stainless steel (ASTM A240 / A276)", 8.00),
    ("(316", "316 stainless steel (ASTM A240 / A276)", 8.00),
]
VACUUM_SIDE = ("Process chamber body", "Chamber floor plate", "Chamber lid", "Chamber door", "Cover-slide drawer", "Metering base",
               "Window flange", "Window retaining", "Field-stop", "Recoater arm", "Brush holder", "Blade", "Recoater carriage block",
               "Recoater feedthrough spacer", "Recoater floating bearing", "Build plate", "Heater block", "Piston head", "Macor",
               "Camera viewport", "Camera window", "LP adapter", "LP window", "LW window clamp", "BW window clamp", "Lift-out wall liner",
               "Liner pull tab", "LW cover-slide clip", "LW purge channel", "LW purge fitting", "LW purge tube (", "Cross-flow", "Gas knife", "Dose chute", "Reservoir",
               "Overflow bin (", "Build module", "bottom flange", "Rod end", "Hollow piston rod", "Vacuum port adapter", "Dovetail rails",
               "Radiation shields", "AE waveguide", "AE cartridge")


US_SPELLING = [("aluminium", "aluminum"), ("anodised", "anodized"), ("anodising", "anodizing"), ("anodise", "anodize"), ("armoured", "armored"),
               ("colour", "color"), ("grey", "gray"), ("centre", "center"), ("levelling", "leveling"), ("fibre", "fiber"), ("metre", "meter"),
               ("litre", "liter"), ("modelled", "modeled"), ("labelled", "labeled"), ("travelling", "traveling"), ("neighbour", "neighbor"),
               ("behaviour", "behavior"), ("organis", "organiz"), ("optimis", "optimiz"), ("minimis", "minimiz"), ("recognis", "recogniz")]


def us(text):
    """US spelling for text quoted from the model's part names (the names themselves stay as they are: other scripts look parts up
    by them); identifiers with an underscore are left alone."""
    def fix(m):
        w = m.group(0)
        if "_" in w:
            return w
        for a, b in US_SPELLING:
            if a in w.lower():
                i = w.lower().index(a)
                rep = b if not w[i].isupper() else b[0].upper() + b[1:]
                w = w[:i] + rep + w[i + len(a):]
        return w
    return re.sub(r"[A-Za-z_]+", fix, text)


def made_kind(p, kind):
    if any(x in p.name for x in EXCLUDE):
        return None
    if kind in ("stock", "sheet"):
        return kind
    for k, v in EXTRA.items():
        if k in p.name:
            return v
    return None


MAT_FROM_BOM = [  # the model's material is a stand-in and the part's BOM line buys the real one: (name key, material, density)
    ("Laser guard panels", "5052-H32 aluminum sheet (BOM S9 buys 0.063 in., McMaster 88895K51)", 2.68),
    ("Sliding guard door", "5052-H32 aluminum sheet (BOM S9 buys 0.063 in., McMaster 88895K51)", 2.68),
]
SHEET_NOTES = {  # name key: a note where the model's thickness differs from the stock the BOM buys
    "Laser guard panels": "The model draws the panels 1.5 mm thick; BOM S9 buys 0.063 in. (1.6 mm) 5052-H32 sheet. Cut them from that.",
    "Sliding guard door": "The model draws the door 4 mm thick, as an envelope, while BOM S9 buys 0.063 in. (1.6 mm) 5052-H32 sheet: a formed "
                          "edge or a stiffener makes up the rest. Detail it before cutting.",
}


MODEL_GAPS = {  # name key: what the model leaves out of this part, where a sheet drawn from it would mislead
    "Chamber door": "The model drills no holes in the door. The door balance cranks' 2 x M4 in each end face, the latch brackets' screws "
                    "in the ears' front faces, and the handle's and hinge's fixings sit against it undrilled (seals.md: the brackets' "
                    "screws are not drawn). Size and place them from the mating parts before cutting.",
    "LW purge stop bracket": "The model draws the collar as a closed ring (Ø24 x Ø16.6 x 2.7 mm) with no split, lug or pinch-screw hole, "
                             "and fuses the Ø4 pin and its 1 mm washer (F3, F4) to the plate. Make the pin and washer separate, with a "
                             "Ø4 press-fit hole in the 3 mm plate, and detail the split collar, long enough for its M3 pinch screw, "
                             "before cutting.",
    "Brush holder": "The model has one; machining.md gives two per machine, and BOM line M5 has one brush cartridge per alloy.",
}


def material_text(p):
    for key, txt, rho in MAT_FROM_NAME + MAT_FROM_BOM:
        if key in p.name:
            return txt, rho
    t, rho = MATERIAL.get(p.mat, (p.mat, 7.8))
    return t, rho


def finish_text(p, kind, mat=None):
    n = p.name
    mat = mat or material_text(p)[0]
    vac = any(k in n for k in VACUUM_SIDE)
    if "black anodi" in n.lower():
        return "Black anodize, Type II (as named in the model)"
    if "aluminum" in mat:
        if vac:
            return "Bare and degreased (inside the argon envelope: no anodize; none on a ground path either; low-profile.md)"
        return "Bare, or clear anodize outside only; no anodize on a ground path or a sealing face (low-profile.md)"
    if "stainless" in mat or "316" in mat or "304" in mat:
        s = "Passivate, ASTM A967 (suggested)"
        if "17-4" in mat:
            s = "H1025 (as named in the model) after rough machining; passivate, ASTM A967 (suggested)"
        if vac:
            s += "; degreased for the argon envelope"
        return s
    return "As machined; clean and dry"


def _lobe_bore(rep):
    """The cam lobe is modeled as a plain Ø10 cylinder round its shaft; cut its Ø5 bore 1.5 mm below the OD's axis (lobes up)."""
    lo, hi = bb(rep)
    c = (lo + hi) / 2
    L = hi[1] - lo[1]
    bore = cq.Solid.makeCylinder(M.BIN["shaft_d"] / 2, L + 2.0, cq.Vector(c[0], lo[1] - 1.0, c[2] - M.BIN["ecc"]), cq.Vector(0, 1, 0))
    return rep.cut(bore)


FIX = {  # name key -> (function(rep) -> solid, note): features the drawing adds to what the model draws, or says the model leaves out
    "Overflow bin cam lobes": (_lobe_bore, "The model draws the lobe as a plain Ø10 cylinder on its shaft; this sheet adds the Ø5 bore "
                               "1.5 mm off the OD's axis from lpbf_low.BIN. The M3 set-screw hole is not in the model: tap it radially through "
                               "the thick wall, clear of the line where the rail bears (position to be decided)."),
    "LW purge fitting": (None, "The model draws this as the envelope of a bought SAE-4 (7/16-20 O-ring boss) x 1/8 in. tube fitting in 316, which "
                         "is not chosen yet. The shop work is the modification: bore the chosen fitting through for the tube and fit the O-ring "
                         "sliding seal (purge_pull.md). Check the fitting's own drawing before boring."),
    "Overflow bin cam shafts": (None, "The E-clip grooves and the flats for the lobes' M3 set screws are not in the model (sizes and "
                                "positions to be decided with the lobes' set-screw holes; machining.md, 2026-12-06)."),
}


def item_material(name, rep):
    """Per-solid material where one part holds solids of two materials."""
    if name.startswith("Door balance shaft"):
        lo, hi = bb(rep)
        if (lo[0] + hi[0]) / 2 < 0:
            return "6061-T6 aluminum (the left arbor: a sleeve on the door drive's shaft)", 2.70
        return "303 stainless steel (ASTM A582)", 8.00
    return None


def principal_frame(solid):
    """A rotation R (3 x 3; x_drawing = R @ x_model) that squares the part to its own largest flat faces with the least turn from
    the model's orientation; the identity when the part is already square to the model's axes."""
    planes, cyls = [], []
    for f in solid.Faces():
        t = f.geomType()
        if t == "PLANE":
            n = f.normalAt()
            v = np.array([n.x, n.y, n.z])
            planes.append((v / np.linalg.norm(v), f.Area()))
        elif t == "CYLINDER":
            d = BRepAdaptor_Surface(f.wrapped).Cylinder().Axis().Direction()
            cyls.append((np.array([d.X(), d.Y(), d.Z()]), f.Area()))

    def cluster(items):
        cl = []
        for v, a in items:
            for c in cl:
                if abs(np.dot(c["v"], v)) > 0.99985:
                    c["a"] += a
                    break
            else:
                cl.append(dict(v=v, a=a))
        return sorted(cl, key=lambda c: -c["a"])

    P, C = cluster(planes), cluster(cyls)
    if not P and not C:
        return np.eye(3)
    a_planes = sum(c["a"] for c in P)
    if C and (not P or C[0]["a"] > 2.0 * a_planes):
        z1 = C[0]["v"]
        cand = [c["v"] for c in P if abs(np.dot(c["v"], z1)) < 0.0175]
    else:
        z1 = P[0]["v"]
        cand = [c["v"] for c in P[1:] if abs(np.dot(c["v"], z1)) < 0.0175] + [c["v"] for c in C if abs(np.dot(c["v"], z1)) < 0.0175]
    if cand:
        x1 = cand[0] - np.dot(cand[0], z1) * z1
    else:
        e = np.eye(3)[int(np.argmin(np.abs(z1)))]
        x1 = e - np.dot(e, z1) * z1
    x1 = x1 / np.linalg.norm(x1)
    y1 = np.cross(z1, x1)
    F = [x1, y1, z1 / np.linalg.norm(z1)]
    import itertools
    best = max(itertools.permutations(range(3)), key=lambda pm: sum(abs(F[i][pm[i]]) for i in range(3)))
    rows = [None, None, None]
    for i, j in enumerate(best):
        rows[j] = F[i] if F[i][j] >= 0 else -F[i]
    R = np.array(rows)
    if np.linalg.det(R) < 0:
        j = int(np.argmin([abs(R[k][k]) for k in range(3)]))
        R[j] = -R[j]
    if np.allclose(R, np.eye(3), atol=2e-4):
        return np.eye(3)
    U, _, Vt = np.linalg.svd(R)                       # the nearest exact rotation (face normals carry rounding)
    R = U @ Vt
    if np.linalg.det(R) < 0:
        U[:, -1] = -U[:, -1]
        R = U @ Vt
    return R


def rotated(solid, R):
    if np.allclose(R, np.eye(3)):
        return solid
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(R[0, 0], R[0, 1], R[0, 2], 0.0, R[1, 0], R[1, 1], R[1, 2], 0.0, R[2, 0], R[2, 1], R[2, 2], 0.0)
    return cq.Shape.cast(BRepBuilderAPI_Transform(solid.wrapped, t, True).Shape())


def signature(solid):
    """Rotation-free fingerprint: volume, area, face count and the extents in the part's own frame (same part, different names)."""
    r = rotated(solid, principal_frame(solid))
    lo, hi = bb(r)
    ext = tuple(sorted(round(float(v) / 0.1) * 0.1 for v in hi - lo))
    return (round(solid.Volume() / 1.0), round(solid.Area() / 1.0), len(solid.Faces()), ext)


# -------------------------------------------------------------------------------------------------- tolerances the analyses need
ALL_GLANDS: dict = {}   # every module build's GLANDS: build() clears GLANDS, so after the L75 build it holds only the L75's
MOD_RE = re.compile(r"\b(S25|M50C|M50|L75|B3)\b")   # M50C and B3 since 2026-12-09 (tensile-bars.md §10)


def h7_upper(d):
    """ISO 286-2 H7 upper deviation (mm) for a bore of diameter d, 18 to 80 mm."""
    return 0.021 if d <= 30 else 0.025 if d <= 50 else 0.030


def module_row(lab, f, r, src):
    """A build module's bore and rod-gland rows for its own size (machining.md gives the M50's)."""
    m = MP.MODULES[lab]
    if m.get("shape") == "rect":                 # B3 (2026-12-09): a wire-EDM rectangular bore and a port plug, no spigot
        bx, by = m["bore_xy"]
        px, py = m["plate_xy"]
        if f == "Bore":
            return (f, f"{bx:g} x {by:g} mm, R{m['bore_r']:g} corners, by wire EDM (a rough cut and skim passes), Ra <= 0.8 um; the "
                    f"{px:g} x {py:g} plate keeps {(bx - px) / 2:.2f} mm a side along x and {(by - py) / 2:.2f} across, cold (0.26 along x "
                    "from the 3D thermal model, analysis/out/thermal/b3_3d.md)",
                    "module_params.MODULES['B3'], thermal_bar.py")
        if f == "Spigot":
            return ("Port plug", f"{2 * (MP.PORT_RECT['x'] - MP.PORT_RECT['fit']):g} x {2 * (MP.PORT_RECT['y'] - MP.PORT_RECT['fit']):g} "
                    f"R{MP.PORT_RECT['r'] - MP.PORT_RECT['fit']:g} in the floor's {2 * MP.PORT_RECT['x']:g} x {2 * MP.PORT_RECT['y']:g} port "
                    f"({MP.PORT_RECT['fit']:.2f} a side), flush with the floor's top; the 6 mm flange in the rebate carries the port seal's "
                    "face against the rebate's ceiling", "module_params.PORT_RECT, PORT_REBATE")
    if f == "Bore":
        r = (f"Ø{m['bore']:.2f} H7 (+{h7_upper(m['bore']):.3f}/0), Ra <= 0.4 um, honed after welding; the plate keeps a "
             f"{m['plate_clear']:.2f} mm cold gap")
        src = "machining.md" if lab == "M50" else "machining.md gives the M50's Ø50.80; this module's bore and gap from module_params.MODULES, H7 from ISO 286-2"
    elif f == "Rod glands":
        g = MP.ROD_GLAND[lab]
        r = (f"2 x {g['ring']} grooves Ø{g['groove_d']:.2f} in a Ø{g['throat_d']:.2f} throat "
             f"({(g['groove_d'] - g['throat_d']) / 2:.2f} deep, {g['width']:.1f} wide)")
        src = "module_params.ROD_GLAND; machining.md, seals.md section 8"
    return f, r, src


GLAND_PART = {  # GLANDS key -> the part the groove is cut in
    "spigot": "Build module", "gland_plate": "bottom flange", "rod_": "bottom flange", "overflow_bin": "Overflow bin (",
    "floor": "Chamber floor plate", "inlet_plenum": "Cross-flow inlet plenum", "outlet_plenum": "Cross-flow outlet plenum",
    "vacuum_port": "Vacuum port adapter plate", "fibre_heads": "Process chamber body", "recoater_cap": "Recoater floating bearing",
    "window_lower": "Window flange", "window_flange": "Window flange", "drawer": "Cover-slide drawer", "metering_base": "Metering base",
    "reservoir_dock": "Metering base", "roller_feedthrough": "Metering base", "reservoir_lid": "Reservoir", "camera_adapter": "Camera viewport",
    "door": "Chamber door", "lp_adapter": "LP adapter boss",
}
CRIT = [  # (part-name key, feature, requirement, source): every row is read from the source named; "suggested" where the source says so
    ("Process chamber body", "Top face (lid seal)", "flat within 0.05 over 312 x 222 (suggested); Ra <= 0.8 um", "machining.md, tolerances table"),
    ("Process chamber body", "Lid face gland in the top face", "4.6 wide x 2.65 deep for the 3.53 mm cord (corners R4/R6), +/-0.05; Ra <= 0.8 um on the "
     "sealing face, 1.6 um on the flanks", "machining.md"),
    ("Process chamber body", "Skirt face on the floor plate's O-ring", "flat within 0.025; Ra <= 0.8 um (worst-case crevice 35 mm3)", "chamber-construction.md"),
    ("Process chamber body", "Door seal land (front face)", "Ra <= 0.8 um (a sealing face); the door's seal squeeze is 23.6-25.8 % at 0.75 kN with the "
     "hinge holding the door's bottom edge", "door_seal_fea.md (E750)"),
    ("Process chamber body", "SAE-4 ports", "7/16-20 UNF-2B O-ring boss per SAE J1926-1: the port tool cuts the spot face, thread relief and "
     "O-ring cone, then the straight-thread tap", "machining.md"),
    # 2026-12-09 (tensile-bars.md §10.3): the floor's port is 119 x 100 R12 with a 6 mm rebate under it; the Ø96 H7 spigot bore moved into
    # the port insert that fills it for the round modules (B3's body carries the same plug and flange)
    ("Chamber floor plate", "Module port", "119.00 x 100.00 R12 +0.10/0 through; the plug (the port insert's or B3's) is 0.10 mm smaller "
     "each side", "module_params.PORT_RECT"),
    ("Chamber floor plate", "Port rebate", "135 x 129 R20 x 6.00 +/-0.02 deep from the underside; its ceiling is the flange's sealing face: "
     "flat within 0.025, Ra <= 0.8 um", "module_params.PORT_REBATE, seals.md"),
    ("Port insert", "Spigot bore", "Ø96.00 H7 (+0.035/0); the module's spigot Ø95.80 +/-0.02 (suggested) leaves 0.10 mm radial clearance "
     "(H7/g6 seized hot in the FEA)", "machining.md, module_params.SPIGOT_FIT"),
    ("Chamber floor plate", "Dowel holes", "Ø6 H7 (+0.012/0) for m6 pins (93600A686)", "machining.md, fasteners.csv"),
    ("Chamber floor plate", "Underside land round the overflow slot (the bin's O-ring)", "Ra <= 0.8 um (a sealing face)", "machining.md, seals.md"),
    ("Chamber door", "Half-dovetail groove", "1.32 deep x 2.3 wide (Parker: depth 1.27-1.37), +/-0.05; Ra <= 0.8 um on the sealing face, "
     "1.6 um on the flanks; a dovetail O-ring cutter", "machining.md"),
    ("Chamber door", "Half-dovetail form", "2.30 wide at the bottom and 1.71 at the face: the outer wall undercut 24 deg (a 66 deg wall), the "
     "inner wall square. The ordinates locate the square wall", "seals.md, module_params.DOVETAIL_DEG"),
    ("Cover-slide drawer", "Half-dovetail groove", "1.32 deep x 2.3 wide (Parker: depth 1.27-1.37), +/-0.05; Ra <= 0.8 um on the sealing face, "
     "1.6 um on the flanks; a dovetail O-ring cutter", "machining.md"),
    ("Build module", "Bore", "Ø50.80 H7 (+0.030/0), Ra <= 0.4 um, honed after welding; the plate keeps a 0.15 mm cold gap", "machining.md"),
    ("Build module", "Spigot", "Ø95.80 +/-0.02 (suggested); 2-238 groove root Ø90.5 x 4.8; spigot and groove concentric to the bore within "
     "about 0.05 (suggested: one setup after welding)", "machining.md"),
    ("bottom flange", "Rod glands", "2 x 2-114 grooves Ø20.0 in a Ø15.93 throat (2.04 deep, about 3.6 wide)", "machining.md, seals.md section 8"),
    ("Hollow piston rod", "Rod", "seamless; polished to Ra <= 0.2 um where it runs in the rod glands", "machining.md; the model's part name"),
    ("Build plate", "Bayonet ramps", "0.4 mm rise over 40 deg; the disc springs work at <= 0.10 mm, so hold the ramp height to about +/-0.02 "
     "(suggested)", "machining.md, hot-swap.md (ii)"),
    ("Overflow bin (", "Lands round the 2-047's groove", "1.5 mm inside the groove (over the wall) and 1.9 mm outside it, on the 6 mm "
     "flange (the groove itself is the O-ring row below)", "seals.md, powder-recovery.md section 8"),
    ("Overflow bin (", "Rails", "Nitronic 60 (UNS S21800) flat 9 x 4, welded to the long walls; the lobes bear on them in line contact at "
     "380-490 MPa", "lpbf_low.py, analysis/mech/overflow_bin.py"),
    ("Overflow bin cam lobes", "Bore", "Ø5 bore 1.5 off the Ø10 OD's axis (3.0 mm lift); the clamped height sets the bin's O-ring squeeze "
     "(26 %, 19-31 % over the tolerances in seals.py)", "lpbf_low.BIN, seals.md"),
    ("Overflow bin cam shafts", "Shafts", "Ø5, 17-4 PH H1025", "lpbf_low.BIN"),
    ("Brush holder", "Ball-plunger detents", "2 x SR1.8 x 0.85 deep, one in each side face on the arm's ball plungers' axis (the views show "
     "them as arcs; the feature table lists cylinders only)", "joints.py blade_cartridge; hot-swap.md 3.3"),
    ("Brush holder", "Dowel holes (F2)", "a slip fit on the dowels pressed into the arm. H7 on an m6 pin can be 0.008 mm tight, so ream "
     "them F7 (+0.006/+0.016) instead (suggested)", "joints.py blade_cartridge note: pressed in the arm, slip in the holder"),
    ("Door balance shaft", "M12 x 1 end thread (right shaft)", "not modeled: the lock nut of the friction pack runs on the shaft's end, "
     "with the disc springs and washer inboard of it. Thread the outer 10 mm (suggested)", "lpbf_low.py friction pack, machining.md"),
    ("Overflow bin cam brackets", "C-shaped bores", "Ø5.10 (as modeled) on the shafts' axes; the foot wraps 1 mm above the shaft's center so "
     "the shaft goes in along its axis and cannot lift out; shimmed at assembly", "lpbf_low.py"),
    ("Overflow bin cam brackets", "DFM", "each Ø8 x 33 mm counterbore leaves 0.5 mm walls at the leg's sides (X). In Y, the front pair's "
     "18 mm legs leave no wall (the counterbores are tangent to the front and back faces) and the back pair's 16 mm legs are broken "
     "through 1 mm on both faces, open over a 5.3 mm chord for the full depth. Change the leg or the screw before cutting: a wider leg "
     "alone does not fix it; a plain Ø4.5 hole with the screw head on the foot does",
     "machining.md (2026-12-06), joints.py bin_brackets, lpbf_low.BIN['brackets_y']"),
    ("Overflow bin grip fin", "DFM", "inside corners are drawn sharp: give them the cutter's radius", "dfm.py, machining.md (2026-12-06)"),
    ("Layer light bracket", "DFM", "the flange's inside corner along the arm (24.5 mm) is drawn sharp: give it the cutter's radius",
     "dfm.py, machining.md (2026-12-09)"),
    ("Overflow bin shaft front support", "C-shaped bore", "Ø5.10 (as modeled), on the right shaft's axis with the brackets' bores", "lpbf_low.py"),
    ("Overflow bin cam crank", "Arm and pin", "15 mm arm and a pin for the acetal grip, welded to the shaft's front end", "lpbf_low.BIN"),
    ("Overflow bin crank grip", "Bore", "Ø5.2 on the crank's Ø5 pin (turns freely); kept by a push-on ring", "lpbf_low.py"),
    ("Brush holder", "Blank", "the blade holder's blank (the same quick-swap fit in the arm's pocket); M3 holes in both long faces", "lpbf_low.py"),
    ("Door balance housing", "Fixed-end hole and friction pack", "the spring's fixed-end hole: its clocking sets the preload (12.3 deg wound "
     "at shut); a friction facing on each face, preloaded by two disc springs and a lock nut, set to 1.1 N m at assembly",
     "lpbf_low.DOOR_BALANCE, decisions.md item 11"),
    ("Door balance spring seat", "Fixed-end hole", "the left spring's fixed-end hole: its clocking sets the preload (12.3 deg wound at shut)",
     "lpbf_low.DOOR_BALANCE"),
    ("Door balance shaft", "Shaft", "right: 303, Ø23 arbor in the spring, Ø12 through the housing, M12 x 1 end; left: a 6061 arbor sleeve "
     "on the door drive's shaft", "lpbf_low.py"),
    ("LW purge fitting", "Bore", "bored through for the 1/8 in. (3.175 mm) tube, with an O-ring sliding seal", "monitoring_parts.PURGE, purge_pull.md"),
    ("LW purge stop bracket", "Fork slot and collar", "6.45 wide over the Ø6.35 key sleeve; the slot's closed end is the tube's depth stop; "
     "the split collar clamps the fitting's hex with an M3 pinch screw, clocked at fit-up", "monitoring_parts.PURGE"),
    ("LW purge lever", "Pin, fork and knob", "31 mm from the pin to the fork, 90 mm to the knob; Ø4 pin (the hole is drawn Ø4.2); 3 mm plate, "
     "10 wide, 14 at the fork; Ø16 x 20 knob", "monitoring_parts.PURGE, purge_pull.py"),
    ("Optics bridge (", "Plate", "first mode 128 Hz with the vendors' optics masses (FEA): keep its section", "fea.md"),
]


# -------------------------------------------------------------------------------------------------- geometry
def bb(shape):
    b = shape.BoundingBox()
    return np.array([b.xmin, b.ymin, b.zmin]), np.array([b.xmax, b.ymax, b.zmax])


def vtx_key(solid, mode):
    """Sorted vertex coordinates relative to the bbox, after a mirror / half turn (mode), rounded: equal keys = same solid."""
    lo, hi = bb(solid)
    c = (lo + hi) / 2
    v = np.array([[p.X, p.Y, p.Z] for p in solid.Vertices()]) - c
    if mode == "mx":
        v[:, 0] *= -1
    elif mode == "my":
        v[:, 1] *= -1
    elif mode == "mz":
        v[:, 2] *= -1
    elif mode == "rz":
        v[:, 0] *= -1
        v[:, 1] *= -1
    elif mode == "rx":
        v[:, 1] *= -1
        v[:, 2] *= -1
    elif mode == "ry":
        v[:, 0] *= -1
        v[:, 2] *= -1
    v = np.round(v / 0.05) * 0.05
    return tuple(map(tuple, v[np.lexsort(v.T[::-1])]))


def group_solids(shape):
    """[(representative solid, count, hand note)] for the distinct solids of a part."""
    sols = shape.Solids() or [shape]
    groups = []
    for s in sols:
        k0 = vtx_key(s, "id")
        for g in groups:
            if abs(g["vol"] - s.Volume()) > 0.02 * max(1.0, g["vol"]):
                continue
            if k0 == g["key"] or any(vtx_key(s, m) == g["key"] for m in ("rz", "rx", "ry")):
                g["n"] += 1
                break
            if any(vtx_key(s, m) == g["key"] for m in ("mx", "my", "mz")):
                g["n"] += 1
                g["opp"] += 1
                break
        else:
            groups.append(dict(rep=s, key=k0, vol=s.Volume(), n=1, opp=0))
    out = []
    for g in groups:
        note = ""
        if g["opp"]:
            note = f"{g['n'] - g['opp']} as drawn, {g['opp']} opposite hand"
        out.append((g["rep"], g["n"], note))
    return out


def classify_point(solid, p):
    c = BRepClass3d_SolidClassifier(solid.wrapped, gp_Pnt(*p), 1e-4)
    return c.State() == TopAbs_IN


def cylinders(solid):
    """Holes and bosses: coaxial cylindrical faces of one radius grouped; each with its axis, extent and type."""
    feats = []
    for f in solid.Faces():
        if f.geomType() != "CYLINDER":
            continue
        cyl = BRepAdaptor_Surface(f.wrapped).Cylinder()
        ax = cyl.Axis()
        loc, d = ax.Location(), ax.Direction()
        r = cyl.Radius()
        o = np.array([loc.X(), loc.Y(), loc.Z()])
        u = np.array([d.X(), d.Y(), d.Z()])
        u = u / np.linalg.norm(u)
        k = int(np.argmax(np.abs(u)))
        if u[k] < 0:
            u = -u
        pts = np.array([[v.X, v.Y, v.Z] for v in f.Vertices()] or [[o[0], o[1], o[2]]])
        try:
            ts = f._uvBounds()
            umid, vmid = (ts[0] + ts[1]) / 2, (ts[2] + ts[3]) / 2
            pm = f.positionAt(umid, vmid)
            nm = f.normalAt(pm)
            pmv = np.array([pm.x, pm.y, pm.z])
            radial = pmv - o - np.dot(pmv - o, u) * u
            hole = float(np.dot(radial, [nm.x, nm.y, nm.z])) < 0
            span = abs(ts[1] - ts[0])
        except Exception:
            hole, span = True, 2 * math.pi
        # samples along the axis to get the face's extent
        fb = f.BoundingBox()
        corners = np.array([[x, y, z] for x in (fb.xmin, fb.xmax) for y in (fb.ymin, fb.ymax) for z in (fb.zmin, fb.zmax)])
        t = corners @ u                      # axial coordinate measured from the origin, like oc below
        t0, t1 = float(t.min()), float(t.max())
        # project the axis point to the plane through the origin perpendicular to u (canonical line point)
        oc = o - np.dot(o, u) * u
        feats.append(dict(r=r, u=u, oc=oc, t0=t0, t1=t1, hole=hole, span=span, area=f.Area()))
    groups = []
    for f in feats:
        for g in groups:
            if abs(g["r"] - f["r"]) < 0.01 and np.allclose(g["u"], f["u"], atol=1e-4) and np.linalg.norm(g["oc"] - f["oc"]) < 0.02 \
                    and f["t0"] <= g["t1"] + 0.05 and f["t1"] >= g["t0"] - 0.05:
                g["t0"], g["t1"] = min(g["t0"], f["t0"]), max(g["t1"], f["t1"])
                g["span"] += f["span"]
                g["hole"] = g["hole"] and f["hole"]
                break
        else:
            groups.append(dict(f))
    return groups


def planar_positions(solid, axis, keep=10):
    """Distinct positions along an axis of the planar faces normal to it, the largest faces first (always the two ends)."""
    lo, hi = bb(solid)
    items = []
    for f in solid.Faces():
        if f.geomType() != "PLANE":
            continue
        n = f.normalAt()
        nv = np.array([n.x, n.y, n.z])
        if abs(abs(nv[axis]) - 1) > 1e-4:
            continue
        c = f.Center()
        items.append(([c.x, c.y, c.z][axis], f.Area()))
    pos = {}            # faces within 0.2 mm are one position: the largest face's own, unrounded (labels are read from the datum)
    for x, a in sorted(items, key=lambda t: -t[1]):
        for q in list(pos):
            if abs(q - x) < 0.2:
                pos[q] += a
                break
        else:
            pos[x] = a
    ranked = sorted(pos.items(), key=lambda t: -t[1])
    out = [float(lo[axis]), float(hi[axis])]                      # the two ends first, then the largest faces
    span = hi[axis] - lo[axis]
    for x, a in ranked:
        if len(out) >= keep:
            break
        if all(abs(x - q) > max(0.4, 0.012 * span) for q in out):
            out.append(float(x))
    return out


# -------------------------------------------------------------------------------------------------- hole specs from the joints
STI_DRILL = {2.5: 2.65, 3.0: 3.2, 4.0: 4.2, 5.0: 5.2, 6.0: 6.3, 8.0: 8.4}
TAP_DRILL = {2.5: 2.05, 3.0: 2.5, 4.0: 3.3, 5.0: 4.2, 6.0: 5.0, 8.0: 6.8, 12.0: 10.2}


def pn_cands(pns):
    """[(drawn diameter, spec)] for the holes these fasteners (McMaster numbers in fasteners.CATALOG) need"""
    cands = []
    for pn in pns:
        c = FS.CATALOG.get(pn or "", {})
        if not c:
            continue
        d, P = float(c.get("d", 0)), float(c.get("P", 0) or 0)
        kind = c["kind"]
        if kind == "insert":
            cands.append((float(c.get("od_installed", d + 1.3 * P)),
                          f"STI tap M{d:g}x{P:g} for helical insert {pn} (drill Ø{STI_DRILL.get(d, d + 0.2):g}); insert length {c.get('L')}"))
        elif kind == "dowel":
            cands.append((d, f"Ø{d:g} H7 reamed for m6 dowel {pn}"))
        elif kind in ("shcs", "fhcs", "set", "captive", "plunger"):
            cands.append((d, f"M{d:g}x{P:g}-6H tapped (drill Ø{TAP_DRILL.get(d, d - P):g})"))
            if d in J.CLEAR:
                cands.append((J.CLEAR[d], f"Ø{J.CLEAR[d]:g} clearance for M{d:g} (ISO 273 medium)"))
            if d in J.CBORE and kind == "shcs":
                cb = J.CBORE[d]
                cands.append((cb[0], f"counterbore Ø{cb[0]:g} x {cb[1]:g} deep for M{d:g} socket head"))
            if kind == "captive" and c.get("shank_d"):
                cands.append((float(c["shank_d"]) + 0.4, f"clearance for the captive M{d:g} screw's reduced shank"))
    return cands


def fastener_axes():
    """(points, unit axes, McMaster numbers) of every fastener joints.py placed in the current build"""
    pts, axs, pns = [], [], []
    for reg in J.REGISTRY.values():
        for pn, items in [(reg.get("pn"), reg.get("items", []))] + list(reg.get("extra", [])):
            for P, n in items:
                v = np.array(n, float)
                pts.append(np.array(P, float))
                axs.append(v / np.linalg.norm(v))
                pns.append(pn)
    return np.array(pts, float).reshape(-1, 3), np.array(axs, float).reshape(-1, 3), pns


def tool_axis(tool):
    for f in tool.Faces():
        if f.geomType() == "CYLINDER":
            d = BRepAdaptor_Surface(f.wrapped).Cylinder().Axis().Direction()
            return np.array([d.X(), d.Y(), d.Z()])
    return None


def joint_specs(name):
    """[(tool bbox lo, hi, [(diameter, spec)])] for the joint holes cut into the part with this name (joints.CUTS).
    cut_parts() files each cut under the joint key in force when it cuts, and some joints cut before add_fasteners() sets their
    key, so their holes would be filed under the joint before. Each hole also takes the specs of the fasteners joints.py placed
    on its axis (within 80 mm of its center), whichever key it is filed under."""
    out = []
    pts, axs, pnl = fastener_axes()
    for prefix, lst in J.CUTS.items():
        if not name.startswith(prefix):
            continue
        for key, tool in lst:
            reg = J.REGISTRY.get(key, {})
            pns = [reg.get("pn")] + [pn for pn, _ in reg.get("extra", [])]
            tb = tool.BoundingBox()
            ctr = np.array([(tb.xmin + tb.xmax) / 2, (tb.ymin + tb.ymax) / 2, (tb.zmin + tb.zmax) / 2])
            ta = tool_axis(tool)
            if len(pnl) and ta is not None:
                rel = ctr - pts
                off = np.linalg.norm(np.cross(rel, axs), axis=1)
                along = np.abs(np.einsum("ij,ij->i", rel, axs))
                par = np.abs(axs @ ta)
                pns += [pnl[i] for i in np.nonzero((off < 0.05) & (along < 80.0) & (par > 0.999))[0] if pnl[i] not in pns]
            out.append((np.array([tb.xmin, tb.ymin, tb.zmin]) - 0.6, np.array([tb.xmax, tb.ymax, tb.zmax]) + 0.6, pn_cands(pns)))
    return out


MODEL_HOLES = [  # holes the model cuts outside joints.py whose thread its own code gives: (part-name prefix, drawn Ø, drawn depth or "thru", spec)
    ("Process chamber body", 6.00, "thru", "M6x0.75-6H tapped THRU (drill Ø5.25) for the threaded fiber head; its 2-010 face O-ring sits in the "
     "Ø10.80 counterbore [lpbf_low.py, frame op FR-13]"),
    ("Process chamber body", 4.00, 10.0, "M4x0.7-6H tapped 8 deep (drill Ø3.3 x 10): the LW clamp ring's, BW clamp frame's and BW light "
     "bracket's screws [frame_features.py]"),
    ("Chamber lid", 3.30, 8.0, "M4x0.7-6H tapped, drawn at the Ø3.3 tap drill: the LP adapter boss's 4 x M4 [monitoring_parts.lp_adapter_holes]"),
    ("Base plate", 8.00, "thru", "M8x1.25-6H tapped THRU (drill Ø6.8): the leveling mount's M8 stem threads up through the plate (McMaster "
     "5537T983) [the model's part name]"),
]


def model_hole_spec(name, f):
    for key, d, depth, spec in MODEL_HOLES:
        if name.startswith(key) and abs(f["d"] - d) < 0.03 and \
                (f["thru"] if depth == "thru" else (not f["thru"] and abs(f["L"] - depth) < 0.05)):
            return spec
    return ""


def hole_spec(feat, specs, mid):
    d = 2 * feat["r"]
    for lo, hi, cands in specs:
        if np.all(mid >= lo) and np.all(mid <= hi):
            best = min(cands, key=lambda t: abs(t[0] - d), default=None)
            if best and abs(best[0] - d) < 0.03:
                return best[1]
    if abs(d - 11.11) < 0.02:
        return "7/16-20 UNF-2B SAE J1926-1 O-ring boss port (-4); spot face and 12 deg cone per J1926-1"
    return ""


# -------------------------------------------------------------------------------------------------- hidden-line views
VIEWS = {  # name: (N toward the viewer, X of the view)
    "front": ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0)),
    "top": ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),
    "right": ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    "iso": ((1.0, -1.0, 1.0), (1.0, 1.0, 0.0)),
}


def view_axes(name):
    N, X = (np.array(v, float) for v in VIEWS[name])
    N, X = N / np.linalg.norm(N), X / np.linalg.norm(X)
    Y = np.cross(N, X)
    return X, Y, N


def edges_2d(comp, defl):
    """Polylines (and exact lines and circles for the DXF) from an HLR result compound (already in view coordinates)."""
    polys, prims = [], []
    if comp is None or comp.IsNull():
        return polys, prims
    ex = TopExp_Explorer(comp, TopAbs_EDGE)
    while ex.More():
        e = TopoDS.Edge_s(ex.Current())
        ex.Next()
        try:
            c = BRepAdaptor_Curve(e)
        except Exception:
            continue
        u0, u1 = c.FirstParameter(), c.LastParameter()
        typ = c.GetType()
        try:
            if typ == GeomAbs_Line:
                p0, p1 = c.Value(u0), c.Value(u1)
                pts = [(p0.X(), p0.Y()), (p1.X(), p1.Y())]
                prims.append(("line", pts))
            else:
                g = GCPnts_QuasiUniformDeflection(c, defl, u0, u1)
                if not g.IsDone() or g.NbPoints() < 2:
                    continue
                pts = [(g.Value(i).X(), g.Value(i).Y()) for i in range(1, g.NbPoints() + 1)]
                if typ == GeomAbs_Circle:
                    ci = c.Circle()
                    ce = ci.Location()
                    prims.append(("arc", ((ce.X(), ce.Y()), ci.Radius(), pts)))
                else:
                    prims.append(("poly", pts))
        except Exception:
            continue
        polys.append(pts)
    return polys, prims


def hlr_views(solid, size):
    """{view: (visible polylines, hidden polylines, visible prims, hidden prims)} in each view's 2-D frame (mm, model scale)."""
    nf = len(solid.Faces())
    exact = nf <= 900
    defl = max(0.004, 0.0004 * size)
    out = {}
    for name in VIEWS:
        X, Y, N = view_axes(name)
        proj = HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*N), gp_Dir(*X)))
        if exact:
            algo = HLRBRep_Algo()
            algo.Add(solid.wrapped)
            algo.Projector(proj)
            algo.Update()
            algo.Hide()
            h = HLRBRep_HLRToShape(algo)
            vis = [h.VCompound(), h.OutLineVCompound()]
            hid = [h.HCompound(), h.OutLineHCompound()] if name != "iso" else []
        else:
            BRepMesh_IncrementalMesh(solid.wrapped, max(0.05, 0.002 * size), False, 0.3, True)
            algo = HLRBRep_PolyAlgo()
            algo.Load(solid.wrapped)
            algo.Projector(proj)
            algo.Update()
            h = HLRBRep_PolyHLRToShape()
            h.Update(algo)
            vis = [h.VCompound(), h.OutLineVCompound()]
            hid = [h.HCompound(), h.OutLineHCompound()] if name != "iso" else []
        vp, vprim, hp, hprim = [], [], [], []
        for cpd in vis:
            a, b = edges_2d(cpd, defl)
            vp += a
            vprim += b
        for cpd in hid:
            a, b = edges_2d(cpd, defl)
            hp += a
            hprim += b
        out[name] = (vp, hp, vprim, hprim)
    return out, exact


# -------------------------------------------------------------------------------------------------- one part
def analyze(p, kind, rep0, count, note, module_tag, specs, also=()):
    fix = next((v for k, v in FIX.items() if k in p.name), None)
    if fix and fix[0]:
        rep0 = fix[0](rep0)
    R = principal_frame(rep0)
    rep = rotated(rep0, R)
    lo, hi = bb(rep)
    size = float(np.max(hi - lo))
    views, exact = hlr_views(rep, size)
    feats = []
    for g in cylinders(rep):
        if g["span"] < 1.2 * math.pi and g["r"] < 0.6:
            continue
        u = g["u"]
        a0, a1 = g["oc"] + g["t0"] * u, g["oc"] + g["t1"] * u
        mid = (a0 + a1) / 2
        L = g["t1"] - g["t0"]
        if L < 0.05:
            continue
        typ = "hole" if g["hole"] else "boss"
        if g["span"] < 1.6 * math.pi:
            typ = "slot/arc" if g["hole"] else "radius"
        thru = False
        mouth = a1
        if g["hole"]:
            # an end is open when the space just past it is empty out to near the hole's own radius (four probes, three must be
            # empty): a counterbore's inner end opens onto its smaller hole's step, which is solid at that radius, so the
            # counterbore is not THRU and its mouth is the outer end
            p1 = np.cross(u, [1.0, 0.0, 0.0])
            if np.linalg.norm(p1) < 0.1:
                p1 = np.cross(u, [0.0, 1.0, 0.0])
            p1 = p1 / np.linalg.norm(p1)
            p2 = np.cross(u, p1)
            rr = 0.85 * g["r"]

            def open_end(pt):
                return sum(not classify_point(rep, pt + rr * q) for q in (p1, -p1, p2, -p2)) >= 3

            out0 = open_end(a0 - 0.3 * u)
            out1 = open_end(a1 + 0.3 * u)
            thru = out0 and out1
            mouth = a1 if (out1 or not out0) else a0
        spec = hole_spec(g, specs, R.T @ mid) if g["hole"] else ""
        if spec.startswith("counterbore"):                  # the depth the model cuts, which can exceed the catalog's
            spec = re.sub(r"x [0-9.]+ deep", f"x {L:.2f} deep as modeled", spec)
        feats.append(dict(type=typ, d=2 * g["r"], u=u, a0=a0, a1=a1, mouth=mouth, L=L, thru=thru, spec=spec))
    # the drilled run-out below a helical insert's STI thread is drawn as a thread-size hole: say what it is
    sti = [f for f in feats if f["spec"].startswith("STI")]
    for f in feats:
        if f["type"] != "hole" or f["spec"].startswith("STI"):
            continue
        for g in sti:
            if np.allclose(np.abs(f["u"]), np.abs(g["u"]), atol=1e-4) and np.linalg.norm(np.cross(f["a0"] - g["a0"], g["u"])) < 0.05 \
                    and min(np.linalg.norm(f["a0"] - g["a1"]), np.linalg.norm(f["a1"] - g["a0"]), np.linalg.norm(f["a0"] - g["a0"]),
                            np.linalg.norm(f["a1"] - g["a1"])) < 0.1:
                f["spec"] = "drill run-out beyond the insert's thread: drill the STI tap drill on to this depth"
                break
    for f in feats:
        if f["type"] == "hole" and not f["spec"]:
            f["spec"] = model_hole_spec(p.name, f)
    # identical features (same type, size, axis, depth and spec) share one F-number; radii (partial arcs) are listed apart
    feats.sort(key=lambda f: (-(f["type"] == "hole"), -f["d"], round(f["mouth"][2], 1), round(f["mouth"][0], 1), round(f["mouth"][1], 1)))
    groups = {}
    for f in feats:
        ax_ = int(np.argmax(np.abs(f["u"])))
        axis = "XYZ"[ax_] if abs(f["u"][ax_]) > 0.999 else "oblique ({:.2f}, {:.2f}, {:.2f})".format(*f["u"])
        f["axis"] = axis
        key = (f["type"], round(f["d"], 2), axis, f["thru"], 0.0 if f["thru"] else round(f["L"], 1), f["spec"])
        groups.setdefault(key, []).append(f)
    for k, (key, lst) in enumerate(groups.items()):
        for f in lst:
            f["grp"] = k + 1
    mat, rho = item_material(p.name, rep0) or material_text(p)
    vol = rep.Volume()
    mass = vol * rho / 1e6        # the drawn solid's (the model's mass_kg is a placeholder for many made parts)
    valid = bool(rep0.isValid())
    if not valid:
        print(f"  WARNING: OpenCascade reports {p.name[:60]!r}'s solid as not valid", flush=True)
    return dict(name=p.name, kind=kind, lo=lo, hi=hi, size=size, views=views, exact=exact, feats=feats, valid=valid,
                pos_rank=[planar_positions(rep, k) for k in range(3)], count=count, note=note, mat=mat, rho=rho, mass=mass,
                bom=p.bom, finish=finish_text(p, kind, mat), module=module_tag, mcm=p.mcm, rotated=not np.allclose(R, np.eye(3)),
                fixnote=fix[1] if fix else "", also=list(also))


def crit_rows(name):
    rows = [(f, r, s) for k, f, r, s in CRIT if k in name]
    lab = (MOD_RE.search(name) or [None, None])[1]
    if lab:
        rows = [module_row(lab, *row) for row in rows]
    for gk, g in (ALL_GLANDS or M.GLANDS).items():
        mk = re.search(r"_(S25|M50C|M50|L75|B3)$", gk)
        if mk and mk.group(1) != lab:
            continue                       # another module's gland plate or rod gland
        mk = re.match(r"reservoir_lid_([SML])$", gk)
        if mk and f"Reservoir {mk.group(1)} " not in name:
            continue                       # another reservoir's lid
        part = next((v for k, v in GLAND_PART.items() if gk.startswith(k)), None)
        if part and part in name and g.get("depth") and not any(f"{g['width']:.2f} +/-0.05 wide" in r[1] for r in rows):
            dt = "half-dovetail " if g.get("dovetail") else ""
            rows.append((f"{dt}O-ring groove: {gk} ({g.get('ring')}, {g.get('cs')} mm cord)",
                         f"{g['depth']:.2f} +/-0.05 deep x {g['width']:.2f} +/-0.05 wide; Ra <= 0.8 um on the sealing face, 1.6 um on the flanks",
                         "seals.py (Parker ORD 5700 at +/-0.05)"))
    seen, out = set(), []
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0])
            out.append(r)
    return out


# -------------------------------------------------------------------------------------------------- sheet layout
SCALES = [10, 5, 4, 3, 2.5, 2, 1.5, 1, 1 / 1.5, 1 / 2, 1 / 2.5, 1 / 3, 1 / 4, 1 / 5, 1 / 6, 1 / 8, 1 / 10]


def fmt(v):
    v = 0.0 if abs(v) < 0.005 else v
    return f"{v:.2f}".rstrip("0").rstrip(".")


def scale_label(s):
    if s >= 1:
        return f"{s:g}:1"
    return f"1:{1 / s:g}"


def layout(info):
    dx, dy, dz = (info["hi"] - info["lo"])
    dx, dy, dz = max(dx, 1.0), max(dy, 1.0), max(dz, 1.0)
    left, bottom, gap = 26.0, 22.0, 20.0
    aw, ah = COL_X - BORDER - 6.0 - left, SHEET_H - 2 * BORDER - bottom - 14.0
    for s in SCALES:
        if s * (dx + dy) + gap <= aw and s * (dz + dy) + gap <= ah:
            break
    x0 = BORDER + left
    y0 = BORDER + bottom
    front = (x0, y0)
    top = (x0, y0 + s * dz + gap)
    right = (x0 + s * dx + gap, y0)
    iso_box = (x0 + s * dx + gap, y0 + s * dz + gap, COL_X - 6.0, SHEET_H - BORDER - 8.0)
    return s, dict(front=front, top=top, right=right, iso=iso_box)


def view_lo(info, name):
    """The view's 2-D coordinates of the part's datum corner (min x, min y, min z)."""
    X, Y, N = view_axes(name)
    lo, hi = info["lo"], info["hi"]
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    pu, pv = corners @ X, corners @ Y
    return pu.min(), pv.min(), pu.max(), pv.max()


def to_sheet(info, name, origin, s, pts):
    u0, v0, _, _ = view_lo(info, name)
    return [(origin[0] + s * (u - u0), origin[1] + s * (v - v0)) for u, v in pts]


def iso_fit(info, box):
    vp = info["views"]["iso"][0]
    if not vp:
        return None
    allp = np.array([q for pl in vp for q in pl])
    umin, vmin = allp.min(axis=0)
    umax, vmax = allp.max(axis=0)
    bw, bh = box[2] - box[0], box[3] - box[1]
    k = min(bw / max(umax - umin, 1e-6), bh / max(vmax - vmin, 1e-6)) * 0.85
    ox = box[0] + (bw - k * (umax - umin)) / 2 - k * umin
    oy = box[1] + (bh - k * (vmax - vmin)) / 2 - k * vmin
    return k, ox, oy


# -------------------------------------------------------------------------------------------------- PDF (matplotlib)
def draw_pdf_sheet(fig, info, number, title, sheet_no, n_sheets, rows_feats, rows_crit, notes, commit, first=True):
    import matplotlib.patches as mpatches
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, SHEET_W)
    ax.set_ylim(0, SHEET_H)
    ax.set_aspect("equal")
    ax.axis("off")
    k = 72 / 25.4                                   # points per mm
    LW_V, LW_H, LW_D = 0.55, 0.3, 0.22

    def T(x, y, s, size=2.2, **kw):
        ax.text(x, y, us(s), fontsize=size * k, family="DejaVu Sans", **kw)

    ax.add_patch(mpatches.Rectangle((BORDER, BORDER), SHEET_W - 2 * BORDER, SHEET_H - 2 * BORDER, fill=False, lw=0.9))
    ax.plot([COL_X, COL_X], [BORDER, SHEET_H - BORDER], color="k", lw=0.5)
    s, L = (None, None)
    if first:
        s, L = layout(info)
        for name in ("front", "top", "right"):
            vp, hp, _, _ = info["views"][name]
            for pl in hp:
                q = to_sheet(info, name, L[name], s, pl)
                ax.plot(*zip(*q), color="0.35", lw=LW_H, ls=(0, (3, 1.5)))
            for pl in vp:
                q = to_sheet(info, name, L[name], s, pl)
                ax.plot(*zip(*q), color="k", lw=LW_V, solid_capstyle="round")
            u0, v0, u1, v1 = view_lo(info, name)
            ox, oy = L[name]
            T(ox, oy + s * (v1 - v0) + 2.5, name.upper() + (" (datum corner lower left)" if name == "front" else ""), 2.0, color="0.3")
        fit = iso_fit(info, L["iso"])
        if fit:
            kk, ox, oy = fit
            for pl in info["views"]["iso"][0]:
                ax.plot([ox + kk * u for u, v in pl], [oy + kk * v for u, v in pl], color="k", lw=LW_V * 0.8)
            T(L["iso"][0], L["iso"][3] - 2, "ISOMETRIC (not to scale)", 2.0, color="0.3")
        # ordinate dimensions
        lo = info["lo"]

        def ordinates(view, axis3, along, side):
            X, Y, N = view_axes(view)
            u0, v0, u1, v1 = view_lo(info, view)
            ox, oy = L[view]
            span_sheet = s * (info["hi"][axis3] - info["lo"][axis3])
            n_max = max(2, int((span_sheet + 5.2) / 2.6) + 1)          # what fits along the view, with a label's overflow each side
            vals = sorted(info["pos_rank"][axis3][:n_max])
            true = []
            for val in vals:
                pnt = lo.copy()
                pnt[axis3] = val
                true.append(ox + s * ((pnt @ X) - u0) if along == "u" else oy + s * ((pnt @ Y) - v0))
            start = ox if along == "u" else oy
            lab = spread(true, 2.6, start - 1.0)          # labels 2.6 mm apart, each crowd centered on its features
            for val, t, q in zip(vals, true, lab):
                rel = val - lo[axis3]
                if along == "u":
                    ytxt = oy - 4.0
                    ax.plot([t, t, q], [oy - 1.0, ytxt + 1.2, ytxt + 0.4], color="k", lw=LW_D)
                    T(q, ytxt, fmt(rel), 1.9, rotation=90, ha="center", va="top")
                else:
                    xtxt = ox - 4.0
                    ax.plot([ox - 1.0, xtxt + 1.2, xtxt + 0.4], [t, t, q], color="k", lw=LW_D)
                    T(xtxt, q, fmt(rel), 1.9, ha="right", va="center")
            # axis label, clear of the labels
            if along == "u":
                T(min(ox, lab[0] if lab else ox) - 3.0, oy - 4.0, "XYZ"[axis3], 2.0, ha="right", va="top", weight="bold")
            else:
                T(ox - 4.0, max(oy + s * (v1 - v0), lab[-1] if lab else oy) + 3.0, "XYZ"[axis3], 2.0, ha="right", va="bottom", weight="bold")

        ordinates("front", 0, "u", "bottom")
        ordinates("front", 2, "v", "left")
        ordinates("top", 1, "v", "left")
        ordinates("right", 1, "u", "bottom")
        # feature labels where the axis is normal to the view
        spots = {}
        for f in info["feats"]:
            ax_ = int(np.argmax(np.abs(f["u"])))
            if abs(f["u"][ax_]) < 0.999 or f["type"] not in ("hole", "boss"):
                continue
            view = {0: "right", 1: "front", 2: "top"}[ax_]
            X, Y, N = view_axes(view)
            u0, v0, u1, v1 = view_lo(info, view)
            ox, oy = L[view]
            c = f["mouth"]
            xs, ys = ox + s * (c @ X - u0), oy + s * (c @ Y - v0)
            key = (view, round(xs / 1.2), round(ys / 1.2))
            lst = spots.setdefault(key, [xs, ys, []])[2]
            if f["grp"] not in lst:
                lst.append(f["grp"])
        for xs, ys, lst in spots.values():
            ax.plot([xs, xs + 1.6], [ys, ys + 1.6], color="tab:blue", lw=0.2)
            T(xs + 1.7, ys + 1.7, "/".join(f"F{g}" for g in sorted(lst)), 1.5, color="tab:blue")
        T(BORDER + 3, BORDER + 3, "Ordinate dimensions from the datum corner (min X, min Y, min Z of the part). F-numbers: the feature table.",
          1.9, color="0.3")
    # right column: tables
    y = SHEET_H - BORDER - 4.0
    x = COL_X + 3.0
    wcol = SHEET_W - BORDER - x - 2.0

    def para(txt, size=1.9, width=None, bold=False, color="k", indent=0.0):
        nonlocal y
        width = width or int(wcol / (size * 0.53))
        for line in textwrap.wrap(txt, width=width, subsequent_indent="   " if indent else "") or [""]:
            T(x + indent, y, line, size, va="top", weight="bold" if bold else "normal", color=color)
            y -= size * 1.35

    if rows_feats:
        para("FEATURES (position = mouth of the hole, from the datum corner)", 2.1, bold=True)
        for r in rows_feats:
            para(r, 1.65, width=int(wcol / (1.65 * 0.52)), indent=1)
        y -= 1.5
    if rows_crit:
        para("TOLERANCES AND FINISHES THE ANALYSES NEED", 2.1, bold=True)
        for f, req, src in rows_crit:
            para(f"{f}: {req} [{src}]", 1.7, indent=1)
        y -= 1.5
    if notes:
        para("NOTES", 2.1, bold=True)
        for nn in notes:
            para(nn, 1.75, indent=1)
    # title block
    tb_y0 = BORDER
    ax.plot([COL_X, SHEET_W - BORDER], [tb_y0 + TB_H, tb_y0 + TB_H], color="k", lw=0.6)
    ty = tb_y0 + TB_H - 4.0
    for line in textwrap.wrap(title, 62)[:3]:
        T(COL_X + 3, ty, line, 2.6, weight="bold", va="top")
        ty -= 3.6
    fields = [("DRAWING", f"{number}   SHEET {sheet_no} OF {n_sheets}"),
              ("MATERIAL", info["mat"]),
              ("FINISH", info["finish"]),
              ("QTY PER MACHINE", f"{info['count']}" + (f" ({info['note']})" if info["note"] else "") + (" (with the parts named in the notes)" if info.get("also") else "") + f"   BOM LINE {info['bom'] or '-'}"),
              ("MASS EACH", f"{info['mass'] * 1000:.1f} g" if info["mass"] < 1 else f"{info['mass']:.2f} kg"),
              ("SCALE / UNITS", f"{scale_label(s) if s else '-'}   mm   THIRD-ANGLE PROJECTION   ANSI B"),
              ("GENERAL TOLERANCE", "ISO 2768-mK, break edges 0.2-0.4, Ra 3.2 um unless stated (the generator's suggested defaults)"),
              ("SOURCE", f"cad/drawings.py from cad/lpbf_low.py at {commit}, {TODAY}"),
              ("STATUS", "GENERATED, NOT CHECKED by a machinist or an engineer: check every dimension against the model before cutting")]
    for lab, val in fields:
        T(COL_X + 3, ty, lab, 1.6, color="0.35", va="top")
        lines = textwrap.wrap(val, 82)
        for j, line in enumerate(lines[:2]):
            T(COL_X + 33, ty, line, 1.75, va="top", weight="bold" if lab in ("DRAWING", "STATUS") else "normal",
              color="firebrick" if lab == "STATUS" else "k")
            ty -= 2.3
        ty -= 0.6
    # third-angle symbol
    sx, sy = SHEET_W - BORDER - 22, tb_y0 + 4
    ax.add_patch(mpatches.Circle((sx + 15, sy + 3), 2.6, fill=False, lw=0.4))
    ax.add_patch(mpatches.Circle((sx + 15, sy + 3), 1.1, fill=False, lw=0.4))
    ax.plot([sx, sx + 8, sx + 8, sx, sx], [sy + 1.2, sy + 0.2, sy + 5.8, sy + 4.8, sy + 1.2], color="k", lw=0.4)
    return s, L


def spread(vals, gap, lo_limit=None):
    """Positions for labels at least `gap` apart, each crowd centered on its true positions, none below lo_limit."""
    groups = [[v] for v in sorted(vals)]

    def start(g):
        return sum(g) / len(g) - (len(g) - 1) * gap / 2

    merged = True
    while merged:
        merged, out = False, []
        for g in groups:
            if out and start(out[-1]) + len(out[-1]) * gap > start(g) + 1e-9:
                out[-1] = out[-1] + g
                merged = True
            else:
                out.append(g)
        groups = out
    pos = [start(g) + i * gap for g in groups for i in range(len(g))]
    if lo_limit is not None and pos and pos[0] < lo_limit:
        pos = [q + (lo_limit - pos[0]) for q in pos]
        for i in range(1, len(pos)):                     # shifting up may close gaps above: re-space
            pos[i] = max(pos[i], pos[i - 1] + gap)
    return pos


def feature_rows(info):
    rows, radii = [], {}
    lo = info["lo"]
    seen = {}
    for f in info["feats"]:
        seen.setdefault(f["grp"], []).append(f)
    for g, lst in seen.items():
        f = lst[0]
        if f["type"] in ("slot/arc", "radius"):
            k = ("inside" if f["type"] == "slot/arc" else "outside", round(f["d"] / 2, 2), f["axis"])
            radii[k] = radii.get(k, 0) + len(lst)
            continue
        depth = "THRU" if f["thru"] else f"depth {f['L']:.2f}"
        if f["type"] == "boss":
            depth = f"length {f['L']:.2f}"
        what = "hole Ø" if f["type"] == "hole" else "OD Ø"
        spec = f"; {f['spec']}" if f["spec"] else ""
        n = f"{len(lst)} x " if len(lst) > 1 else ""
        at = "; ".join(f"({fmt(c[0])}, {fmt(c[1])}, {fmt(c[2])})" for c in (q["mouth"] - lo for q in lst))
        rows.append(f"F{g}  {n}{what}{f['d']:.2f} along {f['axis']}, {depth}{spec}; at X, Y, Z: {at}")
    if radii:
        rows.append("Radii: " + "; ".join(f"R{r:.2f} {side} ({n}, axis {ax})" for (side, r, ax), n in sorted(radii.items(), key=lambda t: -t[0][1])))
    return rows


def part_notes(info, p_name):
    n = []
    n.append(f"Part: {p_name}")
    for a in info.get("also", []):
        n.append(f"Same part: {a}")
    if info.get("fixnote"):
        n.append(info["fixnote"])
    if info.get("rotated"):
        n.append("Drawn square to the part's own faces (turned from its place in the machine); the datum corner is that of the part as drawn.")
    if info["kind"] == "sheet":
        n.append("Sheet or welded fabrication, shown as finished. Stainless seams: TIG with ER316L and an argon back purge, short balanced "
                 "passes (as machining.md gives for the module body); continuous where the part holds the argon; machine sealing faces "
                 "after welding.")
    if "Overflow bin (" in p_name:
        n.append("Weld the 1.5 mm 316L box from the inside out, continuous; weld the flange; then face the flange and cut the groove in one "
                 "setup. Rails: Nitronic 60 flat 9 x 4, welded to the long walls, parallel to the flange face.")
    if "Process chamber body" in p_name:
        n.append("Through-frame from 5-1/2 in. 6061 plate (as named in the model); machine it in the setups machining.md gives.")
    n += [v for k, v in SHEET_NOTES.items() if k in p_name]
    n += [v for k, v in MODEL_GAPS.items() if k in p_name]
    if "Overflow bin grip fin" in p_name:
        n.append("The model joins the fin to the bin's 316L front wall with no fastener, and 6061 cannot be welded to 316L. Decide how it "
                 "is fixed (screws into the wall, or the fin made in 316L and welded on) before cutting.")
    if "Build module" in p_name:
        n.append("Weld (ER316L, argon back purge) before finishing the bore, spigot and groove in one setup; hone the bore to H7 "
                 "(machining.md, welding and honing).")
    if "envelope" in p_name.lower() and not info.get("fixnote"):
        n.append("The model draws this part as an envelope (its name says so): the sheet gives its size and where it meets other parts, "
                 "not its detail. Detail it, or take the bought part's own drawing, before making it.")
    if info.get("valid") is False:
        n.append("OpenCascade reports the model's solid for this part as not valid: its mass and hidden lines may be wrong. "
                 "Check the model before cutting.")
    if info["exact"] is False:
        n.append("Views from the meshed hidden-line algorithm (a part with many faces): lines are polygonal to about 0.002 x size.")
    n.append("Holes are drawn in the model at their thread's nominal diameter (tapped) or the insert's installed diameter (STI): "
             "cut them to the feature table's spec, not to the drawn size.")
    return n


# -------------------------------------------------------------------------------------------------- DXF
def fit_circle(pts):
    """Least-squares circle through 2-D points: (cx, cy, r, max residual)."""
    P = np.asarray(pts, float)
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(axis=1)
    (cx, cy, c), *_ = np.linalg.lstsq(A, b, rcond=None)
    r = math.sqrt(max(c + cx * cx + cy * cy, 0.0))
    res = np.abs(np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r)
    return cx, cy, r, float(res.max())


def rdp(pts, eps):
    """Ramer-Douglas-Peucker simplification."""
    if len(pts) < 3:
        return list(pts)
    P = np.asarray(pts, float)
    a, b = P[0], P[-1]
    ab = b - a
    n = np.hypot(*ab)
    D = P - a
    d = np.abs(ab[0] * D[:, 1] - ab[1] * D[:, 0]) / n if n > 1e-12 else np.hypot(D[:, 0], D[:, 1])
    i = int(np.argmax(d))
    if d[i] > eps:
        return rdp(pts[:i + 1], eps)[:-1] + rdp(pts[i:], eps)
    return [tuple(a), tuple(b)]


def add_curve(msp, pts, layer, ox, oy):
    """A projected curve as a CIRCLE or ARC when it is one (HLR hands many circles back as splines), else a simplified polyline."""
    q = [(ox + a, oy + b) for a, b in pts]
    if len(q) >= 5:
        cx, cy, r, res = fit_circle(q)
        if r < 5000 and res < 0.003:
            if math.dist(q[0], q[-1]) < 1e-4:
                msp.add_circle((cx, cy), r, dxfattribs={"layer": layer})
                return
            ang = [math.degrees(math.atan2(y - cy, x - cx)) % 360.0 for x, y in q]
            a0, a1, am = ang[0], ang[-1], ang[len(ang) // 2]
            if not ((am - a0) % 360.0 < (a1 - a0) % 360.0):
                a0, a1 = a1, a0
            msp.add_arc((cx, cy), r, a0, a1, dxfattribs={"layer": layer})
            return
    msp.add_lwpolyline(rdp(q, 0.003), dxfattribs={"layer": layer})


def write_dxf(path, info, number, title, rows_feats, rows_crit, notes, commit):
    import ezdxf
    doc = ezdxf.new("R2018", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for lay, col, lt in (("VISIBLE", 7, "CONTINUOUS"), ("HIDDEN", 8, "DASHED"), ("DIM", 3, "CONTINUOUS"), ("TEXT", 2, "CONTINUOUS"),
                         ("FEATURE", 5, "CONTINUOUS")):
        if lay not in doc.layers:
            doc.layers.add(lay, color=col, linetype=lt)
    dx, dy, dz = info["hi"] - info["lo"]
    gap = max(20.0, 0.25 * max(dx, dy, dz))
    origins = {"front": (0.0, 0.0), "top": (0.0, dz + gap), "right": (dx + gap, 0.0)}
    for name, o in origins.items():
        u0, v0, _, _ = view_lo(info, name)
        vp, hp, vprim, hprim = info["views"][name]
        for layer, prims in (("VISIBLE", vprim), ("HIDDEN", hprim)):
            for kind, data in prims:
                if kind == "line":
                    (a, b), (c, d) = data
                    msp.add_line((o[0] + a - u0, o[1] + b - v0), (o[0] + c - u0, o[1] + d - v0), dxfattribs={"layer": layer})
                elif kind == "arc":
                    (cx, cy), r, pts = data
                    full = math.dist(pts[0], pts[-1]) < 1e-6 and len(pts) > 3
                    if full:
                        msp.add_circle((o[0] + cx - u0, o[1] + cy - v0), r, dxfattribs={"layer": layer})
                    else:                                           # a true ARC, counter-clockwise from start to end
                        ang = [math.degrees(math.atan2(b - cy, a - cx)) % 360.0 for a, b in pts]
                        a0_, a1_, am = ang[0], ang[-1], ang[len(ang) // 2]
                        if not ((am - a0_) % 360.0 < (a1_ - a0_) % 360.0):
                            a0_, a1_ = a1_, a0_
                        msp.add_arc((o[0] + cx - u0, o[1] + cy - v0), r, a0_, a1_, dxfattribs={"layer": layer})
                else:
                    add_curve(msp, data, layer, o[0] - u0, o[1] - v0)
        msp.add_text(name.upper(), height=max(2.5, 0.02 * max(dx, dz)), dxfattribs={"layer": "TEXT"}).set_placement((o[0], o[1] - 0.12 * gap - 3))
    lo = info["lo"]
    th = max(1.8, 0.012 * max(dx, dy, dz))
    for view, axis3, along in (("front", 0, "u"), ("front", 2, "v"), ("top", 1, "v")):
        X, Y, N = view_axes(view)
        u0, v0, _, _ = view_lo(info, view)
        o = origins[view]
        for val in sorted(info["pos_rank"][axis3]):
            pnt = lo.copy()
            pnt[axis3] = val
            try:
                if along == "u":
                    xs = o[0] + (pnt @ X) - u0
                    msp.add_ordinate_x_dim(feature_location=(xs, o[1]), offset=(0, -0.3 * gap), origin=(o[0], o[1]),
                                           dimstyle="EZDXF", override={"dimtxt": th}, dxfattribs={"layer": "DIM"}).render()
                else:
                    ys = o[1] + (pnt @ Y) - v0
                    msp.add_ordinate_y_dim(feature_location=(o[0], ys), offset=(-0.3 * gap, 0), origin=(o[0], o[1]),
                                           dimstyle="EZDXF", override={"dimtxt": th}, dxfattribs={"layer": "DIM"}).render()
            except Exception:
                pass
    tx = dx + dy + 2 * gap
    body = [title, f"Drawing {number}. Generated by cad/drawings.py from lpbf_low.py at {commit}, {TODAY}. NOT CHECKED: check before cutting.",
            f"Material: {info['mat']}. Finish: {info['finish']}. Qty {info['count']} {info['note']}. Mass {info['mass'] * 1000:.1f} g each.",
            "Units mm. Third-angle projection. Views at 1:1. General tolerance ISO 2768-mK unless stated (suggested default).", "", "FEATURES"] + rows_feats + \
        ["", "TOLERANCES AND FINISHES"] + [f"{a}: {b} [{c}]" for a, b, c in rows_crit] + ["", "NOTES"] + notes
    mt = msp.add_mtext("\\P".join(us(b).replace("Ø", "%%c") for b in body), dxfattribs={"layer": "TEXT", "char_height": th})
    mt.set_location((tx, dz + dy + gap))
    mt.dxf.width = max(160.0, 0.8 * (dx + dy))
    doc.saveas(path)


# -------------------------------------------------------------------------------------------------- main
def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()[:48]


def short_title(name):
    t = re.sub(r"\s*\(.*$", "", name).strip()
    return t or name[:60]


def git_commit():
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        return "?"


def item_labels(groups):
    """'left', 'right front', ... for the distinct solids of one part, from where they sit relative to each other."""
    if len(groups) < 2:
        return [""] * len(groups)
    cs = np.array([(bb(r)[0] + bb(r)[1]) / 2 for r, _, _ in groups])
    mean = cs.mean(axis=0)
    spread = np.ptp(cs, axis=0)
    axes = [int(np.argmax(spread))] if len(groups) == 2 else [k for k in range(3) if spread[k] > 5.0]
    words = (("left", "right"), ("front", "back"), ("lower", "upper"))
    labs = [" ".join(words[k][0] if c[k] < mean[k] else words[k][1] for k in axes) for c in cs]
    if len(set(labs)) < len(labs):                       # fall back to letters where position does not tell them apart
        labs = [f"{l} {chr(97 + i)}".strip() for i, l in enumerate(labs)]
    return labs


def collect(only=None):
    from inventory import kind as inv_kind
    picked = []          # (part, kind, module tag)
    seen = set()
    mods = os.environ.get("DWG_MODULES", "M50,S25,L75,M50C,B3").split(",")
    # the last pass is the default M50 (monitoring off): since 2026-12-09 it has made parts the monitoring build replaces,
    # such as the LP blanking cap (the adapter boss takes its place there), and only those it adds (seen) get sheets
    # M50C and B3 (2026-12-09, tensile-bars.md §10): their own parts, the parts whose names carry the module's label
    for mod, brush, mon in (("M50", True, True), ("S25", False, True), ("L75", False, True), ("M50C", False, True), ("B3", False, True),
                            ("M50", False, False)):
        if mod not in mods:
            continue
        parts = M.build(include_tray=False, module=mod, fasteners=True, monitoring=mon, brush=brush)
        if mon:
            ALL_GLANDS.update(M.GLANDS)
        else:                                            # same glands as the M50 pass; keep those, add any new
            for k_, v_ in M.GLANDS.items():
                ALL_GLANDS.setdefault(k_, v_)
        for p in parts:
            k = made_kind(p, inv_kind(p))
            if not k:
                continue
            if mod != "M50" and not (mod in p.name or re.search(r"Reservoir [SL]\b", p.name)):
                continue
            if p.name in seen:
                continue
            if only and not any(o in p.name for o in only):
                continue
            seen.add(p.name)
            picked.append((p, k, mod, joint_specs(p.name)))
    return picked


def order_key(item):
    p = item[0]
    for i, key in enumerate(PRIORITY):
        if key in p.name:
            return (0, i, p.name)
    return (1, p.bom or "~", p.name)


def main(argv):
    only = None
    for a in argv:
        if a.startswith("--only="):
            only = [s for s in a.split("=", 1)[1].split(",") if s]
    if "--priority" in argv:
        only = list(PRIORITY)
    # a subset (--only, --priority) numbers its sheets from DLP-001 and writes its own index and set, so it goes to /tmp
    # unless --out says otherwise: written into drawings/ it would mix with the full set's sheets and replace its index
    default_out = OUT if only is None else pathlib.Path("/tmp/dlp-drawings-subset")
    out = pathlib.Path(next((a.split("=", 1)[1] for a in argv if a.startswith("--out=")), default_out))
    if out != OUT:
        print(f"writing to {out}", flush=True)
    (out / "pdf").mkdir(parents=True, exist_ok=True)
    (out / "dxf").mkdir(parents=True, exist_ok=True)
    if "--no-parts" not in argv and not any(a.startswith("--only=") for a in argv):
        for old in list((out / "pdf").glob("DLP-*.pdf")) + list((out / "dxf").glob("DLP-*.dxf")):
            old.unlink()                                      # numbers move when parts are added: no stale sheets
    commit = git_commit()
    t0 = time.time()
    index = []
    if "--no-parts" not in argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        picked = collect(only)
        picked.sort(key=order_key)
        print(f"{len(picked)} made parts in {time.time() - t0:.0f} s", flush=True)
        # pass 1: the distinct solids, with copies under other names merged (same solid, or its mirror image: opposite hand)
        items = []
        for p, kind, mod, specs in picked:
            groups = group_solids(p.shape)
            labs = item_labels(groups)
            for gi, (rep, count, note) in enumerate(groups):
                fix = next((v for k, v in FIX.items() if k in p.name), None)
                rep_f = fix[0](rep) if (fix and fix[0]) else rep
                mat = (item_material(p.name, rep) or material_text(p))[0]
                sig = signature(rep_f)
                rot = rotated(rep_f, principal_frame(rep_f))
                label = p.name + ("" if len(groups) == 1 else f" ({labs[gi]})")
                hit = None
                for it in items:
                    if it["sig"] != sig or it["mat"] != mat:
                        continue
                    ka = vtx_key(it["rot"], "id")
                    if any(vtx_key(rot, m) == ka for m in ("id", "rz", "rx", "ry")):
                        hit = (it, "")
                        break
                    if any(vtx_key(rot, m) == ka for m in ("mx", "my", "mz")):
                        hit = (it, "opposite hand")
                        break
                if hit:
                    it, hand = hit
                    it["count"] += count
                    it["also"].append(f"{label}, {count} off" + (f", {hand}" if hand else ""))
                    continue
                items.append(dict(p=p, kind=kind, mod=mod, specs=specs, rep=rep, count=count, note=note, gi=gi, ng=len(groups), lab=labs[gi], mat=mat,
                                  sig=sig, rot=rot, also=[]))
        print(f"{len(items)} distinct solids in {time.time() - t0:.0f} s", flush=True)
        # pass 2: the sheets
        set_pdf = PdfPages(out / "drawing-set.pdf")
        for num, it in enumerate(items, 1):
            p, kind, mod, specs, rep, count, note = it["p"], it["kind"], it["mod"], it["specs"], it["rep"], it["count"], it["note"]
            number = f"DLP-{num:03d}"
            t1 = time.time()
            try:
                info = analyze(p, kind, rep, count, note, mod, specs, also=it["also"])
            except Exception as e:                                   # never lose the whole set to one part
                print(f"{number} FAILED {p.name[:60]}: {e!r}", flush=True)
                continue
            base = short_title(p.name)
            if it["ng"] > 1:
                base = re.sub(r",\s*(left|right|front|back)$", "", base)
            title = base + ("" if it["ng"] == 1 else f", {it['lab']}")
            rows_f = feature_rows(info)
            rows_c = [r for r in crit_rows(p.name)          # the door balance shaft's two pieces: the thread is the 303 shaft's
                      if not (r[0].startswith("M12 x 1 end thread") and "303" not in info["mat"])]
            notes = part_notes(info, p.name)
            # how many feature lines fit beside the views: about 120 lines of 1.65 mm text, less what the other tables take
            cap_lines = max(20, 112 - 2 * len(rows_c) - 3 * len(notes))
            pages, cur, used = [], [], 0
            for r in rows_f:
                n_l = len(textwrap.wrap(r, width=int((SHEET_W - BORDER - COL_X - 5.0) / (1.65 * 0.52)))) or 1
                lim = cap_lines if not pages else 150
                if cur and used + n_l > lim:
                    pages.append(cur)
                    cur, used = [], 0
                cur.append(r)
                used += n_l
            pages.append(cur)
            fname = f"{number}-{slug(title)}"
            with PdfPages(out / "pdf" / f"{fname}.pdf") as pp:
                for si, rows in enumerate(pages):
                    fig = plt.figure(figsize=(SHEET_W / 25.4, SHEET_H / 25.4))
                    draw_pdf_sheet(fig, info, number, title, si + 1, len(pages), rows,
                                   rows_c if si == 0 else [], notes if si == 0 else [], commit, first=(si == 0))
                    pp.savefig(fig)
                    set_pdf.savefig(fig)
                    plt.close(fig)
            write_dxf(out / "dxf" / f"{fname}.dxf", info, number, title, rows_f, rows_c, notes, commit)
            sc, _ = layout(info)
            index.append(dict(number=number, title=title, part=p.name, also=" | ".join(it["also"]), module=mod, kind=kind, qty=info["count"],
                              hand=note, material=info["mat"], finish=info["finish"], bom=p.bom, mass_g=round(info["mass"] * 1000, 1),
                              size_mm="x".join(f"{v:.1f}" for v in info["hi"] - info["lo"]), features=len(rows_f),
                              sheets=len(pages), scale=scale_label(sc), pdf=f"pdf/{fname}.pdf", dxf=f"dxf/{fname}.dxf",
                              views="exact" if info["exact"] else "meshed", solid_valid=info["valid"]))
            print(f"{number} {title[:60]:60s} {len(rows_f):3d} rows {len(pages)} sh {scale_label(sc):>6s} {time.time() - t1:5.1f} s",
                  flush=True)
        set_pdf.close()
        if index:
            with open(out / "index.csv", "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(index[0]))
                w.writeheader()
                w.writerows(index)
            (out / "index.json").write_text(json.dumps(dict(commit=commit, date=TODAY, sheets=index), indent=1))
    if "--no-assembly" not in argv and not only:
        import drawings_assembly as DA
        DA.main(out, commit)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
