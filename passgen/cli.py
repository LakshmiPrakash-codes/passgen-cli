"""Command-line interface for passgen."""

import argparse
import sys
from datetime import datetime
from pathlib import Path

from passgen import __version__
from passgen.generator import build_pool, build_required_sets, generate_password
from passgen.strength import strength_report


# ── Formatting helpers ────────────────────────────────────────────────────────

STRENGTH_COLORS = {
    "Very Weak":   "\033[91m",   # bright red
    "Weak":        "\033[93m",   # bright yellow
    "Reasonable":  "\033[33m",   # dark yellow
    "Strong":      "\033[92m",   # bright green
    "Very Strong": "\033[96m",   # bright cyan
}
RESET = "\033[0m"
BOLD  = "\033[1m"


def _colorize(text, color_code):
    """Wrap text in ANSI color codes only when the terminal supports them."""
    if not sys.stdout.isatty():
        return text
    try:
        return f"{color_code}{text}{RESET}"
    except Exception:
        return text


def _strength_bar(entropy_bits, width=20):
    """Return a visual progress bar representing entropy up to 128 bits."""
    filled = min(int((entropy_bits / 128) * width), width)
    return "[" + "#" * filled + "-" * (width - filled) + "]"


# ── Argument parsing ──────────────────────────────────────────────────────────

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="passgen",
        description="Generate cryptographically secure passwords.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  passgen --length 16
  passgen --length 20 --no-symbols --count 5
  passgen --length 24 --no-ambiguous --strength
  passgen --length 32 --count 3 --save
  passgen --length 12 --no-numbers --no-uppercase --save --output work.txt
        """,
    )

    parser.add_argument("--version", action="version", version=f"passgen {__version__}")

    parser.add_argument(
        "--length", "-l",
        type=int,
        required=True,
        metavar="N",
        help="Length of each password (4–256).",
    )
    parser.add_argument(
        "--count", "-c",
        type=int,
        default=1,
        metavar="N",
        help="Number of passwords to generate (default: 1).",
    )
    parser.add_argument(
        "--no-symbols",
        action="store_true",
        help="Exclude symbols (e.g. !@#$%%^&*).",
    )
    parser.add_argument(
        "--no-numbers",
        action="store_true",
        help="Exclude digits (0-9).",
    )
    parser.add_argument(
        "--no-uppercase",
        action="store_true",
        help="Exclude uppercase letters (A-Z).",
    )
    parser.add_argument(
        "--no-ambiguous",
        action="store_true",
        help="Exclude visually similar characters: 0 O 1 I l.",
    )
    parser.add_argument(
        "--strength",
        action="store_true",
        help="Show entropy and strength rating.",
    )
    parser.add_argument(
        "--save", "-s",
        action="store_true",
        help="Append generated passwords to a file.",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="passwords.txt",
        metavar="FILE",
        help="File to save passwords to (default: passwords.txt).",
    )

    return parser.parse_args(argv)


# ── Validation ────────────────────────────────────────────────────────────────

def validate(args):
    errors = []

    if args.length < 4:
        errors.append("--length must be at least 4.")
    if args.length > 256:
        errors.append("--length cannot exceed 256.")
    if args.count < 1:
        errors.append("--count must be at least 1.")
    if args.count > 200:
        errors.append("--count cannot exceed 200.")

    if errors:
        for e in errors:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


# ── File saving ───────────────────────────────────────────────────────────────

def save_to_file(passwords, filepath, report=None):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        f"# Generated: {timestamp}",
    ]
    if report:
        lines.append(
            f"# Strength: {report['rating']} "
            f"({report['entropy_bits']} bits, pool size {report['pool_size']})"
        )
    lines.append("")
    lines.extend(passwords)
    lines.append("")

    path = Path(filepath)
    with path.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"  Saved to: {path.resolve()}")


# ── Display ───────────────────────────────────────────────────────────────────

def display_strength(report):
    rating = report["rating"]
    color  = STRENGTH_COLORS.get(rating, "")
    bar    = _strength_bar(report["entropy_bits"])
    bold_on  = BOLD  if sys.stdout.isatty() else ""
    bold_off = RESET if sys.stdout.isatty() else ""
    print(f"\n  {bold_on}Strength:{bold_off} {_colorize(rating, color)} {bar}")
    print(f"  Entropy : {report['entropy_bits']} bits  |  "
          f"Pool size: {report['pool_size']} characters")
    print(f"  Note    : {report['description']}")


def display_passwords(passwords, show_index):
    print()
    for i, pw in enumerate(passwords, start=1):
        if show_index:
            print(f"  [{i:>3}] {pw}")
        else:
            print(f"  {pw}")
    print()


# ── Entry point ───────────────────────────────────────────────────────────────

def main(argv=None):
    args = parse_args(argv)
    validate(args)

    use_symbols   = not args.no_symbols
    use_numbers   = not args.no_numbers
    use_uppercase = not args.no_uppercase

    try:
        pool          = build_pool(use_symbols, use_numbers, use_uppercase, args.no_ambiguous)
        required_sets = build_required_sets(use_symbols, use_numbers, use_uppercase, args.no_ambiguous)
        passwords     = [
            generate_password(args.length, pool, required_sets)
            for _ in range(args.count)
        ]
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    report = strength_report(args.length, len(pool))

    display_passwords(passwords, show_index=args.count > 1)

    if args.strength:
        display_strength(report)
        print()

    if args.save:
        save_to_file(passwords, args.output, report=report if args.strength else None)


if __name__ == "__main__":
    main()
