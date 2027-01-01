"""The grounding check of pmo-data-foundation (MIT, the author's own), as that repository calls it for a short answer.

It runs only in its own job, from a checkout of that repository at the commit named in adapters/pins/pmo_facts.json.
Nothing is installed and nothing is tuned. The facts go in as they are.
"""
NAME = "the grounding check of pmo-data-foundation (the author's own)"
VERSION = "pmo.steering.check, full_pack=False, at the commit in adapters/pins/pmo_facts.json"
HOME = "https://github.com/ferdinandozcc/pmo-data-foundation/blob/main/pmo/steering.py"


def check_facts(facts: dict, answer: str) -> list[str]:
    from pmo import steering

    return steering.check(answer, facts, full_pack=False)["ungrounded_numbers"]
