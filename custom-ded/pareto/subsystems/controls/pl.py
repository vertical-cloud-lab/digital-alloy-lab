"""ISO 13849-1 Performance Level of CuDED-1's laser-enable function, per interlock bundle (simplified method; estimate).

The safety function: opening the chamber door (or pressing an e-stop, turning the key, losing cooling or room O2)
stops emission and keeps it stopped until a manual reset. It runs input (door switches) -> logic (safety relay or
controller) -> output (what stops emission). Method, as in PR 294's LPBF study (be8d2944
desktop-lpbf/pareto/controls/pl_estimate.py), from the IFA's guide to ISO 13849-1 (IFA Report 2/2017e, free PDF:
https://publikationen.dguv.de/widgets/pdf/download/article/4150; the standard itself is paywalled and wasn't read):

- each subsystem's PL from its Category, its channels' MTTFD class and its DCavg, with the conservative reading of
  the standard's Figure 5 below (Category 3 is credited at most PL d, Category 4 with high DCavg PL e);
- subsystems in series by Table 6.7: the lowest PL, lowered by one step if more than 3 (PL d or e) or 2 (PL b or c)
  subsystems share it;
- DCavg of contacts wired in one series string: Medium at best, from ISO/TR 24119's simplified method as read through
  Edison (PR 294, edison/series-fault-masking/answer.md, quoting Kasprzyczak 2023, doi:10.5604/01.3001.0053.9063);
  each device on its own input of a configurable relay, or coded switches with OSSD outputs: High;
- MTTFD: tongue and guard-locking switches from B10D of 1.5-2 million operations (IDEM catalogue via PR 294; Omron
  not read) at 250 days x 10 door openings a day (estimate) = 600-800 years per contact, capped at 100 years
  (Category 3) or 2,500 years (Category 4): "high"; IDEM BPZ coded switch MTTFd 771 years (AutomationDirect sheet,
  https://cdn.automationdirect.com/static/specs/idemzbarrel.pdf): "high"; contactors B10D 2 million (IFA examples,
  estimate): "high";
- output: the Raycus RFL-C1000's single interlock loop (one passive 5 V 20 mA loop, not latched; Raycus guide via
  https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf) has no published Category,
  PL or reliability figure, so it is not credited (Edison via PR 294: a laser's own loops can't be credited without
  the maker's declaration). One contactor in the laser's supply is Category 1 (well-tried, MTTFD high) = PL c. Two
  contactors in series with their mirror contacts read back by the relay (IEC 60947-4-1 Annex F) are Category 3 =
  PL d (IFA Example 10; Poisson et al. 2016, doi:10.1016/j.ress.2016.07.016, via Edison).

    python3 pl.py   -> prints the table; front.py imports function_pl()
"""

ORDER = "abcde"

# (category, DCavg class, MTTFD class) -> PL, conservative reading of ISO 13849-1 Figure 5
FIG5 = {
    ("B", "none", "low"): "a", ("B", "none", "medium"): "b", ("B", "none", "high"): "b",
    ("1", "none", "high"): "c",
    ("2", "low", "low"): "a", ("2", "low", "medium"): "b", ("2", "low", "high"): "c",
    ("2", "medium", "low"): "b", ("2", "medium", "medium"): "c", ("2", "medium", "high"): "d",
    ("3", "low", "low"): "b", ("3", "low", "medium"): "c", ("3", "low", "high"): "d",
    ("3", "medium", "low"): "c", ("3", "medium", "medium"): "d", ("3", "medium", "high"): "d",
    ("3", "high", "high"): "d",
    ("4", "high", "high"): "e",
}


def subsystem_pl(category, dc, mttfd):
    return FIG5.get((str(category), dc, mttfd))


def combine(pls):
    """IFA Table 6.7 (ISO 13849-1 Table 11): PL of subsystems in series."""
    if any(p is None for p in pls):
        return None
    low = min(pls, key=ORDER.index)
    n = sum(1 for p in pls if p == low)
    limit = {"a": 3, "b": 2, "c": 2, "d": 3, "e": 3}[low]
    return low if n <= limit else (None if low == "a" else ORDER[ORDER.index(low) - 1])


def output_pl(cat_output):
    if cat_output == 1:
        return subsystem_pl("1", "none", "high")       # one contactor; the laser's loop not credited
    if cat_output == 3:
        return subsystem_pl("3", "high", "high")       # two contactors, mirror contacts read back
    if cat_output == 4:
        return subsystem_pl("4", "high", "high")
    return None


def function_pl(fm):
    """PL of the laser-enable function from an S-ILK row's function_metrics."""
    pin = subsystem_pl(fm["cat_input"], fm["dc_input"], fm["mttfd_input"])
    return combine([pin, fm["pl_logic"], output_pl(fm["cat_output"])])


if __name__ == "__main__":
    import csv
    import json
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "options.csv")) as f:
        for r in csv.DictReader(f):
            if r["compat"] != "part_of=S-LASER;role=chain":
                continue
            fm = json.loads(r["function_metrics"])
            pin = subsystem_pl(fm["cat_input"], fm["dc_input"], fm["mttfd_input"])
            print(f"{r['option_id']:20s} input {pin} logic {fm['pl_logic']} output {output_pl(fm['cat_output'])} "
                  f"-> function {function_pl(fm)} (options.csv says {fm['pl']})")
