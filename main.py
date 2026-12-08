"""SOL 24h lowest-price prediction for make.fun.

Writes one short line to /output/entry.txt: a single predicted lowest
SOL price in USD for the next 24 hours, followed by a few words on why.

Model (deterministic, no network): SOL is sliding hard -- it fell from
a $73.65 weekly high to about $59.88, and the Dec 6 low of $56.49 is
the level every seller is watching. The call is that the slide sweeps
below that low by a fraction of the recent daily range before buyers
step back in.

Usage:
    python3 main.py [--out PATH]   # default PATH is /output/entry.txt
"""

import argparse
import os
import re
import sys

# Market snapshot observed 2026-12-08 (USD).
CURRENT_PRICE = 59.88      # SOL spot when this program was written
WEEK_HIGH = 73.65          # 7-day high
WEEK_LOW = 53.95           # 7-day low
DEC6_LOW = 56.49           # low printed on Dec 6, the level to break

# A stop-hunt sweep usually takes out a watched low by part of one
# day's range; the recent daily range is about (high - low) / 7.
SWEEP_FRACTION = 0.40

DEFAULT_OUTPUT = "/output/entry.txt"
MAX_CHARS = 180
PRICE_RE = re.compile(r"\$\d+\.\d{2}")


def predict_low() -> float:
    """Lowest SOL price expected in the next 24 hours, in USD."""
    daily_range = (WEEK_HIGH - WEEK_LOW) / 7.0
    sweep = SWEEP_FRACTION * daily_range
    return round(DEC6_LOW - sweep, 2)


def build_line(low: float) -> str:
    """One line: the exact price, then a short concrete reason."""
    return (
        f"${low:.2f} -- SOL sweeps below the Dec 6 low of ${DEC6_LOW:.2f} "
        "as the slide from the $73.65 weekly high keeps hunting stops."
    )


def validate_line(line: str, low: float) -> list:
    """Return a list of problems with the line; empty means it is valid."""
    problems = []
    if not line.strip():
        problems.append("line is empty")
    if "\n" in line.strip():
        problems.append("line must be a single line")
    if len(line) > MAX_CHARS:
        problems.append(f"line is {len(line)} chars, over {MAX_CHARS}")
    if f"${low:.2f}" not in line:
        problems.append("line does not contain the predicted price")
    if len(PRICE_RE.findall(line)) != 3:
        problems.append("line must name exactly the prediction plus its levels")
    return problems


def write_output(path: str, line: str) -> None:
    """Write the line as UTF-8 text readable by every user."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(line + "\n")
    os.chmod(path, 0o644)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=DEFAULT_OUTPUT,
                        help="where to write the one-line prediction")
    args = parser.parse_args(argv)

    low = predict_low()
    line = build_line(low)

    problems = validate_line(line, low)
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1

    write_output(args.out, line)
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
