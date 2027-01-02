"""Append later or related FDA clearances, found by the wave-3 sweeps of 510(k) summaries (issue 579), to the
certification text of products already in the catalog. Each K-number is checked in openFDA by check_fda.py."""
import json
import os
from pathlib import Path

F = Path(__file__).resolve().parent.parent
LATER = {
    "paragon-28-apex-3d-total-ankle": "K202373, K210390, K240259, K250641; APEX 3D S Diamond Tibia K261120",
    "depuy-synthes-attune-cementless-tibial-base-affixium-3dp": "K232303, K263510",
    "stryker-triathlon-tritanium-metal-backed-patella": "Tritanium patellae K252898",
    "meticuly-patient-specific-titanium-mesh-implants": "K253206",
    "kls-martin-ips-implants-mandibular-reconstruction": "K180962, K191028, K210731, K260137",
    "materialise-trumatch-cmf-titanium-3d-printed-implant": "related: CMF Titanium Guides K253308, CMF Titanium Splints K260913",
    "smith-nephew-redapt-conceloc-porous-acetabular-shell-and-augments": "K181366, K190847",
    "limacorporate-delta-tt-acetabular-cup": "Delta TT Pro K182099; Delta Multihole TT Pro K191622, K200656",
    "limacorporate-smr-tt-metal-back-glenoid": "SMR TT Augmented Glenoid K200171; SMR TT Hybrid K213785, K231099; related: PRIMA TT Glenoid K222427, K233712",
    "medacta-gmk-3d-metal-tibial-tray": "GMK 3D Metal Tray Extension K253328",
    "nuvasive-modulus-interbody-family": "K193593 (3DP Interfixated ALIF, the former name of Modulus ALIF per K230894)",
    "seaspine-waveform-interbody-family": "WaveForm A, L, C, TO and TA: K233694, K240566, K240830, K241466, K253420",
    "depuy-synthes-conduit-interbody-cages": "EIT Cellular Titanium K170503, K172888, K181644, K183447, K201605; 3D-printed CONDUIT cellular titanium in CONDUIT SYNFIX Evolution K250072 and CONDUIT ZERO-P VA K252982",
    "medicrea-impix-3d-and-unid-ib3d": "IB3D PL K241164, K253577",
    "alphatec-identiti-porous-ti": "IdentiTi II K242364, K251080, K251575, K262950",
    "renovis-kyocera-tesera-cages": "Tesera-k K212980, K223105, K242771, K242928, K261353",
    "4web-lateral-posterior-cervical-truss-systems": "CSTS K251117, K253200",
    "globus-hedron-c-ic-l-cervical-lateral": "HEDRON C-MIS K253876",
    "choicespine-tiger-shark": "TigerShark M K220953",
}
TAG = " Later or related clearances found in the wave-3 sweep of 510(k) summaries: "
p = F / "catalog_source.jsonl"
rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
n = 0
for r in rows:
    add = LATER.get(r["slug"])
    if add and TAG.strip() not in (r.get("certification") or ""):
        r["certification"] = (r.get("certification") or "").rstrip() + TAG + add + "."
        n += 1
tmp = p.with_suffix(".tmp")
tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
os.replace(tmp, p)
print(n, "rows updated")
