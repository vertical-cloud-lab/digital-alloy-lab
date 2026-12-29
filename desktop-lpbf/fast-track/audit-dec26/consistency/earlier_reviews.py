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
    "C-01a": ("known, still open", "desktop-lpbf/pareto/chamber/README.md lines 76-83 and out/fit_checks.md (Dec 12): an "
              "option study, not one of the four reviews", "None of the four reviews names the Wiegmann. The Dec 12 chamber "
              "study fitted its maker's STEP into FT-1's model and named three changes; none is in a fast-track file. "
              "The cold pass searched fast-track/ only and missed the study; the at-source recheck found it."),
    "C-01b": ("new", "", "The deck plate's stud holes are drawn two ways, and the Wiegmann's collars stand 12.7 mm higher "
              "(the maker's STEP, measured Dec 29). The chamber study says only to cut two studs flush."),
    "C-01c": ("known, still open", "desktop-lpbf/pareto/chamber/README.md line 80 ('leave off its wall-mount feet') and "
              "out/fit_checks.json (each foot clashes with a support rail)", "The study had the clash. New here: the back "
              "has no holes, the feet look welded, and eight frame cuts change if they stay."),
    "C-01d": ("known, still open", "desktop-lpbf/pareto/chamber/README.md lines 68-72, out/lid_fea.md (Dec 12)",
              "The study estimates the Wiegmann's door at about 345 mbar and the Saginaw's at 85; PR 506's GAS.md uses 22 mbar "
              "for the Saginaw. No review compares the two."),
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
    # rows added Dec 29, after the comparison (the system review's items the cold pass lacked, checked at source)
    "C-01f": ("known, still open", "desktop-lpbf/pareto/chamber/README.md line 81 ('expect the window stack to sit about "
              "0.5 mm lower')", "The study had the door's height. Which made parts follow it (MK-02e, MK-10a) is from my own "
              "run of fab/parts.py (checks/box_sensitivity.py); my section of the STEP gives 0.83 mm."),
    "C-31": ("new", "", "PR 504 settled it on Dec 17 (shop/programs/README.md row 2.0078); PR 294's fab/parts.py "
             "still carries the unresolved note. Found by running both heads."),
    "C-26": ("known, still open", "system review (study-rev-a1/review/system/) and three branches' own notes: PR 505 "
             "procedures/06a-operating-sop.md lines 124-126, PR 517 gas-monitoring/README.md line 371, PR 562 "
             "build-modules/README.md lines 505-508 and 808-809",
             "PR 562 wrote the fix and a note that whichever of PR 510 and PR 562 merges second should apply it. "
             "No head has it together with the board's driver. The cold report listed the deferral under "
             "'Checked and found consistent', which was wrong: the ledgers agree, the supervisor does not."),
    "C-27": ("known, partly fixed", "system review S6; PR 653 study-rev-a1/review/installed/BENCH.md item 10 "
             "(b0213cbf), ROUNDS.md line 153, round6-review/circuit/README.md lines 576-577",
             "PR 653 now says to measure the input before J3 is plugged, inside the board's study folders. No "
             "procedure, bring-up list or receiving sheet says it, and BENCH item 8 drives the input at 12 V "
             "before item 10 measures it."),
    "C-28": ("known, still open", "system review; PR 556 control/xy2-100/README.md lines 509-514; PR 505 "
             "procedures/questions-ehs-lso.md LSO-L5",
             "Written down on three branches as something another document needs; on no list."),
    "C-29": ("known, partly fixed", "system review S10; PR 556 control/xy2-100/host-beat/ (c029c66c, Dec 25)",
             "PR 556 made the beat in software on Dec 25. Its Pico, lead and hub are on no list and wire 851's "
             "source is still 'open' on PR 506."),
    "C-30a": ("known, still open", "../pareto/safety/out/nhz-300w.md lines 15-16 (c261bff3, Dec 12); system review",
              "The 300 W study names day0/lso_numbers.py as root 2 short; the file has not changed since Dec 13."),
    "C-30b": ("known, still open", "system review", "The sentence is the same on all 14 heads."),
    "C-30c": ("known, still open", "shop/rubber-duck-dec18.md and assumptions-audit (the 300 W kit sheet)",
              "Unchanged since Dec 13."),
    "C-32": ("known, still open", "shop/rubber-duck-dec18.md lines 1164, 1266 (What to do 7) and 1299 ('By Jan 6 (CAD run)')",
             "The Dec 19 review asked for the Kentek's stand and the lens holder drawn by Jan 6 and made by Jan 11. "
             "No head has either; PR 517's MK-31 (Dec 18) is for the EKSMA dump. Found by building every piece on four heads."),
    "C-33": ("new", "", "The Dec 19 review lists the 4 in. tube only as a row to buy (line 2085). No review compares it "
             "with PR 504's lathe programs. Found by building every piece on four heads."),
    "C-34": ("new", "", "From my own import of the 67 committed STEP files (checks/committed_geometry.py). The Dec 19 "
             "review names step/current/ only for MK-05."),
    "C-35": ("new", "", "PR 505 asks EHS how long the timed vent should be (question EHS-O4). No review or branch asks "
             "what moves or meters the air, or notes that PR 562's supervisor uses another time."),
    "C-36": ("new", "assumptions-audit/areas/GAS.csv row GAS-24 (the nearest item)",
             "The assumptions audit's GAS-24 (Dec 17) says the listed unit's range is unknown and that a 0-10,000 ppm "
             "range is good to +-100 ppm, and recommends a three-range unit. No review notes that a three-range unit "
             "changes range by itself and scales its current to the range in use, which the fixed scale in the "
             "software and the cable as drawn cannot follow. Found by reading the maker's manual."),
    "C-37": ("new", "", "PR 506's own text asks for the check ('Check it against the CAD before cutting'). No review or "
             "branch ran it. Found by intersecting the drawing's hole with the repo's Saginaw model and with the "
             "Wiegmann's STEP (checks/relief_hole_on_door.py)."),
    # Added Dec 29 by the retry run. Searched the four reviews for the bracket, the half-shells' switches, the door's
    # swing, the 67L075 seats, the relief cap, the PE stud, the stack light and the UPS's gland: the reviews count
    # the switches (L08) and list the 67L075 as a part (assumptions audit CTL-18), and none places them.
    "C-16": ("known, still open", "rubber-duck: shop/rubber-duck-dec18.md section 9, line 1881; and PR 563 (de42c333; not "
             "one of the four reviews) shop/returns.md item 6",
             "Known: the thin margin to the return windows. New in the audit: bought.csv L1's Jan 8 and Jan 13 dates "
             "against late-dates.json. assumptions.csv CST-25 (csv line 232) concluded 'margin 2-3 weeks', which looks "
             "wrong: notes (a)4. Same topic, other finding: the review sets the board's lead time against the head's "
             "return window and asks for the head's bench test inside it (A8, with GOTO steps that need no armed board). "
             "It does not raise the two full-power dates or the laser's guarantee. Its window dates are the shop "
             "review's and predate the Dec 28 delivery. Added Dec 29 by the retry run: PR 563, which targets PR 294 and "
             "was not read before, already says eBay counts a late package's 30 days from the estimated delivery date; "
             "that makes the eBay windows (head, analyzer, stage, lens) close about Jan 22-23, not Jan 27 as this "
             "report first said. The system review (PR 653) gave the head's window as Jan 21-25 from the shop review's "
             "dates; the first pass set that aside because the head was delivered Dec 28 "
             "(reviews/notes-system-ablation.md), which was wrong: the review's dates stand."),
    "C-38": ("new", "study-rev-a1/review/system/evidence/other_ends.md line 327 (the switch count only, which is L08)",
             "No review places the beam-tube switches or checks the door's swing against anything PR 506 hangs under "
             "the collar. Found by PR 506's drawings against the model (checks/pr506_drawings.py)."),
    "C-39": ("new", "assumptions-audit/areas/CTL.csv row CTL-18 (the 67L075 as a part only)",
             "No review checks where the window ring's two switches sit."),
    "C-40": ("new", "", "Internal to PR 506's drawings; no review reads them."),
    "C-41": ("new", "study-rev-a1/review/system/evidence/other_ends.md lines 113 and 842 ('PE stud' against 'PE bar', a "
             "naming question)", "No review places the PE stud against the panel's studs."),
    "C-42": ("new", "", "No review compares the list's B0429 with PR 506's plate."),
    "C-43": ("new", "", "No review notes that PR 500 leaves the UPS's gland to PR 506 and PR 506 leaves it to others."),
    "C-44": ("new", "", "No review places the camera's cabinet gland against the cabinet table's rails."),
    "C-45": ("new", "", "No review compares the frame's cut lengths in parts.csv with the model-generated BOM."),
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
