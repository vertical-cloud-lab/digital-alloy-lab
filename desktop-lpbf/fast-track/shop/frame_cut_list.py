"""The per-piece cut list for the 80/20 order on the Jan 4 list (audit 2 M-15, audit 1 C-45).

    python3 shop/frame_cut_list.py            (from desktop-lpbf/fast-track)

The list's two profile lines (L079, 30-3030; L082, 45-4545) give a total length and a count of cuts. Whoever fills
80/20's cart needs each piece's length. This writes them to shop/out/frame-cut-list.csv and .md, and checks the
piece counts and total lengths against the list's lines.

Lengths are the model's, as bom-full/bom-full.csv states them in the count basis of rows B0376 (30-3030) and B0023
(45-4545); audit 2 measured the scan-head frame's 16 pieces and the four posts on the built model and found the same
(its frame/order_compare.csv).

Three settings, each waiting on a decision in audit-dec26/fixes/decisions.md:

  FEET                  decision 8, how the Wiegmann box sits on the frame.
                        "a" (audit 2, recommended): the frame as drawn, no cut changes.
                        "b" (audit 1): the feet stay, and eight cuts change (support posts 3.2 mm shorter, back posts
                        3.2 mm longer, side diagonals 2.3 mm longer).
  GANTRY_POST_EXTRA_MM  audit 2 M-15, M-16: the four 45-4545 posts cut this much long. It costs nothing now and keeps
                        room for the focus, a head tilt and a lens spacer. Set 0 for the posts as drawn.
  PORTAL_DIAGONALS_MM   decision 18 (Sterling, Dec 31): the portal diagonals' square-cut lengths, front then back, on
                        80/20 14014 pivots at both ends and tapped M8 in 117 EB like the side diagonals. Drawn as
                        cad/ft_model.py's gantry "four_post_braced_front_g5c" (Sterling, Jan 2); lengths from shop/braces/braces_cad.py.
                        () for none.
  BACK_KNEES_PIVOTED    the back knee braces still cut from 30-3030 (61.1 mm pieces on 14014s): 2 as drawn, 1 with
                        shop/braces' layout g5c (its back right knee is an 80/20 30-2570, bought whole).
"""
import csv
import pathlib

FEET = "a"
GANTRY_POST_EXTRA_MM = 25.0
PORTAL_DIAGONALS_MM = (487.6,)
BACK_KNEES_PIVOTED = 1

FT = pathlib.Path(__file__).resolve().parents[1]
OUT = FT / "shop" / "out"

# (profile, group, piece, quantity, modeled length in mm, ends tapped in 117 EB, change with FEET = "b", note)
PIECES = [
    ("30-3030", "Scan-head frame", "base rail, along x", 2, 580.0, "", 0.0, ""),
    ("30-3030", "Scan-head frame", "support rail, along x", 2, 580.0, "", 0.0, ""),
    ("30-3030", "Scan-head frame", "base cross member, along y", 2, 236.7, "", 0.0,
     "sets the rail spacing, 266.7 mm, which is the box's hold-down pattern"),
    ("30-3030", "Scan-head frame", "support post", 4, 148.0, "", -3.2, ""),
    ("30-3030", "Scan-head frame", "cross-beam", 2, 475.0, "", 0.0, ""),
    ("30-3030", "Scan-head frame", "side diagonal, left", 1, 389.5, "M8 x 1.25, both ends", 2.3,
     "the bill of materials rounds it to 389.6"),
    ("30-3030", "Scan-head frame", "side diagonal, right", 1, 439.8, "M8 x 1.25, both ends", 2.3, ""),
    ("30-3030", "Scan-head frame", "back knee brace", "back_knees", 61.1, "M8 x 1.25, both ends (tap through)", 0.0,
     "two 31.75 mm taps meet in a 61 mm piece"),
    ("30-3030", "Cabinet table", "front leg", 2, 369.9, "M8 x 1.25, bottom end", 0.0, ""),
    ("30-3030", "Cabinet table", "cross-bar", 1, 688.0, "", 0.0, "the cabinet's bottom bolts to it"),
    ("30-3030", "Cabinet table", "side rail, long", 1, 197.1, "", 0.0, ""),
    ("30-3030", "Cabinet table", "side rail, short", 1, 168.5, "", 0.0, ""),
    ("30-3030", "Cabinet table", "stub", 1, 61.6, "", 0.0, ""),
    ("30-3030", "Cabinet stand", "upright", 2, 1039.5, "M8 x 1.25, bottom end", 0.0, ""),
    ("30-3030", "Cabinet stand", "tie bar", 2, 427.2, "", 0.0, "the list's line says 427"),
    ("30-3030", "Fiber mast", "mast", 1, 1124.0, "M8 x 1.25, foot", 0.0, ""),
    ("30-3030", "Fiber mast", "boom", 1, 443.0, "", 0.0, ""),
    ("30-3030", "Fiber mast", "drop", 1, 694.1, "", 0.0, ""),
    ("30-3030", "Fiber mast", "drop-to-mast tie", 1, 183.0, "", 0.0, ""),
    ("45-4545", "Scan-head frame", "front post", 2, 753.2, "M12 x 1.75, bottom end", 0.0, "stands on its foot plate"),
    ("45-4545", "Scan-head frame", "back post", 2, 561.0, "", 3.2, "stands on the support rail"),
]
LIST_LINES = {"30-3030": ("L079", "L080"), "45-4545": ("L082", "L083")}   # (profile length, cut charges)


def pieces(feet=FEET, post_extra=GANTRY_POST_EXTRA_MM, diagonals=PORTAL_DIAGONALS_MM, back_knees=BACK_KNEES_PIVOTED):
    if feet not in ("a", "b"):
        raise SystemExit("FEET must be 'a' or 'b'")
    out = []
    for prof, group, piece, qty, modeled, taps, d_b, note in PIECES:
        if qty == "back_knees":
            qty = back_knees
            if not qty:
                continue
        length = modeled + (d_b if feet == "b" else 0.0)
        notes = [note] if note else []
        if feet == "b" and d_b:
            notes.append(f"{d_b:+.1f} mm for the box's feet (decision 8, option b)")
        if prof == "45-4545" and post_extra:
            length += post_extra
            notes.append(f"cut {post_extra:g} mm long (audit 2 M-15); trim at assembly if it is in the way")
        out.append(dict(profile=prof, group=group, piece=piece, qty=qty, cut_length_mm=round(length, 1),
                        modeled_mm=modeled, end_taps_in_117_EB=taps, note="; ".join(notes)))
    at = max(i for i, r in enumerate(out) if r["group"] == "Scan-head frame" and r["profile"] == "30-3030") + 1
    for side, length in reversed(list(zip(("front", "back"), diagonals))):   # after the frame's other 30-3030 pieces
        out.insert(at, dict(profile="30-3030", group="Scan-head frame", piece=f"portal diagonal, {side}", qty=1,
                        cut_length_mm=round(float(length), 1), modeled_mm=round(float(length), 1),
                        end_taps_in_117_EB="M8 x 1.25, both ends",
                        note="decision 18: cut square, on 80/20 14014 pivots at both ends"
                        + (" (it runs up to the left post, clear of the lid switch)" if side == "front" else "")))
    return out


def n_taps(rows, thread):
    """End taps of one thread size: two for "both ends", one otherwise."""
    return sum(r["qty"] * (2 if "both ends" in r["end_taps_in_117_EB"] else 1) for r in rows
               if r["end_taps_in_117_EB"].startswith(thread))


def totals(rows):
    t = {}
    for r in rows:
        n, mm = t.get(r["profile"], (0, 0.0))
        t[r["profile"]] = (n + r["qty"], mm + r["qty"] * r["cut_length_mm"])
    return t


def main():
    rows = pieces()
    tot = totals(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "frame-cut-list.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    final = OUT / "jan4-final.csv"
    lines = {r["id"]: r for r in csv.DictReader(final.open(encoding="utf-8"))} if final.exists() else {}
    checks = []
    for prof, (l_len, l_cut) in LIST_LINES.items():
        n, mm = tot[prof]
        need = int(-(-mm // 1))                       # the list orders whole millimeters, rounded up
        have_len = lines.get(l_len, {}).get("qty", "")
        have_cut = lines.get(l_cut, {}).get("qty", "")
        ok = (str(need) == have_len) and (str(n) == have_cut)
        checks.append((prof, n, mm, need, l_len, have_len, l_cut, have_cut, ok))

    md = ["# 80/20 cut list for the Jan 4 order", "",
          "Made by [`shop/frame_cut_list.py`](../frame_cut_list.py); the same rows are in "
          "[`frame-cut-list.csv`](frame-cut-list.csv). Send these lengths with the order: the list's two profile "
          "lines give only a total. Lengths are the model's (the bill of materials' rows B0376 and B0023; audit 2 "
          "measured the frame's pieces on the built model and found the same).", "",
          f"**Settings:** box on the frame as option **{FEET}** of decision 8"
          + (" (the frame as drawn, no cut changes)" if FEET == "a" else " (the feet stay: eight cuts change)")
          + f"; gantry posts cut **{GANTRY_POST_EXTRA_MM:g} mm** long; portal diagonals "
          + ("**not included**." if not PORTAL_DIAGONALS_MM else
             f"**included** ({len(PORTAL_DIAGONALS_MM)}, decision 18: "
             + " and ".join(f"{x:.1f}" for x in PORTAL_DIAGONALS_MM)
             + " mm, on 14014 pivots; [`shop/braces/README.md`](../braces/README.md))")
          + f"; back knee braces cut from 30-3030: **{BACK_KNEES_PIVOTED}**.", "",
          "80/20 no longer taps these on this order (the end-tap lines were dropped), so the ends marked below are "
          f"tapped in 117 EB: {n_taps(rows, 'M8')} x M8 x 1.25 and {n_taps(rows, 'M12')} x M12 x 1.75, about "
          f"{4 * (n_taps(rows, 'M8') + n_taps(rows, 'M12'))} minutes (15 taps were about an hour).", ""]
    for prof in ("30-3030", "45-4545"):
        n, mm = tot[prof]
        md += [f"## {prof}: {n} pieces, {mm:,.1f} mm", "",
               "| Group | Piece | Qty | Cut length, mm | Ends to tap in 117 EB | Note |", "|---|---|---:|---:|---|---|"]
        md += [f"| {r['group']} | {r['piece']} | {r['qty']} | {r['cut_length_mm']:.1f} | {r['end_taps_in_117_EB']} | "
               f"{r['note']} |" for r in rows if r["profile"] == prof]
        md.append("")
    md += ["## Against the list's lines", "",
           "| Profile | Pieces | Length, mm | The list should order | Length line | It has | Cut-charge line | It has | Match |",
           "|---|---:|---:|---:|---|---:|---|---:|---|"]
    for prof, n, mm, need, l_len, have_len, l_cut, have_cut, ok in checks:
        md.append(f"| {prof} | {n} | {mm:,.1f} | {need:,} mm, {n} cuts | `{l_len}` | {have_len} | `{l_cut}` | "
                  f"{have_cut} | {'yes' if ok else '**no**'} |")
    md += ["", "With option b of decision 8 (the box's feet kept), eight cuts change: the four support posts are "
           "144.8 mm, the two back posts 3.2 mm longer and the two side diagonals 2.3 mm longer. Set `FEET = \"b\"` "
           "in the script and run it again; it then prints the totals the two list lines need.", ""]
    (OUT / "frame-cut-list.md").write_text("\n".join(md), encoding="utf-8")
    for prof, n, mm, need, l_len, have_len, l_cut, have_cut, ok in checks:
        print(f"{prof}: {n} pieces, {mm:,.1f} mm -> {need} mm on {l_len} (has {have_len}), {n} cuts on {l_cut} "
              f"(has {have_cut}): {'ok' if ok else 'MISMATCH'}")
    return all(c[-1] for c in checks)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
