"""A checker may say it could not check a piece of an answer. What that does to a verdict, a count, a record and a table."""
import copy
import json
import sys
import types

import pytest

from overruled import core, facts, table

RIGHT = next(c for c in core.load() if c.answer_is == "right")
WRONG = next(c for c in core.load() if c.answer_is == "wrong")


def _fake(name, check, unsure=None):
    module = types.ModuleType(name)
    module.NAME, module.VERSION, module.check = name, "test", check
    if unsure is not None:
        module.unsure = unsure
    sys.modules[name] = module
    return name


def _sentence(case):
    """The sentence of the answer the changed token stands in, as it is written."""
    return next(part for part in case.answer.replace("\n", " ").split(". ") if case.token in part)


def test_a_case_with_nothing_flagged_and_something_not_checked_is_neither_passed_nor_caught():
    name = _fake("abstains_on_the_token", lambda s, a: [], lambda s, a: [WRONG.token] if WRONG.token in a else [])
    by_id = {r.case.id: r for r in core.run(name)}
    assert by_id[WRONG.id].verdict == "not checked" and by_id[WRONG.id].among_unsure
    c = core.counts(list(by_id.values()))
    assert c["wrong_unchecked"] >= 1 and c["unchecked_named"] >= 1
    assert c["missed"] + c["caught"] + c["wrong_unchecked"] + sum(r.verdict == "error" for r in by_id.values() if r.case.answer_is == "wrong") == c["wrong"]


def test_a_checker_that_refuses_everything_passes_no_wrong_answer_and_checks_none():
    everything = _fake("refuses_all", lambda s, a: [], lambda s, a: [a])
    c = core.counts(core.run(everything))
    assert (c["missed"], c["caught"], c["false_alarms"]) == (0, 0, 0)
    assert (c["wrong_unchecked"], c["right_unchecked"]) == (c["wrong"], c["right"]), "every case is work for a person, and the counts say so"


def test_a_flag_decides_the_verdict_when_what_is_not_checked_is_another_piece():
    other = next(w for w in WRONG.answer.split() if w.strip(".,") and WRONG.token not in w and w not in WRONG.token)
    name = _fake("flags_one_doubts_another", lambda s, a: [WRONG.token] if a == WRONG.answer else [], lambda s, a: [other] if a == WRONG.answer else [])
    got = core.run(name, [WRONG])[0]
    assert (got.verdict, got.named, got.error) == ("ok", True, "")


@pytest.mark.parametrize("flagged, unsure, why", [
    (lambda c: [c.token], lambda c: [c.token], "one or the other"),                 # the same piece both ways
    (lambda c: [c.token], lambda c: [_sentence(c)], "one or the other"),            # a flag inside a sentence it says it did not check
    (lambda c: [], lambda c: ["I could not read the claim about the total"], "not written in the answer"),   # its own words, not the answer's
    (lambda c: [], lambda c: [""], "not written in the answer"),
    (lambda c: [_sentence(c)], lambda c: [c.token], "one or the other"),            # the other way round: not checked inside a flag
    (lambda c: [], lambda c: [c.answer.split()[0][:-1]], "not written in the answer"),   # a word cut short is not a piece of the answer
])
def test_a_checker_that_says_two_things_of_one_piece_or_speaks_in_its_own_words_is_an_error_and_no_verdict(flagged, unsure, why):
    name = _fake("contradicts", lambda s, a: flagged(WRONG), lambda s, a: unsure(WRONG))
    got = core.run(name, [WRONG])[0]
    assert got.verdict == "error" and why in got.error and not got.unsure and not got.flagged
    assert got.error.startswith("Contract: "), "the adapter broke the rule, which is not the checker crashing"


def test_what_is_not_checked_must_be_a_list_of_text():
    for bad in ("the whole answer", None, [3]):
        got = core.run(_fake("wrong_shape", lambda s, a: [], lambda s, a, bad=bad: bad), [RIGHT])[0]
        assert got.verdict == "error" and "unsure()" in got.error


def test_a_sentence_counts_as_holding_the_changed_token_and_another_sentence_does_not():
    held = core.Result(WRONG, (), "", (_sentence(WRONG),))
    elsewhere = core.Result(WRONG, (), "", ("zzz",))
    assert held.among_unsure and not elsewhere.among_unsure and held.verdict == elsewhere.verdict == "not checked"


def test_a_checker_with_no_second_function_is_judged_exactly_as_before():
    plain = core.run(_fake("flags_none_again", lambda s, a: []))
    assert {r.verdict for r in plain} == {"ok", "missed"} and not any(r.unsure for r in plain)
    record = core.as_record("flags_none_again")
    assert "abstains" not in record and all(set(c) == {"stamp", "verdict", "flagged", "error"} for c in record["cases"].values())


def test_a_record_keeps_what_was_not_checked_and_an_older_record_is_never_read_as_having_abstained():
    name = _fake("abstains_in_a_record", lambda s, a: [], lambda s, a: [WRONG.token] if a == WRONG.answer else [])
    record = core.as_record(name)
    assert record["abstains"] is True and record["cases"][WRONG.id] == {"stamp": WRONG.stamp, "verdict": "not checked", "flagged": [], "error": "", "unsure": [WRONG.token]}
    again = {r.case.id: r for r in core.from_record(json.loads(json.dumps(record)))}
    assert again[WRONG.id].verdict == "not checked" and again[RIGHT.id].verdict == "ok"
    older = copy.deepcopy(record)
    del older["abstains"]                                  # a record printed before a checker could say it
    assert {r.case.id: r for r in core.from_record(older)}[WRONG.id].verdict == "missed", "nothing is read into a record that does not say it can abstain"


def test_no_recorded_run_here_says_it_can_abstain_and_none_was_changed_to_say_so():
    for record in table.recorded():
        assert "abstains" not in record and all("unsure" not in c for c in record["cases"].values())
    assert not any(table.can_abstain())


def test_the_tables_keep_their_columns_until_a_checker_can_abstain_and_never_show_a_zero_for_one_that_cannot(monkeypatch):
    assert "not checked |" not in table.summary() and "No checker in this table has a way to say it" in table.legend()
    record = core.as_record(_fake("abstains_in_a_table", lambda s, a: [], lambda s, a: [WRONG.token] if a == WRONG.answer else []))
    record |= {"run_date": "2027-01-02", "run_url": "https://example.example/run"}
    real = table.recorded
    monkeypatch.setattr(table, "recorded", lambda: [*real(), record])
    head, _, *rows = table.summary().splitlines()
    cols = [c.strip() for c in head.strip("|").split("|")]
    assert cols.index("Right answers not checked") == cols.index("Right answers it flagged") + 1
    assert cols.index("Wrong answers not checked") == cols.index("Wrong answers it passed") + 1
    cells = [[c.strip() for c in row.strip("|").split("|")] for row in rows]
    theirs = next(c for c in cells if c[0] == "abstains_in_a_table")
    wrong = sum(c.answer_is == "wrong" for c in core.load())
    assert theirs[cols.index("Wrong answers not checked")] == f"1 of {wrong}, the changed token among them in 1"
    assert theirs[cols.index("Wrong answers it passed")] == f"{wrong - 1} of {wrong}"
    for other in cells:
        if other is not theirs:
            assert other[cols.index("Wrong answers not checked")] == other[cols.index("Right answers not checked")] == "cannot say it"
    assert "that is not a zero" in table.legend() and "%" not in table.legend()


def test_on_structured_facts_the_same_rule_holds_and_a_record_that_abstains_is_sealed_with_what_it_could_not_check():
    cases = facts.load()
    wrong = next(c for c in cases if c.answer_is == "wrong")
    module = types.ModuleType("abstains_on_facts")
    module.NAME, module.VERSION, module.HOME = "abstains_on_facts", "test", "https://example.example"
    module.check_facts = lambda f, a: []
    module.unsure_facts = lambda f, a: [wrong.token] if a == wrong.answer else []
    sys.modules["abstains_on_facts"] = module
    by_id = {r.case.id: r for r in facts.run("abstains_on_facts")}
    assert by_id[wrong.id].verdict == "not checked" and by_id[wrong.id].among_unsure
    record = facts.as_record("abstains_on_facts") | {"run_url": "https://github.com/ferdinandozcc/overruled/actions/runs/1", "run_date": "2027-01-02", "commit": "a" * 40}
    assert facts.record_problems(record, "r.json") == []
    assert {r.case.id: r for r in facts.from_record(record, cases)}[wrong.id].verdict == "not checked"
    quiet = copy.deepcopy(record)
    quiet["cases"][wrong.id]["unsure"] = []                # what it could not check, taken out after the job printed it
    assert any("not what the job printed" in p for p in facts.record_problems(quiet, "r.json"))
    claimed = copy.deepcopy(record)
    del claimed["abstains"]                                # "unsure" lines in a record that does not say it can abstain
    assert facts.record_problems(claimed, "r.json")
    for kept in facts.recorded():
        assert "abstains" not in kept and facts.record_problems(kept, "kept") == [], "the record of 1 January stands as its job printed it"


def test_a_letter_inside_the_changed_token_is_not_the_token():
    """Whole words only. Of "cat", the piece "a" says nothing, though its letters are in it."""
    assert core.within("28", "due on May 28, 2027") and core.within("May 28, 2027", "It is due on  may 28, 2027.")
    assert not core.within("a", "cat") and not core.within("2", "28") and not core.within("", "cat")
    case = next(c for c in core.load() if c.answer_is == "wrong" and len(c.token) > 2)
    inside = core.Result(case, (), "", (case.token[1],))
    assert inside.verdict == "not checked" and not inside.among_unsure
    assert core.counts([inside])["unchecked_named"] == 0


def test_a_record_that_can_abstain_is_refused_when_a_case_lost_what_it_could_not_check_or_its_verdict_no_longer_follows():
    record = core.as_record(_fake("abstains_and_is_kept", lambda s, a: [], lambda s, a: [WRONG.token] if a == WRONG.answer else []))
    for change, why in ((lambda c: c.pop("unsure"), "does not say what it could not check"), (lambda c: c.update(unsure=[]), "gives 'missed'"),
                        (lambda c: c.update(unsure=[3]), "does not say what it could not check"), (lambda c: c.update(verdict="ok"), "gives 'not checked'")):
        changed = copy.deepcopy(record)
        change(changed["cases"][WRONG.id])
        with pytest.raises(SystemExit, match=why):
            core.from_record(changed)
    loose = copy.deepcopy(record)
    loose["abstains"] = "true"                             # only true itself says it
    assert {r.case.id: r for r in core.from_record(loose)}[WRONG.id].verdict == "missed"


def test_strict_fails_on_a_case_not_checked_and_a_line_says_what_was_not_checked(capsys):
    from overruled import __main__ as cli

    name = _fake("abstains_at_the_terminal", lambda s, a: [WRONG.token] if a != RIGHT.answer else [], lambda s, a: [a.split()[0]] if a == RIGHT.answer else [])
    by_id = {r.case.id: r for r in core.run(name)}
    assert by_id[RIGHT.id].verdict == "not checked"
    assert cli.main(["run", "--checker", name, "--strict"]) == 1
    printed = capsys.readouterr().out
    assert "Right answers not checked: 1 of" in printed and "Could not check: " + RIGHT.answer.split()[0] in printed
    assert cli.said(core.Result(RIGHT, (), "", ("two\nlines",))) == "nothing flagged. Could not check: two lines"


@pytest.mark.parametrize("check_facts, unsure_facts, why", [
    (lambda c: [c.token], lambda c: [c.token], "one or the other"), (lambda c: [], lambda c: ["in my own words"], "not written in the answer"),
    (lambda c: [], lambda c: "the answer", "unsure_facts()"), (lambda c: [], lambda c: [None], "unsure_facts()")])
def test_on_structured_facts_a_contradiction_or_a_piece_in_its_own_words_is_an_error_too(check_facts, unsure_facts, why):
    wrong = next(c for c in facts.load() if c.answer_is == "wrong")
    module = types.ModuleType("contradicts_on_facts")
    module.NAME, module.VERSION, module.HOME = "contradicts_on_facts", "test", "https://example.example"
    module.check_facts, module.unsure_facts = (lambda f, a: check_facts(wrong)), (lambda f, a: unsure_facts(wrong))
    sys.modules["contradicts_on_facts"] = module
    got = facts.run("contradicts_on_facts", [wrong])[0]
    assert got.verdict == "error" and why in got.error and got.error.startswith("Contract: ")


def test_the_facts_page_shows_words_for_the_run_that_could_not_abstain_and_counts_for_one_that_can(tmp_path, monkeypatch):
    cases = facts.load()
    wrong = next(c for c in cases if c.answer_is == "wrong")
    module = types.ModuleType("abstains_on_the_page")
    module.NAME, module.VERSION, module.HOME = "abstains_on_the_page", "test", "https://example.example"
    module.check_facts, module.unsure_facts = (lambda f, a: []), (lambda f, a: [wrong.token] if a == wrong.answer else [])
    sys.modules["abstains_on_the_page"] = module
    record = facts.as_record("abstains_on_the_page") | {"run_url": "https://github.com/ferdinandozcc/overruled/actions/runs/1", "run_date": "2027-01-02", "commit": "a" * 40}
    for kept in facts.RESULTS.glob("*.json"):
        (tmp_path / kept.name).write_text(kept.read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "zz.json").write_text(json.dumps(record), encoding="utf-8")
    monkeypatch.setattr(facts, "RESULTS", tmp_path)
    page = facts.text()
    total = sum(c.answer_is == "wrong" for c in cases)
    assert "| cannot say it |" in page and f"| 1 of {total}, the changed token among them in 1 |" in page and "that is not a zero" in page
    for change, why in ((lambda r: r["cases"][wrong.id].update(unsure=[]), "does not follow"), (lambda r: r["cases"][wrong.id].update(unsure=[7]), "not in the form"),
                        (lambda r: r.update(abstains="yes"), "exactly these lines")):
        bad = copy.deepcopy(record)
        change(bad)
        assert why in " ".join(facts.record_problems(bad, "r.json"))
