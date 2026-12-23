"""Chapter 3's CAD stills (every-step video v2, issue 476).

    xvfb-run -a /tmp/venv/bin/python render_stills.py              # every still into assets/
    xvfb-run -a /tmp/venv/bin/python render_stills.py drive-screw.png   # one still

Three model states, each tessellated once and cached under /tmp/es/ch3/work/:

  * mesh-S1.pkl   cad/ft_model.py's own S1 state (the base), for v1's four #409 stills (b10, b2-b3, b4, b9);
  * mesh-tall.pkl open PR 562's build-modules/cad/tall_module.py: FT-1 with the Ø40 bed (ft_model.build('FT-1',
                  bed='d40')) and the Ø57 port cut through the deck and the box floor, the parts the tall module and
                  the BYU screw drive replace marked 'old', and the new parts at the top of the stroke marked
                  'new-module', 'new-interface', 'new-drive' and 'new-moving' (tall_module.new_parts('top'));
  * mesh-t3.pkl   ft_model.build('FT-1', bed='t3'): the T3 module, its nozzle, collector and hopper.

Each still follows the visibility rules of autonomous-cnt-growth issue 41: the parts this step fits in full color
(orange; their screws, seals and plugs yellow), the parts they mate to in their own color, what is already fitted muted
gray, and anything in the line of sight ghosted at low opacity, with a small legend. Parts outside the still's region
of interest are left out. Labels are drawn after the render at 28 px or more on a 1300 x 880 picture.
"""
from __future__ import annotations

import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ES = HERE.parent
sys.path.insert(0, os.environ.get("ES_DIR", str(ES)))     # es.py: the every-step folder (ES_DIR to point elsewhere)
from es import heavy_slot, pr_file, FONT, FONTB, BG, FG, DIM  # noqa: E402

WORK = Path("/tmp/es/ch3/work")
OUT = HERE / "assets"
W, H, SS = 1300, 880, 2                       # picture size, supersampling

ACTIVE, FIX, MUTE, GHOST = "#f0883e", "#ffd33d", "#59616b", "#8b949e"


# ------------------------------------------------------------------------------------------------ the caches
def _tess(name, pid, sub, group, color, shape, role=""):
    try:
        vs, ts = shape.tessellate(0.4, 0.5)
    except Exception:  # noqa: BLE001
        return None
    if not ts:
        return None
    return dict(name=name, pid=pid, sub=sub, group=group, color=color, role=role,
                V=np.array([(v.x, v.y, v.z) for v in vs], np.float32), F=np.array(ts, np.int32).reshape(-1, 3))


def _ft_model(ft: Path):
    for d in (ft / "cad", ft, ft.parent / "cad"):
        sys.path.insert(0, str(d))
    import ft_model as M  # noqa: E402
    return M


def build_cache(kind: str):
    """Tessellate one model state into WORK/mesh-<kind>.pkl (slow: 1-3 min each)."""
    out = []
    if kind == "S1":
        M = _ft_model(ROOT / "desktop-lpbf/fast-track")
        for p in M.build("S1"):
            m = _tess(p.name, p.pid, p.sub, p.group, p.color, p.shape)
            if m:
                out.append(m)
    elif kind == "t3":
        M = _ft_model(ROOT / "desktop-lpbf/fast-track")
        for p in M.build("FT-1", bed="t3"):
            m = _tess(p.name, p.pid, p.sub, p.group, p.color, p.shape)
            if m:
                out.append(m)
    elif kind == "tall":
        # open PR 562 at its pinned head: its own ft_model and tall_module.py
        # (tall_module.py puts its own fast-track/cad and build-modules on sys.path and imports ft_model as M;
        # the whole PR 562 checkout must be there, so this needs /tmp/pr/562 at the pinned head)
        tm_path = pr_file(562, "desktop-lpbf/fast-track/build-modules/cad/tall_module.py")
        sys.path.insert(0, str(tm_path.parent))
        import tall_module as T  # noqa: E402
        keep, dropped = T.context()          # FT-1 (Ø40 bed) less the replaced parts, the port cut in deck and box
        dropped = set(dropped)
        for p in T.M.build("FT-1", bed="d40"):
            if p.name in dropped:
                m = _tess(p.name, p.pid, p.sub, p.group, p.color, p.shape, "old")
                if m:
                    out.append(m)
        for p in keep:
            m = _tess(p.name, p.pid, p.sub, p.group, p.color, p.shape)
            if m:
                out.append(m)
        for p in T.new_parts("top"):
            m = _tess(p.name, p.pid, "new", "", p.color, p.shape, "new-" + p.role)
            if m:
                out.append(m)
    else:
        raise SystemExit(f"no cache kind {kind}")
    WORK.mkdir(parents=True, exist_ok=True)
    pickle.dump(out, open(WORK / f"mesh-{kind}.pkl", "wb"))
    return out


_CACHE: dict = {}


def parts_of(kind: str):
    if kind not in _CACHE:
        p = WORK / f"mesh-{kind}.pkl"
        _CACHE[kind] = pickle.load(open(p, "rb")) if p.exists() else build_cache(kind)
    return _CACHE[kind]


# ------------------------------------------------------------------------------------------------ selectors
def has(*keys):
    return lambda m: any(m["name"].startswith(k) for k in keys)


def contains(*keys):
    return lambda m: any(k in m["name"] for k in keys)


def pid(*ps):
    return lambda m: m["pid"] in ps


def role(*rs):
    return lambda m: m.get("role", "") in rs


def AND(*fs):
    return lambda m: all(f(m) for f in fs)


ANY = lambda m: True  # noqa: E731
OLD = role("old")
BENCH_TOP = has("Bench top")
FRAME_BASE = has("T-slot base and support rails", "Gantry uprights")
BOX = has("Saginaw SCE-16EL1208SSLP 304 box")
DECK = has("Deck plate, 306")
LIDSTUFF = has("Box door", "Inner clamp ring", "Window", "Cover-slide", "Cover slide", "Beam tube", "Quarter-turn",
               "Concealed hinges", "Poured-in-place", "Lid interlock")
DRIVE_STATIC = role("new-drive")
DRIVE_MOVING = AND(role("new-moving"), has("MGN12H", "Carriage arm", "SFU1204 nut", "Rod clamp", "Module plug"))
TALL_MODULE = AND(role("new-module", "new-moving"), contains("Tall", "Rod", "Rope wiper", "Gland cap"))

# ------------------------------------------------------------------------------------------------ v1's #409 stills
STILLS = {
    "b10-knee-braces.png": dict(
        cache="S1", stamp="ft_model.py S1, after #409 (model)",
        title="B10: eight base-frame knee braces",
        sub="two at each support post, 2 × M8 × 16 SHCS each into T-nuts",
        roles=[("active", has("Base-frame knee braces:")),
               ("fix", has("Base-frame knee brace screws", "Base-frame knee brace T-nuts")),
               ("mate", FRAME_BASE),
               ("mute", BENCH_TOP),
               ("mute", pid("E4", "B2", "B3")),
               ("ghost", ANY)],
        focal=(-28, 45, -170), eye=(-700, -1150, 520), angle=30,
        calls=[("knee brace (8)", has("Base-frame knee braces:"), (230, 230)),
               ("M8 × 16 + T-nut (16)", has("Base-frame knee brace screws"), (1010, 650)),
               ("base rail", has("T-slot base and support rails"), (720, 200))]),
    "b2-b3-feet.png": dict(
        cache="S1", stamp="ft_model.py S1, after #409 (model)",
        title="B2 and B3: the frame bolted through the bench",
        sub="bench top drawn see-through, so the bolts and nuts under it show",
        roles=[("active", has("Front-post foot plates", "Front-post brackets on the foot plates")),
               ("fix", pid("B2", "B3")),
               ("mate", FRAME_BASE),
               ("ghost2", BENCH_TOP),
               ("mute", pid("E4", "B10")),
               ("ghost", ANY)],
        focal=(-30, -20, -280), eye=(520, -1250, 330), angle=30,
        calls=[("foot plate, 5/8 in. (2)", has("Front-post foot plates"), (230, 300)),
               ("M8 × 80 through-bolts (8)", has("Foot-plate through-bolts"), (300, 700)),
               ("M6 hold-downs up into the rails (6)", has("Base-frame hold-down:"), (900, 680))]),
    "b4-chocks.png": dict(
        cache="S1", stamp="ft_model.py S1, after #409 (model)",
        title="B4: chocks around the laser",
        sub="6061 angle, 2 mm off the chassis; laser drawn see-through",
        roles=[("active", has("Laser chocks")),
               ("fix", has("Laser chock screws")),
               ("ghost3", has("IPG YLR-400")),
               ("mute", BENCH_TOP),
               ("ghost", ANY)],
        focal=(-600, 175, -240), eye=(-1150, -900, 650), angle=30,
        calls=[("chock (6)", has("Laser chocks"), (250, 250)),
               ("screws into bench inserts (12)", has("Laser chock screws"), (850, 700)),
               ("laser chassis, see-through", has("IPG YLR-400"), (900, 180))]),
    "b9-cabinet-stand.png": dict(
        cache="S1", stamp="ft_model.py S1, after #409 (model)",
        title="B9: the cabinet stand's base plates",
        sub="cabinet and bench top drawn see-through; 12 × M8 × 80 through the bench",
        roles=[("active", has("Cabinet stand base plates", "Cabinet stand brackets on the base plates")),
               ("fix", pid("B9")),
               ("mate", has("Cabinet stand: two 30 mm T-slot uprights", "Cabinet table (#408): two 30 mm")),
               ("ghost2", BENCH_TOP),
               ("mute", pid("C6b")),
               ("ghost", ANY)],
        focal=(520, 90, -230), eye=(1250, -950, 450), angle=30,
        calls=[("base plate, 1/2 in. (4)", has("Cabinet stand base plates"), (230, 300)),
               ("M8 × 80 through-bolts (12)", has("Cabinet stand base plate through-bolts"), (330, 700)),
               ("stand upright", has("Cabinet stand: two 30 mm T-slot uprights"), (1000, 200))]),
}

# ------------------------------------------------------------------------------------------------ v2's stills
TALL = "PR 562's tall_module.py: FT-1, Ø40 bed, Ø57 port, BYU drive (model)"
T3S = "ft_model.py FT-1, bed='t3' (model)"
# the bench-top opening PR 562's CAD asks for: x -112 to +29, y ±59 about the well's axis, at the top (z -272.6)
OPENING = dict(x=(-112.0, 29.0), y=(-59.0, 59.0), z=-272.6)

STILLS.update({
    "drive-hanger.png": dict(
        cache="tall", stamp=TALL, roi=((-400, -250, -460), (300, 300, 40)),
        title="The drive hangs from the support rails",
        sub="hanger plate across both rails, the tower plate under it (1/2 in. 6061, A43)",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Drive hanger plate", "Drive tower plate")),
               ("mate", FRAME_BASE),
               ("ghost2", BOX), ("mute", DECK), ("ghost2", BENCH_TOP),
               ("hide", role("new-moving", "new-module", "new-interface")), ("hide", DRIVE_STATIC),
               ("ghost", ANY)],
        focal=(-120, 45, -200), eye=(-900, -1000, 160), angle=30,
        calls=[("hanger plate", has("Drive hanger plate"), (300, 250)),
               ("tower plate", has("Drive tower plate"), (330, 690)),
               ("support rail", has("T-slot base and support rails"), (1000, 260))]),
    "drive-screw.png": dict(
        cache="tall", stamp=TALL, roi=((-300, -150, -460), (200, 250, 40)),
        title="Rails, screw and its two supports",
        sub="drawn with the BK10 on top; the plan flips the kit, BK10 and motor at the bottom",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("MGN12 rail bases", "MGN12 rails", "SFU1204 ball screw")),
               ("fix", has("BK10", "BF10")),
               ("ghost3", has("Drive hanger plate", "Drive tower plate")),
               ("hide", role("new-moving", "new-module", "new-interface")), ("hide", DRIVE_STATIC),
               ("ghost2", BOX), ("ghost2", BENCH_TOP), ("mute", FRAME_BASE),
               ("ghost", ANY)],
        focal=(-75, 0, -215), eye=(560, -760, 110), angle=30,
        calls=[("BK10 fixed support", has("BK10"), (260, 230)),
               ("SFU1204 screw, 250 mm", has("SFU1204 ball screw"), (250, 470)),
               ("MGN12 rails, 200 mm (2)", has("MGN12 rails"), (1010, 400)),
               ("BF10 floating support", has("BF10"), (330, 720))]),
    "drive-carriage.png": dict(
        cache="tall", stamp=TALL, roi=((-300, -150, -460), (200, 250, 40)),
        title="The carriage arm reaches under the well",
        sub="carriage plate, nut bracket and arm in one piece, on two MGN12H carriages",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Carriage arm")),
               ("fix", has("MGN12H", "SFU1204 nut")),
               ("mute", DRIVE_STATIC),
               ("mate", AND(role("new-moving"), has("Rod, 1/2", "Rod clamp"))),
               ("ghost3", AND(role("new-module"), contains("Tall"))),
               ("hide", role("new-moving", "new-module", "new-interface")),
               ("ghost2", BOX), ("ghost2", BENCH_TOP), ("mute", FRAME_BASE),
               ("ghost", ANY)],
        focal=(-45, 0, -160), eye=(-450, -900, 160), angle=30,
        calls=[("carriage arm, 1/2 in. 6061", has("Carriage arm"), (1000, 640)),
               ("SFU1204 nut", has("SFU1204 nut"), (240, 650)),
               ("MGN12H carriages (2)", has("MGN12H"), (260, 300)),
               ("rod", has("Rod, 1/2"), (1030, 280))]),
    "drive-motor.png": dict(
        cache="tall", stamp=TALL, roi=((-300, -150, -480), (200, 250, 40)),
        title="Motor, coupler and bracket under the screw",
        sub="closed-loop NEMA 17 with its encoder; it hangs 157 mm under the bench top",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Closed-loop NEMA 17", "Motor bracket")),
               ("fix", has("Jaw coupler")),
               ("mute", DRIVE_STATIC), ("mute", DRIVE_MOVING),
               ("hide", role("new-moving", "new-module", "new-interface")),
               ("ghost2", BENCH_TOP), ("ghost2", BOX), ("mute", FRAME_BASE),
               ("ghost", ANY)],
        focal=(-75, 0, -330), eye=(-700, -900, -60), angle=30,
        calls=[("closed-loop NEMA 17", has("Closed-loop NEMA 17"), (300, 720)),
               ("jaw coupler", has("Jaw coupler"), (1010, 620)),
               ("motor bracket", has("Motor bracket"), (1000, 460)),
               ("bench top, see-through", BENCH_TOP, (1000, 250))]),
    "drive-clamp.png": dict(
        cache="tall", stamp=TALL, roi=((-200, -150, -300), (150, 200, 40)),
        title="Rod clamp and module plug",
        sub="a split collar on the rod's end; the plug carries heat, thermocouples and the ID",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Rod clamp")),
               ("fix", has("Module plug")),
               ("mate", has("Rod, 1/2", "Rod's potted lead plug")),
               ("mute", has("Carriage arm", "MGN12H", "SFU1204 nut")),
               ("mute", DRIVE_STATIC),
               ("ghost3", role("new-module", "new-interface")),
               ("hide", role("new-moving")),
               ("ghost2", BOX), ("ghost2", BENCH_TOP),
               ("ghost", ANY)],
        focal=(-10, 10, -160), eye=(380, -650, -90), angle=30,
        calls=[("split collar Ø32 × 20", has("Rod clamp"), (1000, 650)),
               ("module plug (A41)", has("Module plug"), (300, 300)),
               ("rod, 1/2 in. 304 tube", has("Rod, 1/2"), (1010, 260)),
               ("carriage arm", has("Carriage arm"), (280, 700))]),
    "bench-opening.png": dict(
        cache="tall", stamp=TALL, roi=((-500, -300, -480), (350, 350, 40)), opening=True,
        title="The bench-top opening for the drive",
        sub="at least 141 × 117 mm: x −112 to +29, y ±59 about the well's axis",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Closed-loop NEMA 17", "Jaw coupler", "Motor bracket", "BF10")),
               ("mute", DRIVE_STATIC), ("mute", DRIVE_MOVING),
               ("mute", role("new-module", "new-interface", "new-moving")),
               ("ghost2", BENCH_TOP), ("ghost2", BOX), ("mute", FRAME_BASE), ("mute", DECK),
               ("ghost", ANY)],
        focal=(-40, 0, -300), eye=(-520, -1100, 250), angle=32,
        calls=[("opening, 141 × 117 mm", "opening", (1000, 330)),
               ("motor: 157 mm under the top", has("Closed-loop NEMA 17"), (330, 760)),
               ("bench top (see-through)", BENCH_TOP, (260, 240))]),
    "port-57.png": dict(
        cache="tall", stamp=TALL, roi=((-260, -150, -120), (220, 250, 60)),
        title="The Ø57 port through the deck and box floor",
        sub="four tapped holes and two dowel holes round it; the tall tube passes with 2.5 mm a side",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", DECK),
               ("ghost2", BOX),
               ("ghost3", role("new-module", "new-moving")),
               ("mute", has("Macor standoffs")),
               ("hide", role("new-drive", "new-interface")),
               ("ghost", ANY)],
        focal=(-10, 30, -58), eye=(-200, -380, 640), angle=30,
        calls=[("deck plate (MK-01)", DECK, (250, 250)),
               ("Ø57 port", has("Tall Ø40 well top"), (1000, 300)),
               ("box floor", BOX, (1000, 700))]),
    "port-plate-t.png": dict(
        cache="tall", stamp=TALL, roi=((-200, -200, -300), (200, 250, 10)),
        title="Port plate T seals the tall tube from below",
        sub="Ø100 × 20 6061 ring, two radial FKM O-rings on the Ø52, 4 × M5 and 2 Ø6 dowels",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Port plate T")),
               ("mate", has("Tall Ø40 well top")),
               ("mute", BOX),
               ("ghost3", DECK),
               ("mute", has("Tall Ø40 gland cap", "Gland cap purge")),
               ("hide", role("new-drive", "new-moving")),
               ("hide", BENCH_TOP), ("mute", FRAME_BASE),
               ("ghost", ANY)],
        focal=(0, 0, -90), eye=(-420, -620, -330), angle=30,
        calls=[("port plate T", has("Port plate T"), (300, 300)),
               ("tall tube, Ø52", has("Tall Ø40 well top"), (1000, 620)),
               ("box floor", BOX, (1000, 260))]),
    "tall-well.png": dict(
        cache="tall", stamp=TALL, roi=((-200, -150, -200), (200, 250, 60)),
        title="Tall Ø40 module: well top and tube, one piece",
        sub="6061, bored Ø40.00 to 147 mm below the powder plane, on the four Macor standoffs",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Tall Ø40 well top and Ø52 tube")),
               ("fix", has("Tall Ø40 well-top heaters")),
               ("mate", has("Macor standoffs")),
               ("ghost3", DECK), ("ghost2", BOX),
               ("hide", role("new-drive", "new-moving", "new-interface")),
               ("hide", has("Tall Ø40 gland cap", "Gland cap purge")),
               ("ghost", ANY)],
        focal=(0, 0, -60), eye=(-480, -700, 360), angle=30,
        calls=[("well top + Ø52 tube (MK-40)", has("Tall Ø40 well top and Ø52 tube"), (1000, 640)),
               ("well-top heaters", has("Tall Ø40 well-top heaters"), (280, 260)),
               ("Macor standoffs (4)", has("Macor standoffs"), (260, 640))]),
    "tall-plate.png": dict(
        cache="tall", stamp=TALL, roi=((-200, -150, -220), (200, 250, 60)),
        title="Tall Ø40: plate stack and rod, down the bore",
        sub="Ø39.6 substrate and heater plate, rope wiper, the 1/2 in. rod potted at both ends",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Tall Ø40 substrate", "Tall Ø40 heater plate")),
               ("fix", has("Rope wiper on the Ø39.6", "Rod's potted lead plug")),
               ("mate", has("Rod, 1/2")),
               ("ghost3", has("Tall Ø40 well top and Ø52 tube")),
               ("hide", role("new-drive", "new-moving", "new-interface")),
               ("hide", DECK), ("hide", BOX), ("hide", has("Macor")),
               ("ghost", ANY)],
        focal=(0, 0, -80), eye=(-420, -640, 260), angle=30,
        calls=[("substrate + heater plate, Ø39.6", has("Tall Ø40 heater plate"), (1000, 250)),
               ("rope wiper", has("Rope wiper on the Ø39.6"), (280, 250)),
               ("rod, 1/2 × 0.035 in. 304", has("Rod, 1/2"), (1000, 640)),
               ("tube, see-through", has("Tall Ø40 well top and Ø52 tube"), (300, 640))]),
    "tall-gland.png": dict(
        cache="tall", stamp=TALL, roi=((-200, -200, -260), (200, 250, 10)),
        title="Tall Ø40: the gland cap under the tube",
        sub="two AS568-112 FKM rod seals; its purge port on the underside, plugged",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Tall Ø40 gland cap")),
               ("fix", has("Gland cap purge fitting")),
               ("mate", has("Tall Ø40 well top and Ø52 tube", "Rod, 1/2")),
               ("mute", has("Port plate T")),
               ("ghost2", BOX),
               ("hide", role("new-drive")), ("hide", AND(role("new-moving"), has("MGN12H", "Carriage arm",
                                                                                 "SFU1204 nut", "Module plug"))),
               ("hide", BENCH_TOP), ("hide", DECK),
               ("ghost", ANY)],
        focal=(0, 10, -140), eye=(-380, -600, -250), angle=30,
        calls=[("gland cap (MK-40)", has("Tall Ø40 gland cap"), (1000, 640)),
               ("purge port, plugged (A50)", has("Gland cap purge fitting"), (300, 700)),
               ("port plate T", has("Port plate T"), (300, 260))]),
    "shallow-d40.png": dict(
        cache="tall", stamp="ft_model.py FT-1, Ø40 bed (the 'old' parts in PR 562's model) (model)",
        roi=((-200, -150, -200), (200, 250, 60)),
        title="Shallow Ø40 module: the FT-0 cassette, on the drive",
        sub="MK-03 well, Ø39.8 plate stack, rod; MK-07 skipped: port plate S (not drawn) replaces it",
        roles=[("hide", LIDSTUFF),
               ("active", AND(OLD, has("Well block, Ø40.00", "Heater plate Ø39.8", "Substrate disc Ø39.8"))),
               ("fix", AND(OLD, has("Well-block heaters", "Plate heaters, 2", "Fibreglass rope wiper",
                                    "Rod gland plate", "Gland screws", "Gland O-rings"))),
               ("mate", AND(OLD, has("Piston rod", "Potted lead plug"))),
               ("mute", has("Macor standoffs", "Overflow cup")),
               ("hide", OLD), ("hide", role("new-drive", "new-moving", "new-module", "new-interface")),
               ("ghost3", DECK), ("ghost2", BOX),
               ("ghost", ANY)],
        focal=(0, 0, -50), eye=(-480, -700, 330), angle=30,
        calls=[("well block, Ø40.00 bore (MK-03)", has("Well block, Ø40.00"), (1000, 260)),
               ("heater plate + substrate, Ø39.8", has("Heater plate Ø39.8"), (290, 240)),
               ("rod (MK-06)", has("Piston rod"), (300, 680)),
               ("MK-07 as v4 draws it (skipped)", has("Rod gland plate"), (1000, 680))]),
    "t3-module.png": dict(
        cache="t3", stamp=T3S, roi=((-260, -150, -200), (220, 250, 60)),
        title="T3 module: Xometry's block and the platen",
        sub="112.2 × 51.2 R5 bore, 8 cartridges, the 120 mm nozzle and the two-port collector",
        roles=[("hide", LIDSTUFF),
               ("active", has("Well block 136", "Heater plate 112", "Substrate 112")),
               ("fix", has("Well-block heaters, 4", "Plate heaters, 4", "Fiberglass rope wiper, round the T3",
                           "Dowel pins Ø4", "Substrate screws, M3 x 25")),
               ("mate", has("Slot nozzle 120", "Exhaust collector 125", "PEEK base plate", "Porous strip",
                            "Deflector pin", "Exhaust collector's")),
               ("mute", has("Macor standoffs under the T3", "Overflow cup, T3")),
               ("ghost3", DECK), ("ghost2", BOX),
               ("hide", has("Zaber X-VSR20A", "X-VSR20A", "Piston-stage", "Bracket-plate", "Rod-end", "Lead ")),
               ("ghost", ANY)],
        focal=(0, 5, -20), eye=(-290, -430, 250), angle=30,
        calls=[("T3 block (MK-24)", has("Well block 136"), (1010, 700)),
               ("slot nozzle, 120 × 4 mm (MK-27)", has("Slot nozzle 120"), (300, 660)),
               ("collector, two ports (MK-27)", has("Exhaust collector 125"), (1000, 220)),
               ("platen (MK-25, MK-26)", has("Substrate 112"), (300, 230))]),
    "nozzle-collector.png": dict(
        cache="tall", stamp=TALL, roi=((-260, -150, -80), (220, 250, 60)),
        title="Ø40 cross-flow: slot nozzle and collector",
        sub="a 45 × 4 mm slot nozzle at the plate's edge, the collector opposite (MK-11)",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Slot nozzle 45", "Exhaust collector (MK-11)")),
               ("fix", has("Argon feed reducer", "Argon feed tube to the nozzle", "Exhaust hose to the HEPA",
                           "Exhaust line: SS-810")),
               ("mute", has("Tall Ø40 well top and Ø52 tube", "Tall Ø40 substrate")),
               ("mute", has("Macor standoffs", "Overflow cup", "Argon feed bulkhead", "Exhaust bulkhead")),
               ("ghost3", DECK), ("ghost2", BOX),
               ("hide", role("new-drive", "new-interface")),
               ("ghost", ANY)],
        focal=(-10, -5, -5), eye=(-210, -340, 250), angle=30,
        calls=[("slot nozzle, 45 × 4 mm", has("Slot nozzle 45"), (1010, 700)),
               ("exhaust collector", has("Exhaust collector (MK-11)"), (1000, 220)),
               ("feed tube, 1/4 in.", has("Argon feed tube to the nozzle"), (280, 260))]),
    "box-screws.png": dict(
        cache="tall", stamp=TALL, roi=((-330, -180, -120), (280, 260, 170)),
        title="The box screwed to the support rails",
        sub="4 × M6 × 12 button heads on bonded sealing washers, through the box's back, 2 a rail",
        roles=[("hide", OLD), ("hide", LIDSTUFF),
               ("active", has("Box mounting screws")),
               ("ghost2", BOX),
               ("mute", has("T-slot base and support rails")),
               ("hide", role("new-drive", "new-interface", "new-moving", "new-module")),
               ("ghost", ANY)],
        focal=(-30, 45, -60), eye=(-420, -560, 620), angle=30,
        calls=[("4 × M6 × 12, on sealing washers", has("Box mounting screws"), (300, 190)),
               ("support rails", has("T-slot base and support rails"), (1000, 720)),
               ("box (see-through)", BOX, (1000, 190))]),
})

STYLE = {"active": (ACTIVE, 1.0), "fix": (FIX, 1.0), "mate": (None, 1.0), "mute": (MUTE, 1.0),
         "ghost": (GHOST, 0.10), "ghost2": ("#c8b28a", 0.22), "ghost3": ("#e6e8ea", 0.22)}
OUTLINE = {"ghost2", "ghost3"}                 # occluders that also get their outline drawn


def poly(m):
    import pyvista as pv
    F = np.hstack([np.full((len(m["F"]), 1), 3, np.int32), m["F"]]).ravel()
    return pv.PolyData(m["V"].astype(np.float64), F)


BARY = np.array([(0.5, 0), (0, 0.5), (0.5, 0.5), (1 / 3, 1 / 3), (0.25, 0), (0.75, 0), (0, 0.25), (0, 0.75),
                 (0.25, 0.75), (0.75, 0.25)])


def sample(m):
    """Points spread over a part's triangles (a long extrusion has vertices only at its ends)."""
    V = m["V"].astype(float)
    a, b, c = V[m["F"][:, 0]], V[m["F"][:, 1]], V[m["F"][:, 2]]
    pts = [V] + [a + (b - a) * t + (c - a) * u for t, u in BARY]
    return np.vstack(pts)


def in_roi(m, roi):
    if not roi:
        return True
    lo, hi = np.array(roi[0], float), np.array(roi[1], float)
    a, b = m["V"].min(0), m["V"].max(0)
    return bool(np.all(b >= lo) and np.all(a <= hi))


def opening_pts():
    o = OPENING
    xs = np.linspace(o["x"][0], o["x"][1], 30)
    ys = np.linspace(o["y"][0], o["y"][1], 30)
    pts = [(x, o["y"][0], o["z"]) for x in xs] + [(x, o["y"][1], o["z"]) for x in xs] + \
          [(o["x"][0], y, o["z"]) for y in ys] + [(o["x"][1], y, o["z"]) for y in ys]
    return np.array(pts, float)


def render(name, cfg):
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    parts = parts_of(cfg["cache"])
    pl = pv.Plotter(off_screen=True, window_size=(W * SS, H * SS))
    pl.set_background(BG)
    # no depth peeling: under Xvfb's Mesa it drops translucent actors altogether (checked 2026-12-16)
    groups: dict = {}
    for m in parts:
        if not in_roi(m, cfg.get("roi")):
            continue
        for rl, sel in cfg["roles"]:
            if sel(m):
                groups.setdefault(rl, []).append(m)
                break
    for rl in ("ghost", "ghost2", "ghost3", "mute", "mate", "fix", "active"):
        col, op = STYLE[rl]
        for m in groups.get(rl, []):
            c = col or m["color"]
            mesh = poly(m)
            pl.add_mesh(mesh, color=c, opacity=op, smooth_shading=False, specular=0.25 if op == 1 else 0.0,
                        show_edges=False, lighting=True)
            if rl in OUTLINE:
                pl.add_mesh(mesh.extract_feature_edges(40, boundary_edges=True, non_manifold_edges=False,
                                                       manifold_edges=False), color=c, opacity=0.8, line_width=3)
    if cfg.get("opening"):
        o = OPENING
        box = pv.Box(bounds=(o["x"][0], o["x"][1], o["y"][0], o["y"][1], o["z"] - 44.4, o["z"]))
        pl.add_mesh(box.extract_feature_edges(40), color=ACTIVE, line_width=6)
    f = np.array(cfg["focal"], float)
    pl.camera.focal_point = tuple(f)
    pl.camera.position = tuple(f + np.array(cfg["eye"], float))
    pl.camera.up = (0, 0, 1)
    pl.camera.view_angle = cfg["angle"]
    pl.render()
    img = Image.fromarray(pl.screenshot(return_img=True)).resize((W, H), Image.LANCZOS)
    cam = pl.renderer.GetActiveCamera()
    Mx = cam.GetCompositeProjectionTransformMatrix(W / H, -1, 1)
    Mn = np.array([[Mx.GetElement(i, j) for j in range(4)] for i in range(4)])
    pts = []
    for text, sel, (lx, ly) in cfg["calls"]:
        if sel == "opening":
            V = opening_pts()
        else:
            cand = [m for m in parts if sel(m) and in_roi(m, cfg.get("roi"))]
            if not cand:
                print(f"  {name}: no part for the call-out {text!r}", file=sys.stderr)
                continue
            V = np.vstack([sample(m) for m in cand])
        P = np.c_[V, np.ones(len(V))] @ Mn.T
        ndc = P[:, :3] / P[:, 3:4]
        xy = np.c_[(ndc[:, 0] + 1) / 2 * W, (1 - (ndc[:, 1] + 1) / 2) * H]
        d2 = ((xy - (lx, ly)) ** 2).sum(1)
        d2[(xy[:, 0] < 10) | (xy[:, 0] > W - 10) | (xy[:, 1] < 120) | (xy[:, 1] > H - 112)] = np.inf  # on screen
        k = int(np.argmin(d2))
        if not np.isfinite(d2[k]):
            print(f"  {name}: call-out {text!r} is off screen", file=sys.stderr)
            continue
        pts.append((text, tuple(xy[k]), (lx, ly)))
    pl.close()

    band = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle([0, 0, W, 112], fill=(13, 17, 23, 205))
    bd.rectangle([0, H - 104, W, H], fill=(13, 17, 23, 205))
    img = Image.alpha_composite(img.convert("RGBA"), band).convert("RGB")
    d = ImageDraw.Draw(img)
    ft = ImageFont.truetype(FONTB, 34)
    fs = ImageFont.truetype(FONT, 28)
    fl = ImageFont.truetype(FONT, 28)
    d.text((28, 22), cfg["title"], font=ft, fill=FG)
    sub = cfg["sub"]
    while d.textlength(sub, font=fs) > W - 56 and len(sub) > 10:
        sub = sub[:-2]
    d.text((28, 66), sub if sub == cfg["sub"] else sub.rstrip() + "…", font=fs, fill=DIM)
    for text, (x, y), (lx, ly) in pts:
        tw = d.textlength(text, font=fl)
        bx = lx - tw / 2 - 12
        bx = min(max(bx, 12), W - tw - 36)
        d.line([(x, y), (bx + tw / 2 + 12, ly)], fill=FG, width=3)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=FG)
        d.rounded_rectangle([bx, ly - 22, bx + tw + 24, ly + 22], radius=8, fill="#161b22", outline=FG, width=2)
        d.text((bx + 12, ly - 17), text, font=fl, fill=FG)
    # legend
    leg = [(ACTIVE, "fitted now"), (FIX, "its screws, seals"), (MUTE, "fitted before"), (GHOST, "see-through")]
    x0, y0 = 28, H - 92
    x = x0
    for col, lab in leg:
        d.rectangle([x, y0 + 8, x + 30, y0 + 38], fill=col if col != GHOST else None, outline=col, width=3)
        d.text((x + 40, y0 + 4), lab, font=fs, fill=FG)
        x += 40 + d.textlength(lab, font=fs) + 34
    d.text((x0, y0 + 50), cfg.get("stamp", ""), font=ImageFont.truetype(FONT, 24), fill=DIM)
    OUT.mkdir(exist_ok=True)
    img.save(OUT / name, optimize=True)
    return OUT / name


def main():
    import pyvista as pv
    if not os.environ.get("DISPLAY"):
        pv.start_xvfb()
    only = sys.argv[1:]
    with heavy_slot("ch3 stills"):
        t = time.time()
        for name, cfg in STILLS.items():
            if only and name not in only:
                continue
            if not only and cfg["cache"] == "S1" and (OUT / name).exists():
                continue                    # v1's four #409 stills: unchanged in v2, kept as committed
            print("wrote", render(name, cfg).relative_to(ROOT), round(time.time() - t, 1), "s", flush=True)


if __name__ == "__main__":
    main()
