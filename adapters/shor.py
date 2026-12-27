"""SHOR (github.com/reshimu/shor, MIT), run with its defaults. Pinned in adapters/requirements/shor.txt.

It classifies an output against a context and lists the entities it did not find.
This adapter returns those entities. Nothing is tuned.
"""
NAME = "SHOR"
VERSION = "reshimu-shor 0.2.0, defaults"
HOME = "https://github.com/reshimu/shor"


def check(seen: str, answer: str) -> list[str]:
    from reshimu_shor import classify

    result = classify(answer, seen)  # classify(output, context), as its README gives it
    return [entity.text for entity in result.entities if not entity.found]
