"""Audit 8: the schedule under uncertainty, and what each action is worth.

schedule_model.py gives single-number what-ifs. This script samples what is not known (each purchase's lead between
the list's low and high, each step's person-hours, the shop's days, how long each office takes to answer, the day
Facilities fits the receptacle) and runs the same network many times. Each action is then switched on or off on the
same draws, so the difference is the action's effect and not sampling noise.

    python3 schedule_mc.py [draws] > out/schedule-mc.md

Standard library only; imports this folder's schedule_model.py and nothing from the repo.

What is assumed (there is no data for any of it; the two extra runs show how much the answers lean on it):
- purchase leads, step hours, shop days: triangular between each row's low and high, peaked at the middle;
- an office's answer comes R working days after the request reaches it, R triangular (3, 8, 20): the Laser Safety
  Officer's guide-beam word, then the registration 0-10 days later (peak 2); EHS's powder review; the industrial
  hygienist's word on a third cylinder (2, 5, 15);
- Facilities fits the 208 V receptacle 0-20 working days after Jan 11 (peak 3), whatever anyone does;
- a backordered station part is noticed 2-10 working days after Jan 4 (peak 5) and its substitute then takes the
  row's lead; the safety contactors wait for Jan 29 unless swapped, and the power check's thermocouples for their
  maker's 4 weeks (Feb 4); the powder is found missing at the readiness check unless it is on the list;
- people: 16 person-hours a day (the repo's figure).
"""
import datetime as dt
import importlib.util
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sm", os.path.join(HERE, "schedule_model.py"))
sm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sm)
D = dt.date
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
SEED = 667
BASE_LEADS = {k: v["lead"] for k, v in sm.PURCHASES.items()}
BASE_HOURS = [s["hours"] for s in sm.STEPS]
BASE_PIECES = dict(sm.PIECES_DAYS)
BASE_FT1, BASE_T3, BASE_T3SHOP = sm.FT1_DAYS, sm.T3_DAYS, sm.T3_SHOP_DAYS
CARD_DAY = D(2026, 12, 29)
ASK_NOW, ASK_JAN4 = D(2026, 12, 30), D(2027, 1, 4)


def tri(lo, mode, hi, rng):
    return lo if hi <= lo else rng.triangular(lo, hi, mode)


def tri3(t, rng):
    lo, hi = t[0], t[-1]
    mode = t[1] if len(t) == 3 else (lo + hi) / 2
    return max(1, round(tri(lo, mode, hi, rng)))


def draw(rng, answer=(3, 8, 20), fac=(0, 3, 20)):
    """One sampled world: everything that is not an action."""
    w = {}
    w["leads"] = {k: tri3(v, rng) for k, v in BASE_LEADS.items()}
    w["hours"] = [tri(h[0], h[1], h[2], rng) for h in BASE_HOURS]
    w["pieces"] = {k: tri3(v, rng) for k, v in BASE_PIECES.items()}
    w["ft1"], w["t3"], w["t3shop"] = tri3(BASE_FT1, rng), tri3(BASE_T3, rng), tri3(BASE_T3SHOP, rng)
    w["board_lead"], w["board_bench"] = tri3((7, 9, 12), rng), tri3((1, 2, 4), rng)
    w["xometry_lead"] = tri3((5, 7, 10), rng)
    w["r_guide"] = round(tri(*answer, rng))
    w["r_power_extra"] = round(tri(0, 2, 10, rng))
    w["r_ehs"] = round(tri(*answer, rng))
    w["r_cyl"] = round(tri(2, 5, 15, rng))
    w["fac"] = round(tri(*fac, rng))
    w["notice"] = round(tri(2, 5, 10, rng))
    return w


def evaluate(w, a, board_fails=False, held=False):
    """Run the network in world w with the set of actions a (a set of names)."""
    for k, v in w["leads"].items():
        sm.PURCHASES[k]["lead"] = (v, v, v)
    for s, h in zip(sm.STEPS, w["hours"]):
        s["hours"] = (h, h, h)
    sm.PIECES_DAYS = {k: (v, v, v) for k, v in w["pieces"].items()}
    sm.FT1_DAYS, sm.T3_DAYS, sm.T3_SHOP_DAYS = (w["ft1"],) * 3, (w["t3"],) * 3, (w["t3shop"],) * 3
    ask = ASK_NOW if "ask" in a else ASK_JAN4
    guide = sm.add_wd(ask, w["r_guide"])
    gates = {"GATE-LSO-guide": guide, "GATE-LSO-power": sm.add_wd(guide, w["r_power_extra"]),
             "GATE-EHS": sm.add_wd(ask, w["r_ehs"]), "FAC-208V": sm.add_wd(D(2027, 1, 11), w["fac"])}
    kw = dict(case=1, gates=gates, cyl3_ok=sm.add_wd(ask, w["r_cyl"]),
              board_lead=(w["board_lead"],) * 3, board_bench=(w["board_bench"],) * 3,
              xometry_lead=(w["xometry_lead"],) * 3)
    card, late = {}, {}
    if "board" in a:
        kw["board_order"] = CARD_DAY
        card.update({k: CARD_DAY for k in ("l6", "l7")})
    if "stock" in a:
        card.update({k: CARD_DAY for k in ("stock", "flat", "8020", "c6b", "unistrut")})
    if "swap" not in a:
        late["h2b"] = D(2027, 1, 29)
        late["safety"] = sm.add_wd(sm.add_wd(D(2027, 1, 4), w["notice"]), w["leads"]["safety"])
        late["pwrchk"] = sm.PWR_TC_IN
    if "powder" not in a:
        kw["powder_missing"] = True
    if board_fails:
        kw["respin"] = dict(fix=3, held=held)
    r = sm.run(card=card, late=late, **kw)
    return r


def restore():
    for k, v in BASE_LEADS.items():
        sm.PURCHASES[k]["lead"] = v
    for s, h in zip(sm.STEPS, BASE_HOURS):
        s["hours"] = h
    sm.PIECES_DAYS = dict(BASE_PIECES)
    sm.FT1_DAYS, sm.T3_DAYS, sm.T3_SHOP_DAYS = BASE_FT1, BASE_T3, BASE_T3SHOP


ACTIONS = [
    ("board", "round 6, the head's supply and its cables on a card Dec 29"),
    ("swap", "in-stock substitutes for the station's parts, the contactors and the power check's thermocouples "
             "before the list is approved"),
    ("ask", "requests to the Laser Safety Officer, EHS and the industrial hygienist sent Dec 30, not Jan 4"),
    ("powder", "the powder on the list"),
    ("stock", "shop stock, flat pieces and the frame on a card Dec 29"),
]
ALL = {k for k, _ in ACTIONS}
REF = D(2026, 12, 28)
day = lambda d: sm.wd_between(REF, d)


def back(n):
    return sm.add_wd(REF, round(n))


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def study(title, board_fails=False, held=False, **dkw):
    rng = random.Random(SEED)
    worlds = [draw(rng, **dkw) for _ in range(N)]
    res = {}
    sets = {"none": set(), "all": set(ALL)}
    for k, _ in ACTIONS:
        sets["only " + k] = {k}
        sets["all but " + k] = ALL - {k}
    for name, a in sets.items():
        res[name] = [evaluate(w, a, board_fails, held) for w in worlds]
    restore()
    print(f"### {title}\n")
    print("| | first tracks: middle | 10th to 90th percentile | first tensile bars: middle | 10th to 90th |")
    print("|---|---|---|---|---|")
    for name, label in (("none", "no action before Jan 4"), ("all", "all five actions")):
        t = [day(r["tracks"]) for r in res[name]]
        b = [day(r["bars"]) for r in res[name]]
        print(f"| {label} | {sm.F(back(statistics.median(t)))} | {sm.F(back(pct(t, .1)))} to {sm.F(back(pct(t, .9)))} | "
              f"{sm.F(back(statistics.median(b)))} | {sm.F(back(pct(b, .1)))} to {sm.F(back(pct(b, .9)))} |")
    print("\n| action | working days of first tracks it saves, taken alone (mean; 10th to 90th) | saved when the "
          "other four are taken too (mean; 10th to 90th) | draws in which it moves first tracks at all |")
    print("|---|---|---|---|")
    out = []
    for k, label in ACTIONS:
        alone = [day(n["tracks"]) - day(o["tracks"]) for n, o in zip(res["none"], res["only " + k])]
        marg = [day(n["tracks"]) - day(o["tracks"]) for n, o in zip(res["all but " + k], res["all"])]
        share = sum(1 for x, y in zip(alone, marg) if x or y) / len(alone)
        out.append((statistics.mean(marg), k))
        print(f"| {label} | {statistics.mean(alone):.1f}; {pct(alone, .1)} to {pct(alone, .9)} | "
              f"{statistics.mean(marg):.1f}; {pct(marg, .1)} to {pct(marg, .9)} | {share:.0%} |")
    # what sets first tracks: the root of the chain in each draw
    def root(r):
        why = sm.critical_chain(r)[0][3]
        for key, label in (("FAC-208V", "Facilities' 208 V receptacle"), ("GATE-LSO", "the Laser Safety Officer"),
                           ("GATE-EHS", "EHS's powder review"), ("GATE-board", "the scan controller board"),
                           ("third cylinder", "the industrial hygienist's OK for the cylinder"),
                           ("shop pieces", "shop stock and the shop's pieces"), ("80/20", "the frame"),
                           ("Unistrut", "the frame"), ("workbench", "the frame"), ("bed heat", "the safety contactors"),
                           ("power check", "the power check's thermocouples"),
                           ("interlock station", "the interlock station's parts"), ("Xometry", "Xometry's five pieces"),
                           ("regulator", "the gas panel's regulator and flowmeter"), ("gas panel", "the gas panel's parts"),
                           ("argon", "the argon cylinder's delivery")):
            if key in why:
                return label
        return "other: " + why.split(":")[0][:40]
    print("\nWhat the chain to first tracks starts from (with no action the missing powder then adds its own "
          "days on top, in every draw):")
    print("\n| what sets first tracks | share of draws, no action | share of draws, all five actions |")
    print("|---|---|---|")
    tally = {}
    for name in ("none", "all"):
        for r in res[name]:
            tally.setdefault(root(r), {"none": 0, "all": 0})[name] += 1
    for label, c in sorted(tally.items(), key=lambda x: -(x[1]["all"] + x[1]["none"])):
        print(f"| {label} | {c['none'] / N:.0%} | {c['all'] / N:.0%} |")
    # the used parts' windows
    print("\n| used part's window | inside it with no action | inside it with all five |")
    print("|---|---|---|")
    for label, closes, step in (("scan head driven on the bench by Jan 21 (the list's date)", D(2027, 1, 21), "head_bench"),
                                ("scan head driven on the bench by Jan 27 (from a Dec 28 delivery)", D(2027, 1, 27), "head_bench"),
                                ("f-theta lens: field checked in the frame by Jan 22", D(2027, 1, 22), "S1c"),
                                ("laser powered up by Jan 27", D(2027, 1, 27), "laser_boot"),
                                ("laser at full power by Jan 27", D(2027, 1, 27), "S2b"),
                                ("trace O2 analyzer read on argon in the box by Jan 27", D(2027, 1, 27), "o2_on_argon")):
        a = sum(1 for r in res["none"] if r["tests"][step] <= closes) / N
        b = sum(1 for r in res["all"] if r["tests"][step] <= closes) / N
        print(f"| {label} | {a:.0%} | {b:.0%} |")
    print()
    return res


print("## The schedule under uncertainty (schedule_mc.py)\n")
print(f"{N} draws each; seed {SEED}. Every row compares the same draws with an action on and off. The spreads come "
      f"from assumptions stated at the top of the script, not from data: read them as 'which action matters most', "
      f"not as forecasts.\n")
study("A. The board passes its bench list")
study("B. The board fails its bench list once and is re-ordered three working days later", board_fails=True)
study("C. The board fails once and the re-spin needs a part on pre-order (not taken in around the factory's new-year holiday)", board_fails=True, held=True)
study("D. As A, with offices answering faster: 2 to 10 working days, peak 5", answer=(2, 5, 10))
study("E. As A, with offices answering slower: 5 to 25 working days, peak 12", answer=(5, 12, 25))
