"""Join the two comparison tables into earlier-reviews.csv and the table in earlier-reviews.md.

    python earlier_reviews.py

Inputs (written by two helper agents after the cold report was pushed, then spot-checked):
  reviews/labels-duck-assumptions.csv   the Dec 18-19 shop review (shop/rubber-duck-dec18.md, shop/duck/) and the
                                        assumptions audit (assumptions-audit/, PR 561)
  reviews/labels-system-ablation.csv    the whole-machine review on PR 653 (study-rev-a1/review/system/) and the
                                        ablation study (ablation/, PR 564)
Each has: id, label, review, where, quote, note. OWN below holds the labels I set myself: rows added after the
helpers were briefed, and rows where I changed a helper's label after checking it at source.

A finding is "new" only if it is new against all four reviews.
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).parent
ORDER = ["known, fixed", "known, partly fixed", "known, still open", "new"]
WRONG = "earlier conclusion looks wrong"

# id -> (label, where, note): my own labels. They replace the joined label for that id.
OWN = {
    "C-01b": ("new", "", "As corrected on Dec 28 (the deck plate's stud holes drawn two ways). No earlier review has it; "
              "the Dec 19 review treated a same-size box as a drop-in."),
    "C-21a": ("known, still open", "PR 556 control/xy2-100/README.md lines 387-391 (6b4855a3); system review S12, "
              "checks/refused_layers.json", "My count equals theirs to the layer (216 and 298 of 500; 242 of 366). "
              "PR 556's supervisor now stops such a program at the recipe check; the programs are unchanged."),
    "C-21b": ("new", "", "The system review ran PR 508's ladder_layer(), not the two committed ladder programs; "
              "PR 294's own program_limits.csv passes both at 400 W and 355 W."),
    "C-22": ("known, still open", "shop/rubber-duck-dec18.md section 2, What to do 6 (lines 615-624), and section 6, "
             "What to do 7; ablation README lines 73-79", "The Dec 19 review wrote the 30 mm rule into "
             "process/README.md and asked for the tilt as a planned part. The software's 15 mm, the programs and "
             "the missing tilt mount are unchanged. New here: the count of each program's length inside 30 mm."),
    "C-23": ("known, still open", "assumptions-audit/assumptions.csv LAS-10; shop/rubber-duck-dec18.md lines 396, "
             "467, 518", "The assumptions audit marked it inconsistent; the Dec 19 review simulated with the "
             "uncoated slide and left the order alone. Nobody decided."),
    "C-24": ("known, still open", "shop/rubber-duck-dec18.md section 5, What to do 7 (line 1094)",
             "'move PR 506's water cable's switch from the head's return to the laser's line': not done in "
             "io-list.csv or PR 506."),
    "C-25": ("known, still open", "shop/rubber-duck-dec18.md section 2 (lines 434-449) and What to do 5 (line 613)",
             "The optics note carries the correction; cad/ft_checks.py does not."),
}


def load(name):
    path = HERE / "reviews" / name
    if not path.exists():
        return {}
    return {r["id"]: r for r in csv.DictReader(path.open())}


def join(a, b):
    rows = [r for r in (a, b) if r]
    labels = [r["label"].strip() for r in rows]
    wrong = [r for r in rows if r["label"].strip() == WRONG]
    known = [r for r in rows if r["label"].strip().startswith("known")]
    if known:
        # the status on today's heads: the least-fixed one any review's reader found
        label = max((r["label"].strip() for r in known), key=ORDER.index)
        src = known
    elif wrong:
        label, src = WRONG, wrong
    else:
        label, src = "new", []
    if wrong and known:
        label += "; and an earlier fix for it looks wrong"
        src = known + wrong
    where = "; ".join(f"{r['review']}: {r['where']}" for r in src if r.get("where"))
    note = " ".join(r["note"].strip() for r in rows if r.get("note", "").strip())
    return label, where, note, labels


def main():
    A = load("labels-duck-assumptions.csv")
    B = load("labels-system-ablation.csv")
    ids = list(dict.fromkeys(list(A) + list(B) + list(OWN)))
    out = []
    for i in ids:
        if i in OWN:
            label, where, note = OWN[i]
        else:
            label, where, note, _ = join(A.get(i), B.get(i))
        out.append(dict(id=i, label=label, where=where, note=note))
    with (HERE / "earlier-reviews.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "label", "where", "note"])
        w.writeheader()
        w.writerows(out)
    counts = {}
    for r in out:
        key = r["label"].split(";")[0]
        counts[key] = counts.get(key, 0) + 1
    print(len(out), "ids;", counts)
    return out, counts


if __name__ == "__main__":
    main()
