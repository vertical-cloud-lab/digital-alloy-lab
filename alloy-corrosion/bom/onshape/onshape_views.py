"""Render the assemblies with Onshape's shaded-view API (drawn by Onshape's servers, not the browser) and lay them
out as onshape-assemblies.png. Needs the signed-in rig, like onshape_import.py.

    python onshape_views.py
"""
import base64, json, os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from onshape_session import OS

state = json.load(open(os.environ.get("ONSHAPE_IMPORT_STATE", "/tmp/onshape-import/state.json")))
V = "/tmp/onshape-import/views/"
os.makedirs(V, exist_ok=True)
ISO = "0.707,0.707,0,0,-0.408,0.408,0.816,0,0.577,-0.577,0.577,0"        # from front-right-top
ISO_BELOW = "0.707,0.707,0,0,0.408,-0.408,0.816,0,0.577,-0.577,-0.577,0"  # from front-right-below
o = OS()
jobs = [("cap", "Electrode cap assembly", ISO_BELOW), ("tray", "Coupon tray assembly", ISO), ("tray", "Coupon tray assembly", ISO_BELOW),
        ("cup", "Cup block assembly", ISO_BELOW), ("tube", "Tube rack assembly", ISO), ("waste", "Tip waste cup assembly", ISO_BELOW),
        ("tiprack", "Tip rack 2 x 15 assembly", ISO), ("bench", "Bench cell assembly", ISO)]
for k, aname, vm in jobs:
    S = state[k]; a = S["assemblies"][aname]
    r = o.api("GET", f"/api/v6/assemblies/d/{S['did']}/w/{S['wid']}/e/{a['eid']}/shadedviews?viewMatrix={vm}"
                     f"&outputHeight=700&outputWidth=900&pixelSize=0&edges=show&useAntiAliasing=true")
    imgs = r.get("images") or []
    name = aname.replace(" ", "_").replace(",", "") + ("_below" if vm == ISO_BELOW else "") + ".png"
    if imgs:
        open(V + name, "wb").write(base64.b64decode(imgs[0]))
    print(name, len(imgs))
o.close()

# ---- the sheet
tiles = [("Electrode_cap_assembly_below.png", "Electrode cap from below: the P02 carrier in P01"),
         ("Coupon_tray_assembly.png", "Coupon tray: four -006 lids on S1-S4"),
         ("Coupon_tray_assembly_below.png", "Coupon tray from below: four keys"),
         ("Cup_block_assembly_below.png", "Cup block from below: four keys"),
         ("Tube_rack_assembly.png", "Tube rack: two keys"),
         ("Tip_waste_cup_assembly_below.png", "Tip waste cup from below: one key"),
         ("Tip_rack_2_x_15_assembly.png", "Tip rack 2 x 15: two keys"),
         ("Bench_cell_assembly.png", "Bench cell: body, clamp, cover")]
W, H, CAP, COLS = 450, 350, 34, 4
rows = (len(tiles) + COLS - 1) // COLS
TITLE = 46
sheet = Image.new("RGB", (W * COLS, TITLE + rows * (H + CAP)), "white")
d = ImageDraw.Draw(sheet)
fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font = ImageFont.truetype(fp, 17) if os.path.exists(fp) else ImageFont.load_default()
tfont = ImageFont.truetype(fp, 20) if os.path.exists(fp) else ImageFont.load_default()
d.text((12, 12), "The assemblies in Onshape (CubXL > corrosion setup), rendered by Onshape's shaded-view API, 2026-12-02. Not shown: the cap with the bent reference",
       fill="black", font=tfont)
for i, (f, cap) in enumerate(tiles):
    im = Image.open(V + f).convert("RGBA")
    im.thumbnail((W - 10, H - 6))
    x0, y0 = (i % COLS) * W, TITLE + (i // COLS) * (H + CAP)
    sheet.paste(im, (x0 + (W - im.width) // 2, y0 + (H - im.height) // 2), im)
    tw = d.textlength(cap, font=font)
    d.text((x0 + (W - tw) / 2, y0 + H + 4), cap, fill="black", font=font)
sheet.save(HERE / "onshape-assemblies.png", optimize=True)
print(sheet.size)
