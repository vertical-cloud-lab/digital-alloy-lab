"""R19: can the existing Nilfisk CFM 118 EXP be counted on for AlSi10Mg cleanup, or does the plan need ~$3,200 more?
Every number in result.md is printed here. Source values are typed in from the documents cited in result.md."""
CAP = 35_000
buy_listed = {"low": 3_200, "expected": 4_560, "high": 5_000}   # brief's 3,200; AM Industrial listing of Dynabrade 61517 electric Div 1 = 4,559.50
# Interim rule costs (NFPA 484-2015 7.3.3, 7.4.1: conductive nonsparking scoops, soft natural-fiber brooms)
interim = {"low": 100, "expected": 250, "high": 500}              # my estimate, unverified
# Possible add-on: Nilfisk immersion separator for the 118 EXP line (price not found; placeholder bounds, unverified)
sep = {"low": 1_500, "expected": 2_500, "high": 3_500}
print("Alternatives (USD):")
for k in ("low", "expected", "high"):
    print(f"  {k:9s} buy listed unit {buy_listed[k]:6,d} | interim hand-cleanup kit {interim[k]:4,d} | separator retrofit (unverified) {sep[k]:5,d}")
print("\nSensitivity: extra spend that the cap can absorb depends on the plan's remaining slack, unknown to me.")
for slack in (0, 1_000, 3_200, 5_000):
    print(f"  slack {slack:5,d}: buy-listed fits? {buy_listed['expected']<=slack}, 3,200 fits? {3200<=slack}")
# NFPA 484-2015 portable vacuum checklist vs. CFM 118 EXP published facts
checks = [
 ("7.5.4/9.5.6.1 listed or approved for Group E dusts", "CSA Cl II Gr E*,F,G; asterisk = individual approval by Nilfisk application engineer for commercial alloys", "conditional"),
 ("9.5.6.1 identified for specific metals only", "no per-metal identification found in brochure", "open"),
 ("7.5.2/9.5.2 bonded and grounded", "conductive accessory kit included; stainless body; grounding practice is the user's", "met if grounded"),
 ("9.5.6.3 conductive hose, spark-resistant nozzles", "non-sparking conductive accessory kit included", "met"),
 ("9.5.6.3.2 periodic continuity tests", "user procedure", "user task"),
 ("7.5.4(1)-(3) residual only, emptied each shift, not a primary collector", "operating practice", "user task"),
 ("7.4.1-7.4.2 scoop and brush first, vacuum residual only", "operating practice", "user task"),
]
print()
for c in checks: print(" | ".join(c))
print("\nVerdict: nameplate Group E is conditional, so plan on the existing unit ONLY with written Nilfisk approval for AlSi10Mg; else carry the 3,200 line.")
print(f"Plan impact if purchase needed: +{buy_listed['low']:,} to +{buy_listed['high']:,} ({buy_listed['low']/CAP:.1%} to {buy_listed['high']/CAP:.1%} of the {CAP:,} cap)")
