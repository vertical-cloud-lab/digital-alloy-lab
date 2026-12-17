"""Options, placement in FT-1 and renders for the scan controller enclosure (issue 551). Run it through
scan_enclosure.py (options | place | render | video).

Placement frame: FT-1's world mm (ft_model / ft_electrical): origin at the powder plane's center, +x the recoat
direction, +y toward the back, +z up; the bench top is z = -272.6. The candidate positions and the box's axes at each
come from the fields sub-agent's ../sim/fields/out/placement.json.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import pathlib
import sys
import time

import cadquery as cq
import numpy as np

import scan_enclosure as E
from vendor.electronics import geom as G

V = cq.Vector
OUT, IMG = E.OUT, E.IMG
VID = IMG / "video"
FIELDS = E.SC / "sim" / "fields"
NEAR = E.SCRATCH / "near"
FT_CAD = E.FT / "cad"

# --------------------------------------------------------------------------------------------------------------------
# The other two options, at concept level
# --------------------------------------------------------------------------------------------------------------------
DIN = dict(model="CamdenBoss CNMB/12 class DIN-rail modular housing, 12 modules", L=212.1, H=90.0, D=58.0,
           front_w=45.0, shoulder_z=44.0, pcb_max=(208.0, 86.5),
           basis="CamdenBoss CNMB series data (12-module size: 212.1 x 90 x 58, horizontal PCB 208 x 86.5), read "
                 "2026-12-17 from search results; est. where not stated")
PRN = dict(wall=3.0, floor=3.0, lid=3.0, inside=(179.0, 112.0, 51.0), r=4.0)


def option_din():
    """(b) Plastic DIN-rail housing with a tin-plated steel can over the logic. Frame: x along the rail, y across
    it, z out of the panel (the rail at z < 0). The 166 x 100 board does not fit (shown as a red outline); the board
    would be redesigned to 208 x 86.5."""
    L, H, D = DIN["L"], DIN["H"], DIN["D"]
    sz, fw = DIN["shoulder_z"], DIN["front_w"]
    base = G.rbox(-L / 2, L / 2, -H / 2, H / 2, 0.0, sz, r=2.0)
    front = G.rbox(-L / 2, L / 2, -fw / 2, fw / 2, sz - 1.0, D, r=2.0)
    shell = base.fuse(front).clean()
    inner = G.box(-L / 2 + 2, L / 2 - 2, -H / 2 + 2, H / 2 - 2, 2.0, sz - 2.0).fuse(
        G.box(-L / 2 + 2, L / 2 - 2, -fw / 2 + 2, fw / 2 - 2, sz - 3.0, D - 2.0))
    shell = shell.cut(inner)
    rail = G.box(-L / 2 - 40, L / 2 + 40, -17.5, 17.5, -7.5, -6.5).fuse(
        G.box(-L / 2 - 40, L / 2 + 40, -17.5, -13.5, -7.5, 0.0)).fuse(G.box(-L / 2 - 40, L / 2 + 40, 13.5, 17.5, -7.5,
                                                                            0.0))
    board = G.box(-104.0, 104.0, -43.25, 43.25, 8.0, 9.6)
    can = G.box(-70.0, 40.0, -36.0, 30.0, 9.6, 24.6).cut(G.box(-69.75, 39.75, -35.75, 29.75, 9.0, 24.35))
    oldb = G.box(-83.0, 83.0, -50.0, 50.0, 9.7, 10.2).cut(G.box(-82.0, 82.0, -49.0, 49.0, 9, 11))
    terms = G.comp([G.box(x - 9, x + 9, sy * 36.0 - 4.5, sy * 36.0 + 4.5, sz, sz + 9.0)
                    for x in (-80.0, -50.0, 50.0, 80.0) for sy in (-1, 1)])
    dsub = G.box(-26.5, 26.5, -6.3, 6.3, D, D + 1.0).fuse(G.box(-19.5, 19.5, -4.0, 4.0, D + 1.0, D + 7.0))
    C = G.COLORS
    return {"DIN housing (PC/ABS, gray)": (shell, "#9ea4aa", 0.35), "DIN rail TS35": (rail, C["din"], 1.0),
            "redesigned board 208 x 86.5": (board, C["pcb"], 1.0),
            "tinplate shield can 0.25 mm": (can, "#d8dade", 1.0),
            "today's 166 x 100 board (does not fit)": (oldb, "#d22b2b", 1.0),
            "pluggable terminals on the shoulders": (terms, C["term_green"], 1.0),
            "DB-25 on the front (cable tail)": (dsub, C["steel"], 1.0)}


def option_print():
    """(c) Conductive 3D-printed box: the 1590D's inside (so the same board), 3 mm walls, heat-set inserts, the same
    openings; carbon-filled PLA (near black)."""
    a, b, h = PRN["inside"]
    t, r = PRN["wall"], PRN["r"]
    L, W = a + 2 * t, b + 2 * t
    body = G.rbox(-L / 2, L / 2, -W / 2, W / 2, 0.0, PRN["floor"] + h, r=r).cut(
        G.rbox(-a / 2, a / 2, -b / 2, b / 2, PRN["floor"], PRN["floor"] + h + 1, r=1.0))
    posts = G.comp([G.cyl(4.0, (sx * (a / 2 - 4.0), sy * (b / 2 - 4.0), PRN["floor"]), "z", h)
                    for sx in (-1, 1) for sy in (-1, 1)])
    body = body.fuse(posts).clean()
    yf = -W / 2
    cs = [E.d_cut(41.0, 11.0, 8.0, yf - 1, -46.0, 18.35)]
    for x, w in ((16.0, 18.6), (45.5, 22.4), (67.5, 14.2)):
        cs.append(G.box(x - w / 2, x + w / 2, yf - 1, yf + 5, 11.5, 22.5))
    cs.append(G.box(L / 2 - 5, L / 2 + 1, 23.4, 35.4, 9.8, 18.8))
    body = body.cut(G.comp(cs))
    lid = G.rbox(-L / 2, L / 2, -W / 2, W / 2, PRN["floor"] + h, PRN["floor"] + h + PRN["lid"], r=r)
    inserts = G.comp([G.cyl(2.0, (sx * (a / 2 - 4.0), sy * (b / 2 - 4.0), PRN["floor"] + h - 5.7), "z", 5.7)
                      for sx in (-1, 1) for sy in (-1, 1)])
    return {"printed body (conductive PLA, 3 mm)": (body, "#2e3033", 1.0),
            "printed lid": (lid.translate(V(0, 0, 0)), "#3a3d41", 1.0),
            "brass heat-set inserts M3": (inserts, G.COLORS["brass"], 1.0)}


# --------------------------------------------------------------------------------------------------------------------
# Shielding numbers: the fields sub-agent's model, plus the hood variants of the chosen box
# --------------------------------------------------------------------------------------------------------------------
def fields_module():
    spec = importlib.util.spec_from_file_location("fields_shielding", FIELDS / "shielding.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def hood_variants(F):
    """The 1590D as built here: the plug cutouts sit under the hood, whose only openings are the 24 V nylon gland
    and its rear seam; the EMC glands close on the cable shields. Same model and inputs as the fields sub-agent's
    (model); the openings are this design's."""
    base = [("DB-25 shell, flange held at its two jack screws (spot-faced wall)", 0.039, 0.024, 1),
            ("micro-USB cutout 12 x 9 with the plug in it", 0.012, 0.009, 1),
            ("24 V nylon M16 gland hole in the hood (16.3 mm)", 0.0163, 0.0163, 1),
            ("hood rear seam on a conductive gasket", 0.010, 0.0, 1)]
    return {
        "al_hood_gasket": dict(label="1a + hood: 1590D, hood with EMC glands, conductive gasket in the lid",
                               wall="al_diecast", a=0.069,
                               openings=base + [("lid seam with a conductive gasket", 0.010, 0.0, 1)]),
        "al_hood_screws": dict(label="1a + hood: 1590D, hood with EMC glands, lid on its 6 screws (no gasket)",
                               wall="al_diecast", a=0.069,
                               openings=base + [("lid seam between screws (89 mm)", 0.089, 0.0, 1)]),
    }


SE_SHOW = ["60 Hz (mains)", "20 kHz (PWM, SSR edges)", "100 kHz (SMPS)", "2 MHz (XY2-100 clock)", "30 MHz", "300 MHz"]


def cmd_options():
    sj = json.load(open(FIELDS / "out" / "shielding.json"))
    F = fields_module()
    hv = {}
    for k, opt in hood_variants(F).items():
        se = {}
        for lab, f in F.FREQS.items():
            se[lab] = {}
            for fld in ("H", "E", "plane"):
                wall, tot = F.option_se(opt, f, fld)
                se[lab][fld] = dict(wall_dB=round(wall, 1), with_openings_dB=round(tot, 1))
        hv[k] = dict(label=opt["label"], openings=[dict(name=n, L_mm=L * 1e3, D_mm=D * 1e3, count=c)
                                                   for n, L, D, c in opt["openings"]], se=se)

    def pick(o):
        return {lab: {fld: o["se"][lab][fld]["with_openings_dB"] for fld in ("H", "E", "plane")} for lab in SE_SHOW}

    so = sj["options"]
    rows = dict(
        a=dict(name="(a) Die-cast aluminum box: Hammond 1590D + connector hood (chosen)",
               fit="the 166 x 100 board fits, with an R6 notch for the front-middle boss; 27.4 mm over the tallest "
                   "part (model)",
               shielding_dB_model=dict(as_built_with_hood_and_lid_gasket=pick(hv["al_hood_gasket"]),
                                       as_built_lid_on_screws=pick(hv["al_hood_screws"]),
                                       fields_agent_open_cutouts_gasketed=pick(so["metal_al"])),
               grounding="the box is chassis: M5 stud + 4 mm2 to PE, floor screws to the panel; DB-25 shell to the "
                         "wall through its jack posts; cable shields 360 degrees in the EMC glands on the hood",
               cost="box $27.07 (quoted: Newark's price on findchips.com, 2026-12-17 09:34 UTC); all the enclosure's "
                    "parts $97.93 (out/enclosure_bom.csv: $77.44 quoted, $20.49 est.), shop time not priced",
               lead_time="stock item at distributors (est. 2-5 days shipped); hood bent in-house (est. 1.5 h)",
               machining="CNC or drill and file: D cutout + spot-face, 3 rectangular cutouts, USB slot, 8 holes, "
                         "3 tapped M3 (est. 2-3 h by hand, under 1 h on a CNC mill)",
               thermal="board -> 4 brass standoffs -> 2.5 mm aluminum floor -> bench or back panel; 793 cm2 of "
                       "outside surface (model)"),
        b=dict(name="(b) Plastic DIN-rail housing + tinplate shield can",
               fit="does not fit: the 12-module housing takes a 208 x 86.5 board (CamdenBoss data); ours is 166 x 100 "
                   "and would be redrawn long and narrow",
               shielding_dB_model=dict(can_over_logic=pick(so["plastic_can"])),
               grounding="the can is the logic ground, the DIN clip is plastic: the box can't bond to PE; cable "
                         "shields need a separate clamp bar",
               cost="housing ~$20-40, can ~$10-30 (est.), plus a board redesign",
               lead_time="housing stock (est.); board redesign 1-2 weeks (est.)",
               machining="terminal windows cut in plastic; the can soldered to the board",
               thermal="PC/ABS (k ~0.2 W/m K, published typical): the board heats the air inside the cabinet"),
        c=dict(name="(c) Conductive 3D-printed box (same inside as the 1590D)",
               fit="fits (designed around the board); 185 x 118 x 57 outside (model)",
               shielding_dB_model={k: pick(so[k]) for k in ("print_protopasta", "print_graphene", "print_electrifi")},
               conductivity=sj.get("filament_numbers", {}),
               grounding="poor: carbon-black PLA ~30 ohm cm (published), so a stud or insert makes a contact of "
                         "tens to hundreds of ohms (est.); Electrifi better but hard to print and not in stock",
               cost="filament ~$15-25 for conductive PLA, ~$150+ for Electrifi (est.)",
               lead_time="a 10-14 h print (est.)",
               machining="none: printed with the openings; brass heat-set inserts",
               thermal="PLA softens near 55-60 C (published Tg); k ~0.2-0.5 W/m K (est.)"),
    )
    out = dict(what="Enclosure options for the FT-1 scan controller (issue 551): fit, shielding (fields sub-agent's "
                    "model, plus this design's hood variants computed with the same functions), grounding, cost, "
                    "lead time, machining, thermal path. Labels: model, published, est.",
               chosen="a", rows=rows, hood_variants=hv,
               din=DIN, printed=PRN)
    json.dump(out, open(OUT / "options.json", "w"), indent=1)
    # concept models of the other two options
    for key, parts in (("din", option_din()), ("printed", option_print())):
        E.export_step_stl({k: (s, c) for k, (s, c, _) in parts.items()}, f"option-{key}-concept")
    print("wrote out/options.json and the option STEP/STL")
    for k in ("al_hood_gasket", "al_hood_screws"):
        print(k, {lab: hv[k]["se"][lab]["plane"]["with_openings_dB"] for lab in SE_SHOW})


# --------------------------------------------------------------------------------------------------------------------
# Placement in FT-1
# --------------------------------------------------------------------------------------------------------------------
AX = {"world +x": (1, 0, 0), "world -x": (-1, 0, 0), "world +y": (0, 1, 0), "world -y": (0, -1, 0),
      "world +z": (0, 0, 1), "world -z": (0, 0, -1)}
REMOVED = ("PC with the RTC4", "XY2-100 plug at the RTC4", "Laser control plug at the RTC4", "PC mains plug",
           "Mains cord to the PC", "Ethernet plug at the PC", "Ethernet, the PC to the Pi")
REROUTED_BOX = ("XY2-100 cable", "Laser control cable")
REROUTED_PI = ("PicoScope USB 3.0 cable", "X-VSR20A M8 cable: X-USBDC to the PC")


def positions():
    pj = json.load(open(FIELDS / "out" / "placement.json"))
    out = {}
    for k, v in pj["positions"].items():
        ax = v.get("box_axes_in_world", {})
        key = lambda t: " ".join(str(t).split()[:2])                       # noqa: E731  "world +z (lid up)"
        xd, nd = AX.get(key(ax.get("box +x", ""))), AX.get(key(ax.get("box +z (lid)", "")))
        c = v["center_world_mm"]
        if xd is None or nd is None:
            out[k] = dict(label=v["label"], rank=v.get("rank"), placed=False, note=ax.get("note", ""))
            continue
        org = tuple(c[i] - 28.0 * nd[i] for i in range(3))
        out[k] = dict(label=v["label"], rank=v.get("rank"), placed=True, origin=org, xdir=xd, normal=nd,
                      mount=v.get("mount", ""), connector_side=v.get("connector_side_faces", ""))
    return out, pj


def place_shape(s, pos):
    return G.place(s, pos["origin"], pos["xdir"], pos["normal"])


def to_world(pos, pt):
    x, y, z = pt
    xd, nd = V(*pos["xdir"]), V(*pos["normal"])
    yd = nd.cross(xd)
    o = V(*pos["origin"])
    w = o + xd * x + yd * y + nd * z
    return (w.x, w.y, w.z)


def envelope(p, op):
    """Simplified solids (box frame) for the clash check: the closed box, the hood, the glands, the mated plugs, and
    the zones a person needs to pull each plug (30 mm, as ft_electrical) and to bend each cable (7.5 x OD shielded)."""
    W, L = E.HB["W"], E.HB["L"]
    yf = -W / 2
    hx0, hx1 = E.hood_span(op)
    d = op["J2"]
    solids = {
        "box": E.rrect(L, W, E.HB["r_out"], 0.0, E.HB["H"] + 2.4),
        "hood": G.box(hx0, hx1, yf - E.HOOD["depth"], yf, E.HOOD["z0"], E.HOOD["z1"] + E.HOOD["tab"]),
        "glands": G.comp([G.cyl(11.0, (op[r]["x"], yf - E.HOOD["depth"], E.HOOD["gland_z"]), "-y", 23.5)
                          for r in ("J3", "J4", "J1")]),
        "ground stud and lug": G.box(E.STUD["x"] - 24.0, E.STUD["x"] + 5.0, yf - 8.0, yf, E.STUD["z"] - 5.0,
                                     E.STUD["z"] + 5.0),
        "DB-25 plug + metal backshell (55 x 17 x 60, est.)": G.box(d["x"] - 27.5, d["x"] + 27.5, yf - 60.0, yf,
                                                                   d["z"] - 8.5, d["z"] + 8.5),
        "USB plug (11 x 8 x 25, est.)": G.box(L / 2, L / 2 + 25.0, op["USB"]["y"] - 5.5, op["USB"]["y"] + 5.5,
                                              op["USB"]["z"] - 4.0, op["USB"]["z"] + 4.0),
    }
    zones = {
        "DB-25 pull zone (30 mm)": G.box(d["x"] - 27.5, d["x"] + 27.5, yf - 90.0, yf - 60.0, d["z"] - 8.5,
                                         d["z"] + 8.5),
        "gland pull zones (30 mm)": G.comp([G.cyl(8.0, (op[r]["x"], yf - E.HOOD["depth"] - 23.5, E.HOOD["gland_z"]),
                                                  "-y", 30.0) for r in ("J3", "J4", "J1")]),
        "USB pull zone (30 mm)": G.box(L / 2 + 25.0, L / 2 + 55.0, op["USB"]["y"] - 5.5, op["USB"]["y"] + 5.5,
                                       op["USB"]["z"] - 4.0, op["USB"]["z"] + 4.0),
        "XY2-100 cable bend (r 64 = 7.5 x 8.5 mm OD)": G.box(d["x"] - 6.0, d["x"] + 6.0, yf - 60.0 - 70.0,
                                                             yf - 60.0, d["z"] - 4.25, d["z"] + 68.0),
    }
    return solids, zones


def build_near_cache(pos_all, margin=350.0):
    """FT-1's parts near any candidate position, saved once as BREP files (ft_model takes ~2.5 min to build)."""
    idx_path = NEAR / "index.json"
    if idx_path.exists():
        return json.load(open(idx_path))
    sys.path.insert(0, str(FT_CAD))
    from vendor.electronics import vendor_cad as VC          # noqa: PLC0415
    VC.ENABLED = False
    import ft_model as M                                      # noqa: PLC0415
    t0 = time.time()
    parts = M.build("FT-1")
    print(f"FT-1 built: {len(parts)} parts in {time.time() - t0:.0f} s")
    boxes = []
    for k, pos in pos_all.items():
        if not pos.get("placed"):
            continue
        pts = [to_world(pos, (x, y, z)) for x in (-200, 200) for y in (-250, 120) for z in (-50, 160)]
        a = np.array(pts)
        boxes.append((a.min(0) - margin, a.max(0) + margin))
    NEAR.mkdir(parents=True, exist_ok=True)
    idx = []
    for i, p in enumerate(parts):
        try:
            bb = p.shape.BoundingBox()
        except Exception:  # noqa: BLE001
            continue
        # every part is cached (the renders show the machine around each position; ~600 BREP files in /tmp)
        f = NEAR / f"p{i:04d}.brep"
        p.shape.exportBrep(str(f))
        idx.append(dict(i=i, name=p.name, color=getattr(p, "color", "#888888"), file=f.name,
                        bbox=[bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax],
                        opacity=getattr(p, "opacity", 1.0)))
    json.dump(idx, open(idx_path, "w"), indent=0)
    print(f"cached {len(idx)} near parts in {time.time() - t0:.0f} s")
    return idx


def category(name, key):
    if key == "P3":
        if name.startswith(REMOVED):
            return "removed: the box takes the PC's place"
        if name.startswith(REROUTED_BOX):
            return "re-routed: the cable now starts at the box"
        if name.startswith(REROUTED_PI):
            return "re-routed: was the PC's, goes to the Pi"
    if name.startswith(REROUTED_BOX):
        return "re-routed: the cable now starts at the box"
    return "clash"


def bbox_of(s):
    bb = s.BoundingBox()
    return np.array([bb.xmin, bb.ymin, bb.zmin]), np.array([bb.xmax, bb.ymax, bb.zmax])


def check_position(key, pos, idx, solids, zones):
    W = {k: place_shape(s, pos) for k, s in solids.items()}
    Z = {k: place_shape(s, pos) for k, s in zones.items()}
    allbb = [bbox_of(s) for s in list(W.values()) + list(Z.values())]
    lo = np.min([a for a, _ in allbb], axis=0)
    hi = np.max([b for _, b in allbb], axis=0)
    hits, near = [], []
    n_region, n_bool, bool_parts, contacts, failed = 0, 0, set(), [], []
    for row in idx:
        b = np.array(row["bbox"])
        if not (np.all(b[:3] < hi + 60.0) and np.all(b[3:] > lo - 60.0)):
            continue
        n_region += 1
        try:
            shp = cq.Shape.importBrep(str(NEAR / row["file"]))
        except Exception:  # noqa: BLE001
            failed.append(row["name"])
            continue
        cat = category(row["name"], key)
        for nm, s in list(W.items()) + list(Z.items()):
            a, c = bbox_of(s)
            if not (np.all(b[:3] < c) and np.all(b[3:] > a)):
                continue
            n_bool += 1
            bool_parts.add(row["name"])
            try:
                v = s.intersect(shp).Volume()
            except Exception:  # noqa: BLE001
                v = float("nan")
            if v > 0.5 or v != v:
                hits.append(dict(part=row["name"], against=nm, mm3=round(v, 1), category=cat,
                                 zone=nm in Z))
            elif cat == "clash":
                contacts.append(dict(part=row["name"], against=nm, mm3=round(v, 3)))
        if cat == "clash":
            try:
                d = min(W["box"].distance(shp), W["hood"].distance(shp), W["glands"].distance(shp))
            except Exception:  # noqa: BLE001
                d = float("nan")
            near.append(dict(part=row["name"], clearance_mm=round(d, 1)))
    near.sort(key=lambda r: (r["clearance_mm"] if r["clearance_mm"] == r["clearance_mm"] else 1e9))
    real = [h for h in hits if h["category"] == "clash"]
    return dict(clashes=real, resolved_by_the_swap=[h for h in hits if h["category"] != "clash"],
                nearest=near[:10], world_bbox=[round(v, 1) for v in list(lo) + list(hi)],
                tested=dict(ft1_parts=len(idx), parts_within_60mm_of_the_envelope=n_region,
                            parts_tested_by_boolean=len(bool_parts), boolean_operations=n_bool,
                            bbox_overlap_no_solid_overlap=contacts, unreadable=failed))


def cmd_place(args=()):
    p = E.plan()
    op = E.openings(p)
    pos_all, pj = positions()
    idx = build_near_cache(pos_all)
    solids, zones = envelope(p, op)
    res = {}
    for k, pos in pos_all.items():
        if not pos.get("placed"):
            res[k] = dict(label=pos["label"], placed=False, note=pos.get("note", ""))
            continue
        t0 = time.time()
        r = check_position(k, pos, idx, solids, zones)
        r.update(label=pos["label"], rank=pos["rank"], placed=True, origin=[round(v, 2) for v in pos["origin"]],
                 box_x_in_world=pos["xdir"], box_z_in_world=pos["normal"], mount=pos["mount"],
                 connector_side=pos["connector_side"])
        print(f"{k}: {len(r['clashes'])} clashes, {len(r['resolved_by_the_swap'])} resolved by the swap, "
              f"nearest {r['nearest'][:3]} ({time.time() - t0:.0f} s)")
        res[k] = r
    rec = pj.get("recommended", "P3")
    out = dict(what="The 1590D + hood placed at the fields sub-agent's candidate positions in FT-1, checked against "
                    "FT-1's parts (ft_model.build('FT-1'), vendor CAD off): boolean overlap of the box, hood, glands, "
                    "mated plugs, 30 mm pull zones and the XY2-100 cable's bend zone; clearance to the nearest parts. "
                    "Frame: FT-1 world mm.",
               recommended=rec, ranking=pj.get("ranking"), positions=res,
               replaces_at_P3="the PC tower (Dell Pro Tower) with its SCANLAB RTC4 board, the PC's mains cord and "
                              "Ethernet; the XY2-100 and laser cables now start at the box; the PicoScope and Zaber "
                              "USB cables move to the Pi")
    json.dump(out, open(OUT / "placement.json", "w"), indent=1)
    # two fixes the README discusses: P4 on a 3 mm spacer (box +z is world +y there), P1 moved out onto rail B
    variants = {}
    for key, shift, label in (("P4", (0.0, 3.0, 0.0), "P4 on a 3 mm spacer"),
                              ("P1", (37.0, 0.0, 0.0), "P1 moved out onto rail B (floor at x = 485)")):
        pos = pos_all.get(key)
        if pos and pos.get("placed"):
            q = dict(pos, origin=tuple(a + b for a, b in zip(pos["origin"], shift)))
            r = check_position(key, q, idx, solids, zones)
            variants[label] = dict(origin_world_mm=[round(v, 2) for v in q["origin"]], clashes=len(r["clashes"]),
                                   clash_detail=[dict(part=h["part"], against=h["against"], mm3=h["mm3"])
                                                 for h in r["clashes"]], nearest=r["nearest"][:4])
            print(f"{label}: {len(r['clashes'])} clashes")
    write_clash(res, rec, solids, zones, variants)
    # the placed subassembly (box + hood + glands + board) at the recommended position and at P1
    A, _ = E.assembly(p)
    pos = pos_all.get(rec)
    if pos and pos.get("placed"):
        placed = {n: (place_shape(s, pos), c) for n, (s, c) in E.slim(A, p).items()}
        E.export_set(placed, f"scan-controller-enclosure-placed-{rec}", stl_tol=0.2)
    # enclosure.json gets the placement summary
    summ = {k: dict(label=v["label"], placed=v.get("placed"), origin=v.get("origin"),
                    box_x_in_world=v.get("box_x_in_world"), box_z_in_world=v.get("box_z_in_world"),
                    clashes=len(v.get("clashes", [])), nearest=v.get("nearest", [])[:3]) for k, v in res.items()}
    path = OUT / "enclosure.json"
    d = json.load(open(path))
    d["placement"] = dict(recommended=rec, positions=summ, detail="out/placement.json")
    json.dump(d, open(path, "w"), indent=1)
    print("wrote out/placement.json")


def write_clash(res, rec, solids, zones, variants=None):
    """out/clash.json: what the clash check tests, against what, and what it found (model)."""
    def short(r):
        if not r.get("placed"):
            return dict(label=r["label"], placed=False, note=r.get("note", ""))
        t = r["tested"]
        return dict(label=r["label"], origin_world_mm=r["origin"], box_x_in_world=r["box_x_in_world"],
                    box_z_in_world=r["box_z_in_world"], clashes=len(r["clashes"]),
                    clash_detail=[dict(part=h["part"], against=h["against"], mm3=h["mm3"]) for h in r["clashes"]],
                    overlaps_with_parts_the_box_replaces=[dict(part=h["part"], against=h["against"], mm3=h["mm3"])
                                                          for h in r["resolved_by_the_swap"]],
                    bbox_overlap_no_solid_overlap=t["bbox_overlap_no_solid_overlap"], ft1_parts=t["ft1_parts"],
                    parts_within_60mm=t["parts_within_60mm_of_the_envelope"],
                    parts_tested_by_boolean=t["parts_tested_by_boolean"], boolean_operations=t["boolean_operations"],
                    unreadable=t["unreadable"], nearest=r["nearest"][:6])
    out = dict(
        what="Clash check of the scan controller enclosure in FT-1's model (issue 551), model results.",
        against="FT-1 as ft_model.build('FT-1') builds it (frame, bench, cabinet and its stand, chamber, gantry, PC, "
                "harnesses; vendor CAD off), cached as BREP files in $SCX_SCRATCH/near",
        method="A real solid test: OCCT's BRep boolean common (cadquery Shape.intersect) between each envelope solid "
               "below and every FT-1 part whose bounding box overlaps it (parts more than 60 mm from the envelope's "
               "bounding box are skipped). A part clashes when the common volume is over 0.5 mm3 or the boolean "
               "fails. bbox_overlap_no_solid_overlap lists the pairs whose bounding boxes overlap but whose solids "
               "don't (common volume 0). Clearances are BRep distances (BRepExtrema) from the box, hood and glands "
               "to each part within 60 mm; the bench top under the floor is at 0.0 (it sits on it) with no overlap.",
        envelope=dict(solids=sorted(solids), zones=sorted(zones),
                      note="the closed box as its outside block with the lid screws (56 + 2.4 mm), the hood as a "
                           "solid block, the glands as 22 mm cylinders 23.5 long, the mated DB-25 with a 55 x 17 x 60 "
                           "metal backshell (est.), a USB plug 11 x 8 x 25 (est.), 30 mm pull zones beyond every plug "
                           "and gland, and the XY2-100 cable's bend zone (r 64 = 7.5 x its 8.5 mm OD)"),
        removed_at_P3=list(REMOVED),
        recommended=rec,
        result=f"{rec}: {len(res[rec]['clashes'])} clashes" if rec in res and res[rec].get("placed") else "",
        positions={k: short(v) for k, v in res.items()},
        variants=variants or {},
    )
    json.dump(out, open(OUT / "clash.json", "w"), indent=1)
    print("wrote out/clash.json")


# --------------------------------------------------------------------------------------------------------------------
# Renders
# --------------------------------------------------------------------------------------------------------------------
def _pv():
    import pyvista as pv                                       # noqa: PLC0415
    pv.OFF_SCREEN = True
    return pv


FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MAT = dict(smooth_shading=True, specular=0.35, specular_power=20, ambient=0.22, diffuse=0.85)


def hex2rgb(h):
    return tuple(int(h[k:k + 2], 16) / 255 for k in (1, 3, 5))


_MESH = {}


def tess(shape, tol=0.12, ang=0.25, key=None):
    """Tessellate once per (key, tol); returns (mesh, feature edges)."""
    if key is not None and (key, tol) in _MESH:
        return _MESH[(key, tol)]
    pv = _pv()
    vs, ts = shape.tessellate(tol, ang)
    if not ts:
        return None, None
    pts = np.array([(v.x, v.y, v.z) for v in vs], dtype=float)
    faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
    m = pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35, auto_orient_normals=False)
    fe = m.extract_feature_edges(feature_angle=40, boundary_edges=False, non_manifold_edges=False,
                                 manifold_edges=False)
    out = (m, fe if fe.n_points else None)
    if key is not None:
        _MESH[(key, tol)] = out
    return out


class Scene:
    def __init__(self, size=(1600, 1000), bg=("#f7f9fb", "#dce5ee")):
        pv = _pv()
        self.pl = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
        self.pl.set_background(bg[0], top=bg[1])
        self.pl.enable_anti_aliasing("ssaa")
        self.actors = {}

    def add(self, key, shape, color, opacity=1.0, edges=True, tol=0.12, cache=True):
        m, fe = tess(shape, tol=tol, key=key if cache else None)
        if m is None:
            return
        a = self.pl.add_mesh(m, color=hex2rgb(color) if isinstance(color, str) else color, opacity=opacity, **MAT)
        e = None
        if edges and opacity > 0.3 and fe is not None:
            e = self.pl.add_mesh(fe, color=(0.12, 0.13, 0.15), line_width=1.0, opacity=0.45)
        self.actors[key] = (a, e)

    def move(self, key, off):
        a, e = self.actors[key]
        a.position = off
        if e is not None:
            e.position = off

    def show(self, key, vis):
        a, e = self.actors[key]
        a.SetVisibility(vis)
        if e is not None:
            e.SetVisibility(vis)

    def cam(self, pos, focal, up=(0, 0, 1), angle=30.0):
        self.pl.camera_position = [pos, focal, up]
        self.pl.camera.view_angle = angle

    def shot(self):
        try:
            self.pl.render()
            return self.pl.screenshot(return_img=True)
        except Exception as e:  # noqa: BLE001  (an X server that went away: report, skip the frame)
            print("render failed:", e.__class__.__name__, str(e)[:120])
            return None

    def close(self):
        try:
            self.pl.close()
        except Exception:  # noqa: BLE001
            pass


def orbit(focal, dist, az, el):
    """az 0 = from the front (-y), positive az swings toward +x."""
    a, e = math.radians(az), math.radians(el)
    return (focal[0] + dist * math.cos(e) * math.sin(a), focal[1] - dist * math.cos(e) * math.cos(a),
            focal[2] + dist * math.sin(e))


def band(img, title, sub="", h=None, top=True):
    from PIL import Image, ImageDraw, ImageFont               # noqa: PLC0415
    if img is None:
        return None
    im = Image.fromarray(img)
    bh = h or (64 if sub else 40)
    out = Image.new("RGB", (im.width, im.height + bh), "#26323f")
    out.paste(im, (0, bh if top else 0))
    d = ImageDraw.Draw(out)
    f1, f2 = ImageFont.truetype(FONTB, 20), ImageFont.truetype(FONT, 15)
    y0 = 0 if top else im.height
    d.text((14, y0 + 8), title, fill="#ffffff", font=f1)
    if sub:
        d.text((14, y0 + 36), sub, fill="#b8c4d0", font=f2)
    return np.asarray(out)


def save(img, path):
    from PIL import Image                                     # noqa: PLC0415
    if img is None:
        print("skipped", path.name)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(path, optimize=True)
    print("wrote", path.relative_to(E.HERE))


def fine(k):
    return 0.1 if (k.startswith("Box") or k.startswith("Lid:") or k.startswith("Hood:")) else 0.2


def enclosure_scene(A, size, hide=()):
    S = Scene(size)
    for k, (s, c) in A.items():
        if s is None or any(k.startswith(h) for h in hide):
            continue
        S.add(k, s, c, tol=fine(k))
    return S


EXPLODE = [("Lid", (0, 0, 120.0)), ("Lid screws", (0, 0, 138.0)), ("Board:", (0, 0, 52.0)), ("Standoff", (0, 0, 52.0)),
           ("Hood", (0, -56.0, 0)), ("Gland", (0, -56.0, 0))]


def explode(S, t):
    for k in S.actors:
        off = (0, 0, 0)
        for g, v in EXPLODE:
            if k.startswith(g):
                off = tuple(t * c for c in v)
        S.move(k, off)


def label_points(S, pts, size=18):
    """Leader labels: (text, 3D point)."""
    S.pl.add_point_labels(np.array([p for _, p in pts]), [t for t, _ in pts], font_size=size, point_size=1,
                          shape_color="#26323f", text_color="#ffffff", shape_opacity=0.85, always_visible=True,
                          margin=4, show_points=False)


def cmd_render(args=()):
    from PIL import Image                                     # noqa: PLC0415
    p = E.plan()
    IMG.mkdir(exist_ok=True)
    A, op = E.assembly(p)
    yf = -E.HB["W"] / 2
    only = set(args)
    t0 = time.time()
    if not only or "box" in only:
        # 1. closed box, connector side, with callouts
        S = enclosure_scene(A, (1600, 1000), hide=("Board:",))
        print(f"tessellated in {time.time() - t0:.0f} s")
        S.cam(orbit((0, -40, 26), 560, -28, 24), (0, -40, 26))
        d = op["J2"]
        label_points(S, [("DB-25 XY2-100 (jack posts bond the shell)", (d["x"], yf - 2, d["z"] + 4)),
                         ("hood: LASER, STATUS IN (EMC glands), 24 V", (op["J4"]["x"], yf - 40, 40)),
                         ("M5 ground stud (PE)", (E.STUD["x"], yf - 4, E.STUD["z"])),
                         ("micro-USB (right end)", (E.HB["L"] / 2, op["USB"]["y"], op["USB"]["z"]))])
        save(band(S.shot(), "Scan controller enclosure: Hammond 1590D, die-cast aluminum, natural finish",
                  "187.75 x 119.5 x 56 mm (Hammond drawing); bent 5052 hood with M16 glands (model)"),
             IMG / "enclosure-closed.png")
        S.close()
        # 2. lid labels from above
        S = enclosure_scene(A, (1600, 1000), hide=("Board:",))
        S.cam((0, -300, 560), (0, -10, 30), up=(0, 1, 0))
        save(band(S.shot(), "Lid labels (engraved 0.4 mm)", "model"), IMG / "enclosure-lid-labels.png")
        S.close()
        # 3. lid off
        S = enclosure_scene(A, (1600, 1000), hide=("Lid",))
        S.cam(orbit((0, -10, 20), 470, -18, 58), (0, -10, 20))
        save(band(S.shot(), "Lid off: the 166 x 100 board on four M3 x 8 standoffs",
                  "board: " + ("the routed board's KiCad STEP" if E.kicad_step() is not None else
                               "stand-in from KiCad 9's own models of the edge parts and the Pico 2, at the placed "
                               "positions") + " (model)"), IMG / "enclosure-inside.png")
        S.close()
        # 4. exploded
        S = enclosure_scene(A, (1600, 1100))
        explode(S, 1.0)
        S.cam(orbit((0, -50, 60), 660, -30, 22), (0, -50, 60))
        save(band(S.shot(), "Exploded: lid, board on standoffs, box, connector hood with glands", "model"),
             IMG / "enclosure-exploded.png")
        S.close()
    if not only or "options" in only:
        tiles = []
        S = enclosure_scene(A, (900, 760), hide=("Board:",))
        S.cam(orbit((0, -40, 28), 520, -30, 26), (0, -40, 28))
        tiles.append(band(S.shot(), "(a) Die-cast aluminum: Hammond 1590D (chosen)",
                          "fits the 166 x 100 board; 53-59 dB at 2 MHz with the hood (model)"))
        S.close()
        for key, parts, title, sub in (
                ("din", option_din(), "(b) Plastic DIN housing + tinplate can",
                 "12 modules, 212 x 90 x 58: our board (red) doesn't fit"),
                ("printed", option_print(), "(c) Conductive 3D print, 3 mm walls",
                 "fits; ~9 dB plane wave, 0 dB magnetic (Proto-pasta PLA, model)")):
            S = Scene((900, 760))
            for k, (s, c, o) in parts.items():
                S.add(key + k, s, c, opacity=o, tol=0.2)
            if key == "din":
                S.cam(orbit((0, 0, 30), 520, -30, 50), (0, 0, 30))
            else:
                S.cam(orbit((0, -40, 28), 520, -30, 26), (0, -40, 28))
            tiles.append(band(S.shot(), title, sub))
            S.close()
        if all(t is not None for t in tiles):
            w = sum(t.shape[1] for t in tiles)
            h = max(t.shape[0] for t in tiles)
            canvas = Image.new("RGB", (w, h), "#ffffff")
            x = 0
            for t in tiles:
                canvas.paste(Image.fromarray(t), (x, 0))
                x += t.shape[1]
            save(np.asarray(canvas), IMG / "options-side-by-side.png")
    if not only or "place" in only:
        render_placement(p, A)


def context_scene(S, idx, around, radius, skip=(), tol=0.8):
    n = 0
    c = np.array(around)
    for row in idx:
        b = np.array(row["bbox"])
        if np.any(b[:3] > c + radius) or np.any(b[3:] < c - radius):
            continue
        if row["name"].startswith(skip):
            continue
        try:
            shp = cq.Shape.importBrep(str(NEAR / row["file"]))
        except Exception:  # noqa: BLE001
            continue
        col = row["color"] if str(row["color"]).startswith("#") else "#9aa1a8"
        S.add("ctx:" + row["file"], shp, col, opacity=min(1.0, float(row.get("opacity") or 1.0)), edges=False,
              tol=tol)
        n += 1
    return n


def render_placement(p, A, size=(1600, 1000), frames=None, only_rec=False):
    pos_all, pj = positions()
    if not (NEAR / "index.json").exists():
        print("no FT-1 cache: run `place` first")
        return
    idx = json.load(open(NEAR / "index.json"))
    rec = pj.get("recommended", "P3")
    for k in ([rec] if only_rec else [rec, "P1", "P4"]):
        pos = pos_all.get(k)
        if not pos or not pos.get("placed"):
            continue
        c = to_world(pos, (0, -30, 28))
        S = Scene(size)
        # at P3 the PC goes, and the cables FT-1's model draws to it (XY2-100 and laser to the RTC4's bracket, the
        # PicoScope's and the Zaber's USB) would end in mid-air above and beside the box: hidden, as they get re-run
        skip = (REMOVED + REROUTED_BOX + REROUTED_PI) if k == "P3" else ()
        t0 = time.time()
        n = context_scene(S, idx, c, 1100.0, skip=skip)
        for nm, (s, col) in A.items():
            if s is not None:
                S.add("box:" + nm, place_shape(s, pos), col, tol=0.25, cache=False)
        print(f"{k}: {n} context parts, {time.time() - t0:.0f} s")
        if k == "P3":
            S.cam((c[0] + 1500, c[1] - 1700, c[2] + 1100), (c[0] - 150, c[1] + 60, c[2] + 300))
            save(band(S.shot(), "P3: the box on the bench where the PC tower stood (recommended)",
                      "FT-1 model, vendor CAD off; the PC, its RTC4 and cords removed, and the cables drawn to the PC "
                      "hidden: they now end at the box or the Pi (model)"),
                 IMG / "placement-P3-wide.png")
            S.cam((c[0] - 20, c[1] + 470, c[2] + 330), (c[0], c[1] - 10, c[2]))
            save(band(S.shot(), "P3 close: the connector side faces the back, where the PC's cables left",
                      "model"), IMG / "placement-P3-close.png")
            if frames:
                frames(S, c)
        else:
            S.cam((c[0] + 1000, c[1] - 650, c[2] + 350), c)
            save(band(S.shot(), pos["label"], "candidate, not chosen (model)"), IMG / f"placement-{k}.png")
        S.close()


# --------------------------------------------------------------------------------------------------------------------
# Video frames (1920 x 1080)
# --------------------------------------------------------------------------------------------------------------------
def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def cmd_video(args=()):
    """Frames for ../video (clips.py globs): img/video/assembly/NNN.png (exploded to assembled, then a turntable of
    the closed box), img/video/cabinet/NNN.png (a fly-in to P3), img/video/options.png (the three options)."""
    from PIL import Image                                     # noqa: PLC0415
    p = E.plan()
    size = (1920, 1080)
    n_turn = int(os.environ.get("N_TURN", "72"))
    n_expl = int(os.environ.get("N_EXPL", "48"))
    n_fly = int(os.environ.get("N_FLY", "48"))
    only = set(args)
    A, op = E.assembly(p)
    asm_dir, cab_dir = VID / "assembly", VID / "cabinet"

    def put(img, path):
        if img is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(img).save(path, compress_level=6)

    if not only or "assembly" in only:
        for f in asm_dir.glob("*.png"):
            f.unlink()
        S = enclosure_scene(A, size)
        # exploded -> assembled (n_expl frames; the parts close up over the first 70 %), the camera easing from the
        # exploded view to the turntable's start, then a turntable of the closed box (n_turn frames)
        f0, f1 = np.array((0.0, -50.0, 60.0)), np.array((0.0, -30.0, 26.0))
        for i in range(n_expl):
            explode(S, 1.0 - ease(i / max(1, int(n_expl * 0.7))))
            u = ease(i / max(1, n_expl - 1))
            foc = tuple((1 - u) * f0 + u * f1)
            S.cam(orbit(foc, 760 - 140 * u, -10 - 20 * u, 24 - 2 * u), foc)
            put(S.shot(), asm_dir / f"{i:03d}.png")
        for k in list(S.actors):
            if k.startswith("Board:") or k.startswith("Standoff"):
                S.show(k, False)                                   # inside the closed box: not seen, faster
        for i in range(n_turn):
            S.cam(orbit((0, -30, 26), 620, -30 + 360.0 * (i + 1) / n_turn, 22), (0, -30, 26))
            put(S.shot(), asm_dir / f"{n_expl + i:03d}.png")
        S.close()
        print("assembly frames:", n_turn + n_expl)
    if not only or "options" in only:
        src = IMG / "options-side-by-side.png"
        if src.exists():
            im = Image.open(src).convert("RGB")
            sc = min(size[0] / im.width, size[1] / im.height)
            im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
            canvas = Image.new("RGB", size, "#eef2f6")
            canvas.paste(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2))
            VID.mkdir(parents=True, exist_ok=True)
            canvas.save(VID / "options.png", compress_level=6)
            print("wrote img/video/options.png")
    if not only or "cabinet" in only:
        for f in cab_dir.glob("*.png"):
            f.unlink()

        def fly(S, c):
            far = np.array((c[0] + 1500, c[1] - 1700, c[2] + 1100))
            near = np.array((c[0] - 20, c[1] + 470, c[2] + 330))
            ff, fn = np.array((c[0] - 150, c[1] + 60, c[2] + 300)), np.array((c[0], c[1] - 10, c[2]))
            mid = np.array((c[0] + 900, c[1] + 1300, c[2] + 900))
            for i in range(n_fly):
                t = ease(i / max(1, n_fly - 1))
                pos = (1 - t) ** 2 * far + 2 * (1 - t) * t * mid + t ** 2 * near
                S.cam(tuple(pos), tuple((1 - t) * ff + t * fn))
                put(S.shot(), cab_dir / f"{i:03d}.png")
            print("cabinet frames:", n_fly)
        render_placement(p, A, size=size, frames=fly, only_rec=True)


def main(cmd, args):
    if cmd == "options":
        cmd_options()
    elif cmd == "place":
        cmd_place(args)
    elif cmd == "render":
        cmd_render(args)
    elif cmd == "video":
        cmd_video(args)
    else:
        raise SystemExit(f"unknown command {cmd}")
