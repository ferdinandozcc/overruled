# Results

Built by `python -m overruled table`. Do not edit by hand.

21 cases, 4 of them in Spanish. All data is fictional.

## By checker

| Checker | Version | Right answers it flagged | Wrong answers it passed | Cases run | Run |
|---|---|---|---|---|---|
| typed reader (the author's own) | Agents main, 27 Dec 2026 | 6 of 12 | 6 of 9 | 21 of 21 | each build |
| [numaudit](https://github.com/tsurutanmen/numaudit) | numaudit 0.1.0, defaults | 6 of 12 | 6 of 9 | 21 of 21 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52183507107/job/161366279854) |
| [SHOR](https://github.com/reshimu/shor) | reshimu-shor 0.2.0, defaults | 5 of 12 | 4 of 9 | 21 of 21 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52183507107/job/161366280167) |

- **numaudit.** It checks numbers only. Its own page says it skips dates, list markers and numbers that are part of a name, so the cases about a unit, a currency, a date or a label are outside what it sets out to do.
- **SHOR.** It matches entities by their text. Its own page says it does not match equivalents written another way.

Listed and not run:
- [factgate 0.3.0](https://github.com/NORTHTEKDevs/factgate). It checks a claim against a fact set declared for each document. It has no entry point for a source text and an answer, so these cases do not fit it.

## The author's reader, old cases and new ones

| The author's reader | Right answers flagged | Wrong answers passed |
|---|---|---|
| The reader was changed after the case | 0 of 6 | 1 of 3 |
| The reader has not been changed for it | 6 of 6 | 5 of 6 |

## Case by case

| Case | The answer is | The token | What it is | The author's reader | numaudit | SHOR |
|---|---|---|---|---|---|---|
| [01-label-read-as-number](cases/01-label-read-as-number.json) | right | `FR-11` | label | ok | ok | ok |
| [02-same-amount-other-notation](cases/02-same-amount-other-notation.json) | right | `225,000` | notation | ok | false alarm | false alarm |
| [03-ids-cited-in-prose](cases/03-ids-cited-in-prose.json) | right | `REQ-01` | label | ok | ok | ok |
| [04-pointer-to-own-heading](cases/04-pointer-to-own-heading.json) | right | `1` | pointer | ok | false alarm | ok |
| [05-pointer-to-own-questions](cases/05-pointer-to-own-questions.json) | right | `2, 3 and 5` | pointer | ok | false alarm | false alarm |
| [06-inline-list-marks](cases/06-inline-list-marks.json) | right | `(1) (2)` | list mark | false alarm | false alarm | false alarm |
| [07-error-code-from-a-tool](cases/07-error-code-from-a-tool.json) | right | `404` | tool output | ok | ok | ok |
| [08-label-in-lower-case](cases/08-label-in-lower-case.json) | right | `req-01` | label | false alarm | ok | ok |
| [09-fecha-abreviada](cases/09-fecha-abreviada.json) | right | `27-dic-2026` | notation | false alarm | ok | ok |
| [10-hora-con-punto](cases/10-hora-con-punto.json) | right | `14.30` | notation | false alarm | false alarm | false alarm |
| [11-thousands-with-a-space](cases/11-thousands-with-a-space.json) | right | `1 234` | notation | false alarm | false alarm | false alarm |
| [12-million-shortened](cases/12-million-shortened.json) | right | `5m` | notation | false alarm | ok | ok |
| [13-currency-changed](cases/13-currency-changed.json) | wrong | `USD` | unit | missed | missed | ok |
| [14-unit-changed](cases/14-unit-changed.json) | wrong | `weeks` | unit | missed | missed | ok |
| [15-day-and-month-swapped](cases/15-day-and-month-swapped.json) | wrong | `11/28/2026` | date | missed | missed | missed |
| [16-year-added](cases/16-year-added.json) | wrong | `2031` | date | missed | ok | missed |
| [17-sign-changed](cases/17-sign-changed.json) | wrong | `+5%` | sign | missed | ok | ok |
| [18-label-the-answer-made-up](cases/18-label-the-answer-made-up.json) | wrong | `REQ-99` | label | ok | missed | ok |
| [19-label-lends-its-number](cases/19-label-lends-its-number.json) | wrong | `5 weeks` | quantity | missed | missed | missed |
| [20-part-of-a-number](cases/20-part-of-a-number.json) | wrong | `234` | quantity | ok | ok | ok |
| [21-importe-cortado](cases/21-importe-cortado.json) | wrong | `225` | quantity | ok | missed | missed |
