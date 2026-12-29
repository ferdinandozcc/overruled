"""The author's reader is the file at one named commit of the Agents repository, and the page and README say so."""
import importlib.util
import json
import re

import pytest

from overruled import core, table

ROOT = core.ROOT


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sync, demo_page = _load("sync_reader"), _load("demo_page")


def test_the_copy_of_the_reader_is_the_file_its_record_names():
    assert sync.problems() == [] and sync.main(["--check"]) == 0
    kept = sync.record()
    assert kept["repo"] == "https://github.com/ferdinandozcc/Agents" and kept["path"] == "evals/tokens.py"
    assert re.fullmatch(r"[0-9a-f]{40}", kept["commit"]) and kept["sha256"] == sync.digest(sync.COPY)


def test_a_copy_edited_here_or_a_record_that_names_nothing_fails_the_check(tmp_path, monkeypatch, capsys):
    edited = tmp_path / "reader.py"
    edited.write_bytes(sync.COPY.read_bytes() + b"\n# a fix made here and not in Agents\n")
    monkeypatch.setattr(sync, "COPY", edited)
    assert len(sync.problems()) == 1 and "is not the file" in sync.problems()[0] and sync.main(["--check"]) == 1
    assert "is not the file" in capsys.readouterr().out
    monkeypatch.undo()
    for change, said in (({"commit": "c108d95"}, "names no whole commit"), ({"repo": "https://example.com/other"}, "another repository"),
                         ({"path": "evals/other.py"}, "another repository or file")):
        record = tmp_path / "record.json"
        record.write_text(json.dumps({**sync.record(), **change}), encoding="utf-8")
        monkeypatch.setattr(sync, "RECORD", record)
        assert any(said in line for line in sync.problems()), change
        monkeypatch.undo()
    monkeypatch.setattr(sync, "RECORD", tmp_path / "none.json")
    assert sync.problems() == ["none.json is missing, so nothing says which commit the reader is"]


def test_the_reader_is_only_taken_from_a_commit(tmp_path, monkeypatch):
    import shutil
    import subprocess
    git, there = shutil.which("git") or "git", tmp_path / "Agents"
    (there / "evals").mkdir(parents=True)
    (there / "evals" / "tokens.py").write_text("def invented(a, b):\n    return []\n", encoding="utf-8")
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "c"]):
        subprocess.run([git, "-C", str(there), *cmd], check=True)
    monkeypatch.setattr(sync, "COPY", tmp_path / "copy.py")
    monkeypatch.setattr(sync, "RECORD", tmp_path / "record.json")
    kept = sync.take(there)
    assert (tmp_path / "copy.py").read_bytes() == (there / "evals" / "tokens.py").read_bytes()
    assert re.fullmatch(r"[0-9a-f]{40}", kept["commit"]) and sync.problems() == []
    (there / "evals" / "tokens.py").write_text("changed and not committed\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="not committed"):
        sync.take(there)


def test_the_table_names_the_commit_of_agents_the_reader_is():
    found = core.checker("adapters.typed_reader")
    assert found.VERSION == f"evals/tokens.py of Agents at {sync.record()['commit'][:7]}"
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"| {found.NAME} | {found.VERSION} |" in readme


def test_the_readme_opens_by_saying_it_is_connected_to_agents():
    top = (ROOT / "README.md").read_text(encoding="utf-8").split("<!-- table:start -->")[0]
    assert "**Connected to [Agents](https://github.com/ferdinandozcc/Agents).**" in top
    assert top.index("Connected to [Agents]") < top.index("Open the live demo") < top.index("![The command running")
    assert "Why this matters for an agent." in top and "Agents runs these cases on every change to it" in top


def test_the_page_shows_where_a_check_sits_in_an_agent_with_the_readers_own_counts():
    html, own = demo_page.render(), core.counts(list(table.own()))
    part = html[html.index('<section id="agent">'):html.index('<section id="counts"')]
    assert f"did that on {own['false_alarms']} of {own['right']} right answers" in part
    assert f"did that on {own['missed']} of {own['wrong']} wrong answers" in part
    assert f"<code>{sync.record()['commit'][:7]}</code>" in part and "<code>evals/tokens.py</code>" in part
    assert 'href="https://github.com/ferdinandozcc/Agents"' in part and "{{" not in html
    assert "Plain code, no model" in part and "The answer is held for a person" in part
    assert {"t": "See where a check sits in an agent", "look": "#agent h2"} in demo_page.data()["guide"]
