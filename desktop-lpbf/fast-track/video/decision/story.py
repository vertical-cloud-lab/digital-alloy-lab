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
    ("risk", "What is still open, and the risks"),
    ("decide", "Six configurations and the recommendation"),
]


def ev(name: str) -> str:
    p = EV / name
    if not p.exists():
        MISSING.append(name)
    return str(p)


def clip_steps(name: str):
    """The clip's measured steps, once it is rendered (json and mp4): until then its passages run in order."""
    p = ANIM / f"{name}.json"
    mp4, done = FA.SCRATCH / "anim" / f"{name}.mp4", FA.SCRATCH / "anim" / f"{name}.DONE"
    if not (p.exists() and mp4.exists() and done.exists()) or done.stat().st_mtime < mp4.stat().st_mtime - 5:
        return []
    return json.loads(p.read_text()).get("steps", [])


LEAD_IN = 0.5        # s: a clip whose first step starts later than this has a lead-in (compose.py plays it uncaptioned)


def synced(name: str, passages):
    """Narration for a clip: (match, text) pairs, each tied to the first step whose label contains `match`
    (None: not tied to a step; "@start": the clip's lead-in, "@last": its last step). Before the clip exists the
    passages just run in order."""
    steps = clip_steps(name)
    out = []
    for match, text in passages:
        sid = None
        if match == "@last" and steps:
            sid = steps[-1]["id"]
        elif match == "@start":                         # spoken while the clip leads in, before its first step
            sid = "@start" if steps and steps[0].get("t_start", 0.0) > LEAD_IN else None
        elif match:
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
        dict(kicker="Desktop LPBF fast track · PR 294 · 2026-12-12",
             big="Which machine, which laser, and which way to make the parts?",
             small="Cost, schedule, performance and risk for each option, six configurations side by side, "
                   "and a recommendation."),
        "This video compares the options for a desktop laser powder bed fusion machine that can work within "
        "weeks: which machine, which laser, and how to make the parts. It ends with a recommendation.")

    lo, hi = F("pr266.cost")
    ulo, uhi = F("pr266.cost_used")
    wlo, whi = F("pr266.weeks")
    add("why", "intro",
        f"The full machine costs {usd_range(lo, hi)} and prints {wlo:g} to {whi:g} weeks after its design freeze; "
        "the fast track aims for weeks from today",
        "split",
        dict(path=ev("machine-pr266-full-machine.png"), ratio=0.50,
             facts=[dict(label="PR 266's full machine (the reference)", value=usd_range(lo, hi),
                         note=f"parts list, all new; {usd_range(ulo, uhi)} with used parts"),
                    dict(value=f"{wlo:g}–{whi:g} weeks",
                         note="from the design freeze to first prints: used laser to new laser"),
                    dict(value=f"{F('pr266.shop_h')} shop hours", note="74 machined parts")]),
        f"The reference is the full machine from pull request 266: {say_k(lo, hi)}, with first prints {wlo:g} to "
        f"{whi:g} weeks after its design freeze. The fast track is a smaller machine, built from parts that ship "
        "in days.")

    add("answer", "intro", "The short answer, before the evidence", "tiles", figs.answer_tiles(),
        figs.answer_narration())

    # ------------------------------------------------------------------------------------------ 1 the machine
    add("ft0", "machine", "FT-0: the used laser chain over a heated plate lays single tracks", "clip",
        dict(clip="ft0", placeholder_s=22),
        synced("ft0", [
            (None, "The fast track grows in stages, and each stage works."),
            ("@start", "In FT-0, the used laser, scan head and lens sit over a steel box, and the beam enters "
                       "through a window in the lid."),
            ("plate", "Inside, a heated 40 millimeter plate goes into its well on a rod."),
            ("nozzle", "A slot nozzle and a collector carry an argon sheet across the bed."),
            ("spreader", "Powder is spread by hand. FT-0 lays single tracks and pads, which proves the used laser "
                         "chain while the sellers' return windows are still open."),
        ]))

    add("ft1", "machine", "FT-1 adds a piston stage, a recoater and a hopper: it builds coupons", "clip",
        dict(clip="ft1", placeholder_s=26),
        synced("ft1", [
            ("rod-end", "FT-1 adds two stock linear stages."),
            ("piston stage", "The first goes under the box, and lowers the plate one layer at a time."),
            ("recoater stage", "The second carries a small hopper and a blade across the bed."),
            ("hopper", "Now the machine builds coupons up to 15 millimeters tall."),
        ]))

    add("t3", "machine", "FT-1T3 swaps the bed: three tensile bars a build", "clip",
        dict(clip="t3", placeholder_s=20),
        synced("t3", [
            ("@start", "The three-bar bed is a swap, not a new machine."),
            ("lifts out", "The round bed comes out: first the plate, then its well block."),
            ("three-bar well block", "A longer well block goes in, with its own nozzle and collector."),
            ("heater plate", "Its plate is 112 by 51 millimeters."),
            ("longer hopper", "With a longer hopper, one build makes three sub-size tensile bars."),
        ]))

    add("ft1v", "machine", "FT-1V moves the bed into a vacuum cube to get under 100 ppm oxygen", "clip",
        dict(clip="ft1v", placeholder_s=20,                 # the step's own label needs two caption lines
             captions={"ft1v-1": "The cassette (deck, bed, recoater and hopper) is carried in through the door"}),
        synced("ft1v", [
            ("@start", "FT-1V swaps the box for a stock vacuum cube."),
            ("cassette", "A smaller deck carries the 40 millimeter bed and a recoater in through the door, as one "
                         "cassette. The three-bar bed does not fit."),
            ("@last", f"Pumping down before the argon fill should bring oxygen under {F('o2.cube')} parts per "
                      f"million, against {F('o2.box')[0]} to {F('o2.box')[1]:,} in the purged box."),
        ]))

    add("machine-cost", "machine", figs.machine_cost_title(), "chart",
        dict(fn="range_bars", args=figs.machine_cost_args()), figs.machine_cost_narration())

    # ------------------------------------------------------------------------------------------ 2 the laser
    add("laser-need", "laser",
        f"Every laser option must be single-mode: a {F('spot_um')} µm spot through the f = 254 mm lens", "split",
        dict(path=ev("machine-s1.png"), ratio=0.52,
             facts=[dict(label="Spot at the bed", value=f"{F('spot_um')} µm",
                         note="5 mm beam, M² 1.1, used f = 254 mm lens"),
                    dict(label="Starting set, AlSi10Mg", value=f"{F('start.P')} W at {F('start.v')} m/s",
                         note="0.10 mm hatch, 30 µm layers"),
                    dict(label="So the laser needs", value="single mode; 300 W is enough")]),
        "The optics set what the laser needs. The used scan head and its 254 millimeter lens focus a "
        f"single-mode beam to a {F('spot_um')} micron spot, and the starting set for aluminum uses "
        f"{F('start.P')} watts. So the laser must be single-mode, and 300 watts is enough.")

    add("laser-l1", "laser",
        f"The planned used 400 W IPG still shows in stock at its seller: about {usd(F('L1.price'))}", "image",
        dict(path=ev("laser-L1-ipg-ylr400-oco.png"), border=True,
             chips=["400 W, single-mode", "200–240 V, 10 A", "most likely water-cooled", "30-day guarantee"]),
        "The planned laser is a used 400 watt IPG. Its eBay listing ended on December 6, but the seller's own store "
        f"still showed it in stock on December 11: about {say_usd(F('L1.price'))}, with a 30-day guarantee. "
        "It needs 200 to 240 volts, and most likely a chiller.")

    add("laser-used", "laser",
        f"If that unit is gone, used 400–500 W alternatives cost {usd(F('L1d.price'))} to {usd(F('L1c.price'))}",
        "images",
        dict(items=[
            dict(path=ev("laser-L1c-ipg-ylr500ac-laserresale.png"), label=f"500 W, air-cooled: {usd(F('L1c.price'))}",
                 note="no chiller; no warranty; new collimator", border=True, highlight=True),
            dict(path=ev("laser-L1d-ipg-ylr400-ebay-houston.png"), label=f"400 W, same model: {usd(F('L1d.price'))}",
                 note="14-day returns; no fiber in the photos", border=True),
        ]),
        f"If it is gone, a used air-cooled 500 watt IPG is {say_usd(F('L1c.price'))}, with no warranty. "
        f"A second unit of the planned model is {say_usd(F('L1d.price'))}, but its photos show no delivery "
        "fiber.")

    add("laser-200", "laser",
        f"The 200 W backup costs about {usd(F('L1b.price'))}, has 30-day returns and should run on 120 V", "split",
        dict(path=ev("laser-L1b-ipg-ylr200-cad.png"), ratio=0.50,
             facts=[dict(label="Used IPG, 200 W, refurbished", value=usd(F("L1b.price")), note="30-day returns"),
                    dict(label="Supply", value="110–230 V", note="by the older data sheet: confirm on the label"),
                    dict(label="Later", value="swap in a stronger laser",
                         note="same head, lens, card and wiring")]),
        f"The backup is a refurbished 200 watt laser of the same family: about {say_usd(F('L1b.price'))}, with "
        "30-day returns. Its data sheet gives 110 to 230 volts, so it should run on 120: its label will tell. "
        "A stronger laser can replace it later.")

    add("laser-prc", "laser", "Three PRC makers sell new 500 W single-mode lasers, by quote only", "image",
        dict(path=ev("laser-prc-max-elite-500.png"), border=True,
             chips=["Maxphotonics Elite MFSC 500", "M² ≤ 1.1, 10 µm core", "water-cooled, 220 V"]),
        ["PRC-made parts are now allowed. Three makers sell a new 500 watt single-mode laser for metal printing.",
         "All are water-cooled and sold by quote: no price or lead time yet."],
        beats=[dict(path=ev("laser-prc-raycus-rfl-c500am.png"),
                    chips=["Raycus RFL-C500AM", "M² < 1.1, 14 µm core", "also: Huaray YFCW500"])])

    a = F("L1v1.amps")
    add("laser-120", "laser", "On 120 V the choice is an air-cooled 300 W laser: no chiller, no two-pole circuit",
        "image",
        dict(path=ev("laser-120v-ipg-ylr-supply-table.png"), border=True,
             chips=["300 W, air-cooled", f"100–240 V, about {a:.0f} A at 120 V", "new: by quote",
                    f"used, from abroad: about {usd(F('L1v2.price'))}, as is"]),
        "The last group runs on an ordinary 120 volt circuit. IPG's air-cooled 300 watt laser draws about "
        f"{a:.0f} amps: no chiller, and no two-pole circuit. The sourcing run recommends it, unless the two-pole circuit "
        f"is confirmed soon. But new, it is by quote, probably {F('L1v1.lead_weeks')[0]} to "
        f"{F('L1v1.lead_weeks')[1]} weeks out, and the one used unit is abroad, sold as is.")

    for s in figs.process_slides():
        add(**s)

    # ------------------------------------------------------------------------------------------ 3 power
    add("cb154", "power", "CB 154 has 120 V outlets but no 208/240 V circuit planned for a laser", "tiles",
        dict(tiles=[
            dict(label="120 V, 20 A circuits", value="six, all assigned",
                 note="to the Mastrex MX120 and five instruments; a laser needs one of its own"),
            dict(label="208/240 V for a laser", value="none planned",
                 note="a Facilities request; no published turnaround", highlight=True),
            dict(label="Two-pole circuit 1PA-3,5", value="may be free",
                 note="put in for the atomizer's heat exchanger, which plugs into the atomizer"),
        ], foot="Source: day0/cb154-facility.md"),
        "The room matters as much as the laser. CB 154 has six 120 volt, 20 amp circuits, each assigned to an "
        "instrument, and no 208 or 240 volt circuit "
        "planned for a laser. One two-pole circuit was put in for the atomizer's heat exchanger, which plugs "
        "into the atomizer instead, so it may be free. If not, Facilities must install one.")

    add("chiller", "power", figs.cooling_title(), "table", figs.cooling_table(), figs.cooling_narration())

    # ------------------------------------------------------------------------------------------ 4 made parts
    flat_title = f"The flat redesign makes {F('pieces.flat')} of the {F('pieces.total')} made pieces from laser-cut plate"
    if clip_steps("flat") and (FA.SCRATCH / "anim" / "flat.mp4").exists():
        flat_kind, flat_spec = "clip", dict(clip="flat", placeholder_s=20)
    else:                                   # no flat clip rendered: the flat study's 55 DXF layers at one scale
        flat_kind, flat_spec = "image", dict(path=ev("flat-dxf-layers.png"),
                                             chips=["the 55 laser-cut layers, drawn to one scale from flat/out/dxf",
                                                    "dashed: bend lines"])
    add("flat", "parts", flat_title, flat_kind, flat_spec,
        synced("flat", [
            (None, f"The machine needs {F('pieces.total')} made pieces, each machined in the BYU shop as first "
                   "designed."),
            (None, f"The flat redesign makes {F('pieces.flat')} of them from laser-cut plate, bent or stacked. "
                   "A vendor cuts and taps them in days, and the shop still machines the bores and the turned "
                   "parts."),
        ]))

    add("hours", "parts", figs.hours_title(), "chart", dict(fn="bars", args=figs.hours_args()),
        figs.hours_narration())

    add("quotes", "parts", "The pieces were priced online, from the models, at four vendors", "image",
        dict(path=ev("quote-oshcut-flat-set.png"), border=True,
             chips=["OSH Cut cart: FT-1's flat set, cutting only", "with taps and bends: about $2,500 at rush"]),
        figs.quotes_narration(),
        beats=[dict(path=ev("quote-sendcutsend-cnc-MK-03.png"),
                    chips=["SendCutSend CNC: one machined shape", "no fits or threads in the price"]),
               dict(path=ev("quote-jlccnc-batch1.png"),
                    chips=["JLCCNC: 10 of its 19 machined pieces", "made in China"])])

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
        f"The three-week mark is January 4. With the holiday closure, those weeks hold only "
        f"{F('days.in3wk')} working days, and the shortest path to first coupons needs {F('days.path')}. "
        "So first coupons are out of reach by then, but FT-0's first tracks are not.")

    # ------------------------------------------------------------------------------------------ 6 simulations
    for s in figs.sim_slides():
        add(**s)

    # ------------------------------------------------------------------------------------------ 7 risks
    open_ = figs.open_slide()
    if open_:
        add(**open_)
    add("risks", "risk", "Four more risks can move the date; each has an early check", "table", figs.risk_table(),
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
