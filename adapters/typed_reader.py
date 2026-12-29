"""The author's own reader, as it stands in github.com/ferdinandozcc/Agents (evals/tokens.py).

It is an entry like any other. What it gets wrong is in the results table. The copy beside this file is taken from one
named commit of Agents by `tools/sync_reader.py`, which also fails when the copy is no longer that file.
"""
import json
from pathlib import Path

from adapters import _typed_reader_source as reader

SOURCE = json.loads(Path(__file__).with_name("typed_reader.source.json").read_text(encoding="utf-8"))
NAME = "typed reader (the author's own)"
# The version is the commit of Agents the file was taken at, so a change to the reader is never shown under an old name.
VERSION = f"{SOURCE['path']} of Agents at {SOURCE['commit'][:7]}"


def check(seen: str, answer: str) -> list[str]:
    return list(reader.invented(answer, seen)) + list(reader.invented_dates(answer, seen))
