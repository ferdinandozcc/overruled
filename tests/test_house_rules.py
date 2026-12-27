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
