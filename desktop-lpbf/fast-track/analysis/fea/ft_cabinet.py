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
  (FEA steps are added below the inventory once it is committed.)

World frame as ft_model (mm): +x the recoat direction (the cabinet's door faces +x), +y to the back, +z up. The back
panel's front face is at x = 451.7; the DIN rails' tops (where a device's clip seats) at x = 459.2.

Run:  /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/fea/ft_cabinet.py inventory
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
MATS = ["BODY", "DOOR", "PANEL", "TAB", "POST", "TIE"]          # .frd material numbers 1..6, in this order
MAT_YIELD = dict(BODY=YIELD["steel"], DOOR=YIELD["steel"], PANEL=YIELD["steel"], TAB=YIELD["steel"],
                 POST=YIELD["al6105"], TIE=YIELD["al6105"])
CAB = dict(x=437.0, y0=-180.0, z0=140.0, W=609.6, H=609.6, D=203.2, t=1.9, lip=19.0, lap=6.0, tp=2.7, pz=12.0,
           studs=((60.3, 60.3), (549.3, 60.3), (60.3, 549.3), (549.3, 549.3)), hinge_v=(110.0, 499.6),
           latch_v=(150.0, 459.6), foot_u=(76.2, 533.4), foot=(38.0, 22.0, 2.7), foot_hole=13.0)
STAND = dict(x=422.0, ys=(-103.8, 353.4), z0=-272.6 + 6.0, ztop=140.0 + 609.6 + 30.0, ties=(180.0, 709.6))
RAILS_Z = dict(A=606.0, B=445.0, C=298.0, D=212.0)


def cabinet_model(layout="FT-1", h_panel=8.0, h_body=20.0, variant="drawn", inv=None):
    """The model. variant: 'drawn' (as the CAD has it) or a fix (see FIXES)."""
    inv = inv or load()["inventory"]["layouts"][layout]
    md = CS.Model()
    for nm in MATS:
        md.materials[nm] = AL_POST if nm in ("POST", "TIE") else STEEL
    c = CAB
    x0, y0, z0 = c["x"], c["y0"], c["z0"]
    th = c["t"] / 2
    xb = x0 + th                                   # back wall mid-surface
    xf = x0 + c["D"] - th                          # the lip's plane (the body's front edge)
    yl, yr = y0 + th, y0 + c["W"] - th
    zb, zt = z0 + th, z0 + c["H"] - th
    xp = x0 + c["pz"] + c["tp"] / 2                # back panel mid-surface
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
    Y = CS.grid(yl, yr, ky, h_body, merge=3.0)
    Z = CS.grid(zb, zt, kz, h_body, merge=3.0)
    Xs = CS.grid(xb, xf, [xf - 25.0], h_body, merge=3.0)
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
    # ---- stand ----
    s_ = STAND
    zst = CS.grid(s_["z0"], s_["ztop"], [z for _, z in feet] + list(s_["ties"]), 25.0, merge=4.0)
    post_nodes = {}
    for yp in s_["ys"]:
        st = md.beam("POST", zst, (s_["x"], yp, 0.0), (0, 0, 1), ("BOX", (30, 30, 1.63, 1.63, 1.63, 1.63)),
                     (1, 0, 0), "POST")
        post_nodes[yp] = st
        md.fixed[st[zst[0]]] = (1, 6)
    for zt_ in s_["ties"]:
        yst = CS.grid(s_["ys"][0], s_["ys"][1], [], 25.0)
        md.beam("TIE", yst, (s_["x"], 0.0, zt_), (0, 1, 0), ("BOX", (30, 30, 1.63, 1.63, 1.63, 1.63)), (1, 0, 0),
                "TIE")
    # ---- joints ----
    body = md.shell_nodes(["BACK", "FEET"])
    for fy, fz in feet:
        tab = md.pick(md.shell_nodes(["FEET"]), lambda X: (X[:, 1] - fy) ** 2 + (X[:, 2] - fz) ** 2 <= 9.5 ** 2)
        pn = post_nodes[min(s_["ys"], key=lambda v: abs(v - fy))][min(zst, key=lambda v: abs(v - fz))]
        md.rigid_body(f"foot bolt y {fy:.0f} z {fz:.0f}", list(tab) + [pn], (s_["x"], fy, fz))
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
    return md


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
         "found (the note says how it was estimated).", ""]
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
    MD.write_text("\n".join(L) + "\n")
    print(f"wrote {MD}")


def md_verdict(data):
    return []


def md_fea(data):
    return []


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
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
