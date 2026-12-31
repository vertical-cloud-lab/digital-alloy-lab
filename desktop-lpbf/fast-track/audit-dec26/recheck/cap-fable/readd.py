"""The $35,000 check re-added from the lines (Fable, Dec 31). Run: python3 readd.py <path to fast-track>. Reads jan4-final.csv, bought.csv and cap.json's
definitions (which lines are alternatives, which carts ship free, the cuts' line ids); none of jan4_cap.py's sums."""
import csv, json, collections, sys, pathlib
FT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
rows = list(csv.DictReader(open(FT / "shop/out/jan4-final.csv", newline="", encoding="utf-8")))
cfg = json.load(open(FT / "shop/jan4-final/cap.json"))
def f(x):
    try: return float(x)
    except Exception: return 0.0
by = {r["id"]: r for r in rows}
assert len(by) == len(rows), "duplicate ids"
out = {}
# 1. already bought
paid = due = 0.0; notb = []
for r in csv.DictReader(open(FT / "budget-35k/bought.csv", newline="", encoding="utf-8")):
    if r["status"].strip() == "bought":
        paid += f(r["paid_usd"]); due += f(r["due_on_delivery_usd"])
    else:
        notb.append((r["row"], r["status"], f(r["paid_usd"]), r["notes"][:60]))
print(f"1. bought.csv, status 'bought': paid {paid:.0f} + due on delivery {due:.0f} = {paid+due:.0f}")
for n in notb: print("     not counted:", n)
committed = sum(c["usd"] for c in cfg["committed"])
# 2. the lines
def ext(r):
    return float(cfg.get("price_override", {}).get(r["id"], f(r["qty"]) * f(r["price_each_usd"])))
st = collections.defaultdict(list)
for r in rows: st[r["status"]].append(r)
buy = st["BUY"]; pick = st["PICK"]
hold = [r for r in st["HOLD"] if r["id"] not in cfg["hold_out"]]
onlyif = [r for r in st["ONLY IF"] if r["id"] in cfg["only_if_in"]]
plan = buy + hold + pick + onlyif
g = lambda sel: sum(ext(r) for r in sel)
print(f"2. BUY {len(buy)} lines {g(buy):.2f}; HOLD in plan {len(hold)} lines {g(hold):.2f} (left out: " +
      ", ".join(f"{k} {ext(by[k]):.2f}" for k in cfg["hold_out"]) + f"); PICK {len(pick)} {g(pick):.2f}; ONLY IF in plan {len(onlyif)} {g(onlyif):.2f}")
noprice = [(r["id"], r["status"], r["item"][:60]) for r in plan if not f(r["price_each_usd"]) or not f(r["qty"])]
print("   plan lines with no price or quantity:", noprice)
before = paid + due + committed + g(plan)
print(f"   before shipping, tax, tariffs: {paid+due:.0f} + {committed:.0f} + {g(plan):.2f} = {before:.2f}")
# 3. shipping, tax, tariffs, by cart
sh = cfg["ship"]
def klass(c):
    low = c.lower()
    for k in ("free", "freight", "heavy"):
        if any(low.startswith(x) for x in sh[k]): return k
    return "small"
carts = collections.defaultdict(list)
for r in plan: carts[r["vendor_cart"]].append(r)
s_lo = s_hi = tax = 0.0; n = 0; cl = collections.Counter()
tab = []
for c, xs in sorted(carts.items(), key=lambda kv: -g(kv[1])):
    k = klass(c); cl[k] += 1
    if k != "free": n += 1
    s_lo += sh["rate"][k][0]; s_hi += sh["rate"][k][1]
    taxed = any(c.lower().startswith(t) for t in cfg["tax"]["carts"])
    if taxed: tax += cfg["tax"]["rate"] * g(xs)
    tab.append((c, len(xs), round(g(xs), 2), k, taxed, sorted(set(x["status"] for x in xs))))
flag = [r for r in plan if "tariff" in (r.get("lead") or "").lower() or any(r["vendor_cart"].lower().startswith(k) for k in cfg["tariff"]["extra_carts"])]
fg = g(flag)
print(f"3. carts {len(carts)}, paying shipping {n} ({dict(cl)}): shipping {s_lo:.0f} to {s_hi:.0f}; tax 0 to {tax:.2f}; tariffs on {fg:.2f}: {0.1*fg:.0f} to {0.25*fg:.0f}")
lo, hi = before + s_lo + 0.1*fg, before + s_hi + tax + 0.25*fg
print(f"   ALL IN: {lo:.0f} to {hi:.0f}  (over by {lo-35000:.0f} to {hi-35000:.0f})")
out.update(paid=paid+due, committed=committed, buy=g(buy), hold=g(hold), pick=g(pick), only_if=g(onlyif), before=before, ship=[s_lo, s_hi], tax=tax, tariff=[0.1*fg, 0.25*fg], all_in=[lo, hi])
json.dump(dict(out, carts=tab), open(pathlib.Path(__file__).parent / "readd.json", "w"), indent=1)
# 4. cuts
print("4. cuts:")
rec_lo = rec_hi = 0.0; rec_goods = 0.0
for c in cfg["cuts"]:
    ids = c.get("ids", [])
    missing = [i for i in ids if i not in by]
    inplan = [by[i] for i in ids if i in by and by[i] in plan]
    notin = [(i, by[i]["status"]) for i in ids if i in by and by[i] not in plan]
    sv = c.get("saving", g(inplan))
    shp = c.get("ship", [0, 0])
    print(f"   {c['key']:10s} rec={c.get('recommend')} lines {len(ids)} in plan {len(inplan)} saving {sv:.2f} ship {shp} missing {missing} not in plan {notin}")
    if c.get("recommend"):
        rec_goods += sv; rec_lo += sv + shp[0]; rec_hi += sv + shp[1]
print(f"   recommended set: goods {rec_goods:.2f}; with the freight it removes {rec_lo:.0f} to {rec_hi:.0f}")
# 5. supplies
sup = [by[i] for i in cfg["supplies"]["ids"] if i in by and by[i] in plan]
miss = [i for i in cfg["supplies"]["ids"] if i not in by or by[i] not in plan]
print(f"5. supplies: {len(sup)} lines {g(sup):.2f}; ids not in plan: {miss}")
rec_ids = set(i for c in cfg["cuts"] if c.get("recommend") for i in c.get("ids", []))
sup_in_cuts = g([r for r in sup if r["id"] in rec_ids])
print(f"   supplies that are also in the recommended cuts: {sup_in_cuts:.2f}")
print("6. with the recommended cuts:")
print(f"   as the page pairs them (low minus most, high minus least): {lo-rec_hi:.0f} to {hi-rec_lo:.0f}")
print(f"   paired like with like (low freight with low, high with high): {lo-rec_lo:.0f} to {hi-rec_hi:.0f}")
s2 = g(sup) - sup_in_cuts
print(f"   and the supplies outside the cap ({s2:.2f} more out): page's pairing {lo-rec_hi-s2:.0f} to {hi-rec_lo-s2:.0f} (over by {lo-rec_hi-s2-35000:.0f} to {hi-rec_lo-s2-35000:.0f}); like with like {lo-rec_lo-s2:.0f} to {hi-rec_hi-s2:.0f} (over by {lo-rec_lo-s2-35000:.0f} to {hi-rec_hi-s2-35000:.0f})")
