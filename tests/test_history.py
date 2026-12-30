"""The counts by date: lines written by a command with a day given, a table built from them, and a check that none is missing."""
import json

import pytest

from overruled import core, history, table
from overruled.__main__ import main


@pytest.fixture
def empty(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "LOG", tmp_path / "history" / "log.json")
    return tmp_path / "history" / "log.json"


def test_every_row_of_today_is_the_latest_line_of_its_checker():
    lines, rows = history.log(), history.today()
    assert history.missing() == [] and history.check() == 0
    assert {r["checker"] for r in rows} == set(history.latest(lines)) and len(rows) == 1 + len(table.recorded())
    for line in lines:
        assert set(line) == {"day", *history.SAME}
        assert line["right"] + line["wrong"] == line["cases"] and line["false_alarms"] <= line["right"] and line["missed"] <= line["wrong"]
    assert [line["day"] for line in lines] == sorted(line["day"] for line in lines)       # written in order, none slipped in earlier


def test_the_rows_are_the_counts_the_main_table_shows():
    mine = core.counts(list(table.own()))
    (row,) = [r for r in history.today() if r["checker"] == core.checker(table.OWN).NAME]
    assert (row["false_alarms"], row["right"], row["missed"], row["wrong"]) == (mine["false_alarms"], mine["right"], mine["missed"], mine["wrong"])
    assert row["ran"] == "at each build" and row["cases"] == len(core.load())
    for record in table.recorded():
        (row,) = [r for r in history.today() if r["checker"] == record["checker"]]
        c = core.counts(core.from_record(record))
        assert (row["false_alarms"], row["missed"]) == (c["false_alarms"], c["missed"]) and record["run_url"] in row["ran"]


def test_a_row_that_changes_in_any_way_has_no_line_yet():
    lines, rows = history.log(), history.today()
    assert history.missing(lines, rows) == []
    for key, value in (("version", "another version"), ("set", "000000000000"), ("false_alarms", 99), ("missed", 99), ("cases", 1), ("ran", "elsewhere")):
        moved = [{**rows[0], key: value}, *rows[1:]]
        assert [r["checker"] for r in history.missing(lines, moved)] == [rows[0]["checker"]], key
    assert history.missing([], rows) == rows                               # nothing on record, so every row is missing
    assert history.case_set() != history.case_set(core.load()[1:])          # one case fewer is another set
    one = core.load()[0]
    relabelled = core.Case(**{**one.__dict__, "answer_is": "wrong" if one.answer_is == "right" else "right"})
    assert history.case_set([relabelled, *core.load()[1:]]) != history.case_set()


def test_a_line_is_written_only_for_a_row_that_changed_and_only_with_a_day(empty):
    assert history.by_date() == "No line has been recorded yet." and history.check() == 1
    added = history.record("2027-01-05")
    assert [x["day"] for x in added] == ["2027-01-05"] * len(history.today()) and history.check() == 0
    assert history.record("2027-01-06") == [] and len(json.loads(empty.read_text(encoding="utf-8"))) == len(added)
    for bad in ("5 January", "2027-1-5", "2027-13-40", "2027-02-29", "2027-04-31"):
        with pytest.raises(SystemExit):
            history.record(bad)
    assert history._is_a_day("2028-02-29") and not history._is_a_day("2100-02-29")
    with pytest.raises(SystemExit):                                         # a day before the last line would be a backfill
        history.record("2027-01-04")
    assert len(json.loads(empty.read_text(encoding="utf-8"))) == len(added)


def test_a_changed_row_adds_a_line_under_the_old_one_and_keeps_it(empty, monkeypatch):
    history.record("2027-01-05")
    rows = history.today()
    monkeypatch.setattr(history, "today", lambda: [{**rows[0], "false_alarms": rows[0]["false_alarms"] + 1}, *rows[1:]])
    assert history.check() == 1
    (added,) = history.record("2027-02-01")
    lines = history.log()
    assert added["checker"] == rows[0]["checker"] and len(lines) == len(rows) + 1
    assert [x["false_alarms"] for x in lines if x["checker"] == rows[0]["checker"]] == [rows[0]["false_alarms"], rows[0]["false_alarms"] + 1]
    assert history.check() == 0


def test_the_table_by_date_is_built_from_the_lines_and_is_in_the_results_page():
    text, lines = history.by_date(), history.log()
    assert text in (core.ROOT / "RESULTS.md").read_text(encoding="utf-8")
    body = [row for row in text.splitlines() if row.startswith("| 20")]
    assert len(body) == len(lines)
    for row, line in zip(body, lines):
        assert row.startswith(f"| {line['day']} | {line['checker']} | {line['version']} | {line['cases']} | "
                              f"{line['false_alarms']} of {line['right']} | {line['missed']} of {line['wrong']} |")
    assert history._run("2026-12-27, https://example.test/run/1") == "[2026-12-27](https://example.test/run/1)"


def test_each_count_is_shown_over_its_own_total(empty):
    empty.parent.mkdir()
    empty.write_text(json.dumps([{"day": "2027-01-05", "checker": "a checker", "version": "1", "set": "x", "cases": 12, "right": 9,
                                  "false_alarms": 2, "wrong": 3, "missed": 1, "ran": "at each build"}]), encoding="utf-8")
    assert "| 2027-01-05 | a checker | 1 | 12 | 2 of 9 | 1 of 3 | at each build |" in history.by_date()
    assert history._run("at each build") == "at each build"


def test_the_command_checks_records_and_shows(empty, capsys):
    assert main(["history", "--check"]) == 1 and "is not its latest line" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["history", "--record"])                                       # no day given, and nothing reads the clock
    assert main(["history", "--record", "--on", "2027-01-05"]) == 0 and "2027-01-05" in capsys.readouterr().out
    assert main(["history", "--record", "--on", "2027-01-05"]) == 0 and "Nothing changed" in capsys.readouterr().out
    assert main(["history", "--check"]) == 0 and main(["history"]) == 0 and "| Recorded on |" in capsys.readouterr().out
