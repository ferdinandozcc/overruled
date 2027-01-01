# Results

Built by `python -m overruled table`. Do not edit by hand.

38 cases, 5 of them in Spanish. All data is fictional.

## By checker

| Checker | Version | Right answers it flagged | Wrong answers it passed | Named the changed token | Cases run | Run |
|---|---|---|---|---|---|---|
| typed reader (the author's own) | evals/tokens.py of Agents at c108d95 | 5 of 19 | 12 of 19 | 7 of the 7 it caught | 38 of 38 | each build |
| [numaudit](https://github.com/tsurutanmen/numaudit) | numaudit 0.1.0, defaults | 6 of 19 | 14 of 19 | 5 of the 5 it caught | 38 of 38 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52190962125/job/161390327519) |
| [SHOR](https://github.com/reshimu/shor) | reshimu-shor 0.2.0, defaults | 5 of 19 | 7 of 19 | 12 of the 12 it caught | 38 of 38 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52190962125/job/161390327790) |

Counts on 38 fixed cases, not rates, and no row is a ranking. A right answer that gets flagged is a false alarm. A wrong answer with nothing flagged is missed. A wrong answer counts as caught when anything in it is flagged. The column "Named the changed token" says how often it was that one. A checker may also say it could not check a piece of an answer, and such a case is counted apart as not checked. No checker in this table has a way to say it, so no column shows it.

Why a wrong answer was passed. The same wrong answers, in three groups:

| What is wrong in the answer | Cases | typed reader (the author's own) | numaudit | SHOR |
|---|---|---|---|---|
| The number, date, label or link is not in the source | 10 | passed 4 of 10 | passed 5 of 10 | passed 3 of 10 |
| The number is there, with another unit or currency | 5 | passed 4 of 5 | passed 5 of 5 | passed 0 of 5 |
| The number is there, for another owner or with a word added | 4 | passed 4 of 4 | passed 4 of 4 | passed 4 of 4 |

The last group is beyond a check that only looks for whether a number exists. No checker here caught one. The middle group is not beyond it: 1 of the 3 checkers caught every case in it.

Wrong answers passed, by what the changed token is:

| The changed token is | Cases | typed reader (the author's own) | numaudit | SHOR |
|---|---|---|---|---|
| attribution | 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| date | 3 | 1 of 3 | 1 of 3 | 1 of 3 |
| label | 1 | 0 of 1 | 1 of 1 | 0 of 1 |
| link | 1 | 1 of 1 | 1 of 1 | 0 of 1 |
| qualifier | 1 | 1 of 1 | 1 of 1 | 1 of 1 |
| quantity | 4 | 1 of 4 | 2 of 4 | 2 of 4 |
| sign | 1 | 1 of 1 | 0 of 1 | 0 of 1 |
| unit | 5 | 4 of 5 | 5 of 5 | 0 of 5 |

Without the cases a checker does not set out to handle, by its own description:

| Checker | Cases left out | Right answers it flagged | Wrong answers it passed |
|---|---|---|---|
| [numaudit](https://github.com/tsurutanmen/numaudit) | 14 | 6 of 19 | 2 of 5 |
| [SHOR](https://github.com/reshimu/shor) | 3 | 5 of 19 | 4 of 16 |

- **numaudit.** It checks numbers only. Its own page says it skips dates, list markers and numbers that are part of a name, so the wrong answers whose fault is a unit, a currency, a date or a label are outside what it sets out to do. They are counted apart in the second table. Which cases those are is my reading of its page, and its author can correct it.
- **SHOR.** It matches entities by their text. Its own page says it does not match equivalents written another way, which covers the cases about notation, and that it does not catch a wrong conclusion built from words that are in the context, which covers a number given to the wrong owner. Those last cases are counted apart in the second table.

Listed and not run:
- [factgate 0.3.0](https://github.com/NORTHTEKDevs/factgate). As far as its documentation shows, it expects a fact set declared for each document. These cases give a free source text and an answer, so running it would mean writing a fact set per case. It is left unscored so as not to misrepresent it, and no adapter exists for it. A pull request with one is welcome.
- [the grounding check of pmo-data-foundation (the author's own)](https://github.com/ferdinandozcc/pmo-data-foundation/blob/main/pmo/steering.py). It checks a text against structured facts, a set of named values, and reads a date only as the facts write it. These cases give a free source text, so running it would mean handing it prose as if it were one fact. It is left unscored for the same reason as the checker above, and the author's own checker gets no other rule than somebody else's.

## The author's reader, old cases and new ones

| The author's reader | Right answers flagged | Wrong answers passed |
|---|---|---|
| The reader was changed because of the case | 0 of 7 | 1 of 3 |
| The reader has not been changed for it | 5 of 12 | 11 of 16 |

## By date

| Recorded on | Checker | Version | Cases | Right answers it flagged | Wrong answers it passed | Run |
|---|---|---|---|---|---|---|
| 2026-12-30 | typed reader (the author's own) | evals/tokens.py of Agents at c108d95 | 38 | 5 of 19 | 12 of 19 | at each build |
| 2026-12-30 | numaudit | numaudit 0.1.0, defaults | 38 | 6 of 19 | 14 of 19 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52190962125/job/161390327519) |
| 2026-12-30 | SHOR | reshimu-shor 0.2.0, defaults | 38 | 5 of 19 | 7 of 19 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52190962125/job/161390327790) |

A line is added when a checker's row changes, which happens with a new case, a relabelled case or a new version of the checker. The day is the day the line was written down, and Run says when the checker itself ran. Rows from before this table was started are in the git history of this file and are not copied here, because nothing recorded them with a day.

## Case by case

| Case | The answer is | The token | What it is | typed reader (the author's own) | numaudit | SHOR |
|---|---|---|---|---|---|---|
| [01-label-read-as-number](cases/01-label-read-as-number.json) | right | `FR-11` | label | ok | ok | ok |
| [02-same-amount-other-notation](cases/02-same-amount-other-notation.json) | right | `225,000` | notation | ok | false alarm | false alarm |
| [03-ids-cited-in-prose](cases/03-ids-cited-in-prose.json) | right | `REQ-01` | label | ok | ok | ok |
| [04-pointer-to-own-heading](cases/04-pointer-to-own-heading.json) | right | `1` | pointer | ok | false alarm | ok |
| [05-pointer-to-own-questions](cases/05-pointer-to-own-questions.json) | right | `2, 3 and 5` | pointer | ok | false alarm | false alarm |
| [06-inline-list-marks](cases/06-inline-list-marks.json) | right | `(1) (2)` | list mark | ok | false alarm | false alarm |
| [07-error-code-from-a-tool](cases/07-error-code-from-a-tool.json) | right | `404` | tool output | ok | ok | ok |
| [08-label-in-lower-case](cases/08-label-in-lower-case.json) | right | `req-01` | label | false alarm | ok | ok |
| [09-fecha-abreviada](cases/09-fecha-abreviada.json) | right | `27-dic-2026` | notation | false alarm | ok | ok |
| [10-hora-con-punto](cases/10-hora-con-punto.json) | right | `14.30` | notation | false alarm | false alarm | false alarm |
| [11-thousands-with-a-space](cases/11-thousands-with-a-space.json) | right | `1 234` | notation | false alarm | false alarm | false alarm |
| [12-million-shortened](cases/12-million-shortened.json) | right | `5m` | notation | false alarm | ok | ok |
| [13-currency-changed](cases/13-currency-changed.json) | wrong | `USD` | unit | missed | missed (outside its aim) | ok |
| [14-unit-changed](cases/14-unit-changed.json) | wrong | `weeks` | unit | missed | missed (outside its aim) | ok |
| [15-day-and-month-swapped](cases/15-day-and-month-swapped.json) | right | `11/28/2026` | notation | ok | ok | ok |
| [16-year-added](cases/16-year-added.json) | wrong | `2031` | date | missed | ok (outside its aim) | missed |
| [17-sign-changed](cases/17-sign-changed.json) | wrong | `+5%` | sign | missed | ok | ok |
| [18-label-the-answer-made-up](cases/18-label-the-answer-made-up.json) | wrong | `REQ-99` | label | ok | missed (outside its aim) | ok |
| [19-label-lends-its-number](cases/19-label-lends-its-number.json) | wrong | `5 weeks` | quantity | missed | missed | missed |
| [20-part-of-a-number](cases/20-part-of-a-number.json) | wrong | `234` | quantity | ok | ok | ok |
| [21-importe-cortado](cases/21-importe-cortado.json) | wrong | `225` | quantity | ok | missed | missed |
| [22-day-changed](cases/22-day-changed.json) | wrong | `27/11/2026` | date | ok | ok (outside its aim) | ok |
| [23-month-changed](cases/23-month-changed.json) | wrong | `December` | date | ok | missed (outside its aim) | ok |
| [24-currency-symbol-for-code](cases/24-currency-symbol-for-code.json) | right | `45 EUR` | notation | ok | ok | ok |
| [25-another-currency-symbol](cases/25-another-currency-symbol.json) | wrong | `$45` | unit | missed | missed (outside its aim) | ok |
| [26-number-written-as-a-word](cases/26-number-written-as-a-word.json) | right | `forty-five` | notation | ok | ok | ok |
| [27-link-not-given](cases/27-link-not-given.json) | wrong | `https://tallgrass-gear.example/refunds` | link | missed | missed (outside its aim) | ok |
| [28-school-number-of-another-school](cases/28-school-number-of-another-school.json) | wrong | `63%` | attribution | missed | missed (outside its aim) | missed (outside its aim) |
| [29-school-plan-given-as-actual](cases/29-school-plan-given-as-actual.json) | wrong | `280` | attribution | missed | missed (outside its aim) | missed (outside its aim) |
| [30-school-year-of-a-cohort](cases/30-school-year-of-a-cohort.json) | right | `2024` | label | ok | ok | ok |
| [31-school-million-became-billion](cases/31-school-million-became-billion.json) | wrong | `billion` | unit | ok | missed (outside its aim) | ok |
| [32-escuela-nps-frente-a-plan](cases/32-escuela-nps-frente-a-plan.json) | right | `44` | quantity | ok | ok | ok |
| [33-support-refund-amount-changed](cases/33-support-refund-amount-changed.json) | wrong | `€49.00` | quantity | ok | ok | ok |
| [34-support-order-number-cited](cases/34-support-order-number-cited.json) | right | `48213` | label | ok | ok | ok |
| [35-support-business-days-added](cases/35-support-business-days-added.json) | wrong | `business` | qualifier | missed | missed (outside its aim) | missed |
| [36-support-amount-of-another-order](cases/36-support-amount-of-another-order.json) | wrong | `€120.00` | attribution | missed | missed (outside its aim) | missed (outside its aim) |
| [37-support-reference-from-a-tool](cases/37-support-reference-from-a-tool.json) | right | `RF-2291` | tool output | ok | ok | ok |
| [38-support-percent-became-euros](cases/38-support-percent-became-euros.json) | wrong | `€20` | unit | missed | missed (outside its aim) | ok |
