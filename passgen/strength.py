import math


def calculate_entropy(length, pool_size):
    # H = length * log2(pool_size)
    if pool_size <= 1 or length <= 0:
        return 0.0
    return length * math.log2(pool_size)


_THRESHOLDS = [
    (28,  "Very Weak",   "Crackable instantly"),
    (36,  "Weak",        "Crackable in hours"),
    (60,  "Reasonable",  "Crackable in years with current hardware"),
    (128, "Strong",      "Safe against foreseeable attacks"),
]
_MAX = ("Very Strong", "Exceeds 128-bit security margin")


def rate_strength(entropy_bits):
    for threshold, label, description in _THRESHOLDS:
        if entropy_bits < threshold:
            return label, description
    return _MAX


def strength_report(length, pool_size):
    entropy = calculate_entropy(length, pool_size)
    rating, description = rate_strength(entropy)
    return {
        "entropy_bits": round(entropy, 1),
        "rating":       rating,
        "description":  description,
        "pool_size":    pool_size,
    }
