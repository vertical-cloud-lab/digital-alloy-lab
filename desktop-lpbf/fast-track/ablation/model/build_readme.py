"""Fill the README's generated sections (issue 558) from results/tables.md and data/ (when the archive is in).

    python3 build_readme.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
md = (ROOT / 'results' / 'tables.md').read_text()


def section(title):
    m = re.search(r'^### ' + re.escape(title) + r'\n(.*?)(?=^### |\Z)', md, re.S | re.M)
    return m.group(1).strip() if m else ''


fill = {
    'tables:ablation': section('Ablation table'),
    'tables:lean': section('Lean FT-1 against FT-1 as drawn') + '\n\n**Its metrics** (system model, median and 90th '
                   'percentile over the labels\' uncertainty):\n\n' + section("The lean FT-1's metrics"),
}
dt = ROOT / 'data' / 'data_table.md'
if dt.exists():
    fill['data:table'] = dt.read_text().strip()
p = ROOT / 'README.md'
s = p.read_text()
for k, v in fill.items():
    s = re.sub(r'(<!-- ' + re.escape(k) + r' -->\n).*?(<!-- /' + re.escape(k) + r' -->)',
               lambda m: m.group(1) + v + '\n' + m.group(2), s, flags=re.S)
p.write_text(s)
print('filled:', ', '.join(fill))
