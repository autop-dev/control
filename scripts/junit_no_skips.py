"""Fail unless a junit XML report shows every test ran and none errored.

The nightly's seam and console tests skip themselves when their sibling
checkout or seed is missing, and a skipped test leaves pytest and Playwright
green. This turns "ran nothing" into a red step (S6.2, S6.3; FR-017).

    python3 scripts/junit_no_skips.py [--min N] REPORT.xml...

Counts `<testcase>` children, so pytest's `testsuites/testsuite` nesting and
Playwright's report read the same way. Exits 1 on a missing or unreadable
report, on any skipped, errored or failed test case, or when a report holds
fewer than N test cases (default 1: an empty report is "ran nothing" too;
the seam passes 2, its two tests); 2 on a usage error.
"""

import argparse
import sys
import xml.etree.ElementTree as ET


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--min", type=int, default=1, dest="minimum")
    parser.add_argument("reports", nargs="+")
    args = parser.parse_args(argv)
    minimum, rc = args.minimum, 0
    for path in args.reports:
        try:
            cases = list(ET.parse(path).getroot().iter("testcase"))
        except (OSError, ET.ParseError) as exc:
            print(f"{path}: no readable junit report ({exc})")
            rc = 1
            continue
        bad = {
            kind: sum(case.find(kind) is not None for case in cases)
            for kind in ("skipped", "error", "failure")
        }
        counts = ", ".join(f"{n} {kind}" for kind, n in bad.items())
        print(f"{path}: {len(cases)} test(s), {counts}")
        if len(cases) < minimum or any(bad.values()):
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
