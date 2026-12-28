"""Cabinet back panel: the room above and below each device, measured on PR 506's own layout export.

    python3 -I elec_cabinet_layout.py <PR 506 fast-track dir>/wiring/out/positions.json [out.json]

positions.json holds every modeled part's bounding box in world coordinates. In the cabinet's frame (taken from the
gland rows of the same file): u = world y + 180 (along the rails), v = world z - 140 (up the panel),
w = world x - 437 (out from the panel). Nothing is imported from the repo.

Three questions:
 1. For each device on a rail, how far is the nearest thing above and below it (a duct, the heater supply, another
    device) that overlaps it along the rail and in depth? Wires enter breakers, contactors and supplies from above
    and below, so this is the room to bend a wire.
 2. Does F1 fit where PR 506 puts it (rail C, between SSR2 and X3)? Eaton gives the FAZ-NA 105 mm of height, and says
    the FAZ-NA-L has the same form and fit.
 3. Do the door's controllers clear the devices behind them when the door is shut?
"""
import json
import pathlib
import sys

src = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
P = json.loads(src.read_text())


def uvw(bb):
    x0, y0, z0, x1, y1, z1 = bb
    return dict(u0=y0 + 180.0, u1=y1 + 180.0, v0=z0 - 140.0, v1=z1 - 140.0, w0=x0 - 437.0, w1=x1 - 437.0)


parts = [dict(name=p["name"], **uvw(p["bb"])) for p in P["parts"]]


def find(*words, exclude=()):
    return [p for p in parts if all(w.lower() in p["name"].lower() for w in words)
            and not any(x.lower() in p["name"].lower() for x in exclude)]


# the bodies that take up room on the panel (the first box of each device is its body, case, sink or block row)
BODY = [("Q1 main breaker", "[body]"), ("Q2 breaker", "[body]"), ("Q3 breaker", "[body]"), ("Q4 breaker", "[body]"),
        ("SDR-240-24", "[case]"), ("HDR-150-15, the head's +15", "[body]"), ("HDR-150-15, the head's -15", "[body]"),
        ("HDR-60-5", "[body]"), ("G9SE-201", "[body]"), ("K3, K4", "[bases]"), ("Pi output relays", "[bases]"),
        ("Pi output interface", "[housing"), ("K1 heater contactor", "[body]"), ("K2 heater contactor", "[body]"),
        ("SSR zone 1", "[sink]"), ("SSR zone 2", "[sink]"), ("Field terminals", "[blocks]"),
        ("Mains terminals", "[blocks]"), ("DC distribution", "[blocks]"), ("DDR-30G-12", "[body]")]
OBST = [("Wiring duct, top",), ("Wiring duct, between rails A and B",), ("Wiring duct, between rails B and C",),
        ("HRP-600-24 heater supply", "[case]")]

bodies = []
for words in BODY:
    hit = find(*words)
    if hit:
        bodies.append(hit[0])
obst = []
for words in OBST:
    obst += find(*words)[:1]
everything = bodies + obst


def overlap(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0)


rows = []
for d in bodies:
    above = below = None
    for o in everything:
        if o is d or overlap(d["u0"], d["u1"], o["u0"], o["u1"]) <= 1.0 or overlap(d["w0"], d["w1"], o["w0"], o["w1"]) <= 1.0:
            continue
        if o["v0"] >= d["v1"] - 0.5:                       # o is above d
            g = o["v0"] - d["v1"]
            if above is None or g < above[0]:
                above = (g, o["name"])
        if o["v1"] <= d["v0"] + 0.5:                       # o is below d
            g = d["v0"] - o["v1"]
            if below is None or g < below[0]:
                below = (g, o["name"])
    rows.append(dict(device=d["name"], v0=round(d["v0"], 1), v1=round(d["v1"], 1),
                     room_above_mm=None if above is None else round(above[0], 1),
                     above=None if above is None else above[1][:44],
                     room_below_mm=None if below is None else round(below[0], 1),
                     below=None if below is None else below[1][:44]))

print("1. Room above and below each device on the back panel (mm), from the model's own boxes\n")
print(f"{'device':<52}{'above':>7}  {'what is above':<46}{'below':>7}  what is below")
for r in rows:
    a = "-" if r["room_above_mm"] is None else f"{r['room_above_mm']:.1f}"
    b = "-" if r["room_below_mm"] is None else f"{r['room_below_mm']:.1f}"
    print(f"{r['device'][:50]:<52}{a:>7}  {(r['above'] or '-'):<46}{b:>7}  {r['below'] or '-'}")

# 2. F1 on rail C
rail_c = P["rails"]["C"]["v"]
hrp = find("HRP-600-24 heater supply", "[case]")[0]
duct_bc = find("Wiring duct, between rails B and C")[0]
ssr2 = find("SSR zone 2", "[sink]")[0]
q1 = find("Q1 main breaker", "[body]")[0]
h_model = q1["v1"] - q1["v0"]                              # the model's own breaker height
off_lo = P["rails"]["A"]["v"] - q1["v0"]                   # how far the body reaches below its rail's center
f1_u0 = ssr2["u1"] + 1.0
f1 = dict(u0=f1_u0, u1=f1_u0 + 17.7, v0=rail_c - off_lo, v1=rail_c - off_lo + h_model)
gap = duct_bc["v0"] - hrp["v1"]
over_hrp = overlap(f1["u0"], f1["u1"], hrp["u0"], hrp["u1"]) > 0
print("\n2. F1 on rail C, between SSR2 and X3")
print(f"   the model's breaker body is {h_model:.1f} mm tall (Eaton: 105 mm), centered {off_lo:.1f} mm below the rail's center")
print(f"   F1 would span u {f1['u0']:.1f} to {f1['u1']:.1f}, v {f1['v0']:.1f} to {f1['v1']:.1f}")
print(f"   the heater supply's case tops out at v {hrp['v1']:.1f} (u {hrp['u0']:.1f} to {hrp['u1']:.1f}); "
      f"the duct above starts at v {duct_bc['v0']:.1f}")
print(f"   room between them: {gap:.1f} mm; F1 is over the heater supply: {over_hrp}")
print(f"   F1 into the heater supply: {hrp['v1'] - f1['v0']:.1f} mm; F1 into the duct: {f1['v1'] - duct_bc['v0']:.1f} mm "
      f"(positive = they collide)")

# 3. the door's controllers against the back panel's devices, door shut
print("\n3. The door's controllers against what is behind them (door shut)")
door = [p for p in parts if "(door)" in p["name"] and "[case]" in p["name"]]
res3 = []
for c in door:
    worst = None
    for d in everything:
        if overlap(c["u0"], c["u1"], d["u0"], d["u1"]) > 0 and overlap(c["v0"], c["v1"], d["v0"], d["v1"]) > 0:
            g = c["w0"] - d["w1"]
            if worst is None or g < worst[0]:
                worst = (g, d["name"])
    res3.append(dict(controller=c["name"], behind=None if worst is None else worst[1],
                     gap_mm=None if worst is None else round(worst[0], 1)))
    print(f"   {c['name'][:52]:<54} nearest behind: {(worst[1][:40] if worst else '-'):<42} gap {worst[0]:.1f} mm"
          if worst else f"   {c['name'][:52]:<54} nothing behind")

if out:
    out.write_text(json.dumps(dict(room=rows, f1=dict(span=f1, gap_between_supply_and_duct_mm=round(gap, 1),
                                                      into_supply_mm=round(hrp["v1"] - f1["v0"], 1),
                                                      into_duct_mm=round(f1["v1"] - duct_bc["v0"], 1)),
                                   door=res3), indent=1))
