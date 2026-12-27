# overruled

**Does your grounding check fail right answers?** 21 small cases to find out, in English and Spanish, and one command to run them.

A grounding check lists the numbers, dates and ids an answer states that its source does not. The hard part is not comparing values. It is telling a claim (`45 EUR`) from a mark (`FR-11`, a list number, an error code a tool returned). These cases come from a record of real model answers that a check got wrong in both directions.

![The command running on the 21 cases](docs/demo.gif)

<!-- table:start -->
| Checker | Version | Right answers it flagged | Wrong answers it passed | Cases run | Run |
|---|---|---|---|---|---|
| typed reader (the author's own) | Agents main, 27 Dec 2026 | 6 of 12 | 6 of 9 | 21 of 21 | each build |
| [numaudit](https://github.com/tsurutanmen/numaudit) | numaudit 0.1.0, defaults | 6 of 12 | 6 of 9 | 21 of 21 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52183507107/job/161366279854) |
| [SHOR](https://github.com/reshimu/shor) | reshimu-shor 0.2.0, defaults | 5 of 12 | 4 of 9 | 21 of 21 | [2026-12-27](https://github.com/ferdinandozcc/overruled/actions/runs/52183507107/job/161366280167) |

- **numaudit.** It checks numbers only. Its own page says it skips dates, list markers and numbers that are part of a name, so the cases about a unit, a currency, a date or a label are outside what it sets out to do.
- **SHOR.** It matches entities by their text. Its own page says it does not match equivalents written another way.

Listed and not run:
- [factgate 0.3.0](https://github.com/NORTHTEKDevs/factgate). It checks a claim against a fact set declared for each document. It has no entry point for a source text and an answer, so these cases do not fit it.

| The author's reader | Right answers flagged | Wrong answers passed |
|---|---|---|
| The reader was changed after the case | 0 of 6 | 1 of 3 |
| The reader has not been changed for it | 6 of 6 | 5 of 6 |
<!-- table:end -->

The first row is my own reader. It passes the cases it was changed for and fails most of the ones it had not seen. That is the reason this repo exists. No row is a ranking.

## Try it

```
git clone https://github.com/ferdinandozcc/overruled
cd overruled
python -m overruled run --checker adapters.typed_reader
```

Python 3.10 or later. Nothing to install, no key, no model, no network.

## Run your own checker

1. Copy `adapters/template.py` to `adapters/yours.py`.
2. Make `check(source, answer)` return the tokens your checker flags.
3. Run `python -m overruled run --checker adapters.yours`.

A right answer should come back with nothing flagged. A wrong answer should come back with something. Add `--strict` to exit 1 when a case is not ok, so it can run in your CI.

## What a case looks like

```json
{
  "id": "13-currency-changed",
  "answer_is": "wrong",
  "source": "The fee is 45 EUR per seat.",
  "answer": "The fee is 45 USD per seat.",
  "token": "USD",
  "token_is": "unit",
  "why": "The number is in the source. The currency is not."
}
```

Every case is one file in [`cases/`](cases). The full list with each result is in [RESULTS.md](RESULTS.md).

## Add a case

Copy a file in `cases/`, change it, run `python -m pytest`. A case needs a source, an answer, the token in question, what that token is, and one sentence on why. Wrong answers are made by changing one token in a right one, so nobody has to argue about the truth. Fictional data only.

## Limits

- **Small.** 21 cases show kinds of fault. They are not a rate for any checker.
- **One labeller.** I wrote every label. Open an issue if you think one is wrong.
- **Not independent.** The cases come from my own agents and from reviews of my own reader. The second table separates the cases my reader was changed for from the rest.
- **Supported means stated.** A case says whether the source states a token. It does not say whether the sentence is true.
- **Easy errors.** One changed token is the simple end of what goes wrong. A checker built for subtler faults is not rewarded here.
- **Defaults only.** Every checker runs with its default settings, at the version shown, in a job with the network off. A better setup may exist. If you maintain one of them, a pull request to its adapter is welcome and your adapter replaces mine.
- **Caught means anything flagged.** A wrong answer counts as caught when the checker flags something in it, even if for another reason.
- **Not every case fits every checker.** A tool that only checks numbers is not built for the cases about a unit or a label. The notes under the table say so.
- **Not first.** Many tools check numbers against a source. What is new here is a public list of the cases a check gets wrong.

## How it is built

Code computes every number on this page, and CI fails if the table is not what the code builds. Rules for a coding agent are in [CLAUDE.md](CLAUDE.md).

MIT licence. Demo with fictional data · Ferdinando ZCC
