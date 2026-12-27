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
    assert "secrets." not in workflow and "contents: read" in workflow


def test_the_picture_shows_what_the_command_prints_today():
    import subprocess
    done = subprocess.run([sys.executable, str(core.ROOT / "tools" / "demo_gif.py"), "--check"], capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stdout
    assert (core.ROOT / "docs" / "demo.gif").stat().st_size > 10_000
