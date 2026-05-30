"""Command-line interface for the meeting extractor.

Usage:
    python -m meetingextractor.cli transcript.vtt --date 2026-05-30 --format md
    python -m meetingextractor.cli notes.txt --format csv -o items.csv
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path

from .extractor import extract_meeting
from .render import to_csv, to_markdown
from .transcript import load_transcript


def _parse_date(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"Date must be YYYY-MM-DD, got: {value}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="meetingextractor",
        description="Turn a meeting transcript into a summary, decisions, and action items.",
    )
    p.add_argument("transcript", help="Path to a .txt, .md, or .vtt transcript")
    p.add_argument(
        "--date",
        type=_parse_date,
        default=None,
        help="Meeting date (YYYY-MM-DD); used to resolve relative due dates",
    )
    p.add_argument(
        "--format",
        choices=["md", "json", "csv"],
        default="md",
        help="Output format (default: md)",
    )
    p.add_argument(
        "-o",
        "--output",
        default=None,
        help="Write to this file instead of stdout",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        transcript = load_transcript(args.transcript)
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    extract = extract_meeting(transcript, meeting_date=args.date)

    if args.format == "md":
        rendered = to_markdown(extract)
    elif args.format == "csv":
        rendered = to_csv(extract)
    else:
        rendered = extract.model_dump_json(indent=2)

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
