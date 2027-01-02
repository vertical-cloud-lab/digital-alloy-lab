"""Check that the reviewed modules at a commit (8278b836 by default) are the code the ORC checks
ran, apart from docstrings, comments and unused names.

The pKGFN and saved-state checks ran commit 78eb65d2 and the last EIFN runs ran 814eb801. Later
commits changed docstrings and comments, and removed ``lpbf_problem.GROUPS`` and
``LPBFNetwork.group_costs``, which nothing read. This compares each module's syntax tree, with
docstrings and those two names dropped, between the commit that ran and the one given. Run from
the repository root: ``python benchmarks/partial_kgfn/orc/refactor_check/same_code.py [REV]``.

After 8278b836, ``pkgfn_lpbf.py`` was shortened (``refactor_check2/`` shows it computes the same
numbers), and the fixes of PR 468 changed ``eifn_lpbf.py`` and ``pkgfn_lpbf.py``.
"""

import ast
import subprocess
import sys

RAN = {"saas_network.py": "78eb65d2", "pkgfn_lpbf.py": "78eb65d2", "lpbf_problem.py": "78eb65d2",
       "eifn_lpbf.py": "814eb801"}
UNUSED = {"GROUPS", "group_costs"}  # removed from lpbf_problem.py in 69cc0248


class DropUnused(ast.NodeTransformer):
    def visit_Assign(self, node):
        t = node.targets[0]
        name = t.id if isinstance(t, ast.Name) else getattr(t, "attr", None)
        return None if name in UNUSED else node


def code_of(rev, path):
    src = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
    tree = DropUnused().visit(ast.parse(src))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            value = getattr(first, "value", None)
            if isinstance(first, ast.Expr) and isinstance(value, ast.Constant) and isinstance(value.value, str):
                node.body = node.body[1:] or [ast.Pass()]
    return ast.dump(tree)


if __name__ == "__main__":
    at = sys.argv[1] if len(sys.argv) > 1 else "8278b836"
    for name, rev in RAN.items():
        path = f"benchmarks/partial_kgfn/{name}"
        print(f"{name}: same code at {at} as at {rev}: {code_of(rev, path) == code_of(at, path)}")
