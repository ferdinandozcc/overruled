"""The cases with structured facts: what a case file must be, how the set came to be, and that no run can be faked."""
import copy
import hashlib
import json
import re
import sys
import types

import pytest

from overruled import core, facts, table

GOOD = {"id": "f99-a-case", "language": "en", "facts": {"orders": [{"id": "O-1", "total": 12}], "shop": "Quistane"},
        "answer": "Order O-1 comes to 12.", "answer_is": "right", "token": "12", "token_is": "quantity", "why": "It is the total.",
        "origin": "written for this test", "fictional": True}


def _fake(name, check_facts):
    module = types.ModuleType(name)
    module.NAME, module.VERSION, module.HOME, module.check_facts = name, "test", "https://example.example", check_facts
    sys.modules[name] = module
    return name


def test_every_case_file_is_complete_fictional_and_consistent_with_the_manifest():
    cases = facts.load()
    assert cases and len({c.id for c in cases}) == len(cases)
    assert facts.manifest_problems() == []
    assert all("Labelled by the author of that check" in c.origin and "hid the drafter's label" in c.origin for c in cases)


@pytest.mark.parametrize("change, why", [
    (lambda c: c.update(fictional=False), "fictional"), (lambda c: c.update(source="prose"), "not expected"),
    (lambda c: c.pop("origin"), "fields missing"), (lambda c: c.update(facts={}), "holds something"),
    (lambda c: c.update(facts="Order O-1 comes to 12."), "holds something"), (lambda c: c.update(token_is="ordinal"), "token_is"),
    (lambda c: c.update(answer_is="unsure"), "answer_is"), (lambda c: c.update(language="fr"), "language"),
    (lambda c: c.update(token="13"), "occurs in it once"), (lambda c: c.update(token="1"), "occurs in it once"),
    (lambda c: c.update(answer="Order O-1 comes to 112.", token="12"), "inside a word or a number"),
    (lambda c: c.update(answer="Order O-1, see https://shop.quistane.com/o-1, comes to 12."), "not on a .example host"),
    (lambda c: c["facts"].update(mail="help@quistane.org"), "not on a .example host"),
    (lambda c: c.update(why="  "), "why must be text"), (lambda c: c.update(id="case-99"), "id must be the file name")])
def test_a_case_that_breaks_a_rule_is_refused(change, why):
    case = copy.deepcopy(GOOD)
    change(case)
    found = facts.problems(case, "f99-a-case")
    assert found and why in " ".join(found), found
    assert facts.problems(GOOD, "f99-a-case") == []


def test_every_made_up_name_is_in_use_and_the_draft_as_sent_is_named_by_its_hash_and_not_kept_here():
    """Some drafted names match real businesses. The names were replaced by a script, and the return as sent stays out.
    This cannot show that no drafted name is left: the list of them is not public either. The script checked that."""
    kept = facts.manifest()
    assert kept["names_replaced"] == len(kept["new_names"]) == 32 and not (facts.CASES / "RETURN.json").exists()
    words = " ".join(json.dumps(c.facts, ensure_ascii=False) + c.answer for c in facts.load())
    assert all(re.search(rf"\b{name}\b", words, re.IGNORECASE) for name in kept["new_names"]), "every new name is in use"
    assert kept["return_sha256"] == "f5d6d8953e3c98239f42b0bb03c41a8ad12b79e9312d53e65e2d5e397ff58f2f"
    assert set(kept["not_public"]) == {"what", "why", "names_map_sha256", "labels_sha256"}


def test_a_case_is_kept_only_where_the_two_labels_agree(tmp_path):
    kept = facts.manifest()
    assert sum(r["kept"] for r in kept["cases"]) == kept["kept"] == len(facts.load())
    assert all(r["labeller_says"] == r["drafter_says"] for r in kept["cases"] if r["kept"])
    assert {r["labeller_says"] for r in kept["cases"] if not r["kept"]} <= {"drop", "right", "wrong"}
    folder = tmp_path / "facts_cases"
    folder.mkdir()
    for path in facts.CASES.iterdir():
        (folder / path.name).write_bytes(path.read_bytes())
    assert facts.manifest_problems(folder) == []
    differ = next(r for r in kept["cases"] if not r["kept"] and r["labeller_says"] != "drop")
    changed = copy.deepcopy(kept)
    next(r for r in changed["cases"] if r["id"] == differ["id"])["kept"] = True
    (folder / "MANIFEST.json").write_text(json.dumps(changed), encoding="utf-8")
    assert any("kept though the labeller said" in line for line in facts.manifest_problems(folder))
    (folder / "MANIFEST.json").write_text(json.dumps(kept), encoding="utf-8")
    one = next(folder.glob("f[0-9]*.json"))
    raw = json.loads(one.read_text(encoding="utf-8"))
    raw["answer_is"] = "wrong" if raw["answer_is"] == "right" else "right"
    one.write_text(json.dumps(raw), encoding="utf-8")
    assert any("does not carry the label" in line for line in facts.manifest_problems(folder)), "a label changed in a file is seen"
    (folder / "BRIEF.md").write_text("another brief", encoding="utf-8")
    (folder / "EXPECTED.md").write_text("what I say now that I have seen the run", encoding="utf-8")
    found = facts.manifest_problems(folder)
    assert "BRIEF.md is not the file the manifest names" in found and "EXPECTED.md is not the file the manifest names" in found


def test_the_manifest_says_how_each_kept_pair_of_labels_agrees_and_a_piece_that_does_not_fit_is_refused(tmp_path):
    kept = facts.manifest()
    ways = [r["agreement"] for r in kept["cases"] if r["kept"]]
    assert {w: ways.count(w) for w in facts.AGREE} == dict(zip(facts.AGREE, (15, 6, 1, 5, 1), strict=True))
    folder = tmp_path / "facts_cases"
    folder.mkdir()
    for path in facts.CASES.iterdir():
        (folder / path.name).write_bytes(path.read_bytes())

    def with_row(ident_of, **change):
        changed = copy.deepcopy(kept)
        row = next(r for r in changed["cases"] if ident_of(r))
        row.update(change)
        (folder / "MANIFEST.json").write_text(json.dumps(changed), encoding="utf-8")
        return " ".join(facts.manifest_problems(folder))

    inside = lambda r: r["agreement"] == facts.AGREE[3]
    assert "does not agree with the drafter's token" in with_row(inside, labeller_piece="2031")
    assert "does not agree with the drafter's token" in with_row(inside, agreement=facts.AGREE[1])
    assert "no word on how" in with_row(inside, agreement="near enough")
    assert "more than one piece is excused" in with_row(inside, agreement=facts.AGREE[4])
    assert "agrees by its label alone" in with_row(lambda r: r["kept"] and r["drafter_says"] == "right", agreement=facts.AGREE[1])
    assert "does not carry the token" in with_row(lambda r: r["kept"] and r["drafter_says"] == "wrong", drafter_token="another")


def test_a_checker_gets_the_facts_as_they_are_and_a_crash_is_never_a_verdict():
    seen = []

    def check_facts(given, answer):
        seen.append(given)
        given.clear()                                   # a checker that spoils what it was given spoils only its copy
        if "O-1" in answer:
            raise ValueError("boom")
        return ["12"] if "12" in answer else []

    good = facts.Case(**{k: v for k, v in copy.deepcopy(GOOD).items() if k != "fictional"})
    other = facts.Case(**{**{k: v for k, v in GOOD.items() if k != "fictional"}, "id": "f98-b", "answer": "It comes to 12.", "answer_is": "wrong"})
    crashed, caught = facts.run(_fake("spoils", check_facts), [good, other])
    assert isinstance(seen[0], dict) and good.facts == GOOD["facts"] and GOOD["facts"], "an object, never a string, and the case is untouched"
    assert (crashed.verdict, crashed.error) == ("error", "ValueError: boom") and (caught.verdict, caught.named) == ("ok", True)
    for name, said in (("says_text", "12"), ("says_a_mapping", {"ungrounded_numbers": ["12"]}), ("says_numbers", [12]), ("says_nothing", None)):
        assert facts.run(_fake(name, lambda f, a, said=said: said), [good])[0].verdict == "error", name
    with pytest.raises(SystemExit, match="check_facts"):
        facts.checker("adapters.typed_reader")          # a checker for prose has no row here


def _kept_record(module, **over):
    record = facts.as_record(module)
    return record | {"run_url": "https://github.com/ferdinandozcc/overruled/actions/runs/1/job/2", "run_date": "2031-01-06", "commit": "a" * 40} | over


def test_a_recorded_result_counts_only_for_the_case_it_was_given():
    cases = facts.load()
    record = _kept_record(_fake("flags_nothing", lambda f, a: []))
    assert facts.record_problems(record, "r.json") == [] and len(facts.from_record(record, cases)) == len(cases)
    assert record["pinned_commit"] == facts.pinned() and record["sha256"] == facts.seal(record)
    record["cases"][cases[0].id]["stamp"] = "000000000000"
    assert len(facts.from_record(record, cases)) == len(cases) - 1


@pytest.mark.parametrize("change, why", [
    (lambda r: r["cases"][next(iter(r["cases"]))].update(verdict="ok", flagged=[]), "not what the job printed"),
    (lambda r: r.update(version="a better one"), "not what the job printed"), (lambda r: r.update(pinned_commit="b" * 40), "not what the job printed"),
    (lambda r: r.pop("run_url"), "exactly these lines"), (lambda r: r.update(note="it did well"), "exactly these lines"),
    (lambda r: r.update(run_url="https://github.com/someone/else/actions/runs/1"), "not a run of this repository"),
    (lambda r: r.update(run_date="yesterday"), "the day of the run"), (lambda r: r.update(commit="main"), "the day of the run"),
    (lambda r: r.update(cases={"f01": {"verdict": "ok"}}), "not in the form the job prints")])
def test_a_record_changed_after_the_job_printed_it_stops_the_build(tmp_path, change, why):
    """Against an accident or a careless hand. A person can work out a new hash: the job's public log is the witness."""
    record = _kept_record(_fake("flags_all", lambda f, a: ["everything"]))
    change(record)
    assert why in " ".join(facts.record_problems(record, "r.json"))
    (tmp_path / "r.json").write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(SystemExit, match=why):
        facts.recorded(tmp_path)


def test_the_page_with_a_record_shows_counts_the_pin_and_the_run_and_no_rate(tmp_path, monkeypatch):
    record = _kept_record(_fake("flags_all", lambda f, a: ["everything"]))
    (tmp_path / "pmo_facts.json").write_text(json.dumps(record), encoding="utf-8")
    monkeypatch.setattr(facts, "RESULTS", tmp_path)
    page, cases = facts.text(), facts.load()
    right, wrong = sum(c.answer_is == "right" for c in cases), sum(c.answer_is == "wrong" for c in cases)
    assert f"| {right} of {right} | 0 of {wrong} | 0 of the {wrong} it caught | {len(cases)} of {len(cases)} | [2031-01-06](https://github.com/ferdinandozcc/overruled/actions/runs/1/job/2) |" in page
    assert "The columns are counts, not scores" in page and "## Case by case" in page and "ok, by another token" in page
    assert "%" not in page and "No numbers yet for:" in page, "the author's check still has none: this record is another checker's"


def test_the_committed_page_is_what_the_code_builds_and_says_what_the_set_cannot_show():
    page = facts.text()
    assert facts.BUILT.read_text(encoding="utf-8") == page
    for said in ("never added together", "weaker than labels by a second person", "leans the set towards that check", "drafted by a model and labelled by a person",
                 "not an estimate of how often a checker is right", "are not in this\nrepository".replace("\n", " ")):
        assert said in page, said
    assert "%" not in page and "\u2014" not in page and "\u2013" not in page, "counts, never a rate"
    if not facts.recorded():
        assert "No numbers yet for:" in page and "| Checker |" not in page, "no run, no numbers"


def test_the_two_sets_are_never_in_one_table():
    assert "facts_cases" not in table.summary() and not [c for c in core.load() if c.id.startswith("f")]
    assert "f01-" not in (core.ROOT / "RESULTS.md").read_text(encoding="utf-8")
    assert not {p.name for p in facts.CASES.glob("*.json")} & {p.name for p in core.CASES.glob("*.json")}


def test_the_authors_check_is_pinned_to_a_whole_commit_and_runs_only_in_a_job_a_person_starts():
    pin = json.loads((core.ROOT / "adapters" / "pins" / "pmo_facts.json").read_text(encoding="utf-8"))
    assert pin["repo"] == "https://github.com/ferdinandozcc/pmo-data-foundation" and re.fullmatch(r"[0-9a-f]{40}", pin["commit"])
    workflow = (core.ROOT / ".github" / "workflows" / "facts.yml").read_text(encoding="utf-8")
    trigger = workflow.split("permissions:")[0]
    assert "workflow_dispatch" in trigger and "pull_request" not in trigger and "push" not in trigger and "schedule" not in trigger
    assert "repository: ferdinandozcc/pmo-data-foundation" in workflow and "ref: ${{ steps.pin.outputs.commit }}" in workflow
    assert "pip install" not in workflow and "secrets." not in workflow and "contents: read" in workflow
    assert "unshare --net" in workflow and workflow.count("persist-credentials: false") == 2
    assert 'test "$(git -C _pmo rev-parse HEAD)" = "${{ steps.pin.outputs.commit }}"' in workflow, "the job stops unless it runs the pinned commit"
    assert "every case crashed is a failed job" in workflow
    adapter = (core.ROOT / "adapters" / "pmo_facts.py").read_text(encoding="utf-8")
    assert "steering.check(answer, facts, full_pack=False)" in adapter and "json.dumps" not in adapter, "the facts go in as they are"
    assert "except" not in adapter, "a crash is shown as a crash"
    assert "adapters.pmo_facts" in facts.NOT_RUN


def test_a_prediction_for_every_case_is_kept_under_its_hash_and_says_who_drafted_it():
    """That the author read it is his merge of the pull request. No test can hold that."""
    text = (facts.CASES / "EXPECTED.md").read_text(encoding="utf-8")
    assert hashlib.sha256(text.encode()).hexdigest() == facts.manifest()["expected_sha256"]
    assert "the AI coding tool I build with drafted these predictions" in text and "without running it" in text
    rows = dict(re.findall(r"^\| (f\d\d-[a-z0-9-]+) \| (?:right|wrong) \| (.+?) \|", text, re.MULTILINE))
    assert set(rows) == {c.id for c in facts.load()}, "one line for each case, and for no other"
    assert all(("nothing flagged" in said or "flagged" in said) if c.answer_is == "right" else ("caught" in said or "missed" in said)
               for c in facts.load() for said in [rows[c.id]])
    right, wrong = [c for c in facts.load() if c.answer_is == "right"], [c for c in facts.load() if c.answer_is == "wrong"]
    flagged, missed = sum("false alarm" in rows[c.id] for c in right), sum("missed" in rows[c.id] for c in wrong)
    assert f"{flagged} of the {len(right)} right answers flagged, {missed} of the {len(wrong)} wrong answers passed" in text


def test_the_record_of_the_authors_check_is_what_its_job_printed_and_the_page_shows_it_beside_the_prediction():
    """The record was copied from the log of the run it names. Only the run's address, its day and this repository's
    commit were added, and the seal over the rest still fits."""
    (record,) = [r for r in facts.recorded() if r["adapter"] == "adapters.pmo_facts"]
    assert facts.record_problems(record, "pmo_facts.json") == [] and record["pinned_commit"] == facts.pinned()
    cases = facts.load()
    results = facts.from_record(record, cases)
    assert len(results) == len(cases) and not [r for r in results if r.error], "every case ran, and none crashed"
    page, c = facts.text(), core.counts(results)
    assert f"| {c['false_alarms']} of {c['right']} | {c['missed']} of {c['wrong']} | {c['named']} of the {c['wrong'] - c['missed']} it caught |" in page
    want = facts.predicted()
    off = [r for r in results if want[r.case.id] != r.verdict]
    assert f"It held for {len(results) - len(off)} of the {len(results)} cases run." in page
    assert all(f"- `{r.case.id}`: predicted " in page for r in off) and page.count("\n- `f") >= len(off)
    assert "No numbers yet for:" not in page, "it has run, so it is no longer listed as waiting"


def test_a_prediction_that_was_wrong_is_named_and_the_file_of_predictions_is_not_rewritten(tmp_path):
    record = _kept_record(_fake("flags_nothing_again", lambda f, a: []))
    cases = facts.load()
    lines = facts.against_prediction(record, cases)
    want = facts.predicted()
    wrong = [c for c in cases if want[c.id] != ("ok" if c.answer_is == "right" else "missed")]
    assert lines[0] == f"It held for {len(cases) - len(wrong)} of the {len(cases)} cases run."
    assert sum(line.startswith("- `") for line in lines) == len(wrong) and all(any(f"`{c.id}`: predicted" in line for line in lines) for c in wrong)
    assert "predicted a false alarm, and it came to nothing flagged." in " ".join(lines), "said in plain words, for the one case predicted as flagged"
    assert hashlib.sha256((facts.CASES / "EXPECTED.md").read_bytes()).hexdigest() == facts.manifest()["expected_sha256"]
