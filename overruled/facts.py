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
PIN = core.ROOT / "adapters" / "pins" / "pmo_facts.json"
NOT_RUN = {  # listed, with the reason it has no row of numbers here
    "adapters.pmo_facts": "Its adapter and the commit it is pinned to are in this repository. It runs only in its own "
                          "job, which a person starts, and it had not been run when this page was built.",
}
AGREE = ("the label alone: a right answer has no wrong piece", "the same piece", "the same piece in other capitals",
         "a piece inside the drafter's token", "a slip of the keyboard, which the labeller confirmed after the comparison")
HEX = re.compile(r"[0-9a-f]{64}")
RECORD = {"checker", "version", "home", "adapter", "pinned_commit", "cases", "sha256", "run_url", "run_date", "commit"}
CASE = {"stamp", "verdict", "flagged", "error"}       # one case in a record. A checker that can abstain adds "unsure"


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
        piece, token, how = r.get("labeller_piece", "").casefold(), r.get("drafter_token", "").casefold(), r.get("agreement")
        if r["kept"] and how not in AGREE:
            out.append(f"{ident}: kept with no word on how the two labels agree")
        elif r["kept"] and r["drafter_says"] == "wrong" and not (
                (how == AGREE[1] and r["labeller_piece"] == r["drafter_token"]) or (how == AGREE[2] and piece == token and r["labeller_piece"] != r["drafter_token"])
                or (how == AGREE[3] and piece and piece in token and piece != token) or how == AGREE[4]):
            out.append(f"{ident}: the labeller's piece does not agree with the drafter's token the way the manifest says")
        elif r["kept"] and (r["drafter_says"] == "right") != (how == AGREE[0]):
            out.append(f"{ident}: a right answer agrees by its label alone, and a wrong one never does")
        if r["kept"] and ident in files and files[ident].token != r.get("drafter_token"):
            out.append(f"{ident}: the file does not carry the token the manifest records")
        if r["kept"] and ident in files and (files[ident].answer_is != r["drafter_says"] or files[ident].token_is != r["kind"]):
            out.append(f"{ident}: the file does not carry the label and kind the manifest records")
        if not r["kept"] and not r["reason"].strip():
            out.append(f"{ident}: dropped with no reason")
    if sum(r.get("agreement") == AGREE[4] for r in rows.values()) > 1:
        out.append("more than one piece is excused as a slip of the keyboard, and one was")
    for name, key in (("BRIEF.md", "brief_sha256"), ("EXPECTED.md", "expected_sha256")):
        path = folder / name
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != kept.get(key):
            out.append(f"{name} is not the file the manifest names")
    if kept.get("names_replaced") != len(kept.get("new_names", [])) or not HEX.fullmatch(str(kept.get("return_sha256"))):
        out.append("the manifest miscounts the names replaced or does not carry the hash of the drafter's return")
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
            if not isinstance(got, list | tuple) or not all(isinstance(x, str) for x in got):
                raise TypeError("check_facts() must return a list of the tokens it flags, each as text")
            flagged = tuple(dict.fromkeys(str(x) for x in got))
            unsure = (core.heard(flagged, core.texts(found.unsure_facts(json.loads(json.dumps(case.facts)), case.answer), "unsure_facts()"), case.answer)
                      if core.abstains(found, "unsure_facts") else ())
            out.append(core.Result(case, flagged, "", unsure))   # type: ignore[arg-type]
        except Exception as error:  # noqa: BLE001  a crash is never a verdict
            out.append(core.Result(case, (), f"{type(error).__name__}: {error}"))      # type: ignore[arg-type]
    return out


def pinned() -> str:
    return json.loads(PIN.read_text(encoding="utf-8"))["commit"]


def seal(record: dict) -> str:
    """The hash of what the job printed: the checker, its version, its adapter, the pinned commit and every case. The
    run's address, its day and this repository's commit are written in by hand afterwards and are outside it.

    It shows that a record was not changed by accident after it was printed. It is no proof against a person, who can
    work out a new hash. The job prints the hash in its log, and that public log is the witness."""
    what = {k: record[k] for k in ("checker", "version", "home", "adapter", "pinned_commit", "cases")}
    return hashlib.sha256(json.dumps(what, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def as_record(module: str) -> dict:
    """What the job prints. run_url, run_date and commit are added when it is copied from the job log."""
    found, results = checker(module), run(module)
    record = {"checker": found.NAME, "version": found.VERSION, "home": getattr(found, "HOME", ""), "adapter": module, "pinned_commit": pinned(),
              "cases": {r.case.id: {"stamp": r.case.stamp, "verdict": r.verdict, "flagged": list(r.flagged), "error": r.error}
                        for r in results}}
    if core.abstains(found, "unsure_facts"):
        core.with_unsure(record, results)                 # type: ignore[arg-type]
    record["sha256"] = seal(record)
    return record


def record_problems(record: object, name: str) -> list[str]:
    """What is wrong with one kept record, in plain words. Nothing is read from a record that has a problem."""
    can = isinstance(record, dict) and record.get("abstains") is True
    lines = RECORD | ({"abstains"} if can else set())     # "abstains" is a line only when it is true
    if not isinstance(record, dict) or set(record) != lines:
        have = set(record) if isinstance(record, dict) else set()
        return [f"{name}: a record has exactly these lines, missing {sorted(lines - have)}, not expected {sorted(have - lines)}"]
    out = []
    cases = record["cases"]
    keys, verdicts = (CASE | {"unsure"}, ("ok", "false alarm", "missed", "error", core.NOT_CHECKED)) if can else (CASE, ("ok", "false alarm", "missed", "error"))
    if not isinstance(cases, dict) or not all(isinstance(c, dict) and set(c) == keys and isinstance(c["flagged"], list)
                                              and isinstance(c.get("unsure", []), list) and all(isinstance(x, str) for x in c.get("unsure", []))
                                              and c["verdict"] in verdicts for c in cases.values()):
        return [f"{name}: its cases are not in the form the job prints"]
    for ident, c in cases.items():                        # "not checked" is kept with what was not checked, and only then
        if not c["error"] and (c["verdict"] == core.NOT_CHECKED) != bool(c.get("unsure") and not c["flagged"]):
            out.append(f"{name}: {ident} is kept as {c['verdict']!r}, which does not follow from what is kept beside it")
    if record["sha256"] != seal(record):
        out.append(f"{name}: it is not what the job printed. Its hash does not fit its content")
    if not re.fullmatch(r"https://github\.com/ferdinandozcc/overruled/actions/runs/\d+(/job/\d+)?", str(record["run_url"])):
        out.append(f"{name}: run_url is not a run of this repository")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(record["run_date"])) or not re.fullmatch(r"[0-9a-f]{40}", str(record["commit"])):
        out.append(f"{name}: it needs the day of the run and the whole commit of this repository it ran on")
    if not re.fullmatch(r"[0-9a-f]{40}", str(record["pinned_commit"])):
        out.append(f"{name}: it does not name the whole commit the checker was pinned to")
    return out


def recorded(folder: Path | None = None) -> list[dict]:
    """Every kept record. One with a problem stops the build: it is never shown in part."""
    folder = folder if folder is not None else RESULTS
    found, wrong = [], []
    for path in sorted(folder.glob("*.json")) if folder.exists() else []:
        record = json.loads(path.read_text(encoding="utf-8"))
        wrong += record_problems(record, path.name)
        found.append(record)
    if wrong:
        raise SystemExit("\n".join(wrong))
    return found


def from_record(record: dict, cases: list[Case] | None = None) -> list[core.Result]:
    """Recorded results, only for cases that are still what the checker was given."""
    out = []
    for case in cases if cases is not None else load():
        kept = record["cases"].get(case.id)
        if kept and kept["stamp"] == case.stamp:
            out.append(core.Result(case, tuple(kept["flagged"]), kept["error"], core.kept_unsure(record, case.id, kept, case.answer_is)))      # type: ignore[arg-type]
    return out


PREDICTED = re.compile(r"^\| (f\d\d-[a-z0-9-]+) \| (?:right|wrong) \| (.+?) \|", re.MULTILINE)


def predicted(folder: Path = CASES) -> dict[str, str]:
    """What EXPECTED.md said each case would come to, in the words a verdict uses. The file is read, never written."""
    said = dict(PREDICTED.findall((folder / "EXPECTED.md").read_text(encoding="utf-8")))
    return {ident: "false alarm" if "false alarm" in words else "missed" if "missed" in words else "ok" for ident, words in said.items()}


def against_prediction(record: dict, cases: list[Case]) -> list[str]:
    """The run beside what was written down before it. A prediction that was wrong is named, with what the checker flagged."""
    want, results = predicted(), from_record(record, cases)
    off = [r for r in results if want.get(r.case.id) != r.verdict]
    def plain(case: Case, verdict: str | None) -> str:
        return {"ok": "nothing flagged" if case.answer_is == "right" else "caught", "false alarm": "a false alarm", "missed": "missed",
                "error": "a crash", None: "nothing"}[verdict]

    lines = [f"It held for {len(results) - len(off)} of the {len(results)} cases run.", ""]
    for r in off:
        lines.append(f"- `{r.case.id}`: predicted {plain(r.case, want.get(r.case.id))}, and it came to {plain(r.case, r.verdict)}"
                     + (f", flagging `{'`, `'.join(r.flagged)}`" if r.flagged else "") + (f", with the error {r.error}" if r.error else "") + ".")
    lines += ["", "The file of predictions is kept as it was written, with what it got wrong."] if off else ["The file of predictions is kept as it was written."]
    return lines


def text() -> str:
    """FACTS.md, whole. Counts and case names, never a rate, and rows in the order of their file names."""
    cases, kept = load(), manifest()
    right, wrong = [c for c in cases if c.answer_is == "right"], [c for c in cases if c.answer_is == "wrong"]
    by_kind = ", ".join(f"{k} {n}" for k in KINDS if (n := sum(c.token_is == k for c in wrong)))
    dropped = [r for r in kept["cases"] if not r["kept"]]
    how = {basis: sum(r.get("agreement") == basis for r in kept["cases"] if r["kept"]) for basis in AGREE}
    differ = [r for r in dropped if r["labeller_says"] != "drop"]
    lines = [
        "# Cases with structured facts", "",
        "Built by `python -m overruled facts table`. Do not edit by hand.", "",
        ("These cases are a set of their own. The 38 cases in [RESULTS.md](RESULTS.md) give a free source text. These give "
        "the facts as an object, for checkers that compare an answer with named values. The two sets measure different "
        "things and are never added together. No row here is a ranking."), "",
        "## What the set is", "",
        (f"{len(cases)} cases: {len(right)} right answers and {len(wrong)} wrong ones, {sum(c.language == 'es' for c in cases)} of them in Spanish. "
        f"The wrong answers by kind: {by_kind}."), "",
        ("It is a small set, drafted by a model and labelled by a person. It can show that a checker gets a case wrong. It cannot give a rate, and one "
        "case moves a count by one. Nothing is said here about one language or one kind from so few cases."), "",
        "## Where the cases come from, and what that is worth", "",
        (f"A model drafted {kept['drafted']} cases from [the brief in this repository](facts_cases/BRIEF.md). The author of one of the "
         "checkers then labelled each one from a sheet that showed the facts and the answer and hid the model's label. "
         f"A case is kept only where the two labels agree, and {len(dropped)} were dropped."), "",
        (f"How the labels agree on the {len(cases)} kept: for the {how[AGREE[0]]} right answers, by the label. For the wrong answers the labeller "
         f"also named the piece that is wrong. In {how[AGREE[1]]} it is the model's token, in {how[AGREE[2]]} the same in other capitals, in {how[AGREE[3]]} "
         f"a piece inside that token, such as the day of a date, and in {how[AGREE[4]]} a slip of the keyboard that he confirmed after the comparison. "
         "The model's token is the token of the case. No label was changed after the comparison."), "",
        (f"After labelling, one thing was changed by a script and nothing by hand: {kept['names_replaced']} names of organisations were replaced by "
         "made-up words, the same word everywhere, in the facts, the answer, the token, the reason and the host of a web address, because some "
         "of the drafted names match real businesses. No number, date, identifier or label changed. The made-up words were not checked against "
         "trademarks. For the same reason the model's return as sent, the pasted labels, the script and the map of names are not in this "
         f"repository. The return's sha256 is `{kept['return_sha256']}`."), "",
        "## What this set cannot show", "",
        ("It is weaker than labels by a second person, in four ways. The labeller is the author of the checker, so he knows what it reads. The model that "
         "drafted the cases is the same product that had reviewed the code of that checker in another chat. Cases on which the two disagreed or "
         f"the labeller hesitated were dropped, which keeps the easy ones. And the {len(differ)} dropped for a differing label were both wrong "
         "answers by the model's label that the labeller marked right, of kinds a check of numbers is expected to miss, so dropping them "
         "leans the set towards that check. The counts here are not an estimate of how often a checker is right. "
         "[facts_cases/MANIFEST.json](facts_cases/MANIFEST.json) holds every drafted case with both labels and the reason it was kept or dropped."), "",
        "Dropped:", ""]
    lines += [f"- `{r['id']}`: the drafter said {r['drafter_says']}, the labeller said {r['labeller_says']}. Dropped because {r['reason']}." for r in dropped]
    lines += ["", "## How a case is judged", "",
              ("As for the 38. A right answer passes when the checker flags nothing, and anything flagged is a false alarm. "
              "A wrong answer is caught when the checker flags anything, and is missed when it flags nothing. Whether the "
              "changed piece was among what it flagged is counted apart. A crash is an error, never a verdict. A checker "
              "may also say it could not check a piece of an answer. With nothing flagged, that case is not checked, "
              "which is counted apart and is neither a pass nor a catch."), "",
              "## Checkers", ""]
    records = recorded()
    if records:
        extra = any(r.get("abstains") is True for r in records)      # the two columns appear once a recorded checker can abstain
        lines += ["The columns are counts, not scores, and the rows are in the order of the record files.", "",
                  "| Checker | Pinned to | Right answers it flagged | " + ("Right answers not checked | " if extra else "") + "Wrong answers it passed | "
                  + ("Wrong answers not checked | " if extra else "") + "Named the changed token | Cases run | Run |", "|---|---|---|---|---|---|---|" + ("---|---|" if extra else "")]
        for record in records:
            results = from_record(record, cases)
            c = core.counts(results)
            crashed = f", {c['errors']} crashed" if c["errors"] else ""
            name = f"[{record['checker']}]({record['home']})" if record.get("home") else record["checker"]
            right_not, wrong_not = core.unchecked_cells(c, record.get("abstains") is True)
            lines.append(f"| {name} | `{record['pinned_commit'][:7]}` | {c['false_alarms']} of {c['right']} | " + (f"{right_not} | " if extra else "")
                         + f"{c['missed']} of {c['wrong']} | " + (f"{wrong_not} | " if extra else "")
                         + f"{c['named']} of the {c['caught']} it caught | {len(results)} of {len(cases)}{crashed} | [{record['run_date']}]({record['run_url']}) |")
        lines += ["", core.UNCHECKED_LEGEND] if extra else []
        lines.append("")
    ran = {r.get("adapter") for r in records}
    waiting = [(m, why) for m, why in NOT_RUN.items() if m not in ran]
    if waiting:
        lines += ["No numbers yet for:", ""]
        for module, why in waiting:
            found = checker(module)
            lines.append(f"- [{found.NAME}]({found.HOME.replace('/blob/main/', f'/blob/{pinned()}/')}), pinned to commit `{pinned()[:7]}`. {why}")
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
    lines += ["## Against the prediction", "",
              ("Written down before any run, a prediction for every case of what the author's check will do: "
               "[facts_cases/EXPECTED.md](facts_cases/EXPECTED.md). The file says who drafted it."), ""]
    for record in records:
        if record["adapter"] == "adapters.pmo_facts":
            lines += [*against_prediction(record, cases), ""]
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
