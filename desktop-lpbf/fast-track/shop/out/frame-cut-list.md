# 80/20 cut list for the Jan 4 order

Made by [`shop/frame_cut_list.py`](../frame_cut_list.py); the same rows are in [`frame-cut-list.csv`](frame-cut-list.csv). Send these lengths with the order: the list's two profile lines give only a total. Lengths are the model's (the bill of materials' rows B0376 and B0023; audit 2 measured the frame's pieces on the built model and found the same).

**Settings:** box on the frame as option **a** of decision 8 (the frame as drawn, no cut changes); gantry posts cut **25 mm** long; portal diagonals **included** (2, decision 18: 487.6 and 388.9 mm, on 14014 pivots; [`shop/braces/README.md`](../braces/README.md)); back knee braces cut from 30-3030: **2**.

80/20 no longer taps these on this order (the end-tap lines were dropped), so the ends marked below are tapped in 117 EB: 17 x M8 x 1.25 and 2 x M12 x 1.75, about 76 minutes (15 taps were about an hour).

## 30-3030: 32 pieces, 13,395.9 mm

| Group | Piece | Qty | Cut length, mm | Ends to tap in 117 EB | Note |
|---|---|---:|---:|---|---|
| Scan-head frame | base rail, along x | 2 | 580.0 |  |  |
| Scan-head frame | support rail, along x | 2 | 580.0 |  |  |
| Scan-head frame | base cross member, along y | 2 | 236.7 |  | sets the rail spacing, 266.7 mm, which is the box's hold-down pattern |
| Scan-head frame | support post | 4 | 148.0 |  |  |
| Scan-head frame | cross-beam | 2 | 475.0 |  |  |
| Scan-head frame | side diagonal, left | 1 | 389.5 | M8 x 1.25, both ends | the bill of materials rounds it to 389.6 |
| Scan-head frame | side diagonal, right | 1 | 439.8 | M8 x 1.25, both ends |  |
| Scan-head frame | back knee brace | 2 | 61.1 | M8 x 1.25, both ends (tap through) | two 31.75 mm taps meet in a 61 mm piece |
| Scan-head frame | portal diagonal, front | 1 | 487.6 | M8 x 1.25, both ends | decision 18: cut square, on 80/20 14014 pivots at both ends (it runs up to the left post, clear of the lid switch) |
| Scan-head frame | portal diagonal, back | 1 | 388.9 | M8 x 1.25, both ends | decision 18: cut square, on 80/20 14014 pivots at both ends |
| Cabinet table | front leg | 2 | 369.9 | M8 x 1.25, bottom end |  |
| Cabinet table | cross-bar | 1 | 688.0 |  | the cabinet's bottom bolts to it |
| Cabinet table | side rail, long | 1 | 197.1 |  |  |
| Cabinet table | side rail, short | 1 | 168.5 |  |  |
| Cabinet table | stub | 1 | 61.6 |  |  |
| Cabinet stand | upright | 2 | 1039.5 | M8 x 1.25, bottom end |  |
| Cabinet stand | tie bar | 2 | 427.2 |  | the list's line says 427 |
| Fiber mast | mast | 1 | 1124.0 | M8 x 1.25, foot |  |
| Fiber mast | boom | 1 | 443.0 |  |  |
| Fiber mast | drop | 1 | 694.1 |  |  |
| Fiber mast | drop-to-mast tie | 1 | 183.0 |  |  |

## 45-4545: 4 pieces, 2,728.4 mm

| Group | Piece | Qty | Cut length, mm | Ends to tap in 117 EB | Note |
|---|---|---:|---:|---|---|
| Scan-head frame | front post | 2 | 778.2 | M12 x 1.75, bottom end | stands on its foot plate; cut 25 mm long (audit 2 M-15); trim at assembly if it is in the way |
| Scan-head frame | back post | 2 | 586.0 |  | stands on the support rail; cut 25 mm long (audit 2 M-15); trim at assembly if it is in the way |

## Against the list's lines

| Profile | Pieces | Length, mm | The list should order | Length line | It has | Cut-charge line | It has | Match |
|---|---:|---:|---:|---|---:|---|---:|---|
| 30-3030 | 32 | 13,395.9 | 13,396 mm, 32 cuts | `L079` | 13396 | `L080` | 32 | yes |
| 45-4545 | 4 | 2,728.4 | 2,729 mm, 4 cuts | `L082` | 2729 | `L083` | 4 | yes |

With option b of decision 8 (the box's feet kept), eight cuts change: the four support posts are 144.8 mm, the two back posts 3.2 mm longer and the two side diagonals 2.3 mm longer. Set `FEET = "b"` in the script and run it again; it then prints the totals the two list lines need.
