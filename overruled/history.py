"""The same counts over time. history/log.json holds one line for each time a checker's row changed, with the day it was
written down.

A line is written by `python -m overruled history --record --on 2026-12-30`, never by hand, and nothing reads the clock.
`--check` fails when a checker's row today is not its latest line, so a new case, a relabelled case or a new version of
a checker cannot move a row without a dated line appearing here. No line is made up for a day nothing was recorded.
"""
from __future__ import annotations

import hashlib
import json
import re

from overruled import core, table

LOG = core.ROOT / "history" / "log.json"
SAME = ("checker", "version", "set", "cases", "right", "false_alarms", "wrong", "missed", "ran")


def case_set(cases: list[core.Case] | None = None) -> str:
    """Changes when a case is added, removed or changed in anything that decides a verdict."""
    stamps = [f"{case.id}:{case.stamp}" for case in (cases if cases is not None else core.load())]
    return hashlib.sha256("\n".join(sorted(stamps)).encode()).hexdigest()[:12]


def today() -> list[dict]:
    """Each checker's row as the code works it out now, with where its results come from."""
    mine, cases = core.checker(table.OWN), case_set()
    rows = [(mine.NAME, mine.VERSION, list(table.own()), "at each build")]
    rows += [(r["checker"], r["version"], core.from_record(r), f"{r['run_date']}, {r['run_url']}") for r in table.recorded()]
    out = []
    for name, version, results, ran in rows:
        c = core.counts(results)
        out.append({"checker": name, "version": version, "set": cases, "cases": len(results), "right": c["right"],
                    "false_alarms": c["false_alarms"], "wrong": c["wrong"], "missed": c["missed"], "ran": ran})
    return out


def log() -> list[dict]:
    return json.loads(LOG.read_text(encoding="utf-8")) if LOG.is_file() else []


def latest(lines: list[dict]) -> dict[str, dict]:
    """checker -> its last line. Lines are kept in the order they were written."""
    return {line["checker"]: line for line in lines}


def missing(lines: list[dict] | None = None, rows: list[dict] | None = None) -> list[dict]:
    """Rows of today that are not the latest line of their checker."""
    last = latest(lines if lines is not None else log())
    return [row for row in (rows if rows is not None else today())
            if any(last.get(row["checker"], {}).get(key) != row[key] for key in SAME)]


def _is_a_day(text: str) -> bool:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return False
    year, month, day = (int(part) for part in text.split("-"))
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    months = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    return 1 <= month <= 12 and 1 <= day <= months[month - 1]


def record(on: str) -> list[dict]:
    """Write a line for every row that changed, dated the day given. Returns the lines added."""
    if not _is_a_day(on):
        raise SystemExit("--on takes a day that exists, written as 2026-12-30")
    lines = log()
    if lines and on < max(line["day"] for line in lines):
        raise SystemExit(f"{on} is before the last line on record, {max(line['day'] for line in lines)}")
    added = [{"day": on, **row} for row in missing(lines)]
    if added:
        LOG.parent.mkdir(exist_ok=True)
        LOG.write_text(json.dumps([*lines, *added], indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return added


def _run(ran: str) -> str:
    if ", http" in ran:
        day, url = ran.split(", ", 1)
        return f"[{day}]({url})"
    return ran


def by_date() -> str:
    lines = log()
    if not lines:
        return "No line has been recorded yet."
    rows = ["| Recorded on | Checker | Version | Cases | Right answers it flagged | Wrong answers it passed | Run |",
            "|---|---|---|---|---|---|---|"]
    rows += [f"| {x['day']} | {x['checker']} | {x['version']} | {x['cases']} | {x['false_alarms']} of {x['right']} | "
             f"{x['missed']} of {x['wrong']} | {_run(x['ran'])} |" for x in lines]
    return "\n".join(rows) + ("\n\nA line is added when a checker's row changes, which happens with a new case, a relabelled case "
                              "or a new version of the checker. The day is the day the line was written down, and Run says when "
                              "the checker itself ran. Rows from before this table was started are in the git history of this "
                              "file and are not copied here, because nothing recorded them with a day.")


def check() -> int:
    stale = missing()
    if stale:
        print("A checker's row today is not its latest line in history/log.json: " + ", ".join(r["checker"] for r in stale)
              + ". Run python -m overruled history --record --on <the day>, then python -m overruled table")
        return 1
    return 0
