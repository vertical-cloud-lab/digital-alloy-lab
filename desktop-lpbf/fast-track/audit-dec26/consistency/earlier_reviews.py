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
OWN = {}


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
