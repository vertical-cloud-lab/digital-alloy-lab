"""Checks day0's outputs are current and its hand-typed numbers match the models (issue 512).

1. **Stale outputs.** Copies `day0/`, `design/` and `safety/` to a temporary folder, reruns the generators there
   (power_budget.py, routes.py, circuits.py, lso_numbers.py, one_line.py) and compares every file with the committed
   one. A difference means a model, a price or a table changed without a rerun. out/one-line.png needs headless
   Chrome, so it isn't rebuilt: instead the SVG's sha256 must match the one `one_line.py --png` recorded when it
   rendered the PNG (out/one-line.png.svg-sha256).
2. **Numbers in prose.** Each figure typed by hand in the Facilities request, the README and the questions is found by
   a pattern and compared with the model, rounded the way the prose rounds it (prices with routes.py's `money`); the
   LSO request's headline hazard numbers are compared with lso-numbers.md. Costs are checked both ways: the model's
   expected value and the same scaled to Facilities' figure for FT-1's laser circuit (circuits.py's calibration).

Writes nothing in the repo. Exit 0 if everything matches, 1 if not.

    python custom-ded/day0/check_day0.py
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DED = HERE.parent
GENERATORS = ["design/power_budget.py", "design/bom.py", "day0/routes.py", "day0/circuits.py", "day0/lso_numbers.py",
              "day0/one_line.py"]
COPY = ["day0", "design", "safety"]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------------------------------------------------
# 1. Stale outputs
# ----------------------------------------------------------------------------------------------------------------
def stale_outputs() -> list[str]:
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "custom-ded"
        for d in COPY:
            shutil.copytree(DED / d, root / d, ignore=shutil.ignore_patterns("__pycache__"))
        for g in GENERATORS:
            r = subprocess.run([sys.executable, str(root / g)], cwd=root.parent, capture_output=True, text=True)
            if r.returncode:
                problems.append(f"{g} failed: {(r.stderr or r.stdout).strip()[-300:]}")
        for d in COPY:
            for new in sorted((root / d).rglob("*")):
                if not new.is_file() or "__pycache__" in new.parts:
                    continue
                old = DED / new.relative_to(root)
                if not old.exists():
                    problems.append(f"{old.relative_to(DED)}: written by a generator but not committed")
                elif old.read_bytes() != new.read_bytes():
                    problems.append(f"{old.relative_to(DED)}: out of date; rerun the generators")
    return problems


def png_lags_svg() -> list[str]:
    """out/one-line.png goes to Facilities; it must come from the SVG that is committed now."""
    out = HERE / "out"
    record = out / "one-line.png.svg-sha256"
    fix = "rerun `python custom-ded/day0/one_line.py --png`"
    if not record.exists():
        return [f"out/one-line.png: no record of the SVG it was rendered from; {fix}"]
    if record.read_text().split()[0] != hashlib.sha256((out / "one-line.svg").read_bytes()).hexdigest():
        return [f"out/one-line.png: rendered from an older out/one-line.svg; {fix}"]
    return []


# ----------------------------------------------------------------------------------------------------------------
# 2. Numbers in prose
# ----------------------------------------------------------------------------------------------------------------
def prose_checks():
    CI = _load("circuits", HERE / "circuits.py")
    RT, PB = CI.RT, CI.PB
    money = RT.money

    def route(key, case="expected"):
        return next(r for r in RT._route_defs(case) if r["key"] == key)

    def route_total(key):
        return (RT.route_cost(route(key, "low"))["total"][0], RT.route_cost(route(key))["total"][1],
                RT.route_cost(route(key, "high"))["total"][2])

    def job_total(key):
        return CI.cost3(lambda case: CI.lpbf_jobs(case)[key])

    def half(x):                                   # prose rounds kW and kVA to the nearest 0.5
        return f"{round(x * 2) / 2:g}"

    def one(x):
        return f"{x:.1f}"

    kva = CI.kva_at_most()
    rows = CI.plan_rows()
    by = {(r["plan"], r["b"]): r for r in rows}
    heat_lo = sum(h[1] for h in CI.HEAT)
    heat_hi = sum(h[2] for h in CI.HEAT)
    tie_lo, tie_hi = CI.HEAT[-1][1], CI.HEAT[-1][2]
    ch_lo, ch_hi = CI.HEAT_DED_CHILLER[1], CI.HEAT_DED_CHILLER[2]
    both_ch = (heat_lo - tie_lo + ch_lo, heat_hi - tie_hi + ch_hi)
    bpp, cpp = route_total("b''"), route_total("c''")
    c2, c3 = route_total("c'2"), route_total("c'3")
    cpp_lead = route("c''")["lead_wk"]
    spaces = [r["spaces"] for r in rows]
    spaces_ft1 = [r["spaces_ft1"] for r in rows]
    need = CI.NEED
    b3ph_kw = f"{PB.largest_draw(CI.SCEN['b3ph'], 'strict') / 1e3:.1f}"
    saves = {money(by[(p, "new")]["ft1"]["expected"] - by[(p, "1PA-12")]["ft1"]["expected"]) for p in ("I", "II")}
    saves_1pa12 = saves.pop() if len(saves) == 1 else "varies by plan"
    S = CI.SCEN
    lasers = {la["key"]: la for la in PB.LASERS}
    ray, ray15 = lasers["L1000r"], lasers["L1500w"]
    worst = lambda sk, lk, mode="strict": PB.check(S[sk], lasers[lk], mode)
    two_pole_for = lambda la: next(b for b in (40, 50, 60) if PB.check(S[f"b{b}"], la, "strict")["fits"])
    ch = CI.chiller_on_ded_amps()
    fla_p = PB.fact("xfmr_kva") * 1000 / (3 ** 0.5 * 480)
    pri_on_sec = PB.fact("xfmr_primary_breaker_amps") * 480 / PB.fact("xfmr_secondary_volts")
    atom, hx = PB.fact("atomizer_amps"), 10.0      # the heat exchanger's 10 A at 230 V (E1.0, via cb154-facility.md)
    cpp_hx = (60 - (atom - hx) - 1.25 * hx) / 1.25  # (c'')'s 60 A fuses with the heat exchanger counted continuous
    v_both = next(v for v in RT.voltage_rows() if "both running" in v["supply"])   # rounded to 0.1 V
    v_lo, v_hi = RT.sec_231(PB.fact("atomizer_amps") + RT.load("c60p60", RT.LASER_1KW))   # unrounded, for the tap
    tap = 0.975                                    # a tap that lowers the secondary 2.5 %
    # Facilities' figure (the walkthrough), the model's for the same job, and the DED's costs both ways
    cal = CI.calibration()
    fac = money(PB.fact("new_208_circuit_usd"))
    ded = {k: CI.ded_costs(k) for k in ("b''", "b'", "b'50", "b'60")}
    new_2p_k = [money(ded[k]["alone_k"]) for k in ("b'", "b'50", "b'60")]
    k4050 = new_2p_k[0] if new_2p_k[0] == new_2p_k[1] else "b' and b'50 differ"
    new_2p_range = sorted(set(new_2p_k), key=lambda x: float(x[1:].replace(",", "")))
    sc6 = CI.shared_conduit(50, "6")["laser"]
    largest_k = money(max(ded[k]["alone_k"] for k in ded))
    over_5k = "/".join(str(S[r["scen"]]["breaker"]) for r in RT._route_defs()
                       if r["key"] in ("b''", "b'", "b'50", "b'60") and RT.route_cost(r)["total"][1] >= 5000)
    sc = CI.shared_conduit(40, "8")["laser"]
    sc50 = CI.shared_conduit(50, "8")["laser"]
    words = {4: "four", 5: "five", 6: "six", 7: "seven"}
    with (DED / "design" / "bom.csv").open() as fh:
        f02 = float(next(r for r in csv.DictReader(fh) if r["line"] == "F02")["ext_price_usd"])
    c1pa35 = PB.fact("circuit_1pa35_amps") * 0.8

    # (file, pattern with groups, expected strings for the groups, what it is)
    C = [
        ("facilities-request.md", r"through an existing conduit: about (\$[\d,]+) and a day of work\*\*", [fac],
         "Facilities' figure for FT-1's laser circuit"),
        ("facilities-request.md", r"saves only the DED's trip, about (\$[\d,]+) or (\$[\d,]+);",
         [money(ded["b''"]["saved_k"]), money(ded["b'"]["saved_k"])], "riding on FT-1's visit saves, scaled (b'', b')"),
        ("facilities-request.md", r"when CuDED-1 is funded: about (\$[\d,]+) for the twist-lock, or (\$[\d,]+) for a new "
         r"40 A circuit", [money(ded["b''"]["alone_k"]), money(ded["b'"]["alone_k"])],
         "the DED on its own visit, scaled (b'', b')"),
        ("facilities-request.md", r"brings a new 40 A circuit to about (\$[\d,]+)", [money(ded["b'"]["conduit_k"])],
         "b' through FT-1's conduit, scaled"),
        ("facilities-request.md", r"a 1 kW fiber laser, up to about ([\d.]+) kVA at 208 V", [half(kva["ded_raycus"])],
         "the note for FT-1's work order: CuDED-1 at most, kVA"),
        ("facilities-request.md", r"unscaled, the model gives about (\$[\d,]+) and (\$[\d,]+)\.",
         [money(ded["b''"]["alone"][1]), money(ded["b'"]["alone"][1])], "the DED by the model (b'', b')"),
        ("facilities-request.md", r"\(about (\$[\d,]+) for the largest\)", [largest_k],
         "the largest 208 V route, scaled (PF's $5,000 line)"),
        ("facilities-request.md", r"by the public-data model too, except the (\d+) A circuit for a 1\.5 kW laser, at about "
         r"(\$[\d,]+)\.", [over_5k, money(route_total("b'60")[1])], "208 V routes over PF's $5,000 line by the model"),
        ("facilities-request.md", r"the double-throw switch \(c'2\) is under it scaled \(about (\$[\d,]+)\) but over it "
         r"by the model \(about (\$[\d,]+)\)",
         [money(CI.scaled(c2[1])), money(c2[1])] if CI.scaled(c2[1]) < 5000 < c2[1] else ["?", "?"],
         "route c'2 against PF's $5,000 line"),
        ("facilities-request.md", r"are over it either way: about (\$[\d,]+) scaled, and (\$[\d,]+) or (\$[\d,]+) by "
         r"the model", [money(CI.scaled(c3[1])), money(c3[1]), money(cpp[1])]
         if money(CI.scaled(c3[1])) == money(CI.scaled(cpp[1])) and 5000 < CI.scaled(c3[1]) else ["?", "?", "?"],
         "routes c'3 and c'' against PF's $5,000 line"),
        ("facilities-request.md", r"The shared receptacle \(c'1\) is under it either way \(about (\$[\d,]+)\)",
         [money(route_total("c'1")[1])] if route_total("c'1")[2] < 5000 else ["?"], "route c'1 against PF's $5,000 line"),
        ("facilities-request.md", r"up to about ([\d.]+) kVA \(([\d.]+) kVA",
         [half(kva["ded_jpt"]), half(kva["ded_raycus"])], "CuDED-1 at most, kVA (JPT-class, Raycus)"),
        ("facilities-request.md", r"extended about (\d+) m", [f"{RT.RUN_TL_M['expected']:g}"],
         "twist-lock to the DED, m"),
        ("facilities-request.md", r"40 A circuit with a neutral\*\* from panel 1PA \((\d+) A for the laser in our parts "
         r"list, (\d+) A for a 1\.5 kW one\)", [f"{two_pole_for(ray)}", f"{two_pole_for(ray15)}"],
         "two-pole circuit for the Raycus and a 1.5 kW laser"),
        ("facilities-request.md", r"would add up to about (\d+) A \((\d+) A with the laser in our parts list\) to its "
         r"busiest phase", [f"{round(max(max(r['phases_all']) for r in rows))}", f"{round(CI.busiest_raycus())}"],
         "busiest phase on 1PA, A (JPT-class; Raycus on 50 A)"),
        ("facilities-request.md", r"a 208 V two-pole circuit of (\d+)–(\d+) A \((\d+) A for a 1\.5 kW laser\)",
         [f"{two_pole_for(lasers['L1000w'])}", f"{two_pole_for(ray)}", f"{two_pole_for(ray15)}"],
         "the note: the DED's breaker (JPT-class, Raycus, 1.5 kW)"),
        ("facilities-request.md", r"take about ([\d.]+)–([\d.]+) kW more", [half(heat_lo / 1e3), half(heat_hi / 1e3)],
         "heat from both machines, kW"),
        ("facilities-request.md", r"\((\d+)–(\d+) kW if CuDED-1 needs", [f"{round(both_ch[0] / 1e3):d}",
                                                                          f"{round(both_ch[1] / 1e3):d}"],
         "heat with the DED's own chiller, kW"),
        ("facilities-request.md", r"Facilities' (\$[\d,]+) for FT-1's laser circuit is ([\d.]+) of the model's",
         [fac, f"{cal['ratio']:.2f}"], "the scale: Facilities' figure over the model's"),
        ("facilities-request.md", r"without the disconnect asked for later; ([\d.]+) if it included it",
         [f"{cal['ratio_with_disc']:.2f}"], "the scale if the figure included the disconnect"),
        ("facilities-request.md", r"come to about (\$[\d,]+) for the twist-lock \(b''\), (\$[\d,]+) for a new 40 or 50 A "
         r"circuit \(b', b'50\) and (\$[\d,]+) for 60 A \(b'60\)",
         [money(ded["b''"]["alone_k"]), k4050, new_2p_k[2]], "the DED's routes, scaled"),
        ("../design/bom.csv", r"\(expected\): b'' (\$[\d,]+), b' and b'50 (\$[\d,]+), b'60 (\$[\d,]+), c'1 (\$[\d,]+), "
         r"c'2 (\$[\d,]+), c'3 (\$[\d,]+); both at once on the 45 kVA transformer \(c''\) (\$[\d,]+)\.",
         [money(route_total(k)[1]) for k in ("b''", "b'")] + [money(route_total(k)[1]) for k in ("b'60", "c'1", "c'2",
                                                                                                "c'3", "c''")]
         if money(route_total("b'")[1]) == money(route_total("b'50")[1]) else ["b' and b'50 differ"],
         "BOM F02 note: the routes by the model"),
        ("../design/bom.csv", r"b'' about (\$[\d,]+), b' and b'50 about (\$[\d,]+), b'60 about (\$[\d,]+)\.",
         [money(ded["b''"]["alone_k"]), k4050, new_2p_k[2]], "BOM F02 note: the routes scaled"),
        ("README.md", r"leave only ([\d.]+) A for the DED", [one(PB.LIM["c40"][0])], "c40 per-phase limit, A"),
        ("README.md", r"an existing conduit, about (\$[\d,]+) and a day of work", [fac],
         "Facilities' figure for FT-1's laser circuit"),
        ("README.md", r"the model gives (\$[\d,]+)–([\d,]+), about (\$[\d,]+) expected\. Facilities' \"day of work\" "
         r"matches the model's expected hours \(about \d+\), so the difference is the rest: (\$[\d,]+) less",
         [money(cal["model"][0]), money(cal["model"][2])[1:], money(cal["model"][1]), fac],
         "the model for Facilities' job, and Facilities' figure"),
        ("README.md", r"matches the model's expected hours \(about (\d+)\)", [f"{cal['hours']:.0f}"],
         "the model's expected hours for Facilities' job"),
        ("README.md", r"leaves about \$(\d+)–(\d+)/h for labor, where the model assumes \$(\d+)/h",
         [f"{CI.round5(x)}" for x in cal["implied_rate"]] + [f"{cal['rate']:.0f}"],
         "the labor rate Facilities' figure implies, and the model's"),
        ("README.md", r"at ([\d.]+) of the model's expected value \(([\d.]+) if the \$1,000 included the disconnect\)",
         [f"{cal['ratio']:.2f}", f"{cal['ratio_with_disc']:.2f}"], "the scale, without and with the disconnect"),
        ("README.md", r"draws up to about ([\d.]+) kW from the wall", [b3ph_kw], "route b'' largest laser draw, kW"),
        ("README.md", r"carries a laser drawing up to about ([\d.]+) kW", [b3ph_kw], "route b'' largest draw, again"),
        ("README.md", r"a JPT or IPG laser \(([\d.]+) or ([\d.]+) kW\) fits",
         [one(lasers["L1000w"]["wall"] / 1e3), one(lasers["L1000ipg"]["wall"] / 1e3)], "JPT and IPG 1 kW draws, kW"),
        ("README.md", r"It costs about (\$[\d,]+) \((\$[\d,]+)–([\d,]+)\) by the model, about (\$[\d,]+) scaled",
         [money(bpp[1]), money(bpp[0]), money(bpp[2])[1:], money(ded["b''"]["alone_k"])], "route b'' cost"),
        ("README.md", r"which draws ([\d.]+) kW\.", [f"{ray['wall'] / 1e3:.1f}"], "Raycus RFL-C1000 wall draw, kW"),
        ("README.md", r"40 A \(b'\) for a JPT- or IPG-class laser, about (\$[\d,]+); 50 A \(b'50\) for the BOM's "
         r"RFL-C1000, about (\$[\d,]+); or 60 A \(b'60\) for a 1\.5 kW laser, about (\$[\d,]+)\.",
         [money(route_total("b'")[1]), money(route_total("b'50")[1]), money(route_total("b'60")[1])],
         "routes b', b'50 and b'60"),
        ("README.md", r"Scaled, they are about (\$[\d,]+), (\$[\d,]+) and (\$[\d,]+)\. The 40 A circuit comes to about "
         r"(\$[\d,]+) if it can go through the conduit", new_2p_k + [money(ded["b'"]["conduit_k"])],
         "the new two-pole routes scaled, and b' through FT-1's conduit"),
        ("README.md", r"50 or 60 A that way needs #(\d+) copper and a ([\d/]+) in\. conduit", [CI.shared_size("b'50"),
                                                                                         sc6["emt"]],
         "b'50 and b'60 through FT-1's conduit: wire and conduit"),
        ("README.md", r"Scaled to Facilities' figure, they are about (\$[\d,]+)–([\d,]+), inside the (\$[\d,]*\d) kept",
         [new_2p_range[0], new_2p_range[-1][1:], money(f02)],
         "BOM F02 note: the new two-pole routes scaled, against F02's value"),
        ("README.md", r"saves only the DED's trip: about (\$[\d,]+) for the twist-lock, or (\$[\d,]+) for a new 40 A "
         r"circuit, scaled", [money(ded["b''"]["saved_k"]), money(ded["b'"]["saved_k"])],
         "riding on FT-1's visit saves, scaled"),
        ("README.md", r"by the model too except the (\d+) A circuit, at about (\$[\d,]+)\.",
         [over_5k, money(route_total("b'60")[1])], "208 V routes over PF's $5,000 line by the model"),
        ("README.md", r"the walkthrough put FT-1's circuit at about (\$[\d,]*\d)", [fac], "Facilities' figure, again"),
        ("README.md", r"of (\d+) A with a JPT- or IPG-class laser \((\d+) A with the BOM's Raycus\)",
         [f"{max(ch['L1000w'], ch['L1000ipg'])}", f"{ch['L1000r']}"], "the DED's circuit with its own chiller"),
        ("README.md", r"\(c'1\), about (\$[\d,]+) plus", [money(route_total("c'1")[1])], "route c'1"),
        ("README.md", r"\(c''\), about (\$[\d,]+) \((\$[\d,]+)–([\d,]+)\) and (\d+)–(\d+) weeks",
         [money(cpp[1]), money(cpp[0]), money(cpp[2])[1:], f"{cpp_lead[0]:g}", f"{cpp_lead[1]:g}"], "route c''"),
        ("README.md", r"CWFL-1000BNP \(([\d.]+) kW and ([\d.]+) A at most",
         [f"{PB.OWN_CHILLER['max_w'] / 1e3:g}", f"{need['D-C']['amps']:g}"], "the DED's own chiller"),
        ("README.md", r"two-pole 20 A circuit of its own \(about (\$[\d,]+)\)", [money(job_total("ded_chiller")[1])],
         "the DED's chiller circuit"),
        ("README.md", r"([\d.]+)–([\d.]+) kW from the DED instead of ([\d.]+)–([\d.]+) kW",
         [one(ch_lo / 1e3), one(ch_hi / 1e3), one(tie_lo / 1e3), one(tie_hi / 1e3)], "room heat, own chiller vs tie-in"),
        ("README.md", r"about ([\d.]+) kW at 208 V, (\d+) A continuous", [f"{208 * c1pa35 / 1e3:.1f}", f"{c1pa35:.0f}"],
         "1PA-3,5's continuous capacity"),
        ("facilities-questions.md", r"(\d+) A with a JPT- or IPG-class laser, (\d+) A with the BOM's Raycus",
         [f"{max(ch['L1000w'], ch['L1000ipg'])}", f"{ch['L1000r']}"], "the DED's circuit with its own chiller"),
        ("facilities-questions.md", r"for about (\$[\d,]+) \((\$[\d,]+)–([\d,]+)\) with the run into the enclosure, or "
         r"about (\$[\d,]+) scaled", [money(bpp[1]), money(bpp[0]), money(bpp[2])[1:], money(ded["b''"]["alone_k"])],
         "A7: route b'' cost"),
        ("facilities-questions.md", r"doesn't \(([\d.]+) of (\d+) A on its worst line\)",
         [one(worst("b3ph", "L1000r")["worst_a"]), f"{worst('b3ph', 'L1000r')['limit_a']:g}"], "A7: Raycus on b''"),
        ("facilities-questions.md", r"\(([\d.]+) A strict, ([\d.]+) A capped, against (\d+) A\)",
         [one(worst("b40", "L1000r")["worst_a"]), one(worst("b40", "L1000r", "managed")["worst_a"]),
          f"{worst('b40', 'L1000r')['limit_a']:g}"], "A10: Raycus on b', strict and capped"),
        ("facilities-questions.md", r"hold power, about (\d+) W of its", [f"{round(PB.HOLD_W * 1.15, -1):.0f}"],
         "A10: capped heater, W"),
        ("facilities-questions.md", r"drops from about (\$[\d,]+) to about (\$[\d,]+) by the model, or from about "
         r"(\$[\d,]+) to about (\$[\d,]+) scaled", [money(ded["b'"]["alone"][1]), money(ded["b'"]["conduit"][1]),
                                                     money(ded["b'"]["alone_k"]), money(ded["b'"]["conduit_k"])],
         "A11: b' in a shared conduit"),
        ("facilities-questions.md", r"need a ([\d/]+) in\. EMT or larger", [sc["emt"]], "A11: EMT size"),
        ("facilities-questions.md", r"which needs #(\d+) and a ([\d/]+) in\. conduit", [CI.shared_size("b'50"), sc6["emt"]],
         "A11: 50 A through FT-1's conduit"),
        ("facilities-questions.md", r"(\w+) current-carrying conductors take (\d+) % \(NEC 310\.15\(C\)\(1\)\): #8 still "
         r"carries (\d+) A, enough for 40 A but not for 50 A",
         [words.get(sc["ccc"], str(sc["ccc"])), f"{sc['factor'] * 100:.0f}", f"{sc['ampacity']:.0f}"]
         if sc["ok"] and not sc50["ok"] else ["?", "?", "?"], "A11: derating"),
        ("facilities-questions.md", r"draws ([\d.]+) A at 480 V", [one(fla_p)], "B1: transformer primary FLA"),
        ("facilities-questions.md", r"holds the secondary to about (\d+) A in all", [f"{pri_on_sec:.0f}"],
         "B1: 40 A primary breaker on the secondary"),
        ("facilities-questions.md", r"takes route \(c''\)'s ([\d.]+) A for the DED down to ([\d.]+) A",
         [one(PB.LIM["c60p60"][0]), one(cpp_hx)], "B4: c'' with the heat exchanger continuous"),
        ("facilities-questions.md", r"it can reach (\d+) V\s+with no load", [f"{v_both['v_max']:.0f}"],
         "231 V secondary, no load"),
        ("facilities-questions.md", r"dip to about (\d+) V with both machines running", [f"{v_both['v_min']:.0f}"],
         "231 V secondary, both running"),
        ("facilities-questions.md", r"bring the top to about (\d+) V but the floor with both running to\s+about (\d+) V",
         [f"{v_hi * tap:.0f}", f"{v_lo * tap:.0f}"], "231 V secondary on a tap 2.5 % lower"),
        ("facilities-questions.md", r"need (\d+) to (\d+) new spaces \(FT-1's (\d+) or (\d+) of them: its work order's "
         r"(\d+),", [f"{min(spaces)}", f"{max(spaces)}", f"{min(spaces_ft1)}", f"{max(spaces_ft1)}",
                     f"{CI.NEW_SPACES['lpbf_a_wo'] + CI.NEW_SPACES['lpbf_c_new']}"], "new spaces in 1PA"),
        ("facilities-questions.md", r"up to about (\d+) A on 1PA's busiest phase \((\d+) A with the BOM's Raycus",
         [f"{round(max(max(r['phases_all']) for r in rows))}", f"{round(CI.busiest_raycus())}"],
         "busiest phase on 1PA, A (JPT-class; Raycus on 50 A)"),
        ("facilities-questions.md", r"Saves one new circuit on FT-1's visit, about (\$[\d,]+) scaled", [saves_1pa12],
         "1PA-12 saves, on FT-1's visit"),
        ("facilities-questions.md", r"While both run: ([\d.]+)–([\d.]+) kW with the DED on the tie-in",
         [one(heat_lo / 1e3), one(heat_hi / 1e3)], "heat, both machines"),
        ("facilities-questions.md", r"FT-1's chiller puts ([\d.]+)–([\d.]+) kW",
         [one(CI.HEAT[0][1] / 1e3), one(CI.HEAT[0][2] / 1e3)], "FT-1's chiller heat"),
        ("facilities-questions.md", r"([\d.]+)–([\d.]+) kW if the DED has a chiller too",
         [one(both_ch[0] / 1e3), one(both_ch[1] / 1e3)], "heat, both machines, DED chiller"),
    ]
    hz = {}
    for line in (HERE / "lso-numbers.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3:
            hz[cells[0]] = [c.replace("–", "-") for c in cells[1:3]]
    row = lambda start: next(v for k, v in hz.items() if k.startswith(start))
    num = lambda cell: re.sub(r"[^\d.,-]", "", cell).strip("-")
    lo_hi_int = lambda cell: "-".join(f"{round(float(x))}" for x in num(cell).split("-"))
    relay_ms = int(re.search(r"(\d+) ms maximum", next(k for k in hz if "safety relay" in k)).group(1))
    relay_row = row("Energy on a stationary spot before the beam stops: the safety relay")
    chain_key = next(k for k in hz if k.startswith("Energy on a stationary spot before the beam stops: the chain"))
    chain_row, chain_ms = hz[chain_key], re.search(r"(\d+-\d+) ms", chain_key).group(1)
    hundred = lambda cell: f"{round(float(num(cell).replace(',', '')), -2):,.0f}"
    # seconds as the request rounds them: one decimal below 2 s (as the table has them), whole seconds above
    secs = lambda cell: "-".join(f"{float(x):g}" if float(x) < 2 else f"{round(float(x))}"
                                 for x in num(cell).split("-"))
    spot = num(row("The mirror return's spot")[0]).split("-")             # roof, nearest wall
    C += [
        ("lso-request.md", r"Direct beam past the focus:\*\* above the eye MPE for ([\d–]+) m \(([\d–]+) m\)",
         [num(x) for x in row("NHZ, direct beam past the focus")], "LSO: NHZ, direct beam"),
        ("lso-request.md", r"Mirror return off flat polished copper:\*\* the same, ([\d–]+) m \(([\d–]+) m\)",
         [num(x) for x in row("NHZ, mirror return off flat polished copper")], "LSO: NHZ, mirror return"),
        ("lso-request.md", r"Glints off the melt pool:\*\* ([\d.–]+) m \(([\d.–]+) m\)",
         [num(x) for x in row("NHZ, glints off the convex")], "LSO: NHZ, glints"),
        ("lso-request.md", r"open QBH outside the chamber:\*\* ([\d–]+) m \(([\d–]+) m\)",
         [num(x) for x in row("NHZ, a broken fiber")], "LSO: NHZ, broken fiber"),
        ("lso-request.md", r"Skin, direct beam:\*\* ([\d–]+) m \(([\d–]+) m\)",
         [lo_hi_int(x) for x in row("Skin NHZ, direct beam")], "LSO: skin NHZ (whole meters)"),
        ("lso-request.md", r"OD ≥ ([\d.]+) \(([\d.]+)\) for the full beam",
         [num(x) for x in row("Eyewear OD, the full beam")], "LSO: eyewear OD"),
        ("lso-request.md", r"damage scale D (LB\d) \(D (LB\d)\)",
         [x.split()[-1] for x in row("EN 207 damage scale, the collimated beam")], "LSO: EN 207 scale"),
        ("lso-request.md", r"about ([\d,]+) W/cm² \(([\d,]+) W/cm²\) at 0\.3 m",
         [hundred(x) for x in row("Irradiance on a window 0.3 m away")], "LSO: window irradiance (to 100 W/cm²)"),
        ("lso-request.md", r"about ([\d,]+)–([\d,]+) W/cm² \(([\d,]+)–([\d,]+) W/cm²\) on the walls at 0\.3–0\.5 m",
         [hundred(v) for x in row("Irradiance on a steel skin") for v in num(x).split("-")],
         "LSO: steel-skin irradiance (to 100 W/cm²)"),
        ("lso-request.md", r"on a spot about (\d+) mm across\.", [spot[1]], "LSO: the mirror return's spot on a wall"),
        ("lso-request.md", r"where the spot is about (\d+) mm across and the peak about ([\d,]+) W/cm² \(([\d,]+) W/cm²\)",
         [spot[0]] + [hundred(x) for x in row("Peak irradiance on the roof")], "LSO: the roof by its opening"),
        ("lso-request.md", r"melts through a 2–3 mm wall at 0\.3 m in about ([\d.–]+) s \(([\d.–]+) s\)",
         [secs(x) for x in row("Time for that return to melt through")], "LSO: melt-through time, walls"),
        ("lso-request.md", r"through the 6 mm roof at 0\.2 m in about ([\d.–]+) s \(([\d.–]+) s\)",
         [secs(x) for x in row("The same for the 6 mm roof")], "LSO: melt-through time, roof"),
        ("lso-request.md", r"Heat spreads only ([\d–]+) mm along the wall",
         [num(row("How far heat spreads")[0])], "LSO: heat spread along the wall"),
        ("lso-request.md", r"the mirror return's (\d+)–(\d+) mm spot wherever it can land", spot, "LSO 1.3: the spot"),
        ("lso-request.md", r"in ([\d.–]+) s for a 2–3 mm wall and ([\d.–]+) s for the roof by its opening",
         [secs(row("Time for that return to melt through")[0]), secs(row("The same for the 6 mm roof")[0])],
         "LSO 1.3: melt-through, walls and roof"),
        ("lso-request.md", r"melts through a 2–3 mm wall in about ([\d.–]+) s and the 6 mm roof, about 0\.2 m above a "
         r"tall build, in about ([\d.–]+) s",
         [secs(row("Time for that return to melt through")[0]), secs(row("The same for the 6 mm roof")[0])],
         "LSO R2: melt-through, walls and roof"),
        ("lso-request.md", r"see the return's (\d+)–(\d+) mm spot wherever it lands", spot, "LSO R2: the spot"),
        ("lso-request.md", r"heat spreads only ([\d–]+) mm along a wall in that time", [num(row("How far heat spreads")[0])],
         "LSO R2: heat spread"),
        ("README.md", r"Heat spreads only ([\d–]+) mm along a 2–3 mm wall in the ([\d.–]+) s that takes",
         [num(row("How far heat spreads")[0]), secs(row("Time for that return to melt through")[0])],
         "README: heat spread and the walls' melt-through"),
        ("lso-request.md", r"(\d+) J \(([\d.]+) J\) through the safety relay alone \((\d+) ms at most\)",
         [num(x) for x in relay_row] + [f"{relay_ms}"], "LSO: energy through the relay alone (J = W x s)"),
        ("lso-request.md", r"about ([\d.–]+) J \(([\d.–]+) J\) for ([\d–]+) ms",
         [num(x) for x in chain_row] + [chain_ms], "LSO: energy through the chain as built"),
    ]
    out = []
    for fname, pat, want, what in C:
        text = re.sub(r"\s+", " ", re.sub(r"\n>[ \t]?", "\n", (HERE / fname).read_text()))
        hits = re.findall(pat, text)
        if len(hits) != 1:
            out.append((fname, what, f"pattern found {len(hits)} times", "/".join(want), False))
            continue
        got = [g.replace("–", "-") for g in (hits[0] if isinstance(hits[0], tuple) else (hits[0],))]
        ok = list(got) == want
        out.append((fname, what, "/".join(got), "/".join(want), ok))
    return out


def main() -> int:
    stale = stale_outputs() + png_lags_svg()
    prose = prose_checks()
    bad = [p for p in prose if not p[4]]
    print("## Stale outputs\n")
    print("\n".join(f"- {s}" for s in stale) if stale else "none: every generated file matches a fresh run")
    print("\n## Numbers in prose\n")
    print("| File | Number | Written | Model | OK |\n|---|---|---|---|---|")
    for f, what, got, want, ok in prose:
        print(f"| {f} | {what} | {got} | {want} | {'yes' if ok else '**no**'} |")
    print(f"\n{len(prose) - len(bad)} of {len(prose)} numbers match; {len(stale)} stale outputs.")
    return 1 if (stale or bad) else 0


if __name__ == "__main__":
    sys.exit(main())
