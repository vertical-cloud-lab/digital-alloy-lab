"""After the recommended cuts and with the supplies outside the cap, recomputed from the lines that are left
(shipping, tax and tariffs on the carts that remain), rather than by subtracting from the all-in total (Fable, Dec 31). Run: python3 after.py <path to fast-track>."""
import csv, json, collections, sys, pathlib
FT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
rows = list(csv.DictReader(open(FT / "shop/out/jan4-final.csv", newline="", encoding="utf-8")))
cfg = json.load(open(FT / "shop/jan4-final/cap.json"))
f = lambda x: float(x) if x not in ("", None) else 0.0
ext = lambda r: float(cfg["price_override"].get(r["id"], f(r["qty"]) * f(r["price_each_usd"])))
g = lambda xs: sum(ext(r) for r in xs)
paid = sum(f(r["paid_usd"]) + f(r["due_on_delivery_usd"]) for r in csv.DictReader(open(FT / "budget-35k/bought.csv", newline="", encoding="utf-8")) if r["status"].strip() == "bought")
committed = sum(c["usd"] for c in cfg["committed"])
plan = [r for r in rows if r["status"] in ("BUY", "PICK") or (r["status"] == "HOLD" and r["id"] not in cfg["hold_out"]) or (r["status"] == "ONLY IF" and r["id"] in cfg["only_if_in"])]
sh = cfg["ship"]
def klass(c, xs):
    low = c.lower()
    for k in ("free", "freight", "heavy"):
        if any(low.startswith(x) for x in sh[k]):
            if k == "freight" and not any(x["id"] == "L102" for x in xs): return "small"   # no bench, no truck
            return k
    return "small"
def total(sel, lump=0.0, second=False, extra_orders=0):
    carts = collections.defaultdict(list)
    for r in sel: carts[r["vendor_cart"]].append(r)
    lo = hi = tax = 0.0; n = 0; s2lo = s2hi = 0.0; nm = 0
    for c, xs in carts.items():
        k = klass(c, xs)
        if k != "free": n += 1
        lo += sh["rate"][k][0]; hi += sh["rate"][k][1]
        if any(c.lower().startswith(t) for t in cfg["tax"]["carts"]): tax += cfg["tax"]["rate"] * g(xs)
        st = set(x["status"] for x in xs)
        if second and k != "free" and "BUY" in st and "HOLD" in st:
            kk = "heavy" if k == "freight" else k; nm += 1
            s2lo += sh["rate"][kk][0]; s2hi += sh["rate"][kk][1]
    lo += extra_orders * sh["rate"]["small"][0]; hi += extra_orders * sh["rate"]["small"][1]
    flag = [r for r in sel if "tariff" in (r.get("lead") or "").lower() or any(r["vendor_cart"].lower().startswith(k) for k in cfg["tariff"]["extra_carts"])]
    fg = g(flag)
    goods = paid + committed + g(sel) - lump
    return dict(goods=round(goods, 2), orders=n, ship=[lo, hi], second=[s2lo, s2hi, nm], tax=round(tax, 2), tariff=[round(.1*fg, 2), round(.25*fg, 2)],
                lo=round(goods + lo + s2lo + .1*fg), hi=round(goods + hi + s2hi + tax + .25*fg))
rec = set(i for c in cfg["cuts"] if c.get("recommend") for i in c.get("ids", []))
lump = sum(c["saving"] for c in cfg["cuts"] if c.get("recommend") and c.get("saving"))
sup = set(cfg["supplies"]["ids"])
cap = cfg["cap_usd"]
def show(name, t): print(f"{name:66s} {t['lo']:6d} to {t['hi']:6d}  over by {t['lo']-cap:5d} to {t['hi']-cap:5d}   ({t['orders']} paid orders, ship {t['ship']}, second {t['second']}, tax {t['tax']}, tariff {t['tariff']})")
res = {}
res["plan"] = total(plan); show("the plan, all in", res["plan"])
A = [r for r in plan if r["id"] not in rec]
res["cuts"] = total(A, lump, extra_orders=1); show("with the recommended cuts (Sager is one more order)", res["cuts"])
B = [r for r in A if r["id"] not in sup]
res["cuts_sup"] = total(B, lump, extra_orders=1); show("and the supplies outside the cap (their shipping and tax too)", res["cuts_sup"])
res["cuts_sup_second"] = total(B, lump, second=True, extra_orders=1); show("  and a second order at each seller with held lines", res["cuts_sup_second"])
C = B + [r for r in plan if r["id"] == "L102"]
res["no_bench"] = total(C, lump, extra_orders=1); show("no free bench (L102 bought, with its freight)", res["no_bench"])
res["no_bench_second"] = total(C, lump, second=True, extra_orders=1); show("  and a second order at each seller with held lines", res["no_bench_second"])
# EHS says no: the four are supplies, so outside the cap either way
ehs = [r for r in plan if r["id"] in ("L342", "L339", "L369", "L360")]
print(f"EHS items (supplies, outside the cap either way): {g(ehs):.2f}; all supplies {g([r for r in plan if r['id'] in sup]):.2f}")
json.dump(res, open(pathlib.Path(__file__).parent / "after.json", "w"), indent=1)
