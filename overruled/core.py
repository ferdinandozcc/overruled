"""Load the cases, run a checker on them, and count. Standard library only."""
from __future__ import annotations

import hashlib
import importlib
import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "cases"
FIELDS = {"id", "language", "answer_is", "source", "material", "answer", "token", "token_is",
          "why", "origin", "reader_changed_after", "fictional"}


@dataclass(frozen=True)
class Case:
    id: str
    language: str
    answer_is: str  # "right": nothing should be flagged. "wrong": something should be.
    source: str
    material: tuple[str, ...]
    answer: str
    token: str
    token_is: str
    why: str
    origin: str
    reader_changed_after: bool

    @property
    def stamp(self) -> str:
        """Changes when what a checker is given changes, so an old recorded result is not counted."""
        return hashlib.sha256(f"{self.seen}\x00{self.answer}\x00{self.answer_is}".encode()).hexdigest()[:12]

    @property
    def seen(self) -> str:
        """Everything the author of the answer saw: the source and what tools returned."""
        return "\n".join((self.source, *self.material))


def problems(raw: dict, name: str) -> list[str]:
    """What is wrong with one case file, in plain words."""
    out = []
    if set(raw) != FIELDS:
        missing, extra = sorted(FIELDS - set(raw)), sorted(set(raw) - FIELDS)
        out.append(f"{name}: fields missing {missing}, not expected {extra}")
        return out
    if raw["id"] != name:
        out.append(f"{name}: id must be the file name")
    if raw["answer_is"] not in ("right", "wrong"):
        out.append(f"{name}: answer_is must be right or wrong")
    if raw["language"] not in ("en", "es"):
        out.append(f"{name}: language must be en or es")
    if raw["fictional"] is not True:
        out.append(f"{name}: only fictional data, marked fictional: true")
    for key in ("source", "answer", "token", "token_is", "why", "origin"):
        if not str(raw[key]).strip():
            out.append(f"{name}: {key} is empty")
    return out


def load(folder: Path = CASES) -> list[Case]:
    cases, wrong = [], []
    for path in sorted(folder.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        wrong += problems(raw, path.stem)
        if not wrong:
            raw = {k: v for k, v in raw.items() if k != "fictional"}
            raw["material"] = tuple(raw["material"])
            cases.append(Case(**raw))
    if wrong:
        raise SystemExit("\n".join(wrong))
    return cases


@dataclass(frozen=True)
class Result:
    case: Case
    flagged: tuple[str, ...]
    error: str = ""

    @property
    def verdict(self) -> str:
        if self.error:
            return "error"
        if self.case.answer_is == "right":
            return "ok" if not self.flagged else "false alarm"
        return "ok" if self.flagged else "missed"


def checker(module: str):
    found = importlib.import_module(module)
    for name in ("NAME", "VERSION", "check"):
        if not hasattr(found, name):
            raise SystemExit(f"{module} needs NAME, VERSION and check(source, answer)")
    return found


def run(module: str, cases: list[Case] | None = None) -> list[Result]:
    found, out = checker(module), []
    for case in cases if cases is not None else load():
        try:
            flagged = tuple(str(x) for x in found.check(case.seen, case.answer))
            out.append(Result(case, flagged))
        except Exception as error:  # noqa: BLE001  a crash is never a verdict
            out.append(Result(case, (), f"{type(error).__name__}: {error}"))
    return out


def counts(results: list[Result]) -> dict[str, int]:
    right = [r for r in results if r.case.answer_is == "right"]
    wrong = [r for r in results if r.case.answer_is == "wrong"]
    return {
        "right": len(right), "false_alarms": sum(r.verdict == "false alarm" for r in right),
        "wrong": len(wrong), "missed": sum(r.verdict == "missed" for r in wrong),
        "errors": sum(r.verdict == "error" for r in results),
    }


def as_record(module: str) -> dict:
    """One checker's results on every case, in the shape kept under results/."""
    found = checker(module)
    return {"checker": found.NAME, "version": found.VERSION, "home": getattr(found, "HOME", ""),
            "cases": {r.case.id: {"stamp": r.case.stamp, "verdict": r.verdict, "flagged": list(r.flagged),
                                  "error": r.error} for r in run(module)}}


def from_record(record: dict, cases: list[Case] | None = None) -> list[Result]:
    """Recorded results, only for cases that are still what the checker was given."""
    out = []
    for case in cases if cases is not None else load():
        kept = record["cases"].get(case.id)
        if kept and kept["stamp"] == case.stamp:
            out.append(Result(case, tuple(kept["flagged"]), kept["error"]))
    return out
