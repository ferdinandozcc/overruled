"""Every number in the README and in RESULTS.md is built here from the cases and the listed checkers."""
from __future__ import annotations

from overruled import core

LISTED = ("adapters.typed_reader",)  # checkers shown in the table
OWN = "adapters.typed_reader"
START, END = "<!-- table:start -->", "<!-- table:end -->"


def summary() -> str:
    rows = ["| Checker | Version | Right answers it flagged | Wrong answers it passed |", "|---|---|---|---|"]
    for module in LISTED:
        found, c = core.checker(module), core.counts(core.run(module))
        rows.append(f"| {found.NAME} | {found.VERSION} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} |")
    return "\n".join(rows)


def fresh() -> str:
    """The author's reader on the cases it was changed for, and on the ones it was not."""
    results = core.run(OWN)
    rows = ["| Cases | Right answers flagged | Wrong answers passed |", "|---|---|---|"]
    for label, flag in (("The reader was changed after the case", True), ("The reader has not been changed for it", False)):
        c = core.counts([r for r in results if r.case.reader_changed_after is flag])
        rows.append(f"| {label} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} |")
    return "\n".join(rows)


def per_case() -> str:
    results = core.run(OWN)
    rows = ["| Case | The answer is | The token | What it is | The author's reader |", "|---|---|---|---|---|"]
    for r in results:
        c = r.case
        rows.append(f"| [{c.id}](cases/{c.id}.json) | {c.answer_is} | `{c.token}` | {c.token_is} | {r.verdict} |")
    return "\n".join(rows)


def block() -> str:
    return f"{START}\n{summary()}\n\n{fresh()}\n{END}"


def results_page() -> str:
    cases = core.load()
    return (
        "# Results\n\nBuilt by `python -m overruled table`. Do not edit by hand.\n\n"
        f"{len(cases)} cases, {sum(c.language == 'es' for c in cases)} of them in Spanish. All data is fictional.\n\n"
        f"## By checker\n\n{summary()}\n\n## The author's reader, old cases and new ones\n\n{fresh()}\n\n"
        f"## Case by case\n\n{per_case()}\n"
    )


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
