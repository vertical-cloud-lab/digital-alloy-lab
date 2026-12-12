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
    return dict(rows=rows, xlim=(0, 262000), ticks=[0, 50000, 100000, 150000, 200000],
                tick_labels=["$0", "$50,000", "$100,000", "$150,000", "$200,000"], left=0.27,
                note="Fast track: bought parts, stock, the monitoring set and shop time at $65/h. "
                     "PR 266: its parts list, all new.")


def machine_cost_narration():
    return (f"With parts, stock and shop time, FT-0 is {say_k(*F('ft0.cost'))}, FT-1 with the three-bar bed "
            f"{say_k(*F('t3.cost'))}, and the vacuum cube version {say_k(*F('ft1v.cost'))}. The full machine "
            f"starts at {say_usd(F('pr266.cost')[0])}.")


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
        row("The plan: 300 W, air-cooled", "L1v1", "100–240 V", ("120 V, 20 A", "good"), ("air", "good")),
        row("Used 400 W (B)", "L1", "200–240 V", ("new 208/240 V", "warn"), ("water, likely", "warn")),
        row("200 W backup (C)", "L1b", "110–230 V *", ("120 V, 20 A", "good"), ("water, probably", "warn")),
        row("Used 500 W, air-cooled", "L1c", "sources differ", ("new 208/240 V", "warn"), ("air", "good")),
        row("New PRC 500 W (E)", "L1p1", "220 V", ("new 208/240 V", "warn"), ("water", "warn")),
    ], foot="* by the model's data sheet: this unit's label has not been read. Circuits in all: the laser's own, "
            f"the machine's 120 V outlet, and one for a chiller ({usd_range(*F('chiller.price'))}, an estimate).",
        ref="hand calculation from rated inputs · analysis/out/configurations/power/README.md")


def cooling_narration():
    return ("So the circuit and the cooling come with the laser. These counts are sums of rated inputs, not a "
            "simulation. The plan's air-cooled 300 watt laser draws 8.8 amps at 120 volts: it needs a 20 amp circuit "
            "of its own, one of the room's six if Facilities frees it or a new single-pole circuit, plus the "
            "machine's outlet, and no chiller. The used 400 watt laser needs three: the two-pole one, the machine's "
            "outlet, and one for the chiller it most likely needs. The 200 watt backup runs on 120 volts, but "
            "probably needs a chiller too.")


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
        dict(label="Machined, to first coupons", value=me, text=f"{me:.0f} h"),
        dict(label="Flat, to first coupons", value=fe, emph=True, text=f"{fe:.0f} h"),
        dict(label="Machined, with the three-bar bed", value=tm, text=f"{tm:.0f} h"),
        dict(label="Flat, with the three-bar bed", value=te, emph=True, text=f"{te:.0f} h"),
    ], xlabel="Shop hours at the expected estimate", left=0.40,
        note=f"Shop hours on PR 266's allowances. With flat parts, {kept_h} of the {fe:.0f} h are the {kept_n} "
             "pieces that stay machined.")


def hours_narration():
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    (_, te, _), (_, tm, _) = CF.flat_hours_t3()
    return (f"At the expected estimate, the shop time to first coupons falls from {me:.0f} hours to {fe:.0f}, "
            f"and with the three-bar bed from {tm:.0f} to {te:.0f}.")


def quotes_narration():
    return ["The pieces were priced online, from the models. OSH Cut cuts FT-1's flat set for about "
            f"{say_usd(F('oshcut.rush'))} at its two-day rush.",
            f"SendCutSend machines nine of the remaining shapes for about {say_usd(F('scs.cnc'))}.",
            f"JLCCNC, in China, quotes 19 machined pieces for about {say_usd(F('jlc.high'))}. And Xometry priced "
            f"{F('xom.pieces')} of the {F('xom.pieces') + F('xom.not_priced')} machined pieces."]


def routes_title():
    return ("Rush flat parts arrive in 3 days and put first coupons on "
            f"{date_s(D(R['b']['first_coupons_two_people']))}; the cheapest set moves them two weeks")


def routes_table():
    a, b, c, d, e = (R[k] for k in "abcde")
    (_, fe, _), (_, me, _) = CF.flat_hours_fc()
    it = F("xom.in_time")
    return dict(cols=["Outside price", "Parts in hand", "Shop hours", "First coupons"], label_w=500, row_h=112,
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
        dict(label=f"Xometry, {F('xom.pieces')} pieces", cells=[
            usd_range(F("xom.least"), F("xom.fastest")),
            f"{date_s(D(e['in_hand_date']))}–{date_s(F('xom.in_hand_least'))}", "not computed",
            f"{date_s(D(e['first_coupons_two_people']))}–{date_s(D(e['first_coupons_two_people_least_expensive']))}"]),
    ], foot="Order on Mon Dec 14, two people in the shop, expected hours. Xometry: the machined pieces of every "
            f"stage, as quoted on Dec 11. Bought only where a piece arrives by its need date: {usd(it['usd'])} "
            f"({it['xometry']} pieces at Xometry, {it['sendcutsend']} at SendCutSend, {it['made']} made in the shop).")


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
            f"{say_usd(it['usd'])}, against {say_usd(F('xom.in_house'))} in the shop, and halves the shop hours.")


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
    return (f"The purchasing card allows {say_usd(F('card.purchase'))} a purchase and "
            f"{say_usd(F('card.month'))} a month. The flat sets and either used laser each fit one purchase. "
            f"FT-1's card orders reach {say_usd(num(t3['card_orders_high']))}: "
            f"{num(t3['cards_needed_at_10k_a_month']):.0f} cards in one month. The stages, the vacuum cube, or a "
            "laser over the limit need a purchase order: two to three weeks more.")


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
    return ["This is the schedule for an order on Monday, December 14, with flat parts and two people. The parts "
            "and the used optics arrive in the first week.",
            "The critical path, in blue, runs from the laser registration through the scanner checks and full "
            f"power, to FT-0's first tracks on {say_date(ft0)} and FT-1's first coupons on {say_date(fc)}.",
            "The thin lines show the late end: if the registration, the powder review and the new circuit take "
            f"three weeks each, first coupons move to {say_date(late)}."]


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
    return (f"Flat parts with two people give {say_date(F('fc.flat2'))}, and with one person "
            f"{say_date(F('fc.flat1'))}. Machined, two people reach {say_date(F('fc.mach2'))}, and one person "
            f"{say_date(F('fc.mach1'))}.")


# ------------------------------------------------------------------------------------------------ risks
def risk_table():
    return dict(cols=["What it can move", "The early check"], label_w=520, row_h=140, px=35, rows=[
        dict(label="The used laser", cells=["the laser: one unit, two pages disagree",
                                            "phone the seller on Monday"]),
        dict(label="Approvals (LSO, EHS)", cells=["first coupons: up to 4 weeks", "file both requests on day 0"]),
        dict(label="The 208/240 V circuit", cells=["full power: up to 3 weeks", "ask if circuit 1PA-3,5 is free"]),
        dict(label="A quoted laser", cells=["price, duty and lead time unknown", "ask the makers for quotes"]),
    ])


def risk_narration():
    return ("Four more risks can move the date. The planned laser is one used unit whose two listings disagree: "
            "a phone call settles it. The registration and the powder review have no published turnaround, so "
            "both go in on day zero. The circuit may already exist. And the quoted lasers have no price or lead "
            "time yet.")


def open_slide():
    """What the simulations leave open (the risk chapter's first slide), or nothing before the final run is in."""
    try:
        import figs_sims
    except ImportError:
        return None
    return dict(id="risks-open", chapter="risk",
                title="The simulations leave four things open: the frame, the Ø40 hopper, the three-bar bed's gas "
                      "and the cube's window",
                kind="table", spec=figs_sims.open_table(), narration=figs_sims.open_narration())


# ------------------------------------------------------------------------------------------------ decide
def decide_slides():
    cs = CF.build()
    by = {c["id"]: c for c in cs}
    S = []

    def add(id, title, kind, spec, narration, beats=None):
        S.append(dict(id=id, chapter="decide", title=title, kind=kind, spec=spec, narration=narration,
                      **({"beats": beats} if beats else {})))

    add("configs", "Six configurations: B changes A's parts, C to E change B's laser, F changes A's machine",
        "table",
        dict(cols=["Machine", "Laser", "Made parts"], label_w=430, row_h=112, highlight_row=1, rows=[
            dict(label=f"{c['id']}   {c['name']}",
                 cells=[{"A": "FT-1", "F": "FT-1V, vacuum cube"}.get(c["id"], "FT-1"), c["laser_s"],
                        {"a": "machined at BYU", "b": "flat, cut at rush"}[c["route"]]]) for c in cs]),
        "Six configurations cover the real choices. Configuration A is the plan as written: FT-1, the used 400 watt laser, "
        "every piece machined at BYU. B is the same with flat parts cut at rush speed. C, D and E change B's "
        "laser: the 200 watt backup, a 300 watt laser on 120 volts, or a new 500 watt laser. F is configuration "
        "A with the bed moved into the vacuum cube.")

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
    # the cube against B, on the rounded totals the chart prints
    f_more = tuple(r500(by["F"]["total"][i]) - r500(b["total"][i]) for i in (0, 1))
    add("config-cost", f"Five of the six cost about the same; the vacuum cube costs {usd(f_more[0])} to "
                       f"{usd(f_more[1])} more than B", "chart",
        dict(fn="stacked_bars", args=dict(rows=rows, series=["bought parts", "made parts", "shop time"],
                                          xlim=(0, 100000), ticks=[0, 20000, 40000, 60000],
                                          tick_labels=["$0", "$20,000", "$40,000", "$60,000"],
                                          note="Colored bar: the low estimate, by kind. Gray: up to the high "
                                               "estimate. E's laser is sold by quote.")),
        "Cost first. The colors split the low estimate by kind, and the "
        f"gray runs to the high estimate. B, C and D all come to about {say_k(*b['total'])}: the laser swaps "
        "nearly cancel. Configuration A has a wider range, because more of its cost is shop time. "
        "E adds its laser's unknown price, and the vacuum cube costs "
        f"{say_usd(f_more[0])} to {say_usd(f_more[1])} more than B.")

    # first coupons
    rows = []
    for c in cs:
        if c["fc"] is None:
            continue
        a, z = c["fc"]
        rows.append(dict(label=f"{c['id']}  {c['name']}", low=days(a), high=days(z), emph=c["id"] == RECO,
                         text=f"{date_s(a)} to {date_s(z)}" + (" (estimate)" if c.get("fc_est") else "")))
    fa, ff = by["A"]["fc"], by["F"]["fc"]
    staged = by["F"]["fc_staged"]
    wk = [round((ff[i] - fa[i]).days / 7) for i in (0, 1)]          # the cube after A, in weeks, early and late
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
    add("config-dates", f"B and C reach first coupons first, on {date_s(b['fc'][0])} at the earliest", "chart",
        dict(fn="range_bars", args=dict(rows=rows, xlim=(0, 126), ticks=[0, 21, 42, 63, 84],
                                        tick_labels=["Dec 14", "Jan 4", "Jan 25", "Feb 15", "Mar 8"],
                                        marks=[(21, "3 weeks")], left=0.27, bottom=0.23,
                                        note="Early end to late end. E has no date until its laser is quoted.\n"
                                             "F: the cube ordered on Dec 14. Ordered after FT-0's oxygen log: "
                                             f"{date_s(staged[0])} to {date_s(staged[1])}.")),
        f"For first coupons, B and C come first, on {say_date(b['fc'][0])} at the earliest. Configuration A waits for the "
        "shop. D waits for a purchase order and a laser shipped from abroad. E has no date until its laser is "
        f"quoted. The vacuum cube, ordered on Monday, comes {words[wk[0]]} to {words[wk[1]]} weeks after A.")

    S.extend(performance_slides(cs))

    add("recommend", "Recommendation: B, or C if the two-pole circuit is not free; ask for a quote on D's laser",
        "tiles",
        dict(tiles=[
            dict(label="Machine", value="FT-0, then FT-1",
                 note="Ø40 bed first, with the hopper fix; the three-bar bed after its gas check"),
            dict(label="Laser", value="used 400 W", highlight=True,
                 note="if its seller has it and circuit 1PA-3,5 is free; otherwise the 200 W on 120 V"),
            dict(label="Made parts", value="flat, cut at rush",
                 note="OSH Cut Priority Rush; two people in the shop; later pieces from Xometry"),
        ], foot=f"About {usd_range(*b['total'])}; first coupons {date_s(b['fc'][0])} at the earliest, "
                f"{date_s(b['fc'][1])} if approvals take three weeks. Ask IPG to quote the air-cooled 300 W: "
                "the laser to keep."),
        ["The recommendation is B. Build FT-0 and grow it into FT-1. Have the flat parts cut at rush speed, and "
         "put two people in the shop for two weeks. Buy the used 400 watt laser if its seller confirms it and the "
         "two-pole circuit is free. If not, switch to C, the 200 watt laser on 120 volts: with the dwell, it "
         "builds just as fast.",
         f"Either way: about {say_k(*b['total'])}, and first coupons on {say_date(b['fc'][0])} at the earliest. "
         "And ask IPG to quote the air-cooled 300 watt laser: it gives all the power the process can use, with "
         "no chiller."])

    add("otherwise", "A different choice wins if one of these is true", "table",
        dict(cols=["Then choose"], label_w=1120, row_h=124, px=35, rows=[
            dict(label="Circuit 1PA-3,5 is not free, or the 400 W unit is gone", cells=["C: 200 W on 120 V"]),
            dict(label="First coupons can wait 10 to 12 weeks for a new laser", cells=["D: 300 W, air-cooled"]),
            dict(label="A new laser with a warranty matters most", cells=["E: quote the 500 W"]),
            dict(label="Oxygen must stay under 100 ppm", cells=["F: the vacuum cube"]),
            dict(label="The shop has two people and no outside budget", cells=["A: machine it all"]),
        ]),
        "A different choice wins in five cases. The circuit is not free, or the 400 watt unit is gone: choose C. "
        "First coupons can wait ten to twelve weeks for a new laser, with no chiller and no two-pole circuit: "
        "choose D. A new laser with a warranty: E. Oxygen under 100 parts per million from the first build: F. "
        "And with two people free and no outside orders, configuration A works, about a week slower.")

    add("monday", "What to do on Monday, December 14", "table",
        dict(cols=["Why"], label_w=1000, row_h=112, px=35, rows=[
            dict(label="1  Phone the 400 W laser's seller", cells=["one unit, 30-day guarantee"]),
            dict(label="2  Ask Facilities about 1PA-3,5 and a 120 V circuit", cells=["decides B or C"]),
            dict(label="3  File the LSO and EHS requests", cells=["they are the critical path"]),
            dict(label="4  Order the flat sets at Priority Rush", cells=["in hand in 3 days"]),
            dict(label="5  Ask IPG to quote the YLR-300-AC", cells=["the laser to keep"]),
            dict(label="6  Draw two more diagonals and the hopper's shutter", cells=["the simulations' fixes"]),
        ]),
        "So on Monday: phone the laser's seller, and ask Facilities whether the heat exchanger's circuit is free, "
        "and which 120 volt circuit a laser could use. "
        "Those answers choose between B and C. File the laser registration and the powder review. Order the "
        "flat sets at rush speed. Ask IPG to quote the 300 watt laser. And add the two diagonals and the "
        "hopper's shutter to the drawings.")

    add("end", "", "hero",
        dict(kicker="Desktop LPBF fast track · PR 294", big="Sources, estimates and the data are in the description",
             small=estimates_line()),
        "The sources, the data, and what is still an estimate are in the description. Thank you for watching.")
    return S


def estimates_line():
    return ("Still estimates: every 316L number, the share of the beam the plate absorbs, the chiller's price, the "
            "approvals' turnaround, the quoted lasers' price and lead time, and D's shipping time.")


def performance_slides(cs):
    try:
        import figs_process
        return figs_process.config_slides(cs)
    except ImportError:
        return [pending("config-perf", "decide", "What each configuration can build",
                        "Performance differs mainly by laser power, by the bed, and by the atmosphere.",
                        "waits for the process numbers")]
