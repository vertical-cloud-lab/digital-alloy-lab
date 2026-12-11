"""Collect the parts still graded C or D from every FIDELITY.md of the six subsystem reconstructions (#363).

    python desktop-lpbf/fast-track/cad/ft_grades.py      # -> cad/out/grades.md
"""
import collections
import os
import re
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FILES = [("laser-optics (#357)", "fast-track/cad/vendor/laser-optics/FIDELITY.md"),
         ("motion-powder (#359)", "fast-track/cad/vendor/motion-powder/FIDELITY.md"),
         ("enclosure-frame (#362)", "fast-track/cad/vendor/enclosure-frame/FIDELITY.md"),
         ("gas-vacuum (#361)", "fast-track/cad/vendor/gas-vacuum/FIDELITY.md"),
         ("electronics (#356)", "cad/vendor/electronics/FIDELITY.md"),
         ("monitoring (#360)", "fast-track/cad/vendor/monitoring/FIDELITY.md")]
link = re.compile(r"\[([^\]]*)\]\([^)]*\)")
def clean(t, n=None):
    t = link.sub(r"\1", t).replace("**", "").replace("`", "").replace("|", "/").strip()
    t = re.sub(r"\s+", " ", t)
    if n and len(t) > n:
        t = t[:n].rsplit(" ", 1)[0] + " ..."
    return t
def cells(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    # split on | not inside backticks or links (good enough for these files)
    out, cur, depth = [], "", 0
    for ch in s:
        if ch in "[(": depth += 1
        if ch in "])": depth = max(0, depth - 1)
        if ch == "|" and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return [c.strip() for c in out]
def grades_in(cell):
    c = clean(cell)
    # a grade letter stands alone: not part of a word or a part number ("D-sub", "M-12", "M8", "C14" are not grades;
    # #364: "D-sub" in the RTC4's cell had counted as a D)
    found = re.findall(r"(?<![A-Za-z0-9-])([ABCDM])(?![A-Za-z0-9]|-[A-Za-z0-9])", c)
    return found, c
RAISE = re.compile(r"(Measure on arrival[^.]*\.|measure[^.]*on arrival[^.]*\.|To lift[^.]*\.|would (?:lift|raise)[^.]*\.)", re.I)
rows, counts = [], collections.OrderedDict()
for sub, rel in FILES:
    txt = open(os.path.join(ROOT, rel)).read().split("\n")
    cnt = collections.Counter()
    i = 0
    section = ""
    while i < len(txt):
        ln = txt[i]
        if ln.startswith("#"):
            section = clean(ln.lstrip("#"))
        if ln.startswith("|") and i + 1 < len(txt) and re.match(r"^\|\s*:?-{2,}", txt[i + 1]):
            hdr = [clean(h).lower() for h in cells(ln)]
            gi = next((k for k, h in enumerate(hdr) if h.startswith("grade")), None)
            i += 2
            while i < len(txt) and txt[i].startswith("|"):
                cs = cells(txt[i])
                if gi is not None and gi < len(cs) and hdr[0] != "grade":
                    gs, gtxt = grades_in(cs[gi])
                    worst = max(gs, key=lambda g: "MABCD".index(g)) if gs else None
                    if worst:
                        cnt[worst] += 1
                    if any(g in ("C", "D") for g in gs):
                        rest = " ".join(clean(c) for k, c in enumerate(cs) if k not in (0, gi))
                        m = RAISE.search(" ".join(cs))
                        rows.append(dict(sub=sub, part=clean(cs[0], 140), grade=gtxt, section=section,
                                         why=clean(rest, 260), raise_=clean(m.group(1), 220) if m else ""))
                i += 1
            continue
        i += 1
    counts[sub] = cnt
# the "still D" sections, verbatim pointers
out = ["# Parts still grade C or D (#363)", "",
       "Collected by [`../ft_grades.py`](../ft_grades.py) (`python desktop-lpbf/fast-track/cad/ft_grades.py`) from every `FIDELITY.md` of the six subsystem reconstructions on the merged model "
       "(laser-optics #357, motion-powder #359, enclosure-frame #362, gas-vacuum #361, electronics #356, monitoring #360). "
       "Grades as each file defines them: **A** the maker's CAD, **B** a dimensioned drawing or datasheet, **C** scaled "
       "from photos or a drawing with the rest estimated, **D** an envelope; **M** a part we make, drawn from `fab/parts.py`. "
       "A row graded, say, \"B overall, C details\" is listed here for its C. The parts are each file's own table rows, so a row "
       "can be a family of parts.", "",
       "## Counts (rows, by the worst grade in the row)", "",
       "| Subsystem | A | B | C | D | M | rows |", "|---|---|---|---|---|---|---|"]
tot = collections.Counter()
for sub, c in counts.items():
    tot.update(c)
    out.append(f"| {sub} | {c['A']} | {c['B']} | {c['C']} | {c['D']} | {c['M']} | {sum(c.values())} |")
out.append(f"| **all** | {tot['A']} | {tot['B']} | **{tot['C']}** | **{tot['D']}** | {tot['M']} | {sum(tot.values())} |")
out += ["", "## The C and D rows", "",
        "\"What would raise it\" quotes the file where it names a drawing or CAD to get; otherwise the general answer is "
        "the maker's drawing or CAD (to B or A). Parts to measure when they arrive are not listed here but in one list, "
        "the fast-track README's [measure on arrival](../../README.md#310a-measure-on-arrival-364) (#364).", "",
        "| Subsystem | Part | Grade | Why (the file's source and notes, trimmed) | What would raise it |", "|---|---|---|---|---|"]
for r in rows:
    ra = r["raise_"]
    if ra and re.search(r"arriv", ra, re.I):            # #364: the measuring is in the README's list, not here
        ra = "measuring it (README's list)"
    out.append(f"| {r['sub']} | {r['part']} | {r['grade']} | {r['why']} | {ra or 'the maker drawing or CAD'} |")
out += ["", "Each file's own \"still D\" section says what would lift those: "
        "[gas-vacuum](../vendor/gas-vacuum/FIDELITY.md#still-d-and-what-would-lift-each), "
        "[motion-powder](../vendor/motion-powder/FIDELITY.md#what-is-still-d-and-why).", ""]
os.makedirs(os.path.join(ROOT, "fast-track/cad/out"), exist_ok=True)
open(os.path.join(ROOT, "fast-track/cad/out/grades.md"), "w").write("\n".join(out))
print("\n".join(out[:16]))
print(len(rows), "C/D rows")
