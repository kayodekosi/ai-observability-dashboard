# Copyright (c) 2026 Kayode Okosi. Licensed under the MIT License - see LICENSE.
"""Checks that an answer's sources are real: every [n] must be a passage the model was given, and every figure must be in a
passage cited next to it. Looking only for "[1]" is not enough: "Revenue was 999 billion [42]" has a marker and no source.

Limits, on purpose: this checks markers and figures written in digits. It cannot tell whether the words around them are true."""
import re
from dataclasses import dataclass, field

MARK = re.compile(r"\[(\d{1,3}(?:\s*,\s*\d{1,3})*)\]")
# a figure such as 3,673 or 4.5; not digits that belong to a name (Q1, GPT-4, v2)
FIGURE = re.compile(r"(?<![\w.,])(?<![A-Za-z][-‐‑])\d+(?:,\d{3})*(?:\.\d+)?(?![A-Za-z]*\d)")
LIST_NUMBER = re.compile(r"^\s*\d{1,2}[.)]\s+")
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[^\s\[])")


@dataclass
class Check:
    ok: bool                                        # nothing in the answer contradicts its sources
    cited: bool                                     # it points to at least one real source, and every check passed
    reason: str = ""                                # bad_citation | unsupported_figure
    details: list = field(default_factory=list)


def numbers(text: str) -> set:
    return {float(n.replace(",", "")) for n in FIGURE.findall(text or "")}


def marks(text: str) -> list:
    return [int(n) for group in MARK.findall(text or "") for n in group.split(",")]


def check(answer: str, passages: list) -> Check:
    """passages: the texts given to the model, in the order of their numbers ([1] is passages[0])."""
    used = marks(answer)
    missing = sorted({n for n in used if not 1 <= n <= len(passages)})
    if missing:
        return Check(False, False, "bad_citation", [f"[{n}] does not exist" for n in missing])
    known = [numbers(p) for p in passages]
    wrong = []
    for line in (answer or "").splitlines():
        line = LIST_NUMBER.sub("", line)
        for sentence in SENTENCE.split(line):
            cites = marks(sentence) or marks(line)  # a source at the end of the paragraph covers its sentences
            allowed = set().union(*(known[n - 1] for n in cites)) if cites else set()
            for figure in FIGURE.findall(MARK.sub(" ", sentence)):
                if float(figure.replace(",", "")) not in allowed:
                    wrong.append(f"{figure} is not in " + (", ".join(f"[{n}]" for n in cites) if cites else "any cited source"))
    if wrong:
        return Check(False, False, "unsupported_figure", wrong)
    return Check(True, bool(used))
