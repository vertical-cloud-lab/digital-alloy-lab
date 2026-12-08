#!/usr/bin/env python
"""Rewrite a MatCalc open .tdb (ODbL 1.0) into plain TDB syntax that pycalphad 0.12 can parse.

Run with -I on the untrusted download:  python -I sanitize_matcalc_tdb.py in.tdb out.tdb
- decodes latin-1 and drops non-ASCII characters (only in comments/author names);
- drops MatCalc-only commands: REFERENCE_ELEMENT, ADD_COMPOSITION_SET, ATTACH_CONTRIBUTION
  (so the BCC_B2 order/disorder coupling is lost: exclude BCC_B2 from calculations), and the
  free-text reference list;
- splits PARAMETER commands glued together by a missing "!";
- expands the abbreviations PARAM -> PARAMETER and CONST -> CONSTITUENT;
- drops MatCalc vacancy parameters (HMVA, SMVA), which pycalphad does not know;
- drops any command pycalphad's grammar still rejects, and lists it;
- rewrites "REF:137" reference tags as "REF137", and fixes "G(PHASE;..." and "6000.00.00" typos.
Download: https://www.matcalc.at/images/stories/Download/Database/mc_fe_v2062.tdb
(sha256 aa02077eac3f602dd7479cbeafb09b450e282716752b3ae2b1fc3a57d9c64865, checked 2026-12-04).
"""
import re
import sys

KEEP = {"ELEMENT", "SPECIES", "FUNCTION", "TYPE_DEFINITION", "PHASE", "CONSTITUENT", "PARAMETER",
        "DEFINE_SYSTEM_DEFAULT", "DEFAULT_COMMAND", "DATABASE_INFO", "VERSION_DATE"}
ALIAS = {"PARAM": "PARAMETER", "CONST": "CONSTITUENT"}


def main(src, dst):
    txt = open(src, encoding="latin-1").read().encode("ascii", "ignore").decode()
    lines = [ln.split("$")[0] for ln in txt.splitlines()]  # "$" starts a comment, also mid-line
    out, dropped = [], {}
    raw = []
    for cmd in " ".join(lines).split("!"):
        # a missing "!" in v2.062 glues two PARAMETER commands together: split them again
        raw.extend(re.split(r"\s(?=PARA\w*\s+\w+\()", cmd, flags=re.IGNORECASE))
    for cmd in raw:
        w = cmd.split()
        if not w:
            continue
        kw = ALIAS.get(w[0].upper(), w[0].upper())
        if kw not in KEEP:
            dropped[kw[:20]] = dropped.get(kw[:20], 0) + 1
            continue
        if kw == "PARAMETER" and re.match(r"(HMVA|SMVA)\(", w[1].upper()):
            dropped["PARAMETER " + w[1][:4]] = dropped.get("PARAMETER " + w[1][:4], 0) + 1
            continue  # MatCalc vacancy-formation parameters, unknown to pycalphad
        body = " ".join([kw] + w[1:])
        body = re.sub(r"REF:(\w+)", r"REF\1", body)
        body = re.sub(r"(\d+\.\d+)(?:\.\d+)+", r"\1", body)  # typo "6000.00.00" -> "6000.00"
        if kw == "PARAMETER":  # typo seen in v2.062: G(G_PHASE;FE:CU:SI;0) -> G(G_PHASE,FE:CU:SI;0)
            body = re.sub(r"^PARAMETER (\w+)\((\w+);", r"PARAMETER \1(\2,", body)
        out.append(body + " !")
    # last resort: drop any remaining command that pycalphad's own TDB grammar rejects (reported)
    from pycalphad.io.tdb import _tdb_grammar
    grammar, good = _tdb_grammar(), []
    for body in out:
        try:
            grammar.parse_string(body[:-1].upper())
            good.append(body)
        except Exception:
            dropped["unparseable: " + body[:60]] = 1
    out = good
    open(dst, "w").write("\n".join(out) + "\n")
    print("kept %d commands; dropped %s" % (len(out), dropped))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
