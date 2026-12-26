#!/bin/bash
OUT=$1; X0=$2; Y0=$3; W=$4; H=$5; D=${6:-/tmp/advA/gbr/r6}
OX=$(python3 -c "print(round($X0/25.4,4))"); OY=$(python3 -c "print(round(-($Y0+$H)/25.4,4))")
WI=$(python3 -c "print(round($W/25.4,4))"); HI=$(python3 -c "print(round($H/25.4,4))")
gerbv -x png -o "$OUT" -D 800 --origin="${OX}x${OY}" --window_inch="${WI}x${HI}" -b "#000000" \
  -f "#ffffffff" -f "#4040ff90" -f "#00ff0050" -f "#c87533ff" \
  $D/scan-controller-F_Silkscreen.gto $D/scan-controller-F_Paste.gtp $D/scan-controller-F_Mask.gts $D/scan-controller-F_Cu.gtl
