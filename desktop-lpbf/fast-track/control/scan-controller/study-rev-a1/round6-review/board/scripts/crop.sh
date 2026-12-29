#!/usr/bin/env bash
# Draw one region of the order Gerbers with gerbv (a viewer that shares no code with KiCad).
#   crop.sh <gerber dir> <out.png> <x0> <y0> <x1> <y1> [dpi] [view]
# Coordinates are board mm (origin top left, y down), as in the board file.
# view: top (default; copper, mask openings, holes, silkscreen as printed), topcu, in1, in2, bottom, silk
# The silkscreen file carries the mask openings as clear-polarity shapes, which gerbv's PNG export draws as if they
# were ink. So: draw the dark part of the silkscreen file alone, draw the mask file alone, and print white only where
# the silkscreen is dark and the mask is closed. That is what JLCPCB prints (it clips silkscreen at mask openings).
set -euo pipefail
G=$1; OUT=$2; X0=$3; Y0=$4; X1=$5; Y1=$6; DPI=${7:-1200}; VIEW=${8:-top}
P=$G/scan-controller
OX=$(python3 -c "print(round($X0/25.4,5))"); OY=$(python3 -c "print(round(-($Y1)/25.4,5))")
W=$(python3 -c "print(round(($X1-$X0)/25.4,5))"); H=$(python3 -c "print(round(($Y1-$Y0)/25.4,5))")
common=(--export=png --dpi=$DPI --origin=${OX}x${OY} --window_inch=${W}x${H} --border=0)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
dark() {  # dark <silk gerber> <out>: the dark-polarity part only (everything before the first %LPC*%)
  awk '/^%LPC\*%/{exit} {print}' "$1" > "$2"; echo "M02*" >> "$2"
}
over() {  # over <base.png> <silk.png> <maskopen.png> <out.png>: white where the silkscreen prints
python3 - "$1" "$2" "$3" "$4" <<'PY'
import sys
from PIL import Image, ImageChops
base = Image.open(sys.argv[1]).convert("RGB")
silk = Image.open(sys.argv[2]).convert("L").resize(base.size).point(lambda v: 255 if v > 128 else 0)
opening = Image.open(sys.argv[3]).convert("L").resize(base.size).point(lambda v: 0 if v > 128 else 255)
base.paste((255, 255, 255), mask=ImageChops.multiply(silk, opening))
base.save(sys.argv[4])
PY
}
case $VIEW in
  top)    gerbv "${common[@]}" --background=#103010 --foreground=#000000ff $P-PTH.drl --foreground=#000000ff $P-NPTH.drl --foreground=#d8b040ff $P-F_Mask.gts --foreground=#2e7a2eff $P-F_Cu.gtl --foreground=#ffff00ff $P-Edge_Cuts.gm1 -o "$T/base.png" 2>/dev/null
          dark $P-F_Silkscreen.gto "$T/silk.gbr"
          gerbv "${common[@]}" --background=#000000 --foreground=#ffffffff "$T/silk.gbr" -o "$T/silk.png" 2>/dev/null
          gerbv "${common[@]}" --background=#000000 --foreground=#ffffffff $P-F_Mask.gts -o "$T/open.png" 2>/dev/null
          over "$T/base.png" "$T/silk.png" "$T/open.png" "$OUT" ;;
  silk)   gerbv "${common[@]}" --background=#104010 --foreground=#000000ff $P-PTH.drl --foreground=#000000ff $P-NPTH.drl --foreground=#d8b040ff $P-F_Mask.gts --foreground=#ffff00ff $P-Edge_Cuts.gm1 -o "$T/base.png" 2>/dev/null
          dark $P-F_Silkscreen.gto "$T/silk.gbr"
          gerbv "${common[@]}" --background=#000000 --foreground=#ffffffff "$T/silk.gbr" -o "$T/silk.png" 2>/dev/null
          gerbv "${common[@]}" --background=#000000 --foreground=#ffffffff $P-F_Mask.gts -o "$T/open.png" 2>/dev/null
          over "$T/base.png" "$T/silk.png" "$T/open.png" "$OUT" ;;
  topcu)  gerbv "${common[@]}" --background=#000000 --foreground=#000000ff $P-PTH.drl --foreground=#ffffff60 $P-F_Paste.gtp --foreground=#c04040ff $P-F_Cu.gtl --foreground=#ffff00ff $P-Edge_Cuts.gm1 -o "$OUT" 2>/dev/null ;;
  in1)    gerbv "${common[@]}" --background=#000000 --foreground=#000000ff $P-PTH.drl --foreground=#40a0c0ff $P-In1_Cu.g1 --foreground=#ffff00ff $P-Edge_Cuts.gm1 -o "$OUT" 2>/dev/null ;;
  in2)    gerbv "${common[@]}" --background=#000000 --foreground=#000000ff $P-PTH.drl --foreground=#c0a040ff $P-In2_Cu.g2 --foreground=#ffff00ff $P-Edge_Cuts.gm1 -o "$OUT" 2>/dev/null ;;
  bottom) gerbv "${common[@]}" --background=#000000 --foreground=#000000ff $P-PTH.drl --foreground=#d8b040ff $P-B_Mask.gbs --foreground=#4060c0ff $P-B_Cu.gbl --foreground=#ffff00ff $P-Edge_Cuts.gm1 -o "$T/base.png" 2>/dev/null
          dark $P-B_Silkscreen.gbo "$T/silk.gbr"
          gerbv "${common[@]}" --background=#000000 --foreground=#ffffffff "$T/silk.gbr" -o "$T/silk.png" 2>/dev/null
          gerbv "${common[@]}" --background=#000000 --foreground=#ffffffff $P-B_Mask.gbs -o "$T/open.png" 2>/dev/null
          over "$T/base.png" "$T/silk.png" "$T/open.png" "$OUT" ;;
esac
