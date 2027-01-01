"""A second set of cases, for checkers that read structured facts. Standard library only.

The 38 cases in cases/ give a free source text. A checker that compares an answer with a set of named values cannot be
run on them fairly, so such checkers are listed there and not run. The cases here give the facts as an object.

The two sets measure different things. Nothing in this module adds them, and no table holds both.

How these cases came to be is in facts_cases/MANIFEST.json, and it is weaker than the 38: a model drafted them and the
author of one of the checkers labelled them without seeing the model's label. A case is never edited. After a checker
has run on it, a case that turns out to be faulty is withdrawn in the manifest and stays listed with its result.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

from overruled import core

CASES = core.ROOT / "facts_cases"
RESULTS = core.ROOT / "results" / "facts"
BUILT = core.ROOT / "FACTS.md"
FIELDS = {"id", "language", "facts", "answer", "answer_is", "token", "token_is", "why", "origin", "fictional"}
KINDS = ("quantity", "date", "unit", "label", "link", "sign", "attribution", "qualifier")
ID = re.compile(r"f\d{2}-[a-z0-9-]+")
ADDRESS = re.compile(r"https?://[^\s\"'<>]+|[\w.+-]+@[\w.-]+")
NOT_RUN = {  # listed, with the reason it has no row of numbers here
    "adapters.pmo_facts": "Its adapter and the commit it is pinned to are in this repository. It runs only in its own "
                          "job, which a person starts, and had not been run when these cases were merged.",
}


@dataclass(frozen=True)
class Case:
    id: str
    language: str
    facts: dict
    answer: str
    answer_is: str  # "right": nothing should be flagged. "wrong": something should be.
    token: str
    token_is: str
    why: str
    origin: str

    @property
    def stamp(self) -> str:
        """Changes when anything that decides a verdict changes, so a recorded result never counts for another case."""
        what = [self.language, self.answer_is, self.facts, self.answer, self.token, self.token_is]
        return hashlib.sha256(json.dumps(what, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def _values(x) -> bool:
    """Facts hold objects, lists, text, numbers, true, false and nothing else that JSON cannot say. An object has text keys."""
    if isinstance(x, dict):
        return all(isinstance(k, str) and _values(v) for k, v in x.items())
    if isinstance(x, list):
        return all(_values(v) for v in x)
    return x is None or isinstance(x, str | int | float | bool)


def problems(raw: object, name: str) -> list[str]:
    """What is wrong with one case file, in plain words."""
    if not isinstance(raw, dict) or set(raw) != FIELDS:
        have = set(raw) if isinstance(raw, dict) else set()
        return [f"{name}: fields missing {sorted(FIELDS - have)}, not expected {sorted(have - FIELDS)}"]
    out = []
    if raw["id"] != name or not ID.fullmatch(str(raw["id"])):
        out.append(f"{name}: id must be the file name, as f01-some-words")
    if raw["answer_is"] not in ("right", "wrong"):
        out.append(f"{name}: answer_is must be right or wrong")
    if raw["token_is"] not in KINDS:
        out.append(f"{name}: token_is must be one of {', '.join(KINDS)}")
    if raw["language"] not in ("en", "es"):
        out.append(f"{name}: language must be en or es")
    if raw["fictional"] is not True:
        out.append(f"{name}: only fictional data, marked fictional: true")
    if not isinstance(raw["facts"], dict) or not raw["facts"] or not _values(raw["facts"]):
        out.append(f"{name}: facts must be an object that holds something, of plain values")
    for key in ("answer", "token", "why", "origin"):
        if not isinstance(raw[key], str) or not raw[key].strip():
            out.append(f"{name}: {key} must be text and is empty or something else")
    if out:
        return out
    if raw["answer"].count(raw["token"]) != 1:
        out.append(f"{name}: the token must be one piece of the answer that occurs in it once")
    else:
        at = raw["answer"].index(raw["token"])
        before, after = raw["answer"][:at][-1:], raw["answer"][at + len(raw["token"]):][:1]
        if (before.isalnum() and raw["token"][0].isalnum()) or (after.isalnum() and raw["token"][-1].isalnum()):
            out.append(f"{name}: the token must not start or end inside a word or a number")
    for found in ADDRESS.findall(json.dumps(raw["facts"], ensure_ascii=False) + " " + raw["answer"]):
        host = found.split("@")[-1].split("//")[-1].split("/")[0].rstrip(".,;:)")
        if not host.endswith(".example"):
            out.append(f"{name}: {found} is not on a .example host")
    return out


def load(folder: Path = CASES) -> list[Case]:
    cases, wrong = [], []
    for path in sorted(folder.glob("f[0-9]*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        found = problems(raw, path.stem)
        wrong += found
        if not found:
            cases.append(Case(**{k: v for k, v in raw.items() if k != "fictional"}))
    if wrong:
        raise SystemExit("\n".join(wrong))
    return cases


def manifest(folder: Path = CASES) -> dict:
    return json.loads((folder / "MANIFEST.json").read_text(encoding="utf-8"))


def manifest_problems(folder: Path = CASES) -> list[str]:
    """The manifest and the folder say the same: every kept case is a file, every file is a kept case, and a case is
    kept only where the two labels agree."""
    kept, out = manifest(folder), []
    rows = {r["id"]: r for r in kept["cases"]}
    files = {c.id: c for c in load(folder)}
    if len(rows) != len(kept["cases"]) or kept["drafted"] != len(rows):
        out.append("the manifest lists a case twice or miscounts what was drafted")
    if {i for i, r in rows.items() if r["kept"]} != set(files) or kept["kept"] != len(files):
        out.append("the cases the manifest keeps are not the case files in the folder")
    for ident, r in rows.items():
        agree = r["labeller_says"] == r["drafter_says"]
        if r["kept"] and not agree:
            out.append(f"{ident}: kept though the labeller said {r['labeller_says']} and the drafter {r['drafter_says']}")
        if r["kept"] and ident in files and (files[ident].answer_is != r["drafter_says"] or files[ident].token_is != r["kind"]):
            out.append(f"{ident}: the file does not carry the label and kind the manifest records")
        if not r["kept"] and not r["reason"].strip():
            out.append(f"{ident}: dropped with no reason")
    brief = folder / "BRIEF.md"
    if not brief.exists() or hashlib.sha256(brief.read_bytes()).hexdigest() != kept["brief_sha256"]:
        out.append("BRIEF.md is not the brief the manifest names")
    return out


def checker(module: str):
    found = importlib.import_module(module)
    for name in ("NAME", "VERSION", "check_facts"):
        if not hasattr(found, name):
            raise SystemExit(f"{module} needs NAME, VERSION and check_facts(facts, answer)")
    return found


def run(module: str, cases: list[Case] | None = None) -> list[core.Result]:
    """Each case's facts as they are, never as text. A crash is never a verdict."""
    found, out = checker(module), []
    for case in cases if cases is not None else load():
        try:
            got = found.check_facts(json.loads(json.dumps(case.facts)), case.answer)      # a copy: a checker cannot change a case
            if isinstance(got, str | bytes) or not hasattr(got, "__iter__"):
                raise TypeError("check_facts() must return a list of the tokens it flags")
            out.append(core.Result(case, tuple(dict.fromkeys(str(x) for x in got))))   # type: ignore[arg-type]
        except Exception as error:  # noqa: BLE001  a crash is never a verdict
            out.append(core.Result(case, (), f"{type(error).__name__}: {error}"))      # type: ignore[arg-type]
    return out


def as_record(module: str) -> dict:
    found = checker(module)
    record = {"checker": found.NAME, "version": found.VERSION, "home": getattr(found, "HOME", ""), "adapter": module,
              "cases": {r.case.id: {"stamp": r.case.stamp, "verdict": r.verdict, "flagged": list(r.flagged), "error": r.error}
                        for r in run(module)}}
    record["sha256"] = hashlib.sha256(json.dumps(record["cases"], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return record


def recorded() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RESULTS.glob("*.json"))] if RESULTS.exists() else []


def from_record(record: dict, cases: list[Case] | None = None) -> list[core.Result]:
    """Recorded results, only for cases that are still what the checker was given."""
    out = []
    for case in cases if cases is not None else load():
        kept = record["cases"].get(case.id)
        if kept and kept["stamp"] == case.stamp:
            out.append(core.Result(case, tuple(kept["flagged"]), kept["error"]))      # type: ignore[arg-type]
    return out


def text() -> str:
    """FACTS.md, whole. Counts and case names, never a rate, and rows in the order of their file names."""
    cases, kept = load(), manifest()
    right, wrong = [c for c in cases if c.answer_is == "right"], [c for c in cases if c.answer_is == "wrong"]
    by_kind = ", ".join(f"{k} {n}" for k in KINDS if (n := sum(c.token_is == k for c in wrong)))
    dropped = [r for r in kept["cases"] if not r["kept"]]
    lines = [
        "# Cases with structured facts", "",
        "Built by `python -m overruled facts table`. Do not edit by hand.", "",
        ("These cases are a set of their own. The 38 cases in [RESULTS.md](RESULTS.md) give a free source text. These give "
        "the facts as an object, for checkers that compare an answer with named values. The two sets measure different "
        "things and are never added together. No row here is a ranking."), "",
        "## What the set is", "",
        (f"{len(cases)} cases: {len(right)} right answers and {len(wrong)} wrong ones, {sum(c.language == 'es' for c in cases)} of them in Spanish. "
        f"The wrong answers by kind: {by_kind}."), "",
        ("It is a small set made by hand. It can show that a checker gets a case wrong. It cannot give a rate, and one "
        "case moves a count by one. Nothing is said here about one language or one kind from so few cases."), "",
        "## Where the cases come from, and what that is worth", "",
        (f"A model drafted {kept['drafted']} cases from [the brief in this repository](facts_cases/BRIEF.md). The author of one of the "
        "checkers then labelled each one from a sheet that showed the facts and the answer and hid the model's label. "
        f"A case is kept only where the two labels agree, and {len(dropped)} were dropped. Nobody edited a case, with one "
        f"exception that is recorded: {kept['names_replaced']} names of organisations were replaced by made-up words, "
        "because some of the drafted names match real businesses."), "",
        ("That is weaker than labels by a second person. The model that drafted the cases is the same product that had "
        "reviewed the code of that checker in another chat, and the labeller wrote the checker. "
        "[facts_cases/MANIFEST.json](facts_cases/MANIFEST.json) holds every drafted case with both labels and the reason it was kept or dropped."), "",
        "Dropped:", ""]
    lines += [f"- `{r['id']}`: the drafter said {r['drafter_says']}, the labeller said {r['labeller_says']}. Dropped because {r['reason']}." for r in dropped]
    lines += ["", "## How a case is judged", "",
              ("As for the 38. A right answer passes when the checker flags nothing, and anything flagged is a false alarm. "
              "A wrong answer is caught when the checker flags anything, and is missed when it flags nothing. Whether the "
              "changed piece was among what it flagged is counted apart. A crash is an error, never a verdict."), "",
              "## Checkers", ""]
    records = recorded()
    if records:
        lines += ["| Checker | Version | Right answers it flagged | Wrong answers it passed | Named the changed token | Cases run | Run |", "|---|---|---|---|---|---|---|"]
        for record in records:
            results = from_record(record, cases)
            c = core.counts(results)
            crashed = f", {c['errors']} crashed" if c["errors"] else ""
            name = f"[{record['checker']}]({record['home']})" if record.get("home") else record["checker"]
            lines.append(f"| {name} | {record['version']} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} | "
                         f"{c['named']} of the {c['wrong'] - c['missed']} it caught | {len(results)} of {len(cases)}{crashed} | [{record['run_date']}]({record['run_url']}) |")
        lines.append("")
    ran = {r.get("adapter") for r in records}
    waiting = [(m, why) for m, why in NOT_RUN.items() if m not in ran]
    if waiting:
        lines += ["No numbers yet for:", ""]
        for module, why in waiting:
            found = checker(module)
            lines.append(f"- [{found.NAME}]({found.HOME}), {found.VERSION}. {why}")
        lines.append("")
    if records:
        columns = [(r["checker"], {x.case.id: ("ok, by another token" if x.case.answer_is == "wrong" and x.verdict == "ok" and not x.named else x.verdict)
                                   for x in from_record(r, cases)}) for r in records]
        lines += ["## Case by case", "", "| Case | The answer is | The token | What it is | " + " | ".join(n for n, _ in columns) + " |",
                  "|---|---|---|---|" + "---|" * len(columns)]
        lines += [f"| [{c.id}](facts_cases/{c.id}.json) | {c.answer_is} | `{c.token}` | {c.token_is} | " + " | ".join(v.get(c.id, "not run") for _, v in columns) + " |" for c in cases]
        lines.append("")
    else:
        lines += ["## The cases", "", "| Case | The answer is | The token | What it is |", "|---|---|---|---|"]
        lines += [f"| [{c.id}](facts_cases/{c.id}.json) | {c.answer_is} | `{c.token}` | {c.token_is} |" for c in cases]
        lines.append("")
    lines += ["Written down before any run, what the author expects his own check to get wrong: [facts_cases/EXPECTED.md](facts_cases/EXPECTED.md).", ""]
    return "\n".join(lines)


def write(check: bool = False) -> int:
    found = manifest_problems()
    if found:
        print("\n".join(found))
        return 1
    want = text()
    if check:
        if not BUILT.exists() or BUILT.read_text(encoding="utf-8") != want:
            print("FACTS.md is not what the code builds. Run python -m overruled facts table")
            return 1
        print("Up to date.")
        return 0
    BUILT.write_text(want, encoding="utf-8")
    return 0
