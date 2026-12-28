#!/usr/bin/env python3
"""Resolve the professor's Reveal.js slide positions in the current deck.

The professor refers to slides only by the Reveal.js counter shown in the
lower right corner, for example 61/287. This tool reads the same top-level
slide order the release slicer uses, so position N here is position N in the
browser and in the release-slides workflow. See AGENTS.md, section Slide
Positions.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from release_slice import ReleaseSliceError, parse_cutoff, parse_source, slide_identity


def describe(text: str, positions: list[str], context: int) -> list[str]:
    slides = parse_source(text).slides
    total = len(slides)
    lines: list[str] = []
    for value in positions:
        cutoff = parse_cutoff(value, "Slide position", total)
        number = cutoff.numerator
        first = max(1, number - context)
        last = min(total, number + context)
        lines.append(f"Position {value} in a deck of {total} slides:")
        for slide in slides[first - 1 : last]:
            marker = ">>" if slide.number == number else "  "
            lines.append(f"{marker} {slide.number}/{total} {slide_identity(slide)}")
    return lines


def list_all(text: str) -> list[str]:
    slides = parse_source(text).slides
    total = len(slides)
    return [f"{slide.number}/{total} {slide_identity(slide)}" for slide in slides]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("positions", nargs="*", help="Reveal.js positions, N or N/T, e.g. 61/287")
    parser.add_argument("--source", default="index.html")
    parser.add_argument("--context", type=int, default=1, help="Neighbours to show on each side")
    parser.add_argument("--list", action="store_true", help="Print every slide as N/T id")
    args = parser.parse_args(argv)

    text = Path(args.source).read_text(encoding="utf-8")
    try:
        if args.list:
            lines = list_all(text)
        elif args.positions:
            lines = describe(text, args.positions, max(0, args.context))
        else:
            parser.error("give at least one position or --list")
    except ReleaseSliceError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        print(
            "Stop and ask the professor; never guess or shift the position.",
            file=sys.stderr,
        )
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
