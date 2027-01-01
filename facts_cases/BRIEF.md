# Brief: write test cases that pair a set of facts with a short answer

Please answer in English. Use a fresh chat with no earlier conversation about this project. Do not browse the web and do not use any tool. Write only from this brief.

## What this is for

I need small test cases. Each one holds a set of structured facts (JSON) and a short answer a person could have written from them. The answer either says only what the facts hold, or it has exactly one thing in it that the facts do not support. The cases will be used to test programs. Do not think about such a program, do not ask for one and do not model one. Write cases that a careful human reader, with only the facts and the answer, would judge the same way you do.

## What one case is

```json
{
  "id": "f01-short-slug",
  "language": "en",
  "facts": { },
  "answer": "One to three sentences a person could have written from the facts.",
  "answer_is": "right",
  "token": "an exact piece of the answer",
  "token_is": "quantity",
  "why": "One or two plain sentences: why a careful reader calls this answer right or wrong.",
  "fictional": true
}
```

Exactly these nine fields, no others.

- `facts` is what the writer of the answer saw. Make it look like what a system hands to a writer: a nested object with numbers as numbers, dates as `YYYY-MM-DD`, identifiers, short text values, lists of records. Keep it small enough to read in a minute. Vary the domain across cases: a project portfolio, a shop's orders, a school's enrolment, a clinic's appointments, a warehouse, a subscription service, a grant programme.
- `answer_is` is `right` or `wrong`.
- A wrong answer is a right answer in which one claim was changed. The changed claim is the only thing a careful reader would object to.
- `token` is one unbroken piece of the answer, copied exactly, that occurs only once in it. It may be several words ("business days"). In a wrong answer it is the changed piece. In a right answer it is the factual piece a careful reader would check first.
- `token_is` says what kind of thing the token is:
  - `quantity`: a number or count.
  - `date`: a day, month or year.
  - `unit`: a unit of measure or a currency.
  - `label`: an identifier or a name of a record.
  - `link`: a web address. Use it only when the facts themselves hold a web address.
  - `sign`: the direction of a change (a rise or a fall, above or below zero).
  - `attribution`: which record a value belongs to.
  - `qualifier`: a word that changes what a number means ("at least", "per month", "business days").
- Everything is invented. No real company, product, person or document. Any web address or email ends in `.example`.

## What I need

32 cases: 16 right and 16 wrong, 26 in English and 6 in Spanish (`"language": "es"`, the keys of the facts may stay in English). Spread the eight kinds: each at least twice among the wrong answers, none more than three times.

Right answers say only what the facts hold, the way people really write. Among them, include answers that:
- give an amount or a date of the facts in the notation natural to the language of the answer;
- write a date of the facts with the name of its month;
- cite an identifier of the facts inside a sentence, exactly as the facts write it;
- write a small count of the facts as a word;
- state a value that sits in a nested record or in a list, and name the record it belongs to;
- state something that follows from the facts by counting records or by an empty list or a zero ("no orders are open", "three of the five");
- repeat a text value of the facts, word for word or reworded without adding or dropping any number, name, direction or qualifier.

Wrong answers change one claim:
- a number, date, identifier or web address that the facts do not hold;
- the right number with another unit or currency;
- a fall given as a rise, or the reverse;
- a real value of the facts said of another record than the one it belongs to;
- a word added that changes what a number means;
- a count of records that is not the count.

## Rules

1. A careful human reader with only the facts and the answer must agree with your label without hesitation. If you hesitate, drop the case and write another.
2. One changed claim per wrong answer. Nothing else in it is off, and nothing in it is a matter of rounding. Do not round at all.
3. Use the notation natural to the language of the answer. Do not vary notation in order to be tricky.
4. Write dates so that they can be read only one way. Never a date in digits with slashes or dots.
5. Where an answer speaks of one record among several, it names that record by a name or identifier that only that record has.
6. Keep answers natural. No test-like phrasing.

## What to return

One JSON object and nothing else:

```json
{ "cases": [ ], "unsure": [ "ids of any case you were less than sure of" ] }
```

Your labels are one opinion. A person will label every case without seeing yours, and a case on which the two differ is dropped.
