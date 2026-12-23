#!/usr/bin/env python3
"""Chapter 2 of the every-step video, v2 (issue 476): Making parts. Writes storyboard.json and assets/* next to this
file, from the repo's own files, so every number on screen traces to a file:

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch2/build_storyboard.py

v1 (at 4582bad) walked the winter-break plan of PR 466 day by day, with every CNC piece made in 117 EB over the break.
Since Dec 16 the shops are closed Dec 18 - Jan 5, so v2 follows the parts by where they are made: what the lab does
before the shops open, the CNC pieces bought now (SendCutSend, Xometry), 117 EB from Jan 6, the BYU-built screw drive
and the three build modules, the vendors' flat parts, the H2D prints, and the two circuit boards and their enclosure.

Sources (es.OPEN_PRS pins every open PR's head; files are read with es.pr_file):

- the base (169c14b, es.BASE): shop/out/cnc-compare.csv (each CNC piece bought now or made in January),
  shop/out/routes.csv (gates), shop/machines.csv, fab/out/pieces.json, fab/out/cam.json, fab/out/setup-sheets.md and
  fab/gcode/*.ngc (the toolpath clips, gcode_anim.py), fab/drawings/*.pdf (make_assets.py), flat/out/parts_flat.md and
  flat/out/dxf (make_assets.py), printed/out/slice.csv, control/scan-controller/ (README, kicad/renders,
  kicad/out/jlc_assembled.json, enclosure/README.md, enclosure/img, enclosure/out/enclosure_bom.csv),
  control/custom-pcbs/ (README, out/jlc-estimate.md, img);
- PR 562 (the build modules): shop/order-now.md as re-marked under the cap (sections 5 and 5b), build-modules/README.md,
  build-modules/out/modules.json, build-modules/cad/out/fit.json and its renders, budget-35k/adds.csv;
- PR 545 (the break plan with Jacob): shop/out/break-plan.csv, shop/break-plan.md;
- PR 504 (the shop programs): shop/programs/ (out/haas-post.json, out/st25y.json, out/rotary.json, out/box.json,
  out/ports.json, out/fixtures.json, prove-out.md, and the backplots, composed into assets/);
- PR 561 (the assumptions audit): assumptions-audit/assumptions.csv, for the ranked risks on made parts.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FT = ROOT / "desktop-lpbf/fast-track"
REL = "desktop-lpbf/fast-track/video/every-step/ch2"
ASSETS = HERE / "assets"
SCR = Path("/tmp/es/ch2")
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import es  # noqa: E402  (the shared renderer: OPEN_PRS, pr_file, heavy_slot)
import gcode_anim as GA  # noqa: E402

FTP = "desktop-lpbf/fast-track/"
NOW_PR = 562


def P(pr: int, rel: str) -> Path:
    """A fast-track file at an open PR's pinned head."""
    return es.pr_file(pr, FTP + rel)


def B(rel: str) -> Path:
    """A fast-track file on the base."""
    return FT / rel


def rcsv(p: Path) -> list[dict]:
    return list(csv.DictReader(io.StringIO(p.read_text())))


def rjson(p: Path):
    return json.loads(p.read_text())


def num(v, d=0.0):
    try:
        return float(str(v).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return d


def money(x: float, cents: bool | None = None) -> str:
    if cents is None:
        cents = abs(x - round(x)) > 0.004 and abs(x) < 1000
    return f"${x:,.2f}" if cents else f"${x:,.0f}"


def say_money(x: float) -> str:
    """A price as narration says it: over $1,000 rounded to the nearest $500."""
    if x >= 1000:
        return f"about ${int(round(x / 500.0) * 500):,}"
    if x >= 100:
        return f"about ${int(round(x / 10.0) * 10)}"
    return f"${x:.0f}"


def dmd(s) -> str:
    d = s if isinstance(s, dt.date) else dt.date.fromisoformat(str(s)[:10])
    return d.strftime("%a %b %-d")


def dsay(s) -> str:
    d = s if isinstance(s, dt.date) else dt.date.fromisoformat(str(s)[:10])
    return d.strftime("%A, %B %-d")


def h1(x) -> str:
    return f"{float(x):.1f}"


def md_table(md: str, heading: str) -> list[dict]:
    """The first Markdown table after a heading, as dicts."""
    i = md.find(heading)
    if i < 0:
        return []
    rows, cols = [], None
    for ln in md[i:].splitlines()[1:]:
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if cols is None:
                cols = cells
            elif set(ln.replace("|", "").strip()) <= set("-: "):
                continue
            else:
                rows.append(dict(zip(cols, cells)))
        elif cols is not None and rows:
            break
    return rows


# ------------------------------------------------------------------------------------------- sources
def load() -> dict:
    c = {}
    # the base
    c["cnc"] = {r["pid"]: r for r in rcsv(B("shop/out/cnc-compare.csv"))}
    c["routes"] = {r["pid"]: r for r in rcsv(B("shop/out/routes.csv"))}
    c["machines"] = {r["id"]: r for r in rcsv(B("shop/machines.csv"))}
    c["pieces"] = {q["pid"]: q for q in rjson(B("fab/out/pieces.json"))["pieces"]}
    cam = rjson(B("fab/out/cam.json"))
    c["cs"] = {s["setup"]: s for s in cam["setups"]}
    c["tools"] = cam["tools"]
    c["slice"] = {r["piece"]: r for r in rcsv(B("printed/out/slice.csv"))}
    flat = {}
    for ln in B("flat/out/parts_flat.md").read_text().splitlines():
        m = re.match(r"\| (MK-\w+) ([^|]*)\| ([^|]*)\| (.*?) \| (.*?) \|", ln)
        if m:
            flat[m.group(1)] = {"name": m.group(2).strip(), "becomes": re.sub(r"\*\*", "", m.group(4)),
                                "why": m.group(5)}
    c["flat"] = flat
    sheets = {}
    for blk in re.split(r"\n(?=## MK-)", B("fab/out/setup-sheets.md").read_text()):
        m = re.match(r"## (MK-\w+_[A-Z]):", blk)
        if not m:
            continue
        g = re.search(r"\*\*G54:\*\* from the stock's top front-left corner, dx ([-+\d.]+), dy ([-+\d.]+), "
                      r"dz ([-+\d.]+)", blk)
        st = re.search(r"\*\*Stock:\*\* (.*?);", blk)
        sheets[m.group(1)] = {"hold": re.search(r"\*\*Holding:\*\* (.*)", blk).group(1),
                              "setup": re.search(r"\*\*Setup:\*\* (.*)", blk).group(1),
                              "stock": st.group(1) if st else "",
                              "ops": (re.search(r"\*\*Operations:\*\* (.*)", blk) or [None, ""])[1],
                              "g54": tuple(float(g.group(i)) for i in (1, 2, 3)) if g else None,
                              "tools": re.findall(r"\n  - (T\d+) ", blk)}
    c["sheets"] = sheets
    sc = B("control/scan-controller")
    c["sc_readme"] = (sc / "README.md").read_text()
    c["jlc"] = rjson(sc / "kicad/out/jlc_assembled.json")
    c["encl_readme"] = (sc / "enclosure/README.md").read_text()
    c["encl_bom"] = rcsv(sc / "enclosure/out/enclosure_bom.csv")
    c["phb_readme"] = B("control/custom-pcbs/README.md").read_text()
    c["phb_jlc"] = B("control/custom-pcbs/out/jlc-estimate.md").read_text()
    c["printed_readme"] = B("printed/README.md").read_text()
    # PR 562: the build modules and the order list under the cap
    c["order"] = P(562, "shop/order-now.md").read_text()
    c["bm"] = P(562, "build-modules/README.md").read_text()
    c["mj"] = rjson(P(562, "build-modules/out/modules.json"))
    c["fit"] = rjson(P(562, "build-modules/cad/out/fit.json"))
    c["adds"] = {r["add_id"]: r for r in rcsv(P(562, "budget-35k/adds.csv"))}
    c["sum562"] = rjson(P(562, "budget-35k/out/summary.json"))
    # PR 545: the break plan with Jacob
    c["bp"] = rcsv(P(545, "shop/out/break-plan.csv"))
    c["bpmd"] = P(545, "shop/break-plan.md").read_text()
    # PR 504: the shop programs
    sp = "shop/programs/"
    c["haas"] = rjson(P(504, sp + "out/haas-post.json"))
    c["haas_by"] = {p["setup"]: p for p in c["haas"]["programs"]}
    c["st"] = rjson(P(504, sp + "out/st25y.json"))["programs"]
    c["rot"] = {r["pid"]: r for r in rjson(P(504, sp + "out/rotary.json"))}
    c["box"] = rjson(P(504, sp + "out/box.json"))
    c["ports"] = rjson(P(504, sp + "out/ports.json"))
    c["fix"] = rjson(P(504, sp + "out/fixtures.json"))
    c["proveout"] = P(504, sp + "prove-out.md").read_text()
    c["sp_readme"] = P(504, sp + "README.md").read_text()
    c["p504"] = {q["pid"]: q for q in rjson(P(504, "fab/out/pieces.json"))["pieces"]}
    c["parts504"] = P(504, "fab/parts.py").read_text()
    c["sheets504"] = P(504, "fab/out/setup-sheets.md").read_text()
    # PR 561: the assumptions audit
    try:
        c["audit"] = rcsv(P(561, "assumptions-audit/assumptions.csv"))
    except FileNotFoundError:
        c["audit"] = []
    # the toolpath clips (rendered by gcode_anim.py into /tmp/es/ch2/)
    c["anim"] = {s: GA.summary(s, c["cs"], c["tools"]) for s in CLIPS}
    load21(c)
    return c


# ------------------------------------------------------------------------------------------- v2.1 sources
def V(rel: str) -> Path:
    """A fast-track file on PR 294's branch at es.BASE21 (after the Dec 18 buys and the Dec 19 review)."""
    return es.base_file(FTP + rel)


def grab(text: str, pat: str, grp=1):
    """A group of a regex in a file's text; fails loudly if the file no longer says it."""
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp) if isinstance(grp, int) else m.groups()


def load21(c: dict):
    """v2.1: budget-35k/bought.csv (the Dec 18 orders), shop/out/jan4.csv (the Jan 4 ME Orders list) and the review
    shop/rubber-duck-dec18.md, all at es.BASE21."""
    c["bought"] = {r["row"]: r for r in rcsv(V("budget-35k/bought.csv"))}
    c["jan4"] = rcsv(V("shop/out/jan4.csv"))
    rv = " ".join(V("shop/rubber-duck-dec18.md").read_text().split())
    c["rev"] = rv
    x = c["bought"]["L8 + bed"]
    assert x["status"] == "bought" and x["bought"] == "2026-12-18", x
    assert all(p in x["item"] for p in ("MK-02a", "MK-02b", "MK-03", "MK-04", "MK-05")), x["item"]
    c["x_paid"] = num(x["paid_usd"])                                           # about $820
    c["x_disc"] = num(grab(x["notes"], r"holiday discount of about \$(\d+)"))  # about $400
    c["x_plan"] = num(grab(x["notes"], r"five plan rows came to \$([\d,]+\.\d\d)"))  # $1,131.35
    c["x_mk07"] = num(grab(x["notes"], r"MK-07 \(the rod gland plate, \$([\d.]+)\) was left out"))
    c["x_in"] = x["arrives_low"]                                               # 2027-01-06
    t = c["bought"]["F1e"]
    assert t["status"] == "bought" and "MK-24-S" in t["item"], t
    c["t3_paid"] = num(t["paid_usd"])
    c["t3_repriced"] = num(grab(t["notes"], r"re-priced at \$(\d+) on Dec 18"))
    c["t3_in"] = (t["arrives_low"], t["arrives_high"])
    e1 = c["bought"]["E1"]
    assert e1["status"] == "pending", e1
    c["e1_usd"] = num(e1["paid_usd"])
    a30 = c["bought"]["A30"]
    assert a30["status"] == "bought", a30
    c["a30"] = (num(a30["paid_usd"]), a30["arrives_low"], a30["arrives_high"])
    c["a30_parts"] = grab(a30["notes"], r"the boards and assembly about \$(\d+), and UPS DDP shipping, duties and fees "
                                        r"about \$(\d+)", None)
    assert "Confirm Parts Placement on" in a30["item"], a30["item"]
    # the review's middle case (section 1)
    c["mid"] = grab(rv, r"\| \*\*middle: placed Tue Jan 5, middle leads\*\* \| \*\*(\w+ Jan \d+)\*\* \| \*\*(\w+ Jan \d+)\*\* "
                        r"\| \*\*(\w+ Jan \d+)\*\* \| \*\*(\w+ Feb \d+)\*\* \|", None)
    c["piston"] = grab(rv, r"The BYU-built piston is ready (\w+ Jan \d+)")
    c["ft0_box"] = grab(rv, r"FT-0 in the box (\w+ Jan \d+), then purge and heat")
    # the scan board's Jan 12 gate, if it misses: a used RTC4, as chapter 4 tells it (PR 556's listing, the budget's)
    bud = " ".join(V("budget-35k/README.md").read_text().split())
    xy = " ".join(P(556, "control/xy2-100/README.md").read_text().split())
    assert re.search(r"the head waits for a used card to be found and shipped \(about a week\)", bud)
    c["rtc4_usd"] = (grab(xy, r"the RTC4 card stays `?now`?, at \$(\d+) with free FedEx Ground"),
                     grab(bud, r"Dec 11's eBay listing was \$(\d+) \+ \$[\d.]+ shipping"))
    c["scs_mid"] = grab(rv, r"SendCutSend's S1 pieces: (\w+ Jan \d+)")
    # section 4: port plate S
    c["pps_draw"] = grab(rv, r"\*\*By (Dec \d+) \(Sterling starts one run on PR 562\):\*\* draw port plate S")
    c["pps_hours"] = grab(rv, r"book about (\d+) h on the ST-25Y and DM-1 for it on (Jan \d+) to (\d+)", None)
    c["pps_x"] = num(grab(rv, r"Xometry's US-made \"Fastest\" option is the fallback \(about \$(\d+), estimate"))
    c["pps_oring"] = grab(rv, r"face O-ring \(AS568-031, ([\d.]+) mm inside diameter\) would sit inside a Ø(\d+) hole", None)
    c["pps_range"] = grab(rv, r"At BYU it is about (\d+) h \((\d+) to (\d+)\) of lathe and mill time", None)
    # section 3: MK-05
    c["mk05_step"] = grab(rv, r"\*\*([\d.]+) across, a many-sided outline \(the laser-cut blank\); 3 × Ø([\d.]+) plain holes", None)
    c["mk05_csk_h"] = grab(rv, r"About (\d+) h at a drill press to countersink (\d+) holes", None)
    c["blast"] = grab(rv, r"A benchtop blast cabinet with glass beads is about \$(\d+) to \$(\d+) \(estimate", None)
    c["mk05_ra"] = grab(rv, r"\"top face flatness ([\d.]+), Ra ([\d.]+)\"", None)
    # section 2: the cover-slide holder and the latch cutout
    c["holder"] = grab(rv, r"A holder bore of Ø(\d+) centered at \(0, −(\d+)\), in place of Ø(\d+) at \(0, −(\d+)\)", None)
    c["holder_usd"] = grab(rv, r"both are remade with the tilt \(about \$(\d+), vendor prices")
    c["holder_day"] = grab(rv, r"Sterling decides by (Tue Dec \d+): a CAD run redraws their bore")
    assert "That is a purge leak path to seal at assembly" in rv
    # the Jan 4 list: a piece's line, its price and its middle-case date
    c["j4"] = {}
    for r in c["jan4"]:
        m = re.search(r"in hand (Jan \d+) middle, (Jan \d+) high if placed Jan 5", r["note"])
        c["j4"].setdefault(r["part_number"], []).append({**r, "mid": m.group(1) if m else "", "high": m.group(2) if m else ""})


CLIPS = ["MK-22b_A", "MK-22b_B", "MK-22b_C", "MK-10c_A", "MK-10c_B", "MK-03_A", "MK-03_B"]


# ------------------------------------------------------------------------------------------- the storyboard
class Story:
    def __init__(self):
        self.beats: list[dict] = []

    def add(self, section, heading, say, visual, facts=None, gap="", min_s=None, prs=None, v21=None):
        assert len(facts or []) <= 6, heading
        b = {"id": f"2.{len(self.beats) + 1:04d}", "section": section, "heading": heading, "say": say,
             "visual": visual, "facts": facts or [], "gap": gap}
        if v21:
            assert v21 in ("changed", "new"), v21
            b["v21"] = v21
        if prs:
            b["prs"] = sorted(set(prs), key=lambda p: (p != NOW_PR, p))
        if min_s:
            b["min_s"] = min_s
        self.beats.append(b)
        return b

    def title(self, section, text, sub, say, prs=None, v21=None):
        b = {"id": f"2.{len(self.beats) + 1:04d}", "section": section, "heading": text, "say": say,
             "visual": {"type": "title", "text": text, "sub": sub}, "facts": [], "gap": ""}
        if v21:
            b["v21"] = v21
        if prs:
            b["prs"] = sorted(set(prs), key=lambda p: (p != NOW_PR, p))
        self.beats.append(b)


def F(k, v, tag=None):
    d = {"k": k, "v": str(v)}
    if tag:
        d["tag"] = tag
    return d


def img(name: str, caption: str = "", full: bool = False) -> dict:
    v = {"type": "image", "path": f"{REL}/assets/{name}"}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def repo_img(rel: str, caption: str = "") -> dict:
    """An image already in the repo on the base (path from the repo root)."""
    assert (ROOT / rel).exists(), rel
    v = {"type": "image", "path": rel}
    if caption:
        v["caption"] = caption
    return v


def table(title, cols, rows, tags=None, full=False) -> dict:
    v = {"type": "table", "title": title, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def lst(title, rows) -> dict:
    out = {"type": "list", "title": title, "rows": []}
    for r in rows:
        t, val, tg = (list(r) + ["", ""])[:3]
        row = {"text": t}
        if val:
            row["value"] = val
        if tg:
            row["tag"] = tg
        out["rows"].append(row)
    return out


def clip(c: dict, setup: str, caption: str = "") -> dict:
    a = c["anim"][setup]
    v = {"type": "clip", "path": f"/tmp/es/ch2/{setup}.mp4", "t0": 0.0, "t1": round(a["clip_s"], 2), "speed": 1.0}
    if caption:
        v["caption"] = caption
    return v


# assets composed from open PRs' images and the charts, made in one heavy slot at the end
JOBS: list[tuple] = []


def pr_img(pr: int, rel: str, name: str, title: str, sub: str = "", caption: str = "") -> dict:
    JOBS.append(("compose", P(pr, rel), name, title, sub))
    return img(name, caption)


def pr_pdf(pr: int, rel: str, name: str, title: str, sub: str = "", caption: str = "") -> dict:
    JOBS.append(("pdf", P(pr, rel), name, title, sub))
    return img(name, caption)


def base_img(rel: str, name: str, title: str, sub: str = "", caption: str = "") -> dict:
    JOBS.append(("compose", B(rel), name, title, sub))
    return img(name, caption)


def base_img_pair(rels: list[str], name: str, title: str, sub: str = "", caption: str = "",
                  crop: str = "white") -> dict:
    JOBS.append(("compose_pair", [B(r) for r in rels], name, title, sub, crop))
    return img(name, caption)


# ------------------------------------------------------------------------------------------- helpers on the data
def sessions(c, pid_or_task: str, where: str | None = None) -> list[dict]:
    out = []
    for r in c["bp"]:
        if pid_or_task in r["pieces_or_task"].split() and (where is None or r["where"] == where):
            out.append(r)
    return out


def sess_txt(r: dict) -> str:
    lo, ex, hi = (num(r[k]) for k in ("hours_low", "hours_expected", "hours_high"))
    rng = f" ({r['hours_low']}-{r['hours_high']})" if lo <= ex <= hi else ""  # two rows in PR 545 have low > expected
    return f"{dmd(r['date'])}, {r['person']}, {r['hours_expected']} h{rng}"


def shop_sessions(c, pid: str) -> str:
    rs = [r for r in sessions(c, pid) if r["where"] == "117 EB"]
    return "; ".join(f"{r['machine_or_work']} {dmd(r['date'])[4:]}, {r['person']}" for r in rs) or "not scheduled"


def st_progs(c, pid: str) -> list[dict]:
    return [p for p in c["st"] if p["pid"] == pid]


def st_min(c, pid: str) -> float:
    return sum(p["run_min"] for p in st_progs(c, pid))


def tool_short(c, setup: str) -> str:
    out = []
    for t in c["sheets"][setup]["tools"]:
        n = GA.tool_text(c["tools"], int(t[1:]))
        n = re.sub(r"\s*\([\d.]+ mm\)", "", n)
        n = n.replace("3-flute carbide end mill", "end mill").replace("2-flute carbide end mill", "end mill")
        n = n.replace(", long series", " long").replace(", jobber", "").replace(" carbide spot drill", " spot drill")
        n = n.replace(", long reach", " long").replace(", 1 in. flutes (long reach)", " long")
        out.append(f"{t} {n}")
    return ", ".join(out)


def clip_facts(c, setup: str, extra=()) -> list[dict]:
    a, sh = c["anim"][setup], c["sheets"][setup]
    hp = c["haas_by"].get(setup)
    fs = [F("Holding", sh["hold"], "source" if re.search(r"\d", sh["hold"]) else None), F("Tools", tool_short(c, setup), "source"),
          F("Cycle", f"{a['cycle_min']:.2f} min" if a["cycle_min"] < 1 else f"{a['cycle_min']:.1f} min", "model")]
    if hp:
        fs.append(F("Haas program", f"{hp['onum']}, {'checked move for move' if hp['ok'] else 'NOT checked'}",
                    "source"))
    return fs + list(extra)


def gate(c, pid: str) -> str:
    return c["routes"].get(pid, {}).get("gate", "")


def short(s: str, n: int = 62, parts: int | None = None) -> str:
    """File text for a fact panel: no parentheticals, the first `parts` clauses, cut at a word, no dangling ;:,"""
    s = re.sub(r"\s*\([^()]*\)", "", s).replace("+-", "±").strip()
    if parts:
        s = "; ".join(s.split("; ")[:parts])
    if len(s) > n:
        s = s[:n].rsplit(" ", 1)[0]
    return s.rstrip(" ;:,-")


def cnc(c, pid: str) -> dict:
    return c["cnc"][pid]


def kept_for_january(c) -> list[tuple[str, str]]:
    i = c["order"].find("Kept for the shop in January")
    out = []
    for ln in c["order"][i:].splitlines()[1:]:
        m = re.match(r"- \*\*(MK-\w+)\*\* (.*)", ln)
        if m:
            out.append((m.group(1), m.group(2)))
        elif ln.startswith("## "):
            break
    return out


def outside_cut(c) -> list[dict]:
    return md_table(c["order"], "## 5. Outside-cut pieces")


def bm_pieces(c) -> list[dict]:
    i = c["bm"].find("<!-- BEGIN pieces -->")
    return md_table(c["bm"][i:], "<!-- BEGIN pieces -->")


def bench_rows(c) -> list[dict]:
    """fit.json's parts under the bench top, one row a part (the deeper end), shallow to deep."""
    best = {}
    for r in c["fit"]["bench"]["below_bench_top"]:
        if r["part"] not in best or r["depth_below_bench_top"] > best[r["part"]]["depth_below_bench_top"]:
            best[r["part"]] = r
    return sorted(best.values(), key=lambda r: r["depth_below_bench_top"])


def j4(c, pid: str) -> dict | None:
    """A piece's line on the Jan 4 list (shop/out/jan4.csv at es.BASE21), with its middle- and high-case dates."""
    rs = c["j4"].get(pid) or []
    return rs[0] if rs else None


def j4_inhand(c, pid: str) -> tuple[str, str]:
    """(the 'In hand' text, its tag) for a piece on the Jan 4 list: the review's middle case if placed Jan 5."""
    r = j4(c, pid)
    if r and r["mid"]:
        return f"about {r['mid']} ({r['high']} high)", "model"
    return "not on the Jan 4 list", "gap"


def xdate(c) -> str:
    """Xometry's five, in hand (bought.csv's vendor estimate)."""
    return dmd(c["x_in"])


def audit_rows(c, pat: str) -> list[dict]:
    return [r for r in c["audit"] if re.search(pat, r.get("assumption", "") + " " + r.get("used_in", ""), re.I)]


# ------------------------------------------------------------------------------------------- 1. opening
def opening(S: Story, c: dict):
    sec = "Making parts"
    xom = [p for p, r in c["cnc"].items() if r["recommendation"].startswith("Xometry")]
    scs = [p for p, r in c["cnc"].items() if r["recommendation"].startswith("SendCutSend")]
    jan = [p for p, r in c["cnc"].items() if r["recommendation"] == "make in January"]
    oc = outside_cut(c)
    oc_now = [r for r in oc if r["approve"] not in ("-", "") and not r["vendor"].startswith("Ruland")]
    n_print = [p for p, r in c["slice"].items() if r["why"].endswith(": print")]
    S.title(sec, "Making parts",
            "BYU's shop from Jan 6, Xometry and SendCutSend, the flat parts, the H2D prints, the screw drive and "
            "three build modules, and the two boards",
            "Chapter two: making the parts. This is every part F T 1 needs that is made rather than bought: where it "
            "is made, by whom, when, and how it is checked before it goes to assembly.", prs=[562, 545, 504])
    n_x = len([p for p in xom if p != "MK-07"])
    S.add(sec, "Where FT-1's made parts come from",
          f"Since December 16 the shops are closed over the break, so the plan changed. On December 18, {n_x} "
          f"precision pieces were bought from Xometry, and the T3 block on its own order. SendCutSend's {len(scs)} "
          f"C N C pieces and the {len(oc_now)} flat pieces from two laser cutters wait for the January 4 list. "
          f"{len(jan)} pieces, and port plate S, wait for the shop in 117 E B, which opens on January 6. "
          f"{len(n_print)} parts print on the lab's H2D, and the scan controller boards were bought assembled from "
          "JLC P C B.",
          img("ch2-where.png"),
          [F("Xometry, bought Dec 18", f"{n_x} pieces + MK-24-S (T3 block)", "source"),
           F("SendCutSend CNC", f"{len(scs)} pieces, on the Jan 4 list", "source"),
           F("117 EB from Jan 6", f"{len(jan)} pieces + port plate S + the box's holes", "source"),
           F("Flat, on the Jan 4 list", f"{len(oc_now)} pieces", "source"),
           F("Source", "bought.csv, jan4.csv (PR 294)", "source"),
           F("Build modules", "drive, ports, tall Ø40, T3 pieces: after Jan 5", "source")],
          min_s=12, prs=[562], v21="changed")
    S.add(sec, "What changed since v1",
          "A lot has changed since the first version of this video. Five of the precision pieces v1 machined over "
          "the break were bought from Xometry on December 18, because the shops are closed. The Zaber piston is gone: a B Y U built screw drive moves "
          "three swappable build modules, and it needs new parts of its own. Pull request 504 wrote the Haas "
          "programs v1 showed as missing. And the scan controller and the piston board are custom boards now.",
          lst("v2 against v1 (4582bad)", [
              ("CNC: Xometry's 5 bought Dec 18; SendCutSend on the Jan 4 list", "MK-07 left out", "source"),
              ("Zaber piston and rod-end block → BYU screw drive, quick clamp", "PR 562", "source"),
              ("Three build modules: shallow Ø40, tall Ø40, T3", "PR 562", "source"),
              ("Haas posts, ST-25Y, rotary, port-block and box programs", "PR 504", "source"),
              ("Jacob joins: CAM and the machinist's checks", "PR 545", "source"),
              ("Scan controller board + piston and hopper board (JLCPCB)", "issues 551, 552", "source"),
              ("Hammond 1590D enclosure, machined and its hood bent at BYU", "issue 551", "source"),
              ("KMTS50E brackets, AE hold-down, monitoring ports: wait", "later", "source"),
          ]), [F("v1 pieces gone", "rod-end block MK-15c, X-VSR20A brackets", "source"),
               F("Details", "CHANGES-V21.md in this folder (v2 to v2.1)", "source")], min_s=12, prs=[562, 504, 545],
          v21="changed")
    m = c["machines"]
    rows = []
    for k in ("ST-25Y", "DM-1", "VF-4"):
        r = m[k]
        spec = r["key_specs"].split(";")[0]
        rows.append([r["machine"], spec[:58], r["used_here_for"][:52]])
    S.add(sec, "The Haas machines in 117 EB",
          "Three Haas machines in the M E prototyping lab, 117 E B, do the January work: the S T 25 Y mill-turn, "
          "the D M 1 drill-mill, and the V F 4 with its rotary. A lab assistant runs or signs off every Haas "
          "session, and each machine is booked for at most seven hours a day.",
          table("117 EB (shop/machines.csv)", ["Machine", "Key spec", "Used here for"], rows,
                tags=["source"] * 3, full=True), min_s=10)
    S.add(sec, "Who makes what, and when",
          "The break plan names the people. Chris and Jacob write the January programs on December 17 and 18. Josh "
          "and Audrey do the bench work on the bought pieces as they land, which is now from about January 6. From "
          "January 6, Chris, Audrey, Josh and "
          "Ronnie run the three Haas machines, and Brandon reviews each day's programs and videos remotely.",
          lst("People in the break plan (PR 545, shop/break-plan.md)", [
              ("Chris: CAM Dec 17-18; 117 EB and assembly from Jan 6", "", "source"),
              ("Jacob: in person Dec 17-22, remote to Jan 5: programs", "", "source"),
              ("Josh: bench work as the pieces land, Jan 6-13 (was Dec 23, 30)", "", "model"),
              ("Audrey: receiving, bench work, 117 EB from Jan 6", "", "source"),
              ("Ronnie: 117 EB from Jan 6 (assumed back)", "", "estimate"),
              ("Brandon: remote review of CAM and videos", "from Dec 19", "source"),
              ("117 EB's lab assistant: runs or signs off each Haas session", "", "source"),
              ("Every session filmed on the neck-mounted POV camera", "", "source"),
          ]), [F("From Jan 6", "4 h a day each, around classes", "estimate"),
               F("Machine cap", "7 h a day (5.5 h Tuesdays)", "source"),
               F("Confirmed", "hours and sign-offs: not yet", "gap")], min_s=11, prs=[545], v21="changed")
    S.add(sec, "Lab access over the break",
          "Over the break, 117 E B has no staff, so nothing is machined from December 18 to January 5. The "
          "Crabtree machining lab might open for one favor session on December 21, for the piston rod and the beam "
          "tube's lathe work, but only with our own tooling. C B 154 is for receiving, bench work and printing.",
          table("Lab access (PR 545, shop/break-plan.md)", ["Lab", "Over the break", "What the plan does"], [
              ["117 EB (Haas)", "no staff Dec 18 - Jan 5", "machining from Wed Jan 6"],
              ["101 CTB (manual)", "Mon Dec 21 only, as a favor", "MK-06a, then MK-10a's lathe work"],
              ["CB 154 (the build's lab)", "not a shop", "receiving, bench work, printers"],
          ], tags=["source", "source", "source"]),
          [F("117 EB from Jan 6", "Mon-Fri 8:15-5, closed Tue 10:30-noon", "source"),
           F("101 CTB session", "only if the lab is opened as a favor", "gap"),
           F("CB 154 over the break", "building access to confirm", "gap")], min_s=10, prs=[545])
    S.add(sec, "How to read a toolpath clip",
          "The milled pieces are shown from their real programs. Each clip is a top view of one setup: the blue is "
          "what the tool has cut, dark near the top and light at depth, dashed gray lines are rapids, and the "
          "orange ring is the tool at its real diameter. The turned pieces are shown as the backplots pull request "
          "504's lathe simulator drew.",
          lst("The clips and backplots", [
              ("Clip: top view of one mill setup, from fab/gcode", "", ""),
              ("Blue: cut, dark = shallow, light = deep", "", ""),
              ("Dashed gray: rapids; orange ring: the tool", "", ""),
              ("Clock: the program's own feeds, rapids at 25.4 m/min", "", "model"),
              ("Backplot (PR 504): lathe programs in r-z, blue turning", "", ""),
              ("... green live tools, red dotted rapids", "", ""),
              ("Every program: simulated, none run on a machine", "", "gap"),
          ]), [F("Mill programs", "fab/gcode (FreeCAD, LinuxCNC post)", "source"),
               F("Haas versions", f"{c['haas']['summary']['n_ok']} of {c['haas']['summary']['n']} checked", "source"),
               F("Not shown", "tool changes, loading, touch-off", "")], min_s=10, prs=[504])


# ------------------------------------------------------------------------------------------- 2. before the shops open
def before(S: Story, c: dict):
    sec = "Dec 17 - Jan 5"
    S.title(sec, "Before the shops open", "Thursday, December 17 to Tuesday, January 5: prints, programs, and the "
            "bench work on what arrives", "Before the shops open: December 17 to January 5. Nothing is machined; "
            "the lab prints, writes the January programs, and finishes the pieces vendors send.", prs=[545])
    s18 = c["slice"]["MK-18a"]
    r18 = sessions(c, "MK-18a", "lab printer")[0]
    S.add(sec, "H2D: the guide-laser target stand",
          f"On December 17, 117 E B's last open day, the lab's H2D prints the guide-laser target stand in "
          f"polycarbonate: about {round(float(s18['hours_each']))} hours, unattended. Before sending, Chris reads "
          "both installed nozzle diameters off the printer; this print uses one nozzle, and it must be 0.2 or 0.4 "
          "millimeters.",
          img("drw-MK-18a.png", "drawn as a milled block; printed as a ribbed shell"),
          [F("Printer", "H2D, one 0.4 mm nozzle, PC", "source"),
           F("Profile", s18["profile"].split(", ", 1)[1], "source"),
           F("Time", f"{s18['hours_each']} h, {s18['filament_g_total']} g", "model"),
           F("Session", sess_txt(r18), "estimate"),
           F("Check first", "both nozzle diameters, read off the printer", "")], prs=[545])
    r17 = sessions(c, "MK-17b", "lab printer")[0]
    s17, s20a, s20c = c["slice"]["MK-17b"], c["slice"]["MK-20a"], c["slice"]["MK-20c"]
    S.add(sec, "H2D: lead bracket, camera foot, three wedges",
          "Jacob's print the same day: FT-0's lead terminal bracket, the camera post's foot, and three Scheimpflug "
          "wedges. The wedges print on a 0.2 millimeter nozzle at 0.1 millimeter layers, so the H2D's nozzles are "
          "read again before sending.",
          img("drw-MK-20c.png", "MK-20c, one of three wedges; MK-17b and MK-20a print in the same session"),
          [F("MK-17b bracket", f"{s17['hours_each']} h, {s17['filament_g_total']} g", "model"),
           F("MK-20a foot", f"{s20a['hours_each']} h, {s20a['filament_g_total']} g", "model"),
           F("MK-20c wedges", f"3 × {s20c['hours_each']} h, {s20c['filament_g_total']} g", "model"),
           F("Nozzle", "0.2 mm for the wedges; 0.4 mm for the rest", "source"),
           F("Session", sess_txt(r17), "estimate"),
           F("Wedge angles, PR 504", "{} {}".format(*re.search(r"MK-20c settled at the model's ([\d.]+, [\d.]+ and "
                                                              r"[\d.]+°), (±[\d.]+°)", c["sp_readme"]).groups()),
             "source")], prs=[545, 504])
    S.add(sec, "Fit-check copies on the open printers",
          "On the same day, the open printers start plastic copies for fit checks: the window stack, and the beam "
          "tube's half-shells. On December 21 Josh and Jacob fit them together and against their drawings, and log "
          "what to change before January's metal.",
          table("Fit-check prints (printed/out/slice.csv)", ["Copy", "Printer", "Hours"], [
              ["Window ring, slide holder base and cover", "A1 or MK4S, PLA",
               h1(sum(float(c["slice"][p]["hours_each"]) for p in ("MK-02a", "MK-02d", "MK-02e")))],
              ["Beam-tube half-shells", "Prusa XL", h1(c["slice"]["MK-10a"]["hours_each"])],
          ], tags=["model", "model"]),
          [F("Profile", "0.28 mm, 2 walls, PLA or PETG", "source"),
           F("Fit-check", "Mon Dec 21, Josh and Jacob", "source"),
           F("Where", "117 EB's printers, collected by 5 pm", "source")], prs=[545])
    cam_rows = [r for r in c["bp"] if r["machine_or_work"] == "CAM"]
    al = re.search(r"CAM allowance covers this work:\s+(\d+) h for the pieces kept for January\s+\(([\d-]+) h\)",
                   c["bpmd"])
    S.add(sec, "The January CAM, Dec 17 and 18",
          "At a desk, Chris and Jacob write the January programs before Chris leaves at midday on December 18. "
          "Jacob has run CNC machines, written toolpaths and done manual machining, so the plan gives him the "
          "machinist's checks no one had done: the Crabtree session's tooling list, and what 117 E B's holders, "
          "turret and jaws really are.",
          table("CAM sessions (PR 545, out/break-plan.csv)", ["Day", "Who", "Pieces", "Hours"],
                [[dmd(r["date"]), r["person"], r["pieces_or_task"], f"{r['hours_expected']} "
                  f"({r['hours_low']}-{r['hours_high']})"] for r in cam_rows],
                tags=["estimate"] * len(cam_rows)),
          [F("Jacob", "in person Dec 17-22, remote to Jan 5", "source"),
           F("117 EB read-off", "Dec 17: holders, turret, jaws, control", "source"),
           F("CAM allowance", f"{al.group(1)} h for January's pieces ({al.group(2)})", "estimate")], min_s=9,
          prs=[545])
    hs = c["haas"]["summary"]
    S.add(sec, "Jacob's remote list, and what PR 504 already did",
          "From December 23 Jacob works remotely: Haas posts for the mills, the S T 25 Y programs, the collimator "
          f"adapter's bore once the collimator is measured, and a run sheet for January 6 to 8. Pull request 504 "
          f"has already written most of it: {hs['n_ok']} mill programs posted for the Haas control and checked move "
          f"for move, and {len(c['st'])} lathe programs, all proven only in simulation.",
          table("Jacob's remote tasks (PR 545) against PR 504", ["Task, due", "PR 504"], [
              ["Haas posts for the DM-1 and VF-4, by Dec 29", f"{hs['n_ok']}/{hs['n']} posted, same moves"],
              ["ST-25Y programs, by Jan 4", f"{len(c['st'])} programs, lathe-simulated"],
              ["VF-4 rotary: tubes and collars", f"{len(c['rot'])} programs, voxel-checked"],
              ["The box's holes (E1)", f"{len(c['box']['programs'])} programs, one a face"],
              ["MK-22b's bore, after the collimator is measured", "waits: collimator about Dec 30"],
              ["Jan 6-8 run sheet, by Jan 4", "not written"],
          ], tags=["source", "source", "source", "source", "gap", "gap"]),
          [F("Haas post", "%, an O number, T M06, G43 H, G53 end", "source"),
           F("Tools", f"up to pocket {hs['max_pocket']} (the DM-1 holds "
             f"{re.search(r'(\d+\+\d+) side-mount', c['machines']['DM-1']['key_specs']).group(1)})", "source"),
           F("Run on a machine", "none yet", "gap")], min_s=11, prs=[504, 545])
    # prove-out ladder
    S.add(sec, "Proving a program out on the Haas",
          "Every new program climbs the same ladder at the control: the Haas graphics with no part, then a dry run "
          "with Z set 50 millimeters high and rapids at a quarter speed, then cheap stock, then the first article on "
          "the real stock at half to three quarters feed. Offsets get adjusted, not the program.",
          lst("The prove-out ladder (PR 504, shop/programs/prove-out.md)", [
              ("1. Graphics, no part: Setting 9 = MM first", "", "source"),
              ("2. Dry run: Z +50 mm, rapids 25 %, single block", "", "source"),
              ("3. Cheap stock (the box door: a 3/4 in. MDF sheet first)", "", "source"),
              ("4. First article on real stock at 50-75 % feed", "", "source"),
              ("Tools by pocket, as each header lists them; G43 H = tool", "", "source"),
              ("Taps: check F against S × pitch", "", "source"),
              ("No cutter compensation: measure the end mills", "", "source"),
          ]), [F("Order, mills", "brackets → discs on FX-1 → window parts", "source"),
               F("Order, ST-25Y", "rods, window ring, heater plate", "source"),
               F("Proved on a machine", "none yet", "gap")], min_s=10, prs=[504])
    S.add(sec, "FX-1: ten discs in one plate",
          "Pull request 504 also draws the fixtures. F X 1 is a half-inch plate with ten pockets, which holds the "
          "substrate discs while their M2 holes are drilled ten at a time. It is the fallback if Xometry's discs "
          "are late.",
          pr_img(504, "shop/programs/fixtures/FX-1.png", "pr504-fx1.png", "FX-1: the ten-pocket plate",
                 "PR 504, shop/programs/fixtures/FX-1.png"),
          [F("Plate", "{}, {} × {}, {} pockets".format(*re.search(
              r"is a (1/2 in\.) plate, (\d+) x (\d+), with (ten Ø[\d.]+)", c["sp_readme"]).groups()), "source"),
           F("Programs", ", ".join(p["onum"] for p in c["fix"]["fx1_programs"]), "source"),
           F("Run", f"{sum(p['run_min'] for p in c['fix']['fx1_programs']):.1f} min, three setups", "model"),
           F("Needed", "only if Xometry's MK-05 is late", "estimate")], prs=[504])
    S.add(sec, "FX-2 and FX-3: the tube mandrel and the port fixture",
          "F X 2 is a one inch mandrel on the rotary and tailstock, with a pair of flanges per tube, to hold the "
          "beam tubes while their seams are slit. F X 3 holds the port blocks by their own S M 1 thread for their "
          "tilted face. F X 3 waits with the port blocks.",
          pr_img(504, "shop/programs/fixtures/FX-2.png", "pr504-fx2.png", "FX-2: the slitting mandrel",
                 "PR 504, shop/programs/fixtures/FX-2.png"),
          [F("FX-2", "1 in. mandrel, rotary + tailstock", "source"),
           F("FX-3", "1 in. plate, SM1 column, on the A axis", "source"),
           F("FX-2 and FX-3 programs", "models and sheets only", "gap")],
          gap="Not programmed yet: FX-2's and FX-3's own parts", prs=[504])
    j23 = [r for r in c["bp"] if r["date"] == "2026-12-23" and r["machine_or_work"] == "hand"][0]
    j30 = [r for r in c["bp"] if r["date"] == "2026-12-30" and r["machine_or_work"] == "hand"]
    def lands(pieces: str) -> str:
        ds = sorted({int(r["mid"].split()[1]) for q in pieces.split() for r in [j4(c, q)] if r and r["mid"]})
        return f"Jan {ds[0]}-{ds[-1]}" if len(ds) > 1 else (f"Jan {ds[0]}" if ds else "")
    unlisted = [q for r in [j23] + j30 for q in r["pieces_or_task"].split() if not j4(c, q)]
    assert unlisted == ["MK-22a"], unlisted  # the narration below says "all but one"
    span = lands(" ".join(r["pieces_or_task"] for r in [j23] + j30))
    assert span == "Jan 8-13", span  # spoken below as "January 8 to 13"
    S.add(sec, "Bench work: planned Dec 23 and 30, now January",
          "The break plan had two bench days to finish what the vendors send: December 23 for the SendCutSend "
          "brackets and gussets and the first laser-cut plates, and December 30 for the rest. Those pieces weren't "
          "bought before the break. All but one are on the January 4 list, and the review's middle case has them "
          "landing about January 8 to 13, so the bench work moves into January, beside the Haas sessions. It isn't "
          "re-planned yet.",
          lst("PR 545's bench sessions, and when the pieces land now",
              [(f"{dmd(r['date'])}, {r['person']}, {r['hours_expected']} h: {r['pieces_or_task']}",
                "land " + lands(r["pieces_or_task"]), "model") for r in [j23] + j30] +
              [(f"{', '.join(unlisted)}, in the Dec 30 session: not on the Jan 4 list", "", "gap")]),
          [F("Work", "deburr, tap, counterbore, check", "source"),
           F("Where", "CB 154's bench", "source"),
           F("Pieces land", f"{span}, Jan 4 list's middle case", "model"),
           F("Bench days", "not re-planned", "gap"),
           F("MK-15a/b", "on the Jan 4 list, but PR 562 has them wait", "source")],
          gap=f"Not re-planned: the bench days, now that the pieces land {span}", min_s=10, prs=[545, 562],
          v21="changed")


# ------------------------------------------------------------------------------------------- 3. bought CNC pieces
def bought(S: Story, c: dict):
    sec = "Bought CNC pieces"
    cc = c["cnc"]
    S.title(sec, "CNC pieces from outside", "Xometry's five, bought Dec 18; the T3 block on its own order; "
            "SendCutSend's brackets and gussets on the Jan 4 list",
            "The C N C pieces from outside vendors, because the shop can't make them before January 6: Xometry's five, "
            "bought on December 18, the T3 block, and SendCutSend's brackets, which wait for the January 4 list.",
            prs=[562], v21="changed")
    rows, tags = [], []
    for p in ["MK-09c", "MK-09g", "MK-02a", "MK-02b", "MK-04", "MK-05", "MK-03", "MK-07"]:
        r = cc[p]
        if r["recommendation"].startswith("SendCutSend"):
            st, inh, tg = "Jan 4 list", j4_inhand(c, p)[0].replace(" high)", ")"), "model"
        elif p == "MK-07":
            st, inh, tg = "left out Dec 18", "port plate S, BYU", "source"
        else:
            st, inh, tg = "bought Dec 18", f"about {xdate(c)}", "source"
        rows.append([p, r["recommendation"].replace(" now", ""), r["qty"], money(num(r["usd"])), st, inh,
                     f"{r['make_hours_expected']} h"])
        tags.append(tg)
    rows.append(["MK-24-S", "Xometry", "1", money(c["t3_repriced"]), "bought Dec 18",
                 f"about Jan {int(c['t3_in'][0][-2:])}-{int(c['t3_in'][1][-2:])}", "—"])
    tags.append("estimate")
    tot_x = sum(num(cc[p]["usd"]) for p in cc if cc[p]["recommendation"].startswith("Xometry"))
    tot_s = sum(num(cc[p]["usd"]) for p in cc if cc[p]["recommendation"].startswith("SendCutSend"))
    S.add(sec, "Bought, on the Jan 4 list, or made in January",
          f"Each piece on the path to F T 1 was weighed three ways: SendCutSend, Xometry, or 117 E B from January 6. "
          f"On December 18 Xometry's five were bought for {say_money(c['x_paid'])} with shipping and tax, after a "
          f"holiday discount of {say_money(c['x_disc'])}, and they land about January 6. The rod gland plate was left "
          f"out. SendCutSend's two pieces, {say_money(tot_s)}, wait for the January 4 list and land about January 13.",
          table("Outside CNC pieces (cnc-compare.csv; bought.csv, jan4.csv at ef2f433)",
                ["Piece", "From", "Qty", "Plan price", "Status", "In hand", "BYU instead"], rows, tags=tags,
                full=True),
          min_s=12, prs=[562], v21="changed")
    # SendCutSend
    r = cc["MK-09c"]
    S.add(sec, "MK-09c: four angle brackets (SendCutSend)",
          f"SendCutSend machines the four angle brackets that join the plates to the cross-beams, from its own 6061 "
          f"at plus or minus five thousandths of an inch. They weren't bought before the break: they are on the "
          f"January 4 list, {say_money(num(r['usd']))}, and land about January 13, the review's middle case. At "
          "the bench they are deburred and checked; the shop would have needed about four hours for them.",
          img("drw-MK-09c.png"),
          [F("Price", f"{money(num(r['usd']))} for {r['qty']}, Jan 4 list", "source"),
           F("In hand", *j4_inhand(c, "MK-09c")),
           F("Tolerance", r["tightest"], "source"),
           F("Bench after", f"{r['bench_h_after_arrival']} h: deburr and check", "estimate"),
           F("Shop instead", f"{r['make_hours_expected']} h", "model")], prs=[562], v21="changed")
    b4 = "shop/programs/out/brackets4.png"
    S.add(sec, "The fallback: four brackets in one vise",
          "If SendCutSend's brackets are late or wrong, pull request 504 has the fallback: one Haas program that "
          "cuts all four brackets in one vise, under four work offsets thirty millimeters apart, each with the same "
          "moves as the single-bracket program.",
          pr_img(504, b4, "pr504-brackets4.png", "MK-09c: four brackets under G54-G57", "PR 504, " + b4),
          [F("Programs", "O10936 (setup A), O10937 (setup B)", "source"),
           F("Offsets", "G55-G57 = G54 + Y 30, 60, 90", "source"),
           F("Check", "each bracket's moves = the single program's", "source")], prs=[504])
    r = cc["MK-09g"]
    S.add(sec, "MK-09g: two gussets (SendCutSend)",
          f"The two head-plate gussets come from SendCutSend too, {say_money(num(r['usd']))} on the January 4 list. "
          "SendCutSend doesn't tap, so their three holes are tapped by hand when they land, about January 13. Pull "
          "request 504 changes two of them from M5 to M4, because the head plate's power-in slot came too close for "
          "an M5: fix the order before it goes in on January 4.",
          img("drw-MK-09g.png"),
          [F("Price", f"{money(num(r['usd']))} for {r['qty']}, Jan 4 list", "source"),
           F("In hand", *j4_inhand(c, "MK-09g")),
           F("Bench after", f"{r['bench_h_after_arrival']} h: tap 3 holes, deburr", "estimate"),
           F("PR 504", "top-edge taps 2 × M5 → 2 × M4", "source"),
           F("The order", "drawn before PR 504's change", "gap")],
          gap="Fix before Jan 4: SendCutSend's gussets are drawn with the M5 holes PR 504 changes", prs=[504, 562],
          v21="changed")
    # Xometry six
    five = ["MK-02a", "MK-02b", "MK-04", "MK-05", "MK-03"]
    assert abs(sum(num(cc[p]["usd"]) for p in five) - c["x_plan"]) < 0.01, "the five plan rows"
    assert abs(num(cc["MK-07"]["usd"]) - c["x_mk07"]) < 0.01, "MK-07's row"
    S.add(sec, "Xometry's five precision pieces, bought Dec 18",
          f"Xometry makes the five pieces with the tightest callouts: the window ring and its flange, the heater "
          f"plate, ten substrate discs and the well block. They were bought on December 18 on one order, "
          f"{say_money(c['x_paid'])} with shipping and tax after a holiday discount of {say_money(c['x_disc'])}. "
          "They are made outside the U S on the economy tier and land about January 6, when each is checked against "
          "its drawing. The rod gland plate was left out, and the T3 block went on its own order.",
          table("Xometry, economy (cnc-compare.csv; bought.csv at ef2f433)", ["Piece", "What", "Plan row", "Tightest"],
                [[p, short(c["pieces"][p]["name"], 38), money(num(cc[p]["usd"])), cc[p]["tightest"]] for p in five] +
                [["MK-07", "Rod gland plate: left out", money(c["x_mk07"]), cc["MK-07"]["tightest"]]],
                tags=["source"] * 6),
          [F("Paid", f"about {money(c['x_paid'])} with shipping and tax", "source"),
           F("Five plan rows", f"{money(c['x_plan'], True)}; discount about {money(c['x_disc'])}", "source"),
           F("In hand", f"about {xdate(c)} (vendor estimate)", "source"),
           F("On arrival", "each against its drawing (review §3)", "source"),
           F("MK-07", f"left out ({money(c['x_mk07'], True)}): port plate S", "source"),
           F("MK-24-S", f"its own order, about {money(c['t3_paid'])}", "source")], min_s=11, prs=[562],
          v21="changed")

    def xom_part(pid, heading, say, gate_txt, extra=(), visual=None, gap="", prs=(562,), v21="changed"):
        r = cc[pid]
        fs = [F("Plan row", f"{money(num(r['usd']))}" + (f" for {r['qty']}" if r["qty"] != "1" else ""), "source"),
              F("Bought", f"Dec 18; in hand about {xdate(c)}", "source"),
              F("Material", c["pieces"][pid]["material"], "source"),
              F("Gate", gate_txt, "source")] + list(extra)
        S.add(sec, heading, say, visual or img(f"drw-{pid}.png"), fs[:6], gap=gap, prs=list(prs), v21=v21)

    def st_fallback(pid, heading, say, name, prs=(504,)):
        ps = st_progs(c, pid)
        p0 = ps[0]
        JOBS.append(("compose_pair", [P(504, f"shop/programs/out/st25y-backplot/{Path(p['file']).stem}.png")
                                      for p in ps[:2]], name,
                     f"{pid}: BYU's fallback on the ST-25Y", " · ".join(f"O{p['onum']} op {p['op']}: {p['title']}"
                                                                       for p in ps[:2])))
        S.add(sec, heading, say, img(name),
              [F("Programs", ", ".join(f"O{p['onum']}" for p in ps), "source"),
               F("Stock", p0["stock"].split(", sawn")[0][:60], "source"),
               F("Holding, op 1", p0["hold"][:70], "source"),
               F("Run", f"{st_min(c, pid):.1f} min, simulated", "model"),
               F("Proved on the machine", "no", "gap")], prs=list(prs))

    xom_part("MK-02a", "MK-02a: the window ring",
             "The window ring's seat holds the laser window against its face seal, so its floor has to be flat to "
             "two hundredths of a millimeter with a circular lay. Its gate was written for the shop: the seat's "
             "flatness swept with an indicator on the machine, and its finish against the comparator plate. "
             "Xometry turns it. It was bought on December 18, and when it lands, about January 6, it is checked "
             "against its drawing, with the window in its seat.",
             short(gate(c, "MK-02a").split(":", 1)[-1], 80),
             [F("Seat", "Ø100.5 +0.10/0, floor flat 0.02", "source")])
    st_fallback("MK-02a", "MK-02a: BYU's fallback on the ST-25Y",
                "If the ring is late or fails its check, the S T 25 Y can make it: pull request 504's first operation "
                "faces the seat, bores it and turns the outline in one chucking from five inch round bar, and the "
                "second faces the base in soft jaws.", "bp-MK-02a.png")
    xom_part("MK-02b", "MK-02b: the window retaining flange",
             "The retaining flange clamps the window from above. Its 0.70 millimeter recess sets how hard the "
             "window's gaskets are squeezed, so its depth is the gate: plus five hundredths, minus nothing, by "
             "depth micrometer.", short(gate(c, "MK-02b"), 80),
             [F("Why turned", "one chucking: recess, bore, spigot", "source")])
    xom_part("MK-04", "MK-04: the heater plate",
             "The heater plate carries the shallow module's cartridges under the substrate. It slides in the well "
             "block's H7 bore, so its diameter is 39.80, zero to minus 25 microns, and the check is simple: it has "
             "to slide through the well block that arrives in the same box.",
             "slides through MK-03's bore; " + short(c["pieces"]["MK-04"]["tol"][0], 40, parts=1),
             [F("Fits", "the shallow Ø40 module", "source")])
    st_fallback("MK-04", "MK-04: BYU's fallback on the ST-25Y",
                "The fallback turns the heater plate from inch and three quarter bar in two operations: the bottom "
                "end with its heater holes from the live tools, then the top end in soft jaws bored to the plate's "
                "own diameter.", "bp-MK-04.png")
    st5, ra5 = c["mk05_step"], c["mk05_ra"]
    S.add(sec, "MK-05: ten discs, maybe to the model",
          "The substrate discs are what the first tracks and coupons are printed on, ten of them. The review found "
          f"that the uploaded model isn't the drawing: the model is {st5[0]} across with three plain holes, the "
          "drawing 39.80 with countersinks. Xometry builds to the model unless the order's note wins, so they may "
          f"come at {st5[0]} with plain holes. Either fits the bore, but plain holes mean countersinking "
          f"{c['mk05_csk_h'][1]} holes, about an hour, before F T 0. And the top face comes machined, not bead "
          "blasted, with no blast cabinet on any list.",
          img("drw-MK-05.png", f"MK-05 as drawn: Ø39.80, countersunk; the uploaded STEP is {st5[0]}, plain holes"),
          [F("Uploaded STEP", f"{st5[0]} across, 3 × Ø{st5[1]} plain holes", "source"),
           F("Drawing", "Ø39.80 0/−0.025, 3 holes countersunk", "source"),
           F("If to the model", f"countersink {c['mk05_csk_h'][1]} holes, about {c['mk05_csk_h'][0]} h, before FT-0",
             "estimate"),
           F("Top face, as ordered", f"machined, Ra {ra5[1]}; not bead-blasted", "source"),
           F("Blast cabinet", f"none on the list; ${c['blast'][0]}-{c['blast'][1]} if none is borrowed", "estimate"),
           F("Fix drafted", "corrected STEP and note, for Sterling to send", "source")],
          gap="Missing: a blast cabinet for the discs' bead-blasted top (the 50 W first shot)", prs=[562], v21="changed")
    oid, port = c["pps_oring"]
    S.add(sec, "MK-07, the rod gland plate: left out",
          "The rod gland plate was left off the December 18 order. Pull request 562 cuts a 57 millimeter port "
          f"through the deck and the box floor, and MK-07 as drawn can't seal it: its face O-ring, {oid} millimeters "
          f"inside, would sit inside the hole. Port plate S replaces it. The review wants it drawn "
          f"on pull request 562 by {c['pps_draw'].replace('Dec', 'December')}, then made in 117 E B.",
          img("drw-MK-07.png", "MK-07 as drawn: left out of the Dec 18 order"),
          [F("Left out", f"{money(c['x_mk07'], True)} row: pays port plate S's stock", "source"),
           F("Why", f"AS568-031 face O-ring, ID {oid}, inside the Ø{port} port", "model"),
           F("Port plate S", f"drawn by {c['pps_draw']} (PR 562), made Jan 6-8", "source"),
           F("Drawing", "not drawn yet", "gap")],
          gap=f"Not drawn yet: port plate S, which replaces MK-07 (due {c['pps_draw']} on PR 562)", prs=[562],
          v21="changed")
    xom_part("MK-03", "MK-03: the shallow module's well block",
             "The well block is the shallow module's build well: a 40 millimeter H7 bore through a 40 millimeter "
             "block, and a powder plane flat to two hundredths. It has its own gauge on the order list: a 35 to 60 "
             "millimeter dial bore gauge.",
             short(gate(c, "MK-03"), 80, parts=2),
             [F("Gauge", "dial bore gauge 35-60 mm (K1)", "source")])
    S.add(sec, "MK-03: BYU's fallback, setup A",
          "If the well block is late or out of tolerance, B Y U's fallback is the D M 1 program the fab plan "
          "posted: setup A faces the top, roughs the outline to mid-height, takes the overflow slot's top half, "
          "and roughs the bore by helix, which is finished with a boring head.",
          clip(c, "MK-03_A", "fallback: the posted program; Xometry makes the piece"),
          clip_facts(c, "MK-03_A", [F("Plays", f"× {c['anim']['MK-03_A']['lapse']:.0f} speed", "model")]),
          prs=[504])
    S.add(sec, "MK-03: BYU's fallback, setup B",
          "Setup B flips the block and does the bottom half the same way, so the bore meets in the middle. That "
          "join is where the bore gauge looks first.",
          clip(c, "MK-03_B", "fallback: setup B, the bottom half"),
          clip_facts(c, "MK-03_B", [F("Gate", short(gate(c, "MK-03"), 60, parts=1), "source")]), prs=[504])
    # T3 block
    a22 = c["adds"]["A22"]
    t0, t1 = c["t3_in"]
    S.add(sec, "MK-24-S: the T3 block, bought on its own order",
          f"The T3 module's well block is a Xometry part too: a 6061 block with the 112.2 by 51.2 millimeter bore "
          f"and its overflow slot cut by wire E D M. It was bought on December 18 on its own order, re-priced at "
          f"${c['t3_repriced']:.0f}, {say_money(c['t3_paid'])} with tax, and lands about January "
          f"{int(t0[-2:])} to {int(t1[-2:])}. It replaces the outside wire E D M the old plan sent the shop's block to.",
          img("drw-MK-24.png", "MK-24 as drawn; Xometry's MK-24-S includes the bore and slot"),
          [F("Paid", f"about {money(c['t3_paid'])} with tax (re-priced {money(c['t3_repriced'])})", "source"),
           F("In hand", f"about {dmd(t0)[4:]}-{int(t1[-2:])} (estimate from the quote's 18 days)", "estimate"),
           F("Bore", "112.20 × 51.20 mm, R5, through 40", "source"),
           F("Gate", short(gate(c, "MK-24"), 62), "source"),
           F("Budget line", f"A22 (F1e in bought.csv); plan {money(num(a22['ext_usd']), True)}", "source")],
          prs=[562], v21="changed")


# ------------------------------------------------------------------------------------------- 4. 117 EB from Jan 6
def january(S: Story, c: dict):
    sec = "117 EB, Jan 6-8"
    S.title(sec, "117 EB from January 6", "The pieces the shop keeps: collimator adapter, lens collar, beam tube, "
            "rod, standoffs, port blocks, and the box's holes",
            "117 E B, from January 6: the pieces the shop keeps.", prs=[545, 562])
    kept = kept_for_january(c)
    ph = c["pps_hours"]
    S.add(sec, "Three days on three Haas machines",
          f"The shop keeps {len(kept)} pieces for January, plus the box's holes. In the break plan they fill three "
          "days, January 6 to 8, on all three Haas machines, with the bench work beside them. Port plate S joins "
          f"them, about {ph[0]} hours on the S T 25 Y and the D M 1, once it is drawn.",
          img("ch2-jan.png", "PR 545's sessions; port plate S isn't on them yet"),
          [F("Pieces kept", f"{len(kept)} + the box (E1)", "source"),
           F("Expected", f"{sum(num(c['cnc'][p]['make_hours_expected']) for p, _ in kept):.1f} h of shop work",
             "model"),
           F("Port plate S", f"about {ph[0]} h ({c['pps_range'][1]}-{c['pps_range'][2]}), {ph[1]}-{ph[2]}", "model"),
           F("Sessions", "PR 545, out/break-plan.csv", "source"),
           F("Booked", "Chris books Jan 6-15 on Dec 17", "source"),
           F("Run sheet", "Jacob's, due Jan 4", "gap")],
          gap=f"Not drawn yet: port plate S, about {ph[0]} h on the ST-25Y and DM-1, {ph[1]}-{ph[2]} "
              f"(due {c['pps_draw']})", min_s=10, prs=[545, 562], v21="changed")
    # MK-22b
    p = c["pieces"]["MK-22b"]
    S.add(sec, "MK-22b: the collimator adapter",
          "First on the D M 1 on January 6: the collimator adapter, which holds the laser's collimator on the scan "
          "head's input plate. Its 84 millimeter flange and slit sleeve come from three and a half inch square bar. "
          "Its bore is cut to the collimator's measured diameter plus a tenth, so it waits for the laser to arrive.",
          img("drw-MK-22b.png"),
          [F("Stock", p["stock"].split(":")[0], "source"),
           F("Bore", "collimator's measured Ø + 0.10", "source"),
           F("Measured", "at the laser check-in, about Dec 30", "estimate"),
           F("Session", shop_sessions(c, "MK-22b"), "estimate"),
           F("Critical path", "S1's last piece", "source")], prs=[545])
    S.add(sec, "MK-22b, setup A: face, flange outline, beam hole",
          "Setup A, plate face up: face the top, cut the flange's outline, and helix the 18 millimeter beam hole "
          "through the three millimeter lip.", clip(c, "MK-22b_A"), clip_facts(c, "MK-22b_A"), prs=[504])
    S.add(sec, "MK-22b, setup B: the sleeve and the bore",
          "Setup B, sleeve end up: face to "
          f"{float(re.search(r'face to ([\d.]+)', c['sheets']['MK-22b_B']['setup']).group(1)):.0f} millimeters, mill "
          "the sleeve and its boss round down to the flange, then the collimator bore and the first set of holes. "
          "The bore in this program is the drawing's "
          "27.10, from photos of the collimator; Jacob re-posts it once the real one is measured.",
          clip(c, "MK-22b_B"), clip_facts(c, "MK-22b_B", [F("Bore as posted", "27.10 +0.05/0 (from photos)",
                                                             "estimate")]),
          gap="Bore re-posted after the collimator is measured (about Dec 30)", prs=[504])
    S.add(sec, "MK-22b, setup C: the clamp-screw hole",
          "Setup C, on its side, drills the clamp screw's hole across the slit. Then, at the bench, the sleeve is "
          "slit a millimeter and a half wide, twenty six long, stopping two millimeters short of the flange.",
          clip(c, "MK-22b_C"), clip_facts(c, "MK-22b_C", [F("Then", "slit 1.5 wide, 26 long, by saw", "source")]),
          prs=[504])
    # MK-10c
    S.add(sec, "MK-10c: the lens collar",
          "On the V F 4: the lens collar, which seats the lens and carries the beam tube's upper spigot. The lens "
          "seat is 121.2 millimeters across and 34 deep on a six millimeter floor, all from one piece of inch and "
          "three quarter plate.",
          img("drw-MK-10c.png"),
          [F("Stock", c["sheets"]["MK-10c_A"]["stock"], "source"),
           F("Session", shop_sessions(c, "MK-10c"), "estimate"),
           F("Instead", f"Xometry: {money(num(c['cnc']['MK-10c']['xom_usd_ft1_qty']))}", "source")], prs=[545])
    S.add(sec, "MK-10c, setup A: the lens bore",
          "Setup A, open end up, on parallels with toe clamps: face to forty, the outline down to eighteen, and the "
          "lens bore with a three quarter inch end mill.", clip(c, "MK-10c_A"), clip_facts(c, "MK-10c_A"),
          prs=[504])
    S.add(sec, "MK-10c, setup B: the spigot and the tube bore",
          "Setup B, floor up: face to the spigot, finish the outline, round the spigot that the beam tube's center "
          f"section slides over, and helix the {re.search(r'tube bore (\d+)', c['sheets']['MK-10c_B']['ops']).group(1)} "
          "millimeter tube bore through the floor and the spigot.",
          clip(c, "MK-10c_B"), clip_facts(c, "MK-10c_B"), prs=[504])
    r = c["rot"]["MK-10c"]
    S.add(sec, "MK-10c on the rotary: the radial holes",
          "The radial holes go in on the V F 4's rotary instead of a setup on its side: pull request 504's program "
          "indexes the collar to three angles, spots the four holes and drills them to tap size, two for M3 and two "
          "for M4 through the wall into the lens bore. A voxel check confirms each hole and that nothing else is "
          "cut.",
          pr_img(504, "shop/programs/out/rotary-backplot/O31031_MK-10c_C4.png", "pr504-rot-MK-10c.png",
                 "MK-10c on the VF-4's rotary (O31031)", "PR 504 backplot: toolpath and the result"),
          [F("Program", r["onum"], "source"),
           F("Run", f"{r['run_min']} min", "model"),
           F("Indexes", str(len(r["indexes"])) if isinstance(r.get("indexes"), list) else str(r.get("indexes")),
             "source"),
           F("Checked", "voxel model, every hole", "model"),
           F("Tapping", "routes.csv: on the 4th axis; O31031 drills only", "gap")], prs=[504])
    # MK-10a
    ps = st_progs(c, "MK-10a")
    JOBS.append(("compose_pair", [P(504, f"shop/programs/out/st25y-backplot/{Path(q['file']).stem}.png")
                                  for q in ps[:2]], "bp-MK-10a.png", "MK-10a on the ST-25Y: both tube ends",
                 " · ".join(f"O{q['onum']} op {q['op']}" for q in ps[:2])))
    S.add(sec, "MK-10a: the beam tube, both ends turned",
          "The beam tube's center section is 6061 tube, three and three quarter inches across with an eighth inch "
          "wall. The S T 25 Y turns both ends in full-wrap soft jaws with a light grip, because the thin wall "
          "crushes easily.",
          img("bp-MK-10a.png"),
          [F("Stock", ps[0]["stock"].split(", sawn")[0], "source"),
           F("Holding", ps[0]["hold"][:70], "source"),
           F("Run", f"{st_min(c, 'MK-10a'):.1f} min, simulated", "model"),
           F("Session", shop_sessions(c, "MK-10a"), "estimate")], prs=[504, 545])
    r = c["rot"]["MK-10a"]
    S.add(sec, "MK-10a on the rotary: M3 holes, then the seams",
          "Then on the V F 4's rotary, on the F X 2 mandrel: eight M3 holes, and both seams slit so the tube comes "
          "apart in two half-shells. The slitting saw is proved on scrap tube first.",
          pr_img(504, "shop/programs/out/rotary-backplot/O31011_MK-10a_R.png", "pr504-rot-MK-10a.png",
                 "MK-10a on the rotary (O31011)", "8 × M3, then both seams slit on FX-2"),
          [F("Program", r["onum"], "source"),
           F("Run", f"{r['run_min']} min", "model"),
           F("Prove first", "slitting saw on scrap tube", "source"),
           F("Then", "baffle and deburr at the bench", "source")], prs=[504])
    # MK-06a
    ps = st_progs(c, "MK-06a")
    JOBS.append(("compose_pair", [P(504, f"shop/programs/out/st25y-backplot/{Path(q['file']).stem}.png")
                                  for q in ps[:2]], "bp-MK-06a.png", "MK-06a on the ST-25Y: the piston rod",
                 " · ".join(f"O{q['onum']} op {q['op']}" for q in ps[:2])))
    S.add(sec, "MK-06a: the shallow module's rod",
          "The piston rod is seamless 304 tube, half an inch across, because its outside is the rod seal's "
          "sealing surface. The S T 25 Y holds it in a collet with a plug in its bore, faces the top end, and cuts "
          "three lead notches and a set-screw dimple with live tools. The gland zone is then polished to Ra 0.4.",
          img("bp-MK-06a.png"),
          [F("Stock", ps[0]["stock"].split(", sawn")[0], "source"),
           F("Run", f"{st_min(c, 'MK-06a'):.1f} min, simulated", "model"),
           F("Gate", short(gate(c, "MK-06a"), 62, parts=1), "source"),
           F("Session", shop_sessions(c, "MK-06a"), "estimate"),
           F("Length", "84.6 for the X-VSR20A; the BYU drive's: not re-drawn", "gap")],
          gap="Not re-drawn: the rod's length for the BYU drive's clamp (PR 562)", prs=[504, 545, 562])
    # MK-03s
    S.add(sec, "MK-03s: four Macor standoffs",
          "Four Macor standoffs set the well's height on the deck, and every module sits on the same four, so the "
          "powder plane is the same for all three. The plan puts them on the S T 25 Y, but 117 E B's lab "
          "assistant says the jaws would crush Macor, so the break plan asks Jacob how he would make them by hand.",
          img("drw-MK-03s.png"),
          [F("Stock", "Macor rod, 5/16 in.", "source"),
           F("Length", "12.70 ±0.02", "source"),
           F("Session", shop_sessions(c, "MK-03s"), "estimate"),
           F("Simplest", "diamond-saw 4 lengths, drill 3.4, lap", "source"),
           F("How, really", "asked of Jacob", "gap")],
          gap="Open: how to hold Macor (the ST-25Y's jaws would crush it)", prs=[545, 562])
    # port blocks
    q = c["ports"]["MK-19b@33.9"]
    S.add(sec, "MK-19b and MK-21a: the port blocks",
          "The camera and light port blocks each take three setups: the S T 25 Y turns the body, the V F 4's rotary "
          "cuts the tilted sealing face on F X 3, and soft jaws finish the collar. The order list still keeps them "
          "for January, but they serve the layer camera and its lights, which wait with the monitoring.",
          pr_img(504, "shop/programs/out/ports-backplot/O31921_MK-19b-box_OP1.png", "pr504-port-MK-19b.png",
                 "MK-19b on the rotary at 33.9° (O31921)", "PR 504 backplot: op 1 on FX-3"),
          [F("Tilts", "MK-19b 33.9°, 24.8°; MK-21a 15°, 30°", "source"),
           F("Gate", short(gate(c, "MK-19b"), 62), "source"),
           F("Sessions", shop_sessions(c, "MK-19b"), "estimate"),
           F("Anodize", "black, after first tracks", "source"),
           F("FX-3 and the blocks", "later, in PR 504", "source")],
          gap="Conflict: kept for January in order-now.md, 'later' in PR 504", prs=[504, 562, 545])
    # the box
    bx = c["box"]
    nh = sum(p["holes"] for p in bx["programs"])
    door = [p for p in bx["programs"] if p["face"] == "door"][0]
    S.add(sec, "E1: the box's holes on the VF-4",
          f"The sealed box's holes are B Y U's: {nh} holes in 14 gauge 304 stainless, six programs on the V F 4, one "
          "for each face. Holes under seven millimeters are spotted and drilled; the rest are helix-milled with a "
          "quarter inch end mill for stainless. The door's program is cut in M D F first. The box itself was ordered "
          "on December 18, but the order isn't confirmed and has no ship date.",
          pr_img(504, "shop/programs/box/box-holes.png", "pr504-box-holes.png", f"E1: {nh} holes on six faces",
                 "PR 504, shop/programs/box/box-holes.png"),
          [F("Programs", ", ".join(p["onum"] for p in bx["programs"]), "source"),
           F("Run", f"{sum(p['run_min'] for p in bx['programs']):.1f} min in all", "model"),
           F("Door", f"{door['holes']} holes, {door['run_min']} min", "model"),
           F("Sessions", shop_sessions(c, "E1"), "estimate"),
           F("The box (E1)", f"pending, about {money(c['e1_usd'])}; no ship date", "gap")],
          gap="Not confirmed: the Saginaw box's order and ship date (E1, pending since Dec 18)", prs=[504, 545],
          v21="changed")
    cf = bx["conflicts"][0]
    S.add(sec, "The door: window bore and camera port",
          "The door's program cuts the 94 millimeter window bore with eight holes on a 55 millimeter radius, the "
          "camera port and two latch cutouts. The voxel check found one conflict: the maker's own latch cutout "
          "stays in the door and reaches under the window ring's gasket face, and the stack's M3 hole at 225 degrees "
          f"breaks into it by {cf['screw_holes_breaking_in'][0]['overlap_mm']} millimeters. That is a purge leak "
          "path, to seal at assembly.",
          pr_img(504, "shop/programs/out/box-backplot/O51001_BOX-DOOR.png", "pr504-box-door.png",
                 "O51001: the door, 16 holes", "PR 504 backplot: toolpath, depth and the result"),
          [F("Window bore", "Ø94.00, 8 × Ø3.40 on R55", "source"),
           F("Holding", "face up on MDF, four toe clamps", "source"),
           F("Conflict", f"latch cutout reaches r {cf['far_r']:.1f}, gasket r 47-60", "model"),
           F("Screw hole breaks in", f"{cf['screw_holes_breaking_in'][0]['overlap_mm']} mm (M3 at 225°)", "model"),
           F("At assembly", "seal the cutout under the gasket (review §2)", "source")],
          gap="Open: Saginaw's latch cutout under the window gasket, a purge leak path to seal at assembly",
          prs=[504], v21="changed")
    fl = [p for p in bx["programs"] if p["face"] == "floor"][0]
    S.add(sec, "The floor: the program predates the floor port",
          "The floor's program cuts a 20 millimeter rod hole and four M5 holes for the old gland. Pull request "
          "562, a day newer, replaces them with a 57 millimeter port, four tapped holes and two dowel holes, for "
          "the build modules. The newer one wins: this program has to be re-posted before January.",
          pr_img(504, "shop/programs/out/box-backplot/O51002_BOX-FLOOR.png", "pr504-box-floor.png",
                 "O51002: the floor, as posted", "Ø20 rod hole and 4 × M5: superseded by PR 562's Ø57 port"),
          [F("As posted", f"{fl['holes']} holes, {fl['run_min']} min", "model"),
           F("PR 562", "Ø57 port, 4 tapped holes, 2 dowel holes", "source"),
           F("Also", "the same port through the deck MK-01", "source"),
           F("Re-posted", "not yet", "gap")],
          gap="Re-post O51002 for PR 562's Ø57 floor port", prs=[504, 562])
    # MK-15c
    S.add(sec, "MK-15c: the rod-end block, replaced",
          "The break plan still has the rod-end block on the D M 1 on January 7 and 8: it clamped the rod to the "
          "Zaber piston stage. Pull request 562 replaces that stage with the B Y U screw drive, and the block with a "
          "twenty millimeter split collar on the drive's carriage arm. So this piece drops out, and its "
          f"{round(num(c['cnc']['MK-15c']['make_hours_expected']))} expected hours go to the drive's own parts.",
          img("drw-MK-15c.png", "v1's rod-end block: no longer in the design"),
          [F("Break plan", shop_sessions(c, "MK-15c"), "estimate"),
           F("Expected", f"{c['cnc']['MK-15c']['make_hours_expected']} h", "model"),
           F("PR 562", "split collar Ø32 × 20 on the carriage arm", "source"),
           F("Collar and arm", "fit in the CAD; not drawn for the shop", "gap")],
          gap="Not drawn: the carriage arm and its split collar (PR 562's CAD only)", prs=[562, 545])
    # v2.1: port plate S, which replaces MK-07 (review section 4)
    ph, pr_ = c["pps_hours"], c["pps_range"]
    S.add(sec, "Port plate S: MK-07 redrawn for the Ø57 port",
          "Port plate S seals the floor port from below for the shallow module and the T3. It is MK-07 redrawn: a "
          "100 millimeter flange with a face O-ring outside the 57 millimeter port, MK-07's two rod-seal grooves and "
          "throat, a boss that fills the port, two dowel holes and four M5 holes. The shop needs about "
          f"{ph[0]} hours on the S T 25 Y and the D M 1, January {ph[1].split()[1]} to {ph[2]}. If it slips, "
          f"Xometry's U S made fastest tier is the fallback, {say_money(c['pps_x'])}. Without it, the floor has an "
          "open hole and the box can't purge.",
          img("pps-port.png"),
          [F("Drawn by", f"{c['pps_draw']}, a run on PR 562 (review §4)", "source"),
           F("Made", f"117 EB, {ph[1]}-{ph[2]}, ST-25Y + DM-1", "source"),
           F("Shop time", f"about {pr_[0]} h ({pr_[1]}-{pr_[2]}), MK-07's hours", "model"),
           F("Fallback", f"Xometry, US-made Fastest, about {money(c['pps_x'])}", "estimate"),
           F("Needed by", f"FT-0 in the box, about {c['ft0_box']}", "model"),
           F("Drawing", "not drawn yet", "gap")],
          gap=f"Not drawn yet: port plate S (owner and drawing by {c['pps_draw']}, PR 562)", prs=[562], v21="new")
    JOBS.append(("pps", c))


# ------------------------------------------------------------------------------------------- 5. the screw drive and modules
def modules(S: Story, c: dict):
    sec = "Screw drive and modules"
    mj, fit = c["mj"], c["fit"]
    a = mj["two_modules"]["a"]
    S.title(sec, "The screw drive and three build modules", "PR 562: one BYU-built screw drive with 120 mm of stroke; "
            "the shallow Ø40, a tall Ø40 and the T3", "The B Y U built screw drive and the three build modules.",
            prs=[562])
    S.add(sec, "One drive under the box, three modules above",
          "In place of the Zaber piston, a B Y U built screw drive hangs under the box beside the well. A module is "
          "everything above the drive's clamp: the well, its plate stack, its rod and the seal where it passes "
          "the box floor. There are three: the shallow 40 millimeter for tracks and coupons, a tall 40 millimeter "
          "for vertical tensile bars, and the T3 for flat bars.",
          pr_img(562, "build-modules/cad/out/iso-below.png", "pr562-iso-below.png", "FT-1 from below, bottom of "
                 "the stroke", "PR 562, build-modules/cad/out/iso-below.png"),
          [F("Stroke", f"{mj['stackup_v40']['stroke']:.0f} mm (tall module)", "source"),
           F("Between hard stops", f"{fit['drive']['travel_between_hard_stops_mm']} mm", "model"),
           F("Screw", "SFU1204 C7, 250 mm; MGN12 rails, 200 mm", "source"),
           F("Motor", "closed-loop NEMA 17, at the bottom", "source"),
           F("Swap", "by hand, cold, about 30 min + purge", "estimate")], min_s=11, prs=[562])
    S.add(sec, "The section: tube, port, drive",
          f"In section the tall module's 52 millimeter tube passes the 57 millimeter port with "
          f"{fit['port']['tube_radial_clearance']} millimeters a side. The screw sits "
          f"{fit['drive']['screw_axis_to_tube_axis_mm']:.0f} millimeters beside the tube on a tower plate, and one "
          "carriage arm reaches under the tube to the rod's clamp.",
          pr_img(562, "build-modules/cad/out/section-y0.png", "pr562-section.png", "Section y = 0, both ends of "
                 "the stroke", "PR 562, build-modules/cad/out/section-y0.png"),
          [F("Tube in port", f"{fit['port']['tube_radial_clearance']} mm a side", "model"),
           F("Screw to tube", f"{fit['drive']['screw_axis_to_tube_axis_mm']:.0f} mm", "model"),
           F("Over-travel", f"{fit['drive']['over_travel_top_mm']:.0f} mm top, "
             f"{fit['drive']['over_travel_bottom_mm']} mm bottom", "model"),
           F("Kit", "mounted flipped: BF10 top, BK10 + motor bottom", "source")], prs=[562])
    a43, a15 = c["adds"]["A43"], c["adds"]["A15"]
    S.add(sec, "The drive's own parts, made at BYU",
          "The drive's bought parts are the screw kit, the rails, the motor kit and the sensors. B Y U makes the "
          "rest from 6061 bar: the tower plate, the hanger plate that hangs it from both support rails, the rail "
          "bases, the motor bracket, and the one-piece carriage arm with its split collar. The CAD fits them; none "
          "has a shop drawing yet.",
          table("Made at BYU for the drive (PR 562 cad; budget-35k/adds.csv)", ["Part", "Stock", "Drawn?"], [
              ["Tower plate, 4 × 11.5 in.", "1/2 × 4 in. 6061 (A43)", "CAD only"],
              ["Hanger plate, on both support rails", "1/2 × 4 in. 6061 (A43)", "CAD only"],
              ["Carriage arm: carriage plate, nut bracket, arm", "1/2 × 4 in. 6061 (A43)", "CAD only"],
              ["Split collar Ø32 × 20 on the rod", "not on the stock list", "CAD only"],
              ["MGN12 rail bases, 31 mm", "A15's 1/2 × 6 in. bar: too thin", "CAD only"],
              ["Motor bracket", "1/2 × 6 in. 6061 (A15)", "CAD only"],
          ], tags=["gap"] * 6),
          [F("A43 stock", money(num(a43["ext_usd"])), "source"),
           F("A15 stock", money(num(a15["ext_usd"])), "estimate"),
           F("Re-cut the stock list", "A15's bar doesn't make the 31 mm bases", "source"),
           F("Shop drawings", "none yet", "gap")],
          gap="Not drawn for the shop: tower, hanger, carriage arm, collar, rail bases", min_s=10, prs=[562])
    S.add(sec, "The floor port: Ø57 through deck and box",
          "Every module passes the same port: a 57 millimeter hole through the deck plate and the box floor, with "
          "four tapped holes and two dowel holes around it. The review adds the port, and pull request 484's ten "
          "M5 holes, to the deck's cutting file before it is ordered on January 4, so O S H Cut cuts them and the "
          "shop only taps. The box floor's port is still B Y U's, in January.",
          img("flat-MK-01.png", "MK-01's flat pattern as drawn; the review adds the Ø57 port before the Jan 4 order"),
          [F("Port", f"Ø{fit['port']['port_d']:.0f}, 4 tapped + 2 dowel holes", "source"),
           F("Deck MK-01", "OSH Cut, Jan 4 list: add the port to its DXF", "source"),
           F("PR 484", "10 × M5 in the deck for its recoater", "source"),
           F("Box floor", "PR 504's floor program to re-post", "gap"),
           F("Under MK-16", "the port takes 47 % of the cup's floor", "model")], prs=[562], v21="changed")
    S.add(sec, "Port plates S and T",
          "Each module type seals the port from below. Port plate S is the old gland plate redrawn as a 100 "
          "millimeter flange with a face O-ring, and a boss that fills the port so the shallow module's overflow "
          "cup keeps its floor. Port plate T is a 6061 ring, 100 by 20, with two radial O-rings on the tall "
          "tube, its bore relieved to 54 between them to keep the ring cool. Port plate S still needs an owner: the "
          "review proposes a run on pull request 562 to draw it by December 28, and 117 E B to make it January 6 "
          "to 8.",
          table("Port plates (PR 562, build-modules/README.md)", ["", "Port plate S", "Port plate T"], [
              ["For", "shallow Ø40 and T3", "tall Ø40"],
              ["Seal", "face O-ring + 2 rod seals", "2 radial FKM O-rings on Ø52"],
              ["Size", "Ø100 flange + boss into the port", "Ø100 × 20 ring"],
              ["Bore", "rod throat", "relieved to Ø54 between grooves"],
              ["Locating", "2 × Ø6 dowels, 4 × M5", "2 × Ø6 dowels at r 42, 4 × M5"],
              ["Stock", "1 × 4 in. 6061 (A43)", "1 × 4 in. 6061 (A43)"],
              ["Drawn", f"no: by {c['pps_draw']} (PR 562)", "CAD only"],
          ], tags=["source"] * 6 + ["gap"]),
          [F("Ring at Ø52.1 bore", "66-105 W, 100-150 °C", "model"),
           F("Relieved to Ø54", "about 37 W, ring < 55 °C", "model"),
           F("Port plate S", f"made Jan 6-8, about {c['pps_hours'][0]} h", "model"),
           F("Drawings", "neither plate drawn for the shop yet", "gap")],
          gap=f"Not drawn yet: port plate S (due {c['pps_draw']}); port plate T's relieved bore", min_s=10,
          prs=[562], v21="changed")
    S.add(sec, "The bench opening, 141 × 117 mm",
          "The drive goes much deeper than the first plan checked. The motor hangs 157 millimeters under the bench "
          "top, so the bench needs a rectangular opening at least 141 by 117 millimeters, not a 75 millimeter "
          "hole. Through it the motor stays 244 millimeters clear of the bench frame.",
          table("Under the bench top, bottom of the stroke (PR 562 fit.json)", ["Part", "Below the bench top"],
                [[r["part"][:44], f"{r['depth_below_bench_top']} mm"] for r in bench_rows(c)[-6:]],
                tags=["model"] * 6),
          [F("Opening", "≥ 141 × 117 mm, x −112 to +29, y ±59", "model"),
           F("Clear below", "about 160 mm", "model"),
           F("Who cuts it", "BYU, in CB 154's bench or the maple top", "source"),
           F("Fallback", "162 mm risers (later, $144)", "source")], min_s=9, prs=[562])
    S.add(sec, "The shallow Ø40: Xometry's pieces",
          "The shallow module is the one in the fast-track plan already: Xometry's well block, heater plate and "
          "discs, bought on December 18, plus the laser-cut nozzle, collector and cup. Its 25 millimeter sleeve set is B Y U's work, "
          f"about {a['byu_h_d25'][0]:.0f} hours.",
          img("drw-MK-03.png", "MK-03, the shallow module's well block (Xometry)"),
          [F("Bought Dec 18", f"MK-03, MK-04, MK-05; in hand about {xdate(c)}", "source"),
           F("Nozzle, collector, cup", "laser cut, Jan 4 list", "source"),
           F("Ø25 set at BYU", f"{a['byu_h_d25'][0]} h ({a['byu_h_d25'][1]}-{a['byu_h_d25'][2]})", "model"),
           F("Builds", "first tracks, coupons", "source")], prs=[562], v21="changed")
    a45 = c["adds"]["A45"]
    S.add(sec, "The tall Ø40: one piece, bored 150 deep",
          "The tall module's well top and its 52 millimeter tube are one piece of 6061, from seven inches of three "
          "and a half inch square bar, bored 40.00 through, 150 millimeters under the powder plane: a 40 "
          "millimeter bore almost four diameters deep.",
          table("Tall Ø40 module made at BYU (PR 562)", ["Piece", "Stock"], [
              ["MK-40 well top + Ø52 tube, bored Ø40.00 × 150", "3-1/2 in. square 6061, 7 in. (A45)"],
              ["Ø39.6 heater plate and ten Ø39.6 substrates", "2-1/2 in. round 6061, 4 in. (A46)"],
              ["Gland cap: 2 rod seals, purge port underneath", "from A46"],
              ["Rod, 1/2 × 0.035 in. 304 tube, potted both ends", "A47"],
              ["Its own overflow slot and cup, outside r 28.5", "not drawn"],
              ["MK-41 hopper, about 275 cm³", "not drawn"],
          ], tags=["source"] * 4 + ["gap", "gap"]),
          [F("Shop hours", f"{a['byu_h_tall'][0]} h ({a['byu_h_tall'][1]}-{a['byu_h_tall'][2]})", "model"),
           F("Bore stock", money(num(a45["ext_usd"])), "source"),
           F("Plate gap, cold", f"{mj['clearance_um']['d39_6_both_cold']:.0f} µm", "model"),
           F("When", "Jan 5-23, after FT-1's own pieces", "estimate"),
           F("Xometry quote", "none for MK-40", "gap")],
          gap="Not drawn: MK-40 with 4 heater holes, its slot and cup; the MK-41 hopper", min_s=10, prs=[562])
    S.add(sec, "The tall tube runs hot",
          f"The tube is one piece with the 200 degree well top, so it runs at 168 to 195 degrees along its length. "
          "So the tall module takes four well-top heaters like the shallow block, a thermocouple per zone, the "
          "relieved bore in port plate T, and a guard around the tube under the box.",
          lst("What the hot tube adds (PR 562)", [
              ("4 cartridges in the well top, as MK-03", "6 in all", "source"),
              ("A thermocouple for each zone", "2", "source"),
              ("Port plate T's bore relieved to Ø54", "about 37 W", "model"),
              ("A guard on the tube under the box (A53)", "$40", "estimate"),
              ("Tube along its length", "168-195 °C", "model"),
              ("FKM seals: inside their rating up to a set point of", "200 °C", "source"),
          ]), [F("Model", "1-D fin, estimated losses", "model"),
               F("Check at commissioning", "thermocouples on the tube and ring", "gap")], prs=[562])
    S.add(sec, "The T3: Xometry's block and BYU's platen",
          "The T3 module takes Xometry's block with its bore, bought on December 18, and B Y U makes its platen, "
          f"substrates, nozzle and collector: {a['byu_h_t3'][0]:.0f} to {a['byu_h_t3'][1]:.0f} shop hours. Pull "
          "request 562 put its first flat bars about February 2 to 10, before the review moved first tracks to "
          "January 28; that date isn't re-planned.",
          img("drw-MK-24.png", "MK-24, the T3 well block"),
          [F("Bought Dec 18", f"MK-24-S; in hand about Jan {int(c['t3_in'][0][-2:])}-{int(c['t3_in'][1][-2:])}",
             "estimate"),
           F("BYU", f"platen, substrates, nozzle, collector: {a['byu_h_t3'][0]:.0f}-{a['byu_h_t3'][1]:.0f} h",
             "model"),
           F("First flat bars", "about Feb 2-10 in PR 562; not re-planned", "gap")], prs=[562], v21="changed")
    JOBS.append(("hours", a))
    S.add(sec, "BYU's hours on the modules",
          "Added up, the modules are B Y U's biggest job after F T 1's own pieces. The tall 40 millimeter module is "
          "about 40 hours, the T3's pieces 37 to 83, and the shallow module's 25 millimeter sleeve set about 21. "
          "None of them is on the break plan's calendar yet.",
          img("ch2-module-hours.png"),
          [F("Tall Ø40", f"{a['byu_h_tall'][0]} h ({a['byu_h_tall'][1]}-{a['byu_h_tall'][2]})", "model"),
           F("T3 pieces", f"{a['byu_h_t3'][0]:.0f}-{a['byu_h_t3'][1]:.0f} h", "model"),
           F("Ø25 set", f"{a['byu_h_d25'][0]} h ({a['byu_h_d25'][1]}-{a['byu_h_d25'][2]})", "model"),
           F("Basis", "by analogy with fab/'s pieces", "estimate"),
           F("On the calendar", "no", "gap")],
          gap="Not scheduled: the modules' shop hours (PR 545's plan predates PR 562)", prs=[562, 545])
    s1, s2, ft0, ft1 = c["mid"]
    S.add(sec, "When each module is ready: the review's middle case",
          "The review re-ran the schedule after the December 18 buys. In its middle case, with the January 4 list "
          f"placed on January 5, S1's checks finish on January {s1.split()[-1]}, full power is January "
          f"{s2.split()[-1]}, first tracks on the shallow module January {ft0.split()[-1]}, and F T 1's first coupons "
          f"February {ft1.split()[-1]}. The B Y U built piston is ready January {c['piston'].split()[-1]}. The tall and "
          "T3 modules' dates are pull request 562's, made before that, and aren't re-planned.",
          table("Dates (review §1, jan4_v2.py's middle case; PR 562)", ["Milestone", "Date"], [
              ["S1 checks done (guide laser, scanner)", s1],
              ["S2 full power into the dump", s2],
              ["BYU-built piston ready (A07-A16)", c["piston"]],
              ["First tracks, shallow Ø40 (FT-0)", f"{ft0} (PR 562 said about Jan 14)"],
              ["First coupons, shallow Ø40 (FT-1)", f"{ft1} (PR 562 said about Jan 26-27)"],
              ["Tall Ø40 made at BYU", "Jan 5-23 in PR 562; not re-planned"],
              ["First vertical bars, tall Ø40", "about Jan 30 - Feb 5 in PR 562"],
              ["First flat bars, T3", "about Feb 2-10 in PR 562"],
          ], tags=["model"] * 5 + ["gap"] * 3),
          [F("Schedule", "jan4_v2.py, middle case (review §1)", "model"),
           F("Swap", "cold, about 30 min + purge", "estimate"),
           F("ID resistor", "1.0 k, 2.2 k, 4.7 k, 10 k", "source"),
           F("Mismatch", "ftctl refuses: MODULE_MISMATCH", "source")],
          gap="Not re-planned: the tall Ø40 and T3 dates (PR 562's predate the review)", min_s=10, prs=[562],
          v21="changed")
    S.add(sec, "Not drawn yet in PR 562",
          "Pull request 562's CAD checks fit; it isn't a set of shop drawings. Before the shop can cut the new "
          "parts, these need drawings, and the drive's stock list needs re-cutting from them. Port plate S has a date, "
          "December 28, but no owner yet, and the review found that pull request 484 uses the same piece numbers as "
          "the tall module.",
          lst("Drawings still to make (PR 562, 'Not done yet')", [
              ("MK-40's own overflow slot and cup, outside r 28.5", "", "gap"),
              ("Port plate S: a run on PR 562, as the review proposes", "by Dec 28", "gap"),
              ("Tower, hanger and carriage-arm plates", "", "gap"),
              ("The rod potted at its top end too", "", "gap"),
              ("A seat for the AE sensor on the arm or collar", "", "gap"),
              ("MK-40 with four heater holes; port plate T's Ø54 relief", "", "gap"),
              ("The tube's guard (A53); the MK-41 hopper", "", "gap"),
              ("MK-40, MK-41: PR 484 uses the same numbers; renumber", "", "gap"),
          ]), [F("Then", "re-cut A15 and A43 from the drawings", "source"),
               F("Who", "none named; the review proposes a run on PR 562 for port plate S", "gap")],
          gap="Seven drawings before the modules' shop work can start", min_s=9, prs=[562], v21="changed")


# ------------------------------------------------------------------------------------------- 6. flat parts
def flat_parts(S: Story, c: dict):
    sec = "Flat parts"
    oc = outside_cut(c)
    now = [r for r in oc if r["approve"] not in ("-", "") and not r["vendor"].startswith("Ruland")]
    tot = sum(num(r["price"]) for r in now)
    S.title(sec, "Flat parts from the laser cutters", "OSH Cut and SendCutSend: plates, rings, nozzle layers, the "
            "overflow cup", "The flat parts, laser cut by two vendors.", prs=[562])
    osh = [r for r in now if r["vendor"] == "OSH Cut"]
    scs = [r for r in now if r["vendor"] == "SendCutSend"]
    on4 = [r["piece"].split()[0] for r in now if j4(c, r["piece"].split()[0])]
    off4 = [r["piece"].split()[0] for r in now if not j4(c, r["piece"].split()[0])]
    hd = c["holder"]

    def when(rs):
        ds = sorted({j4_inhand(c, r["piece"].split()[0])[0] for r in rs if j4(c, r["piece"].split()[0])})
        return " / ".join(ds)
    S.add(sec, "What the vendors cut",
          f"{len(now)} flat pieces were picked on December 17 for {say_money(tot)}, but they weren't bought before the "
          f"break: {len(on4)} are on the January 4 list. O S H Cut, in Spanish Fork, cuts, taps and countersinks the "
          "plates and lands about January 8; SendCutSend cuts the rest and lands about January 13, in the review's "
          "middle case. B Y U does what neither will: a few counterbores, and the bench checks. The cover-slide "
          "holder's two pieces wait on one decision: whether they are redrawn for the head tilt first.",
          table("Outside-cut pieces (order-now.md §5, PR 562; the Jan 4 list at ef2f433)",
                ["Vendor", "Pieces", "In hand (Jan 4 list)"],
                [["OSH Cut", ", ".join(r["piece"].split()[0] for r in osh if j4(c, r["piece"].split()[0])), when(osh)],
                 ["SendCutSend", ", ".join(r["piece"].split()[0] for r in scs if j4(c, r["piece"].split()[0])),
                  when(scs)]] +
                ([["Not on the Jan 4 list", ", ".join(off4), "—"]] if off4 else []),
                tags=["model", "model"] + (["gap"] if off4 else []), full=True), min_s=10, prs=[562], v21="changed")
    S.add(sec, "Two lists disagree on vendors",
          "One finding for the reviewers: the full bill of materials and the order list name different vendors for "
          "several flat pieces. This chapter follows the order list, which is what was approved.",
          table("Vendor by file (bom-full.csv against order-now.md)", ["Piece", "bom-full", "order list"], [
              ["MK-09c brackets", "Xometry", "SendCutSend CNC"],
              ["MK-09g gussets", "OSH Cut (flat)", "SendCutSend CNC"],
              ["MK-11a/b nozzle, collector", "JLC3DP (metal print)", "SendCutSend"],
              ["MK-02d, 09e, 15b, 16, 18b", "OSH Cut", "SendCutSend"],
              ["MK-22a branch plate", "later", "approved Dec 17"],
          ], tags=["source"] * 5),
          [F("Authority here", "order-now.md (PR 562)", "source"),
           F("To fix", "bom-full's vendor and phase columns", "gap")], prs=[562])

    def flat_beat(pid, heading, say, extra=(), gap="", prs=(562,), v21="changed"):
        r = next((x for x in oc if x["piece"].startswith(pid + " ")), None)
        fl = c["flat"].get(pid, {})
        fs = []
        if r:
            fs += [F("Vendor", r["vendor"], "source"), F("Price", r["price"], "source"),
                   F("In hand", *j4_inhand(c, pid))]          # v2.1: the Jan 4 list's middle case, not Dec 28 / Jan 4
        if fl:
            fs.append(F("Flat version", short(re.sub(r"^flat:\s*", "", short(fl["becomes"], 300)), 80), "source"))
        S.add(sec, heading, say, img(f"flat-{pid}.png"), (fs + list(extra))[:6], gap=gap, prs=list(prs), v21=v21)

    flat_beat("MK-01", "MK-01: the deck plate",
              "The deck plate carries the recoater and the well, on the panel studs. O S H Cut cuts it from 3/8 inch "
              "6061 with its taps and countersinks; at the bench, four counterbores for the panel studs. Before it is "
              "ordered on January 4, the review adds the 57 millimeter port and pull request 484's ten M5 holes to "
              "its cutting file.",
              [F("Before Jan 4", "add the Ø57 port and PR 484's 10 × M5 to the DXF", "source")])
    flat_beat("MK-09a", "MK-09a: the scan-head flange plate",
              "The scan-head flange plate bolts to the head's entrance face. O S H Cut cuts it from half-inch 6061, "
              "with T-nut slots that take captive square nuts in place of edge taps.")
    flat_beat("MK-09d", "MK-09d: the head plate's top flange",
              "The top flange spans both cross-beams, and the vendor's countersinks replace the machined version's "
              "counterbores. Pull request 504 adds two cuts this plate doesn't have: the slot for the scan head's "
              "power connector, and a notch round the collimator adapter. The plate ordered from O S H Cut is drawn "
              "without them, so either the order changes or B Y U mills them.",
              [F("PR 504 adds", "power-in slot, notch round MK-22b", "source"),
               F("The flat DXF", "no slot, no notch", "source")],
              gap="Conflict: OSH Cut's MK-09d predates PR 504's power-in slot and notch", prs=(562, 504))
    flat_beat("MK-09f", "MK-09f: the far-side support plate",
              "The far-side support plate sits between both cross-beams under the head. It is cut, tapped and "
              "countersunk by O S H Cut, so the bench only deburrs it.")
    flat_beat("MK-02c", "MK-02c: the inner clamp ring",
              "The inner clamp ring holds the window stack together: a quarter-inch ring with eight M3 and four M4 "
              "taps, cut and tapped by the vendor.")
    flat_beat("MK-02d", "MK-02d: the cover-slide holder base, two layers",
              "The cover-slide holder's base is two layers: the slide's pocket becomes a through-cut in a thin spacer "
              f"on a 3/16 inch base, so no pocket has to be milled. It is on the January 4 list as drawn, a {hd[2]} "
              f"millimeter opening {hd[3]} off center. The 1.5 degree head tilt wants {hd[0]} at {hd[1]} off center. "
              f"Sterling decides by December {c['holder_day'].split()[-1]}: redraw it now, free at the cutters, or buy "
              f"it as drawn and remake it and the cover with the tilt, about ${c['holder_usd']}. The outcome isn't "
              "recorded here.",
              [F("Bore as drawn", f"Ø{hd[2]} at (0, −{hd[3]})", "source"),
               F("For the head tilt", f"Ø{hd[0]} at (0, −{hd[1]})", "model")],
              gap=f"Not recorded: MK-02d/e redrawn for the head tilt, or remade later (about ${c['holder_usd']})")
    e5 = c["p504"]["MK-02e"]
    ord_e = next(r for r in oc if r["piece"].startswith("MK-02e "))
    screws = re.search(r"Screws: (M4 x 40 SHCS with a [\d.]+ mm spacer)", c["parts504"]).group(1)
    mins = [float(m) for m in re.findall(r"## MK-02e_[AB]:.*?\n\n- \*\*Program:\*\*.*?, ([\d.]+) min",
                                            c["sheets504"])]
    S.add(sec, "MK-02e: the cover, settled at 26.6 mm by PR 504",
          f"The cover-slide holder's cover was one of v1's open items: the box's roof made it "
          f"{e5['bbox'][5]:.1f} millimeters tall, more than its plate. Pull request 504 settles it at that height: "
          "it is milled from inch and a quarter plate, faced on both sides, and its four M4 screws become 40 "
          "millimeter screws with a spacer under each head. The order list still approves O S H Cut's 3/8 inch "
          "ring, which pull request 504 says no longer applies. Like the base, its bore waits on the head-tilt "
          "decision.",
          pr_pdf(504, "fab/drawings/MK-02e.pdf", "pr504-drw-MK-02e.png", "MK-02e as PR 504 draws it",
                 "PR 504, fab/drawings/MK-02e.pdf"),
          [F("Height", short(e5["tol"][0], 40, parts=1).replace("height ", ""), "source"),
           F("Stock, PR 504", short(e5["stock"].split(",")[0], 40), "source"),
           F("Screws", screws.replace(" x ", " × ").replace(" with a ", " + "), "source"),
           F("Mill, PR 504", f"2 setups, {sum(mins):.1f} min", "model"),
           F("Jan 4 list", f"{ord_e['vendor']} {ord_e['price']}; bore Ø{hd[2]} or Ø{hd[0]}?", "source"),
           F("Shop time", "not on the break plan", "gap")],
          gap="Conflict: the Jan 4 list buys OSH Cut's flat ring; PR 504 mills MK-02e 26.6 tall", prs=[504, 562],
          v21="changed")
    flat_beat("MK-11a", "MK-11a: the slot nozzle, four layers",
              "The shallow module's slot nozzle is four laser-cut aluminum layers screwed down by the same two M3 "
              "into the well block. The second layer's thickness sets the 4 millimeter slot.")
    flat_beat("MK-11b", "MK-11b: the exhaust collector, four layers",
              "The exhaust collector is the same idea on the far side of the plate: four layers, the second one "
              "the inlet window.")
    flat_beat("MK-16", "MK-16: the overflow cup",
              "The overflow cup is a thin bottom and four bonded frames in place of a pocket milled about "
              f"{round(float(re.search(r'replace the ([\d.]+) mm deep milled pocket', c['flat']['MK-16']['why']).group(1)))} "
              "millimeters deep. Pull request 562's port takes 47 percent of the floor under it, which is why port "
              "plate S gets a boss.", [F("PR 562", "port plate S's boss keeps its floor", "source")])
    flat_beat("MK-18b", "MK-18b: the target plates",
              "Two eighth-inch target plates go on the guide-laser stand, black anodized, with four countersunk "
              "holes.")
    assert j4(c, "MK-22a") is None  # the narration says it isn't on the Jan 4 list
    flat_beat("MK-22a", "MK-22a: the coaxial branch plate",
              "The coaxial branch plate carries an S M 1 bore and a 30 millimeter cage on the mirror block's back "
              "face. The order list approved it on December 17, and the full bill of materials marks it later. "
              "It isn't on the January 4 list.",
              gap="Not on the Jan 4 list: MK-22a, approved Dec 17 in order-now.md, 'later' in bom-full")
    flat_beat("MK-12", "MK-12: the stage shield",
              "The stage shield keeps powder off the recoater stage: bent stainless, 217 millimeters long. It "
              "stays, since the used recoater has the same body.")
    S.add(sec, "MK-15a and MK-15b: approved, but they wait",
          "The piston-stage bracket plate and its riser were drawn for the Zaber piston. Pull request 562's budget "
          "moves them, and the acoustic sensor's hold-down, to later. The January 4 list still buys both, as F T 1 "
          "parts.",
          img("flat-MK-15a.png", "MK-15a, the X-VSR20A bracket plate"),
          [F("MK-15a", next(r["price"] for r in oc if r["piece"].startswith("MK-15a")), "source"),
           F("MK-15b", next(r["price"] for r in oc if r["piece"].startswith("MK-15b")), "source"),
           F("PR 562 budget", "KMTS50E brackets and AE hold-down wait: $179", "source"),
           F("Jan 4 list", f"both, need-by {dmd(j4(c, 'MK-15a')['need_by'])[4:]} (FT-1's parts)", "source")],
          gap="Conflict: the Jan 4 list buys MK-15a/b; PR 562's budget has them wait", prs=[562], v21="changed")


# ------------------------------------------------------------------------------------------- 7. printed parts
def printed(S: Story, c: dict):
    sec = "Printed parts"
    sl = c["slice"]
    pr = [p for p in ("MK-18a", "MK-20a", "MK-20c", "MK-17b")]
    hrs = sum(float(sl[p]["hours_total"]) for p in pr)
    g = sum(float(sl[p]["filament_g_total"]) for p in pr)
    S.add(sec, "Four parts print in PC on the H2D",
          f"Only four parts on the machine are printed: the guide-laser target stand, the camera post's foot, the "
          f"three Scheimpflug wedges and FT-0's lead bracket, about {round(hrs)} hours and {round(g)} grams of "
          "polycarbonate in all. The H2D is the only printer with a heated chamber for polycarbonate.",
          table("H2D prints (printed/out/slice.csv)", ["Piece", "Qty", "Hours", "Grams", "Profile"],
                [[p, sl[p]["qty"], sl[p]["hours_total"], sl[p]["filament_g_total"],
                  sl[p]["profile"].split(", ", 1)[1][:30]] for p in pr], tags=["model"] * 4),
          [F("Total", f"{hrs:.1f} h, {g:.0f} g", "model"),
           F("Times", "PrusaSlicer estimates, ±30 %", "estimate"),
           F("bom-full", "marks these four 'not for FT-1'", "gap")], min_s=9)
    S.add(sec, "MK-20a: the camera post foot",
          "The camera post's foot and the three wedges belong to the layer camera, which waits with the "
          "monitoring. They are small prints, so they print now, in the same session as FT-0's bracket.",
          img("drw-MK-20a.png"),
          [F("Time", f"{sl['MK-20a']['hours_each']} h, {sl['MK-20a']['filament_g_total']} g", "model"),
           F("Profile", sl["MK-20a"]["profile"].split(", ", 1)[1], "source")])
    S.add(sec, "MK-17b: FT-0's lead terminal bracket",
          "The lead terminal bracket holds the heater and thermocouple leads under the gland on F T 0. Chris "
          "finishes it at the bench on December 18.",
          img("drw-MK-17b.png"),
          [F("Time", f"{sl['MK-17b']['hours_each']} h, {sl['MK-17b']['filament_g_total']} g", "model"),
           F("Bench", sess_txt(sessions(c, "MK-17b", "lab bench")[0]), "estimate"),
           F("Also cut", "as bent sheet by OSH Cut (flat/)", "source")], prs=[545])
    S.add(sec, "Rejected for printing",
          "Some parts were tried as prints and rejected: the hopper arms and carriage brackets failed their F E A "
          "checks in carbon-fiber nylon, and the piston riser too. The T3 nozzle and collector print only as "
          "cold-flow prototypes.",
          table("Not printed (printed/out/slice.csv)", ["Piece", "Why"],
                [[p, sl[p]["why"]] for p in ("MK-08d", "MK-08e", "MK-28d", "MK-28e", "MK-15b", "MK-27a", "MK-27c")
                 if p in sl], tags=["source"] * 7),
          [F("Material tried", "PPA-CF / PA6-CF, 5 walls, 40 %", "source")], min_s=8)


# ------------------------------------------------------------------------------------------- 8. the boards
def boards(S: Story, c: dict):
    sec = "Boards and enclosure"
    j, rd = c["jlc"], c["sc_readme"]
    W = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
    drc = re.search(r"KiCad reports (\d+) DRC errors, (\d+) unconnected nets.*?and\s+(\d+) ERC messages", rd, re.S)
    faults = re.search(r"pinout review against the data sheets found (\w+) faults", rd.replace("\n", " ")).group(1)
    n_cpl = re.search(r"\((\d+)\s+placements\)", rd).group(1)
    n_bom = re.search(r"\((\d+) lines, every one with", rd).group(1)
    save2 = re.search(r"instead of five would save about (\$\d+)", rd).group(1)
    econ = re.search(r"Economic assembly at (\$\d+)", rd).group(1)
    shield = re.search(r"It gives (\d+-\d+) dB", rd.replace("\n", " ")).group(1)
    clashes = re.search(r"P3: \*\*(\d+) clashes\*\*", c["encl_readme"]).group(1)
    S.title(sec, "The two boards and their enclosure", "The scan controller board; the piston and hopper board; "
            "the Hammond 1590D, machined at BYU", "The two circuit boards and the scan controller's enclosure.")
    S.add(sec, "The scan controller board",
          "The scan controller replaces the R T C 4 card and its Windows P C. It is a Pico 2 on a four-layer board, "
          "166 by 100 millimeters, that drives the scan head over isolated R S 422, gates the laser through an "
          "optocoupler behind two watchdogs, and sets the laser's power with an isolated zero to ten volt output.",
          repo_img("desktop-lpbf/fast-track/control/scan-controller/kicad/renders/hero-iso.png"),
          [F("Board", "4 layers, 166 × 100 mm, Pico 2", "source"),
           F("KiCad", f"{drc.group(1)} DRC errors, {drc.group(2)} unconnected, {drc.group(3)} ERC", "source"),
           F("Pinout review", f"{W.get(faults, faults)} faults found, all fixed", "source"),
           F("Built or measured", "not yet", "gap")])
    S.add(sec, "Top and bottom, as routed",
          "The routed board, top and bottom. J L C places every part on the top side from the placement file and "
          "the parts list, and each line of the parts list carries an L C S C number.",
          base_img_pair(["control/scan-controller/kicad/renders/top.png",
                         "control/scan-controller/kicad/renders/bottom.png"], "sc-top-bottom.png",
                        "The scan controller board, top and bottom", "control/scan-controller/kicad/renders/",
                        crop="render"),
          [F("Placements", f"{n_cpl} (CPL)", "source"),
           F("BOM lines", f"{n_bom}, each with an LCSC number", "source"),
           F("Files", "kicad/out/jlc/", "source")])
    a30, (a30b, a30s) = c["a30"], c["a30_parts"]
    S.add(sec, "JLCPCB builds and assembles it: bought Dec 18",
          "J L C P C B makes and assembles it: five boards, standard assembly on the top side. The Pico 2 module "
          f"needs standard assembly and an X-ray check. They were bought on December 18 for {say_money(a30[0])}: "
          f"about ${a30b} for the boards and assembly, and about ${a30s} for U P S shipping with duties paid. They "
          f"land about January {int(a30[1][-2:])} to {int(a30[2][-2:])}, and as a custom build they can't be returned.",
          repo_img("desktop-lpbf/fast-track/control/scan-controller/kicad/out/jlc_live_pcba_2026-12-17.png",
                   "JLCPCB's live quote page, Dec 17"),
          [F("5 assembled, Dec 18", f"about {money(a30[0])} in all", "source"),
           F("Boards and assembly", f"about ${a30b}", "source"),
           F("Shipping, duties, fees", f"about ${a30s} (UPS, duties paid)", "source"),
           F("In hand", f"about {dmd(a30[1])[4:]}-{int(a30[2][-2:])} (vendor estimate)", "source"),
           F("Returns", "none: a custom build", "source"),
           F("Budget line", "A30", "source")], prs=[562], v21="changed")
    S.add(sec, "Ordered with Confirm Parts Placement on",
          "It was ordered with J L C's confirm parts placement option on, so J L C sends its placement for approval "
          "before assembly. Every part's rotation is checked then, because the rotations are a tool's default "
          "corrections, not verified ones. The three surge diodes come first: their band goes on the rail side.",
          lst("Ordering at JLCPCB (scan-controller/README.md; bought.csv)", [
              ("4 layers, 1.6 mm, JLC04161H-7628 stackup", "", "source"),
              ("PCB Assembly, Standard, top side", "", "source"),
              ("BOM (84 lines) and CPL (190 placements) uploaded", "", "source"),
              ("Confirm Parts Placement: on", "Dec 18", "source"),
              ("Check every part's rotation when JLC asks", "", ""),
              ("... the surge diodes D2, D10, D11 first", "", "source"),
              ("Bought Dec 18", "A30", "source"),
          ]), [F("Ordered", "Dec 18, Confirm Parts Placement on", "source"),
               F("Rotations", "not verified JLC orientations", "gap")], min_s=9, v21="changed")
    S.add(sec, "Bring-up on the bench, and the Jan 12 gate",
          f"The boards land about January {int(c['a30'][1][-2:])} to {int(c['a30'][2][-2:])}, and there is no written "
          "bring-up plan yet, only scattered checks: ringing on the isolated 3.3 volt rail under a load step, the zero "
          "to ten volt full scale calibrated in firmware, and a bench test with the guide beam only and a scope on "
          "every test point. On January 12 the board meets its bench gate, with no R T C 4 to copy: its frames decode "
          "cleanly with sigrok's decoder on a logic analyzer, a command of plus or minus 1,000 moves the spot about "
          "2.7 millimeters, it reads the head's status bits, it traces the calibration grid, and it drops the gate on "
          f"all three watchdog tests. If it misses, a used R T C 4 card is the fallback, about ${c['rtc4_usd'][0]} to "
          f"${c['rtc4_usd'][1]} and about a week to find and ship.",
          repo_img("desktop-lpbf/fast-track/control/scan-controller/kicad/renders/block-laser.png",
                   "the laser block: gate and 0-10 V"),
          [F("+3V3_H", "check for ringing on a load step", "source"),
           F("Full scale", "9.970 V, calibrated in firmware", "source"),
           F("First test", "guide beam only, scope on every test point", "source"),
           F("Jan 12 gate", "PR 556's checks, less the RTC4 copy", "source"),
           F("If it misses", f"a used RTC4, ${c['rtc4_usd'][0]}-{c['rtc4_usd'][1]}, about a week", "source"),
           F("Bring-up plan", "not written", "gap")],
          gap="No written bring-up plan for the scan controller board", prs=[556], v21="changed")
    eb = sum(num(r["ext_usd"]) for r in c["encl_bom"])
    box = next((r for r in c["encl_bom"] if "1590D" in r["item"] or "1590D" in r.get("part_number", "")), None)
    S.add(sec, "The Hammond 1590D enclosure",
          "The board goes in a Hammond 1590D die-cast aluminum box, with a bent aluminum hood over its three "
          "pluggable terminals that carries the cable glands. It sits on the bench where the P C tower stood, and "
          f"gives {shield.replace('-', ' to ')} decibels of shielding at the scan clock's 2 megahertz.",
          repo_img("desktop-lpbf/fast-track/control/scan-controller/enclosure/img/enclosure-exploded.png"),
          [F("Box", f"Hammond 1590D, {money(num(box['ext_usd']))}" if box else "Hammond 1590D", "source"),
           F("All its parts", money(eb), "source"),
           F("Shielding at 2 MHz", f"{shield} dB", "model"),
           F("Clashes at P3", clashes, "model")])
    S.add(sec, "BYU machines the box and bends the hood",
          "B Y U's part is the box's openings and the hood. The box gets a D-sub cutout and spot-face, three "
          "rectangular cutouts, a U S B slot, eight holes and three M3 taps, and engraved labels. The hood is 1.5 "
          "millimeter 5052, bent four times. A real 1590D is measured before any cut.",
          repo_img("desktop-lpbf/fast-track/control/scan-controller/enclosure/img/enclosure-lid-labels.png"),
          [F("Box", "2-3 h by hand, under 1 h on a CNC mill", "estimate"),
           F("Hood", "5052-H32 1.5 mm, 4 bends, about 1.5 h", "estimate"),
           F("Labels", "engraved 0.4 mm deep", "source"),
           F("Drawing or program", "STEP only: no drawing, DXF or G-code", "gap"),
           F("First", "measure a real 1590D", "source")],
          gap="Not drawn for the shop: the box's cutouts and the hood's flat pattern")
    S.add(sec, "The piston and hopper board",
          "The second board rides in the same J L C P C B order. Its Pico 2 runs the screw drive's closed-loop "
          "driver, reads the linear scale and the home and over-travel switches, measures the piston's and the "
          "recoater's 48 volt currents on every stroke, and drives the hopper's vibration motor.",
          repo_img("desktop-lpbf/fast-track/control/custom-pcbs/img/phb-block.png"),
          [F("Why now", "the only stroke-load check either axis has", "source"),
           F("Replaces", "Teensy 4.1, a perfboard, a relay", "source"),
           F("Safety chain", "none of it on a custom board", "source")])
    tot = re.search(r"\*\*Total\*\* \| \*\*(\$[\d-]+)\*\* \| \*\*(\$[\d-]+)\*\*", c["phb_jlc"])
    S.add(sec, "Its schematic, and no layout yet",
          "The piston and hopper board is a schematic and a parts list, not a layout yet: there is no KiCad "
          "board and no Gerbers. J L C places the surface-mount parts on two of five boards, and the through-hole "
          "parts are soldered at B Y U.",
          repo_img("desktop-lpbf/fast-track/control/custom-pcbs/img/phb-schematic-2.png",
                   "sheet 2: the Pico 2, watchdog, CL42T and AS5311"),
          [F("Order", "5 PCBs, 2 assembled", "source"),
           F("Total, 2 assembled", tot.group(2) if tot else "$161-232", "estimate"),
           F("Through-hole", "soldered at BYU", "source"),
           F("Carrier", "a printed PETG DIN-rail carrier", "source"),
           F("Layout, Gerbers", "none", "gap")],
          gap="Not laid out: the piston and hopper board (schematic only)")
    S.add(sec, "Bench checks when its parts land",
          "Its open checks are bench checks for when the parts arrive: the closed-loop driver's enable behavior, a "
          "current sensor carrier on the piston kit about January 7, and the vibration motor's start current "
          "against the H-bridge's trip.",
          lst("Open design checks (custom-pcbs/README.md)", [
              ("CL42T's ENA behavior", "", "gap"),
              ("ACS724 carrier on the piston kit", "about Jan 7", "estimate"),
              ("Motor start current against ITRIP and the fuse", "", "gap"),
              ("Each a bench check when the parts arrive", "", ""),
              ("Its budget line: proposed, not in budget-35k/adds.csv", "", "gap"),
          ]), [F("Lead", "built in 5-7 days, DHL 3-5", "estimate"),
               F("In hand", "first week of January", "estimate")])


# ------------------------------------------------------------------------------------------- 9. wrap-up
def wrap(S: Story, c: dict):
    sec = "What is still open"
    a = c["mj"]["two_modules"]["a"]
    lo_h = a["byu_h_tall"][0] + a["byu_h_t3"][0] + a["byu_h_d25"][0]
    hi_h = a["byu_h_tall"][0] + a["byu_h_t3"][1] + a["byu_h_d25"][0]
    S.add(sec, "What waits",
          "Some made parts wait with what they serve: the port blocks and their fixture with the layer camera and "
          "lights, the Zaber piston's brackets with the Zaber piston, the hopper set with the feed decision, and the "
          "T3's hopper, cup and carriage bracket with the T3 bed.",
          lst("Made parts that wait (order-now.md §5; PR 504; PR 562)", [
              ("MK-19b, MK-21a port blocks and FX-3", "later, with MON", "source"),
              ("MK-15a, MK-15b, MK-15d: the KMTS50E brackets", "$179, later", "source"),
              ("MK-08a-e: the Ø40 hopper set", "the feed decision", "source"),
              ("MK-28a-e, MK-29d, MK-30: the T3 hopper set", "the T3 bed", "source"),
              ("MK-12b: the cube's stage shield", "FT-1V", "source"),
              ("Glovebox, cylinder stand: BYU-built options", "later", "source"),
          ]), [F("Source", "order-now.md §3, §5; budget-35k", "source")], min_s=9, prs=[562, 504])
    S.add(sec, "Gaps still open in this chapter",
          "These are the gaps this chapter leaves open, for the reviewers. Version 2.1 adds port plate S, the discs' "
          "model and blast, the unconfirmed box, the bench days and the head tilt's bore.",
          lst("Open (the red banners in this chapter)", [
              ("No program run on a Haas yet; no run sheet", "", "gap"),
              ("Port plate S: no owner or drawing yet (due Dec 28); 6 h Jan 6-8", "", "gap"),
              ("MK-05: may come at 39.60 with plain holes; no blast cabinet", "", "gap"),
              ("The box (E1): order not confirmed; floor program not re-posted", "", "gap"),
              (f"Drive parts, port plate T, MK-40: CAD only; {lo_h:.0f}-{hi_h:.0f} h not scheduled", "", "gap"),
              ("Macor standoffs: how to hold them; bench days not re-planned", "", "gap"),
              ("Piston and hopper board: no layout; 1590D: no drawing", "", "gap"),
              ("MK-02d/e: the head tilt's Ø94 bore, decision not recorded", "", "gap"),
              ("MK-22a off the Jan 4 list; order list vs PR 504 and bom-full", "", "gap"),
          ]), [F("Answered since v1", "Haas posts, ST-25Y programs, MK-02e's height (PR 504)", "source"),
               F("Settled in v2.1", "MK-07 left out of the Dec 18 order; MK-24-S bought on its own", "source")],
          min_s=11, prs=[504, 562], v21="changed")
    S.title("Next", "Next: chapter 3, assembly", "S1 → S2 → FT-0 → FT-1, every fastener, seal and fitting",
            "That is every made part. Next, chapter three: putting them together.")


# ------------------------------------------------------------------------------------------- assets
BG, INK, INK2, GRID, AXIS = "#0d1117", "#efefef", "#9c9c9c", "#303030", "#474747"
BLUE, WARN, OTHER, RED, GREEN = "#338ced", "#fbb315", "#6e7681", "#f85149", "#3fb950"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _crop_white(im):
    import numpy as np
    a = np.asarray(im.convert("L"))
    ys, xs = np.where(a < 245)
    if len(xs):
        m = 12
        im = im.crop((max(0, xs.min() - m), max(0, ys.min() - m), min(im.width, xs.max() + m),
                      min(im.height, ys.max() + m)))
    return im


def _crop_render(im):
    """KiCad's renders: crop the lavender gradient (R = G, B = R + 25) round the board."""
    import numpy as np
    a = np.asarray(im).astype(int)
    bg = (abs(a[..., 0] - a[..., 1]) <= 4) & (a[..., 2] - a[..., 0] >= 18) & (a[..., 2] - a[..., 0] <= 32)
    rows, cols = np.where((~bg).mean(1) > 0.01)[0], np.where((~bg).mean(0) > 0.01)[0]
    if len(rows) and len(cols):
        m = 16
        im = im.crop((max(0, cols.min() - m), max(0, rows.min() - m), min(im.width, cols.max() + m),
                      min(im.height, rows.max() + m)))
    return im


def compose(srcs, name, title, sub="", crop="white"):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1300, 880
    canvas = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(canvas)
    d.text((24, 16), title, fill=INK, font=ImageFont.truetype(FONTB, 32))
    if sub:
        d.text((24, 60), sub[:110], fill=INK2, font=ImageFont.truetype(FONT, 22))
    cf = _crop_render if crop == "render" else _crop_white
    ims = [cf(Image.open(s).convert("RGB")) for s in srcs]
    top, bot, gap = 104, H - 16, 16
    side = len(ims) > 1 and sum(im.width / im.height for im in ims) / len(ims) < 1.6
    n = len(ims)
    cell_w = (W - 48 - gap * (n - 1)) / n if side else W - 48
    cell_h = bot - top if side else (bot - top - gap * (n - 1)) / n
    for i, im in enumerate(ims):
        s = min(cell_w / im.width, cell_h / im.height, 2.5)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        cx = 24 + (i * (cell_w + gap) if side else 0)
        cy = top + (0 if side else i * (cell_h + gap))
        x = int(cx + (cell_w - im.width) / 2)
        yy = int(cy + (cell_h - im.height) / 2)
        d.rectangle([x - 3, yy - 3, x + im.width + 2, yy + im.height + 2], outline="#30363d", width=2)
        canvas.paste(im, (x, yy))
    ASSETS.mkdir(parents=True, exist_ok=True)
    canvas.save(ASSETS / name, optimize=True)


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 20, "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": AXIS, "figure.facecolor": BG,
                         "axes.facecolor": BG, "savefig.facecolor": BG})
    return plt


def _save(fig, name):
    ASSETS.mkdir(parents=True, exist_ok=True)
    fig.savefig(ASSETS / name, dpi=100)
    import matplotlib.pyplot as plt
    plt.close(fig)


def draw_where(c):
    plt = _plt()
    cc = c["cnc"]
    oc = outside_cut(c)
    now = [r for r in oc if r["approve"] not in ("-", "")]
    now = [r for r in now if not r["vendor"].startswith("Ruland")]
    xom = [p for p in cc if cc[p]["recommendation"].startswith("Xometry") and p != "MK-07"]
    groups = [
        ("117 EB from Jan 6 (Haas)", len([p for p in cc if cc[p]["recommendation"] == "make in January"]) + 1, BLUE),
        ("Xometry CNC, bought Dec 18", len(xom) + 1, GREEN),
        ("SendCutSend CNC, Jan 4 list", len([p for p in cc if cc[p]["recommendation"].startswith("SendCutSend")]),
         OTHER),
        ("OSH Cut, flat, Jan 4 list", len([r for r in now if r["vendor"] == "OSH Cut"]), OTHER),
        ("SendCutSend, flat, Jan 4 list", len([r for r in now if r["vendor"] == "SendCutSend"]), OTHER),
        ("H2D prints (PC)", len([p for p, r in c["slice"].items() if r["why"].endswith(": print")]), WARN),
        ("Circuit boards (JLCPCB)", 2, BLUE),
    ]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    fig.text(0.02, 0.945, "Where FT-1's made parts come from", fontsize=28, color=INK, weight="bold")
    fig.text(0.02, 0.895, "by where they are made (cnc-compare.csv, order-now.md §5, slice.csv, bought.csv)",
             fontsize=17, color=INK2)
    ax = fig.add_axes([0.35, 0.12, 0.58, 0.72])
    ys = list(range(len(groups)))[::-1]
    for y, (lab, n, col) in zip(ys, groups):
        ax.barh(y, n, color=col, height=0.62, zorder=2)
        ax.text(n + 0.25, y, str(n), va="center", fontsize=22, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([g[0] for g in groups], fontsize=20, color=INK)
    ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_xlim(0, max(g[1] for g in groups) + 2)
    fig.text(0.02, 0.065, "Green, bought Dec 18: MK-02a, MK-02b, MK-03, MK-04, MK-05 and the T3 block MK-24-S.",
             fontsize=16, color=INK2)
    fig.text(0.02, 0.025, "117 EB's 9 include port plate S (not drawn yet). Boards: one bought Dec 18, one not laid "
             "out.", fontsize=16, color=INK2)
    _save(fig, "ch2-where.png")


def draw_jan(c):
    plt = _plt()
    rows = [r for r in c["bp"] if r["where"] == "117 EB"]
    machines = ["ST-25Y", "DM-1", "VF-4"]
    days = sorted({r["date"] for r in rows})
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    fig.text(0.02, 0.945, "117 EB, January 6-8: the three Haas machines", fontsize=28, color=INK, weight="bold")
    fig.text(0.02, 0.895, "expected hours per session, stacked in the order the plan lists them "
             "(PR 545, shop/out/break-plan.csv)", fontsize=17, color=INK2)
    ax = fig.add_axes([0.2, 0.1, 0.77, 0.72])
    cols = {"Chris": BLUE, "Audrey": GREEN, "Josh": WARN, "Ronnie": "#bc8cff"}
    lanes = [(dday, m) for dday in days for m in machines
             if any(r["date"] == dday and r["machine_or_work"] == m for r in rows)]
    yt, yl, y, last = [], [], 0.0, None
    for dday, m in lanes:
        if last is not None and dday != last:
            y += 0.6
        last = dday
        x0 = 0.0
        for r in [r for r in rows if r["date"] == dday and r["machine_or_work"] == m]:
            w = float(r["hours_expected"])
            ax.barh(y, w, left=x0, color=cols.get(r["person"], OTHER), height=0.7, zorder=2,
                    edgecolor=BG, linewidth=2)
            lab = f"{r['pieces_or_task'].replace(' box', '')} ({r['person']})"
            if w >= len(lab) * 0.072 + 0.15:
                ax.text(x0 + 0.08, y, lab, va="center", fontsize=14, color="#0d1117")
            elif w >= len(r["person"]) * 0.072 + 0.15:
                ax.text(x0 + 0.08, y, r["person"], va="center", fontsize=14, color="#0d1117")
            x0 += w
        yt.append(y)
        yl.append(f"{dmd(dday)} · {m}")
        y += 1
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=16)
    ax.invert_yaxis()
    ax.axvline(7, color=RED, lw=2, ls=(0, (6, 4)))
    ax.text(7.05, -0.6, "7 h cap", color=RED, fontsize=16)
    for i, (who, col) in enumerate(cols.items()):
        fig.patches.append(__import__("matplotlib").patches.Rectangle((0.62 + i * 0.095, 0.862), 0.014, 0.02,
                                                                       transform=fig.transFigure, color=col))
        fig.text(0.637 + i * 0.095, 0.862, who, fontsize=15, color=INK)
    ax.set_xlim(0, 8)
    ax.set_xlabel("hours, expected", fontsize=16)
    ax.grid(axis="x", color=GRID, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    _save(fig, "ch2-jan.png")


def draw_hours(a):
    plt = _plt()
    items = [("Ø25 sleeve set (shallow)", a["byu_h_d25"]), ("Tall Ø40 module", a["byu_h_tall"]),
             ("T3 pieces", [sum(a["byu_h_t3"]) / 2, a["byu_h_t3"][0], a["byu_h_t3"][1]])]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    fig.text(0.02, 0.945, "BYU shop hours on the build modules", fontsize=28, color=INK, weight="bold")
    fig.text(0.02, 0.895, "expected, with the low-high range (PR 562, build-modules/out/modules.json); "
             "the T3 has a range only", fontsize=17, color=INK2)
    ax = fig.add_axes([0.3, 0.14, 0.64, 0.68])
    for i, (lab, v) in enumerate(items):
        y = len(items) - 1 - i
        ex, lo, hi = v
        ax.plot([lo, hi], [y, y], color=BLUE, lw=6, solid_capstyle="round", zorder=2)
        if i < 2:
            ax.plot([ex], [y], "o", color=INK, ms=14, zorder=3)
            ax.text(ex, y + 0.22, f"{ex:.0f} h", ha="center", fontsize=20, color=INK)
        ax.text(lo, y - 0.3, f"{lo:.0f}", ha="center", fontsize=17, color=INK2)
        ax.text(hi, y - 0.3, f"{hi:.0f}", ha="center", fontsize=17, color=INK2)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([t for t, _ in items][::-1], fontsize=20, color=INK)
    ax.set_ylim(-0.7, len(items) - 0.4)
    ax.set_xlim(0, 90)
    ax.set_xlabel("hours", fontsize=18)
    ax.grid(axis="x", color=GRID, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    _save(fig, "ch2-module-hours.png")


def draw_pps(c):
    """v2.1: why MK-07 can't seal PR 562's Ø57 port, and what port plate S changes (review section 4). Schematic:
    MK-07's 60 x 60 plate and its AS568-031 face O-ring (ID 44.2) against the port; port plate S's Ø100 flange."""
    plt = _plt()
    import matplotlib.patches as mp
    oid, port = (float(x) for x in c["pps_oring"])
    TAG = {"source": GREEN, "model": "#58a6ff", "estimate": "#d29922", "gap": RED}
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    fig.text(0.02, 0.945, "Port plate S replaces MK-07 on the Ø57 floor port", fontsize=28, color=INK, weight="bold")
    fig.text(0.02, 0.897, "seen from below, schematic, in mm (review §4; PR 562's build-modules/README.md)",
             fontsize=17, color=INK2)
    for i, ttl in enumerate(["MK-07 as drawn: left out", "Port plate S: to draw by Dec 28"]):
        ax = fig.add_axes([0.03 + i * 0.49, 0.13, 0.45, 0.68])
        ax.set_aspect("equal")
        ax.set_xlim(-62, 62)
        ax.set_ylim(-62, 62)
        ax.axis("off")
        ax.set_title(ttl, color=INK, fontsize=21, pad=10)
        if i == 0:
            ax.add_patch(mp.Rectangle((-30, -30), 60, 60, fc="#1f2a37", ec=INK2, lw=2))
        else:
            ax.add_patch(mp.Circle((0, 0), 50, fc="#1f2a37", ec=INK2, lw=2))
            ax.add_patch(mp.Circle((0, 0), port / 2, fc="#2d3b4d", ec="none", hatch="//", lw=0))
        ax.add_patch(mp.Circle((0, 0), port / 2, fc="none", ec=WARN, lw=2.5, ls=(0, (6, 4))))
        ax.add_patch(mp.Circle((0, 0), 6.5, fc=BG, ec=INK2, lw=1.5))
        if i == 0:
            ax.add_patch(mp.Circle((0, 0), oid / 2, fc="none", ec=RED, lw=3))
            ax.annotate(f"face O-ring\nID {oid:g}", xy=(-oid / 2 * 0.707, oid / 2 * 0.707), xytext=(-61, 44),
                        color=TAG["model"], fontsize=15, ha="left", va="bottom",
                        arrowprops=dict(arrowstyle="-", color=TAG["model"], lw=1.5))
            ax.text(0, 36, f"60 × 60 plate", color=TAG["source"], fontsize=16, ha="center")
            ax.text(0, -58, f"O-ring inside the Ø{port:g} hole: no seal", color=RED, fontsize=17, ha="center")
        else:
            ax.add_patch(mp.Circle((0, 0), 34.5, fc="none", ec=INK2, lw=2, ls=(0, (3, 3))))
            ax.text(0, 51.5, "Ø100 flange", color=TAG["source"], fontsize=16, ha="center", va="bottom")
            ax.text(0, -53, "dashed ring: face O-ring outside the port\n(size not drawn yet)", color=TAG["gap"],
                    fontsize=14, ha="center", va="top")
            ax.text(0, 13, "boss fills\nthe port", color=INK, fontsize=14, ha="center")
            for a_ in (0, 180):
                import math
                x, y = 42 * math.cos(math.radians(a_)), 42 * math.sin(math.radians(a_))
                ax.add_patch(mp.Circle((x, y), 3, fc=BG, ec=INK, lw=1.5))
            for a_ in (45, 135, 225, 315):
                import math
                x, y = 42 * math.cos(math.radians(a_)), 42 * math.sin(math.radians(a_))
                ax.add_patch(mp.Circle((x, y), 2.75, fc=BG, ec=INK2, lw=1.5))
            ax.text(36, 49, "2 × Ø6 dowel\n4 × M5\n(places: gap)", color=TAG["gap"], fontsize=12, ha="left",
                    va="bottom", clip_on=False)
        ax.annotate(f"Ø{port:g} port", xy=(-port / 2 * 0.707, -port / 2 * 0.707), xytext=(-61, -40),
                    color=TAG["source"], fontsize=15, ha="left", va="top",
                    arrowprops=dict(arrowstyle="-", color=TAG["source"], lw=1.5))
        ax.text(0, -9, "rod throat\n(2 × AS568-112)", color=TAG["source"], fontsize=12, ha="center", va="top")
    ph = c["pps_hours"]
    fig.text(0.02, 0.065, f"Made in 117 EB {ph[1]}-{ph[2]}: about {ph[0]} h ({c['pps_range'][1]}-{c['pps_range'][2]} h) "
             "on the ST-25Y and DM-1 (model: MK-07's hours)", fontsize=16, color=INK2)
    fig.text(0.02, 0.025, f"Fallback: Xometry's US-made Fastest tier, about ${c['pps_x']:.0f} (estimate)",
             fontsize=16, color=INK2)
    _save(fig, "pps-port.png")


def make_assets(c):
    with es.heavy_slot("ch2 stills and charts"):
        for job in JOBS:
            if job[0] == "compose":
                compose([job[1]], job[2], job[3], job[4])
            elif job[0] == "compose_pair":
                compose(job[1], job[2], job[3], job[4], *job[5:])
            elif job[0] == "pdf":
                import pymupdf as fitz
                SCR.mkdir(parents=True, exist_ok=True)
                src = SCR / (job[2] + ".src.png")
                fitz.open(job[1])[0].get_pixmap(dpi=120).save(src)
                compose([src], job[2], job[3], job[4])
            elif job[0] == "hours":
                draw_hours(job[1])
            elif job[0] == "pps":
                draw_pps(job[1])
        draw_where(c)
        draw_jan(c)


# ------------------------------------------------------------------------------------------- main
def main():
    c = load()
    S = Story()
    opening(S, c)
    before(S, c)
    bought(S, c)
    january(S, c)
    modules(S, c)
    flat_parts(S, c)
    printed(S, c)
    boards(S, c)
    wrap(S, c)
    story = {"chapter": 2, "title": "Making parts", "beats": S.beats}
    (HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    if "--no-assets" not in sys.argv:
        make_assets(c)
    n_img = sum(1 for b in S.beats if b["visual"]["type"] in ("image", "clip"))
    print(f"ch2: {len(S.beats)} beats, {n_img} images or clips ({100 * n_img / len(S.beats):.0f} %)")


if __name__ == "__main__":
    main()
