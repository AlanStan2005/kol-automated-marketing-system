#!/usr/bin/env python3
"""Entry point for the X auto marketing project."""

from __future__ import annotations

import argparse

from x_auto_marketing.controller import XAutoBot


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run one X auto marketing batch.")
    parser.add_argument(
        "--max-targets",
        type=int,
        default=15,
        help="Maximum successful DM sends in this run.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    bot = XAutoBot()
    bot.run_once(max_targets=args.max_targets)


if __name__ == "__main__":
    main()
