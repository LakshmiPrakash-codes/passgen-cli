import argparse
import random
import string
import sys
from datetime import datetime
from pathlib import Path


def build_character_pool(use_symbols, use_numbers, use_uppercase):
    pool = string.ascii_lowercase

    if use_uppercase:
        pool += string.ascii_uppercase

    if use_numbers:
        pool += string.digits

    if use_symbols:
        pool += string.punctuation

    return pool


def generate_password(length, pool):
    return "".join(random.choice(pool) for _ in range(length))


def save_passwords(passwords, filepath):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [f"Generated: {timestamp}", ""]
    lines.extend(passwords)
    lines.append("")

    path = Path(filepath)
    with path.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Passwords saved to: {path.resolve()}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate secure random passwords from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python passgen.py --length 16
  python passgen.py --length 20 --no-symbols --count 5
  python passgen.py --length 12 --no-numbers --no-uppercase --save
  python passgen.py --length 24 --save --output my_passwords.txt
        """,
    )

    parser.add_argument(
        "--length",
        type=int,
        required=True,
        help="Length of each password (must be between 4 and 128).",
    )

    parser.add_argument(
        "--count",
        type=int,
        default=1,
        help="How many passwords to generate (default: 1).",
    )

    parser.add_argument(
        "--no-symbols",
        action="store_true",
        help="Exclude symbols such as !@#$%%^&*.",
    )

    parser.add_argument(
        "--no-numbers",
        action="store_true",
        help="Exclude numeric digits (0-9).",
    )

    parser.add_argument(
        "--no-uppercase",
        action="store_true",
        help="Exclude uppercase letters (A-Z).",
    )

    parser.add_argument(
        "--save",
        action="store_true",
        help="Save the generated passwords to a text file.",
    )

    parser.add_argument(
        "--output",
        type=str,
        default="passwords.txt",
        help="Filename to save passwords to (default: passwords.txt). Only used with --save.",
    )

    return parser.parse_args()


def validate_args(args):
    errors = []

    if args.length < 4:
        errors.append("--length must be at least 4.")

    if args.length > 128:
        errors.append("--length cannot exceed 128.")

    if args.count < 1:
        errors.append("--count must be at least 1.")

    if args.count > 100:
        errors.append("--count cannot exceed 100.")

    all_excluded = args.no_symbols and args.no_numbers and args.no_uppercase
    if all_excluded and args.length > 26:
        pass  # still valid — lowercase letters alone can fill any length

    if errors:
        for error in errors:
            print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


def main():
    args = parse_args()
    validate_args(args)

    use_symbols = not args.no_symbols
    use_numbers = not args.no_numbers
    use_uppercase = not args.no_uppercase

    pool = build_character_pool(use_symbols, use_numbers, use_uppercase)

    passwords = [generate_password(args.length, pool) for _ in range(args.count)]

    print()
    for i, pw in enumerate(passwords, start=1):
        label = f"Password {i}:" if args.count > 1 else "Password:"
        print(f"  {label} {pw}")
    print()

    if args.save:
        save_passwords(passwords, args.output)


if __name__ == "__main__":
    main()
