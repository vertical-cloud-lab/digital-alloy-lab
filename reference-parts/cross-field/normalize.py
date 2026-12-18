"""Cross-field vocabularies for the merged reference-parts catalog (issue 569).

Each function takes one catalog row (a dict with the aerospace catalog's columns) and returns normalized values.
The original text is never changed: normalized values go into new columns next to it.
"""
from __future__ import annotations

import re

# ----------------------------------------------------------------------------------------------------------------
# materials
# ----------------------------------------------------------------------------------------------------------------
# (regex, normalized name, family). Order matters only when two rules match the same text span: the earlier
# (more specific) rule wins. The primary alloy of a row is the one mentioned first in its `material` text.
FAMILIES = ["aluminum", "steel", "nickel", "titanium", "copper", "refractory", "cobalt", "other", "not stated"]

MATERIAL_RULES = [
    # --- nickel --------------------------------------------------------------------------------------------
    (r"GRX-?810", "GRX-810", "nickel"),
    (r"ABD[-\s®]*900", "ABD-900AM", "nickel"),
    (r"\bNP-?110\b", "NP110", "nickel"),
    (r"CM\s*-?247|Mar-?M-?247", "CM247LC", "nickel"),
    (r"Ren[eé]\s*\d+", "René (cast Ni superalloy)", "nickel"),
    (r"Hastelloy\s*-?X\b|Haynes\s*X\b|\bHX\b|Alloy\s*X\b|\bHastelloy\b(?!\s*C)", "Hastelloy X", "nickel"),
    (r"Hastelloy\s*C-?\d*|\bC-?276\b|\bC-?22\b", "Hastelloy C", "nickel"),
    (r"Haynes\s*-?282|\bAlloy\s*282\b|\b282\b", "Haynes 282", "nickel"),
    (r"Haynes\s*-?230", "Haynes 230", "nickel"),
    (r"Haynes\s*-?214", "Haynes 214", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy|N0?6)\s*-?625|\b625\b|ERNiCrMo-?3", "IN625", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy|N0?7)\s*-?718|\b718\b|IN\s*718", "IN718", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy)\s*-?939|\b939\b", "IN939", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy)\s*-?617|\b617\b", "Alloy 617", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy)\s*-?713|\b713\s*(?:LC|C)?\b", "IN713", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy)\s*-?738|\b738\s*LC\b", "IN738LC", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy)\s*-?690", "Alloy 690", "nickel"),
    (r"(?:Inconel|IN|Alloy|alloy)\s*-?600\b", "Alloy 600", "nickel"),
    (r"Monel|\bNi-?Cu\b|Alloy\s*400\b|K-?500", "Monel (Ni-Cu)", "nickel"),
    (r"Waspaloy", "Waspaloy", "nickel"),
    (r"\bNiTi\b|[Nn]itinol|nickel[- ]titanium", "NiTi", "other"),
    (r"Inconel|nickel[- ]?based?\s+(?:super)?alloy|nickel superalloy|nickel alloy|Ni[- ]based?\s+(?:super)?alloy|"
     r"\bsuperalloy|Ni-?Cr(?:-?Mo)?\s+alloy|Ni\s+alloy", "nickel alloy (grade not stated)", "nickel"),
    # --- cobalt --------------------------------------------------------------------------------------------
    (r"Stellite\s*\d*|\bStellite\b", "Stellite (Co-Cr-W)", "cobalt"),
    (r"Haynes\s*-?188|L-?605|Haynes\s*25\b", "Haynes 188 / L-605", "cobalt"),
    (r"MAR-?M-?509", "MAR-M-509", "cobalt"),
    (r"Wirobond|remanium|Mediloy|Starbond|\bSP2\b|EOS\s*CobaltChrome\s*SP2|Co-?Cr-?(?:Mo-?)?W\b|CoCrW|CoCrMoW|"
     r"Co-?Cr-?W-?Mo|CoCrMo\s*W", "CoCr dental (Co-Cr-Mo-W)", "cobalt"),
    (r"Co-?28Cr-?6Mo|CoCrMo|Co-?Cr-?Mo|F75\b|F1537|\bMP1\b|CobaltChrome\s*MP1|cobalt[- ]chrom(?:e|ium)[- ]molybdenum", "CoCrMo", "cobalt"),
    (r"cobalt[- ]chrom(?:e|ium)|(?<!Ni-)\bCoCr\b|(?<!Ni-)\bCo-?Cr\b|cobalt alloy|(?<![-\w])cobalt(?![-\w])", "CoCr (grade not stated)", "cobalt"),
    # --- titanium ------------------------------------------------------------------------------------------
    (r"Ti-?6Al-?4V\s*\(?ELI|Ti-?64\s*ELI|Ti6Al4V\s*ELI|Grade\s*23\b|ELI\s*(?:grade|titanium)|\bELI\b", "Ti-6Al-4V ELI", "titanium"),
    (r"Ti-?6Al-?4V|Ti\s*-?64\b|Ti\s*6-?4\b|Ti6Al4V|\bTC4\b|Grade\s*5\b|6Al-?4V", "Ti-6Al-4V", "titanium"),
    (r"Ti-?6Al-?7Nb", "Ti-6Al-7Nb", "titanium"),
    (r"Ti-?5553|Ti-?5Al-?5V-?5Mo", "Ti-5553", "titanium"),
    (r"Ti-?6242|Ti-?6Al-?2Sn", "Ti-6242", "titanium"),
    (r"Ti-?24Nb|Ti2448|[Bb]eta[- ]?(?:Ti|titanium)|β-?Ti|\bTNZT\b|Ti-?\d*Nb-?\d*Zr|Ti-?35Nb|Ti-?Ta\b|Ti-?Nb\b",
     "beta-Ti (Ti-Nb, Ti-Ta)", "titanium"),
    (r"\bTiAl\b|[Tt]itanium aluminide|gamma[- ]TiAl|Ti-?48Al", "TiAl", "titanium"),
    (r"\bCP[- ]?Ti\b|\bCPTi\b|[Cc]ommercially pure titanium|CP titanium|[Pp]ure titanium|[Uu]nalloyed titanium|"
     r"Ti\s*Grade\s*[1-4]\b|Grade\s*[1-4]\s*(?:CP\s*)?titanium|titanium\s*Grade\s*[1-4]\b", "CP Ti", "titanium"),
    (r"titanium|(?-i:\bTi\b)(?!-?[0-9A-Z])|(?-i:\bTi\s+alloy)", "titanium (grade not stated)", "titanium"),
    # --- copper --------------------------------------------------------------------------------------------
    (r"GRCop-?42", "GRCop-42", "copper"),
    (r"GRCop-?84", "GRCop-84", "copper"),
    (r"CuCrZr|Cu-?Cr-?Zr|C18150|CuCr1Zr", "CuCrZr", "copper"),
    (r"GlidCop|Cu-?Al2O3", "GlidCop (Cu-Al2O3)", "copper"),
    (r"CuCr1\b|\bCu-?Cr\b(?!-?Zr)", "CuCr", "copper"),
    (r"C71500|C96400|70\s*/\s*30|70-30|Cu-?30Ni|CuNi\s*70|CuNi30", "CuNi 70/30", "copper"),
    (r"C70600|C96200|90\s*/\s*10|90-10|Cu-?10Ni|CuNi\s*90|CuNi10", "CuNi 90/10", "copper"),
    (r"\bCuNi\b|[Cc]opper[- ]nickel|[Cc]upro-?nickel|\bCu-Ni\b", "CuNi (grade not stated)", "copper"),
    (r"[Nn]ickel[- ]alumin(?:i)?um[- ]bronze|\bNAB\b|C95800|C95500|C63000|CuAl\d+Ni\d*|CuAl10Fe5Ni5", "NAB (Ni-Al bronze)", "copper"),
    (r"[Aa]lumin(?:i)?um[- ]bronze|CuAl\d+|C95400|C61800|C62300", "aluminum bronze", "copper"),
    (r"[Mm]anganese bronze|C86\d\d\d", "manganese bronze", "copper"),
    (r"CuSn\d*|[Tt]in bronze|C90\d\d\d|C93\d\d\d", "tin bronze", "copper"),
    (r"\bbronze\b", "bronze (grade not stated)", "copper"),
    (r"\bbrass\b|C83600|C3\d\d\d\d", "brass", "copper"),
    (r"copper alloy|(?-i:\bCu alloy)", "Cu alloy (grade not stated)", "copper"),
    (r"pure copper|\bOFHC\b|oxygen-free copper|\bC10[12]00\b|(?-i:\bCu\s*\(99)|(?-i:\bCu\b)(?![-A-Za-z])|\bcopper\b",
     "Cu (pure)", "copper"),
    # --- refractory ----------------------------------------------------------------------------------------
    (r"W-?\d*Cu\b|W-Cu|[Tt]ungsten[- ]copper", "W-Cu", "refractory"),
    (r"W-?\d+Ta|W10Ta|W-Ta\b", "W-Ta", "refractory"),
    (r"W-?Ni-?Fe|[Tt]ungsten heavy alloy|W heavy alloy", "W heavy alloy", "refractory"),
    (r"\bTZM\b", "TZM (Mo)", "refractory"),
    (r"C-?103\b", "C-103 (Nb)", "refractory"),
    (r"V-?4Cr-?4Ti|[Vv]anadium alloy", "V-4Cr-4Ti", "refractory"),
    (r"tungsten|(?-i:\bW\b)(?![-/]|\s*[0-9<>~.,])|(?-i:\bW\s*\()", "W", "refractory"),
    (r"tantalum|(?-i:\bTa\b)(?!\s*[0-9<>~.,])", "Ta", "refractory"),
    (r"(?<![-\w])molybdenum(?![-\w])|(?-i:\bMo\b)(?!-|\s*[0-9<>~.,])", "Mo", "refractory"),
    (r"niobium|(?-i:\bNb\b)(?!-|\s*[0-9<>~.,])", "Nb", "refractory"),
    (r"refractory (?:metal|alloy)", "refractory (grade not stated)", "refractory"),
    (r"[Rr]henium", "Re", "refractory"),
    # --- steel (iron-base) ---------------------------------------------------------------------------------
    (r"316\s*L\s*\(?N\)?\b|316LN|316L\(N\)", "316LN", "steel"),
    (r"316\s*L\s*Si|316LSi", "316LSi", "steel"),
    (r"316\s*L\s*Mn|316LMn", "316LMn", "steel"),
    (r"316\s*H\b|316H", "316H", "steel"),
    (r"316\s*L|1\.4404|\bF138\b|316\s*l\b", "316L", "steel"),
    (r"\b316\b", "316", "steel"),
    (r"304\s*L", "304L", "steel"),
    (r"\b304\b", "304", "steel"),
    (r"\b321\b|STS\s*321", "321", "steel"),
    (r"\b347\b", "347", "steel"),
    (r"17-?4\s*PH|17-?4PH|17‑4|1\.4542|\b630\b|17-4", "17-4PH", "steel"),
    (r"15-?5\s*PH|15-5", "15-5PH", "steel"),
    (r"13-?8\s*Mo|PH\s*13-?8", "13-8Mo", "steel"),
    (r"[Mm]araging|\bMS1\b|18Ni\s*\(?300|1\.2709|\bM300\b|\bC300\b|\b18Ni\b", "maraging steel", "steel"),
    (r"\b440\s*C\b|440C", "440C", "steel"),
    (r"\b420\b", "420", "steel"),
    (r"\b410\b|\b410L\b", "410", "steel"),
    (r"\bH13\b|1\.2344", "H13", "steel"),
    (r"AF-?96|AF9628", "AF-96", "steel"),
    (r"\b4340\b", "4340", "steel"),
    (r"\b4140\b|42CrMo4", "4140", "steel"),
    (r"\b8620\b", "8620", "steel"),
    (r"[Ss]uper[- ]?duplex|\b2507\b|\bF55\b|\bSDSS\b|\b25Cr\b|Zeron", "super duplex", "steel"),
    (r"[Dd]uplex|\b2205\b|\bF51\b|\b22Cr\b|\bDSS\b|\blean duplex\b", "duplex", "steel"),
    (r"Eurofer\s*-?97|EUROFER", "Eurofer97 (RAFM)", "steel"),
    (r"\bRAFM\b|F82H|\bCLAM\b|reduced[- ]activation", "RAFM steel", "steel"),
    (r"\bODS\s+(?:steel|ferritic|Eurofer|RAFM|FeCrAl)|oxide[- ]dispersion[- ]strengthened\s+(?:steel|ferritic)|\b14YWT\b|\bMA956\b|\bPM2000\b|\b9Cr-?ODS\b|\b12Cr-?ODS\b", "ODS steel", "steel"),
    (r"\bODS\b|oxide[- ]dispersion", "ODS alloy (base not stated)", "other"),
    (r"Grade\s*92|\bP92\b|\bT92\b", "Grade 92", "steel"),
    (r"Grade\s*91|\bP91\b|\bT91\b|9Cr-?1Mo", "Grade 91", "steel"),
    (r"[Aa]lloy\s*709|\b709\b", "Alloy 709", "steel"),
    (r"CF8M|CF3M|CF-?8M", "CF8M/CF3M (cast)", "steel"),
    (r"A694|\bF65\b", "A694 F65", "steel"),
    (r"\bHY-?80\b|\bHY-?100\b|\bHSLA\b|ER100S|ER110S|MIL-?100S|ER120S", "HSLA / HY steel", "steel"),
    (r"[Tt]ool steel", "tool steel", "steel"),
    (r"[Cc]arbon steel|[Mm]ild steel|\bS355\b|\bS235\b|ER70S|\bA36\b|[Ll]ow[- ]carbon steel|[Ll]ow[- ]alloy steel|"
     r"[Ss]tructural steel|EAM235|\bG3Si1\b|SG2\b|\bER\s*70", "carbon / low-alloy steel", "steel"),
    (r"[Ii]nvar|\bFeNi36\b|64FeNi", "Invar 36", "other"),
    (r"HR-?1\b", "NASA HR-1", "other"),
    (r"[Ss]tainless|\bSS\b|\bCRES\b", "stainless steel (grade not stated)", "steel"),
    (r"\bsteel\b|\bSteel\b", "steel (grade not stated)", "steel"),
    # --- aluminum ------------------------------------------------------------------------------------------
    (r"AlSi10Mg|Al-?Si10-?Mg|AlSi10", "AlSi10Mg", "aluminum"),
    (r"AlSi7Mg|\bA357\b|\bA356\b|\bF357\b|\b357\b|\b356\b", "AlSi7Mg (A356/A357)", "aluminum"),
    (r"AlSi12|Al-?12Si", "AlSi12", "aluminum"),
    (r"Scalmalloy", "Scalmalloy", "aluminum"),
    (r"\bA20X\b", "A20X", "aluminum"),
    (r"\bA205\b", "A205", "aluminum"),
    (r"Al-?Mg-?Sc|Al-?Mn-?Sc|Addalloy", "Al-Mg-Sc / Al-Mn-Sc", "aluminum"),
    (r"\b6061\b|6061-T6", "6061", "aluminum"),
    (r"\b7075\b", "7075", "aluminum"),
    (r"\b5083\b|\b5356\b|ER5356|\b5183\b|ER5183|5xxx", "5xxx (Al-Mg)", "aluminum"),
    (r"\b4043\b|ER4043", "4043", "aluminum"),
    (r"alumin(?:i)?um|(?-i:\bAl\b)(?![-a-z])", "aluminum (grade not stated)", "aluminum"),
    # --- other ---------------------------------------------------------------------------------------------
    (r"platinum|Pt-?Rh|rhodium|iridium|\bgold\b|silver|palladium|precious", "precious metal", "other"),
    (r"[Tt]ungsten carbide|\bWC\b|WC-?Co|Cr3C2|[Cc]arbide", "carbide or cermet", "other"),
    (r"[Zz]ircaloy|[Zz]irconium", "Zr alloy", "other"),
    (r"[Mm]agnesium|\bWE43\b", "Mg alloy", "other"),
]
_MAT = [(re.compile(rx, re.I), name, fam) for rx, name, fam in MATERIAL_RULES]

# material_class values used by the field catalogs -> family
CLASS_FAMILY = {
    "titanium alloy": "titanium", "titanium aluminide": "titanium",
    "nickel superalloy": "nickel", "aluminum alloy": "aluminum",
    "copper alloy": "copper", "copper alloy (bronze)": "copper", "copper alloy (copper-nickel)": "copper",
    "cobalt-chrome": "cobalt", "steel": "steel", "duplex stainless steel": "steel",
    "refractory": "refractory", "precious metal": "other",
    "iron-nickel (NASA HR-1)": "other", "iron-nickel (Invar)": "other",
    "not stated": "not stated",
}

_STRIP = re.compile(r"\[S\d+\]|https?://\S+|\(est\.?\)")


def materials(row):
    """Return (names in order of first mention, family of the primary, all families, rule used for the family)."""
    text = _STRIP.sub(" ", row.get("material", "") or "")
    hits = []  # (start, end, rule index, name, family)
    for i, (rx, name, fam) in enumerate(_MAT):
        for m in rx.finditer(text):
            hits.append((m.start(), m.end(), i, name, fam))
    # keep a hit only if no earlier (more specific) rule already claimed an overlapping span
    hits.sort(key=lambda h: (h[2], h[0]))
    taken, kept = [], []
    for h in hits:
        if any(not (h[1] <= t0 or h[0] >= t1) for t0, t1 in taken):
            continue
        taken.append((h[0], h[1]))
        kept.append(h)
    kept.sort(key=lambda h: h[0])
    names, fams = [], []
    for _, _, _, name, fam in kept:
        if name not in names:
            names.append(name)
        if fam not in fams:
            fams.append(fam)
    # generic "(grade not stated)" names are dropped when a specific alloy of the same family is also named
    if "GRX-810" in names:
        names = [n for n in names if n != "ODS alloy (base not stated)"]
    specific_fams = {_fam_of(n) for n in names if "not stated" not in n}
    names = [n for n in names if not ("not stated" in n and _fam_of(n) in specific_fams)]
    # "stainless steel" says more than "steel"
    if "stainless steel (grade not stated)" in names:
        names = [n for n in names if n != "steel (grade not stated)"]
    cls_fam = CLASS_FAMILY.get((row.get("material_class") or "").strip())
    named_fams = [_fam_of(n) for n in names if "not stated" not in n]
    if cls_fam and cls_fam != "not stated" and named_fams and cls_fam not in [_fam_of(n) for n in names]:
        family, how = named_fams[0], f"material text (field class '{row.get('material_class')}' disagrees)"
    elif cls_fam and cls_fam != "not stated":
        family, how = cls_fam, "field material_class"
        # put the first alloy of that family first, so `material_norm` leads with the primary alloy
        lead = [n for n in names if _fam_of(n) == family]
        names = lead[:1] + [n for n in names if n not in lead[:1]]
    elif fams:
        family, how = _fam_of(names[0]) if names else fams[0], "material text (field class: not stated)"
    else:
        family, how = "not stated", "none"
    return names, family, fams, how


_NAME_FAM = {name: fam for _, name, fam in MATERIAL_RULES}


def _fam_of(name):
    return _NAME_FAM.get(name, "other")


# ----------------------------------------------------------------------------------------------------------------
# processes
# ----------------------------------------------------------------------------------------------------------------
PROCESS_FAMILIES = ["LPBF", "EB-PBF", "DED", "WAAM", "binder jet", "cold spray", "cladding repair", "other / not stated"]
_PROC_CLASS = {
    "LPBF": "LPBF", "EBM (EB-PBF)": "EB-PBF",
    "powder DED": "DED", "DED (other)": "DED", "laser-wire DED": "DED", "EB-wire DED (EBAM)": "DED",
    "plasma-wire DED (RPD)": "DED", "WAAM (wire-arc DED)": "WAAM",
    "cold spray": "cold spray", "binder jet": "binder jet",
    "bound-metal extrusion": "other / not stated", "friction-stir AM": "other / not stated",
    "other / not stated": "other / not stated",
}
_CLAD = re.compile(r"\bclad|cladding|overlay|hard-?fac|re-?build|rebuil|\brepair", re.I)


def process_family(row):
    fam = _PROC_CLASS.get((row.get("process_class") or "").strip(), "other / not stated")
    if fam in ("DED", "WAAM"):
        text = " ".join(row.get(c, "") or "" for c in ("process", "part", "slug", "function"))
        if _CLAD.search(text):
            return "cladding repair"
    return fam


# ----------------------------------------------------------------------------------------------------------------
# status, grade, FT-1 fit
# ----------------------------------------------------------------------------------------------------------------
STATUS_NORM = {
    "in service": "in service", "flown": "in service", "in device": "in service", "clinical": "in service",
    "production": "production or approved", "approved": "production or approved", "delivered": "production or approved",
    "tested": "tested", "development": "development", "not stated": "not stated",
}


def status_norm(row):
    return STATUS_NORM.get((row.get("status_class") or "").strip(), "not stated")


def grade(row):
    g = (row.get("fidelity") or "").strip().upper()
    return g if g in ("A", "B", "C", "D") else "not reconstructed"


_SCALE = re.compile(r"best is ([0-9.]+)x")


def ft1(row, pieces):
    """FT-1 class from the field's own `ft1_fit` verdict plus the print pieces cut in the part's `print/` folder.

    pieces: list of print-piece names (file stems of print/*.json)."""
    t = (row.get("ft1_fit") or "").strip()
    full_pieces = [p for p in pieces if not re.search(r"-[0-9.]+x$", p)]
    if t.startswith("not reconstructed") or grade(row) == "not reconstructed":
        return "not reconstructed", None, len(pieces), len(full_pieces)
    if t.startswith("fits full size"):
        return "whole part at full size", 1.0, len(pieces), len(full_pieces)
    m = _SCALE.search(t)
    s = float(m.group(1)) if m else None
    if full_pieces:
        return "full-size piece cut", s, len(pieces), len(full_pieces)
    return "scaled whole part only", s, len(pieces), len(full_pieces)


# ----------------------------------------------------------------------------------------------------------------
# regulator
# ----------------------------------------------------------------------------------------------------------------
REG_RULES = [
    (r"\bHDE\b|H\d{6}", "FDA HDE"),
    (r"\bPMA\b|P\d{6}", "FDA PMA"),
    (r"510\s*\(k\)(?!-?\s*exempt)|\bK\d{6}\b|\bDEN\d{6}", "FDA 510(k)"),
    (r"510\s*\(k\)-?\s*exempt|[Ee]xempt|[Cc]lass I\b|animal use|veterinary", "FDA exempt or no premarket review"),
    (r"\bCE\b|\bMDR\b|\bMDD\b|[Nn]otified body", "CE mark (EU MDD/MDR)"),
    (r"\bNMPA\b|\bTGA\b|\bPMDA\b|\bMFDS\b|Health Canada|ANVISA|CDSCO|\bKFDA\b", "other national device regulator"),
    (r"[Cc]ustom[- ]made", "custom-made device"),
    (r"SUBSAFE|NAVSEA|NAVAIR|Naval Sea Systems|\bNSWC\b|\bTYCOM\b|US Navy|U\.S\. Navy", "NAVSEA or US Navy"),
    (r"\bDNV\b|\bABS\b|Lloyd'?s Register|\bLR\b|Bureau Veritas|\bBV\b|\bRINA\b|ClassNK|\bKR\b|Korean Register|"
     r"\bCCS\b|class society", "class society (DNV, ABS, LR, BV, RINA)"),
    (r"Navy|Armada|Marine Nationale|naval", "other navy"),
    (r"TACOM|Army|Marine Corps|USMC|MCSC|DEVCOM|\bARL\b|National Guard|\bJMTC\b|Depot", "US Army or Marine Corps"),
    (r"\bMoD\b|Defence|Defense|FMV|Bundeswehr|Armed Forces|\bDE&S\b|Air Force|USAF", "other defense authority"),
    (r"\bNRC\b|10 CFR 50", "US NRC"),
    (r"\bDOE\b|Department of Energy", "US DOE"),
    (r"ENSI|\bSSM\b|STUK|SNRIU|\bASN\b|NSSC|CNSC|\bNNSA\b|\bONR\b|SUJB|SÚJB|SNSA|Rostekhnadzor|KINS|AERB|"
     r"nuclear regulator|Nuclear Safety", "other national nuclear regulator"),
    (r"Radiation Protection|StrlSchG|Environment Agency|\bHSE\b|RI Act|byproduct", "fusion: radiation-protection licensing"),
    (r"\bFAA\b", "FAA"),
    (r"\bEASA\b", "EASA"),
    (r"\bNASA\b|\bESA\b|\bJAXA\b|\bISRO\b|\bCNSA\b", "space agency"),
    (r"ASME|\bAPI\b|NACE|PED\b|Pressure Equipment", "code or standard body practice (ASME, API, PED)"),
    (r"OEM internal|OEM|manufacturer", "OEM internal"),
    (r"[Pp]lant owner|[Uu]tility|operator", "plant owner or operator"),
    (r"[Rr]esearch|[Ll]aboratory|[Dd]emonstrat|[Pp]rototype|[Tt]est device|test stand|[Nn]one\b|\bno\b", "none (research or demonstrator)"),
]
_REG = [(re.compile(rx), name) for rx, name in REG_RULES]


def regulator_class(row, field):
    """Coarse regulator class. Aerospace rows have no `regulator` column: their class is read from `certification`
    and marked as derived."""
    txt = (row.get("regulator") or "").strip()
    derived = False
    if field == "aerospace":
        txt = " ".join((row.get(c) or "") for c in ("certification", "standards"))
        derived = True
    t = _STRIP.sub(" ", txt)
    if not t.strip() or re.fullmatch(r"\s*(not stated( in the cited sources)?|none stated)\s*\.?\s*", t, re.I):
        return "not stated" if not derived else "not recorded"
    for rx, name in _REG:
        if rx.search(t):
            return name + (" (derived from certification)" if derived else "")
    return "other" + (" (derived from certification)" if derived else "")
