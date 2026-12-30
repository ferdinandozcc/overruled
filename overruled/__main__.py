"""python -m overruled run --checker adapters.typed_reader | table [--check] | history [--record --on DAY] [--check]"""
from __future__ import annotations

import argparse
import json
import sys

from overruled import core, history, table


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="overruled")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("run", help="run one checker on every case")
    one.add_argument("--checker", required=True, help="a module with NAME, VERSION and check(source, answer)")
    one.add_argument("--json", action="store_true", help="print the results as one JSON object")
    one.add_argument("--strict", action="store_true", help="exit 1 if any case is not ok")
    built = sub.add_parser("table", help="rebuild RESULTS.md and the table in the README")
    built.add_argument("--check", action="store_true", help="fail if the committed files are not what the code builds")
    past = sub.add_parser("history", help="the same counts by date: show them, record today's rows, or check none is missing")
    past.add_argument("--record", action="store_true", help="write a line for every checker whose row changed")
    past.add_argument("--on", help="the day to write on those lines, as 2026-12-30. Nothing reads the clock")
    past.add_argument("--check", action="store_true", help="fail if a checker's row today is not its latest line")
    args = parser.parse_args(argv)

    if args.command == "table":
        return table.write(check=args.check)
    if args.command == "history":
        if args.check:
            return history.check()
        if args.record:
            if not args.on:
                parser.error("--record needs --on, the day to write")
            added = history.record(args.on)
            print("\n".join(f"{x['day']}  {x['checker']}: {x['false_alarms']} of {x['right']} right answers flagged, "
                            f"{x['missed']} of {x['wrong']} wrong answers passed" for x in added) or "Nothing changed, so no line was added.")
            return 0
        print(history.by_date())
        return 0

    if args.json:
        print("OVERRULED-RECORD " + json.dumps(core.as_record(args.checker), ensure_ascii=False, sort_keys=True))
        return 0
    results = core.run(args.checker)
    found = core.checker(args.checker)
    print(f"{found.NAME}, {found.VERSION}\n")
    for r in results:
        note = r.error or (", ".join(r.flagged) if r.flagged else "nothing flagged")
        print(f"{r.verdict:<12}{r.case.id:<36}{r.case.answer_is:<7}{note}")
    c = core.counts(results)
    print(f"\nRight answers flagged: {c['false_alarms']} of {c['right']}")
    print(f"Wrong answers passed:  {c['missed']} of {c['wrong']}")
    if c["errors"]:
        print(f"Cases the checker crashed on: {c['errors']}")
    bad = c["false_alarms"] + c["missed"] + c["errors"]
    return 1 if args.strict and bad else 0


if __name__ == "__main__":
    sys.exit(main())
