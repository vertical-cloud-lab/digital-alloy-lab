"""Four angle brackets MK-09c in one vise: G54-G57 (issue 486; every-step video beat 2.0021).

fab/gcode/MK-09c_A.ngc and _B.ngc drill one bracket. The fab plan holds them "four at a time on a stop", which needs
a work offset per bracket. Here the four sawn brackets stand end to end along Y in one vise, clamped as a stack
across their sawn ends (the jaws close along Y), so a bracket a little long or short still gets clamped; each
leg B's outer face lies against a stop bar along Y, so they line up in X. Each program runs the one-bracket moves
(the Haas post of the voxel-checked program, haas/O10931 and O10932) four times, under G54, G55, G56 and G57.

The offsets (both setups): G54 on the front bracket (nearest the operator) as the setup sheet gives it, and
  G55 = G54 + Y30.000, G56 = G54 + Y60.000, G57 = G54 + Y90.000 (X and Z the same as G54).
The brackets are sawn 30 long; if one is more than 0.3 mm off, touch off that bracket's front end and its offset
moves with it. The holes are clearance holes at mid-length, so 0.5 mm along the bracket does not matter; the hole
spacing inside each bracket comes from the program.

    python3 desktop-lpbf/fast-track/shop/programs/brackets4.py   -> haas/O10936_MK-09c_A4.nc, haas/O10937_MK-09c_B4.nc,
                                                                    out/brackets4.png, out/brackets4.json
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import haas_post as HP  # noqa: E402

PITCH = 30.0                       # the brackets' sawn length (fab/parts.py mk09_angles: hgt 30)
OFFSETS = [("G54", 0.0), ("G55", PITCH), ("G56", 2 * PITCH), ("G57", 3 * PITCH)]
PROGS = [("MK-09c_A", "O10936", "MK-09c_A4",
          "LEG A FLAT ON PARALLELS THAT CLEAR X 11-34 [THE DRILL EXITS 2.2 BELOW LEG A], LEG B UP AT X 0-4.8 "
          "AGAINST A STOP BAR ALONG Y"),
         ("MK-09c_B", "O10937", "MK-09c_B4",
          "LEG B FLAT ON PARALLELS THAT CLEAR X 18-26 [THE DRILL EXITS 2.4 BELOW LEG B], LEG A UP AT X 0-4.8 "
          "AGAINST A STOP BAR ALONG Y")]


def four(single_text, onum, name, hold):
    """the one-bracket Haas program -> the same moves under G54..G57"""
    lines = single_text.splitlines()
    out = []
    i = 0
    # header: retitle, add the offsets
    while not lines[i].startswith("G00 G17"):
        ln = lines[i]
        if re.match(r"O\d{5} ", ln):
            ln = "%s (%s FOUR BRACKETS END TO END IN ONE VISE, G54-G57)" % (onum, name.upper())
        elif ln.startswith("(HOLD:"):
            ln = "(HOLD: FOUR BRACKETS END TO END ALONG Y, CLAMPED AS A STACK ACROSS THEIR SAWN ENDS)"
        elif ln.startswith("(SETUP:"):
            ln = "(SETUP: AS %s, FOUR TIMES)" % name[:-1].upper()
        elif ln.startswith("(RUN TIME"):
            t = float(re.search(r"RUN TIME ([\d.]+)", ln).group(1))
            ln = "(RUN TIME %.2f MIN FOR FOUR [ONE: %.2f], NO TOOL CHANGES)" % (4 * t, t)
        elif ln.startswith("(  CHANGES])") and out and out[-1].startswith("(RUN TIME"):
            i += 1
            continue
        out.append(ln)
        i += 1
    out += HP.wrap_comment(hold)
    out += HP.wrap_comment("WORK OFFSETS: G54 ON THE FRONT BRACKET AS ABOVE; G55 = G54 + Y30.000, G56 = G54 + Y60.000, "
                           "G57 = G54 + Y90.000, X AND Z AS G54. A BRACKET MORE THAN 0.3 OFF 30.0: TOUCH OFF ITS "
                           "FRONT END FOR ITS OWN OFFSET")
    out.append(lines[i])                     # safe start
    i += 1
    # tool sections: N.. / T M06 / (ops) / M08 / G00 G90 G54 X Y S M03 / G43 H Z / body ... until next N or the end
    end_i = next(k for k in range(len(lines) - 1, -1, -1) if lines[k].startswith("M05"))
    while i < end_i:
        ln = lines[i]
        out.append(ln)
        if ln.startswith("G43 H"):
            z_clear = float(re.search(r"Z([-\d.]+)", ln).group(1))
            first_xy = next(o for o in reversed(out) if o.startswith("G00 G90 G54"))
            xy = " ".join(w for w in first_xy.split() if w[0] in "XY")
            j = i + 1
            body = []
            while j < end_i and not lines[j].startswith("N") and not lines[j].startswith("M09"):
                body.append(lines[j])
                j += 1
            for k, (g, dy) in enumerate(OFFSETS):
                if k:
                    out.append("(BRACKET %d: %s)" % (k + 1, g))
                    out.append("G00 Z%s" % HP.fnum(z_clear))
                    out.append("G00 %s %s" % (g, xy))
                else:
                    out.append("(BRACKET 1: G54)")
                out += body
            out.append("G00 Z%s" % HP.fnum(z_clear))
            out.append("G00 G54")
            i = j
            continue
        i += 1
    out += lines[end_i:]
    return "\n".join(out) + "\n"


def check(single_text, four_text):
    """each bracket's cutting moves = the single program's, shifted by its offset"""
    one = [m for m in HP.expand_moves(single_text) if m[0] != "rapid"]
    # expand the four-offset text bracket by bracket: split it at the offset changes
    res = []
    parts = re.split(r"\(BRACKET \d: (G5\d)\)", four_text)
    for g, chunk in zip(parts[1::2], parts[2::2]):
        mv = [m for m in HP.expand_moves(chunk) if m[0] != "rapid"]
        # the first move of each chunk starts from an unknown point: compare end points and feeds
        ok = len(mv) == len(one) and all(abs(a[2][q] - b[2][q]) < 1e-6 for a, b in zip(mv, one) for q in range(3)) \
            and all((a[3] or 0) == (b[3] or 0) for a, b in zip(mv, one))
        res.append(dict(offset=g, cutting_moves=len(mv), same_as_single=ok))
    return res


def plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, (src, onum, name, hold) in zip(axs, PROGS):
        txt = (HERE / "haas" / ("%s_%s.nc" % (onum, name))).read_text()
        setup_a = src.endswith("_A")
        for k, (g, dy) in enumerate(OFFSETS):
            # the bracket's outline in its setup (part frame of fab/parts.py mk09_angles, rotated as the setup)
            if setup_a:     # +X up: setup x = part y (0-38.1, leg B at 0-4.76), setup y = part z (0-30)
                ax.add_patch(Rectangle((0, dy), 38.1, 30.0, fc="#dfe7ef", ec="#456", lw=1))
                ax.add_patch(Rectangle((0, dy), 4.76, 30.0, fc="#9fb3c8", ec="#456", lw=1))
            else:           # +Y up: setup x = part x (0-38.1, leg A at 0-4.76), setup y = -part z (-30-0)
                ax.add_patch(Rectangle((0, dy - 30.0), 38.1, 30.0, fc="#dfe7ef", ec="#456", lw=1))
                ax.add_patch(Rectangle((0, dy - 30.0), 4.76, 30.0, fc="#9fb3c8", ec="#456", lw=1))
            ax.text(40.0, dy + (15 if setup_a else -15), g, va="center", fontsize=9)
        parts = re.split(r"\(BRACKET \d: (G5\d)\)", txt)
        for g, chunk in zip(parts[1::2], parts[2::2]):
            dy = dict(OFFSETS)[g]
            for kind, p0, p1, f, arc in HP.expand_moves(chunk):
                if kind == "feed" and p1[2] is not None and p0[0] is not None:
                    ax.plot([p1[0]], [p1[1] + dy], "o", ms=6, mfc="none", mec="#c0392b")
        base = 0.0 if setup_a else -30.0
        ax.add_patch(Rectangle((-10, base - 8), 62, 8, fc="#888", ec="none"))              # front jaw
        ax.add_patch(Rectangle((-10, base + 4 * PITCH), 62, 8, fc="#888", ec="none"))      # back jaw
        ax.add_patch(Rectangle((-4, base), 4, 4 * PITCH, fc="#bbb", ec="none"))            # stop bar on leg B's face
        ax.set_title("%s (%s): %s" % (name, onum, "2 x 5.5 in leg A" if setup_a else "6.6 in leg B"), fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlim(-12, 60)
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Y (mm)")
    fig.suptitle("Four brackets end to end in one vise: holes (red) under G54-G57; jaws gray, stop bar light gray "
                 "(backplot, not a machine run)", fontsize=10)
    fig.tight_layout()
    fig.savefig(HERE / "out" / "brackets4.png", dpi=110)


def main():
    rows = []
    for src, onum, name, hold in PROGS:
        single = (HERE / "haas" / ("%s_%s.nc" % (HP.onum(src), src))).read_text()
        txt = four(single, onum, name, hold)
        (HERE / "haas" / ("%s_%s.nc" % (onum, name))).write_text(txt)
        res = check(single, txt)
        probs = HP.rapid_audit(txt, None)
        rows.append(dict(program=onum, name=name, source=src, brackets=res, rapid_problems=probs))
        print(name, onum, [(r["offset"], r["cutting_moves"], r["same_as_single"]) for r in res], probs)
    (HERE / "out" / "brackets4.json").write_text(json.dumps(rows, indent=1) + "\n")
    plot(rows)


if __name__ == "__main__":
    main()
