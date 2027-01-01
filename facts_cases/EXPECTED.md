# What is expected of the author's check on these cases, written before any run

Written on 2027-01-01, before the check had been run on any of these cases, here or anywhere else.

Who wrote it: the AI coding tool I build with drafted these predictions by reading the code of the check at the commit
in `adapters/pins/pmo_facts.json`, without running it. I read them before I merged the pull request that added this
file, and that merge is my signature on them. They are in the record so that nobody, me included, can say after the
run that a failure was expected when it was not, or choose which failures to talk about.
`facts_cases/MANIFEST.json` holds the hash of this file.

The check reads numbers, dates and tokens of letters and digits. It does not read words.

## Case by case

| Case | The answer is | Predicted | Why |
|---|---|---|---|
| f01-portfolio-budget | right | nothing flagged | every number is in the facts |
| f03-school-enrol | right | nothing flagged | the date in words is a date of the facts |
| f04-clinic-visit | right | nothing flagged | date, room and number are in the facts |
| f05-warehouse-link | right | nothing flagged | the address holds no number the facts lack |
| f06-sub-churn | right | **flagged, a false alarm** | "December 2026" is read as a month, and the facts write that month as `2026-12`, which the check does not hold as a date |
| f07-grant-owner | right | nothing flagged | every number is in the facts |
| f08-sub-sla | right | nothing flagged | every number is in the facts |
| f09-orders-note | right | nothing flagged | the count is written as a word, which is not read |
| f10-grant-count | right | nothing flagged | the counts are written as words, which are not read |
| f11-warehouse-date | right | nothing flagged | the date in words is a date of the facts |
| f12-portfolio-status | right | nothing flagged | every number is in the facts |
| f13-clinic-es-date | right | nothing flagged | the Spanish date is not read as a date, and its day and year are numbers the facts hold |
| f14-orders-es-empty | right | nothing flagged | no number |
| f15-school-es-id | right | nothing flagged | every number is in the facts |
| f16-sub-es-price | right | nothing flagged | every number is in the facts |
| f17-portfolio-qty-wrong | wrong | caught | 70000 is in no fact. It will print `70000`, not `$70,000`, so the table will say it caught the case by another token |
| f18-orders-count-wrong | wrong | **missed** | the wrong count is a word |
| f19-school-date-wrong | wrong | caught | the date is not a date of the facts |
| f20-clinic-date-wrong | wrong | caught | the date is not a date of the facts |
| f22-grant-unit-wrong | wrong | **missed** | the number is right and only the currency is wrong |
| f23-portfolio-id-wrong | wrong | caught | 19 is in no fact |
| f24-sub-link-wrong | wrong | **missed** | the changed part of the address is a word |
| f25-sub-sign-wrong | wrong | **missed** | the fault is a word |
| f26-orders-sign-wrong | wrong | **missed** | the fault is a word |
| f27-grant-attr-wrong | wrong | **missed** | every number is in the facts, said of the wrong record |
| f28-school-attr-wrong | wrong | **missed** | the fault is a name |
| f31-clinic-es-link-wrong | wrong | **missed** | the changed part of the address is a word |
| f32-orders-es-qual-wrong | wrong | **missed** | the fault is a word |

In counts: 1 of the 15 right answers flagged, 9 of the 13 wrong answers passed, and no crash.

A prediction that turns out wrong stays here as it is. What the run showed goes in [FACTS.md](../FACTS.md).

None of this was in the brief the cases were drafted from.

Ferdinando ZCC
