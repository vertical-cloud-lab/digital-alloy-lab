"""The decision video's storyboard and narration (PR 294): which fast-track machine, laser and parts route.

One message a slide, stated by its title (Doumont). Every number comes from facts.py or figs.py, which read the CSVs
in data/ and the simulation run's analysis/out/configurations/, so new numbers change the slide, the chart and the
narration together. compose.py turns this list into the timeline, the storyboard and the video.

A slide: id, chapter, title, kind (hero, image, images, tiles, table, chart, clip, split, full), spec, narration.
Narration is one passage, a list of passages, or a list of {"step": id, "text": ...} for an animation clip.
"""
from __future__ import annotations

import json
from pathlib import Path

import facts as FA
from facts import F, say_date, say_k, say_range, say_usd, usd, usd_range, wk

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
ANIM = HERE / "anim" / "out"
MISSING: list[str] = []                   # evidence a slide wanted and didn't find (compose.py reports it)

CHAPTERS = [
    ("intro", "The decision"),
    ("machine", "The machine, stage by stage"),
    ("laser", "The laser"),
    ("power", "Power and cooling in CB 154"),
    ("parts", "The made parts"),
    ("schedule", "The schedule from a Monday order"),
    ("sims", "What the simulations show"),
    ("risk", "Risks"),
    ("decide", "Six configurations and the recommendation"),
]


def ev(name: str) -> str:
    p = EV / name
    if not p.exists():
        MISSING.append(name)
    return str(p)


def clip_steps(name: str):
    p = ANIM / f"{name}.json"
    if not p.exists():
        return []
    return json.loads(p.read_text()).get("steps", [])


def synced(name: str, passages):
    """Narration for a clip: (match, text) pairs, each tied to the first step whose label contains `match`
    (None: not tied to a step). Before the clip exists the passages just run in order."""
    steps = clip_steps(name)
    out = []
    for match, text in passages:
        sid = None
        if match:
            sid = next((s["id"] for s in steps if match.lower() in s.get("label", "").lower()), None)
        out.append({"step": sid, "text": text})
    return out


def passages(s):
    n = s.get("narration")
    if n is None:
        return []
    if isinstance(n, str):
        return [{"text": n}]
    return [x if isinstance(x, dict) else {"text": x} for x in n]


def slides():
    import figs
    S = []

    def add(id, chapter, title, kind, spec, narration, beats=None):
        S.append(dict(id=id, chapter=chapter, title=title, kind=kind, spec=spec, narration=narration,
                      **({"beats": beats} if beats else {})))

    # ------------------------------------------------------------------------------------------ 0 the decision
    add("title", "intro", "", "hero",
        dict(kicker="Desktop LPBF fast track · PR 294 · 2026-12-11",
             big="Which machine, which laser, and which way to make the parts?",
             small="Cost, schedule, performance and risk for each option, six configurations side by side, "
                   "and a recommendation."),
        "This video compares the options for the desktop laser powder bed fusion fast track in pull request 294. "
        "There are three choices: which machine to build, which laser to buy, and how to get the made parts. "
        "For each, it shows cost, schedule, performance and risk. It ends with six configurations side by side, "
        "and a recommendation.")

    lo, hi = F("pr266.cost")
    add("why", "intro",
        f"The full machine costs {usd_range(lo, hi)} and takes months; the fast track aims for weeks",
        "split",
        dict(path=ev("machine-pr266-full-machine.png"), ratio=0.50,
             facts=[dict(label="PR 266's full machine (the reference)", value=usd_range(lo, hi),
                         note="parts list, low to high"),
                    dict(value=f"{F('pr266.weeks')[0]:g}–{F('pr266.weeks')[1]:g} weeks",
                         note=f"to an assembled machine with a used laser; {F('pr266.shop_h')} shop hours"),
                    dict(value="12–15 weeks", note="for a new laser alone to arrive")]),
        f"The reference is the full machine designed in pull request 266. Its parts list comes to {say_k(lo, hi)}. "
        "Bought new, its laser alone takes 12 to 15 weeks to arrive. With a used laser, the shop work still takes "
        "about ten weeks. The fast track is a smaller machine built from parts that ship within days, "
        "and everything it buys carries over to the full machine.")

    add("answer", "intro", "The short answer, before the evidence", "tiles", figs.answer_tiles(),
        figs.answer_narration())

    # ------------------------------------------------------------------------------------------ 1 the machine
    add("ft0", "machine", "FT-0: the used laser chain over a heated plate lays single tracks", "clip",
        dict(clip="ft0", placeholder_s=26),
        synced("ft0", [
            (None, "The fast track grows in stages, and each stage is a working machine. FT-0 is the first. "
                   "The used laser, scan head and lens sit over a stainless steel box, and the beam enters through "
                   "a window in its lid."),
            ("plate", "Inside is a heated 40 millimeter plate. Powder is spread over it by hand."),
            (None, "FT-0 lays single tracks and single-layer pads. That proves the used laser chain while the "
                   "sellers' return windows are still open."),
        ]))

    add("ft1", "machine", "FT-1 adds a piston stage, a recoater and a hopper: it builds coupons", "clip",
        dict(clip="ft1", placeholder_s=30),
        synced("ft1", [
            ("piston stage", "FT-1 adds two stock linear stages. The first goes under the box and lowers the plate "
                             "one layer at a time."),
            ("recoater stage", "The second goes inside the box. It carries a small hopper and a blade across "
                               "the bed to spread each layer."),
            (None, "With these, the machine builds coupons up to 15 millimeters tall on the 40 millimeter plate."),
        ]))

    add("t3", "machine", "FT-1T3 swaps the bed: three tensile bars a build", "clip",
        dict(clip="t3", placeholder_s=24),
        synced("t3", [
            (None, "The three-bar bed is a swap, not a new machine. The round bed comes out."),
            ("three-bar", "A 112 by 51 millimeter plate in its own heated block goes in, on a longer recoater "
                          "stage. One build then makes three sub-size tensile bars."),
        ]))

    add("ft1v", "machine", "FT-1V carries the same bed into a vacuum cube: under 100 ppm oxygen", "clip",
        dict(clip="ft1v", placeholder_s=24),
        synced("ft1v", [
            (None, "FT-1V keeps the deck, the bed and the recoater, and carries them as one cassette into a stock "
                   "vacuum cube."),
            (None, f"Pumping the cube down before filling it with argon brings oxygen under {F('o2.cube')} parts "
                   f"per million. The purged box sits between {F('o2.box')[0]} and {F('o2.box')[1]:,}. "
                   "The cube takes only the 40 millimeter bed, because the longer stage does not fit."),
        ]))

    add("machine-cost", "machine", figs.machine_cost_title(), "chart",
        dict(fn="range_bars", args=figs.machine_cost_args()), figs.machine_cost_narration())

    add("machine-weeks", "machine", figs.machine_weeks_title(), "chart",
        dict(fn="range_bars", args=figs.machine_weeks_args()), figs.machine_weeks_narration())

    add("machine-what", "machine", "The bed sets what a build makes; the enclosure sets the oxygen level", "table",
        figs.machine_table(),
        "The stages differ in what one build makes, and in the oxygen level. The purged box is in the range that "
        "commercial machines use for aluminum. Only the cube and the full machine go lower.")

    # ------------------------------------------------------------------------------------------ 2 the laser
    add("laser-need", "laser",
        f"Every laser option must be single-mode: a {F('spot_um')} µm spot through the f = 254 mm lens", "split",
        dict(path=ev("machine-s1.png"), ratio=0.52,
             facts=[dict(label="Spot at the bed", value=f"{F('spot_um')} µm",
                         note="5 mm beam, M² 1.1, used f = 254 mm lens"),
                    dict(label="Starting set, AlSi10Mg", value=f"{F('start.P')} W at {F('start.v')} m/s",
                         note="0.10 mm hatch, 30 µm layers"),
                    dict(label="So the laser needs", value="single mode, 300 W or more")]),
        "The laser choice starts from the optics. The used scan head and its 254 millimeter lens focus a "
        f"5 millimeter single-mode beam to a {F('spot_um')} micron spot. The starting point for the aluminum alloy "
        f"is {F('start.P')} watts at {F('start.v')} meters per second. So the laser has to be single-mode, "
        "and it should give about 300 watts or more.")

    add("laser-l1", "laser",
        f"The planned used 400 W IPG still shows in stock at its seller: about {usd(F('L1.price'))}", "image",
        dict(path=ev("laser-L1-ipg-ylr400-oco.png"), border=True,
             chips=["400 W, single-mode", "200–240 V, 10 A", "probably water-cooled", "30-day guarantee"]),
        "The planned laser is a used 400 watt IPG. Its eBay listing ended on December 6. But the seller's own store "
        f"still showed the same unit in stock today, at about {say_usd(F('L1.price'))}, with a 30-day guarantee. "
        "It needs a 200 to 240 volt supply, and it is probably water-cooled, so it also needs a chiller.")

    add("laser-used", "laser",
        f"If that unit is gone, used 400–500 W alternatives cost {usd(F('L1d.price'))} to {usd(F('L1c.price'))}",
        "images",
        dict(items=[
            dict(path=ev("laser-L1c-ipg-ylr500ac-laserresale.png"), label=f"500 W, air-cooled: {usd(F('L1c.price'))}",
                 note="no chiller; no warranty; new collimator", border=True, highlight=True),
            dict(path=ev("laser-L1d-ipg-ylr400-ebay-houston.png"), label=f"400 W, same model: {usd(F('L1d.price'))}",
                 note="14-day returns; no fiber in the photos", border=True),
        ]),
        "If that unit is gone, the search's best fit is a used 500 watt air-cooled IPG at "
        f"{say_usd(F('L1c.price'))}. It needs no chiller, but it has no warranty, and it needs a different "
        f"collimator. A second 400 watt unit of the planned model is {say_usd(F('L1d.price'))}, "
        "but its photos show no delivery fiber, and only the maker can fit one.")

    add("laser-200", "laser",
        f"The 200 W backup costs about {usd(F('L1b.price'))}, has 30-day returns and should run on 120 V", "split",
        dict(path=ev("laser-L1b-ipg-ylr200-cad.png"), ratio=0.50,
             facts=[dict(label="Used IPG, 200 W, refurbished", value=usd(F("L1b.price")), note="30-day returns"),
                    dict(label="Supply", value="110–230 V", note="by the older data sheet: confirm on the label"),
                    dict(label="Later", value="swap in a 500 W laser",
                         note="same head, lens, card and wiring")]),
        f"The backup is a refurbished 200 watt laser of the same family, at about {say_usd(F('L1b.price'))} with "
        "30-day returns. Its data sheet gives a 110 to 230 volt supply, so it should run from a 120 volt circuit. "
        "It can start the machine now, and a 500 watt laser can replace it later without changing the scan head, "
        "the lens or the control card.")

    add("laser-prc", "laser", "Three PRC makers sell new 500 W single-mode lasers, by quote only", "images",
        dict(items=[
            dict(path=ev("laser-prc-max-elite-500.png"), label="Maxphotonics Elite MFSC 500",
                 note="M² ≤ 1.1, 10 µm core", border=True),
            dict(path=ev("laser-prc-raycus-rfl-c500am.png"), label="Raycus RFL-C500AM",
                 note="M² < 1.1, for metal printing", border=True),
        ]),
        "Sterling allowed PRC-made parts this morning. Three makers sell a new 500 watt laser built for metal "
        "printing, with the beam quality this design needs. All three are water-cooled, run on 220 volts, and are "
        "sold by quote. So their price, duty and lead time are not known yet.")

    a = F("L1v1.amps")
    add("laser-120", "laser", "On 120 V the choice is an air-cooled 300 W laser: no chiller, no new circuit", "image",
        dict(path=ev("laser-120v-ipg-ylr-supply-table.png"), border=True,
             chips=["300 W, air-cooled", f"100–240 V, about {a:g} A at 120 V", "new: by quote",
                    f"used, from abroad: about {usd(F('L1v2.price'))}, as is"]),
        "The last group runs from a standard 120 volt circuit. IPG's air-cooled 300 watt model takes 100 to 240 "
        f"volts and draws about {a:g} amps. It needs no chiller and no new circuit. New, it is sold by quote, "
        f"probably {F('L1v1.lead_weeks')[0]} to {F('L1v1.lead_weeks')[1]} weeks. A used one from abroad is about "
        f"{say_usd(F('L1v2.price'))} delivered, sold as is.")

    for s in figs.process_slides():
        add(**s)

    # ------------------------------------------------------------------------------------------ 3 power
    add("cb154", "power", "CB 154 has 120 V outlets but no 208/240 V circuit planned for a laser", "tiles",
        dict(tiles=[
            dict(label="120 V, 20 A circuits", value="there today", note="one planned for the Mastrex MX120"),
            dict(label="208/240 V for a laser", value="none planned",
                 note="a Facilities request; no published turnaround", highlight=True),
            dict(label="Two-pole circuit 1PA-3,5", value="may be free",
                 note="the old heat exchanger's: ask Facilities on day 0"),
        ], foot="Source: day0/cb154-facility.md"),
        "The room matters as much as the laser. The lab, CB 154, has 120 volt circuits. But no 208 or 240 volt "
        "circuit is planned there for a laser. One two-pole circuit, which fed an old heat exchanger, may be free. "
        "If it is not, Facilities has to install one, and that request has no published turnaround.")

    add("amps", "power", figs.amps_title(), "chart", dict(fn="bars", args=figs.amps_args()), figs.amps_narration())

    add("chiller", "power",
        "Only the 200 and 300 W lasers avoid a new circuit; only the air-cooled ones avoid a chiller", "table",
        figs.cooling_table(),
        "So the circuit and the cooling come with the laser. The planned 400 watt laser and the new 500 watt ones "
        "need a new 208 or 240 volt circuit, and a chiller: "
        f"{say_range(*F('chiller.price'))}, one more circuit, and plumbing to maintain. The 200 watt backup should "
        "run on 120 volts, but it probably needs the chiller too. Only the 300 watt laser needs neither.")

    # ------------------------------------------------------------------------------------------ 4 made parts
    add("flat", "parts",
        f"The flat redesign makes {F('pieces.flat')} of the {F('pieces.total')} made pieces from laser-cut plate",
        "clip", dict(clip="flat", placeholder_s=24),
        synced("flat", [
            (None, f"The machine needs {F('pieces.total')} made pieces. As first designed, every one is machined "
                   "in the BYU shop."),
            (None, f"The flat redesign rebuilds {F('pieces.flat')} of them from laser-cut plate, stacked and "
                   "pinned. A vendor cuts them in days, and the shop only finishes the fits and the threads."),
        ]))

    add("hours", "parts", figs.hours_title(), "chart", dict(fn="bars", args=figs.hours_args()),
        figs.hours_narration())

    add("quotes", "parts", "Four vendors priced the pieces online from the models", "images",
        dict(items=[
            dict(path=ev("quote-oshcut-flat-set.png"), label="OSH Cut: the flat set", note="rush ships in 2 days",
                 border=True),
            dict(path=ev("quote-jlccnc-batch1.png"), label="JLCCNC: 19 machined pieces", note="made in China",
                 border=True),
        ]),
        figs.quotes_narration())

    add("routes", "parts", figs.routes_title(), "table", figs.routes_table(), figs.routes_narration())

    add("cards", "parts",
        f"Card limits: {usd(F('card.purchase'))} a purchase, {usd(F('card.month'))} a month; three orders need "
        "more", "tiles",
        figs.cards_tiles(), figs.cards_narration())

    # ------------------------------------------------------------------------------------------ 5 schedule
    add("gantt", "schedule", figs.gantt_title(), "chart", dict(fn="gantt", args=figs.gantt_args()),
        figs.gantt_narration())

    add("first-coupons", "schedule", figs.fc_title(), "chart", dict(fn="range_bars", args=figs.fc_args()),
        figs.fc_narration())

    add("three-weeks", "schedule",
        f"Three calendar weeks hold {F('days.in3wk')} working days; the shortest path needs {F('days.path')}",
        "tiles",
        dict(tiles=[
            dict(label="Order day", value="Mon Dec 14"),
            dict(label="The 3-week mark", value="Mon Jan 4", note=f"{F('days.in3wk')} BYU working days later"),
            dict(label="Shortest path to first coupons", value=f"{F('days.path')} working days",
                 note=f"{FA.date_s(F('fc.flat2'), dow=True)} at the earliest", highlight=True),
        ], foot="FT-0's first tracks can fall inside the three weeks; FT-1's first coupons cannot."),
        f"The three-week mark is January 4. With the holiday closure, those three weeks hold only "
        f"{F('days.in3wk')} BYU working days, and the shortest path to first coupons needs {F('days.path')}. "
        "So first coupons inside three weeks is out of reach on any route. First tracks on FT-0 are possible.")

    # ------------------------------------------------------------------------------------------ 6 simulations
    for s in figs.sim_slides():
        add(**s)

    # ------------------------------------------------------------------------------------------ 7 risks
    add("risks", "risk", "Four risks can move the date; each has an early check", "table", figs.risk_table(),
        figs.risk_narration())

    # ------------------------------------------------------------------------------------------ 8 decide
    for s in figs.decide_slides():
        add(**s)

    return S


if __name__ == "__main__":
    ss = slides()
    words = sum(len(p["text"].split()) for s in ss for p in passages(s))
    print(f"{len(ss)} slides, {words} words of narration (about {words / 2.55 / 60:.1f} min of speech)")
    for s in ss:
        print(f"  {s['chapter']:9s} {s['id']:16s} {s['kind']:6s} {s['title'][:100]}")
    if MISSING:
        print("missing evidence:", sorted(set(MISSING)))
