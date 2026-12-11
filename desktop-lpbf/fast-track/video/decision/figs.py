"""The decision video's data-driven slides: chart arguments, tables and the sentences that state their numbers.

Everything here reads facts.py (data/*.csv, the simulation run's configurations.csv) and configs.py, so the slide,
the chart and the narration change together when a CSV changes.
"""
from __future__ import annotations

import datetime as dt
import json

import configs as CF
import facts as FA
from facts import (D, F, L, M, R, SC, date_s, num, r500, say_date, say_k, say_range, say_usd, usd, usd_range, wk)

PENDING: list[str] = []            # slides still waiting for an input (none may remain in the final render)
RECO = "B"                         # the recommended configuration (highlighted in the charts and tables)


def pending(id, chapter, title, narration, what):
    PENDING.append(f"{id}: {what}")
    return dict(id=id, chapter=chapter, title=title, kind="hero",
                spec=dict(kicker="Pending", big=title, small=what, big_px=64), narration=narration)


def days(d: dt.date) -> float:
    return (d - FA.ORDER_DAY).days


# ------------------------------------------------------------------------------------------------ the answer
def answer_tiles():
    return dict(tiles=[
        dict(label="Machine", value="FT-0, then FT-1", note="the Ø40 bed first, the three-bar bed next"),
        dict(label="Laser", value="used 400 W", note="if the seller still has it; the 200 W backup beside it"),
        dict(label="Made parts", value="flat, cut at rush", note="the BYU shop finishes the fits"),
    ], foot="The rest of the video shows why, and when a different choice would win.")


def answer_narration():
    return ("The short answer is this. Build FT-0 and grow it into FT-1. Buy the planned 400 watt laser if the seller "
            "still has it, and keep the 200 watt backup beside it. And have the flat parts cut by a vendor at rush "
            "speed. The rest of the video shows why, and when a different choice would win.")


# ------------------------------------------------------------------------------------------------ machines
MACHINES = [("FT-0", "ft0", "FT-0"), ("FT-1-d40", "ft1", "FT-1, Ø40 bed"), ("FT-1T3", "t3", "FT-1, three-bar bed"),
            ("FT-1V", "ft1v", "FT-1V, vacuum cube"), ("PR266", "pr266", "PR 266, full machine")]


def machine_cost_title():
    a, b = F("t3.cost")
    return (f"FT-1 with the three-bar bed costs {usd_range(a, b)}; the full machine starts at "
            f"{usd(F('pr266.cost')[0])}")


def machine_cost_args():
    rows = []
    for mid, key, label in MACHINES:
        lo, hi = F(f"{key}.cost")
        rows.append(dict(label=label, low=lo, high=hi, emph=(key == "t3"), text=usd_range(lo, hi)))
    return dict(rows=rows, xlim=(0, 215000), ticks=[0, 50000, 100000, 150000],
                tick_labels=["$0", "$50,000", "$100,000", "$150,000"], left=0.27,
                note="Bought parts, stock, the monitoring set and shop time at $65/h, on today's parts list.")


def machine_cost_narration():
    return ("Here is what each stage costs in total: bought parts, stock, the monitoring set, and shop time at "
            f"65 dollars an hour. FT-0 is {say_k(*F('ft0.cost'))}. FT-1 with the three-bar bed is "
            f"{say_k(*F('t3.cost'))}. The vacuum cube version is {say_k(*F('ft1v.cost'))}. "
            f"The full machine starts at {say_usd(F('pr266.cost')[0])}.")


def machine_weeks_title():
    return "Only FT-0 can show a result near the 3-week mark; FT-1's first coupons take 4 to 11 weeks"


def machine_weeks_args():
    what = {"ft0": "first tracks", "ft1": "first coupons", "t3": "first bars", "ft1v": "first coupons",
            "pr266": "assembled (used laser)"}
    rows = []
    for mid, key, label in MACHINES:
        lo, hi = F(f"{key}.weeks")
        rows.append(dict(label=label, low=lo, high=hi, emph=(key in ("ft1", "t3")),
                         text=f"{lo:g}–{hi:g} wk: {what[key]}"))
    return dict(rows=rows, xlabel="Weeks from the order", xlim=(0, 22), ticks=[0, 3, 6, 9, 12, 15],
                tick_labels=["0", "3", "6", "9", "12", "15"], marks=[(3, "3 weeks")], left=0.27,
                note="One machinist's time (5 to 8 shop hours a working day); approvals taken as 1 to 3 weeks.")


def machine_weeks_narration():
    a, b = F("ft0.weeks")
    c, d = F("ft1.weeks")
    return ("And here is when each one gives its first result, in weeks from the order, with one machinist's time "
            f"in the shop. FT-0 lays its first tracks at {a:g} to {b:g} weeks. FT-1 makes its first coupons at "
            f"{c:g} to {d:g} weeks, and its first bars a few days later. The cube adds one to three weeks. "
            "Flat parts and a second person shorten this, as the schedule chapter shows.")


def machine_table():
    o2 = f"{F('o2.box')[0]}–{F('o2.box')[1]:,} ppm"
    return dict(cols=["Bed", "One build makes", "Oxygen"], label_w=360, row_h=120, rows=[
        dict(label="FT-0", cells=["Ø40 plate, hand-spread", "tracks and pads", o2]),
        dict(label="FT-1, Ø40 bed", cells=["Ø40 plate", "5 small cubes, to 15 mm", o2]),
        dict(label="FT-1, three-bar bed", cells=["112 × 51 mm plate", "3 tensile bars", o2]),
        dict(label="FT-1V, vacuum cube", cells=["Ø40 plate", "5 small cubes, to 15 mm",
                                                (f"under {F('o2.cube')} ppm", "good")]),
        dict(label="PR 266, full machine", cells=["Ø25, Ø50, Ø75 modules", "by module, to 40–71 mm",
                                                  (f"{F('o2.pr266')[0]}–{F('o2.pr266')[1]} ppm", "good")]),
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
                        "waits for SIMS PARTIAL READY")]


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
    return (f"At 120 volts, the 200 watt laser draws about {a['L1b']:g} amps at full power, and the 300 watt about "
            f"{a['L1v1']:g}. Each fits a 20 amp circuit of its own, which carries 16 amps continuously. "
            f"A 500 watt air-cooled laser draws about {a['L1v5']:g} amps, so it needs a 30 amp circuit. "
            "The planned 400 watt laser has no 120 volt option at all.")


def cooling_table():
    return dict(cols=["Supply", "Circuit in CB 154", "Cooling"], label_w=420, row_h=118, rows=[
        dict(label="Planned 400 W, used", cells=["200–240 V", ("new 208/240 V", "warn"), ("water: chiller", "warn")]),
        dict(label="200 W backup", cells=["110–230 V *", ("120 V, 20 A", "good"), ("water: chiller *", "warn")]),
        dict(label="300 W, air-cooled", cells=["100–240 V", ("120 V, 20 A", "good"), ("air", "good")]),
        dict(label="Used 500 W, air-cooled", cells=["sources differ", ("new 208/240 V", "warn"), ("air", "good")]),
        dict(label="New PRC 500 W", cells=["220 V", ("new 208/240 V", "warn"), ("water: chiller", "warn")]),
    ], foot="* by the model's data sheet: this unit's label has not been read.")


# ------------------------------------------------------------------------------------------------ made parts
def hours_title():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    return f"Flat parts cut the shop time to first coupons from {me:.0f} to {fe:.0f} hours"


def hours_args():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    (_, te, _), (_, tm, _) = CF.flat_hours_t3()
    return dict(rows=[
        dict(label="Machined, to first coupons", value=me, text=f"{me:.0f} h"),
        dict(label="Flat, to first coupons", value=fe, emph=True, text=f"{fe:.0f} h"),
        dict(label="Machined, with the three-bar bed", value=tm, text=f"{tm:.0f} h"),
        dict(label="Flat, with the three-bar bed", value=te, emph=True, text=f"{te:.0f} h"),
    ], xlabel="Shop hours at the expected estimate", left=0.40,
        note="Programming, setup and cutting in the BYU shop; the flat hours are the fits, threads and assembly.")


def hours_narration():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    (_, te, _), (_, tm, _) = CF.flat_hours_t3()
    return (f"At the expected estimate, the shop time to first coupons falls from {me:.0f} hours to {fe:.0f}. "
            f"With the three-bar bed it falls from {tm:.0f} to {te:.0f}. The hours that remain are the fits, "
            "the threads and the assembly.")


def quotes_narration():
    b, c, e = R["b"], R["c"], R["e"]
    return ("The pieces were priced online, from the models. OSH Cut cuts FT-1's flat set for about "
            f"{say_usd(F('oshcut.rush'))} at its two-day rush, or {say_usd(F('oshcut.std'))} at standard speed. "
            f"SendCutSend machines nine of the remaining shapes for about {say_usd(F('scs.cnc'))}. "
            f"JLCCNC, in China, quotes 19 machined pieces for about {say_usd(F('jlc.high'))} or less. "
            f"And Xometry priced {F('xom.pieces')} pieces at {say_k(F('xom.least'), F('xom.fastest'))}, "
            f"against {say_usd(F('xom.in_house'))} for the same pieces in the shop.")


def routes_title():
    return ("Rush flat parts arrive in 3 days and put first coupons on "
            f"{date_s(D(R['b']['first_coupons_two_people']))}; the cheapest set moves them two weeks")


def routes_table():
    a, b, c, d, e = (R[k] for k in "abcde")
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    return dict(cols=["Outside price", "Parts in hand", "Shop hours", "First coupons"], label_w=500, row_h=118,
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
        dict(label="Xometry, 47 pieces", cells=[usd_range(num(e["price_parts_least"]), num(e["price_total"])),
                                                date_s(D(e["in_hand_date"])) + "–" + "Jan 5",
                                                f"{num(e['shop_hours_expected']):.0f} h", "not computed"]),
    ], foot="Order on Mon Dec 14, two people in the shop, expected hours. Flat and rush prices include the "
            "three-bar bed's set.")


def routes_narration():
    a, b, c, d = (R[k] for k in "abcd")
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    more = num(c["price_total"]) - num(b["price_total"])
    return ("Here are the five routes side by side, for an order on Monday. Machining everything at BYU costs only "
            f"stock, but takes {me:.0f} shop hours, and first coupons come on "
            f"{say_date(D(a['first_coupons_two_people']))} with two people. The flat sets at rush speed cost about "
            f"{say_usd(num(b['price_total']))}, arrive in three days, and give first coupons on "
            f"{say_date(D(b['first_coupons_two_people']))}. Adding SendCutSend's machined shapes costs "
            f"{say_usd(more)} more. It saves shop hours, but no days. The cheapest set saves about "
            f"{say_usd(num(b['price_total']) - num(d['price_total']))}, and moves first coupons about two weeks. "
            "Xometry arrives too late for the first stages, but in time for the later ones.")


def cards_tiles():
    t3 = M["FT-1T3"]
    return dict(tiles=[
        dict(label="One purchase", value=usd(F("card.purchase")),
             note="the flat sets, the planned laser and the 200 W backup each fit"),
        dict(label="One card, one month", value=usd(F("card.month")),
             note=f"FT-1's card orders reach {usd(num(t3['card_orders_high']))}: "
                  f"{num(t3['cards_needed_at_10k_a_month']):.0f} cards"),
        dict(label="Purchase order", value="3 orders", highlight=True,
             note="the two stages, the vacuum cube, any laser over $3,500"),
    ], foot="A purchase order waits 10 to 14 working days before the vendor ships.")


def cards_narration():
    t3 = M["FT-1T3"]
    return (f"The purchasing card allows {say_usd(F('card.purchase'))} a purchase, and "
            f"{say_usd(F('card.month'))} a month on each card. The flat sets, the planned laser and the 200 watt "
            f"backup each fit in one purchase. FT-1's card orders add up to as much as "
            f"{say_usd(num(t3['card_orders_high']))}, so they need "
            f"{num(t3['cards_needed_at_10k_a_month']):.0f} cards in one month. The two stages go on one purchase "
            "order, and so would the vacuum cube, or any laser above the limit. A purchase order waits two to three "
            "weeks before the vendor ships.")


# ------------------------------------------------------------------------------------------------ schedule
GANTT_ROWS = [  # (task in schedule_flat.json, label on the chart)
    ("flat parts in hand (OSH Cut)", "Flat parts in hand"),
    ("used optics chain arrives", "Laser, scan head, lens arrive"),
    ("208/240 V circuit for the laser", "208/240 V circuit"),
    ("LSO registration and SOP", "Laser registration (LSO)"),
    ("EHS review (Al powder)", "Powder review (EHS)"),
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
    return "With flat parts and two people, the approvals and the commissioning steps set the date"


def gantt_args():
    j = flat_schedule()
    by = {t["task"]: t for t in j["tasks"]}
    tasks = []
    for name, label in GANTT_ROWS:
        t = by[name]
        mil = name.isupper() or "FIRST" in name or "FULL POWER" in name
        end = days(D(t["finish_date"])) + 1
        late = days(D(t["finish_date_late"])) + 1
        start = wd_date(t["start"])
        e_, l_ = D(t["finish_date"]), D(t["finish_date_late"])
        tasks.append(dict(label=label, start=min(start, end - 0.6), end=end, late_end=late, critical=t["critical"],
                          milestone=False,
                          text=(date_s(e_) if e_ == l_ else f"{date_s(e_)} – {date_s(l_)}") if t["critical"] else None))
    hol = sorted(D(x) for x in j["holidays"])
    shade = [(days(dt.date(2026, 12, 24)), days(dt.date(2026, 12, 28)), "BYU closed"),
             (days(dt.date(2026, 12, 31)), days(dt.date(2027, 1, 4)), "BYU closed")]
    ticks = [0, 7, 14, 21, 28, 35, 42, 49]
    return dict(tasks=tasks, ticks=ticks, tick_labels=["Dec 14", "Dec 21", "Dec 28", "Jan 4", "Jan 11", "Jan 18",
                                                       "Jan 25", "Feb 1"],
                xlim=(-0.5, 66), marks=[(21, "3 weeks")], shade=shade, left=0.30,
                legend=("critical path", "has slack", "late end"),
                note="Dates: the early end, then the late end if approvals and the circuit each take 3 weeks.")


def gantt_narration():
    j = flat_schedule()
    by = {t["task"]: t for t in j["tasks"]}
    ft0 = D(by["FT-0 FIRST TRACKS"]["finish_date"])
    fc = D(by["FT-1 FIRST COUPONS"]["finish_date"])
    late = D(by["FT-1 FIRST COUPONS"]["finish_date_late"])
    return ["This is the schedule from an order on Monday, December 14, with flat parts and two people in the shop. "
            "The flat parts and the used optics are in hand within the first week.",
            "The critical path, in blue, starts with the laser registration. Then come the scanner checks, full "
            f"power into the beam dump, FT-0's first tracks on {say_date(ft0)}, and FT-1's first coupons on "
            f"{say_date(fc)}.",
            "The thin lines show the late end. The laser registration, the powder review and the new circuit have "
            f"no published turnaround. If each takes three weeks, first coupons move to {say_date(late)}."]


def fc_title():
    return (f"First coupons: {date_s(F('fc.flat2'))} with flat parts and two people, "
            f"{date_s(F('fc.mach1'))} machined by one person")


def fc_args():
    j = flat_schedule()
    runs = {(r["case"], r["people"]): r for r in j["first_coupons_dates_by_run"]}
    rows = []
    for label, kind, people, emph in (("Flat parts, two people", "flat", 2, True),
                                      ("Flat parts, one person", "flat", 1, False),
                                      ("Machined, two people", "machined", 2, False),
                                      ("Machined, one person", "machined", 1, False)):
        e = D(runs[("exp", people)][kind][0])
        h = D(runs[("high", people)][kind][0])
        late = D(runs[("high", people)][kind][1])
        rows.append(dict(label=label, low=days(e), high=max(days(h), days(e) + 0.8), emph=emph,
                         text=date_s(e) if h == e else f"{date_s(e)} to {date_s(h)}"))
    return dict(rows=rows, xlim=(0, 84), ticks=[0, 7, 14, 21, 28, 35, 42, 49, 56],
                tick_labels=["Dec 14", "", "Dec 28", "", "Jan 11", "", "Jan 25", "", "Feb 8"],
                marks=[(21, "3 weeks")], left=0.30,
                note="Each bar runs from the expected shop hours to the high estimate. Approvals at their early end.")


def fc_narration():
    j = flat_schedule()
    runs = {(r["case"], r["people"]): r for r in j["first_coupons_dates_by_run"]}
    m1h = D(runs[("high", 1)]["machined"][0])
    return (f"The route and the number of people set the early date. With flat parts and two people, first coupons "
            f"come on {say_date(F('fc.flat2'))}. With flat parts and one person, {say_date(F('fc.flat1'))}. "
            f"Machined, two people reach {say_date(F('fc.mach2'))}, and one person {say_date(F('fc.mach1'))}, "
            f"or {say_date(m1h)} if the hours run high. The flat route also depends far less on the hour estimates.")


# ------------------------------------------------------------------------------------------------ risks
def risk_table():
    return dict(cols=["What it can move", "The early check"], label_w=520, row_h=140, px=35, rows=[
        dict(label="The used laser", cells=["the laser choice: one unit, two pages disagree",
                                            "phone the seller on Monday"]),
        dict(label="Approvals (LSO, EHS)", cells=["first coupons: up to 4 weeks", "file both requests on day 0"]),
        dict(label="The 208/240 V circuit", cells=["full power: up to 3 weeks", "ask if circuit 1PA-3,5 is free"]),
        dict(label="A quoted laser", cells=["price, duty and lead time unknown", "ask three makers for quotes"]),
    ])


def risk_narration():
    return ("Four risks can move the date, and each has an early check. The planned laser is one used unit, and its "
            "two listings disagree: a phone call on Monday settles it. The laser registration and the powder review "
            "have no published turnaround, so both requests go in on day zero. The 208 or 240 volt circuit may "
            "already exist: ask Facilities whether the old heat exchanger's circuit is free. And the lasers sold by "
            "quote have no price or lead time yet: asking costs nothing.")


# ------------------------------------------------------------------------------------------------ decide
def decide_slides():
    cs = CF.build()
    by = {c["id"]: c for c in cs}
    S = []

    def add(id, title, kind, spec, narration, beats=None):
        S.append(dict(id=id, chapter="decide", title=title, kind=kind, spec=spec, narration=narration,
                      **({"beats": beats} if beats else {})))

    add("configs", "Six configurations: B is the base, and each other one changes one thing", "table",
        dict(cols=["Machine", "Laser", "Made parts"], label_w=430, row_h=112, highlight_row=1, rows=[
            dict(label=f"{c['id']}   {c['name']}",
                 cells=[{"A": "FT-1", "F": "FT-1V, vacuum cube"}.get(c["id"], "FT-1"), c["laser_s"],
                        {"a": "machined at BYU", "b": "flat, cut at rush"}[c["route"]]]) for c in cs]),
        "Six configurations cover the real choices. A is the plan as first written: FT-1, the used 400 watt laser, "
        "and every piece machined at BYU. B is the same with the flat parts cut at rush speed. C, D and E change "
        "the laser: the 200 watt backup first, a 300 watt laser on 120 volts, or a new 500 watt laser. "
        "And F moves the bed into the vacuum cube.")

    # cost, split
    rows = []
    for c in cs:
        if c["total"] is None:
            rows.append(dict(label=f"{c['id']}  {c['name']}", parts=[c["rest"][0] - c["made"][0] - c["shop"][0],
                                                                    c["made"][0], c["shop"][0]],
                             high=c["rest"][1], text=usd_range(*c["rest"]) + " + the laser", emph=c["id"] == RECO))
        else:
            rows.append(dict(label=f"{c['id']}  {c['name']}", parts=[c["bought"][0], c["made"][0], c["shop"][0]],
                             high=c["total"][1], text=usd_range(*c["total"]), emph=c["id"] == RECO))
    b = by["B"]
    add("config-cost", f"Five of the six cost about the same; only the vacuum cube adds "
                       f"{usd(by['F']['total'][0] - b['total'][0])} or more", "chart",
        dict(fn="stacked_bars", args=dict(rows=rows, series=["bought parts", "made parts", "shop time"],
                                          xlim=(0, 100000), ticks=[0, 20000, 40000, 60000],
                                          tick_labels=["$0", "$20,000", "$40,000", "$60,000"],
                                          note="Colored bar: the low estimate, by kind. Gray: up to the high "
                                               "estimate. E's laser is sold by quote.")),
        "Cost first. Each bar splits the low estimate into bought parts, made parts and shop time. The gray part "
        f"runs to the high estimate. Configurations A to D all come to about {say_k(*b['total'])}: "
        "the laser swaps nearly cancel, and the flat parts cost about what they save in shop time. "
        f"The new 500 watt laser adds its unknown price. The vacuum cube costs {say_k(*by['F']['total'])}.")

    # first coupons
    rows = []
    for c in cs:
        if c["fc"] is None:
            continue
        a, z = c["fc"]
        rows.append(dict(label=f"{c['id']}  {c['name']}", low=days(a), high=days(z), emph=c["id"] == RECO,
                         text=f"{date_s(a)} to {date_s(z)}" + (" (estimate)" if c.get("fc_est") else "")))
    add("config-dates", f"B and C reach first coupons first, on {date_s(b['fc'][0])} at the earliest", "chart",
        dict(fn="range_bars", args=dict(rows=rows, xlim=(0, 150), ticks=[0, 21, 42, 63, 84, 105],
                                        tick_labels=["Dec 14", "Jan 4", "Jan 25", "Feb 15", "Mar 8", "Mar 29"],
                                        marks=[(21, "3 weeks")], left=0.27,
                                        note="Early end to late end. E is not drawn: its laser has no lead time "
                                             "until it is quoted.")),
        f"Then the date of first coupons, from the early end to the late end. B and C come first, on "
        f"{say_date(b['fc'][0])} at the earliest. A waits for the shop. D waits for a purchase order and a laser "
        "shipped from abroad, and a new 300 watt laser would take ten to twelve weeks. E has no date until its "
        f"laser is quoted. The vacuum cube comes about a month later, on {say_date(by['F']['fc'][0])} at the "
        "earliest.")

    S.extend(performance_slides(cs))

    add("recommend", "Recommendation: B, with C's 200 W laser as the fallback", "tiles",
        dict(tiles=[
            dict(label="Machine", value="FT-0, then FT-1", note="Ø40 bed first, then the three-bar bed"),
            dict(label="Laser", value="used 400 W", highlight=True,
                 note="phone the seller on Monday; if it is gone or the circuit is late, the 200 W backup on 120 V"),
            dict(label="Made parts", value="flat, cut at rush", note="OSH Cut Priority Rush; two people in the shop"),
        ], foot=f"About {usd_range(*b['total'])}; first coupons {date_s(b['fc'][0])} at the earliest, "
                f"{date_s(b['fc'][1])} if approvals take three weeks."),
        "The recommendation is configuration B. Build FT-0 and grow it into FT-1, on the 40 millimeter bed first "
        "and the three-bar bed next. Buy the planned 400 watt laser if the seller confirms it. Have the flat parts "
        "cut at rush speed, and put two people in the shop for the first two weeks. "
        f"That costs about {say_k(*b['total'])}, and gives first coupons on {say_date(b['fc'][0])} at the earliest. "
        "If the laser is gone, or the circuit will be late, switch to C: the 200 watt backup on 120 volts.")

    add("otherwise", "A different choice wins if one of these is true", "table",
        dict(cols=["Then choose"], label_w=1120, row_h=124, px=35, rows=[
            dict(label="No 208/240 V circuit by early January", cells=["C: 200 W on 120 V"]),
            dict(label="No chiller and no electrical work wanted", cells=["D: 300 W, air-cooled"]),
            dict(label="A new laser with a warranty matters most", cells=["E: quote the 500 W"]),
            dict(label="Oxygen must stay under 100 ppm", cells=["F: the vacuum cube"]),
            dict(label="The shop has two people and no outside budget", cells=["A: machine it all"]),
        ]),
        "A different choice wins in five cases. If no 208 or 240 volt circuit can be had by early January, choose "
        "C and start on 120 volts. If the lab wants no chiller and no electrical work at all, choose D, and accept "
        "the wait for the laser. If a new laser with a warranty matters more than the date, ask for quotes and "
        "choose E. If oxygen has to stay under 100 parts per million from the first build, choose F. "
        "And if the shop has two people free and outside orders are not possible, A still works: "
        "it is about a week slower.")

    add("monday", "What to do on Monday, December 14", "table",
        dict(cols=["Why"], label_w=1000, row_h=124, px=35, rows=[
            dict(label="1  Phone the laser's seller", cells=["one unit, 30-day guarantee"]),
            dict(label="2  File the LSO and EHS requests", cells=["they are the critical path"]),
            dict(label="3  Ask Facilities about circuit 1PA-3,5", cells=["decides B or C"]),
            dict(label="4  Order the flat sets at Priority Rush", cells=["in hand in 3 days"]),
            dict(label="5  Ask for quotes: 300 W and PRC 500 W", cells=["the upgrade path"]),
        ]),
        "So on Monday: phone the laser's seller. File the laser registration and the powder review. Ask Facilities "
        "whether the old heat exchanger's circuit is free. Order the flat sets at rush speed. And ask for quotes on "
        "the 300 watt laser and the new 500 watt lasers, as the upgrade path.")

    add("end", "", "hero",
        dict(kicker="Desktop LPBF fast track · PR 294", big="Sources, estimates and the data are in the description",
             small=estimates_line()),
        "The numbers shown as estimates, the sources and the data files are listed in the description. "
        "Thank you for watching.")
    return S


def estimates_line():
    return ("Still estimates: the chiller's price, the approvals' turnaround, the quoted lasers' price and lead time, "
            "and D's shipping time.")


def performance_slides(cs):
    try:
        import figs_process
        return figs_process.config_slides(cs)
    except ImportError:
        return [pending("config-perf", "decide", "What each configuration can build",
                        "Performance differs mainly by laser power, by the bed, and by the atmosphere.",
                        "waits for the process numbers")]
