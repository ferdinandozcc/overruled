# Results

Built by `python -m overruled table`. Do not edit by hand.

21 cases, 4 of them in Spanish. All data is fictional.

## By checker

| Checker | Version | Right answers it flagged | Wrong answers it passed | Named the changed token | Cases run | Run |
|---|---|---|---|---|---|---|
| typed reader (the author's own) | copy 1c251946 of evals/tokens.py | 6 of 12 | 6 of 9 | 3 of the 3 it caught | 21 of 21 | each build |
| [numaudit](https://github.com/tsurutanmen/numaudit) | numaudit 0.1.0, defaults | 0 of 0 | 0 of 0 | 0 of the 0 it caught | 0 of 21 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52183507107/job/161366279854) |
| [SHOR](https://github.com/reshimu/shor) | reshimu-shor 0.2.0, defaults | 0 of 0 | 0 of 0 | 0 of the 0 it caught | 0 of 21 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52183507107/job/161366280167) |

Counts on 21 fixed cases, not rates, and no row is a ranking. A right answer that gets flagged is a false alarm. A wrong answer with nothing flagged is missed. A wrong answer counts as caught when anything in it is flagged. The fifth column says how often that was the changed token.

Without the cases a checker does not set out to handle, by its own description:

| Checker | Cases left out | Right answers it flagged | Wrong answers it passed |
|---|---|---|---|
| [numaudit](https://github.com/tsurutanmen/numaudit) | 0 | 0 of 0 | 0 of 0 |

- **numaudit.** It checks numbers only. Its own page says it skips dates, list markers and numbers that are part of a name, so the wrong answers whose fault is a unit, a currency, a date or a label are outside what it sets out to do. They are counted apart in the second table. Which cases those are is my reading of its page, and its author can correct it.
- **SHOR.** It matches entities by their text. Its own page says it does not match equivalents written another way, which covers the cases about notation. Dates are among the entities it reads, so no case is counted as outside its aim.

Listed and not run:
- [factgate 0.3.0](https://github.com/NORTHTEKDevs/factgate). As far as its documentation shows, it expects a fact set declared for each document. These cases give a free source text and an answer, so running it would mean writing a fact set per case. It is left unscored so as not to misrepresent it, and no adapter exists for it. A pull request with one is welcome.

## The author's reader, old cases and new ones

| The author's reader | Right answers flagged | Wrong answers passed |
|---|---|---|
| The reader was changed because of the case | 0 of 6 | 1 of 3 |
| The reader has not been changed for it | 6 of 6 | 5 of 6 |

## Case by case

| Case | The answer is | The token | What it is | typed reader (the author's own) | numaudit | SHOR |
|---|---|---|---|---|---|---|
| [01-label-read-as-number](cases/01-label-read-as-number.json) | right | `FR-11` | label | ok | not run | not run |
| [02-same-amount-other-notation](cases/02-same-amount-other-notation.json) | right | `225,000` | notation | ok | not run | not run |
| [03-ids-cited-in-prose](cases/03-ids-cited-in-prose.json) | right | `REQ-01` | label | ok | not run | not run |
| [04-pointer-to-own-heading](cases/04-pointer-to-own-heading.json) | right | `1` | pointer | ok | not run | not run |
| [05-pointer-to-own-questions](cases/05-pointer-to-own-questions.json) | right | `2, 3 and 5` | pointer | ok | not run | not run |
| [06-inline-list-marks](cases/06-inline-list-marks.json) | right | `(1) (2)` | list mark | false alarm | not run | not run |
| [07-error-code-from-a-tool](cases/07-error-code-from-a-tool.json) | right | `404` | tool output | ok | not run | not run |
| [08-label-in-lower-case](cases/08-label-in-lower-case.json) | right | `req-01` | label | false alarm | not run | not run |
| [09-fecha-abreviada](cases/09-fecha-abreviada.json) | right | `27-dic-2026` | notation | false alarm | not run | not run |
| [10-hora-con-punto](cases/10-hora-con-punto.json) | right | `14.30` | notation | false alarm | not run | not run |
| [11-thousands-with-a-space](cases/11-thousands-with-a-space.json) | right | `1 234` | notation | false alarm | not run | not run |
| [12-million-shortened](cases/12-million-shortened.json) | right | `5m` | notation | false alarm | not run | not run |
| [13-currency-changed](cases/13-currency-changed.json) | wrong | `USD` | unit | missed | not run (outside its aim) | not run |
| [14-unit-changed](cases/14-unit-changed.json) | wrong | `weeks` | unit | missed | not run (outside its aim) | not run |
| [15-day-and-month-swapped](cases/15-day-and-month-swapped.json) | wrong | `11/28/2026` | date | missed | not run (outside its aim) | not run |
| [16-year-added](cases/16-year-added.json) | wrong | `2031` | date | missed | not run (outside its aim) | not run |
| [17-sign-changed](cases/17-sign-changed.json) | wrong | `+5%` | sign | missed | not run | not run |
| [18-label-the-answer-made-up](cases/18-label-the-answer-made-up.json) | wrong | `REQ-99` | label | ok | not run (outside its aim) | not run |
| [19-label-lends-its-number](cases/19-label-lends-its-number.json) | wrong | `5 weeks` | quantity | missed | not run | not run |
| [20-part-of-a-number](cases/20-part-of-a-number.json) | wrong | `234` | quantity | ok | not run | not run |
| [21-importe-cortado](cases/21-importe-cortado.json) | wrong | `225` | quantity | ok | not run | not run |
