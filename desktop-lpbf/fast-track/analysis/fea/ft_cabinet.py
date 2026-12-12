"""Cantilevered parts in the fast-track control cabinet and on the machine's brackets, checked with CalculiX (#408).

Sterling, after the progression video (v3): "Are some of those electrical box components going to be badly cantilevered?"
Every part in the cabinet stands out from a vertical back panel, so every one of them is a cantilever: the question is
how far its center of mass sits from its mount, what holds it there, and what that mount sees in a knock or in transport.

Steps (each writes its own section of analysis/out/fea/cabinet.json and is rendered into cabinet.md):

  inventory   every part in the cabinet, on its door and on the machine's brackets (fan, stack light), in each layout:
              its mass (data sheet, with the link), its center of mass and bounding box (the CAD's solids, uniform
              density), its mount, and the moment arm from the mount to the center of mass. The CAD is
              cad/ft_electrical.py's own cabinet() for each state, so this re-runs on a changed layout.
  screen      hand calculations: the moment at each mount at 1 g and in the design shock, the fastener forces that
              follow, and a flag for the FEA (large moment arm, single DIN clip under a heavy part, a sheet panel
              carrying a point load, a light bracket).
  fea [STEP,...]   the CalculiX runs behind section 4, single-threaded (all of them: about 1.5 h on one core):
              cab    the whole cabinet: FT-1 on its stand as drawn ('drawn') and on the braced table ('table2'; the
                     first table, with diagonals, did not fit the bench), FT-1 and FT-0 in a crate ('crate'), each
                     crate run posted hard-mounted and on the 5 Hz cushion
              joints the table with its joints as springs ('table2_jk...', section 4.1b) and the struts' check
                     ('table3_jk...'): 15 short runs, 4 side by side (about 25 min)
              din    the heavy DIN parts' local models (screws every 100 and 50 mm; rail A as TS35 x 15) and controls
              side   the side-screwed supplies (the HRP-600; the LRS-350 before and on its shelf)
              fan, stack   the brackets outside the cabinet
              conv   the SDR-240's local model at 2 and 0.5 mm elements
  verdict     the verdict table from cabinet.json, then the report (md)
  md          the report alone

World frame as ft_model (mm): +x the recoat direction (the cabinet's door faces +x), +y to the back, +z up. The back
panel's front face is at x = 451.7; the DIN rails' tops (where a device's clip seats) at x = 459.2.

Run:  /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/fea/ft_cabinet.py inventory   (then screen, fea, verdict)
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys
import time

os.environ.setdefault("FT_STRUCT_RUN", "/tmp/ft-cabinet-fea")
HERE = pathlib.Path(__file__).resolve().parent              # desktop-lpbf/fast-track/analysis/fea
FT = HERE.parents[1]                                         # desktop-lpbf/fast-track
sys.path.insert(0, str(FT.parent / "cad"))                   # desktop-lpbf/cad: the vendor parts
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402

OUT = FT / "analysis" / "out" / "fea"
JSON = OUT / "cabinet.json"
G0 = 9.81                         # m/s2

# --------------------------------------------------------------------------------------------------
# Masses. Each: (kg, basis, source URL, the quote or how it was got). "net" is the part's own weight; Mean Well's data
# sheets give it as the first figure of their PACKING line ("1.5Kg; 8pcs/13Kg/1.34CUFT": 1.5 kg a unit, 8 to a carton
# of 13 kg). "est." marks a figure not read from a maker or distributor.
# --------------------------------------------------------------------------------------------------
MW = "https://www.meanwell.com/Upload/PDF/{0}/{0}-SPEC.PDF"
MASS = {
    "hrp600": (1.50, "net", MW.format("HRP-600"), "PACKING 1.5Kg;8pcs/13Kg/1.34CUFT"),
    "lrs350": (0.76, "net", MW.format("LRS-350"), "PACKING 0.76Kg; 15pcs/12.4Kg/0.67CUFT"),
    "sdr240": (1.03, "net", MW.format("SDR-240"), "PACKING 1.03Kg; 12pcs/13.4Kg/1.22CUFT"),
    "hdr150": (0.31, "net", MW.format("HDR-150"), "PACKING 0.31Kg; 32pcs/11Kg/1.0CUFT"),
    "hdr60": (0.19, "net", MW.format("HDR-60"), "PACKING 190g;60pcs/13Kg/0.91CUFT"),
    "ddr30": (0.12, "net", MW.format("DDR-30"), "PACKING 0.12Kg;96pcs/12.5Kg/1.1CUFT"),
}
# The rest, from the makers' and distributors' pages (looked up 2026-12-12). Basis: "net" a maker's net weight; "ship"
# a distributor's shipping weight (an upper bound: it includes the packing); "ship/pack" a pack's shipping weight over
# its count; "[idx]" a maker's page that blocks automated fetches, quoted from a search engine's copy of it; "est." no
# figure found, estimated as the note says.
AD = "https://www.automationdirect.com/pn/{}"
MASS.update({
    "breaker_2p": (0.272, "net", "https://cdn.automationdirect.com/static/specs/eatonfazna.pdf",
                   "Eaton FAZ-NA: \"Weight 1 pole 0.3 lb (136g) 2 pole 0.6 lb (272g)\""),
    "breaker_1p": (0.136, "net", "https://cdn.automationdirect.com/static/specs/eatonfazna.pdf",
                   "Eaton FAZ-NA: \"Weight 1 pole 0.3 lb (136g)\""),
    "g9se": (0.150, "net", "https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf",
             "Omron G9SE-201: \"Weight approx. 150 g\""),
    "plc_rsc": (0.0311, "net [idx]", "https://www.phoenixcontact.com/en-us/products/relay-module-plc-rsc-24dc-21-2966171",
                "Phoenix 2966171: 31.06 g without packing"),
    "plc_atp": (0.01215, "net [idx]", "https://www.phoenixcontact.com/en-ie/products/separating-plate-plc-atp-bk-2966841",
                "Phoenix 2966841 (a 2 mm separating plate): 12.151 g without packing"),
    "mos": (0.0348, "net", "https://uk.misumi-ec.com/pdf/ds/WML1/8937920000_MOS_5VTTL_24VDC_0_1A_en.pdf",
            "Weidmüller 8937920000: \"Net weight 34.8 g\""),
    "contactor": (0.545, "net", "https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf",
                  "WEG CWBS12-33-30: 0.435 kg, \"For control circuit in direct current, add 0.110 kg\" (AutomationDirect "
                  "ships it at 1.24 lb, 0.562 kg)"),
    "d1d20": (0.0755, "net", "https://www.farnell.com/datasheets/4427472.pdf",
              "Crydom D1D20: \"Weight (typical) 2.66 oz (75.5 g)\""),
    "hs201dr": (0.353, "net", "https://www.farnell.com/datasheets/2612615.pdf",
                "Crydom HS201DR: \"Weight w/o DIN bracket [lb / gr] 0.71 / 322\"; with its DRK1 DIN kit 353 g (RS [idx])"),
    "dn_t12": (0.0073, "ship/pack", AD.format("DN-T12-A"), "\"Item Shipping Weight: 1.6 lb\"; \"Package of 100\""),
    "dn_g10": (0.026, "ship/pack", AD.format("DN-G10"), "\"Item Shipping Weight: 2.87 lb\"; \"Package of 50\""),
    "dn_eb35": (0.017, "ship/pack", AD.format("DN-EB35"), "\"Item Shipping Weight: 1.87 lb\"; \"Package of 50\""),
    "rail_per_m": (0.315, "ship/pack", AD.format("DN-R35S1"), "\"Item Shipping Weight: 6.94 lb\"; \"1m ... Package of 10\""),
    "duct_per_m": (0.414, "distributor + est.", "https://www.elliottelectric.com/P/Item/PAN/G1X2LG6/",
                   "Panduit G1X2LG6 base \"1.275 (lbs/each)\" a 6 ft length (0.316 kg/m) + its C1LG6 cover, est. 0.18 kg "
                   "a length (0.098 kg/m)"),
    "solo": (0.181, "ship", AD.format("SL4848-VR-D"), "\"Item Shipping Weight: 0.4 lb\" (no net weight published)"),
    "cn708": (0.065, "net", "https://assets.omega.com/manuals/M4628.pdf", "Omega CN708: \"Weight: 2.3 oz (65 g)\""),
    "fan4414": (0.175, "net", "https://www.farnell.com/datasheets/1763679.pdf",
                "ebm-papst 4414 F: \"Mass 0.175 kg\"; \"Speed [min-1] 2900\""),
    "lz30": (0.05, "distributor [idx]", "https://ie.farnell.com/ebm-papst/lz30-4/fan-guard-119mm-steel/dp/2748460",
             "Farnell: \"Weight (kg):.05\""),
    "lr4": (0.170, "net", "https://cdn.automationdirect.com/static/specs/patlite40mmlr4.pdf",
            "PATLITE LR4-302WJNW-RYG: \"170 [6.0]\" under \"Weight g [oz]\""),
    "pi_node": (0.163, "est.", "https://www.winford.com/products/dinp07-pi01.php",
                "est.: Pi 5 0.048 (no maker figure; a listing's 1.76 oz) + MCC 134 and MCC 128 0.025 each (65 x 56.5 mm "
                "boards) + the Winford DINP07-PI01M plate 0.065 (0.125 in FR4, 2.75 x 3.4 in, a 25 mm steel DIN bracket)"),
    "opto16": (0.09, "est.", "https://www.phoenixcontact.com/us/products/2906225/pdf",
               "est.: the bare 16-channel board 0.05 + its UM 72 carrier 0.042 (64.5 mm of UM 72 profile, 890.63 g a "
               "2 m piece [idx], and two side elements, 6.7 g each [idx])"),
    "rs485": (0.03, "est.", "", "est.: a USB dongle on a printed carrier"),
})
# The cabinet itself. Saginaw gives only shipping weights; both are used as the steel's mass (upper bounds, close to net:
# 0.075 in steel over the body and door works out at about 45 lb, an 11 ga blank 22.8 in square at about 17.6 lb).
CABINET_MASS = dict(
    body=(22.7, "ship", "https://www.saginawcontrol.com/partnumber_info/?n=SCE-24H2408LP",
          "Saginaw SCE-24H2408LP: \"ShipWeight\":50 (lb), \"0.075 In. carbon steel\""),
    panel=(7.7, "ship", "https://www.cochranesupply.com/media/assets/product/documents/Saginaw/SCE-24P24.pdf",
           "Saginaw SCE-24P24: \"Subpanel, Bent ... 21.00 x 21.00 ... Depth: 0.88\" ... Est. Ship Weight: 17.00 lbs\"; "
           "AutomationDirect's cut sheet: \"Thickness 11 gauge\" "
           "(https://cdn.automationdirect.com/static/specs/cutsheet/SCE-24P24_cutsheet.pdf)"),
)
PANEL_T_REAL = 3.04       # 11 ga (0.1196 in)
PANEL_FLANGE = 0.88 * 25.4  # the bent panel's depth
MASS_PENDING = {}
for k, v in MASS_PENDING.items():
    MASS.setdefault(k, v)

RHO_STEEL = 7850.0       # kg/m3
RHO_AL = 2700.0

# Each cabinet device (ft_electrical's name prefix) -> (mass recipe, mount kind, mount note). The recipe is a list of
# (MASS key, count); "n_terminals" counts come from the device's own label.
MOUNT_DIN = "din"
MOUNT_SIDE = "side screws"
MOUNT_DOOR = "door cutout"
MOUNT_PANEL = "panel screws"
DEVICE_RULES = [
    ("Q1 main breaker", [("breaker_2p", 1)], MOUNT_DIN, "one DIN clip (35.4 wide), rail A"),
    ("Q2 breaker", [("breaker_1p", 1)], MOUNT_DIN, "one DIN clip (17.7 wide), rail A"),
    ("Q3 breaker", [("breaker_1p", 1)], MOUNT_DIN, "one DIN clip (17.7 wide), rail A"),
    ("Q4 breaker", [("breaker_1p", 1)], MOUNT_DIN, "one DIN clip (17.7 wide), rail A"),
    ("SDR-240-24", [("sdr240", 1)], MOUNT_DIN, "one DIN clip on its rear bracket (63 wide), rail A"),
    ("HDR-150-15", [("hdr150", 1)], MOUNT_DIN, "one DIN clip (105 wide), rail A"),
    ("HDR-60-5", [("hdr60", 1)], MOUNT_DIN, "one DIN clip (52.5 wide), rail A"),
    ("Safety relay box: Omron G9SE-201", [("g9se", 1)], MOUNT_DIN, "one DIN clip (17.5 wide), rail B"),
    ("K3, K4", [("plc_rsc", 2), ("plc_atp", 1)], MOUNT_DIN, "two 6.2 mm clips, rail B"),
    ("Pi output relays", [("plc_rsc", 8), ("plc_atp", 1)], MOUNT_DIN, "eight 6.2 mm clips, rail B"),
    ("Pi output interface", [("mos", 8)], MOUNT_DIN, "eight 6.1 mm clips, rail B"),
    ("16-channel opto input board", [("opto16", 1)], MOUNT_DIN, "the UM 72 profile's clip, rail B"),
    ("Pi node", [("pi_node", 1)], MOUNT_DIN, "the DIN plate's clip, the plate square to the panel, rail B"),
    ("USB-RS485 adapter", [("rs485", 1)], MOUNT_DIN, "a printed carrier's clip, rail B"),
    ("K1 heater contactor", [("contactor", 1)], MOUNT_DIN, "one DIN clip (44.8 wide), rail C"),
    ("K2 heater contactor", [("contactor", 1)], MOUNT_DIN, "one DIN clip (44.8 wide), rail C"),
    ("SSR zone", [("d1d20", 1), ("hs201dr", 1)], MOUNT_DIN, "the heat sink's DIN clip (45 wide), rail C"),
    ("Field terminals", [("dn_t12", "n")], MOUNT_DIN, "one clip a terminal, rail C"),
    ("Mains terminals", [("dn_t12", "n-pe"), ("dn_g10", "pe")], MOUNT_DIN, "one clip a terminal, rail D"),
    ("DC distribution", [("dn_t12", "n")], MOUNT_DIN, "one clip a terminal, rail D"),
    ("DDR-30G-12", [("ddr30", 1)], MOUNT_DIN, "one DIN clip (35 wide), rail D"),
    ("End clamp", [("dn_eb35", 1)], MOUNT_DIN, "clamped to its rail by a screw"),
    ("HRP-600-24 heater supply", [("hrp600", 1)], MOUNT_SIDE,
     "4 x M4 into its side (Mean Well: 8-M4 L=4, both sides; 2 rows 38.3 apart), through the back panel (drawn 2.7 mm; Saginaw's is 11 ga, 3.0 mm)"),
    ("LRS-350-24 heater supply", [("lrs350", 1)], MOUNT_SIDE,
     "2 x M4 into its side (Mean Well: 4-M4 L=5, both sides; one row of 2, 150 apart), through the back panel (drawn 2.7 mm; Saginaw's is 11 ga, 3.0 mm)"),
    ("SOLO SL4848-VR-D", [("solo", 1)], MOUNT_DOOR, "in a 45 x 45 door cutout, its mounting bracket on the door's back"),
    ("CN708 limit controller", [("cn708", 1)], MOUNT_DOOR, "in a 71 x 29 door cutout, its mounting bracket on the door's back"),
    ("Wiring duct", [("duct_per_m", "len")], MOUNT_PANEL, "screwed flat to the panel (its base on the panel)"),
    ("DIN rail", [("rail_per_m", "len")], MOUNT_PANEL, "screwed flat to the panel"),
]

LAYOUTS = {"FT-0": ("FT-0",), "FT-1": ("FT-1", "FT-1T3", "FT-1 (bed d40)", "FT-1V")}
PANEL_X = 451.7          # the back panel's front face (world x)
RAIL_TOP_X = 459.2       # a DIN rail's top (the clip's seat)
DOOR_IN_X = 640.2        # the door's inner face (door_z 205.1 - 1.9, + CAB_X 437)
POST_FACE_X = 437.0      # the stand's uprights' front face, where the cabinet's mounting feet bolt


def _rule(name):
    for pre, recipe, kind, note in DEVICE_RULES:
        if name.startswith(pre) or pre in name:
            return recipe, kind, note
    return None


def _count(spec, name, bb, c=None):
    """How many of a recipe's item: a length in m, a fixed count, or a terminal strip's count (ft_electrical.cabinet's
    own rule: 12 field terminals, +16 with the safety chain, +20 with heat; mains 12 with every third a PE; DC 16)."""
    if spec == "len":
        return max(bb.xlen, bb.ylen, bb.zlen) / 1000.0
    if isinstance(spec, (int, float)):
        return spec
    if name.startswith("Field terminals"):
        n = 12 + (16 if c and c.get("safety") else 0) + (20 if c and c.get("heat") else 0)
    elif name.startswith("Mains terminals"):
        n = 12
    else:
        n = 16
    pe = n // 3 if name.startswith("Mains terminals") else 0
    return {"n": n, "n-pe": n - pe, "pe": pe}[spec]


def _mass(recipe, name, bb, contents=None):
    m, src = 0.0, []
    for key, cnt in recipe:
        c = _count(cnt, name, bb, contents)
        kg, basis, url, quote = MASS[key]
        m += kg * c
        src.append(dict(key=key, count=round(c, 3), kg_each=kg, basis=basis, url=url, quote=quote))
    return m, src


def build_cabinet(state):
    """The cabinet's parts for a state, from ft_electrical.cabinet() itself. Returns {device: [Part]} and the ports."""
    import ft_model as M
    import ft_electrical as E
    E.DEVICES.clear()
    E.DEV_OF.clear()
    E.CONTACTS.clear()
    out = E.Out(M)
    c = E.contents(state)
    E.cabinet(out, c)
    dev = {}
    for p in out.parts:
        d = E.DEV_OF.get(p.name, p.name)
        dev.setdefault(d, []).append(p)
    return dev, c


def centroid(parts):
    """Volume-weighted centroid of a device's solids (uniform density: an estimate of its center of mass)."""
    vol, mom = 0.0, np.zeros(3)
    for p in parts:
        for s in p.shape.Solids():
            v = s.Volume()
            if v <= 0:
                continue
            c = s.Center()
            vol += v
            mom += v * np.array([c.x, c.y, c.z])
    return (mom / vol if vol > 0 else None), vol


def _bbox(parts):
    return cq.Compound.makeCompound([p.shape for p in parts]).BoundingBox()


def cabinet_shell_mass(parts):
    """The cabinet's own steel: body, door, feet and studs from the drawn solids (7850 kg/m3), the back panel apart."""
    out = {}
    for p in parts:
        nm = p.name
        key = nm.split("[")[-1].rstrip("]") if "[" in nm else "body"
        v = sum(s.Volume() for s in p.shape.Solids()) * 1e-9
        out[key] = out.get(key, 0.0) + v * RHO_STEEL
    return out


def inventory():
    res = dict(utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), layouts={}, machine={})
    for lay, states in LAYOUTS.items():
        dev, c = build_cabinet(states[0])
        rows = []
        cab_parts = None
        for name, parts in dev.items():
            if name.startswith("Control cabinet"):
                cab_parts = parts
                continue
            if name.startswith("Cabinet gland"):
                continue
            r = _rule(name)
            if r is None:
                print(f"  no rule for {name!r}")
                continue
            recipe, kind, note = r
            bb = _bbox(parts)
            com, _ = centroid(parts)
            m, src = _mass(recipe, name, bb, c)
            if kind == MOUNT_DIN:
                plane, arm = RAIL_TOP_X, com[0] - RAIL_TOP_X
            elif kind == MOUNT_SIDE:
                plane, arm = PANEL_X, com[0] - PANEL_X
            elif kind == MOUNT_DOOR:
                plane, arm = DOOR_IN_X, DOOR_IN_X - com[0]
            else:
                plane, arm = PANEL_X, com[0] - PANEL_X
            rows.append(dict(name=name, mass_kg=round(m, 4), sources=src, com=[round(float(x), 1) for x in com],
                             bbox=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                             depth_mm=round(bb.xmax - (PANEL_X if kind != MOUNT_DOOR else bb.xmin), 1),
                             mount=kind, mount_note=note, mount_plane_x=plane, arm_mm=round(float(arm), 1),
                             moment_1g_Nm=round(m * G0 * arm / 1000.0, 3)))
        # the cabinet itself: steel from the drawn solids; the back panel apart
        cm = cabinet_shell_mass(cab_parts)
        panel_parts = [p for p in cab_parts if p.name.endswith("[panel]")]
        rest = [p for p in cab_parts if not p.name.endswith("[panel]")]
        rows_cab = []
        for nm, pp, key in (("Back panel SCE-24P24 (drawn as a flat 2.7 mm plate on 4 studs; Saginaw's is an 11 ga bent "
                             "panel, 0.88 in deep)", panel_parts, "panel"),
                            ("Cabinet body, door, feet, hinges, latches, studs (1.9 mm steel)", rest, "body")):
            bb = _bbox(pp)
            com, vol = centroid(pp)
            m_drawn = vol * 1e-9 * RHO_STEEL
            kg, basis, url, quote = CABINET_MASS[key]
            rows_cab.append(dict(name=nm, mass_kg=kg, drawn_kg=round(m_drawn, 2),
                                 sources=[dict(key=key, kg_each=kg, basis=basis, url=url,
                                               quote=quote + f" (the drawn solids x 7850 kg/m3: {m_drawn:.1f} kg)")],
                                 com=[round(float(x), 1) for x in com],
                                 bbox=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                                 mount="stand" if "body" in nm else "studs",
                                 mount_note=("4 welded feet, each bolted to a 30 mm T-slot upright's front face"
                                             if "body" in nm else "4 x 1/4 in collar studs welded to the back wall, 60.3 mm "
                                             "from the corners"),
                                 arm_mm=round(float(com[0] - POST_FACE_X), 1)))
        # the whole cabinet on its stand: everything above, about the uprights' front face
        allrows = rows + rows_cab
        mtot = sum(r["mass_kg"] for r in allrows)
        ctot = sum(r["mass_kg"] * np.array(r["com"]) for r in allrows) / mtot
        wiring = 1.5                                                     # est.: the cabinet's own wiring
        res["layouts"][lay] = dict(states=list(states), contents=c, devices=rows, cabinet=rows_cab,
                                   total=dict(mass_kg=round(mtot, 2), wiring_allowance_kg=wiring,
                                              com=[round(float(x), 1) for x in ctot],
                                              arm_from_posts_mm=round(float(ctot[0] - POST_FACE_X), 1),
                                              moment_1g_Nm=round((mtot + wiring) * G0 * (ctot[0] - POST_FACE_X) / 1000, 1)))
        print(f"{lay}: {len(rows)} devices, cabinet total {mtot:.1f} kg (+{wiring} kg wiring, est.), CoM "
              f"{ctot.round(1).tolist()}, {ctot[0] - POST_FACE_X:.0f} mm in front of the uprights")
    res["machine"] = machine_brackets()
    data = load()
    data["inventory"] = res
    save(data)
    return res


def machine_brackets():
    """The parts on brackets outside the cabinet: the fan (E7) and the stack light (S1). Their arms come from the
    builders' own geometry (fan.py, ft_electrical.stack())."""
    from vendor.electronics import catalog as CAT  # noqa: PLC0415
    fs = CAT.SPEC["fan"]
    so, t = 25.0, 2.0
    fan_arm = so + t + fs["depth"] / 2               # wall -> the fan's mid-depth (its frame and rotor are symmetric)
    m_fan = MASS["fan4414"][0] + MASS["lz30"][0]
    a = fs["frame"] / 2 + 5.5
    plate = (2 * a) ** 2 - math.pi * 56.0 ** 2 - 4 * math.pi * 2.2 ** 2
    legs = 2 * (2 * a) * so + 2 * (2 * a) * 18.0
    m_br = (plate + legs) * t * 1e-9 * RHO_AL
    sl = CAT.SPEC["stack_light"]
    h_light = sl["body_h"] + 3 * sl["tier_h"] + sl["cap_h"]
    return dict(
        fan=dict(name="120 mm fan, ebm-papst 4414 F with its LZ30-4 guard, on the bent bracket (E7)",
                 mass_kg=round(m_fan, 3), bracket_kg=round(m_br, 3),
                 sources=[dict(key=k, kg_each=MASS[k][0], basis=MASS[k][1], url=MASS[k][2], quote=MASS[k][3])
                          for k in ("fan4414", "lz30")],
                 mount="two 18 mm feet of a bent 2 mm 5052 bracket on the box's back wall (FT-1) or the cube's back "
                       "plate (FT-1V); the fan's 4 corner screws through the bracket's plate",
                 arm_mm=round(fan_arm, 1), moment_1g_Nm=round(m_fan * G0 * fan_arm / 1000, 3),
                 states="FT-1, FT-1T3 (box wall), FT-1V (cube back plate)"),
        stack=dict(name="Stack light, PATLITE LR4-302WJNW-RYG, on its 3 mm 6061 plate on the back-right post's top (S1)",
                   mass_kg=MASS["lr4"][0],
                   sources=[dict(key="lr4", kg_each=MASS["lr4"][0], basis=MASS["lr4"][1], url=MASS["lr4"][2],
                                 quote=MASS["lr4"][3])],
                   mount="3 studs through the plate; the plate (50 wide) on the post's top by one M6 into its core",
                   arm_mm=45.0, height_mm=round(h_light, 1),
                   moment_1g_Nm=round(MASS["lr4"][0] * G0 * 45.0 / 1000, 3),
                   states="S2 onward"),
    )



# --------------------------------------------------------------------------------------------------
# The design shock and the screen
# --------------------------------------------------------------------------------------------------
SHOCK = dict(
    pulses=[(10.0, 11.0), (30.0, 6.0)], shape="half-sine", zeta=0.05, label="IEC 60721-3-2:2018 class 2M4",
    src="IEC 60721-3-2:2018 (Corrigendum 2, 2022), Table 5, class 2M4, its mildest transportation-and-handling class: "
        "\"half sine pulse of 100 m/s2 and 11 ms\" and \"300 m/s2 and 6 ms\", \"Both shocks would normally be used to "
        "encompass different aspects of the shock environment\"; each applied as an IEC 60068-2-27 test Ea pulse along "
        "both directions of each axis. IEC 60068-2-27's own severity tables are not free to read; this class is.",
    url="https://cdn.standards.iteh.ai/samples/105231/b6c2cadf0a64420cb91ecace2021f80a/IEC-60721-3-2-2018-COR2-2022.pdf")
# Running speeds the first modes are compared with
SPEEDS = dict(
    fan=(2900 / 60.0, "ebm-papst 4414 F, 24 V: \"Speed [min-1] 2900\"", "https://www.farnell.com/datasheets/1763679.pdf"),
    pump=(1725 / 60.0, "FT-1V's rotary-vane pump (McMaster 4396K21, by its specs a JB DV-85N): \"MOTOR 1/2 HP, 1725 RPM\"; "
          "it stands on the floor, on an 80 in. bellows hose",
          "https://econtent.adhq.com/dam/Original/172/JB_Industries_A31656_Manual.pdf"),
)


def srs_half_sine(f_hz, a_g=None, T_ms=None, zeta=None):
    """Peak absolute acceleration (g) of a damped single-degree-of-freedom system at f_hz under a half-sine base pulse
    (the shock response spectrum, maximax), by direct integration (Newmark, average acceleration, dt = T/400)."""
    a_g = SHOCK["pulses"][0][0] if a_g is None else a_g
    T = (SHOCK["pulses"][0][1] if T_ms is None else T_ms) / 1000.0
    z = SHOCK["zeta"] if zeta is None else zeta
    w = 2 * math.pi * f_hz
    dt = min(T / 400.0, 1.0 / (f_hz * 60.0))
    n = int((T + max(3.0 / f_hz, 4 * T)) / dt)
    t = np.arange(n) * dt
    ab = np.where(t <= T, a_g * np.sin(math.pi * t / T), 0.0)         # base acceleration, g
    u = v = 0.0
    acc = -ab[0]
    peak = 0.0
    beta, gam = 0.25, 0.5
    k_eff = w * w + gam / (beta * dt) * 2 * z * w + 1.0 / (beta * dt * dt)
    for i in range(1, n):
        p = (-ab[i] + (u / (beta * dt * dt) + v / (beta * dt) + (0.5 / beta - 1) * acc)
             + 2 * z * w * (gam / (beta * dt) * u + (gam / beta - 1) * v + dt * (gam / (2 * beta) - 1) * acc))
        u1 = p / k_eff
        a1 = (u1 - u) / (beta * dt * dt) - v / (beta * dt) - (0.5 / beta - 1) * acc
        v1 = v + dt * ((1 - gam) * acc + gam * a1)
        u, v, acc = u1, v1, a1
        peak = max(peak, abs(acc + ab[i]))
    return peak


def srs(f_hz):
    """The design shock's spectrum: the larger of its two pulses' at f_hz (g)."""
    return max(srs_half_sine(f_hz, a, T) for a, T in SHOCK["pulses"])


def srs_max():
    fs = np.geomspace(2, 2000, 160)
    vals = [srs(f) for f in fs]
    k = int(np.argmax(vals))
    return float(vals[k]), float(fs[k])


# Capacities used by the screen (each with its basis)
M4_STRIP_N = dict(
    hrp600=None, lrs350=None,
    note="M4 in the supply's case: Mean Well gives only the screws' maximum depth (HRP-600 L=4, LRS-350 L=5), not the "
         "wall. Taken as 1.0 mm aluminum (est.): thread stripping over 1.0 mm of engagement, A = pi x 4 x 1.0 x 0.75 = "
         "9.4 mm2 at 0.6 x 228 MPa (5052-H32) = 1.29 kN a screw, before any safety factor (est.).")
M4_STRIP = 1290.0         # N, est. (see the note)
DIN_HOOK_H = 30.0         # mm between a DIN clip's top hook and bottom latch (the TS35's flanges' centers, 35 - 5)
SF_YIELD = 1.5            # safety factor on yield for the verdicts
SF_FASTENER = 2.0         # on a fastener's stripping or pull-out


def screen():
    data = load()
    inv = data["inventory"]
    amax, fmax = srs_max()
    a_sh = amax                                       # peak response, g (the SRS's maximum, any frequency)
    res = dict(utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), shock=SHOCK, srs_max_g=round(amax, 2),
               srs_max_at_hz=round(fmax, 1), rows=[])
    rows = res["rows"]
    for lay, L in inv["layouts"].items():
        for r in L["devices"]:
            m, e = r["mass_kg"], r["arm_mm"]
            M1 = m * G0 * e / 1000.0
            row = dict(layout=lay, name=r["name"], mass_kg=m, arm_mm=e, mount=r["mount"], M1g_Nm=round(M1, 3),
                       Msh_Nm=round(M1 * (1 + a_sh), 3), flags=[])
            if r["mount"] == MOUNT_DIN:
                f1 = m * G0 * e / DIN_HOOK_H
                row["hook_1g_N"] = round(f1, 1)
                row["hook_shock_N"] = round(f1 * (1 + a_sh), 1)
                row["pull_shock_N"] = round(m * G0 * a_sh, 1)
                if m >= 0.5:
                    row["flags"].append("single DIN clip under a heavy part (>= 0.5 kg)")
                if e >= 50.0 and m >= 0.3:
                    row["flags"].append("large moment arm (>= 50 mm, >= 0.3 kg)")
            elif r["mount"] == MOUNT_SIDE:
                key = "hrp600" if "HRP" in r["name"] else "lrs350"
                # bolt rows (height above the side face's lower edge, screws a row); pivot on the lower edge
                rows_ = [(12.5, 2), (50.8, 2)] if key == "hrp600" else [(12.5, 2)]
                sumy2 = sum(n * y * y for y, n in rows_)
                ymax = max(y for y, _ in rows_)
                t1 = M1 * 1000.0 * ymax / sumy2
                pull = m * G0 * a_sh / sum(n for _, n in rows_)
                tsh = t1 * (1 + a_sh)
                row.update(screw_1g_N=round(t1, 1), screw_shock_N=round(tsh, 1), pull_shock_N=round(pull, 1),
                           screw_capacity_N=M4_STRIP, sf_strip=round(M4_STRIP / max(tsh, pull), 2))
                row["flags"].append("sheet panel carrying a point load (side-mounted supply)")
                if len(rows_) == 1:
                    row["flags"].append("one row of screws: the moment is carried by the case's edge bearing on the panel")
                if e >= 50.0:
                    row["flags"].append("large moment arm (>= 50 mm)")
            elif r["mount"] == MOUNT_DOOR:
                row["clamp_shock_N"] = round(m * G0 * (1 + a_sh), 1)
            if row["flags"]:
                rows.append(row)
            else:
                row["flags"] = []
                rows.append(row)
        tot = L["total"]
        mt = tot["mass_kg"] + tot["wiring_allowance_kg"]
        arm = tot["arm_from_posts_mm"]
        h = tot["com"][2] - (-272.6)                        # above the bench top (ft_model P["bench_z"])
        # the stand: two 30-3030 posts; fixed at the bench; 1 g: the offset weight; shock: horizontal x at the CoM
        I_post, c_post = 27474.0, 15.0
        M_post_1g = mt * G0 * (arm + 15.0) / 1000.0 / 2        # N m a post (the CoM about the posts' axis)
        s_1g = M_post_1g * 1000.0 * c_post / I_post
        f_est = None
        M_post_sh = mt * G0 * a_sh * h / 1000.0 / 2            # N m a post at its base, horizontal shock, base fixed
        s_sh = M_post_sh * 1000.0 * c_post / I_post
        rows.append(dict(layout=lay, name="The cabinet on its stand (two 30-3030 uprights, 60 x 60 x 6 foot plates)",
                         mass_kg=round(mt, 2), arm_mm=arm, mount="stand", M1g_Nm=round(mt * G0 * arm / 1000, 2),
                         com_above_bench_mm=round(h, 0),
                         post_stress_1g_MPa=round(s_1g, 1), post_stress_shock_x_MPa=round(s_sh, 0),
                         tips_unbolted=bool(tot["com"][0] > 467.0),
                         flags=["large moment arm on two slender posts",
                                "center of mass (x %.0f) in front of both foot plates (x <= 467): the stand tips forward "
                                "unless its feet are bolted to the bench" % tot["com"][0],
                                "horizontal shock at %.0f mm above the bench" % h]))
    fan = inv["machine"]["fan"]
    rows.append(dict(layout="FT-1, FT-1V", name=fan["name"], mass_kg=fan["mass_kg"], arm_mm=fan["arm_mm"],
                     mount="bracket", M1g_Nm=fan["moment_1g_Nm"],
                     flags=["light bracket (2 mm 5052 legs) with a rotating mass: its first mode against the fan's speed"]))
    st = inv["machine"]["stack"]
    m = st["mass_kg"]
    # the plate's root at the post's edge (15 mm off its axis); the light 45 off the axis: 30 mm overhang
    Mroot = m * G0 * (1 + a_sh) * 30.0
    s_plate = Mroot / (50.0 * 3.0 ** 2 / 6.0)
    # lateral shock: the light's center 1/2 of its height over the plate, about the post's edge (15 mm lever)
    T_m6 = m * G0 * a_sh * (st["height_mm"] / 2 + 3.0) / 15.0
    tq = m * G0 * a_sh * 45.0 / 1000.0
    rows.append(dict(layout="S2 onward", name=st["name"], mass_kg=m, arm_mm=st["arm_mm"], mount="bracket",
                     M1g_Nm=st["moment_1g_Nm"], plate_stress_shock_MPa=round(s_plate, 1),
                     sf_plate=round(276.0 / s_plate, 1), m6_tension_shock_N=round(T_m6, 0),
                     torque_about_m6_shock_Nm=round(tq, 2),
                     flags=[], note="hand calculation: passes; one M6 holds it against turning by friction only"))
    data["screen"] = res
    save(data)
    print(f"design shock {SHOCK['label']}; SRS max {amax:.2f} g at {fmax:.0f} Hz")
    for r in rows:
        if r["flags"]:
            print(f"  FLAG {r['layout']:10s} {r['name'][:60]:60s} {r['mass_kg']:6.2f} kg arm {r['arm_mm']:6.1f}: {'; '.join(r['flags'])}")
    return res



# --------------------------------------------------------------------------------------------------
# FEA 1: the whole cabinet on its stand (shells, beams, every part as a rigid body with its mass and inertia)
# --------------------------------------------------------------------------------------------------
import cab_shell as CS  # noqa: E402

# materials: (E MPa, nu, rho kg/m3). Steel: Saginaw's cold-rolled body and panel (AISI 1008/1010 class: E 200 GPa;
# yield 180 MPa minimum for CS Type B, ASTM A1008). 30-3030: 80/20's 6105-T5 (E 68.9 GPa; yield 241 MPa), its density
# raised so that CalculiX's 30 x 30 x 1.63 BOX (184 mm2) weighs 80/20's 0.870 kg/m.
STEEL = (200.0e3, 0.29, 7850.0)
AL_POST = (68.9e3, 0.33, 0.870 / 184.0e-6)
YIELD = dict(steel=180.0, al6105=241.0, al5052=193.0, al6061=276.0)
MATS = ["BODY", "DOOR", "PANEL", "TAB", "POST", "TIE", "LINK"]  # .frd material numbers 1..7, in this order
MAT_YIELD = dict(BODY=YIELD["steel"], DOOR=YIELD["steel"], PANEL=YIELD["steel"], TAB=YIELD["steel"],
                 POST=YIELD["al6105"], TIE=YIELD["al6105"], LINK=1.0e9)
CAB = dict(x=437.0, y0=-180.0, z0=140.0, W=609.6, H=609.6, D=203.2, t=1.9, lip=19.0, lap=6.0, tp=2.7, pz=12.0,
           studs=((60.3, 60.3), (549.3, 60.3), (60.3, 549.3), (549.3, 549.3)), hinge_v=(110.0, 499.6),
           latch_v=(150.0, 459.6), foot_u=(76.2, 533.4), foot=(38.0, 22.0, 2.7), foot_hole=13.0)
# the stand as cad/ft_electrical.py draws it (#408 x #409 merge): the uprights' axis 5.46 mm behind #408's x 422 (#407's
# FOOT_BACK), standing on B9's 1/2 in. base plates (their tops 12.7 mm over the bench top, where #408's 6 mm plates were)
import ft_electrical as _E  # noqa: E402
STAND = dict(x=round((_E.STAND["x"][0] + _E.STAND["x"][1]) / 2, 2), ys=tuple(_E.STAND["y"]),
             z0=round(-272.6 + _E.STAND_PLATE["t"], 2), ztop=140.0 + 609.6 + 30.0, ties=(180.0, 709.6))
RAILS_Z = dict(A=606.0, B=445.0, C=298.0, D=212.0)


def cabinet_model(layout="FT-1", h_panel=8.0, h_body=20.0, variant="drawn", inv=None):
    """The model. variant: 'drawn' (as the CAD has it) or a fix (see FIXES)."""
    inv = inv or load()["inventory"]["layouts"][layout]
    md = CS.Model()
    for nm in MATS:
        md.materials[nm] = AL_POST if nm in ("POST", "TIE") else ((200.0e6, 0.29, 1.0e-3) if nm == "LINK" else STEEL)
    for kind_, es_ in (("upper", "JOINT"), ("base", "JOINTB")):
        if _jk(variant) and _jk(variant)[kind_] is not None:
            md.materials[es_] = (_joint_E(_jk(variant)[kind_]), AL_POST[1], AL_POST[2])
    c = dict(CAB)
    # the back panel as Saginaw makes it (11 ga, 0.88 in bent flanges), at the CAD's position; 'flat' keeps the CAD's
    # flat 2.7 mm plate
    if "flat" in variant:
        c.update(tp=2.7, flange=0.0)
    else:
        c.update(tp=PANEL_T_REAL, flange=PANEL_FLANGE - PANEL_T_REAL / 2)
    x0, y0, z0 = c["x"], c["y0"], c["z0"]
    th = c["t"] / 2
    xb = x0 + th                                   # back wall mid-surface
    xf = x0 + c["D"] - th                          # the lip's plane (the body's front edge)
    yl, yr = y0 + th, y0 + c["W"] - th
    zb, zt = z0 + th, z0 + c["H"] - th
    xp = x0 + c["pz"] + 2.7 - c["tp"] / 2          # back panel mid-surface (its front face where the CAD has it)
    xd = x0 + c["D"] + th                          # door mid-surface
    studs = [(y0 + u, z0 + v) for u, v in c["studs"]]
    feet = [(y0 + u, z) for u in c["foot_u"] for z in (z0 - c["foot_hole"], z0 + c["H"] + c["foot_hole"])]
    hinges = [z0 + v for v in c["hinge_v"]]
    latches = [z0 + v for v in c["latch_v"]]
    ylat = y0 + c["W"] - c["lip"] - 14.0
    lip_y = (y0 + c["lip"], y0 + c["W"] - c["lip"])
    lip_z = (z0 + c["lip"], z0 + c["H"] - c["lip"])
    fw = c["foot"][0] / 2
    # ---- body lines (shared by the back wall, walls, lips and feet) ----
    ky = [lip_y[0], lip_y[1], ylat] + [y for y, _ in studs] + [y + d for y, _ in studs for d in (-8, 8)]
    ky += [y + d for y, _ in feet for d in (-fw, -8, 0, 8, fw)]
    kz = [lip_z[0], lip_z[1]] + hinges + latches + [z for _, z in studs] + [z + d for _, z in studs for d in (-8, 8)]
    kz += [h + d for h in hinges for d in (-30, 30)]
    merge_b = 3.0
    if "studfine" in variant:         # the mesh check: lines every 3.5-8 mm out to 35 mm from each stud's center
        fine = (-35.0, -27.0, -20.0, -15.0, -11.5, -4.0, 0.0, 4.0, 11.5, 15.0, 20.0, 27.0, 35.0)
        if "studfiner" in variant:    # and the next level: every 1.75-4 mm (each gap halved)
            fine = tuple(sorted(set(fine) | {s * d for s in (-1, 1) for d in (2.0, 6.0, 9.75, 13.25, 17.5, 23.5, 31.0)}))
            merge_b = 1.5
        ky += [y + d for y, _ in studs for d in fine]
        kz += [z + d for _, z in studs for d in fine]
    Y = CS.grid(yl, yr, ky, h_body, merge=merge_b)
    Z = CS.grid(zb, zt, kz, h_body, merge=merge_b)
    if "table" in variant:
        ky += list(TABLE["bolts_y"])
        Y = CS.grid(yl, yr, ky, h_body, merge=merge_b)
    Xs = CS.grid(xb, xf, [xf - 25.0] + ([TABLE["x_leg"]] if "table" in variant else []), h_body, merge=3.0)
    md.rect("BACK", "x", xb, Y, Z, c["t"], "BODY")
    md.rect("LEFT", "y", yl, Xs, Z, c["t"], "BODY")
    md.rect("RIGHT", "y", yr, Xs, Z, c["t"], "BODY")
    md.rect("BOTTOM", "z", zb, Xs, Y, c["t"], "BODY")
    md.rect("TOP", "z", zt, Xs, Y, c["t"], "BODY")
    yy = [v for v in Y if v <= lip_y[0] + 1e-6]
    yy2 = [v for v in Y if v >= lip_y[1] - 1e-6]
    zz = [v for v in Z if v <= lip_z[0] + 1e-6]
    zz2 = [v for v in Z if v >= lip_z[1] - 1e-6]
    zmid = [v for v in Z if lip_z[0] - 1e-6 <= v <= lip_z[1] + 1e-6]
    md.rect("LIP", "x", xf, Y, zz, c["t"], "BODY")
    md.rect("LIP", "x", xf, Y, zz2, c["t"], "BODY")
    md.rect("LIP", "x", xf, yy, zmid, c["t"], "BODY")
    md.rect("LIP", "x", xf, yy2, zmid, c["t"], "BODY")
    for fy, fz in feet:
        ys = [v for v in Y if fy - fw - 1e-6 <= v <= fy + fw + 1e-6]
        if fz < z0:
            zs = CS.grid(fz - (c["foot"][1] - c["foot_hole"]), zb, [fz - 8.0, fz, fz + 8.0], 6.0, merge=2.0)
        else:
            zs = CS.grid(zt, fz + (c["foot"][1] - c["foot_hole"]), [fz - 8.0, fz, fz + 8.0], 6.0, merge=2.0)
        md.rect("FEET", "x", xb, ys, zs, c["foot"][2], "TAB")
    # ---- back panel ----
    pw = 21 * IN_MM
    py0, pz0 = y0 + (c["W"] - pw) / 2, z0 + (c["H"] - pw) / 2
    kpy = [y for y, _ in studs] + [y + d for y, _ in studs for d in (-8, 8)]
    kpz = [z for _, z in studs] + [z + d for _, z in studs for d in (-8, 8)]
    for zr in RAILS_Z.values():
        kpz += [zr - 17.5, zr + 17.5]
    for r in inv["devices"]:
        if r["mount"] in (MOUNT_DIN, MOUNT_SIDE):
            kpy += [r["bbox"][2], r["bbox"][3]]
        if r["mount"] == MOUNT_SIDE:
            kpz += [r["bbox"][4], r["bbox"][5]]
    PY = CS.grid(py0, py0 + pw, kpy, h_panel, merge=h_panel / 3)
    PZ = CS.grid(pz0, pz0 + pw, kpz, h_panel, merge=h_panel / 3)
    md.rect("PANEL", "x", xp, PY, PZ, c["tp"], "PANEL")
    if c["flange"] > 0:
        # Saginaw's bent panel: a flange along each edge, bent back toward the wall; the corners notched (one element
        # short of each corner, so the four flanges don't join there)
        FX = CS.grid(xp - c["flange"], xp, [], h_panel)
        md.rect("PFLANGE", "y", py0, FX, PZ[1:-1], c["tp"], "PANEL")
        md.rect("PFLANGE", "y", py0 + pw, FX, PZ[1:-1], c["tp"], "PANEL")
        md.rect("PFLANGE", "z", pz0, FX, PY[1:-1], c["tp"], "PANEL")
        md.rect("PFLANGE", "z", pz0 + pw, FX, PY[1:-1], c["tp"], "PANEL")
    # ---- door ----
    dy = (y0 + c["lip"] - c["lap"], y0 + c["W"] - c["lip"] + c["lap"])
    dz = (z0 + c["lip"] - c["lap"], z0 + c["H"] - c["lip"] + c["lap"])
    kdy, kdz = [ylat], hinges + latches + [h + d for h in hinges for d in (-30, 30)]
    for r in inv["devices"]:
        if r["mount"] == MOUNT_DOOR:
            kdy += [r["bbox"][2], r["bbox"][3]]
            kdz += [r["bbox"][4], r["bbox"][5]]
    DY = CS.grid(dy[0], dy[1], kdy, h_body, merge=3.0)
    DZ = CS.grid(dz[0], dz[1], kdz, h_body, merge=3.0)
    md.rect("DOOR", "x", xd, DY, DZ, c["t"], "DOOR")
    # ---- stand (or, in 'crate', the cabinet alone with its four feet bolted to something rigid) ----
    s_ = STAND
    if "crate" in variant:
        for fy, fz in feet:
            tab = md.pick(md.shell_nodes(["FEET"]), lambda X: (X[:, 1] - fy) ** 2 + (X[:, 2] - fz) ** 2 <= 9.5 ** 2)
            for n in tab:
                md.fixed[int(n)] = (1, 6)
        return _finish_model(md, c, inv, variant, feet, studs, hinges, latches, xb, xp, xd, xf, yl, ylat, dy, lip_y,
                             None, None)
    jk = _jk(variant)
    zkeys = [z for _, z in feet] + list(s_["ties"]) + [TABLE["z_rail"]] + ([s_["z0"] + JOINT_L] if jk else [])
    zst = CS.grid(s_["z0"], s_["ztop"], zkeys, 25.0, merge=4.0)
    post_nodes = {}
    for yp in s_["ys"]:
        if jk:      # the upright's foot plate on the bench as a joint (see _jk)
            st = _member(md, "POST", s_["z0"], s_["ztop"], zkeys, (s_["x"], yp, 0.0), (0, 0, 1), (1, 0, 0), jk,
                         ("lo",), merge=4.0, base=("lo",))
            assert sorted(st) == zst
        else:
            st = md.beam("POST", zst, (s_["x"], yp, 0.0), (0, 0, 1), ("BOX", (30, 30, 1.63, 1.63, 1.63, 1.63)),
                         (1, 0, 0), "POST")
        post_nodes[yp] = st
        md.fixed[st[zst[0]]] = (1, 6)
    for zt_ in s_["ties"]:
        if jk:
            _member(md, "TIE", s_["ys"][0], s_["ys"][1], [], (s_["x"], 0.0, zt_), (0, 1, 0), (1, 0, 0), jk,
                    ("lo", "hi"), mat="TIE")
            continue
        yst = CS.grid(s_["ys"][0], s_["ys"][1], [], 25.0)
        md.beam("TIE", yst, (s_["x"], 0.0, zt_), (0, 1, 0), ("BOX", (30, 30, 1.63, 1.63, 1.63, 1.63)), (1, 0, 0),
                "TIE")
    table = None
    if "table" in variant:
        table = _table_frame(md, post_nodes, zst, jk, struts="table3" in variant)
    md.groups["table"] = table
    return _finish_model(md, c, inv, variant, feet, studs, hinges, latches, xb, xp, xd, xf, yl, ylat, dy, lip_y,
                         post_nodes, zst)


# The fix for the stand (#408): a braced table under the cabinet. Two front legs at the bench's end, a cross-bar on them
# under the cabinet's front edge (the cabinet bolted down to it through its bottom, 2 x M6), two side rails from the
# uprights to the legs, and a diagonal in each side frame; every foot plate bolted to the bench. All 30-3030. The right
# side frame stands outboard of the uprights (y 383.4) to clear the glands' cables (y 275-360).
# the stand's fix (#408), as ft_electrical.TABLE draws it: front legs outside the monitoring stack (left) and the
# cables' drop (right), a cross-bar on them under the cabinet's front edge that the cabinet bolts to, a side rail from
# each upright (the right one from a stub beside it, out to the right leg's line), no diagonals (the bench under the
# cabinet is full of cables). Legs and bar both at x 617.5 here (the drawing: legs 600-630, bar 605-635).
# #421: the left rail starts on a 1/4 in. spacer under the cabinet's foot (ft_electrical.TABLE['rail_spacer']); the
# members here are center lines, so the spacer is part of the rail's joint at the upright.
TABLE = dict(x_leg=617.5, y=(-243.0, 415.0), z_bar=125.0, z_rail=95.0, bolts_y=(-60.0, 330.0), rail_y=(-103.8, 415.0))
BOX30 = ("BOX", (30, 30, 1.63, 1.63, 1.63, 1.63))

# The joints (#408): the model's are rigid, and 80/20's corner brackets and foot plates are not. Variant 'table2_jk<k>'
# (k in kN m/rad; 'jkrigid' for the same mesh with rigid joints) makes every joint of the stand and the table a
# rotational spring of k: each member's end where it meets another member ('upper'), and each foot plate on the bench
# ('base'). 'jkb<k>' softens the foot plates alone, 'jku<k>' the other joints alone, and '_jf<k>' gives the foot
# plates their own k. Each spring is a JOINT_L long piece of the member at that end (elset JOINT, or JOINTB at a foot),
# its modulus lowered so the piece turns 1/k rad more per kN m than the extrusion would. It is as soft in torsion
# (G goes with E), and stays stiff along and across its axis (over 15 kN/mm at k 1). The repo's own joint classes
# (analysis/configurations/README.md, "Joint stiffness classes": one 80/20 corner bracket with two M6 screws, 1 to
# 10 kN m/rad and 3 in the middle; feet on bolted plates 30, on thick plates 100) are the runs with '_jf'.
JOINT_L = 10.0
JOINT_KS = (100.0, 30.0, 10.0, 3.0)
JOINT_N1 = (1.0, 1.0, 1.0)
# (bracket, foot plate), kN m/rad. Since the merge (#408 x #409) every post of the stand and the table stands on a B9
# plate (1/2 in., three M8 through-bolts, a gusseted 30-4336 and the post's M8 end screw): the thick-plate class, 100.
# #408's own 60 x 60 x 6 plates on 2 x M6 were the bolted-plate class, 30; those runs stay for comparison.
JOINT_CLASSES = ((1.0, 100.0), (3.0, 100.0), (10.0, 100.0))
JOINT_CLASSES_6MM = ((1.0, 30.0), (3.0, 30.0), (10.0, 30.0))


def _jk(variant):
    """The joints' stiffness a variant asks for (kN m/rad): None (the drawn mesh, rigid joints) or
    dict(upper=, base=), each inf (rigid, on the joint mesh), a number, or None (rigid, no piece)."""
    if "jk" not in variant:
        return None
    tail = variant.split("jk", 1)[1].split("_")[0]
    if tail == "rigid":
        return dict(upper=math.inf, base=math.inf)
    k = float(tail.lstrip("bu"))
    out = dict(upper=None if tail[0] == "b" else k, base=None if tail[0] == "u" else k)
    if "_jf" in variant:
        out["base"] = float(variant.split("_jf", 1)[1].split("_")[0])
    return out


def _joint_E(k):
    """The modulus of a JOINT_L piece of 30-3030 that bends as the extrusion plus a spring of k kN m/rad (inf: E)."""
    E = AL_POST[0]
    a, t = BOX30[1][0], BOX30[1][2]
    inertia = (a ** 4 - (a - 2 * t) ** 4) / 12.0
    return E if math.isinf(k) else 1.0 / (1.0 / E + inertia / (k * 1.0e6 * JOINT_L))


def _member(md, elset, s_lo, s_hi, keys, p0, d, n1, jk=None, ends=(), h=25.0, merge=None, mat="POST", base=()):
    """A 30-3030 member from s_lo to s_hi along p0 + s d, with B32R elements no longer than h. With jk (see _jk),
    each end named in `ends` ('lo', 'hi') is a JOINT_L piece: in elset JOINTB if `base` names it (a foot plate on the
    bench), else in JOINT; an end whose kind jk leaves rigid (None) gets none. Returns {s: node}."""
    kind = {e: ("base" if e in base else "upper") for e in ends}
    if jk is not None:
        ends = tuple(e for e in ends if jk[kind[e]] is not None)
    if jk is None or not ends:
        return md.beam(elset, CS.grid(s_lo, s_hi, keys, h, merge=merge), p0, d, BOX30, n1, mat)
    a = s_lo + JOINT_L if "lo" in ends else s_lo
    b = s_hi - JOINT_L if "hi" in ends else s_hi
    st = CS.grid(s_lo, s_hi, list(keys) + [a, b], h, merge=merge)
    assert a in st and b in st, (s_lo, s_hi, a, b, st)
    out = {}
    es = {e: ("JOINTB" if kind[e] == "base" else "JOINT") for e in ends}
    if "lo" in ends:
        out.update(md.beam(es["lo"], [s_lo, a], p0, d, BOX30, JOINT_N1, es["lo"]))
    out.update(md.beam(elset, [s for s in st if a <= s <= b], p0, d, BOX30, n1, mat))
    if "hi" in ends:
        out.update(md.beam(es["hi"], [b, s_hi], p0, d, BOX30, JOINT_N1, es["hi"]))
    return out


# A check, not drawn (#408, 'table3', section 4.1b): a strut in each front leg's own x-z plane, from a foot plate on
# the bench (its axis at x_foot on the plate's top) up to the leg at the side rails' height. It makes each leg a
# triangle with the bench. Its ends are springs of the bracket class (80/20 14014 pivots, as the scan-head frame's
# braces). It gains too little (the uprights and their joints still sway) for what it costs: drawn, the right one
# crossed the right rail, the XY2-100 cable and the mains cord.
STRUT = dict(x_foot=452.0, z_top=95.0)


def _table_frame(md, post_nodes, zst, jk=None, struts=False):
    s_, T = STAND, TABLE
    N1 = (1.0, 1.0, 1.0)      # one elset, one section card: a 1-direction skew to every member (the box is square)
    z0 = s_["z0"]
    xl, (yl_, yr_) = T["x_leg"], T["y"]
    out = {}
    for yy in (yl_, yr_):
        # a leg: its foot plate on the bench, and its top under the cross-bar's end
        st = _member(md, "TABLE", z0, T["z_bar"], [T["z_rail"]] + ([STRUT["z_top"]] if struts else []), (xl, yy, 0.0),
                     (0, 0, 1), N1, jk, ("lo", "hi"), merge=4.0, base=("lo",))
        md.fixed[st[z0]] = (1, 6)
        out[f"leg {yy:.0f}"] = st
    ys = CS.grid(yl_, yr_, list(T["bolts_y"]) + list(T["rail_y"]), 25.0, merge=4.0)
    out["bar"] = md.beam("TABLE", ys, (xl, 0.0, T["z_bar"]), (0, 1, 0), BOX30, N1, "POST")
    # left: the rail from the left upright to under the cross-bar, a 30 mm post up into the bar's slot
    ry_l, ry_r = T["rail_y"]
    _member(md, "TABLE", s_["x"], xl, [], (0.0, ry_l, T["z_rail"]), (1, 0, 0), N1, jk, ("lo", "hi"))
    _member(md, "TABLE", T["z_rail"], T["z_bar"], [], (xl, ry_l, 0.0), (0, 0, 1), N1, jk, ("hi",), h=30.0)
    # right: a stub from the right upright out to the right leg's line, then the rail to the leg
    yr0 = s_["ys"][1]
    _member(md, "TABLE", yr0, ry_r, [], (s_["x"], 0.0, T["z_rail"]), (0, 1, 0), N1, jk, ("lo",))
    _member(md, "TABLE", s_["x"], xl, [], (0.0, ry_r, T["z_rail"]), (1, 0, 0), N1, jk, ("lo", "hi"))
    if struts:
        for yy in (yl_, yr_):
            p0 = np.array([STRUT["x_foot"], yy, z0])
            p1 = np.array([xl, yy, STRUT["z_top"]])
            Ls = float(np.linalg.norm(p1 - p0))
            st = _member(md, "TABLE", 0.0, Ls, [], p0, (p1 - p0) / Ls, N1, jk, ("lo", "hi"), base=("lo",))
            md.fixed[st[0.0]] = (1, 6)
            assert md.node(p1) == out[f"leg {yy:.0f}"][STRUT["z_top"]], "the strut's top must share the leg's node"
            out[f"strut {yy:.0f}"] = st
    return out


def _finish_model(md, c, inv, variant, feet, studs, hinges, latches, xb, xp, xd, xf, yl, ylat, dy, lip_y, post_nodes,
                  zst):
    s_ = STAND
    # ---- joints ----
    body = md.shell_nodes(["BACK", "FEET"])
    if post_nodes is not None:
        # each foot bolt: the tab's patch under the bolt head pinned to a point on the upright's front face (x 437),
        # which a stiff 15 mm stub ties to the upright's axis (so the face point moves with the upright's section)
        for fy, fz in feet:
            tab = md.pick(md.shell_nodes(["FEET"]), lambda X: (X[:, 1] - fy) ** 2 + (X[:, 2] - fz) ** 2 <= 9.5 ** 2)
            yp = min(s_["ys"], key=lambda v: abs(v - fy))
            zp = min(zst, key=lambda v: abs(v - fz))
            st = md.beam("LINK", [0.0, 15.0], (s_["x"], yp, zp), (1, 0, 0), ("RECT", (20, 20)), (0, 0, 1), "LINK")
            md.rigid_body(f"foot bolt y {fy:.0f} z {fz:.0f}", list(tab) + [st[15.0]], (s_["x"] + 15.0, fy, fz))
    tb = md.groups.get("table")
    if tb:
        bot = md.shell_nodes(["BOTTOM"])
        for by in TABLE["bolts_y"]:
            near = md.pick(bot, lambda X: (X[:, 0] - TABLE["x_leg"]) ** 2 + (X[:, 1] - by) ** 2 <= 12.0 ** 2)
            bn = tb["bar"][min(tb["bar"], key=lambda v: abs(v - by))]
            md.rigid_body(f"cabinet bolt to the cross-bar y {by:.0f}", list(near) + [bn], (TABLE["x_leg"], by, 140.0))
    pn_all = md.shell_nodes(["PANEL"])
    for sy, sz in studs:
        a = md.pick(body, lambda X: (np.abs(X[:, 0] - xb) < 0.01) & ((X[:, 1] - sy) ** 2 + (X[:, 2] - sz) ** 2 <= 8.5 ** 2))
        b = md.pick(pn_all, lambda X: (X[:, 1] - sy) ** 2 + (X[:, 2] - sz) ** 2 <= 8.5 ** 2)
        md.rigid_body(f"stud y {sy:.0f} z {sz:.0f}", list(a) + list(b), (0.5 * (xb + xp), sy, sz))
    door_all = md.shell_nodes(["DOOR"])
    left = md.shell_nodes(["LEFT"])
    lip = md.shell_nodes(["LIP"])
    for zh in hinges:
        a = md.pick(door_all, lambda X: (X[:, 1] <= dy[0] + 12.0) & (np.abs(X[:, 2] - zh) <= 30.5))
        b = md.pick(left, lambda X: (X[:, 0] >= xf - 25.5) & (np.abs(X[:, 2] - zh) <= 30.5))
        md.rigid_body(f"hinge z {zh:.0f}", list(a) + list(b), (xf, yl, zh))
    for zl in latches:
        a = md.pick(door_all, lambda X: (X[:, 1] - ylat) ** 2 + (X[:, 2] - zl) ** 2 <= 16.0 ** 2)
        b = md.pick(lip, lambda X: (X[:, 1] >= lip_y[1] - 0.5) & (np.abs(X[:, 2] - zl) <= 16.0))
        md.rigid_body(f"latch z {zl:.0f}", list(a) + list(b), (xd, ylat, zl))
    # ---- parts ----
    parts = {}
    ducts = []
    for r in inv["devices"]:
        x0_, x1_, y0_, y1_, z0_, z1_ = r["bbox"]
        m = r["mass_kg"]
        com = r["com"]
        kind = r["mount"]
        if kind == MOUNT_PANEL:
            nodes = md.pick(pn_all, lambda X: (X[:, 1] >= y0_ - 0.01) & (X[:, 1] <= y1_ + 0.01) & (X[:, 2] >= z0_ - 0.01)
                            & (X[:, 2] <= z1_ + 0.01))
            if r["name"].startswith("Wiring duct"):
                ducts.append((nodes, m))
            md.lump(r["name"], nodes, m)
            continue
        if kind == MOUNT_DIN:
            zr = min(RAILS_Z.values(), key=lambda v: abs(v - com[2]))
            cand = md.pick(pn_all, lambda X: (X[:, 1] >= y0_ - 0.01) & (X[:, 1] <= y1_ + 0.01) & (np.abs(X[:, 2] - zr) <= 17.51))
        elif kind == MOUNT_SIDE:
            cand = md.pick(pn_all, lambda X: (X[:, 1] >= y0_ - 0.01) & (X[:, 1] <= y1_ + 0.01) & (X[:, 2] >= z0_ - 0.01)
                           & (X[:, 2] <= z1_ + 0.01))
        else:
            cand = md.pick(door_all, lambda X: (X[:, 1] >= y0_ - 2.0) & (X[:, 1] <= y1_ + 2.0) & (X[:, 2] >= z0_ - 2.0)
                           & (X[:, 2] <= z1_ + 2.0))
        cand = np.array([n for n in cand if int(n) not in md.used_rigid], dtype=np.int64)
        P = md.arr()[cand - 1] if len(cand) else np.zeros((0, 3))
        ok = len(cand) >= 3 and len(np.unique(P[:, 1].round(2))) >= 2 and len(np.unique(P[:, 2].round(2))) >= 2
        if not ok:
            # too narrow for a rigid footprint (an end clamp, two relays): its mass on the nearest panel nodes
            near = pn_all[np.argsort(np.linalg.norm(md.arr()[pn_all - 1][:, 1:] - np.array(com[1:]), axis=1))[:4]]
            md.lump(r["name"], near, m)
            parts[r["name"]] = dict(ref=None, mass=m, lumped=True)
            continue
        size = (max(x1_ - x0_, 1.0), max(y1_ - y0_, 1.0), max(z1_ - z0_, 1.0))
        ref = md.rigid_body(r["name"], cand, com, CS.box_points(com, size, m))
        parts[r["name"]] = dict(ref=ref, mass=m, kind=kind, com=com, n_mount=int(len(cand)))
    wiring = 1.5
    tot = sum(len(n) for n, _ in ducts)
    for nodes, _ in ducts:
        md.lump("wiring (est.)", nodes, wiring * len(nodes) / tot)
    md.groups = dict(parts=parts, feet=feet, studs=studs, x=dict(back=xb, panel=xp, door=xd, front=xf))
    # the steel's mass to Saginaw's figures: body and door 22.7 kg (its hardware, studs and gasket spread over the
    # shell), the panel 7.7 kg
    _scale_density(md, ["BACK", "LEFT", "RIGHT", "BOTTOM", "TOP", "LIP", "FEET", "DOOR"], ["BODY", "DOOR", "TAB"],
                   CABINET_MASS["body"][0])
    _scale_density(md, [e for e in ("PANEL", "PFLANGE") if e in md.shells], ["PANEL"], CABINET_MASS["panel"][0])
    return md


def _shell_mass(md, elsets):
    X = md.arr()
    m = 0.0
    for es in elsets:
        t, mat = md.shell_sec[es]
        rho = md.materials[mat][2]
        for el in md.shells[es]:
            p = X[np.array(el[:4]) - 1]
            m += 0.5 * np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1])) * t * 1e-9 * rho
    return m


def _scale_density(md, elsets, mats, target):
    k = target / _shell_mass(md, elsets)
    for m in mats:
        E, nu, rho = md.materials[m]
        md.materials[m] = (E, nu, rho * k)
    md.groups.setdefault("density_scale", {}).update({m: round(k, 3) for m in mats})


IN_MM = 25.4
MODES = 40


def run_cabinet(layout="FT-1", h_panel=8.0, h_body=20.0, variant="drawn", tag=None, render=True):
    tag = tag or f"{layout.replace('-', '').lower()}_{variant}_h{h_panel:g}_{h_body:g}"
    job = f"cab_{tag}"
    t0 = time.time()
    md = cabinet_model(layout, h_panel, h_body, variant)
    steps = [CS.grav_step((0, 0, -1)), CS.grav_step((1, 0, 0)), CS.grav_step((0, 1, 0)), CS.freq_step(MODES)]
    CS.write_inp(md, job, steps)
    n_sh = sum(len(v) for v in md.shells.values())
    n_bm = sum(len(v) for v in md.beams.values())
    print(f"  {job}: {len(md.xyz)} nodes, {n_sh} S8R, {n_bm} B32R, {len(md.masses)} point masses, {len(md.rigid)} rigid "
          f"bodies; model mass {model_mass(md):.2f} kg")
    dt = CS.run_ccx(job)
    print(f"  ccx {dt:.0f} s")
    out = post_cabinet(md, job, layout, variant, h_panel, h_body, render=render)
    out["run"] = dict(utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), nodes=len(md.xyz), s8r=n_sh, b32r=n_bm,
                      ccx_s=round(dt), total_s=round(time.time() - t0), mass_kg=round(model_mass(md), 2))
    data = load()
    data.setdefault("fea", {}).setdefault("cabinet", {})[tag] = out
    save(data)
    return out


def _table_joint_run(args):
    """One point of the table's joint sweep: 1 g down and the first six modes (see table_joints)."""
    layout, variant, h_panel, h_body = args
    tag = f"{layout.replace('-', '').lower()}_{variant}_h{h_panel:g}_{h_body:g}"
    job = f"cab_{tag}"
    md = cabinet_model(layout, h_panel, h_body, variant)
    CS.write_inp(md, job, [CS.grav_step((0, 0, -1)), CS.freq_step(6)])
    dt = CS.run_ccx(job)
    res = CS.Result(job)
    U = [F for _, F in res.fields("DISP")]
    freqs, _, meff = CS.read_freqs(job)
    um = np.linalg.norm(U[0], axis=1)
    k = int(np.argmax(um))
    jk = _jk(variant)
    return dict(variant=variant, **{f"k_{w}_kNm_per_rad": (None if jk[w] is None else
                                                          ("rigid" if math.isinf(jk[w]) else jk[w])) for w in jk},
                freqs=[round(f, 2) for f in freqs],
                eff_mass_kg=[{d: round(meff[i + 1][j] * 1e3, 2) for j, d in enumerate("xyz")}
                             for i in range(len(freqs))],
                max_disp_1g_mm=round(float(um[k]), 3), at=[round(float(v), 1) for v in res.X[k]], nodes=len(md.xyz),
                n_joint_pieces=len(md.beams.get("JOINT", [])) + len(md.beams.get("JOINTB", [])), ccx_s=round(dt))


JOINT_RUNS = (["table2_jkrigid"] + [f"table2_jk{k:g}" for k in JOINT_KS]
              + [f"table2_jk{w}{k:g}" for k in (10.0,) for w in ("b", "u")]
              + [f"table2_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES + JOINT_CLASSES_6MM]
              + ["table3_jkrigid"] + [f"table3_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES])


def table_joints(layout="FT-1", variants=JOINT_RUNS, h_panel=8.0, h_body=20.0, workers=4):
    """The braced table with its joints as rotational springs (variants 'table2_jk...', see _jk): its first mode and
    its sag at 1 g against the stand's criteria. Runs side by side, one ccx thread each."""
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(layout, v, h_panel, h_body) for v in variants]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(_table_joint_run, jobs))
    for r in rows:
        print(f"  {r['variant']}: f1 {r['freqs'][0]:.2f} Hz, 1 g {r['max_disp_1g_mm']:.3f} mm, ccx {r['ccx_s']} s")
    data = load()
    data.setdefault("fea", {})["table_joints"] = dict(layout=layout, joint_L_mm=JOINT_L, h_panel=h_panel,
                                                      h_body=h_body, rows=rows,
                                                      utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    save(data)
    return rows


F_ISRS = [round(float(f), 1) for f in np.geomspace(10, 1000, 31)]


def _shock_grid(freqs, T, iso=None):
    """Time grid for a pulse of T s: fine enough for the highest kept mode, long enough for the slowest to peak
    (and, with a cushion, for the cushion's own swing)."""
    f1, fN = max(min(freqs), 1.0), max(freqs)
    dt = min(T / 60.0, 1.0 / (20.0 * fN))
    t_end = T + max(2.0 / f1, 10 * T, 2.5 / iso[0] if iso else 0.0)
    return np.arange(int(t_end / dt) + 1) * dt, dt


# the crate's cushion, when the cabinet ships in one: the cabinet on foam or isolators of this natural frequency
# (Hz) and damping, which the 2M4 pulse reaches only through. The parts inside are judged behind a 5 Hz cushion: a
# stiffer one passes more of the pulse, so that is the harsher case. The enclosure's own back wall needs CRATE_HZ or
# softer on the stud-refined mesh (section 4.6), and that is the crate's spec.
CUSHION = dict(f_hz=5.0, zeta=0.10)
CRATE_HZ = 4.0


def cushion_spec(f_hz):
    """What a cushion of f_hz means in the crate: its static sag under the cabinet's weight (g / w^2, mm) and the
    travel the 30 g / 6 ms pulse's change of velocity (2 A T / pi) needs over it, undamped (dv / w, mm)."""
    w = 2.0 * np.pi * f_hz
    dv = 2.0 * 30.0 * G0 * 0.006 / np.pi
    return dict(sag_mm=G0 / w ** 2 * 1e3, travel_mm=dv / w * 1e3, dv=dv)


def cushioned(ab, dt, f_hz, zeta):
    """The base pulse through a cushion: the absolute acceleration of a rigid mass on a spring of f_hz and damping
    zeta whose base takes ab. It is what the cabinet's mounting points see inside a cushioned crate (the cabinet's own
    modes, 18 Hz and up, sit well above a 5 Hz cushion, so the two barely couple)."""
    _, qdd = CS.modal_time_history([f_hz], np.array([1.0]), ab, dt, zeta)
    return ab + qdd[:, 0]


def post_cabinet(md, job, layout, variant, h_panel, h_body, render=True, keep=4000, iso=None, res=None):
    """1 g, the design shock along +-x, +-y, +-z by modal superposition (5 % damping, with the missing mass as a static
    residual), and the modes; peak von Mises a material and a part, the parts' accelerations and the deflections.
    iso=(f_hz, zeta): the pulse reaches the cabinet through a crate's cushion (see cushioned())."""
    res = res or CS.Result(job)
    U = [F for _, F in res.fields("DISP")]
    S = [F for _, F in res.fields("STRESS")]
    freqs, gam, meff = CS.read_freqs(job)
    nm = len(freqs)
    assert len(U) == 3 + nm and len(S) == 3 + nm, (len(U), len(S), nm)
    gmm = G0 * 1000.0                                                   # mm/s2
    B = dict(x=U[1], y=U[2], z=-U[0])                                    # static response to +1 g of body force
    SB = dict(x=S[1], y=S[2], z=-S[0])
    Phi = np.stack(U[3:], axis=-1)                                       # [N, 3, nm], mass-normalized
    Sig = np.stack(S[3:], axis=-1)                                       # [N, 6, nm]
    w = 2 * np.pi * np.asarray(freqs)
    # participation factors from the mode shapes and the masses (CalculiX's own count the rigid bodies' rotation
    # nodes as translations; see cab_shell.MassMap)
    mm = CS.MassMap(md, res)
    GN = [mm.gamma(Phi[:, :, i]) for i in range(nm)]
    Graw = np.array([g for g, _ in GN])                                   # [nm, 3]
    Nn = np.array([n_ for _, n_ in GN])
    Gm = Graw / Nn[:, None]                                               # the modal load factor for mode shapes as given
    meff_own = Graw ** 2 / Nn[:, None] * 1000.0                          # kg
    mat = res.mat_of_node
    vm_g = CS.von_mises(S[0])
    out = dict(layout=layout, variant=variant, h_panel=h_panel, h_body=h_body, freqs=[round(f, 2) for f in freqs],
               eff_mass_kg={d: round(float(meff_own[:, k].sum()), 2) for k, d in enumerate("xyz")},
               mass_kg=round(model_mass(md), 2), mass_map_kg=round(mm.total_t * 1000, 2),
               norm_check=[round(float(v), 3) for v in Nn[:6]])
    # static check: the modes' share of the static 1 g response at the largest-displacement node, a direction
    chk = {}
    for j, d in enumerate("xyz"):
        us = B[d]
        k = int(np.argmax(np.linalg.norm(us, axis=1)))
        um = np.einsum("ck,k->c", Phi[k], Gm[:, j] / w ** 2) * gmm
        chk[d] = round(float(np.dot(um, us[k]) / np.dot(us[k], us[k])), 3)
    out["modal_share_of_static"] = chk
    # ---- the parts: each rigid body's motion at its center of mass, a mode and a static case ----
    pinfo = {}
    for b in mm.bodies:
        nm_ = b["name"]
        if nm_ not in md.groups["parts"]:
            continue
        com = (b["pts"] * b["kg"][:, None]).sum(0) / b["kg"].sum()
        ph = np.array([mm.at(Phi[:, :, i], b, com) for i in range(nm)])     # [nm, 3]
        bs = {d: mm.at(B[d], b, com) for d in "xyz"}
        pinfo[nm_] = dict(phi=ph, B=bs, g1=mm.at(U[0], b, com))
    modes = []
    for i in range(min(nm, 12)):
        ph = np.linalg.norm(Phi[:, :, i], axis=1)
        k = int(np.argmax(ph))
        m_ = [MATS[mat[k] - 1] if 0 < mat[k] <= len(MATS) else "?"]
        em = {d: round(float(meff_own[i, j]), 2) for j, d in enumerate("xyz")}
        top = sorted(pinfo, key=lambda n_: -np.linalg.norm(pinfo[n_]["phi"][i]))[:2]
        modes.append(dict(n=i + 1, f_hz=round(freqs[i], 2), max_at=m_[0], max_xyz=[round(float(v), 1) for v in res.X[k]],
                          eff_mass_kg=em, parts=top))
    out["modes"] = modes
    # ---- 1 g ----
    g1 = {}
    for mi, mn in enumerate(MATS, start=1):
        sel = np.where(mat == mi)[0]
        if len(sel) == 0:
            continue
        k = sel[int(np.argmax(vm_g[sel]))]
        g1[mn] = dict(vm_MPa=round(float(vm_g[k]), 2), at=[round(float(v), 1) for v in res.X[k]],
                      sf=round(MAT_YIELD[mn] / max(float(vm_g[k]), 1e-9), 1))
    umag = np.linalg.norm(U[0], axis=1)
    k = int(np.argmax(umag))
    out["gravity"] = dict(stress=g1, max_disp_mm=round(float(umag[k]), 3), at=[round(float(v), 1) for v in res.X[k]],
                          parts_disp_mm={n: round(float(np.linalg.norm(v["g1"])), 3) for n, v in pinfo.items()})
    # ---- shock ----
    # hot rows: an absolute-sum bound of each row's shock stress, over all cases; then the exact history on those
    qmax_all = np.zeros(nm)
    cases = []
    ab_peak = {}
    for a_g, T_ms in SHOCK["pulses"]:
        T = T_ms / 1000.0
        t, dt = _shock_grid(freqs, T, iso)
        ab = CS.half_sine(t, a_g * gmm, T)
        if iso:
            ab = cushioned(ab, dt, *iso)
        ab_peak[f"{a_g:g} g {T_ms:g} ms"] = round(float(np.abs(ab).max() / gmm), 2)
        for j, d in enumerate("xyz"):
            q, qdd = CS.modal_time_history(freqs, Gm[:, j], ab, dt, SHOCK["zeta"])
            qmax_all = np.maximum(qmax_all, np.abs(q).max(0))
            cases.append((a_g, T_ms, d, j, t, ab, q, qdd))
    SR = {d: -SB[d] / gmm + np.einsum("nck,k->nc", Sig, Gm[:, j] / w ** 2) for j, d in enumerate("xyz")}
    R = {d: -B[d] / gmm + np.einsum("nck,k->nc", Phi, Gm[:, j] / w ** 2) for j, d in enumerate("xyz")}
    amax = max(a for a, _ in SHOCK["pulses"]) * gmm
    bound = np.abs(Sig) @ qmax_all + max(np.abs(SR[d]).max(1).max() for d in "xyz") * 0  # [N, 6]
    bound += np.max([np.abs(SR[d]) for d in "xyz"], axis=0) * amax
    rank = CS.von_mises(np.abs(S[0]) + bound)
    hot = set(np.argsort(-rank)[:keep].tolist())
    for mi in range(1, len(MATS) + 1):
        sel = np.where(mat == mi)[0]
        if len(sel):
            hot.update(sel[np.argsort(-rank[sel])[:400]].tolist())
    hot = np.array(sorted(hot))
    shock = []
    isrs = {}
    worst = dict(vm=-1)
    for a_g, T_ms, d, j, t, ab, q, qdd in cases:
        # stress history on the hot rows: [n_hot, 6, n_t]
        sh = np.einsum("nck,tk->nct", Sig[hot], q) + SR[d][hot][:, :, None] * ab[None, None, :]
        row = dict(pulse=f"{a_g:g} g {T_ms:g} ms", axis=d, stress={}, parts={})
        for sgn in (1, -1):
            tot = S[0][hot][:, :, None] + sgn * sh
            sxx, syy, szz, sxy, syz, szx = (tot[:, c, :] for c in range(6))
            vm = np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))
            pk = vm.max(1)
            for mi, mn in enumerate(MATS, start=1):
                sel = np.where(mat[hot] == mi)[0]
                if len(sel) == 0:
                    continue
                kk = sel[int(np.argmax(pk[sel]))]
                v = float(pk[kk])
                cur = row["stress"].get(mn)
                if cur is None or v > cur["vm_MPa"]:
                    row["stress"][mn] = dict(vm_MPa=round(v, 1), sign="+" if sgn > 0 else "-", at=[round(float(x), 1) for x in res.X[hot[kk]]],
                                             t_ms=round(1000 * float(t[int(np.argmax(vm[kk]))]), 2),
                                             sf=round(MAT_YIELD[mn] / max(v, 1e-9), 2))
                if v > worst["vm"]:
                    worst = dict(vm=v, mat=mn, case=(a_g, T_ms, d, sgn), it=int(np.argmax(vm[kk])), row=int(hot[kk]))
        # parts: absolute acceleration (g) and displacement relative to the base (mm) at each part's reference node,
        # and the shock spectrum there (what a part's own mount, of frequency f, would see: the in-cabinet spectrum)
        sig, names = [], []
        for n, v in pinfo.items():
            Rp = -v["B"][d] / gmm + (v["phi"] * (Gm[:, j] / w ** 2)[:, None]).sum(0)
            acc = ab[:, None] * np.eye(3)[j][None, :] + qdd @ v["phi"]           # [n_t, 3] mm/s2
            disp = q @ v["phi"] + ab[:, None] * Rp[None, :]
            row["parts"][n] = dict(acc_g=round(float(np.linalg.norm(acc, axis=1).max() / gmm), 1),
                                   acc_xyz_g=[round(float(v), 1) for v in np.abs(acc).max(0) / gmm],
                                   disp_mm=round(float(np.linalg.norm(disp, axis=1).max()), 3))
            sig.append(acc / gmm)
            names.append(n)
        dt_ = t[1] - t[0]
        fi = [f for f in F_ISRS if f <= 0.1 / dt_]
        sp = CS.srs_of(np.concatenate(sig, axis=1), dt_, fi, SHOCK["zeta"]).reshape(len(names), 3, len(fi))
        for k, n in enumerate(names):
            cur = isrs.setdefault(n, np.zeros((3, len(F_ISRS))))
            cur[:, :len(fi)] = np.maximum(cur[:, :len(fi)], sp[k])
        # the largest deflection anywhere (hot rows and the parts)
        dsp = np.einsum("nck,tk->nct", Phi[hot], q) + R[d][hot][:, :, None] * ab[None, None, :]
        dm = np.linalg.norm(dsp, axis=1).max(1)
        kk = int(np.argmax(dm))
        row["max_disp_mm"] = round(float(dm[kk]), 2)
        row["max_disp_at"] = [round(float(x), 1) for x in res.X[hot[kk]]]
        shock.append(row)
    out["shock"] = shock
    out["base_peak_g"] = ab_peak
    if iso:
        out["cushion"] = dict(f_hz=iso[0], zeta=iso[1])
    # quasi-static: von Mises a material under a steady 1 g along each axis (the static steps), and the steady g at
    # which each material reaches yield/1.5 (a cushioned crate's slow pulse loads the cabinet nearly this way)
    qs = {}
    for d in "xyz":
        vm_d = CS.von_mises(SB[d])
        for mi, mn in enumerate(MATS, start=1):
            sel = np.where(mat == mi)[0]
            if len(sel) == 0:
                continue
            k = sel[int(np.argmax(vm_d[sel]))]
            qs.setdefault(mn, {})[d] = dict(vm_MPa_per_g=round(float(vm_d[k]), 2),
                                            g_at_sf15=round(MAT_YIELD[mn] / 1.5 / max(float(vm_d[k]), 1e-9), 1))
    out["static_1g"] = qs
    out["isrs"] = dict(f_hz=list(F_ISRS), g={n: [[round(float(v), 2) for v in comp] for comp in a] for n, a in isrs.items()})
    out["worst"] = dict(vm_MPa=round(worst["vm"], 1), mat=worst["mat"], pulse=f"{worst['case'][0]:g} g {worst['case'][1]:g} ms",
                        axis=("+" if worst["case"][3] > 0 else "-") + worst["case"][2],
                        at=[round(float(x), 1) for x in res.X[worst["row"]]])
    # ---- plots: 1 g, the worst shock instant, the first modes ----
    if render:
        out["plots"] = _plots_cabinet(md, res, job, U, S, Phi, Sig, SR, R, cases, worst, freqs, layout, variant, iso)
    return out


def _plots_cabinet(md, res, job, U, S, Phi, Sig, SR, R, cases, worst, freqs, layout, variant, iso=None):
    plots = {}
    PL = OUT / "cabinet"
    PL.mkdir(parents=True, exist_ok=True)
    tag = job.replace("cab_", "") + (f"_c{iso[0]:g}" if iso else "")
    if iso:
        variant = f"{variant}, on a {iso[0]:g} Hz cushion"
    view = (1.0, -0.8, 0.55)
    vm_g = CS.von_mises(S[0])
    p = PL / f"{tag}_1g.png"
    CS.render(res, U[0], vm_g, p, f"{layout} cabinet, {variant}: 1 g, von Mises", view, clim=(0, max(5.0, float(np.percentile(vm_g, 99.9)))))
    plots["1g"] = p.name
    a_g, T_ms, d, sgn = worst["case"]
    c = next(c for c in cases if c[0] == a_g and c[1] == T_ms and c[2] == d)
    _, _, _, j, t, ab, q, qdd = c
    it = worst["it"]
    sh = Sig @ q[it] + SR[d] * ab[it]
    tot = S[0] + sgn * sh
    disp = U[0] + sgn * (Phi @ q[it] + R[d] * ab[it])
    vm = CS.von_mises(tot)
    p = PL / f"{tag}_shock.png"
    CS.render(res, disp, vm, p, f"{layout} cabinet, {variant}: worst shock instant ({a_g:g} g {T_ms:g} ms, "
              f"{'+' if sgn > 0 else '-'}{d}, t = {1000 * t[it]:.1f} ms) + 1 g, von Mises", view,
              clim=(0, float(np.percentile(vm, 99.95))))
    plots["shock"] = p.name
    p = PL / f"{tag}_shock_back.png"
    CS.render(res, disp, vm, p, f"{layout} cabinet, {variant}: the same instant from behind (the back wall, the feet "
              f"and the panel's studs), von Mises", (-1.0, -0.8, 0.55), clim=(0, float(np.percentile(vm, 99.95))))
    plots["shock_back"] = p.name
    p = PL / f"{tag}_shock_disp.png"
    CS.render(res, disp, np.linalg.norm(disp, axis=1), p, f"{layout} cabinet, {variant}: worst shock instant, "
              f"displacement relative to the base (mm)", view, label="|u| (mm)")
    plots["shock_disp"] = p.name
    for i in range(2):
        p = PL / f"{tag}_mode{i + 1}.png"
        ph = Phi[:, :, i]
        CS.render(res, ph, np.linalg.norm(ph, axis=1), p, f"{layout} cabinet, {variant}: mode {i + 1}, {freqs[i]:.1f} Hz",
                  view, label="mode shape |u| (normalized)")
        plots[f"mode{i + 1}"] = p.name
    return plots


# --------------------------------------------------------------------------------------------------
# FEA 2: a heavy DIN part on its rail (the rail as S8R shells, the part rigid, its clip bonded to the flanges)
# --------------------------------------------------------------------------------------------------
RAIL = dict(t=1.0, h=7.5, w=35.0, base=27.0, E=200.0e3, nu=0.29, rho=7850.0, yield_=180.0,
            note="TS35 x 7.5 to EN 60715, 1.0 mm plated steel (DN-R35S1). Yield taken as 180 MPa (est.: cold-rolled "
                 "low-carbon strip; no figure published)")
DIN_CLIP_W = 40.0        # mm, est.: the width over which a clip grips the flanges (capped at the part's width - 6)
DIN_SCREW = dict(r_head=4.5, d=4.0, note="M4 pan-head screws with DIN 125 washers (9 mm across) through the rail's "
                 "slots into the panel; the washer clamps the base's two strips beside the slot (est.)")
RAIL_SLOT = dict(len=18.0, w=6.3, pitch=25.0, src="DN-R35S1 drawing: slots 6.3 x 18 every 25 mm (din.din_rail)")
# AutomationDirect's rail sheet suggests M6 for its slotted rails (DN-R35S1, DN-R35HS1): the check of that screw
DIN_SCREW_M6 = dict(r_head=6.0, d=6.0, note="M6 screws and DIN 125 washers (12 mm across), as AutomationDirect's "
                    "rail sheet suggests for its slotted rails")


def _plot_local(res, U, S, a_eq, case, path, title, ylim, view=(1.0, -0.9, 0.6), scale=None, disp_path=None):
    """The 1 g + shock state of a local model in one direction (case '+z', '-x', ...), von Mises on a fixed scale
    (0 to the yield) so a fix's plot reads against the original's; with disp_path, the same state's displacement
    (its magnitude, mm) beside it."""
    sgn = 1.0 if case[0] == "+" else -1.0
    j = "xyz".index(case[1])
    tot = S[0] + sgn * a_eq[case[1]] * S[1 + j]
    disp = U[0] + sgn * a_eq[case[1]] * U[1 + j]
    path.parent.mkdir(parents=True, exist_ok=True)
    sc = CS.render(res, disp, CS.von_mises(tot), path, title, view, clim=(0.0, ylim), scale=scale)
    if disp_path is not None:
        head = title.split("von Mises")[0].rstrip(": \n")
        CS.render(res, disp, np.linalg.norm(np.asarray(disp)[:, :3], axis=1), disp_path,
                  head + ": displacement (mm)", view, label="displacement (mm)", scale=sc)
    return sc


def _envs(layout, glob=None, envs=None):
    """The shock envelopes a local model is judged in: the 2M4 pulse at the cabinet's feet ('hard') and through the
    crate's cushion ('cushioned'), from that layout's crate runs."""
    if envs:
        return envs
    if glob:
        return {"hard": tuple(glob)}
    lay = layout.lower().replace("-", "")
    return {"hard": (f"{lay}_crate_h8_20",), "cushioned": (f"{lay}_crate_h8_20_c{CUSHION['f_hz']:g}",)}


def din_local(name, layout="FT-1", pitch=100.0, h=1.0, glob=None, offset=0.0, tag=None, envs=None, rail=None,
              plot=False, scale=None, screw=None):
    """One DIN part on a length of rail screwed to a rigid panel every `pitch` mm, the part centred between two screws
    (offset: its centre's distance from that midpoint). Local frame: x out of the panel, y along the rail, z up; the
    rail's base on the panel at x = 0."""
    data = load()
    envs = _envs(layout, glob, envs)
    RL = dict(RAIL, **(rail or {}))
    L = data["inventory"]["layouts"][layout]
    r = next(r for r in L["devices"] if r["name"] == name)
    zr = min(RAILS_Z.values(), key=lambda v: abs(v - r["com"][2]))
    x0_, x1_, y0_, y1_, z0_, z1_ = r["bbox"]
    m = r["mass_kg"]
    com = (RAIL_TOP_X - PANEL_X + r["arm_mm"] + 0.0, 0.0 + offset, r["com"][2] - zr)
    com = (r["com"][0] - PANEL_X + (RL["h"] - RAIL["h"]), offset, r["com"][2] - zr)   # a deeper rail moves it out
    size = (x1_ - x0_, y1_ - y0_, z1_ - z0_)
    wclip = min(DIN_CLIP_W, size[1] - 6.0)
    t = RL["t"]
    xb, xf = t / 2, RL["h"] - t / 2                      # base and flange mid-surfaces
    zw = RL["base"] / 2 - t / 2                          # walls' mid-surfaces
    zt = RL["w"] / 2
    md = CS.Model()
    md.materials["RAIL"] = (RL["E"], RL["nu"], RL["rho"])
    Lr = pitch + 50.0
    sy = [-pitch / 2, pitch / 2]
    rh, sw, sl = (screw or DIN_SCREW)["r_head"], RAIL_SLOT["w"] / 2, RAIL_SLOT["len"] / 2
    # the rail's slots, one every 25 mm, the screws in two of them (the slots' rounded ends drawn square)
    slots = [-pitch / 2 + RAIL_SLOT["pitch"] * k for k in range(-12, 13)]
    slots = [v for v in slots if abs(v) + sl <= Lr / 2 - 2.0]
    keys = sy + [v + d for v in sy for d in (-rh, rh)] + [v + d for v in slots for d in (-sl, sl)]
    keys += [offset - wclip / 2, offset + wclip / 2]
    Y = CS.grid(-Lr / 2, Lr / 2, keys, 1.5 * h, merge=0.4)
    Zb = CS.grid(-zw, zw, [-rh, -sw, 0.0, sw, rh], 1.5 * h, merge=0.4)

    def solid(a, b):                                     # a: y, b: z of an element's centre on the base
        return not (abs(b) < sw and any(abs(a - v) < sl for v in slots))
    Xw = CS.grid(xb, xf, [], h)
    Zf1 = CS.grid(zw, zt, [zt - 2.0], 0.75 * h, merge=0.2)
    Zf2 = CS.grid(-zt, -zw, [-zt + 2.0], 0.75 * h, merge=0.2)
    md.rect("BASE", "x", xb, Y, Zb, t, "RAIL", keep=solid)
    md.rect("WALL", "z", zw, Xw, Y, t, "RAIL")
    md.rect("WALL", "z", -zw, Xw, Y, t, "RAIL")
    md.rect("FLANGE", "x", xf, Y, Zf1, t, "RAIL")
    md.rect("FLANGE", "x", xf, Y, Zf2, t, "RAIL")
    base = md.shell_nodes(["BASE"])
    screws = []
    for yv in sy:
        # the washer's footprint on the base's two strips beside the slot
        ns = md.pick(base, lambda X: ((X[:, 1] - yv) ** 2 + X[:, 2] ** 2 <= rh ** 2 + 1e-6) & (np.abs(X[:, 2]) >= sw - 1e-6))
        for n in ns:
            md.fixed[int(n)] = (1, 6)
        screws.append(ns)
    fl = md.shell_nodes(["FLANGE"])
    clip = md.pick(fl, lambda X: (np.abs(X[:, 1] - offset) <= wclip / 2 + 1e-6) & (np.abs(X[:, 2]) >= zw + 0.49))
    ref = md.rigid_body(name, clip, com, CS.box_points(com, size, m))
    tag = tag or (f"din_{_slug(name)}_p{pitch:g}_h{h:g}" + (f"_o{offset:g}" if offset else "")
                  + (f"_r{RL['h']:g}x{RL['t']:g}" if rail else "") + (f"_m{screw['d']:g}" if screw else ""))
    job = f"din_{tag}" if not tag.startswith("din_") else tag
    steps = [CS.grav_step((0, 0, -1)), CS.grav_step((1, 0, 0)), CS.grav_step((0, 1, 0)), CS.grav_step((0, 0, 1)),
             CS.freq_step(8)]
    # each screw's reaction
    nsets = ""
    for k, ns in enumerate(screws):
        nsets += f"*NSET, NSET=SCREW{k}\n" + CS._lines(ns)
    steps = [st.replace("*NODE PRINT, NSET=NALL, TOTALS=ONLY\nRF", f"*NODE PRINT, NSET=SCREW0, TOTALS=ONLY\nRF\n"
                        f"*NODE PRINT, NSET=SCREW1, TOTALS=ONLY\nRF") for st in steps]
    inp = CS.write_inp(md, job, [])
    txt = inp.read_text().rstrip("\n") + "\n" + nsets + "\n".join(st.strip() for st in steps) + "\n"
    inp.write_text(txt)
    dt = CS.run_ccx(job)
    res = CS.Result(job)
    U = [F for _, F in res.fields("DISP")]
    S = [F for _, F in res.fields("STRESS")]
    freqs, gam, meff = CS.read_freqs(job)
    tots = CS.read_totals(job)                     # [(Fx, Fy, Fz)] screw 0, screw 1 for each static step
    # equivalent static accelerations from the in-cabinet spectrum at this part (the whole-cabinet model's, its max over
    # the six shocks), at the frequency of the mode that moves the part most in each direction
    _chk = {}
    me = _own_meff(md, res, U[4:], U[1:4], freqs, _chk)
    kdir = {d: max(range(len(freqs)), key=lambda i: me[i][j]) for j, d in enumerate("xyz")}
    f_dir = {d: round(freqs[k], 1) for d, k in kdir.items()}
    # tied rows: the clip's and the screws' nodes are rigid; their own stress is not the rail's
    tied = np.zeros(len(res.ids), bool)
    X = md.arr()
    for ns in list(screws) + [clip]:
        P = X[np.asarray(ns) - 1]
        for pnt in P:
            tied |= np.linalg.norm(res.X - pnt, axis=1) < 0.3 * h + t
    out = dict(name=name, layout=layout, mass_kg=m, com_local=[round(v, 1) for v in com], clip_w=wclip, pitch=pitch,
               offset=offset, h=h, rail=dict(h=RL["h"], t=RL["t"]), freqs=[round(f, 1) for f in freqs], f_dir=f_dir,
               ccx_s=round(dt), nodes=len(md.xyz))
    vm_g = CS.von_mises(S[0])
    reg = _din_regions(res.X, xb, xf, zw)
    at_ref = _rigid_at(md, res, ref)
    R = [at_ref(F) for F in U[:4]]             # the part's own motion at its center of mass: 1 g (-z), +1 g x, y, z
    arm = com[0] - RL["h"]

    def ev(glob_):
        isr, fI = _isrs_env(data, glob_, name)
        a_eq = {}
        for j, d in enumerate("xyz"):
            valid = isr[j] > 0
            a_eq[d] = float(np.interp(freqs[kdir[d]], fI[valid], isr[j][valid]))
        cases = {}
        for j, d in enumerate("xyz"):
            Su = S[1 + j]
            for sgn in (1, -1):
                vm = CS.von_mises(S[0] + sgn * a_eq[d] * Su)
                for rn, sel in reg.items():
                    sel2 = sel & ~tied
                    if not sel2.any():
                        continue
                    k = int(np.argmax(np.where(sel2, vm, -1)))
                    cur = cases.get(rn)
                    if cur is None or vm[k] > cur["vm_MPa"]:
                        cases[rn] = dict(vm_MPa=round(float(vm[k]), 1), case=("+" if sgn > 0 else "-") + d,
                                         at=[round(float(v), 2) for v in res.X[k]],
                                         sf=round(RL["yield_"] / max(float(vm[k]), 1e-9), 2))
        # screws: tension (x) and shear at 1 g and in the worst shock direction
        sc = []
        for k in range(2):
            f1 = np.array(tots[k])                                        # gravity step, screw k
            worst = 0.0
            for j, d in enumerate("xyz"):
                fu = np.array(tots[2 * (1 + j) + k])
                for s_ in (1, -1):
                    f = f1 + s_ * a_eq[d] * fu
                    worst = max(worst, abs(f[0]), float(np.hypot(f[1], f[2])))
            sc.append(dict(gravity_N=[round(float(v), 1) for v in f1], worst_N=round(worst, 1)))
        # hook force by statics (the moment over the 30 mm between the clip's hooks) at the worst direction
        hook_z = m * G0 * (1 + a_eq["z"]) * arm / DIN_HOOK_H
        hook_x = m * G0 * arm / DIN_HOOK_H + m * G0 * a_eq["x"] / 2
        e = dict(glob=list(glob_), a_eq_g={d: round(v, 1) for d, v in a_eq.items()}, stress=cases,
                 ref_disp_shock_mm=round(max(float(np.linalg.norm(R[0] + s_ * a_eq[d] * R[1 + j]))
                                             for j, d in enumerate("xyz") for s_ in (1, -1)), 3),
                 screws=sc, hook_N=round(max(hook_z, hook_x), 1))
        e["sf_min"] = min(v["sf"] for v in cases.values())
        e["sf_min_away"] = min(v["sf"] for k_, v in cases.items() if k_ != "base")
        return e, a_eq

    out["envs"] = {}
    a_eq = None
    a_by = {}
    for k_, g_ in envs.items():
        e, a_ = ev(g_)
        out["envs"][k_] = e
        a_by[k_] = a_
        a_eq = a_ if a_eq is None else a_eq
    if plot:
        out["plots"] = {}
        for k_, e in out["envs"].items():
            if k_ != "cushioned" and "cushioned" in out["envs"]:      # the verdict's envelope only
                continue
            rn = min(e["stress"], key=lambda r_: e["stress"][r_]["sf"])
            case = e["stress"][rn]["case"]
            pth, dpth = OUT / "local" / f"{tag}_{k_}.png", OUT / "local" / f"{tag}_{k_}_disp.png"
            _plot_local(res, U, S, a_by[k_], case, pth,
                        f"{name[:40]}: rail screws {pitch:g} mm apart, {RL['h']:g} mm rail\n{k_} 2M4, {case} at "
                        f"{a_by[k_][case[1]]:.1f} g + 1 g: von Mises (MPa), scale to the rail's yield (180)",
                        RL["yield_"], scale=scale, disp_path=dpth)
            out["plots"][k_] = pth.name
            out["plots"][k_ + "_disp"] = dpth.name
    first = next(iter(envs))
    out.update({k_: v for k_, v in out["envs"][first].items() if k_ != "glob"})
    cases, sc = out["stress"], out["screws"]
    out["vm_1g_MPa"] = round(float(np.where(~tied, vm_g, 0).max()), 2)
    out["sf_1g"] = round(RL["yield_"] / max(out["vm_1g_MPa"], 1e-9), 2)
    out["ref_disp_1g_mm"] = round(float(np.linalg.norm(R[0])), 4)
    out["glob"] = list(envs[first])
    # the solver's own check: the -z (gravity) and +z steps are mirror loads, so their von Mises must agree everywhere
    _chk["mirror_z"] = round(float(np.abs(vm_g - CS.von_mises(S[3])).max() / max(float(vm_g.max()), 1e-9)), 6)
    out["check"] = _chk
    data = load()
    data.setdefault("fea", {}).setdefault("din", {})[tag] = out
    save(data)
    print(f"  {job}: f {out['freqs'][:3]}, 1 g {out['vm_1g_MPa']} MPa; "
          + "; ".join(f"{k_}: a_eq {e['a_eq_g']}, SF {e['sf_min']} ({e['sf_min_away']} off the base), screws "
                      f"{[c['worst_N'] for c in e['screws']]} N" for k_, e in out["envs"].items()))
    return out, res, U, S, a_eq


def _rigid_at(md, res, ref, p=None):
    """The displacement of the rigid body whose reference node is `ref`, at p (default: that node's point), as a
    function of a result field. CalculiX's frd has no row for a rigid body's own reference node (res.idx gives -1 for
    it, which numpy reads as the last row of the mesh), so the body's motion is fitted from its tied nodes' rows, as
    cab_shell.MassMap does for the modal masses."""
    mm = CS.MassMap(md, res)
    name = next(nm for nm, _, r, _ in md.rigid if r == ref)
    b = next(b for b in mm.bodies if b["name"] == name)
    pt = md.arr()[ref - 1] if p is None else np.asarray(p, dtype=float)
    return lambda F: mm.at(F, b, pt)


def _own_meff(md, res, modes, statics=None, freqs=None, store=None):
    """Effective modal mass (kg) of each mode in x, y, z, from the mode shapes and the masses (cab_shell.MassMap).
    statics: the static responses to +1 g in x, y, z; then store['modal_share_of_static'] gets, a direction, the modes'
    share of the static response at its largest node (1.0 = the modes carry all of it)."""
    mm = CS.MassMap(md, res)
    out, gl = [], []
    for F in modes:
        g, nn = mm.gamma(F)
        out.append(g ** 2 / nn * 1000.0)
        gl.append(g / nn)
    if statics is not None and store is not None:
        w = 2 * np.pi * np.asarray(freqs)
        Gm = np.array(gl)
        Phi = np.stack(modes, axis=-1)
        chk = {}
        for j, d in enumerate("xyz"):
            us = statics[j]
            k = int(np.argmax(np.linalg.norm(us, axis=1)))
            um = np.einsum("ck,k->c", Phi[k], Gm[:, j] / w ** 2) * G0 * 1000.0
            chk[d] = round(float(np.dot(um, us[k]) / np.dot(us[k], us[k])), 3)
        store["modal_share_of_static"] = chk
        store["eff_mass_kg"] = [[round(float(v), 4) for v in r] for r in out]
    return np.array(out)


def _isrs_env(data, glob, name):
    """The in-cabinet shock spectrum at a part, the envelope over the whole-cabinet runs named (transport, in place)."""
    tags = [glob] if isinstance(glob, str) else list(glob)
    env, fI = None, None
    for t in tags:
        G = data["fea"]["cabinet"][t]
        a = np.array(G["isrs"]["g"][name])
        fI = np.array(G["isrs"]["f_hz"])
        env = a if env is None else np.maximum(env, a)
    return env, fI


def _din_regions(X, xb, xf, zw):
    x, z = X[:, 0], X[:, 2]
    return dict(flange=(x > xf - 1.0) & (np.abs(z) > zw + 0.2), wall=(np.abs(np.abs(z) - zw) < 0.6) & (x > xb + 0.6)
                & (x < xf - 0.6), base=x < xb + 0.6)


def _slug(s):
    import re
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:24]


# --------------------------------------------------------------------------------------------------
# FEA 3: the fan on its bent bracket (fan.py's fan_bracket: a 130 x 130 x 2 mm 5052 plate with a 112 mm hole, two
# 25 mm legs and two 18 mm feet); the fan and guard rigid on the plate's 4 corner screws; the feet screwed to a rigid
# wall, two screws a foot (est.: the CAD draws no wall holes)
# --------------------------------------------------------------------------------------------------
AL5052 = (70.3e3, 0.33, 2680.0)
FAN_WALL_SCREW_Y = 45.0


def fan_local(h=2.5, tag=None, t=2.0, so=25.0, foot=18.0):
    from vendor.electronics import catalog as CAT  # noqa: PLC0415
    fs = CAT.SPEC["fan"]
    a = fs["frame"] / 2 + 5.5
    hp = fs["hole_pitch"] / 2
    md = CS.Model()
    md.materials["AL"] = AL5052
    zp, zf = t / 2, t + so - t / 2
    xl = a - t / 2
    keys = [-hp, hp] + [v + d for v in (-hp, hp) for d in (-4.0, 4.0)] + [-FAN_WALL_SCREW_Y, FAN_WALL_SCREW_Y]
    keys += [v + d for v in (-FAN_WALL_SCREW_Y, FAN_WALL_SCREW_Y) for d in (-4.0, 4.0)]
    Y = CS.grid(-xl, xl, keys, h, merge=0.8)
    Xp = CS.grid(-xl, xl, keys, h, merge=0.8)
    md.rect("PLATE", "z", zp, Xp, Y, t, "AL", keep=lambda u, v: u * u + v * v > 56.0 ** 2)
    Zl = CS.grid(zp, zf, [], h)
    md.rect("LEG", "x", -xl, Y, Zl, t, "AL")
    md.rect("LEG", "x", xl, Y, Zl, t, "AL")
    xs = a + foot / 2 - t / 2
    Xf1 = CS.grid(-(a + foot - t / 2), -xl, [-xs - 4.0, -xs, -xs + 4.0], h, merge=0.8)
    Xf2 = CS.grid(xl, a + foot - t / 2, [xs - 4.0, xs, xs + 4.0], h, merge=0.8)
    md.rect("FOOT", "z", zf, Xf1, Y, t, "AL")
    md.rect("FOOT", "z", zf, Xf2, Y, t, "AL")
    pl = md.shell_nodes(["PLATE"])
    ft = md.shell_nodes(["FOOT"])
    hold = []
    for xx in (-hp, hp):
        for yy in (-hp, hp):
            hold += list(md.pick(pl, lambda X: (X[:, 0] - xx) ** 2 + (X[:, 1] - yy) ** 2 <= 4.0 ** 2 + 1e-6))
    m = MASS["fan4414"][0] + MASS["lz30"][0]
    com = (0.0, 0.0, -fs["depth"] / 2)
    ref = md.rigid_body("fan", hold, com, CS.box_points(com, (fs["frame"], fs["frame"], fs["depth"]), m))
    for xx in (-xs, xs):
        for yy in (-FAN_WALL_SCREW_Y, FAN_WALL_SCREW_Y):
            for n in md.pick(ft, lambda X: (X[:, 0] - xx) ** 2 + (X[:, 1] - yy) ** 2 <= 4.0 ** 2 + 1e-6):
                md.fixed[int(n)] = (1, 6)
    tag = tag or f"fan_h{h:g}"
    job = f"fan_{tag}" if not tag.startswith("fan_") else tag
    steps = [CS.grav_step((1, 0, 0)), CS.grav_step((0, 1, 0)), CS.grav_step((0, 0, 1)), CS.freq_step(6)]
    CS.write_inp(md, job, steps)
    dt = CS.run_ccx(job)
    res = CS.Result(job)
    U = [F for _, F in res.fields("DISP")]
    S = [F for _, F in res.fields("STRESS")]
    freqs, gam, meff = CS.read_freqs(job)
    # the box wall it hangs on is taken as rigid: the base spectrum at the bracket's own frequency in each direction
    out = dict(h=h, freqs=[round(f, 1) for f in freqs], nodes=len(md.xyz), ccx_s=round(dt), mass_kg=m,
               speeds_hz={k: round(v[0], 2) for k, v in SPEEDS.items()})
    worst = dict(vm=0)
    _chk = {}
    me = _own_meff(md, res, U[3:], U[0:3], freqs, _chk)
    for j, d in enumerate("xyz"):
        k = max(range(len(freqs)), key=lambda i: me[i][j])
        a = srs(freqs[k])
        vm1 = CS.von_mises(S[j])
        out[f"vm_1g_{d}_MPa"] = round(float(vm1.max()), 2)
        # 1 g of gravity in the wall's plane (x or y) plus the shock, or the shock alone along the fan's axis (z)
        for g_dir in ([0, 1] if d != "z" else [None]):
            tot = a * S[j] + (S[g_dir] if g_dir is not None and g_dir != j else (S[j] if g_dir == j else 0))
            vm = CS.von_mises(tot)
            kk = int(np.argmax(vm))
            if vm[kk] > worst["vm"]:
                worst = dict(vm=float(vm[kk]), d=d, f=freqs[k], a=a, at=res.X[kk].round(1).tolist(), U=None)
    out["worst"] = dict(vm_MPa=round(worst["vm"], 1), axis=worst["d"], f_hz=round(worst["f"], 1),
                        a_g=round(worst["a"], 1), sf=round(YIELD["al5052"] / worst["vm"], 1), at=worst["at"])
    at_ref = _rigid_at(md, res, ref)
    out["fan_disp_1g_mm"] = {d: round(float(np.linalg.norm(at_ref(U[j]))), 4) for j, d in enumerate("xyz")}
    out["check"] = _chk
    data = load()
    data.setdefault("fea", {})["fan"] = out
    save(data)
    print(f"  {job}: f {out['freqs']}, worst {out['worst']}")
    return out, res, U, S, freqs


# --------------------------------------------------------------------------------------------------
# FEA 4: a side-mounted enclosed supply on its screws. Its side wall (the face on the panel) as an S8R plate whose four
# edges join the rest of the case (rigid, carrying the supply's mass); each M4 clamps the wall to the panel (rigid) over
# the screw's head-and-thread zone. No contact: the case's edge is not let bear on the panel, so the screws take all of
# the moment (conservative).
# --------------------------------------------------------------------------------------------------
SIDE = dict(
    hrp600=dict(L=218.0, H=63.5, W=105.0, holes=((32.8, 12.5), (32.8, 50.8), (185.2, 12.5), (185.2, 50.8))),
    # Mean Well's LRS-350 drawing gives "4-M4 (Both Sides) L=5mm", two a side, 150 apart; their height on the 30 mm
    # side is taken as 12.5 mm (est.)
    lrs350=dict(L=215.0, H=30.0, W=115.0, holes=((32.5, 12.5), (182.5, 12.5))),
)
CASE_WALL = dict(t=1.0, mat=AL5052, yield_=YIELD["al5052"],
                 note="the case's side wall taken as 1.0 mm 5052 aluminum (est.: Mean Well gives only the screws' depth)")
M4_CLAMP_R = 4.0


# the fix for a supply hung by one row of side screws (FT-0's LRS-350-24). First tried: a bent 2 mm 5052 angle over
# the supply, its upright leg screwed to the panel above the supply by two M4, its other leg into the supply's four
# face holes (LRS-350 drawing: "4-M4 L=3mm", 150 x 50 apart, 32.5 in from the ends and the long edges). But those
# holes are in the supply's bottom face, and its top face carries the fan and the label (the CAD's clash check found
# the angle on the fan), so the fix is the same bent 2 mm 5052 as a shelf under the supply ("shelf"): its leg under
# the bottom face, screwed up into the four holes; its upright leg between the supply's side wall and the panel
# (the two side M4 clamp all three), running up past the supply's top to two more M4 into the panel. Each leg is
# modeled 0.1 mm clear of the case (no contact: the supply does not bear on the shelf, conservative).
SUPPLY_ANGLE = dict(t=2.0, up=30.0, depth=95.0, y=(10.0, 205.0), face_holes=((32.5, 32.5), (32.5, 82.5), (182.5, 32.5),
                                                                             (182.5, 82.5)),
                    panel_screws=((40.0, 18.0), (175.0, 18.0)), yield_=YIELD["al5052"], where="top")
SUPPLY_SHELF = dict(SUPPLY_ANGLE, where="shelf", gap=0.1)


def side_local(key, layout, glob=None, h=2.0, tag=None, extra=None, envs=None, plot=False, scale=None, angle=None):
    """extra: additional screw positions [(u, v)] (a fix). angle: SUPPLY_ANGLE (or a variant): the angle over the
    supply (a fix)."""
    sp = SIDE[key]
    data = load()
    envs = _envs(layout, glob, envs)
    L_ = data["inventory"]["layouts"][layout]
    name = next(r["name"] for r in L_["devices"] if r["name"].startswith("HRP" if key == "hrp600" else "LRS"))
    m = MASS[key][0]
    md = CS.Model()
    md.materials["CASE"] = CASE_WALL["mat"]
    holes = list(sp["holes"]) + list(extra or [])
    t = CASE_WALL["t"]
    xw = t / 2
    ky = [u for u, _ in holes] + [u + d for u, _ in holes for d in (-M4_CLAMP_R, M4_CLAMP_R)]
    kz = [v for _, v in holes] + [v + d for _, v in holes for d in (-M4_CLAMP_R, M4_CLAMP_R)]
    Y = CS.grid(0.0, sp["L"], ky, h, merge=0.5)
    Z = CS.grid(0.0, sp["H"], kz, h, merge=0.5)
    md.rect("WALL", "x", xw, Y, Z, t, "CASE")
    wall = md.shell_nodes(["WALL"])
    screws = []
    for u, v in holes:
        ns = md.pick(wall, lambda X: (X[:, 1] - u) ** 2 + (X[:, 2] - v) ** 2 <= M4_CLAMP_R ** 2 + 1e-6)
        for n in ns:
            md.fixed[int(n)] = (1, 6)
        screws.append(ns)
    edge = md.pick(wall, lambda X: (X[:, 1] < 1e-6) | (X[:, 1] > sp["L"] - 1e-6) | (X[:, 2] < 1e-6) | (X[:, 2] > sp["H"] - 1e-6))
    shelf = bool(angle) and angle.get("where") == "shelf"
    if angle:
        # "top": the leg over the supply (z = H + t/2, x from the panel out), the upright leg on the panel above it
        # (x = t/2). "shelf": the leg under the supply (z = -t/2 - gap), the upright leg behind its side wall
        # (x = -t/2 - gap) from the bend up past its top; the side screws clamp wall and leg together.
        ta, Ha = angle["t"], sp["H"]
        md.materials["ANGLE"] = (AL5052[0], AL5052[1], AL5052[2])
        if shelf:
            za = xa = -ta / 2 - angle["gap"]
            z_ps = Ha                                                   # the panel screws' heights are above the top
        else:
            za, xa = Ha + ta / 2, ta / 2
            z_ps = za
        y_keys = [u for u, _ in angle["face_holes"]] + [u for u, _ in angle["panel_screws"]] + \
            ([u for u, _ in sp["holes"]] if shelf else [])
        ya = CS.grid(angle["y"][0], angle["y"][1], y_keys + [u + d for u in y_keys for d in (-M4_CLAMP_R, M4_CLAMP_R)],
                     h, merge=0.5)
        xg = CS.grid(xa, angle["depth"], [w for _, w in angle["face_holes"]]
                     + [w + d for _, w in angle["face_holes"] for d in (-M4_CLAMP_R, M4_CLAMP_R)], h, merge=0.5)
        z_keys = [z_ps + v for _, v in angle["panel_screws"]] + ([v for _, v in sp["holes"]] if shelf else [])
        zg = CS.grid(za, Ha + angle["up"] + (0.0 if shelf else ta / 2),
                     z_keys + [z + d for z in z_keys for d in (-M4_CLAMP_R, M4_CLAMP_R)] + ([0.0, Ha] if shelf else []),
                     h, merge=0.5)
        md.rect("ANGLE", "z", za, xg, ya, ta, "ANGLE")             # the leg over (or under) the supply (x, y grid)
        md.rect("ANGLE", "x", xa, ya, zg, ta, "ANGLE")             # the upright leg on the panel (y, z grid)
        an = md.shell_nodes(["ANGLE"])
        for u, v in angle["panel_screws"]:
            ns = md.pick(an, lambda X: (np.abs(X[:, 0] - xa) < 1e-6) & ((X[:, 1] - u) ** 2 + (X[:, 2] - z_ps - v) ** 2
                                                                         <= M4_CLAMP_R ** 2 + 1e-6))
            for n in ns:
                md.fixed[int(n)] = (1, 6)
            screws.append(ns)
        if shelf:
            # the side screws pass through the upright leg too: its patches there are clamped with the wall's, and
            # each screw's force is the two patches' sum
            for k, (u, v) in enumerate(sp["holes"]):
                ns = md.pick(an, lambda X: (np.abs(X[:, 0] - xa) < 1e-6) & ((X[:, 1] - u) ** 2 + (X[:, 2] - v) ** 2
                                                                             <= M4_CLAMP_R ** 2 + 1e-6))
                for n in ns:
                    md.fixed[int(n)] = (1, 6)
                screws[k] = np.concatenate([np.asarray(screws[k]), np.asarray(ns)])
        # the four M4 into the supply's face: the angle's patches there move with the (rigid) case
        for u, w in angle["face_holes"]:
            ns = md.pick(an, lambda X: (np.abs(X[:, 2] - za) < 1e-6) & ((X[:, 1] - u) ** 2 + (X[:, 0] - w) ** 2
                                                                         <= M4_CLAMP_R ** 2 + 1e-6))
            edge = np.concatenate([np.asarray(edge), np.asarray(ns)])
    if shelf:
        # the supply's 4 bottom-face M4 (est. pull-out as the side ones'): their patches are in the rigid case, so
        # their forces are not separated; see the shelf's note in the report
        pass
    com = (sp["W"] / 2, sp["L"] / 2, sp["H"] / 2)
    ref = md.rigid_body(name, edge, com, CS.box_points(com, (sp["W"], sp["L"], sp["H"]), m))
    tag = tag or f"side_{key}_h{h:g}" + ("_fix" if extra else "") + (("_shelf" if shelf else "_angle") if angle else "")
    job = tag
    nsets = "".join(f"*NSET, NSET=SCREW{k}\n" + CS._lines(ns) for k, ns in enumerate(screws))
    pr = "\n".join(f"*NODE PRINT, NSET=SCREW{k}, TOTALS=ONLY\nRF" for k in range(len(screws)))
    steps = [CS.grav_step((0, 0, -1)), CS.grav_step((1, 0, 0)), CS.grav_step((0, 1, 0)), CS.grav_step((0, 0, 1)),
             CS.freq_step(6)]
    steps = [st.replace("*NODE PRINT, NSET=NALL, TOTALS=ONLY\nRF", pr) for st in steps]
    inp = CS.write_inp(md, job, [])
    inp.write_text(inp.read_text().rstrip("\n") + "\n" + nsets + "\n".join(st.strip() for st in steps) + "\n")
    dt = CS.run_ccx(job)
    res = CS.Result(job)
    U = [F for _, F in res.fields("DISP")]
    S = [F for _, F in res.fields("STRESS")]
    freqs, gam, meff = CS.read_freqs(job)
    tots = CS.read_totals(job)
    ns_ = len(screws)
    # local frame -> world: x out of the panel = world x; y along the supply = world y; z up = world z
    _chk = {}
    me = _own_meff(md, res, U[4:], U[1:4], freqs, _chk)
    kdir = {d: max(range(len(freqs)), key=lambda i: me[i][j]) for j, d in enumerate("xyz")}
    f_dir = {d: round(freqs[k], 1) for d, k in kdir.items()}
    tied = np.zeros(len(res.ids), bool)
    X = md.arr()
    for ns in screws:
        for pnt in X[np.asarray(ns) - 1]:
            tied |= np.linalg.norm(res.X - pnt, axis=1) < 0.3 * h + t
    if angle:
        for pnt in X[np.setdiff1d(np.asarray(edge), np.asarray(md.pick(wall, lambda X_: X_[:, 0] > -1)))- 1]:
            tied |= np.linalg.norm(res.X - pnt, axis=1) < 0.3 * h + angle["t"]
    in_wall = (res.X[:, 0] <= t + 1e-6) & (res.X[:, 2] <= sp["H"] - 0.01)
    if shelf:                                                           # the legs sit 0.1 mm off the case's faces
        in_wall &= (res.X[:, 0] >= -0.01) & (res.X[:, 2] >= -0.01)
    vm_g = CS.von_mises(S[0])

    def ev(glob_):
        isr, fI = _isrs_env(data, glob_, name)
        a_eq = {}
        for j, d in enumerate("xyz"):
            valid = isr[j] > 0
            a_eq[d] = float(np.interp(freqs[kdir[d]], fI[valid], isr[j][valid]))
        worst = dict(vm=0.0)
        worst_a = dict(vm=0.0)
        screw_worst = [0.0] * ns_
        for j, d in enumerate("xyz"):
            for sgn in (1, -1):
                vm = np.where(tied, 0.0, CS.von_mises(S[0] + sgn * a_eq[d] * S[1 + j]))
                k = int(np.argmax(np.where(in_wall, vm, 0.0)))
                if vm[k] > worst["vm"]:
                    worst = dict(vm=float(vm[k]), case=("+" if sgn > 0 else "-") + d, at=res.X[k].round(1).tolist())
                if angle:
                    k = int(np.argmax(np.where(in_wall, 0.0, vm)))
                    if vm[k] > worst_a["vm"]:
                        worst_a = dict(vm=float(vm[k]), case=("+" if sgn > 0 else "-") + d, at=res.X[k].round(1).tolist())
                for q in range(ns_):
                    f = np.array(tots[q]) + sgn * a_eq[d] * np.array(tots[ns_ * (1 + j) + q])
                    # the screw pulls the wall onto the panel when RF_x > 0 (the support pushes the wall toward +x)
                    screw_worst[q] = max(screw_worst[q], abs(f[0]), float(np.hypot(f[1], f[2])))
        e = dict(glob=list(glob_), a_eq_g={d: round(v, 1) for d, v in a_eq.items()},
                 worst=dict(vm_MPa=round(worst["vm"], 1), case=worst["case"], at=worst["at"],
                            sf=round(CASE_WALL["yield_"] / worst["vm"], 2)),
                 screws_worst_N=[round(float(v), 1) for v in screw_worst],
                 sf_strip=round(float(M4_STRIP / max(screw_worst)), 2))
        if angle:
            e["angle"] = dict(vm_MPa=round(worst_a["vm"], 1), case=worst_a["case"], at=worst_a["at"],
                              sf=round(angle["yield_"] / max(worst_a["vm"], 1e-9), 2))
        e["sf_min"] = min(e["worst"]["sf"], e.get("angle", {}).get("sf", 99.0), e["sf_strip"])
        return e

    g_screws = [round(float(tots[q][0]), 1) for q in range(ns_)]
    out = dict(key=key, name=name, layout=layout, mass_kg=m, holes=holes, h=h, freqs=[round(f, 1) for f in freqs],
               f_dir=f_dir, wall=CASE_WALL["note"], vm_1g_MPa=round(float(np.where(tied, 0, vm_g).max()), 2),
               screws_1g_N=g_screws, strip_N=M4_STRIP,
               ref_disp_1g_mm=round(float(np.linalg.norm(_rigid_at(md, res, ref)(U[0]))), 4), ccx_s=round(dt))
    out["sf_1g"] = round(CASE_WALL["yield_"] / max(out["vm_1g_MPa"], 1e-9), 2)
    out["envs"] = {k_: ev(g_) for k_, g_ in envs.items()}
    first = next(iter(envs))
    if plot:
        out["plots"] = {}
        for k_, e in out["envs"].items():
            if k_ != "cushioned" and "cushioned" in out["envs"]:      # the verdict's envelope only
                continue
            case = e["worst"]["case"]
            a_k = {d: float(v) for d, v in e["a_eq_g"].items()}
            pth, dpth = OUT / "local" / f"{tag}_{k_}.png", OUT / "local" / f"{tag}_{k_}_disp.png"
            _plot_local(res, U, S, a_k, case, pth,
                        f"{name[:40]}: {len(holes)} M4 in its side wall (1.0 mm 5052, est.)"
                        + ((", and the 2 mm shelf under it" if shelf else ", and the 2 mm angle over it") if angle
                           else "") + f"\n{k_} 2M4, {case} at "
                        f"{a_k[case[1]]:.1f} g + 1 g: von Mises (MPa), scale to the wall's yield",
                        CASE_WALL["yield_"], view=(1.0, -0.6, 0.5), scale=scale, disp_path=dpth)
            out["plots"][k_] = pth.name
            out["plots"][k_ + "_disp"] = dpth.name
    out.update({k_: v for k_, v in out["envs"][first].items() if k_ != "glob"})
    out["glob"] = list(envs[first])
    a_eq = out["a_eq_g"]
    _chk["mirror_z"] = round(float(np.abs(vm_g - CS.von_mises(S[3])).max() / max(float(vm_g.max()), 1e-9)), 6)
    out["check"] = _chk
    data = load()
    data.setdefault("fea", {}).setdefault("side", {})[tag] = out
    save(data)
    print(f"  {job}: f {out['freqs'][:3]}, 1 g {out['vm_1g_MPa']} MPa, screws 1 g {g_screws}; "
          + "; ".join(f"{k_}: a_eq {e['a_eq_g']}, wall {e['worst']['vm_MPa']} (SF {e['worst']['sf']}), screws "
                      f"{e['screws_worst_N']} (SF {e['sf_strip']})" for k_, e in out["envs"].items()))
    return out, res, U, S, a_eq


# --------------------------------------------------------------------------------------------------
# FEA 5 (control): the stack light on its plate (ft_electrical.stack(): a 3 mm 6061 plate 85 x 50 on the back-right
# post's 30 x 30 top, one M6 into the post's core; the light's axis 45 mm out). The plate bonded to the post's top
# face (the M6 clamping it), the light rigid over its 40 mm base, its mass at mid-height; the post taken as rigid.
# --------------------------------------------------------------------------------------------------
AL6061 = (68.9e3, 0.33, 2700.0)


def stack_local(h=2.0, tag="stack_h2", plot=True):
    from vendor.electronics import catalog as CAT  # noqa: PLC0415
    sl = CAT.SPEC["stack_light"]
    H = sl["body_h"] + 3 * sl["tier_h"] + sl["cap_h"]
    md = CS.Model()
    md.materials["AL"] = AL6061
    t = 3.0
    xs = 45.0
    X_ = CS.grid(-15.0, 70.0, [15.0, xs - 20.0, xs, xs + 20.0], h, merge=0.6)
    Y_ = CS.grid(-25.0, 25.0, [-15.0, 15.0, 0.0], h, merge=0.6)
    md.rect("PLATE", "z", t / 2, X_, Y_, t, "AL")
    pl = md.shell_nodes(["PLATE"])
    for n in md.pick(pl, lambda X: (np.abs(X[:, 0]) <= 15.0 + 1e-6) & (np.abs(X[:, 1]) <= 15.0 + 1e-6)):
        md.fixed[int(n)] = (1, 6)
    base = md.pick(pl, lambda X: (X[:, 0] - xs) ** 2 + X[:, 1] ** 2 <= (sl["d"] / 2) ** 2 + 1e-6)
    m = MASS["lr4"][0]
    com = (xs, 0.0, t + H / 2)
    ref = md.rigid_body("stack light", base, com, CS.box_points(com, (sl["d"], sl["d"], H), m))
    steps = [CS.grav_step((0, 0, -1)), CS.grav_step((1, 0, 0)), CS.grav_step((0, 1, 0)), CS.grav_step((0, 0, 1)),
             CS.freq_step(6)]
    CS.write_inp(md, tag, steps)
    dt = CS.run_ccx(tag)
    res = CS.Result(tag)
    U = [F for _, F in res.fields("DISP")]
    S = [F for _, F in res.fields("STRESS")]
    freqs, gam, meff = CS.read_freqs(tag)
    out = dict(freqs=[round(f, 1) for f in freqs], mass_kg=m, height_mm=H, ccx_s=round(dt))
    worst = dict(vm=0.0)
    _chk = {}
    me = _own_meff(md, res, U[4:], U[1:4], freqs, _chk)
    top = _rigid_at(md, res, ref, (com[0], com[1], t + H))        # the light's top
    for j, d in enumerate("xyz"):
        k = max(range(len(freqs)), key=lambda i: me[i][j])
        a = srs(freqs[k])
        for sgn in (1, -1):
            vm = CS.von_mises(S[0] + sgn * a * S[1 + j])
            kk = int(np.argmax(vm))
            if vm[kk] > worst["vm"]:
                worst = dict(vm=float(vm[kk]), case=("+" if sgn > 0 else "-") + d, f=freqs[k], a=a,
                             at=res.X[kk].round(1).tolist(),
                             u=float(np.linalg.norm(top(U[0]) + sgn * a * top(U[1 + j]))))
    out["vm_1g_MPa"] = round(float(CS.von_mises(S[0]).max()), 2)
    out["worst"] = dict(vm_MPa=round(worst["vm"], 1), case=worst["case"], f_hz=round(worst["f"], 1),
                        a_g=round(worst["a"], 1), sf=round(YIELD["al6061"] / worst["vm"], 1), at=worst["at"],
                        light_disp_mm=round(worst["u"], 3))
    out["check"] = _chk
    if plot:                                   # the closest margin of the hard-mounted cases: its plate, plotted
        a_k = {d: 0.0 for d in "xyz"}
        a_k[worst["case"][1]] = float(worst["a"])
        pth = OUT / "local" / f"{tag}_hard.png"
        _plot_local(res, U, S, a_k, worst["case"], pth,
                    f"Stack light's plate (3 mm 6061) on the post's top: hard-mounted 2M4, {worst['case']} at "
                    f"{worst['a']:.0f} g + 1 g\nvon Mises (MPa), scale to 6061-T6's yield (the light is a rigid body, "
                    "not drawn)", YIELD["al6061"], view=(1.0, -0.8, 0.6), scale=20,
                    disp_path=OUT / "local" / f"{tag}_hard_disp.png")
        out["plots"] = {"hard": pth.name, "hard_disp": f"{tag}_hard_disp.png"}
    data = load()
    data.setdefault("fea", {})["stack"] = out
    save(data)
    print(f"  {tag}: f {out['freqs']}, 1 g {out['vm_1g_MPa']} MPa, worst {out['worst']}")
    return out


def model_mass(md):
    m = sum(kg for _, kg, _ in md.masses)
    X = md.arr()
    for es, els in md.shells.items():
        t, mat = md.shell_sec[es]
        rho = md.materials[mat][2]
        for el in els:
            p = X[np.array(el[:4]) - 1]
            a = 0.5 * np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1]))
            m += a * t * 1e-9 * rho
    for es, els in md.beams.items():
        rho = md.materials[md.beam_sec[es][2]][2]
        for el in els:
            Lb = np.linalg.norm(X[el[2] - 1] - X[el[0] - 1])
            m += Lb * 184.0 * 1e-9 * rho
    return m

# --------------------------------------------------------------------------------------------------
# Markdown
# --------------------------------------------------------------------------------------------------
MD = OUT / "cabinet.md"


def _src(r):
    out = []
    for x in r.get("sources", []):
        if "kg_each" not in x:
            out.append(x.get("quote", ""))
            continue
        tag = f"{x['kg_each']:g} kg" + (f" x {x['count']:g}" if x.get("count", 1) not in (1, 1.0) else "")
        b = "" if x["basis"] == "net" else f" ({x['basis']})"
        out.append((f"[{tag}]({x['url']})" if x.get("url") else tag) + b)
    return ", ".join(out)


def md_inventory(data):
    inv = data["inventory"]
    L = ["## 1. Inventory", "",
         f"Written by `ft_cabinet.py inventory` ({inv['utc']} UTC) from `cad/ft_electrical.py`'s own `cabinet()` for each "
         "layout. **Center of mass**: the centroid of the part's drawn solids at uniform density (an estimate; world mm, "
         "+x out of the back panel toward the door). **Arm**: from the mount's plane to the center of mass: a DIN "
         "part's from the rail's top (x 459.2, where its clip seats), a side-mounted supply's from the panel's face "
         "(x 451.7), a door part's from the door's inner face (x 640.2), the cabinet's from the stand's uprights' front "
         "face (x 437). **Mass**: the maker's data sheet where linked; \"est.\" where no maker or distributor figure was "
         "found (the note says how it was estimated). This is the layout as found, before #408's fixes (rail A "
         "was TS35 x 7.5, and the LRS-350 had no shelf); the fixes are checked in the local models of section 4.", ""]
    for lay, Ld in inv["layouts"].items():
        L += [f"### Cabinet, {lay} layout ({', '.join(Ld['states'])})", "",
              "| Part | Mass (kg) | Source | Mount | Center of mass x, y, z | Depth from panel | Arm | Moment at 1 g (N m) |",
              "|---|---|---|---|---|---|---|---|"]
        for r in sorted(Ld["devices"], key=lambda r: -r["moment_1g_Nm"]):
            L.append(f"| {r['name']} | {r['mass_kg']:.3f} | {_src(r)} | {r['mount_note']} | "
                     f"{r['com'][0]:.0f}, {r['com'][1]:.0f}, {r['com'][2]:.0f} | {r['depth_mm']:.0f} | {r['arm_mm']:.1f} | "
                     f"{r['moment_1g_Nm']:.3f} |")
        for r in Ld["cabinet"]:
            L.append(f"| {r['name']} | {r['mass_kg']:.2f} | {_src(r)} | {r['mount_note']} | "
                     f"{r['com'][0]:.0f}, {r['com'][1]:.0f}, {r['com'][2]:.0f} | | {r['arm_mm']:.1f} | |")
        t = Ld["total"]
        L += ["", f"Whole cabinet: **{t['mass_kg']:.1f} kg** + {t['wiring_allowance_kg']} kg of wiring (est.), its center "
              f"of mass at x {t['com'][0]:.0f}, y {t['com'][1]:.0f}, z {t['com'][2]:.0f}: **{t['arm_from_posts_mm']:.0f} mm in "
              f"front of the stand's uprights** and {t['com'][2] + 272.6:.0f} mm above the bench top, a moment of "
              f"{t['moment_1g_Nm']:.1f} N m about the uprights' face at 1 g.", ""]
    mc = inv["machine"]
    L += ["### On brackets outside the cabinet", "",
          "| Part | Mass (kg) | Source | Mount | Arm | Moment at 1 g (N m) | States |", "|---|---|---|---|---|---|---|"]
    for k in ("fan", "stack"):
        r = mc[k]
        L.append(f"| {r['name']} | {r['mass_kg']:.3f} | {_src(r)} | {r['mount']} | {r['arm_mm']:.1f} | "
                 f"{r['moment_1g_Nm']:.3f} | {r['states']} |")
    L += ["", "Not cantilevered, so not screened: the PC and the interlock station stand on the bench, and the Zaber "
          "supply lies on it.", ""]
    return L


def md_screen(data):
    sc = data["screen"]
    sh = sc["shock"]
    L = ["## 2. Screen (hand calculations)", "",
         f"Design shock: **[{sh['label']}]({sh['url']})**, half-sine pulses of 10 g for 11 ms and 30 g for 6 ms "
         f"({sh['src']}). A part on a mount of natural frequency f sees the shock response spectrum's value at f (5 % "
         f"damping, the larger of the two pulses'): at most "
         f"**{sc['srs_max_g']:.1f} g** (at {sc['srs_max_at_hz']:.0f} Hz), which the screen applies to every part, plus 1 g "
         "of gravity. The FEA then uses each mount's own frequency.", "",
         "- **DIN clip:** the hook force is the moment over the 30 mm between the clip's top hook and its bottom latch "
         "(the TS35's flanges' centers). No maker of these parts publishes a clip load; the FEA checks the rail under it "
         "and the parts' own shock ratings.",
         f"- **Side screws:** the supply pivots on its side face's lower edge; each screw's tension is the moment's share "
         f"by its height over that edge. Capacity: {M4_STRIP_N['note']}",
         "- **Stand:** each 30-3030 upright (I = 27,474 mm4 from 80/20's drawn section) fixed at the bench: at 1 g, half "
         "the cabinet's weight at its arm about the posts' axis; in the shock, half its mass at the spectrum's peak, "
         "horizontal, at its height over the bench.", "",
         "| Layout | Part | Mass (kg) | Arm (mm) | Moment 1 g (N m) | Hand result | Flag |", "|---|---|---|---|---|---|---|"]
    for r in sc["rows"]:
        res = []
        if "hook_1g_N" in r:
            res.append(f"hook {r['hook_1g_N']:.0f} N at 1 g, {r['hook_shock_N']:.0f} N in the shock")
        if "screw_1g_N" in r:
            res.append(f"top screw {r['screw_1g_N']:.0f} N at 1 g, {r['screw_shock_N']:.0f} N in the shock; "
                       f"stripping {r['screw_capacity_N']:.0f} N (est.): SF {r['sf_strip']:.1f}")
        if "post_stress_1g_MPa" in r:
            res.append(f"post {r['post_stress_1g_MPa']:.0f} MPa at 1 g, {r['post_stress_shock_x_MPa']:.0f} MPa in a "
                       f"horizontal shock (6105-T5: 241 MPa yield)")
        if "plate_stress_shock_MPa" in r:
            res.append(f"plate {r['plate_stress_shock_MPa']:.0f} MPa in the shock (SF {r['sf_plate']:.0f}); M6 "
                       f"{r['m6_tension_shock_N']:.0f} N; {r['torque_about_m6_shock_Nm']:.1f} N m about it")
        if "clamp_shock_N" in r:
            res.append(f"{r['clamp_shock_N']:.0f} N on its door clamp in the shock")
        if not r["flags"] and r.get("M1g_Nm", 0) < 0.1 and "plate_stress_shock_MPa" not in r:
            continue
        L.append(f"| {r['layout']} | {r['name']} | {r['mass_kg']:.2f} | {r['arm_mm']:.1f} | {r['M1g_Nm']:.2f} | "
                 f"{'; '.join(res) or '-'} | {'; '.join(r['flags']) or 'passes'} |")
    L += ["", "Parts under 0.1 N m at 1 g with no flag (breakers, terminals, relays, the HDR supplies, the door's "
          "controllers, ducts and rails) are left out of this table; they are in the FEA all the same.", ""]
    return L


def write_md():
    data = load()
    L = ["# The control cabinet's cantilevered parts: inventory, screen and CalculiX FEA (#408)", "",
         "Written by `analysis/fea/ft_cabinet.py md` from `cabinet.json`. Sterling asked, after the fast-track "
         "progression video (v3): *\"Are some of those electrical box components going to be badly cantilevered?\"* "
         "Every part in the cabinet stands out from a vertical back panel, so each is a cantilever; this file says how "
         "far each one's center of mass sits from its mount, what holds it, and what that mount sees at 1 g, in a "
         "handling or transport shock and in vibration.", ""]
    if "verdict" in data:
        L += md_verdict(data)
    if "inventory" in data:
        L += md_inventory(data)
    if "screen" in data:
        L += md_screen(data)
    if "fea" in data:
        L += md_fea(data)
        L += md_pr266()
    MD.write_text("\n".join(L) + "\n")
    print(f"wrote {MD}")


def _run_cab(layout, variant, isos, h_panel=8.0, h_body=20.0, render=None):
    """One cabinet run: the deck, ccx, then post_cabinet once a cushion (0: hard-mounted), with plots for the
    cushions in `render` (default: every one)."""
    tag = f"{layout.replace('-', '').lower()}_{variant}_h{h_panel:g}_{h_body:g}"
    job = f"cab_{tag}"
    t0 = time.time()
    md = cabinet_model(layout, h_panel, h_body, variant)
    steps = [CS.grav_step((0, 0, -1)), CS.grav_step((1, 0, 0)), CS.grav_step((0, 1, 0)), CS.freq_step(MODES)]
    CS.write_inp(md, job, steps)
    dt = CS.run_ccx(job)
    res = CS.Result(job)
    for f in isos:
        t1 = time.time()
        iso = (f, CUSHION["zeta"]) if f > 0 else None
        out = post_cabinet(md, job, layout, variant, h_panel, h_body, render=render is None or f in render, iso=iso,
                           res=res)
        out["run"] = dict(utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), nodes=len(md.xyz),
                          s8r=sum(len(v) for v in md.shells.values()), b32r=sum(len(v) for v in md.beams.values()),
                          mass_kg=round(model_mass(md), 2), ccx_s=round(dt), post_s=round(time.time() - t1), threads=1)
        key = tag + (f"_c{f:g}" if f > 0 else "")
        data = load()
        data.setdefault("fea", {}).setdefault("cabinet", {})[key] = out
        save(data)
        print(f"  {key}: ccx {dt:.0f} s, post {time.time() - t1:.0f} s, total {time.time() - t0:.0f} s", flush=True)


def fea(steps=("cab", "joints", "din", "side", "fan", "stack", "conv")):
    """Every CalculiX run behind section 4 (the cabinet runs first: the local models read their spectra)."""
    inv = load()["inventory"]["layouts"]

    def nm(lay, start):
        return next(r["name"] for r in inv[lay]["devices"] if r["name"].startswith(start))

    if "cab" in steps:
        c5, c4 = CUSHION["f_hz"], CRATE_HZ
        for lay, var, isos, plots in (("FT-1", "crate", (0.0, c5, c4), ()), ("FT-0", "crate", (0.0, c5), ()),
                                      ("FT-1", "crate_studfine", (0.0, c5, c4, 3.0), (0.0, c5, c4)),
                                      ("FT-0", "crate_studfine", (0.0, c5, c4), (c4,)),
                                      ("FT-1", "crate_studfiner", (0.0, c5, c4), ()),
                                      ("FT-1", "drawn", (0.0,), None), ("FT-1", "table2", (0.0,), None)):
            _run_cab(lay, var, isos, render=plots)
    if "joints" in steps:
        table_joints()
    if "din" in steps:
        for start, kw in (("SDR-240", dict(pitch=100.0, plot=True, scale=200)),
                          ("K1 heater", dict(pitch=100.0, plot=True, scale=200)),
                          ("SSR zone 1", dict(pitch=100.0, plot=True, scale=200)),
                          ("HDR-150-15, the head's +", dict(pitch=100.0)),
                          ("Safety relay box", dict(pitch=100.0)),
                          ("Pi node", dict(pitch=100.0)),
                          ("SDR-240", dict(pitch=50.0)),
                          ("K1 heater", dict(pitch=50.0, plot=True, scale=200)),
                          ("SSR zone 1", dict(pitch=50.0)),
                          ("SDR-240", dict(pitch=100.0, rail=dict(h=15.0, t=1.5), plot=True, scale=200))):
            din_local(nm("FT-1", start), layout="FT-1", **kw)
        for start, kw in (("SDR-240", dict(pitch=100.0, rail=dict(h=15.0, t=1.5))), ("K1 heater", dict(pitch=50.0)),
                          ("SSR zone 1", dict(pitch=50.0)), ("HDR-150-15, the head's +", dict(pitch=100.0)),
                          ("Safety relay box", dict(pitch=100.0)), ("Pi node", dict(pitch=100.0)),
                          ("SDR-240", dict(pitch=100.0)), ("K1 heater", dict(pitch=100.0)),
                          ("SSR zone 1", dict(pitch=100.0))):     # the parts list's M6 (4.2b)
            din_local(nm("FT-1", start), layout="FT-1", screw=DIN_SCREW_M6, **kw)
    if "side" in steps:
        side_local("hrp600", "FT-1", scale=50)
        side_local("lrs350", "FT-0", plot=True, scale=50)
        side_local("lrs350", "FT-0", plot=True, scale=50, angle=SUPPLY_SHELF)
    if "fan" in steps:
        fan_local()
    if "stack" in steps:
        stack_local()
    if "conv" in steps:
        for h in (2.0, 0.5):
            din_local(nm("FT-1", "SDR-240"), layout="FT-1", pitch=100.0, h=h)


YIELD_OF = dict(BODY=180.0, DOOR=180.0, PANEL=180.0, TAB=180.0, POST=241.0, TIE=241.0)
SF_1G = 2.0               # safety factor on yield at 1 g (in service)
F_STAND_MIN = 10.0        # Hz: the stand's first mode above a person's walking pace and its first harmonics (2-9 Hz)
D_STAND_MAX = 1.0         # mm: the stand's largest deflection at 1 g


def _band(f):
    """The running speeds within +-20 % of f (Hz)."""
    return [k for k, (v, *_r) in SPEEDS.items() if 0.8 * v <= f <= 1.2 * v]


def _worst_mesh(cab, suffix=""):
    """Of FT-1's crate meshes (STUD_MESHES) that have a run with this suffix, the one with the lowest SF."""
    ks = [k for _, k in STUD_MESHES if k + suffix in cab]
    return min(ks, key=lambda k: min(v[1] for v in _cab_peak(cab[k + suffix]).values()))


def _cab_peak(r):
    """The cabinet run's peak von Mises a material over the shock cases: {mat: (vm, sf, pulse, signed axis)}."""
    pk = {}
    for c in r["shock"]:
        for k, v in c["stress"].items():
            if k == "LINK":
                continue
            if k not in pk or v["vm_MPa"] > pk[k][0]:
                pk[k] = (v["vm_MPa"], v["sf"], c["pulse"], v["sign"] + c["axis"])
    return pk


def _joint_rows(fea):
    return {r["variant"]: r for r in fea.get("table_joints", {}).get("rows", [])}


def _joints_range(fea):
    """The table's first mode and sag over the repo's joint classes (JOINT_CLASSES), as text."""
    tj = _joint_rows(fea)
    cls = [tj[v] for v in (f"table2_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES) if v in tj]
    if not cls:
        return "(not run)"
    f = [r["freqs"][0] for r in cls]
    d = [r["max_disp_1g_mm"] for r in cls]
    mid = tj.get("table2_jk3_jf100")
    return (f"{min(f):.1f}-{max(f):.1f} Hz" + (f" ({mid['freqs'][0]:.1f} Hz in the middle class)" if mid else "")
            + f" and sags {min(d):.2f}-{max(d):.2f} mm")


def _joints_f1(fea):
    """The joint classes' first modes (Hz, sorted), or [] if not run."""
    tj = _joint_rows(fea)
    return sorted(tj[v]["freqs"][0] for v in (f"table2_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES) if v in tj)


def _joints_f1_text(fea):
    """How the joint classes' first modes sit against the stand's F_STAND_MIN, as a clause."""
    f = _joints_f1(fea)
    if not f:
        return ""
    if f[0] >= F_STAND_MIN:
        return f"the first mode passes {F_STAND_MIN:g} Hz in every class"
    if f[-1] < F_STAND_MIN:
        return f"the first mode falls under the stand's {F_STAND_MIN:g} Hz"
    n = sum(x >= F_STAND_MIN for x in f)
    return (f"the first mode reaches {F_STAND_MIN:g} Hz in {'the stiffest class' if n == 1 else f'{n} of the classes'} "
            f"and falls under it in the softer {'one' if len(f) - n == 1 else len(f) - n}")


def _k_at(tj, f_target):
    """The joints' stiffness (kN m/rad, every joint alike) at which the table's first mode reaches f_target: log-linear
    between the two runs of JOINT_KS that bracket it (None if none do)."""
    pts = sorted((k, tj[f"table2_jk{k:g}"]["freqs"][0]) for k in JOINT_KS if f"table2_jk{k:g}" in tj)
    for (k0, f0), (k1, f1) in zip(pts[:-1], pts[1:]):
        if f0 <= f_target <= f1:
            return math.exp(math.log(k0) + (f_target - f0) / (f1 - f0) * (math.log(k1) - math.log(k0)))
    return None


def _joints_verdict(fea):
    tj = _joint_rows(fea)
    cls = [tj[v] for v in (f"table2_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES) if v in tj]
    if not cls:
        return ""
    f_ok = all(r["freqs"][0] >= F_STAND_MIN for r in cls)
    d_ok = all(r["max_disp_1g_mm"] <= D_STAND_MAX for r in cls)
    return (f"With 80/20's bolted joints (4.1b) it sways at {_joints_range(fea)}: "
            f"**{'PASS' if d_ok else 'FAIL'}** on sag, "
            + ("**PASS** on the first mode" if f_ok else f"**under the {F_STAND_MIN:g} Hz criterion** on the first "
               "mode (a near-miss: a tap test on the built table decides)"))


def md_table_joints(fea):
    """Section 4.1b: the table with its joints as springs."""
    tj = _joint_rows(fea)
    if not tj:
        return []
    meta = fea["table_joints"]

    def kt(v):
        return "rigid" if v in (None, "rigid") else f"{v:g}"
    L = ["#### 4.1b The table's joints", "",
         "The model in 4.1 joins every member rigidly and fixes every foot to the bench. The real table is 30-3030 "
         "joined by 80/20 corner brackets on drop-in T-nuts, each post standing on a B9 base plate through-bolted to "
         "the bench (since the merge with #409: 1/2 in. 6061, three M8 through-bolts, a gusseted 30-4336 and the "
         "post's M8 end screw; #408 had 60 x 60 x 6 plates on 2 x M6), and neither "
         f"is rigid. Here each joint is a rotational spring: a {meta['joint_L_mm']:g} mm piece of the member at the "
         "joint, its modulus lowered so it turns 1/k rad more per kN m than the extrusion would (`_jk`, `_joint_E`; "
         "as soft in torsion, and still stiff along its axis). The brackets are every member's end where it meets "
         "another (the legs' tops under the cross-bar, the rails' and the stub's ends, the post's top, the ties' "
         "ends); the foot plates are the uprights' and the legs' feet. The joint classes are the repo's own, set "
         "for the scan-head frame's 80/20 joints ([struct.md](struct.md), \"What joint stiffness is realistic\": "
         "Huth's bolt-flexibility formula for a 30-series corner bracket's M6 screws on its heel's lever; the "
         "classes in [configurations/struct/README.md](../configurations/struct/README.md)): 1 to 10 kN m/rad for a "
         "bracket, 3 in the middle; a foot on a bolted plate 30, on a thick plate 100. B9's plates are the thick class; "
         "the runs with #408's 6 mm plates (the bolted class) stay for comparison. FT-1, 1 g down and the first six "
         "modes; with rigid joints this mesh gives the drawn table's own figures.", "",
         "| Table | Brackets (kN m/rad) | Foot plates (kN m/rad) | First modes (Hz) | Sag at 1 g (mm) |",
         "|---|---|---|---|---|"]
    for v in JOINT_RUNS:
        r = tj.get(v)
        if not r:
            continue
        what = "with a strut in each front leg's plane (not drawn)" if v.startswith("table3") else "as drawn"
        if v in (f"table2_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES):
            what += ", a joint class (B9's plates)"
        if v in (f"table2_jk{ku:g}_jf{kb:g}" for ku, kb in JOINT_CLASSES_6MM):
            what = "on #408's 6 mm plates, a joint class"
        L.append(f"| {what} | {kt(r['k_upper_kNm_per_rad'])} | {kt(r['k_base_kNm_per_rad'])} | "
                 f"{', '.join(f'{f:.2f}' for f in r['freqs'][:3])} | {r['max_disp_1g_mm']:.3f} |")
    rig, mid, mid6 = tj.get("table2_jkrigid"), tj.get("table2_jk3_jf100"), tj.get("table2_jk3_jf30")
    b10, u10, a10 = tj.get("table2_jkb10"), tj.get("table2_jku10"), tj.get("table2_jk10")
    s_mid, s_rig = tj.get("table3_jk3_jf100"), tj.get("table3_jkrigid")
    L += ["",
          f"In every case the first mode is the cabinet swaying fore and aft on the table (about 38 kg of effective "
          f"mass along x), and the second is side to side. With the repo's joint classes the first mode is "
          f"{_joints_range(fea)}: the sag passes ({D_STAND_MAX:g} mm), {_joints_f1_text(fea)}. "
          + (f"With every joint alike, it takes about {_k_at(tj, F_STAND_MIN):.0f} kN m/rad to reach "
             f"{F_STAND_MIN:g} Hz, {_k_at(tj, F_STAND_MIN) / 10.0:.1f} times the stiff end of one bracket. "
             if _k_at(tj, F_STAND_MIN) else "")
          + (f"Both kinds of joint matter about equally: at 10 kN m/rad the feet alone take it from "
             f"{rig['freqs'][0]:.2f} to {b10['freqs'][0]:.2f} Hz, the brackets alone to {u10['freqs'][0]:.2f} Hz and "
             f"both to {a10['freqs'][0]:.2f} Hz, so thicker foot plates alone don't recover it. "
             if rig and b10 and u10 and a10 else "")
          + (f"B9's plates against #408's 6 mm ones, in the middle class: {mid['freqs'][0]:.2f} Hz against "
             f"{mid6['freqs'][0]:.2f} Hz, and {mid['max_disp_1g_mm']:.2f} mm of sag against "
             f"{mid6['max_disp_1g_mm']:.2f}. " if mid and mid6 else "")
          + (f"A strut in each front leg's plane, from the bench to the leg at the side rails' height, gives "
             f"{s_rig['freqs'][0]:.2f} Hz with rigid joints and {s_mid['freqs'][0]:.2f} Hz in the middle class"
             + (f", just past {F_STAND_MIN:g} Hz" if s_mid['freqs'][0] >= F_STAND_MIN else
                ": the uprights and their joints still sway")
             + ". Drawn in the CAD, the right strut crossed the right rail, the XY2-100 cable and the mains cord into "
             "the cabinet, so it is not drawn. " if s_mid and s_rig else "")
          + (("What is left is a near-miss on a comfort criterion, not a strength or tipping one: the table holds the "
              "cabinet's center of mass between its legs, sags well under 1 mm, and nothing on the cabinet is "
              f"sensitive to a sway at {_joints_f1(fea)[0]:.1f}-{_joints_f1(fea)[-1]:.1f} Hz (the fan and the pump "
              "run at 48 and 29 Hz). ") if _joints_f1(fea) and _joints_f1(fea)[0] < F_STAND_MIN else "")]
    L[-1] += ("A tap test on the built table measures the real figure. If it is low and the cabinet visibly shakes "
              "when people walk past, the next steps are stiffer joints (80/20 gusset or joining plates at the legs' "
              "tops and the rails' ends; the thick foot plates are in, B9), then a brace to the uprights' tops.")
    L.append("")
    return L


def build_verdict():
    """data["verdict"] from the FEA results in cabinet.json (run `ft_cabinet.py verdict`)."""
    data = load()
    fea = data["fea"]
    cab, din, side = fea["cabinet"], fea["din"], fea["side"]
    rows, notes = [], []
    fan_hz, pump_hz = SPEEDS["fan"][0], SPEEDS["pump"][0]

    def mode_txt(f, keys=("fan", "pump")):
        b = [k for k in _band(f) if k in keys]
        return f"{f:.1f} Hz" + (f" (in the {' and '.join(b)}'s band)" if b else "")

    # ---- the stand, before and after ----
    st0, st1 = cab["ft1_drawn_h8_20"], cab["ft1_table2_h8_20"]
    g0, g1 = st0["gravity"], st1["gravity"]
    k0 = max(g0["stress"], key=lambda k: g0["stress"][k]["vm_MPa"] / YIELD_OF.get(k, 180.0) if k != "LINK" else 0)
    k1 = max(g1["stress"], key=lambda k: g1["stress"][k]["vm_MPa"] / YIELD_OF.get(k, 180.0) if k != "LINK" else 0)
    ok0 = st0["freqs"][0] >= F_STAND_MIN and g0["max_disp_mm"] <= D_STAND_MAX and g0["stress"][k0]["sf"] >= SF_1G
    ok1 = st1["freqs"][0] >= F_STAND_MIN and g1["max_disp_mm"] <= D_STAND_MAX and g1["stress"][k1]["sf"] >= SF_1G
    rows.append(dict(
        part="The cabinet on its stand (all states; FT-1's run, 44 kg)",
        mount="its 4 foot tabs bolted to two 30-3030 uprights at its back; the uprights on B9's 1/2 in. base plates, "
              "through-bolted to the bench (#409)",
        case=f"in service, 1 g (its center of mass "
             f"{data['inventory']['layouts']['FT-1']['total']['com'][0] - STAND['x']:.0f} mm in front of the uprights' "
             "axis)",
        stress=f"{k0.lower()} {g0['stress'][k0]['vm_MPa']:.0f} (SF {g0['stress'][k0]['sf']:.1f})",
        defl=f"{g0['max_disp_mm']:.1f} mm at the door's top",
        mode=f"{st0['freqs'][0]:.1f} Hz (rocks fore and aft)",
        verdict="PASS" if ok0 else "FAIL",
        fix=f"**Braced table (C6b)**: two front legs, a cross-bar the cabinet's bottom bolts to (2 x M6), side rails; "
            f"since the merge with #409 every post (the uprights and the legs) stands on a B9 plate through-bolted to "
            f"the bench. "
            f"After, with rigid joints: {k1.lower()} {g1['stress'][k1]['vm_MPa']:.0f} MPa (SF "
            f"{g1['stress'][k1]['sf']:.1f}), {g1['max_disp_mm']:.2f} mm, first mode {st1['freqs'][0]:.1f} Hz: "
            f"**{'PASS' if ok1 else 'FAIL'}**. " + _joints_verdict(fea)))
    # ---- the enclosure in transport (the back wall's peak is at a panel stud: the worst of the meshes in 4.6b) ----
    k1, k0 = _worst_mesh(cab, f"_c{CRATE_HZ:g}"), "ft0_crate_studfine_h8_20"
    kc, k5 = f"_c{CRATE_HZ:g}", f"_c{CUSHION['f_hz']:g}"
    hd, cu, c5 = _cab_peak(cab[k1]), _cab_peak(cab[k1 + kc]), _cab_peak(cab[_worst_mesh(cab, k5) + k5])
    hd0, cu0 = _cab_peak(cab[k0]), _cab_peak(cab[k0 + kc])
    wb = max(hd, key=lambda k: hd[k][0] / YIELD_OF.get(k, 180.0))
    wc = min(cu, key=lambda k: cu[k][1])
    dmax_h = max(c["max_disp_mm"] for c in cab[k1]["shock"])
    dmax_c = max(c["max_disp_mm"] for c in cab[k1 + kc]["shock"])
    sp, bp = cushion_spec(CRATE_HZ), cab[k1 + kc]["base_peak_g"]
    ok_c = min(cu[wc][1], cu0[wc][1]) >= SF_YIELD
    rows.append(dict(
        part="The enclosure (Saginaw SCE-24P24: body, door, back panel) in transport",
        mount="its 4 feet bolted to a crate's floor",
        case=f"2M4 {hd[wb][2]} along {hd[wb][3]}, straight into its feet",
        stress=f"{wb.lower()} {hd[wb][0]:.0f} at a panel stud (SF {hd[wb][1]:.2f}); FT-0 {hd0[wb][0]:.0f} (SF {hd0[wb][1]:.2f})",
        defl=f"{dmax_h:.1f} mm",
        mode=mode_txt(cab[k1]["freqs"][0]) + " (the door)",
        verdict="FAIL",
        fix=(f"**Ship it in a cushioned crate**: foam or isolators of {CRATE_HZ:g} Hz or softer, about "
             f"{CUSHION['zeta'] * 100:.0f} % damped (the cabinet sinks {sp['sag_mm']:.0f} mm or more into it), with "
             f"{sp['travel_mm']:.0f} mm of travel. The cabinet then sees at most {max(bp.values()):.1f} g: "
             f"{wc.lower()} {cu[wc][0]:.0f} MPa (SF {cu[wc][1]:.2f}; FT-0 {cu0[wc][0]:.0f}, SF {cu0[wc][1]:.2f}), "
             f"{dmax_c:.1f} mm: **{'PASS' if ok_c else 'FAIL'}** (the worst of three meshes, 4.6b). A "
             f"{CUSHION['f_hz']:g} Hz cushion is not soft enough ({c5[wc][0]:.0f} MPa, SF {c5[wc][1]:.2f}). The "
             f"parts inside are checked behind the stiffer {CUSHION['f_hz']:g} Hz one")))

    # ---- DIN parts ----
    def din_row(key, part, rail_txt, fix_key=None, fix_txt=None, layouts="FT-0, FT-1"):
        r = din[key]
        e = r["envs"]["cushioned"]
        reg = min(e["stress"], key=lambda k: e["stress"][k]["sf"])
        scr = max(sv["worst_N"] for sv in e["screws"])
        ok = e["sf_min"] >= SF_YIELD and r["sf_1g"] >= SF_1G and not _band(r["freqs"][0])
        row = dict(part=f"{part} ({layouts}; {r['mass_kg']:.2f} kg)", mount=rail_txt,
                   case=f"cushioned 2M4 along {e['stress'][reg]['case']} ({e['a_eq_g'][e['stress'][reg]['case'][1]]:.1f} g "
                        "at the part) + 1 g",
                   stress=f"rail {reg} {e['stress'][reg]['vm_MPa']:.0f} (SF {e['sf_min']:.2f}); 1 g {r['vm_1g_MPa']:.0f} "
                          f"(SF {r['sf_1g']:.1f}); screws {scr:.0f} N",
                   defl=f"{r['ref_disp_1g_mm']:.4f} mm at 1 g, {e['ref_disp_shock_mm']:.3f} in the shock",
                   mode=mode_txt(r["freqs"][0]), verdict="PASS" if ok else "FAIL", fix=fix_txt or "-")
        if fix_key:
            f_ = din[fix_key]
            ef = f_["envs"]["cushioned"]
            regf = min(ef["stress"], key=lambda k: ef["stress"][k]["sf"])
            okf = ef["sf_min"] >= SF_YIELD and f_["sf_1g"] >= SF_1G and not _band(f_["freqs"][0])
            row["fix"] = (f"{fix_txt}: rail {regf} {ef['stress'][regf]['vm_MPa']:.0f} MPa (SF {ef['sf_min']:.2f}), "
                          f"{mode_txt(f_['freqs'][0])}: **{'PASS' if okf else 'FAIL'}**")
        return row

    rows.append(din_row("din_sdr_240_24_24_v_control__p100_h1", "SDR-240-24 24 V supply, rail A",
                        "one DIN clip on TS35 x 7.5 (1.0 mm), screws every 100 mm",
                        "din_sdr_240_24_24_v_control__p100_h1_r15x1.5",
                        "**Rail A becomes TS35 x 15** (1.5 mm, AutomationDirect DN-R35HS1; C6b)"))
    rows.append(din_row("din_k1_heater_contactor_e_st_p100_h1", "K1, K2 heater contactors (WEG), rail C",
                        "one DIN clip on TS35 x 7.5, screws every 100 mm",
                        "din_k1_heater_contactor_e_st_p50_h1", "**Rail C screwed every 50 mm** (C6b)"))
    rows.append(din_row("din_ssr_zone_1_crydom_d1d20__p100_h1", "SSRs on heat sinks (Crydom D1D20), rail C",
                        "one DIN clip on TS35 x 7.5, screws every 100 mm", None,
                        "none needed; rail C's 50 mm screws (for K1, K2) take it to SF "
                        f"{din['din_ssr_zone_1_crydom_d1d20__p50_h1']['envs']['cushioned']['sf_min']:.2f}"))
    for key, part in (("din_hdr_150_15_the_head_s_15_p100_h1", "HDR-150-15 supplies (control)"),
                      ("din_safety_relay_box_omron_g_p100_h1", "Omron G9SE safety relay (control)"),
                      ("din_pi_node_raspberry_pi_5_m_p100_h1", "Pi node: Pi 5 and its HATs on a DIN case (control)")):
        rows.append(din_row(key, part, "one DIN clip on TS35 x 7.5, screws every 100 mm"))

    # ---- side-mounted supplies ----
    def side_row(key, part, layouts, fix_key=None, fix_txt=None, keys=("fan", "pump")):
        r = side[key]
        e = r["envs"]["cushioned"]
        sfs = min(e["worst"]["sf"], e["sf_strip"] / SF_FASTENER * SF_YIELD)
        ok = e["worst"]["sf"] >= SF_YIELD and e["sf_strip"] >= SF_FASTENER and r["sf_1g"] >= SF_1G and \
            not [k for k in _band(r["freqs"][0]) if k in keys]
        row = dict(part=f"{part} ({layouts}; {r['mass_kg']:.2f} kg)",
                   mount=f"{len(r['holes'])} M4 in its side wall" + (" (one row)" if len(r["holes"]) == 2 else " (two rows)"),
                   case=f"cushioned 2M4 along {e['worst']['case']} + 1 g",
                   stress=f"case wall {e['worst']['vm_MPa']:.0f} at a screw (SF {e['worst']['sf']:.2f}); 1 g "
                          f"{r['vm_1g_MPa']:.0f} (SF {r['sf_1g']:.1f}); screws {max(e['screws_worst_N']):.0f} N (SF "
                          f"{e['sf_strip']:.0f} on stripping)",
                   defl=f"{r['ref_disp_1g_mm']:.4f} mm at 1 g", mode=mode_txt(r["freqs"][0], keys),
                   verdict="PASS" if ok else "FAIL", fix=fix_txt or "-")
        if fix_key:
            f_ = side[fix_key]
            ef = f_["envs"]["cushioned"]
            okf = ef["sf_min"] >= SF_YIELD and f_["sf_1g"] >= SF_1G
            row["fix"] = (f"{fix_txt}: wall {ef['worst']['vm_MPa']:.0f} MPa (SF {ef['worst']['sf']:.2f}), shelf "
                          f"{ef['angle']['vm_MPa']:.0f} (SF {ef['angle']['sf']:.1f}), {mode_txt(f_['freqs'][0], keys)}, "
                          f"{f_['ref_disp_1g_mm']:.4f} mm at 1 g: **{'PASS' if okf else 'FAIL'}**")
        return row

    rows.append(side_row("side_hrp600_h2", "HRP-600-24 heater supply, on its side", "FT-1, FT-1V"))
    rows.append(side_row("side_lrs350_h2", "LRS-350-24 heater supply, on its side", "FT-0", "side_lrs350_h2_shelf",
                         "**A bent 2 mm 5052 shelf (H2c)** under the supply, screwed into its 4 bottom M4 holes, its "
                         "upright leg behind the supply and screwed to the panel", keys=()))
    # ---- brackets outside the cabinet ----
    fan = fea["fan"]
    rows.append(dict(part=f"120 mm fan on its bent bracket (FT-1, FT-1V; {fan['mass_kg']:.3f} kg)",
                     mount="2 mm 5052 bracket, 2 screws a foot",
                     case=f"2M4 hard-mounted along {fan['worst']['axis']} ({fan['worst']['a_g']:.0f} g at its mode) + 1 g",
                     stress=f"{fan['worst']['vm_MPa']:.0f} (SF {fan['worst']['sf']:.1f})",
                     defl=f"{max(fan['fan_disp_1g_mm'].values()):.4f} mm at 1 g", mode=mode_txt(fan["freqs"][0]),
                     verdict="PASS", fix="-"))
    stk = fea["stack"]
    rows.append(dict(part=f"Stack light on its plate (all states; {stk['mass_kg']:.2f} kg, {stk['height_mm']:.0f} mm tall)",
                     mount="3 mm 6061 plate, one M6 into a frame post",
                     case=f"2M4 hard-mounted along {stk['worst']['case']} ({stk['worst']['a_g']:.0f} g at its mode) + 1 g",
                     stress=f"{stk['worst']['vm_MPa']:.0f} (SF {stk['worst']['sf']:.1f}); 1 g {stk['vm_1g_MPa']:.1f}",
                     defl=f"{stk['worst']['light_disp_mm']:.2f} mm at the light's top in the shock",
                     mode=mode_txt(stk["freqs"][0]),
                     verdict="PASS", fix="- (the closest margin of the hard-mounted cases)"))

    intro = (
        f"**Criteria.** In service, at 1 g: SF >= {SF_1G:g} on yield. In transport: the design shock "
        f"([{SHOCK['label']}]({SHOCK['url']}): half-sine 10 g / 11 ms and 30 g / 6 ms along +-x, +-y and +-z, each "
        f"with 1 g of gravity) reaching the cabinet through a crate's cushion ({CUSHION['zeta'] * 100:.0f} % damped; "
        f"the parts behind a {CUSHION['f_hz']:g} Hz one, the harsher case, and the enclosure behind the crate's "
        f"{CRATE_HZ:g} Hz), SF >= {SF_YIELD:g} on yield and SF >= {SF_FASTENER:g} on a screw's "
        f"stripping. Every first mode at least 20 % away from the vacuum pump's {pump_hz:.2f} Hz (23.0-34.5 Hz; FT-1V) "
        f"and the fan's {fan_hz:.1f} Hz (38.7-58.0 Hz; FT-1, FT-1V). The stand: first mode above {F_STAND_MIN:g} Hz "
        f"(over a person's walking pace and its first harmonics, about 2-9 Hz) and at most {D_STAND_MAX:g} mm at 1 g. "
        "The 2M4 pulse straight into the cabinet's feet (no cushion) is given for information in section 4: the "
        "bought enclosure itself fails it, so the cabinet must not ship that way. Yields: steel 180 MPa (est.), 5052-H32 "
        "193 MPa, 6105-T5 241 MPa, 6061-T6 276 MPa. Stresses in MPa. FT-1 stands for its layout's states (FT-1, "
        "FT-1T3, FT-1V); FT-0 has neither the fan nor the pump.")
    notes += [
        "**Fixes in the CAD** (`cad/ft_electrical.py`, parts C6b and H2c in `parts.csv`): the braced table under the "
        "cabinet; rail A as TS35 x 15 (its devices sit 7.5 mm further out); rail C screwed every 50 mm, the other rails "
        "every 100 mm (the rails' screws are now drawn); the LRS-350-24's shelf. Not in the CAD: the crate.",
        "**The first LRS-350 fix was wrong and is replaced.** An angle over the supply, screwed into its \"4-M4 L=3mm\" "
        "face holes, passed the FEA (95.8 Hz, SF 3.2), but the CAD's clash check put it on the supply's fan: Mean "
        "Well's holes are in the bottom face. The shelf uses the same holes from below and leaves the fan and the "
        "label clear.",
        "**The stand's uprights moved for Saginaw's offset feet (#407), and the model's tabs carry that offset.** "
        f"Since the merge with #409 the model's uprights stand where the CAD has them, {CAB['x'] - STAND['x'] - 15.0:.2f} "
        "mm behind the cabinet's back (#408 ran them against it). The model's feet are still #408's 2.7 mm tabs in the "
        "back wall's plane, each joined to its upright by a rigid link, so each tab now also takes its load times "
        "that offset as plate bending. The tabs' peak at 1 g rose from 25 to "
        f"{g0['stress']['TAB']['vm_MPa']:.0f} MPa on the uprights alone (SF {g0['stress']['TAB']['sf']:.1f}) and from "
        f"15 to {g1['stress']['TAB']['vm_MPa']:.0f} MPa on the table (SF {g1['stress']['TAB']['sf']:.1f}). Saginaw's "
        "feet are 5.08 mm plates on carriage bolts, so these figures are conservative.",
        "**The table's first mode depends on its joints (4.1b).** With 80/20's bolted brackets and B9's base plates "
        "as springs of the repo's joint classes it sways fore and aft at "
        + _joints_range(fea) + f": the sag passes, {_joints_f1_text(fea)}. A strut in each front "
        "leg's plane was checked and not drawn"
        + (f" (it would bring the middle class to {_joint_rows(fea)['table3_jk3_jf100']['freqs'][0]:.1f} Hz)"
           if "table3_jk3_jf100" in _joint_rows(fea) else "")
        + ": it crosses the right rail and two cables. A tap test "
        "on the built table (a phone accelerometer app on the cabinet's top) gives the real figure.",
        "**The cabinet bolts into the cross-bar should have 30 mm fender washers inside the cabinet.** The model "
        "joins each bolt to the cabinet's 1.9 mm bottom over a 12 mm radius on a 20 mm mesh, so its peak there "
        f"({g1['stress']['BODY']['vm_MPa']:.0f} MPa at 1 g; "
        f"{st1['static_1g']['BODY']['x']['vm_MPa_per_g']:.0f} MPa a g pushed toward the door) is a coarse "
        "point-load figure. A wide washer spreads the load as the model can't.",
        "**Global modes near the running speeds.** On the table, the cabinet's door has local modes at "
        f"{' and '.join(f'{m['f_hz']:.1f}' for m in st1['modes'] if m['max_at'] == 'DOOR' and 23.0 <= m['f_hz'] <= 34.5)} Hz "
        f"(the FT-1V pump's band, under 1.1 kg of effective mass), and the back wall and panel have one at "
        f"{next(m['f_hz'] for m in st1['modes'] if m['max_at'] == 'BODY' and m['f_hz'] > 40):.1f} Hz (the fan's band, "
        f"{next(m['eff_mass_kg']['x'] for m in st1['modes'] if m['max_at'] == 'BODY' and m['f_hz'] > 40):.1f} kg). "
        "Neither machine is on the cabinet: the pump stands on the floor on a bellows hose, and the fan is on the "
        "machine's frame. Both reach the cabinet only through the floor and the bench, so these are not failures; "
        "if the door buzzes when the pump runs, set the pump on rubber feet.",
        "**Rail screws: M6, as the rail's maker suggests.** Every DIN row above is checked with M4 screws on 9 mm "
        "washers, the smaller screw. AutomationDirect's rail sheet suggests M6 for its slotted rails, and the parts "
        "list and the CAD now use M6 on 12 mm washers, which bear 2.85 mm each side of the 6.3 mm slot where the M4's "
        "bear 1.35 mm. That only adds margin: every part in its final place gains SF and its first mode rises away "
        "from the fan's band (section 4.2b). M6 alone doesn't fix the SDR-240 on the 7.5 mm rail (SF "
        f"{_din_sf(din, 'din_sdr_240_24_24_v_control__p100_h1_m6'):.2f}), so rail A stays deep. The worst rail-screw "
        "force is "
        f"{max(sv['worst_N'] for sv in din['din_sdr_240_24_24_v_control__p100_h1']['envs']['cushioned']['screws']):.0f} N "
        "(the SDR-240's, cushioned, before the fix). A class 4.8 screw's proof load is 2.7 kN for M4 and 6.2 kN for M6 "
        "(ISO 898-1: 310 MPa on 8.78 and 20.1 mm2), so the screws are never the weak link (SF over 50).",
        "**DIN clips.** None of these parts' makers publishes a clip load. The rail's stress under the clip is checked "
        "instead (section 4.2), with the clip modeled as bonded to both flanges over 40 mm (est.).",
        "**Solver.** CalculiX 2.21's multithreaded SPOOLES gave corrupted static results for two local models (a "
        "single-node spike, and a +z answer 28 times its -z mirror). Every run here is single-threaded, and each "
        "local model checks that its +z and -z 1 g answers mirror.",
    ]
    data["verdict"] = dict(intro=intro, rows=rows, notes=notes)
    save(data)
    print(f"verdict: {len(rows)} rows")


def md_verdict(data):
    v = data["verdict"]
    L = ["## Verdict", "", v.get("intro", ""), "",
         "| Part | Mount | Worst load case | Peak stress (MPa) and SF | Deflection | First mode | Verdict | Fix |",
         "|---|---|---|---|---|---|---|---|"]
    for r in v["rows"]:
        L.append(f"| {r['part']} | {r['mount']} | {r['case']} | {r['stress']} | {r['defl']} | {r['mode']} | "
                 f"**{r['verdict']}** | {r['fix']} |")
    L.append("")
    for n in v.get("notes", []):
        L.append(f"- {n}")
    L.append("")
    return L


RUN_LABEL = {
    "ft1_drawn_h8_20": "FT-1 on its stand as drawn (before)",
    "ft1_table2_h8_20": "FT-1 on the braced table (after)",
    "ft1_crate_h8_20": "FT-1 in a crate, its feet hard on the floor",
    "ft1_crate_h8_20_c5": "FT-1 in a crate on a 5 Hz cushion",
    "ft1_crate_h8_20_c4": "FT-1 in a crate on a 4 Hz cushion",
    "ft0_crate_h8_20": "FT-0 in a crate, its feet hard on the floor",
    "ft0_crate_h8_20_c5": "FT-0 in a crate on a 5 Hz cushion",
}
for _lay in ("FT-1", "FT-0"):
    for _m, _txt in (("studfine", "refined at the studs"), ("studfiner", "refined twice at the studs")):
        _k = f"{_lay.replace('-', '').lower()}_crate_{_m}_h8_20"
        RUN_LABEL[_k] = f"{_lay} in a crate, its feet hard on the floor; mesh {_txt}"
        for _f in (5, 4, 3):
            RUN_LABEL[f"{_k}_c{_f}"] = f"{_lay} in a crate on a {_f} Hz cushion; mesh {_txt}"



def md_fea(data):
    fea = data["fea"]
    L = ["## 4. FEA (CalculiX 2.21)", ""]
    cab = fea.get("cabinet", {})
    if cab:
        L += ["### 4.1 The whole cabinet: on its stand, on the table, in a crate", "",
              "S8R shells for the cabinet's 1.9 mm body and door (density raised so body, door and hardware weigh "
              "Saginaw's 22.7 kg), the back panel as Saginaw makes it (11 ga, 3.04 mm, with 0.88 in bent flanges; "
              "7.7 kg) on its 4 studs, the door on 2 hinges and 2 latches. Every part is a rigid body over its "
              "footprint on the panel (a DIN part: the panel under its rail, over its width) or the door, carrying its "
              "mass and inertia as 8 point masses; ducts, rails, terminals and 1.5 kg of wiring (est.) lumped on the "
              "panel. B32R beams (CalculiX's BOX section, calibrated to 80/20's 30-3030 bending stiffness) for the "
              "stand: its two uprights and two ties (before), plus the table's two front legs, cross-bar, side rails "
              "and stub (after), every member's base fixed to the bench and its joints rigid (4.1b repeats the table "
              "with its joints as springs). Each foot bolt is a pin "
              "between the tab and the upright; each of the table's two M6 joins the cabinet's bottom (12 mm radius) "
              "to the cross-bar. In the crate runs the cabinet is alone, its four feet bolted to the crate's floor.", "",
              "The shock: modal superposition of the first 40 modes (5 % damping) with the missing mass added as a "
              "static residual, each pulse along +-x, +-y and +-z, added to 1 g of gravity. With a cushion, the pulse "
              f"first passes through a rigid mass on a spring of that frequency and {CUSHION['zeta'] * 100:.0f} % "
              "damping (`cushioned()`). "
              + " ".join(f"Behind {f:g} Hz the 2M4 pulses reach the cabinet's feet as "
                         + ", ".join(f"{v:.2f} g ({k})" for k, v in cab.get(f"ft1_crate_studfine_h8_20_c{f:g}", {})
                                     .get("base_peak_g", {}).items())
                         + f"; the spring sags {cushion_spec(f)['sag_mm']:.1f} mm under the cabinet's weight and "
                         f"travels about {cushion_spec(f)['travel_mm']:.0f} mm (the 30 g / 6 ms pulse's "
                         f"{cushion_spec(f)['dv']:.2f} m/s over it, undamped)." for f in (CUSHION["f_hz"], CRATE_HZ))
              + " The crate runs are on the mesh refined at the studs (section 4.6), where the back wall's peak is; "
              "the coarse runs stay in the table because the parts' spectra (4.2-4.5) come from them. The stand and "
              "table runs take the pulse straight into the bench: the machine is not shipped standing, so these are "
              "for information.", "",
              "| Run | Mass (kg) | First modes (Hz) | 1 g: peak von Mises (MPa) | Static capacity at SF 1.5, x / y / z (g) | "
              "Shock: peak von Mises, worst case (MPa) | Largest deflection, 1 g / shock (mm) |",
              "|---|---|---|---|---|---|---|"]
        for tag, r in cab.items():
            g1 = ", ".join(f"{k.lower()} {v['vm_MPa']:.0f}" for k, v in r["gravity"]["stress"].items() if k != "LINK")
            cap = ", ".join(f"{k.lower()} {v['x']['g_at_sf15']:.1f} / {v['y']['g_at_sf15']:.1f} / {v['z']['g_at_sf15']:.1f}"
                            for k, v in r.get("static_1g", {}).items() if k in ("BODY", "PANEL", "DOOR", "TAB", "POST"))
            pk = _cab_peak(r)
            sh = ", ".join(f"{k.lower()} {v[0]:.0f} ({v[2]}, {v[3]}; SF {v[1]:.2f})" for k, v in pk.items())
            dmax = max(c["max_disp_mm"] for c in r["shock"])
            L.append(f"| {RUN_LABEL.get(tag, tag)} | {r['mass_kg']:.1f} | {', '.join(f'{f:.1f}' for f in r['freqs'][:5])} | "
                     f"{g1} | {cap} | {sh} | {r['gravity']['max_disp_mm']:.2f} / {dmax:.1f} |")
        L.append("")
        for tag, r in cab.items():
            if "_c" in tag or "studfine" in tag:      # the same model as its hard run; the refined mesh's in 4.6
                continue
            L += [f"Modes, {RUN_LABEL.get(tag, tag)}: " + "; ".join(
                f"{m['n']}: {m['f_hz']:.1f} Hz (largest motion in the {m['max_at'].lower()}; effective mass x "
                f"{m['eff_mass_kg']['x']:.1f}, y {m['eff_mass_kg']['y']:.1f}, z {m['eff_mass_kg']['z']:.1f} kg)"
                for m in r["modes"][:6]), ""]
        show = [("ft1_drawn_h8_20", ("1g", "mode1", "shock_disp")), ("ft1_table2_h8_20", ("1g", "mode1", "shock_disp")),
                ("ft1_crate_studfine_h8_20", ("shock", "shock_back", "shock_disp")),
                ("ft1_crate_studfine_h8_20_c5", ("shock", "shock_disp")),
                (f"ft1_crate_studfine_h8_20_c{CRATE_HZ:g}", ("shock", "shock_back", "shock_disp", "mode1")),
                (f"ft0_crate_studfine_h8_20_c{CRATE_HZ:g}", ("shock", "shock_disp"))]
        for tag, keys in show:
            r = cab.get(tag)
            if r and r.get("plots"):
                L += [f"{RUN_LABEL.get(tag, tag)}:", ""] + [f"![{tag} {k}](cabinet/{r['plots'][k]})" for k in keys
                                                             if k in r["plots"]] + [""]
        L += md_table_joints(fea)
    din = fea.get("din", {})
    if din:
        L += ["### 4.2 Heavy DIN parts on their rails", "",
              f"A length of rail as S8R shells with 1 mm elements. The rail: {RAIL['note']}. Its slots: "
              f"{RAIL_SLOT['src']}. Its screws: {DIN_SCREW['note']}. The part is rigid, centered between two screws, "
              f"its clip bonded to both flanges' outer edges over {DIN_CLIP_W:.0f} mm (est.) of the rail. The TS35 x 15 "
              "rail (rail A's fix) is the same section 15 mm deep in 1.5 mm steel. Each direction's load is the in-cabinet shock spectrum at the part (from 4.1's crate runs: "
              "'hard' without the cushion, 'cushioned' behind the 5 Hz one; coarse mesh) at the frequency of the local mode that moves it most "
              "in that direction, added to 1 g. 'Base' is the rail's base at the screws' washers, 'away' the rest of "
              "the rail. FT-1's envelopes; FT-0's are within a few percent.", "",
              "| Part, rail, screw pitch | Mass (kg) | Local modes (Hz) | 1 g (MPa, SF) | Cushioned: shock at the part "
              "x, y, z (g) | Cushioned: rail, base / away (MPa, SF) | Cushioned: screw (N) | Hard: shock (g) | Hard: "
              "rail base (MPa, SF) | Deflection 1 g / cushioned shock (mm) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for tag, r in din.items():
            if tag.endswith(("_h2", "_h0.5", "_m6")):          # the convergence runs (4.6a) and M6 (4.2b)
                continue
            c, h_ = r["envs"]["cushioned"], r["envs"]["hard"]
            away = max((v for k, v in c["stress"].items() if k != "base"), key=lambda v: v["vm_MPa"])
            rl = r.get("rail") or RAIL
            L.append(f"| {r['name']}, TS35 x {rl['h']:g} ({rl['t']:g} mm), every {r['pitch']:.0f} mm | {r['mass_kg']:.2f} | "
                     f"{', '.join(f'{f:.0f}' for f in r['freqs'][:3])} | {r['vm_1g_MPa']:.0f} ({r['sf_1g']:.1f}) | "
                     f"{c['a_eq_g']['x']:.1f}, {c['a_eq_g']['y']:.1f}, {c['a_eq_g']['z']:.1f} | "
                     f"{c['stress']['base']['vm_MPa']:.0f} ({c['stress']['base']['sf']:.2f}) / {away['vm_MPa']:.0f} "
                     f"({away['sf']:.2f}) | {max(sv['worst_N'] for sv in c['screws']):.0f} | "
                     f"{h_['a_eq_g']['x']:.0f}, {h_['a_eq_g']['y']:.0f}, {h_['a_eq_g']['z']:.0f} | "
                     f"{h_['stress']['base']['vm_MPa']:.0f} ({h_['stress']['base']['sf']:.2f}) | "
                     f"{r['ref_disp_1g_mm']:.4f} / {c['ref_disp_shock_mm']:.3f} |")
        L.append("")
        for a_, b_ in (("din_sdr_240_24_24_v_control__p100_h1", "din_sdr_240_24_24_v_control__p100_h1_r15x1.5"),
                       ("din_k1_heater_contactor_e_st_p100_h1", "din_k1_heater_contactor_e_st_p50_h1")):
            if a_ in din and b_ in din and din[a_].get("plots") and din[b_].get("plots"):
                L += [f"{din[a_]['name']}, before and after (cushioned; same color scale, 0 to the rail's yield), "
                      "then the same two states' displacement (mm, each on its own color scale):", "",
                      f"![before](local/{din[a_]['plots']['cushioned']}) ![after](local/{din[b_]['plots']['cushioned']})",
                      ""] + _disp_pair(din[a_], din[b_])
        ssr = din.get("din_ssr_zone_1_crydom_d1d20__p100_h1")
        if ssr and ssr.get("plots"):
            L += ["The nearest miss among the passing DIN parts, the SSRs on rail C's original 100 mm screws "
                  f"(SF {ssr['envs']['cushioned']['stress']['base']['sf']:.2f}; 50 mm screws take it higher), stress "
                  "and displacement (mm):", "",
                  f"![SSR](local/{ssr['plots']['cushioned']})"
                  + (f" ![SSR displacement](local/{ssr['plots']['cushioned_disp']})" if ssr['plots'].get('cushioned_disp')
                     else ""), ""]
    if din:
        L += md_din_m6(din)
    side = fea.get("side", {})
    if side:
        L += ["### 4.3 The side-screwed supplies", "",
              f"The supply's side wall ({CASE_WALL['note']}) as S8R shells joined at its edges to the rest of the case "
              f"(rigid, with the supply's mass and inertia); each M4 clamps the wall to the panel over a {M4_CLAMP_R:.0f} "
              "mm radius. No contact, so the case's edge does not bear on the panel and the screws carry the whole "
              f"moment (conservative). Stripping strength of an M4 in the wall: {M4_STRIP:.0f} N (est., see 2). The "
              "LRS-350's shelf: 2 mm 5052 shells, its leg under the supply joined to the case at the 4 bottom holes, its "
              "upright leg clamped with the wall at the 2 side screws and screwed to the panel by 2 more, both legs "
              "0.1 mm off the case (no contact).", "",
              "| Run | Mass (kg) | Screws | Local modes (Hz) | 1 g: wall (MPa, SF) | Cushioned: shock x, y, z (g) | "
              "Cushioned: wall (MPa, SF) | Cushioned: shelf (MPa, SF) | Cushioned: worst screw (N, SF on stripping) | "
              "Hard: wall (MPa, SF) | Deflection at 1 g (mm) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        lab = dict(side_hrp600_h2="HRP-600-24 (FT-1)", side_lrs350_h2="LRS-350-24 (FT-0), before",
                   side_lrs350_h2_shelf="LRS-350-24 (FT-0), on the shelf")
        for tag, r in side.items():
            c, h_ = r["envs"]["cushioned"], r["envs"]["hard"]
            sh = f"{c['angle']['vm_MPa']:.0f} ({c['angle']['sf']:.1f})" if "angle" in c else "-"
            L.append(f"| {lab.get(tag, tag)} | {r['mass_kg']:.2f} | {len(r['holes'])} side" + (" + 4 bottom + 2 panel"
                     if "angle" in c else "") + f" | {', '.join(f'{f:.0f}' for f in r['freqs'][:3])} | "
                     f"{r['vm_1g_MPa']:.0f} ({r['sf_1g']:.1f}) | {c['a_eq_g']['x']:.1f}, {c['a_eq_g']['y']:.1f}, "
                     f"{c['a_eq_g']['z']:.1f} | {c['worst']['vm_MPa']:.0f} ({c['worst']['sf']:.2f}) | {sh} | "
                     f"{max(c['screws_worst_N']):.0f} ({c['sf_strip']:.0f}) | {h_['worst']['vm_MPa']:.0f} "
                     f"({h_['worst']['sf']:.2f}) | {r['ref_disp_1g_mm']:.4f} |")
        L.append("")
        if "side_lrs350_h2" in side and "side_lrs350_h2_shelf" in side:
            a_, b_ = side["side_lrs350_h2"], side["side_lrs350_h2_shelf"]
            if a_.get("plots") and b_.get("plots"):
                L += ["LRS-350-24, before and after (cushioned; same color scale), then the same two states' "
                      "displacement (mm, each on its own color scale):", "",
                      f"![before](local/{a_['plots']['cushioned']}) ![after](local/{b_['plots']['cushioned']})", ""
                      ] + _disp_pair(a_, b_)
    fan = fea.get("fan")
    if fan:
        L += ["### 4.4 The fan on its bracket", "",
              f"fan.py's bracket as S8R shells (2.5 mm elements), the fan and guard ({fan['mass_kg']:.3f} kg) rigid on "
              f"the plate's four corner screws, the feet screwed to a rigid wall at two screws a foot (est.). First "
              f"modes **{', '.join(f'{f:.0f}' for f in fan['freqs'][:3])} Hz**, against the fan's "
              f"{fan['speeds_hz']['fan']:.1f} Hz and the pump's {fan['speeds_hz']['pump']:.2f} Hz. Worst stress "
              f"{fan['worst']['vm_MPa']:.0f} MPa (the shock along {fan['worst']['axis']} at the bracket's "
              f"{fan['worst']['f_hz']:.0f} Hz mode, {fan['worst']['a_g']:.0f} g, hard-mounted): SF {fan['worst']['sf']:.1f} on "
              "5052-H32's 193 MPa.", ""]
    stk = fea.get("stack")
    if stk:
        L += ["### 4.5 The stack light on its plate", "",
              f"ft_electrical.stack()'s 3 mm 6061 plate (85 x 50) as S8R shells on the back-right post's 30 x 30 top "
              f"(bonded there, the M6 clamping it), the light ({stk['mass_kg']:.2f} kg, {stk['height_mm']:.0f} mm "
              f"tall) rigid over its 40 mm base, 45 mm out. First modes **{', '.join(f'{f:.0f}' for f in stk['freqs'][:2])} "
              f"Hz**. At 1 g, {stk['vm_1g_MPa']:.1f} MPa. Hard-mounted 2M4 (the machine shipped on its frame), along "
              f"{stk['worst']['case']} at its {stk['worst']['f_hz']:.0f} Hz mode ({stk['worst']['a_g']:.0f} g): "
              f"{stk['worst']['vm_MPa']:.0f} MPa, SF {stk['worst']['sf']:.1f} on 6061-T6's 276 MPa; the light's top "
              f"moves {stk['worst']['light_disp_mm']:.2f} mm.", ""]
        if stk.get("plots"):
            L += [f"![stack light, hard-mounted]({'local/' + stk['plots']['hard']})"
                  + (f" ![its displacement](local/{stk['plots']['hard_disp']})" if stk["plots"].get("hard_disp")
                     else ""), ""]
    cv = [din.get(f"din_sdr_240_24_24_v_control__p100_h{h_:g}") for h_ in (2.0, 1.0, 0.5)]
    if all(cv):
        L += ["### 4.6 Mesh convergence", "",
              "#### 4.6a The local models (the worst case: the SDR-240 on TS35 x 7.5, screws every 100 mm)", "",
              "| Element size (mm) | Nodes | First mode (Hz) | 1 g (MPa) | Cushioned: rail base (MPa, SF) | "
              "Cushioned: away from the base (MPa, SF) |", "|---|---|---|---|---|---|"]
        for r in cv:
            c = r["envs"]["cushioned"]
            away = max((v for k, v in c["stress"].items() if k != "base"), key=lambda v: v["vm_MPa"])
            L.append(f"| {r['h']:g} | {r['nodes']} | {r['freqs'][0]:.1f} | {r['vm_1g_MPa']:.1f} | "
                     f"{c['stress']['base']['vm_MPa']:.0f} ({c['stress']['base']['sf']:.2f}) | {away['vm_MPa']:.0f} "
                     f"({away['sf']:.2f}) |")
        b1, b05 = cv[1]["envs"]["cushioned"]["stress"]["base"]["vm_MPa"], cv[2]["envs"]["cushioned"]["stress"]["base"]["vm_MPa"]
        a1 = max(v["vm_MPa"] for k, v in cv[1]["envs"]["cushioned"]["stress"].items() if k != "base")
        a05 = max(v["vm_MPa"] for k, v in cv[2]["envs"]["cushioned"]["stress"].items() if k != "base")
        L += ["", f"Halving the elements from 1 mm to 0.5 mm moves the governing peak (the rail's base at a screw's "
              f"washer) by {abs(b05 - b1) / b1 * 100:.1f} % and the first mode by "
              f"{abs(cv[2]['freqs'][0] - cv[1]['freqs'][0]) / cv[1]['freqs'][0] * 100:.1f} %, so the 1 mm results stand. "
              f"The peak away from the base (at the clip's edge) rises {abs(a05 - a1) / a1 * 100:.0f} %: no verdict "
              "rests on it (the lowest such SF after the fixes is 4.1).", ""]
    L += md_stud_convergence(cab)
    return L


STUD_MESHES = (("coarse: 20 mm body, lines 8 mm apart at the stud", "ft1_crate_h8_20"),
               ("refined: lines 3.5-8 mm apart out to 35 mm from each stud", "ft1_crate_studfine_h8_20"),
               ("refined twice: every gap halved, 1.75-4 mm", "ft1_crate_studfiner_h8_20"))


def _din_sf(din, key, env="cushioned"):
    """A DIN run's lowest SF in an envelope (nan if the run is missing)."""
    r = din.get(key)
    return min(v["sf"] for v in r["envs"][env]["stress"].values()) if r else float("nan")


DIN_M6_PAIRS = (("SDR-240-24 on rail A, TS35 x 15, 100 mm (the fix)", "din_sdr_240_24_24_v_control__p100_h1_r15x1.5"),
                ("K1, K2 on rail C, 50 mm (the fix)", "din_k1_heater_contactor_e_st_p50_h1"),
                ("SSRs on rail C, 50 mm", "din_ssr_zone_1_crydom_d1d20__p50_h1"),
                ("HDR-150-15, 100 mm", "din_hdr_150_15_the_head_s_15_p100_h1"),
                ("G9SE safety relay, 100 mm", "din_safety_relay_box_omron_g_p100_h1"),
                ("Pi node, 100 mm", "din_pi_node_raspberry_pi_5_m_p100_h1"),
                ("SDR-240-24 on TS35 x 7.5, 100 mm (before)", "din_sdr_240_24_24_v_control__p100_h1"),
                ("K1, K2 on TS35 x 7.5, 100 mm (before)", "din_k1_heater_contactor_e_st_p100_h1"),
                ("SSRs on TS35 x 7.5, 100 mm (before)", "din_ssr_zone_1_crydom_d1d20__p100_h1"))


def _band_txt(f):
    return "".join(f" (the {k}'s band)" for k in _band(f))


def md_din_m6(din):
    """Section 4.2b: each DIN part's rail on M4 (checked) and M6 (specified) screws."""
    rows = [(lbl, din[k], din[k + "_m6"]) for lbl, k in DIN_M6_PAIRS if k in din and k + "_m6" in din]
    if not rows:
        return []
    L = ["#### 4.2b The rail screws: M4 (checked above) and M6 (the parts list's)", "",
         f"The same models on {DIN_SCREW_M6['note']}: each washer clamps the rail's base over a 12 mm circle less "
         "the slot. Cushioned envelope.", "",
         "| Part, rail, screws | M4: first mode (Hz) | M4: rail base (MPa, SF) | M6: first mode (Hz) | "
         "M6: rail base (MPa, SF) | M6: worst screw (N) |", "|---|---|---|---|---|---|"]
    for lbl, a, b in rows:
        ea, eb = a["envs"]["cushioned"], b["envs"]["cushioned"]
        L.append(f"| {lbl} | {a['freqs'][0]:.1f}{_band_txt(a['freqs'][0])} | "
                 f"{ea['stress']['base']['vm_MPa']:.0f} ({ea['stress']['base']['sf']:.2f}) | "
                 f"{b['freqs'][0]:.1f}{_band_txt(b['freqs'][0])} | "
                 f"{eb['stress']['base']['vm_MPa']:.0f} ({eb['stress']['base']['sf']:.2f}) | "
                 f"{max(sv['worst_N'] for sv in eb['screws']):.0f} |")
    return L + [""]


def _disp_pair(a, b, env="cushioned"):
    """Before and after displacement plots of a local model, if both were drawn."""
    da, db = (a.get("plots") or {}).get(env + "_disp"), (b.get("plots") or {}).get(env + "_disp")
    return [f"![before, displacement](local/{da}) ![after, displacement](local/{db})", ""] if da and db else []


def md_stud_convergence(cab):
    """The enclosure's own peak (its back wall at a panel stud, behind each cushion) on three meshes."""
    runs = [(lbl, k) for lbl, k in STUD_MESHES if k in cab]
    if len(runs) < 2:
        return []
    fs = (0.0, CUSHION["f_hz"], CRATE_HZ)

    def body(k, f):
        r = cab.get(k + (f"_c{f:g}" if f else ""))
        return _cab_peak(r).get("BODY") if r else None

    L = ["#### 4.6b The panel studs (the enclosure's own verdict)", "",
         "The enclosure's peak is in its back wall at the edge of a panel stud (each stud ties the back wall and the "
         "panel as one rigid disc 8.5 mm in radius, est.), so its mesh there was refined twice, the rest of the "
         "cabinet left as it was. FT-1 in its crate:", "",
         "| Mesh | Nodes | First mode (Hz) | " + " | ".join(
             "Hard: body peak (MPa, SF)" if not f else f"Behind {f:g} Hz: body peak (MPa, SF)" for f in fs) + " |",
         "|---|---|---|" + "---|" * len(fs)]
    for lbl, k in runs:
        r = cab[k]
        cells = []
        for f in fs:
            b = body(k, f)
            cells.append(f"{b[0]:.0f} ({b[1]:.2f})" if b else "-")
        L.append(f"| {lbl} | {r['run']['nodes']} | {r['freqs'][0]:.2f} | " + " | ".join(cells) + " |")
    L.append("")
    if len(runs) == 3:
        def sweep(m, f):
            v = [_cab_peak(cab[k + (f"_c{f:g}" if f else "")])[m] for _, k in runs]
            return ", ".join(f"{x[0]:.0f}" for x in v) + " MPa (SF " + ", ".join(f"{x[1]:.2f}" for x in v) + ")"

        b5 = [body(k, CUSHION["f_hz"])[0] for _, k in runs]
        L += [f"Behind {CUSHION['f_hz']:g} Hz the body's peak goes {sweep('BODY', CUSHION['f_hz'])} on the three "
              f"meshes, and behind {CRATE_HZ:g} Hz {sweep('BODY', CRATE_HZ)}. It sits on the edge of the stud's rigid "
              f"disc, whose outline on the mesh changes with each refinement, so it jumps about "
              f"({(b5[1] - b5[0]) / b5[0] * 100:+.0f} %, then {(b5[2] - b5[1]) / b5[1] * 100:+.0f} %) instead of "
              "settling. The verdict takes the highest of the three. Behind "
              f"{CRATE_HZ:g} Hz every mesh passes; behind {CUSHION['f_hz']:g} Hz one fails, which is why the crate's "
              f"spec is {CRATE_HZ:g} Hz.", "",
              "The finest mesh also refines the foot tabs (their bolts sit 16 mm from the studs' columns), and their "
              f"peak, at a bolt, rises: {sweep('TAB', CUSHION['f_hz'])} behind {CUSHION['f_hz']:g} Hz, "
              f"{sweep('TAB', CRATE_HZ)} behind {CRATE_HZ:g} Hz. The model clamps a disc at each bolt, a sharper "
              "corner than a washer, so this peak keeps rising as the mesh is refined; it passes on every mesh here.",
              ""]
    f0, f1 = cab[runs[0][1]]["freqs"][:5], cab[runs[-1][1]]["freqs"][:5]
    dfm = max(abs(b - a) / a for a, b in zip(f0, f1)) * 100
    L += ["The parts' spectra (4.2-4.5) come from the coarse mesh: refining at the studs moves the first five "
          f"modes by {dfm:.1f} % at most, and the spectra rest on the modes.", ""]
    return L


def md_pr266():
    """What section 4 says about the full machine's boxes (PR 266), which share these parts (no new FEA)."""
    return ["## 5. The full machine's boxes (PR 266): what carries over", "",
            "PR 266's power box PB1 (a 16 x 12 x 6 in steel NEMA 12 box on the tray, beside the rack; its `electrical.md` "
            "section 1) holds several of these parts on DIN rails on a vertical back panel: the SDR-240-24 and SDR-240-48, "
            "K1 and K2 (WEG CWBS12, as here), KM0-KM2 (WEG CWB9), the LRS-350-24 and the SSR. Its inside isn't drawn yet, "
            "so this is a transfer of section 4's local models, not an FEA of PB1. The transfer holds for the same part on "
            "the same rail and screws, if the machine ships in a crate cushioned like the cabinet's (the parts here were "
            "checked behind a 5 Hz cushion, where they saw 3.2-3.7 g; the cabinet's crate is 4 Hz or softer):", "",
            "- **SDR-240-24 and SDR-240-48** (Mean Well's one SDR-240 sheet gives both 1.03 kg): on TS35 x 7.5 screwed every "
            "100 mm (or 50 mm), the rail yields at its screws as rail A's did here (SF 0.73, 0.85). TS35 x 15 fixes it "
            "(SF 2.23), but in a 6 in deep box it stands the supply about 135 mm off the back panel: check the door "
            "clears it before choosing it.",
            "- **K1, K2**: screw their rail every 50 mm (SF 1.67, 72 Hz). **KM0-KM2** share K1's 45 mm frame; K1's "
            "result covers them if WEG gives them no more than K1's 0.545 kg.",
            "- **LRS-350-24**: don't hang it by one side's row of 2 M4. Screw it flat to the panel by its 4 bottom M4 "
            "(30 mm out from the panel, which a 6 in box suits), or use this report's shelf.",
            "- **The 4U drawer's** rails lie flat on its floor, so its parts stand on their clips: 1 g loads them along "
            "the clip, not as a moment. Transport is another matter: a horizontal shock does load them as moments, and "
            "that needs the drawer's own model (not done here).", ""]


def load():
    return json.loads(JSON.read_text()) if JSON.exists() else {}


def save(data):
    OUT.mkdir(parents=True, exist_ok=True)
    JSON.write_text(json.dumps(data, indent=1))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "inventory"
    if cmd == "inventory":
        inventory()
    elif cmd == "screen":
        screen()
    elif cmd == "md":
        write_md()
    elif cmd == "fea":
        fea(tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("cab", "joints", "din", "side", "fan", "stack",
                                                                     "conv"))
    elif cmd == "verdict":
        build_verdict()
        write_md()
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
