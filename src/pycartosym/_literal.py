"""Text literals of CartoSym-CSS and CQL2-Text: adjacent literals are one."""

from __future__ import annotations

import re

__all__ = ["join_adjacent_literals"]

# One single-quoted literal: `''` and `\'` stand for a quote inside it.
_PART = r"'(?:[^'\\]|''|\\.)*'"
_LITERALS = re.compile(rf"({_PART})(?:\s+({_PART}))*", re.DOTALL)
_ONE = re.compile(_PART, re.DOTALL)


def join_adjacent_literals(raw: str, unescape: bool = True) -> str | None:
    r"""The text of ``'a' 'b'``: the parts joined with nothing added (``ab``).

    Returns ``None`` when *raw* is not one or more single-quoted literals.
    With *unescape* the escaped quotes (``''``, ``\'``) become quotes.
    """
    if _LITERALS.fullmatch(raw) is None:
        return None
    texts = []
    for part in _ONE.findall(raw):
        inner = part[1:-1]
        if unescape:
            inner = inner.replace("''", "'").replace("\\'", "'")
        texts.append(inner)
    return "".join(texts)
