"""numaudit (github.com/tsurutanmen/numaudit, MIT), run with its defaults. Pinned in adapters/requirements/numaudit.txt.

It is a command line tool that looks for every number of a document in data files. Here the
answer is the document and the source is one text file. It checks numbers only, by design.
Exit 0 means every number has a source, 1 means some do not. Anything else is an error.
"""
import json
import subprocess
import tempfile
from pathlib import Path

NAME = "numaudit"
VERSION = "numaudit 0.1.0, defaults"
HOME = "https://github.com/tsurutanmen/numaudit"


def _strings(found, out: list[str]) -> None:
    """The unsourced numbers, wherever the JSON keeps them. Its shape is not documented."""
    if isinstance(found, dict):
        status = str(found.get("status", found.get("verdict", ""))).lower()
        for key in ("text", "raw", "number", "value", "token"):
            if key in found and "unsourced" in status:
                out.append(str(found[key]))
                break
        for value in found.values():
            _strings(value, out)
    elif isinstance(found, list):
        for value in found:
            _strings(value, out)


def check(source: str, answer: str) -> list[str]:
    with tempfile.TemporaryDirectory() as folder:
        doc, data = Path(folder) / "answer.md", Path(folder) / "source.txt"
        doc.write_text(answer, encoding="utf-8")
        data.write_text(source, encoding="utf-8")
        done = subprocess.run(["numaudit", str(doc), "--data", str(data), "--json"],
                              capture_output=True, text=True, timeout=60, check=False)
    if done.returncode == 0:
        return []
    if done.returncode != 1:
        raise RuntimeError(f"numaudit exit {done.returncode}: {done.stderr.strip()[:200]}")
    flagged: list[str] = []
    try:
        _strings(json.loads(done.stdout), flagged)
    except ValueError:
        pass
    return flagged or ["a number it could not source (its report was not readable)"]
