"""The decision video's data-driven slides: chart arguments, tables and the sentences that state their numbers.

Everything here reads facts.py (data/*.csv, the simulation run's configurations.csv) and configs.py, so the slide,
the chart and the narration change together when a CSV changes.
"""
from __future__ import annotations

import datetime as dt
import json
import re

import configs as CF
import facts as FA
import methods as MT
from facts import (D, F, L, M, R, SC, date_s, num, r500, say_date, say_k, say_range, say_usd, usd, usd_range, wk)

PENDING: list[str] = []            # slides still waiting for an input (none may remain in the final render)
RECO = CF.PLAN                     # v3: the plan since Dec 12, D (highlighted in the charts and tables)
LEAN = FA.FT / "lean" / "out" / "summary.json"


def pending(id, chapter, title, narration, what):
    PENDING.append(f"{id}: {what}")
    return dict(id=id, chapter=chapter, title=title, kind="hero",
                spec=dict(kicker="Pending", big=title, small=what, big_px=64), narration=narration)


def days(d: dt.date) -> float:
    return (d - FA.ORDER_DAY).days


# ------------------------------------------------------------------------------------------------ the answer
def answer_tiles():
    return dict(tiles=[
        dict(label="Machine", value="FT-0, then FT-1", note="the Ø40 bed first; the three-bar bed after its gas check"),
        dict(label="Laser: the plan since Dec 12", value="300 W on 120 V", highlight=True,
             note="IPG's air-cooled YLR-300-AC: no chiller, no two-pole circuit"),
        dict(label="Made parts", value="flat, cut at rush", note="the BYU shop machines the rest"),
    ], foot="The laser's delivery then sets the date. The video shows the evidence, what each chart rests on, and "
            "when another choice would be faster.")


def answer_narration():
    return ("The short answer, as of December 12: build FT-0 and grow it into FT-1, on 120 volts, with IPG's "
            "air-cooled 300 watt laser. Have the flat parts cut at rush speed. The laser's delivery then sets the "
            "date, so the video also shows when another choice would be faster. Here is the evidence.")


# ------------------------------------------------------------------------------------------------ machines
MACHINES = [("FT-0", "ft0", "FT-0"), ("FT-1-d40", "ft1", "FT-1, Ø40 bed"), ("FT-1T3", "t3", "FT-1T3, three-bar bed"),
            ("FT-1V", "ft1v", "FT-1V, vacuum cube"), ("PR266", "pr266", "PR 266, full machine")]


def machine_cost_title():
    a, b = F("t3.cost")
    return (f"FT-1T3, FT-1 with the three-bar bed, costs {usd_range(a, b)} with shop time; PR 266's full machine "
            f"starts at {usd(F('pr266.cost')[0])}")


def machine_cost_args():
    rows = []
    for mid, key, label in MACHINES:
        lo, hi = F(f"{key}.cost")
        rows.append(dict(label=label, low=lo, high=hi, emph=(key == "t3"), text=usd_range(lo, hi)))
    return dict(rows=rows, xlim=(0, 345000), ticks=[0, 100000, 200000, 300000],
                tick_labels=["$0", "$100,000", "$200,000", "$300,000"], left="auto")


def machine_cost_spec():
    return dict(fn="range_bars", args=machine_cost_args(), panel=MT.panel("machine-cost", 0),
                ref=MT.ref("machine-cost"))


def machine_cost_beats():
    return [dict(panel=MT.panel("machine-cost", k)) for k in range(1, MT.nbeats("machine-cost"))]


def machine_cost_narration():
    return [f"What does each stage cost? The script that sums the parts list adds each bought part, from low to "
            "high, the stock, and the shop's time at 65 dollars an hour, from the low to the expected hours on pull "
            "request 266's allowances. Every stage carries the used 400 watt laser and its chiller. A few prices, "
            "like the chiller's, are guesses, and assembly labor and tax are left out here; the configurations "
            "chapter adds them.",
            f"With parts, stock and shop time, FT-0 is {say_k(*F('ft0.cost'))}, FT-1T3, with the three-bar bed, "
            f"{say_k(*F('t3.cost'))}, and FT-1V in the vacuum cube {say_k(*F('ft1v.cost'))}. The full machine "
            f"from pull request 266 starts at {say_usd(F('pr266.cost')[0])}."]


def machine_weeks_title():
    return "Only FT-0 can show a result near the 3-week mark; FT-1's first coupons take 4 to 11 weeks"


def machine_weeks_args():
    what = {"ft0": "first tracks", "ft1": "first coupons", "t3": "first bars", "ft1v": "first coupons",
            "pr266": "first prints"}
    rows = []
    for mid, key, label in MACHINES:
        lo, hi = F(f"{key}.weeks")
        rows.append(dict(label=label, low=lo, high=hi, emph=(key in ("ft1", "t3")),
                         text=f"{lo:g}–{hi:g} wk: {what[key]}"))
    return dict(rows=rows, xlabel="Weeks from the order", xlim=(0, 22), ticks=[0, 3, 6, 9, 12, 15],
                tick_labels=["0", "3", "6", "9", "12", "15"], marks=[(3, "3 weeks")], left=0.27,
                note="Fast track: one machinist's time, approvals taken as 1 to 3 weeks. "
                     "PR 266: from its design freeze.")


def machine_weeks_narration():
    a, b = F("ft0.weeks")
    c, d = F("ft1.weeks")
    return (f"With one machinist, FT-0 lays its first tracks {a:g} to {b:.0f} weeks after the order, and FT-1 "
            f"makes its first coupons at {c:g} to {d:.0f} weeks. The cube adds one to three weeks. Flat parts and a "
            "second person shorten this, as the schedule chapter shows.")


def machine_table():
    o2 = f"{F('o2.box')[0]}–{F('o2.box')[1]:,} ppm"
    return dict(cols=["Bed", "One build makes", "Oxygen"], label_w=360, row_h=120, rows=[
        dict(label="FT-0", cells=["Ø40 plate, hand-spread", "tracks and pads", o2]),
        dict(label="FT-1, Ø40 bed", cells=["Ø40 plate", "5 small cubes, to 15 mm", o2]),
        dict(label="FT-1, three-bar bed", cells=["112 × 51 mm plate", "3 tensile bars", o2]),
        dict(label="FT-1V, vacuum cube", cells=["Ø40 plate", "5 small cubes, to 15 mm",
                                                (f"under {F('o2.cube')} ppm", "good")]),
        dict(label="PR 266, full machine", cells=["5 swappable modules", "by module, to 110 mm",
                                                  (f"under {F('o2.pr266')} ppm", "good")]),
    ])


# ------------------------------------------------------------------------------------------------ process
def process_slides():
    try:
        import figs_process
        return figs_process.slides()
    except ImportError:
        return [pending("window-al", "laser", "The process window for AlSi10Mg at each laser power",
                        "The process window shows which powers can melt the aluminum alloy fully without "
                        "keyholing, and how fast each laser can scan.", "waits for the simulation run"),
                pending("buildrate", "laser", "The build rate for each laser power",
                        "More power lets the laser scan faster, but on this small bed the plate's heat sets the "
                        "build time.", "waits for the simulation run")]


def sim_slides():
    try:
        import figs_sims
        return figs_sims.slides()
    except ImportError:
        return [pending("sims", "sims", "What the simulations show",
                        "The simulation run checked each configuration with open-source tools.",
                        "waits for the simulation run")]


# ------------------------------------------------------------------------------------------------ power
AMP_ROWS = [("L1b", "200 W backup"), ("L1v1", "300 W, air-cooled"), ("L1v6", "400 W module, 48 V supply"),
            ("L1v5", "500 W, air-cooled")]
LIMIT_A = 16.0                     # 80 % of a 20 A breaker: the continuous load a 20 A circuit carries


def amps_title():
    return "On 120 V, lasers up to 400 W fit a 20 A circuit of their own; a 500 W laser does not"


def amps_args():
    rows = []
    for lid, label in AMP_ROWS:
        a = num(L[lid]["amps_at_120V"])
        rows.append(dict(label=label, value=a, emph=(a <= LIMIT_A and lid == "L1v1"), text=f"{a:g} A"))
    return dict(rows=rows, xlabel="Current at 120 V, full power (A)", xlim=(0, 24),
                marks=[(LIMIT_A, "16 A: a 20 A circuit, continuous")], left=0.33,
                note="The planned 400 W laser's label reads 200–240 V: it has no 120 V option.")


def amps_narration():
    a = {lid: num(L[lid]["amps_at_120V"]) for lid, _ in AMP_ROWS}
    return (f"At 120 volts, the 200 watt laser draws about {a['L1b']:.0f} amps and the 300 watt about "
            f"{a['L1v1']:.0f}, so each fits a 20 amp circuit of its own. A 500 watt laser needs a 30 amp circuit.")


def circuits(lid):
    """Circuits the room provides for FT-1 with this laser (the simulation run's power table)."""
    return int(num(SC[lid]["power_circuits_total"]))


def cooling_title():
    return (f"The plan's 300 W laser needs {circuits('L1v1')} ordinary circuits and no chiller; the used 400 W needs "
            f"{circuits('L1')} and most likely a chiller")


def cooling_table():
    def row(label, lid, supply, circuit, cooling):
        n = circuits(lid)
        return dict(label=label, cells=[supply, circuit, cooling, (str(n), "good" if n == 2 else "warn")])
    return dict(cols=["Supply", "Laser's circuit", "Cooling", "Circuits in all"], label_w=440, row_h=104,
                highlight_row=0, rows=[
        row("The plan: 300 W", "L1v1", "100–240 V", ("120 V, 20 A", "good"), ("air", "good")),
        row("Used 400 W", "L1", "200–240 V", ("new 208/240 V", "warn"), ("water, likely", "warn")),
        row("200 W backup", "L1b", "230 V *", ("208/240 V *", "warn"), ("water", "warn")),
        row("Used 500 W, air-cooled", "L1c", "sources differ", ("new 208/240 V", "warn"), ("air", "good")),
        row("New PRC 500 W", "L1p1", "220 V", ("new 208/240 V", "warn"), ("water", "warn")),
    ], foot="* its type plate, in the listing's photos (IPG's older sheet gives the model 110–230 V); 120 V only "
            "if IPG confirms it. Circuits in all: the laser's own, "
            f"the machine's 120 V outlet, and one for a chiller ({usd_range(*F('chiller.price'))}, an estimate).",
        ref="hand calculation from rated inputs · analysis/out/configurations/README.md §6 (power/)")


def cooling_narration():
    return ("So the circuit and the cooling come with the laser. These counts are sums of rated inputs, not a "
            "simulation. The plan's air-cooled 300 watt laser draws 8.8 amps at 120 volts: it needs a 20 amp circuit "
            "of its own, one of the room's six if Facilities frees it or a new single-pole circuit, plus the "
            "machine's outlet, and no chiller. The used 400 watt laser needs three: the two-pole one, the machine's "
            "outlet, and one for the chiller it most likely needs. The 200 watt backup's nameplate reads 230 "
            "volts, so it needs the two-pole circuit too, unless IPG confirms it runs on 120 volts, and its "
            "chassis is water-cooled.")


# ------------------------------------------------------------------------------------------------ made parts
def hours_title():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    return f"Flat parts cut the shop time to first coupons from {me:.0f} to {fe:.0f} hours"


def stay_machined_share():
    """(hours, of hours, pieces) from the flat study's README: what is left in the shop with the flat parts."""
    t = (FA.FT / "flat" / "README.md").read_text()
    m = re.search(r"(\d+) of the (\d+) h, is the (\d+) pieces up to FT-1 that\s+stay\s+machined", t)
    assert m, "flat/README.md no longer states the share of hours that stays machined"
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def hours_args():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    (_, te, _), (_, tm, _) = CF.flat_hours_t3()
    kept_h, kept_of, kept_n = stay_machined_share()
    assert kept_of == round(fe), (kept_of, fe)
    return dict(rows=[
        dict(label="Machined in the shop", sub="to FT-1's first coupons", value=me, text=f"{me:.0f} h"),
        dict(label="Flat parts", sub="to FT-1's first coupons", value=fe, emph=True, text=f"{fe:.0f} h"),
        dict(label="Machined in the shop", sub="FT-1T3, three-bar bed", value=tm, text=f"{tm:.0f} h"),
        dict(label="Flat parts", sub="FT-1T3, three-bar bed", value=te, emph=True, text=f"{te:.0f} h"),
    ], xlim=(0, 300), ticks=[0, 100, 200, 300], xlabel="Shop hours, expected estimate", pitch=150,
        top=0.92)


def hours_spec():
    (_, fe, _), _ = CF.flat_hours_fc()
    kept_h, kept_of, kept_n = stay_machined_share()
    beats = [dict(head="How it is computed", items=[
        MT.item("Hours", "each made piece's shop hours on PR 266's allowances: low, expected and high", est=True),
        MT.item("Flat", "25 pieces move to laser-cut plate, cut, tapped and bent by a vendor"),
        MT.item("Still machined", f"{kept_h} of the {fe:.0f} h: the {kept_n} pieces with bores and turned "
                                  "parts"),
        MT.item("Bars", "shop hours at the expected estimate; blue: with the flat parts")])]
    return dict(fn="bars_above", args=hours_args(), panel=beats[0], ref=MT.ref("hours"))


def hours_narration():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    (_, te, _), (_, tm, _) = CF.flat_hours_t3()
    return (f"Each made piece's shop time comes from pull request 266's machining allowances, an estimate. At the "
            f"expected estimate, the shop time to FT-1's first coupons falls from {me:.0f} hours to {fe:.0f} with "
            f"the flat parts, and for FT-1T3 from {tm:.0f} to {te:.0f}.")


def quotes_narration():
    return ["The pieces were priced online, from the models. OSH Cut cuts FT-1's flat set for about "
            f"{say_usd(F('oshcut.rush'))} at its two-day rush.",
            f"SendCutSend machines nine of the remaining shapes for about {say_usd(F('scs.cnc'))}.",
            f"JLCCNC, in China, quotes 19 machined pieces for about {say_range(F('jlc.low'), F('jlc.high'))} with "
            "shipping, from its slowest build to its fastest. And Xometry priced "
            f"{F('xom.pieces')} of the {F('xom.pieces') + F('xom.not_priced')} machined pieces."]


def routes_title():
    return ("Rush flat parts arrive in 3 days: first coupons on "
            f"{date_s(D(R['b']['first_coupons_two_people']))} with the used 400 W; the cheapest set moves them "
            "two weeks")


def routes_table():
    a, b, c, d, e = (R[k] for k in "abcde")
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    it = F("xom.in_time")
    return dict(cols=["Outside price", "Parts in hand", "Shop hours", "First coupons"], label_w=500, row_h=100,
                highlight_row=1, rows=[
        dict(label="Machined at BYU", cells=[usd(num(a["price_total"])) + " (stock)", date_s(D(a["in_hand_date"])),
                                             f"{me:.0f} h", date_s(D(a["first_coupons_two_people"]))]),
        dict(label="Flat, OSH Cut rush", cells=[usd(num(b["price_total"])), date_s(D(b["in_hand_date"])),
                                                f"{fe:.0f} h", date_s(D(b["first_coupons_two_people"]))]),
        dict(label="+ SendCutSend CNC", cells=[usd(num(c["price_total"])), date_s(D(c["in_hand_date"])),
                                               f"under {fe:.0f} h", date_s(D(c["first_coupons_two_people"]))]),
        dict(label="Cheapest: SCS + JLCCNC", cells=[usd(num(d["price_total"])), date_s(D(d["in_hand_date"])),
                                                    "not computed",
                                                    "about " + date_s(D(d["first_coupons_two_people"]))]),
        dict(label=f"Xometry, all {F('xom.pieces')}", cells=[
            usd_range(F("xom.least"), F("xom.fastest")),
            f"{date_s(D(e['in_hand_date']))}–{date_s(F('xom.in_hand_least'))}",
            f"about {num(e['shop_hours_expected']):.0f} h",
            f"{date_s(D(e['first_coupons_two_people']))}–{date_s(D(e['first_coupons_two_people_least_expensive']))}"]),
    ], foot="Ordered Mon Dec 14; two people; FT-1 with the used 400 W. First coupons at the early end; at the late "
            f"end every route gives {date_s(D(b['first_coupons_two_people_late']))} (approvals: estimates). Shop "
            "hours: expected (estimate). Xometry: every stage's pieces, as quoted Dec 11; only pieces that arrive in "
            f"time: {usd(it['usd'])}, {usd(it['shop_usd'])} of it shop time ({it['xometry']} at Xometry, "
            f"{it['sendcutsend']} at SendCutSend, {it['made']} made).",
        ref="flat/README.md §Quotes and §The 3-week schedule · fab/out/xometry/totals.json in_time")


def routes_narration():
    a, b, e = (R[k] for k in "abe")
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    it = F("xom.in_time")
    h_all, h_mix = F("xom.hours")
    assert 0.45 < h_mix / h_all < 0.55, (h_all, h_mix)        # "halves the shop hours"
    return (f"Machining everything at BYU costs only stock, but takes {me:.0f} shop hours, and gives first "
            f"coupons on {say_date(D(a['first_coupons_two_people']))}. The flat sets at rush speed cost about "
            f"{say_usd(num(b['price_total']))} and give {say_date(D(b['first_coupons_two_people']))}. Xometry's "
            f"fastest parts arrive {say_date(D(e['in_hand_date']))}, too late for the first three stages. But "
            "buying each later piece where it arrives in time brings all the machined pieces to about "
            f"{say_usd(it['usd'])}, about {say_usd(it['shop_usd'])} of it shop time for the {it['made']} still made, "
            f"against {say_usd(F('xom.in_house'))} in the shop, and halves the shop hours. These are early dates: at "
            f"the late end, every route gives {say_date(D(b['first_coupons_two_people_late']))}.")


def cards_tiles():
    t3 = M["FT-1T3"]
    return dict(tiles=[
        dict(label="One purchase", value=usd(F("card.purchase")),
             note="the flat sets, the used 400 W and the 200 W backup each fit"),
        dict(label="One card, one month", value=usd(F("card.month")),
             note=f"FT-1T3's card orders reach {usd(num(t3['card_orders_high']))}: "
                  f"{num(t3['cards_needed_at_10k_a_month']):.0f} cards"),
        dict(label="Purchase order", value="3 orders", highlight=True,
             note="the two stages, the vacuum cube, the plan's used 300 W at $4,500"),
    ], foot="A purchase order waits 10 to 14 working days before the vendor ships.",
        ref="BYU card limits (PR 294) · fast_track.py (card orders by stage)")


def cards_narration():
    t3 = M["FT-1T3"]
    return (f"The purchasing card allows {say_usd(F('card.purchase'))} a purchase and "
            f"{say_usd(F('card.month'))} a month. The flat sets, the used 400 watt laser and the 200 watt backup "
            "each fit one purchase. FT-1 with the three-bar bed, FT-1T3, has card orders of up to "
            f"{say_usd(num(t3['card_orders_high']))}: {num(t3['cards_needed_at_10k_a_month']):.0f} cards in one "
            "month. The stages, the vacuum cube, and the plan's used 300 watt laser, at about 4,500 dollars with "
            "shipping, need a purchase order: two to three weeks more.")


# ------------------------------------------------------------------------------------------------ schedule
GANTT_ROWS = [  # (task in schedule_flat.json, label on the chart)
    ("flat parts in hand (OSH Cut)", "Flat parts in hand"),
    ("used optics chain arrives", "Laser and optics arrive"),
    ("208/240 V circuit for the laser", "208/240 V circuit"),
    ("LSO registration and SOP", "Laser registration"),
    ("EHS review (Al powder)", "Powder review"),
    ("S1 guide-laser and scanner checks", "S1: scanner checks"),
    ("S2 FULL POWER INTO THE DUMP", "S2: full power"),
    ("FT-0 FIRST TRACKS", "FT-0: first tracks"),
    ("FT-1 powder layers: dose, spread, pads", "FT-1: powder layers"),
    ("FT-1 FIRST COUPONS", "FT-1: first coupons"),
]


def flat_schedule():
    return json.loads((FA.FT / "flat" / "out" / "schedule_flat.json").read_text())


def wd_date(n: float) -> float:
    """Calendar days from the order for the end of working day n (n = 1: the end of the order day)."""
    whole = int(n)
    d = CF.add_wd(FA.ORDER_DAY, whole) if whole > 0 else FA.ORDER_DAY
    return days(d) + (n - whole)


def gantt_title():
    return ("The schedule for B (FT-1, used 400 W, flat parts at rush): approvals and commissioning set the "
            "date")


def gantt_args():
    j = flat_schedule()
    by = {t["task"]: t for t in j["tasks"]}
    tasks = []
    for name, label in GANTT_ROWS:
        t = by[name]
        end = days(D(t["finish_date"])) + 1
        late = days(D(t["finish_date_late"])) + 1
        start = wd_date(t["start"])
        e_, l_ = D(t["finish_date"]), D(t["finish_date_late"])
        tasks.append(dict(label=label, start=min(start, end - 0.6), end=end, late_end=late, critical=t["critical"],
                          milestone=False,
                          text=(date_s(e_) if e_ == l_ else f"{date_s(e_)}–{date_s(l_)}") if t["critical"] else None))
    shade = [(days(dt.date(2026, 12, 24)), days(dt.date(2026, 12, 28)), "BYU closed"),
             (days(dt.date(2026, 12, 31)), days(dt.date(2027, 1, 4)), "BYU closed"),
             (days(dt.date(2027, 1, 18)), days(dt.date(2027, 1, 19)), "BYU closed")]   # MLK Day, assumed (flat/README)
    return dict(tasks=tasks, ticks=[0, 14, 28, 42], tick_labels=["Dec 14", "Dec 28", "Jan 11", "Jan 25"],
                xlim=(-0.5, 66), marks=[(21, "3 weeks")], shade=shade, left="auto", legend=None)


def gantt_spec():
    return dict(fn="gantt", args=gantt_args(), panel=MT.panel("gantt", 0), ref=MT.ref("gantt"))


def gantt_beats():
    return [dict(panel=MT.panel("gantt", k)) for k in range(1, MT.nbeats("gantt"))]


def gantt_narration():
    j = flat_schedule()
    by = {t["task"]: t for t in j["tasks"]}
    ft0 = D(by["FT-0 FIRST TRACKS"]["finish_date"])
    fc = D(by["FT-1 FIRST COUPONS"]["finish_date"])
    late = D(by["FT-1 FIRST COUPONS"]["finish_date_late"])
    return ["The schedule comes from the flat study's critical-path script, run over BYU's working days: BYU is "
            "closed December 24 and 25, and December 31 and January 1, and January 18, Martin Luther King Day, is "
            "assumed closed too. It's worked out for configuration B: FT-1 with the used 400 "
            "watt laser and flat parts at rush, ordered on Monday, December 14, with two people. The approvals are "
            "assumed to take one to three weeks, and each commissioning step one to five days.",
            "The parts and the used optics arrive in the first week. The critical path, in blue, runs from the "
            "laser registration through the scanner checks and full power, to FT-0's first tracks on "
            f"{say_date(ft0)} and FT-1's first coupons on {say_date(fc)}. The thin gray lines show the late end, "
            f"with every order, approval and step at the long end of its range: first coupons on {say_date(late)}. "
            "The plan's laser starts the same path later, when it arrives."]


def fc_title():
    return (f"FT-1's first coupons with B's used 400 W: {date_s(F('fc.flat2'))} with flat parts and two people, "
            f"{date_s(F('fc.mach1'))} machined by one person")


def fc_args():
    j = flat_schedule()
    runs = {(r["case"], r["people"]): r for r in j["first_coupons_dates_by_run"]}
    rows = []
    for label, sub, kind, people, emph in (("Flat parts", "two people: B", "flat", 2, True),
                                           ("Flat parts", "one person", "flat", 1, False),
                                           ("Machined", "two people: A", "machined", 2, False),
                                           ("Machined", "one person", "machined", 1, False)):
        e = D(runs[("exp", people)][kind][0])
        h = D(runs[("high", people)][kind][0])
        rows.append(dict(label=label, sub=sub, low=days(e), high=max(days(h), days(e) + 0.8), emph=emph,
                         text=date_s(e) if h == e else f"{date_s(e)} to {date_s(h)}"))
    return dict(rows=rows, xlim=(0, 72), ticks=[0, 14, 28, 42, 56],
                tick_labels=["Dec 14", "Dec 28", "Jan 11", "Jan 25", "Feb 8"], marks=[(21, "3 weeks")], pitch=150,
                top=0.88)


def fc_spec():
    return dict(fn="ranges_above", args=fc_args(), panel=MT.panel("first-coupons", 0), ref=MT.ref("first-coupons"))


def fc_beats():
    return [dict(panel=MT.panel("first-coupons", k)) for k in range(1, MT.nbeats("first-coupons"))]


def fc_narration():
    return ["The same script, run for each parts route and crew size, from the expected shop hours to the high "
            "estimate, with the approvals at their early end.",
            f"Flat parts with two people, configuration B, give {say_date(F('fc.flat2'))}, and with one person "
            f"{say_date(F('fc.flat1'))}. Machined, as in configuration A, FT-1 with every piece made at BYU, two "
            "people reach "
            f"{say_date(F('fc.mach2'))}, and one person {say_date(F('fc.mach1'))}."]


# ------------------------------------------------------------------------------------------------ risks
def risk_table():
    return dict(cols=["What it can move", "The early check"], label_w=520, row_h=140, px=35, rows=[
        dict(label="The plan's 300 W laser", cells=["the date: new by quote, used as-is",
                                                    "ask IPG for a quote on Monday"]),
        dict(label="Approvals (LSO, EHS)", cells=["first coupons: 1 to 3 weeks assumed", "file both requests on day 0"]),
        dict(label="The laser's 120 V circuit", cells=["S1: 3 to 15 working days (estimate)",
                                                       "ask Facilities on day 0"]),
        dict(label="A new PRC laser", cells=["most by quote: price, duty, lead time", "ask the makers for quotes"]),
    ], ref="sourcing/2026-12-11-120v-lasers.md sections 6 and 8 · fast_track.py (approval durations, estimates)")


def risk_narration():
    return ("Four more risks can move the date. The plan's laser has no quote yet, and the one used unit is sold as "
            "is: IPG's answer settles it. The laser registration and the powder review have no published "
            "turnaround, so both go in on day zero. The laser needs a 120 volt circuit of its own, so ask Facilities "
            "on day zero too. And most of the new PRC lasers are sold by quote, with no price or lead time yet.")


def open_slide():
    """What the simulations leave open (the risk chapter's first slide), or nothing before the final run is in."""
    try:
        import figs_sims
    except ImportError:
        return None
    return dict(id="risks-open", chapter="risk",
                title="The simulations leave four things open: FT-1's frame and Ø40 hopper, FT-1T3's gas and "
                      "FT-1V's window",
                kind="table", spec=figs_sims.open_table(), narration=figs_sims.open_narration())


# ------------------------------------------------------------------------------------------------ decide
def lean_allin():
    """The lean FT-1's all-in cost (lean/out/summary.json, variant 1: every made part from outside vendors)."""
    j = json.loads(LEAN.read_text())
    v = j["variant1"]
    lines = {name: (lo, ex, hi) for name, lo, ex, hi in v["lines"]}

    def ex(*keys):
        return sum(lines[k][1] for k in lines if any(k.startswith(s) for s in keys))
    basis = ex("Bought parts", "Freight inside", "Made parts")
    rows = [("On the video's basis", "bought and made parts, freight", basis, False),
            ("Assembly labor", f"{v['labor_hours'][1]:.0f} h at a ${j['labor_rate']:.0f}/h placeholder",
             ex("Assembly"), True),
            ("Contingency", f"{100 * j['contingency']:.0f} %", ex("Contingency"), False),
            ("Sales tax", f"{100 * j['tax']:.2f} %, Provo", ex("Sales tax"), False),
            ("Argon, powder, filament, consumables", "", ex("Argon", "AlSi10Mg", "Powder", "Filament",
                                                            "Consumables"), False),
            ("Shipping the listings leave out", "an allowance", ex("Shipping"), True)]
    total = v["total"]
    assert abs(sum(r[2] for r in rows) - total[1]) < 1.0, (sum(r[2] for r in rows), total)
    return dict(rows=rows, total=total, fc=(D(v["fc"][0]), D(v["fc"][1])), hours=v["labor_hours"][1])


def decide_slides():
    """v3 (PR 414): D is the plan (the 300 W YLR-300-AC on 120 V); every configuration is named with its machine,
    laser and parts route; each chart has its method panel and source line."""
    cs = CF.build()
    by = {c["id"]: c for c in cs}
    S = []

    def add(id, title, kind, spec, narration, beats=None):
        S.append(dict(id=id, chapter="decide", title=title, kind=kind, spec=spec, narration=narration,
                      **({"beats": beats} if beats else {})))

    # ---- the six configurations
    how = {"A": "the execution plan as written", "B": "A, with flat parts at rush", "C": "B, with the used 200 W",
           "D": "B, with IPG's 300 W: the plan", "E": "B, with a new 500 W", "F": "A, in the vacuum cube"}
    laser = {"A": "used IPG, 400 W", "B": "used IPG, 400 W", "C": "used IPG, 200 W", "D": "IPG YLR-300-AC",
             "E": "PRC-made, new", "F": "used IPG, 400 W"}
    supply = {"A": "208/240 V, chiller", "B": "208/240 V, chiller", "C": "208/240 V, chiller", "D": "120 V, air-cooled",
              "E": "220 V, chiller", "F": "208/240 V, chiller"}
    add("configs", "Six configurations, each an FT-1 or FT-1V with its laser and its parts route; D is the plan",
        "table",
        dict(cols=["Laser", "Supply, cooling", "Made parts"], label_w=700, row_h=104, head_h=96, px=35,
             highlight_row=[c["id"] for c in cs].index(RECO), rows=[
                 dict(id=c["id"], label=c["label"], sub=how[c["id"]],
                      cells=[laser[c["id"]], supply[c["id"]],
                             {"a": "machined at BYU", "b": "flat, at rush"}[c["route"]]]) for c in cs],
             ref="configs.py · video/decision/out/configurations.md (every column, with its source)"),
        ["Six configurations cover the real choices, each a machine, a laser and a way to make the parts. A is the "
         "execution plan as written: FT-1 with the used 400 watt laser, every piece machined at BYU. B is FT-1 with "
         "the same laser and flat parts cut at rush.",
         "C is FT-1 with the 200 watt backup laser, whose nameplate reads 230 volts. D, the plan, is FT-1 with "
         "IPG's air-cooled 300 watt laser on 120 volts; both use flat parts. E is FT-1 with a new 500 watt laser "
         "from a PRC maker. And F is "
         "FT-1V, the vacuum cube, with the used 400 watt laser and machined parts."])

    # ---- cost, split
    rows = []
    for c in cs:
        if c["total"] is None:
            rows.append(dict(label=c["label"], sub=c["sub"], parts=[c["rest"][0] - c["made"][0] - c["shop"][0],
                                                                    c["made"][0], c["shop"][0]],
                             high=c["rest"][1], text=usd_range(*c["rest"]) + " + laser", emph=c["id"] == RECO))
        else:
            rows.append(dict(label=c["label"], sub=c["sub"], parts=[c["bought"][0], c["made"][0], c["shop"][0]],
                             high=c["total"][1], text=usd_range(*c["total"]), emph=c["id"] == RECO))
    b, d = by["B"], by[RECO]
    f_more = tuple(sorted(r500(by["F"]["total"][i]) - r500(by["A"]["total"][i]) for i in (0, 1)))
    lo3 = min(r500(by[k]["total"][0]) for k in "BCD")
    hi3 = max(r500(by[k]["total"][1]) for k in "BCD")
    add("config-cost", f"B, C and D, the plan, cost about the same, {usd(lo3)} to {usd(hi3)}; F, the vacuum cube, "
                       f"costs {usd(f_more[0])} to {usd(f_more[1])} more than A", "chart",
        dict(fn="stacked_above", args=dict(rows=rows, series=["bought parts", "made parts", "shop time"],
                                           xlim=(0, 104000), ticks=[0, 20000, 40000, 60000],
                                           tick_labels=["$0", "$20,000", "$40,000", "$60,000"], pitch=100,
                                           top=0.86),
             panel=MT.panel("config-cost", 0), ref=MT.ref("config-cost")),
        ["Cost first. The configurations script adds the bought parts, the made parts and the shop's time at 65 "
         "dollars an hour, from the low to the expected hours. Swapping the laser takes out the 400 watt and its chiller, and puts in "
         "the other laser with its freight. The chiller's price is an estimate.",
         "The colors split the low estimate by kind, and the gray runs to the high estimate. B, C and D, the plan, "
         f"all come to about {say_range(lo3, hi3)}: the laser swaps nearly cancel. A's range is wider, because more "
         "of its cost is shop time. E adds its laser's unknown price. And F, the vacuum cube, costs "
         f"{say_usd(f_more[0])} to {say_usd(f_more[1])} more than A, whose machined parts it shares. D's price is "
         "the one used unit's."],
        beats=[dict(panel=MT.panel("config-cost", k)) for k in range(1, MT.nbeats("config-cost"))])

    # ---- all-in (lean FT-1, merged after version 2)
    L = lean_allin()
    lo_t, ex_t, hi_t = L["total"]
    rows = [dict(label=name, sub=sub, value=v, text=usd(v), emph=(k == 0), est=est)
            for k, (name, sub, v, est) in enumerate(L["rows"])]
    add("allin", f"All-in, a lean FT-1 comes to about {usd(r500(ex_t))}: labor, contingency, tax and supplies add "
                 f"about {usd(r500(ex_t - L['rows'][0][2]))} to the parts", "chart",
        dict(fn="bars_above", args=dict(rows=rows, xlim=(0, 44000), ticks=[0, 10000, 20000, 30000, 40000],
                                        tick_labels=["$0", "$10,000", "$20,000", "$30,000", "$40,000"],
                                        xlabel="Dollars, expected", pitch=104, top=0.93),
             panel=dict(head="How it is computed", items=[
                 MT.item("Tool", "lean/lean_cost.py, on parts.csv, the quote files and price reads of Dec 12"),
                 MT.item("Build", "the cheapest FT-1 to first coupons: the Ø40 bed only, no monitoring, every "
                                  "made part from outside vendors, the used 400 W laser and its chiller"),
                 MT.item("Total", f"{usd(r500(lo_t))} to {usd(r500(hi_t))}, low to high")]),
             ref="lean/lean_cost.py · lean/out/summary.json (variant 1) · lean/README.md §The answer"),
        [f"The costs so far count parts and shop time only. Costed in full after version 2 of this video, the "
         f"lean FT-1 comes to about {say_usd(r500(ex_t))} all-in at expected prices, from "
         f"{say_usd(r500(lo_t))} to {say_usd(r500(hi_t))}.",
         f"On the basis of the other charts, it's about {say_usd(r500(L['rows'][0][2]))}, with no three-bar bed "
         "and no monitoring. Assembly and "
         f"commissioning add about {L['hours']:.0f} hours of labor, priced at a placeholder rate; then come a 10 "
         "percent contingency, Provo's sales tax, the argon, powder and consumables, and shipping the listings "
         "leave out. The plan's used 300 watt laser costs more than the 400, but needs no chiller, so the total "
         "stays about the same."],
        beats=[dict(panel=dict(head="How to read it", items=[
            MT.item("Bars", "expected dollars, rounded to $500"),
            MT.item("Blue", "what the other cost charts count: bought and made parts, with freight"),
            MT.item("Gray", f"what a full costing adds; labor at a $30/h placeholder", est=True),
            MT.item("The plan", "its used 300 W costs $1,500 to $2,000 more than the 400 W, but saves the "
                                "lean build's $1,500 chiller: about the same")]))])

    # ---- first coupons
    rows = []
    for c in cs:
        if c["fc"] is None:
            continue
        a, z = c["fc"]
        if c["id"] == RECO:
            rows.append(dict(label=c["label"], sub="the used unit, from abroad", low=days(a), high=days(z),
                             emph=True, est=True, text=f"{date_s(a)} to {date_s(z)}"))
            a2, z2 = c["fc_new"]
            rows.append(dict(label=c["label"], sub="a new unit from IPG", low=days(a2), high=days(z2), emph=True,
                             est=True, text=f"{date_s(a2)} to {date_s(z2)}"))
        else:
            rows.append(dict(label=c["label"], sub=c["sub"], low=days(a), high=days(z), est=bool(c.get("fc_est")),
                             text=f"{date_s(a)} to {date_s(z)}"))
    fa, ff = by["A"]["fc"], by["F"]["fc"]
    ext = by["F"]["fc_extra_wd"]
    dd, dn = d["fc"], d["fc_new"]
    add("config-dates", f"First coupons: B and C from {date_s(b['fc'][0])}; the plan, D, from {date_s(dd[0])} with the "
                        f"used unit, or {date_s(dn[0])} with a new one", "chart",
        dict(fn="ranges_above", args=dict(rows=rows, xlim=(0, 178), ticks=[0, 28, 56, 84, 112, 140],
                                          tick_labels=["Dec 14", "Jan 11", "Feb 8", "Mar 8", "Apr 5", "May 3"],
                                          marks=[(21, "3 weeks")], pitch=110, top=0.93),
             panel=dict(head="How it is computed", items=[
                 MT.item("A to C", "the flat study's schedule for each route, early end to late end"),
                 MT.item("D, used", f"a purchase order ({CF.PO_WAIT_WD[0]} to {CF.PO_WAIT_WD[1]} working days), "
                                    "then 5 to 15 of shipping", est=True),
                 MT.item("D, new", f"the same order, then {CF.NEW_LEAD_WEEKS[0]} to {CF.NEW_LEAD_WEEKS[1]} weeks "
                                   "from IPG", est=True),
                 MT.item("D, then", f"{CF.chain_after_laser()[0]} to {CF.chain_after_laser()[1]} working days from "
                                    "the laser's arrival: S1, S2, FT-0, FT-1"),
                 MT.item("F", f"A's dates plus the {ext[0]} to {ext[1]} working days the cube adds", est=True)]),
             ref="configs.py · flat/out/schedule_flat.json · sourcing/2026-12-11-120v-lasers.md §3 and §8"),
        [f"For first coupons, B and C come first, on {say_date(b['fc'][0])} at the earliest. A waits for the shop. "
         "For D, the plan, the laser's delivery sets the date. The one used unit needs a purchase order, "
         "shipping from abroad, and then two to four weeks to bring up S1, S2 and FT-0 with it: first coupons "
         f"from about {say_date(dd[0])}.",
         f"A new one from IPG takes {CF.NEW_LEAD_WEEKS[0]} to {CF.NEW_LEAD_WEEKS[1]} weeks, which moves them to "
         f"about {say_date(dn[0])}. Both are estimates: the dates for the used unit assume the order and shipping "
         "times, and those for a new one depend on IPG's quote. E has no date until its laser is quoted, "
         f"and F, the vacuum cube, comes a week or more after A."],
        beats=[dict(panel=dict(head="How to read it", items=[
            MT.item("Bars", "first coupons, early end to late end"),
            MT.item("Blue", "D, the plan, with each of its two lasers"),
            MT.item("Line", "3 weeks from the order on Dec 14"),
            MT.item("E", "no date: its laser is sold by quote")]))])

    S.extend(performance_slides(cs))

    # ---- the recommendation
    add("recommend", "The plan: D, FT-1 with IPG's air-cooled 300 W on 120 V and flat parts at rush", "tiles",
        dict(tiles=[
            dict(label="Machine", value="FT-0, then FT-1",
                 note="Ø40 bed first, with the hopper fix; FT-1T3's bed after its gas check"),
            dict(label="Laser", value="300 W on 120 V", highlight=True,
                 note="IPG YLR-300-AC: no chiller, one 20 A circuit; ask IPG to quote a new one"),
            dict(label="Made parts", value="flat, cut at rush",
                 note="OSH Cut Priority Rush; two people in the shop"),
        ], foot=f"Parts and shop time, with the used unit: about {usd_range(*d['total'])}. First coupons: "
                f"{date_s(dd[0])} to "
                f"{date_s(dd[1])} with the used unit, {date_s(dn[0])} to {date_s(dn[1])} with a new one (estimates).",
            ref="sourcing/2026-12-11-120v-lasers.md section 8 · configs.py"),
        ["So the plan is D. Build FT-0 and grow it into FT-1, on 120 volts, with IPG's air-cooled 300 watt laser. "
         "At this spot it gives all the power the process can use, with no chiller and no two-pole circuit, just "
         "an ordinary 20 amp circuit of its own. Have the flat parts cut at rush speed, and put two people in the "
         "shop.",
         f"With the used unit, parts and shop time come to about {say_k(*d['total'])}. The laser's delivery sets "
         "the date: first "
         f"coupons around {say_date(dd[0])} with the one used unit, which is sold as is from abroad, or around "
         f"{say_date(dn[0])} with a new one from IPG. Both are estimates: the dates for the used unit assume the "
         "order and shipping times, and those for a new one depend on IPG's quote."])

    add("otherwise", "Another configuration is the better choice if one of these turns out true", "table",
        dict(cols=["Then choose"], label_w=1100, row_h=124, px=35, rows=[
            dict(label="Circuit 1PA-3,5 is free and the used 400 W is still for sale",
                 cells=["B: FT-1, used 400 W"]),
            dict(label="The used 400 W is gone, and 1PA-3,5 is free", cells=["C: FT-1, 200 W backup"]),
            dict(label="Oxygen must stay under 100 ppm from the first build", cells=["F: FT-1V (vacuum cube)"]),
            dict(label="Two people are free and there is no outside budget", cells=["A: FT-1, machined"]),
        ], ref="sourcing/2026-12-11-120v-lasers.md section 8 · video/decision/out/configurations.md"),
        ["Another configuration is the better choice in four cases. If circuit 1PA-3,5 turns out to be free and "
         "the used 400 "
         f"watt laser is still for sale, choose B, FT-1 with that laser: first coupons from {say_date(b['fc'][0])}. "
         "If the used 400 watt laser is gone but circuit 1PA-3,5 is free, C, FT-1 with the 200 watt backup, "
         f"starts as early as B, at {100 * figs_rate_share():.0f} percent of the scan rate and with a chiller. Its "
         "type plate reads 230 volts, so it is not a 120 volt start unless IPG says it is.",
         "If oxygen must stay under 100 parts per million from the first build, choose F, FT-1V in its vacuum "
         "cube. And with two people free and no outside orders, A, FT-1 machined at BYU, works about a week "
         "slower than B."])

    add("monday", "What to do on Monday, December 14", "table",
        dict(cols=["Why"], label_w=1060, row_h=100, px=35, rows=[
            dict(label="1  Ask IPG to quote the YLR-300-AC", cells=["its price and lead time set the date"]),
            dict(label="2  Decide on a purchase order for the used 300 W",
                 cells=[f"first coupons {date_s(dd[0])} if it starts Monday"]),
            dict(label="3  Ask Facilities for a 120 V, 20 A circuit, and about 1PA-3,5", cells=["the plan's circuit, or B"]),
            dict(label="4  Ask IPG if the 200 W backup takes 120 V", cells=["its plate reads 230 V"]),
            dict(label="5  File the LSO and EHS requests", cells=["they gate full power and powder"]),
            dict(label="6  Order the flat sets at Priority Rush", cells=["in hand in 3 days"]),
            dict(label="7  Draw g4b's brackets and foot plates, the hopper's shutter", cells=["the simulations' fixes"]),
        ]),
        "So on Monday: ask IPG to quote the 300 watt laser, since its price and lead time set the date. Decide "
        f"whether to start a purchase order for the used one: its first coupons around {say_date(dd[0])} assume "
        "the order starts on Monday. Ask "
        "Facilities for a 120 volt, 20 amp circuit for it, and whether circuit 1PA-3,5 is free. Ask IPG whether the "
        "200 watt backup, whose plate reads 230 volts, runs on 120. File the laser registration and the powder "
        "review. Order the flat sets at rush speed. And add the braced frame's second brackets and foot plates, "
        "and the hopper's shutter, to the drawings.")

    pareto = pareto_status()
    if pareto["merged"] == 0:
        add("pareto", "", "hero",
            dict(kicker="Coming next · issues 386 to 394",
                 big="A Pareto study: cost against date and performance, part by part",
                 small="Safety gate · chamber and frame · bed and recoater (DEM) · gas flow (OpenFOAM) · laser and "
                       "optics at 120 V and 300 W · outsourced parts · controls on 120 V · commercial and kit "
                       f"machines · the optimizer. Its {pareto['open']} pull requests were not merged when this video "
                       "was made, so none of its results are in it."),
            "One more study is coming. A Pareto study, in issues 386 to 394, trades cost against the date and the "
            "performance, part by part: the safety gate, the chamber and frame, the bed and recoater with a powder "
            "simulation, the gas flow, the laser and optics at 120 volts and 300 watts, outsourced parts, the "
            "controls, commercial and kit machines for comparison, and the optimizer. It wasn't merged when this "
            "video was made, "
            "so none of its results are in it yet.")

    add("end", "", "hero",
        dict(kicker="Desktop LPBF fast track · PR 294 · version 3.1",
             big="Sources, estimates and the data are in the description",
             small=estimates_line()),
        "The sources, the data, and what is still an estimate are in the description, with what this version "
        "corrects. It replaces versions 2 and 3. Thank you for watching.")
    S[-1]["min_s"] = 11.0               # about 2.5 s of the end card after the last word (v3 ended 0.4 s after it)
    return S


def figs_rate_share():
    """The 200 W laser's scan rate as a share of the 300 W's (AlSi10Mg, the process table)."""
    import figs_process
    return figs_process.rate("L1b", "AlSi10Mg") / figs_process.rate("L1v1", "AlSi10Mg")


PARETO_PRS = (395, 396, 397, 399, 400, 403, 404, 405, 410)   # the Pareto study's pull requests (issues 386-394)


def pareto_status():
    """How many of the Pareto study's pull requests are merged (data/pareto_status.json, written by
    `python figs.py pareto` before the render; a missing file counts as none merged)."""
    p = FA.HERE / "data" / "pareto_status.json"
    if not p.exists():
        return dict(merged=0, open=len(PARETO_PRS))
    return json.loads(p.read_text())


def estimates_line():
    return ("Still estimates, among them: every 316L number, the share of the beam the plate absorbs, joint and "
            "foot stiffness, "
            "the droplets' sizes and speeds, the chiller's price, labor, the approvals' turnaround, the new 300 W's "
            "price and lead time, and shipping times.")


def performance_slides(cs):
    try:
        import figs_process
        return figs_process.config_slides(cs)
    except ImportError:
        return [pending("config-perf", "decide", "What each configuration can build",
                        "Performance differs mainly by laser power, by the bed, and by the atmosphere.",
                        "waits for the process numbers")]
