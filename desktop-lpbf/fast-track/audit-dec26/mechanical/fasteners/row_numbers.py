"""PR 498's fastener schedule names each screw's order row by number (bom_lines). Count how many of those numbers
still mean the same part on the Jan 4 list (shop/out/jan4.csv at 499a3a4), going by the vendor part number.
Usage: row_numbers.py <PR 498 fasteners/schedule.csv> <jan4.csv>  ->  prints a summary and writes row_numbers.json"""
import csv, json, re, sys, pathlib
sched, jan4 = sys.argv[1], sys.argv[2]
j = {}
for r in csv.DictReader(open(jan4)):
    m = re.search(r"B\d{4}", r["row"])
    if m:
        j[m.group(0)] = (r["part_number"], r["item"])
n = same = other = absent = unknown = 0
examples = []
for r in csv.DictReader(open(sched)):
    for b, p in zip(r["bom_lines"].split(), [x.strip() for x in r["bom_parts"].split(";")]):
        n += 1
        if b not in j:
            absent += 1
        elif not j[b][0]:
            unknown += 1
        elif j[b][0] in p:
            same += 1
        else:
            other += 1
            if len(examples) < 12:
                examples.append(dict(joint=r["joint_id"], row=b, schedule_part=p[:60], jan4_part=j[b][0], jan4_item=j[b][1][:70]))
out = dict(references=n, same_part=same, different_part=other, jan4_row_has_no_part_number=unknown,
           row_not_on_jan4_list=absent, examples=examples)
json.dump(out, open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1)
print({k: v for k, v in out.items() if k != "examples"})
