"""Copy this file, rename it, and make check() call your checker.

check() gets everything the author of the answer saw (the source, and what tools returned)
and the answer. It returns the tokens your checker says the source does not support.
An empty list means the answer passes.

A checker that is a command line tool can be called with subprocess.run here.
"""
NAME = "your checker"
VERSION = "the version you ran"


def check(source: str, answer: str) -> list[str]:
    return []
