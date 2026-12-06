"""Command line: applied-vs-consumed demo | table FILE.csv."""

from __future__ import annotations

import argparse
from importlib import resources
from pathlib import Path

from applied_vs_consumed import __version__
from applied_vs_consumed.ledger import by_field, read, table

NOTE = (
    "Applied and consumed water stay in separate columns. 'Not consumed' is applied water the "
    "crop did not evapotranspire; this table cannot say whether it recharged the aquifer, ran "
    "off or was mismeasured."
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="applied-vs-consumed")
    parser.add_argument("--version", action="version", version=f"applied-vs-consumed {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="the bundled SYNTHETIC almond region, water year 2025")
    t = sub.add_parser("table", help="the same table for your own CSV")
    t.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "table":
        print(table(by_field(read(args.path))))
        print(NOTE)
        return 0
    data = resources.files("applied_vs_consumed").joinpath("data/synthetic_almond_region.csv")
    with resources.as_file(data) as path:
        fields = by_field(read(path))
    print("SYNTHETIC data: an invented almond region of 12 fields, OpenET-style monthly ET.")
    print(table(fields))
    print(NOTE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
