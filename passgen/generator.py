import secrets
import string

AMBIGUOUS_CHARS = set("0O1Il")

LOWERCASE = string.ascii_lowercase
UPPERCASE = string.ascii_uppercase
DIGITS    = string.digits
SYMBOLS   = string.punctuation


def _filter_ambiguous(chars):
    return "".join(c for c in chars if c not in AMBIGUOUS_CHARS)


def build_pool(use_symbols=True, use_numbers=True, use_uppercase=True, exclude_ambiguous=False):
    pool = LOWERCASE

    if use_uppercase:
        pool += UPPERCASE
    if use_numbers:
        pool += DIGITS
    if use_symbols:
        pool += SYMBOLS
    if exclude_ambiguous:
        pool = _filter_ambiguous(pool)

    if not pool:
        raise ValueError("Character pool is empty — enable at least one character type.")

    return pool


def build_required_sets(use_symbols, use_numbers, use_uppercase, exclude_ambiguous=False):
    # One set per active option — generate_password picks at least one char from each,
    # so the final password is guaranteed to satisfy every constraint.
    sets = [_filter_ambiguous(LOWERCASE) if exclude_ambiguous else LOWERCASE]

    if use_uppercase:
        sets.append(_filter_ambiguous(UPPERCASE) if exclude_ambiguous else UPPERCASE)
    if use_numbers:
        sets.append(_filter_ambiguous(DIGITS) if exclude_ambiguous else DIGITS)
    if use_symbols:
        sets.append(SYMBOLS)

    return sets


def generate_password(length, pool, required_sets=None):
    if required_sets is None:
        required_sets = []

    non_empty = [s for s in required_sets if s]

    if length < len(non_empty):
        raise ValueError(
            f"Password length ({length}) is too short to include one character "
            f"from each of the {len(non_empty)} required character types."
        )

    guaranteed = [secrets.choice(s) for s in non_empty]
    filler     = [secrets.choice(pool) for _ in range(length - len(guaranteed))]
    chars      = guaranteed + filler

    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)
