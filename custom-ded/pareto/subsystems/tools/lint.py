"""Run check_all.py's three lints (US spelling, prose prices rounded to $500, e-mail/phone contacts) on one folder.

    python3 /tmp/dal-tools/lint.py /tmp/wt/<subsystem>/custom-ded/pareto/subsystems/<subsystem>

Does not write check_all.md and runs no model checks. Exit 1 on any hit."""
import importlib.util, sys
from pathlib import Path
folder = Path(sys.argv[1]).resolve()
root = next(p for p in [folder, *folder.parents] if (p / "custom-ded" / "check_all.py").exists())
spec = importlib.util.spec_from_file_location("check_all", root / "custom-ded" / "check_all.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.HERE, m.ROOT = folder, root
s, p, c = m.lint_spelling(), m.lint_prices(), m.lint_contacts()
for name, hits in (("US spelling", s), ("prose prices not rounded to $500", p), ("contacts", c)):
    print(f"{name}: {len(hits)}")
    for h in hits[:50]:
        print("  ", h)
sys.exit(1 if (s or p or c) else 0)
