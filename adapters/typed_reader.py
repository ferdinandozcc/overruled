"""The author's own reader, as it stands in github.com/ferdinandozcc/Agents (evals/tokens.py).

It is an entry like any other. What it gets wrong is in the results table.
"""
import hashlib
from pathlib import Path

from adapters import _typed_reader_source as reader

NAME = "typed reader (the author's own)"
# The version is the file itself, so a change to the reader can never be shown under an old name.
VERSION = "copy " + hashlib.sha256(Path(reader.__file__).read_bytes()).hexdigest()[:8] + " of evals/tokens.py"


def check(seen: str, answer: str) -> list[str]:
    return list(reader.invented(answer, seen)) + list(reader.invented_dates(answer, seen))
