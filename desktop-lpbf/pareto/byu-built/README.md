# Desktop LPBF built mostly at BYU: what fits in $35,000 of purchases

Work in progress for [issue 435](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/435). This folder
will hold:

- `inventory.csv`: equipment the lab already owns or has ordered (counted at $0 when owned), with a source link
  for each;
- `make_buy.csv`: each made piece and each bought line that could be made, with the call (make at BYU, buy, or
  outsource), the hours and the material;
- `bom/`: the bills of the three designs (the best under $35,000, the cheapest safe design that still prints E8
  bars, and the knee under $35,000);
- the front's plot with the $35,000 line.

Purchases only: parts, material, outsourced work, shop charges, argon and powder for commissioning, tax if BYU
pays it, and shipping. Labor is in hours and weeks, not dollars. The safety gate (`../safety/gate.py`) is used
as it is.
