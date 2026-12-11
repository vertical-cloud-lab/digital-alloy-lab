"""IPG P21-010106 Figure 2-8 (the SM fiber's end with its collimator, two views): SAM 2 masks of the body, cap,
cable and bore; the cable/body width ratio and the bore's ellipse (the view angle)."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
from sam import Seg, overlay
img = "/tmp/recon/pages/ug_fig28_0.png"
if not pathlib.Path(img).exists():   # IPG P21-010106 (2015), Figure 2-8 on p. 41: Artisan's copy (sources.py)
    import fitz
    pathlib.Path(img).parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open("/tmp/recon/src/artisan/ipg_photonics_ylr_200_sm_eos_manual_2026310131237.pdf")
    fitz.Pixmap(doc, doc[40].get_images(full=True)[0][0]).save(img)
s = Seg(img)
P = {"L_body": dict(pos=[(190, 115), (240, 75)], neg=[(118, 150), (275, 30), (100, 60)]),
     "L_cap": dict(pos=[(118, 150)]),
     "L_cable": dict(pos=[(290, 22), (300, 15)], neg=[(240, 75)]),
     "R_body": dict(pos=[(560, 90), (600, 60)], neg=[(455, 130), (680, 40)]),
     "R_cable": dict(pos=[(670, 45), (685, 40)], neg=[(560, 90)]),
     "R_bore": dict(pos=[(448, 125)], box=(420, 92, 470, 165))}
ms, out = [], {}
for k, p in P.items():
    m, sc = s.mask(**p); ms.append(m); np.save(f"/tmp/recon/masks_fig28_{k}.npy", m)
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    (cx, cy), (w, h), ang = cv2.minAreaRect(c)
    out[k] = dict(score=round(sc, 3), area=int(m.sum()), rect=[round(cx, 1), round(cy, 1), round(max(w, h), 1), round(min(w, h), 1), round(ang, 1)])
    if k == "R_bore" and len(c) >= 5:
        (ex, ey), (ea, eb), eang = cv2.fitEllipse(c); out[k]["ellipse"] = [round(ex, 1), round(ey, 1), round(max(ea, eb), 1), round(min(ea, eb), 1), round(eang, 1)]
    print(k, json.dumps(out[k]))
overlay(img, ms, "/tmp/recon/grid/fig28_sam.png")
json.dump(out, open("/tmp/recon/work/fig28.json", "w"))
