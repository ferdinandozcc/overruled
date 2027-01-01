# What I expect my own check to get wrong on these cases

Written on 2027-01-01, before the check has been run on any of these cases, here or anywhere else. It comes from reading
the code of the check, not from a run. It is here so that nobody, me included, can say afterwards that a failure was
expected when it was not, or pick which failures to talk about.

The check reads numbers, dates and tokens of letters and digits. It does not read words. So I expect it to:

- pass every wrong answer whose fault is a word: a wrong unit or currency word, a fall given as a rise, a value said of
  the wrong record, a qualifier added. It will catch one of these only where the change also brings a number or token
  the facts do not hold.
- pass a wrong web address unless the changed part holds a digit or a token the facts do not hold.
- flag a right answer that states a count of records the facts do not state as a number. The check refuses a number the
  facts do not state, by design, and a count written as a digit is such a number. A count written as a word is not read.
- flag a right answer that writes a date of the facts in Spanish words, if it reads the day or the year as a bare
  number the facts do not state on their own.
- possibly flag a right answer that writes an amount with a currency sign and a thousands separator.

None of this was in the brief the cases were drafted from.

Ferdinando ZCC
