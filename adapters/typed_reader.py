"""The author's own reader, as it stands in github.com/ferdinandozcc/Agents (evals/tokens.py).

It is an entry like any other. What it gets wrong is in the results table.
"""
from adapters import _typed_reader_source as reader

NAME = "typed reader (the author's own)"
VERSION = "Agents main, 27 Dec 2026"


def check(source: str, answer: str) -> list[str]:
    return list(reader.invented(answer, source)) + list(reader.invented_dates(answer, source))
