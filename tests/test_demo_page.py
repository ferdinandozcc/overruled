"""The demo page is built by code from the cases and the recorded runs. Nothing on it is typed by hand."""
import json
import re
import sys

import pytest

from overruled import core, table

sys.path.insert(0, str(core.ROOT / "tools"))
import demo_page

HTML = demo_page.render()            # built here, so these tests judge the code and not the copy in docs/
BLOCK = re.search(r'<script id="data" type="application/json">(.*?)</script>', HTML, re.DOTALL).group(1)
DATA = json.loads(BLOCK)


def test_the_committed_page_is_what_the_code_builds_today():
    same = demo_page.PAGE.read_text(encoding="utf-8") == HTML      # compared here, so a stale page prints no huge diff
    assert same, "docs/index.html is stale, run python tools/demo_page.py"
    assert demo_page.main(["--check"]) == 0
    assert (core.ROOT / "docs" / ".nojekyll").exists()


def test_a_page_that_is_stale_or_missing_fails_the_check(tmp_path, monkeypatch):
    page = tmp_path / "index.html"
    monkeypatch.setattr(demo_page, "PAGE", page)
    assert demo_page.main(["--check"]) == 1
    page.write_text(HTML.replace("38", "39", 1), encoding="utf-8")
    assert demo_page.main(["--check"]) == 1
    page.write_text(HTML, encoding="utf-8")
    assert demo_page.main(["--check"]) == 0


def test_the_page_holds_every_case_once_and_says_what_the_case_file_says():
    cases = core.load()
    assert [row["id"] for row in DATA["cases"]] == [c.id for c in cases]
    assert sorted(DATA["order"]) == list(range(len(cases)))
    for row, case in zip(DATA["cases"], cases, strict=True):
        assert (row["is"], row["source"], row["token"], row["kind"], row["why"]) == (
            case.answer_is, case.source, case.token, case.token_is, case.why)
        assert "".join(text for text, _ in row["answer"]) == case.answer          # marking loses no letter
        assert row["should"] == demo_page.SHOULD[case.answer_is]
    assert f"{len(cases)} small cases" in HTML and f"what {len(table.entries())} checkers did" in HTML


def test_the_token_of_every_wrong_answer_is_marked_in_it():
    for row in DATA["cases"]:
        marks = [text for text, on in row["answer"] if on]
        assert marks == [row["token"]] if row["is"] == "wrong" else all(m in row["token"] for m in marks), row["id"]
    assert demo_page.marked("Do (1) this and (2) that.", "(1) (2)") == [
        ["Do ", False], ["(1)", True], [" this and ", False], ["(2)", True], [" that.", False]]
    assert demo_page.marked("Nothing to mark here.", "404") == [["Nothing to mark here.", False]]


def test_every_verdict_on_the_page_is_the_one_in_the_case_by_case_table():
    lines = {ln.split("](")[0][3:]: ln for ln in (core.ROOT / "RESULTS.md").read_text(encoding="utf-8").splitlines()
             if ln.startswith("| [")}
    for i, (_, _, results, _, outside) in enumerate(table.entries()):
        by = {r.case.id: r for r in results}
        for row in DATA["cases"]:
            call, r = row["calls"][i], by.get(row["id"])
            assert call["word"] == (table.cell(r) if r else "not run")
            assert call["flagged"] == (list(r.flagged) if r else [])
            assert call["tone"] == ("muted" if r is None else "good" if r.verdict == "ok" else "bad")
            assert call["aim"] == outside.get(row["id"], "")
            assert call["word"] in lines[row["id"]]
    assert [who["name"] for who in DATA["checkers"]] == [n.split("]")[0].lstrip("[") for n, *_ in table.entries()]


def test_the_counts_on_the_page_are_the_tables_of_the_readme():
    assert demo_page.counts() in HTML
    readme = (core.ROOT / "README.md").read_text(encoding="utf-8")
    for line in table.summary().splitlines()[2:]:
        assert line in readme
        for cell in re.findall(r"\d+ of (?:the )?\d+", line):
            assert f">{cell}" in HTML, cell
    assert table.legend() in HTML and "Listed and not run" in HTML


def test_the_tables_are_turned_into_html_as_written_and_nothing_else():
    assert demo_page.inline("a <b> & `c` **d** [e](https://example.org/x)") == (
        'a &lt;b&gt; &amp; <code>c</code> <strong>d</strong> <a href="https://example.org/x">e</a>')
    assert demo_page.inline("[e](javascript:alert(1))") == "[e](javascript:alert(1))"
    built = demo_page.as_html("One line.\n\n| A | B |\n|---|---|\n| 1 of 2 | x |\n\n- first\n- second")
    assert built.count("<tr>") == 2 and "<td>1 of 2</td>" in built and "---" not in built
    assert "<p>One line.</p>" in built and "<li>second</li>" in built


def test_the_page_stands_alone_and_shows_a_link_preview():
    assert "<script src" not in HTML and "<link " not in HTML and "@import" not in HTML
    assert "<iframe" not in HTML and "<img" not in HTML
    assert not re.search(r"url\((?!data:)", HTML)                     # only the font, and it is inside the page
    assert "</" not in BLOCK                                          # a case cannot close the data block early
    for tag in ('property="og:title"', 'property="og:description"', 'name="twitter:card"',
                'property="og:image" content="https://ferdinandozcc.github.io/overruled/preview.png"'):
        assert tag in HTML, tag
    assert (core.ROOT / "docs" / "preview.png").stat().st_size > 10_000
    for left in ("/*DATA*/", "/*FONT*/", "<!--COUNTS-->", "{{"):
        assert left not in HTML, left


def test_the_page_says_the_data_is_invented_and_that_no_model_is_called():
    assert "Every company and figure here is invented." in HTML
    assert "Demo with fictional data · Ferdinando ZCC" in HTML
    assert "No model is called to build this page or to show it." in HTML
    assert "no row is a ranking" in HTML


def test_the_cases_shown_first_exist_and_a_made_up_one_stops_the_build(monkeypatch):
    ids = [row["id"] for row in DATA["cases"]]
    assert [ids[i] for i in DATA["order"][:len(demo_page.FIRST)]] == list(demo_page.FIRST)
    monkeypatch.setattr(demo_page, "FIRST", ("00-no-such-case",))
    with pytest.raises(SystemExit):
        demo_page.data()


def test_the_page_prose_uses_no_dashes_as_punctuation():
    text = demo_page.TEMPLATE.read_text(encoding="utf-8")
    assert "\u2014" not in text and "\u2013" not in text
    visible = re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.DOTALL)
    assert " - " not in re.sub(r"<[^>]+>", " ", visible)


def test_the_readme_sends_a_reader_to_the_live_page():
    readme = (core.ROOT / "README.md").read_text(encoding="utf-8")
    assert "https://ferdinandozcc.github.io/overruled/" in readme.split("<!-- table:start -->")[0]


def test_every_step_of_the_guide_opens_a_case_that_exists_and_points_at_something_on_the_page():
    ids = {row["id"] for row in DATA["cases"]}
    assert len(DATA["guide"]) == len(demo_page.GUIDE) >= 4
    for step in DATA["guide"]:
        assert step.get("open", next(iter(ids))) in ids and step["t"] and "every" not in step
        assert f'id="{step["look"].split()[0].lstrip("#")}"' in HTML, step["look"]
    assert 'aria-label="Start here"' in HTML and "Look here" in HTML


def test_a_step_that_says_more_than_the_results_do_stops_the_build(monkeypatch):
    lie = {"t": "A right answer no checker here flagged", "open": demo_page.FIRST[1], "look": "#ruling", "every": "ok"}
    monkeypatch.setattr(demo_page, "GUIDE", (lie,))
    with pytest.raises(SystemExit, match="no longer true"):
        demo_page.data()
    true = dict(lie, every="false alarm")
    monkeypatch.setattr(demo_page, "GUIDE", (true,))
    assert demo_page.data()["guide"] == [{k: v for k, v in true.items() if k != "every"}]


def test_a_catch_by_another_token_and_a_case_with_no_recorded_run_are_shown_as_what_they_are(monkeypatch):
    cases = core.load()
    wrong = next(c for c in cases if c.answer_is == "wrong")
    left_out = next(c for c in cases if c.id != wrong.id)
    results = [core.Result(wrong, ("zzz",))] + [core.Result(c, ()) for c in cases if c.id not in (wrong.id, left_out.id)]
    monkeypatch.setattr(table, "entries", lambda: [("made up", "v1", results, "each build", {left_out.id: "Not its job."})])
    monkeypatch.setattr(demo_page, "GUIDE", ())
    calls = {row["id"]: row["calls"][0] for row in demo_page.data()["cases"]}
    assert (calls[wrong.id]["word"], calls[wrong.id]["tone"]) == ("ok, by another token", "good")
    assert calls[left_out.id] == {"word": "not run", "tone": "muted", "flagged": [], "error": "", "aim": "Not its job."}


def test_a_case_that_holds_a_closing_tag_cannot_end_the_data_block(monkeypatch):
    nasty = {"cases": [{"source": "</script><b>bold</b>"}], "checkers": [], "order": [0], "guide": []}
    monkeypatch.setattr(demo_page, "data", lambda: nasty)
    page = demo_page.render()
    block = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.DOTALL).group(1)
    assert "</script><b>" not in page and json.loads(block) == nasty
