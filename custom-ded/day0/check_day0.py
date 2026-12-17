"""Checks day0's outputs are current and its hand-typed numbers match the models (issue 512).

1. **Stale outputs.** Copies `day0/`, `design/` and `safety/` to a temporary folder, reruns the generators there
   (power_budget.py, routes.py, circuits.py, lso_numbers.py, one_line.py) and compares every file with the committed
   one. A difference means a model, a price or a table changed without a rerun. out/one-line.png needs headless
   Chrome, so it isn't rebuilt: instead the SVG's sha256 must match the one `one_line.py --png` recorded when it
   rendered the PNG (out/one-line.png.svg-sha256).
2. **Numbers in prose.** Each figure typed by hand in the Facilities message, the README and the questions is found by
   a pattern and compared with the model, rounded the way the prose rounds it (prices with routes.py's `money`).

Writes nothing in the repo. Exit 0 if everything matches, 1 if not.

    python custom-ded/day0/check_day0.py
"""
from __future__ import annotations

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
GENERATORS = ["design/power_budget.py", "day0/routes.py", "day0/circuits.py", "day0/lso_numbers.py",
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
    ray = next(la for la in PB.LASERS if la["key"] == "L1000r")
    bpp, cpp = route_total("b''"), route_total("c''")
    cpp_lead = route("c''")["lead_wk"]
    shares_1pa12 = [r["lpbf_share"][1] for r in rows if r["b"] == "1PA-12"]
    shares_all = [r["lpbf_share"][1] for r in rows]
    spaces = [r["spaces"] for r in rows]
    need = CI.NEED
    b3ph_kw = f"{PB.largest_draw(CI.SCEN['b3ph'], 'strict') / 1e3:.1f}"
    saves = {money(by[(p, "new")]["together"][1] - by[(p, "1PA-12")]["together"][1]) for p in ("I", "II", "III", "IV")}
    saves_1pa12 = saves.pop() if len(saves) == 1 else "varies by plan"

    # (file, pattern with groups, expected strings for the groups, what it is)
    C = [
        ("facilities-request.md", r"About (\d+) kVA\.", [f"{round(kva['ft1']):d}"], "FT-1 at most, kVA"),
        ("facilities-request.md", r"up to about ([\d.]+) kVA \(([\d.]+) kVA",
         [half(kva["ded_jpt"]), half(kva["ded_raycus"])], "CuDED-1 at most, kVA (JPT-class, Raycus)"),
        ("facilities-request.md", r"label 200–240 V, (\d+) A", [f"{need['L-A']['amps']:g}"], "FT-1's laser, A"),
        ("facilities-request.md", r"up to ([\d.]+) A at 110 V", [f"{need['L-C']['amps']:g}"], "FT-1's chiller, A"),
        ("facilities-request.md", r"for the rest \(up to ([\d.]+) A\)", [f"{need['L-B']['amps']:g}"],
         "the rest of FT-1, A"),
        ("facilities-request.md", r"extended about (\d+) m", [f"{RT.RUN_TL_M['expected']:g}"],
         "twist-lock to the DED, m"),
        ("facilities-request.md", r"take about ([\d.]+)–([\d.]+) kW more", [half(heat_lo / 1e3), half(heat_hi / 1e3)],
         "heat from both machines, kW"),
        ("facilities-request.md", r"\((\d+)–(\d+) kW if CuDED-1 needs", [f"{round(both_ch[0] / 1e3):d}",
                                                                          f"{round(both_ch[1] / 1e3):d}"],
         "heat with the DED's own chiller, kW"),
        ("facilities-request.md", r"Plans II–IV \(about (\$[\d,]+)–([\d,]+) for both machines",
         [money(min(by[(p, "1PA-12")]["together"][1] for p in ("II", "III", "IV"))),
          money(max(by[(p, "1PA-12")]["together"][1] for p in ("II", "III", "IV")))[1:]],
         "plans II-IV, both machines (PF's $5,000 approval line)"),
        ("facilities-request.md", r"plan I \(about (\$[\d,]+)\) is at the line", [money(by[("I", "1PA-12")]["together"][1])],
         "plan I, both machines (PF's $5,000 approval line)"),
        ("README.md", r"leave only ([\d.]+) A for the DED", [one(PB.LIM["c40"][0])], "c40 per-phase limit, A"),
        ("README.md", r"about (\$[\d,]+) with one new breaker space", [money(by[("I", "1PA-12")]["together"][1])],
         "plan I, both machines"),
        ("README.md", r"up to about (\$[\d,]+)\s+and five spaces", [money(by[("IV", "1PA-12")]["together"][1])],
         "plan IV, both machines"),
        ("README.md", r"and (\w+) spaces if both are no", ["five" if by[("IV", "1PA-12")]["spaces"] == 5 else "?"],
         "plan IV new spaces"),
        ("README.md", r"FT-1's share is about (\$[\d,]+)–([\d,]+), or up to (\$[\d,]+) if 1PA-12",
         [money(min(shares_1pa12)), money(max(shares_1pa12))[1:], money(max(shares_all))], "FT-1's share"),
        ("README.md", r"draws up to about ([\d.]+) kW from the wall", [b3ph_kw], "route b'' largest laser draw, kW"),
        ("README.md", r"carries a laser drawing up to about ([\d.]+) kW", [b3ph_kw], "route b'' largest draw, again"),
        ("README.md", r"a JPT or IPG laser \(([\d.]+) or ([\d.]+) kW\) fits",
         [one(next(la["wall"] for la in PB.LASERS if la["key"] == "L1000w") / 1e3),
          one(next(la["wall"] for la in PB.LASERS if la["key"] == "L1000ipg") / 1e3)], "JPT and IPG 1 kW draws, kW"),
        ("README.md", r"It costs about (\$[\d,]+) \((\$[\d,]+)–([\d,]+)\)",
         [money(bpp[1]), money(bpp[0]), money(bpp[2])[1:]], "route b'' cost"),
        ("README.md", r"which draws ([\d.]+) kW\.", [f"{ray['wall'] / 1e3:.1f}"], "Raycus RFL-C1000 wall draw, kW"),
        ("README.md", r"at 40 A \(b'\), about (\$[\d,]+), or 60 A \(b'60\), about (\$[\d,]+)\.",
         [money(route_total("b'")[1]), money(route_total("b'60")[1])], "routes b' and b'60"),
        ("README.md", r"\(c'1\), about (\$[\d,]+) plus", [money(route_total("c'1")[1])], "route c'1"),
        ("README.md", r"\(c''\), about (\$[\d,]+) \((\$[\d,]+)–([\d,]+)\) and (\d+)–(\d+) weeks",
         [money(cpp[1]), money(cpp[0]), money(cpp[2])[1:], f"{cpp_lead[0]:g}", f"{cpp_lead[1]:g}"], "route c''"),
        ("README.md", r"CWFL-1000BNP \(([\d.]+) kW and ([\d.]+) A at most",
         [f"{PB.OWN_CHILLER['max_w'] / 1e3:g}", f"{need['D-C']['amps']:g}"], "the DED's own chiller"),
        ("README.md", r"two-pole 20 A circuit of its own \(about (\$[\d,]+)\)", [money(job_total("ded_chiller")[1])],
         "the DED's chiller circuit"),
        ("README.md", r"([\d.]+)–([\d.]+) kW from the DED instead of ([\d.]+)–([\d.]+) kW",
         [one(ch_lo / 1e3), one(ch_hi / 1e3), one(tie_lo / 1e3), one(tie_hi / 1e3)], "room heat, own chiller vs tie-in"),
        ("facilities-questions.md", r"need (\d+) to (\d+) new spaces", [f"{min(spaces)}", f"{max(spaces)}"],
         "new spaces in 1PA"),
        ("facilities-questions.md", r"up to about (\d+) A on 1PA's busiest phase",
         [f"{round(max(max(r['phases_all']) for r in rows))}"], "busiest phase on 1PA, A"),
        ("facilities-questions.md", r"Saves one new circuit, about (\$[\d,]+)", [saves_1pa12],
         "1PA-12 saves, in one visit"),
        ("facilities-questions.md", r"While both run: ([\d.]+)–([\d.]+) kW with the DED on the tie-in",
         [one(heat_lo / 1e3), one(heat_hi / 1e3)], "heat, both machines"),
        ("facilities-questions.md", r"FT-1's chiller puts ([\d.]+)–([\d.]+) kW",
         [one(CI.HEAT[0][1] / 1e3), one(CI.HEAT[0][2] / 1e3)], "FT-1's chiller heat"),
        ("facilities-questions.md", r"([\d.]+)–([\d.]+) kW if the DED has a chiller too",
         [one(both_ch[0] / 1e3), one(both_ch[1] / 1e3)], "heat, both machines, DED chiller"),
    ]
    out = []
    for fname, pat, want, what in C:
        text = re.sub(r"\s+", " ", re.sub(r"\n>[ \t]?", "\n", (HERE / fname).read_text()))
        hits = re.findall(pat, text)
        if len(hits) != 1:
            out.append((fname, what, f"pattern found {len(hits)} times", "/".join(want), False))
            continue
        got = hits[0] if isinstance(hits[0], tuple) else (hits[0],)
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
