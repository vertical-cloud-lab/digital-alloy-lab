"""The decision video's assembly clips: what each configuration adds to the one before (PR 294).

    ft0   S2 -> FT-0: the heated Ø40 plate on its rod, the nozzle and collector, the spreader
    ft1   FT-0 -> FT-1 on the Ø40 bed: the piston stage, the rod-end block, the recoater stage, the hopper
    t3    the Ø40 bed out, FT-1T3's three-bar bed in
    ft1v  the cassette into the vacuum cube
    flat  made parts as the flat redesign makes them

Each returns an anim.Clip with its frames planned and its steps measured; `anim.py <name>` renders it.
"""
from __future__ import annotations

import math
import re

import numpy as np

import anim as A
from anim import Cam, cams_around, frame_dist, log

FAR = 600.0
LID_DEG = -21.0                      # the box lid's free angle (ef-checks.md: the layer camera meets the head at 22)
TUBE_SLIDE = 53.0                    # the beam tube's centre halves slide out sideways first (ft_checks.tube_removal)


def basic_ways(L=FAR, heights=(40, 80, 120, 160, 220, 300), order=("down", "front", "right", "left", "back", "up")):
    d = {"front": (0, -1, 0), "right": (1, 0, 0), "left": (-1, 0, 0), "back": (0, 1, 0), "down": (0, 0, 1),
         "up": (0, 0, -1)}
    nm = {"down": "straight down from above", "up": "straight up from below"}
    out = []
    for k in order:
        out.append((nm.get(k, f"straight in from the {k}"), [tuple(np.array(d[k], float) * L), (0, 0, 0)]))
    for k in order:
        if k in ("down", "up"):
            continue
        for h in heights:
            out.append((f"in from the {k} {h} mm up, then down",
                        [tuple(np.array(d[k], float) * L + (0, 0, h)), (0, 0, h), (0, 0, 0)]))
    return out


def low_ways(L=FAR, depths=(30, 50, 70, 90, 120), order=("front", "right", "left", "back")):
    """In from a side below its place, then straight up (onto a rod end, under a deck)."""
    d = {"front": (0, -1, 0), "right": (1, 0, 0), "left": (-1, 0, 0), "back": (0, 1, 0)}
    return [(f"in from the {k} {h} mm below its place, then straight up",
             [tuple(np.array(d[k], float) * L + (0, 0, -h)), (0, 0, -h), (0, 0, 0)]) for h in depths for k in order]


def wedge_ways(lo, hi, L=FAR, rim_z=159.0, open_y=(-72.0, 162.0), margins=(0, 6, 14, 25, 40), over=(5, 10, 16, 24, 34),
               cruise=(70, 90, 50, 110, 30, 130, 150), sides=("front", "right"), dog=()):
    """Ways in under the box's lid, open 21 deg on its hinge at the back: in over the front wall (or over the right
    wall) just above the rim, down through the door opening right behind the front wall (where the lid is highest),
    back under the lid at a cruising height, then down. dog=[(dx, dy, h3)]: come down dx to the side and dy short of
    the place, to h3 above it, slide the rest of the way and set down (for a part that ends under something). Offsets
    from the place; lo, hi: the group's box at its place."""
    out = []
    for side in sides:
        for c in over:
            h1 = rim_z - lo[2] + c
            for m in margins:
                s = max(0.0, lo[1] - open_y[0] - m)
                for h2 in cruise:
                    if h2 >= h1:
                        continue
                    head = (f"in over the {side} wall {c} mm above the rim, down through the door opening, "
                            f"back at {h2} mm above its place")
                    if not dog:
                        first = (0, -(s + L), h1) if side == "front" else (L, -s, h1)
                        out.append((head + ", then down", [first, (0, -s, h1), (0, -s, h2), (0, 0, h2), (0, 0, 0)]))
                    for dx, dy, h3 in dog:
                        if dy > s or h3 >= h2:
                            continue
                        first = (dx, -(s + L), h1) if side == "front" else (L + dx, -s, h1)
                        where = " and ".join(x for x in [f"{abs(dx):.0f} mm to the {'left' if dx < 0 else 'right'}" if dx else "",
                                                         f"{dy:.0f} mm short" if dy else ""] if x)
                        out.append((head + f", to {where} of it, down to {h3} mm, slid across and set down",
                                    [first, (dx, -s, h1), (dx, -s, h2), (dx, -dy, h2), (dx, -dy, h3), (0, 0, h3), (0, 0, 0)]))
    return out


def pick(parts, *pats, exclude=()):
    rx = [re.compile(p) for p in pats]
    ex = [re.compile(p) for p in exclude]
    return [n for n in parts if any(r.search(n) for r in rx) and not any(e.search(n) for e in ex)]


def bbox(parts, names):
    lo = np.min([parts[n].lo for n in names], axis=0)
    hi = np.max([parts[n].hi for n in names], axis=0)
    return lo, hi


def spec(clip, group):
    """(group, mates) with the group at its place, for scoring cameras before it is in the scene."""
    hidden = [n for n in group if n not in clip.shown]
    clip.shown |= set(hidden)
    try:
        return group, clip.mates_of(group)
    finally:
        clip.shown -= set(hidden)


def wide_cam(center=(-30.0, 40.0, 70.0), dist=2300.0, az=-62.0, el=20.0, name="wide"):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    c = np.asarray(center, float)
    return Cam(tuple(c + dist * d), tuple(c), 30.0, (0.0, 0.0, 1.0), name)


def lid_parts(clip, ST):
    return [n for n in clip.order if n in clip.shown and n.startswith(ST.M.DOOR_GROUP)]


def lid_state(clip, ST, state):
    """What opening the box lid moves: the beam tube's centre halves (slid out sideways first, with the surface
    thermocouples that ride on them), then the lid group turned 21 deg about its hinge."""
    yh, zh = ST.M.door_hinge(state)
    halves = pick(clip.shown, r"^Beam tube centre section.*\(half \d\)$")
    slides = {}
    if len(halves) == 2:
        c = [(clip.parts[n].lo + clip.parts[n].hi) / 2 for n in halves]
        ax = int(np.argmax(np.abs(c[0] - c[1])[:2]))
        mid = (c[0][ax] + c[1][ax]) / 2
        for n, cn in zip(halves, c):
            d = np.zeros(3)
            d[ax] = TUBE_SLIDE if cn[ax] > mid else -TUBE_SLIDE
            ride = [m for m in clip.shown if m.startswith("Surface thermocouples")
                    and (((clip.parts[m].lo + clip.parts[m].hi)[ax] / 2) > mid) == (cn[ax] > mid)]
            slides[n] = ([n] + ride, d)
    return dict(lid=lid_parts(clip, ST), slides=slides, hinge=((0.0, yh, zh), (1.0, 0.0, 0.0)))


def with_lid_open(clip, st, fn):
    """Run fn() with the lid drawn open (for scoring cameras before it is opened on screen)."""
    save = dict(clip.X)
    Mh = A.VZ.hinge(st["hinge"][0], st["hinge"][1], LID_DEG)
    for n in st["lid"]:
        clip.X[n] = Mh
    off = [n for names, _ in st["slides"].values() for n in names if n in clip.shown]
    clip.shown -= set(off)
    try:
        return fn()
    finally:
        clip.X = save
        clip.shown |= set(off)


def open_lid(clip, st, cam_b=None, min_sec=2.4, also=()):
    """The beam tube's two half-shells come off sideways (slid 53 mm on screen, then taken away: faded), then the lid
    swings up on its hinge."""
    slides = [clip.slide_fn(names, d, label="the beam tube's centre half comes off sideways", window=(0.0, 0.4))
              for names, d in st["slides"].values()]
    off = [n for names, _ in st["slides"].values() for n in names]
    sw = clip.swing_fn(st["lid"], st["hinge"][0], st["hinge"][1], LID_DEG,
                       label="the box lid swings open 21 deg on its hinge", window=(0.4, 1.0))
    fns = slides + [clip.fade_fn(off, 1.0, 0.0, window=(0.12, 0.4)), sw]
    n = clip.cam_frames(cam_b, min_sec) if cam_b is not None else int(min_sec * A.FPS)
    if cam_b is not None:
        fns.append(clip.cam_fn(cam_b, n))
    clip.run(n, fns + list(also))
    if cam_b is not None:
        clip.cam = cam_b
    for f in slides:
        f.done()
    sw.done()
    clip.hide(off)


def shut_lid(clip, st, cam_b=None, min_sec=2.0, also=()):
    sw = clip.swing_fn(st["lid"], st["hinge"][0], st["hinge"][1], -LID_DEG, label="the box lid swings shut",
                       window=(0.0, 0.6))
    back, off = [], []
    for names, d in st["slides"].values():
        clip.show(names, X=np.asarray(d, float), opacity=0.0)
        back.append(clip.slide_fn(names, -np.asarray(d, float), label="the beam tube's centre half goes back on",
                                  window=(0.6, 1.0), check=False))
        off += names
    fns = [sw] + back + [clip.fade_fn(off, 0.0, 1.0, window=(0.6, 0.85))]
    n = clip.cam_frames(cam_b, min_sec) if cam_b is not None else int(min_sec * A.FPS)
    if cam_b is not None:
        fns.append(clip.cam_fn(cam_b, n))
    clip.run(n, fns + list(also))
    if cam_b is not None:
        clip.cam = cam_b
    sw.done(reset=True)
    for g in back:
        g.done(reset=True)
    for n in off:
        clip.style.pop(n, None)


def housings_gone(clip, fn):
    """Run fn() with the housings taken as cut away (for scoring cameras before the section is cut)."""
    empty = A.VZ.to_polydata(np.zeros((0, 3)), np.zeros((0, 3), int))
    for n in clip.order:
        if A.HOUSING.search(n) and n in clip.shown:
            clip.cuts[n] = dict(kept=empty, gone=None, a=0.0)
    try:
        return fn()
    finally:
        clip.cuts = {}


def section_for(clip, groups, cam, margin=8.0, extra=()):
    """Cut the housings by an axis-aligned plane facing the camera, through the near side of the groups."""
    lo, hi = bbox(clip.parts, [n for g in groups for n in g])
    c = (lo + hi) / 2
    normal, _ = A.VZ.cut_plane(cam, tuple(c))
    k = int(np.argmax(np.abs(normal)))
    o = c.copy()
    o[k] = (hi[k] + margin) if normal[k] > 0 else (lo[k] - margin)
    names = [n for n in clip.order if n in clip.shown and (A.HOUSING.search(n) or n in extra)]
    made = clip.cut_on(names, normal, tuple(o))
    log(f"  section: plane normal {normal} through {np.round(o, 1).tolist()}, cutting {len(made)} housings")
    return made


# ------------------------------------------------------------------------------------------------ ft1
def near_machine(p, x=(-260, 260), y=(-170, 262), z=(-290, 420)):
    c = (p.lo + p.hi) / 2
    return x[0] < c[0] < x[1] and y[0] < c[1] < y[1] and z[0] < c[2] < z[1]


def split_new(Pa, Pb, moved_pats, exclude=()):
    """Parts of Pb as in Pa (same name, same mesh), and the rest."""
    same = [n for n in Pb if n in Pa and A.same(Pb[n], Pa[n])]
    return same, [n for n in Pb if n not in same]


def ft1():
    """FT-0 -> FT-1 on the Ø40 bed (cad/out/progression.md, "Order of work at the upgrade steps"): under the box, the
    rod-end block and the stage on its bracket plate; inside, lid open 21 deg, the recoater stage, its shield, and the
    hopper on its arm."""
    P1, ST = A.load_variant("FT-1")
    P0, _ = A.load_variant("FT-0")
    same, new = split_new(P0, P1, ())
    rodend = pick(new, r"^Rod-end block", r"^Rod clamp screw", r"^AE sensor", r"^Lead terminal block")
    stage = pick(new, r"^Zaber X-VSR20A", r"^X-VSR20A platform", r"^Piston-stage bracket plate", r"^Bracket-plate screws")
    rec = pick(new, r"^Zaber X-LSM150B", r"^X-LSM carriage")
    hop = pick(new, r"\(MK-08", r"^Silicone-cord blade", r"^Vibration motor",
               exclude=(r"cable", r"clearance", r"^Bracket screws to the carriage"))
    shield = pick(new, r"^Stage shield")
    moved = rodend + stage + rec + hop + shield
    rest = [n for n in new if n not in moved]
    late = [n for n in rest if near_machine(P1[n])]
    start = same + [n for n in rest if n not in late]
    log(f"ft1: {len(P1)} parts, {len(same)} as in FT-0, {len(new)} new or changed; groups: rod end {len(rodend)}, piston "
        f"stage {len(stage)}, recoater {len(rec)}, hopper {len(hop)}, shield {len(shield)}; faded in at the end "
        f"{len(late)}; away from the machine, there from the start "
        f"{len(rest) - len(late)}")
    clip = A.Clip("ft1", "FT-1", P1, start, wide_cam(), sig=ST.model_sig())
    clip.gm = 1.0
    # shot A: under the box. (progression.md brings the stage in first and sets the block on its platform, with the
    # rod lifted; drawn here block first, because with the rod in place that is the order that has clear straight ways)
    lo, hi = bbox(P1, stage + rodend)
    cA = clip.choose_cam([spec(clip, rodend), spec(clip, stage)],
                         cams_around((lo + hi) / 2 + np.array([0, 0, 25.0]), frame_dist(300, 0.34),
                                     azimuths=range(-150, 31, 30), elevations=(-8, 4, 12, 20, 30), tag="under the box, "),
                         tag=" A")
    clip.cam = cA
    clip.hold(0.7)
    clip.insert("The rod-end block clamps onto the plate's rod, under the box", rodend, low_ways())
    clip.insert("The piston stage goes in under it, on its bracket plate", stage,
                basic_ways(order=("front", "right", "left", "back")))
    # shot B: inside the box, lid open on its hinge, in section
    lo, hi = bbox(P1, rec + hop + shield)
    cands = cams_around((lo + hi) / 2 + np.array([0, -25.0, 10.0]), frame_dist(330, 0.34), azimuths=(-112, -90, -68),
                        elevations=(34, 46, 58), tag="inside the box, ")
    st = lid_state(clip, ST, "FT-1")
    cB = with_lid_open(clip, st, lambda: housings_gone(clip, lambda: clip.choose_cam(
        [spec(clip, rec), spec(clip, hop), spec(clip, shield)], cands, prev=cA, tag=" B")))
    open_lid(clip, st, cam_b=cB)
    section_for(clip, [rec, hop, shield], cB)
    clip.insert("The recoater stage goes onto the deck, behind the well", rec,
                wedge_ways(*bbox(P1, rec), dog=[(0, dy, h3) for h3 in (10, 4, 18) for dy in (38, 34, 42)]))
    clip.insert("Its shield goes over the recoater stage", shield, wedge_ways(*bbox(P1, shield)))
    # the hopper on its arm, with the motor, is 87 mm tall: under the lid at its 21 deg it has no way in by translation,
    # and its bracket and the shield lock each other out along every straight way (said in the step's record)
    clip.insert("The hopper and its blade go onto the recoater stage's carriage", hop,
                wedge_ways(*bbox(P1, hop), over=(5,), margins=(0,), cruise=(3, 60), sides=("front",)), budget=40.0)
    clip.cut_off()
    clip.fade_in(late, 0.7, reason="cables, leads, cartridge heaters, plugs and screws near the machine: not laid along "
                                   "their runs in this clip")
    shut_lid(clip, st)
    clip.hold(0.8)
    return clip


# ------------------------------------------------------------------------------------------------ t3
OLD = " (Ø40 bed)"


def _old(p, name):
    import copy
    q = copy.copy(p)
    q.name = name
    return q


def inside_cam(clip, st, groups, prev=None, tag=" B", lift=(0.0, -25.0, 25.0), size=330.0, share=0.34,
               azimuths=(-112, -90, -68), elevations=(34, 46, 58), hidden=()):
    """A camera looking into the open box from the front, scored with the lid open, the housings cut away and
    `hidden` parts (those that will be gone by then) out of the scene."""
    lo, hi = bbox(clip.parts, [n for g in groups for n in g])
    cands = cams_around((lo + hi) / 2 + np.asarray(lift, float), frame_dist(size, share), azimuths=azimuths,
                        elevations=elevations, tag="inside the box, ")
    gone = [n for n in hidden if n in clip.shown]
    clip.shown -= set(gone)
    try:
        return with_lid_open(clip, st, lambda: housings_gone(clip, lambda: clip.choose_cam(
            [spec(clip, g) for g in groups], cands, prev=prev, tag=tag)))
    finally:
        clip.shown |= set(gone)


def t3():
    """The Ø40 bed out of FT-1's box and the three-bar (T3) bed in, by the bed swap that cad/out/checks.md checks
    ("FT-1's bed swapped by hand"): lid open 21 deg, the beam tube's half-shells and the cover-slide holder off; the
    plate on its rod straight up 104 mm; the well block with its nozzle and collector up 60 mm, forward to behind the
    rim's lip, up until it clears the rim; the new bed the same ways backward."""
    P1, ST = A.load_variant("FT-1")
    P3, _ = A.load_variant("FT-1T3")
    same, new = split_new(P1, P3, ())
    gone = [n for n in P1 if n not in same]
    parts = dict(P3)
    for n in gone:
        parts[n + OLD] = _old(P1[n], n + OLD)
    lidp = lambda n: n.startswith(ST.M.DOOR_GROUP)       # noqa: E731
    car = "X-LSM carriage"
    shift = P3[car].lo - P1[car].lo
    car_ok = len(P3[car].V) == len(P1[car].V) and np.allclose(P1[car].V + shift, P3[car].V, atol=0.05)
    o = lambda *pats, **kw: [n + OLD for n in pick(gone, *pats, **kw)]   # noqa: E731
    o_plate = o(r"^Substrate disc", r"^Heater plate", r"^Fibreglass rope wiper", r"^Plate heaters", r"^Plate thermocouple",
                r"^Piston rod")
    o_block = o(r"^Well block", r"^Macor standoffs", r"^Well-block heaters, 4", r"^Slot nozzle", r"^Exhaust collector",
                r"^Well-block thermocouple")
    o_hop = [n + OLD for n in gone if P1[n].group == "recoater" and n != car]
    o_misc = [n + OLD for n in gone if n + OLD not in o_plate + o_block + o_hop and n != car and not lidp(n)]
    n_block = pick(new, r"^Well block", r"^Macor standoffs", r"^Well-block heaters, 4", r"^Slot nozzle", r"^PEEK base plate",
                   r"^Deflector pin", r"^Porous strip", r"^Exhaust collector", r"^Well-block thermocouple")
    n_plate = pick(new, r"^Substrate", r"^Heater plate", r"^Fiberglass rope wiper", r"^Plate heaters", r"^Plate thermocouple",
                   r"^Dowel pins", r"^Piston rod")
    n_hop = [n for n in new if P3[n].group == "recoater" and n != car]
    n_misc = [n for n in new if n not in n_block + n_plate + n_hop and n != car and not lidp(n)]
    lid_new = [n for n in new if lidp(n)]                # the layer camera's lens and post change with the bed: on the
    #                                                      lid from the first frame (not part of this clip's story)
    start = same + o_plate + o_block + o_hop + o_misc + lid_new + ([car] if car_ok else [car + OLD])
    holder = pick(start, r"^Cover-slide holder", r"^Cover slide")
    log(f"t3: {len(parts)} parts; out: plate {len(o_plate)}, block {len(o_block)}, hopper {len(o_hop)}, other {len(o_misc)}; "
        f"in: block {len(n_block)}, plate {len(n_plate)}, hopper {len(n_hop)}, other {len(n_misc)}; carriage moves "
        f"{np.round(shift, 1).tolist()} ({'same part' if car_ok else 'swapped'}); lid parts of T3 from the start {len(lid_new)}")
    clip = A.Clip("t3", "FT-1T3", parts, start, wide_cam(), sig=ST.model_sig())
    clip.gm = 1.0
    if car_ok:
        clip.place([car], -shift)
    st = lid_state(clip, ST, "FT-1T3")
    olds = o_plate + o_block + o_hop + o_misc
    cam = inside_cam(clip, st, [n_block, n_plate, n_hop], hidden=olds + holder, tag="", lift=(0.0, -20.0, 35.0), size=360.0)
    clip.cam = cam
    clip.hold(0.6)
    open_lid(clip, st, also=[clip.fade_fn(holder, 1.0, 0.0, window=(0.55, 1.0))])
    clip.hide(holder)
    clip.notes.append(dict(t=round(clip.t(), 2), what="the cover-slide holder and its slide are taken off the lid first "
                                                    "(faded): the well blocks only pass with them off (cad/README.md)",
                           names=holder))
    section_for(clip, [n_block, n_plate, n_hop, o_block], cam)
    UP = 104.0
    clip.remove("The Ø40 plate lifts out of its well on its rod", o_plate,
                [("straight up 104 mm, until the rod's end is over the block (the bed swap's first leg)",
                  [(0, 0, UP), (0, 0, 0)])], vanish=0.4,
                note="from there it is turned and carried out by hand: not drawn")
    clip.fade_out(o_hop + o_misc, 0.6, reason="the Ø40 hopper set off its carriage, the feed tube and exhaust lines "
                                              "undone, the leads unplugged: taken away, not drawn leaving")

    def block_ways(fwd):
        return [(f"in over the front wall with its underside {5 + dz} mm above the rim, down {124 + dz} mm behind the "
                 f"rim's lip, back {f} mm, down the last 60 mm (the bed swap's legs, backward)",
                 [(0, -(f + FAR), 184 + dz), (0, -f, 184 + dz), (0, -f, 60), (0, 0, 60), (0, 0, 0)])
                for dz in (0, 4, 8) for f in fwd]
    clip.remove("The Ø40 well block comes out with its nozzle and collector", o_block, block_ways((18, 14, 22)))
    if car_ok:
        sl = clip.slide_fn([car], shift, label="the recoater's carriage parks 40 mm further along for the longer hopper",
                           check=False)
        clip.run(int(0.6 * A.FPS), [sl])
        sl.done(reset=True)
    else:
        clip.fade_out([car + OLD], 0.3)
        clip.fade_in([car], 0.3)
    clip.insert("The three-bar well block, 136 x 91 x 40, comes in with its slot nozzle and collector", n_block,
                block_ways((10, 6, 14)))
    clip.insert("The three-bar heater plate and its 112 x 51 substrate go down into the bore", n_plate,
                [("straight down 104 mm into the bore (the bed swap's first leg, backward)", [(0, 0, UP), (0, 0, 0)])],
                appear=0.4, note="it is carried in by hand to 104 mm above its place: not drawn")
    clip.insert("The longer hopper goes onto the carriage", n_hop,
                wedge_ways(*bbox(parts, n_hop), over=(5,), margins=(0,), cruise=(3, 60), sides=("front",)), budget=30.0)
    clip.cut_off()
    clip.fade_in(n_misc, 0.6, reason="the three-bar bed's feed tube, exhaust lines, leads and overflow cup: not laid along "
                                     "their runs in this clip")
    clip.show(holder, opacity=0.0)
    back = clip.fade_fn(holder, 0.0, 1.0, window=(0.0, 0.3))
    shut_lid(clip, st, also=[back])
    for n in holder:
        clip.style.pop(n, None)
        clip.world.put(n, parts[n].V, parts[n].F)
    clip.hold(0.8)
    return clip
