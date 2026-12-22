"""Chapter 5 of the every-step video (issue 476), v2: Installation in CB 154.

v2 (2026-12-18, V2.md) updates v1's builder for the design as it now stands:
- the bench: the one already in CB 154 if it passes PR 562's eight checks, with a 141 x 117 mm opening cut for the
  BYU screw drive; the bought bench (B1, $769) only if it fails; the floor, not a fixed 60 Hz, sets the frame's target;
- PR 500's answers to v1's gaps: the bench's assembly, torques and level tolerance, B7's drilling data, the lift plan
  for the 50 kg laser, the laser's 208 V circuit A on a 20 A two-pole breaker (Facilities' Dec 17 walkthrough), the
  cord and plug, inrush, leakage and fault current, and the chiller's hookup and commissioning;
- the TEYU CW-6000DN chiller on its own circuit C in place of the building chilled-water loop (now later);
- one argon cylinder, the third in CB 154's booth, once-through (the recirculating loop is later): PRs 562, 517, 506;
- PR 561's assumptions audit (ranked risks on the cylinder rule, the chiller's pressure and circuit, the room O2),
  and PR 505's lockout procedure (the disconnect as the laser's lockout point; the O2 monitor's power).

Every number on screen is read here from its file: the base's (desktop-lpbf/fast-track/...) or an open PR's at the
head pinned in es.OPEN_PRS (es.pr_file). Numbers that live only in prose are pulled out of the Markdown with a regular
expression, so the build fails if the file stops saying them. A beat that rests on an open PR lists it in "prs".

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch5/make_assets.py         # the charts in assets/
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch5/build_storyboard.py    # storyboard.json
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[2]                                   # desktop-lpbf/fast-track
REL = "desktop-lpbf/fast-track"
A = f"{REL}/video/every-step/ch5/assets"
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

B562 = "desktop-lpbf/fast-track/build-modules/"
I500 = "desktop-lpbf/fast-track/install/"


def prf(pr, rel):
    return es.pr_file(pr, rel)


def rx(text, pat, grp=1):
    """A group of a regex in a file's text; fails loudly if the file no longer says it."""
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


def num(text, pat, grp=1):
    return float(rx(text, pat, grp).replace(",", ""))


# ------------------------------------------------------------------------------------------------ the sources
PARTS = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}
P562 = {r["id"]: r for r in csv.DictReader(open(prf(562, "desktop-lpbf/fast-track/parts.csv")))}
ADDS = {r["add_id"]: r for r in csv.DictReader(open(FT / "budget-35k/adds.csv"))}
ADDS500 = {r["add_id"]: r for r in csv.DictReader(open(prf(500, "desktop-lpbf/fast-track/budget-35k/adds.csv")))}
ADDS562 = {r["add_id"]: r for r in csv.DictReader(open(prf(562, "desktop-lpbf/fast-track/budget-35k/adds.csv")))}
STAB = json.load(open(FT / "analysis/out/fea/stability.json"))
SIZE = json.load(open(FT / "cooling/out/sizing.json"))
COOL = (FT / "cooling/README.md").read_text()
BUDGET = (FT / "budget-35k/README.md").read_text()
README = (FT / "README.md").read_text()
FAC = (FT / "day0/cb154-facility.md").read_text()
FIT = json.loads(prf(562, B562 + "cad/out/fit.json").read_text())
MOD = json.loads(prf(562, B562 + "out/modules.json").read_text())
R562 = prf(562, B562 + "README.md").read_text()
I5 = prf(500, I500 + "README.md").read_text()
POWER_MD = prf(500, I500 + "power.md").read_text()
PJ = json.loads(prf(500, I500 + "out/power.json").read_text())
CHW = prf(500, I500 + "chilled-water.md").read_text()
CHJ = json.loads(prf(500, I500 + "out/chiller.json").read_text())
LIFT = prf(500, I500 + "laser-lift.md").read_text()
BASM = prf(500, I500 + "bench-assembly.md").read_text()
MAST5 = json.loads(prf(500, "desktop-lpbf/fast-track/analysis/out/fea/struct-mast.json").read_text())
PB5 = {r["circuit"].split(":")[0]: r for r in csv.DictReader(open(prf(500, "desktop-lpbf/fast-track/control/power-budget.csv")))
       if r["circuit"].endswith("TOTAL")}
AUDR = prf(561, "desktop-lpbf/fast-track/assumptions-audit/README.md").read_text()
AUD = {r["id"]: r for r in csv.DictReader(open(prf(561, "desktop-lpbf/fast-track/assumptions-audit/assumptions.csv")))}
GAS506 = prf(506, "desktop-lpbf/fast-track/wiring/GAS.md").read_text()
GASMON = prf(517, "desktop-lpbf/fast-track/gas-monitoring/README.md").read_text()
SUPPLY = prf(517, "desktop-lpbf/fast-track/supply/README.md").read_text()
LOTO = prf(505, "desktop-lpbf/fast-track/procedures/06f-lockout-tagout.md").read_text()


def money(lo, hi=None, nd=0):
    """$769, or $110–180 (as parts.csv's unit_low and unit_high)."""
    lo = float(lo)
    hi = lo if hi is None else float(hi)
    f = (lambda x: f"{x:,.{nd}f}")
    return f"${f(lo)}" if abs(hi - lo) < 0.005 else f"${f(lo)}–{f(hi)}"


def part_cost(pid, nd=0, src=PARTS):
    r = src[pid]
    return money(r["unit_low"], r["unit_high"], nd)


def margin(item_start, check_start):
    for r in STAB["rows"]:
        if r["item"].startswith(item_start) and r["check"].startswith(check_start):
            return r
    raise KeyError((item_start, check_start))


def m(item_start, check_start):
    r = margin(item_start, check_start)
    return f"{r['margin']:.2f} ({r['verdict']})"


ASSY = STAB["extra"]["assembly"]
ITEMS = STAB["extra"]["items"]


def item_kg(start):
    for k, v in ITEMS.items():
        if k.startswith(start):
            return v["kg"]
    raise KeyError(start)


def mast_first(run):
    return MAST5["runs"][run]["freqs_hz"][0]


# ---- numbers pulled once, used in several beats
OPEN_W, OPEN_D = FIT["bench"]["fitted_opening"]["size_mm"]
MOTOR_MM = max(r["depth_below_bench_top"] for r in FIT["bench"]["below_bench_top"])
FRAME_CLR = FIT["bench"]["frame_clearance_below_top"]
RISER = FIT["bench"]["riser_needed_for_no_cut_mm"]
CLEAR_BELOW = num(R562, r"with about (\d+) mm clear below")
B0004 = num(R562, r"If the bench fails 1-5, buy B0004 \(\$(\d+)\)")
A44 = ADDS562["A44"]
BENCH_ROWS = {r["f_n"]: r for r in MOD["bench"]}
CA = PJ["circuit_a"]
MAINS = PJ["mains"]
FAC_COST = rx(POWER_MD, r"for about (\$[\d,]+) and a day of work")
LBL_LO = CA["laser"]["label_v"][0]
DROPS = {(r["branch_ft"], r["branch_awg"]): r for r in CA["voltage"]["drops"]}
P6 = CHJ["pumps"]["0.6 kW, 4 bar, 75 L/min"]
P37 = CHJ["pumps"]["0.37 kW, 2.7 bar, 75 L/min"]
GAUGE = CHJ["inputs"]["gauge_set_bar"]
BR = CHJ["inputs"]["branches_lpm"]
HEAD = CHJ["head_lpm_at_2.3_bar"]
FILL = CHJ["timed_fill"]
CHIL_KW = num(COOL, r"TEYU CW-6000DN\]\([^)]*\) \| ([\d.]+) kW")
CHIL_A = rx(COOL, r"\| ([\d.]+–[\d.]+ A), 110 V: a dedicated 20 A circuit")
ROOM_KW = rx(COOL, r"\*\*([\d.–]+) kW\*\*, [\d.–]+ kW at peak")
LOOP_KW = rx(COOL, r"\*\*([\d.]+) kW\*\* \(the pump\)")
A06, A21 = ADDS["A06"], ADDS["A21"]
LOOP_LATER = num(BUDGET, r"\| L10w \| \d+ \| \$([\d,]+) \|")
RWL = num(LIFT, r"Recommended weight limit per person\*\* \| \| \*\*([\d.]+) kg")
LI = num(LIFT, r"\*\*Lifting index\*\*, 25 kg each \| \| \*\*([\d.]+)\*\*")
CART = rx(LIFT, r"lists at about (\$\d+)")
PUSH = num(LIFT, r"That takes about (\d+) N")
LVL = rx(BASM, r"level within ([\d.]+) mm/m along and across")
TWIST = rx(BASM, r"corners in one plane within ([\d.]+) mm")
FLAT = rx(BASM, r"flat within ([\d.]+) mm under the machine")
REG = rx(GAS506, r"Set to (\d+) psig and \*\*locked\*\*")
RELIEF = rx(GAS506, r"A \*\*(\d+) psig line relief\*\*")
CAP_SLPM = rx(GAS506, r"([\d.]+) std L/min of argon at 30 psig in Provo, which is ([\d.]+) L/min in the box")
CAP_BOX = rx(GAS506, r"([\d.]+) std L/min of argon at 30 psig in Provo, which is ([\d.]+) L/min in the box", 2)
OX6 = rx(R562, r"The OX-6\s+\(S4, (\$[\d.,]+)\)")
EHS23 = AUD["EHS-23"]["value"]
BOOTH1 = float(re.findall(r"([\d.]+) \(", EHS23)[0])
GAS32 = AUD["GAS-32"]["value"].split(" ")[0]
O2H = AUD["GAS-29"]["value"]
BUILDS = {(b["module"], b["bars"], b["stage"]): b for b in MOD["builds"]}


# ---- v2.1 (2026-12-22): PR 294's branch after the Dec 18 buys and the Dec 19 rubber-duck review, pinned at es.BASE21.
# A beat that uses these carries "v21". The review's section numbers are its §.
def bf(rel):
    return es.base_file("desktop-lpbf/fast-track/" + rel)


REV = " ".join(bf("shop/rubber-duck-dec18.md").read_text().split())   # whitespace collapsed: wrapped prose reads
BOUGHT = {r["row"]: r for r in csv.DictReader(open(bf("budget-35k/bought.csv")))}
JAN4 = list(csv.DictReader(open(bf("shop/out/jan4.csv"))))
LAYR = bf("cooling/out/layouts.md").read_text()
BUD21 = " ".join(bf("budget-35k/README.md").read_text().split())


def j4(row, part=""):
    """A line of the Jan 4 list by its row (and part number), e.g. j4("A36")."""
    hits = [r for r in JAN4 if r["row"] == row and r["part_number"].startswith(part)]
    assert len(hits) == 1, (row, part, len(hits))
    return hits[0]


def rr(pat):
    """The groups of a regex in the review (§ numbers in the beats' titles)."""
    mm = re.search(pat, REV)
    assert mm, f"not in the review: {pat}"
    return mm.groups()


# §1's middle case (model): S1's checks, S2's full power, FT-0's first tracks, FT-1's first coupons
MID = rr(r"\| \*\*middle: placed Tue Jan 5, middle leads\*\* \| \*\*(\w+ \w+ \d+)\*\* \| \*\*(\w+ \w+ \d+)\*\* \| "
         r"\*\*(\w+ \w+ \d+)\*\* \| \*\*(\w+ \w+ \d+)\*\* \|")
FT0_BOX, FT0_PURGE = rr(r"FT-0 in the box (\w+ \w+ \d+), then purge and heat (\w+ \w+ \d+)")
COOL_BY = rr(r"\| Middle case: orders placed Jan 4–5, middle lead times \| [^|]+ \| (\w+ \w+ \d+)")[0]
BOOT_IF = rr(r"If it is after (\w+ \w+ \d+), find another 208/240 V receptacle on campus for a one-hour boot test")[0]
assert rr(r"(\*\*requested, no date\*\*)")
# §5: the chiller and loop R
CW6_SKU, CW6_W, CW6_KW = rr(r"\*\*Boss CW-6000 \(SKU (\d+)\)\*\*, if Boss ships the 110 V DH or DI \| ([\d,]+) W "
                            r"\(vendor, Boss\); ([\d.]+) kW \(vendor, TEYU\)")
CW6_A = rr(r"DH ([\d.]+)–([\d.]+) A, DI ([\d.]+)–([\d.]+) A \(vendor, TEYU\); with the booster ([\d.]+) A on C, or "
           r"([\d.]+) A with the booster on another receptacle \(row F\)")
DN_LO, DN_HI, CW6_USD = rr(r"\*\*A DN is ([\d.]+)–([\d.]+) A: no\*\* \| \$([\d,]+) \(vendor\)")
CW5 = rr(r"\*\*Boss CW-5200 110 V \(SKU (\d+)\)\*\*: the item A06 actually priced \| ([\d.]+) kW \(vendor, TEYU\) \| "
         r"[^|]+ \| DH ([\d.]+)–([\d.]+) A, DI ([\d.]+)–([\d.]+) A \(vendor, TEYU\); ([\d.]+) A with the booster\. Yes "
         r"\| \$(\d+) \(vendor\)")
LOAD_TYP, LOAD_HI = rr(r"The load is ([\d.]+–[\d.]+) kW typical and ([\d.]+) kW at the upper bound")
CAP_OVER, CAP_LEFT = rr(r"the CW-6000 puts the plan about \$(\d+) over the \$35,000 cap, and the CW-5200 leaves about "
                        r"\$(\d+)")
HEAD_W = rr(r"Its ([\d]+)–([\d]+) W at 1\.0 L/min warms the water ([\d.]+)–([\d.]+) K")
FS380 = rr(r"It closes on rising flow between ([\d.]+) and ([\d.]+) L/min and opens on falling flow between ([\d.]+) "
           r"and ([\d.]+) L/min")
GPM1 = rr(r"it closes anywhere from ([\d.]+) to ([\d.]+) L/min")
BOOST_Q, BOOST_RISE = rr(r"the booster's whole ([\d.]+) L/min goes through the relief, and the relief rises "
                         r"(\d+–\d+) %")
KENTEK_LPM, KENTEK_PSI, KENTEK_BAR = rr(r"3/4 gpm \(([\d.]+) L/min\) for 201–500 W .*? \| (\d+) psi \(([\d.]+) bar\) "
                                        r"maximum \(vendor\)")
ALARM_A, ALARM_V = rr(r"TEYU gives both NO and NC contacts, under (\d+) A and (\d+) V \(vendor\)")
LOG_MIN, LOG_W, LOG_C = rr(r"log the chiller's water temperature for (\d+) minutes at (\d+) W\. If it passes (\d+) °C")
IPG_LO, IPG_HI = rr(r"3\.5 L/min minimum \(vendor, YLR-500-WC sheet\) \| ([\d.]+) min, ([\d.]+) max bar on a gauge at "
                    r"the laser's INPUT")
DRY_MIN = rr(r"Procon allows about (\d+) minutes dry")[0]
RELAY_A, MOTOR_A = rr(r"Digital Loggers IoT Power Relay v2 \(3–60 V DC control input, (\d+) A breaker; the Marathon "
                      r"draws ([\d.]+) A\)")
TELL_A, TELL_DN = rr(r"Tell Facilities the chiller now draws at most about ([\d.]+) A, not the CW-6000DN's ([\d.]+) A in "
                     r"the work order")
TUBE6, TUBE8 = (float(x) for x in rr(r"([\d.]+) bar in 6 mm tube \(4 mm bore\); - ([\d.]+) bar in 8 mm tube"))
SL_DP, SL_Q = rr(r"SCANLAB's \"< ([\d.]+) bar at (\d+) l/min\" fits 8 mm better")
HEAD_IN = rr(r"The head arrives (Dec \d+–\d+): measure the push-ins then")[0]
assert rr(r"(21-25 °C); 1\.5-3\.5 bar and ≥ 3\.5 L/min on the YLR-500-WC sheet")      # IPG's window, as the beats say it
assert rr(r"(needle valve and a spinner flow indicator \| sets about 1 L/min)")       # the head's branch
assert rr(r"(4\.6 L/min or more, swap in the 1)")                                     # the 1.0 gpm switch
assert "ruled out on Dec 18" in BUD21 and "Cloudray's CW-6000DN draws up to 16.3 A and isn't in stock" in BUD21


def lay_row(crack):
    """layouts.md: (L/min at the laser, bar at its inlet) on loop R for laser drops 0.6, 0.9, 1.2, 1.5, 2.0 bar."""
    mm = re.search(r"\| TEYU chiller \+ Procon booster, relief cracking at %s bar \| R laser alone, head on a 1 L/min "
                   r"branch, dump apart \| any \|(.*?)\|\s*$" % re.escape(crack), LAYR, re.M)
    assert mm, crack
    return [(float(q), float(p)) for q, p in re.findall(r"([\d.]+) @ ([\d.]+)", mm.group(1))]


R24, R31 = lay_row("2.4"), lay_row("3.1")                 # drops 0.6, 0.9, 1.2, 1.5, 2.0 bar
DEAD = rx(LAYR, r"crack 2\.4 bar, rise 10 %: ([\d.]+) bar at the laser; crack 2\.4 bar, rise 20 %: ([\d.]+) bar at the "
                r"laser; crack 3\.1 bar, rise 10 %: ([\d.]+) bar at the laser; crack 3\.1 bar, rise 20 %: ([\d.]+) bar at the laser", 0)
DEAD = re.findall(r"([\d.]+) bar at the laser", DEAD)    # 2.4 bar: 10 %, 20 %; 3.1 bar: 10 %, 20 %
assert DEAD == ["2.64", "2.88", "3.41", "3.72"], DEAD
TAP_BAR, TAP_BAR15, TAP_REG_BAR, TAP_REG_PSI = (rx(LAYR, r"total ([\d.]+) bar \(([\d.]+) with the estimates 1\.5 x\)\. An "
                                                          r"adjustable regulator set to ([\d.]+) bar \((\d+) psi\)", g_)
                                                       for g_ in (1, 2, 3, 4))
TAP_K = rx(LAYR, r"400 W warms the water ([\d.]+) K")
TAP_L = rx(LAYR, r"a 10 min check uses about (\d+) L")
# the Jan 4 list's loop R lines (prices as the list gives them)
A36, A37, A39, A40 = j4("A36"), j4("A37"), j4("A39"), j4("A40")
STRAINER, GAUGES = j4("new (cooling)", "VYSS1"), j4("new (cooling)", "G25-SL60")
ROTA, RELAY = j4("new (cooling)", "4350K47"), j4("new (cooling)", "Digital Loggers")
A41 = j4("A41")
TAPKIT = next(r for r in JAN4 if r["row"] == "new (cooling)" and r["item"].startswith("The dump's tap-water kit"))
L11 = j4("L11 (B0332)")
A06, A06ALT, A21N = j4("A06"), j4("A06 alt"), j4("A21")
CHILL_BY = rx(A06["note"], r"Latest order (\w+ \w+ \d+)")
assert CHILL_BY.split()[1] == "Jan", CHILL_BY
CHILL_SAY = "January " + CHILL_BY.split()[-1]                       # "Wed Jan 6" -> "January 6" in narration
S1_FRAME = rr(r"S1's frame \(12 h\) and the cabinet wiring \(9 h\) can both start (Jan \d+)")[0]
CORD = j4("L1 (new)", "PPA00017")
PLUG20 = j4("L1 (PR 500 A494-7)")
ROTA_RANGE = rx(ROTA["item"], r"\(([\d.]+-[\d.]+) L/min\)")
assert "35 psi (2.4 bar)" in A39["item"], A39["item"]
# §8: the laser's cord; §9: the laser comes as a parcel
CORD_A, CORD_AWG = rr(r"A C13 cord is rated (\d+) A at most \(L-com's PPA00017-6FT: \d+ A, (\d+) AWG\)")
L1B = BOUGHT["L1"]
assert "UPS, not LTL freight" in L1B["arrives_note"], L1B["arrives_note"]
LASER_LB = rr(r"IPG YLR-400-SM-EOS laser, used, about \*\*(\d+) lb\*\* \| OCO Industrial, El Paso; \*\*UPS parcel\*\*, "
              r"not freight")[0]
LASER_WIN = rr(r"\| (Jan \d+-\d+) \(OCO's 30 days, with an RMA\)")[0]
MISS_N = {"three": 3}[rr(r"After (three) attempts it goes back to the seller")[0]]
INHIB = rr(r"holds the inhibitor \(about \$(\d+)\) until the laser's manual says")[0]
assert "35 psi, not 45" in A39["note"], A39["note"][:120]          # 5.0044: "was 45 psi"
assert "The dock is for the Jan 4 list's freight: the bench (B1), and the chiller if it ships LTL" in REV


def dmd(iso):
    """2026-12-28 -> Dec 28."""
    import datetime as _dt
    return _dt.date.fromisoformat(iso).strftime("%b %-d")


L1_IN = f"{dmd(L1B['arrives_low'])}–{dmd(L1B['arrives_high'])[4:]}"     # Dec 28–31


# ------------------------------------------------------------------------------------------------ helpers
def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def L(text, value="", tag=None):
    d = {"text": text}
    if value:
        d["value"] = value
    if tag:
        d["tag"] = tag
    return d


def img(path, caption="", full=False):
    v = {"type": "image", "path": path}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def a(name, caption="", full=False):
    return img(f"{A}/{name}", caption, full)


def lst(title, rows, full=False):
    v = {"type": "list", "title": title, "rows": rows}
    if full:
        v["full"] = True
    return v


def tbl(title, cols, rows, tags=None, full=False):
    v = {"type": "table", "title": title, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def title(text, sub=""):
    return {"type": "title", "text": text, "sub": sub}


BEATS = []


def beat(section, heading, say, visual, facts=(), gap="", min_s=None, prs=(), v21=None):
    """v21: "changed" or "new" for a beat v2.1 changed or added (a blue badge in its header)."""
    b = {"id": f"5.{len(BEATS) + 1:04d}", "section": section, "heading": heading, "say": " ".join(say.split()),
         "visual": visual, "facts": list(facts), "gap": gap}
    if v21:
        assert v21 in ("changed", "new"), v21
        b["v21"] = v21
    if prs:
        b["prs"] = sorted(set(prs))
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)


# ================================================================================================ the beats
# --- opening ------------------------------------------------------------------------------------------------
S0 = "Opening"
beat(S0, "Installation in CB 154",
     "Chapter five: installation in CB 154. It ties FT-1 to the room and the building: the bench, the laser's lift, "
     "the circuits, the chiller and the argon cylinder. Anything still open with Facilities, EHS or the LSO shows "
     "as a red gap.",
     title("5 · Installation in CB 154",
           "The bench and its opening, anchoring, the lift, the 208 V circuit, the chiller, the cylinder. Every open "
           "question is shown as a gap."), min_s=8)

beat(S0, "What changed since v1",
     "Since the first version, almost every installation step changed. The bench is the room's own, if it passes, with an "
     "opening cut for the build drive. A chiller on its own loop replaces the building water loop, and it isn't bought "
     "yet. The laser comes as a parcel, gets a 208 volt circuit that Facilities is adding, and FT-1 has one argon "
     "cylinder.",
     tbl("Installation, v1 against v2.1", ["", "v1 (Dec 13)", "v2.1 (now)"],
         [["Bench", "buy Global's 72 × 36 in. bench", "CB 154's own, if it passes 8 checks"],
          ["Bench top", "through-bolts only", f"+ a {OPEN_W:.0f} × {OPEN_D:.0f} mm opening for the drive"],
          ["Frame target", "60 Hz head-to-bed", "set by the floor: 25–40 Hz"],
          ["Laser circuit", "208/240 V, 15 A, requested", f"208 V two-pole; a C13 cord, {CORD_A} A at most"],
          ["Cooling", "building chilled-water loop", "loop R: a 110 V TEYU + booster (not bought)"],
          ["Argon", "two cylinders on a stand", "one cylinder, the booth's third spot"],
          ["The laser comes", "not planned", f"a UPS parcel, about {LASER_LB} lb, then a lift cart"],
          ["Anchors, torques, level", "gaps", "answered (PR 500)"]],
         ["source"] * 8), min_s=11, prs=[562, 500, 517], v21="changed")

# §1's middle case (model) for the build's dates; Facilities' circuit has no date (§8)
beat(S0, "When these steps happen",
     f"The order matters more than the dates. The bench and floor checks come first, because they decide the bench. "
     f"The laser's 208 volt circuit has no date yet, and the laser needs it to boot, to show its guide beam for S1's "
     f"checks, and for full power at S2. In the review's middle case S2 reaches full power on "
     f"{MID[1].split(' ', 1)[1].replace('Jan', 'January')}, and first tracks follow on "
     f"{MID[2].split(' ', 1)[1].replace('Jan', 'January')}.",
     tbl("The installation's order (review §1, middle case: model)", ["Step", "When"],
         [["Bench and floor checks (PR 562 §D)", "now"],
          ["Facilities' walkthrough of CB 154", "Dec 17 (done)"],
          ["Circuit A (208 V): the laser's boot needs it", f"no date; by {MID[0]} for S1"],
          ["The laser lands (UPS parcel)", f"{L1_IN} (vendor)"],
          ["Chiller and booster ordered", f"by {CHILL_BY}"],
          ["Bench placed, cut, leveled, anchored", f"before S1's frame ({S1_FRAME})"],
          ["Loop R filled and commissioned", f"by {COOL_BY}"],
          ["S1 checks; S2 full power", f"{MID[0]}; {MID[1]}"],
          ["Room O₂ monitor; then the cylinder", f"before FT-0's purge, {FT0_PURGE}"],
          ["FT-0 first tracks; FT-1 first coupons", f"{MID[2]}; {MID[3]}"]],
         ["source", "source", "gap", "source", "model", "model", "model", "model", "model", "model"]),
     gap=f"No date yet: Facilities' 208 V circuit (the laser's boot, S1 by {MID[0]}, S2 by {MID[1]})",
     min_s=10, prs=[562], v21="changed")

beat(S0, "CB 154 as the design assumes it",
     "In plan: the laser at the bench's left end, the machine in the middle over the drive's opening, the cabinet "
     "on the right. The chiller stands on the floor, but where is not set yet, and neither is the wall behind the "
     "bench.",
     a("plan-v2.png"),
     [F("Room", "about 25.8 × 31.4 ft", "source"),
      F("Enclosure air", rx(FAC, r"supplies ([\d–]+ CFM)") + ", MERV 13", "source"),
      F("Bench top", "72 × 36 in., at 36 in.", "source"),
      F("Wall gap", "146 mm (assumed)", "estimate"),
      F("Opening", f"{OPEN_W:.0f} × {OPEN_D:.0f} mm, under the bed", "model"),
      F("Chiller's place", "not set", "gap")],
     "Not measured: the wall behind the bench, and where the chiller and the cylinder stand", prs=[562])

# --- the requests ---------------------------------------------------------------------------------------------
S1 = "Before it comes in"
beat(S1, "Facilities walked CB 154 on Dec 17",
     f"Facilities walked the room with the lab on December 17. A new 208 volt single-phase circuit is feasible "
     f"before the end of the year, through an existing conduit, for about {FAC_COST} and a day of work. 240 volts "
     f"would need a transformer, so 208 is the design voltage. The work order went in with no date, and the "
     f"receptacle is still Facilities' pick.",
     lst("Facilities' walkthrough (PR 500, power.md §2a; review §8)",
         [L("A new 208 V single-phase circuit: feasible", "before the year's end", "source"),
          L("It runs inside the enclosure, in an existing conduit"),
          L("Cost and time (Facilities' estimate)", f"about {FAC_COST}, a day", "estimate"),
          L("Outside the $35,000 hardware cap", "Facilities' work", "source"),
          L("220 or 240 V would need a transformer: 208 V it is"),
          L("Install date", "none given", "gap"),
          L("Receptacle: L6-20R suggested; the review asks", f"15 A + L6-15R ({CORD_A} A cord)", "source"),
          L("The room's 208 V twist-lock: in the sink's backsplash")]),
     [F("Who", "Facilities, with the lab", "source"),
      F("When", "2026-12-17", "source"),
      F("Laser label", "1/N/PE 200–240 V, 10 A", "source"),
      F("Design voltage", "208 V", "source"),
      F("Date for the circuit", "not given yet", "gap")], min_s=8, prs=[500], v21="changed")

beat(S1, "One work order, three things",
     f"The request went on one work order: the laser's circuit on a 20 amp two-pole breaker, a lockable disconnect "
     f"near the machine, and a dedicated 120 volt, 20 amp circuit for the chiller. It named the CW-6000DN, which is "
     f"now ruled out, so Facilities needs two updates: the chiller draws about {float(TELL_A):.0f} amps at most, not "
     f"{TELL_DN}, and the laser's C13 cord wants a 15 amp breaker, or the electrician's written OK on 20.",
     a("pr500-one-line.png", "PR 500's power one-line as requested Dec 17: the chiller and the cord have changed since "
       "(review §5, §8)", full=True),
     gap=f"Tell Facilities: the chiller is now ≤ {TELL_A} A (not {TELL_DN}); a 15 A breaker for the C13 cord",
     prs=[500], v21="changed")

beat(S1, "The industrial hygienist's cylinder rule",
     "The College's industrial hygienist allows at most two argon cylinders in the booth, not manifolded, without "
     "asking first. The atomizer has two, so FT-1's is a third. Ask in writing, and mount the room's oxygen monitor "
     "before FT-1's cylinder comes in.",
     lst("Cylinders in CB 154 (PR 562 §C; PR 561 risk 1)",
         [L("The rule (Oct 8 email)", "≤ 2 cylinders, not manifolded", "source"),
          L("No dewar; no O₂ detection needed under that rule"),
          L("The atomizer's cylinders in the booth", "2", "source"),
          L("FT-1's one cylinder (B0247, qty 1 of 2)", "the third", "source"),
          L("Ask: a third cylinder, not manifolded, with an OX-6"),
          L("A fourth, on a header (T3, 3 bars)", "later", "source"),
          L("If EHS says no: no FT-1 argon until one leaves", "", "")]),
     [F("Status", "pending EHS, not answered", "gap"),
      F("Room O₂ monitor", f"OX-6 (S4), {OX6}, now", "source"),
      F("Asked by", "Sterling, Dec 17", "source")],
     "Open with EHS: a third argon cylinder in the booth", min_s=9, prs=[562, 561, 517])

beat(S1, "What the LSO has asked for",
     "The LSO's email of December 16 asked for an emission light, signs, written alignment and maintenance "
     "procedures, training records, and lockout. PR 505 drafts them. Whether the closed machine counts as Class 1 "
     "is not ruled yet.",
     lst("The LSO's asks, Dec 16 (PR 561's audit; PR 505)",
         [L("An emission light", "the panel lamp", "source"),
          L("Signs", "S10, at the strip doors", "source"),
          L("Written alignment and maintenance procedures", "P-06b, P-06d", "source"),
          L("Alignment training and records", "P-06c", "source"),
          L("Lockout and tagout", "P-06f", "source"),
          L("Class 1 in operation", "not ruled", "gap"),
          L("Interlocks as drawn", "PL c, not PL d (PR 500)", "model")]),
     [F("Laser", "IPG YLR-400-SM-EOS, 400 W, 1070 nm", "source"),
      F("LSO review", "5 working days (PR 505); risk if > 3 weeks", "estimate"),
      F("Drafts", "PR 505, not approved", "source")],
     "Open with the LSO: Class 1 in operation, and PL c with a daily proof test", min_s=8, prs=[561, 505, 500])

beat(S1, "Measure the room before anything is cut",
     "Before anything is cut or drilled, measure the room: the wall behind the bench, the slab and what is buried "
     "in it, the chiller's spot, the booth's third cylinder spot, and the room's temperature and humidity.",
     lst("Measure on site (PR 500 §'Still open'; PR 562 §D; PR 561 day 0)",
         [L("The wall behind the bench", "146 mm assumed", "estimate"),
          L("The slab: thickness, grade, post-tension, buried lines", "", ""),
          L("Is CB 154 at grade? (anchor margin 3.15 or 1.04)", "not checked", "gap"),
          L("Where the chiller goes: floor space, airflow", "not set", "gap"),
          L("The booth's third spot: a restraint at two heights?", "not checked", "gap"),
          L("Where circuit A's receptacle and disconnect land", "Facilities", "gap"),
          L("Room temperature and humidity at the bench", "a $15 hygrometer", "estimate"),
          L("Floor vibration where the bench stands", "a phone, 60 s", "estimate")]),
     gap="Not measured: the slab, the wall, the chiller's spot, the booth's third spot", min_s=9,
     prs=[500, 562, 561])

# --- the bench --------------------------------------------------------------------------------------------------
S2 = "The bench and its opening"
beat(S2, "Which bench: CB 154's own, if it passes",
     f"FT-1 goes on the bench already in CB 154 if it passes eight checks. It must be free, big enough, stiff to a "
     f"knock, and able to take the drive's opening. If it fails the first five, buy the 72 by 36 inch bench, "
     f"${B0004:.0f}.",
     tbl("PR 562's checks on the CB 154 bench (§D; a phone and a tape, about 20 min)", ["#", "Check", "Pass if"],
         [["1", "Is it free?", "not the atomizer's (the inventory found it in use)"],
          ["2", "Top: material and thickness", "noted"],
          ["3", "Size", "at least 60 × 30 in."],
          ["4", "Frame and legs", "braced, leveling feet; anchored?"],
          ["5", "Knock test (a phone's spectrum)", "first peak ≥ 15 Hz, rings < 0.5 s, no racking"],
          ["6", "The floor, 60 s", "largest 20–60 Hz peak < 0.01 m/s²"],
          ["7", "Room under the bed", f"{OPEN_W:.0f} × {OPEN_D:.0f} mm opening, {CLEAR_BELOW:.0f} mm clear below"],
          ["8", "The cylinder spot", "a restraint at two heights"]],
         ["source"] * 8),
     [F("CB 154's bench", "already in the lab: $0", "source"),
      F("If 1–5 fail", f"buy B0004, ${B0004:.0f}", "source"),
      F("If 6 fails", "the frame, not the bench", "source"),
      F("Checks done", "not yet", "gap")],
     "Not done yet: the eight checks on CB 154's bench", min_s=10, prs=[562])

beat(S2, "The floor sets the frame's target",
     "The old 60 hertz minimum is gone. What matters is how much the floor shakes at the frame's mode. A frame at "
     "33.7 hertz, as drawn on this bench, is fine on a floor up to about 80 microns a second.",
     a("floor.png"),
     [F("Spot budget", "8–11 µm, 10 % of the spot", "model"),
      F("25 Hz frame", f"floor ≤ {BENCH_ROWS[25.0]['floor_max_um_s']} µm/s", "model"),
      F("33.7 Hz (as drawn)", f"floor ≤ {BENCH_ROWS[33.7]['floor_max_um_s']} µm/s", "model"),
      F("40 Hz frame", f"floor ≤ {BENCH_ROWS[40.0]['floor_max_um_s']} µm/s", "model"),
      F("The floor", "not measured", "gap")],
     "Not measured: the floor's vibration where the bench stands", prs=[562])

beat(S2, "The frame and the bench matter about equally",
     "The bench costs ten to fifteen hertz whatever the frame. Welded steel gains twenty or more. PR 561's audit "
     "notes three targets in three places; PR 562's floor-based one is the newest and most specific, so the video "
     "uses it.",
     a("frame-modes.png"),
     [F("As drawn, on this bench", "33.7 Hz", "model"),
      F("Welded steel, on this bench", "56.5 Hz", "model"),
      F("New target", "≥ 25 / 33 / 40 Hz by floor", "model"),
      F("Spread to scan", "≥ 0.3 s (0.5 s under 30 Hz)", "model"),
      F("Base; PR 500", "60 Hz (superseded)", "source")],
     min_s=8, prs=[562, 561, 500])

beat(S2, f"The drive needs a {OPEN_W:.0f} × {OPEN_D:.0f} mm opening",
     f"The new build drive hangs under the bench top. Its motor reaches {MOTOR_MM:.0f} millimeters below the top, "
     f"so the top needs a rectangular opening at least {OPEN_W:.0f} by {OPEN_D:.0f} millimeters, offset toward the "
     f"drive's side.",
     a("pr562-iso-below.png", "PR 562's CAD: FT-1 from below, the bench top translucent, cut for the drive"),
     [F("Opening", f"{OPEN_W:.1f} × {OPEN_D:.1f} mm", "model"),
      F("About the well's axis", "x −112 to +29, y ±59 mm", "model"),
      F("Motor below the top", f"{MOTOR_MM:.0f} mm", "model"),
      F("Clear below it", f"{CLEAR_BELOW:.0f} mm", "model"),
      F("Motor to the bench frame", f"{FRAME_CLR:.0f} mm", "model"),
      F("A Ø75 hole, or 60 mm risers", "clash", "model")],
     prs=[562])

beat(S2, "How deep each part of the drive hangs",
     "Part by part: the rails and their bases pass through the top itself. The supports, the coupler and the "
     "bracket go deeper, and the closed-loop motor deepest. Nothing may sit in the 160 millimeters below the "
     "opening: no drawer, shelf or cross rail.",
     a("drive-depth.png"),
     [F("Bench top", "1-3/4 in. (44.5 mm) maple", "source"),
      F("Deepest part", f"the motor, {MOTOR_MM:.0f} mm", "model"),
      F("Clear below", f"{CLEAR_BELOW:.0f} mm", "model"),
      F("Check", "no drawer, shelf or rail there", "source")],
     prs=[562])

beat(S2, "Cutting the opening",
     f"Mark the opening from the well's axis, with the machine's footprint taped on the top. If neither bench top "
     f"may be cut, the fallback is six risers, {RISER:.0f} millimeters tall, which lower the frame's mode, so they "
     f"come last.",
     a("pr562-section-drive.png", "PR 562's section through the screw: the drive below the bench top (tan)"),
     [F("Opening", f"{OPEN_W:.0f} × {OPEN_D:.0f} mm, through the top", "model"),
      F("Tools, method", "not written", "gap"),
      F("Fallback", f"6 risers, {RISER:.0f} mm (A44)", "model"),
      F("Risers' cost", f"${float(A44['ext_usd']):.0f}, later", "source"),
      F("Who decides", "the bench's owner (CB 154's)", "estimate")],
     "Not written: how the opening is laid out and cut, and who may cut CB 154's bench", prs=[562])

beat(S2, "If it's the bought bench: assembly",
     "If the bench is bought, PR 500 gives the order. Build it upside down on blankets, legs at the 36 inch hole, "
     "square it, turn it over with three people, place it, level it, anchor it, then torque and mark every bolt. "
     "Re-torque the bolts through the maple after a week and a month.",
     a("bench-b1.png"),
     [F("Upside down, legs at", "the 36 in. hole (914.4 mm)", "source"),
      F("Square", "diagonals within 3 mm", "source"),
      F("Turn it over", "top about 52 kg: 3 people", "model"),
      F("Then", "place, level, clip (B7), re-level, torque", "source"),
      F("Re-torque the maple bolts", "after 1 week and 1 month", "estimate"),
      F("Time", "about 1.5 h, 2 people, plus drilling", "estimate")],
     min_s=8, prs=[500])

beat(S2, "Torques for the bench and its fixings",
     "The torques are set by what gives first. In the thin steel tube, keep to two-thirds of the usual values. "
     "Through the maple, the washers bearing on the wood set the limit: about six newton meters for an M8.",
     tbl("Torques (PR 500, bench-assembly.md §2; estimates unless Global's sheet gives one)",
         ["Joint", "Fastener", "Torque"],
         [["Bench frame", "5/16-18; 3/8-16, Grade 5", "10–12; 18–20 ft-lb"],
          ["B7: clip to leg", "3/8-16 × 4 in.", "18–20 ft-lb"],
          ["B7: clip to slab", "Titen HD 3/8 × 3 in.", "≤ 50 ft-lb (Simpson)"],
          ["Glides' jam nuts", "1/2-13", "15–20 ft-lb"],
          ["B2: front-post plates", "8 × M8 × 80", "6 N·m"],
          ["B3: base-rail hold-downs", "6 × M6 × 60", "3–4 N·m"],
          ["B9: cabinet stand plates", "12 × M8 × 80", "6 N·m"],
          ["B4: laser chocks", "1/4-20; #10-24", "3; 2 N·m"]],
         ["estimate", "estimate", "source", "estimate", "estimate", "estimate", "estimate", "estimate"]),
     [F("Why so low", "the 14 ga tube dents first", "estimate"),
      F("Maple's limit", "≈ 5 MPa under the washer", "model"),
      F("Then", "re-torque after a week and a month", "estimate")],
     min_s=9, prs=[500])

beat(S2, "Level the top: three checks",
     f"Level the top within {LVL} millimeter per meter, along and across. Strings across the diagonals check that "
     f"the corners lie in one plane, within {TWIST}. Under the machine, a straightedge checks it is flat within "
     f"{FLAT} millimeters.",
     a("level.png"),
     [F("Level", f"within {LVL} mm/m", "estimate"),
      F("Twist (corners)", f"within {TWIST} mm", "estimate"),
      F("Flat under the machine", f"within {FLAT} mm", "estimate"),
      F("Tools", "level, strings, 1 m straightedge, feelers", "source"),
      F("Then", "the frame to 0.5 mm/m on shims (ch. 3)", "estimate")],
     prs=[500])

beat(S2, "Why the bench must be anchored",
     f"Provo is in seismic design category D. At about {ASSY['M'] / 0.45359237:.0f} pounds, the loaded bench is "
     f"over the code's 400 pound exemption, and unanchored it overturns in the design earthquake.",
     tbl("ft_stability.py: the loaded bench, unanchored", ["Check", "Margin"],
         [["10° tilt, doors closed", m("machine on its bench", "10 deg tilt, doors closed")],
          ["250 N push at 2 m (IEC 61010-1 7.4)", m("machine on its bench", "push 250 N")],
          ["Sliding under that push", m("machine on its bench", "sliding")],
          ["ASCE 7-22 13.1.4: 400 lb exemption", m("machine on its bench", "ASCE 7 13.1.4")],
          ["Design earthquake: overturning", m("machine on its bench", "earthquake, unanchored")]],
         ["model"] * 5),
     [F("Site", "Provo: SDS 1.05, category D", "source"),
      F("Loaded bench", f"{ASSY['M']:.0f} kg, CoM 1005 mm up", "model"),
      F("Seismic force", f"Fp {ASSY['Fp']:.0f} N", "model")], min_s=7)

beat(S2, "B7: four clips, anchored into the slab",
     "Four steel angle clips sit inside the legs. Use each clip as the drill template: a three-eighths inch carbide "
     "bit, a hole at least two and three-quarter inches deep, blown clean, and the anchor driven until its head "
     "seats.",
     a("clip-b7.png"),
     [F("Anchor", "Titen HD 3/8 × 3 in., 2-1/2 in. deep", "source"),
      F("Bit; hole", "3/8 in. carbide; ≥ 2-3/4 in.", "source"),
      F("Torque", "≤ 50 ft-lb, or impact ≤ 150 ft-lb", "source"),
      F("Edge; spacing; slab", "≥ 1-3/4 in.; ≥ 3 in.; ≥ 4 in.", "source"),
      F("Dust", "shroud on a HEPA vacuum", "source"),
      F("Cost", part_cost("B7"), "estimate")],
     "Open with EHS and Facilities: the slab, what's buried in it, and who drills", prs=[500])

beat(S2, "Anchored, the bench passes",
     "Anchored, the margin is about three at ground level. If the room were at roof level it would fall to 1.04, so "
     "check that CB 154 is at grade, and scan the slab before drilling if anyone is unsure.",
     tbl("ft_stability.py: the anchored bench (B7)", ["Check", "Margin"],
         [["Anchors, CB 154 at grade", m("machine on its bench", "earthquake, 4 x 3/8")],
          ["The same anchors at roof level", m("machine on its bench", "the same anchors")],
          ["The clip's floor leg, bending", m("machine on its bench", "the clips (B7)")],
          ["The clip's bolt, bearing on the leg", m("machine on its bench", "the clip's bolt")]],
         ["model"] * 4),
     [F("At grade?", "assumed, not checked", "gap"),
      F("Post-tensioned?", "not known", "gap"),
      F("Slab thickness", "≥ 4 in. needed; not measured", "gap")],
     "Not checked: whether CB 154 is at grade, and the slab's thickness")

# --- held to the bench ------------------------------------------------------------------------------------------
S3 = "Held to the bench"
beat(S3, "The frame's fixings, as the build reaches them",
     "These go in during chapter three, through the top: plates under the front posts, hold-downs for the base "
     "rails, knee braces, and plates under the cabinet's stand. Now each has a torque, from PR 500.",
     tbl("Issue 409's fixings (parts.csv; torques: PR 500)", ["Line", "What", "Cost", "Torque"],
         [["B2", "front-post foot plates", part_cost("B2"), "6 N·m"],
          ["B3", "base-rail hold-downs", part_cost("B3"), "3–4 N·m"],
          ["B10", "knee braces, two a post", part_cost("B10", 2), "snug"],
          ["B9", "cabinet stand and table plates", part_cost("B9"), "6 N·m"],
          ["B8", "threaded inserts in the maple", part_cost("B8"), "—"],
          ["B4", "laser chocks", part_cost("B4"), "3 / 2 N·m"],
          ["B5", "fiber mast base and wall tie", part_cost("B5"), "6 N·m"]],
         ["estimate", "estimate", "source", "estimate", "estimate", "estimate", "estimate"]),
     min_s=9, prs=[500])

beat(S3, "B9: plates under the cabinet's stand and table",
     "Four half-inch plates carry the cabinet's stand and table, bolted through the top. Fit them and build the "
     "table before the cabinet goes on: unbolted, a push would tip it.",
     a("plan-b9.png"),
     [F("Plates", "4 × 1/2 in. 6061-T651, 129 × 90 mm", "source"),
      F("Through-bolts", "12 × M8 × 80, class 8.8, 6 N·m", "estimate"),
      F("Unbolted, 86 N push", m("control cabinet on its stand", "push 86 N at its top, door open, not"), "model"),
      F("Cost", part_cost("B9"), "estimate")], prs=[500])

# --- the laser onto the bench -------------------------------------------------------------------------------------
S4 = "The laser onto the bench"
L1 = PARTS["L1"]
CH_DIM = " × ".join(re.search(r"\((\d+) x (\d+) x (\d+) mm body", L1["notes"]).groups())
L1_KG = rx(L1["notes"], r"(\d+) kg class")
CRATE_LB = rx(L1["notes"], r"(\d+) lb crate")
CRATE_IN = rx(L1["notes"], r"lb crate, ([\d x]+) in\.").replace(" x ", " × ")
beat(S4, "The laser comes as a parcel, not freight",
     f"The laser is a 19 inch rack chassis, six units tall, of about {L1_KG} kilograms. It was bought on December 18 "
     f"and ships by U P S as a parcel of about {LASER_LB} pounds, not by freight, so it comes to the parcel address, "
     f"not the freight dock. Whoever receives it needs a second person and a hand truck, and U P S tries only three "
     f"times before it sends the laser back. Only the bench, and the chiller if it ships by freight, go to the dock.",
     img(f"{REL}/img/lo-laser.png", "The IPG YLR-400-SM-EOS (L1) as the CAD draws it"),
     [F("Chassis", f"{CH_DIM} mm, about {L1_KG} kg", "source"),
      F("A missed delivery", f"{MISS_N} tries, then back to the seller", "source"),
      F("Ships", f"UPS parcel, about {LASER_LB} lb (bought Dec 18)", "source"),
      F("Lands", f"{L1_IN}, at the parcel address", "source"),
      F("Receive it", "two people, a hand truck; no water, no power", "source"),
      F("Real mass", "weigh it on arrival", "gap")], prs=[500], v21="changed")

beat(S4, "Why not a two-person carry",
     f"Carried straight from its box, each of two people takes about 25 kilograms. The NIOSH equation allows "
     f"{RWL:g} for this lift, a lifting index of {LI:g}. So nobody lifts it more than a few inches: a lift cart does "
     f"the climb.",
     a("niosh.png"),
     [F("Limit per person", f"{RWL:g} kg", "model"),
      F("Each carries", "25 kg", "model"),
      F("Lifting index", f"{LI:g} (over 1: raised risk)", "model"),
      F("Team lifts", "NIOSH has no equation: an approximation", "source")], prs=[500], v21="changed")

beat(S4, "The lift plan, in elevation",
     f"A double-scissor cart, raised five to ten millimeters above the bench top, rolls against its front edge. "
     f"Two people push the chassis straight back across the maple, about {PUSH:.0f} newtons, while a third minds "
     f"the fiber.",
     a("lift.png"),
     [F("Cart", "double scissor, ≥ 500 lb, rises past 36 in.", "source"),
      F("Buy one", f"about {CART}, later; borrow one now", "source"),
      F("People", "3: two move, one minds the fiber", "source"),
      F("Push", f"about {PUSH:.0f} N", "model"),
      F("Time", "about 30 min", "estimate")],
     "Not arranged: borrowing a lift cart that reaches 36 in. from a BYU shop", prs=[500], v21="changed")

beat(S4, "From the parcel to the cart",
     f"The laser lands weeks before the bench is ready. Photograph the box and any tip labels before signing, bring it in "
     f"on a hand truck, and keep it closed until the check-in, with no water and no power. When the bench is anchored "
     f"and the outline taped, open it, secure the fiber, then slide the laser out onto the cart's table.",
     lst("On arrival (review §8, §9), then PR 500's lift, steps 0–4",
         [L(f"On arrival, {L1_IN}: a UPS parcel", f"about {LASER_LB} lb", "source"),
          L("   Photograph it and its tip labels; sign; a hand truck"),
          L("   Check-in: rear-panel photos; no water, no power yet"),
          L("0. Before the lift: bench anchored; B8 inserts in; outline taped"),
          L("2. Lid and top foam off; open a side panel if screwed"),
          L("3. Coil the fiber; strap it on foam to the chassis", "≥ 400 mm across", "source"),
          L("   Cap the water ports"),
          L("4. Cart's table to the box's floor; casters locked"),
          L("   Slide it out, or a short lift", "15–25 cm, two people", "source")]),
     [F("Hold it by", "the bottom edges, not the rack handles", "estimate"),
      F("Fiber radius", "≥ 200 mm under tension (IPG)", "source"),
      F("Until the check-in", "kept closed (review §9)", "source"),
      F("Return window", f"OCO's 30 days: closes {LASER_WIN.replace('-', '–')}", "model"),
      F("Its packing", "seen when it lands", "gap")],
     gap="Not known until it lands: the laser's packing (PR 500's lift plan assumed an LTL crate)",
     min_s=9, prs=[500], v21="changed")

beat(S4, "Steps 5 to 8: raise, slide, chock, route",
     "Raise the table just above the top, lock the casters, and slide the chassis back to its outline. Fit the six "
     "chocks two millimeters off it with shims as spacers, then route the fiber. No water and no power yet.",
     img(f"{REL}/img/lo-fiber-route.png", "Step 8: the process fiber's route, three bends at R145 (cad/out/checks.md)"),
     [F("5. Table above the top", "5–10 mm over 914 mm", "source"),
      F("6. Push it back", f"about {PUSH:.0f} N, a hand on the fiber", "model"),
      F("7. Chocks, 2 mm shims", "3 / 2 N·m; shims out", "estimate"),
      F("8. Fiber bends", "R145 (IPG: 100 mm slack)", "model"),
      F("Without a cart", "two stages; EHS agrees first", "source"),
      F("IPG's handling guide", "read it on arrival", "gap")], min_s=8, prs=[500])

beat(S4, "B4: six chocks around the laser",
     "Six angle chocks surround the chassis, two millimeters off it, screwed into the inserts in the maple. They "
     "don't clamp it, so it lifts straight out, but they stop it sliding in an earthquake.",
     a("plan-laser.png"),
     [F("Chocks", "4 × 2 in. and 2 × 1 in. 6061 angle", "source"),
      F("Screws", "8 × 1/4-20, 4 × #10-24, into B8", "source"),
      F("Torque", "3 N·m; 2 N·m", "estimate"),
      F("No chocks, earthquake", m("IPG laser", "earthquake, no chocks"), "model"),
      F("Chocked, upper bound", m("IPG laser", "earthquake, the six"), "model"),
      F("Cost", part_cost("B4"), "estimate")], prs=[500])

# --- the fiber mast -----------------------------------------------------------------------------------------------
S5 = "Fiber mast"
B5 = PARTS["B5"]
beat(S5, "B5: the mast's base plate and wall tie",
     "The fiber mast stands on a half-inch plate bolted through the top. A strut channel on the wall and a steel "
     "angle tie back the boom's end. The wall's material is still unknown, so its anchors aren't chosen.",
     img(f"{REL}/analysis/out/fea/struct-mast-fixed409-modes.png",
         "ft_mast.py's modes of the mast on B5's plate, tied to the wall (issue 409; model)"),
     [F("Plate", "1/2 in. 6061, 152 × 145, 4 × M8 × 80", "source"),
      F("Wall tie", "Unistrut, 300 mm; steel angle to the boom", "source"),
      F("Wall anchors, 3/8 in.", "type not chosen", "gap"),
      F("Reel", "162 mm inside radius (IPG: 100 / 200)", "model"),
      F("Wall", "146 mm behind the bench (assumed)", "estimate"),
      F("Cost, B5", money(B5["unit_low"], B5["unit_high"]), "estimate")],
     "Not known: the wall's material, so the wall anchors aren't chosen", min_s=8)

beat(S5, "The mast's modes, and the reel on the wall",
     f"With all four of issue 409's fixes, the mast's first mode is about {mast_first('fixed409_h8_6'):.0f} hertz: "
     f"the reel flapping, in the fans' band. With the reel on the wall it rises to about "
     f"{mast_first('reel_wall_h8_6'):.0f}. That fix went to the build-modules run, which doesn't take it up.",
     a("mast.png"),
     [F("As first drawn", f"{mast_first('drawn_h8_6'):.1f} Hz", "model"),
      F("All four fixes", f"{mast_first('fixed409_h8_6'):.1f} Hz", "model"),
      F("Reel on the wall", f"{mast_first('reel_wall_h8_6'):.0f} Hz", "model"),
      F("It carries", "fiber, not the beam", "source")],
     "Not decided: moving the reel to the wall (33.6 Hz, in the fans' band)", prs=[500, 562])

# --- power ----------------------------------------------------------------------------------------------------------
S6 = "Power"
beat(S6, "Each circuit's draw against its limit",
     f"Circuit A is the laser's own, at 208 volts, and its cord is rated {CORD_A} amps. B is the rest of FT-1, at 120. "
     f"C is the chiller: a CW-6000 draws about {float(CW6_A[1]):.0f} amps at most and a CW-5200 under "
     f"{float(CW5[5]):.0f}, not the {DN_HI} of the DN on the work order. The booster's {float(MOTOR_A):.0f} amps can share C, "
     f"at {CW6_A[4]}, or go on any receptacle with 5 amps to spare. Facilities needs to hear it.",
     a("circuits-v21.png"),
     [F("A: the laser", f"{CA['current_a']['typical']}–{CA['current_a']['max_estimate']} A at 208 V", "model"),
      F("B: FT-1, warm-up", f"{MAINS['peak']} A; {MAINS['held']} A held", "model"),
      F("C: the chiller", f"CW-6000 ≤ {CW6_A[1]} A; CW-5200 ≤ {CW5[5]} A", "source"),
      F("C with the booster", f"{CW6_A[4]} A of 16, or the booster elsewhere (5 A spare)", "source"),
      F("Facilities told", f"not yet: the order says {TELL_DN} A", "gap"),
      F("Chiller nameplate", "read on arrival", "gap")],
     f"Open with Facilities: which circuits carry B and C; C is now ≤ {CW6_A[1]} A, not {DN_HI}",
     prs=[500, 561], v21="changed")

beat(S6, "Circuit A: 208 V and a C13 cord rated 15 A",
     f"The laser has an I E C C14 inlet, so its cord ends in a C13, and a C13 cord is rated {CORD_A} amps at most. So "
     f"ask Facilities for a 15 amp two-pole breaker and a 15 amp twist-lock receptacle: the label reads 10 amps and "
     f"IPG allows up to 20. Or the electrician accepts, in writing, a listed 15 amp cord set on the planned 20 amp "
     f"breaker. The 12 gauge cord booked before can't go into a C13. Buy the cord the day Facilities names the "
     f"receptacle.",
     lst("Circuit A (review §8; PR 500, power.md §2a)",
         [L("The laser's current at 208 V", f"{CA['current_a']['typical']} A typ, {CA['current_a']['max_estimate']} A max", "model"),
          L("Its label", "200–240 V, 10 A", "source"),
          L("Its inlet: IEC C14, so a C13 cord", f"{CORD_A} A at most", "source"),
          L(f"Cord: {CORD['part_number']}, {CORD_AWG} AWG, 6 ft", f"${float(CORD['price_each_usd']):.2f}", "source"),
          L("Ask: a 15 A two-pole breaker and an L6-15R", "IPG: ≤ 20 A", "source"),
          L("Or 20 A, with the electrician's written OK on the cord"),
          L("PR 500's 12/3 SJOOW + L6-20P: no C13 takes 12 AWG", f"${float(PLUG20['price_each_usd']):.0f} plug unused", "source"),
          L("Buy the cord on the card the day the receptacle is named"),
          L("Second leg on N: both terminals live; read IPG's manual first")]),
     [F("Who", "Facilities' electrician", "source"),
      F("Disconnect", "lockable, near the machine", "source"),
      F("Breaker and receptacle", "Facilities' answer: not yet", "gap"),
      F("Install date", "none given", "gap"),
      F("Label", "1/N/PE: read IPG's manual before first power", "source")],
     "Open with Facilities: a 15 A breaker and an L6-15R, or the electrician's written OK on 20 A",
     min_s=10, prs=[500], v21="changed")

beat(S6, "208 V leaves only 4 % of margin",
     f"208 volts is only 4 percent over the laser's 200 volt minimum. At a nominal 208, the laser sees about 204 to "
     f"207. If the building sits at the bottom of its band, it sees 193 to 197, under the label.",
     a("volts.png"),
     [F("At 208 V, 50 ft of 12 AWG", f"{DROPS[(50.0, 12)]['at_laser_nominal_v']} V", "model"),
      F("At 197.6 V service", f"{DROPS[(50.0, 12)]['at_laser_low_service_v']} V", "model"),
      F("Label minimum", f"{LBL_LO:.0f} V", "source"),
      F("Service band", "±5 % (as usually quoted)", "estimate"),
      F("If under 200 V", "ask IPG; or a buck-boost", "source")],
     "Not measured: circuit A's voltage under load (at commissioning)", prs=[500])

beat(S6, "The cord, the disconnect and the lockout",
     "On 208 volts, both of the laser's supply terminals are live, each at 120 volts to ground, and its own switch "
     "may open only one. So switch it off at the two-pole disconnect, never at its own switch. The disconnect is "
     "also its lockout point.",
     a("cord-v21.png"),
     [F("Lockout device", "S26 padlock through a hasp", "source"),
      F("If no disconnect", "a twist-lock plug lockout", "gap"),
      F("Procedure", "P-06f, energy E1 (draft)", "source"),
      F("Discharge time", "IPG's manual, on arrival", "gap")],
     "Not bought: a plug lockout for the laser's twist-lock plug, if Facilities fits no disconnect",
     prs=[500, 505], v21="changed")

beat(S6, "GFCI, leakage and fault current",
     "Three things only Facilities can settle. If the new receptacle falls under the GFCI rule, the laser must leak "
     "under about 4 milliamps. The panel's fault current is assumed under 2.8 kiloamps. And a short at the laser "
     "must trip the panel's breaker at once.",
     tbl("PR 500, power.md §3–6 (estimates until Facilities gives the panel's data)", ["Check", "Value"],
         [["GFCI: within 6 ft of a sink (NEC 210.8(B))", "may apply"],
          ["A Class A GFCI may trip at", "about 4 mA"],
          ["Leakage on circuit B", "about 2.4 mA"],
          ["The laser's, on 208 V vs 230 V", "about half"],
          ["Available fault current", "≤ 2.8 kA (breakers: 10 kA)"],
          ["A short at the laser, 100 ft of 12 AWG", "≥ 375 A"],
          ["Its panel breaker's instant trip", "about 200 A"],
          ["Inrush: power up one breaker at a time", "measure"]],
         ["source", "estimate", "estimate", "estimate", "estimate", "estimate", "estimate", "estimate"]),
     [F("Ask Facilities", "the panel's fault current", "gap"),
      F("Ask IPG", "the laser's leakage and inrush", "gap")],
     "Open with Facilities: the panel's fault current, and whether circuit A needs GFCI", min_s=9, prs=[500])

beat(S6, "Circuit B: the cabinet on a 15 A plug",
     f"FT-1 draws {MAINS['peak']} amps at its warm-up peak and {MAINS['held']} held. The cabinet's own plug carries "
     f"{MAINS['q1_peak']} of that. The PC and the stage supply plug into a second receptacle, because a 15 amp "
     f"receptacle on a shared circuit may carry only 12.",
     a("circuit-b.png"),
     [F("FT-1: peak; held", f"{MAINS['peak']} A; {MAINS['held']} A", "model"),
      F("Cabinet plug, Q1: peak; held", f"{MAINS['q1_peak']} A; {MAINS['q1_held']} A", "model"),
      F("Beside it: PC, Zaber supply", f"{MAINS['beside_q1']} A", "model"),
      F("15 A receptacle, shared", "12 A continuous", "source"),
      F("Q1", "2-pole 15 A, C curve (was 20 A)", "source"),
      F("E-stop", "doesn't cut mains", "source")],
     "Not settled: which CB 154 circuit carries B", min_s=8, prs=[500, 561])

beat(S6, "Commissioning the circuits",
     "At first power: read circuit A unloaded and again with the laser at full power, close one breaker at a time, "
     "measure the leakage, and clamp-meter circuits B and C at warm-up. Read the chiller's nameplate before it's "
     "plugged in: a DN doesn't go on circuit C.",
     lst("At first power (PR 500 §2a–4; PR 561's day 0; review §5)",
         [L("Circuit A at the receptacle, unloaded", "≥ 200 V", "source"),
          L("Circuit A with the laser at full power", "≥ 200 V", "source"),
          L("Under 200 V: ask IPG before running at full power"),
          L("Close one breaker at a time; watch each"),
          L("Leakage at first power-up", "B ≈ 2.4 mA", "estimate"),
          L("Circuit B at warm-up, clamp meter", "≤ 16 A", "source"),
          L("The chiller's nameplate: a 110 V DH or DI", f"≤ {CW6_A[1]} A", "source"),
          L("Circuit C with the booster, clamp meter", f"≤ {CW6_A[4]} A", "source"),
          L("An electrician reviews the cabinet's power side")]),
     [F("Tools", "multimeter, clamp meter", "estimate"),
      F("Electrician's review", "not arranged", "gap")], min_s=9, prs=[500, 561], v21="changed")

S17 = PARTS["S17"]
beat(S6, "Bonding to ground",
     "For the aluminum powder, the box, stages and frame are bonded to building ground, at a tenth of an ohm or "
     "less. The building's ground point hasn't been found yet.",
     lst("Grounding and bonding (S17; control/README.md §3)",
         [L("Box, stages and laser bonded to PE"),
          L("Two 10 ft grounding wires: frame and box to ground", "2", "source"),
          L("Retracting 10 ft cable, two clamps: container to frame", "1", "source"),
          L("Bond resistance", "≤ 0.1 Ω", "source"),
          L("The building ground point", "not found", "gap")]),
     [F("Cost", money(S17["unit_low"], nd=2), "source"),
      F("Tool", "a low-resistance ohmmeter", "estimate"),
      F("Rule", "NFPA 660 bonding", "source")],
     "Not identified: the building ground point for the grounding wires")

# --- the chiller ------------------------------------------------------------------------------------------------------
S7 = "The chiller"
DROPS_R = (0.6, 0.9, 1.2, 1.5, 2.0)                      # layouts.md's laser drops, bar
Q24 = dict(zip(DROPS_R, R24))
beat(S7, "The chiller: a pick and a fallback, not bought",
     f"The CW-6000DN was ruled out on December 18: it draws up to {DN_HI} amps on a 20 amp circuit, and it wasn't in "
     f"stock. The review picks Boss Laser's CW-6000, about ${round(float(CW6_USD.replace(',', '')) / 500) * 500:,}, if "
     f"Boss confirms a 110 volt DH or DI model and Sterling accepts going about ${CAP_OVER} over the cap. Otherwise "
     f"the CW-5200, ${CW5[7]}. Neither is bought yet.",
     tbl("The chiller (review §5; Jan 4 list A06, A06 alt)", ["", "CW-6000: the pick", "CW-5200: the fallback"],
         [["Boss Laser SKU", CW6_SKU, CW5[0]],
          ["Price", f"${CW6_USD}", f"${CW5[7]}"],
          ["Cooling", f"{float(CW6_W.replace(',', '')) / 1000:g} kW (Boss), {CW6_KW} kW (TEYU)", f"{CW5[1]} kW (TEYU)"],
          ["Against the load", f"{LOAD_TYP} kW typical: margin", f"{LOAD_TYP} kW: at its limit"],
          ["Amps at 110–120 V", f"DH {CW6_A[0]}–{CW6_A[1]}, DI {CW6_A[2]}–{CW6_A[3]}",
           f"DH {CW5[2]}–{CW5[3]}, DI {CW5[4]}–{CW5[5]}"],
          ["Pump", "DH or DI: needs the booster", "DH: needs the booster"],
          ["Only if", f"Boss confirms 110 V DH or DI ≤ {CW6_A[1]} A", "Boss says DN or 220 V, or no answer"],
          ["The cap", f"about ${CAP_OVER} over: Sterling's call", f"about ${CAP_LEFT} left"],
          ["CW-6000DN (v2)", f"ruled out Dec 18: {DN_LO}–{DN_HI} A", "and not in stock"]],
         ["source", "source", "source", "estimate", "source", "source", "source", "estimate", "source"]),
     [F("Order by", f"{CHILL_BY} at the latest", "model"),
      F("Freight", f"${float(A21N['price_each_usd']):.0f} (CW-6000); ${rx(A21N['note'], r'keep [$](\d+) for the CW-5200')} "
                   "(CW-5200)", "estimate"),
      F("Boss's 110 V answer", "not recorded", "gap"),
      F("Bought", "no", "gap")],
     "Not bought: the chiller (Boss Laser's 110 V answer; Sterling's call on the cap)", min_s=11, v21="changed")

beat(S7, "Both candidates against FT-1's heat",
     f"FT-1 puts about {LOAD_TYP.replace('–', ' to ')} kilowatts into the water in a typical build, and "
     f"{LOAD_HI} at the upper bound: the laser, the head and the booster's pump work. The CW-6000's 3 kilowatts "
     f"leave margin. The CW-5200's {CW5[1]} runs at its limit, so with it, log the water for {LOG_MIN} minutes at "
     f"S2's first full-power run, and order the CW-6000 if it passes {LOG_C} degrees. Neither is bought yet: one goes "
     f"on order by {CHILL_SAY}.",
     a("chiller-pick.png"),
     [F("Load, typical", f"{LOAD_TYP} kW", "estimate"),
      F("Load, upper bound", f"{LOAD_HI} kW", "estimate"),
      F("CW-6000", f"{float(CW6_W.replace(',', '')) / 1000:g} kW (Boss); {CW6_KW} kW (TEYU)", "source"),
      F("CW-5200", f"{CW5[1]} kW (TEYU)", "source"),
      F("CW-5200 only", f"log {LOG_MIN} min at {LOG_W} W; over {LOG_C} °C: buy the CW-6000", "source"),
      F("Order by", f"{CHILL_BY}; neither is bought yet", "model")], v21="changed")

beat(S7, "Placing the chiller",
     "The chiller stands on the floor in CB 154, by the laser's new circuit, off the bench, with the booster beside "
     "it. Its compressor reaches the frame through the floor at about a tenth of a micron. Where exactly it goes "
     "isn't settled.",
     a("plan-v2.png", "The chiller's box is drawn where it might go: its place is not set"),
     [F("Where", "CB 154, by the laser's circuit (review §5)", "source"),
      F("Hose", "3/8 in. Push-Lok, about 20 ft (A41)", "estimate"),
      F("Its vibration at the spot", f"{BENCH_ROWS[33.7]['chiller_um']} µm at 33.7 Hz", "model"),
      F("Airflow clearance", "the chiller's manual: not read", "gap"),
      F("Its place", "with EHS and whoever measures", "gap")],
     "Not settled: where the chiller stands, and its airflow clearance", prs=[562], v21="changed")

beat(S7, "Loop R: the laser alone on the chiller line",
     f"The review's loop R puts the laser alone on the chiller's line. The water meets a strainer, then the booster, "
     f"whose relief is teed back to the return and set to 35 psi. A tee feeds the head's branch through a needle "
     f"valve, about a liter a minute. Then the flow switch, the flowmeter and a gauge at the laser's input, the laser, "
     f"a gauge at its output, and the return. The dump runs apart, on tap water.",
     a("loop-r.png", full=True),
     [], min_s=16, v21="changed")

beat(S7, "Why a booster, and its relief at 35 psi",
     f"No 110 volt TEYU pump under 16 amps holds IPG's window on its own on a published curve, so a stainless "
     f"booster does the work, behind a relief. Set at 2.4 bar, it puts the laser's inlet at {R24[0][1]} to "
     f"{R24[-1][1]} bar, and {Q24[2.0][0]} to {Q24[1.2][0]} liters a minute through the laser for laser drops of 1.2 "
     f"to 2 bar. If the line blocks, the inlet reads {DEAD[0]} to {DEAD[1]} bar, inside IPG's {IPG_HI}; at 3.1 bar "
     f"it would read {DEAD[2]} to {DEAD[3]}.",
     a("relief.png"),
     [F("Relief", "35 psi (2.4 bar), A39 (was 45 psi)", "source"),
      F("Laser inlet", f"{R24[0][1]}–{R24[-1][1]} bar", "model"),
      F("Laser flow, drop 1.2–2.0 bar", f"{Q24[2.0][0]}–{Q24[1.2][0]} L/min", "model"),
      F("Blocked, 2.4 bar relief", f"{DEAD[0]}–{DEAD[1]} bar at the laser", "model"),
      F("Blocked, 3.1 bar relief", f"{DEAD[2]}–{DEAD[3]} bar: at or over {IPG_HI}", "model"),
      F("The laser's own drop", "not published: a gauge reads it", "gap")],
     "Not measured: the laser's own pressure drop (the outlet gauge reads it at commissioning)", v21="changed")

beat(S7, "The head's branch: about 1 L/min",
     f"The scan head needs about a liter a minute, not five. Its {HEAD_W[0]} to {HEAD_W[1]} watts warm the water "
     f"{HEAD_W[2]} to {HEAD_W[3]} degrees at that flow. It stays on water, because its cooled entrance aperture takes "
     f"any clipped beam, on a needle valve with a spinner to show the flow. On loop R its push-in size doesn't matter, "
     f"but measure it when the head lands: 6 or 8 millimeters.",
     a("headflow.png"),
     [F("Head's heat", f"{HEAD_W[0]}–{HEAD_W[1]} W", "estimate"),
      F("At 1 L/min", f"+{HEAD_W[2]}–{HEAD_W[3]} K", "model"),
      F("SCANLAB's sheet", f"< {SL_DP} bar at {SL_Q} L/min", "source"),
      F("Set", "needle valve + spinner, by a timed fill", "source"),
      F("6 vs 8 mm tube, 4 L/min", f"{TUBE6:g} vs {TUBE8:g} bar (series only)", "model"),
      F("Push-ins", f"6 or 8 mm: measure when it lands, {HEAD_IN}", "gap")],
     f"To measure when the head lands ({HEAD_IN}): its water push-ins, 6 or 8 mm", prs=[500], v21="changed")

beat(S7, "The dump on tap water, to the sink's drain",
     f"The beam dump comes off the chiller. For the short power checks it runs on tap water to the sink's drain, "
     f"through a vacuum breaker at the faucet and a regulator set to {TAP_REG_PSI} psi, under the dump's "
     f"{KENTEK_PSI}. It needs {KENTEK_LPM} liters a minute above 200 watts. At 400 watts the water warms about "
     f"{float(TAP_K):.0f} degrees, and a ten minute check uses about {TAP_L} liters. A flow switch on this line "
     f"proves the flow.",
     a("dump-tap.png"),
     [F("Regulator", f"{TAP_REG_PSI} psi ({TAP_REG_BAR} bar)", "source"),
      F("Kentek", f"{KENTEK_LPM} L/min above 200 W; ≤ {KENTEK_PSI} psi", "source"),
      F("Line drop", f"{TAP_BAR}–{TAP_BAR15} bar", "model"),
      F("400 W, 10 min", f"+{float(TAP_K):.1f} K; about {TAP_L} L", "model"),
      F("L11's switch", "about 3 L/min, a spare input of C3's board", "estimate"),
      F("Kit", f"${float(TAPKIT['price_each_usd']):.0f}: breaker, regulator, valve, hose", "estimate")],
     "Not read by ftctl yet: the dump's flow switch (read the flow at each power step)", v21="new")

beat(S7, "Fill, then find the alarm contact",
     f"Fill the tank with distilled water to the green band. Before the machine's lines go on, start the chiller and "
     f"find its alarm contact: TEYU gives both kinds, so use the one that is closed while it runs without an alarm. "
     f"Ask Boss whether it opens when the chiller loses power; if not, a switched-off chiller would leave the booster "
     f"circulating warm water.",
     lst("Commissioning loop R, steps 1–2 (review §5; PR 500, chilled-water.md §0.3)",
         [L("1. Distilled water in, slowly", "to the green band", "source"),
          L("   Inhibitor only if IPG's manual asks", f"about ${INHIB}, held", "estimate"),
          L("2. Start the chiller alone, lines capped"),
          L("   Its alarm contacts: NO and NC", f"< {ALARM_A} A, < {ALARM_V} V", "source"),
          L("   Wire the one closed while running, no alarm"),
          L("   Does it open on a power loss?", "ask Boss", "gap"),
          L("   It feeds WATER_OK and the booster's relay"),
          L("The booster never runs dry", f"Procon: about {DRY_MIN} min at most", "source")]),
     [F("Coolant", "distilled water", "source"),
      F("Alarm contact", "closed while running, no alarm", "source"),
      F("Time", "about an hour, laser off", "estimate")], min_s=9, prs=[500], v21="changed")

beat(S7, "Run it, set the relief to 35 psi, read both gauges",
     f"Connect the lines, run the booster and the chiller with the laser's line on its gauges, and check every joint. "
     f"Top up the tank as the air comes out. Set the relief to 35 psi. Record the laser's inlet and outlet pressures "
     f"and the flowmeter: the inlet must sit between {IPG_LO} and {IPG_HI} bar, and the difference is the laser's own "
     f"drop, which no datasheet gives. Then set the head's valve to a liter a minute by a timed fill.",
     a("loop-r.png", "Both gauges sit on tees at the laser's INPUT and OUTPUT", full=True),
     [], min_s=13, v21="changed")

beat(S7, "The flowmeter: 3.5 L/min or more at every start",
     f"The flow switch in the laser's line only catches a stop or a blockage: it opens between {FS380[2]} and "
     f"{FS380[3]} liters a minute. So the start checklist reads the flowmeter: 3.5 liters a minute or more through the "
     f"laser, every time. A one gallon switch could fail to close at the laser's normal flow. The laser's bucket check "
     f"is gone.",
     a("flow-marks.png"),
     [F("Pass", "≥ 3.5 L/min on the flowmeter", "source"),
      F("Expected, drop 1.2–2.0 bar", f"{Q24[2.0][0]}–{Q24[1.2][0]} L/min", "model"),
      F("FS-380, 0.5 gpm", f"opens {FS380[2]}–{FS380[3]}, closes {FS380[0]}–{FS380[1]} L/min", "model"),
      F("A 1.0 gpm switch", f"closes at {GPM1[0]}–{GPM1[1]} L/min: no", "model"),
      F("Flowmeter", f"{ROTA_RANGE.replace('-', '–')} L/min, acrylic", "source"),
      F("If ≥ 4.6 L/min measured", "swap in the 1.0 gpm switch", "source")], v21="changed")

assert "the motor runs only while the chiller's alarm contact is closed" in REV
assert "Feed its input from the WATER_OK loop between the chiller's contact and the FS-380" in REV
beat(S7, "The cooling string",
     "The chiller's alarm contact and the laser line's flow switch go in series on the Pi's water OK input, so a "
     "chiller fault, a stop or a blockage stops the laser. The booster's motor is on a power relay fed from the same "
     "loop, between the two, so it runs only while the chiller's alarm contact is closed: a low tank or a pump fault "
     "stops it before it runs dry. The dump's switch goes to its own input.",
     a("string-v21.png"),
     [F("In series", "the chiller's alarm, the FS-380", "source"),
      F("Where", "the laser's line, after the head's tee", "source"),
      F("Cable", "PR 506's water cable, same X3:17", "source"),
      F("Booster relay", f"Digital Loggers, {RELAY_A} A; motor {MOTOR_A} A", "source"),
      F("Dump's switch", "a spare input of C3's board", "source"),
      F("Kind", "machine protection, not safety", "source")], prs=[506, 500], v21="changed")

beat(S7, "22 °C, constant mode, above the dew point",
     "Set the chiller to constant temperature at 22 degrees, inside IPG's window. Its intelligent mode tracks the "
     "room, which can take the water out of that window. At 26 degrees and 70 percent humidity the dew point is "
     "20.1, too close.",
     a("dew.png"),
     [F("Set point", "22 °C, constant mode", "source"),
      F("IPG's window", "21–25 °C, above the dew point", "source"),
      F("Dew point, 24 °C, 70 %", f"{SIZE['dew_point']['table'][2]['rh70']} °C", "model"),
      F("Dew point, 26 °C, 70 %", f"{SIZE['dew_point']['table'][3]['rh70']} °C", "model"),
      F("Room sensor", "none in the now set", "gap")],
     "Not in the now set: a room humidity sensor (a hygrometer reading before arming)", prs=[500, 561])

# --- argon ----------------------------------------------------------------------------------------------------------
S8 = "Argon"
v40 = BUILDS[("v40", 3, "A")]
t31 = BUILDS[("t3", 1, "A")]
t33 = BUILDS[("t3", 3, "A")]
beat(S8, "Argon a build, against one cylinder",
     f"Once-through, a build's argon goes out the exhaust. On one cylinder, the coupons and a single flat bar fit. "
     f"The tall module's three vertical bars fit only with the low flow between scans, about "
     f"{v40['cylinders_low'][0]:g} of a cylinder, against {v40['cylinders_full'][0]:g} without it.",
     a("argon.png"),
     [F("Tall Ø40, 3 bars", f"{v40['cylinders_low'][0]:g} / {v40['cylinders_full'][0]:g} cylinder", "model"),
      F("T3, 1 bar", f"{t31['cylinders_low'][0]:g} / {t31['cylinders_full'][0]:g}", "model"),
      F("T3, 3 bars", f"{t33['cylinders_low'][0]:g} / {t33['cylinders_full'][0]:g}", "model"),
      F("Low flow", "off in ftctl until a build proves it", "source"),
      F("Recirculating loop", "later (issue 426)", "source")],
     prs=[562, 561])

beat(S8, "The cylinder in the booth's third spot",
     "FT-1's one size 300 cylinder stands in the booth's third spot, strapped to the wall twice, at a third and two "
     "thirds of its height. The cap stays on whenever the regulator is off, and it moves only on a cylinder cart.",
     a("cylinder.png"),
     [F("Cylinder", "1 × size 300, UHP (G2, B0247)", "source"),
      F("Restraint", "S22 wall bracket, 2 straps", "source"),
      F("If the spot has its own", "skip S22 (−$134)", "source"),
      F("Tags", "FULL, IN USE, EMPTY", "estimate"),
      F("Stand (G10b)", "later; wall brackets now", "source"),
      F("Rental and fill", part_cost("G2"), "estimate")], prs=[517, 562])

beat(S8, "The regulator and the line to the gas panel",
     f"The regulator is set to {REG} psig and locked, with a {RELIEF} psig line relief after it. A hose runs to the "
     f"gas panel, where a fixed orifice caps the flow at about {float(CAP_BOX):.0f} liters a minute in the box. "
     f"Read the inlet gauge before every build.",
     img(f"{REL}/img/gas-vacuum/before-after-supply-ft-1.png",
         "Drawn (#351) with two cylinders and the header; FT-1 now has one, the header later"),
     [F("Regulator", f"{REG} psig, locked (tamper cap)", "estimate"),
      F("Line relief", f"{RELIEF} psig", "estimate"),
      F("Flow cap", f"No. 81 orifice: {CAP_SLPM} std L/min", "model"),
      F("In the box", f"{CAP_BOX} L/min", "model"),
      F("Before each build", "read the inlet gauge (PR 517)", "source"),
      F("Changeover, transducers", "later", "source")], prs=[506, 517])

beat(S8, "If the cylinder empties into the booth",
     f"PR 561's audit checks the worst case. One size 300 cylinder emptied into the booth takes it to about "
     f"{BOOTH1:g} percent oxygen, and a broken line gets it under 19.5 percent in {GAS32} seconds. In the open room "
     f"it would barely move.",
     a("o2dump.png"),
     [F("Booth volume", "about 37 m³", "model"),
      F("One cylinder, full dump", f"{BOOTH1:g} % O₂", "model"),
      F("A broken 1/4 in. line", f"under 19.5 % in {GAS32} s", "model"),
      F("EHS's 'no detection'", "assumed the open room", "source")],
     "Open with EHS: the O₂ monitor in the booth, not only the open room", prs=[561])

N23 = PARTS["S23"]["notes"]
O2_UP, O2_ARG = rx(N23, r"mounts it about (\d+ ft) up"), rx(N23, r"argon sensors at ([\d-]+ in\.)")
AR_DENSE = rx((FT / "analysis/out/cfd/results.md").read_text(), r"Argon \(39\.95 g/mol\) is ([\d.]+)× as dense as air")
beat(S8, "The room O₂ monitor: height and power",
     "The room oxygen monitor goes where the argon is, at a height EHS sets. Its relay closes the argon. It runs off "
     "the cabinet's 24 volts, so locking out the cabinet turns it off. PR 505 asks EHS for a supply no lockout "
     "touches.",
     lst("The room O₂ monitor (S4; PR 505 P-06f, energy E6; PR 561)",
         [L("Macurco OX-6, now (PR 562's price)", OX6, "source"),
          L(f"Height: {O2_UP} (the manual) or {O2_ARG.replace('-', '–')} for argon?", "EHS", "gap"),
          L("Its relay closes the argon through K4"),
          L("ftctl: a room O₂ alarm stops the build"),
          L("Power: the cabinet's 24 V", "off in a cabinet lockout", "source"),
          L("A supply no FT-1 lockout touches (EHS-O8)", "asked", "gap"),
          L("Bump-test kit (S23)", "later, first month", "source"),
          L("Mount it before FT-1's cylinder comes in")]),
     [F("Alarm", "19.5 % O₂", "source"),
      F("Argon vs air", f"{AR_DENSE} × as dense: pools low", "source"),
      F("S4 in parts.csv (older)", part_cost("S4"), "source"),
      F("Who bump-tests", "not set", "gap")],
     "Open with EHS: the O₂ sensor's height, and a supply no lockout cuts", min_s=9, prs=[505, 561, 562])

beat(S8, "The exhaust to the building exhaust",
     "Once-through, the box's exhaust passes the HEPA filter and a check valve to the building exhaust. CB 154 "
     "has exhaust close by, but it still has to be run to the machine, and where it connects isn't settled.",
     img(f"{REL}/img/gas-vacuum/before-after-exhaust-ft-1.png",
         "The exhaust tee, check valve, HEPA on its cradle and the O₂ analyzer (#351)"),
     [F("Path", "HEPA, check valve, building exhaust", "source"),
      F("HEPA", "McMaster 5169K72 + 9179K14", "source"),
      F("The room", "exhaust nearby, not run (R4939)", "source"),
      F("The filter", "a fire hazard: change it under argon", "source"),
      F("Tie-in point", "not settled", "gap")],
     "Open with Facilities: where FT-1's exhaust joins the building exhaust")

# --- the signs and the safety kit -------------------------------------------------------------------------------------
S9 = "Signs and safety kit"
beat(S9, "Outside the strip doors",
     "Outside the strip doors go the notice sign and a holder for the posted procedures and the list of trained "
     "users. The lit danger sign is now the LSO's option, not in FT-1's order, and the eyewash waits until EHS asks.",
     img(f"{REL}/img/cad-safety-door.png", "The strip doors as the CAD draws them, with the notice sign"),
     [F("Notice sign (S10)", "Thorlabs LSS10N, 10 × 14 in.", "source"),
      F("Its price", part_cost("S10", 2), "source"),
      F("Procedures holder (S11)", part_cost("S11") + ", not chosen", "estimate"),
      F("Lit DANGER sign (S7)", "the LSO's pick; not in the order", "source"),
      F("Eyewash (S28)", part_cost("S28") + ", if EHS asks", "source")],
     "Open with the LSO: the sign's wording; a sign on CB 154's own door too?")

beat(S9, "Inside, by the doors",
     "Inside: three pairs of eyewear, a Class D extinguisher unless EHS has one within 75 feet, the lockout kit, "
     "heat gloves and hot-surface labels, and the steel powder cabinet. The first-aid kit waits until EHS asks, "
     "and the bump-test kit until the oxygen monitor's first test.",
     img(f"{REL}/img/cad-safety-inside.png", "Inside the strip doors as the CAD draws it"),
     [F("Eyewear (S2)", "3 × Thorlabs LG1, " + part_cost("S2", 2) + " each", "source"),
      F("Class D extinguisher (S3)", part_cost("S3") + "; $0 if one is within 75 ft", "source"),
      F("Lockout kit (S26)", "3 padlocks, 2 plug lockouts, " + part_cost("S26"), "source"),
      F("Heat (S24)", "gloves to 500 °F, labels, " + part_cost("S24", 2), "source"),
      F("Powder cabinet (S21)", "double-wall steel, " + part_cost("S21"), "source"),
      F("Later: first aid (S27), bump kit (S23)", part_cost("S27") + "; " + part_cost("S23"), "source")],
     "Open with EHS: a Class D extinguisher within 75 ft? Where the powder is stored")

# --- hand-over ------------------------------------------------------------------------------------------------------
S10 = "Hand-over"
beat(S10, "Still open with Facilities, EHS and the LSO",
     "Still open with Facilities: a date for the laser's circuit, its breaker and receptacle, and the chiller's new, "
     "smaller draw. With EHS: the third cylinder, the slab and the oxygen monitor. Class 1 with the LSO. Boss Laser's "
     "answer and Sterling's call on the chiller, which isn't bought. And the room itself, which nobody has measured "
     "yet.",
     tbl("The chapter's open items (review §1, §5, §8)", ["Who", "Open"],
         [["Facilities", f"circuit A's date; {CORD_A} A + L6-15R, or 20 A with a written OK"],
          ["Facilities", f"C is ≤ {TELL_A} A now, not {TELL_DN}; B and C's circuits; fault current"],
          ["Facilities", "the exhaust's tie-in; GFCI on circuit A"],
          ["EHS", "a third cylinder in the booth; the O₂ sensor's height and supply"],
          ["EHS, Facilities", "the slab: grade, thickness, what's buried; who drills"],
          ["LSO", "Class 1 in operation; PL c with a daily proof test"],
          ["On site", "the 8 bench checks; the floor; the wall; the chiller's spot"],
          ["Vendors", "Boss: a 110 V DH or DI? IPG's handling and leakage data"],
          ["Sterling", f"the chiller by {CHILL_BY}: the CW-6000 (about ${CAP_OVER} over the cap) or the CW-5200"],
          ["The design", "how the opening is cut; the reel on the wall; a lift cart"]],
         ["gap"] * 10), min_s=12, prs=[500, 561, 562], v21="changed")

beat(S10, "Ready for chapter 6: the checklist",
     "Before chapter six powers up: the bench checked, cut, leveled and anchored; the machine, laser and mast held; "
     "the circuits live and lockable; loop R filled, its relief set and the laser's flow read; the cooling string "
     "tripping on each contact; the dump's tap line ready; the oxygen monitor mounted; then the cylinder.",
     lst("Installed (this chapter)",
         [L("Bench checked, opening cut, level, anchored"),
          L("Frame, cabinet, laser and mast held (B2–B5, B9, B10)"),
          L("Circuit A: 208 V, disconnect lockable", "≥ 200 V", "source"),
          L("Circuits B and C live; C with the booster", f"≤ {CW6_A[4]} A", "source"),
          L(f"Loop R: relief 35 psi; inlet {IPG_LO}–{IPG_HI} bar; head 1 L/min", "≥ 3.5 L/min", "source"),
          L("Cooling string: WATER_OK drops at each contact"),
          L("The dump's tap line, its flow read at each step", f"≥ {KENTEK_LPM} L/min", "source"),
          L("Box, stages and frame bonded", "≤ 0.1 Ω", "source"),
          L("O₂ monitor mounted; then the cylinder, strapped twice")]),
     min_s=11, prs=[500, 562], v21="changed")

beat(S10, "Chapter 6 picks up from here",
     "Chapter six picks up from here: first power-on, the interlock proof, the tap test on the bench, the laser's "
     "first light into the dump, and the LSO's Class 1 check.",
     title("Next: chapter 6, testing and commissioning",
           "First power-on · the interlock proof · the tap test on the bench and the floor reading · first light "
           "into the dump · the LSO's Class 1 check"), min_s=7)


# ================================================================================================ checks, write
def validate(beats):
    probs = []
    for b in beats:
        if len(b["heading"]) > 52:
            probs.append(f"{b['id']}: heading {len(b['heading'])} chars: {b['heading']}")
        if len(b["facts"]) > 6:
            probs.append(f"{b['id']}: {len(b['facts'])} facts")
        for f in b["facts"]:
            if re.search(r"\d", f["v"]) and not f.get("tag"):
                probs.append(f"{b['id']}: untagged number in facts: {f}")
        v = b["visual"]
        if v["type"] == "list":
            if len(v["rows"]) > 9:
                probs.append(f"{b['id']}: {len(v['rows'])} list rows")
            for r in v["rows"]:
                if re.search(r"\d", r.get("value", "")) and not r.get("tag"):
                    probs.append(f"{b['id']}: untagged list value: {r}")
        if v["type"] == "table":
            if len(v["rows"]) > 10:
                probs.append(f"{b['id']}: {len(v['rows'])} table rows")
            if v.get("tags") and len(v["tags"]) != len(v["rows"]):
                probs.append(f"{b['id']}: {len(v['tags'])} tags for {len(v['rows'])} rows")
        if re.search(r"\$\d{1,3},\d{3}", b["say"]):
            for mm in re.finditer(r"\$(\d{1,3}(?:,\d{3})+)", b["say"]):
                if int(mm.group(1).replace(",", "")) % 500:
                    probs.append(f"{b['id']}: price not rounded to $500 in say: {mm.group(0)}")
    return probs


if __name__ == "__main__":
    probs = validate(BEATS)
    for p in probs:
        print("PROBLEM", p)
    story = {"chapter": 5, "title": "Installation in CB 154", "beats": BEATS}
    out = HERE / "storyboard.json"
    out.write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    words = sum(len(b["say"].split()) for b in BEATS)
    pics = sum(1 for b in BEATS if b["visual"]["type"] in ("image", "clip"))
    gaps = sum(1 for b in BEATS if b.get("gap"))
    print(f"{out}: {len(BEATS)} beats, {words} words (about {words / 2.55 / 60:.1f} min of speech), "
          f"{pics} image beats ({100 * pics / len(BEATS):.0f} %), {gaps} gap banners")
    if probs:
        raise SystemExit(1)
