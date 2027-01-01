"""Load the cases, run a checker on them, and count. Standard library only."""
from __future__ import annotations

import hashlib
import importlib
import json
import re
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
        """Changes when anything that decides a verdict changes, so an old recorded result is not counted."""
        what = [self.language, self.answer_is, self.source, list(self.material), self.answer, self.token, self.token_is]
        return hashlib.sha256(json.dumps(what, ensure_ascii=False).encode()).hexdigest()[:12]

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
    if raw["answer_is"] == "wrong" and str(raw["token"]) not in str(raw["answer"]):
        out.append(f"{name}: the token of a wrong answer must be written in the answer")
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
    unsure: tuple[str, ...] = ()  # pieces of the answer the checker said it could not check

    @property
    def named(self) -> bool:
        """For a wrong answer: was the changed token among what the checker flagged, or only something else?"""
        want = _plain(self.case.token)
        return any(want in _plain(f) or _plain(f) in want for f in self.flagged if _plain(f))

    @property
    def among_unsure(self) -> bool:
        """For a wrong answer: does a piece the checker could not check hold the changed token, or is it whole words
        of that token? Whole words only, so "a" is never found inside "cat"."""
        return any(within(self.case.token, u) or within(u, self.case.token) for u in self.unsure)

    @property
    def verdict(self) -> str:
        """A flag is a claim and decides the verdict. With nothing flagged, a checker that said it could not check
        something has not passed the answer and has not caught it: the case is not checked."""
        if self.error:
            return "error"
        if self.flagged:
            return "false alarm" if self.case.answer_is == "right" else "ok"
        if self.unsure:
            return NOT_CHECKED
        return "ok" if self.case.answer_is == "right" else "missed"


NOT_CHECKED = "not checked"


def _plain(text: str) -> str:
    return "".join(text.lower().split())


def _spaced(text: str) -> str:
    return " ".join(text.lower().split())


def within(small: str, big: str) -> bool:
    """Is `small` written in `big` as whole words, whatever the capitals and the spacing?"""
    small, big = _spaced(small), _spaced(big)
    if not small:
        return False
    return re.search(r"(?<!\w)" + re.escape(small) + r"(?!\w)", big) is not None


class Contract(ValueError):
    """An adapter said something it may not say. Shown as an error with this name, apart from a checker that crashed."""


def abstains(found, name: str = "unsure") -> bool:
    """A checker can say "not checked" when its adapter has the second function. One without it cannot, which is not
    the same as one that can and never does."""
    return callable(getattr(found, name, None))


def texts(got, what: str) -> tuple[str, ...]:
    if not isinstance(got, list | tuple) or not all(isinstance(x, str) for x in got):
        raise Contract(f"{what} must return a list, each piece as text")
    return tuple(dict.fromkeys(got))


def heard(flagged: tuple[str, ...], unsure: tuple[str, ...], answer: str) -> tuple[str, ...]:
    """What a checker said it could not check, as long as it can be held against the answer.

    Each piece is whole words of the answer, so that it can be compared with the changed token, and a sentence about
    the answer in the checker's own words is never read as a token. A piece may be one token, a sentence or more. A
    checker that returns the whole answer has checked none of it, and the counts show that. A piece that is also
    flagged, or holds a flagged token, or lies inside one, is the adapter saying two things of one piece, and that is
    an error and no verdict."""
    for piece in unsure:
        if not within(piece, answer):
            raise Contract(f"unsure() returned {piece!r}, which is not written in the answer as whole words")
        for flag in flagged:
            if within(flag, piece) or within(piece, flag):
                raise Contract(f"{flag!r} is flagged and {piece!r} is not checked: a piece is one or the other")
    return unsure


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
            got = found.check(case.seen, case.answer)
            if isinstance(got, (str, bytes)) or not hasattr(got, "__iter__"):
                raise TypeError("check() must return a list of the tokens it flags")
            flagged = tuple(dict.fromkeys(str(x) for x in got))
            unsure = heard(flagged, texts(found.unsure(case.seen, case.answer), "unsure()"), case.answer) if abstains(found) else ()
            out.append(Result(case, flagged, "", unsure))
        except Exception as error:  # noqa: BLE001  a crash is never a verdict
            out.append(Result(case, (), f"{type(error).__name__}: {error}"))
    return out


def counts(results: list[Result]) -> dict[str, int]:
    right = [r for r in results if r.case.answer_is == "right"]
    wrong = [r for r in results if r.case.answer_is == "wrong"]
    return {
        "right": len(right), "false_alarms": sum(r.verdict == "false alarm" for r in right),
        "wrong": len(wrong), "missed": sum(r.verdict == "missed" for r in wrong),
        "named": sum(r.verdict == "ok" and r.named for r in wrong), "caught": sum(r.verdict == "ok" for r in wrong),
        "errors": sum(r.verdict == "error" for r in results),
        "right_unchecked": sum(r.verdict == NOT_CHECKED for r in right),
        "wrong_unchecked": sum(r.verdict == NOT_CHECKED for r in wrong),
        "unchecked_named": sum(r.verdict == NOT_CHECKED and r.among_unsure for r in wrong),
    }


def unchecked_cells(c: dict[str, int], can: bool) -> tuple[str, str]:
    """The two counts of cases not checked, for one row. A checker that cannot say it gets words and never a zero."""
    if not can:
        return "cannot say it", "cannot say it"
    inside = f", the changed token among them in {c['unchecked_named']}" if c["wrong_unchecked"] else ""
    return f"{c['right_unchecked']} of {c['right']}", f"{c['wrong_unchecked']} of {c['wrong']}{inside}"


UNCHECKED_LEGEND = ("A checker may say it could not check a piece of an answer. With nothing flagged, that case is not "
                    "checked. It is not passed and it is not caught. A right answer not checked is work sent to a "
                    "person for nothing. If every wrong answer is not checked, no wrong answer was checked. A row that "
                    "says \"cannot say it\" is a checker with no way to abstain here, or a run recorded before there was "
                    "one, and that is not a zero.")


def as_record(module: str) -> dict:
    """One checker's results on every case, in the shape kept under results/."""
    found = checker(module)
    results = run(module)
    record = {"checker": found.NAME, "version": found.VERSION, "home": getattr(found, "HOME", ""),
              "cases": {r.case.id: {"stamp": r.case.stamp, "verdict": r.verdict, "flagged": list(r.flagged),
                                    "error": r.error} for r in results}}
    return with_unsure(record, results) if abstains(found) else record


def with_unsure(record: dict, results: list[Result]) -> dict:
    """A record of a checker that can abstain says so and keeps, for each case, what it could not check. A record of
    one that cannot has the shape it always had."""
    for r in results:
        record["cases"][r.case.id]["unsure"] = list(r.unsure)
    record["abstains"] = True
    return record


def kept_unsure(record: dict, ident: str, kept: dict, answer_is: str) -> tuple[str, ...]:
    """What a kept case says the checker could not check. Only a record that says it can abstain is read for it, and
    such a record is refused whole when a case has lost that line or its verdict no longer follows from the rest."""
    if record.get("abstains") is not True:
        return ()
    unsure = kept.get("unsure")
    if not isinstance(unsure, list) or not all(isinstance(x, str) for x in unsure):
        raise SystemExit(f"{record.get('checker')}, {ident}: the record says the checker can abstain and this case does not say what it could not check")
    follows = ("error" if kept["error"] else ("false alarm" if answer_is == "right" else "ok") if kept["flagged"]
               else NOT_CHECKED if unsure else "ok" if answer_is == "right" else "missed")
    if kept["verdict"] != follows:
        raise SystemExit(f"{record.get('checker')}, {ident}: the verdict kept is {kept['verdict']!r} and what is kept beside it gives {follows!r}")
    return tuple(unsure)


def from_record(record: dict, cases: list[Case] | None = None) -> list[Result]:
    """Recorded results, only for cases that are still what the checker was given."""
    out = []
    for case in cases if cases is not None else load():
        kept = record["cases"].get(case.id)
        if kept and kept["stamp"] == case.stamp:
            out.append(Result(case, tuple(kept["flagged"]), kept["error"], kept_unsure(record, case.id, kept, case.answer_is)))
    return out
