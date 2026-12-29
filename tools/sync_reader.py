"""Take the author's reader from one named commit of github.com/ferdinandozcc/Agents, and prove the copy is that file.

The first row of the table is the reader in Agents, `evals/tokens.py`. This repository keeps a copy so the cases run with
nothing installed and no network. `adapters/typed_reader.source.json` names the commit the copy was taken at and the
hash of the file. `--check` fails when the copy is no longer that file, so nobody edits it here and the table never
shows a reader that exists nowhere else. Agents runs these same cases on every change to its reader.

    python tools/sync_reader.py --check            # the copy is the file the record names
    python tools/sync_reader.py --from ../Agents   # take the reader as it is at that checkout's commit
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COPY = ROOT / "adapters" / "_typed_reader_source.py"
RECORD = ROOT / "adapters" / "typed_reader.source.json"
REPO, THEIR_PATH = "https://github.com/ferdinandozcc/Agents", "evals/tokens.py"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def problems() -> list[str]:
    """What is wrong with the copy or its record. Nothing, when the copy is the file the record names."""
    if not RECORD.exists():
        return [f"{RECORD.name} is missing, so nothing says which commit the reader is"]
    kept, found = record(), []
    if kept.get("repo") != REPO or kept.get("path") != THEIR_PATH:
        found.append(f"{RECORD.name} names another repository or file than {REPO} {THEIR_PATH}")
    commit = str(kept.get("commit", ""))
    if len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit):
        found.append(f"{RECORD.name} names no whole commit")
    if kept.get("sha256") != digest(COPY):
        found.append(f"{COPY.name} is not the file {RECORD.name} names. It was edited here, or taken without the record. "
                     "Run python tools/sync_reader.py --from <a checkout of Agents>")
    return found


def take(checkout: Path) -> dict:
    """Copy the reader from a checkout of Agents, as it is at that checkout's commit."""
    git = shutil.which("git")
    if not git:
        raise SystemExit("git is needed to say which commit the reader is")

    def said(*args: str) -> str:
        return subprocess.run([git, "-C", str(checkout), *args], capture_output=True, text=True, check=True).stdout.strip()

    if said("status", "--porcelain", "--", THEIR_PATH):
        raise SystemExit(f"{checkout / THEIR_PATH} has changes that are not committed, so no commit names it")
    COPY.write_bytes((checkout / THEIR_PATH).read_bytes())
    kept = {"repo": REPO, "path": THEIR_PATH, "commit": said("rev-parse", "HEAD"), "sha256": digest(COPY)}
    RECORD.write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")
    return kept


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--from" in argv:
        kept = take(Path(argv[argv.index("--from") + 1]).resolve())
        print(f"The reader is {THEIR_PATH} at {kept['commit'][:7]} of {REPO}. Now run python -m overruled table, "
              "python tools/demo_gif.py and python tools/demo_page.py")
        return 0
    found = problems()
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
