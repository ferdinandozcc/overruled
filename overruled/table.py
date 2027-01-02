"""Every number in the README and in RESULTS.md is built here.

The author's reader is run each time. Other checkers are never installed to build the table:
their results are read from results/, where each file is one run in its own CI job.
"""
from __future__ import annotations

import json
from functools import lru_cache

from overruled import core

OWN = "adapters.typed_reader"
RESULTS = core.ROOT / "results"
NOT_RUN = {  # listed, with the reason it has no row of numbers
    "factgate 0.3.0": ("https://github.com/NORTHTEKDevs/factgate",
                       ("As far as its documentation shows, it expects a fact set declared for each document. These "
                        "cases give a free source text and an answer, so running it would mean writing a fact set "
                        "per case. It is left unscored so as not to misrepresent it, and no adapter exists for it. "
                        "A pull request with one is welcome.")),
    "the grounding check of pmo-data-foundation (the author's own)": (
        "https://github.com/ferdinandozcc/pmo-data-foundation/blob/main/pmo/steering.py",
        ("It checks a text against structured facts, a set of named values, and reads a date only as the facts write "
         "it. These cases give a free source text, so running it would mean handing it prose as if it were one "
         "fact. It is left unscored for the same reason as the checker above, and the author's own checker gets no "
         "other rule than somebody else's.")),
}
START, END = "<!-- table:start -->", "<!-- table:end -->"


def recorded() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RESULTS.glob("*.json"))]


@lru_cache(maxsize=1)
def own() -> tuple[core.Result, ...]:
    return tuple(core.run(OWN))


def can_abstain() -> list[bool]:
    """For each row of the table, whether that checker had a way to say "not checked" when it ran."""
    return [core.abstains(core.checker(OWN)), *(r.get("abstains") is True for r in recorded())]


def entries() -> list[tuple[str, str, list[core.Result], str, dict]]:
    """Name, version, results, where it ran, and the cases outside what the checker sets out to do."""
    mine = core.checker(OWN)
    out = [(mine.NAME, mine.VERSION, list(own()), "each build", {})]
    for record in recorded():
        name = f"[{record['checker']}]({record['home']})" if record.get("home") else record["checker"]
        where = f"[{record['run_date']}]({record['run_url']})"
        out.append((name, record["version"], core.from_record(record), where, record.get("out_of_scope", {})))
    return out


def summary() -> str:
    total, can = len(core.load()), can_abstain()
    # The two columns of cases not checked stand beside the ones they could be mistaken for, and only once a checker
    # in the table can abstain. Until then the table is the one it was.
    extra = any(can)
    rows = ["| Checker | Version | Right answers it flagged | " + ("Right answers not checked | " if extra else "") + "Wrong answers it passed | "
            + ("Wrong answers not checked | " if extra else "") + "Named the changed token | Cases run | Run |",
            "|---|---|---|---|---|---|---|" + ("---|---|" if extra else "")]
    for (name, version, results, where, _), able in zip(entries(), can, strict=True):
        c = core.counts(results)
        caught = c["caught"]
        crashed = f", {c['errors']} crashed" if c["errors"] else ""
        right_not, wrong_not = core.unchecked_cells(c, able)
        rows.append(f"| {name} | {version} | {c['false_alarms']} of {c['right']} | " + (f"{right_not} | " if extra else "")
                    + f"{c['missed']} of {c['wrong']} | " + (f"{wrong_not} | " if extra else "")
                    + f"{c['named']} of the {caught} it caught | {len(results)} of {total}{crashed} | {where} |")
    return "\n".join(rows)


def legend() -> str:
    return (f"Counts on {len(core.load())} fixed cases, not rates, and no row is a ranking. A right answer that gets "
            "flagged is a false alarm. A wrong answer with nothing flagged is missed. A wrong answer counts as caught "
            "when anything in it is flagged. The column \"Named the changed token\" says how often it was that one."
            + (" " + core.UNCHECKED_LEGEND if any(can_abstain()) else
               " A checker may also say it could not check a piece of an answer, and such a case is counted apart as "
               "not checked. No checker in this table has a way to say it, so no column shows it."))


def in_scope() -> str:
    """The same counts without the cases a checker does not set out to handle, by its own description."""
    rows = []
    for name, _, results, _, outside in entries():
        if not outside:
            continue
        kept = [r for r in results if r.case.id not in outside]
        c = core.counts(kept)
        rows.append(f"| {name} | {len(results) - len(kept)} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} |")
    if not rows:
        return ""
    return "\n".join(["Without the cases a checker does not set out to handle, by its own description:", "",
                      "| Checker | Cases left out | Right answers it flagged | Wrong answers it passed |", "|---|---|---|---|", *rows])


def by_kind() -> str:
    """Wrong answers passed, by what the changed token is. It shows which faults a check that only looks for a
    number can catch and which it cannot, by design."""
    cols = [(name.split("]")[0].lstrip("["), results) for name, _, results, _, _ in entries()]
    kinds = sorted({c.token_is for c in core.load() if c.answer_is == "wrong"})
    rows = ["Wrong answers passed, by what the changed token is:", "",
            "| The changed token is | Cases | " + " | ".join(n for n, _ in cols) + " |", "|---|---|" + "---|" * len(cols)]
    for kind in kinds:
        cells = []
        for _, results in cols:
            mine = [r for r in results if r.case.answer_is == "wrong" and r.case.token_is == kind]
            cells.append(f"{sum(r.verdict == 'missed' for r in mine)} of {len(mine)}")
        total = sum(c.answer_is == "wrong" and c.token_is == kind for c in core.load())
        rows.append(f"| {kind} | {total} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


GROUPS = (  # what went wrong in a wrong answer, from easiest to hardest for a check that looks for the number
    ("The number, date, label or link is not in the source", None),
    ("The number is there, with another unit or currency", {"unit"}),
    ("The number is there, for another owner or with a word added", {"attribution", "qualifier"}),
)


def in_groups() -> str:
    """Wrong answers passed, in three groups, so a total is never read without knowing what it is made of."""
    named = set().union(*(kinds for _, kinds in GROUPS if kinds))
    cols = [(name.split("]")[0].lstrip("["), results) for name, _, results, _, _ in entries()]

    def inside(case: core.Case, kinds: set[str] | None) -> bool:
        return case.answer_is == "wrong" and (case.token_is in kinds if kinds else case.token_is not in named)

    rows = ["Why a wrong answer was passed. The same wrong answers, in three groups:", "",
            "| What is wrong in the answer | Cases | " + " | ".join(n for n, _ in cols) + " |", "|---|---|" + "---|" * len(cols)]
    caught: list[list[int]] = []
    for label, kinds in GROUPS:
        cells, row = [], []
        for _, results in cols:
            mine = [r for r in results if inside(r.case, kinds)]
            missed = sum(r.verdict == "missed" for r in mine)
            cells.append(f"passed {missed} of {len(mine)}")
            row.append(len(mine) - missed)
        caught.append(row)
        rows.append(f"| {label} | {sum(inside(c, kinds) for c in core.load())} | " + " | ".join(cells) + " |")
    # What the table means, said only as far as the counts carry it.
    last, middle = caught[-1], caught[-2]
    said = ["The last group is beyond a check that only looks for whether a number exists."]
    said.append("No checker here caught one." if not any(last) else f"The checkers here caught {sum(last)} between them.")
    whole = sum(inside(c, GROUPS[-2][1]) for c in core.load())
    full = sum(n == whole for n in middle)
    if full:
        said.append(f"The middle group is not beyond it: {full} of the {len(middle)} checkers caught every case in it.")
    return "\n".join([*rows, "", " ".join(said)])


def notes() -> str:
    return "\n".join(f"- **{r['checker']}.** {r['note']}" for r in recorded() if r.get("note"))


def not_run() -> str:
    if not NOT_RUN:
        return ""
    lines = ["Listed and not run:"]
    lines += [f"- [{name}]({home}). {why}" for name, (home, why) in NOT_RUN.items()]
    return "\n".join(lines)


def fresh() -> str:
    """The author's reader on the cases it was changed for, and on the ones it was not."""
    rows = ["| The author's reader | Right answers flagged | Wrong answers passed |", "|---|---|---|"]
    for label, flag in (("The reader was changed because of the case", True), ("The reader has not been changed for it", False)):
        c = core.counts([r for r in own() if r.case.reader_changed_after is flag])
        rows.append(f"| {label} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} |")
    return "\n".join(rows)


def cell(r: core.Result) -> str:
    """One checker on one case, in a word or two. The case-by-case table and the demo page both say it this way."""
    if r.case.answer_is == "wrong" and r.verdict == "ok" and not r.named:
        return "ok, by another token"
    return r.verdict


def per_case() -> str:
    columns = [(name.split("]")[0].lstrip("["), {r.case.id: cell(r) for r in results}, outside)
               for name, _, results, _, outside in entries()]
    rows = ["| Case | The answer is | The token | What it is | " + " | ".join(n for n, _, _ in columns) + " |",
            "|---|---|---|---|" + "---|" * len(columns)]
    for c in core.load():
        cells = " | ".join(v.get(c.id, "not run") + (" (outside its aim)" if c.id in outside else "") for _, v, outside in columns)
        rows.append(f"| [{c.id}](cases/{c.id}.json) | {c.answer_is} | `{c.token}` | {c.token_is} | {cells} |")
    return "\n".join(rows)


def block() -> str:
    # What a visitor sees without a click is the counts, how to read them and why a wrong answer was passed. The rest
    # of the block is folded under it and is all still there.
    shown = [summary(), legend(), in_groups()]
    folded = [fresh(), in_scope(), notes(), not_run()]
    more = "<details><summary><b>More counts: old cases and new ones, cases outside a checker's aim, notes, and what was not run</b></summary>\n\n"
    return START + "\n" + "\n\n".join(p for p in shown if p) + "\n\n" + more + "\n\n".join(p for p in folded if p) + "\n\n</details>\n" + END


def results_page() -> str:
    from overruled import history  # it reads this module's rows, so it is brought in here and not at the top

    cases = core.load()
    parts = ["# Results\n\nBuilt by `python -m overruled table`. Do not edit by hand.",
             f"{len(cases)} cases, {sum(c.language == 'es' for c in cases)} of them in Spanish. All data is fictional.",
             f"## By checker\n\n{summary()}", legend(), in_groups(), by_kind(), in_scope(), notes(), not_run(),
             f"## The author's reader, old cases and new ones\n\n{fresh()}", f"## By date\n\n{history.by_date()}",
             f"## Case by case\n\n{per_case()}"]
    return "\n\n".join(p for p in parts if p) + "\n"


def write(check: bool = False) -> int:
    readme_path, results_path = core.ROOT / "README.md", core.ROOT / "RESULTS.md"
    readme = readme_path.read_text(encoding="utf-8")
    if START not in readme or END not in readme:
        raise SystemExit("README.md has lost its table markers")
    head, rest = readme.split(START, 1)
    new_readme = head + block() + rest.split(END, 1)[1]
    new_results = results_page()
    if check:
        stale = [p.name for p, new in ((readme_path, new_readme), (results_path, new_results))
                 if not p.exists() or p.read_text(encoding="utf-8") != new]
        if stale:
            print("Not what the code builds: " + ", ".join(stale) + ". Run python -m overruled table")
            return 1
        return 0
    readme_path.write_text(new_readme, encoding="utf-8")
    results_path.write_text(new_results, encoding="utf-8")
    return 0
