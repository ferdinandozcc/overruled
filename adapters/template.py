"""Copy this file, rename it, and make check() call your checker.

check() gets `seen`, everything the author of the answer saw: the source, and what tools returned to them.
It also gets the answer. It returns a list of the tokens your checker says are not supported.
An empty list means the answer passes.

A checker that is a command line tool can be called with subprocess.run here.
"""
NAME = "your checker"
VERSION = "the version you ran"


def check(seen: str, answer: str) -> list[str]:
    return []
