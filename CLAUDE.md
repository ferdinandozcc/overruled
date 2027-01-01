# CLAUDE.md

Only what isn't obvious from the code. Each rule ends with the code or test that enforces it, and
`tests/test_house_rules.py` fails if one of those references disappears.

- Code computes every number in the README and in RESULTS.md. Never type one. `overruled/table.py::write` `tests/test_cases.py::test_the_committed_tables_are_what_the_code_builds` `tests/test_cases.py::test_the_readme_states_the_real_number_of_cases`
- Fictional data only, and every case says so. No real company, person or document. `overruled/core.py::problems` `tests/test_cases.py::test_a_case_not_marked_fictional_is_refused`
- A label is a person's call. A coding agent may add a case a person asked for. It never changes `answer_is`, `token_is` or `reader_changed_after` on an existing case to make a checker look better. `tests/test_cases.py::test_every_case_file_is_complete_and_fictional`
- A crash is never a verdict. A checker that fails to run shows as an error, never as a pass or a fail. `overruled/core.py::run` `tests/test_cases.py::test_a_crash_is_never_a_verdict`
- The core is standard library only. A checker's own dependencies stay in its adapter. `tests/test_house_rules.py::test_the_core_imports_only_the_standard_library`
- No package is installed or run to list another checker without a person saying yes to that checker by name. Another checker runs only in its own CI job, pinned by hash, with no secrets and the network off, and never on a developer machine. `tests/test_cases.py::test_every_outside_adapter_is_pinned_by_hash`
- `results/` holds each outside run as its CI job printed it, with the run it came from. A coding agent copies it from the job log and never changes a verdict in it. `overruled/core.py::from_record` `tests/test_cases.py::test_every_recorded_run_names_its_run_and_a_pinned_version` `tests/test_cases.py::test_a_recorded_result_is_dropped_when_its_case_has_changed`
- A checker that could not be run is listed with the reason and gets no numbers. `overruled/table.py::NOT_RUN` `tests/test_cases.py::test_a_checker_that_was_not_run_has_no_numbers`
- `docs/demo.gif` shows what the command prints today. `docs/demo.txt` is that text, and the check fails when it is stale. `tools/demo_gif.py::output` `tests/test_cases.py::test_the_picture_shows_what_the_command_prints_today`
- The author's reader is taken from one named commit of Agents, and the build fails when the copy differs. `tools/sync_reader.py::problems` `tests/test_reader_source.py::test_a_copy_edited_here_or_a_record_that_names_nothing_fails_the_check`
- Each checker's row is kept by the day it was recorded. `history/log.json` is written by `python -m overruled history --record --on <day>`, never by hand, no line is dated before the last one, and none is made up for a day nothing ran. `overruled/history.py::record` `tests/test_history.py::test_a_line_is_written_only_for_a_row_that_changed_and_only_with_a_day`
- `docs/index.html` is built by `python tools/demo_page.py`, never edited by hand. Every verdict on it comes from the code that builds the table, and a step of its guide never says more than the results do. `tools/demo_page.py::render` `tests/test_demo_page.py::test_the_committed_page_is_what_the_code_builds_today` `tests/test_demo_page.py::test_a_step_that_says_more_than_the_results_do_stops_the_build`
- The cases in `facts_cases/` are a set of their own, for checkers that read structured facts, and are never added to the 38. A model drafted them, and a case is kept only where its label and the owner's label agree. Nobody edits one. A checker runs on them only in its own job, which a person starts, and its record is copied from the job log and never changed. `overruled/facts.py::manifest_problems` `overruled/facts.py::record_problems` `tests/test_facts.py::test_a_case_is_kept_only_where_the_two_labels_agree` `tests/test_facts.py::test_the_two_sets_are_never_in_one_table` `tests/test_facts.py::test_a_record_changed_after_the_job_printed_it_stops_the_build`
- The prose uses no dashes as punctuation. `tests/test_cases.py::test_the_prose_uses_no_dashes_as_punctuation`

Done means `ruff check .`, `python -m pytest -q`, `python tools/sync_reader.py --check`, `python -m overruled history --check`, `python -m overruled table --check`, `python -m overruled facts table --check`, `python tools/demo_gif.py --check` and `python tools/demo_page.py --check` pass. `.github/workflows/ci.yml`

`tools/guard.py` is wired as a Claude Code hook (`.claude/settings.json`). It refuses a change to a case that exists,
installing another checker on this machine, starting a workflow by hand, and edits to these rules, before they run.
It is a seatbelt, not a security boundary. `tools/guard.py::check` `tests/test_guard.py::test_a_case_that_exists_is_not_changed_and_a_new_one_is_let_through`
