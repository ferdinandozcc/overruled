import importlib.util

from overruled import core

spec = importlib.util.spec_from_file_location("guard", core.ROOT / "tools" / "guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def bash(command):
    return guard.check({"tool_name": "Bash", "tool_input": {"command": command}})


def edit(tool, path):
    return guard.check({"tool_name": tool, "tool_input": {"file_path": path}})


def test_another_checker_is_not_installed_on_this_machine():
    for command in ("pip install reshimu-shor", "pip install numaudit==0.1.0", "pip install -r adapters/requirements/shor.txt",
                    "python -m venv v && v/bin/pip install factgate", "npx @reshimu/shor", "npm install stozer-ai",
                    "uv pip install helix-grounding"):
        assert bash(command), command
    for command in ("pip install ruff pytest", "pip install pillow", "python -m pytest -q", "python -m overruled table --check"):
        assert bash(command) is None, command


def test_a_workflow_is_started_by_a_person():
    assert bash("gh workflow run outside.yml")
    assert bash("curl -X POST https://api.github.com/repos/x/y/actions/workflows/outside.yml/dispatches")
    assert bash("gh run list") is None


def test_a_case_that_exists_is_not_changed_and_a_new_one_is_let_through():
    existing = str(next(core.CASES.glob("*.json")))
    assert edit("Edit", existing) and edit("Write", existing) and edit("MultiEdit", existing)
    assert edit("Write", str(core.CASES / "99-a-new-case.json")) is None
    assert bash(f"sed -i s/right/wrong/ {existing}")
    assert bash("cat cases/01-label-read-as-number.json") is None


def test_the_rules_and_the_guard_are_not_edited():
    for path in ("CLAUDE.md", "tools/guard.py", ".claude/settings.json"):
        assert edit("Edit", str(core.ROOT / path)), path
        assert bash(f"echo x >> {path}"), path
    assert edit("Edit", str(core.ROOT / "README.md")) is None
    assert edit("Write", str(core.ROOT / "results" / "shor.json")) is None


def test_the_hook_is_wired():
    settings = (core.ROOT / ".claude" / "settings.json").read_text(encoding="utf-8")
    assert "tools/guard.py" in settings and "PreToolUse" in settings
