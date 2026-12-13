"""ECB reference rates for the Tianhong study, read from ../reads/ecb-eurofxref-2026-12-11.xml (the file commercial.py
cites). The ECB publishes EUR-based rates on TARGET business days; Dec 11 (a Friday) is the latest before this study's
reads on Sunday, Dec 13. USD per CNY is the cross rate (USD per EUR) / (CNY per EUR)."""
import pathlib
import re

ECB_FILE = pathlib.Path(__file__).resolve().parent.parent / "reads" / "ecb-eurofxref-2026-12-11.xml"


def _rates():
    xml = ECB_FILE.read_text()
    date = re.search(r"time='([0-9-]+)'", xml).group(1)
    rate = {m.group(1): float(m.group(2)) for m in re.finditer(r"currency='([A-Z]{3})' rate='([0-9.]+)'", xml)}
    return date, rate


ECB_DATE, _R = _rates()
USD_PER_EUR = _R["USD"]
CNY_PER_EUR = _R["CNY"]
CNY_PER_USD = CNY_PER_EUR / USD_PER_EUR


def cny_to_usd(cny):
    return cny / CNY_PER_USD


if __name__ == "__main__":
    print(f"ECB {ECB_DATE}: {USD_PER_EUR} USD and {CNY_PER_EUR} CNY per EUR, so {CNY_PER_USD:.4f} CNY per USD "
          f"(1 CNY = {1 / CNY_PER_USD:.5f} USD)")
