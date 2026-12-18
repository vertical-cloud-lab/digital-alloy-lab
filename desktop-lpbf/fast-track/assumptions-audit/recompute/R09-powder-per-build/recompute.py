"""R09 recompute: powder per build, hopper layers and refills, campaign powder. Self-contained."""
import math

RHO_S = 2.67            # g/cm3 true density (given)
LAYER = 0.003           # cm (30 um)
HOP_G = 42.0            # g, design hopper load
HOP_CM3 = 125.0         # cm3 internal
# case = (bed packing fraction, dose factor, first-layer count, first-layer factor, apparent, tap, sieve loss)
CASES = {
 "low":      dict(phi=0.45, f=1.2, nfirst=3,  ffirst=2.0, app=1.2, tap=1.4, sieve=0.03),
 "expected": dict(phi=0.52, f=1.6, nfirst=5,  ffirst=3.0, app=1.4, tap=1.6, sieve=0.05),
 "high":     dict(phi=0.60, f=2.0, nfirst=10, ffirst=4.0, app=1.5, tap=1.7, sieve=0.10),
}
BASE = 0.3  # cm, 3 mm base

def beds(case):
    a = {"low": 1.0, "expected": 1.25, "high": 1.5}[case]  # cube edge, cm
    n = {"low": 4, "expected": 4, "high": 3}[case]         # cubes per Ø40 plate
    d40 = dict(area=math.pi*2.0**2, H=a+BASE, vpart=n*a*a*(a+BASE), name="D40 cubes")
    d25 = dict(area=math.pi*1.25**2, H=a+BASE, vpart=1*a*a*(a+BASE), name="D25 one cube")
    ten = dict(area=11.2*5.1, H=1.1, vpart=3*10.4*1.3*1.1, name="3 tensile")
    return [d40, d25, ten]

def build(b, c):
    nl = round(b["H"]/LAYER)
    nominal = b["area"]*b["H"]*c["phi"]*RHO_S            # piston displacement x packing, g
    extra_first = c["nfirst"]*b["area"]*LAYER*c["phi"]*RHO_S*(c["ffirst"]-c["f"])
    densify = (RHO_S-c["phi"]*RHO_S)*b["vpart"]           # extra mass solid takes from the dose
    supply = c["f"]*nominal + extra_first + densify
    retained = RHO_S*b["vpart"] + c["phi"]*RHO_S*(b["area"]*b["H"]-b["vpart"])
    overflow = supply - retained
    part_mass = RHO_S*b["vpart"]
    per_layer = supply/nl
    layers_per_hopper = HOP_G/per_layer
    loads = supply/HOP_G
    return dict(nl=nl, nominal=nominal, supply=supply, retained=retained, overflow=overflow,
                part=part_mass, per_layer=per_layer, lph=layers_per_hopper, loads=loads,
                refills=max(0, math.ceil(loads)-1), loose_recov=supply-part_mass)

def main():
    res = {}
    for cn, c in CASES.items():
        print(f"== {cn}: {c}")
        for b in beds(cn):
            r = build(b, c); res[(cn, b["name"])] = r
            print(f"{b['name']:14s} layers={r['nl']:4d} nominal={r['nominal']:6.1f} g supply={r['supply']:6.1f} g "
                  f"per_layer={r['per_layer']:.3f} g retained={r['retained']:6.1f} overflow={r['overflow']:6.1f} "
                  f"part={r['part']:6.1f} g layers/42g={r['lph']:6.1f} loads={r['loads']:.2f} refills={r['refills']}")
    print("\n== Hopper check")
    for cn, c in CASES.items():
        print(f"{cn}: 125 cm3 x apparent {c['app']} = {HOP_CM3*c['app']:.0f} g; x tap {c['tap']} = {HOP_CM3*c['tap']:.0f} g; "
              f"42 g fills {HOP_G/c['app']/HOP_CM3*100:.0f}% (apparent) / {HOP_G/c['tap']/HOP_CM3*100:.0f}% (tap) of 125 cm3; "
              f"42 g = {HOP_G/RHO_S:.1f} cm3 solid")
    print("\n== Campaign: 5 D40 cube builds + 3 tensile builds")
    for cn, c in CASES.items():
        d40 = res[(cn, "D40 cubes")]; ten = res[(cn, "3 tensile")]
        thru = 5*d40["supply"] + 3*ten["supply"]
        consumed = 5*d40["part"] + 3*ten["part"]
        recov = thru - consumed
        sieve_loss = c["sieve"]*recov
        max_single = max(d40["supply"], ten["supply"])
        # reuse: stock must cover the biggest build; then top up for parts + sieve loss + 30 g test samples + 10% hold-up
        buy_reuse = (max_single + consumed + sieve_loss + 30.0)*1.10
        # no reuse, one pass: everything dosed is bought (overflow sieved once and discarded)
        buy_noreuse = thru*1.10
        print(f"{cn}: throughput={thru:.0f} g parts={consumed:.0f} g reusable={recov:.0f} g sieve_loss={sieve_loss:.0f} g "
              f"largest build={max_single:.0f} g BUY with reuse={buy_reuse:.0f} g, no reuse={buy_noreuse:.0f} g")
    print("\n== Atomizer runs for the buy (expected with reuse ~ powder in 20-63 um cut)")
    c = CASES["expected"]; d40 = res[("expected","D40 cubes")]; ten = res[("expected","3 tensile")]
    thru = 5*d40["supply"]+3*ten["supply"]; cons = 5*d40["part"]+3*ten["part"]
    need = (max(d40["supply"],ten["supply"]) + cons + c["sieve"]*(thru-cons) + 30)*1.10
    for batch in (0.5, 1.0, 2.0):
        for y in (0.15, 0.30, 0.50):
            print(f"batch {batch} kg melt, cut yield {y:.0%}: {batch*1000*y:.0f} g per run -> {need/(batch*1000*y):.1f} runs")
main()
