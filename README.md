# Overruled

**Does your grounding check fail right answers?** 38 small cases to find out, in English and Spanish, and one command to run them.

**Connected to [Agents](https://github.com/ferdinandozcc/Agents).** The first checker in the table is the number reader of my library of task agents, where it is the check behind every hard stop on an invented number or date. This repository takes that reader from one named commit of Agents, and Agents runs these cases on every change to it. A fix to the reader shows what it did to these cases before it merges.

**Connected to [contact-deflection-pilot](https://github.com/ferdinandozcc/contact-deflection-pilot).** That pilot answers support tickets, and plain code writes every number a customer reads. Its test on those numbers exists because of these cases, and it catches the change that passes every checker here, a unit added to a right number. It does not run these cases. They are invented and are no company's policies.

**[Open the live demo](https://ferdinandozcc.github.io/overruled/)** and make the call on a few cases yourself, then see what each checker did.

A grounding check lists the numbers, dates and ids an answer states that its source does not. The hard part is telling a claim (`45 EUR`) from a mark (`FR-11`, a list number, an error code a tool returned). Some cases go one step further on purpose. The number is in the source, with another unit or for another owner. A check that only looks for the number cannot catch those, by design, and the tables show them apart.

**Why this matters for an agent.** An agent writes its answer from what a document or a tool gave it. A grounding check is the plain code between that answer and a person, or the next tool. It can run live on every reply or as a grader before a release. If it flags a right answer, the agent is stopped for nothing and people learn to overrule the check. If it passes a wrong one, an invented number goes out. These cases count both. The full list with each result is in [RESULTS.md](RESULTS.md).

![The command running on the 38 cases](docs/demo.gif)

<!-- table:start -->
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

<details><summary><b>More counts: old cases and new ones, cases outside a checker's aim, notes, and what was not run</b></summary>

| The author's reader | Right answers flagged | Wrong answers passed |
|---|---|---|
| The reader was changed because of the case | 0 of 7 | 1 of 3 |
| The reader has not been changed for it | 5 of 12 | 11 of 16 |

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

</details>
<!-- table:end -->

Checkers that read structured facts have a set of cases of their own, which is never added to this one. It is in [FACTS.md](FACTS.md), with where its cases come from and what that is worth.

The first row is my own reader. On the cases it was changed for it does well, and on the ones it had not seen it does much worse. The counts are in the part called More counts, folded under the table above. So few cases prove nothing. They are why the list is public.

What these counts cannot show is listed under Limits, folded in The detail below. In short, a few fixed cases, one person's labels, and no rate for any checker.

## Try it

```
git clone https://github.com/ferdinandozcc/overruled
cd overruled
python -m overruled run --checker adapters.typed_reader
```

Python 3.10 or later. This run needs nothing installed, no key, no model and no network. The rows of the other checkers were made in CI, each from one pinned package.

## Run your own checker

1. Copy `adapters/template.py` to `adapters/yours.py`.
2. Make `check(seen, answer)` return the list of tokens your checker flags. `seen` is the source plus anything a tool returned to the author of the answer.
3. Run `python -m overruled run --checker adapters.yours`.

If your checker can say that it could not check something, add `unsure(seen, answer)` beside it, returning each such piece as it is written in the answer, in whole words. With nothing flagged, that case is counted as not checked, apart from passed and caught.

A right answer should come back with nothing flagged. A wrong answer should come back with something. Passing every case does not mean a checker is correct. It means it passed these. Add `--strict` to exit 1 when a case is not ok, so it can run in your CI. A case not checked is not ok.

## The detail

Each part below opens on its own.

<details><summary><b>What a case looks like</b></summary>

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

Every case is one file in [`cases/`](cases).

</details>

<details><summary><b>Two kinds of document the later cases come from</b></summary>

## Two kinds of document

The later cases come from two places where a wrong figure costs most.

- **A report to a board, on a fictional group of schools** (cases 28 to 32). The hardest ones quote a real number for the wrong school, or give the plan as what happened. The number is in the source, so a check that only looks for the number passes it.
- **A reply to a customer, on a fictional deals marketplace** (cases 33 to 38). A refund for the amount of another order, "14 days" that became "14 business days", a percentage that became euros.

</details>

<details><summary><b>How to add a case</b></summary>

## Add a case

Copy a file in `cases/`, change it, run `python -m pytest`. A case needs a source, an answer, the token in question, what that token is, and one sentence on why. A wrong answer is usually a right one with one token of the checked kinds changed, so the truth is known by how it was made. Where a case is not made that way, its file says so. Fictional data only.

</details>

<details><summary><b>Limits of these cases and counts</b></summary>

## Limits

- **Small.** 38 cases show kinds of fault. They are not a rate for any checker.
- **One labeller.** I wrote every label. Open an issue if you think one is wrong.
- **Not independent.** The cases come from my own agents and from reviews of my own reader. The second table separates the cases my reader was changed for from the rest.
- **Supported means stated.** A case says whether the source states a token. It does not say whether the sentence is true.
- **Easy errors.** One changed token is the simple end of what goes wrong. A checker built for subtler faults is not rewarded here.
- **Defaults only.** Every checker runs with its default settings, at the version shown, with the network off while it runs. Installing it uses the network, and the switch is not a sandbox. Only tools that need no other package can be listed this way. A row changes only through a commit I merge. A better setup may exist. If you maintain one of them, a pull request to its adapter is welcome and your adapter replaces mine.
- **Caught means anything flagged.** A wrong answer counts as caught when the checker flags something in it, even if for another reason. The table says how often it was the changed token.
- **Nobody has said "not checked" yet.** An adapter may now report what its checker could not check, and such a case is counted apart, as neither passed nor caught. No adapter here reports one, mine included, so no table shows the count and the rule has only been tried in tests. A checker that abstains on everything would pass no wrong answer and check none, which is why the count stands beside the wrong answers passed and never inside them.
- **Not every case fits every checker.** A tool that only checks numbers is not built for the cases about a unit or a label. Those are counted apart under the main table, and which cases they are is my reading of each tool's own page.
- **Not first.** Many tools check numbers against a source. What I could not find elsewhere is a public list of the cases a check gets wrong, with each label and its reason.
- **A snapshot.** Each row carries the date of its run. Tools change after that date.

</details>

<details><summary><b>How it is built</b></summary>

## How it is built

Code computes every number on this page and on the [live demo](https://ferdinandozcc.github.io/overruled/), and CI fails if the table or the demo page is not what the code builds. `python tools/demo_page.py` rebuilds the page. Rules for a coding agent are in [CLAUDE.md](CLAUDE.md).

A change to the reader that gets one of these cases wrong, where the reader on the main branch of Agents had it right, fails the build there. The test is [`test_a_worse_reader_is_refused_whatever_the_record_in_the_pull_request_says`](https://github.com/ferdinandozcc/Agents/blob/main/tests/test_public_cases.py). Each checker's row is also kept by the day it was recorded, in [RESULTS.md](RESULTS.md#by-date), and CI fails when a row changes with no dated line for it.

</details>

MIT licence. Demo with fictional data · Ferdinando ZCC
