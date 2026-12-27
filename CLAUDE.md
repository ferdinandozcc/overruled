# CLAUDE.md

Only what isn't obvious from the code. Each rule ends with the code or test that enforces it, and
`tests/test_house_rules.py` fails if one of those references disappears.

- Code computes every number in the README and in RESULTS.md. Never type one. `overruled/table.py::write` `tests/test_cases.py::test_the_committed_tables_are_what_the_code_builds` `tests/test_cases.py::test_the_readme_states_the_real_number_of_cases`
- Fictional data only, and every case says so. No real company, person or document. `overruled/core.py::problems` `tests/test_cases.py::test_a_case_not_marked_fictional_is_refused`
- A label is a person's call. A coding agent may add a case a person asked for. It never changes `answer_is`, `token_is` or `reader_changed_after` on an existing case to make a checker look better. `tests/test_cases.py::test_every_case_file_is_complete_and_fictional`
- A crash is never a verdict. A checker that fails to run shows as an error, never as a pass or a fail. `overruled/core.py::run` `tests/test_cases.py::test_a_crash_is_never_a_verdict`
- The core is standard library only. A checker's own dependencies stay in its adapter. `tests/test_house_rules.py::test_the_core_imports_only_the_standard_library`
- No package is installed or run to list another checker without a person saying yes to that checker by name.
- The prose uses no dashes as punctuation. `tests/test_cases.py::test_the_prose_uses_no_dashes_as_punctuation`

Done means `ruff check .`, `python -m pytest -q` and `python -m overruled table --check` pass. `.github/workflows/ci.yml`
