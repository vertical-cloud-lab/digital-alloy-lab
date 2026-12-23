"""Generated tables for CONSISTENCY.md and the README's failure table (called by ``build_synthesis.py``)."""
from __future__ import annotations

import math
import re
import statistics
from collections import defaultdict

import build_synthesis as B
from build_synthesis import HERE, INP, money, num

T2 = "assemblies/cross-field/"
# C1: what each thread 2 file says about E2's alloy, and the change. Keyed by path under assemblies/cross-field/.
C1_FIX = {
    "README.md": ("the part table and the E2 paragraph call the vane \"the part PSM's GTOP7 prints in ABD-900AM\"; the "
                  "components table labels it \"Printed ABD-900AM row-1 vane\"",
                  "say \"a proprietary nickel superalloy (PSM; not public)\"; keep ABD-900AM only as a published "
                  "candidate alloy, citing GT2023-102648"),
    "scripts/narration.py": ("the E2 narration: \"...upgrade prints in ABD-900AM, a nickel superalloy\"; a "
                             "pronunciation entry for ABD-900AM",
                             "\"...upgrade prints in its own nickel superalloy\"; re-voice the E2 clip and the full "
                             "cut, regenerate both `.srt` files; the pronunciation entry can stay"),
    "scripts/e2_vane.py": ("the docstring, the scene title and the exploded-view label \"Printed ABD-900AM row-1 vane "
                           "(anchor)\"", "\"Printed row-1 vane, nickel superalloy (anchor)\"; re-render the E2 stills "
                                         "and the labeled glTF"),
    "scripts/compose.py": ("the E2 title card: `mat=\"ABD-900AM, powder bed fusion\"`",
                           "`mat=\"nickel superalloy (proprietary), powder bed fusion\"`; re-render the card"),
    "scripts/tests.py": ("the material key `abd900` for the vane in the test scenes", "rename the key (for example "
                                                                                    "`ni_superalloy`); no visible change"),
    "scripts/stations.py": ("the engine station's vane ring uses material `abd900`", "the same rename; no visible "
                                                                                     "change"),
    "scripts/lib.py": ("the vane's folder path and the `abd900` material", "the rename, and the new folder path if "
                                                                         "the folder is renamed"),
    "scripts/bundle.py": ("the vane's folder and file names", "the new folder and file names if renamed"),
    "vane/psm-gtop7-abd900-am-row1-vane/part.yaml": ("slug, catalog id, `material: ABD-900AM`, the source note "
                                                     "\"guide vanes in ABD-900AM (about 35 % gamma prime)\" and the "
                                                     "claim \"PSM's GTOP7 row-1 vane is printed in ABD-900AM\"",
                                                     "`material: nickel superalloy (PSM proprietary; not public)`; "
                                                     "drop the 35 % gamma prime (that is ABD-900AM's); reword the "
                                                     "claim; a slug without the alloy, for example "
                                                     "`psm-gtop7-row1-vane`"),
    "vane/psm-gtop7-abd900-am-row1-vane/RECONSTRUCTION.md": ("title, intro, the material line, the source row, the "
                                                            "claims list and the mass \"6875.7 g in ABD-900AM by "
                                                            "handbook density\"",
                                                            "the same rewording; the mass as \"about 6.9 kg at a "
                                                            "typical nickel-superalloy density of 8.2 g/cm3 (est.)\""),
    "vane/psm-gtop7-abd900-am-row1-vane/build.py": ("docstring, the density entry, source notes, slug, catalog id, "
                                                   "`material=\"ABD-900AM\"`, the claim and the intro text",
                                                   "the same changes as `part.yaml`, then rebuild the STEP, STL and "
                                                   "`RECONSTRUCTION.md`"),
}


def _mentions(kind: str, key: str | None = None) -> list[dict]:
    return [r for r in B.read_csv(INP / "mentions.csv") if r["kind"] == kind and (key is None or r["key"] == key)]


def c1_table(D) -> str:
    """Every line in thread 2's branch that names ABD-900AM (from the fetch's scan), grouped by file, with the
    change, plus the two caption files on the draft release."""
    by = defaultdict(set)
    for r in _mentions("e2_alloy", "t2"):
        by[r["path"].replace(T2, "")].add(int(r["line"]))
    c = B.PINS["t2"]["commit"]
    L = [f"| File in thread 2 (`{c[:7]}`) | Lines | What it says | Change |", "|---|---|---|---|"]
    n = 0
    for path in sorted(by, key=lambda p: (p.count("/"), p)):
        lines = sorted(by[path])
        n += len(lines)
        what, fix = C1_FIX.get(path, ("names ABD-900AM", "reword"))
        L.append(f"| [`{path}`]({B.url_blob('t2', T2 + path)}) | {', '.join(map(str, lines))} | {what} | {fix} |")
    L.append("| Release `anchors-cross-field-assemblies` (draft): `E2-cooled-vane.srt` | caption 3 (line 11) | "
             "\"prints in ABD-900AM, a nickel superalloy.\" | regenerate from the new narration |")
    L.append("| Same release: `cross-field-six-parts-full-cut.srt` | caption 61 (line 243), at 3:36 | the same line | "
             "regenerate; re-splice the full cut and its chapters |")
    L.append("| Same release: the E2 clip, the full cut, the E2 stills and glTF | voice at 0:08 of the E2 clip and "
             "3:33 of the full cut; the exploded label | the narration above and the label from `e2_vane.py` | "
             "re-render after the script changes |")
    return "\n".join(L) + f"\n\n{n} lines in {len(by)} files on the branch, plus the release's captions, voice and " \
                          "labels.\n"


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


def c3_table(D) -> str:
    """Thread 1's Intermountain rows by state against the distinct companies in its own 510(k) list, and thread 4's
    regional cage makers."""
    t1c, t4c = B.PINS["t1"]["commit"][:7], B.PINS["t4"]["commit"][:7]
    states = {r["state_or_country"]: r for r in D["t1_states"]}
    comp = defaultdict(set)
    for r in D["t1_510k"]:
        if r["imw"] == "1":
            comp[r["state"]].add(r["catalog_oem"].split(" (")[0])
    t4 = defaultdict(list)
    for r in D["t4"]:
        if r["part_id"] == "I1-interbody-cage" and r["region"] in B.REGIONAL:
            st = r["location"].split(",")[-1].strip()
            t4[st].append(r["target"])
    makers4 = {"UT": ["Nexus Spine", "Reliance Medical Systems", "Innovasis", "Vy Spine"],
               "AZ": ["Additive Implants", "Foundation Surgical Group"], "NV": ["Spinepoint", "Addivation Medical"],
               "CO": ["Highridge Medical"], "MT": ["Xtant Medical"]}
    L = [f"| State | Thread 1 `i1_cage_by_state.csv` (`{t1c}`): products, holders | Distinct companies in thread 1's "
         f"510(k) list | Thread 4's regional cage makers (`{t4c}`) |", "|---|---|---|---|"]
    tot1 = tot_c = tot4 = 0
    for st in ("UT", "AZ", "CO", "NV", "MT"):
        r = states.get(st)
        pr = f"{r['products']}, {r['holders']}" if r else "no row"
        tot1 += int(r["holders"]) if r else 0
        c = sorted(comp.get(st, ()))
        tot_c += len(c)
        tot4 += len(makers4[st])
        L.append(f"| {st} | {pr} | {len(c)}: {', '.join(c) if c else '-'} | {len(makers4[st])}: "
                 f"{', '.join(makers4[st])} |")
    L.append(f"| **Region** | **{tot1} holders** | **{tot_c}** | **{tot4}** |")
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
            spt = f"{statistics.median(sp):,.0f} ({len(sp)} seeds)" if sp else "-"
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
    L = ["| Part | Alloy; FT-1 today | Thread 1's stand-in label | Thread 4's letters: targets whose `letter_part` puts "
         "a first article on FT-1, and how many say what FT-1 prints | PR 630 `anchor_inputs.csv` (`lab_note`) |",
         "|---|---|---|---|---|"]
    x630 = defaultdict(list)
    for r in _mentions("ft1", "x630"):
        if r["path"].endswith(".csv"):
            x630[r["part_id"] or r["row"]].append(r)
    for pid in B.PARTS:
        p1 = D["t1_total"][pid]["part"]
        m = re.search(r"\(([^()]*FT-1[^()]*)\)\s*$", p1) or re.search(r"([^;(]*on FT-1[^;)]*)", p1)
        lab = m.group(1).strip() if m else "-"
        rows4 = [r for r in D["t4"] if r["part_id"] == pid and "FT-1" in r["letter_part"]]
        ok4 = sum(1 for r in rows4 if FT1_OK.search(_fa_clause(r["letter_part"])))
        n4 = len([r for r in D["t4"] if r["part_id"] == pid])
        xs = [r for r in x630.get(pid, []) if r["column"] == "lab_note"]
        clause = [c.strip() for x in xs for c in re.split(r"[;:]", x["snippet"]) if "FT-1" in c]
        xt = f"\"{clause[0]}\"" if clause else "-"
        L.append(f"| `{pid}` | {B.MATERIAL[pid]}; {B.FT1_ALLOY[pid]} | {lab} | {len(rows4)} of {n4}; "
                 f"{ok4} say it | {xt} |")
    return "\n".join(L) + "\n"


def c7_table(D) -> str:
    """Thread 3's test rows at the commit the twin read against thread 3's head: every column that differs."""
    old = {r["row_id"]: r for r in D["t3_twin_tests"]}
    new = {r["row_id"]: r for r in D["t3_tests"]}
    tw, hd = B.PINS["t3_twin"]["commit"][:7], B.PINS["t3"]["commit"][:7]
    L = [f"| Row | Column | Thread 3 at `{tw}` (the twin read) | Thread 3's head, `{hd}` | Does the twin read it? |",
         "|---|---|---|---|---|"]
    reads = {"specimens": "for G3 design values only on the first tensile row (`I1-M02` for I1); not this row",
             "cost_low_usd": "yes, as spend (not days)", "cost_high_usd": "yes, as spend (not days)",
             "byu_or_outside": "no", "days_low": "yes", "days_high": "yes"}
    n = 0
    text_only = defaultdict(list)
    for rid in sorted(set(old) | set(new)):
        a, b = old.get(rid), new.get(rid)
        if a is None or b is None:
            L.append(f"| `{rid}` | (row) | {'missing' if a is None else 'present'} | "
                     f"{'missing' if b is None else 'present'} | - |")
            n += 1
            continue
        for col in b:
            if col in a and a[col] != b[col] and col not in ("lab", "route", "test", "standard", "depends_on"):
                L.append(f"| `{rid}` | `{col}` | {a[col]} | {b[col]} | {reads.get(col, 'no')} |")
                n += 1
        for col in ("test", "lab", "route"):
            if a.get(col) != b.get(col):
                text_only[col].append(rid)
    if n == 0:
        L.append("| - | - | - | - | - |")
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
    blocks = {"c1": c1_table(D), "c1others": c1_others(D), "c3": c3_table(D), "c4": c4_table(D),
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
