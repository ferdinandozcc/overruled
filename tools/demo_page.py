"""Build docs/index.html: the cases one at a time, what each checker did with them, and the counts.

    python tools/demo_page.py            # rebuild docs/index.html
    python tools/demo_page.py --check    # fail if docs/index.html is not what the code builds now

Every count and every verdict on the page comes from overruled/table.py and overruled/core.py, the code that builds
the table in the README. The tables are the same text, turned into HTML here. The page calls no model and asks no
other host for anything. It is a tool for the page, never imported by the package.
"""
from __future__ import annotations

import base64
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from overruled import core, table

PAGE = ROOT / "docs" / "index.html"
TEMPLATE = Path(__file__).with_name("demo_page.html")
FONT = ROOT / "tools" / "fonts" / "schibsted-grotesk.woff2"
FIRST = ("13-currency-changed", "11-thousands-with-a-space", "36-support-amount-of-another-order")  # shown first, my choice
GUIDE = (  # the steps under "Start here". `every` is what each checker has to have done for the step's words to be true
    {"t": "Make the call on one answer", "open": FIRST[0], "fresh": True, "look": "#ask"},
    {"t": "See what each checker did with it", "open": FIRST[0], "show": True, "look": "#ruling .calls"},
    {"t": "A right answer every checker here flagged", "open": FIRST[1], "show": True, "look": "#ruling .calls",
     "every": "false alarm"},
    {"t": "A wrong answer every checker here passed", "open": FIRST[2], "show": True, "look": "#ruling .calls",
     "every": "missed"},
    {"t": "See where a check sits in an agent", "look": "#agent h2"},
    {"t": "Read the counts", "look": "#counts h2"},
    {"t": "Run it on your own check", "look": "#run h2"},
)
SHOULD = {"right": "A right answer. A check should let it pass.", "wrong": "A wrong answer. A check should flag it."}
LINK = re.compile(r"\[([^\]]+)\]\((https://[^)\s]+)\)")


# ---- the README's own tables, as HTML --------------------------------------------------------------------------------

def inline(text: str) -> str:
    """One line of the README's Markdown: links, bold and code. Everything else is shown as written."""
    out = html.escape(text, quote=False)
    out = LINK.sub(lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", out)


def as_html(markdown: str) -> str:
    """Paragraphs, lists and tables, which is all table.py writes."""
    out = []
    for block in markdown.strip().split("\n\n"):
        lines = block.strip().split("\n")
        loose = [ln for ln in lines if not ln.startswith(("|", "- "))]
        rows = [ln for ln in lines if ln.startswith("|")]
        items = [ln[2:] for ln in lines if ln.startswith("- ")]
        out += [f"<p>{inline(ln)}</p>" for ln in loose]
        if rows:
            cells = [[c.strip() for c in ln.strip("|").split("|")] for ln in rows if not set(ln) <= set("|-: ")]
            head = "".join(f'<th scope="col">{inline(c)}</th>' for c in cells[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in cells[1:])
            out.append(f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(item)}</li>" for item in items) + "</ul>")
    return "\n".join(out)


def counts() -> str:
    parts = [table.summary(), table.legend(), table.in_groups(), table.fresh(), table.in_scope(), table.notes(),
             table.not_run()]
    return "\n".join(as_html(part) for part in parts if part)


# ---- the cases, with what each checker did ---------------------------------------------------------------------------

def _named(name: str) -> tuple[str, str]:
    found = LINK.fullmatch(name)
    return (found.group(1), found.group(2)) if found else (name, "")


def checkers() -> list[dict]:
    out = []
    for name, version, _, where, _ in table.entries():
        plain, home = _named(name)
        when, run = _named(where)
        out.append({"name": plain, "home": home, "version": version, "when": when, "run": run})
    return out


def marked(answer: str, token: str) -> list[list]:
    """The answer in pieces, each with whether it is the token in question. A token written in several places,
    such as the marks of a list, is marked piece by piece."""
    wanted = [token] if token in answer else [piece for piece in token.split() if piece in answer]
    out, rest = [], answer
    for piece in wanted:
        before, found, rest = rest.partition(piece)
        if not found:                       # the pieces are not in this order: leave the rest as written
            rest = before
            break
        out += [[before, False], [piece, True]]
    return [part for part in [*out, [rest, False]] if part[0]]


def data() -> dict:
    cases = core.load()
    columns = [({r.case.id: r for r in results}, outside) for _, _, results, _, outside in table.entries()]
    rows = []
    for case in cases:
        number, _, rest = case.id.partition("-")
        calls = []
        for results, outside in columns:
            r = results.get(case.id)
            calls.append({"word": "not run", "tone": "muted", "flagged": [], "error": "", "aim": outside.get(case.id, "")}
                         if r is None else
                         {"word": table.cell(r), "tone": "good" if r.verdict == "ok" else "bad",
                          "flagged": list(r.flagged), "error": r.error, "aim": outside.get(case.id, "")})
        rows.append({"id": case.id, "n": int(number), "title": rest.replace("-", " ").capitalize(),
                     "language": {"en": "English", "es": "Spanish"}[case.language], "is": case.answer_is,
                     "should": SHOULD[case.answer_is], "source": case.source, "material": list(case.material),
                     "answer": marked(case.answer, case.token), "token": case.token, "kind": case.token_is, "why": case.why,
                     "origin": case.origin, "calls": calls})
    ids = [row["id"] for row in rows]
    missing = [name for name in FIRST if name not in ids]
    if missing:
        raise SystemExit(f"tools/demo_page.py shows {missing} first, and no case has that name")
    order = [ids.index(name) for name in FIRST] + [i for i, name in enumerate(ids) if name not in FIRST]
    for step in GUIDE:                      # a step never says more than the results do
        words = {call["word"] for call in rows[ids.index(step["open"])]["calls"]} if "every" in step else set()
        if words - {step.get("every")}:
            raise SystemExit(f"tools/demo_page.py: the step \"{step['t']}\" is no longer true of {step['open']}, "
                             f"where the checkers gave {sorted(words)}")
    guide = [{key: value for key, value in step.items() if key != "every"} for step in GUIDE]
    return {"cases": rows, "checkers": checkers(), "order": order, "guide": guide}


def render() -> str:
    found = data()
    payload = json.dumps(found, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    page = TEMPLATE.read_text(encoding="utf-8")
    own, reader = core.counts(list(table.own())), core.checker("adapters.typed_reader").SOURCE
    fills = (("/*FONT*/", base64.b64encode(FONT.read_bytes()).decode("ascii")), ("/*DATA*/", payload),
             ("<!--COUNTS-->", counts()), ("{{cases}}", str(len(found["cases"]))),
             ("{{checkers}}", str(len(found["checkers"]))),
             # the author's own reader, for the part of the page on where a check sits in an agent
             ("{{own_alarms}}", str(own["false_alarms"])), ("{{own_right}}", str(own["right"])),
             ("{{own_missed}}", str(own["missed"])), ("{{own_wrong}}", str(own["wrong"])),
             ("{{reader_commit}}", reader["commit"][:7]), ("{{reader_path}}", reader["path"]))
    for token, value in fills:
        if token not in page:
            raise SystemExit(f"tools/demo_page.html has lost {token}")
        page = page.replace(token, value)
    return page


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    text = render()
    if "--check" in argv:
        if not PAGE.exists() or PAGE.read_text(encoding="utf-8") != text:
            print("docs/index.html is not what the code builds. Run python tools/demo_page.py")
            return 1
        return 0
    PAGE.write_text(text, encoding="utf-8")
    (PAGE.parent / ".nojekyll").write_text("", encoding="utf-8")
    print(PAGE.relative_to(ROOT), PAGE.stat().st_size // 1024, "KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
