"""ISO 13849-1 estimate of the lid function's Performance Level for the bought chain (issue #392).

The safety run's gate takes `interlocks.achieved_pl` as the designer's estimate: its baseline sets "d", and its fix
for LAS-07 reads "estimate the achieved PL for the lid function (one D4NS with fault exclusion + G9SE-201 -> PL d) and
record it". This works the estimate through, subsystem by subsystem:

    input (the lid's two-channel tongue switch) -> logic (safety relay) -> output (what stops emission)

Method and numbers, with where each comes from (ISO 13849-1 itself is paywalled and wasn't read):
- IFA Report 2/2017e, "Functional safety of machine controls - Application of EN ISO 13849" (DGUV, free PDF,
  https://publikationen.dguv.de/widgets/pdf/download/article/4150, opened, not committed):
  formula (7) MTTFD = B10D / (0.1 nop) and (8) T10D = B10D / nop; Table 6.3's classes (low 3-10, medium 10-30, high
  30-100 years) and the cap of 100 years per channel for Categories B to 3 (2,500 for Category 4); formula (D.8) to
  symmetrize two channels; formula (5) and Table 6.7: a series of subsystems is limited by its lowest PL, and PLlow d
  with Nlow <= 3 gives d; Examples 17 and 18 (guards, Category 3, PL d): Category 3 with "high" MTTFD and only "low"
  DCavg gives 1.6-2.1e-7 per hour, PL d, with 65 CCF points (separation 15, overvoltage 15, environment 25 + 10) and
  a reasoned fault exclusion for breakage of a one-actuator switch; contactors credited with mirror contacts
  (IEC 60947-4-1 Annex F) read back by the safety module, DC 99 %, B10D = 2 x electrical durability.
- IDEM INCH B10D: AutomationDirect's IDEM catalogue section
  (https://cdn.automationdirect.com/static/specs/ideminchsafetyswitch.pdf): 2.5 or 1.5 million operations at 100 mA
  (the text extract doesn't show which column is the INCH's, so the lower is used). Omron's D4NS sheet was blocked
  (HTTP 403), so the D4NS isn't computed; it gets the same treatment from its own B10D.
- DCavg of the series chain: at most Medium for FT-1's two guards (ISO/TR 24119's simplified method through
  Kasprzyczak 2023, edison/series-fault-masking/).
- Relays: PL e / Category 4 by their makers (G9SE-201 through the safety run; Dold LG5925 instructions; Banner SC10-2).
- Output: no IPG document found gives a category, PL or reliability figure for the YLR's interlock loops
  (search 2026-12-12; the loops' behavior comes from the YLR guide in ftctl/interlock.py).
- Contactors: Schneider TeSys D LC1D09BD (Digi-Key, read 2026-12-12: 9 A AC-3, 24 V DC coil, 1 NO + 1 NC); Schneider's
  FAQ FA136111 (https://www.se.com/uk/en/faqs/FA136111, opened): TeSys D contactors "incorporate N/C mirror contacts"
  under IEC 60947-4-1. Check which terminal is the mirror contact on the data sheet.
Estimates (no source): the operations per year, and the contactor's electrical durability (IFA's examples use 1.0 to
1.3 million AC-3 operations from makers' data; 1.0 million is taken here).

    python3 pl_estimate.py   -> out/pl-estimate.json, out/pl-estimate.md
"""
from __future__ import annotations

import json
import os

import hours

HERE = os.path.dirname(os.path.abspath(__file__))
PL_ORDER = "abcde"
# PFHD bands per PL (IFA Report Table 6.1): a 1e-5..1e-4, b 3e-6..1e-5, c 1e-6..3e-6, d 1e-7..1e-6, e 1e-8..1e-7
PL_BAND = {"a": (1e-5, 1e-4), "b": (3e-6, 1e-5), "c": (1e-6, 3e-6), "d": (1e-7, 1e-6), "e": (1e-8, 1e-7)}

# Operations per year (estimates): the lid opened up to 20 times a working day (the gate's F1 says about once a
# build), 250 days; the contactors cycle once per lid opening.
DAYS, LID_PER_DAY = 250, 20
NOP_LID = DAYS * LID_PER_DAY
B10D_INCH = 1.5e6            # IDEM catalogue: 2.5 or 1.5 million at 100 mA; the lower
B10_CONTACTOR = 1.0e6        # electrical durability, estimate (IFA's examples: 1.0-1.3 million from makers)
B10D_CONTACTOR = 2 * B10_CONTACTOR   # IFA: 50 % of failures dangerous, B10D = 2 x B10
CAP = {3: 100.0, 4: 2500.0}


def mttfd_from_b10d(b10d: float, nop: float) -> float:
    """IFA formula (7)."""
    return b10d / (0.1 * nop)


def t10d(b10d: float, nop: float) -> float:
    """IFA formula (8): years until 10 % have failed dangerously."""
    return b10d / nop


def symmetrize(c1: float, c2: float) -> float:
    """IFA formula (D.8)."""
    return 2.0 / 3.0 * (c1 + c2 - 1.0 / (1.0 / c1 + 1.0 / c2))


def mttfd_class(m: float) -> str:
    return "low" if m < 10 else "medium" if m < 30 else "high"


def combine(pls):
    """IFA Table 6.7: the PL of subsystems in series from PLlow and Nlow."""
    if any(p is None for p in pls):
        return None
    low = min(pls, key=PL_ORDER.index)
    n = sum(1 for p in pls if p == low)
    limit = {"a": 3, "b": 2, "c": 2, "d": 3, "e": 3}[low]
    if n <= limit:
        return low
    return None if low == "a" else PL_ORDER[PL_ORDER.index(low) - 1]


def contactor_stage_hours():
    """Two contactors in a small box on the laser's cord: L and N through each (8 ends), coils (4), mirror contacts
    (4), inlet, outlet and PE (8): 24 conductor ends, 4 devices (2 contactors, inlet, outlet), one 24 V cable to the
    relay made at BYU, and a feedback and drop test, at hours.py's rates (estimates)."""
    r = hours.RATE
    fixed = (0.5, 1.0, 2.0)
    return tuple(round(24 * r["term"][k] + 4 * r["device"][k] + 1 * r["cable_made"][k] + fixed[k], 1)
                 for k in range(3))


def estimate():
    m_sw = mttfd_from_b10d(B10D_INCH, NOP_LID)
    m_k = mttfd_from_b10d(B10D_CONTACTOR, NOP_LID)
    inp = dict(
        what="the lid's tongue switch: two positive-opening NC contacts, one actuator (IDEM INCH-3 here; the D4NS "
             "the same way from its own B10D)",
        category=3, b10d=B10D_INCH, nop_per_year=NOP_LID,
        mttfd_per_contact_years=round(m_sw), t10d_years=round(t10d(B10D_INCH, NOP_LID)),
        mttfd_per_channel_years=min(m_sw, CAP[3]), mttfd_class=mttfd_class(min(m_sw, CAP[3])),
        dc_avg="medium (90-99 %), ISO/TR 24119's cap for two guards in one series chain; 99 % for the lid alone",
        ccf="65 points needed: separation 15, overvoltage protection 15, environment 25 + 10 (as IFA's examples)",
        fault_exclusion="breakage of the single actuator (tongue), reasoned as in IFA Example 17 (guard 2)",
        pl="d",
        why="Category 3, MTTFD high, DCavg medium: at least the bar chart's PL d. IFA Example 18 reaches PL d "
            "(1.6e-7 per hour) at Category 3 with MTTFD high and DCavg only low, as does Example 17's output stage")
    logic = dict(what="safety relay or controller: G9SE-201, LG5925 or SC10-2roe", pl="e",
                 why="PL e / Category 4 by its maker, so its PFHD is below 1e-7 per hour")
    outputs = {
        "YLR loops only (as drawn)": dict(
            pl=None,
            why="the YLR's two interlock loops end inside the laser; no IPG document found gives their category, "
                "PL or MTTFD, and two loops into one device aren't two independent channels unless its maker says "
                "so. A subsystem with no PL leaves the function's PL unknown (IFA formula 5 and Table 6.7)"),
        "YLR loops + IPG's written rating": dict(
            pl="d (if IPG states PL d or better)",
            why="if IPG states the loops' category and PFHD (or PL), the output subsystem takes that"),
        "YLR loops + two contactors with mirror contacts": dict(
            pl="d",
            mttfd_per_contactor_years=round(m_k), t10d_years=round(t10d(B10D_CONTACTOR, NOP_LID)),
            mttfd_per_channel_years=min(m_k, CAP[3]), dc="99 % (mirror contacts read back by the relay's "
                                                         "feedback loop)",
            why="two contactors in series in the laser's 120 V feed, opened by the relay, each with a mirror "
                "contact in its feedback loop, so a welded one blocks the next reset: Category 3 with MTTFD high "
                "and DC high, independent of the laser's internals (Category 4 also needs CCF and the 2,500-year "
                "cap; PL d is all the gate asks). The laser's loops still open too, as an extra measure"),
    }
    combos = {}
    for k, o in outputs.items():
        out_pl = None if o["pl"] is None else o["pl"][0]
        combos[k] = combine([inp["pl"], logic["pl"], out_pl])
    h = contactor_stage_hours()
    return dict(
        function="lid opened -> emission stops (LAS-07's guard function, PLr d by the safety run's risk graph)",
        input=inp, logic=logic, outputs=outputs, function_pl=combos,
        contactor_stage=dict(parts="2 x Schneider LC1D09BD (TeSys D, 9 A AC-3, 24 V DC coil, 1 NO + 1 NC; its NC "
                                   "auxiliary is a mirror contact, Schneider FAQ FA136111), a small box with an inlet "
                                   "and an outlet on the laser's cord",
                             byu_hours=h,
                             spare_output="needs a third safety output for the coils: the LG5925's third NO or the "
                                          "SC10-2roe's; the G9SE-201's two both drive the laser's loops"),
        notes=["The whole chain's DCavg is capped by series masking (ISO/TR 24119); the lid alone would be 99 %.",
               "The B10D values give MTTFD far above the 100-year cap, so the operations-per-year estimate doesn't "
               "change the result until the lid opens more than about "
               f"{int(B10D_INCH / (0.1 * CAP[3]) / DAYS)} times a working day, and the contactors' durability "
               f"doesn't matter above about {int(0.1 * CAP[3] * NOP_LID / 2):,} operations.",
               "IPG may say whether cutting the laser's mains at each lid opening is acceptable; if not, ask for "
               "the loops' rating instead."])


def write():
    e = estimate()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "pl-estimate.json"), "w", encoding="utf-8") as f:
        json.dump(e, f, indent=1)
        f.write("\n")
    i, lg, h = e["input"], e["logic"], e["contactor_stage"]["byu_hours"]
    rows = "\n".join(f"| {k} | {o['pl'] or 'unknown'} | {e['function_pl'][k] or 'unknown'} | {o['why']} |"
                     for k, o in e["outputs"].items())
    md = f"""# The lid function's Performance Level, estimated (ISO 13849-1, IFA method)

Generated by [`pl_estimate.py`](../pl_estimate.py); sources and estimates are listed in its docstring.

Function: {e['function']}.

| Subsystem | What | PL | Why |
|---|---|---|---|
| Input | {i['what']} | {i['pl']} | {i['why']}. B10D {i['b10d']:,.0f} at {i['nop_per_year']:,} operations a year (estimate): MTTFD {i['mttfd_per_contact_years']:,} years a contact, capped at 100 ({i['mttfd_class']}); T10D {i['t10d_years']} years. DCavg {i['dc_avg']}. CCF: {i['ccf']}. Fault exclusion: {i['fault_exclusion']} |
| Logic | {lg['what']} | {lg['pl']} | {lg['why']} |

| Output | Output PL | Function PL (IFA Table 6.7) | Why |
|---|---|---|---|
{rows}

Contactor stage: {e['contactor_stage']['parts']}; BYU hours {h[0]} / {h[1]} / {h[2]} (low / expected / high, hours.py
rates, estimates). It {e['contactor_stage']['spare_output']}.

Notes:
""" + "\n".join(f"- {n}" for n in e["notes"]) + "\n"
    with open(os.path.join(HERE, "out", "pl-estimate.md"), "w", encoding="utf-8") as f:
        f.write(md)
    return e


if __name__ == "__main__":
    e = write()
    for k, v in e["function_pl"].items():
        print(f"{k:50s} function PL {v or 'unknown'}")
    print("contactor stage hours", e["contactor_stage"]["byu_hours"])
