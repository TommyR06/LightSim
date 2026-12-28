"""Run the default MZI.py simulation and compare it with the saved reference.

    python3 tests/check_reference.py            # compare
    python3 tests/check_reference.py --update   # save the current output as the new reference
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REFERENCE = REPO / "tests" / "reference" / "lenet5_default.txt"
REL_TOL = 1e-9  # allows floating-point noise between compilers, not model changes
NUMBER = re.compile(r"(?<![A-Za-z0-9_.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![A-Za-z0-9_])")


def parse(text):
    """Return (text with numbers masked, numbers) for each non-empty line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return [(NUMBER.sub("#", line), [float(n) for n in NUMBER.findall(line)], line) for line in lines]


def same(a, b):
    return a[0] == b[0] and all(abs(x - y) <= REL_TOL * max(abs(x), abs(y)) for x, y in zip(a[1], b[1]))


def main():
    run = subprocess.run([sys.executable, "MZI.py"], cwd=str(REPO / "src" / "MZI_ADEPT"),
                         stdout=subprocess.PIPE, universal_newlines=True, timeout=300)
    if run.returncode != 0:
        sys.exit("MZI.py failed with exit code %d" % run.returncode)

    if sys.argv[1:] == ["--update"]:
        REFERENCE.write_text(run.stdout, encoding="utf-8")
        print("Saved", REFERENCE.relative_to(REPO))
        return

    expected, actual = parse(REFERENCE.read_text(encoding="utf-8")), parse(run.stdout)
    if len(expected) != len(actual):
        sys.exit("Expected %d lines of output, got %d" % (len(expected), len(actual)))
    changed = [(e[2], a[2]) for e, a in zip(expected, actual) if not same(e, a)]
    for old, new in changed:
        print("reference: %s\n      now: %s" % (old, new))
    if changed:
        sys.exit("%d line(s) differ from the reference" % len(changed))
    print("Output matches the reference")


if __name__ == "__main__":
    main()
