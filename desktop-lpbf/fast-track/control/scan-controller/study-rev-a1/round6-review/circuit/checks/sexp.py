"""A small S-expression reader for KiCad files (board, netlist). Written for this review; shares no code with the
repo's own checks. parse(text) returns nested lists of strings."""
from __future__ import annotations


def parse(text: str):
    out, stack, i, n = [], [], 0, len(text)
    cur = out
    while i < n:
        c = text[i]
        if c == "(":
            new = []
            cur.append(new)
            stack.append(cur)
            cur = new
            i += 1
        elif c == ")":
            cur = stack.pop()
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            cur.append("".join(buf))
            i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            cur.append(text[i:j])
            i = j
    return out[0] if len(out) == 1 else out


def find(node, name):
    """direct children of node that are lists starting with name"""
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def first(node, name, default=None):
    f = find(node, name)
    return f[0] if f else default
