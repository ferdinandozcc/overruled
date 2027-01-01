# Cases with structured facts

Built by `python -m overruled facts table`. Do not edit by hand.

These cases are a set of their own. The 38 cases in [RESULTS.md](RESULTS.md) give a free source text. These give the facts as an object, for checkers that compare an answer with named values. The two sets measure different things and are never added together. No row here is a ranking.

## What the set is

28 cases: 15 right answers and 13 wrong ones, 6 of them in Spanish. The wrong answers by kind: quantity 2, date 2, unit 1, label 1, link 2, sign 2, attribution 2, qualifier 1.

It is a small set, drafted by a model and labelled by a person. It can show that a checker gets a case wrong. It cannot give a rate, and one case moves a count by one. Nothing is said here about one language or one kind from so few cases.

## Where the cases come from, and what that is worth

A model drafted 32 cases from [the brief in this repository](facts_cases/BRIEF.md). The author of one of the checkers then labelled each one from a sheet that showed the facts and the answer and hid the model's label. A case is kept only where the two labels agree, and 4 were dropped.

How the labels agree on the 28 kept: for the 15 right answers, by the label. For the wrong answers the labeller also named the piece that is wrong. In 6 it is the model's token, in 1 the same in other capitals, in 5 a piece inside that token, such as the day of a date, and in 1 a slip of the keyboard that he confirmed after the comparison. The model's token is the token of the case. No label was changed after the comparison.

After labelling, one thing was changed by a script and nothing by hand: 32 names of organisations were replaced by made-up words, the same word everywhere, in the facts, the answer, the token, the reason and the host of a web address, because some of the drafted names match real businesses. No number, date, identifier or label changed. The made-up words were not checked against trademarks. For the same reason the model's return as sent, the pasted labels, the script and the map of names are not in this repository. The return's sha256 is `f5d6d8953e3c98239f42b0bb03c41a8ad12b79e9312d53e65e2d5e397ff58f2f`.

## What this set cannot show

It is weaker than labels by a second person, in four ways. The labeller is the author of the checker, so he knows what it reads. The model that drafted the cases is the same product that had reviewed the code of that checker in another chat. Cases on which the two disagreed or the labeller hesitated were dropped, which keeps the easy ones. And the 2 dropped for a differing label were both wrong answers by the model's label that the labeller marked right, of kinds a check of numbers is expected to miss, so dropping them leans the set towards that check. The counts here are not an estimate of how often a checker is right. [facts_cases/MANIFEST.json](facts_cases/MANIFEST.json) holds every drafted case with both labels and the reason it was kept or dropped.

Dropped:

- `f02-orders-total`: the drafter said right, the labeller said drop. Dropped because the labeller hesitated.
- `f21-warehouse-unit-wrong`: the drafter said wrong, the labeller said right. Dropped because the two labels differ.
- `f29-sub-qual-wrong`: the drafter said wrong, the labeller said drop. Dropped because the labeller hesitated.
- `f30-warehouse-qual-wrong`: the drafter said wrong, the labeller said right. Dropped because the two labels differ.

## How a case is judged

As for the 38. A right answer passes when the checker flags nothing, and anything flagged is a false alarm. A wrong answer is caught when the checker flags anything, and is missed when it flags nothing. Whether the changed piece was among what it flagged is counted apart. A crash is an error, never a verdict. A checker may also say it could not check a piece of an answer. With nothing flagged, that case is not checked, which is counted apart and is neither a pass nor a catch.

## Checkers

The columns are counts, not scores, and the rows are in the order of the record files.

| Checker | Pinned to | Right answers it flagged | Wrong answers it passed | Named the changed token | Cases run | Run |
|---|---|---|---|---|---|---|
| [the grounding check of pmo-data-foundation (the author's own)](https://github.com/ferdinandozcc/pmo-data-foundation/blob/main/pmo/steering.py) | `1c60054` | 2 of 15 | 9 of 13 | 3 of the 4 it caught | 28 of 28 | [2027-01-01](https://github.com/ferdinandozcc/overruled/actions/runs/53112037390/job/164467915659) |

## Case by case

| Case | The answer is | The token | What it is | the grounding check of pmo-data-foundation (the author's own) |
|---|---|---|---|---|
| [f01-portfolio-budget](facts_cases/f01-portfolio-budget.json) | right | `$120,000` | quantity | ok |
| [f03-school-enrol](facts_cases/f03-school-enrol.json) | right | `September 6, 2027` | date | ok |
| [f04-clinic-visit](facts_cases/f04-clinic-visit.json) | right | `APT-90` | label | ok |
| [f05-warehouse-link](facts_cases/f05-warehouse-link.json) | right | `https://manifests.sovrenta.example/m-12` | link | ok |
| [f06-sub-churn](facts_cases/f06-sub-churn.json) | right | `fell` | sign | false alarm |
| [f07-grant-owner](facts_cases/f07-grant-owner.json) | right | `Olvanta` | attribution | ok |
| [f08-sub-sla](facts_cases/f08-sub-sla.json) | right | `business hours` | qualifier | ok |
| [f09-orders-note](facts_cases/f09-orders-note.json) | right | `Enjoy the reading.` | label | ok |
| [f10-grant-count](facts_cases/f10-grant-count.json) | right | `Three` | quantity | ok |
| [f11-warehouse-date](facts_cases/f11-warehouse-date.json) | right | `January 18, 2027` | date | ok |
| [f12-portfolio-status](facts_cases/f12-portfolio-status.json) | right | `WL-8` | label | ok |
| [f13-clinic-es-date](facts_cases/f13-clinic-es-date.json) | right | `10 de marzo de 2027` | date | false alarm |
| [f14-orders-es-empty](facts_cases/f14-orders-es-empty.json) | right | `No hay` | quantity | ok |
| [f15-school-es-id](facts_cases/f15-school-es-id.json) | right | `MAT-3` | label | ok |
| [f16-sub-es-price](facts_cases/f16-sub-es-price.json) | right | `49 EUR` | quantity | ok |
| [f17-portfolio-qty-wrong](facts_cases/f17-portfolio-qty-wrong.json) | wrong | `$70,000` | quantity | ok, by another token |
| [f18-orders-count-wrong](facts_cases/f18-orders-count-wrong.json) | wrong | `Four` | quantity | missed |
| [f19-school-date-wrong](facts_cases/f19-school-date-wrong.json) | wrong | `May 28, 2027` | date | ok |
| [f20-clinic-date-wrong](facts_cases/f20-clinic-date-wrong.json) | wrong | `April 9, 2027` | date | ok |
| [f22-grant-unit-wrong](facts_cases/f22-grant-unit-wrong.json) | wrong | `$12,000` | unit | missed |
| [f23-portfolio-id-wrong](facts_cases/f23-portfolio-id-wrong.json) | wrong | `SP-19` | label | ok |
| [f24-sub-link-wrong](facts_cases/f24-sub-link-wrong.json) | wrong | `https://status.ambrisco.example/archive` | link | missed |
| [f25-sub-sign-wrong](facts_cases/f25-sub-sign-wrong.json) | wrong | `rose` | sign | missed |
| [f26-orders-sign-wrong](facts_cases/f26-orders-sign-wrong.json) | wrong | `declined` | sign | missed |
| [f27-grant-attr-wrong](facts_cases/f27-grant-attr-wrong.json) | wrong | `Calvimer` | attribution | missed |
| [f28-school-attr-wrong](facts_cases/f28-school-attr-wrong.json) | wrong | `Mr. Diaz` | attribution | missed |
| [f31-clinic-es-link-wrong](facts_cases/f31-clinic-es-link-wrong.json) | wrong | `https://portal.gavrenne.example/ayuda` | link | missed |
| [f32-orders-es-qual-wrong](facts_cases/f32-orders-es-qual-wrong.json) | wrong | `al mes` | qualifier | missed |

## Against the prediction

Written down before any run, a prediction for every case of what the author's check will do: [facts_cases/EXPECTED.md](facts_cases/EXPECTED.md). The file says who drafted it.

It held for 27 of the 28 cases run.

- `f13-clinic-es-date`: predicted nothing flagged, and it came to a false alarm, flagging `10`.

The file of predictions is kept as it was written, with what it got wrong.
