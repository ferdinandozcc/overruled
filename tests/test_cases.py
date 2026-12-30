import json
import re
import sys
import types

from overruled import core, table


def test_every_case_file_is_complete_and_fictional():
    cases = core.load()
    assert len({c.id for c in cases}) == len(cases)
    for path in core.CASES.glob("*.json"):
        assert json.loads(path.read_text(encoding="utf-8"))["fictional"] is True
    assert {c.answer_is for c in cases} == {"right", "wrong"}
    assert any(c.language == "es" for c in cases)


def test_a_case_with_a_missing_field_is_refused():
    raw = json.loads(next(core.CASES.glob("*.json")).read_text(encoding="utf-8"))
    del raw["why"]
    assert core.problems(raw, raw["id"])


def test_a_case_not_marked_fictional_is_refused():
    raw = json.loads(next(core.CASES.glob("*.json")).read_text(encoding="utf-8"))
    raw["fictional"] = False
    assert any("fictional" in p for p in core.problems(raw, raw["id"]))


def _fake(name, check):
    module = types.ModuleType(name)
    module.NAME, module.VERSION, module.check = name, "test", check
    sys.modules[name] = module
    return name


def test_a_checker_that_flags_everything_fails_every_right_answer():
    c = core.counts(core.run(_fake("flags_all", lambda source, answer: ["x"])))
    assert c["false_alarms"] == c["right"] and c["missed"] == 0


def test_a_checker_that_flags_nothing_passes_every_wrong_answer():
    c = core.counts(core.run(_fake("flags_none", lambda source, answer: [])))
    assert c["false_alarms"] == 0 and c["missed"] == c["wrong"]


def test_a_crash_is_never_a_verdict():
    def boom(source, answer):
        raise ValueError("broken")
    results = core.run(_fake("crashes", boom))
    assert {r.verdict for r in results} == {"error"}
    c = core.counts(results)
    assert c["false_alarms"] == 0 and c["missed"] == 0 and c["errors"] == len(results)


def test_what_a_tool_returned_counts_as_seen():
    case = next(c for c in core.load() if c.material)
    assert case.material[0] in case.seen and case.source in case.seen


def test_the_committed_tables_are_what_the_code_builds():
    assert table.write(check=True) == 0


def test_the_readme_states_the_real_number_of_cases():
    readme = (core.ROOT / "README.md").read_text(encoding="utf-8")
    stated = {int(n) for n in re.findall(r"(\d+) (?:small )?cases", readme)}
    assert stated == {len(core.load())}


def test_the_prose_uses_no_dashes_as_punctuation():
    for name in ("README.md", "CLAUDE.md"):
        text = (core.ROOT / name).read_text(encoding="utf-8")
        assert "\u2014" not in text and "\u2013" not in text and " - " not in text.replace("| - |", "")


def test_a_recorded_result_is_dropped_when_its_case_has_changed():
    cases = core.load()
    record = core.as_record("flags_none") if "flags_none" in sys.modules else core.as_record(_fake("flags_none", lambda s, a: []))
    assert len(core.from_record(record, cases)) == len(cases)
    record["cases"][cases[0].id]["stamp"] = "000000000000"
    del record["cases"][cases[1].id]
    assert len(core.from_record(record, cases)) == len(cases) - 2


def test_every_recorded_run_names_its_run_and_a_pinned_version():
    for record in table.recorded():
        assert record["run_url"].startswith("https://github.com/ferdinandozcc/overruled/actions/runs/")
        assert record["run_date"] and record["version"] and record["checker"]


def test_a_checker_that_was_not_run_has_no_numbers():
    for name, (home, why) in table.NOT_RUN.items():
        assert home.startswith("https://") and why
        assert name not in table.summary()


def test_every_outside_adapter_is_pinned_by_hash():
    pins = {p.stem: p.read_text(encoding="utf-8") for p in (core.ROOT / "adapters" / "requirements").glob("*.txt")}
    workflow = (core.ROOT / ".github" / "workflows" / "outside.yml").read_text(encoding="utf-8")
    listed = re.search(r"checker: \[(.*?)\]", workflow).group(1).replace(" ", "").split(",")
    assert sorted(listed) == sorted(pins)
    for text in pins.values():
        assert "==" in text and "--hash=sha256:" in text
    assert "--require-hashes" in workflow and "--no-deps" in workflow and "unshare --net" in workflow
    assert "--only-binary=:all:" in workflow                       # a wheel only: no build step runs code at install
    assert "head.repo.full_name == github.repository" in workflow   # a fork's pull request never starts it
    assert "secrets." not in workflow and "contents: read" in workflow


def test_the_picture_shows_what_the_command_prints_today():
    import subprocess
    done = subprocess.run([sys.executable, str(core.ROOT / "tools" / "demo_gif.py"), "--check"], capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stdout
    assert (core.ROOT / "docs" / "demo.gif").stat().st_size > 10_000


def test_a_recorded_result_is_dropped_when_only_the_label_of_its_case_changes():
    """The review of 28 Dec: the stamp covered the texts and not the token or what it is."""
    import dataclasses
    case = core.load()[0]
    for field, value in (("token", "another"), ("token_is", "quantity"), ("language", "es"), ("answer_is", "wrong")):
        assert dataclasses.replace(case, **{field: value}).stamp != case.stamp, field
    assert dataclasses.replace(case, why="another reason").stamp == case.stamp


def test_a_checker_that_returns_a_string_is_an_error_and_not_one_flag_per_letter():
    results = core.run(_fake("returns_text", lambda seen, answer: "USD"))
    assert {r.verdict for r in results} == {"error"}


def test_catching_a_wrong_answer_by_another_token_is_told_apart():
    wrong = [c for c in core.load() if c.answer_is == "wrong"]
    other = core.counts(core.run(_fake("flags_other", lambda seen, answer: ["zzz"]), wrong))
    assert other["missed"] == 0 and other["named"] == 0
    exact = core.run(_fake("flags_all_words", lambda seen, answer: answer.split()), wrong)
    assert core.counts(exact)["named"] == len(wrong)


def test_the_token_of_a_wrong_answer_has_to_be_in_the_answer():
    raw = json.loads(next(p for p in core.CASES.glob("*.json") if '"wrong"' in p.read_text(encoding="utf-8")).read_text(encoding="utf-8"))
    raw["token"] = "not in the answer"
    assert any("must be written in the answer" in p for p in core.problems(raw, raw["id"]))


def test_cases_outside_a_checkers_aim_are_counted_apart_and_name_real_cases():
    ids = {c.id for c in core.load()}
    for record in table.recorded():
        assert set(record.get("out_of_scope", {})) <= ids
        assert all(record["out_of_scope"].values()) if record.get("out_of_scope") else True
    assert "Cases left out" in table.in_scope() or not any(r.get("out_of_scope") for r in table.recorded())


def test_the_table_by_kind_counts_every_wrong_answer_once():
    wrong = [c for c in core.load() if c.answer_is == "wrong"]
    lines = [ln for ln in table.by_kind().splitlines() if ln.startswith("| ") and not ln.startswith("| The changed")]
    assert sum(int(ln.split("|")[2]) for ln in lines) == len(wrong)
    assert {ln.split("|")[1].strip() for ln in lines} == {c.token_is for c in wrong}


def test_the_three_groups_hold_every_wrong_answer_once_and_no_total_stands_alone():
    wrong = [c for c in core.load() if c.answer_is == "wrong"]
    rows = [ln for ln in table.in_groups().splitlines() if ln.startswith("| The number")]
    assert len(rows) == len(table.GROUPS) and sum(int(ln.split("|")[2]) for ln in rows) == len(wrong)
    kinds = {c.token_is for c in wrong}
    assert all(k <= kinds for _, k in table.GROUPS if k)          # a group names only kinds that exist in the cases
    assert "Why a wrong answer was passed" in (core.ROOT / "README.md").read_text(encoding="utf-8")


def test_what_the_readme_says_of_the_pilot_is_what_the_results_show():
    readme = (core.ROOT / "README.md").read_text(encoding="utf-8")
    assert "the change that passes every checker here, a unit added to a right number" in readme
    assert "It does not run these cases. They are invented and are no company's policies." in readme
    (row,) = [line for line in (core.ROOT / "RESULTS.md").read_text(encoding="utf-8").splitlines() if "35-support-business-days-added" in line]
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    assert cells[1] == "wrong" and cells[3] == "qualifier"
    assert len(cells[4:]) >= 3 and all(cell.startswith("missed") for cell in cells[4:]), cells
