"""Generated tables for CONSISTENCY.md and the README's failure table (called by ``build_synthesis.py``)."""
from __future__ import annotations

import math
import re
import statistics
from collections import defaultdict

import build_synthesis as B
from build_synthesis import HERE, INP, money, num

T2 = "assemblies/cross-field/"
# C1 after the fix: why each remaining mention of ABD-900AM in thread 2 is fine (matched on the snippet).
C1_OK = [
    (r"pronunciation|nine hundred", "the narrator's pronunciation table; nothing is said aloud about the vane's alloy"),
    (r"psm-gtop7-abd900-am-row1-vane", "the name of the energy field thread's folder (PR 618), cited as source S4; "
                                       "renaming it is that thread's call"),
    (r"not ABD-900AM", "the README's note of the fix itself"),
    (r"candidate", "ABD-900AM cited as GT2023-102648's candidate alloy, not as the vane's material"),
    (r"does not say what the vanes are made of", "ABD-900AM cited as GT2023-102648's candidate alloy (the quote "
                                                 "continues on the next line), not as the vane's material"),
    (r"gt2023-102648|Options for improving", "the source row for GT2023-102648 (S2)"),
]


def _mentions(kind: str, key: str | None = None) -> list[dict]:
    return [r for r in B.read_csv(INP / "mentions.csv") if r["kind"] == kind and (key is None or r["key"] == key)]


def c1_table(D) -> str:
    """Every line in thread 2's head that still names ABD-900AM (from the fetch's scan), with why it is fine or not,
    and the release's captions as re-read."""
    c = B.PINS["t2"]["commit"]
    L = [f"| File in thread 2 (`{c[:7]}`) | Line | What it says | Verdict |", "|---|---|---|---|"]
    n = bad = 0
    files = set()
    seen = set()
    for r in sorted(_mentions("e2_alloy", "t2"), key=lambda r: (r["path"].count("/"), r["path"], int(r["line"]))):
        path = r["path"].replace(T2, "")
        if (path, r["line"]) in seen:
            continue
        seen.add((path, r["line"]))
        why = next((w for pat, w in C1_OK if re.search(pat, r["snippet"], re.I)), None)
        n += 1
        files.add(path)
        bad += why is None
        snip = r["snippet"].replace("|", "/")
        snip = (snip[:150] + "...") if len(snip) > 150 else snip
        L.append(f"| [`{path}`]({B.url_blob('t2', T2 + path)}#L{r['line']}) | {r['line']} | {snip} | "
                 f"{'fine: ' + why if why else '**still names the alloy**'} |")
    L.append("| Release `anchors-cross-field-assemblies` (draft, replaced 23 December 08:20 UTC): `E2-cooled-vane.srt` | "
             "caption 3 | \"prints in its own nickel superalloy. Thirty-two of\" | fixed; sha256 matches the release's "
             "`SHA256SUMS` |")
    L.append("| Same release: `cross-field-six-parts-full-cut.srt` | caption 61, at 3:36 | the same line | fixed (thread 2's "
             "report; the chapters file re-read here matches `SHA256SUMS`) |")
    verdict = ("none of them names it as the vane's material" if bad == 0 else
               f"{bad} of them still name{'s' if bad == 1 else ''} it as the vane's material")
    return "\n".join(L) + (f"\n\n{n} lines in {len(files)} files still name ABD-900AM, against 45 lines in 11 files in "
                           f"the first round (`{B.PINS['t2_r1']['commit'][:7]}`); {verdict}.\n")


def c1_others(D) -> str:
    """How threads 1, 3 and 4 (and PR 630) use ABD-900AM, from the same scan."""
    L = ["| Where | Lines | How it uses ABD-900AM | Verdict |", "|---|---|---|---|"]
    rows = {
        "t1": ("thread 1", "lists it among printable alloys, and cites GT2023-102648 for creep life tripled by heat "
                           "treatment", "fine"),
        "t3": ("thread 3", "says GT2023-102648 calls ABD-900AM \"a candidate for future hot-section parts\"; its "
                           "`E2-T07` says PSM's vane is in \"a proprietary nickel superalloy\"", "right"),
        "t4": ("thread 4", "quotes the paper: \"a potential candidate material\", and says it \"does not say what the "
                           "Ontelaunee vanes are made of\"", "right"),
        "x630": ("PR 630's `ANCHORS_NEXT.md`", "\"the PSM ABD-900AM vane\" (a name, from the energy catalog's "
                                              "folder)", "reword when it is next edited"),
    }
    for key, (who, how, verdict) in rows.items():
        m = _mentions("e2_alloy", key)
        files = defaultdict(set)
        for r in m:
            files[r["path"].split("/")[-1]].add(int(r["line"]))
        where = "; ".join(f"`{f}` {', '.join(map(str, sorted(v)))}" for f, v in sorted(files.items()))
        L.append(f"| {who} | {where} | {how} | {verdict} |")
    return "\n".join(L) + "\n"


def c2_table(D) -> str:
    """E2's size: what each thread says now about the stand-in and the first article (heads)."""
    t1 = D["t1_total"]["E2-cooled-vane"]["part"]
    lab1 = t1.split("stand-ins:")[-1].split("stand-in:")[-1].strip()
    e2 = [r for r in D["t4"] if r["part_id"] == "E2-cooled-vane"]
    te = sum("trailing-edge coupon" in r["letter_part"] for r in e2)
    fs = sum("full-size slice" in r["letter_part"] for r in e2)
    old3 = {r["row_id"]: r for r in D["r1_t3_tests"]}
    new3 = {r["row_id"]: r for r in D["t3_tests"]}
    t5 = _mentions("e2_size", "t5")
    l5s = sorted({int(r["line"]) for r in t5 if "501F-class" in r["snippet"] and "stand-in" in r["snippet"]})
    l5f = sorted({int(r["line"]) for r in t5 if "trailing-edge coupon with" in r["snippet"]})
    t5s = ((f"stand-in (line {l5s[0]}): \"PSM's 501F-class row-1 vane (rebuilt to grade C in DAL PR 641: 166 mm span, "
            f"247 mm chord), beside the Siemens SGT-800 vane 1 (grade D)\"" if l5s else "stand-in: **not found**") + "; " +
           (f"first article (line {l5f[0]}): \"a trailing-edge coupon with the in-wall cooling (0.6-1 mm channels) and "
            "crack coupons\"" if l5f else "first article: **not found**"))

    def cd(rid):
        a, b = old3[rid], new3[rid]
        return (f"`{rid}` ${num(a['cost_low_usd']):,.0f}-${num(a['cost_high_usd']):,.0f}, {a['days_low']}-{a['days_high']} "
                f"days to ${num(b['cost_low_usd']):,.0f}-${num(b['cost_high_usd']):,.0f}, {b['days_low']}-"
                f"{b['days_high']} days")
    c = {k: B.PINS[k]["commit"][:7] for k in ("t1", "t3", "t4", "t5")}
    L = ["| Thread (head) | What it says now | Status |", "|---|---|---|",
         f"| 1 (`{c['t1']}`), E2's `part` label | {lab1.replace('|', '/')} | fixed in `484f1d7` |",
         f"| 3 (`{c['t3']}`) | {cd('E2-T01')} (two vanes a build on the EOS M 400-4); {cd('E2-T02')} (the large-part CT "
         "rate) | fixed in `845ca5a` and `c85dc37` |",
         f"| 4 (`{c['t4']}`), E2's {len(e2)} letters | {te} offer a trailing-edge coupon, {fs} a full-size slice | fixed in "
         "`ce06ab7` |",
         f"| 5 (`{c['t5']}`), `beyond.py` | {t5s.replace('|', '/')} | relabeled in `eaaecec`; the relabel moves no result "
         "(8 of 8 campaigns identical) |"]
    return "\n".join(L) + "\n"


def c3_table(D) -> str:
    """Thread 1's Intermountain rows by state, by clearance address and by current site (its new columns), against
    thread 4's regional cage makers."""
    t1c, t4c = B.PINS["t1"]["commit"][:7], B.PINS["t4"]["commit"][:7]
    states = {r["state_or_country"]: r for r in D["t1_states"]}
    comp = defaultdict(set)
    for r in D["t1_510k"]:
        if r.get("site_imw") == "1":
            comp[r["site_state"]].add(r.get("site_company") or r.get("company"))
    makers4 = {"UT": ["Nexus Spine", "Reliance Medical Systems", "Innovasis", "Vy Spine"],
               "AZ": ["Additive Implants", "Foundation Surgical Group"], "NV": ["Spinepoint", "Addivation Medical"],
               "CO": ["Highridge Medical"], "MT": ["Xtant Medical"]}
    L = [f"| State | Thread 1 (`{t1c}`), by the address on each product's latest 510(k): products, companies | Thread 1, "
         f"by current site (FDA registration and listing): products, companies | Companies at their current site in "
         f"thread 1's list | Thread 4's regional cage makers (`{t4c}`) |", "|---|---|---|---|---|"]
    tot = defaultdict(int)
    for st in ("UT", "AZ", "CO", "NV", "MT"):
        r = states.get(st, {})
        a = (int(r.get("products", 0) or 0), int(r.get("companies", 0) or 0))
        b = (int(r.get("products_current", 0) or 0), int(r.get("companies_current", 0) or 0))
        for k, v in zip(("p", "c", "pc", "cc"), a + b):
            tot[k] += v
        tot["t4"] += len(makers4[st])
        c = sorted(x for x in comp.get(st, ()) if x)
        L.append(f"| {st} | {a[0]}, {a[1]} | {b[0]}, {b[1]} | {', '.join(c) if c else '-'} | {len(makers4[st])}: "
                 f"{', '.join(makers4[st])} |")
    L.append(f"| **Region** | **{tot['p']}, {tot['c']}** | **{tot['pc']}, {tot['cc']}** | | **{tot['t4']}** |")
    return "\n".join(L) + "\n"


def c4_table(D) -> str:
    """The value of a month sooner: thread 1's head, the twin's summary, and thread 1 at the commit the campaign
    records name."""
    t1c, tw = B.PINS["t1"]["commit"][:7], B.PINS["t1_twin"]["commit"][:7]
    vc = sorted({r["values_commit"] for r in D["t5_runs"]})
    L = [f"| Part | Thread 1's head (`{t1c}`) | The twin's summary (thread 5, `{B.PINS['t5']['commit'][:7]}`) | Match? | "
         f"Thread 1 at `{tw}` (named in the campaign records: {', '.join(f'`{v}`' for v in vc)}) |",
         "|---|---|---|---|---|"]
    for pid in B.PARTS:
        h = num(D["t1_total"][pid]["value_per_month_earlier_usd_mid"])
        t = num(D["t5_arms"][(pid, "pkgfn")]["value_month_usd"])
        o = num(D["t1_twin"][pid]["value_per_month_earlier_usd_mid"])
        L.append(f"| `{pid}` | {money(h)} | {money(t)} | {'yes' if abs(h - t) < 1 else '**no**'} | {money(o)}"
                 f"{'' if abs(o - h) < 1 else ' (**differs**)'} |")
    return "\n".join(L) + "\n"


def _days(r, g):
    d = num(r[g])
    return d if d is not None and d <= B.HORIZON else None


def c5_table(D) -> str:
    """Thread 3's days (from the start of qualification, one pass at mid durations) against the twin's (from
    funding, per seed). For each arm: the median day of G1 over seeds that reach it, the median day of G5 (all
    seeds; missed counts as later than any), and the median of G5 less G1 over the seeds that reach G5."""
    g3 = {(r["part_id"], r["gate"]): r for r in D["t3_gates"]}
    L = ["| Part | Thread 3: G1 and G5, mid (low-high), days from the start of qualification | Thread 3: G1 to G5, mid "
         "(at the geometric middle, est.) | Arm | Twin: G1, median of seeds reaching it (seeds) | Twin: G5, median "
         "seed | Twin: G1 to G5, median of seeds reaching G5 |", "|---|---|---|---|---|---|---|"]
    for pid in B.PARTS:
        a, b = g3[(pid, "G1")], g3[(pid, "G5")]
        t3 = (f"G1 {num(a['day_mid']):,.0f}; G5 **{num(b['day_mid']):,.0f}** ({num(b['day_low']):,.0f}-"
              f"{num(b['day_high']):,.0f})")
        geo = math.sqrt(num(b["day_low"]) * num(b["day_high"])) - math.sqrt(num(a["day_low"]) * num(a["day_high"]))
        span = f"{num(b['day_mid']) - num(a['day_mid']):,.0f} ({geo:,.0f})"
        for i, arm in enumerate(B.ARMS):
            R = [r for r in D["t5_runs"] if r["part_id"] == pid and r["arm"] == arm]
            g1 = [x for x in (_days(r, "G1") for r in R) if x is not None]
            sp = [_days(r, "G5") - _days(r, "G1") for r in R if _days(r, "G5") is not None]
            c = B.t5_cell(D, pid, arm, "G5")
            g1t = f"{statistics.median(g1):,.0f} ({len(g1)}/{len(R)})" if g1 else f"not reached (0/{len(R)})"
            spt = f"{statistics.median(sp):,.0f} ({len(sp)} seed{'' if len(sp) == 1 else 's'})" if sp else "-"
            L.append(f"| {f'`{pid}`' if i == 0 else ''} | {t3 if i == 0 else ''} | {span if i == 0 else ''} | "
                     f"{B.ARM_LABEL[arm].split(' (')[0]} | {g1t} | {B.days_txt(c)} ({c['reached']}/{c['n']}) | {spt} |")
    return "\n".join(L) + "\n"


FT1_OK = re.compile(r"316L|316H|stand-in|proxy|geometry|AlSi10Mg|once a|not IN718|cannot|can't|can not|nickel powder",
                    re.I)


def _fa_clause(text: str) -> str:
    """The first-article clause of a letter's part description (from "first article" on)."""
    i = text.lower().find("first article")
    return text[i:] if i >= 0 else text


def c6_table(D) -> str:
    """For each part: how threads 1, 2 and 4 (and PR 630) label FT-1's role, and whether they say FT-1 can't print
    the part's alloy today. Thread 4 counted per target (its `letter_part` column)."""
    t1 = {r["part_id"]: r for r in _mentions("ft1", "t1") if r["column"] == "part"}
    L = [f"| Part | Alloy; FT-1 today | Thread 1's stand-in label (`{B.PINS['t1']['commit'][:7]}`) | Says what FT-1 "
         f"prints? | Thread 4's letters (`{B.PINS['t4']['commit'][:7]}`): targets whose `letter_part` puts a first "
         "article on FT-1, and how many say what FT-1 prints | PR 630 `anchor_inputs.csv` (`lab_note`; outside the "
         "five threads) |", "|---|---|---|---|---|---|"]
    x630 = defaultdict(list)
    for r in _mentions("ft1", "x630"):
        if r["path"].endswith(".csv"):
            x630[r["part_id"] or r["row"]].append(r)
    for pid in B.PARTS:
        p1 = D["t1_total"][pid]["part"]
        m = re.search(r"\(([^()]*FT-1[^()]*)\)\s*$", p1) or re.search(r"([^;(]*on FT-1[^;)]*)", p1)
        lab = m.group(1).strip() if m else "-"
        if "trailing-edge coupon" in p1:
            lab = p1[p1.index("trailing-edge coupon"):].strip()
        rows4 = [r for r in D["t4"] if r["part_id"] == pid and "FT-1" in r["letter_part"]]
        ok4 = sum(1 for r in rows4 if FT1_OK.search(_fa_clause(r["letter_part"])))
        n4 = len([r for r in D["t4"] if r["part_id"] == pid])
        xs = [r for r in x630.get(pid, []) if r["column"] == "lab_note"]
        clause = [c.strip() for x in xs for c in re.split(r"[;:]", x["snippet"]) if "FT-1" in c]
        xt = f"\"{clause[0]}\"" if clause else "-"
        ok1 = "yes" if re.search(r"316L", lab) else "**no**"
        L.append(f"| `{pid}` | {B.MATERIAL[pid]}; {B.FT1_ALLOY[pid]} | {lab} | {ok1} | {len(rows4)} of {n4}; "
                 f"{ok4} say it | {xt} |")
    return "\n".join(L) + "\n"


def _fa_rows(rows: list[dict], pid: str) -> set:
    """The rows the twin's first article (D3) runs: the first inspection and the first test of the part's G4
    sequence (thread 5's sources_map.apply_gates)."""
    pt = sorted([r for r in rows if r["part_id"] == pid and r["gate"] == "G4" and r["sequence"]],
                key=lambda r: float(r["sequence"]))
    insp = [r for r in pt if r["kind"].startswith("inspect")][:1]
    func = [r for r in pt if r["kind"] == "test"][:1]
    return {r["row_id"] for r in (insp + func or pt[:2])}


def c7_table(D) -> str:
    """Thread 3's test rows at the commit the twin read against thread 3's head: every column that differs, its value
    in this synthesis's first round, and what the twin does with it."""
    old = {r["row_id"]: r for r in D["t3_twin_tests"]}
    new = {r["row_id"]: r for r in D["t3_tests"]}
    r1 = {r["row_id"]: r for r in D["r1_t3_tests"]}
    tw, hd, c1 = B.PINS["t3_twin"]["commit"][:7], B.PINS["t3"]["commit"][:7], B.PINS["t3_r1"]["commit"][:7]
    fa = set().union(*(_fa_rows(D["t3_twin_tests"], p) for p in B.PARTS))
    L = [f"| Row | Column | Thread 3 at `{tw}` (the twin read) | First round, `{c1}` | Head, `{hd}` | What the twin does "
         "with it |", "|---|---|---|---|---|---|"]
    n = 0
    text_only = defaultdict(list)
    for rid in sorted(set(old) | set(new)):
        a, b = old.get(rid), new.get(rid)
        if a is None or b is None:
            L.append(f"| `{rid}` | (row) | {'missing' if a is None else 'present'} | | "
                     f"{'missing' if b is None else 'present'} | - |")
            n += 1
            continue
        for col in b:
            if col in a and a[col] != b[col] and col not in ("lab", "route", "test", "standard", "depends_on"):
                m = r1.get(rid, {}).get(col, "")
                if col in ("cost_low_usd", "cost_high_usd"):
                    does = "spend (not days)"
                    if rid in fa and col == "cost_low_usd":
                        does = "**the first article's spend (D3, low case)**, and spend"
                elif col in ("days_low", "days_high"):
                    does = ("**the first article's days (D3, low case) and the G4 program's days**" if rid in fa
                            else f"**days of a step in the {a['gate']} program**")
                elif col == "specimens":
                    does = ("design values (G3), if it is the part's first tensile row" if "tensile" in a["test"].lower()
                            else "nothing (specimens are read only from the first G3 tensile row)")
                else:
                    does = "nothing"
                L.append(f"| `{rid}` | `{col}` | {a[col]} | {m} | {b[col]} | {does} |")
                n += 1
        for col in ("test", "lab", "route"):
            if a.get(col) != b.get(col):
                text_only[col].append(rid)
    if n == 0:
        L.append("| - | - | - | - | - | - |")
    tail = "; ".join(f"`{c}` in {len(v)} rows ({', '.join(f'`{x}`' for x in v)})" for c, v in text_only.items())
    return "\n".join(L) + (f"\n\nText only, which the twin does not read: {tail}.\n" if tail else "\n")


def _order(rows, key="seq"):
    return [r["row_id"] for r in sorted(rows, key=lambda r: int(r[key]))]


def c8_order(D) -> str:
    t2c, p3 = B.PINS["t2"]["commit"][:7], B.PINS["t3"]["commit"][:7]
    src = sorted({r["source"].split("@")[-1].strip()[:7] for r in D["t2_order"] if r.get("source")})
    L = [f"| Part | Animated order (thread 2, `{t2c}`; its `test_order.csv` names thread 3 at "
         f"{', '.join(f'`{x}`' for x in src) or 'its head'}) | Thread 3, `{p3}` | Match? |", "|---|---|---|---|"]
    for pid in B.PARTS:
        a = _order([r for r in D["t2_order"] if r["part_id"] == pid])
        f = _order([r for r in D["t3_tests"] if r["part_id"] == pid and r["sequence"]], "sequence")
        L.append(f"| `{pid}` | {' > '.join(x.split('-')[1] for x in a)} | {' > '.join(x.split('-')[1] for x in f)} | "
                 f"{'yes' if a == f else '**no**'} |")
    return "\n".join(L) + "\n"


def letters_check(D) -> str:
    """Every 'low-high (mid m)' figure in thread 4's letter_volume column against thread 1's rows at its head."""
    triples = defaultdict(set)
    for r in D["t1"]:
        if r["units_low"]:
            triples[r["part_id"]].add(tuple(f"{num(r[k]):,.0f}" for k in ("units_low", "units_high", "units_mid")))
    n = bad = 0
    misses = []
    for r in D["t4"]:
        v = r["letter_volume"].split("[thread 1")[0]
        for lo, hi, mid in re.findall(r"([\d,]+)-([\d,]+) \(mid ([\d,]+)\)", v):
            n += 1
            if (lo, hi, mid) not in triples[r["part_id"]]:
                bad += 1
                misses.append(f"{r['part_id']} {r['target']}: {lo}-{hi} (mid {mid})")
    out = (f"{n} volume figures in the `letter_volume` column of all {len(D['t4'])} targets checked against thread "
           f"1's rows at `{B.PINS['t1']['commit'][:7]}`: **{n - bad} match, {bad} differ**.")
    if misses:
        out += " Differ: " + "; ".join(misses) + "."
    return out + "\n"


def failures_table(D) -> str:
    """Thread 5's own counts for E2 and I1, per arm (medians over the 12 seeds, and how far the seeds got)."""
    L = ["| Part | Arm | Programs started | First articles (failed) | Design-value sets failed | Seeds that stop at "
         "each last gate | G3 | G4 | G5 |", "|---|---|---|---|---|---|---|---|---|"]
    for pid in ("E2-cooled-vane", "I1-interbody-cage"):
        for arm in B.ARMS:
            R = [r for r in D["t5_runs"] if r["part_id"] == pid and r["arm"] == arm]

            def med(k):
                return f"{statistics.median(num(r[k], 0) for r in R):g}"

            def tot(k):
                return f"{sum(num(r[k], 0) for r in R):g}"
            last = defaultdict(int)
            for r in R:
                got = [g for g in B.GATES if _days(r, g) is not None]
                last[got[-1] if got else "none"] += 1
            lt = ", ".join(f"{g} {k}" for g, k in sorted(last.items(), key=lambda x: (B.GATES + ["none"]).index(x[0])
                                                                        if x[0] in B.GATES else -1))
            cells = [B.t5_cell(D, pid, arm, g) for g in ("G3", "G4", "G5")]
            L.append(f"| `{pid}` | {B.ARM_LABEL[arm].split(' (')[0]} | {tot('programs')} (median {med('programs')}) "
                     f"| {tot('fa')} ({tot('fa_fail')}) | {tot('dv_fail')} | {lt} | "
                     + " | ".join(f"{c['reached']}/{c['n']}" for c in cells) + " |")
    return "\n".join(L) + "\n"


def write(D) -> None:
    blocks = {"c1": c1_table(D), "c1others": c1_others(D), "c2": c2_table(D), "c3": c3_table(D),
              "c4": c4_table(D),
              "c5": c5_table(D), "c6": c6_table(D), "c7": c7_table(D), "c8order": c8_order(D),
              "letters": letters_check(D)}
    path = HERE / "CONSISTENCY.md"
    text = path.read_text()
    for k, v in blocks.items():
        if f"BEGIN generated: {k} -->" in text:
            text = B.replace_block(text, k, v)
    path.write_text(text)


def readme_blocks(D) -> dict:
    return {"failures": failures_table(D)}
