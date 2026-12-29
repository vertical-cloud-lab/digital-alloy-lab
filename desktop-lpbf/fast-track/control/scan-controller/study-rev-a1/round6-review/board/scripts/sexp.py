"""A small S-expression reader for KiCad files (round 6 board review). No KiCad code is used.

parse(text) -> nested lists; atoms are str (quoted strings come back as Q('...') so a reader can tell them apart).
"""
from __future__ import annotations


class Q(str):
    """A quoted string atom."""


def parse(text: str):
    i, n = 0, len(text)
    stack = [[]]
    while i < n:
        c = text[i]
        if c == "(":
            new = []
            stack[-1].append(new)
            stack.append(new)
            i += 1
        elif c == ")":
            stack.pop()
            i += 1
        elif c in " \t\r\n":
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                    buf.append({"n": "\n", "t": "\t"}.get(text[j], text[j]))
                else:
                    buf.append(text[j])
                j += 1
            stack[-1].append(Q("".join(buf)))
            i = j + 1
        else:
            j = i
            while j < n and text[j] not in " \t\r\n()":
                j += 1
            stack[-1].append(text[i:j])
            i = j
    assert len(stack) == 1, "unbalanced parentheses"
    return stack[0][0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def kid(node, name, default=None):
    for c in node:
        if isinstance(c, list) and c and c[0] == name:
            return c
    return default
