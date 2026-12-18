"""One-line diagram of CB 154's circuits for the two laser machines (issue 512).

Draws what byu-vcl PR 441's inventory saw (and what sheet E1.0 draws but nobody has seen), FT-1's two new
circuits from its work order after Facilities' walkthrough of 2026-12-17 (issue 455), and the circuits that
circuits.py's plans I and II and routes.py's routes would add for CuDED-1 (the copper DED). Standard library only: it writes out/one-line.svg. With --png it also renders out/one-line.png with
headless Chrome or Chromium, the copy sent with the Facilities request, and records the SVG's sha256 in
out/one-line.png.svg-sha256, so check_day0.py can tell when the PNG lags the SVG:

    python custom-ded/day0/one_line.py          # the SVG
    python custom-ded/day0/one_line.py --png    # the SVG and the PNG (about 2 s)

Colors follow the voltage system (blue 208Y/120 V, orange 480 V, aqua 400Y/231 V, in the dataviz skill's
categorical order; validated with its validate_palette.js). Line style follows the status: solid exists (seen in
PR 441's videos or drawn on E1.0), dashed is new work. Every box is also labeled, so nothing rides on color alone,
and circuits.md is the table view.
"""
from __future__ import annotations

import hashlib
import importlib.util
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PNG_SOURCE = OUT / "one-line.png.svg-sha256"     # sha256 of the SVG the PNG was rendered from (sha256sum format)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


CI = _load("circuits", HERE / "circuits.py")
NEED = CI.NEED

# ----------------------------------------------------------------------------------------------------------------
# Style (dataviz skill: categorical slots in fixed order, text in text inks, 2 px lines)
# ----------------------------------------------------------------------------------------------------------------
V208, V480, V400 = "#257de0", "#f47230", "#00b894"
INK, INK2, RULE = "#191919", "#666666", "#c8c8c8"
FONT = "Helvetica, Arial, 'Liberation Sans', 'DejaVu Sans', sans-serif"
W, H = 1480, 1010
DASH = "7 5"

# Columns
PANEL_X0, PANEL_X1 = 40, 170
BRK_X0, BRK_X1 = 210, 390
DEV_X0, DEV_X1 = 450, 710
MERGE_X = 1110
MACH_X0, MACH_X1 = 1140, 1400
CROUTE_X = 1440
BOX_H = 40

# Rows
Y0 = 150                                              # the 480 V -> 400Y/231 V chain
ROWS = [320, 382, 444, 506, 568, 630, 692, 754]        # branches of panel 1PA
Y_TL = 836                                            # the twist-lock's own panel


class Svg:
    def __init__(self):
        self.parts: list[str] = []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def line(self, x1, y1, x2, y2, color, dashed=False, width=2.0):
        d = f' stroke-dasharray="{DASH}"' if dashed else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{d} '
                 f'stroke-linecap="round"/>')

    def path(self, d, color, dashed=False, width=2.0):
        da = f' stroke-dasharray="{DASH}"' if dashed else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{da} stroke-linejoin="round"/>')

    def text(self, x, y, s, size=12.0, color=INK, anchor="start", weight="normal", italic=False):
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
                 f'font-weight="{weight}"{st}>{escape(s)}</text>')

    def box(self, x0, y_mid, x1, main, sub="", dashed=False, title="", h=BOX_H, color=INK, fill="#ffffff"):
        y0 = y_mid - h / 2
        d = f' stroke-dasharray="{DASH}"' if dashed else ""
        tt = f"<title>{escape(title)}</title>" if title else ""
        self.add(f'<g>{tt}<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{h}" rx="4" fill="{fill}" '
                 f'stroke="{color}" stroke-width="1.5"{d}/></g>')
        cx = (x0 + x1) / 2
        if sub:
            self.text(cx, y_mid - 3, main, 12.5, INK, "middle", "bold")
            self.text(cx, y_mid + 12, sub, 10.5, INK2, "middle")
        else:
            self.text(cx, y_mid + 4.5, main, 12.5, INK, "middle", "bold")

    def dot(self, x, y, color, r=4):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def render(self) -> str:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                f'font-family="{FONT}" role="img" aria-labelledby="t d">')
        bg = f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
        return "\n".join([head, bg, *self.parts, "</svg>", ""])


def spaces_range() -> tuple[int, int]:
    rows = CI.plan_rows()
    return min(r["spaces"] for r in rows), max(r["spaces"] for r in rows)


def draw() -> str:
    s = Svg()
    s.add('<title id="t">CB 154 one-line: the circuits for FT-1 and CuDED-1</title>')
    s.add('<desc id="d">Panel 1LH feeds the 45 kVA transformer and the atomizer. Panel 1PA (208Y/120 V, inferred from '
          'Facilities\' walkthrough) has 1PA-3,5 (to a blank box, maybe live, no longer needed by FT-1), 1PA-12 and '
          'in-use receptacle circuits. FT-1\'s work order adds a 2-pole 20 A circuit for its laser and a 1-pole 20 A '
          'circuit for its chiller; the rest of FT-1 and CuDED-1\'s circuits are dashed too. The sink\'s 30 A '
          '208 V twist-lock, on an unknown panel, can be extended to the DED.</desc>')

    # Title
    s.text(24, 34, "CB 154 one-line: what is there, FT-1's work order, and what the plans add for CuDED-1", 20,
           INK, weight="bold")
    s.text(24, 56, "From byu-vcl PR 441's electrical inventory (videos), sheet E1.0 as summarized there, and "
                   "Facilities' walkthrough of 2026-12-17 (issue 455); plans I and II are circuits.py's, routes "
                   "b'' / b' / c are routes.py's. As of 2026-12-18.", 12, INK2)

    # ---- Row 0: 480 V -> 45 kVA -> 400Y/231 V -> atomizer ----------------------------------------------------
    y = Y0
    s.line(PANEL_X0 + 120, y, 527, y, V480)
    s.line(593, y, MACH_X0, y, V400)
    s.box(PANEL_X0, y, PANEL_X0 + 120, "Panel 1LH", "480 V; not seen", title="Panel 1LH: named on the "
          "disconnect's hand label; E1.0 calls it 1LA")
    s.box(200, y, 330, "1LH-2,4,6", "3P 40 A (E1.0)", title="E1.0: a 40 A 3-pole breaker in panel 1LA; the "
          "label says 1LH-2,4,6. Breaker not seen")
    s.text(265, y + 36, "E1.0 calls the panel 1LA", 10.5, INK2, "middle")
    s.box(370, y, 490, "VHU362", "60 A, non-fused", title="Square D VisiPacT VHU362, 60 A, 600 V, no fuses")
    s.add(f'<g><title>Federal Pacific T48LH40-45, 45 kVA, 480 V delta to 400Y/231 V wye (E1.0 said 30 kVA)</title>'
          f'<circle cx="547" cy="{y}" r="20" fill="none" stroke="{V480}" stroke-width="2"/>'
          f'<circle cx="573" cy="{y}" r="20" fill="none" stroke="{V400}" stroke-width="2"/></g>')
    s.text(560, y + 36, "T48LH40-45, 45 kVA", 11.5, INK, "middle", "bold")
    s.text(560, y + 50, "480 V Δ to 400Y/231 V", 10.5, INK2, "middle")
    s.box(630, y, 750, "VH362", "60 A, 40 A fuses", title="Square D VisiPacT VH362, 60 A, with three Bussmann "
          "FRS-R-40 (40 A, RK5)")
    s.dot(790, y, V400)
    s.box(830, y, 990, "IEC 60309, red", "32 A per E1.0; listing? (B3)", title="Red IEC 60309 receptacle on the enclosure's "
          "page-top wall; its rating is not legible in the videos")
    s.box(MACH_X0, y, MACH_X1, "Atomizer", "its cord also feeds the heat exchanger", h=52,
          title="The atomizer plugs into the IEC 60309; the heat exchanger plugs into the atomizer's lower outlet")

    # The c-routes: from the VH362's output, over the top, down the right side to CuDED-1
    y_mach = ROWS[7]
    s.path(f"M 790 {y} L 790 92 L {CROUTE_X} 92 L {CROUTE_X} {y_mach} L {MACH_X1} {y_mach}", V400, dashed=True)
    c_lines = [("c-routes: the DED on the 45 kVA transformer", True),
               ("only if Facilities allows it (questions B3, C1)", False),
               ("c'1 shares the atomizer's receptacle (24 A if listed 30 A)", False),
               ("c'2 a double-throw switch after the VH362", False),
               ("c'3 a panel with key-interlocked breakers", False),
               ("c'' both at once: 60 A fuses, 60 A primary breaker, a panel", False)]
    for i, (t, bold) in enumerate(c_lines):
        s.text(CROUTE_X - 10, 196 + 14.5 * i, t, 11, INK if bold else INK2, "end", "bold" if bold else "normal")

    # ---- Panel 1PA and its branches ------------------------------------------------------------------------
    lo, hi = spaces_range()
    p_top, p_bot = ROWS[0] - 24, ROWS[-1] + 24
    s.add(f'<g><title>Panel 1PA, 208Y/120 V (inferred from Facilities\' walkthrough, 2026-12-17): on E1.0, not seen in the videos. Its '
          f'rating, load and free spaces are question A3</title><rect x="{PANEL_X0}" y="{p_top}" width="{PANEL_X1 - PANEL_X0}" '
          f'height="{p_bot - p_top}" rx="4" fill="#ffffff" stroke="{V208}" stroke-width="2"/></g>')
    for i, (t, sz, c, wgt) in enumerate([("Panel 1PA", 12.5, INK, "bold"), ("208Y/120 V", 11, INK, "normal"),
                                         ("(inferred, Dec 17);", 10.5, INK2, "normal"),
                                         ("on E1.0, not seen", 10.5, INK2, "normal"),
                                         ("rating, load and", 10.5, INK2, "normal"),
                                         ("free spaces: A3", 10.5, INK2, "normal"),
                                         ("", 6, INK2, "normal"),
                                         ("the plans need", 10.5, INK2, "normal"),
                                         (f"{lo} to {hi} new spaces", 10.5, INK, "bold"),
                                         ("(2 more for the", 10.5, INK2, "normal"),
                                         ("DED's own chiller)", 10.5, INK2, "normal")]):
        s.text((PANEL_X0 + PANEL_X1) / 2, p_top + 22 + 15 * i, t, sz, c, "middle", wgt)

    la, lc, lb, dc = NEED["L-A"], NEED["L-C"], NEED["L-B"], NEED["D-C"]
    branches = [
        # (row, breaker main, breaker sub, new?, device main, device sub, plan tag, note, to)
        (0, "new 2P 20 A", "IPG asks for 20 A or less", True, "lockable disconnect", "L6-20R suggested; Facilities' pick",
         "work order, Dec 17-18", "existing conduit, panel not named (A11); about $1,000, a day", "ft_laser"),
        (1, "1PA-3,5", "2P, 20 A assumed (E1.0)", False, "blank-covered box C3", "beside the heat exchanger",
         "FT-1 no longer needs it", "pulled to the box, and live? (A2)", "stub"),
        (2, "new 1P 20 A", "25-30 A by the nameplate (A8)", True, "dedicated receptacle", "per the chiller's MCA",
         "work order, Dec 17-18", "E1.0's seven 120 V circuits are all assigned", "ft_chiller"),
        (3, "1PA-12", "1P 20 A (E1.0)", False, "NEMA 5-20R", "drawn for a planned printer",
         "if it is free", "the printer bought? (A9)", "ft_rest"),
        (4, "new 1P 20 A", "", True, "NEMA 5-20R at FT-1", "", "if 1PA-12 is taken", "", "ft_rest_or"),
        (5, "1PA-4, 10, 14, 16, 18, 20", "(E1.0)", False, "5-20R receptacles, GFCI", "in use", "", "", None),
        (6, "new 2P 20 A", "25 A for a CWFL-1500", True, "buck-boost to 230 V", "and its receptacle",
         "only if the tie-in is refused", "", "ded_chiller"),
        (7, "new 2P 40 A", "50 A Raycus, 60 A 1.5 kW", True, "lockable disconnect", "50 A receptacle or hardwired",
         "route b': plan II", "or in FT-1's conduit, if it has room (A11)", "ded_machine"),
    ]
    for row, bm, bs, new, dm, ds, plan, note, to in branches:
        y = ROWS[row]
        s.line(PANEL_X1, y, BRK_X0, y, V208)
        s.box(BRK_X0, y, BRK_X1, bm, bs, dashed=new, color=V208 if new else INK)
        s.line(BRK_X1, y, DEV_X0, y, V208, dashed=new)
        s.box(DEV_X0, y, DEV_X1, dm, ds, dashed=new, color=V208 if new else INK)
        if to is None:
            continue
        end = MERGE_X if to.endswith("_or") else (DEV_X1 + 40 if to == "stub" else MACH_X0)
        s.line(DEV_X1, y, end, y, V208, dashed=new)
        if to == "stub":
            s.add(f'<line x1="{end}" y1="{y - 7}" x2="{end}" y2="{y + 7}" stroke="{V208}" stroke-width="2"/>')
        if plan:
            s.text(910, y - 7, plan, 11.5, INK, "middle", "bold")
        if note:
            s.text(910, y + 16, note, 10.5, INK2, "middle")
    # Alternatives join their input just before the machine
    s.line(MERGE_X, ROWS[4], MERGE_X, ROWS[3], V208, dashed=True)
    s.dot(MERGE_X, ROWS[3], V208)

    # ---- The twist-lock, on a panel nobody has identified --------------------------------------------------
    y = Y_TL
    s.box(PANEL_X0, y, PANEL_X1, "Panel ?", "not on E1.0 (A7)", color=V208,
          title="Which panel and breaker feed the sink's twist-lock is question A7; it may be 1PA")
    s.line(PANEL_X1, y, BRK_X0, y, V208)
    s.box(BRK_X0, y, BRK_X1, "3P, 30 A ?", "breaker not seen")
    s.line(BRK_X1, y, DEV_X0, y, V208)
    s.box(DEV_X0, y, DEV_X1, "L21-30R twist-lock", "at the sink: 208 V 3Ø 5W (Facilities)",
          title="Hubbell 30 A twist-lock in the sink backsplash, plate '120/208V 3Ø 5W'; not on E1.0")
    s.line(DEV_X1, y, 860, y, V208, dashed=True)
    s.text(785, y - 7, "about 9 m of EMT", 11.5, INK, "middle", "bold")
    s.text(785, y + 16, "route b'': plan I", 10.5, INK2, "middle")
    s.box(860, y, 1060, "L21-30R at the DED", "the sink's one blanked", dashed=True, color=V208)
    s.line(1060, y, MERGE_X, y, V208, dashed=True)
    s.line(MERGE_X, y, MERGE_X, ROWS[7], V208, dashed=True)
    s.dot(MERGE_X, ROWS[7], V208)

    # ---- The machines --------------------------------------------------------------------------------------
    ft_top, ft_bot = ROWS[0] - 24, ROWS[4] + 24
    s.add(f'<rect x="{MACH_X0}" y="{ft_top}" width="{MACH_X1 - MACH_X0}" height="{ft_bot - ft_top}" rx="6" '
          f'fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>')
    for yy, m, sub in [(ROWS[0], f"laser · 208 V, {la['amps']:g} A", "IPG YLR-400-SM-EOS"),
                       (ROWS[2], f"chiller · 120 V, {lc['amps']:g} A", "TEYU CW-6000DN"),
                       (ROWS[3], f"the rest · 120 V, {lb['amps']:g} A", "PC, scan head, supplies, controls")]:
        s.text(MACH_X0 + 12, yy - 2, m, 12, INK, weight="bold")
        s.text(MACH_X0 + 12, yy + 13, sub, 10.5, INK2)
    s.text(MACH_X0 + 12, ROWS[4] - 2, "FT-1, the desktop LPBF", 13.5, INK, weight="bold")
    s.text(MACH_X0 + 12, ROWS[4] + 13, "circuits sit outside its $35,000 cap", 10.5, INK2)

    d_top, d_bot = ROWS[6] - 24, Y_TL + 24
    s.add(f'<rect x="{MACH_X0}" y="{d_top}" width="{MACH_X1 - MACH_X0}" height="{d_bot - d_top}" rx="6" '
          f'fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>')
    s.text(MACH_X0 + 12, ROWS[6] - 2, f"own chiller · 2P, {dc['amps']:g} A", 12, INK, weight="bold")
    s.text(MACH_X0 + 12, ROWS[6] + 13, "TEYU CWFL-1000BNP, if needed", 10.5, INK2)
    s.text(MACH_X0 + 12, ROWS[7] - 2, "the machine · one route", 12, INK, weight="bold")
    s.text(MACH_X0 + 12, ROWS[7] + 13, "1 kW laser and the rest", 10.5, INK2)
    s.text(MACH_X0 + 12, Y_TL - 2, "CuDED-1, the copper DED", 13.5, INK, weight="bold")
    s.text(MACH_X0 + 12, Y_TL + 13, "b'', b' or a c-route (routes.py)", 10.5, INK2)

    # ---- Legend and plan key -------------------------------------------------------------------------------
    y = 900
    s.line(24, y - 12, W - 24, y - 12, RULE, width=1)
    items = [(V208, False, "208Y/120 V"), (V480, False, "480 V"), (V400, False, "400Y/231 V"),
             (INK2, False, "exists: seen in PR 441's videos, or drawn on E1.0"), (INK2, True, "new work")]
    x = 24
    for color, dashed, label in items:
        s.line(x, y + 8, x + 34, y + 8, color, dashed=dashed, width=2.5)
        s.text(x + 42, y + 12, label, 12, INK)
        x += 42 + 7.0 * len(label) + 28
    s.text(24, y + 36, "A2, A3, A7 to A9, A11, B3, C1: questions in facilities-questions.md. Solid boxes exist; "
                       "dashed blue boxes are new work.", 11, INK2)
    plans = [("I", "the twist-lock is free: the DED on it (b'')"),
             ("II", "the twist-lock is taken: a new 2P 40 A for the DED (b')")]
    s.text(24, y + 62, "Plans (circuits.py), by what Facilities finds:", 11.5, INK, weight="bold")
    x = 300
    for k, t in plans:
        s.text(x, y + 62, f"{k}: {t}", 11.5, INK2)
        x += 5.9 * len(f"{k}: {t}") + 26
    s.text(24, y + 86, "FT-1's work order (Dec 17-18) gives its laser a new 2P 20 A circuit (IPG asks for 20 A or "
                       "less) and its chiller a new 1P 20 A circuit in both plans; the DED takes the twist-lock when "
                       "it is free (A7). 208 V everywhere but the atomizer's 400Y/231 V.", 11, INK2)
    return s.render()


def svg_sha256() -> str:
    return hashlib.sha256((OUT / "one-line.svg").read_bytes()).hexdigest()


def render_png() -> None:
    """out/one-line.png from out/one-line.svg in headless Chrome, and the SVG's sha256 beside it."""
    chrome = next((c for c in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
                   if shutil.which(c)), None)
    if chrome is None:
        sys.exit("--png needs google-chrome or chromium on the PATH")
    png, svg = OUT / "one-line.png", OUT / "one-line.svg"
    base = [chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}",
            f"--screenshot={png}", svg.as_uri()]
    before = png.stat().st_mtime_ns if png.exists() else None
    # Chrome's sandbox fails on some Linux hosts (no unprivileged user namespaces, as on GitHub's runners); the page
    # is this script's own SVG, so a second try without the sandbox is safe.
    for extra in ([], ["--no-sandbox"]):
        r = subprocess.run(base[:1] + extra + base[1:], capture_output=True, text=True, timeout=120)
        if r.returncode == 0 and png.exists() and png.stat().st_mtime_ns != before:
            break
    else:
        sys.exit(f"Chrome did not write {png}: {(r.stderr or r.stdout).strip()[-300:]}")
    PNG_SOURCE.write_text(f"{svg_sha256()}  one-line.svg\n")
    print(f"wrote {png} from that SVG ({PNG_SOURCE.name} records which)")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    svg = draw()
    (OUT / "one-line.svg").write_text(svg, encoding="utf-8")
    print(f"wrote {OUT / 'one-line.svg'} ({len(svg):,} bytes)")
    if "--png" in sys.argv[1:]:
        render_png()


if __name__ == "__main__":
    main()
