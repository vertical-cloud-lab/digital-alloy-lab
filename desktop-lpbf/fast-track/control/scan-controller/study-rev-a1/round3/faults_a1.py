"""The solder-fault study on the rev A1 circuit: same stimulus, models and rules as faults.py."""
import sys, json, pathlib, itertools, collections, concurrent.futures as cf, time
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1])]
import circuit_a1 as X, faults as f
f.PARTS = {p.ref: p for p in f.design.PARTS}
f.CHAIN_ICS += list(X.NEW_IC); f.PASSIVES += X.NEW_PASSIVE
_pl = f.part_lines
def part_lines(ref, nd, opened):
    if ref == "U60": return [f"XU60 " + " ".join(nd(str(i)) for i in range(1, 6)) + " lvc02"]
    if ref in ("U58", "U59"): return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 7)) + " lvc11"]
    if ref == "U61": return [f"XU61 " + " ".join(nd(str(i)) for i in range(1, 7)) + " lvc175"]
    if ref == "D12": return [f"DD12 {nd('2')} {nd('1')} dsch", ".model dsch d is=1e-7 n=1.05 rs=0.3"]
    return _pl(ref, nd, opened)
f.part_lines = part_lines
_b = f.build
f.build = lambda *a, **k: _b(*a, **k).replace(".ic v(xu56.sm)=1", ".ic v(xu56.sm)=1 v(xu61.sm)=1")
f.DECOUPLING |= {"C73", "C74", "C75", "C77"}
f.SUPPLY_PINS.update({("U58", "2"): None, ("U58", "5"): None, ("U59", "2"): None, ("U59", "5"): None, ("U60", "3"): None, ("U60", "5"): None, ("U61", "2"): None, ("U61", "5"): None})
PADS, SHORT = f.PADS, f.BOARD["neighbor_pairs"]
for ref in list(X.NEW_IC) + X.NEW_PASSIVE:
    for pin, net in f.PARTS[ref].pins.items():
        PADS[(ref, pin)] = dict(ref=ref, pad=pin, net=net, via_in_pad=False)
    side = {5: ["12", "23", "45"], 6: ["12", "23", "45", "56"]}.get(X.NEW_IC.get(ref), ["12"])
    for a, b in side:
        SHORT.append(dict(kind="neighbor", a=f"{ref}:{a}", b=f"{ref}:{b}", net_a=f.PARTS[ref].pins[a], net_b=f.PARTS[ref].pins[b], gap_mm=0.35, via_a=False, via_b=False))
if __name__ == "__main__":
    t0 = time.time(); nom = f.evaluate(f.run_deck(None)); print("nominal", {k: nom[k] for k in "abcde"}, nom["on_fraction"], flush=True)
    F = f.fault_list(); todo = [x for x in F if "estimate" not in x and not x.get("supply")]
    pairs = {}
    for x in todo:
        k = tuple(sorted(f.nodename(*s.split(":")) for s in (x["a"], x["b"]))) if x["kind"] == "short" else x["id"]
        pairs.setdefault(k, []).append(x)
    out = H / "out" / sys.argv[2]; done = {json.loads(l)["id"] for l in out.open()} if out.exists() else set()
    sims = sorted([v[0] for v in pairs.values() if v[0]["id"] not in done], key=f.priority); print(len(F), "faults,", len(sims), "to run", flush=True)
    with cf.ThreadPoolExecutor(int(sys.argv[1])) as ex, out.open("a") as fh:
        fu = {ex.submit(f.run_fault, x, nom): (x, k) for k, x in ((k, v[0]) for k, v in pairs.items()) if x["id"] in {s["id"] for s in sims}}
        for q in cf.as_completed(fu):
            x, k = fu[q]
            try: s = f.summarize(x, q.result())
            except Exception as e: print("FAILED", x["id"], str(e)[-150:], flush=True); continue
            for y in pairs[k]: fh.write(json.dumps(dict(id=y["id"], cls=s["cls"], worst=s["worst_case"], props=[p for p, v in s["props"].items() if v])) + "\n")
            fh.flush()
    print("done", round(time.time() - t0), "s", flush=True)
