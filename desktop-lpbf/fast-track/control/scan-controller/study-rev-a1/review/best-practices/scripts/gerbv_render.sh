#!/usr/bin/env bash
# Draw the fabrication files with gerbv (a Gerber viewer that shares no code with KiCad), so the files that would be
# uploaded can be looked at layer by layer in a second tool.
#
# Usage: gerbv_render.sh <folder with the unzipped Gerbers> <output folder> [file prefix, default "round2"]
# Needs: gerbv (Ubuntu: sudo apt-get install gerbv). 300 dpi, about 2060 x 1240 px for this board.
#
#   top.png     outline, top copper, top solder mask openings, drilled holes
#   bottom.png  outline, bottom copper, bottom solder mask openings, drilled holes
#   inner.png   outline, both inner copper layers, drilled holes
#   silk.png    outline, top solder mask openings, top silkscreen, top paste
set -euo pipefail
G="$1"; O="$2"; P="${3:-round2}"
mkdir -p "$O"
gerbv -x png -D 300 -b "#FFFFFF" -f "#000000FF" -f "#C8780090" -f "#1E7A1E90" -f "#D02020FF" -o "$O/top.png" \
  "$G/$P-Edge_Cuts.gm1" "$G/$P-F_Cu.gtl" "$G/$P-F_Mask.gts" "$G/$P-PTH.drl"
gerbv -x png -D 300 -b "#FFFFFF" -f "#000000FF" -f "#2050C090" -f "#1E7A1E90" -f "#D02020FF" -o "$O/bottom.png" \
  "$G/$P-Edge_Cuts.gm1" "$G/$P-B_Cu.gbl" "$G/$P-B_Mask.gbs" "$G/$P-PTH.drl"
gerbv -x png -D 300 -b "#FFFFFF" -f "#000000FF" -f "#30803090" -f "#8030A090" -f "#D02020FF" -o "$O/inner.png" \
  "$G/$P-Edge_Cuts.gm1" "$G/$P-In1_Cu.g1" "$G/$P-In2_Cu.g2" "$G/$P-PTH.drl"
gerbv -x png -D 300 -b "#FFFFFF" -f "#000000FF" -f "#C8780060" -f "#101010FF" -f "#D02020C0" -o "$O/silk.png" \
  "$G/$P-Edge_Cuts.gm1" "$G/$P-F_Mask.gts" "$G/$P-F_Silkscreen.gto" "$G/$P-F_Paste.gtp"
