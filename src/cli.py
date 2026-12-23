"""Command-line interface for carousel-gen."""

import argparse
import sys
from pathlib import Path

from src import config
from src.generator import generate_all
from src.schema import CarouselGenError


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="carousel-gen",
        description="Generate auto-fitted Instagram carousel PNG slides from YAML.",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=config.DEFAULT_INPUT_PATH,
        help=f"Path to posts YAML file (default: {config.DEFAULT_INPUT_PATH.name})",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=config.DEFAULT_OUTPUT_DIR,
        help=f"Output directory for PNGs (default: {config.DEFAULT_OUTPUT_DIR.name})",
    )
    parser.add_argument(
        "-p",
        "--post",
        type=str,
        default=None,
        help="Render only the post matching this ID",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    args = build_parser().parse_args(argv)
    try:
        generate_all(
            input_path=args.input,
            output_dir=args.output,
            post_id=args.post,
        )
    except CarouselGenError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
