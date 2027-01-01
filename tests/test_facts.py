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


def test_no_case_names_an_organisation_from_the_draft_and_the_draft_itself_is_not_kept_here():
    """Some drafted names match real businesses. The names were replaced by a script, and the return as sent stays out."""
    kept = facts.manifest()
    assert kept["names_replaced"] == len(kept["new_names"]) and not (facts.CASES / "RETURN.json").exists()
    words = " ".join(json.dumps(c.facts, ensure_ascii=False) + c.answer for c in facts.load())
    assert all(re.search(rf"\b{name}\b", words) for name in kept["new_names"]), "every new name is in use"
    assert "return_sha256" in kept and len(kept["return_sha256"]) == 64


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
    assert "BRIEF.md is not the brief the manifest names" in facts.manifest_problems(folder)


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
    assert facts.run(_fake("says_text", lambda f, a: "12"), [good])[0].verdict == "error"
    with pytest.raises(SystemExit, match="check_facts"):
        facts.checker("adapters.typed_reader")          # a checker for prose has no row here


def test_a_recorded_result_counts_only_for_the_case_it_was_given():
    cases = facts.load()
    record = facts.as_record(_fake("flags_nothing", lambda f, a: []))
    assert len(facts.from_record(record, cases)) == len(cases) and len(record["sha256"]) == 64
    assert record["sha256"] == hashlib.sha256(json.dumps(record["cases"], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    record["cases"][cases[0].id]["stamp"] = "000000000000"
    assert len(facts.from_record(record, cases)) == len(cases) - 1


def test_the_committed_page_is_what_the_code_builds_and_it_has_no_numbers_for_a_checker_that_has_not_run():
    assert facts.BUILT.read_text(encoding="utf-8") == facts.text()
    page = facts.text()
    assert not facts.recorded(), "when a run is recorded, this test is rewritten with it"
    assert "No numbers yet for:" in page and "| Checker |" not in page
    assert "never added together" in page and "weaker than labels by a second person" in page
    assert "%" not in page.replace("%2", ""), "counts, never a rate"
    assert "\u2014" not in page and "\u2013" not in page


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
    adapter = (core.ROOT / "adapters" / "pmo_facts.py").read_text(encoding="utf-8")
    assert "steering.check(answer, facts, full_pack=False)" in adapter and "json.dumps" not in adapter, "the facts go in as they are"
    assert "except" not in adapter, "a crash is shown as a crash"
    assert "adapters.pmo_facts" in facts.NOT_RUN


def test_what_is_expected_to_fail_was_written_down_before_any_run():
    text = (facts.CASES / "EXPECTED.md").read_text(encoding="utf-8")
    assert "before the check has been run" in text and "2027-01-01" in text and not facts.recorded()
