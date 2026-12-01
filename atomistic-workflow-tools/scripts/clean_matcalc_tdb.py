"""Make a MatCalc open database (mc_al) loadable by pycalphad.

MatCalc's TDB dialect is Latin-1 and adds commands and parameter types that
pycalphad's parser rejects. This removes exactly those and keeps every G, L, TC
and BMAGN parameter:
  - commands REFERENCE_ELEMENT, ATTACH_CONTRIBUTION, ADD_COMPOSITION_SET
  - parameters HMVA (vacancy formation enthalpy) and SE
Usage: python clean_matcalc_tdb.py in.tdb out.tdb
"""
import re
import sys
import warnings

warnings.filterwarnings("ignore")
from pycalphad import Database

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="latin-1").read().replace("\r", "")
counts = {}
for kw in ("REFERENCE_ELEMENT", "ATTACH_CONTRIBUTION", "ADD_COMPOSITION_SET"):
    text, counts[kw] = re.subn(r"^[ \t]*" + kw + r"\b[^!]*!", "", text, flags=re.M)
for ptype in ("HMVA", "SE"):
    text, counts[f"PARAMETER {ptype}"] = re.subn(
        r"^[ \t]*PARAMETER[ \t]+" + ptype + r"\([^!]*!", "", text, flags=re.M
    )
open(dst, "w", encoding="utf-8").write(text)
print("removed:", counts)
db = Database(dst)
print("elements:", sorted(str(e) for e in db.elements))
print("phases:", len(db.phases), "parameters:", len(db._parameters))
