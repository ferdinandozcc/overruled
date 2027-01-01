"""Copy this file, rename it, and make check() call your checker.

check() gets `seen`, everything the author of the answer saw: the source, and what tools returned to them.
It also gets the answer. It returns a list of the tokens your checker says are not supported.
An empty list means the answer passes.

A checker that is a command line tool can be called with subprocess.run here.

If your checker can say that it could not check something, add a second function beside check():

    def unsure(seen: str, answer: str) -> list[str]:
        return [...]   # each piece as it is written in the answer, whole words: a token, or the sentence it stands in

With nothing flagged, a case with something in that list is counted as not checked, apart from passed and caught. A
piece is flagged or not checked, never both. A piece in your own words, or one that is also flagged, is shown as an
error for that case and gives no verdict. Keep each piece as short as your checker can: the whole answer means it
checked nothing. Leave the function out if your checker has no such answer: a checker
without it is shown as one that cannot say it, which is not a zero.
"""
NAME = "your checker"
VERSION = "the version you ran"


def check(seen: str, answer: str) -> list[str]:
    return []
