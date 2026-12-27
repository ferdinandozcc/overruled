"""Every number in the README and in RESULTS.md is built here.

The author's reader is run each time. Other checkers are never installed to build the table:
their results are read from results/, where each file is one run in an isolated CI job.
"""
from __future__ import annotations

import json

from overruled import core

OWN = "adapters.typed_reader"
RESULTS = core.ROOT / "results"
NOT_RUN = {  # listed, with the reason it has no row of numbers
    "factgate 0.3.0": ("https://github.com/NORTHTEKDevs/factgate",
                       ("It checks a claim against a fact set declared for each document. "
                        "It has no entry point for a source text and an answer, so these cases do not fit it.")),
}
START, END = "<!-- table:start -->", "<!-- table:end -->"


def recorded() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RESULTS.glob("*.json"))]


def _row(name: str, version: str, results: list[core.Result], where: str) -> str:
    c = core.counts(results)
    crashed = f", {c['errors']} crashed" if c["errors"] else ""
    return (f"| {name} | {version} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} | "
            f"{len(results)} of {len(core.load())}{crashed} | {where} |")


def summary() -> str:
    rows = ["| Checker | Version | Right answers it flagged | Wrong answers it passed | Cases run | Run |",
            "|---|---|---|---|---|---|"]
    own = core.checker(OWN)
    rows.append(_row(own.NAME, own.VERSION, core.run(OWN), "each build"))
    for record in recorded():
        name = f"[{record['checker']}]({record['home']})" if record.get("home") else record["checker"]
        rows.append(_row(name, record["version"], core.from_record(record), f"[{record['run_date']}]({record['run_url']})"))
    return "\n".join(rows)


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
    results = core.run(OWN)
    rows = ["| The author's reader | Right answers flagged | Wrong answers passed |", "|---|---|---|"]
    for label, flag in (("The reader was changed after the case", True), ("The reader has not been changed for it", False)):
        c = core.counts([r for r in results if r.case.reader_changed_after is flag])
        rows.append(f"| {label} | {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} |")
    return "\n".join(rows)


def per_case() -> str:
    columns = [("The author's reader", {r.case.id: r.verdict for r in core.run(OWN)})]
    columns += [(rec["checker"], {r.case.id: r.verdict for r in core.from_record(rec)}) for rec in recorded()]
    rows = ["| Case | The answer is | The token | What it is | " + " | ".join(n for n, _ in columns) + " |",
            "|---|---|---|---|" + "---|" * len(columns)]
    for c in core.load():
        cells = " | ".join(v.get(c.id, "not run") for _, v in columns)
        rows.append(f"| [{c.id}](cases/{c.id}.json) | {c.answer_is} | `{c.token}` | {c.token_is} | {cells} |")
    return "\n".join(rows)


def block() -> str:
    parts = [summary(), notes(), not_run(), fresh()]
    return START + "\n" + "\n\n".join(p for p in parts if p) + "\n" + END


def results_page() -> str:
    cases = core.load()
    return (
        "# Results\n\nBuilt by `python -m overruled table`. Do not edit by hand.\n\n"
        f"{len(cases)} cases, {sum(c.language == 'es' for c in cases)} of them in Spanish. All data is fictional.\n\n"
        f"## By checker\n\n{summary()}\n\n{notes()}\n\n{not_run()}\n\n## The author's reader, old cases and new ones\n\n{fresh()}\n\n"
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
