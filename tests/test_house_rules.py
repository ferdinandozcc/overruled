"""Every rule in CLAUDE.md names the code or test that enforces it. This fails if one disappears."""
import ast
import re

from overruled import core


def test_every_reference_in_claude_md_exists():
    text = (core.ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    refs = re.findall(r"`([\w/.]+\.py)::(\w+)`", text)
    assert len(refs) >= 6
    for path, name in refs:
        tree = ast.parse((core.ROOT / path).read_text(encoding="utf-8"))
        names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        names |= {t.id for n in ast.walk(tree) if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
        assert name in names, f"{path}::{name} is named in CLAUDE.md and is gone"


def test_the_core_imports_only_the_standard_library():
    allowed = {"__future__", "functools", "hashlib", "argparse", "importlib", "json", "sys", "dataclasses", "pathlib", "overruled", "re", "typing"}
    for path in (core.ROOT / "overruled").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                assert all(a.name.split(".")[0] in allowed for a in node.names), path
            if isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] in allowed, path


def test_the_readme_a_visitor_sees_stays_short_and_the_rest_is_folded_not_gone():
    """What shows on GitHub before anything is opened has a ceiling in words, so that it cannot grow back. A folded
    part's label shows before a click and is counted. The detail is folded and still there."""
    import re
    from pathlib import Path

    from overruled import table

    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    seen, depth = [], 0
    for part in re.split(r"(<details>?|</details>)", readme):
        if part.startswith("<details"):
            depth += 1
        elif part == "</details>":
            depth -= 1
        elif depth == 0:
            seen.append(part)
        elif depth == 1:
            label = re.match(r"\s*<summary>(.*?)</summary>", part, re.DOTALL)
            seen.append(" " + re.sub(r"<[^>]+>", "", label.group(1)) + " " if label else "")
    shown = "".join(seen)
    assert depth == 0, "a folded part is opened and not closed"
    assert len(shown.split()) <= 1250, f"{len(shown.split())} words show before anything is opened. Fold the new part under The detail"
    for text in ("| Checker | Version |", "Why a wrong answer was passed", "## Try it", "## Run your own checker", "MIT licence", "What these counts cannot show"):
        assert text in shown, text
    for heading in ("## Limits", "## Add a case", "## How it is built", "Listed and not run:"):
        assert heading in readme and heading not in shown, heading
    for label in re.findall(r"<details>\s*<summary>(.*?)</summary>", readme, re.DOTALL):
        assert len(re.sub(r"<[^>]+>", "", label).split()) >= 2, "every folded part says what it holds"
    block = table.block()                                  # what the code builds, apart from the page it is written into
    assert block.count("<details>") == block.count("</details>") == 1 and block.index("<details>") > block.index("Why a wrong answer was passed")
